# Real-Windows acceptance of HST Office 1.0.1 RC1 and the VBA comparison with the reference suite

Date: 2026-11-11, 19:56–23:00 (Asia/Saigon). Branch: `test/real-windows` (worktree `/home/wt-realwin`, based on
`origin/main` 9da89af, 3 commits, pushed, not merged). RC1: desktop-windows run 43000471110,
`HSTOffice_1.0.1_Win_x86-64_en-US_vi.msi`, sha256 `cb69a3d2f8f91b9c6866241eff5b22e1546af6ec704e57b2806181b445b7daeb`
(matches the artifact's SHA256SUMS).

## Outcome

- **HST4 (U2U-SEO4, Windows 11 23H2): the upgrade from 1.0.0 to 1.0.1 passes.** The profile was kept, the UI is Vietnamese, the icons are Cổ điển, start-up times are fine and the screenshots were collected.
- **HST5 (HST-05, Windows 11 25H2): the fresh install FAILS (1603).** Smart App Control is on and the MSI and its DLLs are unsigned. The install rolled back cleanly. It is not an RC1 regression, but it is a publish gate for any Windows 11 PC with SAC on: signing is required.
- **RC1 crash found and fixed on the branch: OpenCL.** With a fresh profile on HST4 (GeForce GT 730, NVIDIA driver 456.71), the first spreadsheet with formulas kills soffice.bin during Calc's first use of OpenCL. I reproduced it 5 times, and an A/B test proved the cause. The fix is to ship UseOpenCL=false by default. **Classified as an RC1 blocker** (crash).
- **VBA comparison** (real Microsoft Office Professional Plus 2021, 16.0.15601, vs HST RC1 in the user's session): 1011 checks over 22 files. 816 match, 140 differ, 42 are HST errors, 7 are reference errors, 4 have different error numbers, and 2 calls failed.
  - 4 real incompatibilities are fixed as LibreOffice patches with regression cases. Real Excel passes those cases and RC1 fails them. All four are classified 1.0.2.
  - The rest are listed below with a classification.
- USB-token signing was skipped (owner decision, tested tomorrow). No token was detected on either PC.

## 1. Harness (`tests/realwin/`, every file ≤199 lines)

| File | Role |
|---|---|
| `remote.py` | SSH/SCP to `hst4`/`hst5`. PowerShell always runs as a pushed script with `-File` (`-Command -` on stdin silently drops multi-line blocks). Writes are refused outside `C:\hst-test` / `D:\hst-test`. |
| `interactive-task.ps1` | Runs a command in the console user's session through a temporary scheduled task (LogonType Interactive), hidden through wscript. It starts only after ≥1 min with no input, measured in the session with `GetLastInputInfo`, because `query user` always reports "none" for console sessions. It enforces a timeout and always deletes the task. |
| `install-msi.ps1`, `hst-state.ps1` | Quiet install with default options; product registration and the HST profile state (hash, item count, UILocale, SymbolStyle, item paths only). |
| `hst_session_probe.py`, `session_windows.py` | Bundled Python, the user's own profile: starts Writer/Sheets/Slides as a user would, times the start to the document window, reads ooLocale/UILocale/SymbolStyle, takes screenshots and closes cleanly (`Desktop.terminate`). |
| `window-shot.ps1` | Window-only screenshots: a screen copy of each HST/Office window. Every 4×4 block whose visible window belongs to another process, scanned before and after the copy, is blacked out, and the notification corner is always blacked out. PrintWindow is not used because it cannot render the Skia/GPU canvas. |
| `make-vba-corpus.py`, `vba_corpus_*.py` | Synthetic corpus: 13 generated .xlsm/.docm plus 10 variants the reference suite saved itself (.xls, .doc, and Office-written .xlsm/.docm). |
| `vba-reference-run.ps1` | Reference suite through COM, `Application.Run`. Automation security is left at the COM default and no setting is changed. |
| `vba_hst_run.py` | HST through UNO, private profile, `--visible` for user-equivalent results. |
| `vba_compare.py`, `collect-results.py` | Check-by-check comparison table; `results.json` in the r1auto shape. |

Also changed: `tests/runtime/vba-corpus/vba_project_writer.py` now writes document modules (ThisWorkbook, Sheet1, ThisDocument). Word refuses a project without ThisDocument (error 5981). Docs: a section in `docs/r1-auto.md`.

Lessons that shaped the harness:
1. On HST4, COM `Excel.Application` and `Word.Application` resolve to **WPS Office**, which the user installed per user. It overrides the Microsoft CLSIDs in the 64-bit HKCU class view, so my first "reference" results were really WPS 12.1. The driver now runs from 32-bit PowerShell, which reads the WOW6432Node registration, and aborts unless `Application.Path` is under `\Microsoft Office\`. A foreign server is released without Quit, because it may be the user's own running WPS.
2. Excel/Word COM in session 0 cannot open or save files, so the reference run uses the console session.
3. Headless HST is **not** representative for VBA. Workbook_Open, Auto_Open, Worksheet_Change and `Names.Add` all fail headless but work in the normal UI, so the authoritative run is `--visible`.

## 2. RC1 on the two PCs

Artifacts are in `/tmp/claude-0/-home-office/9b7a3a59-b584-43cf-95a7-4b248497ec7a/scratchpad/realwin/<host>/`: `results.json`, `install.json`, `state-*.json`, `hst4-rc1/<app>/*.png|probe.json`, and `hst4-rc1/first-after-upgrade/probe.json`.

| Item | HST4 (upgrade 1.0.0 → 1.0.1) | HST5 (fresh) |
|---|---|---|
| RW1 install | PASS: exit 0, 66 s. 1.0.0.1 `{368348EC…}` replaced by 1.0.1.10000 `{80DD8759…}`. | **FAIL**: exit 1603, 52 s, rolled back (no files, no registration, nothing in the GAC). |
| RW2 profile kept | PASS: same `%APPDATA%\HSTOffice\4\user\registrymodifications.xcu`, 539 items before and 543 after. UILocale and SymbolStyle unset before and after, so nothing was reset. | n/a |
| RW3 vi UI | PASS: ooLocale=vi, UILocale=vi ("Không tên 1 — HST Writer/Sheets/Slides", Vietnamese ribbon). 1.0.0 on the same profile was English. | not run |
| RW4 Cổ điển icons | PASS: SymbolStyle `auto` = Cổ điển. | not run |
| RW5 start-up timing (to the document window) | First start after the upgrade 10.8 s (Writer, first window at 2.0 s). Warm starts: Writer 1.8–2.1 s, Sheets 1.5–1.7 s, Slides 1.6–1.7 s. 13 clean closes. | not run |
| RW6 screenshots (100 %, 96 dpi) | Writer, Sheets, Slides, plus the Slides "Lựa chọn mẫu" dialog. | none |

HST5 cause: Smart App Control is on (`CI\Policy VerifiedAndReputablePolicyState=1`). Code Integrity events 3077/3033 show msiexec blocked from loading the unsigned custom-action DLLs (`Windows\Installer\MSI*.tmp`, logged as 1157 and ignored) and then the unsigned GAC assembly `policy.1.0.cli_cppuhelper.dll`. Fusion returned hr 0x800711C7 (Windows error 4551), so InstallFinalize returned 3. Even if installed, SAC would block unsigned soffice.exe and its DLLs. What's needed: Authenticode-sign every PE in the MSI, including the Binary-table custom-action DLLs and the CLI assemblies, plus the MSI itself, with a trusted CA. Optionally also drop the CLI-UNO GAC assemblies. I did not change SAC: it is a Windows setting, and it cannot be turned back on without a reset.

Other observations on HST4 (not RC1 blockers):
- **Defender Controlled Folder Access** is on. Every soffice.bin start (1.0.0 and 1.0.1, even headless) tries to write to `%USERPROFILE%\Documents` and is blocked, so the user sees a "Unauthorized changes blocked" toast on every start. 1.0.2: find the write and avoid it.
- `Desktop.terminate()` is vetoed for about 2 s after the document window appears. This is not user-visible. Early in the run my harness closed that fast, fell back to taskkill, and that is what left HST's "bị đóng đột ngột" (closed unexpectedly) prompt. With a realistic 10 s delay every close is clean. **The prompt was a harness artifact, not a crash.**
- The owner's own PowerShell window (open since 19:54, always on top) covers part of the screen. The screenshots show it as a black block; I did not touch it.

## 3. RC1 crash: OpenCL first use (fixed on the branch, RC1 blocker)

- **Evidence**: 4 WER APPCRASH events for soffice.bin 1.0.1.10000, all the same bucket 1649460677314183863 (KERNELBASE.dll, code 0x0, offset 0x6567c), plus a fifth reproduction that died without a WER entry.
- **When it happens**: always at the first .xlsm with formulas loaded into a visible office on a new profile. The crash follows the first load, whichever file it is. `opencl_devices.log` is written at that moment and the profile records `SelectedOpenCLDeviceIdentifier = NVIDIA Corporation 456.71`.
- **Why it happens only once**: LibreOffice's OpenCL crash zone then disables OpenCL for that profile.
- **Why it was hidden**: the headless runs (session 0, no GPU) and the user's own profile never crashed.
- **A/B test**: two fresh profiles, same file, same UNO load. With UseOpenCL at the default the office died; with the profile pre-seeded with UseOpenCL=false the file loaded.
- **Fix** (commit bf8efca): `extensions/hst-vietnamese-tools/StartupDefaults.xcu` sets `org.openoffice.Office.Common/Misc/UseOpenCL=false`. This is the same extension-layer default already used for `PerformFileExtCheck`, and a user or administrator value still wins. Cost: no GPU acceleration for very large sheets.
- **Not verified**: delivery through the bundled extension on an installed build. That needs a rebuild, or `r1-auto-windows.yml -f overlay_extension=true`. Overwriting installed files on the owner's PC was not acceptable.
- Probably also present in 1.0.0, since the upstream default is true.

## 4. VBA comparison

The corpus covers ranges and cells, formulas, WorksheetFunction/Evaluate, loops, arrays, Collection, Dictionary, classes and UDTs, strings, dates, Format, error handling, sheets, named ranges, document properties, Workbook_Open/Auto_Open/Worksheet_Change, Word text/Find/Replace/tables/bookmarks/headers/variables/Document_Open/AutoOpen, and Vietnamese text (ChrW-built, plus one cp1258-literal file). Every macro returns `key=value` lines, which the macros also write into cells and the document as part of the checks. UserForms are **not covered**: generating an Office-valid form without "Trust access to the VBA project", which is a Trust Center change, was not possible tonight.

History on the same corpus: HST 1.0.0 headless matched 126 checks; RC1 headless matches 171. Word Find/Replace, Words, Sentences and Variables improved most. The final corpus (with compile-breaking lines moved to their own file), run visibly in RC1, matches 816 of 1011. The full table (one row per difference, deduplicated across file variants) is in the Appendix. Raw files: `…/realwin/hst4/vba2/{reference-2.json, hst-rc1-visible-final.json, compare-final.md}`.

### Fixed on the branch (LibreOffice patches; regression cases pass in real Excel and fail in RC1)

| Incompatibility | Patch | Class |
|---|---|---|
| `Next j, i` was a syntax error, so the whole module failed to compile. | `hst-vba-compile-gaps-4.patch` | 1.0.2 |
| Literal `1 / 0`, `5 \ 0` and `5 Mod 0` were compile errors (the whole module failed); VBA raises runtime error 11. | `hst-vba-compile-gaps-4.patch` | 1.0.2 |
| `Worksheet.Copy` named the copy "Name_2", so `Worksheets("Name (2)")` raised error 9. Renaming to a taken name was silently ignored; Excel raises 1004. | `hst-vba-sheet-names.patch` | 1.0.2 |
| `Format(d,"yyyy-mm-dd hh:nn:ss")` gave **"…09:Tue:03"** (nn read as the weekday). Also `"q"` gave "Q1", `"@@@@"` gave "abababab" and `Format(Null)` gave "null". | `hst-vba-format-codes.patch` | 1.0.2 (wrong timestamps in output, but no crash) |

Verification:
- Every changed file passes a g++ `-fsyntax-only` check against the build tree's headers.
- The formatter's `NN` vs `MM` behaviour was confirmed on the local build.
- Fresh-apply with the three lines appended: 0 (OK); the output directory was deleted.
- Regression cases are in `tests/runtime/vba-corpus/regression_reference_suite.py` (compile-3, sheet-names, format-codes).
- **No binary was built**: the shared upstream tree must not be rebuilt by this task.

**Lines to append to `patches/libreoffice/series`** (I did not edit it):
```
hst-vba-compile-gaps-4.patch
hst-vba-sheet-names.patch
hst-vba-format-codes.patch
```

### Open incompatibilities (proved, not fixed tonight), proposed 1.0.2

| Area | Reference → HST RC1 | Note |
|---|---|---|
| Error cell value | `=1/0`: `.Value` is `<Error 2007>`, `IsError` True → HST gives `Double:0`, `IsError` False. `Application.VLookup` miss → not an error value. `WorksheetFunction.VLookup` miss: ERR1004 → silently Empty. | Macros compute with 0 instead of handling the error. Highest-value next fix (sc vbarange). |
| Word Style | `Paragraph.Style` returns a style object without a default value (Word: "Heading 1"); `.Style = "Normal"` raises ERR1. | After `v = …Style`, every later Let into `v` raises ERR1. That cascade causes about 20 of the WdText "errors"; run line by line, Selection, Bookmarks, Tables, Headers and PageSetup work. |
| Word document end | `Content.Text`, Characters and End are 1 shorter; the last paragraph lacks `\r`. Sentences 2 vs 4, Words 16 vs 17. | Macros that strip the trailing mark lose a real character. |
| Word Document_Open | Office-saved .docm/.doc: Document_Open fires in Word, not in HST (loaded through UNO). AutoOpen does fire in HST. | Needs a check of the UI path with the macro prompt. |
| Names | `Range.Name = "x"` ERR91, `Evaluate("TyLe")` (a named constant) ERR1, sheet-local names show without the "Sheet1!" prefix. | Names.Add / RefersTo / Delete work. |
| Custom document property | `CustomDocumentProperties.Add …Type:=1` (number) is not added. | Type 4 (text) works. |
| Union | `Union(A1, C1:D2).Cells.Count`: 5 → 1. | |
| Language | `Replace(…, , , vbTextCompare)` ignores the compare argument. `Err.Raise vbObjectError + 513` reports 513. `FormatCurrency` is missing (ERR35). `TimeSerial(25,0,0)` ERR5. `CDate("15/03/2024")` ERR13 (VBA falls back to d/m). `Timer` returns Date (VBA: Single). | |
| Types only | Collection.Count, DateDiff, `^` and Long arrays after ReDim return Integer or Double where VBA returns Long or Double. | Matters only to TypeName/VarType checks. |

Not HST defects:
- **Locale or UI language**: `Format(…,"Currency"/"Short Date")`, FormatNumber separators (HST formats with vi-VN), `Yes/No` gives "Có/Sai", date `NumberFormat` strings, and the column width 19.99 vs 20.
- **Grid size of .xls**: 1048576 vs 65536 rows.
- **Reference-only behaviour where HST is better**: StrConv(vbProperCase) on Vietnamese (Excel gives "Nguy?n"), the ANSI file round-trip of Vietnamese text, and the cp1258 literal file (Excel on code page 1252 decodes "Hà Nội" as 7 characters, HST correctly).
- **Automation artefacts**: Word does not run AutoOpen under COM; `ActiveWorkbook Is ThisWorkbook` is False when the macro is called over UNO.

## 5. r1auto items

The r1auto runner as such was not run on these PCs. It changes display scaling (`scaling.configure`), installs the MSI through its own UI path, grabs the full desktop for its pixel measurements, and needs a tooling Python with numpy/Pillow/pikepdf. Each of those conflicts with the rules for real work machines, or would have needed an embeddable Python set-up I prioritised below the coordinator's RC1 order. Covered instead:
- W1-like: default install and upgrade.
- W2-like: version and UI language.
- W4-like: Writer/Sheets/Slides start and close, three times each.
- Window screenshots for owner review.

Not covered: W3/W16 (they change default-app associations), W5–W11 (keyboard and mouse input), W12/W13/W15 (PDF and print), and W14 (signing, skipped by owner decision).

## 6. Tests

- `python3 -m unittest discover -s tests/unit -p 'test_*.py'`: 1189 tests, 1 failure, which is `test_patch_series_complete`. It names exactly the new patches and goes green when the three series lines are appended. `test_realwin_vba.py` (12 tests) and `test_vba*.py` pass.
- `scripts/check-workflows.py`: ok (20 workflows).
- Fresh-apply: 0.

## Machine hygiene

- All work stayed under `C:\hst-test` (37 MB on HST4, 231 MB on HST5) and `D:\hst-test` on HST4 (238 MB, the MSI). HST4 has 15.9 GB free on C:.
- No scheduled tasks or harness processes remain. Office processes I started were stopped. No settings were changed. Only synthetic documents were used, and nothing from the PCs was uploaded anywhere.
- Before I added the console guard, my first "reference" run created COM objects that attached to the user's already-running WPS (wps.exe since 18:20). Quit was called on them; the user's WPS processes stayed alive. The documents it opened were my synthetic test files.

Status: DONE_WITH_CONCERNS
Summary: RC1 upgrades cleanly on HST4. The profile is kept, the UI is Vietnamese with Cổ điển icons, warm starts take about 2 s, and window-only screenshots and results.json were collected. The fresh install on HST5 fails because Smart App Control blocks the unsigned MSI. A real RC1 crash (OpenCL first use on an old NVIDIA driver) was found and fixed on test/real-windows by defaulting UseOpenCL to false. The VBA comparison against real Office 2021 found concrete gaps; 4 are fixed as patches (1.0.2) and the rest are classified.
Concerns/Blockers:
- Windows publishing needs signed binaries and a signed MSI: an unsigned build cannot be installed or run on PCs with Smart App Control (HST5).
- The OpenCL fix still has to reach a built package (rebuild, or the overlay CI run) and be re-verified on HST4 with a fresh profile.
- The VBA patches are verified by syntax check, fresh-apply and Excel-validated regression cases, not by a build. The coordinator must append the 3 series lines, and CI must build and run `check-vba-corpus-regression.py`.
- r1auto's own items were not run on the PCs (they conflict with the machine rules), and UserForms were not covered.

Unresolved questions:
1. Ship UseOpenCL=false for 1.0.1 (my recommendation), or blacklist only old NVIDIA drivers?
2. Should HST5 be re-tested tomorrow with the signed MSI from the USB token? Its SAC stays on.
3. Should the error-cell `.Value` fix and the Word Style default value go into 1.0.2 first? They have the widest macro impact.

## Appendix: every VBA difference in RC1 (visible), one row per (function, check)

| Function | Check | Reference | HST RC1 | Kind | Files |
|---|---|---|---|---|---|
| WdEvents | documentOpen | doc-open | ERR1 | hst-error | 2: wd-events, wd-events-office |
| WdEvents | autoOpen | ERR5825 | auto-open | reference-error | 3: wd-events, wd-events-office |
| WdEvents | order | D |  | mismatch | 2: wd-events, wd-events-office |
| WdEvents | documentOpen | ERR5825 | ERR1 | error-differs | 1: wd-events |
| WdFind | paragraphsAfter | Long:4 | Long:3 | mismatch | 3: wd-find, wd-find-office |
| WdFind | formattedBold | Long:-1 | Integer:0 | mismatch | 3: wd-find, wd-find-office |
| WdFind | selectionFind | paragraph@43 | paragraph@40 | mismatch | 3: wd-find, wd-find-office |
| LangLoops | redimKeep | Long:14 | Double:14 | mismatch | 4: wd-language, xl-language, xl-language-office |
| LangLoops | collCount | Long:3 | Integer:3 | mismatch | 4: wd-language, xl-language, xl-language-office |
| LangLoops | collAfterRemove | Long:2 | Integer:2 | mismatch | 4: wd-language, xl-language, xl-language-office |
| LangLoops | power | Double:1024 | Integer:1024 | mismatch | 4: wd-language, xl-language, xl-language-office |
| LangLoops | errRaise | ERR-2147220991 | ERR513 | hst-error | 4: wd-language, xl-language, xl-language-office |
| LangStrings | replaceText | xx | AbAB | mismatch | 4: wd-language, xl-language, xl-language-office |
| LangDates | dateDiffD | Long:74 | Double:74 | mismatch | 4: wd-language, xl-language, xl-language-office |
| LangDates | dateDiffM | Long:1 | Double:1 | mismatch | 4: wd-language, xl-language, xl-language-office |
| LangDates | dateDiffWw | Long:10 | Double:10 | mismatch | 4: wd-language, xl-language, xl-language-office |
| LangDates | dateDiffYyyy | Long:1 | Double:1 | mismatch | 4: wd-language, xl-language, xl-language-office |
| LangDates | timeSerial | Date:1899-12-31 1:0:0 | ERR5 | hst-error | 4: wd-language, xl-language, xl-language-office |
| LangDates | cdateDmy | Date:2024-3-15 0:0:0 | ERR13 | hst-error | 4: wd-language, xl-language, xl-language-office |
| LangDates | timerType | Single | Date | mismatch | 4: wd-language, xl-language, xl-language-office |
| LangFormat | currency | $1,234.50 | 1,234.50 $ | mismatch | 4: wd-language, xl-language, xl-language-office |
| LangFormat | yesNo | YesFalse | CóSai | mismatch | 4: wd-language, xl-language, xl-language-office |
| LangFormat | at |   ab | abababab | mismatch | 4: wd-language, xl-language, xl-language-office |
| LangFormat | iso | 2024-03-05 09:07:03 | 2024-03-05 09:Tue:03 | mismatch | 4: wd-language, xl-language, xl-language-office |
| LangFormat | shortDate | 3/5/2024 | 3/5/24 | mismatch | 4: wd-language, xl-language, xl-language-office |
| LangFormat | formatNumber | 1,234.50 | 1.234,50 | mismatch | 4: wd-language, xl-language, xl-language-office |
| LangFormat | formatPercent | 12.3% | 12,3% | mismatch | 4: wd-language, xl-language, xl-language-office |
| LangFormat | formatCurrency | $1,234.50 | ERR35 | hst-error | 4: wd-language, xl-language, xl-language-office |
| LangFormat | formatDateTime | 3/5/2024\|9:07:03 AM | 03/05/2024\|09:07:03 | mismatch | 4: wd-language, xl-language, xl-language-office |
| LangFormat | quarter | 1 | Q1 | mismatch | 4: wd-language, xl-language, xl-language-office |
| LangFormat | nullFormat |  | null | mismatch | 4: wd-language, xl-language, xl-language-office |
| LangVietnamese | proper | Nguy?n Van An | Nguyễn Văn An | mismatch | 4: wd-language, xl-language, xl-language-office |
| LangVietnamese | ansiChr | Ð,208 | Ð,272 | mismatch | 4: wd-language, xl-language, xl-language-office |
| LangVietnamese | fileRoundTrip | False\|15\|café | True\|15\|café | mismatch | 4: wd-language, xl-language, xl-language-office |
| WdProps | variableCount | Long:1 | Long:2 | mismatch | 1: wd-props |
| WdProps | variableMissing | ERR5825 | ERR1 | error-differs | 1: wd-props |
| WdProps | variableSet | ok | ERR1 | hst-error | 1: wd-props |
| WdText | contentLen | Long:73 | Long:72 | mismatch | 1: wd-text |
| WdText | words | Long:17 | Long:16 | mismatch | 1: wd-text |
| WdText | characters | Long:73 | Long:72 | mismatch | 1: wd-text |
| WdText | sentences | Long:4 | Long:2 | mismatch | 1: wd-text |
| WdText | rangeEnd | Long:73 | Long:72 | mismatch | 1: wd-text |
| WdText | lastParagraph | Last line\r | Last line | mismatch | 1: wd-text |
| WdText | afterInsert | Last line Them\r | Last line Them | mismatch | 1: wd-text |
| WdText | boldRead | Long:-1 | Integer:-1 | mismatch | 1: wd-text |
| WdText | mixedBold | Long:9999999 | Integer:0 | mismatch | 1: wd-text |
| WdText | headingName | Heading 1 | ERR1 | hst-error | 1: wd-text |
| WdText | styleByName | ok | ERR1 | hst-error | 1: wd-text |
| WdText | styleByNameRead | Normal | <Object XStyle> | mismatch | 1: wd-text |
| WdText | selectionStart | Long:1 | ERR1 | hst-error | 1: wd-text |
| WdText | afterTypeText | X>>  | ERR1 | hst-error | 1: wd-text |
| WdText | bookmarkExists | True | ERR1 | hst-error | 1: wd-text |
| WdText | bookmarkText | X>> H | ERR1 | hst-error | 1: wd-text |
| WdText | bookmarkCount | Long:1 | ERR1 | hst-error | 1: wd-text |
| WdText | tables | Long:1 | ERR1 | hst-error | 1: wd-text |
| WdText | cellText | Số\r\a | ERR1 | hst-error | 1: wd-text |
| WdText | tableShape | 2,3 | ERR1 | hst-error | 1: wd-text |
| WdText | headerText | Dau trang\r | ERR1 | hst-error | 1: wd-text |
| WdText | marginRead | Single:56.7 | ERR1 | hst-error | 1: wd-text |
| WdText | orientation | Long:0 | ERR1 | hst-error | 1: wd-text |
| WdText | nameExt | .docm | ERR1 | hst-error | 1: wd-text |
| WdText | fullNameHasPath | True | ERR1 | hst-error | 1: wd-text |
| WdText | vnReadBack | True | ERR1 | hst-error | 1: wd-text |
| WdText | vnLastChars | Integer:117 | ERR1 | hst-error | 1: wd-text |
| CompileNextTwo | * | ok | timeout after 45s | call-failed | 1: xl-compile |
| CompileDivZero | * | ok | not run | call-failed | 1: xl-compile |
| XlFormulas | dateFn | Date:2024-2-1 0:0:0 | Double:45323 | mismatch | 1: xl-formulas |
| XlFormulas | errorValue | <Error 2007> | Double:0 | mismatch | 1: xl-formulas |
| XlFormulas | isError | True | False | mismatch | 1: xl-formulas |
| XlFormulas | wfVlookupMissing | ERR1004 | <Empty> | reference-error | 1: xl-formulas |
| XlFormulas | appVlookupMissing | True | False | mismatch | 1: xl-formulas |
| XlNames | evaluateConst | Double:.1 | ERR1 | hst-error | 1: xl-names |
| XlNames | rangeName | ok | ERR91 | hst-error | 1: xl-names |
| XlNames | rangeNameRef | =Sheet1!$C$1:$C$2 | ERR9 | hst-error | 1: xl-names |
| XlNames | localName | Sheet1!Rieng | Rieng | mismatch | 1: xl-names |
| XlNames | count | Long:4 | Long:1 | mismatch | 1: xl-names |
| XlNames | missing | ERR1004 | ERR9 | error-differs | 1: xl-names |
| XlNames | delete | ok | ERR9 | hst-error | 1: xl-names |
| XlNames | countAfter | Long:1 | Long:0 | mismatch | 1: xl-names |
| XlProps | customNumber | Long:13 | ERR9 | hst-error | 1: xl-props |
| XlProps | customCount | Long:2 | Long:1 | mismatch | 1: xl-props |
| XlProps | customType | Long:4 | Integer:4 | mismatch | 1: xl-props |
| XlProps | customCountAfter | Long:1 | Long:0 | mismatch | 1: xl-props |
| XlProps | missing | ERR5 | ERR9 | error-differs | 1: xl-props |
| XlRanges | addressExternal | '[xl-ranges.xls]Sheet1'!$B$2 | [xl-ranges.xls]Sheet1!$B$2 | mismatch | 1: xl-ranges |
| XlRanges | endRight | Long:256 | Long:16384 | mismatch | 1: xl-ranges |
| XlRanges | rowsCols | 65536,256 | 1048576,16384 | mismatch | 1: xl-ranges |
| XlRanges | dateNumberFormat | m/d/yyyy | MM/DD/YY | mismatch | 2: xl-ranges |
| XlRanges | blanks | ERR1004 | Long:2 | reference-error | 2: xl-ranges |
| XlRanges | union | 2,5 | 2,1 | mismatch | 2: xl-ranges |
| XlRanges | widthRead | Double:20 | Double:19.99 | mismatch | 2: xl-ranges |
| XlRanges | addressExternal | '[xl-ranges.xlsm]Sheet1'!$B$2 | [xl-ranges.xlsm]Sheet1!$B$2 | mismatch | 1: xl-ranges |
| XlSheets | index | Long:2 | Integer:2 | mismatch | 1: xl-sheets |
| XlSheets | renameDup | ERR1004 | ok | reference-error | 1: xl-sheets |
| XlSheets | copyName | Bao cao (2) | Bao cao_2 | mismatch | 1: xl-sheets |
| XlSheets | deleteCopy | ok | ERR9 | hst-error | 1: xl-sheets |
| XlSheets | countAfterDelete | Long:2 | Long:3 | mismatch | 1: xl-sheets |
| XlSheets | forEachNames | Sheet1;Bao cao; | Sheet1;Bao cao_2;Bao cao; | mismatch | 1: xl-sheets |
| XlSheets | activeIsThis | True | False | mismatch | 1: xl-sheets |
| XlSheets | finalCount | Long:1 | Long:2 | mismatch | 1: xl-sheets |
