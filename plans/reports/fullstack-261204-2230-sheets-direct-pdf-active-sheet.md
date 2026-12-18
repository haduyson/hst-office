# Sheets "Xuất PDF" xuất cả sổ: nguyên nhân và bản sửa (1.0.5)

## Nguyên nhân gốc (lỗi có sẵn, không phải hồi quy)

- Lỗi có sẵn từ khi tính năng vào 1.0.5 (`ecf6c317`, 02/12, `hst-sheets-export-active-sheet.patch`). rc2 (`q261204-133110-e1ac`) cũng ra 2 trang. Bản 1.0.4 không có tính năng này (khi đó nút vẫn xuất cả sổ theo thiết kế cũ).
- Không liên quan `hst-sheets-new-workbook-no-header-footer.patch` hay `hst-sheets-page-number-toggle.patch`.
- Bộ lọc PDF (`filter/source/pdf/pdffilter.cxx`, phần HST trong `PDFFilter::implExport`) chỉ thêm `SheetRange` (các trang tính đang chọn) khi bộ mô tả lưu có `SelectionOnly=true`. Patch tin rằng hộp lưu sẽ truyền cờ này. Thực tế cờ bị mất trên đường của `.uno:ExportDirectToPDF`:
  1. `sfx2/source/doc/guisaveas.cxx` `ModelData_Impl::OutputFileDialog` (≈ dòng 1415 cây sau series) đặt `SelectionOnly=true` trước khi mở hộp chọn tệp.
  2. Hộp chọn tệp của xuất PDF là `FILESAVE_AUTOEXTENSION`, không có ô "Vùng chọn" (`guisaveas.cxx` ≈ 1247–1250).
  3. `sfx2/source/dialog/filedlghelper.cxx` `FileDialogHelper_Impl::execute` dòng 1484: `rpSet->ClearItem( SID_SELECTION )`. Nó chỉ đặt lại khi hộp có ô chọn (dòng 1486), mà hộp PDF không có. Sau đó `GetMediaDescr() = TransformItems(...)` (`guisaveas.cxx` ≈ 1457) làm `SelectionOnly` biến mất.
  4. Vì vậy `pdffilter.cxx` thấy `bSelectionOnly=false` và xuất mọi trang tính. Lệnh có `URL` (không qua hộp) cũng không bao giờ có cờ.
- Test cũ `testCalcDirectPdfExportsActiveSheet` gọi `storeToURL` và tự truyền `SelectionOnly`, nên không đi qua đường này và vẫn đạt.
- Kiểm chứng trong cùng phiên rc3: `storeToURL(calc_pdf_Export, SelectionOnly=True)` cho 1 trang. Nút trên giao diện cho 2 trang.

## Bản sửa

- Nhánh `fix/sheets-direct-pdf-active-sheet-1.0.5` (`87fcadb9`), tách từ `origin/rc/1.0.5-test` (`de0e7fe0`), đã đẩy. Chưa gộp rc, VERSION giữ nguyên.
- Thêm patch mới `patches/libreoffice/hst-sheets-direct-pdf-selected-sheets.patch`, nối cuối `series`. Patch cũ đã đóng không bị sửa.
  - `sfx2/source/doc/guisaveas.cxx` `SfxStoringHelper::FinishGUIStoreModel`: với `PDFDIRECTEXPORT_REQUESTED`, ngay trước khi lấy `aArgsSequence`, đặt `SelectionOnly=true` nếu view có vùng chọn và người gọi chưa tự truyền `SelectionOnly`. Việc này áp cho cả đường qua hộp chọn tệp lẫn lệnh có `URL`.
  - Không đổi những gì khác:
    - Văn bản/Trình chiếu/Vẽ: `HstActiveSheetsRange` trả rỗng, nên bộ lọc PDF bỏ qua cờ.
    - "Tùy chọn xuất PDF…" và "Xuất PDF dạng sách": đã có FilterData, nên khối HST trong pdffilter không chạy.
    - `soffice --convert-to`: không đi qua GUIStoreModel.
  - Ngoài bộ lọc PDF, chỉ GraphicExportFilter/svgfilter đọc `SelectionOnly`, mà chúng không nằm trên đường xuất PDF.
- Test mới trong `filter/qa/pdf.cxx` (CppunitTest_filter_pdf), chạy qua `dispatchCommand(".uno:ExportDirectToPDF", {SynchronMode, URL})`:
  - `testCalcExportDirectToPdfCommandExportsSelectedSheets`: chọn trang tính 2 thì ra 1 trang "S2". Sau `.uno:TableSelectAll` thì ra 2 trang.
  - `testCalcExportDirectToPdfCommandSingleSheet`: sổ chỉ có một trang tính thì ra 1 trang.
  - `testWriterExportDirectToPdfCommandExportsAllPages`: Writer 3 trang thì ra 3 trang.

## Kết quả

Build: một lượt Linux, `q261204-222328-dd57`, `--modules Library_merged --test 'CppunitTest_filter_pdf CppunitTest_sc_pdf_export'`, slot vm103:2.
- CppunitTest_filter_pdf: PASS, OK (21). Log slot có `_RUN_` cho 3 test mới, PDFium bật (`ENABLE_PDFIUM=TRUE`).
- CppunitTest_sc_pdf_export: FAIL ở `testExportFitToPage_Tdf103516` (scpdfexport.cxx:391). Lỗi này có sẵn: rc `q261204-182817-1497` và `q261204-163152-4365` hỏng y hệt. Patch không chạm sc.
- Không có build nền để chứng minh 3 test mới hỏng khi chưa sửa (giới hạn một lượt build). Phần trước sửa đã được tái hiện trên GUI rc2/rc3 ở bảng dưới.

Giao diện thật, Linux Xvfb, hồ sơ sạch, sổ 2 trang tính "Trang tính1" và "Chi" (5 dòng mỗi trang tính), Tệp tin ▸ Xuất ▸ Xuất PDF, hộp lưu GTK:

| Bản | Tình huống | PDF |
|---|---|---|
| rc2 `q261204-133110-e1ac` | chọn "Chi" | **2 trang** (Thu + Chi), lỗi có sẵn |
| rc3 `q261204-182820-aa19` | chọn "Chi" | **2 trang** (Thu + Chi) |
| rc3, `storeToURL` + `SelectionOnly` (UNO) | chọn "Chi" | 1 trang (bộ lọc đúng, đường lệnh sai) |
| rc3 + overlay bản sửa | chọn "Chi" | **1 trang** "Du lieu Chi" |
| rc3 + overlay | Shift+bấm thêm "Trang tính1" (chọn cả hai) | 2 trang |
| rc3 + overlay | chỉ bấm "Trang tính1" | 1 trang "Du lieu Thu" |
| rc3 + overlay | sổ một trang tính | 1 trang |
| rc3 + overlay | Writer 2 trang (Xuất PDF) | 2 trang (không đổi) |

Ảnh và PDF ở `/home/office/plans/reports/assets/sheets-direct-pdf-261204/`:
- Trước: `01–03-rc3-*.png`, `rc3-before-*.pdf`, `rc2-before-*.pdf`, `rc3-uno-storeToURL-selectiononly.pdf`.
- Sau: `10–14-fix-*.png`, `after-fix-*.pdf`.

Overlay chỉ để thử. Worktree `/home/wt/pdf-direct-sheet-105` đã xóa. Xvfb :57 và soffice của tôi đã dừng.

## Câu hỏi
1. Patch cũng sửa `guisaveas.cxx`, nằm cuối series. Nhánh `fix/template-save-ooxml-ext-1.0.5` (job `q261204-222112-bc3f`, Library_merged) có lẽ cũng sửa sfx2. Khi gộp, `series` gần như chắc sẽ xung đột (sửa tay rất nhanh). Nếu hai patch sửa gần nhau trong `guisaveas.cxx` thì cần chạy `scripts/apply-patches.sh --check`.
2. "Xuất PDF dạng sách" trong Sheets vẫn xuất cả sổ, vì nó truyền FilterData `Booklet`. Có muốn nó cũng chỉ lấy các trang tính đang chọn không? (Ngoài phạm vi, tôi chưa đổi.)
3. Windows chưa kiểm (theo giao). Đường sửa là sfx2 chung, nên hộp lưu Windows (IFileDialog) cũng không có ô vùng chọn và cũng đi qua `FinishGUIStoreModel`, vì vậy bản sửa áp dụng như nhau.

Status: DONE_WITH_CONCERNS
Summary: Lỗi có sẵn từ khi tính năng vào 1.0.5 (rc2 cũng lỗi): hộp chọn tệp PDF xóa `SelectionOnly`. Patch mới đặt lại cờ cho "Xuất PDF" thẳng. Test mới PASS, kiểm giao diện thật Linux: chọn một trang tính thì PDF 1 trang, chọn hai trang tính thì 2 trang, Writer không đổi.
Concerns: sc_pdf_export có một test hỏng sẵn từ trước (không do patch). Không có build nền chạy 3 test mới (trước sửa) do giới hạn một lượt build.
