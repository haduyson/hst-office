# Phase 04: Office-style painting of buttons, groups, captions, tabs and the panel

**Effort:** 15–20 days, multi-week · **Stream:** A · **Depends on:** 02 (group objects own separators and captions). Can start in parallel with 03.

## Context
- beta.5 shipped direction A as a resource-only change (`hst-ribbon-look-config.patch`,
  `hst-ribbon-look-ui.patch`, `hst-icon-theme.patch`). Hover, pressed, tab shape, separators and
  combo boxes are still native. The list of remaining differences is in
  `docs/design/ribbon-look/INTEGRATION.md`; the tokens are in `docs/design/ribbon-look/PROPOSAL.md`.
- Every toolbar button background goes through one function, `ToolBox::ImplDrawButton()`
  (`vcl/source/window/toolbox.cxx:2507-2533`). It tries `DrawNativeControl(Toolbar, Button)` and
  falls back to `DrawSelectionBackground`.
- Tabs are drawn in `TabControl::ImplDrawItem`/`Paint` (`vcl/source/control/tabctrl.cxx:801`, `:1100`).
  The panel fill is already branched per platform by `hst-ribbon-panel.patch`.
- The notebookbar is built by VCL on every desktop backend. LibreOfficeKit builds the welded
  variant instead (`vcl/source/control/notebookbar.cxx:75-86`). So owner-drawn painting gives the
  same result on gtk3, Windows and macOS, and the native-theme differences disappear by design.

## Approach: notebookbar-scoped owner draw, never global
1. In `include/vcl/toolbox.hxx`, add a protected virtual
   `bool DrawCustomButtonBackground(RenderContext&, const tools::Rectangle&, sal_uInt16 nHighlight, bool bChecked, bool bEnabled, bool bIsWindow)`.
   It returns `false` by default. `ImplDrawButton` calls it first. `NotebookbarToolBox` overrides it.
   Dialogs, sidebar and classic toolbars are untouched.
2. Tokens: `RibbonPalette { face, hover, pressed, checked, checkedBorder, focus, separator, caption, tabAccent }`
   for light and dark, from PROPOSAL.md. They are chosen from `StyleSettings::GetHighContrastMode()`
   and the dark flag. **High contrast always falls back to native or system colours.**
3. Buttons: rounded rectangle, radius 3 px logical. Hover fill; pressed is darker than checked;
   checked is fill plus a 1 px border; focus is a 2 px ring. Split buttons get a hover divider.
   Disabled keeps the existing VCL image disabling.
4. Groups: `HstRibbonGroup::Paint` draws a 1 px vertical separator inset 6 px top and bottom. The
   caption is centred and uses the caption token, normal weight, at scale 0.9 (already in the beta.5 `.ui`).
5. Tabs: the selected tab gets an accent underline 3 px wide by the label width and no box; hover
   gets a light fill. Contextual tabs keep their HST marker (`hst-ribbon-contextual.patch` in
   `tabctrl.cxx`). These hunks go after it in the series.
6. Collapsed group button and launcher glyph: painted with the same tokens. The 32 px group glyphs
   come from phase 10.
7. Combo boxes (font name and size) stay native in 1.0 (see Out of scope). Only their hover border
   is aligned where VCL allows it without global changes.

## Files (new patch `hst-ribbon-paint.patch`, after `hst-ribbon-scale-engine.patch`)
- Edit `include/vcl/toolbox.hxx` and `vcl/source/window/toolbox.cxx`: add the hook.
- Edit `sfx2/source/sidebar/SidebarToolBox.cxx`: `NotebookbarToolBox` override.
- Create `sfx2/source/notebookbar/HstRibbonPalette.hxx` and `.cxx`: tokens and the high-contrast rule.
- Edit `vcl/source/control/HstRibbonGroup.cxx`: separator and caption paint. **Coordinate with
  phase 02.** Phase 02 owns the file and phase 04 lands after it as a follow-up commit, never in
  parallel edits.
- Edit `vcl/source/control/tabctrl.cxx`: notebookbar tab item paint only, inside
  `NotebookbarTabControlBase`.
- Edit `tests/runtime/check-ribbon-panel.py`. Extend it with pixel probes for hover, pressed,
  checked, separator, caption and tab underline, with `--plugin gtk3` and `--plugin gen`. The `gen`
  backend stands in for the Windows and macOS owner-draw path, as the existing test does.

## Validation
- `check-ribbon-panel.py` passes with gtk3 and gen, light and dark, at scale 1 and 2.
- A screenshot matrix (3 apps × Home, Insert, one contextual tab × light/dark × 1/2 = 36 images)
  is reviewed by the owner against `a-light.png`/`a-dark.png`.
- High contrast (GTK HighContrast, Windows HC in phase 11) shows native or system colours, and no
  token colours.
- Ribbon height 164/164/203 unchanged. Banner slot unchanged.

## Risks
- **High: cross-platform painting.** It cannot be verified on Windows or macOS until build machines
  exist (`docs/BLOCKERS.md` QA-01, OPS-01). Mitigation: owner draw removes the native dependency,
  and `--plugin gen` covers the non-native path on Linux. Phase 11 needs real machines; if none
  exist, 1.0 ships the Windows and macOS look as "untested". See open question Q7.
- **Medium:** the `toolbox.hxx` change is ABI-visible to extensions linking vcl privately. vcl is not
  public UNO API, so the risk is accepted; it is noted for upstream rebases.
- **Medium:** dark mode on Windows uses `salnativewidgets-luna.cxx` dark branches. The owner-draw
  tokens must follow the same dark flag that `hst-icon-theme.patch` uses.

## Rollback
- Remove `hst-ribbon-paint.patch`. The hook defaults to `false`, so behaviour returns to native.
