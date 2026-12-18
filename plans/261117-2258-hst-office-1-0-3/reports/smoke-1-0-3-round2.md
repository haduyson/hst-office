# Smoke test HST Office 1.0.3, vòng 2 (phát hành tối 21/11/2026)

Thời gian lập báo cáo: 21/11/2026, khoảng 20:05 giờ Asia/Saigon.
Gói: SHA 864eb920. MSI job `q261121-174033-3b16`, Linux job `q261121-174039-4ce4`.
Trạng thái: **BLOCKED**. Mục A và B (Linux) và mục D đã xong. Mục C (HST5) đã cài, khôi phục xong, nhưng hai điểm có thể chặn phát hành (tự lưu trên Windows và Alt+\) chưa kết luận được. Nhiều mục giao diện chưa làm.

## Kết quả tổng quát

- Checksum: MSI và cả ba tệp Linux (.deb, .rpm, .AppImage) khớp SHA256SUMS.
- Mục A (ghi lỗi của Tự động lưu, Linux): đối chứng ghi bình thường tự lưu được. Ba kiểu lỗi không ghi đè tệp, không hộp thoại, không tạo tệp ở chỗ khác. Một kỳ vọng không khớp: tệp 0444 cho ra "Tệp chỉ đọc" (nút mờ), không phải "Tạm dừng".
- Mục B (nút trạng thái, Linux): bấm bằng chuột thật, đạt đủ: Bật → Tắt → mở lại thành Bật; tài liệu chưa lưu và .doc mờ. Chưa kiểm được "Tạm dừng → bấm thử lại".
- Mục C (HST5): cài 1.0.3 đè 1.0.2 thành công; hộp Giới thiệu ghi 1.0.3; ảnh Writer, Sheets, Slides sáng 100 %. Tự động lưu .docx trên Windows **chưa xác nhận** (hai lần đo không đạt, nguyên nhân chưa rõ). Alt+\ **không chuyển đổi** trong lần đo (chưa rõ phím có đến đúng cửa sổ không). Chưa làm: giao diện tối, tương phản cao, 125 %, Ctrl+Alt+Q đã xác minh, Sheets đang sửa ô, xlsm "Bật macro".
- Mục D (Linux): .rpm đọc metadata được; AppImage `--version` in "HST Office 1.0.3", rc 0.
- HST5 đã trả về 1.0.2.10000, hồ sơ 253 + 3 tệp, 5802 tệp cài khớp đường cơ sở (0 khác biệt). Khoá đã trả. Tiến trình Linux của kiểm thử đã dừng, người dùng tạm đã xoá, mount và loop đã gỡ.

## 1. Checksum

- MSI: `c2fec31009567ee1c4d2654bcc91ab03f3497ae5ea522c5c157a634a0b02af72`, khớp SHA256SUMS.
- Linux: `sha256sum -c` cho .deb, .rpm, .AppImage đều OK.

## 2. Mục A: ghi lỗi của Tự động lưu (Linux)

Thiết lập: soffice chạy dưới người dùng thường `smoke103a` (không root), qua harness có sẵn và wrapper telemetry. Driver: `/data/hst-agents/smoke-103/round2/linux-a/driver_a.py`.

| Kịch bản | Kết quả đo | Ảnh/bằng chứng |
|---|---|---|
| Đối chứng: ghi bình thường (`ctrl-writable.docx`) | Tự lưu được, kích thước 4988 → 5464 byte, Bật | `evidence.jsonl` |
| Thư mục tmpfs remount,ro khi đang mở | **Không thực hiện được**: `mount: mount point is busy` (rc 32). soffice giữ fd ghi trên tệp. | `fault-1a` trong `evidence.jsonl` |
| Thay thế: thư mục root 0555 + tệp 0444 | Tệp không đổi nội dung. Nút mờ "Tắt", tooltip **"Tệp chỉ đọc – Tự động lưu không ghi được vào tệp này."** Không hộp thoại. Không tệp lạc chỗ. | `shots-b6/A-readonly-tooltip.png` |
| Xoá thư mục chứa tệp khi đang mở và đã sửa | Tệp không tái tạo. Nút màu hổ phách **Tạm dừng**. Không hộp thoại. Không tệp lạc chỗ (chỉ bản khôi phục và bản phiên bản trong hồ sơ). | `shots/A-pause-wait1.png`, `shots-b6/C-paused-tooltip.png` |
| Tháo ổ (ext4 loop, `umount -l`) khi đang sửa | Tệp không xuất hiện ở điểm gắn. Thư mục điểm gắn trên ổ hệ thống vẫn trống. Không hộp thoại. `getArgs2` trả False. Chưa chụp nút (tab không hoạt động). | `shots/A-usb-unmounted-wait2.png` |

Tooltip Tạm dừng (nguyên văn): "Tự động lưu tạm dừng. Không ghi được tệp (đã rút ổ, mất mạng hoặc tệp bị khóa). Thay đổi vẫn được giữ trong bản khôi phục. Hãy lưu tệp hoặc bấm để thử lại."

Ghi chú:
- Vòng 1 dùng root nên không hợp lệ. Vòng 2 đã chạy bằng người dùng thường như yêu cầu.
- Yêu cầu "remount,ro" không làm được khi tài liệu đang mở vì Linux từ chối remount khi còn fd ghi. Đây là giới hạn phương pháp, không phải lỗi sản phẩm.
- Kỳ vọng "Tạm dừng" cho tệp 0444 không khớp: thiết kế xem tệp 0444 là "Tệp chỉ đọc" (nút mờ) ngay từ đầu. Cần chủ sản phẩm xác nhận đây là hành vi mong muốn.

## 3. Mục B: nút trạng thái (Linux)

Đọc qua `getArgs2(("HstUserAutoSave","HstUserAutoSaving"))` vẫn hoạt động. `queryDispatch(.uno:HstAutoSave)` trả `None` cho mọi tài liệu (cùng kết quả với vòng 1), nên việc bật/tắt được thực hiện bằng chuột trên tọa độ nút (driver: `driver_b_ui.py`, `driver_b6_states.py`).

| Bước | Kết quả | Ảnh |
|---|---|---|
| B1: tài liệu đã lưu, bấm nút | Bật → Tắt (getArgs2 True → False) | `shots-b/B1-compare.png` |
| B2: đóng, mở lại | Bật (True) | `shots-b/B234-compare.png` |
| B3: tài liệu chưa lưu | Nút mờ, bấm không đổi | `shots-b/B234-compare.png` |
| B4: `.doc` | Nút mờ, bấm không đổi, sha không đổi | `shots-b/B234-compare.png` |
| B5 (bản đầu): bấm "thử lại" khi đang Chỉ đọc, sau đó khôi phục quyền | Không đổi, nút vẫn mờ 215 giây, tệp không lưu | `shots-b/B5-retry-compare.png` |
| B6: khôi phục 0644 rồi đóng và mở lại | Bật, tệp được lưu ở chu kỳ kế tiếp (sha đổi) | `shots-b6/B-after-wait-tooltip.png` |

Hạn chế:
- `getArgs2` trả `HstUserAutoSave=False` cho cả Tắt và Tạm dừng, nên không phân biệt được hai trạng thái này qua API. Cần nhìn ảnh.
- Trạng thái Chỉ đọc không được tính lại khi quyền tệp đổi, cho đến khi mở lại tài liệu. Đây là điểm cần xem.
- Chưa kiểm được "Tạm dừng → bấm thử lại" vì bản thử đầu đã rơi vào trạng thái Chỉ đọc.

## 4. Mục C: HST5 (Windows 11, tài khoản kiemtra)

Khoá: `C:\hst-test\console-lock.txt` lấy lúc 19:08:44 (nhãn smoke-103 round2), trả sau khi khôi phục (LOCK=FREE). Thời gian giữ khoá kéo dài hơn 20 phút mỗi lượt theo hướng dẫn; ghi nhận.

Sao lưu và khôi phục:
- Bản MSI 1.0.2 đã cache trên HST5 không có (LocalPackage trống). Khôi phục dùng MSI 1.0.2 phát hành `/data/hst-agents/integrator-102/release-1.0.2/` (SHA khớp SUMS của nó).
- Sau khôi phục: 5802 tệp cài khớp đường cơ sở 0 khác biệt; hồ sơ Roaming 253 tệp, Local 3 tệp; LogPixels mặc định, chủ đề sáng, cờ tương phản 126 như trước.

Cài đặt và kiểm tra:
- Cài 1.0.3 đè 1.0.2: msiexec exit 0, 0 lỗi trong log, đăng ký `HST Office 1.0.3` (1.0.3.10000), `soffice.exe` 1.0.3, 5872 tệp.
- Hộp Giới thiệu: "Phiên bản: 1.0.3 (X86_64)". Ảnh: `hst5/shots/about-103-1.png`.
- Writer sáng 100 %: nút Tự động lưu ở đầu hàng thẻ, nhãn "Bật" (`hst5/shots/writer-light-100-1.png`).
- Sheets và Slides sáng 100 %: có ảnh (`sheets-light-100-1.png`, `slides-light-100-1.png`, tỉ lệ che 0,8 %).
- Lưu và mở lại: docx, xlsx, pptx đều đổi sha sau lưu. PDF xuất ra có header `%PDF-`, 24 KB. Nội dung chưa đối chiếu.

Chưa xác nhận:
- **Tự động lưu .docx trên Windows.** Lần 1: trạng thái Bật, sau 215 giây sha không đổi, trong lúc cửa sổ Calc có gallery Kiểu đang mở và phím đã gửi. Lần 2: trạng thái Tắt ngay khi mở tài liệu (không có ghi đè trong profile, `profile-autosave-r2.ps1` không thấy khoá tùy chỉnh). Giả thuyết: hộp thoại modal "Mẹo của ngày: 1/20" xuất hiện khi khởi động trên hồ sơ này (thấy trong danh sách cửa sổ ở bước sáng 100 % và giới thiệu), và thiết kế bỏ qua vòng tự lưu khi có hộp thoại modal. Chưa kiểm chứng.
- **Alt+\:** mở `tex-latex-sample.docx`, chọn `$\frac{2x-1}{x+3}$`, gửi Alt+\. Số đối tượng công thức 0 → 0, văn bản không đổi. Ảnh bị che bởi cửa sổ khác. Chưa rõ phím có đến đúng cửa sổ không.
- **Ctrl+Alt+Q:** tài liệu mới "Không tên 2" không có ký tự "q" trong văn bản, nhưng không xác nhận được trình soạn công thức mở ra.
- **Sheets đang sửa ô:** không xác nhận. Phím "dang-sua-o" không vào ô A4 (ô vẫn rỗng sau Enter).
- **Macro .xlsm:** lần đầu treo ở hộp cảnh báo macro modal (UNO chờ). Lần thử lại không chạy vì console không trống (xem dưới).
- **Giao diện tối, tương phản cao, 125 %:** chưa làm. Lý do: console có cửa sổ Windows Settings và WindowsTerminal "nasm" của người khác (không phải của tôi), đổi chủ đề hoặc tỉ lệ sẽ ảnh hưởng họ. 125 % cần đăng xuất để áp dụng đầy đủ.

Rủi ro về phím gửi đi: lượt phím dùng `SendKeys` lên cửa sổ đang hoạt động. `AppActivate` báo True nhưng ô Calc không nhận chữ, nên các phím có thể đã đi vào cửa sổ khác trên console.

Kiểm tra nhật ký phím (chỉ đọc, theo chỉ thị S0 dừng thao tác trên HST5; chỉ dùng bản sao đã kéo về `hst5/result-keys.json` và `hst5/shots-keys/*.json`):
- Lượt phím bắt đầu 19:42:42 (ghi trong nhật ký), không có dấu thời gian cho từng lần gửi phím.
- Mỗi lần gửi phím chỉ ghi `ACTIVATED=True` (kết quả của AppActivate), không ghi cửa sổ tiền cảnh tại thời điểm gửi.
- Danh sách cửa sổ chụp kèm mỗi bước chỉ liệt kê cửa sổ soffice: `a.xlsx — HST Sheets`, `auto.docx — HST Writer`, `Không tên 1/2 — HST Writer`, và một cửa sổ tên `HST Office` chưa rõ là gì. Danh sách này không chứa cửa sổ Settings hay WindowsTerminal.
- Cửa sổ Settings và WindowsTerminal "nasm" chỉ thấy trong danh sách lúc 19:45 và 19:47 (sau lượt phím), nên không biết chúng đã mở lúc phím được gửi hay chưa.
- Kết luận: không xác định được phím đã vào cửa sổ nào. Không có bằng chứng phím đã vào cửa sổ của người khác, nhưng cũng không loại trừ được. Cần chủ máy kiểm tra trực tiếp Settings và WindowsTerminal "nasm".

Phần Tự động lưu và Alt+\ trên Windows đã được S0 giao cho người khác; báo cáo này không kết luận về hai mục đó trên Windows ngoài các số liệu đã ghi.

Sự cố của tôi: trong một lệnh kiểm tra, tôi vô tình chạy lại script cài MSI 1.0.3 trên HST5 (cùng gói, cùng phiên bản, msiexec /i). Lần đó kết thúc bình thường (MainEngineThread trả 0; đăng ký và 5872 tệp như lần đầu). Log lần đầu bị ghi đè; kết quả lần đầu (exit 0, 0 lỗi) đã ghi lại ở trên. Tiến trình `msiexec /V` còn sót sau cài là của Windows Installer, không phải của tôi, không dừng.

Tiến trình Office trên HST5 do lượt của tôi khởi chạy (lần 1 và lần phím) đã được dừng bằng PID đã kiểm tra thời điểm khởi động. Tiến trình do người khác mở (Settings, WindowsTerminal) không bị động đến.

## 5. Mục D: Linux, nếu còn thời gian

- .rpm: SHA khớp. `rpm -qpi`: `hst-office` 1.0.3-1, x86_64, build 18:06:55 ngày 21/11, 6574 tệp, **Signature: (none)**. `rpm -i --test` trên máy Ubuntu không có ý nghĩa vì không có cơ sở dữ liệu RPM (lỗi phụ thuộc là do máy). Không cài .rpm lên máy thử.
- .AppImage: `--appimage-extract-and-run --version` chạy bằng người dùng tạm, rc 0, in "HST Office 1.0.3".
- Thư mục build 1.0.3 không có tệp `.asc` (bản 1.0.2 có). Cần chủ phát hành xác nhận chính sách ký.

## 6. Vấn đề và rủi ro

| # | Mức | Vấn đề | Trạng thái |
|---|---|---|---|
| 1 | Chặn phát hành (chưa xác định) | Tự động lưu .docx trên Windows không xác nhận được; hai lần đo không đạt | Chưa kết luận. Cần đo lại khi không có hộp thoại modal |
| 2 | Chặn phát hành (chưa xác định) | Alt+\ không chuyển đổi công thức trong lần đo | Chưa rõ phím có đến đúng cửa sổ không |
| 3 | Cần xác nhận | Tệp 0444 hiện "Tệp chỉ đọc" (mờ) thay vì "Tạm dừng" | Thiết kế hay lỗi? |
| 4 | Cần xác nhận | Trạng thái Chỉ đọc không được tính lại khi quyền đổi, đến khi mở lại | Hành vi cần xem |
| 5 | Phạm vi | Chưa có API đọc Tắt/Tạm dừng riêng; `queryDispatch(.uno:HstAutoSave)` trả None | Dùng ảnh để xác nhận |
| 6 | Phạm vi | Dark/HC/125 %, xlsm, Sheets đang sửa ô, Ctrl+Alt+Q chưa xác minh | Cần lượt HST5 mới khi console trống |
| 7 | Quy trình | Phím gửi có thể vào cửa sổ người khác trên HST5 | Cần chủ máy kiểm tra |
| 8 | Quy trình | Cài MSI lặp lại ngoài ý muốn trên HST5; log lần đầu bị ghi đè | Đã ghi nhận, đã khôi phục |
| 9 | Quy trình | Giữ khoá HST5 hơn 20 phút mỗi lượt | Đã trả khoá |
| 10 | Ghi chú | Đóng office khi còn thay đổi chưa lưu hiện hộp "Lưu tài liệu?" và chặn harness thoát; đây là hành vi đóng thông thường | Không phải lỗi sản phẩm |

## 7. Dọn dẹp và trạng thái máy

- Linux: Xvfb `:486` (PID 2275830) đã dừng; loop0 đã gỡ; tmpfs đã gỡ; người dùng `smoke103a` đã xoá; ảnh .img và bản sao AppImage đã xoá; không còn soffice hay driver nào.
- HST5: 1.0.2.10000; hồ sơ khôi phục; khoá FREE; đã xoá hai MSI sao chép và thư mục run (ảnh đã kéo về). Giữ lại trong `C:\hst-test\smoke-103-r2\`: bản sao hồ sơ, `installed-1.0.2-hashes.csv`, log cài và gỡ.
- Bằng chứng local: `/data/hst-agents/smoke-103/round2/` (driver, ảnh, `evidence*.jsonl`, `run-ledger.txt`, `hst5/`).

## 8. Đề xuất và bước tiếp theo

1. Trước khi phát hành: đo lại tự lưu .docx trên HST5 với hồ sơ không có hộp "Mẹo của ngày" (hoặc tắt hiển thị mẹo trong hồ sơ thử rồi khôi phục), chụp ảnh, ghi sha sau 215 giây. Đây là mục quan trọng nhất còn lại.
2. Đo lại Alt+\ trên tệp mẫu với cửa sổ không bị che, chọn công thức rồi bấm, quan sát thanh trạng thái và số đối tượng.
3. Đo xlsm "Bật macro" với hộp thoại cảnh báo: bấm bằng UI Automation sau khi hộp hiện, không đợi UNO.
4. Đo giao diện tối, tương phản cao, 125 % khi chủ máy đồng ý và console trống; 125 % cần đăng xuất.
5. Xác nhận với chủ sản phẩm: hành vi 0444 (Chỉ đọc hay Tạm dừng), việc không tính lại trạng thái Chỉ đọc khi đổi quyền, và chính sách ký `.rpm`/`.AppImage`.

## Câu hỏi chưa giải quyết

- Hộp "Mẹo của ngày" có phải nguyên nhân bỏ qua tự lưu và làm lệch phím trên HST5 không?
- Phím "dang-sua-o" và các phím Alt+\, Ctrl+Alt+Q có đi vào cửa sổ Settings hoặc WindowsTerminal "nasm" không?
- Ai là người đang dùng cửa sổ Settings và WindowsTerminal trên HST5?
- Vì sao `auto.docx` ở lần 2 trên HST5 là Tắt ngay khi mở, trong khi lần 1 là Bật?
- Tệp 0444 có đúng là trạng thái Chỉ đọc theo spec, hay phải là Tạm dừng?
