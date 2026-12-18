# Phase 02: Collapse engine (`HstRibbonTab`, `HstRibbonGroup`)

**Effort:** 15–20 days, multi-week · **Stream:** A (engine and look) · **Depends on:** 00

## Context
The design is in `collapse-design.md`. The engine replaces whole-group hiding with per-group states
`L/M/S/G<n>/C` driven by a per-tab ladder. The existing `PriorityHBox` and `PriorityMergedHBox`
stay as they are for the other notebookbar variants.

## Files (new patch `patches/libreoffice/hst-ribbon-scale-engine.patch`, after `hst-ribbon-fold.patch` in `series`)
- Create `vcl/inc/HstRibbonScaling.hxx`: pure ladder selection, no LibreOffice types.
- Create `vcl/inc/IRibbonScalable.hxx`, `vcl/inc/HstRibbonGroup.hxx`, `vcl/inc/HstRibbonTab.hxx`.
- Create `vcl/source/control/HstRibbonGroup.cxx` and `vcl/source/control/HstRibbonTab.cxx`.
- Edit `vcl/Library_vcl.mk`: add the two `.cxx` files.
- Edit `vcl/source/window/builder.cxx`:
  - create `sfxlo-HstRibbonTab` and `sfxlo-HstRibbonGroup` next to `sfxlo-PriorityHBox`
    (current lines 1378-1392);
  - keep `hst-*` style classes on the window (next to `priority-`, line 2989).
  - `hst-ribbon-nd30.patch` already edits this file, so the new hunk lands after it and is kept small.
- Edit `include/vcl/toolbox.hxx` and `vcl/source/window/toolbox2.cxx` only if switching
  `ButtonType`/size at runtime needs a re-layout hook. Check this first: `SetButtonType()` already
  calls `ImplInvalidate(true)`.
- Edit `sfx2/source/sidebar/SidebarToolBox.cxx`: `NotebookbarToolBox` implements
  `IRibbonScalable` per-element hints (`hst-m-*`, `hst-s-*`, `hst-keep-large`, `hst-min-width-NN`).
- Create `tests/unit/test_ribbon_scaling.py`. It compiles `HstRibbonScaling.hxx` with a driver,
  the same pattern as `tests/unit/test_ribbon_banner_geometry.py`.
- Create `vcl/qa/cppunit/hstribbonscaling.cxx`, a CppUnit test (optional if the Python driver
  covers it), registered in an existing vcl CppUnit makefile.

## Steps
1. Write the pure helper: inputs are widths `w[g][s]`, the step list and the available width.
   Outputs are the state per group and the overflow list. Unit-test it for monotonicity, skipped
   steps, the exact boundary, overflow, and an empty ladder (default right-to-left).
2. Write `HstRibbonGroup`:
   - state application, measurement with the paint lock, the cache, `C` mode;
   - the popup, reusing `NotebookbarPopup` like `DropdownBox::PBClickHdl` does;
   - the accessible name and role of the group button, and dispose safety.
3. Write `HstRibbonTab`:
   - the ladder from `hst-step-N-STATE` classes or the default;
   - step 0 folds the right block;
   - the final "»" fallback;
   - cache invalidation on `DataChanged`, context and item visibility;
   - a LibreOfficeKit passthrough.
4. Wire the builder and add the `hst-*` class pass-through.
5. Add a temporary developer `.ui` fixture, a copy of the Writer Home tab using the new classes.
   Use it to exercise the engine before phase 03 converts the real files.

## Validation
- `test_ribbon_scaling.py` passes. `make CppunitTest_vcl_*` passes for the touched vcl modules.
- On the fixture under Xvfb, drag the width from 1920 to 800. States change one step at a time,
  never oscillate, nothing becomes unreachable, and the ribbon height stays 164 px.
- `check-ribbon-keytips.py` passes on the fixture: a collapsed group button gets a tip, and its popup
  gets command tips.

## Risks
- **High:** re-entrant layout with the banner's deferred event. Mitigation: re-entrancy guard plus
  determinism (see `collapse-design.md` §9).
- **High:** focus loss when the focused group collapses. Mitigation: move focus to the group button first.
- **Medium:** runtime `SetButtonType` on gtk3 native toolbars may not change the requisition until
  the next idle. Mitigation: measure after `ImplFormat` (force `ImplFormat(true)`), and verify on gtk3 first.

## Rollback
- Remove `hst-ribbon-scale-engine.patch` from `series`. No `.ui` file uses the new classes until
  phase 03, so the product is unchanged.
