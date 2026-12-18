# Sheets "Chuyển thành số" (number stored as text) — implementation report

Branch `feat/sheets-convert-to-number` (latest commit a799b07 (ribbon button handed to the ribbon rework), earlier 4e2663e and eb03f52; first build of a7876fb stopped at the UI accessibility check, fixed in eb03f52 with three `button-no-label` lines in `solenv/sanitizers/ui/modules/scalc.suppr` inside the core patch, the same pattern the other HST ribbon commands and Writer's page-break button use; `bin/gla11y` on the fresh-applied scalc .ui files: 0 new warnings, 0 new fatals). Worktree `/home/wt-text-to-number`. No CI dispatch, nothing pushed to main.

## Outcome
The feature is fully implemented and statically verified. The patches apply cleanly in a fresh-apply (last line `0`), every touched C++ file passes a syntax check, and the unit tests pass. It has **not been checked at runtime**: that needs S0's Linux build, which has been requested. Screenshots will follow the build.

## What LibreOffice already had
- View ▸ Value Highlighting colours text black and numbers blue. It is a whole-sheet view mode with no per-cell indicator and no action attached.
- Data ▸ Calculate ▸ Formula to Value only works on formulas.
- Text to Columns can convert text to numbers, but it is a dialog; there is no one-click "convert".
- There is no error-checking or smart-tag infrastructure in sc.
- Pieces I reused:
  - the note-marker drawing pattern (`ScOutputData::DrawNoteMarks`);
  - Writer's `InterimItemWindow` + `weld::MenuButton` floating button (`SwPageBreakWin`);
  - `ScDocFunc::SetValueCells` (with its `UndoSetCells`) and `ApplyAttributes`;
  - the `ScUpdateRefHint` that UNO range objects already listen to.

## Design and why
All of it is in C++; the extension adds only the Alt+Q keywords and the help page. Reasons:
- **One parser** feeds both the triangle and the command, so a cell shows the triangle exactly when the command would convert it. The command ignores "Bỏ qua lỗi" and the on/off option because the user asked for it explicitly.
- **Paint cost is bounded.** The triangle check reads the cell info the grid already filled for the painted area only, so a 100k-row sheet costs no more than the rows on screen.
- **Speed and one undo step.** Conversion uses whole column runs (`SetValueCells`) wrapped in a single undo list action, which keeps it fast on 100k cells and makes it one Ctrl+Z.
- **No extension dependency.** Python conversion was rejected: it would duplicate the parser, be slow (one UNO call per cell), and could not draw the triangle.

### Parsing rules (`sc/inc/hsttextnumberparse.hxx`, plain C++ so the tests can compile it alone)
- **Separators** come from the locale of the cell's number format, normally the document locale. They are never guessed:
  - vi-VN `1.234` = 1234 and `1.234,5` = 1234.5;
  - en-US `1.234` = 1.234;
  - `1,234,567.89` in a vi-VN cell is **not** treated as a number. The workaround (change the cell's format language) is in the help page.
- **Accepted:**
  - one sign: `-1`, `+1`, `1-` or `(1)`;
  - a `%` at the end;
  - a currency before or after the number: đ, ₫, VND, VNĐ, đồng, or the locale's own symbol;
  - spaces as thousands groups (also no-break, narrow and thin spaces);
  - full-width digits and `−`.
- **Deliberate deviations from the leading suite (safer for Vietnamese data), not flagged:**
  - leading zeros (phone numbers, CCCD, tax codes);
  - more than 15 significant digits;
  - `+` followed by 8 or more digits (phone numbers);
  - exponents (`1E5`).
- **Not flagged per the owner's spec:** cells formatted as Text, formula results, and cells where "Bỏ qua lỗi" was chosen.
- **Formats after converting:** a cell in the General format gets the format it was written in — percent, HST's VND format `#,##0 [$₫-42A]`, the locale's currency, or thousands separators — with the same number of decimals as the text. A cell that already has another number format keeps it.

### Where users find it
- **Triangle:** green, top-left corner of the cell (top-right in right-to-left sheets). Shown on screen only: not printed and not drawn in LibreOfficeKit.
- **Warning button:** a yellow diamond with "!", left of the cell cursor (right of it at the window's left edge). It appears in the active pane only, and is hidden while editing and in read-only documents. Its menu:
  - "Số được lưu dưới dạng văn bản" (greyed title)
  - "Chuyển thành số"
  - "Trợ giúp về lỗi này" — opens `help/bang-tinh-so-dang-van-ban.html` from the offline guide, located next to `HelpRootURL`
  - "Bỏ qua lỗi"
  - "Tùy chọn kiểm tra lỗi" — opens Tools ▸ Options ▸ Calc ▸ View
  
  The owner wrote "Tùy chọn kiểm tra lỗi…", but the owner's rule of 2026-11-06 says Vietnamese labels carry no trailing ellipsis, so the label has none.
- **Command** `.uno:HstConvertTextToNumber`:
  - cell context menu (hidden when disabled);
  - Data ▸ Calculate menu;
  - ribbon Data tab ▸ "Công cụ dữ liệu" group, next to Text to Columns (as audit §4 suggests), and the Data tab's menu;
  - Alt+Q search keywords.
  
  It works on the whole selection, or on the cursor cell when nothing is selected, as one undo step. It is disabled when the selection has no such cells; the state check gives up and enables the command after 5 000 cells.
- **Option:** checkbox "Đánh dấu số được lưu dưới dạng văn bản" on Tools ▸ Options ▸ Calc ▸ View. It is backed by the setting `Calc/Content/Display/HstNumberStoredAsText` (default on), and open sheets repaint as soon as it changes.
- **"Bỏ qua lỗi":**
  - stored as document-level ranges that follow row, column and sheet insertions and deletions;
  - **.xlsx:** read from and written to `<ignoredErrors><ignoredError numberStoredAsText="1">`, so it round-trips with the leading suite;
  - **.ods:** saved in the document setting `HstIgnoredTextNumbers`;
  - not undoable.

## Files
- `patches/libreoffice/hst-sheets-text-to-number.patch` (core, 1 891 lines):
  - new files: `sc/inc/hsttextnumberparse.hxx`, `sc/inc/hsttextnumber.hxx`, `sc/source/core/tool/hsttextnumber.cxx`, `sc/source/core/tool/hstignoredtextnumbers.cxx`, `sc/source/ui/view/hsttextnumber{marks,button,gridwin,convert}.cxx`, `sc/source/ui/inc/hsttextnumber{button,convert}.hxx`, `sc/uiconfig/scalc/ui/hsttextnumberbutton.ui`;
  - each new file is 199 lines or fewer;
  - edits: `document.hxx`, `documen2.cxx`, `output.hxx`, `gridwin.hxx/.cxx`, `gridwin4.cxx`, `sc.hrc`, `strings.hrc`, `scalc.sdi`, `cellsh.sdi`, `cellsh.cxx`, `cellsh1.cxx`, `Library_sc.mk`, `UIConfig_scalc.mk`, `Calc.xcs`, `tpviewpage.ui`, `tpview.hxx/.cxx`, `tabvwsh4.cxx`, `CalcCommands.xcu`, `cell.xml`, `menubar.xml`, `notebookbar.ui`, vi `sc/messages.po`, vi `officecfg/.../UI.po`.
- `patches/libreoffice/hst-sheets-text-to-number-files.patch`: `worksheetfragment.hxx/.cxx`, `excdoc.cxx`, `unonames.hxx`, `confuno.cxx`.
- Lines appended to the end of `series`:
  ```
  hst-sheets-text-to-number.patch
  hst-sheets-text-to-number-files.patch
  ```
- Extension:
  - `FeatureSearch.xcu`: `texttonumber` keywords;
  - new `help/bang-tinh-so-dang-van-ban.html`;
  - all 25 help pages: sidebar link added, and the previous/next chain now goes CSV → new page → Trình chiếu;
  - `README.md`: one mention.
- Tests:
  - `tests/unit/test_sheets_text_number_parse.py`: 69-row table of Vietnamese and English cases, compiled with g++, including a mutation check;
  - `tests/unit/test_sheets_text_to_number_patch.py`: wiring, labels, xlsx/ods, line limits, no other suite's product names in user-facing text.

## Verification
- **Fresh-apply:** `fresh-apply2.sh` on the committed tree → last line `0`. The resulting files are byte-identical to my work tree.
- **Syntax check:** `clang++-18 -fsyntax-only -std=c++20` over all 20 touched or new `.cxx` files, with sc headers taken from the build tree overlaid by the patched headers and a patched copy of the generated `officecfg/Office/Calc.hxx`. No errors; the new files are also clean under `-Wall -Wextra`.
- **Unit tests:** full suite 1 414 tests; the new tests pass.
  - `test_version_unmodified_save` failed once in the full run while cleaning up a temp directory, and passes on its own. It looks flaky and unrelated to this change.
  - The msiinfo "FAIL:" line is expected output that is also in the baseline log.
- **Other checks:** `check-authored-lines` OK; `msgfmt -c` OK on both .po files; `build-extensions.py` into scratch, then `check-extensions` → PASS; `check-doc-links` OK.
- **Runtime:** not done yet; waiting for S0's build.

## Ribbon coordination
The ids and the target group were sent to the coordinator:
- toolbox `bxHstConvertTextToNumber`, button `btnHstConvertTextToNumber`, menu item `MenuData-HstConvertTextToNumber`;
- group `gdDataExamination`, column 2 row 0;
- the separator moved to column 3 and the caption spans 3 columns.

If the ribbon rework rewrites that group, it places the button itself and I drop my `notebookbar.ui` hunk.

## Unresolved questions
1. A real build plus an Xvfb check is still needed for:
   - how the button looks with the gtk3 VCL plugin (size 30×20 px at 1×);
   - menu focus going back to the grid after the menu closes;
   - the ribbon icon `cmd/sc_numberformatstandard.png` in the HST icon themes;
   - speed on a 100k-row sheet.
Decided by the coordinator (13/11): leading-zero numbers, numbers with more than 15 significant digits and "+" with 8 or more digits stay text and are not flagged; the label stays without "…".

## Runtime test (build eb03f525f6, Xvfb :95, gtk3, vi_VN)
`tests/runtime/check-sheets-text-to-number.py` (run with the office's own Python): **16 of 17 checks pass**; screenshots in
`plans/reports/sheets-convert-to-number-shots/` (01 triangles, 02 button, 03 button menu, 04 after Bỏ qua lỗi, 05 converted,
06 option off, 07 100k-row sheet).
- Triangles drawn on General text numbers; typed `'2.500` is a General text cell and is flagged; Text-formatted cell kept.
- Button next to the cursor, menu with the five Vietnamese items; "Bỏ qua lỗi" by its access key sets C3 ignored.
- Command: `1.234.567`→1234567, `15%`→0.15, `1.000.000 đ`→1e6, `(1.000)`→-1000, `1.234,5`→1234.5; `0905123456`,
  `abc`, `1,234,567.89` stay text; SUM correct; one undo step titled "Chuyển thành số"; undo restores the texts.
- Option off: no green pixels. Bỏ qua lỗi survives .xlsx (with `<ignoredError sqref="C3" numberStoredAsText="1"/>`) and .ods.
- 100 000 rows: 20 jumps 1.0 s, convert 0.75 s, undo 0.02 s.
- **Failed:** written formats (percent/VND/thousands) were not applied — `ApplyAttributes` only formats selected sheets and
  the new mark selected none. Fixed in **4e2663e** (`SelectTable` on the format mark; unit test covers it); needs a rebuild
  to confirm. Note: UNO `setString`/`setDataArray` give number-like strings the Text format (LibreOffice's
  `setTextInput`), so such cells are, by the owner's rule, not flagged; typed `'123`, CSV and .xlsx text keep General.

## Runtime test, build a799b07 (queue job q261113-152420-bd63)
`tests/runtime/check-sheets-text-to-number.py`: **17 of 17 checks pass**. Written formats now applied: `#.##0`, `0%`,
`#.##0 [$₫-42A]`, `#.##0`, `#.##0,0`. 100 000 rows: 20 jumps 1.9 s, convert 1.5 s, undo 0.3 s. Screenshots refreshed in
`plans/reports/sheets-convert-to-number-shots/`. Xvfb :95 and the office stopped; extracted package removed.

Status: DONE
Summary: Sheets "Chuyển thành số" verified in the a799b07 build: all 17 runtime checks pass (triangles, button menu, convert with formats, one undo, option, Bỏ qua lỗi through .xlsx/.ods, 100k rows).
Concerns/Blockers: The Data-tab ribbon button comes from the ribbon rework branch (not in this build).
