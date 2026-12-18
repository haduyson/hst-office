# Custom title bar (gap list G19), HST Office 1.0.2

Status: **paused, moved to 1.0.3 (owner 14/11/2026)**; WIP on the branch, not for batch5 · Branch `feat/custom-titlebar` (worktree `/home/wt-custom-titlebar`, from `origin/rc/1.0.2-batch5`) · Patch `hst-custom-titlebar.patch` (appended to `series`).

## Risks first

| # | Risk | Where | Mitigation |
|---|------|-------|------------|
| R1 | Removing the caption breaks window geometry: restored windows grow by the caption height every session, or maximized windows draw 8 px off-screen. | Win `WM_NCCALCSIZE`, `AdjustWindowRectEx` (3 call sites) | One helper replaces all three `AdjustWindowRectEx` calls (top deco = 0 when the own title bar is on). Maximized: client top inset = `SM_CYFRAME + SM_CXPADDEDBORDER`; 1 px kept for an auto-hide taskbar. Runtime check compares window/client rects restored and maximized. |
| R2 | Lost OS behaviour: caption drag, double-click maximize, Aero Snap, right-click/Alt+Space system menu, Snap Layouts flyout. | `WM_NCHITTEST` | Everything stays native: drag areas answer `HTCAPTION`, buttons answer `HTMINBUTTON/HTMAXBUTTON/HTCLOSE` (Windows 11 shows Snap Layouts only for `HTMAXBUTTON`), resize edges come from `DefWindowProc`, the top edge answers `HTTOP*`. `WS_CAPTION/WS_SYSMENU` styles are kept. |
| R3 | `DefWindowProc` paints classic caption buttons when it sees button clicks. | `WM_NCLBUTTONDOWN/UP/DBLCLK` | Button presses never reach `DefWindowProc`; the frame tracks hot/pressed and runs `SC_MINIMIZE/SC_MAXIMIZE/SC_RESTORE/SC_CLOSE`. |
| R4 | Screen readers lose the title bar. | UIA/MSAA | `WM_GETTITLEBARINFOEX` answers our real button rectangles so the OS title bar provider exposes Minimize/Maximize/Close; the window title stays the HWND text. Verified with UI Automation on HST4. |
| R5 | Ribbon layout or banner geometry changes. | tab row (owned by `feat/ribbon-adaptive`) | Tab row height, groups and banner slot untouched. The tab row only gets a right-hand reserve (caption buttons + title) through one call, `hst::titlebar::RowReserve`, in `NotebookbarTabControlBase::ImplPlaceTabs`. Coordinated via the coordinator. |
| R6 | Windows 10 top border / shadow differences; no Win10 test machine. | DWM | Coordinator decision: Windows 10 22H2 is included. Same code path on 10 and 11 (Snap Layouts flyout simply does not exist on 10). A 1 px DWM frame extension keeps the shadow; the Win10 1 px top border line may be missing (cosmetic; draw it in the band if review shows it). Must be verified on a Win10 VM before release. |
| R7 | Driver/WM/remote-desktop trouble. | all | Opt-out: Tùy chọn ▸ HST Office ▸ Xem ▸ Giao diện ▸ "Dùng thanh tiêu đề của hệ điều hành" (`Common/Misc/HstSystemTitleBar`), applied live to open windows. Full screen, non-Tabbed UIs, dialogs, Base/Math/Basic IDE keep the OS title bar. |
| R8 | Mixed DPI | Win | HST is system-DPI aware (`DeclareDPIAware.manifest`), so NC metrics use the system DPI and DWM scales windows on other monitors consistently with the client. Checked at 100/125/150/200 % where the test PCs allow. |
| R9 | High contrast / dark mode | paint | High contrast uses system face/text/highlight colours; dark mode follows `hst::ribbon::paletteFor`. |
| R10 | Flash at window open: the frame is shown before the notebookbar exists, then switches. | startup | Accept one switch (`SWP_FRAMECHANGED`, same window rect); checked visually. |

## Outcome

Tabbed UI on Windows 11: no OS caption. The merged top row is 48 logical px: a drag band (48 − tab-row height, 13 px today) above the existing tab row (QAT, tabs, feature search), and at the right the window title then minimize/maximize/close drawn in Windows 11 style (46 px wide, hover/pressed, close red, inactive dimmed). Vertical space saved: OS caption (31 px at 100 %) + 35 px tab row → 48 px, 18 px back.

Non-goals (Windows 10 is in scope, see R6): Linux CSD (`GtkHeaderBar` would change all LO gtk3 frames and is not robust across KDE/X11/Wayland SSD, so Linux keeps the OS title bar), macOS unified toolbar (no macOS test machine; traffic lights would collide with the QAT, so macOS keeps native), non-Tabbed UIs.

## Design

- `SalFrame`: `HstSetOwnTitleBar(bool)` (default: unsupported) and two callbacks: hit test (client point → Client/Caption/Min/Max/Close) and button state (hot, pressed).
- Windows (`vcl/win/window/HstWinTitleBar.cxx`, hook in `SalFrameWndProc`): `WM_NCCALCSIZE`, `WM_NCHITTEST`, NC mouse for buttons, `WM_GETTITLEBARINFOEX`, rect helper.
- VCL (`vcl/source/window/HstTitleBar.cxx`, `ImplBorderWindow`): decides when it is wanted (Win11, setting, Tabbed notebookbar, not full screen), adds the band to the top border, owns the caption-area control (title + buttons), answers hit tests (band, title, empty tab-row space → caption; tabs, QAT, search, hamburger → client).
- Pure geometry header `vcl/inc/HstTitleBarGeometry.hxx` (band, buttons, title slot), unit-tested by compiling it.
- Setting: `officecfg` Common.xcs, `cui/uiconfig/ui/optviewpage.ui` (pristine hunk, gla11y), `optgdlg.cxx`, vi `.po` entry; checkbox only where supported.

## Phases

1. Plan + milestone (this file). 2. Patch (vcl Win + VCL + cui + officecfg + vi). 3. Unit test, fresh-apply, gla11y, Linux `--modules` build. 4. Windows build (one job), HST4/HST5 matrix: restored/maximized/snap, 100/125/150/200 %, light/dark/high contrast, opt-out on/off, Writer/Sheets/Slides, hit tests via `WM_NCHITTEST`, UIA tree, screenshots. 5. Linux regression (OS title bar, option hidden). 6. Docs + report.

## Acceptance

Hit tests answer correctly at band/title/tabs/QAT/search/buttons/edges; maximized client is inside the monitor work area; restore keeps size across restart; Snap Layouts flyout appears on hovering maximize; Alt+Space and right-click open the system menu; UIA lists the three buttons; opt-out restores the OS title bar live; banner and ribbon screenshots unchanged below the row; Linux unchanged.

## Handover (14/11/2026, paused for 1.0.3)

Branch `feat/custom-titlebar` (pushed, WIP commits; also merged `fix/harness-no-blind-keys`). Patch
`patches/libreoffice/hst-custom-titlebar.patch`, last in `series`. Scratch tree used to author it (regenerate the patch from
there or re-create with the fresh-apply script): `scratchpad/feat-custom-titlebar/lo` (git, base commit = series applied).

Done:
- Full implementation as designed above: `SalFrame::HstSetOwnTitleBar` + callbacks; Windows `vcl/win/window/HstWinTitleBar.cxx`
  (NCCALCSIZE, NCHITTEST incl. HTTOP/HTTOPLEFT/HTTOPRIGHT, NC button tracking + WM_SYSCOMMAND, WM_GETTITLEBARINFOEX,
  auto-hide taskbar, DWM 1 px margin) and the hook in `salframe.cxx`; window state kept in system-caption terms
  (`GetWindowState` shift, `SetWindowState` unchanged, `SetPosSize`/min-max use the caption-less rect) so restarts and
  opt-out switches never drift; VCL `HstTitleBar.cxx` (when wanted, async switch, band, hit test, `RowReserve`) and
  `HstTitleBarWindow.cxx` (title + Segoe Fluent/MDL2 glyph buttons, vector fallback, hover/pressed/inactive, dark, high
  contrast); `ImplBorderWindow` band/placement; one call in `NotebookbarTabControlBase::ImplPlaceTabs` (told to the
  ribbon-adaptive owner); opt-out `Common/Misc/HstSystemTitleBar`, Options ▸ HST Office ▸ Xem ▸ Giao diện checkbox
  (visible on Windows only, applies live), vi strings; README bullet; help `giao-dien.html#thanh-tieu-de`.
- Checks passed: `tests/unit/test_custom_titlebar.py` (geometry compiled + contracts), full unit suite (one flaky
  tempdir cleanup error, not reproducible), fresh-apply exit 0, gla11y 0 fatal / ribbon layout 0 broken, clang
  `-fsyntax-only` of the Linux-compiled files against slot 2 (only errors: generated headers older than the patch).

Not done (left for 1.0.3):
1. No build has run: Linux `--modules` job cancelled while waiting for memory; Windows job cancelled in the queue.
   `HstWinTitleBar.cxx` and the `salframe.cxx` hook were never compiled (no Windows compiler here) — expect small fixes.
2. Runtime verification: `tests/runtime/check-custom-titlebar.ps1` (written, never run) via
   `windows-own-session-task.ps1` on HST4/HST5: hit-test map, maximize/restore/minimize via NC messages,
   double-click, maximized client inside the work area, UIA title bar buttons, restart drift, opt-out, dark
   (Appearance=2). Port its input to the safe-input layer before any SendInput use.
3. Visual checks needing a connected console session (HST5 + console lock): Snap Layouts flyout on hovering
   maximize, tab-row background matching the band/caption area, title alignment, glyph crispness at 100/125/150/200 %
   (both test PCs are at 96 DPI; changing DPI needs a sign-out), high contrast, multi-monitor.
4. Windows 10 22H2 VM run (top border, shadow, Segoe MDL2 glyphs).
5. Linux: confirm OS title bar unchanged and the option frame hidden (needs a build).

Open points to watch: VCL sibling clipping (`EnableClipSiblings` on the notebookbar) is relied on so the tab row
never paints over the caption area; the tab row header height comes from the static
`NotebookbarTabControlBase::m_nHeaderHeight` (exposed as `HstHeaderHeight()`); a 1-frame flash at window open when
the frame switches after the notebookbar exists.
