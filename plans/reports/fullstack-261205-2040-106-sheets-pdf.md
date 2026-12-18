# HST Office 1.0.6: nhóm Sheets PDF và chân trang (7b, 8, 13, 14, 15)

| Mục | Kết quả | Bản vá (cuối `series`) | Commit | Test |
|---|---|---|---|---|
| 7b. `testExportFitToPage_Tdf103516` hỏng trên khổ Letter | Đã tìm ra nguyên nhân thật. Mã đúng; test giả định chiều cao dòng của upstream nên đã sửa test | `hst-sheets-qa-fit-to-page-upstream-rows.patch` | 7cfa257c | CppUnit `CppunitTest_sc_pdf_export` (chưa chạy) |
| 8. "Xuất PDF dạng sách" xuất cả sổ | Đã sửa: chỉ xuất các trang tính đang chọn | `hst-sheets-pdf-booklet-selected-sheets.patch` | 7b4c06c2 | `CppunitTest_filter_pdf` `testCalcExportBookletExportsSelectedSheets` (chưa chạy) |
| 13. Dấu trang PDF theo tên trang tính | Đã sửa: mặc định Sheets không tạo dấu trang; bật được trong hộp Tùy chọn PDF, lựa chọn nhớ trong phiên | `hst-sheets-pdf-no-sheet-bookmarks.patch` | 89455d3f | `CppunitTest_filter_pdf` `testCalcPdfMakesNoSheetBookmarks`, `testWriterPdfKeepsHeadingBookmarks` (chưa chạy) |
| 14. Khoảng cách chân trang 0,00 cm | Đã sửa: hiện 0,25 cm (giá trị của kiểu trang) | `hst-page-style-header-footer-off-keeps-spacing.patch` | 95d1d760 | unit Python; không có CppUnit cho trang hộp thoại svx |
| 15a. Nút "Đầu trang và chân trang" bị mờ | Đã sửa: nút luôn bấm được; hộp thoại có đủ hai mục, phần nào được gõ chữ thì tự bật. Ngày 06/12 sửa thêm lỗi tìm thấy trên HST3: OK làm chân trang tự bật (xem mục cuối) | `hst-sheets-header-footer-always-editable.patch` | da59b8fb, 46a355bb | `CppunitTest_sc_pdf_export` `testHstHeaderFooterAlwaysEditable` (chưa chạy) |
| 15b. Nút "Số trang" đặt sau "Đầu trang và chân trang" | Đã làm; bộ kiểm có thêm kiểu chèn `items_after` | `hst-sheets-page-numbers-ribbon-placement.patch` | 1630eac0 | parity, layout, keytips, gla11y, unit |
| 15c. Nút "Số trang" trong thẻ "In" của Xem trước khi in | Đã làm (cùng bản vá với 15b) | như trên | 1630eac0 | như trên |
| 15d. "Xuất PDF" nhớ lựa chọn "In số trang" | Đã làm: nhớ trong phiên, không ghi vào hồ sơ người dùng | `hst-sheets-pdf-page-numbers-this-session.patch` | 53306d60 | unit Python; cần kiểm trên giao diện sau khi có bản build |

Nhánh `feat/106-sheets-pdf-footer`, tạo từ origin/main 8a23b05a, đã đẩy lên origin. Ghi chú phát hành nháp ở commit a1e67a4e (`docs/releases/v1.0.6-sheets-pdf-notes-draft.md`). Chưa gộp vào main hay rc, VERSION không đổi.

**Phần C++ chưa được build, chờ build rc.** Điều phối viên báo VM103 đã bị xóa và không được build LibreOffice trên DevServer, nên chưa có lượt build nào và chưa chụp ảnh giao diện thật trên Xvfb. Thay vào đó, tôi đã rà kỹ lỗi biên dịch bằng cách đọc header:
- chữ ký các hàm và API đã dùng: `GetItemIfSet`, `SvxSetItem`, `SfxBindings::QueryState`, `SfxViewShell::GetViewFrame() &`, `ScEditEngineDefaulter`;
- tầm vực của `xInfo` trong `PDFExport::Export`;
- các ký hiệu mà test gọi đều được xuất khỏi thư viện. `ScDocument::ModifyStyleSheet` và `ScDocShell::PageStyleModified` không được xuất, nên test không gọi chúng. Hàm mới `sc::pagenumbers::SwitchOnEditedHeaderFooter` mang `SC_DLLPUBLIC`.

Đích CppUnit cần chạy sau: `CppunitTest_sc_pdf_export CppunitTest_filter_pdf`.

## 7b: nguyên nhân thật

- `hst-sheets-default-font-size.patch` đặt cỡ chữ 11 pt cho bảng tính mới như Excel. Vì vậy dòng trong test cao 0,487 cm, còn upstream (10 pt) chỉ 0,452 cm.
- Test kiểm tdf#103516: khi co theo chiều rộng và chiều cao để tự động, phép thu nhỏ thêm 98 % bỏ trang cuối gần trắng.
  - Với dòng 10 pt, A1:G50 tràn khỏi trang Letter vài dòng, nên co lại còn 1 trang.
  - Với dòng 11 pt, phần tràn là 24,35 cm trên vùng in 21,94 cm, tức một phần mười vùng. Đó là trang thật, nên in 2 trang là đúng; Excel cũng in 2 trang.
- Tôi phát lại kịch bản test qua UNO trên bản 1.0.5 (khổ Letter, đầu trang và chân trang bật như test đặt), số trang ở mức 100 % / khi co theo chiều rộng:

  | Dòng | A1:G50 | A1:L80 |
  |---|---|---|
  | 11 pt (mặc định HST) | 2 / **2** | 4 / **2** |
  | 10 pt, hoặc dòng cao 0,452 cm | 2 / **1** | 4 / **1** |

  Dòng 10 pt cho đúng số trang test mong đợi.
- Cách sửa: sau khi điền dữ liệu, test đặt kiểu ô Default về 10 pt. `ScTable::StyleSheetChanged` khi đó tính lại chiều cao tối ưu của các dòng có dữ liệu. Các kiểm tra trong test giữ nguyên, không nới. `ScPrintFunc` không đổi.

## Chi tiết từng mục

- **8:** trong `pdffilter.cxx`, một lần xuất có `SelectionOnly` mà FilterData chỉ chứa `Booklet`/`BookletKeepPageSize` được xử lý như "Xuất PDF" thẳng, tức là thêm `SheetRange` các trang tính đang chọn.
  - Không đổi: hộp Tùy chọn PDF, `--convert-to`, Writer/Slides/Draw.
- **13:**
  - `PDFExport`: bảng tính chỉ tạo dấu trang khi FilterData có `ExportBookmarks`. Riêng PDF/UA vẫn có dấu trang.
  - `pdffilter`: bảng tính không đọc khóa `ExportBookmarks` của hồ sơ người dùng (khóa này dùng chung với Writer).
  - Hộp Tùy chọn PDF của Sheets: mặc định tắt, nhớ lựa chọn trong phiên, không ghi vào hồ sơ. Nhờ vậy thiết lập của Writer không bị đổi.
- **14:** trong `SvxHFPage::Reset`, đầu trang hoặc chân trang đang tắt giờ hiện khoảng cách, chiều cao và lề có trong set. Nếu set không có giá trị (bằng 0) thì dùng mặc định như khi không có set: Calc 0,25 cm, Writer 0,50 cm, chiều cao 0,50 cm.
  - Ngoài ra, trước đây bấm OK khi chân trang đang tắt sẽ ghi số 0 ngược vào kiểu trang. Lỗi này hết theo.
- **15a:**
  - `GetStatePageStyle` không còn làm mờ `SID_HFEDIT`.
  - Hộp thoại luôn có các thẻ như khi cả đầu trang và chân trang đều bật.
  - Khi bấm OK, `SwitchOnEditedHeaderFooter` bật phần nào đang tắt mà chữ đã được sửa thành không rỗng. Phần không sửa vẫn tắt, nên chân trang "Trang N" không tự hiện chỉ vì mở hộp thoại.
  - Sau đó gọi `PageStyleModified`.
- **15b/c:**
  - `notebookbar.ui`: trong `gdLayoutPage`, nút ở cột 6 và "Thu phóng khi in" sang cột 7. Trong `gdPrintPage`, thêm `bxPrintHstPageNumbers` với `kinds=MMMMM`.
  - `ScPreviewShell` thực hiện và trả trạng thái cho `SID_HST_PAGE_NUMBERS` (`prevwsh.sdi`).
  - Có chuỗi tiếng Việt cho nút mới.
  - `ribbon-v3-later.json`: dùng kiểu `items_after` mới. `ribbon_v3_tree_check.py` xử lý kiểu này và báo lỗi khi mỏ neo không tồn tại. `EXPECTED_TOTALS` thành 1642.
  - `check-ribbon-v3-parity.py`: thêm bản vá mới vào `LATER_PATCHES`. Test cũ `test_sheets_page_number_toggle_patch` cập nhật theo vị trí mới.
- **15d:**
  - Hộp thoại: nếu lựa chọn khác với kiểu trang thì nhớ trong phiên; nếu trùng thì xóa phần đã nhớ. Ô đánh dấu bắt đầu từ giá trị đã nhớ.
  - "Xuất PDF" và "Xuất PDF dạng sách" của bảng tính gửi `HstPageNumbers`.
  - Mô tả mở rộng của ô (`.ui` và `vi filter/messages.po`) đã cập nhật.

## Kiểm tra đã chạy

- Áp series trên cây sạch dựng từ tarball 26.8.3.1 (kèm translations và dictionaries) trong scratchpad: **636/636 bản vá áp với `--fuzz=0`**. Kết quả trùng với cây làm việc.
- `check-ribbon-v3-parity --tree`: 0 lỗi.
- `check-ribbon-layout --tree`: 0 lỗi (83/338/1642).
- `check-ribbon-large-icons`: 0.
- gla11y (`gla11y-fresh-tree.sh`): 0 lỗi nghiêm trọng ở mọi module. `pdfgeneralpage.ui`: 0 lỗi nghiêm trọng.
- `check-keytips-parity`: offline 0 lỗi. Với `--tree` có 1 FAIL "calc ViewLabel: PrintPreview", **có sẵn từ trước** (báo cáo 04/12 đã ghi nhận). KeyTip NU của nút mới không xung đột.
- Unit:
  - `test_sheets_pdf_export_choices_patches.py` (mới, 7 test) và `test_sheets_page_number_toggle_patch`: OK.
  - `test_ribbon*`, `*keytip*`, `*sheets*`, `*tooltip*`, `*feature_search*`: OK.
  - Toàn bộ unit (`unittest discover`): 3610 test OK, 21 bỏ qua. `check-doc-links`: OK.

## Dọn dẹp

- Đã xóa worktree `/home/wt/106-sheets-pdf`. Nhánh vẫn còn trên origin.
- Đã xóa cây tạm trong scratchpad.
- soffice headless (cổng 2106) dùng để phát lại test đã tắt.
- Không gửi job nào vào hàng đợi build.


## Sửa lỗi 15a phát hiện trên HST3 (06/12)

**Lỗi:** trong hộp "Đầu trang và chân trang", bấm OK mà không sửa gì, hoặc chỉ sửa đầu trang, thì chân trang "Trang 1" tự bật.

**Nguyên nhân (đã chứng minh bằng mã):**
- `SwitchOnEditedHeaderFooter` coi một phần là "đã sửa" khi `ScPageHFItem::operator==` báo khác. Hàm này gọi `ScGlobal::EETextObjEqual`, rồi tới `EditTextObjectImpl::Equals`, và hàm này **so cả đơn vị đo (metric)** của đối tượng chữ.
- Hai bên dùng hai pool khác đơn vị:
  - Ô soạn của hộp thoại tạo pool riêng (`ScEditWindow::makeEditEngine` gọi `EditEngine::CreatePool()`, đơn vị twip).
  - Chữ của kiểu trang nằm trong pool soạn thảo của tài liệu (`ScPoolHelper::GetEditEnginePool`, đặt `Map100thMM`).
- Vì vậy chân trang "Trang N" không ai đụng tới, khi hộp thoại trả về, vẫn bị coi là khác bản gốc. Nó lại không rỗng, nên bị bật.

**Cách sửa (sửa thẳng bản vá chưa phát hành `hst-sheets-header-footer-always-editable.patch`):**
- "Đã sửa" giờ là nội dung chữ: các đoạn, loại và vị trí trường (`AreaContent`), không phụ thuộc pool hay đơn vị đo. Chỉ đổi định dạng thì không bật phần nào.
- Hàm mới `sc::pagenumbers::IsHeaderFooterTextChanged`: nếu OK mà không đổi chữ, định dạng hay trường, thì không gọi `ModifyStyleSheet` và không đánh dấu tài liệu đã sửa.

**CppUnit:** `testHstHeaderFooterAlwaysEditable` (đích `CppunitTest_sc_pdf_export`, chưa chạy). Test mô phỏng đầu ra của hộp thoại qua một `ScHeaderEditEngine` có pool riêng, như `ScEditWindow`, rồi kiểm:
- Chứng minh nguyên nhân: chân trang không sửa mà đi qua hộp thoại thì `operator==` cho kết quả khác.
- Ba ca:
  1. OK không sửa gì: không đổi gì, không bật phần nào.
  2. Chỉ sửa đầu trang: chỉ đầu trang bật, PDF có chữ vừa gõ và không có "Page".
  3. Chỉ sửa chân trang: chỉ chân trang bật.
- Phần "không đánh dấu tài liệu đã sửa" được kiểm qua giá trị trả về của `IsHeaderFooterTextChanged`, là điều kiện duy nhất để `docsh4` gọi `SetDocumentModified`.

**Kiểm tra:** series áp lại toàn bộ với `--fuzz=0` từ tarball, kể cả bản vá đã sửa và bản vá sau nó. Unit Python đạt. Commit 46a355bb, đã đẩy; chưa gộp, chưa build.

## Câu hỏi

1. 15a: hộp "Đầu trang và chân trang" giờ **luôn** có cả hai mục, kể cả khi chỉ một phần đang bật. Phần nào được gõ chữ thì tự bật, giống Excel. Có giữ cách này không, hay chỉ mở đủ hai mục khi cả hai cùng tắt?
2. 15d: "nhớ" nghĩa là nhớ lựa chọn khác với kiểu trang, và áp cho mọi bảng tính được "Xuất PDF" trong phiên. Lựa chọn "không in" cũng ẩn cả chân trang tự soạn. Có đúng ý không?
3. 13: lựa chọn "Xuất dấu trang" của Sheets chỉ nhớ trong phiên, không lưu vào hồ sơ, vì khóa này dùng chung với Writer. Có cần lưu riêng cho Sheets (thêm khóa vào officecfg) không?

Status: DONE_WITH_CONCERNS
Summary: Đã làm đủ 7b, 8, 13, 14, 15a–d thành 7 bản vá mới, mỗi mục một commit, đã đẩy nhánh. Series áp fuzz 0, các bộ kiểm ribbon/keytips/gla11y/unit đạt. Phần C++ chưa build, chờ build rc.
Concerns: CppUnit (sc_pdf_export, filter_pdf) đã viết nhưng chưa chạy. Chưa chụp ảnh giao diện thật vì không có bản build.
