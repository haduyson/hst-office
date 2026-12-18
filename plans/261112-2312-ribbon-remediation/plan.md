---
title: "Ribbon và thanh trình đơn: sửa triệt để bố cục rời rạc"
status: in-progress
owner_decision: "12/11/2026 23:12"
sources:
  - ../reports/codex-gpt6astra-261112-2235-ribbon-menu-plan.md
  - ../reports/fable52-261112-2257-ribbon-plan-review.md
---

# Ribbon và thanh trình đơn

## Quyết định của chủ dự án (12/11/2026 23:12)
1. Banner: lúc đầu chủ dự án duyệt cho tự chuyển sang cỡ gọn khi ribbon thiếu chỗ, rồi đổi ý (23:5x): KHÔNG chuyển sang banner gọn. Thay vào đó (00:0x): từ 1280 px trở lên, banner co giãn theo tỷ lệ, giữ nguyên tỉ lệ ảnh, rộng từ khoảng 240 đến 360 px tùy chỗ trống. Dưới 1280 px vẫn dùng thẻ gọn như hiện nay.
2. Thân nhóm: giữ 2 hàng. Thử 3 hàng sau.
3. Draw: chuyển sang ribbon ngay, không chờ giai đoạn 3. Thêm: lăn chuột trong HST PDF rất chậm (kéo thanh cuộn thì mượt); kiểm tra cả các ứng dụng khác.
4. Khối nút cuối mỗi thẻ: Fable 5.2 nghiên cứu, chọn phương án hợp với thói quen người dùng Việt.
5. Audit cả hàng tên thẻ và thanh trình đơn cổ điển.
6. Thuật ngữ: "Thanh trình đơn" (không dùng "Thanh menu"); "Đa phương tiện" (không dùng "Phương tiện").

## Giai đoạn
- G0, đo thực tế: chụp và đo khoảng trống của từng nhóm, mọi thẻ, 4 ứng dụng, ở 1920/1485/1366/1100 px. Tác tử ribbon-gaps đang làm.
- G1, sửa lõi dùng chung (5–8 ngày):
  - nhóm một nút không thu thành biểu tượng trơ trọi;
  - bỏ bước thu gọn tiết kiệm quá ít;
  - thẻ chưa có cách thu riêng thì thu thành nút "Tên nhóm ▾";
  - đồng bộ lề và kiểu chữ tên nhóm bằng script;
  - banner thu gọn theo độ rộng;
  - đổi thuật ngữ theo quyết định 6.
- G1b, Draw: ribbon mặc định, mở cổng tìm tính năng, phím Alt và banner cho Draw.
- G2, sắp xếp lại nhóm (9–14 ngày): theo kế hoạch GPT 6 Astra, sau khi Fable 5.2 rà xong.
- G3: phím Alt, thanh trình đơn, Slides bỏ thanh vẽ trùng. Theo kết quả audit ở quyết định 5.
- Riêng: lăn chuột chậm (HST PDF và các ứng dụng khác).

## Tiêu chí nghiệm thu
Theo phần "Tiêu chí nghiệm thu đo được" trong bản rà soát của Fable 5.2. Ở 1485 và 1366 px:
- không còn nhóm chỉ là một biểu tượng trơ trọi;
- mỗi nhóm thừa tối đa 12 px và 15%;
- tên nhóm cùng một kiểu.

## Quyết định bổ sung (13/11/2026 00:07), theo bản nghiên cứu fable52-261112-2315-trailing-block-tabrow-menubar-audit.md
1. Khối nút cuối thẻ: bỏ. Bước 1 làm trong 1.0.2: bỏ ở các thẻ không có lệnh "chỉ ở đây", bỏ biểu tượng trùng, sửa nút "3D ▾" của Slides, ẩn khối và vạch ngăn ở "Phần mở rộng" khi không có tiện ích. Bước 2 ở G2: chuyển các lệnh "chỉ ở đây" vào nhóm, rồi bỏ hẳn.
2. Thanh trình đơn:
   - vẫn ẩn mặc định, giữ đầy đủ mục;
   - thêm mục bật/tắt trong trình đơn Xem cổ điển và trong nút ≡;
   - khi thanh trình đơn đang hiện, phím Alt mở được các trình đơn của nó;
   - bỏ Mới/Gần đây/Đóng và mục chọn kiểu giao diện, thanh công cụ khỏi nút ≡ (vì Fable đề xuất và chủ dự án đồng ý cả).
3. Thẻ ngữ cảnh chuyển ra cuối hàng, sau "Phần mở rộng".
4. Tên thẻ và tên nhóm viết đúng chính tả tiếng Việt: chỉ viết hoa chữ đầu ("Bố trí trang", "Thiết kế bảng", "Định dạng ảnh").
5. Menu HST:
   - thống nhất tên "Đọc số thành chữ";
   - bỏ mục định dạng ngày bị lặp;
   - thống nhất tên mục "Kiểm tra cập nhật";
   - sửa thứ tự mục "Ngôn ngữ giao diện";
   - thêm menu HST cho Draw;
   - giữ "Văn bản hành chính" trong Sheets/Slides (theo khuyến nghị).
