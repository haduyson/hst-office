# Báo cáo phase 06: menu chuột phải và menu bật lên theo lớp áo HST

Cập nhật 21/11/2026 (giờ Sài Gòn). Thực hiện: coat-p06 (Claude). Codex Sol (`gpt-6.2-sol`) rà chéo một lượt.

## Kết quả
- **Trạng thái: xong kèm lưu ý.** Menu bật lên do VCL vẽ (Windows) và menu GTK (Linux) theo token khung. Chiều cao mục, độ rộng viền, cột dấu/biểu tượng, vị trí chữ và phím tắt đều giữ nguyên (D5). Thứ tự và lệnh menu không đổi (D4).
- Patch mới duy nhất: `patches/libreoffice/hst-ui-coat-menus.patch`. Patch áp fuzz 0 sau `hst-ui-coat-frame-tokens.patch` → `hst-ui-skin-tier1-controls2.patch`. Không sửa `series`, `.po`, l10n, `.suppr` hay `.ui` (gla11y không áp dụng).
- Nhánh `feat/hst-ui-coat-menus` (từ `0b421de9`, đã có token `894407fc`), đã push. Nhánh build tạm (không gộp): `build/hst-ui-coat-menus`, `build/hst-ui-coat-menus-red`.
- Không đụng rc/1.0.3 và main.

## Bước 1: tầng 1 đã có gì
- `coat-menus.cxx` (tầng 1) đã vẽ: nền phẳng, dòng chọn bo `radius::MenuItem` có lề trong, đường tách mảnh, dấu kiểm/radio vector, mũi tên menu con. CSS GTK của tầng 1 đã có: hover mục, dấu, mũi tên, màu phím tắt `aMenuShortcut`, mục tắt.
- Phase này **không làm lại** các phần trên. Phase chỉ thêm: viền/bo/bề mặt của menu, màu phím tắt trên Windows, viền ngoài của cửa sổ menu, góc bo Windows 11 và bề mặt menu GTK.
- Cột biểu tượng VCL vốn đã thẳng hàng (`nImgOrChkPos`), nên không cần sửa.

## Thay đổi
- **Windows / menu VCL** (`coat-menus.cxx`, dưới công tắc `FrameCoat/Menus`):
  - **Windows 11:** `RoundMenuWindowCorners` gọi `DwmSetWindowAttribute`:
    - `DWMWA_WINDOW_CORNER_PREFERENCE = ROUND`, bán kính 8 px, bằng `radius::Menu`;
    - `DWMWA_BORDER_COLOR = aMenuBorder`.
    - Hệ thống bo góc (khử răng cưa), vẽ viền và bóng. Khi đó lớp áo **không vẽ viền riêng trong nội dung**, nên góc không bị hai cung chồng nhau.
    - Lệnh gọi chạy một lần khi tạo cửa sổ menu, không chạy lúc vẽ.
  - **Windows 10 / nơi hệ thống không bo:** thuộc tính bị từ chối, cửa sổ giữ góc vuông. Lớp áo vẽ viền `aMenuBorder` 1 px bo `radius::Menu` ở mép nội dung (D5 mặc định).
  - Vòng viền 2 px của cửa sổ viền (VCL giữ độ rộng) lấy màu bề mặt. Trước đây vòng này là xám/đen, và ở chế độ tối có vạch trắng bên phải/dưới.
  - Phím tắt căn phải (vị trí của VCL), màu `aMenuShortcut` khi đạt ≥ 4,5:1 trên nền hoặc dòng chọn. Mục bị tắt giữ màu tắt của VCL.
- **GTK 3** (`css/menus.cxx`, chỉ màu và bán kính):
  - Mỗi phần dùng màu sau:
    - `menu`: nền `aMenuSurface`, màu viền `aMenuBorder`, `border-radius: 8px`;
    - chữ mục: `aText`;
    - mũi tên cuộn: theo bề mặt, trong suốt khi bị tắt;
    - `window.popup:not(.csd)`: nền bề mặt, để góc ngoài cung bo không lộ màu khác;
    - `.csd.popup decoration`: chỉ bo góc.
  - Không sửa `box-shadow` (Codex chỉ ra rằng GTK tính lề bóng của cửa sổ từ nó). Không có padding, margin hay border-width.
- **Móc vào tệp LO:**
  - `menufloatingwindow.cxx` +3 dòng: gọi `RoundMenuWindowCorners` trong ctor, `CoatMenuWindowFrame` cuối `ApplySettings`;
  - `menu.cxx` +5 dòng: chỉ trong khối Accel của `Menu::ImplPaint`, S0 duyệt phương án A; không đụng `ShowNativePopupMenu`/đường native;
  - `Library_vcl.mk` +1, `Module_vcl.mk` +1.
- **Mã HST:**
  - `coat-menus.cxx` +104/−10;
  - `css/menus.cxx` +40;
  - mới: `vcl/inc/hst/coat-menus.hxx` (59), `vcl/win/hst/coat-menu-corners.cxx` (62; Windows, tải `DwmSetWindowAttribute` từ `dwmapi.dll` hệ thống).
- **Test:** `vcl/qa/cppunit/hst/menu-coat-test.cxx` (370) + `vcl/CppunitTest_vcl_hst_menu_coat.mk`.
- **Chạy thật:** `tests/runtime/check-context-menu-coat.py`; `tests/runtime/coat-screen-shot.ps1` (mới, chụp màn hình để thấy góc DWM).
- **Tệp ngoài danh sách sở hữu** (để phase 15 biết):
  - `vcl/source/window/menu.cxx` (S0 cho phép);
  - `vcl/win/hst/coat-menu-corners.cxx` (chủ dự án yêu cầu "móc vcl/win tối thiểu"; tệp HST mới, không sửa tệp LO nào trong `vcl/win`);
  - `vcl/inc/hst/coat-menus.hxx`;
  - `vcl/Library_vcl.mk`, `vcl/Module_vcl.mk` (tệp dùng chung, mỗi tệp 1 dòng);
  - `tests/runtime/coat-screen-shot.ps1`.
- **Thanh trượt VCL dưới GTK** (S0 nhắc): đã kiểm tra, không cần sửa.
  - VCL `Slider` chỉ được tạo qua `VclBuilder`. Dưới gtk3 mọi hộp thoại dựng bằng GTK (`GtkScale`), và CSS `scale` của tầng 1 đã phủ phần này.
  - Không có thanh trượt VCL nào hiện ra dưới gtk3.

## Kiểm thử
- **Đỏ** (stub, giao diện cuối): q261121-052841-66a1. `CppunitTest_vcl_hst_menu_coat` chạy 6, hỏng 5, toàn bộ là assertion, không crash.
  - Test đạt sẵn là `testMenuFrameSwitches`: test này chỉ kiểm phía "tắt".
- **Xanh** (@f14f0cb0): q261121-052839-2d7b. `CppunitTest_vcl_hst_menu_coat` 6/6, `CppunitTest_vcl_hst_coat_controls2` và `CppunitTest_vcl_hst_coat` đều đạt. Các test phủ:
  - viền bo trong nội dung (sáng/tối, góc ngoài cung là bề mặt);
  - Win11 bo → không còn viền nội dung;
  - công tắc phần / High Contrast / `HST_UI_COAT=0` / nền tảng không native;
  - màu phím tắt (thường, dòng chọn, tắt, chữ chọn trắng);
  - vòng viền cửa sổ lấy màu bề mặt và kích thước không đổi;
  - CSS chỉ màu/bán kính, không có box-shadow.
- **Rà chéo Codex Sol:** sửa 6 điểm:
  - vòng lặp vẽ lại vô hạn (vì `ApplySettings` chạy mỗi lần vẽ, giờ bỏ `Invalidate`);
  - viền dày ở HiDPI (floor);
  - `window.popup` che góc CSD;
  - `box-shadow` đổi kích thước popup trên theme khác;
  - mũi tên cuộn bị tắt trông như đang bật;
  - test dùng `GetUseFlatMenus` (SAL_DLLPRIVATE) nên không link được.

  Không sửa:
  - CSS áp cho cả danh sách thả của combo box GTK: đó cũng là menu GTK, nên giống menu là đúng.
  - `setenv` trên MSVC: giống các test tầng 1; check-target không build trong gói Windows.
- **Chạy thật Windows 11** (HST5, MSI q261121-051924-f67a, 1920×1080, 100 % và 125 %): `check-context-menu-coat.py` + `verify`, **48/48 đạt**.
  - Trước: viền hệ thống xám (160,160,160).
  - Sau: vòng viền = bề mặt, viền DWM `aMenuBorder` hiện trên màn hình.
- **Độ trễ mở menu** (Shift+F10 → cửa sổ menu hiện; tắt/bật `FrameCoat/Menus` xen kẽ 4 vòng × 15 lần):
  - Windows HST5: trung vị 54,0 → 52,3 ms, **tỉ lệ 0,969** (≤ 1,02).
  - Linux X11 (gtk3, Xvfb, gói q261121-061608-383b): trung vị 87,9 → 75,0 ms, **tỉ lệ 0,852**. Máy chủ đang tải nhiều, nên các vòng dao động 67–110 ms. Kết luận chỉ là không chậm hơn; đo chính thức trên HST1 là việc của phase 15.
- **Linux gtk3** (Xvfb riêng :161, mọi lần chạy qua `no-hst-telemetry.sh`, gói q261121-061608-383b): 48/48 kiểm tra điểm ảnh đạt (sáng/tối × 100/125 % × 6 ca × trước/sau). Đỏ thật: trên gói tầng 1 (không có patch này), Linux tối cho nền menu (47,47,47), sai token `aMenuSurface` #1E2532.

## Ảnh (`/data/hst-agents/coat-p06/review/`)
- `windows/shots-100`, `windows/shots-125`: cho 6 ca × trước/sau × sáng/tối có hai loại ảnh:
  - ảnh cửa sổ (PrintWindow);
  - `*-screen.png` chụp màn hình có góc, viền và bóng DWM.
- `linux/`: gtk3, Xvfb 1920×1080, 100/125 %.
- "Trước" = cùng gói với `FrameCoat/Menus=false` (mục menu vẫn có lớp áo tầng 1).
- Ảnh tổng: [phase-06-menus-before-after.png](phase-06-menus-before-after.png).
- macOS: menu NSMenu gốc, ngoài phạm vi (chỉ ghi nhận).
- **Máy test:**
  - HST5 dùng 5 lượt khóa console (≤ 10 phút mỗi lượt; lượt đầu dừng vì Python của gói thiếu Pillow, đã sửa). Tỉ lệ hiển thị trả về 100 % (đã kiểm `SCALE 100`).
  - `D:\hst-test\coatp06` đã xóa, không còn tiến trình của tôi.
  - Không dùng HST1/HST4.
- **Gói ghim:** MSI q261121-051924-f67a, Linux q261121-061608-383b (cùng SHA f14f0cb0). Xvfb đã dừng; bản giải nén và cây nháp đã xóa.

## Lưu ý
0. Chủ dự án đã duyệt diện mạo menu (tờ Windows 11 100 %) lúc 06:32. Các ảnh 125 % và Linux dưới đây giữ nguyên diện mạo đó.
1. Góc bo Windows 11 do DWM vẽ nên không thấy trong ảnh PrintWindow, chỉ thấy trong `*-screen.png` (cần console đang hoạt động).
2. Bóng: Windows 11 dùng bóng DWM. Windows 10 giữ bóng `CS_DROPSHADOW` vuông có sẵn.
3. Dưới GTK không có compositor (Xvfb), cửa sổ menu vuông và góc ngoài cung lấy màu bề mặt. Khi có compositor thì góc bo do decoration CSD vẽ, còn viền/bóng theo theme.

## Câu hỏi chưa giải quyết
- Không có.
