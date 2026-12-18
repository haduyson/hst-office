# Windows office crash on document close (r1-auto W4, W9, W12)

Branch `fix/windows-close-crash` (worktree /home/wt-win-close-crash, commit 9082f89, off origin/main 0c28492, pushed).
Probe branch `probe/win-close-crash` (throwaway, remote only; its local worktree is removed): r1-auto-windows.yml with
ProcDump attached to every soffice.bin, plus a W9 manual-close mode.

## Outcome

There are two separate root causes. Both are proven from full dumps written at the original fault, and each has its
own patch.

| Item | Root cause | Manual (non-UNO) close hits it? |
|---|---|---|
| W9 (0xC0000374) | The feature search list box is deleted twice when its view frame closes while the search is still open. This is an upstream bug. | Not reproduced. X button, Ctrl+W and Alt+F4 with the popup open: the office survived all three (run 42781778730). |
| W4 (exit 255) | During a close from another thread, the ribbon collapse ladder reloads the command images of a SidebarToolBox from a closing view frame whose frame interface is already empty. The fault is a null dereference. This path is HST-specific. | No. It needs the main thread to pump messages in the middle of a close, which happens only when the close runs on another thread (UNO bridge, automation). |
| W12 (exit 255) | Not captured. With ProcDump attached it did not crash in 3 runs (42779319665, 42781778730, 42881243888). | Unknown |

Severity: release blocker for automation and UNO clients, including scripts and tools that drive HST Office from
another process. No crash is seen for ordinary hand use.

Exit 255 with no dump is explained by the dumps: the first fault (an access violation) reaches the office's own
handler (sal/osl/w32/signal.cxx). That handler faults again and calls `exit(255)`. With a debugger attached, Windows
hands the first fault to the debugger before the handler runs, and that is how the dumps were written.

## W9: double delete of the feature search

Stack (ProcDump full dump, run 42779319665; the same stack on build 42786113915 in run 42881243888; also in the WER
minidumps of 42755266944 and 42758385884):

```
ntdll!RtlpFreeHeapInternal -> RtlReportCriticalFailure        (c0000374)
ucrtbase!_free_base
mergedlo!<member dtors>                                        (exports: ChartView_get_implementation+0xc8f5/+0xe35e)
mergedlo!~CommandListBox (2nd)    SfxResId+0x192b
mergedlo!CommandPopupHandler::PopupModeEnd   SfxResId+0x1e53
mergedlo!SalInstancePopover::ImplPopDown -> signal_closed
mergedlo!~SalInstancePopover
mergedlo!~CommandPopupHandler/~CommandListBox (inlined in viewfrm.cxx)
mergedlo!SfxViewFrame::~SfxViewFrame+0xbd     (m_pCommandPopupHandler.reset())
SfxViewFrame::Close <- SfxFrame::DoClose_Impl <- SfxBaseController::dispose <- SfxBaseModel::close
swlo!SwXTextDocument::close <- binaryurp request thread
```

After the heap error, ProcDump continued the process. The second `~CommandListBox` then faulted at `call [rax+10h]`
with rax=0, which is `release()` through an interface the first destruction had already cleared.

Mechanism, from the source:
1. `CommandPopupHandler::PopupModeEnd` deletes the list box with `mpListBox.reset()`.
2. `~SalInstancePopover` pops a popover down if it is still in popup mode, and popping down calls `signal_closed()`.
3. A `std::unique_ptr` does not clear itself in its destructor. So when `~SfxViewFrame` destroys the handler while
   the search is open, the closed signal deletes the list box that is already being destroyed.

In W9 the harness timed out (no UNO accessibility) before it pressed Escape, so the popup was still open at
`doc.close()`. Upstream 26.8 has the same code.

## W4: ribbon image reload from a closing frame

Stacks (run 42779319665; the same in 42781778730 and on build 42786113915 in 42881243888):

- **Main thread ("VCL Main").** WndProc → `SalFrame::CallCallback` (resize) → `VclBox` layout → `ToolBox::DataChanged`
  → SidebarToolBox handlers (exports `SidebarPanelBase::updateModel+0x1a42/+0xa0b`) → `GetImageForCommand` →
  `GetXGraphicForCommand+0x83`, `mov rax,[rcx]` with rcx=0. That is `rxFrame->getController()` on an empty frame
  reference.
- **Request thread.** `SfxBaseModel::close` → `SfxBaseController::dispose` → `SfxFrame::DoClose_Impl` →
  `~SidebarChildWindow` → `SidebarController::disposing` → `ResourceManager::disposeDecks` → `vcl::Window::dispose`
  → vclplug_win (`SendMessage` to the main thread, SolarMutex released) → blocked in `osl_acquireMutex`.

Mechanism, from the source:
1. `SfxBaseController::dispose` calls `SetFrameInterface_Impl(empty)` and then `DoClose_Impl()`.
2. While the request thread waits, the main thread runs the resize.
3. The HST collapse ladder (`HstRibbonLadder.cxx` `applyToToolBox`) sends `DataChanged(NONE)`.
4. HST's `SidebarToolBox::ChangedDataHandler` calls `ChangedIconHandler`, which takes
   `SfxViewFrame::Current()->GetFrame().GetFrameInterface()`. That is still the closing frame, so the reference is
   empty, and the image lookup dereferences it.

This is the same class of race as the earlier toolbar crash, but in a different spot.

## Hypotheses eliminated

| Hypothesis | Evidence | Verdict |
|---|---|---|
| ToolBarManager timer race again (already patched) | Neither stack has ToolBarManager; the build contains the patch | eliminated |
| W9 is a cross-thread race | The free is on the request thread itself, inside `~SfxViewFrame`, deterministically; source shows the re-entrant delete | eliminated (deterministic re-entrancy) |
| W9 hits a user who closes the document by hand with the search open | Run 42781778730: the popup was visibly open (screenshot), then X, Ctrl+W and Alt+F4 each left the office alive | not reproduced |
| StylesPreviewWindow, gallery controllers or the PDF viewer cause W4 | The faulting chain is SidebarToolBox → CommandInfoProvider | eliminated for W4; W12 is still open |

## Fix (series lines appended at the end)

```
hst-feature-search-close-with-view.patch
hst-sidebar-toolbox-images-closing-frame.patch
```

- **hst-feature-search-close-with-view.patch** (sfx2 CommandPopup.hxx/.cxx). Adds `CommandListBox::~CommandListBox()`,
  which first runs `mxPopover->connect_closed(Link<weld::Popover&, void>())`. Whoever destroys the box already owns
  the deletion, so nothing is lost. This also covers a box replaced in `showPopup`.
- **hst-sidebar-toolbox-images-closing-frame.patch** (sfx2 SidebarToolBox.cxx). `ChangedIconHandler` skips the image
  reload (`continue`) when the frame interface is empty, because that view is going away.

Both are diffs against the series state on the pristine 26.8.1.1 base, with 8 context lines.

## Verification

- fresh-apply2.sh (outdir moved to a private dir after the scratchpad became unavailable, then deleted): all 250
  patches applied, `--check` reports 0 not applied, and both edits are present in the result tree.
- `python3 -m unittest discover -s tests/unit`: 1012 tests OK (6 skipped).
- `python3 scripts/check-workflows.py`: 18 workflows OK.
- Not compiled. **A full Windows build of fix/windows-close-crash (or of main after the merge) is needed.** Then
  dispatch r1-auto-windows.yml with items W4,W9,W12 at both scales. The expected result is office exit 0, and the W9
  close no longer dies (W9 itself still fails on the accessibility gap).
- Both bugs reproduce on the new build 42786113915 (cb4cb7a) with the same stacks (run 42881243888). That build does
  not contain the patches.

## Recurrence prevention

- **Monitoring.** The r1 Windows workflow lost every first-fault dump, because the office's handler exits 255. Port
  the probe's ProcDump attach and the "fault context and all threads" branch of print-office-crashes.ps1 to main
  (only the probe branch has them now).
- **Design.** Code that runs on the main thread while a close is in progress on another thread must not assume that
  `SfxViewFrame::Current()` is still usable. This is the second crash of this kind; an audit of other HST callers of
  `SfxViewFrame::Current()` in layout and resize paths is worth doing.

## Unresolved questions

- W12 (PDF viewer close after Print, exit 255) did not crash under the debugger in 3 runs, so it was not captured.
  It may be the same W4 path (ribbon ladder during a close over UNO) or a third bug. Rerun W12 after the full build.
  If it still crashes, rerun the probe with page_heap=true.
- Two artifacts for this were not built: mergedlo disassembly to name the export-offset frames (the MSI download
  failed on the slow link), and C++ compilation of the patches.

Status: DONE_WITH_CONCERNS
Summary: Two proven root causes. W9: the feature-search list box is deleted twice when its view closes with the search open (upstream bug). W4: the ribbon ladder reloads command images from a closing frame's empty frame interface during a cross-thread close. Both are fixed by new patches appended to the series and verified to apply on a fresh tree. Manual close with the search open did not crash; W4 needs a close from another thread.
Concerns/Blockers: A full Windows build is needed to verify the fixes. W12 was not captured (no crash under ProcDump in 3 runs).
