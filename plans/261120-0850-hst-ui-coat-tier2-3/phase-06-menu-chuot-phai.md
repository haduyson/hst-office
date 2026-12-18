# Phase 06 — Menu chuột phải và menu bật lên

Executor: **Claude worker** — khác nhau mỗi nền tảng (Windows: menu VCL; Linux gtk3: menu GTK gốc; macOS: NSMenu gốc) và nối tiếp đợt "menu bật lên" còn dở của tầng 1.
Phụ thuộc: 01; đợt điều khiển còn lại của tầng 1 (menu bật lên, tooltip — ETA ~25/11) phải vào nhánh trước. Ước lượng: 2 ngày.

## Bối cảnh
- `vcl/source/window/menu.cxx:3004` thử `ShowNativePopupMenu` trước; macOS (`vcl/osx/salmenu.cxx:301`) dùng NSMenu gốc → không vẽ lại được, chỉ biểu tượng và nội dung.
- Windows: `MenuFloatingWindow` (`vcl/source/window/menufloatingwindow.cxx`) vẽ qua `DrawNativeControl(ControlType::MenuPopup, …)` → móc tầng 1 ở `nativecontrols.cxx` đã bắt được; tầng 1 sẽ có `coat-menus.cxx` (đợt còn lại).
- gtk3: menu GTK → CSS mảnh `menus.cxx`.
- Nội dung menu: `sw/uiconfig/swriter/popupmenu/*.xml` (17 tệp), tương tự sc/sd. Độ trễ menu chuột phải đã có công cụ đo: `docs/CONTEXT_MENU_PERFORMANCE.md`, `scripts/perf/context_menu_*.py`.

## Yêu cầu
- Nền `aMenuSurface`, viền `aMenuBorder` 1 px, bo `radius::Menu` (Windows: bo bằng vùng cửa sổ chỉ khi không ảnh hưởng hiệu năng — nếu không, bo trong nội dung và góc cửa sổ vuông; xem D5), bóng nhẹ nếu hệ điều hành cho.
- Mục cao `size::MenuItemHeight` (nếu tăng chiều cao thì là thay đổi kích thước — cần chủ dự án duyệt, D5), hover `aMenuHover` bo `radius::MenuItem` có lề trong, phím tắt căn phải màu `aMenuShortcut`, đường tách mảnh, cột biểu tượng thẳng hàng, dấu chọn vector.
- Cấu trúc menu: chỉ đổi khi chủ dự án chọn (D4). Mặc định: không đổi thứ tự/lệnh.

## Tệp sở hữu
- `vcl/source/window/menufloatingwindow.cxx`, `vcl/source/window/menuwindow.cxx` (chỉ nếu cần móc)
- `vcl/source/hst/coat/coat-menus.cxx` (tiếp nhận từ tầng 1 sau khi đợt đó gộp; trước đó không sửa)
- `vcl/source/hst/coat/css/menus.cxx`
- Nếu D4 = có: `sw/uiconfig/swriter/popupmenu/{text,table,graphic}.xml`, `sc/uiconfig/scalc/popupmenu/cell.xml`, `sd/uiconfig/simpress/popupmenu/draw.xml`
- Test: `vcl/qa/cppunit/hst/menu-coat-test.cxx`; `tests/runtime/check-context-menu-coat.py` (mới)
- Patch: `patches/libreoffice/hst-ui-coat-menus.patch`
- Không đụng: `menu.cxx` (đường native), `vcl/osx/*`.

## Các bước
1. Xác nhận đợt menu của tầng 1 đã có gì; tránh làm trùng.
2. Test đỏ: màu/bo/hover theo token trên menu VCL; phím tắt căn phải; CSS không có thuộc tính kích thước (trừ khi D5 duyệt tăng chiều cao mục); High Contrast tắt.
3. Cài đặt.
4. Ảnh: menu chuột phải trên văn bản, bảng, hình (Writer), ô (Sheets), trang chiếu (Slides); menu thả của nút ribbon — sáng/tối × 100/125 % × Linux/Windows; macOS chỉ ghi nhận (gốc).

## Kiểm tra
- Đo độ trễ mở menu chuột phải bằng bộ đo hiện có: ≤ +2 % (Linux X11 và Windows).
- Bàn phím (mũi tên, Esc, phím tắt chữ gạch dưới) và a11y role menu không đổi.

## Rủi ro
| Rủi ro | K × T | Giảm thiểu |
|---|---|---|
| Bo góc cửa sổ trên Windows tốn thời gian (region/layered) | Trung bình × Trung bình | Mặc định bo trong nội dung; đo trước khi bật bo cửa sổ |
| Trùng việc với tầng 1 | Trung bình × Thấp | Phụ thuộc cứng: tầng 1 gộp đợt menu trước |
| macOS không đồng bộ diện mạo | Chắc chắn × Thấp | Ghi rõ ngoài phạm vi (NSMenu gốc) |

## Hoàn tác
`FrameCoat/Menus=false`; revert patch (XML menu nằm trong cùng patch nếu D4 = có).

## Ghi chú (S0, 20/11 19:40)
- Phase 08 ship glyph khung trong theme: menu có thể dùng hst-frame/<size>/*.svg; dựa trên móc vẽ menu của đợt điều khiển 2 tầng 1 (coat-menus.cxx, nhánh feat/hst-ui-skin-tier1-controls2).
