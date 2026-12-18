# Báo lỗi HSTO-000011: HST Office tự khởi động lại trong lần mở đầu tiên (Windows 11 25H2), không để lại dấu vết

Ngày 14/11/2026, giờ Việt Nam. Nhánh sửa: `fix/error-report-11` (commit `e4d6c952`, gốc `origin/rc/1.0.2-batch5` `cef04b6`).

## Tóm tắt (tiếng Việt)

- **Báo cáo:** báo cáo tự động sau sự cố, không có mô tả. Máy chạy 1.0.1 trên Windows 11 bản 10.0.26200 (25H2,
  bản chính thức), giao diện tiếng Việt, màn hình 100 %. Nhật ký chỉ có 3 dòng, giống hệt HSTO-000010:
  - 08:20:23: phiên đầu tiên của một hồ sơ mới bắt đầu;
  - 08:21:04 (41 giây sau): ứng dụng mở lại và ghi "phiên trước không đóng";
  - 08:21:15: người dùng bấm gửi báo cáo.

  Không có lưu khẩn cấp, danh sách khôi phục có 0 tài liệu, không có chữ ký sự cố.
- **Nguyên nhân (đã chứng minh cơ chế trên HST5, cùng bản Windows 26200, với bản 1.0.1 phát hành):**
  - Bản 1.0.1 vẫn **bật OpenCL**. Lệnh tắt OpenCL mặc định (15b5bea1) được commit lúc 22:58 ngày 11/11, sau khi bản
    1.0.1 đã build, nên chỉ có trong 1.0.2.
  - Vì vậy, lần mở đầu tiên của mỗi hồ sơ mới chạy bài tự kiểm OpenCL của LibreOffice ngay trên luồng chính, trước khi
    Start Center trả lời. Bài kiểm chạy `opencltest.exe` (tối đa 10 giây), rồi mở ẩn `cl-test.ods` và tính bằng driver
    đồ họa. Trong lúc đó cửa sổ hiện "Không phản hồi".
  - Nếu driver lỗi trong bài kiểm này, LibreOffice tự tắt OpenCL rồi kết thúc tiến trình bằng mã "khởi động lại" (81),
    và trình chạy mở lại ứng dụng ngay. Không có hộp thoại, không có sự kiện Windows, không có lưu khẩn cấp. Lần mở sau
    chỉ biết "phiên trước không đóng".
  - Đã tái hiện: cố ý gây lỗi truy cập bộ nhớ trên luồng chính trong lúc bài kiểm chạy. Kết quả: mã thoát 0x51, ứng dụng
    mở lại sau 0,3 giây, 0 sự kiện 1000/1001/1002, không có ghi chú lỗi. Nhật ký "start / not closed / start" giống
    hệt báo cáo.
  - Trên máy người dùng, 41 giây là thời gian bài kiểm chạy cho tới khi driver lỗi. Lần mở thứ hai bình thường vì OpenCL
    đã bị tắt, nên người dùng thấy câu hỏi báo lỗi và gửi ngay, không biết viết gì. HSTO-000010 (31 giây) cùng dạng.
    Đã ghi phụ lục vào báo cáo #10.
- **Phần chưa chứng minh được:** driver nào trên máy người dùng đã lỗi. Bản 1.0.1 không ghi dấu vết nào cho đường thoát
  này, và chúng tôi không có máy của người dùng. Các khả năng khác (treo rồi bị đóng, sập im lặng) đã được loại trừ hoặc
  không khớp. Xem phần "Loại trừ".
- **Sửa cho 1.0.2:**
  - Bản 1.0.2 (batch5) đã tắt OpenCL mặc định. Đã kiểm trên HST5 với bộ cài batch5: hồ sơ mới không nạp `OpenCL.dll`,
    không chạy `opencltest.exe`, không lưu kết quả kiểm.
  - Nhưng nếu UseOpenCL bị bật lại (Expert Configuration hoặc cấu hình của quản trị viên), batch5 **vẫn chạy** bài kiểm.
    Đã kiểm: FAIL.
  - Bản vá mới `hst-no-startup-opencl-test.patch` bỏ hẳn bài tự kiểm lúc khởi động. HST Sheets không bao giờ tính bằng
    OpenCL, nên bài kiểm không còn tác dụng.
  - Thêm bài kiểm hồi quy `tests/runtime/check-first-start-no-opencl.ps1` và `tests/unit/test_no_startup_opencl_test.py`.
- **Cách tạm cho người dùng:** mở lại ứng dụng là dùng được, như người dùng đã làm. Lỗi chỉ xảy ra một lần cho mỗi hồ sơ,
  vì sau đó OpenCL đã tự tắt. Không cần làm gì thêm. Cập nhật lên 1.0.2 khi có.

## Report #11 (read-only, personal data omitted)

| Field | Value |
|---|---|
| Received | 2026-11-14 08:21:18 (Asia/Saigon); client 01:21:15Z |
| Kind / app | crash / `unknown`; description empty |
| Version | 1.0.1 build 10000, engine 26.8.1.1, build ID 680 |
| OS | Windows 11 10.0.26200 x86_64, vi-VN, 100 % (96 DPI), UseSkia=true, ForceSkia=false, Python 3.13.15 |
| Log | `01:20:23Z start`, `01:21:04Z previous session ended: not closed`, `01:21:04Z start` (3 lines, fresh log) |
| Crash facts | emergency save no; recovery list 0; recovery offered no; marker "not closed"; signature none |
| Email | not read |

Access: read-only `psql` over the deploy SSH route (`docker compose exec db psql`), inside
`BEGIN TRANSACTION READ ONLY … ROLLBACK`. Only non-personal columns were selected; `contact_email` was never selected.

## Timeline

| When (Asia/Saigon) | Event |
|---|---|
| 11/11 22:58 | `15b5bea1 fix(calc): OpenCL off by default` committed, after the 1.0.1 build; not in `release/1.0.1-final` (verified with `git merge-base`) |
| 12/11 06:06 | 1.0.1 published (UseOpenCL upstream default = true) |
| 13/11 19:13:25 → 19:13:56 | HSTO-000010: same 3-line log, gap 31 s (Win11 26300, 125 %) |
| 14/11 08:20:23 | #11: first start of a new profile (OnStartApp writes marker, logs `start`) |
| 08:21:04 | restarted bin: `not closed`, `start` (gap 41 s) |
| 08:21:15 | report sent from the crash question of the second start |

## Root cause (evidence chain)

1. `desktop/source/app/app.cxx`: `Desktop::Main` fires OnStartApp (line ~1559, HST marker written) and then calls
   `CheckOpenCLCompute(xDesktop)` (~1653), on the main thread, before Execute.
2. `desktop/source/app/opencl.cxx`: with `canUseOpenCL()` (UseOpenCL true) and no matching
   `SelectedOpenCLDeviceIdentifier` (every new profile), it runs `opencltest.exe` (10 s timeout), then loads
   `cl-test.ods` hidden and computes it with OpenCL, all inside `OpenCLZone` + `OpenCLInitialZone`.
3. `vcl/source/app/svmain.cxx` (VCLExceptionSignal_impl): an access violation inside OpenCLZone runs
   `OpenCLZone::hardDisable()` (writes and flushes UseOpenCL=false), then on Windows
   `TerminateProcess(GetCurrentProcess(), EXITHELPER_NORMAL_RESTART)`. The soffice.exe loader restarts on 81.
4. Nothing else runs: no recovery dialog, no WER, no OnCloseApp. The marker stays and the restarted bin logs
   "not closed". The next start skips the test (UseOpenCL now false), so it is normal.

Measurements on HST5 (Windows 11 25H2 26200.9974, NVIDIA GT 730 / 456.71, released 1.0.1):

| Check | Result |
|---|---|
| Fresh profile, first start, module/process probe | `OpenCL.dll` + `nvopencl64.dll` loaded at +6 s, `opencltest.exe` ran, `SelectedOpenCLDeviceIdentifier = NVIDIA Corporation 456.71--26.8.1.1--…` written |
| Main-thread stack samples (cold copy) | `nvopencl64.dll`, then `sclo` reading `cl-test.ods` (libxml2 → sclo) and printer setup; window flagged hung by `IsHungAppWindow` |
| AV injected into the main thread right after `OpenCL.dll` loaded | exit **0x51**, new soffice.bin after 0.3 s, events 1000/1001/1002 = **0/0/0**, no fault note, log `start` / `not closed` / `start` (#11 exactly) |
| batch5 MSI (q261114-070752-34a5), default config | no OpenCL.dll, no opencltest.exe, no identifier (PASS) |
| batch5 MSI, profile seeded UseOpenCL=true | opencltest.exe ran, OpenCL.dll loaded, identifier written (**FAIL**) |
| Skia GPU probe | `vulkan-1.dll` / `nvoglv64.dll` never loaded in 1.0.1 or batch5 starts (raster) |

Linux: the restart-on-fault branch is `#ifdef _WIN32`. On Linux the same fault takes the normal crash path (recovery
dialog and stderr signature), so it cannot give this silent record. The patch is platform-neutral.

## Hypotheses eliminated (HST5 console session, fresh profiles, released 1.0.1; HSTO-10's matrix not repeated)

| Hypothesis | Verdict | Evidence |
|---|---|---|
| Welcome dialog: a solution link, the website link, the "Đóng" button, F1 on the welcome, F1 on the Start Center | Clean | exit 0, marker removed, 0 events |
| First launch through the desktop shortcuts (`--writer`, `--calc`, `--impress`) | Clean | Slides shows the welcome **and** the template dialog together; both close orders are clean (the template dialog ignores WM_CLOSE while the welcome is open, which is harmless) |
| Installer-launched first instance (coordinator angle a) | Not applicable | the MSI has no launch action (no LaunchApplication custom action in scp2/patches) |
| Smart App Control / Defender (angle b) | No SAC on HST5 now; with SAC on, the 1.0.1 MSI does not install at all (1603, earlier report) | a cold copy (fresh admin extract, Defender on) is slower, not killed |
| Slow first start → "Not responding" → user closes it (HSTO-9 path) | Possible but weaker | Start Center flagged hung for 1–6 s on HST5 (cold and CPU-capped). After a kill, the next start would run the OpenCL test again and hang again, but #11's second start was quick enough to send the report 11 s later |
| Silent exit(255) crash (HSTO-10 path) | Possible but no trigger found | the welcome/Start Center matrix stays clean on 26200 |
| Banner feed change | Eliminated | `banners.json` unchanged since 10/11 07:57 |

## Fix (branch `fix/error-report-11`, commit e4d6c952)

- `patches/libreoffice/hst-no-startup-opencl-test.patch` (appended to `series`): the `CheckOpenCLCompute` call in
  `Desktop::Main` is removed. Together with batch5's `isOpenCLEnabled() == false` and `UseOpenCL=false` default, no
  start-up path loads OpenCL any more.
- `tests/runtime/check-first-start-no-opencl.ps1`: seeds UseOpenCL=true in a fresh profile, starts the office, FAILs if
  `opencltest.exe` runs, a soffice.bin of that profile loads `OpenCL.dll`, or `SelectedOpenCLDeviceIdentifier` is stored.
  1.0.1 FAIL, batch5 FAIL, batch5 with `-KeepUseOpenCL` PASS, fix build: see Verification.
- `tests/unit/test_no_startup_opencl_test.py`: series entry, the call removed, no patch re-adds it, the UseOpenCL default
  stays off, and the runtime check keeps its probes.

Gates: fresh-apply (`fresh-apply2.sh`) last line 0; gla11y fresh tree 0 fatals; `tests/unit` 2043 tests OK
(11 skipped); `check-authored-lines.py` 0 failures. No .ui/.po change.

## Verification on a real build

Build `q261114-103343-e266` (Windows, `fix/error-report-11` e4d6c952, built on HST5), admin-extracted on HST5:

| Run | Result |
|---|---|
| `check-first-start-no-opencl.ps1`, profile seeded UseOpenCL=true | **PASS** (no opencltest.exe, no OpenCL.dll, no identifier). The same run FAILs on 1.0.1 and on batch5 q261114-070752-34a5 |
| same, build default (`-KeepUseOpenCL`) | PASS |
| Console first start + close + verification start (real UI, vi-VN, 100 %) | exit 0x51 (first-start restart), then 0x0; no GPU/OpenCL module, marker removed, events 0/0/0, log `start`/`exit`/`start`/`exit` |

The fix build is the last line of evidence; the 1.0.1 injection run above shows the failure it prevents.

## Recurrence prevention

- The 1.0.1 release missed a fix committed hours before publication. Release prep should diff the release branch
  against fixes marked as release blockers (the OpenCL fix was labelled "RC1 blocker" in the real-Windows acceptance
  report).
- The 1.0.2 diagnostics already in batch5 (fault note, hang events, heartbeat) would still not see this exit, because
  `TerminateProcess(81)` skips every handler. Worth doing later: when the previous session's marker is followed by a
  restart within seconds (exit 81), say "restarted by the office" in the report.

## Draft reply to the user (not sent)

> Chào anh/chị,
>
> Cảm ơn anh/chị đã gửi báo lỗi HSTO-000011. Chúng tôi đã tìm ra nguyên nhân: ở lần mở đầu tiên, HST Office 1.0.1
> chạy một bài tự kiểm tra khả năng tính toán bằng card đồ họa. Trên một số máy, driver đồ họa bị lỗi trong bài kiểm
> này, nên ứng dụng tự tắt và mở lại. Dữ liệu của anh/chị không bị ảnh hưởng. Ứng dụng đã tự tắt tính năng này, nên lỗi
> sẽ không lặp lại trên máy anh/chị.
>
> Ở bản 1.0.2 sắp phát hành, bài kiểm tra này được bỏ hẳn. Nếu ứng dụng vẫn tự đóng trong lúc dùng, mong anh/chị gửi lại
> báo lỗi kèm vài dòng mô tả việc đang làm.
>
> Trân trọng,
> HASON TECH

## Unresolved questions

1. Which GPU/driver the user has: 1.0.1 does not record it. Should the 1.0.2 report include the GPU name and driver
   version (non-personal), as it already does for Skia?
2. The OpenCL self-test is also gone on Linux and macOS with this patch. That is intended (Sheets never uses OpenCL),
   but please confirm it is acceptable.
3. Process incident: at 10:55 my last console smoke run on HST5 (about 80 s, own profile under C:\hst-test\hsto11)
   started while the banner-always agent held `C:\hst-test\console-lock.txt`. My runner did not stop on "BUSY". I did
   not touch their lock or their processes, but their console run at that time may have seen extra windows and should
   be re-checked.
