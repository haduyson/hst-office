# macOS R1 (test.1.mac, f7bc59c, run 42421261292): owner findings

Branches: `fix/mac-r1` (2c44ee2, product fix, off origin/s0/integration 625dc19) and `probe/mac-r1-startup`
(probe only, never merge). macOS evidence comes from probe runs 42457378713, 42460197104, 42461324070, 42461720119,
42462617704 and 42463536744, all on macos-15 with the run-42421261292 arm64 signed dmg. Local scratch is in
`/tmp/claude-0/-home-office/9b7a3a59-b584-43cf-95a7-4b248497ec7a/scratchpad/macr1/`.

Shared conclusion: the start-up job, the Python component and the option pages all work on macOS. None of issues 1, 2
and 4 reproduce, and the probe found no traceback. Issue 3 is a real bug and it affects every platform, not only macOS.

## Issue 1: no "Chuyển HST Office vào thư mục Ứng dụng?" question

**Verdict: not reproducible with the shipped code.** No product change was made. The likely cause is the by-design
"ask once per version" marker; see the check for the owner below.

Evidence. Each case uses `open` the way Finder does, and System Events lists the windows:
- Mounted volume, no quarantine (run 42457378713). The process ran `/Volumes/HST Office/HST Office.app/...`. `locate()`
  returned `kind=volume` and the window "Move HST Office to the Applications folder" appeared. The runner's UI was English.
- Quarantined dmg, the downloaded-file case (run 42461720119). macOS showed "Verifying…" and then the "downloaded from
  the Internet" prompt. After a click on Open, the app ran from `/private/var/folders/.../AppTranslocation/<id>/d/HST Office.app`.
  `locate()` returned `kind=translocated`, and the question appeared on start 1.
- The owner's setup: Vietnamese macOS, dark mode, a quarantined dmg, and a beta.5 profile left behind after the older
  app was deleted from /Applications. Start 1 showed "Chuyển HST Office vào thư mục Ứng dụng" (screenshot
  `p4-owner/start-1/screen.png`). The stderr of every start had no Python traceback.
- Not the cause: the job registration (Jobs.xcu onFirstVisibleTask → StartupPromptsJob runs; the welcome dialog and
  the move question both appear), the Python loader, the dmg or translocated path (`office_paths()` and `locate()` are
  correct), and `release_info()` (it stamps `1.0.0`).
- By design, `_offer()` writes `~/Library/Application Support/HSTOffice/move-offered` = `1.0.0` after any answer,
  including Esc or the close box. That version is never asked again, and the file survives deleting the app. Only
  test.1.mac stamps `1.0.0`; beta.5 stamped `1.0.0-beta.5`, so an older build cannot have suppressed it.

What the owner can check:
- `cat ~/Library/Application\ Support/HSTOffice/move-offered`. If it prints `1.0.0`, the question was shown and
  answered once on that Mac, perhaps behind the "Verifying…" or local-network prompt. Delete the file and start again
  from the dmg to see it.
- If the file is missing, start once from Terminal to capture stderr:
  `"/Volumes/HST Office/HST Office.app/Contents/MacOS/soffice" 2>~/hst-start.log`, then send that log.
- An HST Office that is already running takes over a second launch. Quit every HST Office before testing.

## Issue 2: no "Mở tài liệu văn phòng bằng HST Office?" question

**Verdict: by design.** Two independent rules suppress the question in the owner's situation.
1. While the app runs from the dmg or a translocated path, `offer_at_startup()` returns False through
   `mac_in_applications()`, so the copy on the dmg is never registered. Probe: `mac_in_applications=false` on volume
   and translocated starts. It becomes True only from /Applications.
2. The old profile still holds the earlier answer. In the probe, beta.5 asked at its second start and the probe chose
   "Để sau", which left `Asked=1, LastAsked=<now>`. test.1.mac then read that same state and stayed silent, because of
   the 14-day snooze. "Đồng ý" would have set `Done=true`, and a later registration found on the Mac also ends the
   question. Deleting the app does not remove the profile at `~/Library/Application Support/HSTOffice/4`.

What the owner must do to see it:
- Move the app to /Applications, using the move question or Finder.
- Quit HST Office and delete `~/Library/Application Support/HSTOffice/4`. This resets the whole profile, including the
  welcome dialog.
- Start once: the welcome dialog appears. Start a second time: the default-apps question appears.
- Without a reset, Tùy chọn ▸ HST Office ▸ Mở tài liệu ▸ "Dùng HST Office để mở tài liệu văn phòng" does the same at once.

## Issue 3: ND30 "Loại văn bản" highlight does not follow the pointer

**Verdict: bug on every platform, not specific to macOS. Fixed.**

Root cause:
- The popup holds a plain (non-dropdown) VCL list box. `ImplListBoxWindow::MouseMove` only moves the selection when
  `IsMouseMoveSelect()` is set (vcl/source/control/imp_listbox.cxx:881-899).
- Only a dropdown's floating list turns that flag on (`ImplListBoxFloatingWindow::StartFloat`, :3053).
- Proof:
  - Linux gen: a local LO 24.2 test (same code) showed hovering never changed the selection, while a click at the
    same spot selected row 7.
  - macOS, shipped build (run 42461720119): the highlight stayed on row 1 across 11 pointer moves.
  - The list did receive the moves: its tooltip appeared, so there is no missing tracking area or focus problem.

Fix (`wizard_type_picker.py`, `wizard_type_popup.py`; Python only, no C++ patch):
- The picker listens for mouse motion on the list. `TypePopup.row_at()` maps the pointer to a row through the list's
  accessible rows, which know the scroll position and row height. `hovered()` highlights that row without choosing it.
  Headings and the border are ignored, and Enter or Tab then take the highlighted row.
- Selecting a row in the lower half made VCL scroll it to the middle (`SelectEntry` → `ShowProminentEntry`), so the
  list ran away under the pointer. Hover now restores the top row with `makeVisible(top)`.
- Unit tests were added in tests/unit/test_nd30_type_picker_keys.py: hover, heading and border, closed list, scroll kept.

Verification:
- `python3 -m unittest discover -s tests/unit`: 978 tests OK (6 skipped).
- Real wizard on Linux gen: each hover lands on the row under the pointer and a click takes that same row.
- macOS (run 42461720119, checkout overlay): the highlight followed the pointer (rows 3 → 12) and the click chose the
  hovered row "Quy chế".
- Windows uses the same VCL and UNO path. It has no separate CI proof.

## Issue 4: Tùy chọn ▸ HST Office ▸ Giao diện blank

**Verdict: not reproducible.** The page, its handler and the other HST page all work on macOS.

Evidence:
- `ContainerWindowProvider` built both pages and `callHandlerMethod("initialize")` returned True. Appearance has a
  heading, 2 radios, 2 previews and a note; DefaultApps has its heading, note and button.
- In the real dialog, clicked in the tree under Vietnamese, dark mode, the old profile and a translocated app (run
  42463536744): "Giao diện" showed both radios, both icon previews and the note. It did the same after moving to
  "Mở tài liệu" and back (`p6-owner/start-4/options-1-giao-dien.png`, `options-3-giao-dien.png`).
- The core "Appearance" page is "Diện mạo" in Vietnamese, so its label does not collide with "Giao diện".

Next step: ask the owner for a screenshot of the blank page, and for the stderr log from the Terminal start above
after opening the page.

## Notes
- The probe workflow lives on `probe/mac-r1-startup` only. It overlaid extension code on the bundle; the macOS bundle
  ships unchecked-hash .pyc, which win over copied .py, so the probe deletes `__pycache__/<module>*.pyc`. The existing
  `startup-probe.sh` "current" variant does not do this, so its overlay never took effect.
- `--accept` makes macOS show a local-network alert, and a quarantined bundle shows a first-open prompt on every
  translocated start. The probe handles both.
- No full desktop build is needed: the fix is extension Python only.

Status: DONE_WITH_CONCERNS
Summary: Issue 3 is fixed on fix/mac-r1 (2c44ee2) and verified on Linux and on macOS CI. Issues 1, 2 and 4 do not reproduce on macOS CI in any launch mode tested; 2 is by design (dmg/translocated copy, plus the old profile's DefaultApps state); 1 most likely is the ask-once marker.
Concerns/Blockers: Issues 1 and 4 need data from the owner's Mac: the move-offered file, a stderr log and a screenshot. The issue 3 fix has no Windows CI proof, though it is the same code path.

Unresolved questions:
- Does the owner's `~/Library/Application Support/HSTOffice/move-offered` contain `1.0.0`?
- Was the blank Giao diện page in test.1.mac or in an older build, and what does it show in a screenshot?

---

## Follow-up (branch `fix/mac-r1-followup`, ba80b5f, off origin/s0/integration 4232b0d)

### Revised root cause of issues 1, 2 and 4: a stale bundled-extension registration
**Verdict: one cause, the same as on Windows. It is fixed by the per-build extension version (403ac63, already in 4232b0d).**

My first owner-setup probe used the beta.5 build from run 42381462878 (141a9f7). That build already contained
StartupPromptsJob, both option-page handlers and the move offer, so its stale registration hid nothing. The published
beta.5 release is 5e49d28 (run 42264935810), and it has none of them. Probe run 42465489581 repeated the owner's
sequence with it: beta.5 release in /Applications, three starts, app deleted, then test.1.mac from a quarantined dmg in
Vietnamese and dark mode.

| | `owner` (test.1.mac as shipped) | `owner-fixed` (same bundle, only description.xml version changed to 1.0.0.10000.probe) |
|---|---|---|
| Start 1 | no window, no move question | "Chuyển HST Office vào thư mục Ứng dụng" |
| Option handlers | createInstance of OptionsAppearance / OptionsPage = None | both created, initialize = True |
| Giao diện, Mở tài liệu | blank, screenshot std-dev 0 (`p7-owner/start-4/options-1-giao-dien.png`) | full pages |
| DefaultApps state at start 1 | Ask=False: the schema is missing, so load_state falls back to never ask | Ask=True |
| Start from /Applications (start 4) | nothing | default-apps question ("HST Office" window) |

This reproduces all three owner reports. The cause is a profile left by a build whose bundled extension had the same
version "1.0.0". dp_manager does not re-register it, so the new components (StartupPromptsJob, OptionsAppearance,
OptionsPage) and the defaultapps.xcs schema are never registered. Changing only the extension version fixes everything
from start 1. The move-offered marker theory is withdrawn.

For builds already handed out: deleting `~/Library/Application Support/HSTOffice/4` (the whole profile) works around it.
Any build that includes 403ac63 fixes it without a reset.

### A. Default-apps question per release (product change, every OS)
- **Design:**
  - `defaultapps.xcs` gains `Release` (string). `for_release(state, release)` treats Asked and LastAsked stored for
    another release, or for none, as not asked.
  - `Done` stays for good. A registration found on the machine still sets Done.
  - The snooze and MAX_ASKS apply within one release. `offer_at_startup` reads the release from the package stamp
    (update_fetch.release_info; "" if unknown, so the stored counts are kept).
  - The one-modal chain and the not-in-/Applications rule are unchanged: nothing is read or written before the macOS
    copy is in /Applications.
- **Platforms:** Windows and Linux get the same shared code. On Windows, the installer checkbox (ChosenAtInstall)
  still ends it for good through is_registered.
- **Unit tests:** new `tests/unit/test_default_apps_release.py` (10 tests). The full suite ran 1012 tests, OK, 6 skipped.
- **Runtime check:** an HST Linux install with this branch's extension bundled, in a fresh profile under Xvfb, with
  Welcome Shown and Asked=1, LastAsked=now:
  - Release absent (older version): question shown.
  - Release=1.0.0-beta.5: question shown (screenshot `macr1b/case-beta5.png`).
  - Release=1.0.0: no question, snoozed.
  - After "Để sau" on a beta.5 state with Asked=2, the stored state is Asked=1, Release=1.0.0.

### B. Clicking the parent node "HST Office": not blank, no change
- cui `OfaTreeOptionsDialog::SelectHdl_Impl` returns early for a category node (treeopt.cxx:1270), so the previous
  page stays shown.
- Runtime check on Linux (HST install, Xvfb): with "Mở tài liệu" and later "Giao diện" shown, clicking "HST Office"
  kept that page (`macr1b/opt-1-parent.png`, `opt-2-parent-after-giao.png`). A plain open restores the last page, and a
  parent click keeps it.
- The blank page the owner saw is the stale registration above, not the parent node.

Status: DONE
Summary: Issues 1, 2 and 4 on the owner's Mac come from the stale bundled-extension registration left by the beta.5 release profile. It is reproduced on macOS CI and fixed by the per-build extension version (403ac63). The default-apps question now counts per release (ba80b5f, pushed). The parent-node hypothesis is refuted: the page is not blank.
Concerns/Blockers: Builds handed out before 403ac63 still need a profile reset (`~/Library/Application Support/HSTOffice/4`) on Macs that had an older HST Office.
