# skin-103 — Lớp áo giao diện HST, tầng 1

Cập nhật: 20/11/2026 04:15 (giờ Sài Gòn). Bước 1 xong, S0 duyệt thiết kế (gtk3: phương án A). Bước 2, đợt điều khiển đầu tiên: code, test đỏ/xanh, bản dựng và ảnh trước/sau trên Linux và Windows đã xong.

## Kết quả chính
- Nhánh `feat/hst-ui-skin-tier1` @3d5888fc (đã push), dựa trên `feat/hst-design-tokens-skin` (home-103). Nhánh đỏ: `feat/hst-ui-skin-tier1-red`.
- Patch: `patches/libreoffice/hst-ui-coat.patch`, cuối series. `apply-patches.sh --check` đạt fuzz 0 cho cả series (trên cây pristine thưa cộng translations/dictionaries trích từ tarball có chữ ký).
- Test: `CppunitTest_vcl_hst_coat` **đạt 17/17** trên 8d3b2567 (q261120-024709-c259). Bản đỏ (bỏ móc) hỏng đúng 10 test vẽ, hỏng do assertion, không crash (q261120-012123-f4be).
- Gói đã ghim: .deb/.rpm/AppImage q261120-024712-1140, MSI q261120-024714-bcea (cùng 8d3b2567).
- Ảnh trước/sau (trước = `HST_UI_COAT=0`, cùng một gói):
  - Linux gtk3: `/data/hst-agents/skin-103/shots-linux-full/`, 80 ảnh (10 hộp thoại × trước/sau × sáng/tối × 100/125 %).
  - Windows HST5: `/data/hst-agents/skin-103/shots-win2/shots100` và `shots125`, mỗi mức 36 ảnh (9 hộp thoại × 4). Bỏ qua 4 ảnh print-* ở mức 100 % (backstage chưa mở kịp); ảnh In ở 125 % đạt.
  - Bản nháp đầu (trước khi làm đậm viền): `/data/hst-agents/skin-103/shots-win/shots100/`.

## Thiết kế đã làm (khác ghi chú bước 1 ở vị trí móc)
- **Móc** đặt ở `OutputDevice::DrawNativeControl` (3 dòng), thay vì `SalGraphics`. Không cần `friend`, không cần gọi trong ctor từng backend; dùng thẳng `drawhelpers` của home-103 (DRY); được phản chiếu RTL, vùng cắt, map mode. Lớp áo chỉ vẽ phần mà nền tảng có vẽ native; mọi kích thước, vùng nội dung vẫn do nền tảng trả về, nên bố cục không đổi.
- **Điều khiển đã phủ:** nút bấm, ô nhập một dòng và nhiều dòng, ô số kèm nút tăng/giảm, combo/list box kèm nút thả và khung danh sách, ô đánh dấu, nút chọn, thẻ (item/pane/body/header), thanh cuộn (nền, rãnh, nút, con trượt).
- **gtk3:** `vcl/unx/gtk3/hst-coat-gtk.cxx` gắn CSS sinh từ token (`coat-gtk-css.cxx`) ở mức APPLICATION+1, dưới gtk.css của người dùng. CSS chỉ đổi màu, bo góc, dấu focus; test bảo đảm không có padding, margin, kích thước tối thiểu, font.
- **Công tắc:** `org.openoffice.Office.HSTAppearance/UiCoat/Enabled` (schema HST mới) và `HST_UI_COAT=0/1`. High Contrast luôn tắt lớp áo.
- **Hiệu năng:** mỗi lần vẽ điều khiển chỉ thêm một lần tra bảng và vài đa giác nhỏ; antialiasing được lưu và trả lại. Chưa đo trên máy thật (HST1 chưa dùng được, xem phần còn lại).

## Quy tắc chủ dự án và S0 đã áp dụng
- **Ribbon/thẻ một bề mặt liền (00:35):** mọi phần của thẻ tô bằng một màu bề mặt (màu yêu cầu, rồi màu nền của cửa sổ gần nhất có tự vẽ nền, giữ được màu riêng của notebookbar, rồi màu hộp thoại) trên toàn chiều rộng. Test `testTabRowIsOneSurfaceAcrossTheFullWidth` dò từng pixel hàng thẻ, có và không có header native. Không sửa `NotebookbarTabControl::Paint` (thuộc features-103).
- **Tương phản 3:1 (WCAG 1.4.11):** token cũ chỉ đạt 1,3–1,7:1. home-103 đặt (c3e7fc3c):
  - viền điều khiển/ô nhập: sáng #6E7A8B (thấp nhất 3,21:1), tối #8691A5 (thấp nhất 3,44:1);
  - con trượt cuộn: sáng #7D8898/#6E7A8B/#5F6B7C, tối #7F8BA0/#939EB0/#A7B1C1.
  Viền trang thẻ dùng `aControlBorder`; `aCardBorder` của Trang chủ giữ nguyên. Test `testBoundaryContrast` tính tỉ lệ WCAG của mỗi đường biên so với nền token và nền hộp thoại hệ thống phổ biến (sáng: trắng, F0F0F0, F6F5F4; tối: 202020, 2B2B2B, 353535).

## Lỗi tìm thấy và đã xử lý
- `hst::design::DrawRoundRect` lệch nửa điểm ảnh, làm nhòe mọi viền 1 px (cả ở Trang chủ v2). Nguyên nhân: VCL tô đa giác theo mép điểm ảnh và tự cộng 0,5 cho nét khử răng cưa (CairoCommon.cxx). Bằng chứng là pixel đo được pha trộn đúng 50/50 trong lần chạy test đầu. home-103 đã sửa (cd0aeafb, kèm test riêng).
- `DrawRoundRect` không trả lại cờ antialiasing; home-103 đã sửa (86e97028).
- Hạ tầng: dựng `--modules ...,postprocess` hỏng ở `fcfg_langpack_vi.xcd` (khoảng hở dựng tăng dần). Đã chuyển sang dựng đầy đủ. Job `--test` không đóng gói, nên cần một job dựng gói riêng.

## Móc so với mã HST
- Móc trong tệp LO, khoảng 25 dòng: nativecontrols.cxx 3 dòng, salnativewidgets-gtk.cxx 6 dòng; còn lại là Library_vcl.mk, Library_vclplug_gtk3.mk, Module_vcl.mk, officecfg/files.mk, postprocess/CustomTarget_registry.mk.
- Mã HST mới (LicenseRef-HST-Proprietary), khoảng 1.100 dòng: `vcl/inc/hst/coat.hxx`, `vcl/source/hst/coat/*.cxx|hxx`, `vcl/unx/gtk3/hst-coat-gtk.*`, `HSTAppearance.xcs`, test và makefile test.
- Không chép mã LO. Token và helper thuộc home-103, chỉ được gọi, không sửa.
- Công cụ chụp ảnh (AGPL, tests/runtime): `coat-dialog-shots.py` (Linux), `coat-dialog-shots-windows.py` cùng `coat-window-shot.ps1` (Windows), `coat_dialog_cases.py`.

## Máy thử
- HST5: khóa console hai lượt 02:22:52–02:42:09, 03:35:15–03:43:02, và lượt 125 % 03:57:40–04:06:08. Mỗi lượt ≤20 phút; chỉ dừng tiến trình của mình. Tỉ lệ màn hình đặt 125 % rồi trả về 100 % (đã xác minh). Môi trường đã làm sạch (URE_BOOTSTRAP, UNO_PATH, PYTHONHOME, PYTHONPATH, PATH). Image riêng ở `D:\hst-test\coat\img` (cài quản trị, không đè image khác). Không chạm USB token.
- HST3 không dùng: console là phiên "admin", kiemtra bị ngắt kết nối. HST1 không dùng theo chỉ đạo của S0.
- Xvfb :143 của mình đã tắt; cây scratch đã xóa.

## Quan sát cho chủ backstage-print (không do lớp áo, xảy ra cả khi HST_UI_COAT=0)
1. Ở 125 % trong cửa sổ rộng 1042 px, nội dung panel In bị cắt bên phải: nút "Quay lại", dòng trạng thái (`shots125/print-before-light-125.png`).
2. Đóng tài liệu (close(True)) ngay sau `.uno:Print` qua UITest làm cầu UNO bị hủy (office thoát), trên cả Linux và Windows, ở mọi bộ ảnh. Có thể do harness; cần kiểm trên bản nền.

## Còn lại (ngoài đợt này)
- Các điều khiển còn lại của tầng 1: cây/danh sách, thanh trượt, thanh tiến trình, khung nhóm, menu bật lên, tooltip (ETA khoảng 25/11 như bảng đã báo).
- Đo hiệu năng ≤2 % trên HST1 khi S0 báo console trống.
- macOS: theo bản RC macOS sau khi gộp (không dispatch theo nhánh).
- Chủ dự án duyệt diện mạo trước khi mở rộng; không gộp vào 1.0.3.
- Hộp thoại Chèn hình trên Windows là hộp thoại tệp của hệ điều hành, lớp áo không vẽ (đúng thiết kế).

Status: DONE_WITH_CONCERNS
Summary: Đợt điều khiển đầu tiên của lớp áo HST xong: móc 3 dòng ở OutputDevice cộng CSS gtk từ token, test đỏ/xanh (xanh 17/17, gồm tương phản 3:1 và hàng thẻ liền mạch), gói Linux và Windows đã ghim, ảnh trước/sau 10 hộp thoại sáng/tối 100/125 % trên Linux và Windows.
Concerns/Blockers: (1) Hai lỗi có sẵn của backstage-print (panel bị cắt ở 125 %; đóng tài liệu sau .uno:Print làm office thoát) cần chủ module kiểm. (2) Chưa đo hiệu năng trên HST1 (máy chưa sẵn). (3) Chờ chủ dự án duyệt diện mạo.
