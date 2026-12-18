# Lỗi: cập nhật 1.0.2 → 1.0.3 trên macOS, app mở lại chạy lẫn bản cũ/mới rồi treo khi mở tệp

Máy: Mac của anh Sơn, macOS 14.6.1 arm64, vi-VN. Thời điểm: 2026-11-22, khoảng 12:54–12:58 (+07).

## Triệu chứng người dùng thấy
- Bấm cập nhật trong app 1.0.2. App tắt, rất lâu sau mới thấy mở lại.
- Mở một tệp thì app đứng hẳn (cửa sổ không phản hồi).

## Bằng chứng
1. `~/Library/Caches/HSTOffice/update/update.log`: updater chạy đúng và thành công.
   ```
   12:54:59 Waiting for process 86945
   12:55:00 Process exited
   12:55:10 Staging app beside destination
   12:55:20 Moving old app aside
   12:55:20 Moving staged app into place
   12:55:20 Removing old app after successful swap
   12:55:21 Installer exited with code 0
   12:55:21 Relaunching HST Office
   ```
2. `hst-office/hst-office.log`: một tiến trình **1.0.2** đã khởi động lúc 05:55:07Z (12:55:07 giờ VN), tức **trước khi swap** (12:55:20) và trước lệnh relaunch (12:55:21):
   ```
   2026-11-22T05:54:59Z INFO session: exit
   2026-11-22T05:55:07Z INFO session: start 1.0.2 build 10000; ...
   ```
   `session.json` của PID 91267 cũng ghi `"version": "1.0.2"`. Bundle trên đĩa lúc này là 1.0.3 (CFBundleShortVersionString=1.0.3).
3. Tiến trình đang treo là PID 91267, chạy 100% CPU liên tục. `lsof` cho thấy `txt` của nó trỏ vào `/Applications/HST Office.app.hst-old/...` (soffice, LibreOfficePython). Thư mục .hst-old đã bị `rm -rf` sau swap. Các thư viện nạp muộn thì lấy từ bundle 1.0.3 mới. Kết quả là `libmergedlo.dylib` bị nạp **hai lần**:
   ```
   objc[91267]: Class QSMenuExecute is implemented in both .../libmergedlo.dylib (0x10d904858) and .../libmergedlo.dylib (0x385b148d8)
   (tương tự với QSCommandMenuItem, RecentMenuDelegate)
   ```
4. Khi mở tệp thì crash (`last-session.err` của chính PID 91267):
   ```
   libc++abi: terminating due to uncaught exception of type com::sun::star::document::CorruptedFilterConfigurationException
   Fatal exception: Signal 11
   ```
   Cấu hình filter (xcd/registry của 1.0.3) không khớp với code 1.0.2 đang chạy.
5. Sau crash thì treo. `sample 91267` cho thấy luồng chính kẹt trong recovery UI của trình xử lý signal, toàn bộ 1918/1918 mẫu:
   ```
   NSApplication _handleEvent → objc_exception_rethrow → std::terminate → abort → _sigtramp
   → VCLExceptionSignal_impl → desktop::Desktop::Exception → impl_callRecoveryUI
   → RecoveryUI::dispatchWithReturnValue → SalInstance::GetYieldMutex()   (libmergedlo bản thứ hai, 0x383dee020)
   ```
   Recovery UI được gọi ngay trong signal handler sau abort, rồi quay vòng (hoặc deadlock) ở GetYieldMutex, nên không bao giờ thoát được.
6. Lệnh `open '/Applications/HST Office.app'` của updater lúc 12:55:21 chỉ kích hoạt lại instance 1.0.2 đang chạy (cùng bundle id), nên **không có tiến trình 1.0.3 nào được khởi động**.

## Nguyên nhân (suy ra từ bằng chứng trên)
Có một thứ đã mở lại HST Office 1.0.2 khoảng 7 giây sau khi tiến trình cũ thoát, trong lúc updater còn đang verify/staging. Swap sau đó dời rồi xoá bundle ngay dưới chân tiến trình đang chạy, và tiến trình này nạp lẫn code của hai phiên bản.

Chưa xác định được thứ gì đã mở lại app lúc 12:55:07. Các khả năng:
- cơ chế restart của chính soffice (thoát với mã restart, ví dụ tự khởi động lại sau "update → restart");
- macOS mở lại app (Resume / Dock / người dùng bấm icon vì tưởng app chưa bật);
- một launcher hoặc tiến trình con khác của HST Office.

Cũng nên kiểm tra luôn: vì sao người dùng thấy "mãi lâu sau mới bật lại", trong khi updater relaunch ngay lúc 12:55:21.

## Đề xuất hướng sửa (để session office quyết định)
- Updater: trước bước "Moving old app aside", kiểm tra lại không có tiến trình nào chạy từ `$SOFFICE` (pgrep theo đường dẫn bundle hoặc bundle id). Nếu có thì chờ hoặc từ chối swap, không swap dưới chân nó. Sau swap, nếu còn instance cũ thì phải kết thúc nó trước khi `open` app mới.
- Chặn khởi động app trong lúc update đang chạy, ví dụ bằng file lock trong `Caches/HSTOffice/update`, để launcher thoát kèm thông báo "đang cập nhật".
- Khi khởi động: phát hiện executable đang chạy từ đường dẫn `.hst-old` hoặc phiên bản lệch với bundle thì tự restart.
- Recovery UI trong signal handler không được treo vô hạn (cần timeout hoặc fallback thoát hẳn).

## Trạng thái trên máy người dùng
- PID 91267 (1.0.2 lai) vẫn đang treo, chưa kill, để session office có thể yêu cầu thêm dữ liệu nếu cần.
- Có full sample stack (sample.txt) trên Mac nếu cần.
- Cách khắc phục tạm cho người dùng: Force Quit rồi mở lại HST Office. Bundle trên đĩa đã là 1.0.3 hoàn chỉnh.
