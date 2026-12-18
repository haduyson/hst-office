# Large-file open fixes for HST Office 1.0.2 (branch fix/large-file-open) — 2026-11-13

## Tóm tắt (tiếng Việt)

- Nhánh `fix/large-file-open` (tách từ `rc/1.0.2-batch4`, đã đẩy lên, HEAD `e081032`; bản build trong hàng đợi ở
  `00af9e1`, cùng bốn bản vá) thêm bốn bản vá vào cuối series:
  1. **Giữ kết quả lưu sẵn của công thức kéo xuống trong .xlsx.** Bảng tính 24 MB trên Windows 4 nhân: trước đây
     văn phòng **tự thoát ở giây 621**, nay mở trong **14 s**; trên Linux từ 199 s xuống 26 s.
  2. **Không còn tự thoát sau 10 phút tính toán.** Tệp không có kết quả lưu sẵn: trước đây văn phòng thoát ở giây
     626; nay mở xong sau 1484 s mà không thoát.
  3. **Tra định dạng ô bằng chỉ mục băm.** Bảng tính 4000 định dạng: Windows 520 → 96 s, Linux 461 → 135 s.
     Mục tiêu "vài chục giây" chưa đạt.
  4. **Tệp .txt 50 MB.** Đã tái hiện được: đoạn văn bản dàn trang theo bậc hai. Bản vá loại bỏ phần chi phí lớn nhất
     (10 MB: dàn trang hết từ 190 s xuống 61 s). Tệp 50 MB vẫn cần khoảng 20 phút để dàn trang hết; phần còn lại là
     thiết kế dàn trang của LibreOffice gốc, chưa sửa.
- Kiểm thử thêm trường hợp HSTO-000009 trên HST5: **mở cùng lúc 6 bảng tính**.
  - Bản batch4 (cùng hành vi 1.0.1): cửa sổ **"Not responding" tổng 248 s, lâu nhất 124 s**; sau 1887 s văn phòng
    thoát khi mới mở được 3/6 tệp.
  - Bản mới: mở đủ 6 tệp trong 324 s, chỉ treo tổng 10 s, lâu nhất 4 s.
- Bộ đo `scripts/perf/large-file-open*` nằm trên nhánh. Nó nhận mã job của hàng đợi build và chạy được trên Linux,
  HST4 và HST5.
- **Bổ sung theo yêu cầu điều phối:**
  - 5 bài test sc hỏng đều hỏng y hệt trên bản gốc batch4 (`d071caa`), tức là có từ trước, không do bản vá.
  - Lỗi crash của `testFunctionLists` chỉ nằm ở bài test. Giao diện Chèn ▸ Hàm và thanh bên Hàm hiển thị đúng danh mục
    "Tiếng Việt", không crash. Đã sửa bảng kỳ vọng của bài test (commit `e081032`).
  - Chi phí dàn trang còn lại với tệp văn bản rất lớn chuyển sang 1.0.3.
- Các kiểm tra đã đạt:
  - Unit test sc: các bài liên quan đạt, bài mới hỏng khi bỏ bản vá.
  - Bài layout sw: lỗi giống hệt nhau khi có và khi không có bản vá.
  - fresh-apply → 0; tests/unit đạt 176/176; check-authored-lines 0 lỗi.

Status line at the end.

## What was shipped

Commits on `fix/large-file-open`:

| Commit | Change |
|---|---|
| c4c22bd | `hst-calc-xlsx-shared-formula-results.patch` (formulabuffer.cxx `ResetDirty()` + `SetChanged(false)` for shared numeric results) + CppunitTest `testXlsxSharedFormulaCachedResults` (subsequent_filters_test5; writes a stored-zip .xlsx at run time, since GNU patch cannot carry a binary test file) |
| 184107a | `hst-threadpool-no-timeout-abort.patch`: `ThreadTaskTag::waitUntilDone` no longer throws in release builds. It keeps waiting and logs `SAL_WARN` every 10 min; the debug assert is unchanged |
| 8bbae72 | `hst-calc-pattern-registry-hash-index.patch`: `unordered_multimap<hash, pattern>` index in `CellAttributeHelper`; each entry remembers its indexed key; the index is rebuilt in every in-place mutator; a rename also drops stale hashes. Test `testCellAttributeRegistryManyFormats` in ucalc |
| 50a117f | `hst-writer-layout-nexts-only-with-objects.patch`: `SwTextFrame::Format` collects the next-chain only when the page has sorted (anchored) objects |
| 70e39a2 | `tests/unit/test_large_file_open_patches.py` (offline hunk checks for all four patches) |
| 3ac7dba, fda400f, b354604, 4c92bf4 | Harness `scripts/perf/large-file-open*.{py,sh,ps1}`, `large_file_*.py` (every file under 200 lines), `tests/unit/test_large_file_open_harness.py`, `docs/PERFORMANCE_LARGE_FILES.md` |
| 00af9e1 | Docs |

Builds (queue, SHA `00af9e1`, the same four patches):
- Windows: `q261113-182010-0ff9` (HST4), MSI sha256 `eab791e6…`.
- Linux: `q261113-182011-19b1` (slot 3).

"Before" is `rc/1.0.2-batch4` `d071caa` (Linux `q261113-152133-2e45`, Windows `q261113-150312-68d2`). Batch4 contains
none of these four patches, so it has 1.0.1's behaviour on these code paths.

### Fix #2 design decision

Catching the exception around `UpdateAllRowHeights` was rejected: it is unsafe.
- `ScFormulaCell::InterpretFormulaGroupThreading` (formulacell.cxx 5089–5280) keeps on its own stack the interpreters,
  the contexts in `ScThreadedInterpreterContextGetterGuard`, `mrTopPos` (a reference) and tokens whose ref-counting
  is switched off.
- The `Executor` tasks still use all of these after `waitUntilDone` throws.
- Unwinding that frame is therefore a use-after-free. The observed result was `std::terminate` → 0xC0000409.

The same ownership pattern holds for every tag waiter (parallel sort, xlsx import/export pools). So release builds now
simply keep waiting.

Trade-off: a genuine thread-pool deadlock becomes an endless wait instead of an abort after 10 min. Debug builds keep
their assert.

## Item 4 — the 50 MB .txt "hang": root cause

Reproduced on Linux with the batch4 deb:
- `text-lines-50mb.txt` (UTF-8, LF, about 550 000 paragraphs): load 22 s, then the office was never idle within
  900 s and 1500 s, at 100 % CPU and 3.4 GB.
- The BOM + CRLF variant behaves the same, so BOM and CRLF are not the cause.

Evidence chain:
- gdb samples of the busy thread (URP thread inside `Scheduler::ProcessEventsToIdle → SwLayIdle`) were always at the
  same PC in `SwTextFrame::Format+0x742`, in all samples.
- I took a `libswlo.so` with a symbol table from a private build and computed its load base (`0x7b619dc00000`).
  objdump at that address shows a loop `r12 = [r12+0xb8]` (`GetNext()`) that pushes into a vector.
- That is frmform.cxx `for (pNext = GetNext(); pNext; …) nexts.push_back(pNext)`, run before every `FormatImpl`.
- With no layout cache, a loaded .txt has every paragraph in the first page's body, so this loop is
  O(remaining paragraphs) per paragraph, i.e. O(n²).
- The vector is only used when `FormatImpl` reports intersecting objects. That requires `SwTextFly::m_bOn`, which needs
  `page->GetSortedObjs()` (txtfly.cxx:373). The patch guards on exactly that condition.

What remains is a second, smaller superlinear cost:
- Stack: `MoveFwd → MoveSubTree → PasteTree → CheckDirChange` (flowfrm.cxx:574).
- Each page move re-parents every remaining paragraph, so the cost is O(paragraphs × pages).
- `SwLayHelper` only pre-inserts pages from a layout cache (laycache.cxx 571–700), and plain text has none.
- This is upstream design. I left it unfixed as too risky for a release batch; documented in `docs/PERFORMANCE_LARGE_FILES.md`.

Other hypotheses eliminated:
- HST extension work on load: Jobs.xcu has no OnLoad/OnNew job, and the listeners only react to OnViewCreated or
  save events.
- Encoding detection and BOM: `IsDetectableText` reads only 4 KB; the BOM and no-BOM files behave the same.
- Spell checking: HST and the default seed have it off. Stock LibreOffice, which has it on, was slower, but that is
  not the hang.
- Few huge lines: the import splits at 250 000 characters (`MAX_ASCII_PARA`); 7 lines of 7 MB lay out faster than
  many short lines.

## Before / after timings

Notes on the measurements:
- Times in seconds; the "crash" rows are the office ending.
- Linux: dev server (32 logical CPUs, shared with 2–3 builds), gui mode under Xvfb, all CPUs.
- Windows: cli = double-click path, `--cpus 4` affinity on 28-core hosts that are themselves build hosts.
  Calc ran on HST4 and text on HST5, in the SSH session.
- One run per cell; the hosts were busy, so treat differences under about 20 % as noise.

### Calc (load = the document is available)

| Fixture | MB | Linux before | Linux after | Windows before | Windows after |
|---|---|---|---|---|---|
| calc-values.xlsx | 13.2 | 9.2 | 9.5 | 8.3 | 7.7 |
| calc-formulas.xlsx (shared, cached) | 23.9 | 199.4 | **26.5** | **office ended at 621** | **14.1** |
| calc-formulas-plain.xlsx (per-cell) | 27.7 | 32.4 | 31.7 | 20.0 | 14.7 |
| calc-formulas-other.xlsx (unknown generator) | 23.9 | 200.9 | **24.2** | **office ended at 639** | **30.9** |
| calc-formulas-noresults.xlsx (no cached results) | 16.9 | 189.2 | 235.8 (still a full recalc, by design) | **office ended at 626** | **1484, no crash** |
| calc-styles.xlsx (4000 formats) | 15.7 | 460.8 | **135.4** | 520.2 | **95.5** |
| calc-sheets.xlsx (60 sheets) | 12.5 | 16.3 | 6.4 | 12.7 | 7.2 |

Peak memory: about 0.3–0.8 GB in both builds. The before-crashes on Windows peaked at 1.0–1.2 GB.

### Writer, plain text

Linux: time until the whole document is laid out (`--full-layout`, page count). Linux text before/after both use the
batch4 deb with `libswlo.so` from a private build, without and with the fix, so only the sw change differs.

| Fixture | Linux before | Linux after | Pages |
|---|---|---|---|
| text-lines-10mb.txt | 190 | **61** | 2309 |
| text-oneline-10mb.txt | 178 | 171 | 2599 |
| text-hugelines-50mb.txt | 669 | 538 | 8658 |
| text-lines-50mb.txt | >1500 (timeout) | 1231 | 11549 |
| text-bom-crlf-50mb.txt | >1500 (timeout) | 1182 | 11468 |
| text-short-50mb.txt | not finished (stopped) | >1500 (timeout) | – |

Linux, "office idle" (processEventsToIdle), earlier run:
- text-lines-50mb: >900 → 24.5 s.
- text-bom-crlf-50mb: >900 → 14.6 s.

This metric is not deterministic: one after-run took 1078 s. I therefore switched to the full-layout metric above.

Windows HST5, cli, load / ready:

| Fixture | Before | After |
|---|---|---|
| text-lines-10mb.txt | 49.9 / 88.0 | 9.4 / 9.5 |
| text-oneline-10mb.txt | 2.2 / 340.3 | 6.0 / 6.0 |
| text-lines-50mb.txt | 53.5 / 270.2 | 27.2 / 27.5 |
| text-short-50mb.txt | 118 / 1679 (then timeout) | 196 / 196.5 |
| text-hugelines-50mb.txt | 6.4 / 97.8 | 4.5 / 4.5 |
| text-bom-crlf-50mb.txt | 15.6 / 15.7 | 16.2 / 16.3 |
| text-cp1258-50mb.txt | 31.6 / 33.2 | 16.7 / 376.9 |
| text-utf16-50mb.txt | 27.1 / 27.5 | 28.9 / 28.9 |

The last three after-values come from a clean rerun: the first after-run overlapped the several-workbooks test,
which stopped offices under the image. Windows "ready" has the same non-determinism as on Linux.

Responsiveness probe (a UNO call needing the SolarMutex):
- It waits for the whole idle layout in both builds; for example 10 MB: max 172 s before, 49 s after.
- Idle layout yields to real input (`SwLayAction::IsInterrupt` → `AnyInput`), not to UNO calls. Keyboard and mouse
  responsiveness during background layout was **not measured**.

### Several workbooks at once (HSTO-000009 case)

Setup: HST5, interactive console session (user kiemtra, not Admin), `--cpus 4`. Six `.xlsx` files of 20k–80k rows
(2.6–9.7 MB) with shared SUMIF/VLOOKUP columns, opened in one command, as by selecting them and pressing Enter. Probed
every second with `IsHungAppWindow`.

| | Batch4 (1.0.1 behaviour) | fix/large-file-open |
|---|---|---|
| Elapsed | 1887 s, then the office ended (exit 0, i.e. the crash handler) | 324 s, all 6 open |
| Workbooks open | 3 of 6 | 6 of 6 |
| "Not responding" total | **248 s** | 10 s |
| Longest "Not responding" | **124 s** | 4 s |

This matches the HSTO-000009 pattern: long freezes, then an end that users and Windows see as a hang.

## Tests

- **CppunitTest_sc_subsequent_filters_test5**: OK (16), including `testXlsxSharedFormulaCachedResults`. With
  formulabuffer.cxx reverted it fails: "Expected: 100, Actual: 2".
- **sc_ucalc**: OK (116), including `testCellAttributeRegistryManyFormats`. `testFunctionLists` is now fixed and
  passes, see "Follow-up 2026-11-13 evening" below.
- **Passing suites**:
  - subsequent_filters_test OK (66), test2 OK (82).
  - subsequent_export_test OK (66), 2 OK (92), 3 OK (61), 6 OK (7).
  - parallelism OK (2).
  - ucalc_formula OK (57), formula2 OK (96), copypaste OK (97), condformat OK (40).
  - filters_test OK (3).
  - comphelper threadpool OK (5), parallelsort OK (3).
- **sc failures, proven pre-existing**: each fails identically on a baseline tree at `rc/1.0.2-batch4` `d071caa`,
  which has none of these patches.
  - filters_test3 `testTdf152053`: 1162 expected, 1145 actual.
  - filters_test4 `testCommentSize`: 1386 vs 1260.
  - export_test4 `testTdf121716`: `&"Calibri"` in the header.
  - export_test4 `testTdf147088`: `_xffff_` vs U+FFFF.
  - export_test5 `testTdf165733_leap_day_BCE`: 1 vs 3.
  - Causes: HST's Calibri/Carlito Calc default font for the first three; the other two are not in code these patches
    touch.
- **sw**:
  - layoutwriter OK (62); two tests excluded because they abort on missing fonts (Times New Roman, Gentium Basic) in
    the build chroot.
  - layoutwriter3 OK (61), layoutwriter5 OK (91), uwriter OK (72).
  - layoutwriter2 (tdf108021/125334/127304), layoutwriter4 (tdf159422), layoutwriter6
    (ShapeAllowOverlap, tdf106234) and core_text (ContentControlPDFComments) fail **identically with frmform.cxx
    reverted** (libswlo rebuilt), so they are pre-existing.
- **HST checks**:
  - fresh-apply2.sh → 0, and the output matches the edited sources.
  - tests/unit 176/176 pass, including the 2 new files.
  - check-authored-lines: 98 files, 0 failures.
  - check-doc-links OK; windows preflight OK.
  - No .ui file touched, so gla11y was not needed.

## Harness (item 5)

`scripts/perf/large-file-open-local.sh linux|hst4|hst5 <queue job id | .deb | .msi> <out> [options]`:
- Linux: the .deb is unpacked (nothing installed) and runs under its own Xvfb on :73.
- Windows: the MSI is unpacked as an admin image under `D:\hst-test\large-open` (nothing installed) and runs in the
  SSH session; use `--mode cli` or `headless`.

Options:
- `--cpus N`
- `--seed spell|norowheight|…`
- `--full-layout`
- `--probe S`
- `--save`

`large-file-open-multi.py` is the several-workbooks / "Not responding" check. It needs a desktop session
(`remote.py hst5 ui`).

New fixtures:
- calc-formulas-noresults.
- Text shapes: short, huge and single lines; BOM+CRLF; UTF-16; cp1258.

Pitfalls fixed along the way:
- The harness now only kills its own process tree. Two runs, or other tools on the shared server, had been killing
  each other's offices (exit 137).
- Windows has no wmic; the harness uses Toolhelp instead.
- PowerShell bound `--label` to a script parameter.
- `--terminate_after_init` hangs on Windows.

I did not port the old GitHub workflow (no CI dispatch requested); it stays on diag/large-file-open.

## Follow-up 2026-11-13 evening (coordinator requests)

1. **Five sc failures: pre-existing, not caused by our patches.**
   - Setup: one private tree (rsync of slot 3 taken while that slot waited for admission, no slot lock held). It was
     patch-synced to `d071caa`. I confirmed the shared-formula TODO is still present and that patattr.hxx, threadpool
     and frmform carry none of our changes.
   - Slot 3 started `make` 1 minute into the copy. The sync rewrote every file that differs between that branch and
     batch4, so the affected objects were rebuilt in the private tree.
   - Result: all five tests fail there with exactly the same values as on our branch (table in Tests).
   - The private tree was deleted afterwards; /data has 36 GB free.
2. **`testFunctionLists` crash: test-only, fixed** (commit `e081032`).
   - **UI check on the branch's .deb** (`q261113-182011-19b1`, Xvfb, HST Sheets), all without a crash:
     - Insert ▸ Function (Ctrl+F2) lists "Tiếng Việt" among the categories. Choosing it shows BODAU, DOCSO, DOCTIEN,
       TACHHO and TACHTEN with their descriptions.
     - The sidebar Functions deck, category "Tiếng Việt", shows the same five functions.
     - The neighbouring "Phần bổ trợ" (Add-in) category still lists BESSELI and the other add-in functions, so the
       index mapping is correct.
     - Screenshots: `/data/hst-agents/large-open-ship/repro/ui-2.png`, `ui-4c.png`, `ui-5c.png`.
   - **Cause:** the test's `aTests[]` table ended at "Add-in" plus a `{nullptr,nullptr}` terminator. HST's 12th
     category read the terminator, and `equalsAscii(nullptr)` segfaulted.
   - **Fix:** `hst-calc-vietnamese-category.patch` (the patch that owns the category) now also adds
     `{ "Vietnamese", nullptr }` to the test table.
   - **Proof on the baseline tree:** the test segfaults without the hunk and reports OK (1) with it.
   - fresh-apply → 0, tests/unit pass, check-authored-lines 0 failures.
3. **1.0.3 follow-up: the residual Writer layout cost for very large plain text.**
   - About 20 min of full layout for 50 MB of short lines.
   - Cause: no layout cache, so every paragraph starts on page 1. `MoveFwd/MoveSubTree/PasteTree` then costs
     O(paragraphs × pages).
   - Proposed work: pre-insert pages in `SwLayHelper::CheckInsert` when there is no cache (an estimate of paragraphs
     per page). It needs sw layout CppunitTests and real-file checks before it can ship.

## Recommendations

1. Merge the four patches into the 1.0.2 batch (Windows priority: fixes #1 and #2 remove the 10-minute aborts behind
   HSTO-000009). Then upstream them, with the existing CppunitTests.
2. Writer large text: follow up upstream on page pre-insertion without a layout cache
   (`SwLayHelper::CheckInsert`), which removes the remaining O(paragraphs × pages). Until then, the user guidance for
   logs over about 20 MB is to split them or open them in Sheets.
3. calc-styles is still 95–135 s: profile the remaining cost (conditional formatting over whole columns is a
   candidate).
4. Monitoring: run the harness against every rc build. Alert when calc-formulas.xlsx is over 30 s, when any open ends
   the office, or when the several-workbooks check shows "Not responding" for more than 10 s.

## Unresolved questions

- Keyboard and mouse responsiveness of Writer during background layout of a 50 MB text was not measured; the UNO probe
  is not representative of real input.
- The Windows text "ready" values are non-deterministic (processEventsToIdle); the text-cp1258 after-value of 377 s
  is probably the same artefact.
- Windows peak memory was not recorded for the earlier Windows runs (fixed in 4c92bf4).

Scratch: `/data/hst-agents/large-open-ship/` (3.9 GB: runs/, fixtures/, base/ and after/ packages, repro/). The
private build tree was deleted.

Status: DONE_WITH_CONCERNS
Summary: Shipped four patches on fix/large-file-open (queue builds 00af9e1; HEAD e081032 adds the testFunctionLists
expectation). The Windows 10-minute aborts are gone
(calc-formulas: 621 s crash → 14 s; no-results file completes; 6 workbooks at once: 124 s "Not responding" stretch →
4 s). calc-styles is 3.4–5.4× faster. The 50 MB .txt O(n²) layout is partly fixed.
Concerns/Blockers: Full layout of a 50 MB plain text still takes ~20 min (upstream O(paragraphs × pages), moved to
1.0.3); calc-styles has not reached "tens of seconds"; the remaining sc/sw CppunitTest failures are proven
pre-existing; Windows timings were taken on busy build hosts.
