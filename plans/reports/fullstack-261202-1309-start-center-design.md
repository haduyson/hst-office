# Start Center 1.0.5: thiết kế cuối (scene giữ lại, một đường vẽ Skia, thanh tiêu đề và menu, ô tìm kiếm tự vẽ)

Ngày: 02/12/2026 (Asia/Saigon). Chủ dự án duyệt hướng B + C lúc 13:09. Nền số đo: `fullstack-261202-1125-start-center-measure.md`.
Nhánh gốc: `feat/start-center-1.0.5` (từ `main`). Mỗi chặng là một nhánh con và một patch riêng, đặt sau `hst-start-center-redesign.patch` trong `series`.

## 1. Kiến trúc

```
sfx2 (HST, Start Center)                          vcl (HST, dùng chung, Skia)
┌──────────────────────────────┐   build nodes    ┌────────────────────────────────────────────┐
│ HstStartCenterWindow         │ ───────────────▶ │ hst::scene::Scene     nút + trạng thái     │
│  Layout (mốc bố cục)         │   states, anim   │ hst::scene::Painter   hình, chữ, ảnh, bóng │
│  Canvas: hit test, phím, a11y│ ◀─────────────── │ hst::scene::Text      Noto Sans + HarfBuzz │
│  Animator (Timer 16 ms)      │   dirty region   │ hst::scene::Presenter vùng bẩn → cửa sổ    │
└──────────────────────────────┘                  └────────────────────────────────────────────┘
```

**Scene giữ lại.** Mỗi lần bố cục, Start Center dựng một danh sách nút. Mỗi nút có:
- hình chữ nhật bao (đã tính phần bóng);
- tầng: nền, tĩnh hoặc tương tác;
- hàm vẽ, nhận một `Painter` và trạng thái của nút (hover, nhấn, focus, tiến độ hoạt ảnh 0..1).

Đổi trạng thái chỉ đánh dấu bẩn hình bao của nút đó. `Paint(rRect)` chỉ vẽ các nút giao với vùng bẩn, cắt theo vùng.

**Một đường vẽ chung cho ba hệ điều hành.** Vẽ bằng Skia raster (CPU) vào bộ đệm cỡ vùng bẩn, rồi đưa lên cửa sổ bằng một `Bitmap` VCL.
- Skia có trong cả ba gói: `libskialo.so` trên Linux, `skialo.dll` trên Windows, Skia/Metal trên macOS.
- VCL không cần dùng Skia làm backend: gtk3 trên Linux vẫn vẽ cửa sổ bằng cairo, chỉ nhận một ảnh đã dựng sẵn.
- Phần duy nhất tách theo hệ điều hành là **tạo typeface từ tệp font**, khoảng 20 dòng: Skia của LibreOffice chỉ biên dịch trình quản lý font của từng nền (fontconfig/FreeType trên Linux, DirectWrite trên Windows, CoreText trên macOS; xem `external/skia/Library_skia.mk`).
- Shaping (HarfBuzz), bố cục chữ, hình, bóng, ảnh và hoạt ảnh dùng chung một mã.

**Bộ nhớ.** Không giữ bộ đệm toàn cửa sổ.
- Mỗi lần vẽ chỉ cấp bộ đệm tạm cỡ vùng bẩn (vẽ lại toàn khung 1920×1080 là 8 MB tạm thời). VCL đã có bề mặt cửa sổ của nó.
- Các thứ được cache, đều có giới hạn và LRU:
  - bóng mờ dựng sẵn dạng 9 mảnh: tối đa 16;
  - icon và logo dạng `SkImage` theo vài cỡ cố định: tối đa 64;
  - lượt chữ đã shape: tối đa 512;
  - glyph: bộ đệm strike của chính Skia (có giới hạn mặc định).
- Mục tiêu: private bytes tăng không quá 20 % so với 1.0.4 (71 MB → ≤ 85 MB trên HST5).

**Lớp tĩnh.**
- Nền (gradient và sóng) là shader Skia, vẽ cắt theo vùng bẩn nên rẻ với vùng nhỏ.
- Bóng là ảnh 9 mảnh: mờ một lần, dùng lại cho mọi thẻ cùng bán kính và theme.
- Chữ tĩnh dùng lượt shape đã cache.
- Không còn đa giác trong suốt nhiều lớp, không còn `RequestDoubleBuffering` của frame.

**Hoạt ảnh.**
- Hover và nhấn chuyển màu, nâng thẻ 1 px và đậm bóng trong 120 ms, ease-out.
- Đổi màn hình (Trang chủ, Gần đây, Đã ghim) mờ dần 150 ms.
- Đồng hồ chỉ chạy khi có hoạt ảnh và chỉ làm bẩn nút đang chạy.
- Tôn trọng "giảm chuyển động" (`MiscSettings::GetUseReducedAnimation`).

**Bố cục theo mốc (chặng 2).**
- Bỏ dò nhị phân thu nhỏ chữ. Cỡ chữ cố định theo thang token.
- Cột và khoảng cách đổi theo mốc: compact khi rộng < 1280, short khi cao < 900 (logic px), giống tinh thần 1.1.x.
- Thứ tự gập khi hẹp: cột Vị trí, rồi thẻ Được ghim, rồi nhãn menu.
- Bố cục tính lại một lần mỗi vòng sự kiện (Idle), không chạy trong từng `Resize`.

**Ô tìm kiếm tự vẽ (chặng 4).** Là một nút của scene, có mô hình soạn thảo riêng:
- caret, chọn bằng chuột và phím;
- chép, cắt, dán qua clipboard VCL;
- IME qua `CommandEventId::ExtTextInput` và `SetInputContext`/`SetCursorRect` (gõ Telex/VNI của Unikey, EVKey, IBus);
- trợ năng qua `AccessibleText` trong `CanvasAccessible`.

**Font.** Noto Sans của chính bộ cài, tìm theo thứ tự:
1. `$BRAND_BASE_DIR/share/fonts/truetype` (Linux, Windows);
2. `Resources/fonts/truetype` (macOS);
3. `%WINDIR%\Fonts` (MSI 1.0.4 cài 16 tệp NotoSans vào đây, đã kiểm trên HST5).

Thiếu cả ba thì quay về font giao diện của VCL qua typeface hệ thống (chỉ để không trắng chữ; được ghi log).

## 2. Ranh giới mô-đun: HST và lõi

| Phần | Tệp | Giấy phép |
|---|---|---|
| Lõi scene (mới) | `include/vcl/hst/scene.hxx`, `vcl/source/hst/scene/{painter,text,typeface-*,presenter,cache}.cxx` | LicenseRef-HST-Proprietary |
| Start Center | `sfx2/source/startcenter/*` (đã có, của HST) | LicenseRef-HST-Proprietary |
| Makefile LO | `vcl/Library_vcl.mk` (thêm đối tượng), `sfx2/CppunitTest_sfx2_hst_startcenter.mk` | MPL-2.0 (tệp gốc) |

Patch lõi cần (ngoài tệp HST):

| Chặng | Patch | Tệp lõi | Vì sao |
|---|---|---|---|
| 1 | `hst-start-center-scene.patch` | `vcl/Library_vcl.mk` (thêm 6 đối tượng, `use_externals harfbuzz skia` đã có) | dựng lõi scene |
| 3 | `hst-start-center-chrome.patch` | `framework/source/services/backingcomp` hoặc `sfx2/source/dialog/backingcomp.cxx` (ẩn menubar khi frame chỉ có Start Center; Alt/F10 hiện lại qua `LayoutManager`) | thanh menu gốc |
| 3 | `hst-custom-titlebar.patch` (nối `feat/custom-titlebar`) | `vcl/win/window/salframe.cxx`, `vcl/source/window/brdwin.cxx`, `vcl/inc/salframe.hxx` + tệp HST mới | thanh tiêu đề riêng (Windows) |
| 3 | `hst-macos-fullsize-titlebar.patch` | `vcl/osx/salframeview.mm`, `salframe.cxx` | macOS: nội dung tràn dưới thanh tiêu đề, giữ đèn giao thông |

Linux giữ thanh tiêu đề của trình quản lý cửa sổ. GTK3 trong VCL không có header bar cho frame tài liệu; làm CSD sẽ đụng mọi cửa sổ, Wayland và X11 khác nhau, và người dùng GNOME/KDE quen thanh tiêu đề hệ thống. Trên Linux chỉ ẩn thanh menu.

## 3. Chặng và nghiệm thu

| Chặng | Nhánh | Nội dung | Nghiệm thu đo được |
|---|---|---|---|
| 1 | `feat/start-center-1.0.5-scene` | lõi scene (Painter Skia, chữ Noto+HarfBuzz, bóng 9 mảnh, presenter vùng bẩn, cache có giới hạn); toàn bộ Start Center vẽ qua scene; hover/nhấn có hoạt ảnh; bỏ bộ đệm đôi của frame | hover ≤ 8 ms CPU (trung vị, HST5, đo bằng thông điệp gửi thẳng); hiện Start Center không chậm hơn 1.0.4 (±5 %); private ≤ +20 %; test CppUnit cũ xanh; ảnh trước/sau sáng, tối, 1366, 1920 |
| 2 | `feat/start-center-1.0.5-layout` | cuộn chỉ vẽ thân bảng; bố cục theo mốc, Idle gom `Resize`; bỏ thu nhỏ chữ; chuyển cảnh mờ | nấc cuộn ≤ 12 ms; bước đổi kích thước ≤ 16 ms CPU; số GDI không tăng khi đổi kích thước; 1366×768 và 125 % không cắt chữ |
| 3 | `feat/start-center-1.0.5-chrome` | ẩn menubar (Alt/F10); thanh tiêu đề riêng Windows; macOS tràn nội dung | menubar ẩn trên Start Center, hiện bằng Alt/F10, trình đọc màn hình đọc được menu; NCHITTEST/Snap/UIA trên HST5/HST3 |
| 4 | `feat/start-center-1.0.5-search` | ô tìm kiếm tự vẽ (IME, chọn, chép/dán, trợ năng); kiểm Noto Sans trong `.dmg` | gõ Telex/VNI ra đúng chữ; Ctrl+A/C/X/V; NVDA và Orca đọc giá trị; ảnh không còn viền đôi |

Mỗi chặng dừng để chủ dự án duyệt ảnh trước khi gộp. Số đo dùng bộ đo trong `assets/start-center-measure-261202/harness/`.

## 4. Rủi ro

| Rủi ro | Cách xử lý |
|---|---|
| Skia raster khác độ sắc so với VCL | viền theo mép điểm ảnh (giữ quy tắc `testCrispBorders`), test điểm ảnh trên scene |
| Glyph khác nhau theo hệ điều hành (scaler gốc của mỗi nền) | chấp nhận: hinting theo hệ điều hành là đúng ý người dùng; metrics lấy từ HarfBuzz nên bố cục giống nhau |
| macOS Retina | dựng ở `GetDPIScaleFactor()` × px, vẽ ảnh về cỡ logic |
| Trình đọc màn hình | `CanvasAccessible` giữ nguyên; scene không đổi cây trợ năng |
| Test headless (svp) | Skia raster độc lập backend, chạy được trong CppUnit |
| Thiếu Noto Sans | quay về typeface hệ thống, ghi `SAL_WARN` |

## 5. Không làm

Tài khoản, chia sẻ, đồng bộ; đổi giao diện mặc định sáng/tối (tác tử khác); vẽ lại cửa sổ tài liệu.

## 6. Chặng 3 và 4 đã làm (03/12/2026), việc để lại

Nhánh: `feat/start-center-1.0.5` (fast-forward tới `3ebc1eb6`, gồm `feat/start-center-1.0.5-chrome` và `feat/start-center-1.0.5-search`). Ảnh và log Windows: `assets/start-center-chrome-search-261203/`.

- Chặng 3: menubar ẩn trên Start Center (cả ba hệ điều hành), hiện bằng Alt/F10, Esc ẩn lại; thanh tiêu đề tự vẽ trên Windows (`hst-start-center-chrome.patch`, API `include/vcl/hst/titlebar.hxx`). Độ tương phản cao, toàn màn hình và trình chiếu giữ thanh tiêu đề hệ thống.
- Chặng 4: ô tìm kiếm tự vẽ (`hst-start-center-search.patch`): caret, chọn, hoàn tác, clipboard, IME, `XAccessibleEditableText`; không còn `.ui` riêng cho ô tìm.
- Chưa làm: `hst-macos-fullsize-titlebar.patch` (không có máy Mac để build và thử); macOS hiện chỉ không hiện menubar trong cửa sổ (menubar macOS là của hệ thống, giữ nguyên).

**Để lại cho 1.0.6:**
- Bước đổi kích thước khi cửa sổ rộng còn khoảng 27 ms (CPU trung vị trên HST3). Chưa làm tiếp; hướng xử lý phải nằm trong scene/Start Center, không đụng tầng Skia của VCL.
- Đường trình bày GDI dự phòng (`scene-present-win.cxx`, khi không có Skia) chưa từng chạy thật trên máy nào; giữ nguyên, không mở rộng, có ghi chú trong code. Cần một lần thử với Skia tắt trước khi dựa vào nó.
- Kiểm thử NVDA/Orca thật (HST5/HST3 chưa cài NVDA; đã kiểm qua MSAA, là thứ NVDA đọc).
