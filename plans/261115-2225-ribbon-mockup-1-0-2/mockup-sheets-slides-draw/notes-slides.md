# Ghi chú hình mẫu thanh công cụ HST Slides

Trang: `hinh-mau-slides.html` (khoảng 1,04 MB, tự chứa). Mã dựng: `src-slides/` (`build.py`, `data_slides.py`, `engine.js`, `other_tabs.py`, `extra.css`, `body.html`, `icons.py`, `shoot.py`). Dựng lại: `python3 -I src-slides/build.py` (đọc nguồn trong `src-slides/`, dữ liệu dự án đã trích ở thư mục `scratchpad/d` của phiên, biểu tượng Colibre ở `scratchpad/gen/icons-new.json`). Chụp kiểm: `shoot.py` (cần Python có playwright, ví dụ `~/.claude/skills/.venv/bin/python3`).

## Bản 16/11/2026: áp quyết định của chủ sở hữu

Trang có khung "Thay đổi so với bản trước" ngay dưới tiêu đề, liệt kê từng thay đổi kèm lý do.

1. **Nhãn theo bề rộng giống bảng đo bộ trình chiếu tham chiếu.** Mỗi thẻ có `tiers` (mức của từng nhóm ở 1366/1485/1920). Engine bắt đầu từ mức của mốc (cửa sổ giữa hai mốc dùng mốc hẹp hơn), rồi mới chạy thang thu nếu thiếu chỗ. Ở ba bề rộng đo, chỉ thư viện Bố cục co theo chỗ còn lại.
2. **"Bố cục"** là tên thư viện (ô, tooltip "Bố cục: …", KeyTip L).
3. Không có nút Macro VBA (đã kiểm cả trang).
4. Chữ người dùng thấy không có tên sản phẩm tham chiếu, không có chữ "ribbon"; đã bỏ các đường dẫn tệp chứa chữ này ở phần nguồn.
5. **KeyTip giống bộ tham chiếu:** chữ của lệnh, nhóm thu và nút ↘ lấy từ `office-keytips-reference.json` (`apps.powerpoint`), tra theo tên nút tương ứng (`REF`, `LAUNCH_REF` trong `data_slides.py`); `build.py` dừng nếu tên không có trong dữ liệu. Chữ thẻ lấy từ `keytips-office-parity.json` (trùng bộ tham chiếu).
6. **Phím tắt giống bộ tham chiếu:** mọi dòng của `shortcuts-office-parity.json` cho bộ trình chiếu, kể cả dòng `deviation` (phím của bộ tham chiếu mà sản phẩm đang gán khác: Ctrl+Shift+C/V, F1, Ctrl+F1). Dán đặc biệt chỉ còn Ctrl+Alt+V.

## Kết quả đo (Chromium headless, không lỗi JS, không tràn trang ở 1366 và 375)

| Thẻ | 1366 | 1485 | 1920 |
|---|---|---|---|
| Trang đầu | Bảng tạm S, Trang chiếu L, Phông chữ L, Đoạn văn S, Bố cục C, Bản vẽ L, Chỉnh sửa L; 99,6 % | như 1366; 90,3 % | mọi nhóm L, Bố cục S (3 ô); 98,2 % |
| Chèn | Hình ảnh M, Minh họa M, Văn bản S, Ký hiệu C, còn lại L; 95,4 % | Minh họa M, Văn bản S, còn lại L; 90,9 % | tất cả L; 78 % |

S ở Bảng tạm và Đoạn văn nghĩa là đúng các nút bảng đo ghi "chỉ icon". Ở 1366 Trang đầu chỉ còn 4 px dư: nếu phông web không tải được, phông thay thế rộng hơn có thể làm Bản vẽ mất nhãn.

## Thay đổi cấu trúc để đủ chỗ cho nhãn
- Đoạn văn: Hướng chữ ▾ và Căn chữ ▾ thành cột riêng (Căn chữ ▾ gộp ba lệnh căn chữ theo chiều dọc), Giãn dòng lên hàng 1, bỏ khoảng trống giữa các cụm ở hàng 1.
- Bản vẽ: Căn chỉnh vào menu Sắp xếp ▾ (như nút Sắp xếp của bộ tham chiếu).
- Trang chiếu: nhãn ngắn "Nhân đôi", "Xóa"; tooltip giữ tên đầy đủ.
- Chèn ▸ Văn bản: thứ tự Hộp văn bản, Đầu trang và chân trang, Chữ nghệ thuật, Ngày giờ, Số trang chiếu, Đối tượng khác. Chèn ▸ Ký hiệu: Đối tượng công thức rồi Ký hiệu.

## Chỗ đã sắp xếp lại từ bản trước (vẫn giữ)
1. Thư viện Bố cục (`.uno:AssignLayout`) ở Trang đầu, giữa Đoạn văn và Bản vẽ; nút nhỏ "Bố trí ▾" cũ bỏ đi.
2. Nhóm Trang chiếu: Trang chiếu mới ▾, Nhân đôi trang chiếu, Xóa trang chiếu.
3. Sao chép định dạng về Bảng tạm; Xóa định dạng về hàng đầu Phông chữ; Dán đặc biệt trong menu Dán.
4. Chèn ▸ Văn bản bỏ cụm 5 biểu tượng không chữ.
5. Thiết kế, Chuyển tiếp, Hiệu ứng: thư viện ô 96 px; các thẻ này chỉ có bảng nhóm, nay thêm cột "Nhãn ở 1366 · 1485 · 1920: có".

## Câu hỏi cho chủ sở hữu
1. Bảng đo ghi Hướng chữ, Căn chữ, Chuyển sang SmartArt "không hiện" ở 1485, nhưng ảnh 1485 cho thấy ba nút này vẫn có, chỉ còn biểu tượng. Hình mẫu theo ảnh (chỉ biểu tượng ở 1485). Đồng ý không?
2. Bảng đo ghi SmartArt và Biểu đồ là nút nhỏ ở 1485, còn ảnh 1485 cho thấy vẫn là nút lớn (chỉ 1366 mới nhỏ). Hình mẫu theo bảng đo và ví dụ của chủ sở hữu (nhỏ có nhãn ở 1485). Giữ vậy?
3. HST Slides không có lệnh tương ứng SmartArt (cả "Chuyển sang SmartArt" ở Đoạn văn), nên hình mẫu không thêm nút này.
4. Để 1366 px đủ chỗ cho mọi nhãn bảng đo yêu cầu, Căn chỉnh vào menu Sắp xếp và hai nút Trang chiếu dùng nhãn ngắn. Có chấp nhận không, hay bỏ Nhân đôi/Xóa khỏi Trang đầu?
5. Thư viện Bố cục thu thành nút ở 1485 (bản trước còn 3 ô) vì các nhóm khác nay giữ nhãn. Chấp nhận?
6. Các phím bộ tham chiếu mà sản phẩm đang gán khác (Ctrl+Shift+C/V cho sao chép định dạng, F1, Ctrl+F1) cần bản vá phím tắt để sản phẩm khớp hình mẫu.
7. Các lệnh riêng của HST (Nhân đôi, Xóa, Chỉ số trên/dưới, Bộ sưu tập, Chèn từ tệp…) không có KeyTip vì bộ tham chiếu không có nút tương ứng. Có cần đặt chữ riêng không?
8. Tên ngắn trên ô bố cục (Tiêu đề, Nội dung, Hai nội dung, Chỉ tiêu đề, Chữ ở giữa, Trống) vẫn là đề xuất.
