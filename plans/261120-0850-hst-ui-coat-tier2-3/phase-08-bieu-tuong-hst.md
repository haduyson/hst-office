# Phase 08 — Bộ biểu tượng HST (khung và bổ sung)

Executor: **Codex Astra** cho ý tưởng và bản vẽ SVG (image_gen dựng phác thảo, rồi vẽ SVG lưới 24 bằng tay/script — tiền lệ: `plans/reports/app-icons-261030-1145-hst-desktop-icons.md`); **Claude worker** cho đường ống dựng, bắt điểm ảnh, kiểm và tích hợp. Ranh giới tệp: Codex chỉ ghi `icon-themes-src/hst-modern/glyphs/stage-frame/` và `icon-themes-src/hst-modern/metadata/frame-*.json`; Claude ghi `scripts/brand/*`, `tests/*`, `patches/*`.
Phụ thuộc: không (bắt đầu ngay); tích hợp vào khung sau 03, 04, 05, 06. Ước lượng: 4–5 ngày.

## Bối cảnh (phạm vi thực tế)
- Đã có bộ clean-room: `icon-themes-src/hst` (568 SVG) và `icon-themes-src/hst-modern` (491 SVG), 440 mẫu gốc lưới 24 phủ 495 URL lệnh ribbon; bắt điểm ảnh `scripts/brand/hst_icon_snap.py`, bản @150/@250, kiểm `scripts/brand/check-hst-icon-weight.py`, `tests/runtime/check-hst-icon-sharpness.py`.
- Mặc định hiện tại là kiểu **Cổ điển** (Colibre + glyph HST); kiểu Hiện đại là tùy chọn (`vcl/inc/HstIconTheme.hxx`).
- Thay toàn bộ Colibre (hàng nghìn lệnh) không thực tế trong đợt này.

## Yêu cầu (mặc định D1 = phương án "khung + hài hoà")
1. **Glyph khung mới (~90–120):** điều hướng backstage (Mới, Mở, Gần đây, Thông tin, Lưu, Lưu thành, In, Xuất, Chia sẻ/Gửi thư, Đóng, Tùy chọn), thẻ thanh bên (Thuộc tính, Kiểu, Thư viện, Điều hướng, Trang, Hình, Chuyển cảnh, Hoạt hình, Chủ đề…), thanh trạng thái (zoom −/+, ngôn ngữ, chữ ký số, chế độ chọn, đã sửa), nút tab tài liệu (đóng, +). **Biểu tượng mục menu (menu chuột phải, menu bật lên): tái sử dụng biểu tượng của LibreOffice (Colibre, bản SVG/đúng cỡ), không vẽ mới** — quyết định chủ dự án 20/11 09:1x để tránh vỡ nét như trước. Chỉ vẽ glyph HST cho phần khung chưa có biểu tượng LO. Danh sách chốt bằng `metadata/frame-inventory.json` do Claude sinh từ lệnh thực tế của các phase 03–06.
2. **Lưới và nét chung:** lưới 24 (vùng an toàn 20), nét 1,65 đơn vị → 1 px ở 16/24/32 như quy tắc hiện có, bo đầu nét tròn, góc bo 2 đơn vị; 16 px vẽ tay cho glyph khung.
3. **Hài hoà:** chạy kiểm độ đậm/độ nét trên toàn bộ 440 mẫu + glyph mới; sửa ngoại lệ lệch trung vị (không vẽ lại hàng loạt).
4. Sáng/tối, @150/@250; clean-room: provenance cho mỗi glyph (`metadata/provenance.json`), không dùng hình Microsoft/Colibre/Fluent/Material.

## Tệp sở hữu
- Codex: `icon-themes-src/hst-modern/glyphs/stage-frame/**`, `icon-themes-src/hst-modern/metadata/frame-*.json`
- Claude: `scripts/brand/build-hst-icon-theme.py`, `scripts/brand/hst_icon_*.py` (chỉ thêm stage-frame), `icon-themes-src/hst/metadata/provenance.json`, `icon-themes-src/hst/metadata/integration-map.json`, `tests/unit/test_hst_icon_frame_set.py` (mới)
- Không patch LO nếu chỉ thêm SVG (gói theme dựng từ script). Nếu cần ánh xạ tên ảnh khung mới (ví dụ ảnh backstage) thì đó là việc của phase sở hữu tệp mã tương ứng (03/04/05).

## Các bước
1. Claude: sinh `frame-inventory.json` từ `.uno:` và tên ảnh mà backstage/sidebar/status bar/menu đang dùng (pristine + patch).
2. Codex Astra: bảng phác thảo (image_gen) theo nhóm, chủ dự án duyệt một bảng mẫu 12 glyph trước khi vẽ hết (cổng D1).
3. Codex: vẽ SVG lưới 24 + 16 px; Claude: dựng, bắt điểm ảnh, kiểm.
4. Rà chéo: Claude rà SVG của Codex (lưới, nét, provenance); Codex Sol rà đường ống của Claude.
5. Ảnh: bảng glyph sáng/tối 16/24/32 và @150/@250; ảnh trong sản phẩm sau tích hợp với 03–06.

## Chống vỡ nét biểu tượng menu (yêu cầu chủ dự án)
- Mục menu phải lấy biểu tượng LO ở đúng cỡ gốc (16 px ở 100 %, bản SVG/@150/@250 cho 125–250 %), không phóng/thu ảnh raster. Tìm và sửa mọi chỗ HST đang ép glyph HST hoặc ảnh sai cỡ vào menu.
- Kiểm: chụp menu chuột phải ở 100/125/150 %, đo độ nét (`check-hst-icon-sharpness.py`) và so với LO gốc: không mờ hơn.

## Kiểm tra
- Đỏ/xanh: `test_hst_icon_frame_set.py` (mọi mục trong inventory có SVG ở mọi cỡ/biến thể; không trùng raster), `check-hst-icon-weight.py`, `check-hst-icon-sharpness.py rasterise`.
- Gói theme: kích thước tăng ≤ 1 MB; thời gian nạp biểu tượng khi khởi động không tăng (bộ đệm).

## Rủi ro
| Rủi ro | K × T | Giảm thiểu |
|---|---|---|
| Ảnh image_gen giống biểu tượng thương hiệu khác | Trung bình × Cao | image_gen chỉ làm phác thảo; SVG vẽ lại; rà provenance; cấm prompt nhắc tên sản phẩm khác |
| Lệch phong cách với Colibre khi Cổ điển là mặc định | Trung bình × Trung bình | Glyph khung có cả biến thể theo mực Colibre (đường ống hiện có) |
| Phạm vi trôi (vẽ lại cả bộ) | Trung bình × Trung bình | Danh sách chốt theo inventory; thêm cần chủ dự án duyệt |

## Hoàn tác
Bỏ thư mục stage-frame khỏi script dựng; theme quay về glyph cũ, không ảnh hưởng mã.
