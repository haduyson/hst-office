# Phase 03 (T1): macOS updater when the app is not in /Applications

**Stream:** S3 (macOS updater). **Depends on:** nothing; it starts on D1. **Agent wall-clock:** 5–7 h.
**Builds:** no core build (extension Python only). The extension rides CI cycle C1 for the dmg; the real test is on the
owner's Mac.

## Context
- Owner report 2026-11-07 (Mac M2): beta.4/beta.5 replace the *running* bundle. Run from the mounted .dmg (`/Volumes/…`)
  or from an App Translocation path, the bundle is read-only, so the swap fails and the app stays on the old version, silently.
- `extensions/hst-vietnamese-tools/python/hst_office/update_install.py:111` `office_paths()` returns the running bundle,
  and `:127-131` passes it as `app_dest` to the helper (`update_helper_cmd.py`, `update_helper_scripts_mac.py`).
- A failed install should already be reported at the next start (`update_install.py:8`, `update_outcome.py`). The owner saw
  no message, so the helper probably fails before it writes an outcome. Step 1 proves where.
- Release packages never carry the test-mode feed override (`update_fetch.py:11`, `:46-51`), so beta.5 → 1.0.0 through
  "Cập nhật ngay" can only be tested against the real feed, after the installers are published (phase 07).
- beta.5 → 1.0.0 still runs **beta.5's** updater. Users running from the .dmg must drag the app to Applications once. The
  release notes and website say so (phase 07).

## Files owned by S3
- `update_install.py`, `update_helper_cmd.py`, `update_helper_scripts_mac.py`, `update_outcome.py`, `update_texts.py`.
- New `extensions/hst-vietnamese-tools/python/hst_office/mac_app_location.py`: detects the location and moves the app.
- Unit tests `tests/unit/test_update_*.py` that cover these modules, plus the new `tests/unit/test_mac_app_location.py`.
- `tests/runtime/check-update-install.py` and `check-update-install-smoke.py` (macOS dry-run legs).
- **Not owned:** `Jobs.xcu` and the start-up prompt order belong to S4. S3 exports one function,
  `mac_app_location.offer_move_once(ctx)`, which S4 calls first in the start-up sequence.

## Steps
1. **Diagnose (c) first.** In the helper's dry-run mode, reproduce a run from a read-only bundle and find why no outcome is
   recorded, for example the helper exits before writing the outcome or the outcome path is inside the bundle.
2. **(a) Start from a .dmg, a translocated path or ~/Downloads.** Show the Vietnamese prompt
   "Chuyển HST Office vào thư mục Ứng dụng?" (Chuyển / Để sau), once per version.
   - Detect the location: the path starts with `/Volumes/`, or `SecTranslocateIsTranslocatedURL` (Security framework via
     ctypes) reports a translocated bundle, or the bundle is under `~/Downloads`.
   - The original path of a translocated bundle comes from `SecTranslocateCreateOriginalPathForURL`.
   - Move with `ditto` to `/Applications/HST Office.app`. If `/Applications` is not writable, ask for the admin password
     through `osascript … with administrator privileges`.
   - Relaunch the moved copy and quit the current one. Never delete the source on a read-only volume. When the source is
     in `~/Downloads`, move it, do not copy it.
   - If a copy is already in `/Applications`, offer to open that one instead.
3. **(b) The updater installs into /Applications** when the running bundle is not writable, then launches that copy. This
   uses the same admin path as (a).
4. **(c) A failed update says so:** an immediate message where possible, otherwise at the next start with the outcome
   reason and a "Tải về" button (manual download).
5. Code signing: the moved bundle keeps its signature (`ditto` preserves extended attributes). Check that
   `codesign --verify --deep` still passes after the move, and that the quarantine attribute does not re-trigger
   translocation.

## Verification
- The unit tests cover location classification (dmg, translocated, Downloads, /Applications, ~/Applications), the prompt
  shown once, the admin-path selection and outcome writing on every failure branch.
- CI: the `check-update-install-smoke.py` macOS dry-run leg passes on the macOS build of C1, if the runner can run it headless.
- **Owner's Mac (phase 07 checklist, rounds R1 and R2):**
  1. Open the 1.0.0 RC .dmg, start the app from it, and accept the prompt. The app relaunches from /Applications.
  2. Run it again from ~/Downloads: the prompt appears and the move works.
  3. With /Applications locked by a standard account, the admin prompt appears.
  4. Simulate a failed update (the steps are in the checklist): a message appears.

## Risks
| Risk | L × I | Mitigation |
|---|---|---|
| The ctypes calls to the Security framework fail on some macOS versions | M × M | If they fail, fall back to the `/Volumes` and Downloads heuristics, and ask the user to drag the app manually |
| Moving breaks the signature or re-triggers Gatekeeper | L × H | `ditto`, a check that `xattr` has no quarantine flag, `codesign --verify` in the test, and the owner's real-Mac run |
| beta.5 users who run from the .dmg still cannot update to 1.0.0 | certain × M | Not fixable in 1.0.0, because the old updater runs. Release notes, `/diem-moi/` and a website FAQ line tell them to drag the app once |

## Rollback
The extension is shipped as a whole. Revert the S3 commits; the beta.5 behaviour returns.
