# Phase 05 — Thanh trạng thái

Executor: **Claude worker** — chạm `vcl/source/window/status.cxx` (chưa có patch HST nào) và các điều khiển svx tự vẽ.
Phụ thuộc: 01. Ước lượng: 2 ngày.

## Bối cảnh
- Thanh trạng thái là `StatusBar` VCL trên mọi nền tảng (cả gtk3): `vcl/source/window/status.cxx` (`ImplDrawItem`, `Paint`, tách mục).
- Điều khiển mục: `svx/source/stbctrls/{zoomsliderctrl,zoomctrl,pszctrl,insctrl,selctrl,modctrl,xmlsecctrl}.cxx`; ảnh thanh trượt zoom lấy từ theme biểu tượng.
- Số đếm từ, ngôn ngữ, trang: điều khiển của sw/sc (không sửa logic; chỉ màu chữ/tách do StatusBar vẽ).

## Yêu cầu
- Bề mặt `aFrameSurface`, chữ `type::Caption` màu `aMuted`/`aText`, tách mục bằng khoảng trống hoặc `aFrameDivider` mảnh (không viền 3D).
- Mục bấm được (ngôn ngữ, chế độ chọn, zoom %) có hover `aHover` bo `radius::Row`.
- Thanh trượt zoom: rãnh và con trượt theo token (`aScrollTrack`, `aAccent`), nút −/+ vẽ vector, không ảnh bitmap; vạch 100 % rõ.
- Chiều cao thanh không đổi trừ khi chủ dự án chọn khác (D9).

## Tệp sở hữu
- `vcl/source/window/status.cxx`, `include/vcl/status.hxx` (nếu cần móc)
- `svx/source/stbctrls/*.cxx`, `svx/source/stbctrls/stbctrls.h`
- Mã HST mới: `vcl/source/hst/coat/coat-statusbar.cxx` (vẽ), `vcl/source/hst/coat/css/statusbar.cxx` (để trống nếu không cần)
- Test: `vcl/qa/cppunit/hst/statusbar-coat-test.cxx` + makefile; `tests/runtime/check-statusbar-coat.py` (mới)
- Patch: `patches/libreoffice/hst-ui-coat-statusbar.patch`

## Các bước
1. Lần theo đường vẽ StatusBar và zoom slider (file:line), xác định móc tối thiểu (dự kiến ≤ 10 dòng trong status.cxx, zoomsliderctrl.cxx).
2. Test đỏ: màu nền/chữ theo token; tách mục không có viền 3D; thanh trượt zoom vẽ theo token và vị trí con trượt đúng với zoom 50/100/200 %; vùng bấm không đổi.
3. Cài đặt.
4. Ảnh: Writer (trang, từ, ngôn ngữ, zoom), Sheets (tổng/trung bình), Slides — sáng/tối × 100/125 % × Linux/Windows.

## Kiểm tra
- Đỏ/xanh; kéo zoom và bấm % mở hộp thoại Zoom như cũ (UITest).
- Hiệu năng: gõ chữ cập nhật số từ không chậm thêm (đo vẽ lại StatusBar khi gõ 1.000 ký tự).

## Rủi ro
| Rủi ro | K × T | Giảm thiểu |
|---|---|---|
| status.cxx dùng chung cho thanh trạng thái hộp thoại/IDE Basic | Thấp × Thấp | Chỉ bật cho khung tài liệu (cờ cửa sổ cha là frame tài liệu) |
| Vẽ lại thường xuyên khi gõ | Trung bình × Trung bình | Không gradient; đo trên HST1 |

## Hoàn tác
`FrameCoat/StatusBar=false`; revert patch.

- S0 20/11 21:30: phase 05 xong (hover 16 lệnh). AutoCalculate không thêm hover (ngoài phạm vi). Cỡ chữ giữ (đã chốt). MSI 2f12 build trên khe hst5 nghi nhiễm .ui domain — chỉ dùng làm ảnh thanh trạng thái; phase 15 build sạch.
