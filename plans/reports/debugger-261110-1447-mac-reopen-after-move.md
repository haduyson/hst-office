# macOS: the app does not reopen after "Chuyển" (move into Applications)

Branch `fix/mac-reopen-after-move` (worktree /home/wt-mac-reopen, off origin/main 0c28492), commits 67ca1cb and ab997bb.
Throwaway probe branch: `probe/mac-reopen`.

## Outcome

There were two separate faults. The second one only shows up once the first is fixed.

1. **The quit was refused by the office's own Dock quick starter.** On macOS, LibreOffice always creates the
   quick starter (`desktop/source/app/app.cxx` creates it on macOS even without `bQuickstart`, and
   `ShutdownIcon::GetAutostart()` returns true on macOS). `aqua_init_systray()` then calls `SetVeto(true)`
   (`sfx2/source/appl/shutdowniconaqua.mm:673`). In `Desktop::terminate()` (`framework/source/services/desktop.cxx:189`),
   the frames are closed first and the quick starter is asked afterwards. Its `TerminationVetoException` makes the call
   return False. So a plain `Desktop.terminate()` closes the Start Center, returns False, and leaves the app running
   with no window. `_quit_and_reopen` then took the `not closing` branch and cancelled the reopen waiter. The office's
   own Quit (`Desktop::QueryExit`, app.cxx:640-654) sets `SuspendQuickstartVeto=True` first, which is why Cmd+Q works.
2. **Once the quit worked, the reopened copy crashed at start.** The waiter inherited the office process's
   environment. That environment contains `URE_BOOTSTRAP=file:///…/AppTranslocation/<id>/d/HST Office.app/…` and a
   `PYTHONPATH` that also points into the translocated bundle. `open` passes the caller's environment on, so the
   /Applications copy looked for its UNO bootstrap in the old, now unmounted bundle. It hit SIGSEGV within 1 s, in
   `typelib_typedescription_release ← uno_type_any_construct ← LocaleBackend::getPropertyValue ← Desktop::Init`.
   macOS then showed "HST Office đã thoát đột ngột".

The fixes are in `hst_office/update_launch.py`, which is the one module that starts processes:
- `quit_office(ctx)` sets `SuspendQuickstartVeto=True`, calls `terminate()`, and restores False when the quit is
  refused or raises. This is the same thing QueryExit does.
- `spawn_and_quit(ctx, argv, system)` starts the helper, calls `quit_office`, and cancels the helper when the quit is
  not happening. Both `mac_app_location._quit_and_reopen` and `update_install.launch_and_quit` now use it. The updater
  had the same latent bug on macOS: the update would never install and the app was left windowless.
- `spawn(..., "Darwin")` now starts helpers with a login-like environment: HOME, USER, LOGNAME, TMPDIR and
  `PATH=/usr/bin:/bin:/usr/sbin:/sbin`. This covers every `open` call in the move and update scripts.

Data safety is unchanged. Frames are still closed through `XController.suspend`, so modified documents still get
their save prompt. Cancel there makes `terminate()` return False; the veto is then restored, the waiter is cancelled,
and the running copy stays.

## Evidence (r1-auto-macos on probe/mac-reopen, build 42470998955)

The fixed modules were loaded into the shipped, signed office without touching the bundle. A `sitecustomize`
meta-path override is passed with `open --env PYTHONPATH=…`, and it logs to `~/hst-reopen-probe.log`.

| Run | What it shows |
|---|---|
| 42781613769 | In the product's own context (main thread, start-up job): `before: frames=1 SuspendQuickstartVeto=False` → `plain terminate() -> False; frames=0` → with the veto lifted `quit_office -> True`, and the old process exited within 1 s. The reopen was then tried 3 ways. Attempt 1 (`open` at once, inherited env) and attempt 2 (`open` 20 s later, inherited env) both crashed: 2 `soffice` .ips files, both the LocaleBackend SIGSEGV. Attempt 3 (`env -i HOME USER LOGNAME TMPDIR PATH open`) was running after 20 s. The waiter's env dump shows `URE_BOOTSTRAP` and `PYTHONPATH` pointing into `AppTranslocation/EDACD5D8…`. |
| 42779415872, 42780404432 | First fix only (veto lifted): the quit worked and move.log has "Opening HST Office from Applications", but the reopened pid crashed 1 s after launch (.ips: `procPath /Applications/HST Office.app`, `parentProc launchd`). |
| **42785003541** | Both fixes: `quit_office -> True`, the product's own waiter opened /Applications, **M1 PASS, M2 PASS, `product_reopened_itself: true`**. The default-apps question came on start 2. |
| 42755262981 (baseline, main) | Old code: windowless app with the quick-start menu bar (`M2-no-reopen.png`), and move.log ends at "Move exited with code 0". |

## Hypotheses eliminated

- **A terminate listener in HST code vetoes it:** no Python listener exists. The document-tabs patch listener's
  `queryTermination` is empty. The veto comes from LibreOffice's own quick starter, shown by the A/B above, where the
  only change was `SuspendQuickstartVeto`.
- **Called from inside the modal start-up job or dialog callback:** the call runs on MainThread after the dialogs
  close. With the veto lifted the same call returns True in the same context.
- **The Start Center frame refuses to close:** frames went 1→0 even on the refused call.
- **The helper runs from a translocated read-only path:** the script lives in `~/Library/Caches/HSTOffice/update`, and
  the waiter did run (its log lines are present).
- **The helper is killed with the parent's process group:** it uses `start_new_session=True`. It was cancelled
  explicitly by `launch.cancel` on the False return, and once the quit returned True it survived the exit.
- **The crash is a timing race after the move:** attempt 2 (+20 s, same env) still crashed, and a clean env started
  cleanly.

## Tests

- New in `tests/unit/test_update_launch.py`: a fake Desktop with the macOS veto semantics. The cases are: the veto is
  lifted for the quit; a cancelled save restores the veto; a raising quit restores the veto; the helper starts before
  the quit, stays alive on success and is cancelled on cancel or error; macOS helpers do not inherit
  `URE_BOOTSTRAP`/`PYTHONPATH` and other office variables.
- Adjusted: `test_mac_app_location_offer.QuitAndReopen` now asserts spawn → `SuspendQuickstartVeto=True` → terminate.
- `python3 -m unittest discover -s tests/unit`: 1018 tests OK (6 skipped).

## Recurrence prevention

- M2 in r1-auto should FAIL, not just record, when `product_reopened_itself` is false. The current harness hid the
  bug by reopening it by hand. This is a harness change, not made here.
- Any future `Desktop.terminate()` call in the extension should go through `update_launch.quit_office`.

## Unresolved questions

- Which component sets `URE_BOOTSTRAP` in the office process on macOS. No setter was found in desktop/sal/vcl/pyuno for
  macOS, and it does not matter for the fix. The env is now whitelisted for every macOS helper.
- The fix still needs a real build. The probe validated it on the shipped build through a Python override; no full
  build was dispatched, as instructed.
- `probe/mac-reopen` can be deleted from the remote when no longer needed.

Status: DONE
Summary: The macOS quit was vetoed by LibreOffice's Dock quick starter, and the reopened copy then crashed on an
environment inherited from the translocated bundle. The fix lifts the veto for the quit (as Cmd+Q does) and starts
macOS helpers with a clean environment. M1/M2 now PASS with product_reopened_itself: true (run 42785003541).
Concerns/Blockers: Validated through a PYTHONPATH override on build 42470998955, not a fresh build. The updater path
shares the fix but was not exercised end-to-end.
