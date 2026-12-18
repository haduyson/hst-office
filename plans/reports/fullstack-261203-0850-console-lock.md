# Khóa console chung cho HST3/HST5

Status: DONE_WITH_CONCERNS
Summary: Đã thêm `tests/realwin/console_lock.py` (acquire/run/release/status) cùng script phía Windows, 14 bài kiểm tự động chạy trên máy mô phỏng cục bộ, và quy ước trong `docs/CI.md`. Lượt chạy thật trên HST3 đã qua khóa này: chờ tới khi khóa rảnh, chạy lệnh, nhả khóa. Nhánh `chore/test-console-lock` (0190abce, gốc `origin/main` 82c66718) đã đẩy lên origin, chưa gộp; worktree đã xóa.

## Tệp thay đổi
- `tests/realwin/console_lock.py` (194 dòng): giao diện dòng lệnh, kiểm tra máy và tên tác tử, xử lý tín hiệu, `run`.
- `tests/realwin/console_lock_session.py` (127 dòng): lấy và nhả khóa của một máy cho một tác tử, cảnh báo khóa cũ.
- `tests/realwin/console_lock_backends.py` (115 dòng): `RemoteBackend` gọi qua `remote.py`; `SimulatedBackend` dùng tệp cục bộ (bật bằng `HST_CONSOLE_LOCK_SIMULATE=DIR`).
- `tests/realwin/hst-console-lock.ps1` (68 dòng): tạo `C:\hst-test\console-lock.txt` nguyên tử bằng `CreateNew`, không bao giờ ghi đè. Nội dung khóa giữ định dạng `<tên> <thời điểm>` như các bản `console-lock.ps1` cũ, nên hai bên đọc được khóa của nhau.
- `tests/unit/test_console_lock.py` (188 dòng, 14 bài kiểm).
- `docs/CI.md`: thêm mục "Máy thử giao diện HST3, HST5: khoá console" (cách dùng và quy ước).

## Hành vi
- Chỉ nhận `hst3`/`hst5`; với `hst1`/`hst4` script từ chối và thoát mã 2.
- Thời gian chờ viết dạng `30m` (mặc định), `90s`, `1h`; `0` nghĩa là thử đúng một lần. Hết thời gian chờ mà chưa có khóa thì thoát mã 4 và không chạy gì.
- Trên HST5, sau khóa console script lấy thêm khóa desktop của hst-office-ba (`HST_DESKTOP_LOCK_PS1`, mặc định `/root/tester-hst4/desktop-lock.ps1`). Nếu khóa desktop đang bận, script trả lại khóa console rồi thử lại sau.
- `run` luôn nhả khóa khi lệnh thành công, lỗi, không khởi động được, hoặc khi nhận SIGINT/SIGTERM/SIGHUP (tín hiệu được chuyển cho lệnh con). Mã thoát là mã của lệnh, hoặc 128 + số tín hiệu.
- Nếu một lệnh gọi khóa trả lời lạ (ví dụ mất kết nối SSH), script coi như chưa có khóa và thử nhả khóa của chính mình. Việc này an toàn vì script chỉ xóa khóa mang đúng tên mình.
- `release` với tên người khác bị từ chối (mã 5) và không đụng tới khóa. Khóa giữ quá 2 giờ chỉ bị cảnh báo, không bị xóa.
- `status` cho biết ai giữ khóa, từ lúc nào, đã bao nhiêu phút; trên HST5 kèm cả trạng thái khóa desktop.

## Kiểm thử
- Unit (mô phỏng, không cần máy thật): 14/14 đạt. Các trường hợp: khóa trùng bị từ chối (cả khi trùng tên), hết chờ thì mã 4 và không chạy gì, người chờ nhận được khóa khi khóa rảnh, nhả khóa khi lệnh lỗi hoặc không khởi động được, SIGTERM khi đang chạy và khi đang chờ, HST5 cần thêm khóa desktop, khóa desktop cũ của người khác không bị thay, `release` không đụng khóa người khác, khóa quá 2 giờ chỉ bị cảnh báo, máy không truy cập được, tham số sai.
- `scripts/check-authored-lines.py`: đạt. `scripts/check-doc-links.py`: đạt. `tests/unit/test_license_policy.py`: đạt.
- Chạy thật:
  - `status` hst3/hst5 trả đúng người giữ.
  - `acquire hst5 ... 0` khi khóa bận: mã 4, khóa giữ nguyên. `release hst5` với tên khác: mã 5, khóa giữ nguyên.
  - `run hst3 fullstack-console-lock 60m -- remote.py hst3 ui 'cmd /c ver > C:\hst-test\console-lock-smoke.txt'`: chờ 08:51–09:11 trong lúc `fullstack-start-center-scene` giữ khóa. Lấy được khóa lúc 09:11, lệnh trả `EXIT=0`, rc=0, sau đó `status hst3` báo FREE.

## Concerns
- `desktop-lock.ps1` của hst-office-ba nằm ngoài repo và tự xóa khóa desktop cũ hơn 45 phút ngay trong `acquire`. Để không gián tiếp xóa khóa của người khác, script của mình không gọi `acquire` khi khóa desktop của người khác đã quá 40 phút, chỉ chờ. Ngưỡng 40 phút tính theo đồng hồ máy dev; hiện đồng hồ HST5 khớp với máy dev.
- Khi `desktop-lock.ps1` báo bận, nó để lại tệp `waiting-<tên>` (cơ chế nhường lượt của dự án kia). Nếu tác tử của mình bỏ cuộc vì hết chờ, tệp này có thể khiến bên kia nhường lượt thêm tối đa 10 phút. Không xóa được vì script đó không có lệnh xóa tệp chờ.
- Các bản `console-lock.ps1` cũ trong scratchpad của tác tử khác vẫn tự xóa khóa quá 2 giờ. Cần chuyển các tác tử đó sang `console_lock.py`. Hai bên dùng tên tệp khác nhau trên máy (`hst-console-lock.ps1` so với `console-lock.ps1`) nên không ghi đè lẫn nhau.
- Tệp `C:\hst-test\console-lock-smoke.txt` của lượt chạy thật vẫn còn trên HST3 (vô hại).

## Câu hỏi còn mở
- Có cần đưa `desktop-lock.ps1` vào repo, hoặc thống nhất với dự án hst-office-ba bỏ việc tự xóa khóa sau 45 phút không?
