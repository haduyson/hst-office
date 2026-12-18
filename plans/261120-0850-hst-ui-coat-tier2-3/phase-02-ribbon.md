# Phase 02 — Ribbon (notebookbar) theo ngôn ngữ Trang chủ v2

Executor: **Claude worker** — ribbon là vùng có nhiều patch HST chồng nhau nhất (toolbox.cxx 6 patch, tabctrl.cxx 15, NotebookbarTabControl.cxx 19); cần đọc thứ tự series và giữ thang co giãn (ladder).
Phụ thuộc: 01. Ước lượng: 3 ngày.

## Bối cảnh
- Vẽ ribbon hiện tại: `vcl/source/control/HstRibbonPaint.cxx` (`DrawToolButton`, `DrawTabItem`), gọi từ `vcl/source/window/toolbox.cxx` và `vcl/source/control/tabctrl.cxx`; khung/hàng thẻ/banner trong `sfx2/source/notebookbar/NotebookbarTabControl.cxx` và `HstRibbonBanner.cxx`; hình học `vcl/inc/HstRibbonGeometry.hxx`, `HstRibbonGrid.hxx`.
- Notebookbar trên gtk3 vẫn là widget VCL (interim builder), nên một đường vẽ VCL cho cả ba nền tảng.
- Quy tắc tầng 1 đã chốt: hàng thẻ là một bề mặt liền (`testTabRowIsOneSurfaceAcrossTheFullWidth`); không sửa `NotebookbarTabControl::Paint` trong tầng 1 — tầng 2 được sửa nhưng phải giữ test đó xanh.
- Đo chi phí vẽ ribbon trước đây: `plans/261119-2351-hst-ui-skin-tier1/reports/perf-ribbon-cost.md`.

## Yêu cầu
- Bề mặt ribbon `aFrameSurface`; nhóm lệnh tách bằng `aFrameDivider` 1 px nguyên điểm ảnh; tiêu đề nhóm `type::Caption` màu `aMuted`.
- Nút: hover/nhấn/đã chọn bo `radius::Control` (vòng tô của phase 01, không hairline), đã chọn = nền `aPill` + viền 1 px; tách nút chia (split) rõ.
- Thẻ: viên chọn (pill) hoặc gạch chân `size::TabIndicator` dưới nhãn theo quyết định D6; hover nền nhạt; thẻ ngữ cảnh giữ màu nhận diện hiện có.
- Ô gallery/combo trên ribbon nhận lớp áo tầng 1 (đã có) — chỉ kiểm, không vẽ lại.
- Không đổi kích thước, thứ tự, thang co giãn, keytip, tooltip, banner (giữ vị trí/khung banner).

## Tệp sở hữu
- `include/vcl/HstRibbonPaint.hxx`, `vcl/source/control/HstRibbonPaint.cxx` (nhận chuyển giao từ 01)
- `vcl/source/window/toolbox.cxx` (chỉ nhánh vẽ ribbon), `vcl/source/control/tabctrl.cxx`
- `sfx2/source/notebookbar/NotebookbarTabControl.cxx`, `sfx2/inc/notebookbar/NotebookbarTabControl.hxx`
- `vcl/source/hst/coat/css/ribbon.cxx`
- Test: `vcl/qa/cppunit/hst/ribbon-coat-test.cxx` + makefile `vcl/CppunitTest_vcl_hst_ribbon_coat.mk` (mới), `tests/runtime/check-ribbon-coat.py` (mới)
- Patch: `patches/libreoffice/hst-ui-coat-ribbon.patch`
- Không đụng: `SidebarToolBox.cxx` (phase 04), `hstbackstagewindow.*` (03), `documenttabbar.cxx` (07), `notebookbar.ui` mọi module.

## Các bước
1. Lần theo đường vẽ thực tế mỗi nền tảng (Windows Skia, gtk3 Cairo, macOS Quartz) cho nút, thẻ, nền, tách nhóm; ghi `file:line` vào báo cáo.
2. Test đỏ: màu bề mặt/tách/nút theo token (sáng/tối), tách nhóm nguyên điểm ảnh, góc nút không khía (bộ kiểm của 01), kích thước toolbox không đổi so với trước (`check-ribbon-equal-height.py`, `check-ribbon-scaling.py`, `check-ribbon-home-fit.py` hiện có).
3. Cài đặt, giữ công tắc `HSTRibbon/OwnerDraw` và `FrameCoat/Ribbon`.
4. Ảnh trước/sau: Writer Trang đầu, Chèn, Bố cục; Sheets Trang đầu, Công thức; Slides Trang đầu; một thẻ ngữ cảnh (bảng) — sáng/tối × 100/125 % × Linux/Windows.

## Kiểm tra
- Đỏ/xanh như trên; toàn bộ `tests/runtime/check-ribbon-*.py` liên quan đạt (labels, keytips, launchers, tabs, mockup, scaling).
- `coat_corner_check.py` trên ảnh Windows.
- Hiệu năng: vẽ lại ribbon (đo như perf-ribbon-cost) ≤ +2 % trên HST1.
- a11y: `check-ribbon-tab-search-a11y.py`, tên accessible của thẻ không đổi.

## Rủi ro
| Rủi ro | K × T | Giảm thiểu |
|---|---|---|
| Patch mới không áp được trên chuỗi patch ribbon dài | Trung bình × Cao | Patch đặt sau toàn bộ ribbon trong series; `apply-patches.sh --check` mỗi commit |
| Vẽ làm chậm ribbon (nhiều nút) | Trung bình × Trung bình | Không gradient trong ribbon; một lần tra bảng màu mỗi lần vẽ; đo HST1 |
| Mất tương phản thẻ ngữ cảnh ở tối | Thấp × Trung bình | Test 3:1 cho mọi trạng thái |

## Hoàn tác
`FrameCoat/Ribbon=false` hoặc `HSTRibbon/OwnerDraw=false` (không cần build); revert patch.

## Ghi chú từ phase 04 (S0, 20/11 17:50)
- Thêm móc chỉ-vẽ trong ToolBox::ImplDrawButton (vd. hst::ribbon::SetButtonLook(ToolBox&, Look::SidebarTab)) để thẻ đang mở của thanh bên trên Windows/macOS vẽ viên aPill (không đổi kích thước nút). Vạch nhấn 2 px đặt ở mép đầu của viên, giống gtk3 (thống nhất D7).
