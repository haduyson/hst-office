# Lỗi "không xoá được đoạn bôi đen" ở lần mở đầu sau cập nhật (23/11/2026)

Giờ Asia/Saigon. Báo lỗi của người dùng gửi qua chủ dự án lúc khoảng 09:00. Theo tin S0 lúc khoảng 09:40, lỗi chỉ xảy ra ở lần mở đầu tiên sau khi nâng cấp và hết sau khi khởi động lại máy.

## Kết luận

- **Writer chọn rồi xoá không có lỗi.** Em thử trên bản 1.0.3 Linux đã phát hành bằng chuột và phím giả lập thật (Xvfb, xdotool). Cả 36 ca chọn × xoá đều xoá đúng. Đây không phải lỗi của lõi Writer hay của patch HST.
- **Đường cập nhật Windows có hai lỗ hổng, chứng minh bằng mã.** Cả hai khớp với triệu chứng "lần mở đầu sau cập nhật lỗi, khởi động lại máy là hết":
  1. msiexec trả 3010 (đã cài, nhưng Windows chỉ thay một số tệp khi máy khởi động lại) bị coi như 0. Helper mở lại office ngay mà không báo gì cho người dùng.
  2. Helper chỉ chờ đúng một tiến trình soffice.bin, là tiến trình đã gọi cập nhật. Nó không chờ các tiến trình khác đang chạy từ thư mục cài.
- **Chưa chứng minh được đây là nguyên nhân trên máy người dùng.** Báo lỗi không gửi `update.log` hay `msi-install.log`, và HST5 đang bận nên em chưa chạy được một lượt cập nhật thật có 3010.
- **Đã sửa trên nhánh `fix/update-first-run-1.0.4`, HEAD `f159dc51`** (tách từ `origin/main a5e28a9c`, đã push, chưa merge). Thay đổi chỉ gồm Python và test.
- **Bản sửa chỉ có tác dụng từ lần cập nhật sau 1.0.4.** Người đang dùng 1.0.3 khi lên 1.0.4 vẫn chạy helper cũ của 1.0.3.

## Phần 1: Writer chọn và xoá (đã dừng theo yêu cầu của S0)

- Bản thử: HST Office 1.0.3 Linux, gói `.deb` đã phát hành, giải nén vào `/data/hst-agents/writer-select-delete`. Hồ sơ người dùng mới, gtk3, Xvfb 1600x1000.
- Cách thử: bấm và gõ thật bằng xdotool; đọc vùng chọn và nội dung tài liệu qua UNO. Dữ liệu là 3 đoạn văn thật, tạo bằng `insertControlCharacter(PARAGRAPH_BREAK)`.
- Lưu ý khi làm lại: `setString` với `\n` chỉ tạo ngắt dòng trong cùng một đoạn, nên bấm 4 lần sẽ chọn cả "3 đoạn". Lượt thử đầu của em bị sai vì điểm này.
- Kết quả: kéo chuột, bấm 3 lần (chọn câu), bấm 4 lần (chọn đoạn), Home+Shift+End, Shift+→, Ctrl+↑ rồi Ctrl+Shift+↓, bấm lề trái, bấm đúp lề trái và Ctrl+A đều chọn được. Sau đó Delete, Backspace, gõ đè và Ctrl+X đều xoá đúng. Không hiện hộp chỉ đọc nào.
- Kiểm theo mã:
  - Phím tắt trong `main.xcd` của 1.0.3 bình thường: DELETE gọi `.uno:Delete`, BACKSPACE gọi `.uno:SwBackspace`, Ctrl+X gọi `.uno:Cut`.
  - Trong phần mở rộng, chỉ có một key handler toàn cục (`wizard_type_picker.py:80`). Nó chỉ chạy khi trình hướng dẫn ND30 đang mở và chỉ bắt các phím mũi tên, Enter, Esc, Tab.
  - Patch HST duy nhất đụng tới việc xoá là `hst-citation-fieldmarks.patch` (`SwWrtShell::DelLeft/DelRight`, `SwPaM::HasReadonlySel`). Nó chỉ áp dụng cho trường ODF_UNHANDLED.
- Chưa thử (vì đã dừng theo yêu cầu): đoạn có định dạng đặc biệt, tệp .docx, track changes, so sánh với LibreOffice gốc. Script probe3 (`/data/hst-agents/writer-select-delete/probe3.py`) đã viết xong nhưng chưa chạy hết.

## Phần 2: Đường cập nhật Windows

### Bằng chứng (origin/main a5e28a9c)

- `update_install.py:137`: helper nhận `pid=os.getpid()`. Python chạy bên trong soffice.bin, nên đây là PID của đúng một soffice.bin.
- `update_helper_scripts_windows.py:51`: `while (Get-Process -Id $ProcessId)`. Helper không chờ tiến trình nào khác, ví dụ: bản office trong phiên của người dùng khác, bản thứ hai, hay `python.exe` của bản cài. Trên HST4, một `program\python.exe` tạo ra 2 tiến trình (launcher và `python-core-3.13.15\bin\python.exe`) và cả hai đều nằm trong thư mục cài.
- `update_helper_scripts_windows.py:84`: `if ($result.ExitCode -eq 0 -or $result.ExitCode -eq 3010)`. Hai mã này được xử lý giống hệt nhau: helper xoá installer, ghi "Relaunching" rồi mở lại office.
  - `update_outcome.py` (dòng 5–7 cũ): khi cài thành công thì helper không ghi gì. Vì vậy người dùng không bao giờ biết là cần khởi động lại máy.
- MSI 1.0.3 (`msiinfo`):
  - `MSIRESTARTMANAGERCONTROL=0`, nên Restart Manager được bật.
  - Có `RestartIndexingService` (bộ lọc của Windows Search).
  - Có merge module VC CRT 14.44 cài vào System32. Bản 1.0.1 và 1.0.2 cũng dùng 14.44, nên nâng từ 1.0.2 lên 1.0.3 thường không phải thay CRT.
  - Tham số `/passive /norestart` làm msiexec đặt `REBOOT=ReallySuppress`. Ví dụ trong log HST5 ngày 18/11: `MSI (s) ... Command Line: REBOOTPROMPT=S REBOOT=ReallySuppress`.
- Báo cáo cũ `fullstack-developer-261106-1431-msi-upgradecode.md:91` từng ghi nhận smoke "exit 3010 and applications have been restarted". Vậy là trong thực tế đã từng gặp 3010.
- Lỗi #48 (`debugger-261123-0801-error-report-windows-103.md`): 1.0.3 không tải được `oleautobridgelo.dll`. Lỗi này có thể cùng gốc (các tệp bị hoãn thay tới lần khởi động lại), nhưng chưa có bằng chứng.

### Giả thuyết đã xét

| Giả thuyết | Kết quả |
|---|---|
| Lỗi chọn hoặc xoá trong Writer (patch sw, phím tắt, key handler Python) | Loại: 36/36 ca đạt, mã sạch (phần 1) |
| Office chạy trong trạng thái chờ khởi động lại sau 3010 | Hợp lý về mã và khớp triệu chứng. Chưa có log của máy người dùng |
| Còn tiến trình office khác giữ tệp khi msiexec chạy | Hợp lý về mã. Chưa có log của máy người dùng |
| Lần chạy đầu tạo lại cache hoặc phần mở rộng | Chưa kiểm. Giả thuyết này giải thích được "mở lại là hết" nhưng không giải thích được việc cần khởi động lại máy |
| Office mở lại với quyền admin (qua `explorer.exe` từ helper đã nâng quyền) | Chưa kiểm. Giả thuyết này cũng giải thích được việc khởi động lại máy là hết |

### Bản sửa (f159dc51)

- `update_helper_scripts_windows.py`:
  - Sau `Process exited`, helper chờ tối đa 120 giây cho đến khi không còn tiến trình nào có `Path` nằm dưới thư mục `program` của `$Soffice` (không tính chính nó).
  - Nếu hết 120 giây mà vẫn còn, helper ghi `$fail='busy'` cùng tên và PID của các tiến trình đó vào log, bỏ qua bước cài, rồi mở lại office. Lần mở lại hiện `outcome_busy` (chuỗi đã có sẵn).
  - Khi msiexec trả 3010: hành vi thành công giữ nguyên, ngoài ra helper chạy thêm `Write-Failure 'reboot' 3010`. Dòng log đổi thành "Recorded outcome".
- `update_outcome.py`:
  - Thêm mã `reboot`. Bản ghi này chỉ áp dụng khi phiên bản đang chạy bằng `to`, tức là bản mới vừa cài.
  - Thông báo riêng cho trường hợp này, không kèm dòng "Bạn vẫn đang dùng bản cũ". Hộp thoại chỉ có nút Đóng.
- `update_texts.py`: thêm `outcome_reboot` bằng tiếng Việt và tiếng Anh.
- Khi msiexec trả 0 thì hành vi giữ nguyên.

### Kiểm chứng

- 3 test mới trong `tests/unit/test_update_outcome.py` và `tests/unit/test_update_helper.py`:
  - Đỏ trên mã của origin/main: 1 FAIL, 2 ERROR.
  - Xanh sau khi sửa.
- `python3 -m unittest` chạy mọi `test_update_*`, `test_startup_prompts`, `test_automation_start` và `test_startup_update_check_order`: 371 test, OK.
- Trên HST4 (chỉ chạy qua SSH, không click, không gõ phím):
  - Script helper sinh ra parse được bằng PowerShell 5.1, 0 lỗi.
  - Bộ lọc tiến trình bắt đúng 2 tiến trình python của `program`.
- Chưa làm: một lượt "Cập nhật ngay" thật có 3010 trên máy Windows. HST5 đang được tác tử kiểm 1.0.4 dùng.

## Dọn dẹp

- Đã dừng Xvfb :187 và :188, cùng mọi soffice mà em bật.
- Đã xoá worktree `/home/wt/update-first-run`. Worktree writer-select-delete chưa từng được tạo, vì không có lỗi Writer để sửa.
- Đã xoá bản 1.0.3 giải nén ra. Còn lại khoảng 13 MB script và log trong `/data/hst-agents/writer-select-delete`.
- Không chép `HanhTrangCongDoan.docx` đi đâu. Trên HST4 còn `C:\hst-test\ps\hst-update-gen.ps1`, `parse-helper.ps1` và `filter-positive.ps1`, đều vô hại.

## Câu hỏi còn mở

1. Máy của người dùng chạy Windows phải không? Nếu được, xin hai tệp `%LOCALAPPDATA%\HSTOffice\update\update.log` và `msi-install.log`. Nếu trong đó có dòng "Installer exited with code 3010", hoặc có "in use" hay "FilesInUse", thì nguyên nhân được xác nhận.
2. "Không xoá được" trông như thế nào: bấm Delete không có gì xảy ra, hiện hộp thông báo, hay office bị treo? Lúc đó người dùng có mở office lại lần thứ hai trước khi khởi động lại máy không?
3. Nên kiểm thật một lượt cập nhật có 3010 trên HST5 khi máy rảnh, ví dụ bằng cách giữ một `program\python.exe` đang chạy rồi cài đè.

Status: DONE_WITH_CONCERNS
Summary: Writer chọn rồi xoá không có lỗi (36/36 ca đạt trên 1.0.3 Linux). Mã cập nhật Windows có hai lỗ hổng khớp triệu chứng: msiexec 3010 bị coi như 0 mà không báo cần khởi động lại máy, và helper chỉ chờ một PID soffice.bin. Hai lỗ hổng đã được sửa trên fix/update-first-run-1.0.4 (f159dc51, có test đỏ/xanh) để kịp lượt build lại 1.0.4, nhưng chỉ có tác dụng từ lần cập nhật sau 1.0.4. Chưa có log của máy người dùng để xác nhận đây đúng là nguyên nhân.
