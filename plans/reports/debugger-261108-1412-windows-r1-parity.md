# Windows parity of the Mac M2 findings (build 1.0.0) and the toolbar-fix smoke

Date: 2026-11-08. Builds: owner build 42429097550 (9b6c879) for rounds 1–4, then 42451657161 (625dc19) at the
coordinator's request. The extension Python is identical in both commits (`git diff 9b6c879 625dc19 --
extensions/.../python` is empty), so the findings apply to both builds.

## Result first

- **Issue 1 (blank Giao diện) is on Windows too, and its cause is shared with macOS.** It does not appear on a new profile. It appears on
  any profile an earlier HST build registered, which is the owner's case of uninstalling the old version and installing the new one. In that case
  **both** HST Office pages are blank (Giao diện and Mở tài liệu), at every start. The same cause also kills the start-up
  questions on that profile, which is issue 2. A fix is proven on Windows.
- **Issue 2, new profile:** the chain behaves as designed on Windows, with the box both ticked and unticked. On a profile left by an older version it
  never asks, for the same reason as issue 1.
- **Issue 3 (hover) is on Windows too.** The cause is in VCL and shared with every platform. The mac branch fix 2c44ee2 makes it pass on
  Windows.
- **Issue 4 (dark thumbnail) does not reproduce on Windows** with a synthetic PDF built like the signed one.
- **Toolbar fix:** `smoke (commands)` ran 4 times on 42451657161. The command smoke passed 34/34 every time, the office exited cleanly
  with 0 crash events and 0 minidumps. **All 4 jobs are still red** because of a separate, deterministic failure in the step
  "COM automation" ("The method or operation is not implemented.").

## Table

| Issue | Windows result | Evidence (run id, screenshot) | Root cause | Fix |
|---|---|---|---|---|
| 1. Tùy chọn ▸ HST Office pages blank | **Same bug, on profiles from an earlier build.** New profile: both pages draw (dark-pixel share 0.0101 / 0.0073). Profile left by beta.5: both pages blank at start 1 and start 2 (share 0.0000), and `OptionsAppearance` / `OptionsPage` cannot be created | Fresh: 42462634608 `1-fresh-giao-dien-625dc19.png`. Bug: 42462634608 (ui-parity-old-profile) `1-beta5-profile-giao-dien-blank-625dc19.png`, `1-beta5-profile-mo-tai-lieu-blank-625dc19.png`. Fixed: 42464201013 `1-beta5-profile-giao-dien-with-version-fix.png` | **Shared, all platforms.** The bundled extension keeps `<version value="1.0.0"/>` in every build (`extensions/hst-vietnamese-tools/description.xml:6`; beta.5 has the same). `desktop/source/deployment/manager/dp_manager.cxx` `synchronizeRemovedExtensions` re-registers a bundled extension only when its identifier or version string changed, so the old build's UNO component list stays in the profile. `cleanExtensionCache` (`desktop/source/app/app.cxx`) does not help either: `buildid` is `680(Build:1)` in both builds. The Options dialog then builds no page: `cui/source/options/treeopt.cxx:2547-2556` `CreateDialogWithHandler` skips the page when the handler service cannot be created | Proposed commit 403ac63 on branch `test/windows-r1-extension-version-proof` (`scripts/build-extensions.py` `stamped_description`). It stamps the version as `<VERSION>.<release build>.<content number>`, which is reproducible (`--verify-reproducible` yes) and differs per build. Validated with overlay in 42463598015 and 42464201013: pages draw and services are created from start 1. **Not merged into my branch, because the cause is shared with macOS** |
| 2. Start-up question | **New profile: correct.** Box ticked: start 1 welcome, start 2 nothing, start 3 nothing (`Done` set from `ChosenAtInstall=1`). Box unticked: start 1 welcome only, start 2 "Mở tài liệu văn phòng bằng HST Office?", answered Đồng ý with real Tab+Space (`Done=True`, Settings opens, then the Settings hint box), start 3 nothing. **Profile from beta.5: never asked** (start 1 and 2 show nothing; `StartupPromptsJob` cannot be created; at start 1 even the `DefaultApps` schema is missing, so `load_state` gives `Ask=False`) | 42462634608 (ticked, unticked), 42464201013 (all three green with the version fix: carried profile asked once, at start 1, because beta.5 had already shown the welcome). Screenshots `2-ticked-start1-welcome.png`, `2-unticked-start1-welcome.png`, `2-unticked-start2-question.png` | Same as issue 1: stale component registration on upgraded profiles. `Jobs.xcu` binds `org.hst.office.vi.StartupPromptsJob`, a service that beta.5 never registered | Same fix as issue 1. No Windows-only change needed |
| 3. ND30 "Loại văn bản" hover | **Same bug.** Real pointer moves (SendInput) over rows 3/5/7 leave the highlight on row 1 "Công văn". The tooltip shows the list does receive the hover. Down still moves it (1→2) | 42462634608 `3-hover-no-highlight-625dc19.png` (pointer drawn in). With the mac fix overlaid: 42463179454, highlight = row under the pointer 3/3, `3-hover-with-mac-fix-2c44ee2.png` | **Shared, VCL.** `vcl/source/control/imp_listbox.cxx:881-883` `MouseMove` returns unless `IsMouseMoveSelect()`. That flag defaults to false (`:462`) and only `ImplListBoxFloatingWindow::StartFloat` (`:3053`) turns it on. The picker's list is a plain non-dropdown list box (`wizard_type_popup.py`) | mac branch commit 2c44ee2 (fix/mac-r1, not pushed; I tested a cherry-pick on scratch branch `test/windows-r1-mac-hover-fix`). Works on Windows as is |
| 4. Dark signature stamp in Start Center thumbnail | **Not reproduced.** Synthetic PDF (black base-14 Helvetica text rotated 54.7° under ExtGState `/ca 0.1`, page transparency group, two `/Sig` widgets: the same structure as the sample). Opened in HST PDF, "Chỉnh sửa bằng HST Draw", closed: thumbnail stamp band darkest pixel 230 (faint; `/ca` dropped would be 0). Opened in HST PDF again: still 230. A PDF opened only in HST PDF gets the generic icon | 42462634608 (625dc19) and 42460283594 (9b6c879): `4-thumbnail-after-hst-draw.png`, `4-start-center.png`, `4-start-center-9b6c879.png`, `4-opened-hst-pdf.png` | n/a on Windows (the other debugger owns the cause) | none; not touched |

All screenshots are in `/home/office/plans/reports/debugger-261108-1412-windows-r1-parity/`. They contain synthetic content only.

## Proof chain for issues 1 and 2

1. Beta.5 is installed, started once on profile P and uninstalled. Then 1.0.0 is installed (box unticked) and started on P.
   `print-extension-sync-state.sh` shows: buildid equal, installed extension version `1.0.0` = beta.5's, and
   `lastsynchronized` newer than the install. So the sync ran, but it found the extension "unchanged".
2. Start 1 (same soffice.bin pid for 45 s, so there was no restart) and start 2 (new pid): `StartupPromptsJob` False,
   `OptionsAppearance` False, `OptionsPage` False. Both Options pages are blank in the real Options dialog.
3. The same run with only `description.xml`'s version changed (`1.0.0.10000.<n>`, overlay): every service is created
   at start 1, both pages draw at start 1 and 2, and the question comes once. That run therefore confirms the cause.
4. A new profile never has the bug. That is why Linux CI (warm-up + fresh profile) and my first Windows runs passed.

For macOS this is very likely the owner's case too. The profile in ~/Library survives an uninstall, and `1.0.0` is the same in every build. macOS
may add a second way to stay stale (Finder-copied bundles keep the build-time mtime of `share/extensions`, so the sync
may not even run), but the version stamp fixes both. **This lead is for the mac-r1 owner.**

## Elimination

- H "the handler service is missing from the extension": eliminated. It is registered in `hst_office_component.py:31-32`, and it is
  created on new profiles (all fresh runs).
- H "the page builds but its controls are hidden": eliminated. The pixels of the page area are empty and the handler cannot be created.
- H "a sync without restart only stales the first start": partly true (start 1 also lacks the schemas), but not sufficient. Start 2 stays
  broken until the version changes.
- H "the default-apps test wrongly finds HST registered": eliminated. `is_registered` is False when the box is unticked and
  True only through `ChosenAtInstall=1`.
- H "Windows thumbnails drop `/ca`": eliminated for this structure (230 vs 0 in the control render).

## Checks added to CI (branch `test/windows-r1-checks`, pushed)

New matrix scenarios in `.github/workflows/windows-smoke.yml`, in the default lists of every dispatch:
`ui-parity` (box ticked), `ui-parity-unticked`, `ui-parity-old-profile` (beta.5 installed, started, uninstalled, then
this MSI on that profile; Options checked at two starts).

- `tests/runtime/check-windows-startup-prompts.py`: starts 1–3, one question per start, real keys.
- `tests/runtime/check-windows-options-pages.py`: reuses `page_checks` from `check-hst-options-pages.py`, which I refactored with
  unchanged Linux behaviour. It checks every leaf of the HST Office node in the real Options dialog, judged by the page's pixels.
- `tests/runtime/check-windows-nd30-type-hover.py`: real SendInput hover.
- `tests/runtime/check-windows-pdf-recent-thumbnail.py` + `pdf_translucent_stamp_sample.py` (synthetic PDF made at
  run time) + `png_luma.py`.
- Helpers: `tests/runtime/windows_gui.py`, `scripts/windows/print-extension-sync-state.sh`;
  `capture-screenshot.ps1 -WithCursor`.
- `python3 -m unittest discover -s tests/unit`: 975 tests OK.

Expected state today: on 625dc19 `ui-parity` fails only on hover, and `ui-parity-old-profile` fails on pages and question. Both
turn green with 2c44ee2 and the version stamp (proven in 42463179454 and 42464201013).

No `patches/libreoffice` patch was written: no Windows-only product bug was found. No full desktop build was dispatched;
one is needed only to ship the version stamp and 2c44ee2 in an MSI or dmg.

## Toolbar crash fix: `smoke (commands)` on 42451657161 (dispatched from s0/integration, one at a time)

| Run | HST command smoke | Office end | Crash events / dumps | COM automation | Job |
|---|---|---|---|---|---|
| 42461539061 | 34 checks, 0 failed | exit 0 after the test's terminate | 0 / 0 | fail | failure |
| 42461798592 | pass | exit 0 | 0 / 0 | fail | failure |
| 42462072263 | pass | exit 0 | 0 / 0 | fail | failure |
| 42462355586 | 34 checks, 0 failed | exit 0 | 0 / 0 | fail | failure |

The toolbar crash is gone in 4/4 runs (the owner build crashed in 6/7). The COM step fails right after it has confirmed the
ProgIDs, at the first call through `HSTOffice.ServiceManager`
(`scripts/windows/smoke-com-automation.ps1:50-56`): "The method or operation is not implemented." The failure is deterministic and
was already seen on 42446055820 (an earlier build). It is a separate issue that I did not investigate.

## Other observation

On a new profile LibreOffice's own "Tip of the day" opens with the first document window, behind the ND30 wizard in
`3-hover-*.png`. It is not part of the HST start-up chain.

Status: DONE_WITH_CONCERNS
Summary: On Windows, issues 1 and 2 hit any profile left by an earlier HST build. Both pages are blank and nothing is asked, because the
extension version "1.0.0" never changes and LibreOffice keeps the old component registration. This cause is shared with macOS, and a per-build version stamp is proven to fix it. A new profile works as designed with the box ticked and unticked. Issue 3 is the same VCL bug on Windows, and the mac fix 2c44ee2 works there; issue 4 does not reproduce. Permanent checks are added to windows-smoke.yml on test/windows-r1-checks.
Concerns/Blockers: (1) The 4 toolbar smoke jobs are red only because of the separate COM automation failure; the command smoke itself
passed 4/4 with no crash. (2) The version-stamp fix sits on `test/windows-r1-extension-version-proof`; adopting it is a cross-platform decision
for the coordinator and mac-r1, and it needs a full build to ship. (3) Commit 2c44ee2 is not pushed on fix/mac-r1. (4) The new ui-parity
scenarios stay red until both fixes land.

Unresolved questions: Was the owner's "old version" on the Mac beta.5 or an earlier 1.0.0 test build? With the version stamp both cases are
covered. What makes the COM automation step fail?
