# Phase 03: Moving the three notebookbars to the new containers, and tuning the ladders

**Effort:** 8–10 days · **Stream:** A · **Depends on:** 02. Re-run after each content patch from 07–09.

## Context
- The three Tabbed `notebookbar.ui` files are about 1 MB each and are already edited by 7 patches.
- HST precedent: `scripts/patches/generate-ribbon-look.py` turns a tree into a patch by editing
  objects by ID, idempotently, as the last step of the series. The migration follows the same
  pattern, so content patches and the structural rewrite never hand-merge.

## Files
- Create `scripts/patches/generate-ribbon-scale.py`, which edits by ID:
  - `PriorityHBox` + `PriorityMergedHBox` → `HstRibbonTab`;
  - each group `GtkGrid` → wrapped in `HstRibbonGroup`, with the caption moved into its caption row;
  - the `GtkSeparator` objects inside groups are removed;
  - `hst-step-*` and element hints are added from `data/ribbon/scaling-ladders.json`;
  - launcher toolbuttons are added from `data/ribbon/launchers.json` (phase 05).
- Create `data/ribbon/scaling-ladders.json`: per app, tab and group, the states, the steps and the
  element hints. Starting values are in `collapse-design.md` §8.
- Generated: `patches/libreoffice/hst-ribbon-scale-ui.patch`, the last ribbon `.ui` patch in
  `series`, after `hst-ribbon-look-ui.patch`. `generate-ribbon-look.py` must be checked: it finds
  Home grids by ID and must still find them inside the wrappers. If it does not, add a wrapper-aware
  lookup. That script is owned by this phase.
- Create `tests/runtime/check-ribbon-scaling.py`. For each app and tab at the scorecard widths:
  - no group is in "»" while a lower step is unused;
  - core groups are visible at the widths the ladder promises (1366: Writer Clipboard, Font and
    Paragraph at `M` or better; Sheets Number; Slides Paragraph);
  - every command can be reached in at most 2 clicks;
  - the height is unchanged and the banner slot is exact.
- Edit `tests/runtime/check-ribbon-home-fit.py`: extend `MUST_SHOW` to states as well as captions.
- Edit `l10n/access-keys-snapshot.json`: regenerate it. Structure changes make it stale.
  **Owned by stream B.** Hand the regenerated file over at each integration point.

## Steps
1. Write the generator so that it is idempotent and byte-stable, and has a `--check` mode.
2. Convert Home on the three apps first. Tune the ladders so that the "Word at an equivalent width"
   targets in the design are met. Freeze the per-width ladder report into evidence.
3. Convert all other tabs and the contextual tabs. Default ladders are allowed where Office has no
   notable policy.
4. Integration protocol with stream B: B's content patches sit before `hst-ribbon-scale-ui.patch`.
   After B merges, A runs the generator and commits the regenerated patch in the same integration
   commit.

## Validation
- `generate-ribbon-scale.py --check` is clean, and the patch applies with `scripts/apply-patches.sh --check`.
- `check-ribbon-scaling.py`, `check-ribbon-home-fit.py`, `check-ribbon-tabs.py`,
  `check-ribbon-contextual.py`, `check-ribbon-keytips.py` and `check-ribbon-banner.py` all pass on gtk3.
- `python3 scripts/l10n/check-access-keys.py --strict` is clean after the snapshot is regenerated.

## Risks
- **High:** generator drift when upstream or content patches change IDs. Mitigation: fail loudly on
  an unknown ID, and keep a unit test with a small `.ui` fixture.
- **Medium:** the owner decision that Format Painter and Clear Formatting are icon-only at all widths
  (beta.5) conflicts with the `L` state showing labels. Keep it icon-only; see open question Q5.

## Rollback
- Remove `hst-ribbon-scale-ui.patch` from `series`. The `.ui` files fall back to
  `PriorityHBox`/fold behaviour, and the engine patch stays dormant.
