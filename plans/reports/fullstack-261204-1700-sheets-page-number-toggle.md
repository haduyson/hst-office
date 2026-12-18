# HST Sheets: bật/tắt số trang ở ribbon và trong hộp Tùy chọn PDF (1.0.5)

## Kết quả

Status: DONE_WITH_CONCERNS (đủ tính năng, đã thử trên giao diện thật; còn một sửa nhỏ chưa chạy runtime, xem phần Lưu ý)

Nhánh `feat/sheets-page-number-toggle-1.0.5` (tạo từ origin/fix/sheets-pdf-no-sheetname-1.0.5 @1a06fe03, nhánh gốc chưa đổi nên không cần rebase) đã được đẩy lên. Các commit: 9a89bcd6, 7c8c0b42, addc1ce5, e73e02f8. Chưa gộp vào rc, VERSION không đổi. Patch mới `patches/libreoffice/hst-sheets-page-number-toggle.patch` nối cuối `series`, không sửa patch cũ nào. Mặc định giữ nguyên: tài liệu mới không in số trang.

1. **Ribbon Sheets, thẻ Bố trí trang ▸ Thiết lập trang:** nút **Số trang** (`.uno:HstPageNumbers`) đứng sau "Thu phóng khi in".
   - Nút sáng (có dấu chọn) khi kiểu trang của trang tính đang xem đang in chân trang. Bấm một lần để bật hoặc tắt, giống ô "Hiện chân trang". Mỗi lần bấm là một bước hoàn tác, Ctrl+Z hoàn tác được.
   - Khi bật mà chân trang trống, chân trang được điền "Trang <số trang>" ở giữa. Chân trang đã có nội dung (người dùng tự soạn hoặc lưu trong tệp) thì **không bị ghi đè**, nút chỉ bật hoặc tắt việc hiện nó.
   - Khoảng cách chân trang giữ theo kiểu trang. Đã đo: 0,25 cm, cao 0,75 cm. Nút bị khóa khi tài liệu chỉ đọc hoặc dùng chung.
   - Tooltip: "In số trang ở cuối mỗi trang của trang tính" kèm câu mô tả. KeyTip: Alt, P, **NU** (cùng chữ với nút Số trang của Word; đã mô phỏng, NU không đụng chữ nào trên thẻ). Biểu tượng `cmd/lc_insertpagenumberfield`, chính là biểu tượng "Số trang" của Writer.
   - Tìm tính năng có các từ khóa: "số trang", "in số trang", "page number", "đánh số trang", "chân trang"…
2. **Hộp Tùy chọn PDF (chỉ hiện với Sheets), mục Phạm vi:** thêm ô **In số trang (N)**.
   - Trạng thái ban đầu theo kiểu trang của trang tính đang xem: tắt ở tài liệu mới, bật nếu chân trang đang bật.
   - Ô chỉ có tác dụng cho lần xuất đó. Dữ liệu chỉ được gửi cho bộ xuất (FilterData `HstPageNumbers`) khi người dùng đổi so với kiểu trang, và không lưu vào hồ sơ người dùng.
   - Cách làm không bật chân trang tạm thời rồi khôi phục: `ScPrintFunc` hiện hoặc ẩn chân trang **ngay lúc dựng trang** cho lần xuất đó (`ScPrintOptions::GetPageNumbers`). Vì vậy kiểu trang, ngăn hoàn tác và cờ "đã sửa" của tài liệu không bị đụng tới, kể cả khi xuất bị lỗi. Phân trang được tính theo chân trang đã bật hoặc tắt.
   - Chân trang trống thì in "Trang N"; chân trang có nội dung thì in đúng nội dung đó.
   - Nút "Xuất PDF" (xuất thẳng) và lệnh In vẫn theo kiểu trang như trước.
3. Ghi chú phát hành `docs/releases/v1.0.5-sheets-parity-notes-draft.md` đã ghi nút Số trang và ô In số trang.

## Ảnh (Linux + Xvfb, .deb q261204-133110-e1ac + overlay q261204-172226-4b42, hồ sơ sạch)

Các tệp nằm trong `plans/reports/assets/sheets-page-number-toggle-105/`:
- `ribbon-bo-tri-trang-so-trang-tat.png`: thẻ Bố trí trang, nút "Số trang" đang tắt.
- `ribbon-so-trang-bat-tooltip.png`: nút đã bật (sáng) và tooltip tiếng Việt.
- `hop-tuy-chon-pdf-mac-dinh.png`: hộp Tùy chọn PDF với ô "In số trang (N)" chưa chọn (tài liệu mới).
- `hop-tuy-chon-pdf-in-so-trang.png`: ô đã được đánh dấu trước khi bấm Xuất.
- `hop-tuy-chon-pdf-khi-kieu-trang-bat.png`: sau khi bật nút trên ribbon, hộp mở lại với ô đã được đánh dấu sẵn.
- `pdf-ket-qua-trang-1.png` và `ketqua-in-so-trang.pdf`: PDF xuất từ hộp thoại, có "Trang 1" và "Trang 2" (pdftotext). Sau lần xuất, `FooterIsOn` của tài liệu vẫn là False.
- Các `*.pdf` còn lại là đầu ra của test runtime (switch-on, own-footer, option-on, option-off…).

## Test

- CppUnit `CppunitTest_sc_pdf_export` (q261204-172226-4b42): `testHstPageNumbersSwitch` và `testHstPdfPageNumbersOption` **đạt**.
  - `testHstPageNumbersSwitch` kiểm: bật và tắt bằng lệnh, "Page 1" có hoặc không có trong PDF, tham số True, Undo, chân trang trống được điền, chân trang tự soạn không bị ghi đè.
  - `testHstPdfPageNumbersOption` kiểm: tùy chọn bật và tắt, kiểu trang không đổi, `isModified` vẫn false.
  - Run 21, hỏng 1: `testExportFitToPage_Tdf103516`. Test này **đã hỏng sẵn trên nhánh nền**: lần build q261204-161644-b9e6 của fix/sheets-pdf-no-sheetname@1a06fe03 cũng hỏng đúng assertion đó (`/Count 1`). Đây là test do nhánh nền sửa, tôi không đụng vào.
- Python-UNO `tests/runtime/check-sheets-page-numbers.py`, chạy trên bản .deb + overlay, đọc PDF bằng pdftotext: **15/15 PASS**. Test kiểm cả trường hợp xuất lỗi (ghi PDF vào một đường dẫn nằm dưới một tệp): tài liệu vẫn không đổi.
- Tĩnh:
  - `check-ribbon-v3-parity --tree`: 0 lỗi.
  - `check-ribbon-layout --tree`: 0 lỗi, 83/338/1641; tổng được nâng trong `ribbon_v3_tree_check.py`.
  - `check-ribbon-large-icons`: 0.
  - gla11y của `modules/scalc` và `filter`: 0 lỗi nghiêm trọng.
  - `check-keytips-parity`: offline đạt. Ở chế độ `--tree` có 1 FAIL "calc ViewLabel: PrintPreview", **có sẵn từ trước**: chạy trên cây không có patch của tôi cũng ra lỗi này.
  - Unit: `test_ribbon*` 441 OK, tooltips, feature_search, `*sheets*`, keytips, extension đều OK. Test mới `tests/unit/test_sheets_page_number_toggle_patch.py` 7/7 OK.

## Lưu ý

- **Số lượt build:** lượt build nặng duy nhất là q261204-170339-bc2d (Library_merged, filter, sc). Lượt này **hỏng** vì thiếu header (`svx/setitem.hxx`; đúng ra phải là `svx/pageitem.hxx`). Tôi sửa rồi chạy thêm **một lượt sc tăng dần** (q261204-172226-4b42), lượt này đạt.
- **Sửa sau cùng chưa chạy runtime:** trên giao diện thật tôi thấy khi bật Số trang, nút "Đầu trang và chân trang" vẫn mờ cho tới khi cập nhật lại. Commit e73e02f8 thêm `Invalidate(SID_HFEDIT)` trong `ScDocShell::PageStyleModified` (một dòng). Lượt build thứ ba để kiểm sửa này bị bộ phân quyền chặn, nên sửa này **chưa được build hay chạy**. Build tích hợp chung sau này sẽ biên dịch nó; chỉ `docsh4.cxx` đổi.
- Overlay không chứa `notebookbar.ui` và `pdfgeneralpage.ui` mới, cũng không chứa `.mo` tiếng Việt (lỗ hổng của build tăng dần). Để chụp ảnh, tôi lấy hai tệp .ui từ instdir của slot 1 (chỉ đọc) và tự dựng `sc.mo`/`flt.mo` (bản .mo cũ cộng các chuỗi mới). Build sạch sẽ tự tạo các tệp này.
- Đã dọn: worktree `/home/wt/pagenum-toggle-105` đã xóa; Xvfb :171 và soffice do tôi mở đã tắt; các cây nguồn tạm trong scratchpad đã xóa. Xvfb :163 có sẵn (không do phiên này mở) tôi không đụng.

## Câu hỏi cho chủ dự án

1. Nút "Số trang" đang đặt ở **cuối** nhóm Thiết lập trang, sau "Thu phóng khi in", để dùng được cơ chế `items_append` của `ribbon-v3-later.json`. Có muốn chuyển lên **ngay sau "Đầu trang và chân trang"** không? Việc này cần thêm kiểu chèn giữa nhóm vào `ribbon_v3_tree_check.py`.
2. Nút và ô PDF hiểu "số trang" là **chân trang**: bật hoặc tắt cả chân trang, không chèn trường số trang vào chân trang đã có nội dung khác. Nếu chân trang tự soạn không có số trang thì nút chỉ hiện nội dung đó. Có muốn trường hợp này tự thêm "Trang N" vào ô trống (trái hoặc phải) của chân trang không?
3. Ô "In số trang" trong hộp PDF chỉ áp cho lần xuất. Có muốn nút "Xuất PDF" (xuất thẳng) cũng nhớ lựa chọn này trong phiên không? Hiện nút đó luôn theo kiểu trang.
4. Có muốn thêm nút Số trang vào thẻ ngữ cảnh "In" (Xem trước khi in) không? Hiện chưa thêm.
