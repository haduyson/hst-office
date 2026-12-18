# Start Center HST Office (lõi LibreOffice): đo hiện trạng, nguyên nhân gốc, phương án

Ngày: 02/12/2026 (Asia/Saigon). Giai đoạn 1 của mục "Start Center làm lại" (plan 261202-1125, Nhóm 2). Chưa sửa mã sản phẩm.
Bản đo: HST Office 1.0.4 (MSI đã cài trên HST5; `.deb` 1.0.4 tại `/home/remote/data/hst-office-1.0.4/`). Mã Start Center hiện tại là `patches/libreoffice/hst-start-center-redesign.patch` (canvas VCL tự vẽ, các tệp `sfx2/source/startcenter/hststartcenter*.cxx`, `vcl/source/hst/drawhelpers.cxx`).
Mốc so sánh: bản 1.1.x (Rust, `/home/hst-office`, chỉ đọc). Tôi lấy ảnh golden của bản này và ngân sách trong `docs/performance-budgets.md`, không chép mã.

## Kết luận ngắn

- Start Center chậm và giật vì **cách vẽ**, không phải vì nạp dữ liệu đồng bộ.
  - Mỗi lần một ô đổi trạng thái (rê chuột, focus), canvas vẽ lại **toàn bộ cảnh**: nền gradient, hai vòng sóng, mọi thẻ với 3 lớp bóng trong suốt, mọi viền khử răng cưa, mọi dòng chữ. VCL chỉ cắt (clip) phần pixel, còn mọi lệnh vẽ vẫn chạy.
  - Trên Windows (HST5), **mỗi lần đổi hover tốn khoảng 46 ms CPU** (trung vị; thẻ giải pháp tới 85 ms), mỗi nấc cuộn khoảng 45 ms, mỗi bước đổi kích thước bận khoảng 80 ms. Tức là chậm 3–5 khung hình 60 Hz cho mỗi thao tác. Ngân sách tương ứng của 1.1.x là 16 ms.
- Sự "thô" về hình thuộc **lớp áo LibreOffice còn lộ ra**:
  - thanh tiêu đề và thanh menu gốc (Tệp tin, Công cụ, HST, Trợ giúp) nằm trên trang;
  - ô tìm kiếm là widget gốc đặt chồng vào khung vẽ tay (trên Linux thành viền đôi; trên Windows chữ gợi ý nhỏ và lệch);
  - font hệ thống khác nhau theo hệ điều hành;
  - bóng 3 lớp 1 px gần như không thấy;
  - khi cửa sổ nhỏ, chữ bị thu nhỏ thay vì bố trí lại.
- Khởi động không phải nút thắt của Start Center:
  - cửa sổ hiện ở 1,34–1,77 s (Windows, khởi động ấm), vẽ xong ở khoảng 1,6 s;
  - luồng giao diện không bị chặn sau khi cửa sổ hiện (WM_NULL khứ hồi tối đa 0,7 ms);
  - phần riêng của Start Center khoảng 81 ms CPU (đo ở 1.0.3).
- **Khuyến nghị: phương án A** (viết lại lớp vẽ trong mã HST hiện có: vẽ theo vùng, cache nền và lớp tĩnh, bóng mờ dựng sẵn, bố cục theo mốc thay cho dò nhị phân, ô tìm kiếm tự vẽ, font đóng gói). Cộng thêm phần nhỏ của C: ẩn thanh menu gốc khi Start Center hiện. Chỉ chuyển sang B nếu A không đạt ngân sách.

## 1. Cách đo và giới hạn

| Mục | Windows (HST5) | Linux |
|---|---|---|
| Máy | Xeon E5-2680 v4, 32 GB, GT 730, 1920×1080 100 %, Win 11, MSI 1.0.4, Skia (skialo.dll nạp, `UseSkia=true`) | máy chủ dev, Xvfb `:471` 1920×1080, gtk3 (cairo/XRender), `.deb` 1.0.4 giải nén |
| Hồ sơ | hồ sơ riêng, sáng và tối, 40 tệp gần đây (2 ghim) | như Windows, chỉ sáng |
| Khởi động | 7 lần ấm (sáng) + 3 (tối): thời gian tới cửa sổ "HST Office", tới lần vẽ cuối, WM_NULL khứ hồi | `scripts/perf/startup-timing.py`, 7 lần ấm |
| Thao tác | gửi `WM_MOUSEMOVE`/`WM_MOUSEWHEEL` thẳng vào cửa sổ, đo thời gian đến khi tiến trình hết bận và chu kỳ CPU (`QueryProcessCycleTime`), 19 mục × 3 lần; `SetWindowPos` cho đổi kích thước | xdotool, đếm vùng vẽ lại bằng XDamage, `perf record` 2–3 kHz, CPU từ `/proc` |

Mã đo nằm ở `assets/start-center-measure-261202/harness/`. Số liệu thô: `windows-hst5-*.json`, `linux-startup.json`.

Giới hạn cần biết:
- **Màn hình console HST5 không cập nhật từ 07:56.**
  - Ảnh chụp luôn là khung cũ, một cửa sổ Chrome của phiên khác đang ở trên cùng.
  - Kernel-Power 566 ghi nhận phiên chuyển trạng thái lúc 11:58 với lý do SleepButton.
  - SendInput/SetCursorPos không tới được ứng dụng (CPU office bằng 0), kể cả sau lệnh bật màn hình (`SC_MONITORPOWER`).
  - Vì vậy trên Windows không đo được độ trễ tới khi điểm ảnh hiện ra màn hình, và không chụp được ảnh mới.
  - Đã thay bằng: (a) thông điệp gửi thẳng vào cửa sổ, đo thời gian bận của ứng dụng (cận dưới của độ trễ người dùng thấy, chưa cộng khung DWM 16,7 ms); (b) ảnh Windows 1.0.4 có sẵn từ 23/11 (`verify-1-0-4-windows-25d74d35`).
- HST3: console đang là phiên `admin` (kiemtra ngắt kết nối), nên tôi không dùng.
- 1.1.x: không dựng được ví dụ `bench_render` vì hook chặn mọi đường dẫn có chữ `target`. Tôi không vượt hook. Phần so sánh 1.1.x dùng ảnh golden (`crates/ui-kit/tests/golden/start-*.png`) và ngân sách trong `docs/performance-budgets.md`.
- Linux đo trên Xvfb của máy chủ dùng chung, nên thời gian khởi động dao động mạnh. Số CPU mỗi thao tác đáng tin hơn số thời gian.

## 2. Số đo

### Khởi động (ấm)

| | Windows HST5 | Linux (Xvfb) | Ngân sách 1.1.x |
|---|---|---|---|
| Cửa sổ đầu tiên (splash) | 0,34–0,51 s | 0,97–2,49 s | – |
| Start Center hiện | **1,34–1,77 s** (trung vị 1,49) | 1,16–2,83 s (trung vị 1,93) | 0,3 s tới khung Start đầu (2×) |
| Vẽ xong (pixel ngừng đổi) | 1,54–1,78 s (trung vị 1,62) | – | khung đầu 48 ms |
| Luồng giao diện bị chặn sau khi hiện | tối đa 0,7 ms (WM_NULL) | – | – |

- Thời điểm "tương tác được" thực tế trùng với lúc vẽ xong, khoảng 1,6 s.
- Cột `responsive_s` trong JSON (2,6–2,9 s) bị kéo dài bởi chi phí chụp PrintWindow (khoảng 275 ms mỗi lần), nên không dùng.
- Gần hết thời gian là lõi LibreOffice khởi động. Phần riêng của Start Center là khoảng 81 ms CPU (báo cáo home-103-v2).

### Tương tác (Windows HST5, CPU của soffice.bin)

| Thao tác | Bận (trung vị / p95 / max) | CPU | Ngân sách 1.1.x |
|---|---|---|---|
| Rê vào một mục | 47,6 / 81,5 / 86,9 ms | 46 ms (trung vị) | hover 16 ms, vẽ lại dưới 5 % pixel |
| Rê ra | 42,7 / 51,2 / 53,9 ms | 41 ms | |
| Theo nhóm (vào) | menu 32–56; ô tạo 33–48; dòng Gần đây 50–77; **thẻ giải pháp 48–87**; liên kết "Xem thêm" 39–45 ms | | |
| Di chuột trong cùng một mục | – | 0,11 ms mỗi lần | |
| Một nấc cuộn trên bảng Gần đây | 39–54 ms | 38–53 ms | cuộn bằng blit |
| Đổi kích thước một bước (`SetWindowPos`) | bận 33–93 ms (trung vị khoảng 81) | 19–72 ms | vẽ lại toàn khung 16 ms |
| Kéo đổi kích thước liên tục (60 bước, 42/s) | `SetWindowPos` chặn trung vị 16 ms, p95 50, max 66 ms | 1156 ms trong 1,44 s (80 % một lõi) | |
| Đứng yên 3 s | – | 11 ms | |

### Tương tác (Linux gtk3)

| Thao tác | Kết quả |
|---|---|
| Đổi hover (40 lần qua thẻ, ô, dòng) | khoảng **20 ms CPU** mỗi lần. Vùng XDamage chỉ bằng ô (ví dụ 142×100), nên invalidate đúng vùng nhưng hàm vẽ vẫn chạy cả cảnh |
| Một nấc cuộn | **2 lần vẽ lại toàn cửa sổ** (1816×964) mỗi nấc, khoảng 32 ms CPU |
| Đổi kích thước (bước 20 px) | 21 ms CPU mỗi bước khi rộng ≥ 1366; **44,5 ms** mỗi bước khi hẹp hơn (dò nhị phân để co vừa) |
| Tooltip | cửa sổ tooltip hiện sau khoảng 0,48 s, mỗi lần một lần vẽ |

### Bộ nhớ

| | Windows | Linux |
|---|---|---|
| Start Center đứng yên | Working set 115–123 MB, private 71–82 MB, 44 đối tượng GDI | RSS 203 MB (anon 69 MB) |
| Sau thao tác và đổi kích thước | private 70–83 MB; **GDI 44 → 67** sau đổi kích thước | không tăng |

Số GDI tăng khớp với bộ đệm icon theo từng cỡ điểm ảnh (`maIcons`), bộ đệm này không bao giờ xoá (xem mục 3). 1.1.x không có ngân sách bộ nhớ riêng cho Start.

### Hồ sơ perf (Linux)

- Đổi hover:
  - `libmergedlo` 31 %, `libcairo` 31 %;
  - `CairoCommon::drawPolyLine` (viền bo góc, vòng focus, đường sóng) 13,9 %;
  - `drawPolyPolygon` (nền thẻ, 3 lớp bóng) 8 %;
  - chữ 5,6 %;
  - `XRenderCompositeTrapezoids` 3,4 %: hình khử răng cưa được chia thành hình thang rồi gửi cho X server.
- Đổi kích thước:
  - dựng glyph (`FT_Load_Glyph` 4,4 %, `TT_RunIns` 3,4 %): mỗi tỉ lệ co là một cỡ chữ mới, nên bộ đệm glyph trượt;
  - giải nén PNG và premultiply (`inflate` 2,1 %, `premultiply` 1,3 %): logo và icon được dựng lại theo từng cỡ.

## 3. Nguyên nhân gốc

Tham chiếu theo tệp trong `hst-start-center-redesign.patch`.

1. **Vẽ cả cảnh mỗi lần.**
   - `HstStartCenterCanvas::Paint` (`hststartcentercanvaspaint.cxx`, đầu hàm) bỏ qua `rRect`, và lần nào cũng gọi `DrawBackground`, `PaintLeft`, `PaintCentre`, `PaintRecent`, `PaintPinned`.
   - `SetHover` và `InvalidateItem` (`hststartcentercanvas.cxx`) chỉ invalidate đúng ô, nhưng phần CPU vẫn tỉ lệ với cả cảnh. Đây là lý do 46 ms (Windows) và 20 ms (Linux) mỗi hover.
2. **Không có lớp nền cache.**
   - `DrawBackground` (`vcl/source/hst/drawhelpers.cxx`) vẽ lại mỗi lần: gradient toàn khung, 2 vòng tròn tô gradient và 2 đường viền khử răng cưa 1,5 px.
   - `DrawCardShadow` vẽ 3 đa giác `DrawTransparent` cho mỗi thẻ: 6 thẻ giải pháp, bảng Gần đây, thẻ Được ghim; thẻ đang hover vẽ bóng 2 lần.
   - 1.1.x giữ nền thành một layer (`mark_background`) và chỉ dựng lại khi đổi kích thước hoặc theme.
3. **Cuộn bằng cách tính lại bố cục và vẽ lại toàn bộ.**
   - `Scroll()` gọi `Relayout()`, rồi `Invalidate()` toàn canvas.
   - `Relayout` báo `LayoutChanged`, `PlaceChildren` đặt lại ô tìm kiếm, nên có thêm một lần vẽ toàn bộ (XDamage thấy 2 lần mỗi nấc).
   - Không có blit cuộn.
4. **Đổi kích thước chạy đồng bộ và nặng.**
   - Mỗi `Resize()` gọi `Relayout()` ngay trên luồng giao diện.
   - Khi cửa sổ nhỏ hơn thiết kế, `Relayout` dò nhị phân `FIT_STEPS = 7`. Mỗi bước gọi `MeasureInput`: 7 lần đặt font và đo, 6 lần `GetTextRect` ngắt dòng tagline, 1 lần tiêu đề. Rồi `LeftTextRoom` (tối đa 3 vòng nữa) và `Fits`.
   - Mỗi tỉ lệ co đổi cỡ chữ (`mfFont`) và cỡ icon. Vì vậy bộ đệm glyph trượt, SVG icon ứng dụng (`RenderAppIcon`, viewBox 1024) và PNG logo được dựng lại cho từng cỡ.
   - `maIcons` giữ mọi cỡ đã gặp mà không giới hạn, nên số đối tượng GDI tăng (44 → 67).
5. **Bộ đệm đôi của cả khung.**
   - Canvas bật `RequestDoubleBuffering(true)`, mà cờ này thuộc về frame.
   - Đã từng gây lỗi Sheets không vẽ lưới (sửa ở `cf998cf7` bằng cách trả lại khi dispose). Đây là dấu hiệu Start Center móc vào lõi ở chỗ dễ vỡ.
   - Mọi lần vẽ còn đi qua một lần chép bộ đệm.
6. **Hỗn hợp widget gốc và vẽ tay.**
   - Ô tìm kiếm là `weld::Entry` thật (GtkEntry hoặc Edit của Win32) đặt vào khung tự vẽ.
   - Linux: viền chữ nhật của GtkEntry nằm trong khung bo góc (viền đôi, `lo104-linux-search-entry-zoom.png`).
   - Windows: chữ gợi ý nhỏ hơn và lệch lên so với khung.
   - Font của entry bị đổi riêng mỗi khi co (`PlaceChildren`).
7. **Font theo hệ điều hành.**
   - `UseFont` gọi `MakePixelFont` từ font giao diện hệ thống (Segoe UI trên Windows, font hệ thống trên Linux, SF trên macOS). Ba hệ điều hành ra ba nhịp chữ khác nhau.
   - Bố cục phải đo lại chữ và co để vừa. 1.1.x đóng gói Noto Sans với thang chữ cố định.
8. **Chiều sâu hình ảnh yếu.**
   - Bóng là 3 lớp, mỗi lớp lệch 1 px, độ mờ đục 4,5 % (sáng) hoặc 14 % (tối), nên thẻ trông phẳng và thô.
   - 1.1.x dùng bóng mờ (blur 8–10, lệch y 2, màu #1b3a66 khoảng 8 %).
9. **Khung cửa sổ của LibreOffice lộ ra.**
   - Thanh tiêu đề hệ điều hành và thanh menu gốc (khung framework) nằm trên Start Center. 1.1.x có caption riêng 48 px liền với nền.
   - Trên Linux còn có lệch 27 px của trợ năng (lỗi gốc LO, báo cáo home-103-v2).
10. **Co cả trang thay vì bố trí lại.**
    - Cửa sổ nhỏ (1366×768 ở 125 %, hoặc cửa sổ thu nhỏ) làm mọi thứ co theo `mfFit`/`mfFont`, nên chữ nhỏ dần.
    - 1.1.x dùng các mốc bố cục: dưới 1280 rộng là "compact", dưới 900 cao là "short". Cột và khoảng cách đổi, cỡ chữ giữ nguyên.

Không phải nguyên nhân (đã kiểm):
- Banner và feed: đã bỏ khỏi Start Center ở v2.
- Thời gian sửa tệp: đọc trên luồng phụ (`TimesThread`).
- Đứng yên: 11 ms CPU trong 3 s, không có hẹn giờ vẽ lại.
- Luồng giao diện: không bị chặn khi khởi động.
- Di chuột trong một mục: 0,11 ms.

## 4. So sánh hình ảnh

- Windows 1.0.4 cạnh 1.1.x: ![](assets/start-center-measure-261202/side-by-side-windows-light.png)
- Linux 1.0.4 (1366×741) cạnh 1.1.x (1366×768): ![](assets/start-center-measure-261202/side-by-side-linux-1366-light.png)
- Ô tìm kiếm Linux (viền đôi): ![](assets/start-center-measure-261202/lo104-linux-search-entry-zoom.png)
- 1.1.x tham chiếu: `hst-1x-start-1366x768-100-{light,dark}.png`, `hst-1x-start-1366x768-125-light.png`, `hst-1x-start-1920x1080-100-light.png`.

Khác biệt chính, theo thứ tự người dùng thấy:
1. Thanh tiêu đề và menu gốc so với caption liền nền.
2. Ô tìm kiếm: viền đôi hoặc chữ gợi ý lệch, so với ô cao 46 px có kính lúp, chữ 15 px.
3. Cột trái hẹp (khoảng 276 so với 392 px ở 1366): thẻ giải pháp chật, tagline khoảng 11 px so với 13 px.
4. Bóng gần như không thấy so với bóng mờ mềm.
5. Thang chữ khác nhau theo hệ điều hành.
6. Bảng Gần đây có thanh cuộn mảnh tự vẽ. 1.1.x ẩn cột Vị trí khi hẹp (tên cần ít nhất 240 px).

Bố cục tổng thể (cột trái, lời chào, tìm kiếm, 3 ô, bảng, Được ghim) đã khớp. Khoảng cách chủ yếu nằm ở chi tiết và độ mượt.

Đặc tả clean-room rút từ 1.1.x (giá trị, không có mã):
- Token: canvas sáng #fcfdfe, dải trên #e3eefb; sidebar #eff6fe → #e7f1fe; thẻ #ffffff, viền #dde3ec; nhấn #1a6fd8; lời chào #0b3d91; hover #dfecfc; chọn #cde1fb.
- Bo góc 4, 8, 10, 12. Khoảng cách 2–32.
- Chữ: display 36 đậm, title 19, nav 17, body 15, caption 13.
- Ở 1366: sidebar 392 px, cột giữa lề 32, cột ghim 280. Ô tìm kiếm cao 46, ô tạo cao 96 (cách nhau 20), dòng bảng 50, mục ghim 76.
- Không có hoạt ảnh: hover đổi tức thì. Cuộn 48 px mỗi nấc.
- Ngân sách: hover 16 ms, vẽ lại toàn khung 16 ms, khung đầu 48 ms.

## 5. Phương án

### A. Viết lại lớp vẽ trong mã HST hiện có (VCL, cùng mã cho ba hệ điều hành)

Phạm vi: các tệp `hststartcenter*.cxx` và `drawhelpers.cxx` trong patch HST. Móc vào lõi giữ nguyên (`backingcomp.cxx`).

Việc cần làm:
- **Vẽ theo vùng:** `Paint` chỉ vẽ phần tử giao với `rRect` (mỗi phần tử biết hình chữ nhật của mình, đã có ở `Layout::ItemRect`).
- **Cache:** nền (gradient, sóng, panel trái) và lớp tĩnh (khung thẻ, bóng, tiêu đề) vào `VirtualDevice`/`Bitmap` theo kích thước và theme. Hover chỉ phủ một thẻ lên lớp đó.
- **Bóng mờ thật:** dựng một lần thành ảnh 9 mảnh (nine-slice), không vẽ đa giác trong suốt mỗi lần.
- **Cuộn:** chỉ vẽ lại vùng thân bảng (hoặc dùng `Window::Scroll` để blit), không `Relayout`.
- **Đổi kích thước:** thay dò nhị phân bằng mốc bố cục như 1.1.x (compact, short, cỡ chữ cố định); gom `Relayout` vào một Idle (một lần mỗi vòng sự kiện); icon theo vài cỡ cố định, bộ đệm có giới hạn.
- **Ô tìm kiếm tự vẽ** (có trợ năng `CanvasAccessible` và IME qua `ExtTextInput`), hoặc giữ entry nhưng bỏ viền và dùng cùng font và căn giữa (rẻ hơn, khó đẹp đều trên ba hệ điều hành).
- **Font đóng gói:** dùng Noto Sans cho Start Center thay vì font hệ thống; bóng và token theo đặc tả trên. Gói `.deb` 1.0.4 có 16 tệp NotoSans trong `share/fonts/truetype`; MSI 1.0.4 cài 16 tệp NotoSans vào `C:\Windows\Fonts` (đã kiểm trên HST5, lần đầu tôi tìm nhầm trong thư mục cài); `.dmg` cần kiểm.
- Bỏ `RequestDoubleBuffering` của frame; canvas tự giữ bộ đệm của mình.

Chi phí: khoảng 5–7 ngày công tác tử, cộng 1–2 ngày đo và chụp trên ba hệ điều hành.
Rủi ro: thấp. Không đụng lõi; test có sẵn (`CppunitTest_sfx2_hst_startcenter`, kiểm tra runtime) giữ làm lưới an toàn.
Hệ điều hành: Windows (Skia) và macOS (Skia/Metal hoặc Quartz) hưởng cache bitmap tốt nhất. Linux gtk3 vẫn qua cairo/XRender, nhưng chỉ còn blit vài ô.
Mục tiêu đo được trên HST5: hover ≤ 8 ms CPU (p95 ≤ 12), một nấc cuộn ≤ 12 ms, một bước đổi kích thước ≤ 16 ms, đứng yên 0, số GDI không tăng theo đổi kích thước, khởi động không chậm thêm (≤ +50 ms).

### B. Bề mặt vẽ riêng (scene giữ lại + damage, như 1.1.x) trong một cửa sổ con

- Dựng một scene giữ lại (retained) với vùng hỏng (damage), vẽ thẳng bằng Skia (`SkCanvas`) trên một cửa sổ con hệ thống.
- Windows và macOS có sẵn Skia trong VCL.
- Linux gtk3 không dùng Skia nên cần đường cairo riêng, hoặc tự rasterize bằng Skia rồi đẩy bitmap.
- Chi phí: 2–3 tuần. Hai đường vẽ, phải tự làm lại trợ năng, IME và ô nhập, HiDPI, đổi theme, cửa sổ con trên Wayland/X11/macOS.
- Rủi ro: trung bình đến cao.
- Lợi ích thêm so với A: nhỏ. Sau A, chi phí còn lại chủ yếu là blit.

### C. Sửa lõi (vcl/sfx2/framework)

- (1) Ẩn thanh menu gốc khi frame chỉ chứa Start Center, giữ F10/Alt cho bàn phím và trợ năng.
- (2) Caption riêng cho mọi cửa sổ: tiếp plan 261114-1150-custom-titlebar (đang tạm dừng, đã ghi rủi ro WM_NCCALCSIZE, Snap, UIA).
- (3) Tinh chỉnh flush Skia trên Windows và đường XRender của gtk3 để chỉ đẩy vùng hỏng.
- Chi phí: (1) khoảng 1–2 ngày; (2) 1–2 tuần (Windows), macOS và Linux riêng; (3) không rõ, cần đo thêm.
- Rủi ro: (1) thấp đến trung bình; (2) và (3) cao, vì đụng mọi cửa sổ và tốn công khi rebase lõi.

### Khuyến nghị

- **A + C(1).**
  - A gỡ đúng các nguyên nhân 1–8 và 10 trong phạm vi mã HST, cùng một mã cho ba hệ điều hành.
  - C(1) bỏ thanh menu, cái lộ rõ nhất trong nguyên nhân 9, với ít rủi ro.
- Caption riêng (C(2)) để quyết định sau, cùng plan custom titlebar.
- B chỉ cân nhắc nếu A không đạt các mục tiêu đo ở trên.

## 6. Việc cần để đo trọn vẹn trên Windows

- Màn hình console HST5 cần được bật thật (hoặc qua UltraViewer) để đo độ trễ tới điểm ảnh và chụp ảnh sáng/tối/125 %. Hiện console không nhận input tổng hợp.
- HST3 chỉ dùng được khi console là kiemtra.

## Dọn dẹp

- Đã nhả `C:\hst-test\console-lock.txt` trên HST5 và xoá `C:\hst-test\scm`.
- Đã dừng Xvfb `:471` (tiến trình của tôi) và xoá `/data/hst-agents/scm-linux`.
- Đã gỡ worktree `/home/wt/sc-measure`.
- Không build, không commit, không push.

## Câu hỏi còn mở

1. Chủ dự án chọn phương án nào: A + C(1) (khuyến nghị), A riêng, hay B?
2. Thanh menu gốc trên Start Center: ẩn hẳn (chỉ hiện khi bấm Alt/F10) hay giữ?
3. Ô tìm kiếm: tự vẽ hoàn toàn (đẹp đều, tốn công hơn) hay giữ entry gốc đã chỉnh viền và font?
4. Font Start Center: Noto Sans đóng gói giống 1.1.x hay giữ font hệ thống (Segoe UI trên Windows)?
5. Cần người bật màn hình console HST5 (hoặc trả HST3 về kiemtra) để đo độ trễ hiển thị và chụp ảnh Windows ở giai đoạn sau.
6. Cho phép dựng `bench_render` của 1.1.x vào một thư mục riêng (cần sửa `.ckignore` cho mẫu `target`) để đo hai bản trên cùng máy không?
