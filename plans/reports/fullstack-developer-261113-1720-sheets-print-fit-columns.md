# HST Sheets: "Vừa tất cả các cột trên một trang" ngay trong hộp thoại In

## Tóm tắt (tiếng Việt)

Đã xong và đã kiểm tra trên bản build Linux và Windows của nhánh `feat/sheets-print-fit-columns` (b329849, đã push; không đụng main, không chạy CI).

- **Hộp thoại In** (Tệp tin → In, thẻ Chung) có ô **Thu phóng** ngay dưới **Số bản sao**, với 4 lựa chọn: Không thu phóng (in kích thước thật), Vừa trang tính trên một trang, Vừa tất cả các cột trên một trang, Vừa tất cả các hàng trên một trang. Có thêm mục "Thu phóng tùy chỉnh: 75%" (hoặc tương tự) khi trang tính đang dùng tỷ lệ khác. Chọn xong, bản xem trước và số trang đổi ngay: bảng rộng 40 cột đi từ 14 trang xuống 1 trang.
- **Ribbon**: thẻ Bố trí trang → nhóm Thiết lập trang có nút **Thu phóng ▾**; thẻ In của chế độ xem trước bản in cũng có. Danh sách gồm 4 lựa chọn và **Tùy chọn thu phóng** (mở Kiểu trang ở thẻ Trang). Cùng danh sách có trong thanh trình đơn (Định dạng → Thu phóng) và trên thanh công cụ xem trước. Alt+Q tìm được bằng "vừa trang", "in vừa trang", "fit to page", "fit columns", "thu phóng in".
- **Áp dụng theo từng trang tính.** Nếu trang tính dùng chung kiểu trang với trang tính khác, HST Sheets tự tạo kiểu trang riêng `PageStyle_<tên trang tính>` cho nó, nên trang tính kia không bị đổi. Mỗi lần chọn là một bước hoàn tác (Ctrl+Z, "Đổi tỷ lệ"). Lựa chọn được lưu đúng vào .xlsx (`fitToPage`, `fitToWidth="1"`, `fitToHeight="0"`) và .ods; xuất PDF cũng theo lựa chọn này.
- Trang hướng dẫn mới **Bảng tính: in vừa trang** (`bang-tinh-in.html`), có ảnh chụp hộp thoại, đã liên kết từ mọi trang hướng dẫn.
- **Lỗi đã sửa trong lúc làm:** bản build đầu bị **đóng đột ngột** khi chọn "vừa trang". Nguyên nhân nằm ở một lỗi có sẵn từ LibreOffice gốc, do Kongming tìm ra và xác nhận bằng gdb; HST đã tránh được (chi tiết ở phần tiếng Anh).
- **Chưa làm được:** chụp màn hình trên Windows HST4. Phiên kiemtra đang ở trạng thái ngắt kết nối nên ảnh chụp ra màu đen. Phần kiểm tra chức năng trên Windows vẫn đạt đủ.

## Details (English)

### Branch and patches
- Branch `feat/sheets-print-fit-columns` (from `origin/rc/1.0.2-batch4`), pushed. Commits: b768349 (feature), 180c452, 83458ab (fixes), c2b4dd2, 4f58c6f, a6acefc (tests), b329849 (help screenshot).
- Two patches appended to `patches/libreoffice/series`:
  - `hst-sheets-print-scaling.patch`: the engine part, print dialog, commands, menu, preview toolbar and strings. vi .po hunks were made against the pristine tarballs with the series applied.
  - `hst-sheets-print-scaling-ribbon.patch`: notebookbar.ui only. The coordinator said it will be dropped at batch-5 integration.

### Design
- `sc::printscale` (`sc/source/ui/docshell/printscale.cxx`, `sc/source/ui/inc/printscale.hxx`) maps the choices onto Calc's existing page-style items:

  | Choice | ATTR_PAGE_SCALE | ATTR_PAGE_SCALETOPAGES | ATTR_PAGE_SCALETO |
  |---|---|---|---|
  | None | 100 | 0 | 0×0 |
  | Fit sheet | 0 | 0 | 1×1 |
  | Fit columns | 0 | 0 | 1×0 |
  | Fit rows | 0 | 0 | 0×1 |

  The current mode is read in ScPrintFunc's order: pages, then wide×tall, then percent.
- `Apply()` works per sheet. A style that is shared with a sheet getting different settings is copied, and the whole change is one undo list action (ScUndoModifyStyle create + ScUndoApplyPageStyle + ScUndoModifyStyle). It does nothing on a read-only or shared document.
- Print dialog:
  - vcl `printdialog.ui` has a hidden `scalingbox` and label `scalingboxlabel` in rangegrid row 3. `printdlg.cxx` shows the label together with the list. Writer and Slides are unaffected.
  - Calc's `ScPrintUIOptions` offers the property `PrintScaling` when the dialog asks for its options (`ExtraPrintUIOptions`). It snapshots every sheet's scaling for the custom entry.
  - `getRendererCount` applies a choice only after the user changes it, to the sheets being printed, before pages are counted. This is why the preview and page count update live.
  - The choice persists if the dialog is cancelled, as in the familiar suite; Ctrl+Z undoes it.
- Commands:
  - `.uno:PrintScaleNone`, `.uno:PrintScaleFitSheet`, `.uno:PrintScaleFitColumns`, `.uno:PrintScaleFitRows` (radio state of the current sheet), `.uno:PrintScaleOptions` (page style dialog on the Page tab) and the drop-down `.uno:PrintScaleMenu`.
  - Slot IDs are `SID_NEW_SLOTS+123..128`. They are handled in ScTabViewShell (selected sheets) and ScPreviewShell (the sheet shown).
  - `.uno:PrintScaleMenu` is registered as a ResourceMenuController (`popupmenu/printscale.xml`) and a GenericPopupToolbarController.

### Ribbon IDs (sent to the coordinator earlier)
- Page Layout ▸ Page Setup: `bxLayoutPrintScaleMenu` / `btnLayoutPrintScaleMenu`.
- Print preview tab ▸ Page: `bxPrintPrintScaleMenu` / `btnPrintPrintScaleMenu`.
- The ribbon integrator will place `.uno:PrintScaleMenu` itself and replace its `.uno:HstFitToPagesWide`, which has no undo and edits the shared style.

### Crash found and fixed (83458ab)
- The first Windows build crashed on the first fit choice (KERNELBASE, code 0).
- Kongming reproduced it under gdb on Linux:
  - `ScDocument::ModifyStyleSheet` is given a set of changes, sees the zoom go 100→0 and calls `InvalidateTextWidth(style)`.
  - `ScTable::InvalidateTextWidth` (`sc/source/core/data/table5.cxx:983`) loops up to `MaxCol()` with no clamp to the allocated columns. It dereferences garbage `ScColumn&`, which crashes.
  - Upstream callers never reach this branch because they apply the items before calling.
- Fix: write the items straight into the style set, as `ScDocShell::SetPrintZoom` does.
- Also fixed (180c452): `SfxBindings::Invalidate(const sal_uInt16*)` needs a sorted array; the slots are now invalidated one by one.

### Verification
- Static checks:
  - fresh-apply (`fresh-apply2.sh`): exit 0; last line `0`.
  - gla11y: the ribbon-branch `gla11y-fresh-tree.sh`, plus an extra vcl run because printdialog.ui is not in its module list. No new fatals compared with the batch4 baseline (scalc 748/748, vcl 7/7). The first run caught two unlabelled GtkMenuToolButtons, which are fixed.
  - clang `-fsyntax-only` (header overlay, against `/data/hst-office-build/src/lo`, read-only): all 9 touched C++ files are clean.
- `tests/unit`: 1411 tests OK (10 skipped), including the new `test_sheets_print_scaling_patch.py`. check-authored-lines: 0 failures.
- Runtime `tests/runtime/check-sheets-print-scaling.py`:
  - Headless and portable; the office is driven through the small helper `tests/runtime/headless_office.py`.
  - **Windows** (MSI q261113-202020-27c1, `msiexec /a` extract on HST4 D:, run over SSH): 0 failures.
  - **Linux** (.deb q261113-202021-886e): 0 failures.
  - PDF page counts:

    | Sheet | Choice | Windows | Linux |
    |---|---|---|---|
    | wide (40×50) | none | 12 | 14 |
    | | fit sheet | 1 | 1 |
    | | fit columns | 1 | 1 |
    | | fit rows | 6 | 7 |
    | tall (5×400) | none | 9 | 9 |
    | | fit sheet | 1 | 1 |
    | | fit columns | 9 | 8 |
    | | fit rows | 1 | 1 |
    | wide and tall (40×400) | none | 54 | 63 |
    | | fit sheet | 1 | 1 |
    | | fit columns | 2 | 2 |
    | | fit rows | 1 | 1 |

    The Linux 8 for the tall sheet is upstream behaviour (tdf#103516): fit-to-width shrinks by 2% to drop an almost empty last page.
  - Also checked, and passing on both:
    - The dialog list is offered and selects the current sheet's choice. Opening the dialog changes nothing; choosing Fit All Columns gives 1 page.
    - Undo and redo work, as does going from a fit choice back to None.
    - The custom entry shows "Thu phóng tùy chỉnh: 75%" and restores 75%.
    - A sheet that shares its style gets `PageStyle_Trang tính1` while the other sheet keeps `Default`; undo removes the copy.
    - .xlsx round trip keeps the choice (`fitToPage` + fitToWidth=1 + fitToHeight=0); .ods round trip keeps it too.
- Linux GUI on Xvfb, real clicks. Screenshots are in `/home/office/plans/reports/sheets-print-fit-shots/`:
  - `03`: the Thu phóng list open.
  - `04`: Fit All Columns chosen; the preview shows 1/1 and the style is (0,0,1,0).
  - `06`: the print preview tab with **Thu phóng ▾** after the command.
  - `07`: the Page Layout ribbon.
  - Undo after the dialog restored the style to (100,0,0,0).
- Windows GUI: not captured (see Concerns).

### Files (worktree `/home/wt-print-fit`)
- `patches/libreoffice/hst-sheets-print-scaling.patch` (new, about 1370 lines)
- `patches/libreoffice/hst-sheets-print-scaling-ribbon.patch` (new)
- `patches/libreoffice/series`
- `extensions/hst-vietnamese-tools/FeatureSearch.xcu` (5 keyword nodes)
- `extensions/hst-vietnamese-tools/help/bang-tinh-in.html` and `images/calc-print-scaling.png` (new); navigation line in 25 help pages
- `tests/unit/test_sheets_print_scaling_patch.py`
- `tests/runtime/check-sheets-print-scaling.py`
- `tests/runtime/headless_office.py`

Scratch is `/data/hst-agents/print-fit/`: `orig/` and `new/` trees plus `tools/regen.sh` and `quick-apply.sh` to regenerate the patches, 35 MB. The HST4 scratch has been cleaned. No processes of mine are left running; Xvfb :61 is stopped.

### Concerns / follow-ups
1. **Windows GUI screenshots were not taken.** The kiemtra session on HST4 is disconnected, so screen capture is black and SendKeys does not arrive. This needs an active session (HST5 auto-logon after its reboot, or reconnecting kiemtra). The functional checks on Windows pass, including the dialog path.
2. **Label clash in the Vietnamese UI.** On the print preview tab, the existing zoom group is also translated "Thu phóng", so it sits next to the new "Thu phóng ▾" (print scaling). The owner chose "Thu phóng" for scaling. Either rename the preview zoom group (for example "Phóng to/thu nhỏ") or accept the clash. This is for the ribbon integrator or the owner.
3. **Upstream bug that is still in place.** `table5.cxx:983` loops past the allocated columns for any future caller that passes a set of changes to `ModifyStyleSheet`. The one-line hardening (`ClampToAllocatedColumns`) is out of scope here and is recommended as a separate patch, also suitable for upstream.
4. The glossary has "Scaling" = "Co giãn" and "Custom" = "Tự chọn". The owner's wording ("Thu phóng", "Tùy chọn thu phóng") was used as instructed; the glossary may need updating.
5. A shared style is copied as `PageStyle_<sheet>`, the name the spreadsheet import uses. Users who look at the style list will see these names.

Status: DONE_WITH_CONCERNS
Summary: Print scaling (none / fit sheet / fit all columns / fit all rows / custom options) now lives in the HST Sheets print dialog, Format menu, print preview and ribbon. It is undoable, works per sheet, and round-trips through .xlsx and .ods. Runtime checks pass on the Windows and Linux builds after a crash fix.
Concerns/Blockers: Windows GUI screenshots are blocked by the disconnected kiemtra session. The "Thu phóng" label also clashes with the preview zoom group in the Vietnamese UI. The upstream unclamped loop in table5.cxx is left for a separate hardening patch.

## Addendum (coordinator follow-up)

- `hst-calc-text-width-clamp.patch` is appended to the series (commit d72771a, pushed). In `sc/source/core/data/table5.cxx`, `ScTable::InvalidateTextWidth` now clamps the end column of a range with `ClampToAllocatedColumns`. This removes the upstream crash for any caller that passes a set of changes to `ScDocument::ModifyStyleSheet`.
- Unit test: `tests/unit/test_text_width_clamp_patch.py` reads the patch and checks the series entry. A cppunit test in sc/qa would need a full test build, so it was not cheap.
- Checks:
  - fresh-apply: last line `0`; the applied table5.cxx is identical to the work copy.
  - clang syntax check: clean.
  - Patch unit tests: OK.
  - check-authored-lines: 0 failures.
- Linux build q261113-233802-614b (prio 45, d72771a) is done. `check-sheets-print-scaling.py` on it: **0 failures**, with the same page counts as before.
- "Thu phóng" wording is kept. The zoom-group rename on the preview tab goes to the ribbon agent; Windows screenshots are skipped for now.
