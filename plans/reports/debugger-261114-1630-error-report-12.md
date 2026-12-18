# Báo lỗi HSTO-000012: HST Office "bị đơ" hai lần liên tiếp rồi bị đóng cưỡng bức (Windows 11 26300, 110 %)

Ngày 14/11/2026, giờ Việt Nam. Nhánh: `fix/error-report-12` (commit `a5e5ffed`, gốc `origin/rc/1.0.2-batch5` `4846cf97`).

## Tóm tắt (tiếng Việt)

- **Báo cáo:** 1.0.1 (build 10000, engine 26.8.1.1), Windows 11 10.0.26300, vi-VN, màn hình 110 % (106 DPI), Skia bật.
  Người dùng viết "Bị đơ". Có hai phiên liên tiếp không đóng. Không có lưu khẩn cấp. Danh sách khôi phục có 0 tài liệu.
  Không có chữ ký sự cố. Ứng dụng ghi là "unknown".
- **Kết luận đã chứng minh:** đây là một office **bị treo rồi bị đóng cưỡng bức** (Task Manager, khởi động lại máy, hoặc
  Windows đóng cửa sổ "Not responding"). Đây không phải một lần sập mà office tự xử lý. Trên HST4 em đã đo: khi office
  1.0.1 tự xử lý một lần sập lúc đóng, Windows luôn ghi sự kiện Application Error 1000, và bộ đọc 1.0.1 lấy được chữ ký từ
  sự kiện đó. Báo cáo #12 không có chữ ký nào.
- **Nguyên nhân dẫn đầu (trùng lỗi đã biết):** trình xử lý sập bị treo khi office đang đóng. Lỗi này đang được sửa trên
  `fix/close-autosave-crash` (chưa merge). Chuỗi bị treo: `Desktop::Exception` → `FlushConfiguration` → configmgr chờ
  luồng ghi, trong khi luồng ghi chờ khóa mà luồng chính (luồng vừa sập) còn giữ. Đã tái hiện trên HST4 với bản 1.0.1 và
  **cài đặt lưu mặc định**: cố ý gây lỗi lúc đóng cửa sổ Writer cuối cùng, thì **8/22** lần soffice.bin treo mãi mà không
  còn cửa sổ nào. Người dùng thấy cửa sổ đã đóng, nhưng bấm mở lại thì không có gì hiện ra. Sau khi đóng cưỡng bức, nhật
  ký và tệp đánh dấu phiên giống hệt #12: không có `session: exit`, tệp đánh dấu còn, lần mở sau ghi "not closed", không
  có chữ ký. Với bản sửa của `fix/close-autosave-crash`, **0/6** lần treo: lần nào cũng hiện hộp lưu khẩn cấp, bấm Enter
  thì office khởi động lại bình thường.
- **Chưa chứng minh được:** máy của người dùng sập ở đâu lúc đóng. Lỗi đó do em cố ý gây ra. Bản 1.0.1 không ghi nhịp tim
  và không đọc sự kiện treo, nên không thể nói chắc rằng máy người dùng đi đúng đường này, chứ không phải một kiểu treo
  khác khi đang làm việc (dạng HSTO-9). Bản 1.0.2 sẽ phân biệt được hai trường hợp này (xem phần Giám sát).
- **Sửa mới trên nhánh này (theo yêu cầu điều phối):** bộ đọc sập của **sản phẩm** gán nhầm sự cố của office khác.
  Bộ đọc chỉ lọc theo tên `soffice.bin` và theo khoảng thời gian. Mọi bộ office dựa trên LibreOffice đều chạy tiến trình
  `soffice.bin`. Nếu máy người dùng có cài thêm LibreOffice, hoặc một bản HST Office thứ hai, mà office đó sập, thì phiên
  HST bị báo là "crash" với chữ ký của office kia. Đã thấy thật trên HST4: một phiên HST bị treo rồi bị kill nhận chữ ký
  sập của bản cài `tb2r`/`batch5` của agent khác. Nay bộ đọc lọc theo `ProcessId` ghi trong tệp đánh dấu phiên.
- **Cách tạm cho người dùng:** xem cuối báo cáo.

## Report #12 (read-only, personal data omitted)

| Field | Value |
|---|---|
| Received | 2026-11-14 16:29:15 (Asia/Saigon); client 09:29:20Z |
| Kind / app | crash / `unknown`; description "Bị đơ" |
| Version | 1.0.1 build 10000, engine 26.8.1.1, build ID 680 |
| OS | Windows 11 10.0.26300 x86_64, vi-VN, 110 % (106 DPI), UseSkia=true, Python 3.13.15 |
| Crash facts | emergency save no; documents 0; recovery offered no; marker "not closed (1.0.1)"; signature none |
| Install id | empty (1.0.1 does not send one); email not read |

Access: read-only `psql` over the deploy SSH route (`docker compose exec db psql`), inside
`BEGIN TRANSACTION READ ONLY … ROLLBACK`. Only non-personal columns were selected; `contact_email` was never selected.
No status was changed.

## Timeline (Asia/Saigon, from the report log)

| When | Event |
|---|---|
| 15:13:38–15:14:06, 15:30:33–15:31:34, 15:32:28–15:37:53, 15:41:45–15:41:54 | 4 sessions, all clean (`exit`) |
| 15:42:31 | session start → **never closed** (at most 42 min) |
| 16:24:49 | "previous session ended: not closed"; this start logged OS **10.0.26100**: CPython's WMI query failed, so `platform` fell back to the kernel file version. The machine was overloaded or had just booted (same sign as HSTO-9's first restart) |
| 16:28:48 | "not closed" again (that session lasted at most 4 min); OS back to 26300 |
| 16:29:20 | report sent from the next-start prompt (32 s later) |

## Hypotheses

| Hypothesis | Verdict | Evidence |
|---|---|---|
| OpenCL first-start restart (HSTO-10/11) | Eliminated | Not a first start: 4 clean sessions came before. Sessions lasted 42 min and ≤4 min, not 30–40 s |
| Crash handled by the office (dialog, then exit) | Eliminated | HST4: every non-hanging crash on close left Application Error 1000 (KERNELBASE +0x6567c, the Abort path), and the reader turned it into a signature. #12 has none |
| Crash handler hangs while closing (`fix/close-autosave-crash`) | **Leading, reproduced** | 1.0.1, defaults: 8/22 runs hung with no window; owner settings: 1/7. Fix build: 0/6. The forced end gives #12's exact record (table below) |
| Main-thread hang while working, then a forced end (HSTO-9 class: large .xlsx recalculation, DOCX printer wait) | Possible, not excluded | Same record. Its known triggers are fixed in 1.0.2 (`fix/large-file-open`, `fix/no-printer-wait-on-open`, both merged) |
| gtk3 clipboard deadlock, Windows tab flash (`fix/er6-followups`) | Eliminated | The clipboard deadlock is Linux gtk3 only (#12 runs VCL `win`); the flash is cosmetic and does not freeze |
| Silent exit 255 in the handler (HSTO-10 path) | Unlikely | The user says it froze; the 1.0.1 `exit(255)` path also flushes configmgr, which can hang the same way |

The windowless hang also explains why the user had to force-end the office twice. The last window closes, but
soffice.bin stays alive. A new launch hands its request to that hung process and nothing opens, until the user ends it
(the 16:24 start under load fits a reboot or a WER hang report just before it).

## Evidence (HST4, Win11 23H2, kiemtra's own session, released 1.0.1 copy `C:\hst-test\hsto9\inst`)

Probe: `C:\hst-test\hsto12\probe\probe12.py`, scratch `…/scratchpad/fix-error-report-12/probe/`. It uses the helpers and
the `inject-main-thread-fault.ps1` script of `fix/close-autosave-crash`. Each run: a fresh profile, save `t.docx` over
UNO, drop the bridge, post WM_CLOSE to the Writer HWND, and inject the fault when that window is destroyed. Check the
process after 45 s, `taskkill /F`, then start again.

| Settings | Runs | Alive after 45 s | Record after the forced end |
|---|---|---|---|
| Shipped defaults | 22 | 8 hung with no window; 3 more showed a responsive "Khôi phục tài liệu" dialog (it waits for an answer, so this is not a hang; Enter → restart) | hung: no `exit`, marker kept, next start "not closed", no signature |
| Owner (autosave 1 min, always autosave) | 7 | 1 hung with no window | same |
| Either, office ended by itself | 17 | 0 | event 1000 → signature (not #12) |

The 1.0.1 copy has the HSTO-9 diagnostics overlay (heartbeat). This does not change the `start`/`exit`/marker
behaviour. My procdump dumps taken from the limited task had 0 threads, so they are not usable. The deadlock stack
comes from the fix owner's own dump (agent a25a7c5f): `Desktop::Exception` → `FlushConfiguration` →
`flushModifications` joins `configmgrWriter`, which waits in `writeModFile` for the lock that the faulted main thread
still holds.

**After the fix** (`fix/close-autosave-crash` dc26b1a0, MSI q261114-162026-b451, `D:\hst-test\closecrash-fix\inst`):
6 rounds with defaults; the probe presses Enter on a responsive recovery dialog, as the fix owner's check does.
**0/6 hung.** 6/6 showed the emergency save dialog; after Enter the office restarted: the restarted bin logged
"previous session ended: crash", Start Center and recovery were responsive. Baseline in the same batch, 1.0.1:
1/6 windowless hang (record = #12), 1/6 dialog → restart, 4/6 ended by themselves. The fix covers this case. The
bounded flush and TerminateProcess end the handler, so no windowless survivor remains.

## Fix on this branch: crash and hang events of the session's own process only

- `crash_signature.py`: `same_process()`. Events 1000 and 1002 count only when their `ProcessId` matches the
  soffice.bin pid stored in the session marker. This works for named and unnamed data, and for hex with or without
  `0x`. A WER AppHangB1 (1001) names no process, so it no longer counts alone when a pid is known; its 1002 comes with it.
- `diag_crash.previous_session()` passes `marker["pid"]`. 1.0.1 markers already have one, so this also works on the
  first start after the upgrade. A marker without a pid keeps the old behaviour.
- Test: `tests/unit/test_crash_event_own_process.py`. It covers a foreign 1000 (named and unnamed), a foreign crash
  newer than ours, a foreign 1002, a 1001 with a pid, no pid at all, and that the marker pid is passed on. Two existing
  test stubs now accept `pid`. Full unit suite: 2115 tests OK. `check-authored-lines`: 0 failures. No `.ui`/series change.
- Build: added to the build train (`train add fix/error-report-12 --platform windows`). The train's Windows job
  q261114-183455-9c4c failed on the build slot ("D: has 13.3 GiB free, below 15 GiB"), an infrastructure limit and not
  this change. There has been no on-device run of this commit yet.

## Monitoring

- 1.0.2 already has the hang reader and heartbeat (`fix/error-report-9`, merged). With it, a recurrence will show the
  last answered time, the apps open, and a 1002 if Windows closed a "not responding" window.
- Gap: a windowless hang that the user ends from Task Manager leaves no event at all. Only the heartbeat age shows it.

## Cách tạm cho người dùng (gửi kèm)

> Khi HST Office "đơ" sau lúc đóng tài liệu (cửa sổ đã tắt nhưng mở lại không lên, hoặc hộp "Khôi phục tài liệu" không
> bấm được): mở Task Manager (Ctrl+Shift+Esc), chọn "soffice.bin" hoặc "HST Office" rồi bấm End task, sau đó mở lại ứng
> dụng. Không cần khởi động lại máy. Nên lưu tài liệu (Ctrl+S) trước khi đóng. Lỗi treo khi đóng sẽ được sửa trong bản
> 1.0.2. Khi có bản 1.0.2, anh/chị cập nhật giúp; nếu còn gặp, gửi báo lỗi ngay từ lần mở sau để có thêm dữ liệu.

## Unresolved questions

- Where the user's office actually faulted at close (or whether it was a work-time hang): 1.0.1 has no data on this.
  The first 1.0.2 report from this user will tell.
- Whether 110 % scale matters. Not tested: HST5 scale tests need the console lock and the coordinator's go-ahead.
- My own hang dumps were unusable (0 threads from the limited task). An elevated or console procdump would be needed to
  give an independent stack.

Status: DONE_WITH_CONCERNS
Summary: HSTO-000012 has the exact record of the crash-handler hang at close. Reproduced on 1.0.1 (8/22 windowless hangs
with defaults); the fix on `fix/close-autosave-crash` removes it (0/6). The product bug found along the way (foreign
soffice crash events attributed to HST sessions) is fixed on `fix/error-report-12` a5e5ffed. It is unit-tested but not
yet built: the train's Windows job failed for lack of disk space on the build slot.
