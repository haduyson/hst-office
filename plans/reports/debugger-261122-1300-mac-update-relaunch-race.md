# Chẩn đoán: cập nhật 1.0.2 → 1.0.3 trên macOS mở lại bản cũ, treo khi mở tệp

Đầu vào: `bug-261122-1257-mac-update-103-hang.md`, `bug-261122-1257-mac-sample-soffice.txt`.
Mã đã đọc: `extensions/hst-vietnamese-tools/python/hst_office/update_helper_scripts.py` (RUN), `update_helper_scripts_mac.py` (MAC_SWAP, MAC_INSTALL), `update_launch.py`; upstream `desktop/source/app/app.cxx`, `svx/source/unodraw/recoveryui.cxx`, `sal/osl/unx/signal.cxx`, `vcl/source/app/salinst.cxx`.
Chỉ chẩn đoán, chưa sửa gì.

## Kết luận

1. **Lúc 12:55:07, tiến trình 1.0.2 được mở qua LaunchServices.** Thủ phạm gần như chắc chắn là người dùng: bấm icon Dock, bấm đúp một tệp hoặc mở từ Spotlight. Không phải code của HST Office.
   - Sample ghi `Parent Process: ??? [1]` (launchd) và `Launch Time 12:55:06.794`. Đây là dấu hiệu của một lần mở qua LaunchServices.
   - Không phải cơ chế restart của soffice. `restartOnMac()` (app.cxx:1099) dùng `execv` nên PID giữ nguyên. Ở đây PID mới là 91267, còn PID cũ 86945 đã thoát lúc 12:55:00.
   - Không phải helper. Helper chỉ có một lệnh `open`, ở bước `relaunch` lúc 12:55:21, và log ghi đúng một lần.
   - Không phải LaunchAgent hay login item: trong `extensions`, `patches`, `build-config`, `scripts` và `branding` không có cái nào.
   - Chưa có bằng chứng trực tiếp ai đã bấm. Cách xác nhận nằm ở mục "Xác nhận còn thiếu".
2. **Vì sao người dùng thấy lâu, và vì sao họ bấm mở lại:** theo thiết kế, helper để app tắt khoảng 22 giây mà không hiện gì.
   - 12:54:59 → 12:55:10: kiểm SHA của dmg, mount, `codesign --verify --deep` và `spctl` trên app trong dmg.
   - 12:55:10 → 12:55:20: `ditto` cả bundle sang `.hst-new`, rồi `codesign --deep` và `spctl` lần nữa.
   - Suốt quãng đó không có cửa sổ, thông báo hay tiến độ nào, nên người dùng tưởng app chưa bật và bấm mở lại.
   - Bản 1.0.2 vừa được bấm mở cũng khởi động chậm, vì đĩa đang bận `ditto` và `codesign` đọc toàn bộ bundle.
   - Lệnh `open "$SOFFICE"` lúc 12:55:21 chỉ kích hoạt instance 1.0.2 đang chạy, vì cùng bundle id. Vì vậy **không có 1.0.3 nào được khởi động**.
3. **Swap chạy ngay dưới chân tiến trình đang chạy.** `MAC_SWAP.swap()` không kiểm tra còn tiến trình nào dùng bundle hay không.
   - Lúc 12:55:20, bundle cũ bị `mv` thành `.hst-old`, rồi `rm -rf`.
   - Sau đó tiến trình 1.0.2 dlopen thư viện theo đường dẫn `/Applications/HST Office.app/...`, giờ là tệp của 1.0.3. Nó nạp **bản `libmergedlo.dylib` thứ hai**. Sample cho thấy 2 image khác UUID: `1C3FB6A2…` tại 0x10966c000 (1.0.2) và `413D6BF8…` tại 0x3818fc000 (1.0.3).
   - Khi mở tệp, code 1.0.2 đọc cấu hình filter của 1.0.3 và ném `CorruptedFilterConfigurationException`. Không ai bắt ngoại lệ đó, nên tiến trình gọi `std::terminate`, rồi `abort`, sinh SIGABRT.
4. **Vì sao treo 100% CPU ở recovery UI:**
   - Trình xử lý signal của sal chặn mọi signal trong lúc chạy (`sigfillset(&act.sa_mask)`, signal.cxx:182). Trong handler, `Desktop::Exception` gọi `impl_callRecoveryUI` (app.cxx:1225).
   - Service `com.sun.star.comp.svx.RecoveryUI` được tạo từ **bản libmergedlo thứ hai** (sample: `dispatchWithReturnValue` ở 0x38308334c).
   - `dispatchWithReturnValue` vào `SolarMutexGuard` (recoveryui.cxx:140). Lệnh này đọc `ImplSVData` của bản thứ hai. Bản đó chưa bao giờ khởi tạo VCL, nên `mpDefInst` là null.
   - `SalInstance::GetYieldMutex()` (salinst.cxx:42, `return m_pYieldMutex.get()`) đọc qua `this` = null và gây SIGSEGV ngay lệnh đầu tiên. SIGSEGV đang bị chặn, nên macOS không giao signal mà chạy lại đúng lệnh đó, mãi mãi.
   - Kết quả khớp sample: 1918/1918 mẫu đứng ở `GetYieldMutex() + 0`, CPU 100%. Nguyên nhân là lỗi truy cập bộ nhớ lặp vô hạn, không phải deadlock trên mutex.

## Đề xuất sửa (đưa vào 1.0.4)

Lưu ý quan trọng: helper do **bản đang chạy** sinh ra.
- Lần cập nhật 1.0.2 → 1.0.3 dùng helper của 1.0.2. Lần 1.0.3 → 1.0.4 dùng helper của 1.0.3, cũng có lỗi này.
- Bản sửa ở helper chỉ có hiệu lực từ lần cập nhật 1.0.4 → bản sau.
- Với người dùng 1.0.2 và 1.0.3 hiện tại, chỉ giảm rủi ro được bằng hướng dẫn: "sau khi bấm Cập nhật, chờ khoảng 30 giây, đừng mở lại app; nếu treo thì Force Quit rồi mở lại".

### A. Helper (update_helper_scripts_mac.py, update_helper_scripts.py)
1. **Staging và kiểm chữ ký trước khi đóng app.** Mount dmg, `codesign`, `spctl` và `ditto` sang `.hst-new` ngay khi app còn mở. Sau khi app thoát, chỉ còn bước `mv` và `open`, khoảng 1 giây.
   - Cách này bỏ được quãng 22 giây trống, cũng là nguyên nhân gốc khiến người dùng bấm mở lại.
   - Với đường cần quyền admin, có thể kiểm chữ ký trước, và để root kiểm lại khi swap.
2. **Chặn swap khi còn instance chạy từ bundle.** Ngay trước `Moving old app aside`, tìm tiến trình có executable nằm trong `$SOFFICE/` (`pgrep -x soffice`, sau đó `ps -o comm= -p` khớp tiền tố đường dẫn).
   - Nếu có: chờ tối đa khoảng 60 giây. Hết thời gian thì huỷ swap, xoá `.hst-new`, `record_failure busy` và gửi thông báo.
3. **Khoá cập nhật.** Office ghi `update/updating.lock` (gồm PID helper và thời điểm) trước khi spawn helper. Helper xoá khoá ở `finish`.
4. **Báo cho người dùng khi app đóng.** `notify 'Đang cài bản cập nhật HST Office. Ứng dụng sẽ tự mở lại, vui lòng chờ.'`
5. **Relaunch.** Trước `open`, nếu còn instance cũ (do chạy đua) thì không kích hoạt nó. Thay vào đó gửi thông báo yêu cầu thoát app rồi mở lại.

### B. Khi app khởi động (job khởi động Python, chạy sớm)
6. Nếu `updating.lock` còn và PID helper còn sống: hiện "Đang cập nhật…" rồi thoát app.
7. **Tự kiểm tra lệch phiên bản.** Đọc `CFBundleShortVersionString` của bundle trên đĩa và so với phiên bản đang chạy. Nếu khác nhau thì báo người dùng và tự mở lại (`open -n` sau khi thoát).

### C. Chống treo ở recovery UI (patch desktop/vcl)
8. Trước khi gọi `impl_callRecoveryUI` trong `Desktop::Exception`, bật hẹn giờ (thread watchdog sẵn có hoặc một thread riêng) gọi `_exit(EXITHELPER_CRASH)` sau khoảng 60 giây nếu recovery chưa xong. Một thread khác vẫn kết thúc được tiến trình dù luồng chính đang lặp lỗi.
9. Bỏ chặn SIGSEGV, SIGBUS và SIGILL (`pthread_sigmask`) trước khi vào recovery UI. Khi đó lỗi lồng nhau sẽ làm tiến trình chết hẳn, thay vì lặp vô hạn.
10. Bỏ qua recovery UI nếu thấy bundle lệch phiên bản (như mục 7): khi đó dữ liệu khôi phục không đáng tin.

Kiểm thử đề xuất:
- Mở rộng `tests/unit/test_update_helper_mac.py`, cho một tiến trình giả chạy từ `$SOFFICE` trong lúc swap, và kỳ vọng `Swap refused`.
- Trên Mac thử: tái hiện bằng cách mở app trong quãng staging. Sau khi sửa, kỳ vọng thời gian từ lúc app đóng đến lúc mở lại dưới 5 giây.

## Xác nhận còn thiếu
- Ai đã mở app lúc 12:55:07. Trên Mac, chạy:
  `log show --start '2026-11-22 12:55:04' --end '2026-11-22 12:55:09' --info --predicate 'process == "Dock" OR process == "Finder" OR subsystem == "com.apple.launchservices"'`
  Nếu thấy Dock hoặc Finder gửi yêu cầu mở, kết luận 1 được xác nhận.
- Kết luận 4 suy từ mã nguồn và sample, chưa chạy lại trên máy thật.

## Câu hỏi chưa giải quyết
- Lúc đó anh/chị có bấm icon HST Office hoặc mở tệp không?
- Có đưa mục C (patch C++ cho recovery UI) vào 1.0.4, hay chỉ làm A và B?
