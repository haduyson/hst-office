# Toolbar two rows beside the banner (feat/toolbar-two-rows)

Status: implemented, verified on Linux (204/204 cases) and Windows (HST4 100 %, HST5 150 %), and passed
train/1.0.2-008 (24e24c0846, Linux and Windows). On the train MSI (q261114-191840-7817) all four apps at
900–1920 px pass 51/51 on HST4.

## Outcome

In the toolbar user interfaces with one docked toolbar beside the banner (Writer and Sheets: Single toolbar and
Sidebar; Slides: Single toolbar; Draw: Standard, the only toolbar interface Draw has), that toolbar now shows two
rows of buttons of about equal width next to the 260x75 (100 %) / 391x112 (150 %) banner, centred on it. Before,
it was one centred row with a chevron hiding the rest. Standard interfaces with two or more toolbars are
unchanged (one row per toolbar). Draw has no Single/Sidebar mode and Slides no Sidebar mode upstream.

Evidence crops: /data/hst-agents/toolbar-two-rows/evidence/ (writer-single-1366-before.png vs
writer-single-1366-after.png, plus sidebar, Calc, Impress, Draw, Standard and 200 % crops).

## Design (least risky)

Why not framework-only or split toolbars: a docked VCL ToolBox with its menu enabled is forced to one line
(ImplFormat sets mnCurLines=1 and stretches the line to the window height), and the right-click menu (Visible
Buttons, Customize, Undock, Lock, Close) needs that menu. Splitting toolbars would change standardbar (shared with
Standard mode) and break users' customized toolbars and View > Toolbars.

Patch patches/libreoffice/hst-toolbar-two-rows.patch (appended to series):

- vcl: opt-in `ToolBox::HstSetBalancedLines(2)`. Only while docked horizontally with its menu: ImplCalcBreaks
  breaks once at the most even place (vcl/inc/HstToolbarRows.hxx, unit-tested; after a separator when the rows
  stay within one button, the separator before the break is not drawn; rows weighed as drawn), ImplCalcSize
  reports both rows, ImplFormat skips the single-line stretch. Narrower windows: items flow from row 1 into row 2
  and the rest goes into the toolbar menu; a separator never starts row 2. State is in vcl's private
  ImplToolBoxPrivateData, so the ToolBox class layout is unchanged for other modules.
- framework ToolbarLayoutManager::doLayout: opts in only when the banner is shown in the top docking area and
  the area holds exactly one docked toolbar in one row and both rows fit the banner strip height; otherwise
  (second toolbar joins, notebookbar, full screen, drag/undock start) the toolbar is one row as before. Nothing is
  persisted: window state (DockPos, Docked, Locked, Visible) verified identical before/after.
- Applies cleanly in either order with feat/ribbon-adaptive (fuzz 0 both ways, identical result).

## Tests

- tests/unit/test_toolbar_two_rows.py: break placement driver compiled from the patch + wiring checks (pass).
- tests/runtime/check-toolbar-two-rows.py (Linux, AT-SPI) and check-windows-toolbar-two-rows.py (Windows, MSAA via
  toolbar-two-rows-msaa.ps1; UNO peers no longer expose XAccessible), shared toolbar_two_rows_steps.py /
  toolbar_two_rows_probe.py: every toolbar interface of every app at each size; Writer also: second toolbar
  joins (one row each), leaves (two rows), lock toggle, undock (floats), redock (two rows), window state unchanged.
- Linux build q261114-174227-2156: 900/1024/1280/1366/1920 px, GDK_SCALE 1 and 2, light and dark: 51/51 each.
- Windows HST4 (100 %, own session): 33/33 light and dark (1280/1366/1920); narrow 900/1024 px flow verified.
- Windows HST5 console (150 %, lock held): Writer 15/15 light and dark; Calc/Impress/Draw 17/18 each, the fail
  (Calc Single at 1280 px: second row overflowed) fixed by the flow change.
- Before (rc batch5): Single/Sidebar/Draw cases fail with one row (baseline confirms the check detects it).

## Issues encountered

- Intermittent death of soffice at Calc start on HST4 (fresh profile, "URP bridge disposed"): NOT from this
  branch. With the same harness (reconnect after the first start's restart applied), the base rc image
  ad725440 without the patch died in 2 of 4 Calc-only runs; the train image died in 1 of 2 (one WER APPCRASH,
  KERNELBASE+0x6567c, exception 0, the same signature other agents' images show today). Reported to the
  coordinator as a separate bug. One earlier WER event (16:59) came from a half-deleted image (my staging error). "Dark" appearance does not visibly darken under Xvfb/gtk3 (same as banner checks).
- fresh-apply2.sh removed $SCRATCH/fresh before I noticed the shared scratchpad (reported).

## Unresolved questions

- Draw's Standard interface also gets two rows (its only toolbar interface); confirm this is wanted.
- In a very narrow window the rows flow (first full, second the rest) rather than being balanced; OK?
