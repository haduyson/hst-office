# Ghi chú phát hành 1.0.5 bản cuối (lần 2): khớp rc/1.0.5-test @ bd992f26

**Status: DONE**

## Kết quả

- Nhánh `docs/release-notes-final2-1.0.5` @ `1bd1cf1b` (commit thứ hai `1bd1cf1b` thêm 2 hạn chế Tự tạo danh sách và bỏ `.otp`, theo trả lời của điều phối viên; commit đầu `b71b1a21`) (tách từ `origin/docs/release-notes-final-1.0.5` @ 1e1ea7c6), đã đẩy. Hai commit, sửa 2 tệp: `docs/releases/v1.0.5.md` và thẻ `#v1.0.5` trong `website/office.hasontech.vn/diem-moi/index.html`. Hai bản cùng nội dung.
- Không đổi VERSION, không gộp main, không triển khai web. Thẻ vẫn "Sắp phát hành".
- Đã xóa worktree `/home/wt/notes-final2-105`.
- **Phát hiện khi đối chiếu web thật:** `diem-moi/index.html` **chưa** được đưa lên ngày 04/12. Web vẫn phục vụ bản của `origin/main` (Last-Modified 03/12, 20:57 +07). 9 tệp còn lại thì đã lên đúng byte (04/12, 13:38 +07). Đã chú thích trong `plans/reports/docs-261204-1330-web-deploy-list.md`. Tệp còn phải đưa lên là `diem-moi/index.html` @ 1bd1cf1b, SHA-256 `b2062be2d6daaff7f7ea9ea8eba5ced2b45dd452fde95bd58797971fbb7dcfad`, 106248 byte, giữ tới lúc phát hành.

## Các câu đã đổi (giống nhau ở Markdown và HTML)

| Mục | Trước | Nay | Bằng chứng |
|---|---|---|---|
| Writer ▸ Lưu thành mẫu | "Chọn định dạng mẫu thì hộp lưu mở sẵn ở thư mục mẫu" | Thêm: chọn định dạng mẫu rồi bấm Duyệt hoặc bấm đúp; tệp lưu đúng đuôi .dotx/.xltx/.potx/.ott/.ots (không ghi .otp); lệnh **Lưu dạng mẫu** mở hộp **Lưu thành mẫu** đã chọn sẵn "Mẫu của tôi"; mẫu hiện ngay trong "Mẫu của tôi" ở Tệp tin ▸ Mới, Trình quản lý mẫu và Từ mẫu… của Trang bắt đầu | tester rc3 F(1)(3)(4) trên Linux và Windows; fullstack-2230-template-save-ooxml-ext (Windows 48/48, Linux 98/98); merge bd992f26 |
| Writer ▸ Ảnh trên dòng chữ | "nhấn Enter khi ảnh đang chọn để xuống dòng mới" | Enter/End/mũi tên phải/gõ chữ đưa con trỏ ra sau ảnh; Home/mũi tên trái/mũi tên lên đưa ra trước; bấm chỗ trống dưới ảnh đặt con trỏ cạnh ảnh; ảnh thứ hai nằm dưới ảnh 1 | fullstack-1600-writer-image-cursor (hành vi của patch); tester rc3 G đạt trên cả hai máy |
| Sheets ▸ Xuất PDF | giữ nguyên câu "xuất các trang tính đang chọn" | nay đúng thật | fullstack-2230-sheets-direct-pdf (sửa sau khi rc3 phát hiện nút xuất cả sổ); merge 8ef542d0; CppunitTest_filter_pdf đạt ở bd992f26 |
| Sheets (mới) | — | Bảng tính mới không in tên trang tính và "Trang N"; nút **Số trang** (Bố trí trang ▸ Thiết lập trang, có ✓); ô **In số trang** trong Tùy chọn xuất PDF…, mặc định tắt; tài liệu và mẫu có sẵn giữ đầu, chân trang | fullstack-1600-sheets-pdf-sheetname, -1700-page-number-toggle; tester rc3 M, N đạt |
| Sheets ▸ Mở bảng tính lớn | "cửa sổ vẫn vẽ lại bình thường, không còn để trống" | "cùng thanh tiến trình, thay vì ứng dụng đứng im không báo gì" | tester rc2 F: sau khi tính xong vẫn có quãng cửa sổ xám 3–11 giây, nên câu cũ nói quá |
| Biểu mẫu BHXH | 33 mẫu, giữ bố cục | Thêm: ngôn ngữ vi-VN; TK1-TS không còn trang trắng; mẫu Bảng tính không in tên trang tính hay "Trang N", kể cả trang tính người dùng thêm vào | fullstack-1650-bhxh-sheets-no-header, -1830-bhxh-blank-pages-lang; merge de0e7fe0 |
| Giao diện (mới) | — | Nhãn: Chèn hàng phía trên/dưới, Chèn cột bên trái/phải; Tăng/Giảm thụt lề; "Phần" (Tìm tính năng); "Xóa định dạng" ở biểu đồ | fullstack-1330-labels-review; merge a0fd3c58; unit `test_vi_feature_search_labels` |
| Tự sửa ▸ Alt+Shift+F10 | giữ nguyên | — | tester rc2 A đạt trên Linux và Windows; rc3 đạt trên Linux. Phím trên macOS chỉ có bằng chứng từ cấu hình phím tắt (`F10_SHIFT_MOD2`) |
| Hạn chế đã biết (thêm 6 mục) | — | nút Đầu trang và chân trang mờ ở bảng tính mới tới khi bật Số trang; xlsx nhiều công thức: cửa sổ có thể chậm hiện vài chục giây; Xuất PDF dạng sách xuất cả sổ; B09-TS/B02-TS in vài trang gần trắng như tệp gốc; gõ chữ khi ảnh đang chọn chèn chữ sau ảnh, không thay ảnh; Tự tạo danh sách: `i) abc` ra La Mã hoa "I)", Enter ở dòng trống sau Ctrl+Z có thể tạo lại danh sách ở dòng `1. abc` phía trên | tester rc3 câu hỏi 3; rc2 F (tiêu đề cửa sổ hiện sau 21,5 s); câu hỏi 2 của fullstack-2230-sheets-direct-pdf; fullstack-1830 mục C; hành vi của patch ảnh; tester rc2 mục A |

Các câu còn lại đã đối chiếu và để nguyên. Phần .docx rất dài khớp `docs/PERFORMANCE_LARGE_FILES.md` và commit 3601acd8. Lời dẫn của thẻ HTML vẫn đúng nên không sửa.

## Kiểm tra

- `scripts/check-doc-links.py`: ok (131 tệp).
- Chạy từ `tests/unit`: `test_fill_update_manifest_hashes`, `test_privacy_links`, `test_update_installer`, 44 test OK. Chạy từ gốc repo thì lỗi import `_paths`; đó là do cách chạy, không phải lỗi test.
- `tests/brand/test-readme-version.py`: 3 test OK.
- Thẻ HTML: thẻ mở và đóng cân nhau. So từng gạch đầu dòng giữa Markdown và HTML: nội dung trùng nhau. Chỉ khác chỗ đã có từ trước: phần Cài đặt ở Markdown là đoạn văn, ở HTML là danh sách; liên kết Quyền riêng tư ở Markdown là URL đầy đủ, ở HTML là liên kết nội bộ.
- Web thật (`curl | sha256sum`): 9/10 tệp của lượt 04/12 khớp; `diem-moi/index.html` = bản của main.

## Trả lời của điều phối viên (đã xử lý)

1. `diem-moi/index.html` giữ tới lúc phát hành.
2. Kiểm cuối trên HST4 với bd992f26 do điều phối viên chạy.
3. Đã thêm hai hạn chế của Tự tạo danh sách vào cả hai bản.
4. Đã bỏ `.otp` khỏi ghi chú.

Không còn câu hỏi mở.
