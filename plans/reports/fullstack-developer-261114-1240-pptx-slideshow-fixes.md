# Trình chiếu .pptx (bộ tham chiếu 2024) trên HST Slides – sửa lỗi cho 1.0.2

## Tóm tắt (tiếng Việt)

Nhánh `fix/pptx-slideshow-compat` (6a95084a) đã được push và đưa vào build train (`--platform both`). Có 5 bản vá, chỉ nối thêm vào cuối `series`. Lệnh fresh-apply kết thúc với mã 0.

1. **Font** (`hst-font-width-fallbacks.patch`)
   - Thiếu Segoe UI: dùng Liberation Sans.
   - Thiếu Aptos, Aptos Display hoặc Aptos Narrow: dùng Calibri; nếu cũng thiếu Calibri thì dùng Carlito.
   - Bảng thay thế nằm trong `aMetricCompatibleMap` (vcl), nên áp dụng cho cả Windows và Linux. Chú thích trong mã ghi rõ đây là khớp độ rộng, không phải tương thích metric.
   - Aptos được đo trên HST4: bộ tham chiếu tự tải Aptos về cloud font cache khi deck dùng font này. File được đọc tại chỗ, không sao chép, không phân phối.
   - Đã kiểm tra: PDF xuất trên Linux dùng Carlito thay cho Aptos và Liberation Sans thay cho Segoe UI (bản batch5 dùng Noto Sans cho cả hai).
2. **Chuyển cảnh khi lưu lại** (`hst-pptx-transition-roundtrip.patch`)
   - Slide không có hiệu ứng không còn bị thêm `<p:transition spd="slow" p14:dur="2000"/>` rỗng.
   - Slide chỉ có thời gian tự chuyển (`advTm`, không hiệu ứng) giờ tự chuyển đúng khi mở. Trước đây mất, trừ khi file tình cờ có p14:dur.
   - Hiệu ứng "Cắt" thường (`<p:cut/>`) khi mở là chuyển tức thì, khi lưu lại vẫn ghi `<p:cut/>`.
3. **Hiệu ứng 2024 và media lặp** (`hst-pptx-2024-slideshow-import.patch`)
   - Các preset p15 chưa hỗ trợ (origami, airplane, curtains, …) trước đây không có hiệu ứng; nay chuyển bằng mờ dần, giống fallback của chính file.
   - Morph vốn đã rơi về mờ dần; giờ có test bảo vệ.
   - Video và âm thanh đặt "lặp đến khi dừng" nay lặp thật khi trình chiếu (đặt thuộc tính Loop của đối tượng media).
4. **Hộp lỗi media trên Windows** (`hst-avmedia-win-no-error-box.patch`, chỉ Windows)
   - Trên máy không có thiết bị phát âm thanh (HST5 không có), slide có âm thanh hoặc video bật hộp "Error … (hr=0xC00D36FA)" bằng tiếng Anh. Hộp này chiếm focus, trình chiếu ngừng nhận phím, và cửa sổ tài liệu mất sau khi nhấn Esc.
   - Nay lỗi chỉ được ghi log. Trình chiếu chạy tiếp; trên HST5 video vẫn phát và lặp.

Kiểm tra:
- Build module Linux q261114-142315-867e: PASS cả 4 CppunitTest (`vcl_font`, `sd_export_tests`, `sd_import_tests`, `sd_import_tests2`). Các file test mới đều được biên dịch lại.
- Overlay Windows q261114-161904-2957 (vcl, oox, avmedia, Library_merged, sd), áp lên một bản giải nén MSI batch5 riêng trên HST5.
- Trình chiếu thật trên HST5, so sánh trước và sau khi vá. F5, Shift+F5, Esc và các cú nhấp chỉ gửi tới HWND của HST đã xác minh, qua lớp safe-input. Có khóa console; màn hình 100%, không đổi.

## Status

DONE_WITH_CONCERNS. Đã sửa đủ 4 quyết định của chủ sở hữu, cộng thêm 2 lỗi trình chiếu có tác động cao tìm được khi đo (origami không có hiệu ứng; hộp lỗi media trên Windows). Đã test, đã push, đã vào train. Còn lại là các hạng mục có ước lượng bên dưới, cùng một lần kiểm tra video lặp lâu hơn trên máy có loa.

## Môi trường

- Bộ tham chiếu: POWERPNT 16.0.15601.20142 trên HST4, phiên kiemtra (scheduled task trong phiên riêng; không dùng `ui`, không đụng phiên Admin).
- Bản batch5 trên HST5: MSI `D:\hst-test\batch5\HSTOffice_1.0.1_Win_x86-64_en-US_vi.msi` (10:42), giải nén riêng bằng `msiexec /a` vào `D:\hst-test\pptx-show\inst` (nền) và `D:\hst-test\pptx-show\inst-fix` (nền cộng overlay). Không cài vào hệ thống.
- Linux: AppImage và deb batch5 (q261114-093804-d51a). Bản đã vá là deb batch5 cộng overlay q261114-142315-867e, nằm trong `/data/hst-agents/fix-pptx-slideshow-compat/ref`.
- Lưu ý: khi chạy lượt nền trên HST5 đang có build Windows chạy song song, nên thời gian khởi động trình chiếu bị trễ khoảng 1–2 giây. Kết luận về thứ tự và thời gian dựa trên lượt sau, khi máy nhẹ hơn.

## Đo font (HST4, độ rộng tiến của câu mẫu tiếng Anh và tiếng Việt)

| Font thay thế | /Aptos EN | /Aptos VI | Chiều cao dòng (em) | x-height | Ghi chú |
|---|---|---|---|---|---|
| Aptos (gốc) | 1.000 | 1.000 | 1.221 | 0.476 | |
| Carlito = Calibri | 0.959 | 0.958 | 1.221 | 0.478 | **Chọn**: dòng và x-height trùng gần như tuyệt đối |
| Linux Biolinum G | 0.975 | 0.982 | 1.140 | 0.432 | Gần nhất về độ rộng, nhưng chữ trông nhỏ hơn 9% |
| Liberation Sans | 1.043 | 1.057 | 1.117 | 0.528 | Rộng hơn, dễ tràn dòng |
| Noto Sans (cũ) | 1.106 | 1.109 | 1.362 | 0.536 | |

Aptos Display so với Carlito: 1.028/1.031. Aptos Narrow so với Carlito: 1.044/1.043; Liberation Sans Narrow thiếu 23 ký tự tiếng Việt nên bị loại. Segoe UI so với Liberation Sans: 1.003/1.014 theo đo trước, 1.004/1.010 theo đo lần này. Coordinator đã duyệt chọn Carlito.

## Ma trận cuối (mở / chỉnh sửa / trình chiếu / lưu lại)

"Trước" là batch5; "Sau" là nhánh này. Lưu lại được đo trên Linux (pptx → pptx, rồi mở lại).

| Hạng mục | Mở | Chỉnh sửa | Trình chiếu (HST5) | Lưu lại | Ghi chú |
|---|---|---|---|---|---|
| Font Aptos / Segoe UI | OK | Sau: Carlito / Liberation Sans (trước: Noto Sans) | OK | OK | |
| Fade, comb, push | OK | OK | OK, có hiệu ứng thấy rõ | OK | |
| Cắt thường | OK | OK | OK (tức thì) | Trước: mất. Sau: giữ `<p:cut/>` | |
| Slide không hiệu ứng | OK | OK | OK | Trước: thêm transition rỗng dur=2000. Sau: không thêm | |
| Chỉ tự chuyển (advTm) | Trước: mất khi không có p14:dur. Sau: OK | OK | OK, chuyển sau khoảng 3 s | OK, ghi `<p:transition advTm=…/>` | |
| Origami và các preset p15 khác | Trước: không hiệu ứng. Sau: mờ dần | OK | Sau: thấy mờ dần khoảng 1.2 s | Ghi lại thành fade | Mất preset gốc (xem còn lại) |
| Morph | OK, mờ dần (fallback) | OK | OK, mờ dần | Ghi lại thành fade | Không có Morph thật |
| Hoạt ảnh (vào, sau trước +2 s, +4 s; đoạn văn cùng lúc) | OK | OK | OK: thứ tự và độ trễ khớp file | OK, đủ 6 hiệu ứng | |
| Slide / section / summary zoom | OK (ảnh fallback có liên kết) | OK | OK: nhấp đến đúng slide 4, 5, 2 | Ảnh và liên kết giữ, mất pslz | Không "quay lại zoom" |
| Liên kết hình đến slide, URL | OK | OK | OK: đến slide 5 | OK | |
| Âm thanh (nhấp phát, lặp) | OK | OK | Trước: hộp Error và kẹt. Sau: không hộp, trình chiếu đi tiếp | Mất nút `p:audio` khi lưu | Máy test không có loa |
| Video (nhấp phát, lặp) | OK | OK | Trước: kẹt, không phát. Sau: phát và lặp (bộ đếm quay về "2" sau hơn 10 s với clip 4 s) | Mất `p:video`/lặp khi lưu | |
| SmartArt | OK (thành nhóm hình) | OK | OK | Giữ dgm | |
| WordArt | OK | OK | OK | OK | |
| Mô hình 3D | Ảnh tĩnh (fallback) | OK | Ảnh tĩnh | Mất model3d | |
| F5 / Shift+F5 (từ slide 3) / Esc | | | OK; Esc đóng trình chiếu, cửa sổ tài liệu còn | | |

Bằng chứng nằm trong `/tmp/claude-0/-home-office/9b7a3a59-b584-43cf-95a7-4b248497ec7a/scratchpad/fix-pptx-slideshow-compat/`:
- Trình chiếu: `show-b5/` và `show-fix/` (log.json, khung hình, `sheet-*.jpg`); `media-popup.png` là ảnh hộp lỗi.
- Lưu lại: `conv-b5/` và `conv-fix/`.

## Tệp đã đổi

- `patches/libreoffice/series`: nối thêm 5 dòng.
- `patches/libreoffice/hst-font-width-fallbacks.patch`: vcl, gồm bảng map, test `testWidthMatchedFallbacks`, và export `FindFontFamily(FontSelectPattern&)` để test gọi được.
- `patches/libreoffice/hst-pptx-transition-roundtrip.patch`: oox slidetransition/slidetransitioncontext; sd `pptx-epptooxml.cxx`; 3 test trong `sd/qa/unit/export-tests.cxx`.
- `patches/libreoffice/hst-pptx-2024-slideshow-import.patch`: oox `slidetransition.cxx` và `timenode.cxx`; test `testPptx2024Slideshow` trong `import-tests.cxx`; deck tổng hợp dạng base64 `sd/qa/unit/data/pptx/hst-pptx-2024-slideshow.pptx.b64`.
- `patches/libreoffice/hst-avmedia-win-no-error-box.patch`: `avmedia/source/win/player.cxx`.
- Đã merge `origin/fix/harness-no-blind-keys` (a2a99d9d) theo yêu cầu; merge fast-forward.

## Còn lại (chưa sửa, ước lượng)

1. Lưu lại media: các nút `p:audio` và `p:video` không có trigger bị bỏ khi xuất, nên mất cả lặp và phát tự động. Khoảng 1 ngày, trong sd `pptx-animations.cxx`.
2. Lưu lại Morph và các preset p15: hiện ghi thành fade. Nếu giữ nguyên lựa chọn gốc trong mc:Choice: 1–1.5 ngày. Morph thật: vài tuần, không làm cho 1.0.2.
3. Zoom: thiếu "Return to zoom" (`returnToParent`) và hiệu ứng phóng to. Khoảng 2–3 ngày; cần ngăn xếp điều hướng trong slideshow.
4. Mô hình 3D: chỉ hiện ảnh tĩnh, và mất model3d khi lưu. Giữ nguyên dữ liệu gốc: 2 ngày. Hiển thị 3D: không khả thi cho 1.0.2.
5. Video trên máy không có thiết bị âm thanh: đã phát được, nhưng khung hình ngừng đổi sau khoảng 6 s (đã thấy lặp một lần). Cần kiểm tra lại trên máy có loa (khoảng 0.5 ngày). Nếu là lỗi thật thì phải sửa trong avmedia/win.
6. Liên kết đến slide (`hlinksldjump`) lấy số trang theo tên file `slideN.xml`, không theo thứ tự trong `sldIdLst`. File từ bộ tham chiếu luôn đánh số lại nên chưa thấy lỗi; file từ công cụ khác có thể nhảy sai slide. Khoảng 0.5 ngày.
7. Hạ tầng: `build-queue` không nhận tên test có dấu gạch ngang (ví dụ `CppunitTest_sd_export_tests-ooxml3`). Tôi đã chuyển test sang target không có gạch ngang.

## Câu hỏi chưa giải quyết

1. Có làm mục 1 (lưu lại media lặp/tự phát) trong 1.0.2 không? Đây là mục có tác động lớn nhất trong phần còn lại.
2. Có cần kiểm tra video lặp trên máy có loa trước khi phát hành không (mục 5)?
