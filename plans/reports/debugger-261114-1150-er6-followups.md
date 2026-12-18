# er6 follow-ups: gtk3 clipboard hang, tab-switch flash, parked-tab menubar

Branch fix/er6-followups (from rc/1.0.2-batch5), head c32e440b, in the train queue for Linux and Windows.

## 1. gtk3 clipboard deadlock over UNO — fixed

Cause: a UNO request thread called gtk_clipboard_wait_for_targets. That runs a nested main loop on the default glib context from a non-main thread, while the main thread waits inside g_main_context_iteration; neither can move. The same deadlock hits document loads over UNO (attachFrame → notebookbar clipboard state) and stalled the batch5 nd30-insertion smoke.

Fix: hst-gtk-clipboard-main-thread.patch. In vcl/unx/gtk3/gtkinst.cxx, getTransferData and getTransferDataFlavorsAsVector called off the main thread hand the query to the main thread with vcl::solarthread::syncExecute, which waits with the SolarMutex released. gtk_clipboard_wait_* now only runs on the main thread.

Evidence:
- Before, batch5 deb: check-ui-mode-cycle-stress.py hung in round 0 with gtk_clipboard_wait_for_targets on the stack.
- After, batch5 plus the fixed gtk3 plugin: 20 of 20 rounds PASS, exit 0, no hang (/data/hst-agents/er6f/st-fix.log).

The stress check no longer needs the end-of-round workaround, which is removed.

## 2. Tab-switch flash

Windows cause: the earlier fix (paint the new tab before hiding the old one) removed desktop frames. But a newly shown window is still composed blank (white) for 1–3 frames, before vcl/Skia present it.

Windows fix: hst-document-tab-switch-present-first.patch, in framework documenttabgroup.cxx:
- The new tab window is shown cloaked (DWMWA_CLOAK) while the old one covers the screen.
- It is painted, DwmFlush waits for composition, it is uncloaked, and only then is the old tab hidden.
- An aborted activation and shutdown also uncloak.

Measurement:
- DXGI desktop duplication grabber (tests/runtime/screen_dxgi_win.py), about 30 grabs/s, on a 5×4 patch grid. A frame counts as blank or partial when 2 or more patches match neither the before nor the after picture.
- The check covers Writer, Sheets, Slides, Draw, PDF and the Start Center, within one app and across apps (tests/runtime/check-windows-tab-switch-flash.py, tab_switch_flash_matrix.py).

HST5, 100%, 68 switches per run. Count = switches with desktop frames / switches with blank frames:

| Window mode | before light | before dark | after light | after dark |
|---|---|---|---|---|
| HST Office window (22) | 0 / 18 | 0 / 22 | 0 / 0 | 0 / 0 |
| per-app windows (24) | 0 / 16 | 0 / 23 | 0 / 0 | 0 / 0 |
| separate windows (22) | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |

Before = batch5 MSI q261114-093805-30a2. After = branch build q261114-131351-7b0f.

HST4 can't be measured: kiemtra's session is disconnected (captures are all zeros) and the console belongs to Admin. The 150% pass on HST5 is pending: the coordinator is switching the scale.

Linux (tests/runtime/check-tab-switch-flash.py, XGetImage patch sampler), batch5 plus the gtk3 fix, 48 switches, office and per-app modes:
- Without a compositor: 0 desktop frames; 12 switches with partial frames.
- Under picom (compositing confirmed): the same 12.
- Whole-window captures show the cause: the new tab's ribbon is first painted with its groups laid out at full width, about 100 ms, then collapses to the final layout. It is not an erase and not blank.
- The ribbon branch found the source: NotebookbarTabControl::HstLayoutBanner narrowed the page only in a posted event. It is fixed in feat/ribbon-adaptive 7ff26f66.
- The "Sửa PDF" group on Draw's Home tab is by design, not a context leak.

## 3. Menubar missing on a parked tab after ribbon modes — fixed

Cause: entering a ribbon mode hides the menubar of every frame of the module (SfxNotebookBar::ShowMenubarForModuleOf from StateMethod). Going back (SID_TOOLBAR_MODE → CloseMethod) shows the menubar only for the current frame. A parked tab never had a notebookbar of its own, so it came back with toolbars but no menubar. Reproduced on Linux: parked tab A came back with menubar = False.

Fix: hst-menubar-parked-tab.patch. In sfx2 appserv.cxx, after the SID_TOOLBAR_MODE loop, when the current frame has no active notebookbar, the menubar is shown for every frame of the module. The regression check, ui_mode_tabs_scenario, now judges the menubar on every tab.

## Pending

- Train result. Then on the train .deb: the menubar repro, check-ui-mode-tabs.py, and the 20-round stress. On the train MSI: the HST5 flash sanity check.
- The Linux matrix under the compositor on ribbon build q261114-153425-7e4e.
- The HST5 150% matrix, light and dark.

## Unresolved questions

- HST4 can't be measured from kiemtra's disconnected session. Is HST5 enough for Windows?

Status: DONE_WITH_CONCERNS
Summary: All three fixes are implemented and in the train; the clipboard hang (20/20) and the Windows flash (0 blank, 0 desktop at 100%) are proven. The train verification, the 150% pass and the Linux recheck on the ribbon fix are still pending.
