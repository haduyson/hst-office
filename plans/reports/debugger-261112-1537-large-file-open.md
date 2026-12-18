# Large files open slowly / never finish — root cause analysis (2026-11-12)

Branch: `diag/large-file-open` (worktree `/home/wt-large-open`, nothing on main). Harness: `scripts/perf/large-file-open.{sh,py}`,
`large_file_open_client.py`, `large_file_fixtures.py`, `large-file-open-summary.py`, workflow `.github/workflows/large-file-open.yml`
(probe branches `probe/large-file-open*`). Prototype patch: `patches/libreoffice/hst-calc-xlsx-shared-formula-results.patch`
(appended to series on the diag branch only).

## Verdict

1. **Big .xlsx "never finishes" = upstream LibreOffice bug, identical in stock 26.8.1.1, fixed by a one-line import patch.**
   Calc leaves the cached result of every *shared* (filled-down) formula dirty on .xlsx import; the optimal-row-height pass at the
   end of the import then reads every cell and so recalculates the whole workbook while loading (default "never recalculate" is
   silently bypassed). Workbooks with SUMIF/VLOOKUP/COUNTIF columns are O(rows²). On Windows, after 10 min the formula thread pool
   throws (`comphelper::ThreadTaskTag::waitUntilDone`, production 600 s timeout) and the office **aborts (exit 0xC0000409)** — the
   "sometimes never loads" symptom (users kill it first, or it vanishes).
   - Patched HST build (run 43197507751, Windows 4 vCPU, double-click path): **8.3 s** vs 1.0.1 **crash at 611 s**; stock 26.8.1.1
     351–585 s or the same crash.
2. **HST is not the cause** of the slowness: HST vs stock on the same runner is within ±5 % on every heavy case; the extension, the
   ribbon, previous-versions and OpenCL-off make no size-dependent difference. Small constant extra: first document in a process
   +0.4–0.8 s (tabbed bar creation; stock with tabbed bar is the same).
3. Secondary upstream costs (no HST cause): many distinct cell formats (O(formats×cells) pattern registration, 290–480 s), PDF in
   stock Draw (HST's own viewer avoids it: 0.2 s vs 66–122 s / 3–5 GB), Writer typing/inserting into one huge paragraph (O(n²)).
4. 1.0.2 risk: AutoRecovery every 3 min writes an ODF copy that costs **17–22 s of frozen UI** for 13–16 MB workbooks (Windows
   4 vCPU) — 3.3× more often than stock's 10 min.

## Evidence

### Mechanism (local, symbolised build `/home/office/upstream/libreoffice/instdir`, gdb mid-load)
Load thread: `ExcelFilter::importDocument → WorkbookGlobals::finalize → ScDocShell::UpdateAllRowHeights → ScTable::SetOptimalHeight →
ScColumn::GetOptimalHeight → HasEditCells → GetRangeScriptType → UpdateScriptType → ScCellFormat::GetString →
ScFormulaCell::GetErrCode → Interpret → InterpretFormulaGroupThreading`; 32 workers in `ScInterpreter::IterateParametersIf /
ScQueryCellIterator` (SUMIF linear scans). Code: `sc/source/filter/oox/formulabuffer.cxx` shared-formula `XML_n` case sets the
value but never `ResetDirty()` (upstream TODO comment says so), while the non-shared path (`applyCellFormulaValues`) does.
Row-height trigger: `workbookhelper.cxx:658` (`RecalcOptimalRowHeightMode`, default 0 = always).
Crash: `comphelper/source/misc/threadpool.cxx:385` throws `runtime_error("timeout waiting for threadpool tasks")` after 600 s.

### A/B proving it (calc-formulas.xlsx: 200 000 rows, 23.9 MB, cached results, generator "Microsoft Excel")
| variant | local 32 cores | Linux runner 4 vCPU | Windows runner 4 vCPU |
|---|---|---|---|
| HST 1.0.1 | 160 s | 479 s | crash 0xC0000409 at 610 s (6/6 runs, gui and double-click) |
| stock 26.8.1.1 | (instdir 148 s) | 455 s | 578–585 s (core), 351–357 s (double-click), crash at 610–625 s in 3 other jobs |
| same data, formulas written per cell (no shared) | 24 s | 5.4 s | 9–10 s (HST and stock) |
| HST, RecalcOptimalRowHeightMode = never | 17 s | – | 8.5 s |
| HST, threaded calc off | – | – | load 1548 s (no crash, 2.5× slower) |
| **HST + patch** (run 43197507751) | – | – | **10.2 s gui / 8.3 s double-click** |
| local, 4 cores (taskset) | >2400 s (timeout); per-cell formulas 28 s | | |

calc-formulas-other.xlsx (unknown generator): 1.0.1 HST 165 s local / crash Windows; patched 19.5 s.

### Full HST vs stock matrix, Windows 4 vCPU (run 43190155735 / 43234441497, load/ready s)
| file | HST 1.0.1 | stock | HST no ext | HST std toolbars | stock tabbed |
|---|---|---|---|---|---|
| calc-values.xlsx 13 MB (no formulas) | 5.0 | 4.2–4.7 | 4.8 | 4.5 | 4.5 |
| calc-formulas-60k.xls 22 MB | 2.8 | 2.4 | – | – | – |
| calc-sheets.xlsx 60 sheets | 7.6 | 7.4 | – | – | – |
| calc-styles.xlsx 4000 formats + CF | 291 | 286 | – | – | – |
| writer-images.docx 24 MB | 1.7 | 1.1 | 1.6 | 1.1 | 1.2 |
| slides-images.pptx 27 MB | 1.7 | 0.9 | 1.6 | 1.2 | 1.0 |
| pdf-mixed.pdf 1500 pages | **0.2** | **110–122, 3.2 GB** | 0.15 | 0.2 | 112 |
Linux runner (43195937366): same picture (styles 167 vs 161, values 2.8 vs 2.7, PDF 0.2 vs 66 s / 5.3 GB).
calc-styles: `CellAttributeHelper::registerAndCheck` 74 % of samples (linear scan of all patterns with the same style name,
`sc/source/core/data/patattr.cxx:84`). Upstream.

### Save / AutoRecovery cost (Windows, `--save`, run 43190155735 calc-save)
| file | save as own format (HST / stock) | ODF copy = AutoRecovery (HST / stock) |
|---|---|---|
| calc-values.xlsx | 8.2 / 8.1 s | 17.1 / 16.4 s |
| calc-sheets.xlsx | 8.2 / 8.1 s | 20.0 / 19.3 s |
| calc-styles.xlsx | 18.8 / 14.5 s | 22.7 / 21.9 s |
| calc-formulas-60k.xls | 71.5 / 66.6 s | 4.3 / 4.2 s |
Previous-versions (1.0.2): copy runs in a background thread (`version_capture.prepare`), OnSave waits ≤3 s; no load-time effect
seen (document is not modified after load).

### Plain text / large paragraphs (coordinator follow-ups)
- Double-click path, Windows runner: 50 MB Vietnamese .txt opens in **8.7 s** (1.0.2 diag build) / 11 s (1.0.1) / 19 s (stock);
  10 MB one-line file 1.9 s. HST4's "50 MB .txt never finished" is **not reproduced** with these files.
- Opening through `loadComponentFromURL` from another process on Windows shows erratic ~360 s load stalls for HST *and* stock
  (both, several variants) and slow idle layout afterwards; treat those numbers as harness/URP-path artefacts, not user timing.
- Stock with automatic spell checking on (its default) keeps the CPU busy for minutes after a 10–50 MB text opens (idle
  109–733 s); HST has it off by default.
- UNO `insertString` into one growing paragraph is quadratic, upstream: 1 MB in 10 KB chunks = 58 s HST, 81 s distro LO 24.2;
  the same 1 MB as separate paragraphs = 4.6 s. Profile: ICU break iterator / script-type scan / `SwTextNode::CountWords` over the
  whole paragraph on every insert. Extrapolates to ~25 min for 5 MB — matches the HST4 data point.

### Harness pitfalls found (affect earlier numbers, fixed in the harness)
- Profile seeds of extension schemas are dropped by the first start; HST then showed its default-apps question in every measured
  window (blocks idle; made Writer/text "ready" times look HST-slower). Fixed by re-seeding before every start.
- Killed offices leave `.~lock` files (Locked-document dialog) and HST's `session.json` marker (crash question). Cleared per open.
- HST soffice often does not exit within 120 s after `terminate()` when a large document was open (closing cost; not pursued).

## Proposed fixes (priority order)
1. **Ship `hst-calc-xlsx-shared-formula-results.patch`** (diag branch, 1 hunk, `formulabuffer.cxx`: `ResetDirty()` +
   `SetChanged(false)` for shared numeric results, as the non-shared path). Gain: 50–70× on formula-heavy .xlsx, removes the
   Windows 10-min abort. Risk: low; files whose results are all 0/missing still hard-recalc; volatile functions behave as for
   non-shared formulas. Needs: sc unit tests (CppunitTest_sc_subsequent_filters*) on a build, then upstream it.
2. Make the thread-pool timeout not fatal in import (catch around `UpdateAllRowHeights`, or no 600 s throw for the import
   thread) — defence for unknown-generator files whose string results stay dirty. Medium effort, upstream-quality patch.
3. Optional default `RecalcOptimalRowHeightMode = 1` (never) via extension xcu: 160 → 17 s alone, but rows of
   library-generated .xlsx without stored heights would not grow for wrapped text. Only if 1 is not enough.
4. AutoRecovery interval: keep 10 min (or skip the timer for documents above ~5 MB) — 3 min means a 17–22 s freeze every 3 min
   while editing big workbooks.
5. Patterns registry hash index in `CellAttributeHelper::registerAndCheck` (calc-styles 290 s → expected tens of s). Upstream work.
6. Windows build is `--disable-lto` (TDF builds use `--enable-lto`); same-runner HST CPU paths are 2–12 % slower. Consider LTO
   when the CI budget allows (hypothesis, not measured by an LTO build).
7. Writer huge single paragraph: upstream; document "split into paragraphs"; no HST change proposed.

## Monitoring / prevention
Keep `large-file-open.yml` as a dispatchable perf check (needs adding to `check-workflows.py` readers and main); alert when
calc-formulas.xlsx > 30 s or any open crashes (exit code is now recorded).

## Unresolved questions
- HST4's 50 MB .txt hang: need the file's structure (line count / longest line / encoding / BOM) and whether automatic spell
  checking was on in that profile; not reproduced on runners with the double-click path.
- Why stock seeds (`RecalcOptimalRowHeightMode`, `IsSpellAuto`) did not apply in the first Windows jobs (lo-norowheight still
  crashed); re-seeding fix not re-verified for stock calc.
- Run 43241278885 job v3-gui (1.0.2 diag build: gui + save timings incl. text) was still running at report time.
- Real user files may differ (pivot tables, external links not covered); the owner's file is unknown.
