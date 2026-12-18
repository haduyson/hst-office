# HST Sheets: PDF/bản in in "Trang tính 2" ở đầu trang (chặn 1.0.5)

## Nguyên nhân gốc

- Chữ "Trang tính 2" là **đầu trang (header) mặc định** của kiểu trang "Mặc định", tạo cho mọi bảng tính mới tại
  `sc/source/core/data/stlpool.cxx:331-341` (`ScStyleSheetPool::CreateStandardStyles`): vùng giữa đầu trang là
  trường `SvxTableField` (= `&A`, tên trang tính). Chân trang `:343-354` là "Trang <số trang>".
  Đây là mặc định gốc của LibreOffice; không bản vá HST nào đổi nó.
- Không phải lỗi của tính năng "Trang tính đang chọn": nó xuất đúng một trang tính, nhưng kiểu trang lại in tên trang tính lên trang.
- Có thêm một nơi phụ chứa tên trang tính: **dấu trang (bookmark/outline) của PDF**, tạo ở `sc/source/ui/unoobj/docuno.cxx:2416-2422`
  khi bật "Xuất dấu trang" (mặc định bật). Nó chỉ hiện ở ngăn Dấu trang của trình xem, không in lên trang.
  PDF không có Title metadata. Chưa sửa phần này (xem câu hỏi 2).

## Trước / sau (giao diện thật Linux + Xvfb, hồ sơ sạch)

Cách thử: .deb rc q261204-133110-e1ac (ff83b766). Bảng tính mở bằng thẻ "Bảng tính" ở Trung tâm khởi động,
thêm "Trang tính2" có dữ liệu, chọn trang tính 2. Xuất (a) toàn bộ, (b) `SheetRange=2` ("Trang tính đang chọn"),
(c) `SelectionOnly` (nút "Xuất PDF"). Rút chữ bằng `pdftotext`. Bản "sau" là overlay sc của q261204-160035-1c9b áp lên cùng .deb.

| | Trước | Sau |
|---|---|---|
| Kiểu trang Mặc định | Đầu trang bật, `[ ][Tên trang tính][ ]`; chân trang bật, "Trang 1" | Đầu trang tắt, rỗng; chân trang tắt, nội dung "Trang N" giữ sẵn |
| (b) trang tính 2 | `Trang tính2` / dữ liệu / `Trang 1` | chỉ dữ liệu |
| (a) toàn bộ | mỗi trang có tên trang tính + "Trang N" | chỉ dữ liệu |
| (c) nút Xuất PDF | `Trang tính2` / dữ liệu / `Trang 1` | chỉ dữ liệu |
| Bật "Hiện chân trang" trong hộp Thiết lập trang (bấm tay trên giao diện) | — | PDF có "Trang 1", không có tên trang tính |

Ảnh và PDF nằm trong `plans/reports/assets/sheets-pdf-sheetname-105/`:
- `truoc-xem-truoc-ban-in.png`: xem trước bản in có "Trang tính2" ở đầu trang và "Trang 1" ở chân trang.
- `sau-xem-truoc-ban-in.png`: trang sạch.
- `sau-hien-chan-trang.png`: hộp Thiết lập trang, mục Chân trang, ô "Hiện chân trang".
- Các tệp `truoc-trang-tinh-2.pdf`, `sau-trang-tinh-2.pdf`, `sau-bat-chan-trang.pdf`.

## Sửa

Nhánh `fix/sheets-pdf-no-sheetname-1.0.5` (tạo từ origin/rc/1.0.5-test ff83b766) đã được đẩy lên; chưa gộp vào rc, VERSION không đổi. Các commit:
1ad1ccda, e8a2b4c0, 1a06fe03.

- Bản vá mới `patches/libreoffice/hst-sheets-new-workbook-no-header-footer.patch`, nối cuối `series`. Không sửa bản vá cũ nào.
  - `stlpool.cxx`: kiểu trang "Mặc định" của bảng tính mới đặt `ATTR_PAGE_ON=false` cho cả đầu trang lẫn chân trang, giống Excel.
    Đầu trang để rỗng, nên bật lại cũng không hiện tên trang tính. Chân trang giữ nội dung "Trang N".
    Kiểu trang "Báo cáo" không đổi.
  - **Cách bật/tắt số trang:** dùng cơ chế sẵn có. Mở hộp **Thiết lập trang** (Tệp tin → In → Thiết lập trang, hoặc nút mở rộng
    của nhóm Tùy chọn trang tính), vào mục **Chân trang**, đánh dấu **Hiện chân trang**. Thiết lập này lưu cùng tệp và dùng chung cho bản in,
    hộp Tùy chọn PDF và nút Xuất PDF. Không cần thêm giao diện mới. Tôi chọn cách này vì nó ít xâm lấn nhất và đúng nghĩa
    (số trang là thuộc tính của kiểu trang, không riêng của PDF).
  - Mặc định số trang là TẮT, như Excel. Cách này không ảnh hưởng mẫu HST hay mẫu BHXH (lý do ở phần dưới).
- Tệp và mẫu có sẵn giữ nguyên đầu trang và chân trang đã lưu:
  - Khi nhập ODF, kiểu trang được đặt lại theo đúng nội dung tệp (`XMLTextMasterPageContext` gọi `setAllPropertiesToDefault`, sau đó áp nội dung tệp).
  - Khi xuất ODF, đầu trang đang tắt được ghi `style:display="false"`.
  - xls/xlsx đặt `HeaderIsOn/FooterIsOn` theo nội dung tệp.
  - Kết quả: 24 mẫu .ots BHXH vẫn có đầu trang `<text:sheet-name>` như trước. Các mẫu Sheets HST sinh từ json vẫn có đầu trang/chân trang bật nhưng rỗng như trước.
- Test (CppUnit `CppunitTest_sc_pdf_export`):
  - `testHstNewWorkbookPrintsNoSheetName`: bảng tính mới có đầu trang và chân trang tắt, đầu trang rỗng.
    Xuất `SheetRange=2` không chứa "Trang tính 2" hay "Page". Bật chân trang thì có "Page 1". Bật đầu trang vẫn không có tên trang tính.
  - `testHstSavedHeaderFooterKept`: trạng thái "tắt" giữ nguyên qua lưu và mở lại ODS. Đầu trang có trường tên trang tính do người dùng bật vẫn giữ sau khi lưu và mở lại, và vẫn in ra.
  - Hai test upstream phụ thuộc mặc định cũ:
    - `testTdf120190`: trang giờ chỉ còn hai dòng của ô.
    - `testExportFitToPage_Tdf103516`: test tự bật lại đầu trang "First Sheet" và chân trang "Page 1" để giữ hình học trang mà số trang của test đã được đo theo.
  - Hai uitest upstream (`tdf144940`, `tdf142763`) được sửa để bật đầu trang/chân trang trước. Hàng đợi build không có đích UITest, nên chưa chạy hai test này.
- Ghi chú phát hành: thêm một mục vào `docs/releases/v1.0.5-sheets-parity-notes-draft.md`.

## Kết quả build/test

- Build Linux `--modules sc` q261204-160035-1c9b (commit 1ad1ccda, đây là lượt build nặng duy nhất):
  17/19 test đạt, trong đó có `testHstNewWorkbookPrintsNoSheetName` (test chính).
  Hai test hỏng là lỗi của chính test, đã sửa ở e8a2b4c0:
  - `testExportFitToPage_Tdf103516`: đầu trang/chân trang bật nhưng rỗng thì cao khác bản cũ. Test giờ ghi lại nội dung chữ cũ.
  - `testHstSavedHeaderFooterKept`: `insertTextContent` cần con trỏ văn bản (`createTextCursor`), không nhận `getEnd()`.
- **Lượt test lại** q261204-161644-b9e6 (commit 1a06fe03, `--modules sc --no-package`, điều phối viên cho phép):
  18/19 đạt. `testHstSavedHeaderFooterKept`, `testHstNewWorkbookPrintsNoSheetName` và `testTdf120190` đều qua.
  - `testExportFitToPage_Tdf103516` vẫn hỏng ở lệnh kiểm "A1:G50 vừa 1 trang khi co theo chiều rộng" (scpdfexport.cxx:387).
  - **Lỗi này có sẵn từ trước, không do bản vá này gây ra.** Bằng chứng: tôi chạy lại đúng kịch bản của test qua UNO
    (`plans/reports/assets/sheets-pdf-sheetname-105/fit-geometry-replay.py`, hồ sơ sạch, headless) trên bản rc ff83b766 chưa vá,
    tức là còn đầu trang/chân trang mặc định cũ. Kết quả như sau:

    | Khổ giấy | rc chưa vá | bản vá, test bật lại đầu/chân trang |
    |---|---|---|
    | A4 | 2 trang, co theo chiều rộng còn 1 | 2 trang, co còn 1 |
    | Letter | 2 trang, co **vẫn 2** | 2 trang, co **vẫn 2** |

  - Như vậy, khi test bật lại đầu/chân trang, hình học trang giống hệt bản chưa vá. Môi trường CppUnit dùng en-US (khổ Letter),
    nên bản HST chưa vá cũng hỏng test này. Hàng đợi HST trước đây chưa từng chạy `CppunitTest_sc_pdf_export`, nên chưa ai thấy.
    Nguyên nhân khả dĩ là phông hoặc chiều cao dòng mặc định của HST khác upstream; tôi chưa xác minh.
    Tôi không nới test này cho qua; cần một lượt chạy trên rc chưa vá (`build-queue.sh compare`) nếu muốn xác nhận trực tiếp.
- Ngoài ra, tôi đã rà các test khác trong sc/qa có tạo tài liệu mới rồi đọc header/footer hoặc đếm trang: không thấy test nào khác phụ thuộc mặc định cũ.
  Các test API (`scheaderfootercontentobj`, `sceditfieldobj_header`, `scheaderfieldsobj`) chỉ ghi nội dung, không kiểm tra trạng thái bật/tắt.

## Lưu ý

- Hộp Thiết lập trang gốc của LibreOffice (`svx/source/dialog/hdft.cxx:355-418`, `SvxHFPage::Reset`) không nạp khoảng cách và chiều cao
  khi chân trang đang tắt. Vì vậy khi bật "Hiện chân trang", "Giãn cách" hiện 0,00 cm thay vì 0,25 cm, và chân trang nằm sát vùng dữ liệu.
  Số trang vẫn in đúng. Upstream cũng như vậy với mọi đầu trang/chân trang đã tắt. Có thể sửa bằng một bản vá nhỏ ở svx
  (nạp giá trị từ set kể cả khi tắt), nhưng cần build svx.
- Trong lúc dọn, tôi thấy một tiến trình `soffice.bin` khác (PID 1464728, hồ sơ `scratchpad/deb/prof/p1`) không do phiên này mở. Tôi không đụng vào.
- Đã xóa worktree `/home/wt/pdf-sheetname-real-105`. Nhánh còn trên origin và trong repo local.

## Quyết định của chủ dự án (qua điều phối viên)

- Ô bật/tắt số trang cho 1.0.5 là ô "Hiện chân trang" có sẵn. Không thêm ô trong hộp Tùy chọn PDF.
- Đưa vào **danh sách 1.0.6**. Tôi chưa ghi vào `docs/BACKLOG.md` vì tệp này đang có thay đổi chưa commit của phiên khác trên main; đề nghị điều phối viên thêm:
  - Khoảng cách chân trang 0,00 cm khi bật "Hiện chân trang" (svx `SvxHFPage::Reset`, `hdft.cxx:355-418`).
  - Dấu trang PDF theo tên trang tính khi xuất Sheets (`docuno.cxx:2416`).
- Mẫu Sheets BHXH (đầu trang có tên trang tính) đã giao cho agent khác. Phiên này không đụng tới.
- Phát sinh mới: lỗi có sẵn của `testExportFitToPage_Tdf103516` trên khổ Letter (xem phần Kết quả build/test).

## Câu hỏi còn mở

- Có cần một lượt chạy `CppunitTest_sc_pdf_export` trên rc chưa vá để xác nhận trực tiếp lỗi fit-to-page có sẵn từ trước không,
  hay bằng chứng phát lại qua UNO là đủ?

Status: DONE_WITH_CONCERNS
