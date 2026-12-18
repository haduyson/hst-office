# S3 macOS updater: report (2026-11-07)

Phase: `plans/261107-1049-hst-office-1-0-0/phase-03-t1-macos-updater.md`. Worktree `/home/wt-s3-macupd`, branch `s3/mac-updater`.

## Outcome
(a), (b) and (c) are implemented and covered by unit tests. `scripts/ci-quality.sh` passes: 103 commands, 0 failures.
It still has to be tested on a real Mac (list below).

## Diagnosis (first task)
- **Dry run, read-only bundle: why no failure outcome is recorded.**
  - `update_helper_scripts_mac.py:88` (origin/main) treats any bundle it cannot write as "needs administrator": `if [ -w "${SOFFICE%/*}" ] && [ -w "$SOFFICE" ]`.
  - In dry-run mode, that administrator branch logs the osascript command and then returns success at **`update_helper_scripts_mac.py:100` (`return 0`)**.
  - The helper therefore exits 0, and `finish()` (`update_helper_scripts.py:91`) records a failure only when the status is not 0.
  - Upstream of that, `update_install.py:130` passes the running read-only bundle as `app_dest` (taken from `office_paths()` at `:127`).
- **Real run on beta.5 (simulated with stubs).**
  - The swap gets a useless administrator password prompt, then `ditto` fails on the read-only volume.
  - The record is a misleading "bộ cài báo lỗi (mã 1)".
- **What the owner actually hit (beta.4 → beta.5).** beta.4's helper had no failure recording at all; `record_failure` and `update_outcome` first shipped in beta.5 (commit 1645256). So the failure was silent. This cannot be fixed for users who are still on beta.4/beta.5: their old updater runs.
- **Reproducing test.** `tests/unit/test_update_helper_mac.py::test_read_only_bundle_records_a_failure_even_in_dry_run`. Against origin/main's extension code it fails with `0 != 1`, and the log shows `DRYRUN install: osascript ...`. `test_update_install.py` also fails on main.

## Changes
- **`update_helper_scripts_mac.py`**
  - `install_update` refuses a destination that is not writable and is under `/Volumes/*` or `*/AppTranslocation/*`. It sets `FAIL='readonly'` before attaching the image or asking for a password, so dry runs report this too.
  - `swap` can install into a destination that does not exist yet (its folder must be a real directory). It clears `com.apple.quarantine` only on the staged copy, after the codesign and TeamIdentifier check.
  - `relaunch` reopens `$ORIGIN` (the copy that was running) when an install elsewhere failed.
  - `safe_path`, codesign `--deep --strict` + TeamIdentifier and `spctl` are unchanged; every path is quoted.
- **`update_helper_cmd.py`**
  - New `app_origin` parameter, written into the script as `ORIGIN=`.
  - New shared `mac_swap()`, `mac_path()` and `mac_bundle()`.
- **`update_install.py`**
  - On macOS the target is `mac_app_location.update_target(bundle)`. That is `/Applications/HST Office.app` when the bundle is translocated, or when it is not writable and not in /Applications. A bundle in /Applications still uses the administrator swap in place.
  - The outer `except` in `start()` now shows the `err_launch` message (with "Tải về") instead of only a traceback.
- **`update_outcome.py` / `update_texts.py`**
  - New code `readonly`, with vi and en texts.
  - Texts for the move prompt: "Chuyển HST Office vào thư mục Ứng dụng?", buttons Chuyển / Để sau. When a copy already exists: "Mở bản đó…?", buttons Mở / Để sau. The failure message points to `move.log`.
- **New `mac_app_location.py`**
  - `offer_move_once(ctx)` is the export for S4's dispatcher. It returns True when a question was shown, never raises, and returns False off macOS. Call it on the main thread after start-up.
  - The offer is made once per version; a marker in `~/Library/Application Support/HSTOffice/move-offered` records it.
  - The copy runs through `update_launch.spawn` and is waited for, with a 900 s timeout.
  - A waiter then reopens `/Applications/HST Office.app` after `Desktop.terminate()`. Cancel at a save prompt stops the waiter.
  - A copy in ~/Downloads is removed after the quit, and only once the copy in /Applications has passed the signature and team check. A copy on the .dmg or a translocated copy is never removed.
- **New `mac_move_script.py`**
  - `MAC_MOVE` shell template with modes `--copy`, `--reopen` and an exit code for unknown modes.
  - `--copy` first runs codesign + team + `spctl` on the source, refuses an existing destination, and uses osascript `with administrator privileges` when /Applications is not writable. A cancelled password dialog exits 2, which is silent.
- **Tests**
  - New: `test_mac_app_location.py`, `test_mac_move_script.py`, `test_update_install.py`, and new cases in `test_update_helper_mac.py`.
  - The read-only recording, the install into a missing destination and the reopen of the original copy are covered by unit tests.
  - `test_update_helper.py` (598 lines) had to be split because `check-authored-lines.py` limits every changed `.py` file to 199 lines. The split gives `test_update_helper.py`, `test_update_launch.py`, `test_update_helper_linux.py`, `test_update_helper_mac.py` and the shared `update_helper_harness.py`. All 39 original tests are kept, plus 3 new ones.
  - The admin-path test now uses a missing parent folder, because a missing bundle in a writable folder is now installed without a password.
- **`check-update-install-smoke.py`** has a new Darwin-only leg: a read-only bundle records `readonly`. It needs no real dmg, because the refusal happens before `hdiutil`.

## Deviations
- **No `ctypes` / `SecTranslocate*`.**
  - `scripts/extension_content.py` forbids `ctypes` in every extension module except the USB token worker, and only some modules may use `subprocess`. I do not own that file.
  - Translocation is detected from the path (`/AppTranslocation/`), which is the phase's own risk fallback.
  - Consequence: the original location of a translocated app is unknown. The translocated copy is copied but its original (for example in ~/Downloads) is not deleted.
- **One extra new file**, `mac_move_script.py`. It was needed because of the 199-line limit; it is in S3's domain and no other stream touches it.
- **No LibreOffice patch.** `series` and the workflows are unchanged. The phase file was not edited, because the brief says not to touch `/home/office`.

## Tests run
- Every `tests/unit/test*.py` module passes. That includes the new and split updater modules: 42 helper tests, 19 tests across `test_mac_app_location` and `test_mac_move_script`, 4 tests in `test_update_install`, and `test_update_outcome`.
- `python3 -I tests/runtime/check-update-install-smoke.py` (Linux): 0 failed.
- The full Darwin and Linux updater scripts and the move script pass `sh -n` and `shellcheck`. These checks run inside the tests whenever shellcheck is installed.
- `bash scripts/ci-quality.sh`: rc 0. That covers check-authored-lines (17 files, 0 failures) and check-extensions (the .oxt policy).

## Owner must check on a real Mac (R1/R2)
1. Open the RC .dmg and start the app from it. The prompt appears once; choose "Chuyển".
   - The app quits and reopens from /Applications.
   - `codesign --verify --deep --strict "/Applications/HST Office.app"` passes.
   - `xattr "/Applications/HST Office.app"` shows no `com.apple.quarantine`.
   - The app is not translocated on the next start (no prompt).
2. Start it from ~/Downloads after the Finder has quarantined it (a translocated path).
   - The prompt says "một vị trí tạm của macOS" and the move works.
   - The ~/Downloads copy stays, which is expected now that `ctypes` is not allowed.
3. Run a non-quarantined copy from ~/Downloads: after the move, that copy is deleted.
4. With a standard account (/Applications not writable), the administrator password dialog appears.
   - Cancel shows no error.
   - A correct password moves the app.
5. If /Applications already has HST Office, the prompt offers "Mở" and opens that copy.
6. Update test, after 1.0.0 is published and the next version is out: run 1.0.0 from the .dmg and click "Cập nhật ngay".
   - The new version lands in /Applications and opens.
   - Simulate a failure (for example, deny the password with a failing install): the old copy reopens and the "Chưa cài được…" message appears at its start.
7. During the move, the UI waits (it may beachball) until the copy finishes. Check that this is acceptable; it took 10–30 s in estimates, not measured.

## Next steps
- **S4:** call `mac_app_location.offer_move_once(ctx)` first in the start-up dispatcher, on the main thread after start-up, and treat True as "a prompt was shown".
- **S0:** merge `s3/mac-updater`. Docs, help and release notes may mention the move prompt and the "readonly" message; I did not change docs.

## Unresolved questions
- Should S0 allow `ctypes` in `mac_app_location.py` (in `scripts/extension_content.py`), so that `SecTranslocateCreateOriginalPathForURL` can find, and delete, the original ~/Downloads copy of a translocated app?
- A translocated app whose original is already in /Applications (quarantined but not moved by the Finder) is offered "Mở bản đó", which opens the same translocated copy. This happens at most once per version. Is that acceptable, or should the move script also clear quarantine on the existing copy?
- The macOS dry-run leg of `check-update-install-smoke.py` still needs a signed dmg for its main leg (`hdiutil` + codesign). It runs only in windows-smoke today; a macOS CI leg is a workflow change owned by S0.

Status: DONE_WITH_CONCERNS
Summary: (a)/(b)/(c) are implemented and tested, and the dry-run cause is identified (`update_helper_scripts_mac.py:100`, `return 0` in the administrator branch). The concerns are that the ctypes translocation lookup was dropped because of the extension policy, and that the owner's real-Mac check is still pending.
Branch: `s3/mac-updater`, commit `e506ec0` (fix(update): update and move the macOS app when it runs from the disk image).

## Follow-up after the coordinator's decisions (commit 89299af)
- **Decision 1 (no ctypes):** kept. `help/cap-nhat.html`, macOS row: an update from the .dmg or a temporary location is installed into Ứng dụng and opened there; there is a once-per-version move prompt; the original copy in Downloads may remain after moving a translocated app.
- **Decision 2 ("Mở"):** e506ec0 already behaved this way. The waiter `--reopen <pid> /Applications/HST Office.app` is spawned, `Desktop.terminate()` quits this copy, and then `open "/Applications/HST Office.app"` runs by path. The quit comes first on purpose: opening the app while this office runs would hand off to the running instance. New tests pin:
  - the target path, for the .dmg, translocated and ~/Downloads origins;
  - the spawn-then-terminate order;
  - the waiter being cancelled when the quit is cancelled;
  - no xattr change on the existing copy.
- **Decision 3:** the macOS smoke CI leg is deferred.
- **Checks:** `ci-quality.sh` rc 0 (103 commands, 0 failures).

## Review fixes (code-reviewer-261107-1155): commits 2685d9f, a8e2967
- **H2:** every failure after "Chuyển" shows a Vietnamese message: a script that can't be written, a path rejected by the path rule, a failed copy, a spawn error, or a timeout.
  - `offer_move_once` returns True once a question was shown.
  - The marker is written only after the question was answered, so an error before the question leaves the version to be offered again at the next start.
- **M1:** `swap` runs `spctl --assess` on the staged copy after codesign + team and before `xattr`. This covers both the updater and the move.
  - Tests: a failed staged codesign, team or spctl check skips xattr and installs nothing, including for a fresh install.
  - The harness now stubs `xattr`.
- **M4:** only a non-writable volume bundle (the .dmg) or a translocated bundle goes to /Applications. `other`, `user-applications` and ~/Downloads are updated in place, with the administrator password when needed.
- **M3:** the copy runs on a worker thread behind "Đang chuyển HST Office vào thư mục Ứng dụng…". After 15 minutes the user is told the copy may still be finishing, and it is not killed.
- **M5:**
  - The move script goes into a folder that is checked to be a real folder owned by this user. The folder is set to 0700 through its open handle, and the file gets `fchmod` 0700.
  - The root step (`admin_command`, used by both the updater and the move) copies the script into a fresh root-owned `mktemp -d` folder. It runs that copy only if its SHA-256 equals the digest Python passed in the argv, and removes the folder afterwards.
  - Tested end to end with an osascript stand-in, including a script modified after it was written, which is never run, and digest validation.
- **Low:**
  - `move.log` is capped at 256 KiB, with one `.1` kept.
  - The catch-all in `update_install.start()` now shows the new `err_unexpected` text.
- **M2 fallback:** on a failed update the helper reopens the running copy, then /Applications, then the `.hst-old` backup. If none exists, a macOS notification tells the user to install manually. `--reopen` also notifies when the moved copy can't be opened. The original path of a translocated app stays unknown (no ctypes).
- **H1:** the help sentence is kept; S0 merges S3 and S4 together.
- **Not done (not owned):** `update_launch.write_helper` still calls `os.chmod(path)`. The root-side digest check now covers the updater script as well.
- **Checks:** `ci-quality.sh` rc 0 (105 commands, 0 failures; check-authored-lines 19 files, 0 failures). `check-update-install-smoke.py` (Linux): 0 failed. Commit 2685d9f was tested on its own.
- **Added to the owner's real-Mac list:**
  - (M2) a failed update from a translocated copy: what reopens, or whether the notification appears;
  - (M3) how long the copy takes, and whether the progress message keeps the window responsive;
  - the administrator password dialog for the hash-checked root step, for both the update and the move.
