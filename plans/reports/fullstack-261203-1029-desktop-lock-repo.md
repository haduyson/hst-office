# Đưa desktop-lock.ps1 vào repo, bỏ việc tự xóa khóa

Status: DONE
Summary: `tests/realwin/desktop-lock.ps1` đã vào repo. Script không còn tự xóa khóa, có thêm `refresh` và `break`, dọn tệp `waiting-*`. `console_lock.py` đã khớp theo. Commit `4e6abab4` trên nhánh `chore/test-console-lock` (đã đẩy, chưa gộp main). Bản trong repo đã chép đè lên `/root/tester-hst4/desktop-lock.ps1`, bản cũ lưu ở `.bak`.

## Tệp
- `tests/realwin/desktop-lock.ps1` (mới). Giữ giao diện cũ: `acquire|release|status <owner>`, acquire trả mã 0 `ACQUIRED` hoặc 3 `BUSY`, khóa ở `C:\hst-test\ui-audit\desktop.lock`. Thay đổi:
  - Bỏ việc tự xóa khóa sau 45 phút. Khóa không được chạm lại quá 2 giờ: `acquire` in dòng `STALE ...` kèm tên người giữ rồi vẫn trả `BUSY`. `status` cũng in dòng này.
  - `refresh <owner>`: chỉ người giữ khóa được chạm lại (mã 0 `REFRESHED`). Người khác bị từ chối với mã 4 (`NOT-OWNER ...` hoặc `FREE`), khóa giữ nguyên.
  - `break <owner> <lý do...>`: thiếu lý do thì trả mã 2. Có lý do thì script đổi tên khóa trước rồi mới xóa, nên dòng ghi log đúng là khóa đã gỡ. Mỗi lần gỡ ghi một dòng vào `lock-breaks.log`, gồm thời điểm, người gọi, khóa bị gỡ và lý do, ngăn bằng tab.
  - Tệp `waiting-*`: `release` xóa `waiting-<owner>`, `acquire` xóa tệp cũ hơn 1 ngày, tệp cũ hơn 10 phút không được ưu tiên (như trước).
  - Thêm `-LockDir` và biến `HST_DESKTOP_LOCK_DIR`, chỉ để kiểm thử. Mặc định vẫn là đường dẫn cũ.
- `tests/realwin/desktop-lock-selftest.ps1` (mới): 22 mục kiểm, chạy trong thư mục tạm dưới `%TEMP%`, mỗi lệnh gọi qua `powershell -File` riêng.
- `tests/realwin/console_lock_session.py`:
  - Bỏ ngưỡng "không gọi acquire khi khóa người khác quá 40 phút", vì script không còn tự xóa.
  - Khi khóa desktop báo `BUSY`, giữ tệp chờ để tới lượt mình; khi bỏ cuộc thì release để xóa tệp chờ.
  - Ghi cảnh báo khi nhận dòng `STALE`.
  - `wait_refreshing` gọi `refresh` 10 phút một lần trong lúc lệnh chạy. Nếu khóa đã bị gỡ hoặc bị người khác lấy, ghi ERROR và không release khóa của người khác.
- `tests/realwin/console_lock.py`:
  - Thêm động từ `refresh HOST OWNER`, cho người dùng `acquire` giữ khóa qua nhiều lệnh.
  - `run` chạm lại khóa trong lúc chạy.
  - Giao diện cũ giữ nguyên.
- `tests/realwin/console_lock_backends.py`:
  - `HST_DESKTOP_LOCK_PS1` giờ mặc định trỏ tới bản trong repo (biến môi trường vẫn ghi đè được).
  - Phần mô phỏng không còn tự xóa sau 45 phút; có thêm `refresh`, `STALE` và tệp chờ.
- `tests/unit/test_console_lock.py` (12 bài) và `tests/unit/test_console_lock_desktop.py` (6 bài, mới). File cũ được tách vì giới hạn 199 dòng.
- `docs/CI.md`: cập nhật mục "Máy thử giao diện HST3, HST5: khoá console".

## Kiểm thử
- Unit: 18/18 đạt. `check-authored-lines`, `check-doc-links`, `test_license_policy` đều đạt.
- PowerShell thật trên HST3, thư mục tạm riêng `C:\hst-test\fullstack-dlock-test`: selftest 22/22 PASS. Chạy hai cách: gọi `-File` trực tiếp qua ssh, và qua `remote.py hst3 ps ... -LockScript ...` đúng như lệnh ghi trong docs.
- Bản đã chép đè lên `/root/tester-hst4/desktop-lock.ps1`, chạy trên HST5 qua `remote.run_ps` (cách `console_lock_backends.py` gọi):
  - `status` trên khóa thật (chỉ đọc) trả `FREE`.
  - Trong thư mục tạm: acquire, status, BUSY, refresh, release bởi người khác (`NOT-OWNER`), release, FREE, tất cả đúng.
- Không đụng `desktop.lock` thật và `console-lock.txt`. Đã xóa thư mục thử trên HST3 và HST5, cùng tệp `C:\hst-test\ps\desktop-lock-selftest.ps1` trên HST3. Worktree `/home/wt/desktop-lock-repo` đã gỡ.

## Lưu ý
- Lệnh trên HST5 cũng chép `desktop-lock.ps1` mới vào `C:\hst-test\ps`. `console_lock.py` vẫn làm việc này ở mỗi lần gọi; bản mới tương thích với bản cũ.
- Khóa console (`hst-console-lock.ps1`) không có `refresh`: lượt chạy quá 2 giờ chỉ bị người khác thấy cảnh báo, không ai xóa.
- hst-office-ba cần biết: khóa của họ không còn tự hết hạn sau 45 phút. Họ phải `refresh` trong lúc chạy lâu, và dùng `break` khi người giữ khóa đã chết.

## Câu hỏi còn mở
- Không có.
