# Windows RC1 r1-auto failures on build 42929299711 (main 797fe85)

Date: 2026-11-11 (Asia/Saigon). Branch `fix/windows-rc1-r1` (worktree `/home/wt-win-rc1`, from origin/main 3ce40ed), pushed, not merged.

## Outcome

Only one of the five failures is a product defect that blocks the RC (W15). One is a product crash that only automation can trigger (W12 close). The other three are harness or environment problems. None of them came from the 797fe85 patch set:

| Item | Root cause | Kind | Fix |
|---|---|---|---|
| W12 | The print step never found the print dialog, because UI Automation lists an owned dialog under its owner window. The check then closed the viewer over UNO with the dialog still open, and the office crashed. | Harness bug, plus a product crash when automation closes the viewer under its print dialog | Harness: find the dialog and its controls. Product: `hst-pdf-viewer-print-frame-lock.patch` |
| W13 | The stamp-centroid alignment (bf45b06) counted the red subpixel fringes of Windows Draw text as stamp. It shifted the image by (10, 23) px, which moved the watermark off the reference pixels. | Harness regression | Align only on solid red strokes |
| W15 (150%) | `PriorityHBox::Resize` calls `GetParent()` on a null `dynamic_cast` of a stale child entry while another thread closes the document. | Product, inherited from upstream | `hst-priority-hbox-disposed-children.patch` |
| W16 (100%) | Explorer sometimes loses a double-click right after the office closes its last document: no process starts at all. | Flaky environment, not a product race | Retry the input only when nothing was launched, and keep the evidence |
| smoke `commands` | The probe loaded `update_config.py` by file path, so its `from . import diag_log` had no parent package. | Harness bug | Import `hst_office.update_config` as a package module (no bytecode written) |

The Skia alpha patch, toolbar background, version-everywhere and diag_log changes are all cleared. Section "Eliminated" gives the evidence.

## Series lines to append (I did not edit `series`)

```
hst-priority-hbox-disposed-children.patch
hst-pdf-viewer-print-frame-lock.patch
```

Fresh-tree apply check (`fresh-apply2.sh`) with both lines appended: last line `0`. The outdirs were deleted afterwards. `tests/unit/test_patch_series_complete.py` fails on `fix/windows-rc1-r1` until these lines are appended. That is expected, because the rule forbids editing `series` there. With the lines appended (branch `ci/windows-rc1-r1-build`) the whole suite is OK.

## Timeline (ICT)

- 11-10 15:53: desktop-windows 42786113915 builds cb4cb7a, before the 9 new patches.
- 11-11 02:35: r1-auto 42886812301 (full run on cb4cb7a). W12 and W15 at 150% already die with DisposedException and exit 255. W13 Draw mean is 232.2 (passes; this harness has no alignment).
- 11-11 04:45: commit bf45b06 adds stamp-centroid alignment to `pdf_metrics.py`.
- 11-11 05:20: r1-auto 42913625813 is green, but it ran **W16 only** with an extension overlay. It was not a full baseline. No full Windows run has ever passed W12.
- 11-11 07:10: desktop-windows 42929299711 builds 797fe85.
- 11-11 09:36: r1-auto 42947181746 fails W12 at both scales, W13 at both scales, W15 at 150% and W16 at 100%. windows-smoke 42947178135 fails the `commands` scenario.
- 11-11 10:49 to 12:37: my runs with ProcDump attached: 42955213065, 42959783025, 42959797026, 42963658080 (probe), 42966474721. Without a debugger: 42962026395, 42966987907. windows-smoke run: 42955276785.

## Evidence per item

### W15: crash closing Writer after print preview at 150%

- Reproduced in 4 of 4 runs at 150% (42947181746, 42955213065, 42959783025, 42959797026) and once without ProcDump (42962026395, exit 255). It passes at 100%. The old build cb4cb7a crashed the same way (42886812301), so this is not a 797fe85 regression.
- ProcDump full dump, run 42955213065:
  - Main thread: `WM_SIZE -> SalFrame::CallCallback -> ... -> VclContainer::setLayoutPosSize -> SetPosSizePixel -> ImplCallResize -> [mergedlo RVA 0x214903f] -> vcl::Window::GetParent`. The access violation reads address 0x10, and `this` (rcx) is 0.
  - Request thread: `SwXTextDocument::close -> SfxBaseModel::close -> SfxFrame::DoClose -> VCLXWindow::dispose -> ... -> SfxToolBoxControl::disposing -> InterimItemWindow::dispose -> ComboBox::dispose -> vcl::Window::dispose -> SendMessageW`. SendMessageW releases the SolarMutex.
- I disassembled `mergedlo.dll` from MSI 42929299711. RVA 0x2148e30 is `PriorityHBox::Resize`: the `m_bInitialized` test, the `Initialize()` call, the loop over merged children, then two loops over `m_aSortedChildren` (+0x48/+0x50). The first loop tests the `__RTDynamicCast` result before calling `GetParent`. The reverse loop (`-0x8(%rbx)`) calls `GetParent` (0x1820cc630) before `test %rsi,%rsi`. This matches the source line `if (pWindow->GetParent() != this)`, which runs before `if (pWindow)`.
- Mechanism: `m_aSortedChildren` keeps raw `IPrioritable*` from the first layout. A child disposed and deleted during the cross-thread close stays in the list, `dynamic_cast` returns null, and the call dereferences null. 150% makes the ribbon narrower than its groups, so the loop reaches that entry. This is the same class of crash as the earlier `hst-sidebar-toolbox-images-closing-frame` fix.
- Fix: `Resize` touches only the entries that are still in the box's current child list (compared by address, never dereferenced) and null-checks the cast. Syntax-checked against the series headers.

### W12: PDF viewer print, then the office dies at `frame.close(True)`

- History: W12 has never passed on Windows. Every earlier run ended with exit 255 at close (42744370109, 42748674627, 42755266944, 42475460387, 42473486667, 42886812301, 42947181746). It is not a regression.
- `print-timeout.png` (run 42959783025) shows the print dialog "In" on screen. `print-timeout.log` lists only the desktop's top-level windows, so the dialog is not among them, because UIA puts an owned window under its owner. The check timed out, pressed Escape, and closed the viewer over UNO with the dialog open.
- Probe branch `probe/w12-close-under-print` (run 42963658080) closes the viewer over UNO while its print dialog is open. It crashed at both scales with exit 255. ProcDump stack: `PrintJobAsync -> Printer::ImplPrintJob -> [print code after the dialog] -> access violation writing 0x1c0`. This proves the crash mechanism.
- Harness fixes in `native_print.py`:
  - find the dialog among the owners' children;
  - read the printer box value from its Edit child (the ComboBox is named "Máy in");
  - find the driver's save dialog controls by automation id;
  - cancel the dialog on failure;
  - record a screenshot, the window list and the dialog tree as evidence.
- With these fixes and no product change, W12 passes at 100% and 150% on 42929299711, both with ProcDump (42966474721) and without (42966987907). Measured means: viewer 230.9, print 229.0, thumbnail 235.8.
- Product hardening (`hst-pdf-viewer-print-frame-lock.patch`): the print controller holds an action lock on the viewer frame until the job ends. A `close()` during printing then gets a `CloseVetoException` instead of a crash, and the frame closes itself when the lock is released from a user event. The upstream framework handles a loading frame the same way.

### W13: Draw watermark "not drawn" (mean 254.6)

- The watermark is drawn. I cropped `draw.png` from the old build (42886812301) and the new build; they look identical.
- Measured offline with the current harness:

  | `draw.png` from | Raw mean | Aligned mean | Shift |
  |---|---|---|---|
  | old build | 232.2 (pass) | 254.7 (fail) | (9, 22) |
  | new build, 100% | 231.9 (pass) | 254.6 (fail) | (10, 23) |
  | new build, 150% | 232.2 (pass) | 254.7 (fail) | (9, 22) |

  The new build passes as soon as the image is not shifted.
- Cause: the red mask also catches the 1 px red fringes on the black title glyphs (Windows Draw export uses subpixel text). On the new 150% image, 340 fringe pixels were found at y 89–112. They pulled the centroid away from the stamp.
- Fix: count a red pixel only when its four neighbours are red too. Results:
  - Windows Draw: shift (0, 0), mean 231.9 / 232.2.
  - macOS print: still (-24, -23), mean 231.8 (run 42944258769 evidence).
  - macOS Draw: (0, 0).
- Two unit tests were added to `test_r1_auto_watermark.py`. They fail on the old code.
- Verified on CI: W13 passes at both scales (42959783025, 42966987907).
- The Skia alpha patch is not involved: the viewer path gives the same 230.9 on both builds.

### W16 at 100%: "sheets xlsx double-click closing: NO WINDOW"

- 30 closing routes have launch tracking (runs 42911362894, 42913625813, 42947181746, 42955213065, 42959783025). Two failed: 42947181746 (sheets, 100%) and 42955213065 (slides, 150%).
- In both failures the closing office exited at 0.70 s and 0.77 s. Passing routes show 0.45–3.55 s. After that, **no launcher or office process started at all** for 25 s.
- In the 28 passing routes a launcher always started at 1.08–3.91 s, right when the double-click input completed (input_seconds 1.1–3.9).
- No HST process ran, so the product cannot have dropped the request. The office's single-instance pipe was not involved either, because the old office was already gone. This is lost Explorer input (flaky), not a product race.
- Earlier runs without launch tracking had the same NO WINDOW sporadically on other builds: writer in 42908098750, sheets in 42904434711.
- Harness fix: if no new process appears within 5 s of the double-click, double-click again and record `input_lost`.
- Verified: W16 passes at both scales in 42959783025 and 42966987907. No retry was needed in those runs.

### windows-smoke `commands`

- `check-update-policy.py` loaded `update_config.py` with `spec_from_file_location`. The new `from . import diag_log` raised "attempted relative import with no known parent package".
- New helper `update_policy_office.load_extension_module()` imports `hst_office.<name>` from the extension's `python` directory with `sys.dont_write_bytecode` set, so no `__pycache__` lands in the install. The product's relative import is unchanged.
- Verified: windows-smoke 42955276785 (`["commands"]` on 42929299711) passed.

## Eliminated

- **hst-skia-alpha-rect-blend.** W13 viewer and print paths are unchanged (230.9 and 229.0), and the Draw image passes without the misalignment.
- **hst-pdf-viewer-toolbar-background, hst-version-everywhere, diag_log.** The W12 and W15 crashes reproduce on cb4cb7a, which predates them. Neither stack contains their code.
- **hst-ipc-new-document-no-wait** (not in 797fe85). In W16, no process started, so no IPC took place.
- **Release mismatch and the Vietnamese default check.** Every item records `vi/vi/vi` and passes that check.

## Monitoring and prevention

- r1-auto-windows now attaches ProcDump to every soffice.bin by default (input `procdump`, script `scripts/windows/attach-procdump.ps1`). This captures the original fault, which otherwise ends as exit 255 without a WER dump. Stacks go into `crash/office-crashes.log`; dumps go into a separate 3-day artifact. `procdump=false` runs without a debugger.
- On Windows, the print path finally exercises the real dialog. Its failures now leave a screenshot, the window list and the dialog's UIA tree.
- The cross-thread close class has now crashed in three places: SidebarToolBox, CommandPopup and PriorityHBox. A broader audit of `Resize` and DataChanged handlers that keep raw child pointers is advisable.

## Verification

- `python3 -m unittest discover -s tests/unit`:
  - `fix/windows-rc1-r1`: 1157 tests, 1 expected failure (`test_patch_series_complete`, because the series lines are not appended);
  - `ci/windows-rc1-r1-build` (series appended): OK, 10 skipped.
- `scripts/check-workflows.py`: OK.
- Harness-only results on build 42929299711 (no ProcDump, run 42966987907): W12, W13 and W16 pass at 100% and 150%.
- Product fixes: desktop-windows 42966526654 (ref `ci/windows-rc1-r1-build` = `fix/windows-rc1-r1` + the series lines) — not built on CI. The coordinator cancelled this build at 14:31 ICT before it started, merged `fix/windows-rc1-r1` (a6d9e7f) into main together with the two series lines, and moved verification to one combined RC1 build at main. Both patches pass the fresh-tree apply check and a syntax compile against the series headers. The W15 fix and the W12 frame lock are therefore not yet proven on a Windows build.

## Files

- `/home/wt-win-rc1/patches/libreoffice/hst-priority-hbox-disposed-children.patch` (new)
- `/home/wt-win-rc1/patches/libreoffice/hst-pdf-viewer-print-frame-lock.patch` (new)
- `/home/wt-win-rc1/tests/runtime/r1auto/native_print.py`
- `/home/wt-win-rc1/tests/runtime/r1auto/pdf_metrics.py`
- `/home/wt-win-rc1/tests/runtime/r1auto/open_routes.py`
- `/home/wt-win-rc1/tests/runtime/r1auto/open_routes_windows.py`
- `/home/wt-win-rc1/tests/runtime/check-update-policy.py`
- `/home/wt-win-rc1/tests/runtime/update_policy_office.py`
- `/home/wt-win-rc1/tests/unit/test_r1_auto_watermark.py`
- `/home/wt-win-rc1/.github/workflows/r1-auto-windows.yml`
- `/home/wt-win-rc1/scripts/windows/attach-procdump.ps1` (new)
- `/home/wt-win-rc1/scripts/windows/print-office-crashes.ps1`

Other branches: `probe/w12-close-under-print` (the probe only; do not merge) and `ci/windows-rc1-r1-build` (series lines only, for the CI build).

## Unresolved questions

1. The two product patches (W15, W12 frame lock) still need the combined RC1 build at main. Then run r1-auto-windows on it (default procdump=true, and once with procdump=false) and windows-smoke `-f install_paths=true`. W15 at 150% is the decisive check: it failed in 5 of 5 runs before the fix.
2. Why Explorer sometimes loses a double-click right after the office closes its last document is not explained. A plausible cause is that the deletion of the `.~lock` file refreshes the folder view, but I did not prove it. The retry covers it, and the input_lost rate should be watched.
3. Other `Resize` and DataChanged handlers that keep raw child pointers may be exposed to the same cross-thread close. No audit was done.

Status: DONE_WITH_CONCERNS
Summary: Root causes proven. W15 is an upstream null dereference in PriorityHBox::Resize during a cross-thread close (dump and disassembly), fixed by a new patch. W12 is a harness that never found the print dialog, then closed the viewer under it; the crash is proven by a probe and hardened by a frame-lock patch. W13 is a harness alignment regression. W16 is lost Explorer input (2 of 30 routes; no process started). The smoke probe used a file-path import. All harness-only items pass on 42929299711 at both scales, and the commands scenario passes.
Concerns/Blockers: the product patches are unverified on a Windows build, because the build was cancelled by the coordinator for the combined RC1 build. The unit suite on fix/windows-rc1-r1 alone fails test_patch_series_complete until the two series lines are appended (done in the merge).
