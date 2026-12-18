# Ribbon group launchers open their own group's dialog and tab

Branch `fix/ribbon-launchers` (worktree `/home/wt-ribbon-launchers`), based on `origin/rc/1.0.2-batch5` with `fix/harness-no-blind-keys` merged in.
New patch `patches/libreoffice/hst-ribbon-launcher-targets.patch` is the last line of `series`.

## Root cause

Every tab-dialog launcher sent its command without naming a tab.
`SfxTabDialogController` then reopens the dialog on the tab the user left it on (`Start_Impl` restores the saved page unless `SetCurPageId` was called).
So Sheets "Số ↘" could open Format Cells on "Căn chỉnh", and the shape "Tô & viền ↘" could open Area on "Tạo bóng".
Slides and Draw also could not take a tab at all: their Font, Paragraph, Area and Position and Size handlers treat any argument as "apply these attributes, no dialog".

## Fix

- Each launcher sends `.uno:Command?Page:string=<tab id>`. The upstream product already uses this form itself, for example `.uno:FontDialog?Page:string=font`.
- These commands gain an optional `Page` argument in the sdi files:
  - `FormatArea` and `TransformDialog` (svx);
  - `GraphicDialog` and `TableDialog` (Writer);
  - `FormatCellDialog` (Sheets).
- Some handlers read any argument as "apply without a dialog". Before they run, `include/sfx2/hstdialogpage.hxx` (`hstTakeDialogPage`) takes a lone Page argument out of the request. Every other call keeps its old meaning. The handlers changed this way are:
  - Sheets: `cellsh3.cxx`;
  - Slides and Draw: `fuchar.cxx`, `fuparagr.cxx`, `fuarea.cxx`, `futransf.cxx`;
  - Writer: `drwbassh.cxx`, `drawdlg.cxx`, `drwtxtex.cxx` and `annotsh.cxx` (Paragraph while editing shape or comment text), and `grfsh.cxx`.
- Footnote/Endnote Settings always opens on "Cước chú", like the reference suite's tab-less Footnote and Endnote dialog. Its factory returns a plain dialog, so the constructor selects the tab.
- A command with `?Page` has no command label, so each changed launcher gets a `.ui` label equal to its group caption. It uses the same msgctxt and msgid, so the translation already exists. The `.ui` hunks change only the action name and that label. Layout and attachments are untouched, as agreed with feat/ribbon-adaptive.
- Not touched:
  - Sheets "Tùy chọn trang tính", which fix/page-setup-dialog handles;
  - `HstRibbonKeyTips.cxx`. The keytips owner adds the `?` stripping, so FN/PG keep their letters.

## Table: app, tab, group, current target, reference target, status

"Before" means batch5 (deb q261114-114012-1288), observed headless by `check-ribbon-launchers.py`. It shows the tab the dialog opened on after being left on another tab.
The reference column was observed on HST4 in the reference suite (16.0.15601, English UI), with UIA and MSAA only and no key input.

| App | Tab | Group | Before (batch5) | Reference suite | After | Status |
|---|---|---|---|---|---|---|
| Writer | Trang đầu | Phông chữ | Ký tự, last tab | Font dialog, Font tab | Ký tự › Phông chữ | fixed |
| Writer | Trang đầu | Đoạn văn | Đoạn văn, last tab | Paragraph, Indents and Spacing | Đoạn văn › Thụt lề và Giãn cách | fixed |
| Writer | Trang đầu | Kiểu | Styles pane | Styles pane | unchanged | ok |
| Writer | Bố cục | Thiết lập trang | Kiểu trang, last tab ("Đầu trang") | Page Setup (first tab Margins) | › Trang (hst-page-setup-opens-on-page.patch) | ok (page-setup) |
| Writer | Bố cục | Đoạn văn | Đoạn văn, last tab | Paragraph, Indents and Spacing | › Thụt lề và Giãn cách | fixed |
| Writer | Tham khảo | Cước chú | Footnote/Endnote Settings, last tab ("Chú thích cuối") | Footnote and Endnote (no tabs) | › Cước chú | fixed |
| Writer | Thiết kế bảng | Kiểu bảng | Viền và tô bóng, last tab | Borders group: Borders and Shading › Borders (Table Styles has no ↘) | › Viền | fixed |
| Writer | Bố trí bảng | Hàng và cột | Chèn hàng | Insert Cells | unchanged (closest dialog) | ok |
| Writer | Bố trí bảng | Căn chỉnh | Thuộc tính bảng, last tab | Cell Size: Table Properties › Table (Alignment has no ↘) | › Bảng | fixed |
| Writer | Định dạng ảnh | Ảnh | Ảnh, last tab ("Vị trí") | Size: Layout › Size | › Kích cỡ | fixed |
| Writer | Định dạng ảnh | Tô & viền | Ảnh, last tab | Picture Styles: Format Picture › Effects | › Viền (border + shadow) | fixed |
| Writer | Định dạng hình dạng | Tô & viền | Vùng, last tab ("Tạo bóng") | Shape Styles: Format Shape › Fill & Line | › Vùng | fixed |
| Writer | Định dạng hình dạng | Định vị | Vị trí và kích thước, last tab ("Xoay") | Size: Layout › Size (Arrange has no ↘) | › Vị trí và kích thước | fixed |
| Sheets | Trang đầu | Phông chữ | Định dạng ô, last tab ("Số") | Format Cells › Font | › Phông chữ | fixed |
| Sheets | Trang đầu | Căn chỉnh | Định dạng ô, last tab | Format Cells › Alignment | › Căn chỉnh | fixed |
| Sheets | Trang đầu | Số | Định dạng ô, last tab | Format Cells › Number | › Số | fixed |
| Sheets | Bố trí trang | Thiết lập trang | Kiểu trang › Trang | Page Setup › Page | unchanged | ok |
| Sheets | Bố trí trang | Tùy chọn trang tính | › Trang | Page Setup › Sheet | › Trang tính (fix/page-setup-dialog) | other branch |
| Slides/Draw | Trang đầu | Phông chữ | Ký tự, last tab (a Page argument opened no dialog) | Font › Font | › Phông chữ | fixed |
| Slides/Draw | Trang đầu | Đoạn văn | did not open: the Page argument was read as attributes | Paragraph › Indents and Spacing | › Thụt lề & giãn cách | fixed |
| Slides/Draw | Trang đầu | Bản vẽ | Vùng, last tab ("Tạo bóng") | Format Shape › Fill & Line | › Vùng | fixed |
| Slides/Draw | Định dạng hình dạng | Đối tượng vẽ | Vị trí và kích thước, last tab ("Xoay") | Format Shape › Size & Properties (Size) | › Vị trí và kích thước | fixed |
| Slides/Draw | Định dạng hình dạng | Điền & viền | Vùng, last tab | Format Shape › Fill & Line | › Vùng | fixed |
| Draw | Sắp xếp | Xoay và lật | Vị trí và kích thước, last tab | Arrange has no ↘; rotation lives in Size & Properties | › Xoay | fixed |

Groups where the reference suite has no launcher already have none in HST: Bảng tạm, Sheets Kiểu, and the Arrange groups of pictures and Slides.
HST Writer "Định vị" and Draw "Xoay và lật" keep a launcher because their dialog is that group's real dialog (Position and Size / Rotation).
They are listed above so that the owner can decide whether to drop them.

## Regression check

- `data/ribbon/launcher-targets.json` lists, for each of the 29 launchers:
  - the command, the dialog (UITest id) and the tab title;
  - the document context (table, picture or shape);
  - the reference target.
- `tests/unit/test_ribbon_launcher_targets.py` runs in quality CI (`scripts/ci-quality.sh`). It follows each launcher's action name through `series` in order and fails when:
  - a later patch retargets a launcher;
  - a launcher has no row;
  - the table and the launcher list drift apart.
- `tests/runtime/check-ribbon-launchers.py --instdir …` runs against a built office. It asserts the installed `notebookbar.ui` commands. Then, for every dialog row, it leaves the dialog on another tab, dispatches the launcher command and asserts the dialog id and the tab.

## Results

- The series applies cleanly to a fresh tree (`fresh-apply2.sh`, exit 0). `gla11y-fresh-tree.sh` reports 0 fatals and 0 broken ribbon layout rules.
- Linux module build q261114-140909-ccc6 (`svx,sw,sc,sd,Library_merged`, commit 373214ee) succeeded.
- I tested it as overlay + patched `notebookbar.ui` on batch5 deb q261114-114012-1288:
  - Before: `check-ribbon-launchers.py` had 48 failures across the four apps (the "Before" column above).
  - After: writer, impress and draw report "all checks passed". Calc has 82 ok. Its only failures are the two Sheet Options rows, which wait for fix/page-setup-dialog's `hst-sheets-sheet-options-launcher.patch`.
- The unit test passes with 1 skip, the pending Sheet Options Page argument. With page-setup's patch put into the series ahead of mine, it passes with no skip.
- The related unit tests pass (`test_vi_ribbon_terms`, `test_check_office_parity`), and so does `check-ui-po-runs`.
- Commits: 80389cf4, 373214ee, de67afff on `fix/ribbon-launchers` (pushed).

## Windows (HST4, kiemtra's own session)

- **Method:** each launcher is pressed through MSAA (`tests/runtime/windows-msaa-ribbon.ps1`), with no keys. Dialogs are closed with WM_CLOSE to their own HWND. Before each press the dialog is first left on another tab. UI Automation sees no VCL tree in the disconnected session, so MSAA is used instead. The check is `tests/runtime/check-windows-ribbon-launchers.py`.
- **train-002 MSI (baac2dbd):** four Writer launchers were disabled on the ribbon: table Căn chỉnh, picture Tô và viền, shape Tô và viền and shape Sắp xếp. They were enabled on train-001.
  - Cause: `SfxBindings` keeps one dispatch per slot, made for the first URL. Its state updates reached only that exact URL or the plain command. So a launcher whose command sits elsewhere on the tab with other arguments never became enabled.
  - Linux UITest dispatch bypasses the button state, so the Linux check could not see this.
  - Fix in `unoctitm.cxx`: the enabled state, and only that, now also goes to `?Page:string=` variants of the command. Other argument variants (StyleApply…) keep upstream behaviour.
- **train-008 MSI (92a7b42e):** all 28 launcher rows pass in Writer, Sheets, Slides and Draw. Each opens the expected dialog on the expected tab, including Sheets Tùy chọn trang tính › Trang tính.
- **Accessible names:** the Sheet Options launcher had an empty accessible name; it now has its caption as label.
- **Toggle check:** Writer "Đậm" stays pressed and "Nghiêng" not, the same as on train-001. Sheets and Slides do not expose the pressed state over MSAA in this session, on either build, so the check records them as notes.
- **Cleanup:** the D:\hst-test images were removed after each run.

## Unresolved questions

- None open. The owner keeps Writer "Định vị" and Draw "Xoay và lật" (coordinator, 2026-11-14).
