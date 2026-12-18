# Smooth tab switching, Phase 1 (diagnosis)

Verified: each tab = own frame + own top-level WorkWindow. Switch = copyGeometry (GetWindowState/SetWindowState) -> new.Show(true, ForegroundTask) -> old.Show(false) (park) -> frame->activate()+GrabFocus. Close = notifyClosing -> neighbour Show(true) while old still alive, then old disposed.
macOS: AquaSalFrame::Show(false) = [NSWindow close] (salframe.cxx ~l.560, tdf#161623), not orderOut. Show(true) = makeKeyAndOrderFront. salframeview.mm updateWindowCollectionBehavior: EnableNativeFullScreenWindows=true => FullScreenPrimary, so each tab NSWindow can own a Space. No NSWindowAnimationBehavior set anywhere => default close/show animations.
Linux (Xvfb, dbus session): switch call 0.10-0.23 s, usable 0.26-0.42 s; one mapped window at any time; no unmap/map gap (new shown before old hidden).
New tab: 1.2-1.9 s with or without tabs (tabs ON == OFF). Without a session bus: 8.5 s per window (g_bus_get_sync -> dbus-launch spawn in GtkSalFrame::ListenPortalSettings + EnsureAppMenuWatch) = harness artifact, run under dbus-run-session. Not the menubar nested loop.
Implemented: check-document-tabs: after close, neighbour isActive + desktop active frame + X focus owner (ffc2253). Passes on Linux.
Not done: macOS probe workflow, Windows measurement, mac fixes (not compilable here).

## Phase 2 (implemented, pending macOS build verification)
- Patch hst-macos-tab-windows.patch (series): hook hst_vcl_set_tab_group_member (syswin.cxx, no public header change), called by DocumentTabGroup join/remove/dissolve.
- macOS: no window animation; tab shown in native full screen joins that window's NSWindow tab group (native tab bar toggled off) so the switch stays in one Space; hide = orderOut (close kept for ungrouped native full screen, tdf#161623); app kept frontmost; Cmd+W (vclnsapp.mm tdf#162190 performClose = title-bar close = all tabs) now falls to the .uno:CloseWin accelerator for tabs.
- Windows: DWMWA_TRANSITIONS_FORCEDISABLED on tab windows. Linux compiled+linked (make), hooks are no-ops.
- Probe: .github/workflows/macos-tab-probe.yml, scripts/macos/tab-probe*.{sh,py,swift}. Baseline run 41180279463 (beta.2 dmg). Verification build: Desktop macOS run 41178051945 (without the Cmd+W commit d89686e).

## Verification (builds from a5c1b34)
- macOS run 41195640713 green; probe runs 41198781806, 41200xxx (video): Cmd+W closes one tab (frames left N-1, baseline 0); native full-screen count stays 1 (baseline 1->2, two windows); switches 0.43-0.60 s full screen, 0.2-0.5 s windowed; leave/re-enter full screen with 6 tabs works. Residual ~100 ms smaller-window frame at a full-screen switch (frames image in plans/reports); 4053b7b sets the frame first (untested).
- Windows run 41195643030 green; windows-smoke run_id=41195643030: 34 checks, 0 failed, incl. tabs (3 docs, one shown window, NextDocumentTab 0.06 s, close shows neighbour).
- check-document-tabs Linux: 38 PASS.
