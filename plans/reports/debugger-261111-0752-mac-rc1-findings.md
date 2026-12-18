# macOS RC1 findings: launcher probe and r1-auto

Branch `fix/mac-rc1-findings` (worktree /home/wt-mac-rc1, off origin/main 797fe85, 5 commits, pushed). Not merged.

## Outcome

- One real product bug. When HST Office is already running, a launcher hands its request to the office through a second soffice. That soffice waits until the request has been processed, and HST Slides first shows Impress's modal template dialog ("Lựa chọn mẫu"). So the second soffice stays as a second HST Office in the Dock, the launcher stays for 30 s, and then the soffice is orphaned. Fixed in LibreOffice: `patches/libreoffice/hst-ipc-new-document-no-wait.patch`. **Verifying it needs a new full build; none was dispatched.**
- Users can quit. Every "office closed" failure came from the harness, and so did the M3 veto and the download timeout.
- Verified on build 42929304060 (green, signed):
  - r1-auto run 42944258769 succeeded: M1–M3 and M5–M8 PASS, M4 SKIP (owner review), old-profile 24/24 PASS with the DMG restored from the cache.
  - Launcher probe run 42944255205: 36 PASS. The 2 FAILs are the product bug above, which this build predates.

## Findings

| # | Failure | Verdict | Evidence | Fix | Verified run |
|---|---|---|---|---|---|
| 1 | More than one office process after three launchers | **Product bug.** The launchers do not use `open -n`, and the probe counted correctly. | In processes.log (probe run 42938224519), `soffice --impress` (PID 1605, child of the HST Slides launcher 1602) was still alive 26 s after the presentation had opened, and `lsappinfo` showed 2 HST Office apps in the Dock. In three-apps.png the template dialog is open. When Esc closed the dialog, the forwarding soffice and its launcher exited at once (runs 42942189394 and 42943914444: Dock 2→1, launchers 1→0). Cause: the second instance waits for `InternalIPC::ProcessingDone` (officeipcthread.cxx:812/1145), and Impress creates the new presentation synchronously behind its template dialog. Writer and Sheets hand over in about 2 s. | The office answers a module-only request (`--writer/--calc/--impress`, no files) as soon as it is queued (`*waitProcessed = bDocRequestSent && !bModuleStartOnly`). Requests with files still wait. This also stops the single pipe thread from being blocked during the dialog. The patch applies cleanly (`apply-patches.sh --check`); the launcher source is unchanged. | **Needs a new build.** Probe run 42944255205 on 42929304060 (no patch) still FAILs, as expected. |
| 2 | Launcher left running | **Product bug (same cause as 1).** | Launcher 1602 waited out `kForwardTimeout` (30 s) on its blocked child, then exited and left the soffice orphaned (PPID 1). | Same patch: the child exits within about 1 s, so the launcher exits too. | Needs a new build. |
| 3 | "office closed" ×4 | **Harness bug.** Users can quit. | **Probe profile:** `--terminate_after_init` returns (app.cxx:1421) before `SynchronizeExtensionRepositories` (app.cxx:1544), so the seeded extension settings (`Welcome/Shown`, `ErrorReport/AskAfterCrash`) were dropped. The Welcome modal stayed open behind the documents (top-window list in run 42943021139), and Quit is refused while a modal is open (upstream vclnsapp.mm:315). **Cascade:** each forced kill (SIGTERM is `ACT_EXIT`, so no OnCloseApp) made the next cold start ask "Lần trước HST Office bị đóng đột ngột" (quit-refused screenshots in run 42942189394). **Quit method:** the old probe also used a plain `terminate()`, which the Dock quickstarter vetoes. **Product path:** Cmd-Q and the Dock's Quit go through `Desktop::QueryExit`, which lifts that veto. | Profile created by a full headless start (`--convert-to`). The probe quits with the Quit Apple Event, like a user. `AskAfterCrash=false` and Impress `NewDoc/AutoPilot=false` are seeded; the template dialog is switched on over UNO only for the hand-over check and closed with Esc (checked over UNO). Frames, top windows and the process table are logged whenever a quit is refused. | Probe 42943914444 (on 42918033788) and 42944255205 (on 42929304060): all quit checks PASS. |
| 4 | M3 CloseVetoException | **Harness bug**, not the welcome deferral. | The modal in shell-docx.png is the crash question, not the welcome. It appeared because M2's `close_owned` sent SIGTERM to the default-profile office, so the next start of that profile (M3's DefaultSession) asked the crash question over the .docx, and the close was vetoed. | `close_owned` sends the Quit Apple Event first (20 s), then signals. `DefaultSession.stop` waits up to 20 s for a clean exit. The shared `_terminate` (hst_gui, hst_gui_macos) sets `SuspendQuickstartVeto` before `terminate()`. | r1-auto 42938228941 (on 42918033788) and 42944258769 (on 42929304060): M3 PASS. |
| 5 | old-profile download timeout | **Infrastructure.** | office.hasontech.vn served about 23 kB/s to GitHub's macOS runners (28 of 288 MB in 20 min, twice). | `scripts/macos/fetch-verified-dmg.sh` tries three sources in order: an `actions/cache` entry keyed by the sha256; the beta.5 build's signed artifact (run 42264935810, `actions: read` only, 3 tries × 10 min); the hosting once, resumable, giving up below 100 kB/s within 60 s. Only a sha256 match is accepted. The step limit is 45 min. | 42938228941: fetched from the artifact in 13 s, sha verified, cache saved. 42944258769: restored from the cache. |

## Elimination path

- **"The probe counts wrongly":** ruled out. `ps` shows a real second soffice as a child of the Slides launcher, and `lsappinfo` showed 2 apps.
- **"The launcher uses `open -n`":** ruled out. The cold path uses `NSWorkspace openApplicationAtURL`; the running-office path uses `posix_spawn soffice --<module>`.
- **`--headless` forward to hide the Dock icon:** tried in commit ac696a1. The probe's headless check in run 42939806410 still counted 2 apps in the Dock. Reverted in 913426a.
- **"The quickstarter veto keeps users from quitting":** ruled out. Quits passed via the Quit Apple Event once no modal was left over.
- **The Welcome deferral (`_Later`) as the M3 modal:** ruled out by the screenshot.

## Files changed

- Product: `patches/libreoffice/hst-ipc-new-document-no-wait.patch` and `patches/libreoffice/series`.
- Probe: `scripts/macos/app-launchers-probe.sh` and `scripts/macos/app-launchers-probe.py`.
- r1-auto harness: `tests/runtime/hst_gui.py`, `tests/runtime/hst_gui_macos.py`, `tests/runtime/r1auto/mac_access.py`, `tests/runtime/r1auto/default_session.py`.
- Download: `scripts/macos/fetch-verified-dmg.sh` and `.github/workflows/r1-auto-macos.yml`.
- Tests: `tests/unit/test_fetch_verified_dmg.py` and `tests/unit/test_macos_app_launchers.py`.
- Gate: `python3 -m unittest discover -s tests/unit` passed (1155 tests, OK, skipped=10); `scripts/check-workflows.py` reported ok.

## Recurrence prevention

- On a refused quit, the probe now logs top windows, frames, the process table, and a screenshot. A hidden modal can no longer pass for a product bug.
- The probe asserts one HST Office in the Dock (via `lsappinfo`), not just one process. This catches the second-icon bug directly.
- Harness quits follow the user's Quit path everywhere. A forced kill no longer cascades into later checks.

## Unresolved questions

1. **Full macOS build:** the patch needs one. After it, re-run the launcher probe; the 2 remaining FAILs should pass.
2. **Beta.5 artifact expiry:** the artifact expires on 2026-11-20. After that the cache (evicted after 7 days unused) is the only fast source. Should a non-draft mirror be kept, e.g. a pre-release asset? That needs `contents: write`, which the workflow policy forbids.
3. **Welcome hidden behind documents:** on a first-ever start through a launcher, the deferred Welcome can end up behind documents opened later and block Quit until it is answered. This is upstream modal behavior, not changed here; it needs a UX decision.
4. **Branch history:** it contains the reverted headless attempt (ac696a1 → 913426a); squash on merge.

Status: DONE_WITH_CONCERNS
Summary: The launcher findings (1, 2) are one product bug: the hand-over soffice waits behind Impress's template dialog. It is fixed by an LO patch that needs a full build to verify. Findings 3–5 were harness or infrastructure bugs; they are fixed and verified green on 42929304060 (r1-auto 42944258769; probe 42944255205 has only the 2 FAILs that wait for that build).
Concerns/Blockers: a full macOS build is needed to verify the patch (not dispatched); the beta.5 artifact expires on 2026-11-20 and only the cache covers it after that.
