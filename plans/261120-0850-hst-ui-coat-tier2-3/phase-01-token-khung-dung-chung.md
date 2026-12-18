# Phase 01 — Token khung, khung CSS theo thành phần, công cụ chụp dùng chung

Executor: **Claude worker** — sửa API dùng chung trong vcl và lỗi Skia tinh vi (nét mảnh, lệch nửa điểm ảnh) cần đọc kỹ bằng chứng của skin-104.
Ưu tiên: chặn mọi phase tầng 2. Ước lượng: 1,5 ngày.

## Bối cảnh
- Token hiện có: `include/vcl/hst/designtokens.hxx` (Palette, type, radius, space XXS..XL, focus, icon) và phần control của `hst-design-tokens-skin.patch` (aControlFill/Border, aField*, aDisabled*, aScroll*, aTabIndicator). Helper: `include/vcl/hst/drawhelpers.hxx` (DrawRoundRect, DrawCard, DrawPill, DrawFocusRing, DrawBackground, DrawSidePanel).
- Ribbon có bảng màu riêng nhân bản: `hst::ribbon::Palette` trong `include/vcl/HstRibbonPaint.hxx` (hst-ribbon-paint.patch: aHover, aPressed, aChecked, aCheckedBorder, aSeparator, aCaption, aTabAccent, aTabHover). Vi phạm DRY so với hst::design.
- `DrawRoundRect` còn hai lỗi Skia trên Windows (skin-104 mục "Open" 2): nét 1 px bị vẽ thành hairline, vùng tô lệch +0,5 px. Tầng 1 đã sửa trong `coat-shapes.cxx` (vòng tô `FillAndStroke`, `FillShape` bù gốc điểm ảnh theo backend) nhưng helper chung chưa dùng.
- CSS gtk3 của tầng 1: `vcl/source/hst/coat/coat-gtk-css.cxx` (một chuỗi). Nếu mỗi phase tầng 2 sửa chung tệp này sẽ đụng nhau.
- Nhánh: tier1 dựa trên token c3e7fc3c; nhánh token đã tiến tới faf78135 (gộp sửa mới nhất của Start Center). Phải gộp trước.

## Yêu cầu
1. Gộp `feat/hst-design-tokens-skin` (faf78135 hoặc mới hơn) vào nhánh gốc `feat/hst-ui-coat-tier2-3` (từ tier1 @2f06f1fd).
2. Thêm token khung (không đổi giá trị cũ): bề mặt ribbon/thanh bên/thanh trạng thái/tab tài liệu (`aFrameSurface`, `aFrameSurfaceRaised`, `aFrameDivider`), menu (`aMenuSurface`, `aMenuBorder`, `aMenuHover`, `aMenuShortcut`), chỉ báo chọn (`aSelectedIndicator` = aAccent), cỡ (`size::FrameDivider=1`, `size::MenuItemHeight=28`, `size::StatusBarHeight=24`, `size::DocTabHeight=30`), bo góc `radius::Menu=8`, `radius::MenuItem=4`. Mọi viền/tách đạt 3:1 (WCAG 1.4.11) như tầng 1.
3. Token bố cục hộp thoại cho tầng 3 (dùng ở phase 09–14): `namespace layout { RowGap=6; MinGap=4; GroupGap=12; DialogMargin=12; LabelGap=6; IndentGroup=12; }` (giá trị cuối theo quyết định chủ dự án mục D3).
4. `hst::ribbon::paletteFor` lấy màu từ `hst::design::GetPalette` (giữ chữ ký, giữ công tắc `HSTRibbon/OwnerDraw`); không đổi màu nhìn thấy trong phase này (ánh xạ 1:1, phase 02 mới đổi diện mạo).
5. **Sửa góc của helper chung (S0 yêu cầu 20/11):** `hst::design::DrawRoundRect` (Start Center v2, backstage) có đúng hai lỗi Skia trên Windows mà skin-104 đã sửa trong lớp áo — nét 1 px bị vẽ thành hairline nhạt, vùng tô lệch +0,5 px. Chuyển cách làm của lớp áo (nhánh `feat/hst-ui-skin-tier1` @2f06f1fd, `coat-shapes.cxx`: `FillAndStroke` = viền là vòng tô giữa hai đường bao đồng tâm, even-odd, bề rộng nguyên điểm ảnh, vùng tô dừng giữa vòng; `FillShape` = bù gốc điểm ảnh theo `SalGraphics::getRenderBackendName()`: skia 0,5 cho hình cong, gdi 0,5, Cairo/Quartz 0) vào `drawhelpers.cxx`. Áp cho `DrawRoundRect`, `DrawCard`, `DrawPill`, `DrawFocusRing`. Sau đó lớp áo gọi lại helper chung (DRY, xoá bản trùng trong coat-shapes nếu tương đương). Mọi phase tầng 2 xây trên helper đã sửa này.
5b. Ghi nhận: khoảng hở nút Tùy chọn giữ 6 px (quyết định chủ dự án 08:31, skin-104); ngưỡng nới nút là một hằng duy nhất trong `coat-spacing.cxx` (4 px logic) — nếu chủ dự án muốn 8 px thì nâng hằng này lên 8 (mỗi nút lùi 1 px ở chỗ hở 6 px). Phase 01 chuyển hằng thành token `layout::ButtonGap` (mặc định 4) để cả tầng 3 đọc, tách biệt với `layout::MinGap` (khoảng tối thiểu giữa mọi điều khiển trong bố cục).
6. Khung CSS theo thành phần: `coat-gtk-css.cxx` ghép các mảnh từ `vcl/source/hst/coat/css/{ribbon,backstage,sidebar,statusbar,menus,doctabs}.cxx`, mỗi tệp một hàm trả chuỗi (ban đầu rỗng). Mỗi phase 02–07 chỉ sửa tệp mảnh của mình.
7. Schema công tắc `HSTAppearance.xcs`: nhóm `FrameCoat` với khoá boolean `Ribbon, Backstage, Sidebar, StatusBar, Menus, DocumentTabs` (mặc định true) và helper `hst::coat::FrameCoatEnabled(Component)`.
8. Công cụ chụp khung dùng chung `tests/runtime/hst_frame_shots.py` (+ `hst_frame_shot_cases.py`, bản Windows dùng `coat-window-shot.ps1`): mở Writer/Sheets/Slides, chụp vùng ribbon, backstage, sidebar, status bar, menu chuột phải, tab tài liệu; sáng/tối × 100/125 %; trước = `HST_UI_COAT=0`.

## Tệp sở hữu (độc quyền trong phase)
- `include/vcl/hst/designtokens.hxx`, `include/vcl/hst/drawhelpers.hxx`, `vcl/source/hst/designtokens.cxx`, `vcl/source/hst/drawhelpers.cxx`
- `include/vcl/HstRibbonPaint.hxx` (chỉ `paletteFor`), `vcl/source/control/HstRibbonPaint.cxx` (chỉ `paletteFor`) — chuyển giao cho phase 02 khi xong
- `vcl/source/hst/coat/coat-gtk-css.cxx`, `vcl/source/hst/coat/coat-shapes.cxx`, `vcl/source/hst/coat/coat-spacing.cxx` (chỉ hằng → token), `vcl/source/hst/coat/css/*` (tạo mới), `vcl/inc/hst/coat.hxx`
- `officecfg/registry/schema/org/openoffice/Office/HSTAppearance.xcs`, `vcl/Library_vcl.mk`, `vcl/CppunitTest_vcl_hst_coat.mk`, `vcl/qa/cppunit/hst/coat-test.cxx`
- `tests/runtime/hst_frame_shots.py`, `tests/runtime/hst_frame_shot_cases.py`
- Patch mới: `patches/libreoffice/hst-ui-coat-frame-tokens.patch`

## Quy ước build cho mọi phase (S0 duyệt 20/11 ~09:30)
- Hàng đợi build chỉ áp các patch có trong `series`, mà không phase nào được sửa `series`. Vì vậy mỗi phase build qua một **nhánh tạm** `build/hst-ui-coat-<tên>` = nhánh phase + đúng một commit nối dòng `hst-ui-coat-<tên>.patch` vào cuối `series` (sau `hst-ui-coat.patch` và các patch coat đứng trước theo thứ tự 01 → 02…07 → 10 → 11…14). Bản đỏ dùng `build/hst-ui-coat-<tên>-red`.
- Nhánh `build/*` chỉ để submit (`--ref build/...`, prio 0), không bao giờ gộp; dòng `series` thật vẫn do phase 15 thêm. Khi nhánh phase có commit mới, tạo lại nhánh build từ commit đó (không force-push nhánh của người khác).
- Phase 02–07 dựa trên patch của phase 01: nhánh build của chúng nối cả `hst-ui-coat-frame-tokens.patch` rồi đến patch của mình.

## Các bước
1. Gộp nhánh token; `scripts/apply-patches.sh --check` fuzz 0.
2. Viết test đỏ: `testFramePaletteContrast` (mọi token khung mới ≥ 3:1 trên nền của nó), `testRibbonPaletteComesFromDesignTokens`, `testDrawRoundRectIsCrispOnEveryBackend` (dùng lại bộ kiểm góc của skin-104 cho helper), `testCssFragmentsAreConcatenatedInOrder`, `testFrameCoatSwitches`.
3. Thêm token, ánh xạ ribbon, sửa helper, khung CSS, schema.
4. Chạy lại test Start Center (`CppunitTest_sfx2_hst_startcenter`) và tầng 1 (`CppunitTest_vcl_hst_coat`) — helper đổi, ảnh Start Center có thể đổi vài điểm ảnh ở góc (mong muốn: hết khía trên Windows).
5. Viết công cụ chụp, chạy một lượt "trước" cho mọi thành phần (đây là ảnh gốc cho 02–07).

## Kiểm tra
- Đỏ: test mới hỏng trên commit chỉ có test (assertion, không crash). Xanh: toàn bộ `CppunitTest_vcl_hst_coat`, `CppunitTest_sfx2_hst_startcenter` đạt.
- Windows: `coat_corner_check.py` trên ảnh Start Center và backstage — khía góc giảm (mục tiêu ≤ 1 % góc).
- Bộ ảnh "trước" của khung: Linux (Xvfb) và Windows hst4/HST5 theo khoá console, sáng/tối, 100/125 %.
- Không đổi kích thước, vùng bấm: so sánh chụp trước/sau của ribbon chỉ khác ≤ màu (ánh xạ 1:1).

## Rủi ro
| Rủi ro | Khả năng × Tác động | Giảm thiểu |
|---|---|---|
| Sửa `DrawRoundRect` làm đổi Start Center đã duyệt cho 1.0.3 | Trung bình × Cao | Chỉ trên nhánh tầng 2 (sau 1.0.3); ảnh cạnh mẫu cho chủ dự án duyệt lại; test điểm ảnh của home-103 giữ nguyên |
| Gộp nhánh token xung đột | Thấp × Trung bình | Token chỉ thêm trường; xử lý xung đột trước khi viết mã |
| Token mới không đủ cho phase sau | Trung bình × Thấp | Phase sau đề xuất token qua báo cáo; phase 01 (hoặc S0) thêm bằng commit nhỏ trên nhánh gốc, không phase nào tự sửa tệp token |

## Hoàn tác
Revert một patch `hst-ui-coat-frame-tokens.patch`; công tắc `FrameCoat/*` = false tắt mọi thành phần khung mà không cần build.
