# Kiểm tra trình chiếu .pptx (bộ tham chiếu 2024) trên HST Slides

## Tóm tắt cho chủ sở hữu

Milestone: đã có ma trận cho phần mở, chỉnh sửa (so ảnh tham chiếu) và lưu lại. Chưa có bằng chứng trình chiếu (F5/Shift+F5), vì HST Slides chưa được cài bản batch5 trên HST4 và HST5 đang offline. Đã thấy hai vấn đề rõ ràng: Aptos và Segoe UI không có font thay thế tương đương về kích thước khi chạy trên Linux (đều rơi vào Noto Sans); và khi lưu lại từ HST Slides, các slide không có hiệu ứng chuyển cảnh nhận thêm một phần tử transition rỗng kèm thời lượng 2 giây. Chưa sửa lỗi nào; chưa submit build nào.

Lưu ý quan trọng: bộ tham chiếu trên HST4 là 16.0.15601.20142 (thế hệ 2021), không phải bản 2024. Các deck đã tạo bằng bản này. Các tính năng riêng của bản 2024 (Morph, SmartArt mới, v.v.) chưa được tạo.

## Trạng thái

Status: DONE_WITH_CONCERNS (milestone ma trận; chưa làm trình chiếu và chưa sửa lỗi)

## Môi trường

- Bộ tham chiếu HST4: `C:\Program Files (x86)\Microsoft Office\root\Office16\POWERPNT.EXE`, 16.0.15601.20142 (2021-generation, Click-to-Run).
- HST Slides Linux: AppImage batch5 @ 9a2e8469b9, `/data/hst-build-queue/out/q261114-093804-d51a/HSTOffice_1.0.1_Linux_x86-64.AppImage`. Chạy headless với profile riêng `/tmp/.../scratchpad/pptx/prof-b5`.
- HST Slides Windows: chưa cài. MSI batch5 đã có tại `/data/hst-build-queue/out/q261114-093805-30a2/`. HST4 chỉ có 1.0.1; chưa giải nén riêng (msiexec /a) nên chưa có kết quả trên Windows.
- HST5: offline (không có route).

## Sự cố và cách xử lý

1. Một lệnh `remote.py hst4 ui` nhắm vào phiên console (Admin). Lệnh trả EXIT=-196608, không tạo file, không còn tác vụ hst-test* nào. Không xác nhận đã chạy. Đã dừng dùng chế độ `ui`.
2. Lần chạy corpus đầu im lặng vì script PowerShell 5.1 đọc UTF-8 không BOM bị lỗi phân tích cú pháp (ký tự tiếng Việt và `$f:`). Đã sửa: thêm BOM, `${f}`, thêm transcript, heartbeat, và bắt lỗi COM. Lỗi thứ hai: `DisplayAlerts` nhận ppAlertsNone = 1, không phải 0. Lỗi thứ ba: thao tác dữ liệu biểu đồ có thể trả null; đã bọc try/catch.
3. Các tiến trình soffice ở phiên 1, 2 trên HST4 và các tác vụ hst-test-own-session-* của người khác không bị chạm.

## Corpus (tạo bằng bộ tham chiếu qua COM, phiên kiemtra)

Trên HST4 tại `C:\hst-test\pptx-2024\corpus\`, kéo về `/tmp/claude-0/-home-office/9b7a3a59-b584-43cf-95a7-4b248497ec7a/scratchpad/pptx/pull/corpus/`:

- vi-fonts.pptx: 5 slide, Aptos, Arial, Times New Roman, Calibri, Segoe UI với tiếng Việt đủ dấu.
- transitions.pptx: 5 slide, hiệu ứng ghi vào file là fade, cut, comb (wipe), push, cut. Lưu ý: giá trị hằng số trong harness không khớp với ý định ban đầu (ghi Push/Zoom sai). File vẫn đúng với những gì đã ghi; manifest không đáng tin ở phần này.
- animations.pptx: 6 hiệu ứng (vào, nhấn, thoát, trigger, theo đoạn).
- charts-tables.pptx: 1 biểu đồ cột, 1 bảng, 1 hình gradient có bóng.
- sections-notes-43.pptx: 4:3, 2 slide (1 slide ẩn), 2 ghi chú diễn giả, 2 section.

Chưa có: SmartArt, Morph, Zoom (slide/section/summary), video và audio, WordArt, phương trình, SVG, cắt xén/mask, 3D, bình luận, rehearsed timings, kiosk, font nhúng, deck "thực tế" tiếng Việt đầy đủ.

## Ma trận (feature × open / edit / show / round-trip)

| Hạng mục | Mở | Chỉnh sửa (ảnh) | Trình chiếu | Lưu lại và mở lại | Ghi chú |
|---|---|---|---|---|---|
| Font tiếng Việt Arial/TNR/Calibri | OK | OK (điểm 0.996) | Chưa đo | OK (phần tử text giữ nguyên, chưa kiểm tra nội dung) | Liberation và Carlito thay thế, có metric tương thích |
| Aptos, Segoe UI | OK (mở được) | Degraded (điểm 0.987–0.988) | Chưa đo | Degraded | Thay bằng Noto Sans trên Linux, không có metric tương thích |
| Transition (fade/cut/wipe/push) | OK | OK | Chưa đo | Degraded nhẹ: slide cut mất phần tử; slide không có transition nhận `<p:transition spd="slow" p14:dur="2000">` rỗng | Cần kiểm tra trên bản HST Windows |
| Transition Zoom, Morph | Chưa tạo | Chưa tạo | Chưa đo | Chưa đo | Chưa có deck |
| Animation (6 hiệu ứng, trigger, theo đoạn) | OK | OK | Chưa đo | OK: đủ 6 hiệu ứng entr/emph/exit sau khi lưu | Thứ tự và thời gian chưa đo |
| Biểu đồ và bảng | OK | OK (điểm 0.991) | Chưa đo | OK: có chart và tbl | Dữ liệu biểu đồ đã kiểm tra một phần |
| Section, slide ẩn, ghi chú, 4:3 | OK | OK (điểm 0.999) | Chưa đo | OK: giữ ẩn, giữ 2 ghi chú, 2 section | PDF xuất không có slide ẩn (hành vi mặc định, chưa phải lỗi) |
| Video, audio, SmartArt, WordArt, phương trình, 3D | Chưa tạo | Chưa tạo | Chưa đo | Chưa đo | Cần tạo |
| Trình chiếu F5 / Shift+F5, Esc, presenter | Chưa đo | Chưa đo | Chưa đo | Chưa đo | Cần HST Slides Windows |

Điểm ảnh là 1 − (sai số tuyệt đối trung bình / 255) trên ảnh xám 320×180. Thang này bị đẩy cao vì phần lớn slide là nền trắng; chỉ dùng để so sánh tương đối. Cần thang đo mạnh hơn (SSIM hoặc đo vùng chữ) trước khi kết luận.

## Đề xuất ưu tiên

1. (Cao) Font: Aptos và Segoe UI chưa có fallback tương thích metric trên Linux. Cần ánh xạ fontconfig hoặc bảng thay thế trong VCL. Chưa làm.
2. (Trung bình) Lưu lại: kiểm tra xem phần tử transition rỗng kèm p14:dur có thay đổi hành vi trong bộ tham chiếu hay không. Chưa xác minh.
3. (Trung bình) Morph và Zoom: chưa có deck, chưa biết hành vi hiện tại.
4. (Cao, bắt buộc trước khi kết luận) Trình chiếu trên HST Slides Windows: cần cài bản batch5 bằng msiexec /a vào `D:\hst-test\pptx\inst`, chạy với profile riêng, và chụp PrintWindow theo thứ tự hiệu ứng.
5. Chạy lại toàn bộ ma trận trên bản batch5 cuối cùng khi build ad725440 xong.

Không thực hiện sửa lỗi nào trong lượt này; chưa tạo nhánh fix/pptx-slideshow-compat. Mọi build sau này dùng --modules và priority 0–50 theo ngân sách build.

## Câu hỏi chưa giải quyết

1. Lần thử `ui` có thực sự chạy trong phiên Admin không? Hiện chỉ biết: không có file đầu ra, không còn tác vụ.
2. Có nên giải nén MSI batch5 trên HST4 (msiexec /a vào D:\hst-test\pptx\inst) để có bản chạy trình chiếu, như chủ sở hữu đã đồng ý?
3. HST5 có trở lại không, và có dùng được cho trình chiếu có console UI không (cần `console-lock.txt`)?
4. Transition Push và Zoom trong corpus bị ghi sai hằng số. Có cần sửa make-corpus.ps1 trước khi chạy lại không?
5. Phần tử transition rỗng kèm p14:dur=2000 được thêm khi lưu có ảnh hưởng hành vi trong bộ tham chiếu không?

## Cập nhật: nguyên nhân gốc và thử nghiệm font (milestone)

Trạng thái: DONE_WITH_CONCERNS. Chưa có patch, chưa có build, chưa có CppunitTest. Chưa đo trình chiếu trên HST5.

Đã làm:
- Giải nén MSI batch5 riêng trên HST4 (`msiexec /a` vào `D:\hst-test\pptx\inst`, không cài hệ thống; HST Office 1.0.1 không đổi). Có `program\soffice.exe`.
- Đưa MSI batch5 (build 9a2e8469b9) vào `C:\hst-test\msi\batch5` trên HST4.
- Tạo worktree `/home/wt-pptx-show` trên nhánh `fix/pptx-slideshow-compat` từ `origin/rc/1.0.2-batch5` (ae6b228e).

Font (đo độ rộng ký tự, không cần bundle font nào):
- Segoe UI (lấy từ HST4, chỉ để đo, không đưa vào repo): tỉ lệ độ rộng so với Liberation Sans là 1.003 (tiếng Anh) và 1.014 (tiếng Việt). Fallback hiện tại Noto Sans là 1.061 và 1.055. Carlito là 0.92. DejaVu Sans là 1.14.
- Kết luận: Segoe UI nên map sang Liberation Sans (độ rộng khớp, sai lệch dưới 1.5%). Đây là khớp độ rộng, không phải metric-compatible đầy đủ.
- Aptos: không có font trên HST4 (bản 2021 không kèm), nên không đo được. Đây là quyết định cần chủ sở hữu duyệt (xem câu hỏi bên dưới).

Nguyên nhân gốc (đọc mã upstream, không sửa):
1. Lưu lại làm xuất hiện transition rỗng với `p14:dur=2000`: `sd/source/core/sdpage.cxx:132` đặt `mfTransitionDuration(2.0)` mặc định. Trong `sd/source/filter/eppt/pptx-epptooxml.cxx:1296-1309`, giá trị 2000 ms không phải 500/750/1000 nên `isTransitionDurationSet = true`. Khi đó dòng 1440–1458 ghi `<p:transition p14:dur>` dù không có hiệu ứng (`nTransition = 0`). Đây là lỗi thật: slide không có hiệu ứng vẫn bị ghi thêm phần tử. Hướng sửa: chỉ đặt cờ thời lượng khi thật sự có hiệu ứng được xuất (`nPPTTransitionType || bOOXmlSpecificTransition`), hoặc có advance timing.
2. Mất `<p:cut>` khi lưu: `oox/source/ppt/slidetransition.cxx:303-309` chỉ map `cut` sang một hiệu ứng khi `thruBlk` = true (sang BARWIPE/FADEOVERCOLOR). Cut không có thruBlk rơi vào NONE. Phía xuất (`pptx-epptooxml.cxx:1208-1210`) chỉ ghi cut cho BARWIPE/FADEOVERCOLOR. Cut thường và "không hiệu ứng" trong mô hình LibreOffice là cùng một giá trị, nên không có thông tin để ghi lại `<p:cut>`. Đây là mất mát không ảnh hưởng hiển thị (cả hai đều chuyển tức thì), nhưng khác với file gốc. Sửa đúng cần thêm một cờ mới trong mô hình, nên đây là quyết định phạm vi, không nên làm tự động.

Thử nghiệm đã chạy: chạy headless AppImage batch5 trên 5 deck; cả 5 deck mở và lưu được. Cấu trúc OOXML được so sánh bằng script `rt-inspect.py` (đọc zip, không ghi file).

Chưa làm (còn lại): deck Morph, Zoom, SmartArt, video/audio, WordArt, 3D; đo thứ tự và thời gian hoạt ảnh trên HST5 (cần khóa console và chỉ điều khiển HWND đã xác minh, theo quy tắc mới); patch vào `patches/libreoffice/` và series; build `--modules vcl` và `--modules sd`; CppunitTest cho import/export.

Câu hỏi chưa giải quyết:
1. Aptos: không có nguồn đo độ rộng. Chủ sở hữu muốn map sang Carlito (khớp Calibri), Liberation Sans (khớp Arial), hay để Noto Sans (hiện tại)?
2. Cut thường khi lưu: chấp nhận mất, hay thêm cờ mô hình mới để giữ `<p:cut>`?
3. Xác nhận Segoe UI -> Liberation Sans, trong bảng `aMetricCompatibleMap` (`vcl/source/font/PhysicalFontCollection.cxx:974-993`), đặt trong nhóm "metric-compatible" nhưng thực chất là khớp độ rộng. Có nên đổi tên nhóm hoặc thêm chú thích?
4. Khi nào HST5 sẵn sàng cho lần đo trình chiếu có khóa console?
