# Lớp áo giao diện HST — Tầng 1 (vẽ lại điều khiển, giữ bố cục)

Trạng thái: **đang làm (thử nghiệm)** — chủ dự án duyệt 19/11/2026 23:51. **ĐỔI 20/11 16:20 theo chủ dự án: VÀO 1.0.3** cùng tầng 2/3; gộp khi chủ dự án duyệt diện mạo.

## Kết quả mong muốn
Mọi hộp thoại và điều khiển (nút, ô nhập, ô chọn, ô đánh dấu, nút chọn, thẻ, danh sách, cây, thanh cuộn, thanh trượt, thanh tiến trình, khung nhóm, menu) được vẽ theo design token HST (cùng style Trang chủ v2), giống nhau trên Windows, Linux, macOS, sáng và tối, mà không sửa tệp .ui nào.

## Ràng buộc
- Dùng bộ token và công cụ vẽ chung `include/vcl/hst/designtokens.hxx`, `drawhelpers.hxx` (từ nhánh feat/start-center-v2-1.0.3); không nhân bản.
- Móc mỏng vào vcl; logic trong tệp HST (LicenseRef-HST-Proprietary).
- Nhanh, mượt, chuẩn, đều, đẹp, ổn định: không chậm hơn 2 % (mở hộp thoại, vẽ lại, cuộn); hỗ trợ tiếp cận và tương phản cao giữ nguyên; tôn trọng chế độ High Contrast của hệ điều hành.
- Có công tắc tắt lớp áo (cấu hình) để quay về giao diện gốc nếu cần.

## Nghiệm thu
- 10 hộp thoại mẫu (Định dạng ô, Đoạn văn, Trang, In, Tùy chọn, Tìm và thay, Chèn bảng, Ký tự, Chèn hình, Kiểm chính tả) chụp trước/sau, sáng/tối, 100/125 %, trên Windows (HST5/HST1), Linux, macOS (GitHub).
- Chủ dự án duyệt diện mạo trước khi mở rộng.
- Đo hiệu năng trên HST1; bài kiểm hiện có đạt; gla11y không đổi.

## Ngoài phạm vi
Thay bố cục hộp thoại (tầng 3), thanh bên/menu chuột phải theo cấu trúc mới (tầng 2), bộ biểu tượng.
