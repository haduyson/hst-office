# Ribbon adaptive (1.0.2 scope change, 14/11/2026)

Status: in progress. Branch `feat/ribbon-adaptive` from `feat/banner-always-visible` (72982e2d), worktree
`/home/wt-ribbon-adaptive`. Owner: fullstack-developer (banner agent; same frame/notebookbar code).

Spec: mockup v2 `scratchpad/ribbon-103-mockup/ribbon-1-0-3.html`, gap list
`plans/reports/ui-ux-designer-261114-0900-ribbon-vs-msoffice-gap-list.md` (G01–G20), coordinator messages
14/11 (owner decisions, PDF addenda).

## Acceptance criteria

1. Every group of every tab (Writer, Sheets, Slides, Draw) scales L → M → S → C in a data-driven per-tab order
   (`data/ribbon/scaling-ladders.json`); labels drop only at S; M and S are an even 3-row grid (column-major,
   no stagger); combo boxes keep 2 rows; 12 px hysteresis.
2. Large-button labels wrap to at most 2 lines at the most balanced space (62 px default), ▾ at the end of line 2;
   large menu buttons are split: upper part runs the command, lower part opens the menu.
3. One body height (106 px) and one caption baseline for every tab and app; group padding 4 px, 1 px separators;
   font box 128 px, size box 46 px; Styles gallery one row of 96 px tiles, 6 → 4 → 3 → "Kiểu ▾".
4. Banner on every ribbon tab and state: 260 px up to 1440 px window width, linear to 360 px at 1920, ≥ 75 px high,
   one width for every tab.
5. Ctrl+F1 (and double-click on a tab, ˄ button, ≡ item) toggles a compact state: tab row + quick-command row
   (10 commands of the current tab), banner spanning both rows; clicking a tab drops the full ribbon over the
   document, left of the banner; Esc / click outside / command closes it; state remembered per app.
6. File/backstage keeps the banner (top right); document tab strip always shown (32 px).
7. No icon-only clusters at 1920 except formatting groups; full tooltips (bold name, shortcut, one Vietnamese
   sentence) below the ribbon edge for the most used commands.
8. ~~HST PDF in ribbon form~~ dropped by the owner (14/11); PDF keeps the balanced 2-row toolbar and a ≥ 260 × 75 banner.
9. Cross-app consistency check (check-ribbon-layout.py compares geometry across Writer, Sheets, Slides, Draw) and 5-app contact
   sheets at 1366 and 1920; Windows verification HST4/HST5 at 1366/1485/1920 and 125/150 %.
10. 1.0.2 rules: append-only series, .ui/.po against pristine tarballs, gla11y pre-check, fresh apply 0,
    authored files ≤ 199 lines, build queue only, HST5 console lock, check-ribbon-layout regression 0.

## Phases

| # | Phase | Main files | Status |
|---|---|---|---|
| 1 | Toolbox grid mode (M/S column-major 3 rows), 2-line large labels, split large menu buttons | vcl toolbox.cxx, HstRibbonLadder.cxx | code pushed (5ac1d7ef, 579004f4, ce81bad5); build q261114-143725-f455 |
| 2 | Ladders for all tabs of 4 apps (mockup order as default), hysteresis, banner width rule | adaptive-ladders.json, generate-ribbon-adaptive-ladders.py, NotebookbarTabControl, HstBannerGeometry | Writer Home/Insert + width rule + hysteresis pushed (a0e7333a); other tabs pending |
| 3 | Body height 106 / baseline / padding / combo widths / Styles gallery tiles; no icon-only clusters at 1920 | ribbon generators, ribbon_layout_rules.py, svx styles preview | pending |
| 4 | Ctrl+F1 compact state + floating ribbon; backstage keeps banner; doc tab strip 32 px | NotebookbarTabControl, HstRibbonCompact, vcl HstRibbonDrop, quick-rows.json, backstage, documenttabbar | code pushed (a513bc57, 32302331); runtime check pending |
| 5 | Tooltips (rich, below ribbon) | vcl help / notebookbar toolbox | pending |
| 6 | ~~HST PDF ribbon form~~ dropped (owner 14/11): PDF keeps its 2-row toolbar + banner; fix mid-session dark mode if cheap | pdfviewerwindow | dropped |
| 7 | Cross-app check, shots (Linux 1366/1485/1920; Windows HST4/HST5 + 125/150 %), contact sheets, report | check-ribbon-layout.py, tests | pending |

Each phase: own append-only patch, unit tests, fresh apply, gla11y, build, shots; milestone message to the
coordinator.

## Risks

- toolbox.cxx formatting is shared by every toolbar: the grid mode is opt-in per toolbox (ribbon ladder only).
- Floating ribbon (phase 4) reparents a tab page into a popup: keep the page owned by the tab control, show it
  in a FloatingWindow-like layer left of the banner; fall back to expanding in place if gtk3 popups misbehave.
- PDF ribbon is a weld UI (gtk3 native): it reuses the geometry constants, not the VCL notebookbar classes.

## Unresolved

- Quick rows: Writer Home/Insert = mockup; others = first command of each group (<= 10) in
  data/ribbon/quick-rows.json (coordinator 14/11). "≡ item" toggle of criterion 5 not done (Ctrl+F1,
  double-click, chevrons do it).
