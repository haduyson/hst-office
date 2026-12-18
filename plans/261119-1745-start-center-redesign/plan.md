# Trang chủ mới HST Office (1.0.3)

Trạng thái: **đã duyệt (20/11 06:28)** — v2 @ 56e878f7 vào vòng rc/1.0.3 cuối.
Yêu cầu của chủ dự án: 19/11/2026 17:40, mẫu `/home/img/home-hstoffice.png`. Quyết định: 17:45.

## Kết quả mong muốn
Trang chủ (Start Center, cửa sổ khi chưa mở tài liệu) giống mẫu:
- Cột trái: logo HST OFFICE; menu Trang chủ, Tài liệu mới, Mở tệp, Gần đây, Đã ghim, **Cập nhật HST Office**.
- Dưới menu, trong cột trái: khối **"Các giải pháp chuyển đổi số của HASON TECH"** (giữ nội dung banner hiện có), ngăn cách rõ với menu.
- Giữa: "Chào mừng bạn quay lại"; ô "Tìm kiếm tài liệu gần đây"; "Tạo nhanh tài liệu mới" với 3 ô Văn bản / Bảng tính / Trình chiếu; bảng "Gần đây" (Tên, Đã mở, Vị trí, ghim, menu ⋯).
- Cột phải: "Được ghim".

## Ràng buộc
- **Không có tài khoản, không bao giờ**: bỏ "Được chia sẻ" và ảnh đại diện.
- Giữ banner/feed HASON TECH hiện có (ký số feed, cập nhật nền, không chặn luồng chính).
- Móc mỏng vào LibreOffice, logic trong tệp HST; gla11y trước mọi .ui; tiếng Việt mặc định + tiếng Anh; sáng/tối; 1366×768 và 125 %.
- Clean-room, không lấy tài sản của sản phẩm khác.

## Ngoài phạm vi
Tài khoản, đồng bộ đám mây, chia sẻ; ô Bản vẽ/PDF trong Tạo nhanh (vẫn có trong Tài liệu mới/Mở tệp).

## Tiêu chí nghiệm thu
- Ảnh chụp 4 trạng thái (sáng/tối × 100/125 %) trên Windows, Linux, macOS khớp bố cục mẫu.
- Ghim/bỏ ghim lưu qua khởi động lại; tìm kiếm lọc danh sách gần đây theo tên (có/không dấu).
- "Cập nhật HST Office" mở đúng luồng cập nhật hiện có.
- Bàn phím và trình đọc màn hình đi được mọi mục; không tăng thời gian khởi động quá 50 ms.
- Kiểm thử đỏ/xanh cho ghim, tìm kiếm, mục menu.

## Việc cần xác minh đầu tiên
- "Trang chủ" là Start Center hay cả trang Trang chủ trong tab Tệp (backstage)? Mặc định: Start Center; backstage giữ nguyên trừ khi chủ dự án nói khác.
- Patch hiện có: `hst-start-center-banner.patch`, các patch `hst-file-backstage*`.

## Quyết định 19/11 23:05 (thay phần "giới hạn" trước đó)
- Giao diện phải giống 100 % mẫu, trừ Tài khoản và Được chia sẻ: góc bo tròn, nền chuyển màu, thẻ, viên chọn, huy hiệu ứng dụng, khoảng cách và cỡ chữ như mẫu. Không chấp nhận góc vuông hay nền phẳng.
- Khối HASON TECH: banner nằm TRÊN dòng "Các giải pháp chuyển đổi số của HASON TECH"; 6 giải pháp hiện dạng thẻ hoặc nút có mô tả ngắn như trước.
- Cách làm: tự vẽ bằng VCL (giống nhau trên Windows, Linux, macOS), có đủ hỗ trợ tiếp cận và bàn phím.
- Phát hành 1.0.3 lùi đến khi Trang chủ đạt; dự kiến khoảng 22/11.
- Nghiệm thu: ảnh đặt cạnh mẫu (sáng 100 %, tối, 125 %) trên Linux và Windows; chủ dự án duyệt ảnh trước khi gộp.
- 20/11: chủ dự án duyệt lại Trang chủ với cách vẽ góc mới của phase 01 (lớp áo tầng 2/3).
