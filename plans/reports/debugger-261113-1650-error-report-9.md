# Báo lỗi HSTO-000009: HST Sheets đóng bất thường khi mở nhiều tệp bảng tính (Windows 10)

Ngày 13/11/2026, giờ Việt Nam. Nhánh sửa: `fix/error-report-9` (commit `02ac37f`, gốc `origin/rc/1.0.2-batch4` `d071caa`).

## Tóm tắt (tiếng Việt)

- **Người dùng:** đang sửa tệp bảng tính, mở nhiều tệp cùng lúc thì ứng dụng "bị lỗi". Có 3 phiên liên tiếp kết thúc
  bất thường, lúc 16:18, 16:22 và 16:42, được phát hiện ở lần mở kế tiếp. Không có mã lỗi sập. Không có lưu khẩn cấp.
  Danh sách khôi phục có 0 tài liệu. Ứng dụng ghi là "unknown".
- **Kết luận chắc chắn (đã chứng minh):** đây **không phải** một lần sập mà HST Office tự xử lý được. Trên 1.0.1 Windows,
  nếu sập thật thì máy luôn để lại dấu vết: hoặc cờ "đã lưu khẩn cấp" (khi bấm OK ở hộp thoại khôi phục), hoặc sự kiện
  Application Error 1000 (khi đóng hộp thoại đó). Cả hai đều đã kiểm trên HST4, và phiên của người dùng không có cái nào.
  Dấu vết của người dùng khớp hoàn toàn với trường hợp **ứng dụng bị treo ("Not responding") rồi bị người dùng hoặc
  Windows đóng**. Đã tái hiện trên HST4: tiến trình thoát với mã 0xCFFFFFFF, Windows chỉ ghi "Application Hang" 1002
  (bộ đọc 1.0.1 không đọc sự kiện này), còn lại tệp đánh dấu phiên, không có lưu khẩn cấp.
- **Chưa chứng minh được:** vì sao máy người dùng treo. Ta không có tệp của họ. Lúc 16:18 máy đang quá tải: Windows
  không trả lời được câu hỏi phiên bản hệ điều hành, nên log ghi 19041 thay cho 19045. Nghi phạm số 1 là lỗi "tệp .xlsx
  lớn tính lại toàn bộ công thức khi mở" (nhánh `fix/large-file-open`, chưa push). Lỗi này treo giao diện nhiều phút,
  và báo cáo về tệp lớn đã ghi rằng người dùng thường tự tắt ứng dụng trước khi nó xong. 4 tệp .xlsx tổng hợp cỡ vừa
  (6000 dòng) không làm treo.
- **Ứng dụng "unknown":** 1.0.1 chỉ lấy tên ứng dụng từ danh sách khôi phục. Danh sách này chỉ có các tài liệu **đã
  sửa**; đã kiểm trên Linux: 2 tệp mở mà chưa sửa cho 0 mục, 1 tệp đã sửa cho 1 mục. Lúc treo các tệp vừa mở và chưa sửa,
  nên ra 0 mục và tên ứng dụng là "unknown".
- **Đã sửa cho 1.0.2 (nhánh `fix/error-report-9`):**
  - Bộ đọc đọc thêm sự kiện treo của Windows (1002 và WER AppHangB1).
  - Có "nhịp tim" mỗi 10 giây, ghi vào tệp đánh dấu phiên: các ứng dụng đang mở (không ghi tên tệp), ứng dụng đang dùng,
    số tài liệu đã sửa và đang tải, và thời điểm cuối cùng ứng dụng còn phản hồi.
  - Báo cáo sập ghi rõ "hang", thời gian treo và những gì đang mở. Tên ứng dụng lấy theo ứng dụng đang dùng.
  - Đã kiểm đầu-cuối trên HST4 bằng đúng các mô-đun này.
- **Không làm:** loại báo cáo `kind: "hang"`. Máy chủ chỉ nhận "user" và "crash", và ta không được sửa
  system.hasontech.vn. Vì vậy báo cáo treo vẫn gửi `crash`, chữ "hang" nằm trong phần nội dung. Hộp thoại khôi phục:
  khi có bản sao khôi phục, ứng dụng đã tự hỏi. Phần bản sao mồ côi thuộc `fix/recovery-durability`.

## Report #9 (read-only, personal data omitted)

| Field | Value |
|---|---|
| Received | 2026-11-13 16:45:03 (Asia/Saigon); client 09:45:02Z |
| Kind / app | crash / `unknown` (appName empty) |
| Version | 1.0.1 build 10000, engine 26.8.1.1, build ID 680 |
| OS | Windows 10 22H2 (10.0.19045) x86_64, en-US UI, 100 % (96 DPI), Skia on, Python 3.13.15 |
| Text (paraphrased) | "was fixing spreadsheet files; opening several of them at once gives an error" |
| Crash facts | ended abnormally; emergency save **no**; documents in recovery list **0**; recovery offered no; marker "not closed"; crash signature **none** |
| Email | not read |

Access: read-only `psql` over the deploy SSH route, inside `BEGIN TRANSACTION READ ONLY … ROLLBACK`, using only the
non-personal columns (the email column was not selected). Access succeeded.

## Timeline (Asia/Saigon, from the report log)

| When | Event |
|---|---|
| 11:04:24–11:05:02 | session, vi-VN UI, clean exit |
| 11:05:03–11:09:03 | 3 sessions with the UI now **en-US** (user switched language), clean exits |
| 15:24:46–15:30:50 | 2 sessions, clean exits |
| 15:31:03 | session start → **never closed** |
| 16:18:47 | "previous session ended: not closed". This start logged OS **10.0.19041**: CPython 3.13's `platform` falls back to `sys.getwindowsversion()` only when both the WMI query and `ver` fail, so the machine was under heavy load at that moment |
| 16:22:03 | "not closed" again (that session lasted at most **3 min 16 s**) |
| 16:42:46 | "not closed" again (that session lasted at most 20 min 43 s) |
| 16:45:02 | user sends the crash report from the next-start prompt |

## Hypotheses and elimination (proofs: HST4 Win11 23H2 and HST5 Win11, 1.0.1 MSI copies under C:\hst-test\hsto9)

| # | Hypothesis | Verdict | Evidence |
|---|---|---|---|
| H1 | Crash handled by the office (AV etc.) | **Eliminated** | `CreateRemoteThread(0)` AV → recovery dialog. OK → `RecoveryInfo/Crashed=true`, exit 0x4F. Close → Application Error 1000 + APPCRASH 1001, exit 0. The user had neither, 3 times. |
| H2 | 600 s thread-pool abort (0xC0000409, large-file finding) | Unlikely | A fail-fast abort is logged as event 1000, which the reader would have read as a signature. The 3 min 16 s session is too short for it. |
| H3 | Office froze, then the user or Windows closed it ("not responding") | **Matches every recorded fact** | NtSuspendProcess + WerReportHang (the hang-close path) → exit 0xCFFFFFFF, only Application Hang 1002 + AppHangB1 1001, marker left, Crashed false, 0 recovery entries for unchanged documents. Same output as the user's report. |
| H4 | Task Manager kill or power-off of a responsive office | Possible, not distinguishable on 1.0.1 | Same traces as H3 minus the hang events. The fix now tells the two apart. |
| H5 | Multi-file open itself (one soffice.exe per file, like Explorer) | Eliminated on Windows | 8 .xlsx launched at once: one process, 8 tabs, responsive (HST5). On Linux without a session bus 7 processes shared one profile. That is a Linux harness artefact, not the user's platform. |

Side finding, user-visible: each forced end leaves `.~lock.<name>#` next to every open file. Reopening those files then
shows "Tài liệu đang được dùng" ("Document in use", locked by the same user) once per file. After the first freeze, this
is very likely the "error when opening many files" the user saw.

## Fix (`fix/error-report-9`, 02ac37f)

- `crash_signature.py`: `windows_hang()` / `from_hang_xml()` read soffice "Application Hang" 1002 (named or unnamed
  data) and WER 1001 `AppHangB1`/`AppHangXProcB1`/`AppHangTransient`. Hang events are read only when no crash signature
  exists, and the exe path is never copied.
- `session_heartbeat.py` (new): a daemon thread posts one `AsyncCallback` to the main thread every 10 s, never queueing
  more than one. The callback stores in `session.json`: `apps` (an app key per document), `active`, `modified`,
  `loading` and `beat`. It writes on change, or every 30 s otherwise. A frozen main thread stops the beats. It is
  stopped at OnCloseApp, and `diag_crash.update_marker` refuses writes after `stop()`.
- `diag_crash.py`: `ended` = crash | **hang** | not closed. `update_marker()` writes atomically (tmp + `os.replace`).
- `session_facts.py` (new, pure): new crash-text lines "Last heartbeat …", "Not responding for at least N s before it
  was closed (…)", "Documents open at the last heartbeat: N (app counts); modified; still loading" and "Active app",
  plus `last_app()`.
- `error_report_crash.py`: when the recovery list gives no app, the report's `app` falls back to the active app (or the
  one app shared by all documents). The recovery line is renamed "Documents in the recovery list (modified) at exit".
- Tests: `tests/unit/test_session_hang_heartbeat.py` (11 tests, using real HST4 event XML),
  `test_error_report_send.py` updated. Full `tests/unit` passes (each file run on its own, as CI does).
  `check-authored-lines` 0 failures. fresh-apply 0 (no patch changes). No .ui files touched.
- Runtime results:
  - Linux, batch4 deb with the modules overlaid: the marker gets `apps ["calc","calc"], active calc` after 2 .xlsx.
  - Windows, HST4 1.0.1 copy with the modules: the marker had `apps ["calc"], active calc`. After freeze → WerReportHang
    → exit 0xCFFFFFFF, the next-start reader printed `hang`, "Hang: Application Hang (soffice 1.0.1.10000); hang type:
    Top level window is idle", "Last heartbeat … (70 s after the start)", "Not responding for at least 35 s", "Documents
    open at the last heartbeat: 1 (calc 1) …", "Active app: calc".
- Builds: windows `q261113-181532-b4be` done (MSI contains `session_heartbeat.py`, `session_facts.py`, `windows_hang`).
  linux `q261113-181531-d1fd`: see Status.

Merge notes:
- `fix/hide-engine-version` edits the same `crash_facts()` lines and the session-start log line, so expect small textual
  conflicts. After both are merged, app names read "HST Sheets 1" instead of "calc 1" (`session_facts._app_name` uses
  `error_report_apps` when present).
- `fix/recovery-durability` also edits `diag_crash.py` (docstring, faulthandler). Those are different hunks.

## Separate issue: KERNELBASE+0x6567c crash found by the HSTO-6 agent (not the HSTO-000009 path)

The HSTO-6 agent sees this crash in three places: 1.0.1, `fix/error-report-6` and this tree. soffice.bin crashes when an
.xlsx loads right after a start-up question dialog is closed. Event 1000 shows `KERNELBASE.dll`, exception `00000000`,
offset `0x6567c`, and the process exits with code 0.

- **This is a different path from HSTO-000009.** My own injected crash on HST4 (access violation at address 0 in a
  foreign thread, recovery dialog closed) left exactly the same record. It wrote Application Error 1000 with
  `KERNELBASE.dll 00000000 +0x6567c` plus an APPCRASH 1001 report, and exited with code 0 (`out-end-av-close`).
  So `KERNELBASE+0x6567c / code 0` is the office's own crash handler raising after it caught *some* crash. It is the
  generic mark of "crash handled by the office", not the place where the crash happened.
- Such a crash always leaves event 1000. The 1.0.1 reader reads that event and puts it in the report as "Exception
  00000000 in KERNELBASE.dll … at offset 000000000006567c". The #9 report has no signature at all, so none of its
  three sessions ended this way.
- Repro, from the HSTO-6 agent, not reproduced by me: start with a fresh profile, so a start-up question shows. Close the
  question, then load an .xlsx at once. To find the real faulting frame, the event is not enough: attach ProcDump
  (`-ma -e -n 2`) or use the r1-auto-windows dump artifact. A pre-existing issue, owned by HSTO-6 or a new ticket.
- Improvement worth doing later: when the signature is `KERNELBASE … 00000000 +0x6567c`, the report should say "crash
  handled by the office (location not recorded)", so it is not read as a fault inside KERNELBASE.

## Monitoring / prevention

- Server/admin: allow `kind: "hang"`, or group on the "Session marker: previous session hang" line. Owner decision,
  because it changes system.hasontech.vn.
- Give the large-file fix (`fix/large-file-open`) priority for 1.0.2. With the heartbeat, the next freeze report will
  show `loading > 0` and `apps` = calc if it is the load-time recalculation.
- Lock files left by a freeze: consider a 1.0.2 item to silently drop our own stale `.~lock` files (same user and
  machine, PID gone) instead of asking once per file.

## Draft reply to the user (Vietnamese, for the owner; not sent)

> Chào anh/chị, cảm ơn anh/chị đã gửi báo lỗi. Theo dữ liệu gửi về, HST Sheets không bị sập mà bị **treo (không phản hồi)**
> trong lúc mở nhiều tệp bảng tính cùng lúc, rồi bị đóng lại. Bản 1.0.2 sẽ cải thiện tốc độ mở các tệp .xlsx lớn và ghi
> nhận chính xác hơn khi ứng dụng bị treo. Trong lúc chờ bản cập nhật, anh/chị vui lòng:
> 1. Mở **từng tệp một**, chờ tệp trước hiện xong rồi mới mở tệp sau.
> 2. Nếu cửa sổ hiện "Not responding" khi mở tệp lớn, hãy **đợi vài phút** thay vì đóng ứng dụng, vì ứng dụng có thể đang
>    tính lại công thức.
> 3. Nếu sau khi ứng dụng bị đóng, lúc mở lại tệp thấy thông báo "Tài liệu đang được dùng" (Document in Use), anh/chị chọn
>    **"Mở"** (Open), vì tệp đang bị khóa bởi chính anh/chị từ lần trước.
>
> Nếu được, anh/chị có thể cho biết dung lượng và số dòng của các tệp đang mở (không cần gửi tệp) để chúng tôi kiểm tra
> thêm. Trân trọng.

## Unresolved questions

1. What was really in the user's files: size, row count, filled-down formulas? Asking for it is in the draft reply.
   Without it, the large-file link stays a hypothesis.
2. H3 and H4 cannot be told apart for this report: the user's Application log was not available. 1.0.2 records it.
3. `kind: "hang"` on the server needs an owner decision.
4. On HST4, an unrelated `hsto6` UI task ran in the same console session during my runs. My runs never touched its
   processes or the Admin's office, and the screenshots that could show Admin windows were deleted without being viewed.
