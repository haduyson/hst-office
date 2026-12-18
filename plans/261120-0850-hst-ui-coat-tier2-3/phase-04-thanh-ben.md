# Phase 04 — Thanh bên (khung: thanh thẻ, tiêu đề deck, tiêu đề panel)

Executor: **Claude worker** — thanh bên là widget "welded": gtk3 vẽ bằng GTK (cần CSS), Windows/macOS bằng VCL; hai đường vẽ phải giống nhau.
Phụ thuộc: 01. Ước lượng: 2,5 ngày.

## Bối cảnh
- Mã (pristine 26.8.3.1): `sfx2/source/sidebar/TabBar.cxx`, `Deck.cxx`, `DeckTitleBar.cxx`, `PanelTitleBar.cxx`, `TitleBar.cxx`, `Panel.cxx`, `Theme.cxx` (màu thanh bên), `SidebarToolBox.cxx`; `.ui`: `sfx2/uiconfig/ui/tabbar.ui`, `tabbarcontents.ui`, `deck.ui`, `panel.ui`.
- `SidebarToolBox.cxx` đã có móc ribbon của HST (hst-ribbon-paint.patch, chỉ cho NotebookbarToolBox khi `mbSideBar=false`) và hst-sidebar-toolbox-images-closing-frame.patch.
- Nội dung panel (svx/sw/sc `sidebar*.ui`) ngoài phạm vi; điều khiển trong đó đã có lớp áo tầng 1.

## Yêu cầu
- Thanh thẻ dọc: nền `aFrameSurface`, nút thẻ bo `radius::Control`, thẻ đang mở là viên `aPill` + chỉ báo `aSelectedIndicator` (theo D7), hover `aHover`; biểu tượng thẻ từ phase 08.
- Tiêu đề deck `type::Title`/`Strong`, nút đóng và menu thống nhất kích thước; tiêu đề panel `type::Strong` với mũi tên mở/gập rõ, đường tách `aFrameDivider`.
- Nút công cụ trong thanh bên (SidebarToolBox khi `mbSideBar=true`) dùng cùng `DrawToolButton` của ribbon (gọi API của phase 02, không chép).
- Giống nhau gtk3 (CSS mảnh `sidebar.cxx`) và VCL.

## Tệp sở hữu
- `sfx2/source/sidebar/{TabBar,Deck,DeckTitleBar,PanelTitleBar,TitleBar,Panel,Theme,SidebarToolBox}.cxx` và header tương ứng trong `sfx2/inc/sidebar/`, `include/sfx2/sidebar/`
- `sfx2/uiconfig/ui/{tabbar,tabbarcontents,deck,panel}.ui`
- `vcl/source/hst/coat/css/sidebar.cxx`
- Test: `sfx2/qa/cppunit/hstsidebarcoat.cxx` + makefile mới; `tests/runtime/check-sidebar-coat.py` (mới)
- Patch: `patches/libreoffice/hst-ui-coat-sidebar.patch`
- Không đụng: `HstRibbonPaint.*` (02; chỉ gọi API công khai — nếu cần mở rộng API, đề xuất cho 02).

## Các bước
1. Lần theo đường vẽ thanh thẻ/tiêu đề trên gtk3 và Windows (file:line).
2. Test đỏ: `Theme` trả màu token khi lớp áo bật, màu gốc khi tắt/High Contrast; CSS mảnh không có padding/margin/min-size/font (luật tầng 1); thẻ đang mở có chỉ báo; kích thước thanh thẻ không đổi.
3. Cài đặt; gla11y 4 tệp .ui.
4. Ảnh: Writer deck Thuộc tính, Kiểu, Thư viện, Điều hướng; Sheets deck Thuộc tính; sáng/tối × 100/125 % × Linux/Windows.

## Kiểm tra
- Đỏ/xanh; gla11y; bàn phím (Ctrl+F5, Tab qua thẻ) không đổi; tên accessible thẻ không đổi.
- Hiệu năng: bật/tắt thanh bên và đổi deck ≤ +2 %.

## Rủi ro
| Rủi ro | K × T | Giảm thiểu |
|---|---|---|
| CSS gtk3 đổi kích thước widget | Trung bình × Trung bình | Test chặn thuộc tính kích thước trong CSS; so khung bao trước/sau |
| `Theme.cxx` dùng chung cho thanh bên cổ điển và panel — đổi màu lan sang nội dung panel | Trung bình × Thấp | Chỉ đổi khoá màu của khung (tab bar, title); test liệt kê khoá được đổi |

## Hoàn tác
`FrameCoat/Sidebar=false`; revert patch.
