# Phase 04 report: the sidebar's frame (tab bar, deck title, panel titles)

Updated 20/11/2026 17:50 (Asia/Saigon). Executor: coat-p04 (Claude).

## Outcome
- **Done with concerns.** The sidebar's frame has the HST look on gtk3 and on Windows. One gap remains on the VCL backends (Windows/macOS): the open tab still has the native checked box, not the aPill pill. Fixing that needs a hook in a file that phase 02 owns (see "Concerns").
- One new patch, `patches/libreoffice/hst-ui-coat-sidebar.patch`. It applies at fuzz 0 after the whole series plus `hst-ui-coat-frame-tokens.patch`. I did not touch `series`, `.po`, l10n overrides or `.suppr` files.
- **gla11y:** clean on all modules (`gla11y-fresh-tree.sh`; sfx has 0 fatals).
- **Owner:** please approve the shots below.

### Branches
| Branch | What |
|---|---|
| `feat/hst-ui-coat-sidebar` (pushed, from `feat/hst-ui-coat-tokens` @894407fc) | `e1d9dd2b` red, `d92054b7` green, `f1b4ccdc` review fixes, `ddec87e9` tab bar fills its height on gtk3, `afc865c8` runtime check |
| `build/hst-ui-coat-sidebar`, `build/hst-ui-coat-sidebar-red` | Throwaway branches, for builds only (series + `hst-ui-coat-frame-tokens.patch` + `hst-ui-coat-sidebar.patch`). Never merge them. |

## What changed (sfx2 + one CSS file)
- **Colours (`Theme.cxx`).** New function `Theme::GetHstFrameColor`.
  - When the coat is on, `Color_TabBarBackground`, `Color_DeckTitleBarBackground` and `Color_PanelTitleBarBackground` use `aFrameSurface`.
  - The contents keys (`DeckBackground`, `PanelBackground`, `Highlight*`) never change, so panel contents are untouched (D10).
  - With the coat off, `FrameCoat/Sidebar=false`, `HST_UI_COAT=0` or high contrast, every key keeps its original colour.
- **gtk3 (`vcl/source/hst/coat/css/sidebar.cxx`).** `tabbar.ui`, `deck.ui` and `panel.ui` now give the frame boxes the style classes `hst-sidebar-tabbar`, `-deck-title` and `-panel-title`. The tab bar box also has `vexpand`, so its surface fills the full height. The CSS draws:
  - the tab bar surface, with a divider on both edges (when docked left the deck is on the right of the tab bar, in `SidebarController.cxx:466`);
  - tab buttons that stay flat until hovered (`aHover`, radius 8);
  - the open tab as an aPill pill with the accent bar (`aSelectedIndicator`, 2 px inset) on its leading edge, with the focus mark kept, RTL mirrored and a pressed state;
  - a divider under the deck title and above each panel title;
  - the small title-bar buttons flat until hovered.
  - It uses colours, radii and inset shadows only, so no widget changes size.
- **VCL (Windows/macOS):**
  - **Tab bar.** `TabBar::Paint` calls `Theme::DrawHstTabBarFrame`, which draws the surface, the dividers on both edges, and the accent bar in the margin left of the open tab's button. `HighlightDeck` and `RemoveDeckHighlight` invalidate the tab bar so the bar follows the open deck.
  - **Title dividers.** `Deck::ApplyHstFrame` gives the deck title (bottom edge) and each panel title (top edge) a wallpaper: the frame surface plus a one-line divider bitmap. It runs after the panels are reset and after `DataChanged`.
- **Deck title** is in `type::Title` while the coat is on. If the coat turns off, for example in high contrast, it goes back to the app font in bold.
- **Phase 08 hook (icons).** The deck tabs load `msIconURL` (`sfx2/res/symphony/sidebar-*-large.png`) through the icon theme. The HST icon set replaces them under the same names, with no code change. There is a comment in `TabBar::GetItemImage`. I drew no icons.
- **`SidebarToolBox` (`mbSideBar=true`).** I made no change, because there is no live instance in 26.8: `vcl/source/window/builder.cxx:1047` maps `sfxlo-SidebarToolBox` to `NotebookbarToolBox` (`mbSideBar=false`). The panels' own toolbars are welded toolboxes and belong to panel contents (D10).

## Tests
- **Red:** q261120-151257-aa90 (`build/…-red` @092e61e9). `CppunitTest_sfx2_hst_sidebar_coat` ran 5 tests, 3 failed, all on assertions, none crashed: the frame keys get the surface, the CSS fragment, and `DrawHstTabBarFrame`. `CppunitTest_vcl_hst_coat` passed.
- **Green:** q261120-151259-e412 (@efef4de7) and final q261120-165325-a404 (@ddec87e9): both targets pass. `vcl_hst_coat` includes the whole-CSS rule that forbids padding, margin, min-*, border-width and font. The final MSI built on hst4: q261120-165323-7b92.
- **New unit tests** (`sfx2/qa/cppunit/hstsidebarcoat.cxx`):
  - the frame keys get the surface, light and dark;
  - the contents keys are unchanged;
  - high contrast, the part switch, the coat switch and `HST_UI_COAT=0` each keep the original colours;
  - the CSS contains the pill, the inset accent and the dividers, has no sizes, and is empty when the switch is off;
  - the VCL tab bar frame draws the surface, both dividers and the bar (only over the middle half), and nothing in high contrast.
- **Runtime check** `tests/runtime/check-sidebar-coat.py` (`shoot` / `crop` / `compare` / `sheet`). "Before" is `FrameCoat/Sidebar=false`, "after" is the default, and the tier-1 coat is on in both, so each pair differs only by this phase. It also proves the rollback switch works.
  - **Result:** `compare` passes on Windows (24 pairs) and Linux (24 pairs).
  - **Sizes:** the sidebar size and its position in the window are identical before and after.
  - **Open-deck mark:** present in every "after" shot and absent in every "before": the pill on gtk3, the accent bar on VCL.
- **Codex Sol review** (`codex exec -m gpt-6.2-sol`). I fixed:
  - the divider was on the wrong edge when the sidebar is docked left;
  - the deck-title divider was missing on VCL;
  - there was no pressed state for the open tab;
  - the test used `setenv`, which is not portable (now `osl_setEnvironment`);
  - the `CreateGtkCss` test now runs on Linux only (the symbol is exported for the gtk plugins only);
  - the CSS assertion was too weak.

  Not fixed, with reasons:
  - The bigger deck-title font is intended (spec: `type::Title`); the shots show no clipping.
  - The gtk3 provider is installed before LibreOffice's own high-contrast setting is applied. That is in `hst-coat-gtk.cxx`, which is tier 1 / phase 01, not my file. I am passing it on.
- **kongming advice:** do not call `hst::ribbon::SetOwnerDraw` on sidebar toolboxes. It also switches on the ribbon geometry: the item size becomes 24 px small rows (`toolbox.cxx:149-157`, `1608`, `1815`), so the tab bar size would change. I followed this advice.

## Shots
All in `/data/hst-agents/coat-p04/review/`:
- `sidebar-windows/` (HST5, 1920×1080, 100 and 125 %) and `sidebar-linux/` (Xvfb gtk3; 125 % = `GDK_DPI_SCALE`).
- Each holds 6 cases: Writer Properties, Styles, Gallery and Navigator; Sheets Properties; Slides Properties.
- Each case is shot before and after × light and dark × 100 and 125 % (48 PNGs per platform), with `facts.json` and an empty `failures.txt`.
- Contact sheets: `sidebar-before-after-all.png` and `sidebar-pairs-sheet.png`.
- Side by side, for the owner: `reports/phase-04-sidebar-before-after.png`. Rows are Windows then Linux, each light/dark × 100/125. Columns are the six cases, each before | after.
- **Builds used for the shots:**
  - Linux: q261120-151302-3e76 (pinned).
  - Windows: q261120-151305-8a63 (pinned).
  - Both are at @efef4de7, with the final `tabbar.ui` (`vexpand`) copied into the image. That line is the only difference from the final patch.

## Issues and deviations
- **VCL open tab is not a pill (D7 only partly met on Windows/macOS).**
  - What VCL shows: the accent bar beside the button, plus the native checked box.
  - What is needed: a paint-only "look" for `ToolBox` in phase 02's API, separate from `mbHstOwnerDraw`. For example `hst::ribbon::SetButtonLook(ToolBox&, Look::SidebarTab)`, read only in `ToolBox::ImplDrawButton` (`toolbox.cxx:2858`). With it, the pill and the bar can be drawn inside the item rect, as on gtk3.
  - This is a proposal for phase 02. I did not edit `toolbox.cxx` or `HstRibbonPaint.*`.
- **The accent bar position differs between platforms.**
  - gtk3: on the pill's leading edge (an inset shadow; CSS cannot draw outside the button).
  - VCL: in the 2 px margin beside the button.
  - Both use the same token. They can match once the look hook above exists.
- **Keyboard and accessibility were not measured at runtime.** My code changes no focus, key or accessibility handling.
  - On gtk3 the native sidebar is outside the office's UNO accessibility tree.
  - On Windows the deck tab items expose no SHOWING state, and the focused-name walk returned nothing both before and after.
  - The runtime check therefore finds the open tab by pixels. Accessible names come from unchanged code (`TabBar::CreateTabItem`), and the `.ui` changes add only style classes and `vexpand`.
- **Files outside the ownership list:**
  - new: `sfx2/CppunitTest_sfx2_hst_sidebar_coat.mk`;
  - one line in `sfx2/Module_sfx2.mk` (shared, as `parallelization.md` allows).
- **Performance:** not measured on HST1 (that is phase 15). The paint cost is a few rectangle fills per tab-bar paint and one 8192×1 bitmap per deck layout.
- **Console lock:** HST5, two sessions, 16:54–16:59 (failed at the first case: no Pillow in the office's Python; now cropped on the server) and 17:00–17:15 at 100 %, then 17:28–17:44 at 125 %. One try was BUSY (held by coat-p03); the runner stopped as required. Scaling was restored to 100 % and verified (`SCALE … 100`). `D:\hst-test\coatp04` is removed. My Xvfb `:149` is stopped, no office of mine is running, and the local extracts are deleted.

## Proposed string changes
None.

## Unresolved questions
1. Will phase 02 add the paint-only toolbox look, so the VCL open tab can become the aPill pill? Or does the owner accept the native box plus accent bar on Windows for now?
2. Does the owner accept the accent bar on the pill's edge on gtk3 and beside the button on VCL? D7 says "beside".
3. The tier-1 gtk3 CSS can stay on when LibreOffice's own high-contrast setting is turned on (it is installed before VCL applies it). Should tier 1 or phase 15 fix this?
