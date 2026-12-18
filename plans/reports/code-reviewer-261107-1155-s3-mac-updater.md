# Code review: s3/mac-updater (2026-11-07, Asia/Saigon)

## Scope
- Branch `origin/s3/mac-updater` vs `origin/main` (f2e6cbd). Commits: `e506ec0` (fix) and `89299af` (pushed during the review: tests plus help text only).
- Files: `mac_app_location.py` (new), `mac_move_script.py` (new), `update_helper_cmd.py`, `update_helper_scripts_mac.py`, `update_install.py`, `update_outcome.py`, `update_texts.py`, `help/cap-nhat.html`, the smoke test, and the split unit tests.
- About 1.3k LOC added and 0.5k removed (mostly from the test split).
- Checks run in scratch worktrees, which have since been removed:
  - every `tests/unit/test*.py` module: 744 tests on the branch, 719 on main. The only failing module is `test_banner_payload.py`, which fails on main too (see Metrics).
  - `scripts/ci-quality.sh`: rc 0 at e506ec0 and at 89299af (103 commands, 0 failures).
  - shellcheck is installed, so the shellcheck assertions in the tests ran.
- Experiments, with stubbed codesign, spctl, ditto, xattr, osascript and open:
  - the move script run with hostile paths (`'`, spaces, `$(touch PWNED)`, backticks, `;`, Vietnamese text, `"`);
  - a staged copy whose team does not match;
  - the generated Linux and Windows helper text compared byte for byte with main.

## Verified OK (with evidence)
- **(a) Injection.**
  - The AppleScript `"…"` literals only take values that pass `safe_path`, which rejects `"`, `\`, `[[:cntrl:]]`, C1 characters, U+2028 and U+2029. On the Python side, `_path(applescript=True)` rejects the same characters.
  - Values reach the shell through `quoted form of`.
  - Experiment: a path with `HST's $(touch PWNED) \`id\` ;Tiếng Việt Ứng dụng` produced a correct osascript command, and no `PWNED` file appeared. A path containing `"` is rejected in Python. Paths with spaces and `'` copy correctly in the writable branch.
- **(b) Check order.**
  - `--copy` runs `verify` (codesign `--deep --strict` plus TeamIdentifier) and `spctl` on the source before any copy (`mac_move_script.py:16`).
  - `swap` runs `verify "$staged"` before `xattr -dr com.apple.quarantine` (`update_helper_scripts_mac.py:44-50`).
  - Experiment: a staged copy whose team does not match leads to "Staging verification failed", no xattr call, staging removed, no destination.
  - The updater's own `verify` + `spctl` on the image app (`:117`) are unchanged.
- **(d) What gets deleted.**
  - The source on the .dmg and the translocated source are never deleted: `remove` is set only for `kind == "downloads"`, and only after `--copy` exits 0 (`mac_app_location.py:164-170`).
  - `--reopen` deletes only when the path matches `"$HOME"/Downloads/*.app`, passes `safe_path`, is a directory and not a symlink, and `verify "$dest"` passes.
- **(g) Test split.**
  - All 39 original test names are present. 37 bodies are textually identical.
  - `test_shell_syntax` gained a shellcheck assertion, which is stronger.
  - `test_administrator_command_quoting_and_denial` now puts the destination in a missing folder. That change is needed because a missing bundle in a writable folder is now installed without a password. The assertions are unchanged, so nothing was weakened.
  - `update_helper_harness.py` is a verbatim move of the old fixtures.
- **(h) Linux and Windows.** The generated helper text and `argv_for` are byte-identical to main for both OSes. `app_origin` and `ORIGIN` are Darwin-only, and `update_target` runs only on Darwin.
- Dry run: the read-only check runs before `hdiutil` and the password question, and records `readonly`. `finish()` does not relaunch in dry-run mode.

## Critical Issues
None found. I found no shell or AppleScript injection, and no check runs out of order.

## High Priority

**H1. The start-up move offer is dead code on merge, but the shipped help says it exists.**
- `mac_app_location.offer_move_once` (`mac_app_location.py:175`) has no caller in the tree; `git grep` finds only its definition.
- 89299af's `help/cap-nhat.html:60` tells users "Khi khởi động từ những chỗ này … HST Office hỏi một lần cho mỗi phiên bản".
- Scenario: S0 merges s3 before S4 wires the dispatcher, and a user starts 1.0.0 from the .dmg. No prompt appears, which contradicts the help.
- Fix: gate the help sentence on S4, or merge s3 and S4's wiring together. Track this as a release blocker for the help text, not for the code.

**H2. A failure after the user clicks "Chuyển" can be silent (requirement e).**
- `_offer` (`mac_app_location.py:158-172`) runs `cache_dir`, `write_script` (makedirs or open can raise OSError), `copy_argv` → `mac_bundle` (raises ValueError for a path with `"` or `\`) and `_quit_and_reopen` → `spawn` after the click.
- Any exception there is swallowed by `offer_move_once` (`:182-185`), which returns False and shows no message. The once-per-version marker has already been written (`:152`), so the user is not asked again for this version.
- Scenario: the user runs the app from a folder such as `~/Downloads/"Mới"/HST Office.app` (an ASCII `"` in the name), or `~/Library/Caches/HSTOffice` is not writable. The user clicks "Chuyển" and nothing happens: no move, no message, and no prompt again until the next version.
- Fix: once `_ask` returns "go", wrap the rest in `try/except Exception` that shows `move_failed` (fall back to a log path that is known to exist, or omit it), and return True.

## Medium Priority

**M1. Gatekeeper (`spctl`) is assessed on the user-writable source, not on the staged copy whose quarantine flag root then clears.**
- `mac_move_script.py:16` runs spctl on `$source` (in `~/Downloads`, a translocation mount or a /Volumes path) as the user. `swap` then copies again as root and checks only codesign and the team (`update_helper_scripts_mac.py:44`) before `xattr -dr` (`:50`).
- Once quarantine is cleared, macOS never runs the first-launch Gatekeeper assessment on `/Applications/HST Office.app`.
- Scenario: a process running as the same user replaces `~/Downloads/HST Office.app` between the user-side spctl and the root ditto. It substitutes an older build signed by the same team that was never notarized, or whose notarization was revoked. That build passes `verify "$staged"`, lands in /Applications without quarantine, and is never assessed.
- The same gap applies in the updater: spctl runs on the image at a user-owned mountpoint (`:117`), then swap copies as root.
- Requires same-user code execution, but the result is persistent, assessment-free code in /Applications.
- Fix: in `swap`, after `verify "$staged"`, add `spctl --assess --type execute "$staged" >/dev/null 2>&1 || { log_step 'Staging Gatekeeper assessment failed'; return 1; }` before the xattr step. The staged copy is under a root-owned folder, so this closes the race. Keep the pre-check for the early refusal.

**M2. A failed update from a translocated copy may reopen nothing (requirement e).**
- `relaunch` (`update_helper_scripts_mac.py:81-91`) opens `$ORIGIN` only when `[ -d "$ORIGIN" ]`. ORIGIN is the `/private/var/folders/…/AppTranslocation/<id>/d/HST Office.app` path. macOS may tear that nullfs mount down once the app quits.
- In that case it falls through to `$SOFFICE` (`/Applications/HST Office.app`). For a fresh install that failed, that copy does not exist, so the result is "Relaunch unavailable: app missing".
- Scenario: a user on a standard account runs the quarantined app from ~/Downloads (translocated), clicks "Cập nhật ngay", then the password is wrong or the swap fails. The office quits and nothing reopens. The `outcome_*` message appears only when the user starts the app again manually.
- Not verifiable on Linux; add it to the owner's real-Mac list (report item 6 tests the .dmg, not the translocated copy).
- Mitigation: when the translocated ORIGIN is gone, fall back to `open -b <bundle id>`, or show a `osascript display dialog` with the failure.

**M3. The UI thread is blocked for up to 900 s, and the timeout can report a failure while the root copy continues.**
- `copy()` (`mac_app_location.py:113-122`) waits synchronously on the main thread, which the docstring requires. The office does not respond (beachball, "Not Responding" in Force Quit) for the whole copy, including the password dialog.
- On timeout, `launch.cancel` kills the user process group. The root `do shell script` child runs under the authorization trampoline, so it cannot be signalled and may finish later.
- Scenario: a slow external disk image takes more than 15 minutes. The user sees `move_failed`, keeps working in the .dmg copy, and later finds a complete /Applications copy.
- Fix: at minimum, after a non-zero code, check whether `DESTINATION` exists and verifies, and say so. Better: run the copy off the main thread with a progress or modal message.

**M4. A behaviour change for bundles that cannot be written and are not in /Applications.**
- `update_target` (`mac_app_location.py:61-66`) sends every bundle that cannot be written and whose kind is not "applications" (`other`, `user-applications`, for example a managed `/Users/Shared/Apps/HST Office.app`) to `/Applications`.
- Main used to swap such a bundle in place with the administrator password. Now a second copy appears in /Applications, while the original stays old and Dock items, aliases and MDM keep launching it. Each start then offers the update again.
- Fix: redirect only `volume` and `translocated` (and `downloads` when it cannot be written). Keep the in-place administrator swap for `other` and `user-applications`.

**M5. Root runs a script that the user can modify (an inherited pattern, now applied to a second script).**
- `hst-move.sh` is written to the user cache directory and run by root through `do shell script` (`mac_move_script.py:25`), the same way as the existing `hst-update.sh`.
- A process running as the same user can rewrite the file between `write_script` and the password prompt. The user then authorizes arbitrary root code, presented under a legitimate HST Office prompt.
- `write_script` also calls `os.chmod(path)` (`mac_app_location.py:79`) instead of `os.fchmod(handle.fileno())`, which follows a path that may have been swapped.
- This is not a regression of the class, but it is worth a follow-up: before `swap` runs, copy the script as root into a root-owned `mktemp -d` and verify its SHA-256 (passed in the argv); or inline the swap body in the AppleScript.

## Low Priority
- **L1.** `offer_move_once` returns False when an error happens after a question was shown (`:182-185`). S4's dispatcher would then show the next start-up prompt straight away. Return True once `_ask` has been called.
- **L2.** The marker is written before the question appears (`:152`). If `_ask` raises (for example, no frame early in start-up), this version is never offered. The intent "ask again next time rather than never" (`:108`) covers only a failed write.
- **L3.** Test gaps:
  - No unit test asserts that a failed staged verify skips `xattr`; my experiment confirms the behaviour.
  - `MacHarness` has no `xattr` stub, so in updater tests the quarantine removal is skipped silently through `command -v xattr`.
  - No test covers the administrator branch for an existing bundle that cannot be written; CI runs as root, so it probably cannot.
- **L4.** The new outer `except` in `start()` (`update_install.py:169-175`) shows `err_launch` for any exception, including one from `release_info_for` or the download dialog. The wording may not match, but this is better than silence.
- **L5.** `move.log` is opened in append mode on every run and never rotated. `locate` classifies any path containing `/AppTranslocation/` as translocated; that is harmless.
- **L6.** The AppleScript treatment of typographic quotes (U+201C, U+201D) inside string literals is not verified on Linux. The construct is the same one main already uses, so the risk is no worse than before.

## Scout notes and edge cases
- **Volume names:** any path under /Volumes is classed as "volume", so a user's external drive gets the prompt text "tệp cài đặt .dmg". This is cosmetic. When such a drive is writable, the update runs in place.
- **"Mở" with a translocated /Applications original:** the author already lists the possible repeat; the marker limits it to once per version.
- **Fresh `swap` and root:** `swap` can now create `*.app` anywhere when the folder is real (`:34-37`). It is reachable as root only through the authorized osascript, with arguments the script built itself, so this is acceptable.
- **Ownership:** a root `ditto` keeps the source's ownership, so a moved bundle is owned by the user. Later updates still need the administrator password, because `/Applications` is not writable by a standard user. That matches Finder's behaviour.

## Recommended actions
1. H2: show `move_failed` for every exception after the click; return True.
2. M1: run `spctl --assess` on `$staged` in `swap` before clearing quarantine.
3. H1: tie the help sentence to S4's wiring (merge them together), or remove it until then.
4. M4: limit the redirect to /Applications to `volume` and `translocated` (and `downloads` when it cannot be written).
5. Add M2 (a failed update while the app is translocated) and M3 (copy duration and UI freeze) to the owner's real-Mac checklist.
6. Follow-up ticket for M5: run a root-owned, hash-checked copy of the script.

## Metrics
- Unit tests: the branch has 744 tests (main 719). All modules except `test_banner_payload.py` pass on both branches.
  - That module counted as failing in my per-module loop on both branches. Its tail output shows only payload timing lines, so the module likely does not report a result line there; I did not confirm whether it is a real failure. `ci-quality.sh` (which runs every unit module) passed with 0 failures.
  - The updater modules pass at 89299af.
- Linting: shellcheck reports 0 findings on the Darwin and Linux helpers and the move script, through the tests. ci-quality: 0 failures.
- Type and coverage figures: not measured; the repo has no tooling for them.

## Unresolved questions
- Does macOS keep the AppTranslocation mount after the app quits, long enough for the `ORIGIN` reopen (M2)? This needs a real Mac.
- Is S4's wiring of `offer_move_once` planned for the same release as this help text (H1)?
- Should a bundle that cannot be written outside /Applications keep the in-place administrator update (M4)? This is a product decision; I recommend yes.

## Verdict
**MERGE_AFTER_FIXES.**
- Fix before merge: H2 (silent failure) and M1 (spctl on the staged copy).
- Then resolve H1 by sequencing (no code change). Defer M2 and M3 to the real-Mac checklist.
- Security core: no injection; signature, team and spctl checks run before the copy; quarantine is cleared only after a verified staged copy; the .dmg and translocated copies are never deleted.

Status: DONE
Summary: Reviewed e506ec0 and 89299af, with tests and ci-quality green. No injection, and the checks run before copy and before quarantine removal. Two fixes are needed before merge (a silent failure after "Chuyển"; spctl not repeated on the staged copy before quarantine is cleared), and the help text describes a start-up prompt that nothing calls yet.
