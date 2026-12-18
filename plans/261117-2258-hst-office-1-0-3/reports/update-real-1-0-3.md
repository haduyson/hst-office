# Kiểm thử cập nhật thật HST Office 1.0.2 sang 1.0.3 trên HST3

Ngày: 22/11/2026, giờ Asia/Saigon (08:19 đến 09:05). Máy: HST3 (192.168.1.123, U2U-SEO3), tài khoản kiemtra, phiên console Active. Không đụng HST1, HST4, HST5, USB token, máy in, driver, hosts, cấu hình UAC, máy chủ web hay git.

Status: BLOCKED
Summary: Cập nhật thật đã tải và kiểm 1.0.3 đúng (kích thước và SHA256 khớp manifest), nhưng dừng ở bước nâng quyền UAC: Windows hỏi quyền quản trị trên màn hình bảo mật và không ai chấp thuận, nên không cài. HST3 vẫn là 1.0.2, khớp baseline 100% (DIFF=0). Cần S0 quyết định cách vượt UAC trước khi làm lại bước cài, mở lại, và khôi phục.

## 1. Kết luận

- Feed thật hoạt động: hộp "Kiểm tra cập nhật" báo "Đã có HST Office 1.0.3 — bản mới. Bạn đang dùng 1.0.2."
- Tải thật: 254 996 480 byte trong khoảng 10 giây, SHA256 `EE5329BC36899860EFE9B9BA0013B7785C1AF53DFA07FF899EF8F3DDB31E6593`, khớp manifest `latest-3.json` và báo cáo trước. Chữ ký Ed25519 của manifest do ứng dụng kiểm theo mã; tôi không kiểm lại độc lập.
- Cài: chưa chạy. Yêu cầu quyền quản trị (UAC) hiện trên màn hình bảo mật. Không có người bấm "Có", và tôi không được phép bấm hộp này. Sau khoảng 125 giây, Windows từ chối và ứng dụng báo: "Chưa cập nhật: cài bản mới cần quyền quản trị, nhưng yêu cầu cấp quyền chưa được đồng ý. Hãy thử lại, hoặc bấm Tải về để cài thủ công." HST Office vẫn mở, không có msiexec, không có nhật ký update.log.
- Các bước sau cài đặt (phiên bản đăng ký 1.0.3.10000, MSI trên máy, mở lại tài liệu, giữ hồ sơ, hộp Giới thiệu, khôi phục 1.0.2 bằng MSI) chưa thực hiện được vì chưa cài. Không cần khôi phục vì không có gì thay đổi trên bản cài.
- Trả lời câu hỏi S0 về tự động kiểm tra khi khởi động: xem mục 4. Kiểm tra tự động có chạy và ghi `LastCheck`, nhưng bị chặn bởi một hộp câu hỏi khởi động, và thông báo chưa được chụp trực tiếp.

## 2. Kết quả theo kịch bản

| Bước | Kết quả | Bằng chứng |
|---|---|---|
| 1. Khoá console, sao lưu hồ sơ, băm cài đặt 1.0.2 | ĐẠT. Hồ sơ 992/992 tệp, cài đặt 5667 tệp, hash lưu làm baseline | logs/step1-backup.txt, installed-1.0.2-hashes.csv |
| 2. Mở 1.0.2 với .docx, kiểm tra cập nhật | ĐẠT. Hộp báo 1.0.3. Có Cập nhật ngay, Tải về, Xem điểm mới, Bỏ qua phiên bản này, Đóng. Không có nút "Để sau" | shots/step2c-dialog-0.png |
| 3a. Bấm Cập nhật ngay, tải, kiểm sha | ĐẠT. Tải 10 s, kích thước và sha khớp. Hộp "Đã tải xong ... Đóng HST Office để cập nhật?" [Cập nhật ngay] [Để sau] | shots/step3a-new-01.png, step3a-new-02.png, logs/step3a-hash-cache.txt |
| 3b. Xác nhận cài, nâng quyền | KHÔNG ĐẠT, bị chặn ở UAC. Từ chối tự động sau ~125 s, thông báo lỗi hiện đúng | shots/step3b-after-uac-0.png, logs/step3b-confirm.jsonl |
| 3c. Cài msiexec, cài đặt 1.0.3 | CHƯA CHẠY (không đến được) | |
| 4. Sau cài: 1.0.3.10000, soffice 1.0.3, mở lại tài liệu, hồ sơ, Giới thiệu | CHƯA CHẠY | |
| 5. Khôi phục 1.0.2, DIFF=0 | Không cần vì không cài. Kiểm lại: cài đặt DIFF=0 (5667 tệp), hồ sơ DIFF=0 (992 tệp) | logs/final-clean2.txt |

Thời gian: khởi động ứng dụng 08:25:28, kiểm tra thành công 08:28:34, bấm Cập nhật ngay 08:30:27, tải xong 08:30:37, bấm xác nhận 08:31:46, UAC hiện 08:31:49, từ chối và báo lỗi 08:33:57.

## 3. Phát hiện quan trọng

1. **UAC chặn luồng cài thật trên HST3.** `kiemtra` thuộc nhóm Administrators, UAC bật (`EnableLUA=1`, `ConsentPromptBehaviorAdmin=5`, `PromptOnSecureDesktop=1`). Ứng dụng gọi `ShellExecuteExW` với `runas` trước khi đóng, nên hộp consent xuất hiện trên màn hình bảo mật, không thể bấm từ SSH hay tác vụ console. Đây là đường đi đúng của người dùng thật, không phải lỗi của bản dựng. Các hướng vượt, cần S0 chọn:
   - (a) Một người có mặt tại HST3 bấm Có trên hộp UAC trong khoảng 2 phút, rồi tôi tiếp tục theo dõi tải, cài, mở lại.
   - (b) Tạm hạ mức UAC trên HST3 (đổi `ConsentPromptBehaviorAdmin` hoặc `PromptOnSecureDesktop`) và khôi phục sau. Đây là thay đổi bảo mật hệ thống, tôi không làm khi chưa được phép.
   - (c) Chạy HST Office đã nâng quyền sẵn (tác vụ RunLevel Highest). Khi tiến trình đã nâng quyền, UAC không hỏi. Đây là một biến thể khác với người dùng thường, cần ghi rõ trong kết quả.
2. **Bản 1.0.2 trên HST3 không phải bản phát hành công khai.** ProductCode đang cài là `{FDC1375E-DBC3-4EC5-B542-AA97FF22583C}`. MSI 1.0.2 đang được phục vụ trên máy chủ (`/tai/1.0.2/`, sha `4d7992a1221e3b054563126fd372932298a8c55c2f4ae7cf524b59d0614917fb`, 250 863 616 byte) có ProductCode `{31FFEB7C-E01E-4CBA-A3BF-ED3914199777}`. Hai MSI 1.0.2 còn trên HST3 (`D:\hst-test\equation`) có ProductCode `{BAAB68BA-03D0-4A29-A41B-698013AC929E}`. Tệp soffice.exe của bản cài có mtime 2026-11-15 22:58, khớp đợt smoke 1.0.2 rc. Vì vậy không có MSI nào trên máy khôi phục đúng được bản đang cài. Khôi phục đã dựa vào sao lưu thư mục cài và hồ sơ, không dựa vào MSI. Ghi nhận cho S0: giả định "1.0.2 phát hành" trong yêu cầu không đúng với HST3.
3. **Hộp câu hỏi khởi động chặn kiểm tra tự động.** Xem mục 4.
4. **Hồ sơ sao lưu mang dấu phiên không đóng sạch.** Hồ sơ có `session.json` từ các phiên trước bị kill. Lần khởi động đầu sau khôi phục hiện hộp "Lần trước HST Office bị đóng đột ngột. Gửi thông tin cho HASON TECH để sửa lỗi?" (shots/step4-final-1.png). Tôi không bấm gì. Hộp này làm nhiễu lần thử đầu tiên của kiểm tra tự động.
5. **Hộp kiểm tra có nút "Để sau" hay không.** Hộp Kiểm tra cập nhật có Cập nhật ngay / Tải về / Xem điểm mới / Bỏ qua phiên bản này / Đóng. Chuỗi "Để sau" chỉ có trong hộp xác nhận sau khi tải xong (`update_texts.py`, và tài liệu UPDATE_INSTALL.md). S0 cần xác nhận đây là thiết kế đúng hay thiếu nút.

## 4. Tự động kiểm tra khi khởi động (câu hỏi của chủ dự án)

Thiết lập: hồ sơ sạch (bản sao lưu từ 08:23, `LastCheck` = 2026-11-15 22:16, cách hơn 24 giờ, nên đến hạn), `AutoCheck` bật (mặc định `true` trong `update.xcs`), không có marker phiên không đóng. Không bấm gì. Ứng dụng khởi động bình thường.

| Lượt | Khởi động | Mở gì | Quan sát | LastCheck ghi | Hộp đang hiện |
|---|---|---|---|---|---|
| A | 08:46:52 | Start Center | 3 phút không có thông báo | 08:49:57 (+185 s) | "Mở tài liệu văn phòng bằng HST Office?" [Đồng ý] [Để sau] (shots/step5-watch-end-1.png) |
| B | 08:52:02 | sample-update.docx | 3 phút không có thông báo | 08:55:06 (+184 s) | cùng hộp (shots/step6-watch-end-1.png) |
| C | 08:56:14 | sample-update.docx | 5 phút không có thông báo | 09:01:18 (+304 s) | cùng hộp (shots/step7-watch-end-1.png) |

Cơ chế, theo mã và quan sát:

- Kiểm tra tự động chạy sau chuỗi hộp khởi động (`startup_prompts.run`: chuỗi modal, rồi `_update_check`). Chuỗi này dừng ở hộp "Mở tài liệu văn phòng bằng HST Office?" (câu hỏi ứng dụng mặc định, `default_apps`), nên kiểm tra chưa chạy khi hộp còn mở.
- Trong cả ba lượt, `LastCheck` được ghi khoảng 4 giây sau khi harness gửi WM_CLOSE đóng các cửa sổ khi kết thúc quan sát. Vậy kiểm tra thực sự chỉ chạy sau khi hộp đóng. Thời gian "3 đến 5 phút" đo được là thời gian đến lúc đóng hộp, không phải độ trễ cố định của kiểm tra. Điều này chưa được chứng minh bằng log, vì log lỗi mạng chỉ ghi ra stderr.
- Giới hạn tần suất: mỗi 24 giờ, theo `check_due` và mô tả `AutoCheck` trong `update.xcs`. Chỉ ghi `LastCheck` khi kiểm tra thành công. Lần kiểm tra thành công này đã ghi `LastCheck` nên sẽ không lặp trong 24 giờ tới (chưa thử lại lượt thứ hai trong ngày).
- Dạng thông báo khi kiểm tra tự động thành công: theo mã (`update_ui.notify`), là thanh thông báo (infobar) trên tài liệu đang mở. Nếu lúc đó chỉ có Start Center, thông báo được giữ và hiện trên tài liệu đầu tiên mở sau đó trong cùng phiên. **Chưa chụp được** thông báo này: phiên đã đóng ngay sau khi kiểm tra xong, và hộp câu hỏi chưa được trả lời.
- Việc cần làm để trả lời trọn vẹn: trả lời hộp "Mở tài liệu..." bằng "Để sau" (hoặc để S0 quyết định), rồi quan sát thanh thông báo trên tài liệu. Đây là một thao tác bấm, nên tôi không làm khi chưa được phép.

## 5. Thay đổi trên HST3 và dọn dẹp

- Không cài, không gỡ, không đổi MSI. ProductCode và phiên bản vẫn là 1.0.2.10000. Cài đặt DIFF=0 so với baseline 5667 tệp (kiểm lại lúc 09:03).
- Hồ sơ `kiemtra` (AppData\Roaming\HSTOffice): sau mọi lượt, khôi phục từ bản sao, 992 tệp, DIFF=0 so với baseline. Trong các lượt có lỗi, một thư mục lồng `HSTOffice` (992 tệp) đã được tạo, và được xoá. Lượt cuối cùng (C) chạy trên hồ sơ có thư mục lồng đó, nên đã dọn lại trước khi kết thúc.
- `AppData\Local\HSTOffice\update` (255 MB, gồm MSI 1.0.3 đã kiểm sha và `hst-update.ps1`) được tạo bởi bước 3 và đã xoá.
- Thư mục `C:\hst-test\update-real` (sao lưu, ảnh, log, script, bản sao cache) đã xoá. Ảnh và log đã kéo về máy.
- Khoá console: lấy và nhả nhiều lần, lần cuối `FREE`. Không có tác vụ `hst-test-ui-*` còn sót. Không có tiến trình soffice còn chạy.
- Lưu ý khi dọn: các script trong `C:\hst-test\update-real\ps` đã xoá. Thư mục `C:\hst-test\ps` (công cụ dùng chung) không bị thay đổi.
- Hosts: không đổi (vẫn 2 dòng hasontech như baseline). LogPixels không có khoá, không đổi.
- Trên máy chủ: chỉ đọc manifest và tải MSI 1.0.2, không ghi.

Trên máy local, ngoài báo cáo, các tệp nằm ở `/data/hst-agents/update-real-103/`: `shots/` (ảnh), `logs/` (jsonl và txt), `installed-1.0.2-hashes.csv` và `profile-hashes.csv` (baseline), `arp-102.reg` và `installer-products-102.reg` (bản ghi registry 1.0.2), `dl-102/` (MSI 1.0.2 từ máy chủ, 250 MB, chỉ để đối chiếu), `ps/` (script). Một tệp tạm đã ghi ra `/tmp` đã xoá.

## 6. Ảnh

Thư mục: `/data/hst-agents/update-real-103/shots/`

- `step2c-dialog-0.png`: hộp Kiểm tra cập nhật, báo 1.0.3.
- `step3a-new-01.png`: hộp tiến độ tải.
- `step3a-new-02.png`: hộp xác nhận "Đã tải xong ... Đóng HST Office để cập nhật?".
- `step3b-after-uac-0.png`: thông báo UAC bị từ chối.
- `step4-final-1.png`: hộp "Lần trước HST Office bị đóng đột ngột" (hồ sơ có marker).
- `step5-watch-end-1.png`, `step6-watch-end-1.png`, `step7-watch-end-1.png`: hộp "Mở tài liệu văn phòng bằng HST Office?" trong ba lượt tự động kiểm tra.
- `step2-notice-0.png`: tài liệu thử. Chữ tiếng Việt trong nội dung bị lỗi mã hoá do harness tải lên (đã sửa, không phải lỗi sản phẩm). Tiêu đề cửa sổ hiển thị đúng.

## 7. Vấn đề và tồn đọng

- Cần S0 quyết định cách vượt UAC (mục 3.1). Không có cách nào khác để hoàn tất cài thật mà không đổi cấu hình bảo mật.
- Cần S0 xác nhận đường khôi phục: 1.0.2 trên HST3 không phải bản phát hành, nên không có MSI để khôi phục đúng. Hiện tại không cần khôi phục vì chưa cài.
- Chưa kiểm chữ ký Ed25519 của manifest độc lập.
- Chưa chụp thông báo tự động kiểm tra (thanh thông báo). Cần một lượt có trả lời hộp "Mở tài liệu..." (xem mục 4).
- Nguyên nhân chính xác của thời điểm kiểm tra (chờ hộp đóng) mới suy ra từ mã và thời điểm ghi `LastCheck`. Cần log lỗi mạng hoặc chạy có stderr để xác nhận.
- Hộp kiểm tra thủ công không có "Để sau" (mục 3.5): S0 cần xác nhận có phải thiết kế.
- Tôi không có `remote.py` như báo cáo trước đã nêu. Đã dùng SSH trực tiếp bằng khoá `hst-wintest_ed25519` (khoá `hst-vm103_ed25519` bị từ chối). Khoá SSH và mật khẩu không được in ra.

## 7b. Bổ sung: thông báo tự động sau khi bấm "Để sau" (S0 cho phép, 22/11, 11:49 đến 11:50, giờ HST3 +07)

Thiết lập: 1.0.2, hồ sơ sạch (`LastCheck` = 2026-11-15 22:16, đến hạn), `AutoCheck` bật, đã xoá dấu phiên không đóng (`session.json`) để không có hộp crash. Mở `sample-utf8.docx` (UTF-8, tạo mới, nội dung không chứa dữ liệu cá nhân). Không bấm Cập nhật ngay, không bấm Đồng ý, không đổi ứng dụng mặc định, không hạ UAC.

| Mốc | Giờ | Quan sát |
|---|---|---|
| Khởi động | 11:49:58 | soffice.exe với tài liệu |
| Hộp "Mở tài liệu văn phòng bằng HST Office?" hiện | 11:50:05 (+7,7 s) | [Đồng ý] [Để sau] (shots/step8-question.png) |
| Bấm "Để sau" (toạ độ giữa nút, đo trên ảnh) | 11:50:06 | Hộp đóng |
| `LastCheck` được ghi (kiểm tra thành công) | 11:50:07 (+1,4 s sau khi bấm) | 1795323006 |
| Thanh thông báo hiện trên tài liệu | 11:50:10 đến 11:50:18 (ảnh chụp lúc +4,4 s và +11,9 s) | shots/step8-doc-01-0.png, shots/step8-after-check-0.png |

Dạng thông báo: thanh thông báo (infobar) màu xanh ở đầu tài liệu, dưới thanh tab, ngay trên thước. Chữ: "Đã có HST Office 1.0.3 — bản mới." và "Bạn đang dùng 1.0.2." Nút: "Cập nhật ngay", "Tải về", "Xem điểm mới", "Bỏ qua phiên bản này", và nút X đóng. Không có hộp thoại modal. Không bấm nút nào trên thanh thông báo.

Kết luận cho câu hỏi của chủ dự án: khi hộp khởi động được trả lời (bấm Để sau), kiểm tra tự động chạy ngay, khoảng 1–2 giây, không cần chờ 24 giờ hay 3 đến 5 phút. Thông báo xuất hiện dưới dạng thanh thông báo trên tài liệu đang mở, không phải hộp thoại. Giới hạn tần suất 24 giờ vẫn áp dụng cho các lần khởi động sau (`LastCheck` vừa được ghi). Các lượt trước (mục 4) chưa trả lời được câu hỏi này vì hộp khởi động chưa được trả lời, nên kiểm tra chỉ chạy khi harness đóng hộp.

Khôi phục: tiến trình đã đóng, hồ sơ khôi phục từ bản sao (992 tệp, DIFF=0), `C:\hst-test\update-real` đã xoá, khoá đã nhả (FREE), không còn tác vụ tạm. Cài đặt vẫn 1.0.2. Ảnh: `/data/hst-agents/update-real-103/shots/step8-question.png`, `step8-doc-01-0.png`, `step8-after-check-0.png`. Log: `/data/hst-agents/update-real-103/logs/step8-defer.jsonl`.

Lưu ý: đây là tài liệu trên đường dẫn Writer, nên thanh thông báo đã hiện. Trường hợp chỉ có Start Center (không có tài liệu) chưa thử lại sau khi bấm Để sau; theo mã thì thông báo giữ lại đến tài liệu đầu tiên mở trong phiên.

## 8. Câu hỏi còn mở

1. Có cho phép một người bấm Có trên hộp UAC tại HST3, hay chọn cách (b) hoặc (c) trong mục 3.1?
2. Có cho phép trả lời hộp "Mở tài liệu văn phòng..." bằng "Để sau" để quan sát thông báo tự động?
3. Bản 1.0.2 nào mới là mốc đối chiếu chính thức: bản đang cài trên HST3 (rc, ProductCode `{FDC1375E}`) hay MSI phát hành trên máy chủ (`{31FFEB7C}`)?
4. Hộp kiểm tra thủ công không có "Để sau" có phải thiết kế đúng?
