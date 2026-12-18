# Quyết định cần chủ dự án (mỗi mục có mặc định đề xuất)

| # | Câu hỏi | Lựa chọn | Mặc định đề xuất | Lý do |
|---|---|---|---|---|
| D1 | Phạm vi bộ biểu tượng | (a) ~90–120 glyph khung (backstage, thanh bên, thanh trạng thái, tab, 40–60 lệnh menu chuột phải) + hài hoà nét bộ hiện có; (b) vẽ lại toàn bộ thay Colibre (hàng nghìn lệnh) | **(a)**; duyệt bảng mẫu 12 glyph trước khi vẽ hết; giữ "Cổ điển" là mặc định | (b) không thực tế trong vài tuần; 495 lệnh ribbon đã có glyph HST |
| D2 | Mục tiêu vừa màn hình | Cứng ở 1366×768 @100 % và 1920×1080 @125 %; 1366×768 @125 % chỉ báo cáo — hay cứng cả 1366×768 @125 % | **Như vế đầu** | 1366×768 @125 % chỉ còn ~1093×582 logic; Tùy chọn, Định dạng ô không vừa nếu không đổi cấu trúc |
| D3 | Khoảng cách hàng trong nhóm | 6 px (chuẩn LO, 751 chỗ đang dùng) hay 8 px (`space::S`) | **6 px** (tối thiểu tuyệt đối 4 px) | Ít làm hộp thoại cao thêm, đủ thoáng so với 3 px |
| D4 | Cấu trúc menu chuột phải | Chỉ vẽ lại; hay sắp lại thứ tự theo Word cho văn bản/bảng/hình/ô/trang chiếu | **Chỉ vẽ lại** | Giữ thói quen người dùng HST hiện có; sắp lại có thể làm phase riêng |
| D5 | Hình menu bật lên | Bo góc cửa sổ trên Windows và mục cao 28 px; hay bo trong nội dung, giữ chiều cao mục | **Bo trong nội dung, giữ chiều cao**; bật bo cửa sổ chỉ khi đo không chậm | Bo cửa sổ và đổi chiều cao là đổi kích thước/hiệu năng |
| D6 | Thẻ ribbon đang chọn | Gạch chân nhấn dưới nhãn (như hiện nay) hay viên chọn (pill) như Trang chủ v2 | **Gạch chân** + hover viên nhạt | Ít chiếm chỗ, hợp ribbon dày lệnh |
| D7 | Thanh thẻ của thanh bên | Viên chọn + vạch nhấn bên cạnh, hay giữ nút phẳng | **Viên chọn + vạch nhấn** | Đồng bộ điều hướng Trang chủ v2 / backstage |
| D8 | Màu ứng dụng trên tab tài liệu | Giữ nền màu theo ứng dụng; hay chỉ vạch 3 px + chấm màu, nền token | **Vạch 3 px**, nền token, giữ chiều cao dải | Gọn, vẫn nhận diện ứng dụng |
| D9 | Thanh trạng thái | Giữ chiều cao, chỉ đổi màu/vạch/thanh zoom; hay cao 24 px kiểu thoáng | **Giữ chiều cao** | Không mất chỗ soạn thảo trên 1366×768 |
| D10 | Panel thanh bên (Chuyển cảnh, Hoạt hình, Thuộc tính) có tính vào tầng 3 | Có / Không | **Không** (chỉ khung ở phase 04) | Panel là bố cục động, nên tách kế hoạch |
| D11 | Khoảng hở nút Tùy chọn (6 px) | Giữ 6 px; hay 8 px (đổi một hằng, mỗi nút lùi 1 px) | **Giữ 6 px** (đã quyết 08:31) | Ghi để chủ dự án đổi nhanh nếu muốn |
| D12 | Danh sách 60–100 hộp thoại | Duyệt danh sách xếp hạng của phase 09 | **80 hộp thoại** chia 4 đợt | Đủ phủ các hộp thoại mở từ ribbon/menu chính |
| D13 | Gradient trong khung | Ribbon/thanh bên phẳng (gradient chỉ ở Trang chủ, backstage); hay gradient khắp nơi | **Phẳng** ngoài Trang chủ/backstage | Hiệu năng vẽ lại và độ đọc của lệnh |

**Chủ dự án 20/11/2026 ~09:15: duyệt toàn bộ theo mặc định đề xuất.** Bổ sung cho D1: biểu tượng mục menu tái sử dụng biểu tượng LibreOffice (đúng cỡ, SVG) để không vỡ nét như trước; glyph HST mới chỉ cho phần khung chưa có biểu tượng.

## Quyết định của chủ dự án 21/11/2026 05:16
- Ribbon: chữ chú thích nút ở giao diện sáng giữ màu #536379 (đạt 4,5:1), cỡ chữ không đổi.
- Rê chuột trên danh sách (tầng 1 đợt 2): chấp nhận +9 % (~0,05 ms mỗi lần qua dòng) — ngoại lệ riêng cho trường hợp này, ngưỡng 2 % vẫn giữ cho mọi việc khác.
- Biểu tượng khung: đồng ý "Tài liệu chưa sửa" = trang trắng; "Giới thiệu" = chữ i trong vòng tròn.
- Tầng 1 đợt 2: duyệt diện mạo; tooltip ở Windows giao diện tối giữ nền sáng.
- Menu bật lên Windows 11: bật bo góc cửa sổ bằng DWM (Win10 giữ góc vuông). Thay mặc định D5 cho riêng Win11.
- Hộp thoại Mẫu (fix/templates-dialog-1.0.3): giữ trong 1.0.3.
- Xóa ~6 GB bản cài đã giải nén (equation-103 ref103*/hst102, bugs-103 base/ovtog, skin-103 ref/coat): đã xóa 05:20, /data còn 23 GB.
- Thanh tab tài liệu (phase 07): chủ dự án duyệt 21/11 06:11 (gồm màu Draw A86A00 và hành vi ẩn × khi co hẹp).
- Menu chuột phải (phase 06, bản nháp Win11 100 %): chủ dự án duyệt 21/11 06:32.
- 21/11 06:35 chủ dự án: DUYỆT TOÀN BỘ bản thiết kế lớp áo (tầng 1–3: khung, ribbon, backstage, thanh bên, thanh trạng thái, menu, thanh tab, biểu tượng, hộp thoại đợt A–D) theo các ảnh trên trang lớp áo. Phần còn lại (125 %, Linux, phase 15) phải giữ đúng diện mạo đã duyệt; thay đổi diện mạo mới cần hỏi lại.
