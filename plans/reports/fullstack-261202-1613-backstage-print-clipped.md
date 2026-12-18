# Trang In của Tệp tin bị che hàng nút trên cùng (#32, #80): nguyên nhân và sửa

Nhánh `fix/backstage-print-clipped-1.0.5` (đã push, chưa merge). Máy thử: HST3 (Windows 11, màn hình 1920x1080, máy in thật Brother DCP-B7640DW). HST5 bị khoá console bởi tác tử khác suốt phiên nên không dùng.

## Kết luận

Đã tái hiện đúng lỗi trong ảnh của chủ dự án trên HST3 với bản 1.0.4 chính thức, ở cả Writer, Sheets, Slides, mọi tỉ lệ 100/125/150 %, sáng/tối, Việt/Anh. Lỗi xảy ra mỗi khi **không có thanh thẻ tài liệu** (tắt "Thẻ tài liệu", là trường hợp trong ảnh). Tác tử trước không thấy vì chỉ thử khi thanh thẻ đang hiện.

Có hai lỗi, cả hai đã sửa trong `patches/libreoffice/hst-backstage-panel-below-ribbon.patch`:

1. **Phần đầu khung Tệp tin bị cắt dưới dải tiêu đề.** Khung bắt đầu ở đầu thân ribbon, nhưng nó là cửa sổ con của vùng khách (client) của cửa sổ tài liệu, mà vùng này bắt đầu ngay dưới ribbon. VCL cắt cửa sổ con theo cửa sổ cha, nên phần khung nằm trên mép đó (tiêu đề "In", hàng nút In/Hủy/Quay lại/Số bản sao, mục Trang chủ và Mới ở cột trái) bị cắt mất, đúng chỗ dải "Chào buổi chiều / Tệp tin · …" đang vẽ. Đo ở 100 %: khung bắt đầu ở y = −53 so với vùng khách, nút "In" ở y −1…71 (chỉ lộ phần đáy). Lỗi có từ khi khung chuyển từ cửa sổ nổi thành cửa sổ con (`hst-file-panel-in-window.patch`), có ở mọi trang của khung và mọi nền tảng (đã tái hiện cả trên Linux).
2. **Cửa sổ hẹp hoặc tỉ lệ lớn thì các hộp của trang bị ép nhỏ hơn kích thước của chúng.** Hàng điều hướng xem trước (trang đầu, trước, số trang, sau, cuối) và nút "Cả trang" bị ép còn 1 px hoặc nằm ngoài khung, nút "Thuộc tính" bị cắt ở mép phải. Ví dụ ở 150 %, Sheets 1280x680: "Cả trang" rộng 1 px.

Sau khi sửa, trên HST3 bộ kiểm tra tự động đạt 4.139 phép kiểm. Các phép kiểm phủ 100/125/150 %, sáng/tối, Việt/Anh, thẻ tài liệu bật/tắt, các tỉ lệ cửa sổ 16:9, 16:10, 4:3, 21:9, cửa sổ hẹp và cao, màn hình thật 1366x768, 1280x720 và 1024x768, cửa sổ thường, phóng to, thu nhỏ rồi mở lại, cùng ba hộp thoại mở từ trang In. Ngoại lệ duy nhất là cửa sổ rộng 640 px vật lý ở 150 % (tức 427 px logic, nhỏ hơn mọi màn hình thực tế): "Quay lại" phải cuộn ngang mới tới, còn "In" và "Hủy" vẫn thấy ngay.

## Sửa

- `sfx2/source/backstage/hstbackstageplacement.hxx`: thêm `panelTop`, trả về mép khung thả xuống nhưng không bao giờ cao hơn mép trên của cửa sổ cha.
- `sfx2/source/backstage/hstbackstagewindow.cxx` (`BackstageWindow::GetPlacement`): đỉnh khung được kẹp vào đỉnh vùng khách. Vì vậy chiều cao khung kết thúc đúng ở đáy cửa sổ. Banner HASON TECH lúc này nằm trên khung, nên khung lấy hết chiều rộng cửa sổ như khi có thanh thẻ. Dải tiêu đề vẫn phủ thân ribbon như thiết kế.
- `sfx2/uiconfig/ui/hstbackstage.ui`: "content" (các trang và chân trang) được đặt trong `GtkScrolledWindow` + `GtkViewport`, thanh cuộn tự động và không viền. Lề của các trang chuyển vào hộp `contentmargins` bên trong "content", để GTK vẫn tô màu nền của khung lên lề (thử trên GTK: đặt lề ngoài viewport thì lề bị đen). Các id, mã và trang giữ nguyên. Khi cửa sổ đủ rộng, trang lấp đầy khung như cũ. Khi không đủ, trang cuộn được và không điều khiển nào bị ép.
- Lưu ý về quyết định trước đó: patch coat ghi "no scrolled container" (để xem trước co lại). Cách đó chính là thứ làm mất các nút xem trước, nên tôi đổi sang cuộn. Đây là thay đổi hành vi có chủ đích, cần chủ dự án biết.

Không đụng ribbon tab-switch, Start Center hay `VERSION`. Không có tệp chung với nhánh `fix/ribbon-stable-tab-switch-1.0.5`, vì patch mới chỉ sửa ba tệp backstage của sfx2 và được thêm ở cuối `series`.

## Nghiệm thu trên HST3 (Windows)

Bản trước là 1.0.4 chính thức (SHA256 `c04fc8f0…670f`). Bản sau là MSI build `q261202-180107-8b4b` của commit `0e69c853` (SHA256 `97f67233…086de`), cài sau khi gỡ 1.0.4.

Trong bảng, "Kích thước" là kích thước vùng khách đặt qua UNO, theo px vật lý. Ứng với các tỉ lệ khung: 1280x720 (16:9), 1280x800 (16:10), 1024x768 (4:3), 1680x720 (21:9), 640x840 (hẹp và cao), 1366x700 (màn hình nhỏ). "Phóng to" và "thu nhỏ rồi mở lại" được kiểm ở kích thước đầu tiên. Mỗi ô gộp kết quả của Writer, Sheets và Slides. Đạt nghĩa là: khung, tiêu đề "In", "In" và "Hủy" nằm trong vùng nhìn thấy mà không cần cuộn; các nút khác (Quay lại, Số bản sao, Thuộc tính, Thiết lập trang, Thêm tùy chọn, nút trang xem trước, Cả trang) thấy được hoặc tới được bằng cuộn; khung cửa sổ nằm trong vùng làm việc của màn hình.

| Tỉ lệ | Thẻ tài liệu | Kích thước | Trạng thái | Trước (1.0.4) | Sau |
|---|---|---|---|---|---|
| 100 % | tắt | 1280x720 | thường / phóng to / thu nhỏ rồi mở lại | KHÔNG: khung, tiêu đề, In, Hủy, Quay lại, Số bản sao bị che | đạt |
| 100 % | tắt | 1280x800, 1024x768, 1680x720, 1366x700 | thường | KHÔNG: như trên | đạt |
| 100 % | tắt | 640x840 | thường | KHÔNG: như trên + nút trang, Cả trang | đạt |
| 100 % | bật | mọi kích thước trừ 640x840 | cả ba | đạt (ép hộp, không phát hiện được bằng vị trí) | đạt |
| 100 % | bật | 640x840 | thường | KHÔNG: Thuộc tính, nút trang, Cả trang | đạt |
| 125 % | tắt | 1280x720 | cả ba | KHÔNG: khung, tiêu đề, In, Hủy, Quay lại, Số bản sao | đạt |
| 125 % | tắt | 1152x720, 1680x720, 1366x700 | thường | KHÔNG: như trên | đạt |
| 125 % | tắt | 960x720, 640x760 | thường | KHÔNG: như trên + nút trang (+ Cả trang) | đạt |
| 125 % | bật | 960x720 / 640x760 | thường | KHÔNG: nút trang / + Thuộc tính, Số bản sao, Cả trang | đạt |
| 125 % | bật | các kích thước còn lại | cả ba | đạt | đạt |
| 150 % | tắt | 1280x680 | cả ba | KHÔNG: khung, tiêu đề, In, Hủy, Quay lại, Số bản sao | đạt |
| 150 % | tắt | 1088x680, 1600x680, 1366x680 | thường | KHÔNG: như trên (1088: + nút trang) | đạt |
| 150 % | tắt | 906x680 | thường | KHÔNG: như trên + Thuộc tính, nút trang, Cả trang | đạt |
| 150 % | tắt | 640x700 | thường | KHÔNG: gần như mọi nút | đạt, nhưng "Quay lại" phải cuộn ngang |
| 150 % | bật | 1088x680 / 906x680 | thường | KHÔNG: nút trang / + Thuộc tính, Cả trang | đạt |
| 150 % | bật | 640x700 | thường | KHÔNG: Quay lại, Số bản sao, Thuộc tính, Thêm tùy chọn, nút trang, Cả trang | đạt, nhưng "Quay lại" phải cuộn ngang |
| 150 % | bật | 1280x680, 1600x680, 1366x680 | cả ba | đạt | đạt |
| 100 % tối, tiếng Anh | tắt | 1280x720 | thường / phóng to | KHÔNG: khung, tiêu đề, Print, Cancel, Back, Copies | đạt |
| 100 % tối, tiếng Anh | tắt + bật | 1280x720, 640x840 | thường / phóng to | — | đạt |
| 150 % tối, tiếng Anh | tắt | 1280x680, 906x680 | thường / phóng to | — | đạt |
| 125 % tối, tiếng Việt | tắt | 1280x720 | thường / phóng to | — | đạt |

Màn hình nhỏ thật (đổi độ phân giải của HST3 rồi trả về 1920x1080 ở 100 %; cửa sổ thường, phóng to, thu nhỏ rồi mở lại; thẻ bật/tắt; ba ứng dụng):

| Màn hình | Tỉ lệ | Cửa sổ thường (vùng khách) | Kết quả sau sửa |
|---|---|---|---|
| 1366x768 | 100 % | 1200x520 | đạt 270/270 (trang In cuộn được ở 60 ca) |
| 1366x768 | 125 % | 1000x420 | đạt 270/270. Khi phóng to, khung 0,0–1366,708 vừa đúng vùng làm việc; nút "In" ở 306,116–402,188 |
| 1280x720 | 100 % | 1100x480 | đạt 270/270 |
| 1280x720 | 125 % | 900x380 | Windows không cho 125 % ở độ phân giải này (dải tỉ lệ 0..0), nên lần chạy thực chất ở 100 %: đạt 270/270 |
| 1024x768 (4:3) | 100 % | 900x520 | đạt 270/270 |

Tổng số lỗi và phép đạt. Trước: 211 / 222 / 253 lỗi ở 100 / 125 / 150 %, và 42 lỗi ở chế độ tối tiếng Anh. Sau: 720 + 720 + 714 phép đạt ở 100 / 125 / 150 % (6 "lỗi" ở 150 % đều là "Quay lại" phải cuộn trong cửa sổ 640 px); tối tiếng Anh 100 % 270/270, tối tiếng Anh 150 % 135/135, tối tiếng Việt 125 % 90/90.

Một số đo (Sheets, thẻ tắt, cửa sổ thường; px vật lý, gốc là cửa sổ gốc của tài liệu):

| Trường hợp | Vùng khách | Khung | Nút "In" | "Cả trang" |
|---|---|---|---|---|
| 100 % 1280x720, trước | 16,62–1296,629 | 28,**−53**–948,624 | 279,**−1**–375,71 | 855,524–924,554 (bị ép) |
| 100 % 1280x720, sau | 16,62–1296,629 | 28,62–1288,624 | 279,114–375,186 | 1195,524–1264,554 |
| 125 % 1280x720, trước | 18,76–1298,643 | 30,**−39**–950,638 | 324,19–420,91 (trên đỉnh vùng khách 76) | 845,525–926,560 |
| 125 % 1280x720, sau | 18,76–1298,643 | 30,76–1290,638 | 324,134–420,206 | 1302,504–1383,539 (trong vùng cuộn) |
| 150 % 1280x680, trước | 22,90–1302,543 | 38,**−81**–780,534 | 402,**−18**–498,54 | 902,409–903,448 (**rộng 1 px**) |
| 150 % 1280x680, sau | 22,90–1302,543 | 38,90–1290,534 | 402,153–498,225 | 1473,455–1565,494 (trong vùng cuộn) |

Ảnh (thư mục `plans/reports/assets/backstage-print-clipped-261202/`):

- Trước: `before-100-sheets-vi-light.jpg` (giống ảnh của chủ dự án), `before-100-writer-vi-light.jpg`, `before-100-slides-vi-light.jpg`, `before-125-sheets-vi-light.jpg`, `before-150-sheets-vi-light.jpg`, `before-150-writer-vi-light-narrow.jpg`, `before-100-sheets-en-dark.jpg`.
- Sau: `after-small-1366x768-125-sheets-maximized.jpg`, `after-small-1280x720-100-writer-maximized.jpg`, `after-100-sheets-vi-light.jpg`, `after-100-writer-vi-light.jpg`, `after-100-slides-vi-light.jpg`, `after-125-sheets-vi-light.jpg`, `after-125-slides-vi-dark.jpg`, `after-150-sheets-vi-light.jpg`, `after-150-writer-vi-light-narrow.jpg`, `after-150-slides-vi-light-640.jpg`, `after-100-sheets-en-dark.jpg`, `after-150-writer-en-dark-maximized.jpg`.
- Ảnh "sau" có các chữ KeyTip trên ribbon. Đó là do bộ kiểm tra nhấn Alt để đưa cửa sổ lên trước, không phải lỗi.

Linux (gen trên Xvfb, bản build `q261202-162117-7058` cộng .ui cuối) cũng đạt toàn bộ. Trên GTK3 đã chụp ảnh và kiểm tra: lề có đúng màu nền, không còn dải đen.

## Hộp thoại mở từ trang In: "có cách nào cho toàn bộ dialog Print luôn on top không"

Trả lời ngắn: trang In không phải hộp thoại riêng. Nó là một phần của cửa sổ tài liệu (từ `hst-file-panel-in-window.patch`), nên không thể "chìm" sau cửa sổ đó. Cái người dùng thấy "bị ẩn phía sau, không kéo được" chính là hàng nút trên cùng bị dải tiêu đề che (lỗi 1). Ba hộp thoại mở từ trang In đều đúng chuẩn "luôn nằm trên" của Windows, nên không cần thêm cờ topmost. Cờ topmost còn có hại, vì nó làm hộp thoại đè lên cả ứng dụng khác.

Đo bằng `check-backstage-print-dialogs-windows.py` trên HST3, ở cả 1.0.4 và bản sửa, 100 % và 150 %, cửa sổ thường và phóng to, Writer/Sheets/Slides (70/70 phép đạt ở mỗi tỉ lệ với bản sửa):

- **Thuộc tính** (hộp của trình điều khiển Brother, `#32770`): chủ sở hữu là một cửa sổ ẩn của trình điều khiển, và cửa sổ đó thuộc cửa sổ tài liệu (`SALFRAME`). Vì vậy hộp vẫn luôn nằm trên tài liệu. Cửa sổ tài liệu bị vô hiệu hoá trong lúc hộp mở. Sau khi chuyển sang ứng dụng khác (thanh tác vụ) rồi quay lại, hộp vẫn nằm trên. Hộp nằm trong vùng làm việc (ở 150 %: 93,39–1116,965 trong 1920x1008), kéo được bằng chuột (+150,+100) và đóng được.
- **Thêm tùy chọn** (hộp In cổ điển): do cửa sổ tài liệu sở hữu trực tiếp, nằm trên, trong vùng làm việc, kéo được, có Đồng ý/Hủy.
- **In hai mặt** (Writer, hộp "Công cụ tiếng Việt HST"): giống hộp trên.

Không thấy trường hợp chìm. Lần thử đầu báo "không do tài liệu sở hữu" là do bộ kiểm tra chỉ xét chủ sở hữu trực tiếp; đã sửa để xét cả chuỗi. Chưa thử phiên UltraViewer thật và nhiều màn hình khác DPI (xem câu hỏi mở). Quan hệ chủ sở hữu của Windows không phụ thuộc vào phiên điều khiển từ xa.

## Kiểm thử tự động (theo mẫu `tests/runtime`)

- `tests/unit/test_backstage_panel_placement.py`: thêm 5 ca cho `panelTop`, dịch bằng g++.
- `tests/runtime/check-backstage-panel-visible.py` (mới): mở trang In, đo khung, tiêu đề, In/Hủy/Quay lại, Số bản sao, Thuộc tính, Thiết lập trang, Thêm tùy chọn, các nút xem trước so với vùng khách (kích thước đầu ra của cửa sổ, không tính ribbon). Trên Windows còn đo khung cửa sổ so với vùng làm việc. Chạy được với tùy chọn ngôn ngữ, sáng/tối, thẻ bật/tắt, thường/phóng to/thu nhỏ rồi mở lại. Ghi `cases.jsonl` và ảnh.
- `tests/runtime/check-backstage-print-dialogs-windows.py` (mới) và `tests/runtime/backstage_win32.py` (hàm Win32 dùng chung).
- Đã chạy: unit backstage (8 tệp) và `test_patch_series_complete`, `test_ui_empty_properties`; `scripts/patches/gla11y-fresh-tree.sh` (sfx fatal=0, ribbon 0 vấn đề); `check-authored-lines.py` đạt.

## Commit và build

- Commit trên `fix/backstage-print-clipped-1.0.5`: `1f69e700` (kẹp đỉnh khung), `84e0da82` + `983c609e` + `0e69c853` (trang cuộn; bản cuối dùng hộp lề), cùng các commit `test(backstage)` sau đó (chỉ đổi kiểm thử); đầu nhánh `b1027b9a`.
- Build: Linux `q261202-162117-7058` (đạt), Linux sfx2 `q261202-173850-ae30` (dịch đạt), Windows `q261202-180107-8b4b` (đạt, đã cài thử). Hai job Windows cũ của tôi đã huỷ khi có commit mới (`q261202-162121-47d9`, `q261202-173848-2dca`). Không huỷ job của ai khác.

## Dọn dẹp và máy thử

- Đã kiểm `KEEP-FOR-OWNER-DEMO.txt` (không có trên HST3) trước khi cài và dừng tiến trình. Đã giữ `C:\hst-test\console-lock.txt` trong suốt phiên và làm mới định kỳ.
- HST3 lúc bắt đầu có HST Office 1.0.2 (do kiểm thử trước để lại), và tôi không có MSI 1.0.2. Khi xong, tôi đã cài lại **1.0.4 chính thức** (SHA256 khớp). Độ phân giải đã trả về 1920x1080, tỉ lệ 100 %. Đã xoá `C:\hst-test\bsclip` và các script `bsclip-*` của tôi trong `C:\hst-test\ps`, và nhả khoá console.
- Trên máy chủ: đã dừng Xvfb `:377` do tôi mở, xoá worktree `/home/wt/backstage-print-clipped` (nhánh đã push) và thư mục nháp của tôi.
- Lần chạy đầu của bộ kiểm tra hộp thoại mở Notepad để giả lập chuyển ứng dụng và để lại cửa sổ Notepad (Windows 11 tách tiến trình). Tôi đã dừng đúng tiến trình Notepad do mình mở (bắt đầu 18:24) và sửa bộ kiểm tra để chuyển qua thanh tác vụ.
- Trong thư mục nháp dùng chung của phiên, tôi đã ghi đè hai thư mục `a/`, `b/` và vài tệp `win/run.cmd`, `win/setdpi.py`, `state.ps1` trước khi nhận ra thư mục này có tệp của tác tử khác. Nếu có tác tử nào mất tệp nháp cùng tên, đó là do tôi.

## Câu hỏi còn mở

1. Có đồng ý thay quyết định "no scrolled container" của coat bằng trang cuộn được không? Ở 1366 px và 125–150 %, trang In có thanh cuộn ngang thay vì ép xem trước và làm mất nút.
2. HST3 trước đó chạy 1.0.2, và nay chạy 1.0.4 chính thức. Có cần trả về 1.0.2 không? Nếu cần thì phải có MSI 1.0.2.
3. Chưa thử được nhiều màn hình khác DPI (HST3 chỉ có một màn hình) và phiên UltraViewer thật. Có máy nào có hai màn hình để thử không?
4. #32/#80 có thể có phần "không kéo được" do một trình điều khiển máy in khác. Với Brother (lần này) và Microsoft Print to PDF (báo cáo trước) thì hộp nằm trên; hộp Brother kéo được. Nếu người dùng còn gặp, cần biết tên máy in.
