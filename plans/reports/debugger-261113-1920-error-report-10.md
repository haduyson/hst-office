# Báo lỗi HSTO-000010: HST Office tắt ngay trong lần mở đầu tiên (Windows 11, 26300), không để lại dấu vết

Ngày 13/11/2026, giờ Việt Nam. Nhánh sửa: `fix/error-report-10`, xếp chồng trên `fix/error-report-9` (02ac37f), theo
yêu cầu của điều phối.

## Tóm tắt (tiếng Việt)

- **Báo cáo:** đây là báo cáo tự động sau sự cố. Người dùng không ghi mô tả. Máy chạy 1.0.1 trên Windows 11 bản
  10.0.26300, giao diện tiếng Việt, màn hình 125%. Nhật ký chỉ có 3 dòng:
  - 19:13:25: mở phiên đầu tiên của hồ sơ này;
  - 19:13:56: mở lại, ứng dụng ghi "phiên trước không đóng";
  - 19:14:23: người dùng bấm gửi báo cáo.

  Không có lưu khẩn cấp, không có tài liệu trong danh sách khôi phục, không có chữ ký sự cố.
- **Kết luận đã chứng minh:** trên Windows, HST Office 1.0.1 có một đường sập "im lặng". Lỗi xảy ra trên luồng chính
  khi ứng dụng chưa vào (hoặc đã ra khỏi) vòng xử lý chính, hoặc khi chạy với `--norestore`. Khi đó bộ xử lý sự cố của
  chính ứng dụng gọi `exit(255)` sau `SetErrorMode(SEM_NOGPFAULTERRORBOX)`. Kết quả: không có hộp thoại, Windows không
  ghi sự kiện, không có WER, cờ khôi phục cũng không được đặt. Ứng dụng biến mất. Lần mở sau chỉ biết "phiên trước
  không đóng", đúng y như HSTO-000010. Đã tái hiện trên HST5 bằng bản 1.0.1 phát hành: một lỗi truy cập bộ nhớ thật trên
  luồng chính cho mã thoát 0xFF và 0 sự kiện 1000/1001/1002.
- **Đã tìm ra và sửa một lỗi sập thật khi mở lần đầu (HST Sheets):** trên Windows, nếu tài liệu bảng tính đầu tiên của
  phiên hiện ra trong lúc một hộp thoại khác đang giữ tiêu điểm (ví dụ hộp chào mừng ở lần mở đầu), ứng dụng sập. Bộ đếm
  giờ 500 ms của dòng nhập công thức (`ScInputHandler::DelayTimer`) xoá chữ của một bộ soạn thảo chưa được tạo. Lỗi tái
  hiện 100% trên HST4 với 1.0.1 và các bản sau, khi mở Sheets qua UNO. Ghi chú lỗi mới đã cho đúng ngăn xếp:
  `EditEngine::SetUpdateLayout` ← `ScEditEngineDefaulter::SetTextCurrentDefaults` ← `DelayTimer` ← vòng lặp của hộp
  thoại.
  - Đã sửa bằng bản vá `hst-calc-input-delay-timer-no-engine.patch`.
  - Thêm bài kiểm tra `tests/runtime/check-first-calc-under-dialog.py`: bản chưa sửa FAIL, bản sửa PASS 2/2.
  - Qua giao diện thường thì lỗi chưa tái hiện. Đã thử trên HST4 và trên màn hình thật của HST5:
    - nhấp đúp .xlsx;
    - mở Sheets khi hộp chào mừng đang mở;
    - mở hai tệp cùng lúc;
    - mở .xlsx hoặc Sheets trong lúc một ứng dụng khác đang ở tiền cảnh.

    Có vẻ cửa sổ Sheets mở theo đường giao diện luôn kích hoạt phần nhập liệu, nên bộ soạn thảo đã được tạo trước khi bộ
    đếm giờ chạy. Đến nay chỉ đường UNO (một chương trình khác mở tài liệu) gây sập.
  - Ở 1.0.1 lỗi này hiện hộp thoại khôi phục. Nếu người dùng đóng hộp thoại đó, Windows ghi sự kiện 1000, trừ khi máy tắt
    báo lỗi Windows (WER). Vì vậy đây là nghi phạm mạnh nhất cho #10, nhưng chưa phải bằng chứng.
- **Chưa chứng minh được:** cái gì đã sập trên máy người dùng. Bản 1.0.1 không ghi gì về loại sập này, và chúng tôi không
  có máy Windows 11 bản 26300 (bản thử nghiệm Insider). Trên HST5 và HST4, mọi cách mở lần đầu qua giao diện đều sạch:
  - hồ sơ mới, và hồ sơ nâng cấp từ bản cũ;
  - Skia vẽ bằng Vulkan, và vẽ bằng raster;
  - đóng hộp chào mừng, đóng Start Center;
  - mở hai lần liên tiếp;
  - mở tệp trong lúc hộp chào mừng đang hiện;
  - Restart Manager tắt ứng dụng;
  - chế độ an toàn.

  Ngày 14/11 đã chạy thêm trên màn hình thật của HST5 ở **125%** (sau đó trả lại 100%), giao diện vi-VN, hồ sơ mới. Đã
  chạy với cả bản 1.0.1 phát hành và bản sửa 5e54fc7, 16 lần chạy:
  - mở lần đầu rồi đóng;
  - nhấp đúp .xlsx hoặc .docx làm thao tác đầu tiên;
  - mở Sheets khi hộp chào mừng đang mở;
  - mở .xlsx ngay sau khi đóng hộp chào mừng;
  - mở lần đầu rồi đóng Start Center.

  Không có lần nào sập: không có mã thoát 0xFF, không có sự kiện 1000/1001/1002, không có ghi chú lỗi.
- **Đã sửa cho 1.0.2:**
  - Sửa lỗi sập của Sheets nêu ở trên (`hst-calc-input-delay-timer-no-engine.patch`).
  - Bản vá `hst-windows-silent-crash-note.patch` ghi lỗi đầu tiên vào tệp `last-fault.txt` trong hồ sơ: mã lỗi, mô-đun,
    vị trí, và tối đa 24 khung ngăn xếp. Nếu bộ xử lý tự kết thúc tiến trình, bản vá ghi thêm `end=exit255`.
  - Lần mở sau, báo cáo ghi "crash" kèm mô-đun gây lỗi, thay vì "not closed".
  - Khi Windows chỉ ghi được "KERNELBASE, mã 0" (ngoại lệ do chính ứng dụng ném ra), báo cáo ghi thêm vị trí lỗi thật.
  - Báo cáo nay ghi cả cách Skia đang vẽ (raster hay Vulkan, tên thiết bị, driver), lấy từ `skia.log`.
- **Cách tạm cho người dùng:** mở lại ứng dụng là dùng tiếp được, như người dùng đã làm. Nếu tắt lặp lại, hãy gửi lại báo
  cáo sau khi cập nhật 1.0.2: báo cáo khi đó sẽ chỉ ra mô-đun gây lỗi.

## Report #10 (read-only, personal data omitted)

| Field | Value |
|---|---|
| Received | 2026-11-13 19:14:24 (Asia/Saigon); client 12:14:23Z |
| Kind / app | crash / `unknown`; description empty |
| Version | 1.0.1 build 10000, engine 26.8.1.1, build ID 680 |
| OS | Windows 11 10.0.26300 x86_64, vi-VN, 125 % (120 DPI), Skia settings UseSkia=true |
| Log | `12:13:25Z start`, `12:13:56Z previous session ended: not closed`, `12:13:56Z start` (3 lines only) |
| Crash facts | emergency save no; recovery list 0; recovery offered no; marker "not closed"; signature none |
| Email | not read |

Access was the same as for HSTO-9: read-only `psql` over the deploy SSH route, run as
`docker compose exec db psql` inside `BEGIN TRANSACTION READ ONLY … ROLLBACK`. Only non-personal columns were read.

Context from the other reports (non-personal columns only):
- Reports #5, #7 and #8 came from a Windows 11 26300 machine at 125 % with a vi-VN UI. Their log is a single file that
  starts at 01:49:43Z on 13/11.
- #10's log starts fresh at 12:13:25Z. So #10 comes either from a new profile or from a different machine of the same
  kind. A Safe Mode run also starts a fresh log (proven: the user folder content moves to `user/SafeMode`), but Safe
  Mode exits close cleanly. The 1.0.1 log cannot tell these cases apart.

## Root cause (proven mechanism)

`sal/osl/w32/signal.cxx`, `vcl/source/app/svmain.cxx`, `desktop/source/app/app.cxx` (Desktop::Exception) and
`vcl/source/app/salplug.cxx` (SalAbort):

1. A fault on the main thread reaches the VCL handler, which calls `Desktop::Exception`.
2. The emergency save runs only when the office is `IsInExecute()` and `--norestore` is not set. Otherwise
   `Desktop::Exception` calls `Application::Abort` and then `SalAbort`, which raises `RaiseException(0, NONCONTINUABLE)`
   from inside the top-level filter.
3. When that nested exception reaches sal's filter again, the filter takes `osl_Signal_ActKillApp`:
   `SetErrorMode(SEM_NOGPFAULTERRORBOX); exit(255);`.
4. Result: exit code 0xFF, and nothing else. There is no dialog, no Application Error 1000, no WER 1001, no
   `RecoveryInfo/Crashed`, and OnCloseApp never runs. The session marker stays, so the next start prints exactly
   HSTO-000010's facts. The office simply vanishes. That fits a user who starts the app again 31 s later and sends the
   automatic report without a description.
5. On the same path, Windows may instead catch the nested exception and log event 1000 as "KERNELBASE, code 0". In that
   case the real fault location is lost: this is the generic KERNELBASE+0x… seen by HSTO-6 and HSTO-9.

Evidence (HST5, Win11 26200, released 1.0.1 copy `C:\hst-test\hsto9\inst`, user macro on the main thread):

| Test | soffice.bin exit | Events 1000/1001/1002 | Crashed flag | Next start says |
|---|---|---|---|---|
| Real AV (ctypes pointer read) dispatched under `--norestore` | **0xFF** | **0/0/0** | false | "not closed", signature none (#10 facts) |
| Same AV bound to OnStartApp (start-up, before Execute) | 0 | 1/1/0 (KERNELBASE, code 0) | false | crash, KERNELBASE +0xc569a (real fault lost) |
| `TerminateProcess(self, 0x51)` (OpenCL start-up test crash path) | 0x51, the loader relaunches in about 1 s | 0/0/0 | false | "not closed" (#10's 3-line log) |
| Remote-thread AV (HSTO-9 agent) | 0xE06D7363 | 1000 at the time of the fault | false | crash |

## Hypotheses eliminated (fresh profiles; HST5 console session unless noted)

| # | Hypothesis | Verdict | Evidence |
|---|---|---|---|
| A | The first-start self-restart (cleanExtensionCache → requestRestart → exit 0x51, no OnCloseApp) leaves a false marker | Eliminated | The pre-restart soffice.bin never runs the OnStartApp job: only the restarted bin logs. Checked with a fresh profile and with an upgraded profile (old buildid), on HST5, HST4 and Linux. |
| B | The user closes the welcome dialog and the Start Center | Clean | marker removed, `session: exit` |
| C | Double launch at +3 s and +7 s; `--calc`/`--writer` during the restart window | Clean | one office; side note: the `--calc` request sent during the restart window opened nothing |
| D | Closing the Start Center under the modal welcome dialog (WM_CLOSE, taskbar SC_CLOSE) | Clean | the close is ignored safely |
| E | A document opened from Explorer while the welcome dialog is open | Clean | |
| F | Restart Manager shutdown (MSI repair/update), polite and forced, with or without the welcome dialog | Clean | exit 0, `exit` logged |
| G | Safe Mode: "restart normal" or "reset whole profile" (driven with UI Automation) | Clean | both go through terminate. Safe Mode starts a fresh log. |
| H | wevtutil timeout on a large log | Eliminated | 39 ms on HST4 (52k records) |
| I | Elevated office plus a normal launch | Not this | the second bin hangs without a window and never reaches OnStartApp |
| J | Skia Vulkan vs raster at first start (`SAL_SKIA`) | Clean | the GT 730 / 456.71 test PCs fall back to raster; 1.0.1 defaults to raster (ForceSkiaGPU=false) |

125 % matrix (added 14/11):
- Setup: HST5 real console, scale set live to 125 % with `SPI_SETLOGICALDPIOVERRIDE` (a new process saw system DPI 120)
  and restored to 100 % afterwards (monitor DPI 96 confirmed). vi-VN UI, fresh profiles, Skia at its default
  (raster: `ForceSkiaGPU` defaults to false in this engine; the GT 730 test PCs never draw with the GPU).
- Ran released 1.0.1 and fix 5e54fc7 × {plain first start + close, `.xlsx` as first action, `.docx` as first action,
  `--calc` under the welcome dialog, `.xlsx` right after closing the welcome dialog, welcome + Start Center close}.
- Result: 16/16 clean. Every soffice.bin exit was 0x51 (first-start restart), 0x0 or 0x1 (client forward); no 0xFF,
  no events, no fault note, and the next start always logged a clean `exit`.
- Limit: the Start Center's app buttons were not found through UI Automation in this run, so Writer, Sheets and Slides
  were opened by file and by `--calc`, not by those buttons.

Not done:
- **Windows 11 build 26300 (Insider).** No test PC runs it, and we cannot get one.

What crashed on the user's machine is therefore **not identified**. 1.0.1 records nothing for this class of crash. The
fix below makes the next such report name the module.

## Root cause 2: first Sheets document under a start-up dialog crashes (proven, fixed)

Repro (HST4 kiemtra session through kt-task; released 1.0.1 `C:\hst-test\hsto9\inst` and fix builds):
1. Start with a fresh profile and `--accept=pipe`.
2. Wait for the Start Center and the welcome dialog.
3. Run `loadComponentFromURL("private:factory/scalc")` from an outside process.

Result: the document recovery dialog of a crash ("Khôi phục tài liệu HST Office 1.0") appears every time.
- On 1.0.1 the window list shows the recovery dialog next to the welcome dialog.
- On the note build (q261113-222640-13ee) the fault note shows the frames below. They are symbolized with the nearest
  export (objdump) and disassembly, because there are no PDBs.

| Frame | Meaning |
|---|---|
| mergedlo +0x7E8F7F | `EditEngine::SetUpdateLayout` +0x1f: `mov rcx,[rcx+8]` with `this` = null |
| sclo +0x2FD955 | `ScEditEngineDefaulter::SetTextCurrentDefaults(const OUString&)` +0x35 |
| sclo +0x51CFE5 | not exported. Disassembly: test `[rbx+0xb0]` (bFormulaMode), set `bInOwnChange`, `pActiveViewSh = nullptr`, then `[rbx+8]->SetTextCurrentDefaults(OUString())`. This is `ScInputHandler::DelayTimer` (`sc/source/ui/app/inputhdl.cxx`, mpEditEngine at +8). |
| mergedlo +0x233BE29 | `Scheduler::CallbackTaskScheduling` |
| vclplug_winlo ×3, mergedlo +0x234B0BB, +0x20564A7 | Windows message loop, `Application` yield, `Dialog::Execute` |
| mergedlo +0x1C99D82, +0x1CDF6A3, mscx_uno, reflection, invocation, pyuno, python313 | the welcome dialog's `execute()` from HST Python |

Cause:
- `ScInputHandler` creates `mpEditEngine` lazily (`ImplCreateEditEngine`).
- `NotifyChange` starts the 500 ms `pDelayTimer` whenever the active view is not a Calc view.
- `DelayTimer` then runs `mpEditEngine->SetTextCurrentDefaults(OUString())` without checking that the engine exists.
- A first Calc document that does not take the focus (here: the welcome dialog stays active) makes the timer fire before
  any engine exists, which is a null dereference.
- If Writer is opened first, or the Calc window gets the focus, the engine already exists. That explains why the UI
  routes (double-click .xlsx, `--calc` under the welcome dialog, two .xlsx at once, .xlsx right after closing the
  welcome dialog) did not crash on HST4.
- This also explains HSTO-6's crash: "KERNELBASE +0x6567c, code 0, exit 0 after loading an xlsx over UNO right after a
  start-up question". That is the same office-raised event after the recovery dialog was closed.

Fix (`hst-calc-input-delay-timer-no-engine.patch`, appended to `series`):
- `DelayTimer` runs `if (mpEditEngine)` before clearing the text. The rest of the input line reset still runs.
- `UpdateSpellSettings` gets the same guard. It is the only other engine use reachable from outside an edit (ScModule and
  ScDocShell call it on options changes).
- All other engine uses were reviewed: they run after `ImplCreateEditEngine` or already check (`SetRefScale`,
  `UpdateRefDevice`, `GetTextSize`, `GetTextAndFields`, `GetEditString`).
- Not reported upstream as far as a search shows. Bug 113850 was a similar null `mpEditEngine` in another path.

Verification:
- Build `q261113-230021-75e1` (95eb54a) on HST4: `check-first-calc-under-dialog.py` PASS 2/2.
- Final build `q261113-230607-8163` (5e54fc7) on HST4: PASS.
- The same check FAILs on the build without the patch: fault note at mergedlo +0x7E8F7F.
- The UNO repro on the fixed build shows Sheets, the tip of the day and the welcome dialog, with no recovery dialog,
  no events and no note.
- Linux, batch4 deb: the check passes even without the fix (no crash on Linux in this setup).

Link to #10:
- Strong, but not proven.
- On a stock 1.0.1, this crash runs inside the main loop, so it shows the recovery dialog. Closing that dialog logs event
  1000, which the 1.0.1 reader would have reported.
- #10 had no event. So #10 is this crash only if WER is disabled on that PC (often the case on tweaked or Insider
  machines) or if a foreground-lock path makes it hit before the main loop.
- Foreground tests on the real HST5 console (after its reboot), released 1.0.1, no crash in either case:
  - Notepad in front, then an .xlsx opened while the welcome dialog was up.
  - `--calc`, then Notepad brought to the front.
- In both cases the Calc document opened behind the welcome dialog. The UI open path apparently creates the input
  engine anyway; only the UNO path from another process skipped it.
- So the #10 link is weak.

## Fix (`fix/error-report-10`, stacked on `fix/error-report-9`)

- `patches/libreoffice/hst-windows-silent-crash-note.patch` (appended to `series`; `sal/osl/w32/signal.cxx`):
  - On the first unhandled exception, the filter writes `code=0x… module=<base name> offset=0x… thread=…` to the file
    named by `HST_FAULT_NOTE`, followed by up to 24 `frame module=… offset=…` lines (x64 unwind from the exception
    context, under `__try`). It uses only Win32 calls and stack/static buffers.
  - Just before `exit(255)` it appends `end=exit255`.
  - Without the variable, nothing changes.
- `hst_office/windows_fault_note.py` (new):
  - `arm()`: at OnStartApp, after the previous note has been read, removes the old note and sets `HST_FAULT_NOTE` to
    `user/hst-office/last-fault.txt`.
  - `read()`: reads only a note newer than the session start.
  - `signature()`: turns the note into the signature text, with up to 20 "module +0xoffset" frames.
  - `combined()`: when Windows logged event 1000, adds "first fault: …" to it.
- `diag_crash.py`: on Windows, the signature is the event combined with the note, so the session ends as **crash**,
  with the module named.
- `error_report_info.py`: the Skia line had read `ForceSkiaRaster`, which this engine no longer has. It now reads
  `ForceSkiaGPU` (the switch that `SkiaZone::hardDisable` turns off after a driver crash), plus the render method in use
  from the office's `cache/skia.log` (written once a document window draws). The settings line is kept even when that
  log cannot be read.
- Tests:
  - New `tests/unit/test_windows_silent_crash_note.py` (8 tests).
  - New `tests/runtime/check-first-calc-under-dialog.py` (Sheets crash regression; run with the office's Python). The full `tests/unit` passes, run file by file.
  - `check-authored-lines` 0 failures.
  - fresh-apply2: last line 0.
  - `scripts/patches/gla11y-fresh-tree.sh` does not exist in this tree. No `.ui` file was touched.
- Builds:
  - windows `q261113-204736-2370` (first version).
  - windows `q261113-210805-754f` (34630d6 on top of fix-9).
  - windows `q261113-214356-81c3` (83f2a81).
  - windows `q261113-222640-13ee` (frames in the note).
  - windows `q261113-230021-75e1` (95eb54a, Sheets fix): verified, but invalidated by the coordinator (stale
    translations).
  - **final windows `q261113-230607-8163` (5e54fc7, 0 stale), on HST4:**
    - `check-first-calc-under-dialog.py` PASS.
    - Silent-crash note: exit 0xFF, 0 events. The note has the code, module and 24 frames, and the next start reports
      "crash" with the frames.
  - **final linux `q261113-230608-8718` (5e54fc7):** the check passes (Linux never crashed in this setup).
- Runtime verification:
  - Build `q261113-210805-754f` on HST5, with the two later Python-only commits overlaid.
  - Silent case (`--norestore` AV): exit 0xFF, 0 events, note `code=0xC0000005 module=_ctypes.pyd offset=0x109D0 … end=exit255`.
    The next start logs `previous session ended: crash`, with the facts "Exception c0000005 (access violation) in
    _ctypes.pyd at offset 0x109d0; the office's crash handler ended the process (exit code 255), so Windows recorded
    nothing", plus fix-9's heartbeat lines.
  - Start-up case (AV at OnStartApp): the facts now read "Exception 00000000 in KERNELBASE.dll … ; first fault:
    Exception c0000005 (access violation) in _ctypes.pyd at offset 0x109d0".
  - Regression: a normal first start, welcome, close leaves no note and logs `exit`.
  - Skia fact with a Writer window: "; in use: raster".

Merge notes:
- The branch contains fix-9 (02ac37f). Merge fix-9 first, or this branch alone.
- `fix/hide-engine-version` edits `error_report_info.py`, in different hunks.
- `fix/recovery-durability` edits the `diag_crash.py` docstring.

## Timeline (Asia/Saigon)

| When | Event |
|---|---|
| 19:13:25 | the first logged session of this profile starts |
| ≤19:13:56 | that session ends without OnCloseApp, event 1000 or the Crashed flag (silent exit 255, external kill or hang-close; 1.0.1 cannot tell which) |
| 19:13:56 | the user starts again; the crash job reports "not closed" |
| 19:14:23 | the user sends the automatic report, with no description |

## Recurrence prevention / monitoring
- With 1.0.2, Windows crash reports carry the faulting module for both silent and office-raised crashes, and fix-9
  separates the hang, kill and heartbeat cases.
- Suggestion for the website session (peer system-hasontech-vn-96): group crash reports by the "first fault" module.

## Hỏi người dùng (chỉ những gì thử nghiệm không tự tìm ra được)
1. Lúc 19:13, cửa sổ tự biến mất, bị treo, hay anh/chị chủ động tắt?
2. Đó có phải lần đầu mở HST Office trên máy này (cài mới, tài khoản Windows mới), hay anh/chị vừa đặt lại ứng dụng?
3. Sau 19:14 lỗi có lặp lại không?
4. Máy có dùng bản Windows Insider (bản dựng 26300) không?

## Thư trả lời mẫu (chủ sản phẩm gửi)

> Chào anh/chị, cảm ơn anh/chị đã gửi báo lỗi. Theo báo cáo, lần mở HST Office lúc 19:13 đã tắt đột ngột trong vòng
> khoảng nửa phút, rồi lần mở lại sau đó chạy bình thường. Chúng tôi đã tìm ra vì sao bản 1.0.1 không ghi lại được
> nguyên nhân của kiểu tắt đột ngột này trên Windows. Chúng tôi cũng đã sửa một lỗi làm HST Sheets sập khi bảng tính đầu
> tiên được mở trong lúc hộp chào mừng còn hiện. Bản 1.0.2 sẽ có bản sửa này, và nếu còn lỗi khác, báo cáo sẽ ghi rõ phần
> nào gây lỗi để chúng tôi sửa tận gốc.
> Để chúng tôi tìm nhanh hơn, mong anh/chị cho biết:
> (1) lúc đó cửa sổ tự biến mất, bị treo, hay anh/chị chủ động tắt;
> (2) đó có phải lần đầu anh/chị mở HST Office trên máy này không;
> (3) sau đó lỗi có lặp lại không;
> (4) máy có đang dùng bản Windows Insider (dùng thử) không.
> Trong lúc chờ bản 1.0.2, anh/chị chỉ cần mở lại ứng dụng là dùng tiếp được. Nếu lỗi lặp lại, mong anh/chị gửi báo cáo
> từ hộp thoại hiện ra ở lần mở sau. Xin cảm ơn!

## Unresolved questions
- Which module crashed on the user's machine? This needs a 1.0.2 report or the user's answers.
- Why does the same Abort path sometimes end silently (exit 255) and sometimes log event 1000 (KERNELBASE, code 0)?
  The command-line dispatch under `--norestore` gave the silent exit, the OnStartApp binding gave the event. Both are
  now covered by the note.
- 125 % DPI and Windows 11 build 26300 were not tested (shared console; no Insider machine).

## Addendum 14/11/2026 (from the HSTO-000011 investigation)

HSTO-000011 (Windows 11 26200, 100 %, vi-VN, 1.0.1) has the same 3-line log as #10: first start of a new profile,
"not closed" 41 s later, report seconds after. The likely common cause, proven as a mechanism on HST5 with released 1.0.1:
- 1.0.1 shipped UseOpenCL **on** (the OpenCL-off default 15b5bea1 landed after the 1.0.1 build). The first start of
  every new profile runs `Desktop::CheckOpenCLCompute` on the main thread right after OnStartApp: opencltest.exe
  (up to 10 s), then `cl-test.ods` loaded hidden and computed with OpenCL kernels (stack samples: nvopencl64.dll,
  sclo cl-test load; Start Center "Not responding").
- A fault in that zone goes to vcl's handler: `OpenCLZone::hardDisable()` (UseOpenCL=false) then, on Windows,
  `TerminateProcess(81)`. soffice.exe restarts the office at once. Injected main-thread AV during the test:
  exit 0x51, restart after 0.3 s, 0 events 1000/1001/1002, no fault note, log "start / not closed / start".
- The gap between the two starts is the test's duration (31 s for #10, 41 s for #11 on a slow driver), and the
  second start is fine because OpenCL is now off: the user sees the crash question and sends it without a description.
- Fix in `fix/error-report-11`: `hst-no-startup-opencl-test.patch` removes the call (batch5 alone still runs the test
  when UseOpenCL is set to true, verified). Details: `debugger-261114-0835-error-report-11.md`.
