# Phase 07 — Thanh tab tài liệu

Executor: **Codex Sol** — mã tự chứa trong một tệp HST (`DocumentTabBar::Paint`), test rõ ràng, không đụng tệp của worker Claude; tốt để chia tải. Rà chéo: Claude worker của phase 02 (hàng thẻ gần ribbon).
Phụ thuộc: 01. Ước lượng: 1,5 ngày.

## Bối cảnh
- `framework/source/uielement/documenttabbar.cxx` (`DocumentTabBar::Paint`, từ hst-document-tabs.patch), `framework/inc/uielement/documenttabbar.hxx`, màu theo ứng dụng trong `framework/source/services/documenttabgroup.cxx` (hst-document-tab-colors.patch: `Color(0x2B,0x57,0x9A)`, `0x21,0x73,0x46`, `0xC4,0x3E,0x1C`, `0x7B,0x3F,0x9E`…).
- documenttabbar.cxx cũng bị hst-module-window-groups, hst-ribbon-adaptive-compact, hst-ribbon-adaptive-backstage-tabs sửa → patch mới đặt sau chúng.
- Kiểm hiện có: `tests/runtime/check-document-tabs.py`, `check-tab-switch-flash.py`.

## Yêu cầu
- Nền dải `aFrameSurface`; tab chọn nổi `aFrameSurfaceRaised` bo trên `radius::Control`, tab khác phẳng với hover `aHover`; màu ứng dụng chỉ còn là vạch/chấm nhận diện (D8).
- Nút đóng tab vector, vòng tròn hover; nút "+" cùng phong cách; chữ `type::Body`, cắt bằng "…" chỉ khi hết chỗ (tooltip tên đầy đủ — đã có hay chưa phải kiểm).
- Màu ứng dụng lấy từ token Tint (Blue/Green/Orange) + thêm Draw/PDF nếu cần (đề xuất cho 01), xoá màu viết cứng.
- Không đổi chiều cao dải trừ khi D8 duyệt; không nháy khi đổi tab.

## Tệp sở hữu
- `framework/source/uielement/documenttabbar.cxx`, `framework/inc/uielement/documenttabbar.hxx`, `framework/source/services/documenttabgroup.cxx` (chỉ phần màu)
- `vcl/source/hst/coat/css/doctabs.cxx` (dự kiến rỗng: dải là VCL)
- Test: `framework/qa/cppunit/hstdocumenttabcoat.cxx` + makefile mới
- Patch: `patches/libreoffice/hst-ui-coat-doctabs.patch`

## Các bước
1. Đọc Paint hiện tại; liệt kê màu viết cứng.
2. Test đỏ: điểm ảnh tab chọn/không chọn/hover theo token sáng/tối; không màu viết cứng; chiều cao dải không đổi; nút đóng có tên accessible.
3. Cài đặt.
4. Ảnh: 3 tài liệu (Văn bản, Bảng tính, Trình chiếu) mở chung, một tab hover, sáng/tối × 100/125 % × Linux/Windows.

## Kiểm tra
- `check-document-tabs.py`, `check-tab-switch-flash.py` đạt; đổi tab ≤ +2 %.
- Rà chéo diff bởi Claude; kết quả Codex qua cùng cổng test/ảnh.

## Rủi ro
| Rủi ro | K × T | Giảm thiểu |
|---|---|---|
| Patch không áp do ba patch ribbon cũng sửa tệp | Trung bình × Trung bình | `apply-patches.sh --check` trước mỗi lần gửi build |
| Mất nhận diện ứng dụng khi giảm màu | Thấp × Trung bình | D8; giữ vạch màu 3 px |

## Hoàn tác
`FrameCoat/DocumentTabs=false`; revert patch.
