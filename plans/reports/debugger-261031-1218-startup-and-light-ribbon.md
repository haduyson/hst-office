# Slow start after the welcome dialog + light ribbon (debugger, 2026-10-31)

## Issue 1 - slow start after closing the welcome dialog

### Root cause (proven)
`WelcomeJob` runs on `onFirstVisibleTask`, which `framework/source/services/frame.cxx` (`XFrameImpl::windowShown`) fires
synchronously inside the first frame's show event, before the Start Center content is built and painted. The job opened a
modal dialog right there, so the Start Center frame stayed blank until "Đóng". Everything the Start Center needs (content,
first paint) ran only after the close.
- Linux/Xvfb: while the dialog is up the Start Center area is black (unpainted); it paints only after close.
- macOS runner (macos-15 arm64, beta.2 dmg, runs 41177279841 / 41175242869): with the shipped code, ONLY the welcome window
  (697x613) exists; no Start Center window at all (black desktop, before-close.jpg). The Start Center window (819x575)
  appears 113-324 ms after the close click, and after that stays a blank grey window for the whole remaining sample
  (26-32 s; a pointer move 6 s later did not paint it either; stddev of the window region stayed 40.1 = blank).
  Normal start without welcome: window at ~2.0 s, painted ~1.1 s later. So the owner's "slow after closing" is real and
  worse on macOS than on Linux. Why the macOS Start Center never paints after a modal opened inside windowShown is not
  fully explained (suspect: nested modal run loop during the initial show); the cure does not depend on it.
- Eliminated: update check (thread, async; with Shown=false and LastCheck recent it does not even start, still blank);
  extension registration / font cache / Python startup (all happen before the dialog); Gatekeeper (shows up as slower
  first window 5.8 s cold vs 2.1 s warm, before the dialog, not after).
- Linux harness artefact found: with no session bus, GTK/dconf autolaunch of dbus costs 3 s per attempt (about 50 s on a fresh profile). Not a product bug; use `dbus-run-session`.

### Fix (commit 31e13e0)
`extensions/hst-vietnamese-tools/python/hst_office/welcome_job.py`: the job returns at once and posts the dialog to the main
loop (AsyncCallback, `DEFER_TURNS = 1`), so the Start Center is built and painted first and appears behind the dialog.
Show-once semantics unchanged (flag still written when the dialog is displayed). Applies to Windows/Linux/macOS (same Python).

### Numbers
| | before | after |
|---|---|---|
| Linux, close click -> Start Center painted | 0.87-0.98 s (3 runs) | 0 s: painted 2.8-3.4 s after launch, 0.3 s before the dialog opens |
| Linux fresh profile: welcome shown / Start Center | 3.8 s / only after close | Start Center first |
| macOS first run, Start Center window | only after close (+324 ms), then blank >30 s | on screen with the dialog (t=4.2-4.5 s), painted behind it |
| macOS warm "welcome again", after close | +113 ms window, blank >26 s | Start Center painted 317 ms after the click (dialog fade) |
| macOS no welcome (2nd run) | window 2.0-2.1 s, painted ~3.1 s | same (2.0-2.5 s) |
| Linux warm no welcome: Writer / Sheets / Slides doc window | 2.15 / 1.42 / 1.43 s | unchanged |
macOS cold vs warm first window: 5.8 s vs 2.1 s (shipped). Windows: not timed; windows-smoke with the overlaid extension passed (run 41177301587, modules import). `check-vi-intro.py` GUI part passes with the change.

Evidence: tests/output/mac-s4, mac-s5 (probe artifacts: samples.csv, shot-*.jpg, before-close.jpg, summary.md),
tests/output/startup-m (Linux logs).

### Tooling added
`macos-startup-probe.yml` + `scripts/macos/startup-probe.sh`, `startup-probe-sampler.swift`, `startup-probe-summary.py`,
`probe-lib.sh`, `probe-profile.py` (workflow_dispatch, checked by check-workflows). Learned: a shell-started app is not
frontmost, so Return goes to Finder; `close_welcome` activates the process through System Events and clicks "Đóng" (works
on the runner). Seeding `Shown=true` in a fresh profile did NOT suppress the dialog on macOS (reason unknown).

## Issue 2 - ribbon must be light

### Root cause (proven)
`vcl/source/control/notebookbar.cxx` `NotebookBar::UpdateBackground()` merges the module colour (Writer #1a85d1, Calc
#3cbc45, Impress #e75729) into the dialog colour at `Office.Common/Misc/NotebookbarColorTransparency` (default 150) and
uses it as the whole ribbon background. Not the doc-tab bar (`lcl_moduleColor` only draws a thin accent), not macOS accent colour.
Reproduced: Linux (blue ribbon + frame, green, orange) and macOS runner (light blue Writer, green Sheets).

### Fix (commit bbe1276)
`hst-defaults.patch`: `Misc/NotebookbarColorTransparency = 255` (data Common.xcu, hunk verified to apply on pristine;
applied to the tree and rebuilt with `make officecfg` + `make postprocess`). `check-defaults.py` asserts it (passes).
No change to `hst-document-tabs.patch`; the tab agent's files untouched.
Result: ribbon = theme dialog colour (Linux #F6F5F4; macOS light grey), identical for all three apps, text dark.
Module colour remains in the doc-tab accent line and icons. Chosen over forcing pure white: dialog colour keeps dark mode readable.
Dark OS mode: Linux (GTK dark theme) ribbon now dark neutral with light text; before it was a dark module tint. macOS: the runner's
`AppleInterfaceStyle=Dark` did not switch the app to dark, so dark mode is unverified there. Windows: same code path and config; not screenshotted.

Screenshots: Linux before/after `tests/output/startup-m/shots/ribbon-{before,after,after-dark}-linux-{writer,calc,impress}.png`;
macOS runner (run 41177282283, artifact copied to) `tests/output/mac-r4/{writer,calc,impress}-{default,override}-{light,dark}.png`
(override = transparency 255 in the profile, equal to the new default). Impress on the runner shows the template picker, so its ribbon is not visible there.

## Commits (all on main)
31e13e0 welcome fix + startup probe; d1352d9, bf834b2, f167a9a, 0f5f2d6, ebcbb79 probe tooling; bbe1276 light ribbon.
ci-quality: clean HEAD worktree 0 failures; in the shared tree 2 failures come from other agents' uncommitted work (shortcut check from locale edits, apply-patches --check "hst-document-tabs not applied" from the tab agent's in-progress source edits).

## Unresolved
- macOS: why the Start Center never painted after a modal-in-windowShown close (>30 s on runner); needs a sample/spindump if it ever reappears.
- Owner's real M2 numbers not available; runner is a VM.
- Ribbon is light grey, not pure white; say so if pure white is required (would need a code change in UpdateBackground).
- Next beta build must be run on the Mac to confirm both fixes with the signed bundle (probe used beta.2 + overlaid extension, ad-hoc re-signed; ribbon via profile override).

Status: DONE_WITH_CONCERNS
Summary: Welcome dialog now opens after the Start Center is painted (Linux + macOS runner verified); ribbon module tint removed via NotebookbarColorTransparency=255 (Linux and macOS runner verified).
Concerns: dark mode on macOS and Windows visuals unverified; the macOS blank-window mechanism not fully explained; shared-tree ci-quality failures belong to other agents.
