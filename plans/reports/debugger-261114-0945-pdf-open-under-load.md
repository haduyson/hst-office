# PDF opened from outside under load; deferred welcome modal (HST Office 1.0.2 batch5)

## Tóm tắt (Tiếng Việt)

- **PDF mở từ bên ngoài khi máy bận: không phải lỗi sản phẩm.** Các tài liệu Writer trống "Không tên N" và việc
  Start Center bị thay chỉ do bộ kiểm thử. Ba lượt chạy song song của check-document-window-modes.py dùng chung cổng
  UNO 21994, vì `g["PORT"]` của wm_driver.py sửa một *bản sao* globals của `runpy.run_path`. Lượt này điều khiển
  office của lượt kia qua UNO.
- Khi chạy riêng trên Xvfb và cổng riêng, dưới tải nặng (40 vòng lặp bận, nice 10, load ~55), PDF luôn mở đúng trong
  HST PDF. .docx và .xlsx cũng mở đúng; không có tài liệu trống nào.
- **Sửa bộ kiểm thử** (nhánh `fix/pdf-open-under-load`):
  - hst_gui từ chối điều khiển office không phải của mình (profile khác) và chỉ dừng office của chính nó.
  - check-document-window-modes.py có thêm `--port`.
  - Nhánh này chỉ sửa tests/, nên theo quy định không cần build.
- **Yêu cầu `--draw` bị mất: không tái hiện được.** Đã chạy 10 lần trên display và cổng riêng: 10/10 có đủ 2 tài liệu
  Draw.
- **Hộp thoại chào mừng (welcome) dưới tải: là lỗi sản phẩm thật, đã sửa** (nhánh `fix/welcome-deferred-modal`).
  - Nguyên nhân 1: `loading()` chỉ tính khung có cửa sổ đang hiện. Tài liệu mở qua API/COM giữ cửa sổ ẩn đến cuối, rồi
    hiện cửa sổ khi loader vẫn còn giữ action lock. Vì vậy welcome mở *bên trong* lần tải đầu và chặn lời gọi tải đó.
    Trên Windows, khi không ai đóng welcome, việc đóng tab và thoát cũng bị chặn theo.
  - Nguyên nhân 2: welcome có thể mở muộn, sau khi người dùng đã mở, sửa hoặc đóng tài liệu.
  - Bản sửa: thêm `loading()` theo controller và action lock, và bỏ qua các câu hỏi khởi động (trừ câu hỏi crash)
    khi người dùng đã bắt đầu làm việc. Bộ smoke Windows cũng quét thêm một lượt cửa sổ sau khi xong việc.

## 1. PDF open under load: harness port collision

### Evidence

- `wm_driver.py` (integrator) did `g = runpy.run_path(...)` and then `g["PORT"] = int(PORT)`.
  - `runpy._run_module_code` returns `mod_globals.copy()`, so `run()` kept `PORT = 21994`.
  - My wrapper with the same override showed `--accept=...port=21994` in the office command line (r2.log).
- Timeline in `/data/hst-agents/batch5/smoke/run-f{1,2,3}.log`:
  - f1 and f3 print identical frame lists and checks at the same seconds, so both were polling one office.
  - The extra Writer documents are exactly run-f2's steps 2 and 3, run 09:34:29–09:35:23 while f1/f3 waited in their
    PDF step (09:34:26–09:35:33):
    - `File > New` → Không tên 9;
    - `_default` into the Start Center → Không tên 10 (the "recycled" Start Center);
    - a `_blank` tab → Không tên 11.
  - f1/f3 then died with `cannot get value ServiceManager` when f2 stopped its office (09:35:38).
  - Their own X windows (own display and pid) show tep-1.pdf and tep-2.pdf opened correctly.
  - trace-p2/p3 show the same Writer documents appearing after a passing PDF step, and pair-* ran concurrently too.
- Causal repro: two concurrent runs forced onto one private port (22164) reproduced the failure; c2 died exactly like
  f1/f3 (`/data/hst-agents/pdf-load/c1.log`, `c2.log`).
- Product under load, isolated port and display (`r1.log`, `r3.log`):
  - Both PDFs opened in HST PDF with no blank document and the Start Center kept.
  - Two .docx, two .xlsx and two Draw documents also opened correctly.

### Fix (fix/pdf-open-under-load, 29c1af17, pushed)

- `tests/runtime/hst_gui_own_office.py`: after connecting, PathSubstitution `$(user)` must equal the run's own
  profile; otherwise `ForeignOfficeError`, and `stop()` without a bridge ends only its own process.
- `tests/runtime/check-document-window-modes.py`: new `--port` option.
- Unit test: `tests/unit/test_hst_gui_own_office.py`.
- Regression check: the same collision rerun with the fix. g2 was refused after 76 s with a clear error and its office
  was stopped; g1 passed 15/15.
- Gates:
  - unit tests 252/252 pass;
  - check-authored-lines 0;
  - fresh-apply 0;
  - no .ui changes (gla11y n/a);
  - no build (tests-only change).

### `--draw` lost request

- The single observation came from r1 (40 loops at normal priority, frame poller lag ~40 s).
- Not reproduced in 10 runs on its own display and port (`draw-loop.log`, `draw-loop2.log`): 10/10 had both Draw
  documents. Runs 1–4 used two quick `--draw` launches, runs 5–10 the full launcher sequence; 30 loops at first, then
  ≤12 at nice 19.
- No product change.

## 2. Deferred welcome dialog under load (Windows smoke "closing a tab shows the neighbour")

### Evidence

- The coordinator's HST4 lifecycles show where the welcome's `DialogExecute` happens:
  - failing runs (`smoke`, `smoke2`, `smoke-n3`, `smoke-r1b`): *before* the first document's `OnViewCreated`
    (n3: 6.17 s vs 8.62 s), i.e. inside the first load;
  - passing run (r1): the pump happened to see and close the welcome.
- In the failing runs the pump slept 4 s on the new document window, the load ended meanwhile, and the welcome was
  never scanned. It stayed modal, so the Writer document could not close, CloseWin did nothing, and terminate never
  finished.
- Linux, unfixed, first start, documents opened over UNO under ≤12 loops at nice 19 (`w-c3-before-*.log`):
  - calm sequential opens: in 2 of 3 runs the welcome opened inside a load and held that API call (once for 450 s);
  - burst opens (several files at once; `w-burst-before-*.log`): 3/3 opened the welcome *after* every load and after
    the user's CloseWin, i.e. over work.
- Mechanism:
  - `loading()` counted only frames whose window is shown. An API/COM load keeps the window hidden until its end.
  - LoadEnv shows the window (firing onFirstVisibleTask) while it still holds the frame's action lock.
- On Linux, terminate with the welcome open returns True and quits (`welcome-terminate.py`), so the dialog itself does
  not veto quitting.

### Fix (fix/welcome-deferred-modal, 534377a5 + c1eba266, pushed)

- `welcome_job.loading()`: a frame without a controller (shown or not) or with an action lock counts as loading,
  still capped by LOAD_WAIT.
- New `startup_activity.py`:
  - a snapshot is taken when the questions are scheduled;
  - after the user opened or closed a document, the Start Center got a document, or a document was modified, only the
    crash question runs.
  - The other questions keep their state and appear at a later calm start.
- `windows_smoke_ui.pump`: one more scan after the work ends, so a dialog that opened during the 4 s settle is not left
  up unseen.
- Results:

  | Setup | Before | After |
  |---|---|---|
  | Linux calm | load held in 2/3 runs | welcome shown, no load held, 4/4 |
  | Linux burst | late welcome 3/3 | none, 0/2 (welcome waits for a later start) |
  | HST4, same MSI, 12 idle loops, a queue build also running | welcome inside the first load 3/3 | after OnViewCreated 2/2 |

  - All HST4 smokes on the new harness passed except after-6. There the office took 164 s to create its first
    document and the old `close_dialog` ESC helper hit its 30 s subprocess timeout (harness, extreme slowness).
- Gates:
  - unit tests 254 (one flaky update-helper test passes on rerun, unrelated);
  - check-authored-lines 0 against the merge-base;
  - fresh-apply 0;
  - no .ui changes.
- Python only in the bundled extension. It needs a package build before handover, but it was tested by overlaying
  the files onto the batch5 .deb/MSI install.

## Recommendations

- Integrator: run parallel GUI checks with distinct `--port` values, and replace `g["PORT"]` in wm_driver.py with
  `--port`.
- A Linux package build of fix/welcome-deferred-modal at priority ≤50 once accepted. A Windows build is not needed for
  this Python-only change.
- Make the smoke's `close_dialog` swallow `TimeoutExpired` (the after-6 failure).

## Unresolved questions

- The behaviour change is intentional: on a busy start where the user opens or edits documents before the welcome's
  turn, the welcome (and the default-apps and update-outcome questions) waits for a later start. Confirm this is
  acceptable to the owner.
- **Unproven, closed:** one unfixed Linux burst run (b2-before-1) ended with 6 frames from 3 loads, and some runs
  lost the UNO bridge mid-load. Those runs had no process log and a broken tracer.
  - Retried with my own office, Xvfb :163 and port 22166: 10 burst runs on the unfixed build at ≤12 loops nice 19
    (`t5.log`, `w-t5-*.log`).
  - Traced with bpftrace for signals to soffice.bin/oosplash plus soffice.bin `do_exit` codes (`sig-t5.txt`).
  - 0/10 had extra documents: 2–3 frames for 3 loads, one soffice.bin per profile.
  - 0/10 lost the bridge before the run's own stop. Every office got only SIGCHLD until it exited 0 at stop.
  - The only "disposed" (t5-7) is the welcome-held swriter call failing when its own oosplash sent SIGTERM at the
    harness stop (exit 0xff00, after RESULT). That is the fixed welcome race, not a crash.
  - The earlier observations stay unexplained. Possible, but unproven, causes are host noise and other sessions
    killing soffice.bin by name. Stopping here as agreed.
- Owner accepted the deferral behaviour.
- fix/welcome-deferred-modal **passed** the Linux build train train/1.0.2-002 at 7bfec9c145 (branch tip c1eba266).
  The Linux job's .deb (`/data/hst-build-queue/out/q261114-150826-bf6f/`) ships startup_activity.py and the
  action-lock `loading()`. Ready for the integrator to merge.
- The integrator's batch5 commit ad725440 (welcome sweeper in the smoke) stays; it may become unnecessary after this
  fix.
