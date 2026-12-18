# Sửa lỗi cập nhật macOS (mở lại bản cũ giữa chừng) và treo ở recovery UI — 1.0.4

Nhánh `fix/mac-update-race-1.0.4` (từ origin/main 55be0a23, HEAD 5de574fa), đã push, chưa merge main. Worktree đã xoá. Đầu vào: `debugger-261122-1300-mac-update-relaunch-race.md`.

## Kết quả chính

- **Đã kiểm thật trên macOS (runner GitHub, macOS 15.8 arm64, `macos-update-e2e-probe.yml`)** với mã trợ giúp của nhánh, cập nhật 1.0.2 → 1.0.3 thật:
  - Cập nhật thường: HST Office **vẫn mở** (hộp "Đang chuẩn bị bản cập nhật…") trong ~47 giây kiểm chữ ký và chép app; sau khi đóng, đổi bundle và mở lại **trong ~2 giây** (07:20:27 thoát → 07:20:29 "Relaunching"). Trước đây quãng trống là 22–47 giây.
  - Mở lại app ngay khi bản cũ vừa đóng (giả lập bấm Dock): trợ giúp thấy tiến trình chạy từ bundle (`ps -axww -o comm=` hoạt động thật trên macOS), chờ 60 giây rồi **từ chối swap**, giữ nguyên bundle 1.0.2, ghi `busy (75)`, không `open` (run 44995891190, bản trước khi thêm bước chờ). Với bước chờ, lần mở lại rơi sau swap, nên trợ giúp không `open` lại mà gửi thông báo (run 44997022006).
- Patch C++ build qua hàng đợi: Linux (q261122-134508-ddbd, `desktop`, rc 0), Windows (q261122-134511-dbcb, `desktop`, rc 0); macOS arm64 build trọn trong Desktop macOS run 44995156860 (dmg đã upload). Watchdog và bỏ chặn signal được thử riêng bằng chương trình nhỏ trên Linux: SIGSEGV sau khi gọi hàm thì tiến trình chết ngay (dù trước đó mọi signal bị chặn và có handler), vòng quay CPU kết thúc sau đúng 60 giây với mã 77.
- Unit test: 430 test liên quan (update, mac move/location, component, Jobs.xcu, patch) đều qua; shellcheck (qua test) qua.

## A. Trợ giúp macOS

Tệp: `update_helper_scripts_mac.py`, `update_helper_scripts.py`, `update_helper_cmd.py`, `update_install.py`, `update_launch.py`, mới `update_helper_ready.py`.

1. **Chuẩn bị trước khi đóng app.** `prepare_update` (chạy trước vòng chờ PID): kiểm SHA256, gắn dmg, `codesign`/Team ID/`spctl`; người dùng ghi được chỗ cài thì `--stage` (ditto sang `.hst-new`, kiểm lại, bỏ quarantine). Trợ giúp ghi `update-ready` (`<pid> <mã> <lỗi>`); office (`update_helper_ready.wait_with_dialog`) hiện hộp tiến độ có Hủy và **chỉ gọi quit khi có dấu sẵn sàng**. Kiểm lỗi: office vẫn mở, báo ngay (`err_verify`/`err_readonly`/`err_prepare`, có Tải về), trợ giúp bị dừng, không ghi bản ghi lỗi. Sau khi thoát chỉ còn `--commit` (mv, mv, rm) rồi `open`.
   - Đường cần quyền admin: kiểm trước (SHA, dmg, chữ ký, Gatekeeper) khi office còn mở; root vẫn chạy `--swap` = stage + commit, tự kiểm lại. Cơ chế băm SHA của script (`admin_command`) giữ nguyên.
   - Bản lý do phải đợi dấu sẵn sàng: lần chạy thật đầu tiên cho thấy office thoát trong 1 giây còn phần chuẩn bị vẫn mất 45 giây, nên chỉ "chạy trước" thì quãng trống không đổi.
2. **Chặn swap khi còn tiến trình từ bundle**: `wait_until_free` trong `commit` (cả đường root) chờ tối đa 60 giây; hết hạn thì thoát 75, bẫy `recover_swap` xóa `.hst-new`, `install_update` đặt `FAIL=busy`, notify; `update_outcome` có mã mới `busy` (vi/en). Đường root: nhận `(75)` trong lỗi osascript.
3. **Khóa `updating.lock`**: office ghi trước khi spawn (helper 0), ghi lại PID helper ngay sau spawn (`on_started`); xóa nếu office không đóng. Trợ giúp xóa trong `finish` **trước** khi mở lại (Linux/macOS sh, Windows PowerShell).
4. **Thông báo khi app đóng**: tiến trình con `watch_exit` gửi "Đang cài bản cập nhật HST Office. Ứng dụng sẽ tự mở lại, vui lòng chờ." ngay khi PID office thoát.
5. **Relaunch**: nếu đã có HST Office chạy từ bundle thì không `open` (chỉ đưa nó lên trước); cài thành công thì báo "Đã cài bản cập nhật… nếu cửa sổ đang mở được mở trong lúc cập nhật, hãy thoát rồi mở lại". Câu chữ trung tính vì tiến trình đó có thể là bản cũ (mở trước swap) hoặc bản mới (mở sau swap); `ps` không phân biệt được.
- Thêm: bản `.hst-new` sót lại (Hủy giữa lúc chép) được xóa ở lần sau thay vì chặn cập nhật mãi.
- Văn bản thông báo: 5 câu `helper_*` vi/en trong `update_texts.py`, office truyền vào script theo ngôn ngữ giao diện (`texts(ctx)`, mặc định theo ngôn ngữ hệ điều hành); `mac_notices` kiểm không có `"`, `\`, ký tự điều khiển.

## B. Khi app khởi động — `update_guard.py` (job mới `UpdateGuardJob`, `OnStartApp`)

- Khóa còn và PID helper còn sống (hoặc khóa chưa có helper, dưới 2 phút): báo "HST Office đang cài bản cập nhật…" rồi `quit_office`. macOS dùng thông báo hệ thống thay vì hộp thoại để việc thoát không chờ người dùng bấm (trợ giúp chỉ chờ 60 giây). Khóa của helper đã chết, khóa cũ hơn 45 phút, hoặc hỏng: xóa. Windows kiểm PID bằng `OpenProcess`/`GetExitCodeProcess` (không dùng `os.kill`, vì trên Windows lệnh đó giết tiến trình).
- macOS lệch phiên bản: `CFBundleShortVersionString` trên đĩa khác lõi của `release.json`, hoặc đường dẫn tệp chạy (`proc_pidpath`) chứa `.app.hst-old/` → báo, chạy `mac_move_script --reopen` (chờ PID thoát rồi `open`), rồi quit. Không lặp lại trong 10 phút cho cùng cặp phiên bản (chống vòng mở lại).

## C. Patch C++ `patches/libreoffice/hst-crash-recovery-ui-watchdog.patch` (cuối `series`, chỉ `desktop/source/app/app.cxx`)

- POSIX (`#if !defined _WIN32 && !defined EMSCRIPTEN`): trước `impl_callRecoveryUI`, đặt SIGSEGV/SIGBUS/SIGILL/SIGFPE về `SIG_DFL` rồi `pthread_sigmask(SIG_UNBLOCK)`. Chỉ bỏ chặn là chưa đủ: lỗi lồng nhau sẽ vào lại handler của sal, `VCLExceptionSignal_impl` thấy `bIn` và trả về, lệnh lỗi lại chạy lại mãi.
- Mọi nền tảng: thread watchdog `_exit(EXITHELPER_FATAL_ERROR)` khi **60 giây liên tục một lõi CPU bận** (vòng lặp), hoặc sau 10 phút trong mọi trường hợp. **Lệch so với yêu cầu "hẹn giờ ~60 giây"**: hộp lưu khẩn cấp chờ người dùng thì nhàn rỗi, nên một hẹn giờ 60 giây cứng sẽ cắt ngang người đang đọc hộp thoại. Upstream không có `EXITHELPER_CRASH`, nên dùng `EXITHELPER_FATAL_ERROR` (77, launcher không khởi động lại).
- macOS: bỏ qua recovery khi Info.plist của bundle khởi động (`_NSGetExecutablePath`) ghi phiên bản khác `HST_VERSION` hoặc đã mất. Đọc bằng POSIX `open`/`read`, không cần CoreFoundation. Windows/Linux không làm: Windows không thay được tệp đang chạy (MSI/Restart Manager); Linux không có tệp phiên bản cạnh chương trình để so, và khóa cập nhật đã chặn việc mở office trong lúc cài.
- Test nội dung: `test_crash_recovery_ui_watchdog.py`. `test_crash_handler_bounded_flush.py` được sửa để chấp nhận patch này chạm `app.cxx` sau patch bounded flush.

## Windows và Linux

- Áp dụng: khóa cập nhật cùng job kiểm khóa lúc khởi động (cả 3 nền tảng), xóa khóa trong trợ giúp PowerShell và sh. `elevate_and_quit` ghi PID helper đã nâng quyền.
- Không áp dụng: (1) chuẩn bị trước và đợi dấu sẵn sàng, vì Linux có `pkexec`/hộp mật khẩu làm phản hồi, và trợ giúp Windows đã nâng quyền trước khi đóng; (2) chặn swap khi bận, vì Linux dùng apt/dnf/rpm và Windows dùng MSI, không có bước đổi bundle; khóa và job kiểm khóa đã phủ trường hợp mở lại giữa chừng.

## Kiểm thử

- Mới: `test_update_helper_mac_race.py` (11 test, tiến trình giả là bản sao `sleep` chạy từ `$SOFFICE`; `ps` stub đọc `/proc/*/exe`): staging xảy ra trước khi thoát, có dấu sẵn sàng, đổi sau "Process exited"; "Swap refused" sau 60 lần chờ, mã 75, bản ghi `busy`; chờ rồi đổi khi tiến trình thoát; Hủy xóa `.hst-new`; kiểm lỗi được đánh dấu trước khi thoát; khóa xóa trước `open`; relaunch không `open` khi có tiến trình; ngôn ngữ thông báo. `test_update_guard.py` (18), `test_update_helper_ready.py` (4), thêm test vào `test_update_helper_mac_checks.py` (root từ chối swap, `(75)`), `test_update_launch*.py`, `test_update_install*.py`.
- Toàn bộ `tests/unit` trên HEAD cuối (3189 test): chỉ `test_pdf_open.test_the_hold_refuses_termination` lỗi khi chạy cả bộ, qua khi chạy riêng, không liên quan đến thay đổi này.
- CI: `macos-update-e2e-probe.yml` thêm kịch bản `branch-code-update`, `branch-code-race`, `branch-dmg-race` và input `branch_run`; `update-e2e-probe.py --race` mở app ngay khi office thoát.

## Tuân thủ quyết định chốt phạm vi 1.0.4 (14:24)

- Đã huỷ Desktop macOS full run 44998097070 ngay khi nhận tin (trước đó đã huỷ run 44995156860 sau khi bản arm64 build xong). Không còn build gói nào đang chạy. Kịch bản `branch-dmg-race` cùng input `branch_run` (commit 5de574fa) cần một dmg của nhánh, nên chưa chạy; S0 có thể dùng sau khi build rc/1.0.4.
- Hai bản build qua hàng đợi chỉ biên dịch module `desktop` (`--modules desktop --no-package`). Không có CppunitTest nào chạy được đường crash handler.
- Phần thêm ngoài danh sách A/B/C, để S0 quyết định giữ hay bỏ:
  - hộp "đang chuẩn bị" cùng dấu `update-ready`, cần để A.1 đạt mục tiêu "sau khi thoát chỉ còn mv rồi open" (lần chạy thật đầu tiên cho thấy thiếu nó thì không đạt);
  - xoá `.hst-new` sót lại;
  - các thay đổi CI probe macOS (chỉ là công cụ kiểm thử).

## Còn mở / rủi ro

- Khe rất nhỏ giữa lần kiểm `ps` cuối và `mv`: một bản cũ được exec đúng lúc đó vẫn bị đổi bundle dưới chân. Từ 1.0.4, job khởi động (khóa và `.hst-old`) cùng patch C++ xử lý phần còn lại.
- Bản sửa trợ giúp chỉ có hiệu lực khi cập nhật **từ 1.0.4** trở đi (helper do bản đang chạy sinh ra).
- Thông báo `osascript display notification` có thể bị macOS chặn nếu người dùng tắt thông báo của Script Editor.
