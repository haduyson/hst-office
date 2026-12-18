# Phase 06 (T3): collapse ladder, owner-draw painting, Styles hover preview, Slides effect galleries

**Stream:** S6 (ribbon engine and look). **Depends on:** the T2 `.ui` content freeze (D3 18:00) for the ladder
migration. Painting of buttons and tabs and the two galleries can start on D1. **Agent wall-clock:** 50–70 h in total
(see the table). **Builds:** 26–42 local incremental builds and 2–3 CI cycles, plus 2 owner real-machine look checks.

Execution detail stays in the ribbon parity plan; this file adds gates, flags and the order for the week.

| Item | Execution detail | Agent h | Local builds | CI | Risk |
|---|---|---:|---:|---:|---|
| Collapse ladder L→M→S→group button, ladders for all tabs, the Styles column shrink and "More" popup, group KeyTips | [collapse-design](../261106-0251-ribbon-office-parity/collapse-design.md), [phase 02](../261106-0251-ribbon-office-parity/phase-02-collapse-engine.md), [phase 03](../261106-0251-ribbon-office-parity/phase-03-ui-migration-and-ladders.md), [phase 06](../261106-0251-ribbon-office-parity/phase-06-large-paste-and-styles-gallery.md) (gallery part), [phase 05](../261106-0251-ribbon-office-parity/phase-05-dialog-launchers-and-group-keytips.md) (group tips) | 20–30 | 12–20 | 2 | H × H |
| Compact banner for windows < 1280 px (backlog, decision 16) | same as the ladder; needs a feed field and server support on system.hasontech.vn | 2–3 | 1–2 | with ladder | M × M, external |
| Banner slot ratio in Writer and Sheets (360×125 vs 360:104; backlog) | `sfx2/source/notebookbar/NotebookbarTabControl.cxx`, `HstBannerGeometry.hxx` | 1–2 | 1 | C2 | L × L |
| Owner-draw painting on Windows, macOS and Linux | [phase 04](../261106-0251-ribbon-office-parity/phase-04-office-style-painting.md) | 10–14 | 6–10 | 2–3 | H × H |
| Styles hover live preview | [phase 06](../261106-0251-ribbon-office-parity/phase-06-large-paste-and-styles-gallery.md) (hover part) | 3–4 spike + 8–12 | 4–6 | 1 | H × H |
| Slides in-ribbon effect galleries | [phase 09](../261106-0251-ribbon-office-parity/phase-09-slides-command-parity.md) option (b) | 8–12 | 4–6 | 1 | H × M |

## Why this tier does not fit with confidence
- Every engine or painting change is C++ in vcl/sfx2/svx/sd. Each try is one local incremental build plus the ribbon
  runtime suite, about 40–60 min. The local tree takes one build at a time, and S1 and S5 need it too. 26–42 builds is
  about 20–35 h of build-tree time on its own, which is more than the T3 window D1–D4 leaves after S1 and S5.
- Painting must be seen on real Windows and Mac screens. Each round costs one CI cycle (3–4.5 h) plus owner time.
- The hover preview touches undo and track changes. A defect there damages user documents, which is worse than a missing feature.

## Order, gates and flags
1. **D1:** the pure ladder helper and its unit tests (no build), the hover-preview spike, painting of buttons and tabs
   (no engine dependency: the `ToolBox` hook and `tabctrl.cxx`), and the banner slot ratio fix.
2. **Every T3 feature sits behind an expert-config switch**, `org.openoffice.Office.UI/Notebookbar/Hst/{CollapseLadder,
   OwnerDraw,StyleHoverPreview,SlidesEffectGalleries}`. It defaults to on only after its gate passes. "Off" is a config
   change, not a patch removal, so a late failure costs one rebuild, not a re-plan.
3. **Gate G1 (D2 18:00), hover preview.** The spike must show that after hover-only nothing is modified, the undo stack is
   unchanged, track changes still work, and nothing happens on a read-only document. Result: go or no-go (owner informed).
4. **Gate G2 (D3 18:00), ladder and painting on Linux.** `check-ribbon-scaling.py`, `check-ribbon-home-fit.py`,
   `check-ribbon-keytips.py` and `check-ribbon-panel.py` (gtk3 and gen, light and dark) are green, and the owner has the
   36-image screenshot matrix (review D3 19:00).
5. **The generator runs once, after the content freeze.** `generate-ribbon-scale.py` wraps the frozen `.ui` (D3 18:00–21:00).
   S0 appends `hst-ribbon-scale-ui.patch` once. Later fixes are small appended patches.
6. **Gate G3 (D4 10:00), real-machine look.** The owner opens C3 builds on Windows and Mac (about 30–45 min) and approves or
   rejects owner draw per OS. A rejected OS keeps the beta.5 look through the switch.
7. **D5 12:00 feature freeze.** Every switch is set and is fixed for RC1.

## Files owned by S6
- vcl: `HstRibbon*` (new), `vcl/source/window/builder.cxx` (new hunk), `include/vcl/toolbox.hxx`,
  `vcl/source/window/toolbox.cxx`, `vcl/source/window/toolbox2.cxx`, `vcl/source/control/tabctrl.cxx`,
  `vcl/source/control/PriorityMergedHBox.cxx`, `vcl/Library_vcl.mk`.
- sfx2: `SidebarToolBox.cxx`, `HstRibbonKeyTips.cxx`, `HstRibbonPalette.*` (new), `NotebookbarTabControl.cxx`,
  `HstBannerGeometry.hxx`.
- svx: `StylesPreviewWindow.*`, `stylespreview.ui`. sw: the `SwView::PreviewParaStyle` files and `sw/sdi` for the preview
  slot. sd: the new effect-gallery control files.
- Data, scripts and tests: `scripts/patches/generate-ribbon-scale.py`, `scripts/patches/generate-ribbon-look.py`,
  `data/ribbon/scaling-ladders.json`, the officecfg schema for the switches, `tests/runtime/check-ribbon-scaling.py`,
  `check-ribbon-panel.py`, `check-ribbon-banner.py`, `check-style-gallery.py`, and `tests/unit/test_ribbon_scaling.py`.
- **Not owned:** `check-ribbon-home-fit.py`, `check-ribbon-keytips.py`, `check-ribbon-tabs.py` and the keytip table belong to S5.
  S6 asks S5 for new assertions, such as group states in `MUST_SHOW`.

## Verification
As in the linked phases, plus:
- With each switch off, the product equals the beta.5 behaviour, checked by `check-ribbon-*.py` with every switch off.
- Scorecard ≥ 80 % with every switch on, on Linux, on RC1. Windows and Mac are checked through the owner's look check.

## Rollback
Turn the switch off (config). If a feature crashes even when it is off, append a reverse patch.
