# HSTO-000002: Linux Writer crash with two tabs and margin changes, and the empty crash report

Branch `fix/linux-tabs-margin-crash` in `/home/wt-linux-margin-crash`, off origin/main 0c28492. Commit `899b837`.

## Summary

- **Part 1, the crash.** I could not reproduce it on Linux, either with current code or with the published beta.5 deb (build 680). I used Xvfb, gtk3 and gdb attached to soffice.bin, and went through every route listed below. No crash and no LibreOffice patch. I can't name a root cause: the report has no stack, and its emptiness is itself a bug (part 2). It doesn't look related to the Windows close crash, because I never got a backtrace to compare.
- **Part 2, the empty report.** The cause is in the extension's design. Beta.5 and origin/main have identical code here.
  1. The checkbox "Gửi kèm thông tin chẩn đoán" was off by default. Even the non-personal crash facts were gated behind it, so a crash report without the tick has no `diagnostics` at all.
  2. Even when ticked, the "log" was only `hst-office-errors.log` in TMP, and only `dispatch.log_error` wrote to it.
  3. Even when ticked, nothing recorded how the office ended, because breakpad is disabled on all three OS.

  I designed and implemented local diagnostics as the owner asked (design below). Unit tests and the Linux runtime checks pass.

## Part 1: reproduction attempts

Setup: Xvfb :147, gtk3, fresh profile, vi_VN, gdb attached with stops only on fatal signals.
- **Current code:** a hard-linked copy of the shared instdir. Its bundled extension was stale (no ToggleDuplex), so I replaced it with an oxt built from origin/main.
- **beta.5:** `HSTOffice_1.0.0-beta.5_Linux_x86-64.deb`. HEAD returned 200, 199,633,464 bytes, Last-Modified 2026-11-06 23:51. sha256 `9e0ac5aa5bcb9dfbfcf5d668d30b5b1ec721fa12ee2dce65b5cc5e94679caa33`. I extracted it with `dpkg-deb -x` into its own empty directory.

Routes I exercised, in both tabs, with switching between them (tab click and Ctrl+Alt+, / Ctrl+Alt+.):

| Route | Current | beta.5 |
|---|---|---|
| Two Writer docs as tabs (new docs, then two .docx with header, footer and table) | ok | ok |
| Bố cục ▸ Lề trang presets: Hẹp, Chuẩn, Rộng, Đối xứng, Giá trị tùy chỉnh gần nhất | ok | ok |
| Lề trang custom spin fields (+/−, typed value then clicking the other tab while the popup is open) | ok | ok |
| Format ▸ Page Style (.uno:PageDialog) margins, Áp dụng then OK. Clicking the other tab while it is open is blocked (modal) | ok | ok |
| Ruler drag: left/right on the horizontal ruler, bottom on the vertical ruler | ok | ok |
| HST "In hai mặt" (ToggleDuplex), nd30 doc and Party doc (mirrored) | ok | n/a: not in beta.5 (added by c7baeaa) |
| Closing a modified tab with its × (Không lưu, and Lưu for .docx); then margins in the remaining tab | ok | ok |
| Closing the group from the title bar (WM_DELETE), save query per tab | — | ok |

What I noticed along the way, none of it a crash:
- Right after a document opens, the horizontal ruler sometimes shows 0–36 cm. It corrects itself on the next relayout.
- Dispatching an HST document command to the Start Center raises `AttributeError` in `actions.Host.is_writer` (the frame has no document). The runtime check now uses this as its deterministic exception.

Not covered by this environment: real X11 on Linux Mint 22.3 with Cinnamon, kernel 7.0, real GPU, HiDPI, or the user's own documents. With the new diagnostics, the next occurrence will arrive with the signal and the module+offset stack.

## Part 2: why it was empty, and the fix

Evidence:
- `error_report_dialog.py` used `d.check("diagnostics", …, state=False)`.
- `build_payload` drops `diagnostics` unless the box is ticked, and `crash` (recovery facts) lives inside `diagnostics`.
- `error_report_info.recent_log` read `$TMP/hst-office-errors.log`.
- `build-config/*.conf` has `--disable-breakpad`.
- `git diff v1.0.0-beta.5 origin/main` on `error_report_*` is empty, so the reports would still be empty on current code.

### Design (local diagnostics, all three OS)

- **`diag_log.py`** writes the persistent log at `<profile>/user/hst-office/hst-office.log`.
  - It rotates to `.1` at 1 MB, so there are two files and at most 2 MB.
  - Every entry goes through `error_report_filter.scrub` before it is written, so no path, URL, document or user name reaches the disk.
  - Entries:
    - session start and exit (version, build, engine, OS, arch, locale, Python);
    - Python exceptions with tracebacks from every HST UNO entry point (jobs, dispatch, dialogs, options handlers, update, default apps, startup prompts, macOS move): about 45 `traceback.print_exc()` calls became `diag_log.exception(<module>)`;
    - user-visible HST errors (`Host.say(error=True)`);
    - update check failures with their message, and token set-up failures (exception type only).
  - Logging never raises.
- **`diag_crash.py`** handles the session.
  - At OnStartApp it writes the session marker `session.json`. A new `OnCloseApp` job removes it, so a leftover marker means "the last session ended without closing".
  - On Linux and macOS it enables Python `faulthandler`, writing to `last-session.err`.
  - It moves the office's stderr there only when nobody reads it: not a tty, not a pipe, not `--headless`/`--convert-to`.
  - The file is truncated at every start, so it holds one session.
- **`crash_signature.py`** reads what each platform recorded at the next start:
  - **Linux:** the office handler's `Fatal exception: Signal N` / `Stack:` block, reduced to `module +offset` frames below the signal trampoline, plus faulthandler's first fatal signal.
  - **macOS:** the newest `~/Library/Logs/DiagnosticReports/soffice*.ips` (exception, signal, faulting-thread frames).
  - **Windows:** the newest `Application Error` event 1000 for soffice.bin from `wevtutil /f:xml`. This is locale-independent and gives module, exception code and offset.
  - faulthandler stays off on Windows, because it would log every C++ exception.
- **Reports**
  - `error_report_crash` asks after either the office's recovery state or HST's own marker.
  - `diagnostics.crash` = the recovery facts + `Session marker: …` + `Crash signature:`.
  - The dialog's diagnostics box is now ticked by default and still visible, so the user can untick it. "Xem nội dung sẽ gửi" is unchanged.
  - The log comes from `diag_log.recent()`, within the existing limits: 200 lines and 32 KB of the API's 192 KB.
  - The server is unchanged.
- **Privacy:** `docs/PRIVACY.md` and both help pages (`help/lien-he.html` and the website copy) describe the new default and the local log. `scripts/extension_content.py` allows `subprocess` in `crash_signature.py` for wevtutil only, with the same rule as `update_launch`.

Example of a real Linux payload `diagnostics.crash` after `kill -SEGV` (from the runtime check):
```
Session marker: previous session crash (version 1.0.1)
Crash signature:
Fatal signal: Segmentation fault
Office handler: Signal 6 (SIGABRT)
  libc.so.6 poll+0x4d
  libglib-2.0.so.0 g_main_context_iteration+0x33
  libvclplug_gtk3lo.so +0xfb673
  libmergedlo.so _ZN11Application7ExecuteEv+0x6f
  ...
```
The office's own handler turns SIGSEGV into an abort. faulthandler supplies the original signal, and the crash frames start below the trampoline, which here is the `poll` where the kill landed.

### Verification

| Check | Result |
|---|---|
| `python3 -m unittest discover -s tests/unit` | 1022 tests OK (6 skipped), before the last two test edits; `test_diag_log_crash` re-run alone after them: OK |
| New `tests/unit/test_diag_log_crash.py` (redaction, rotation, recent tail, never-raise, Linux/macOS/Windows parsers, marker, keep_stderr, payload caps) | 11 OK |
| `tests/runtime/check-local-diagnostics.py` (Linux, Xvfb): exception logged with traceback; SIGSEGV leaves signal, stack and marker; next start asks; payload has systemInfo, log and signature; no profile path or user | 18/18 PASS |
| `tests/runtime/check-error-report.py`, adapted to the new default (untick path still sends no diagnostics) | 39/39 PASS |
| `check-extensions.py` on the built oxt | PASS |
| `check-doc-links.py` | ok |
| `check-authored-lines.py` | 2 failures, both already on main: `check-workflows.py`, `r1auto/native.py` |

The new and changed authored files are under 200 lines.

Not run on macOS or Windows: the .ips and wevtutil readers are only unit-tested against sample data.

## Cleanup

My Xvfb :147, both office instances and the gdb attaches are stopped. `/var/tmp/hst-margin-crash` is deleted (instdir links, beta.5 extract, runs). The shared tree was not built or modified. Free disk is 18 GB.

## Unresolved questions

1. The real HSTO-000002 root cause is unknown. Is it worth asking the user for `~/.xsession-errors` (Cinnamon) or `journalctl --user` around the crash time? LibreOffice prints its fatal-signal stack to stderr there.
2. Diagnostics are now ticked by default, as the owner asked. This reverses the earlier documented "mặc định tắt" privacy choice, so please confirm it is final.
3. Windows: the event-log signature needs one manual crash test (Application Error event 1000 present, no WER policy blocking it). macOS: one real `.ips` check.
4. faulthandler runs in-process ahead of the office's signal handler. The chained handler still ran (SIGABRT stack printed), but I have not tested an emergency save with open documents under it.

Status: DONE_WITH_CONCERNS
Summary: HSTO-000002 did not reproduce on Linux with current code or the beta.5 deb across every margin route with two tabs, so there is no LibreOffice patch. The report was empty because diagnostics were opt-in and nothing recorded the crash; the new local diagnostics (rotating filtered log, session marker, per-OS crash signature, diagnostics ticked by default) are implemented and verified on Linux in commit 899b837.
Concerns/Blockers: root cause of the user's crash still unknown; ticking diagnostics by default reverses a documented privacy choice (owner asked for it); the macOS and Windows signature readers are unit-tested only; faulthandler chaining was not tested with an emergency save of open documents.

---

## Follow-up: HST document commands in the Start Center

HST document commands run from the Start Center now show a friendly message instead of a raw Python error. The runtime check uses a test-only hook for its exception and is still 18/18.

Branch `fix/start-center-hst-commands` off main 77dde69. Commit `276ea86` (not pushed).

**The bug.** The HST menu is also available in the Start Center. `Handler.dispatch` built `actions.Host` on the Start Center frame, which has a controller but no model. `host.is_writer()` / `is_calc()` then raised `AttributeError: 'NoneType' object has no attribute 'supportsService'`, and the user saw it as a raw error box.

**The fix.** Of the two options, I chose the friendly message because it is simpler. Disabling the commands would need status listeners for every document command, and only "In hai mặt" has one today.
- `dispatch.has_document(frame)` is checked after `_frame_for`. Commands that create their own document, such as the ND30 wizard and the CSV import, still open a blank one first.
- With no document, the existing `dialogs.message_box` shows "Hãy mở hoặc tạo một tài liệu trước khi dùng lệnh này." under the usual title "Công cụ tiếng Việt HST".
  - The new key is `common.noDocument` in `vi.json` and `en.json`.
  - I wrote "tài liệu" rather than "văn bản" because the commands cover both Writer and Sheets.
- This case is expected, so nothing is written to the local log.
- "In hai mặt" was already disabled there by its status listener, which reports no document.

**Test-only hook.** `dispatch.raise_for_test(command)` sits inside the real dispatch entry point, in the same try block as the commands. It raises `RuntimeError("diagnostics test hook: <cmd>")` only when both of these hold:
- `HST_DIAG_TEST_RAISE` equals the command;
- `release_info()["test_mode"]` is true. That comes from the release.json stamp written by `build-extensions.py --update-test-mode`, the same gate as `HST_UPDATE_TEST_URL` and `HST_ERROR_REPORT_TEST_URL`.

The environment variable is read first. Release packages never carry the stamp, so the hook is inert there. `check-local-diagnostics.py` now sets the variable and expects `ERROR dispatch ToggleDuplex: RuntimeError: diagnostics test hook` with a traceback through `dispatch.py`.

**Verification**

| Check | Result |
|---|---|
| New `tests/unit/test_dispatch_no_document.py`: has_document; no-document message with no command run and no log entry; a document runs the command; hook inert without the variable or in a release package; hook raises, is logged and the user is told | 5 OK |
| Full `python3 -m unittest discover -s tests/unit` | 1044 OK, 6 skipped |
| `check-local-diagnostics.py` (Linux, Xvfb, shared instdir hard-linked by `prepare_instdir`) | 18/18 PASS |
| Real office, release-style dispatch of ToggleDuplex in the Start Center | message box "Hãy mở hoặc tạo một tài liệu trước khi dùng lệnh này.", no ERROR or WARNING in the log |
| `check-extensions.py` on a release-mode oxt | PASS |

The test-mode oxt correctly fails `check-extensions.py` as "not for release".

The unit test imports `dispatch` behind a meta-path UNO stub that it removes right after the import, so other tests still see no UNO.

**Cleanup:** my Xvfb :147 and office instances are stopped and `/var/tmp/hst-sc-run` is deleted. Free disk is 17 GB.

Status: DONE
Summary: HST document commands run from the Start Center now show "Hãy mở hoặc tạo một tài liệu trước khi dùng lệnh này." instead of a raw AttributeError. check-local-diagnostics.py raises its exception through a dispatcher hook that only test-stamped packages read (HST_DIAG_TEST_RAISE). Unit tests (1044) pass and the runtime check is 18/18; commit 276ea86 on fix/start-center-hst-commands.
Concerns/Blockers: none
