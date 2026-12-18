# Suite failures: update-lock, digital-signature, dialogs-writer, update ports

Branch `fix/suite-failures` (worktree /home/wt-suite-fix, based on origin/s0/integration 1ea91fb, pushed; merges cleanly
with the current integration head, no shared files). Five commits:

| Commit | Item |
|---|---|
| 8bb89d2 fix(test): check the update entry of the ribbon's menu under the update lock | 1 |
| 6426f71 fix(test): sign the existing PDF through Draw in the digital-signature check | 2 |
| 2b434c8 fix(test): free ports by default for the update runtime checks | 4 |
| c99a764 fix(test): let the full Writer dialog run finish and pass | 3 |
| 89db432 fix(test): report missing signing tools as BLOCKED instead of skipping | S0 add-on |

Runtime: `cp -a` of /home/office/upstream/libreoffice/instdir (built 15:08 today) with this branch's extension unzipped into
`share/extensions/hst-vietnamese-tools`; Xvfb :263 and :264. All of those were stopped and the copies deleted afterwards.

## 1. update-lock: ribbon "Kiểm tra cập nhật…" not greyed

**Cause (harness, not product).** The ribbon has had no "Kiểm tra cập nhật" button since 29f74bb: the entry moved to the
ribbon's ≡ menu (patches/libreoffice/hst-ribbon-hst-commands.patch, `popupmenu/notebookbar.xml`). The check was still
clicking the fixed point x=954 (old tests/runtime/check-update-lock.py:84 `extension_tab_shot`) and judging the last text
item of whatever tab opened (`ribbon_last_item_enabled`). The new "Nhà phát triển" tab now sits at that point, so the
check read "Tùy chọn", which is always enabled. Screenshot evidence: under the lock the ≡ menu has 10 entries with
"Kiểm tra cập nhật HST Office" left out, and with the check allowed it has 11. The product already honours the lock
there: LibreOffice popup menus hide disabled entries.

**Fix.** New tests/runtime/update_lock_ribbon.py. It finds the ≡ popup as the X window that opening the menu maps, then
counts its text lines. The check requires `allowed == locked + 1`. `command_enabled` moved there too. docs/UPDATE_ADMIN.md
now says the ≡ menu entry is hidden; it used to describe a greyed ribbon-tab button. Same ports treatment as item 4
(`--uno-port/--http-port`, formerly 22843/22844).

**Before/after.** 16 checks, 1 failed ("ribbon button … greyed out (enabled=True)") became 15 checks, 0 failed
("entries locked=10 allowed=11").

## 2. digital-signature: `AttributeError: getCurrentController` (check-digital-signature.py:345)

**Cause (harness).** It failed on the last format, `existing.pdf`. A visible PDF load now opens the HST PDF viewer
(hst-pdf-viewer.patch, `OpenPdfInViewer` defaults to true). `loadComponentFromURL` then returns the viewer component,
which has `getFrame` but no `getCurrentController`. This check exists to sign through Draw's File ▸ Chữ ký số.
Signing in the viewer is covered by check-pdf-viewer.py.

**Fix.** The signing office runs with `/org.openoffice.Office.HSTPdfViewer/Viewer OpenPdfInViewer=false` (the existing
option). `load_visible` reports a component without a document model as "not loaded" instead of crashing, and the
status-bar loop guards against that. The 500-line script is split into signature_dialogs.py, signature_documents.py and
signature_verdict.py. The names check-pdf-viewer.py and usb_token_harness.py load (`signing.*`) are still re-exported.
This also clears the existing `check-authored-lines` failure on this file.

**Before/after.** Crash at :345 (rc 1) became all 8 rows PASS (odt…pptx, pdf, pdf-export), tampered-odt rejected (BROKEN),
wrong PIN re-prompted, cancel leaves no signature, rc 0. The run used pyHanko from a scratch venv.

## 3. dialogs-writer: hang after `table-rows`, `autofit-real` failure

- **Hang, cause.** Table Properties reopens on the tab used last. After table-rows that is "Hàng" (Row), and a
  Text Wrapping radio set on the never-shown "Bảng" tab is not applied. Proof: with `select_tab(0)` first, the undo
  question appears; without it, it never does. So `table-wrap` raised "the undo history prompt did not appear" at
  dialogs_writer_table_cases.py:144. main() had no per-group handling, and the `finally` called `Office.stop()` →
  `Desktop.terminate()`, which never returns while the modified document's save question is up (faulthandler:
  hst_gui.py `stop`, indefinitely).
- **Hang, fix.** The wrapping checks select the Table tab (`table_tab`). `Office.stop()` waits at most 60 s for
  `terminate()`, then ends the process. A failing group is now reported (`Checks.error`), the documents it left are
  discarded, and the next groups still run.
- **autofit-real, cause.** The harness runs as root and writes `autofit-real.docx` with `with_autofit_mark`. On a fresh
  work dir that file is root-owned 0644, so soffice (hstbuild) opens it read-only and none of the 37 marked edits land.
  It passed only on re-runs, where the file already existed with hstbuild as owner (proven by deleting the file:
  `'1'` vs `'x1'`). **Fix:** chown the copy to the build user (dialogs_writer_autofit_real_cases.py).
- **Two more failures the hang had hidden**, both in group `autofit` ("the column grows while typing"):
  1. `insert-table` saves "remember dimensions" (4 columns) and then tries to clear it with Cancel. The dialog forgets
     the dimensions only on OK (`HstStoreDimensions`). It now clears them with OK and asserts the defaults are back.
  2. After `find`/`find-others`, the width was read after a fixed 0.6 s, before the refit landed, because UITest delivers
     the keys asynchronously. The check now waits for the refit (≤5 s). The 1000×6 test still times the refit itself.
- **Before/after.** Full run hung after table-rows (killed at timeout), and autofit-real alone failed 1 check. Now the
  full run on a fresh work dir finishes in one process: 202 checks, "all checks passed", rc 0.

## 4. Fixed ports in update-install / update-notify / update-outcome

**Cause.** `UNO_PORT, HTTP_PORT` were module constants: notify 22091/22092, install 22094/22093, outcome 22095/22096.
22093 was held by another session's soffice during this work.

**Fix.** `--uno-port/--http-port` (update_test_gui.add_port_options) default to `hst_gui.free_port()`, and the help text
names the former port. Outcome also sets install's ports, because install's manifest URL uses `HTTP_PORT`. To stay within
199 lines, the shared window helpers moved to update_test_gui.py. install's policy setup now reuses
`notify.install_policy(..., flags)`.

**After.** notify 11/0 failed, install 17/0, outcome 13/0, lock 15/0, all on free ports while 22093 was taken.

## S0 add-on: silent skips → BLOCKED

- check-digital-signature: missing token tools, pdfsig or pyHanko now gives `BLOCKED` with exit 2. With `--allow-skip`
  you get the old behaviour: exit 77 for missing token tools, and pyHanko is optional. `signature_verify.verify_pdf`
  treats a missing verifier as invalid unless `allow_missing` is set, and `missing_verifiers()` was added. Tested: without
  pyHanko it returns BLOCKED, rc 2.
- check-pdf-viewer: missing tools give BLOCKED with rc 2 before any office starts, unless `--no-signing` or
  `--allow-skip`. Tested with an empty PATH.
- check-usb-token-setup: BLOCKED with rc 2; `--allow-skip` gives 77. Both tested as hstbuild.
- CI: no workflow runs these three checks; `grep` of .github/workflows and scripts found no runner and no handling of
  exit 77. So nothing can turn CI red and there is nothing to install there. usb_token_macos_* is untouched.

## Repo checks

- tests/unit: all 94 unittest files pass (within ci-quality).
- scripts/ci-quality.sh: 110 commands, 1 failure: `scripts/check-workflows.py` reports "windows-smoke.yml: smoke: use
  explicit bash for fail-fast pipelines". This branch changes nothing under .github or that script, so the failure
  already exists on integration (S2 area).
- scripts/check-authored-lines.py: 87 files, 0 failures. It had 1 before: check-digital-signature.py.

## Findings outside the four items (not fixed)

1. **Product: AutoFit to Contents does not refit while typing in tables created with 3 or more columns.** 2 columns
   work, and Optimal Width works when run by hand. Probe on a clean profile: a 3- or 4-column table keeps its column
   width 4 s after typing. Likely cause (code reading): the refit in `sw/source/uibase/wrtsh/hsttableautofit.cxx:70,73`
   (from hst-dlg-insert-table.patch) spans `GetTabSortBoxes().front()` to `.back()`. `SwTableSortBoxes` is
   `o3tl::sorted_vector<SwTableBox*>` (sw/inc/swtable.hxx:108), which is ordered by pointer, not by position, so the
   selection is two arbitrary cells. Patch proposal (C++, needs a build slot): take the first box as
   `rTable.GetTabLines().front()->GetTabBoxes().front()` and the last as `GetTabLines().back()->GetTabBoxes().back()`,
   descending through `GetTabLines()` while the box has no start node. Keep the
   `aStart(*first->GetSttNd(), 1)` / `aEnd(*last->GetSttNd()->EndOfSectionNode(), -1)` lines. Then add a 3-column case to
   `check_autofit_typing`.
2. check-pdf-viewer on this shared build fails in `pdf_viewer_stamps.py:25` (`KeyError: 'RenderRedPixels'`): the shared
   tree does not contain hst-pdfium-bgrx-colour.patch yet (series line 178). The build is behind the branch; this is not
   caused by the add-on.
3. check-dialogs-writer still uses fixed port 22979. It was not in scope; it would take the same free-port option.

## Leftovers

The scratch folder `…/scratchpad/suitefix` holds logs and screenshots (198 MB, no instdir). An empty-purpose `venv`
subfolder there could not be removed because a local hook blocks the path; it is safe to delete by hand.

Status: DONE_WITH_CONCERNS
Summary: All four suites and the add-on are fixed in five separate commits and pushed on fix/suite-failures. update-lock,
digital-signature, the full dialogs-writer run and the three update suites are green, unit tests pass, and the
authored-lines check is clean.
Concerns/Blockers: Item 1 was a stale harness, not a product bug (the ribbon entry is in the ≡ menu and is hidden under
the lock). A real product bug was found: AutoFit to Contents does not refit tables with 3 or more columns (C++ patch
proposal above, needs a build slot). The ci-quality failure in check-workflows (windows-smoke.yml) is not from this branch.

## Follow-up: AutoFit refit with 3+ columns (branch fix/autofit-columns, pushed)

Branch from origin/s0/integration 08cc3ac. Commits:
- 027b2e6 fix(writer): AutoFit to Contents refits tables of three or more columns
- feacf73 fix(test): free port by default for the Writer dialog checks

**Series line (appended last):** `hst-table-autofit-whole-table.patch`

**Cause.** `AutoFitState::Refit` (sw/source/uibase/wrtsh/hsttableautofit.cxx:66-73, from hst-dlg-insert-table.patch)
spanned its cursor from `GetTabSortBoxes().front()` to `.back()`. `SwTableSortBoxes` is
`o3tl::sorted_vector<SwTableBox*>` (sw/inc/swtable.hxx:108), which is ordered by address, so the selection ran between
two arbitrary cells and could leave out the column being typed in. **Fix (new patch):** the cursor runs from the table
node's first cell (`SwNodeIndex(*pNode, 2)`) to its last cell (`EndOfSectionNode(), -2`), in document order.

**Regression case.** `check_autofit_columns` (3 and 4 columns, run inside the `autofit` group).
- Before (shared build): 4 columns fails in 2 of 2 runs. 3 columns passed in both of those runs, but failed in an earlier
  probe; whether it fails depends on allocation order.
- After: both pass in 2 of 2 runs. The full check-dialogs-writer run on the patched build passes 206 checks, rc 0.

**Build slot** (as hstbuild, `flock -o build/locks/lo-make.lock`, 17:39:21–17:44:01):
1. The series state was checked with this branch's scripts/apply-patches.sh --check, i.e. the integration series plus the
   new patch.
2. instdir was copied, the patch applied, and `make sw.build Library_merged` run. Only program/libswlo.so changed.
3. The patch was reverted (the source compares byte-identical) and the same targets rebuilt. The relinked libswlo.so is
   byte-identical to the pre-slot one.
4. The series state at release equals the state at start.
- Note: the shared tree is at a consistent prefix, with 173 of the 195 integration patches applied. The other 22 (msi,
  pdfium colour, ribbon scaling, style preview, …) are not applied there. None of them touch hsttableautofit.cxx. A
  first slot attempt at 17:37 that required the full integration state aborted before changing anything.

**Port.** check-dialogs-writer.py `--port` defaults to a free port (formerly 22979).

**Checks.** ci-quality: 115 commands, 1 failure, which is check-authored-lines on four files of other streams
(render-banners.py, template_layout_cases.py, test_banner_test_mode.py, test_ribbon_scaling.py). They are already on
integration and this branch doesn't touch them. Unit tests pass.
