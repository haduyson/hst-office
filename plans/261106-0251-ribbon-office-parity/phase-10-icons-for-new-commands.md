# Phase 10: Original HST glyphs for new commands, group buttons and launchers

**Effort:** 10–15 days of design plus 2–3 days of integration · **Stream:** B (design can be a third person) · **Depends on:** 01 for the list. Delivers in batches to 04–09.

## Context
- The HST icon themes `images_hst.zip` and `images_hst_dark.zip` are built by
  `scripts/brand/build-hst-icon-theme.py` from SVG masters in `icon-themes-src/hst/`. That gives
  446 masters today (INTEGRATION.md).
- Rule: original HST artwork only; never Microsoft artwork, never copied Colibre. Light and dark
  share the geometry. Viewports are 16, 24 and 32.

## Work
1. From `office-parity.json`, list new commands without a HST key. Alias to an existing master
   where the meaning is the same; otherwise request a new master.
2. Group glyphs for collapsed groups, 32 px: one per group that can reach `C`. About 60 groups
   across the three apps; many reuse a command glyph, for example the Font group reuses the font
   glyph (UNVERIFIED count).
3. The launcher glyph (↘ corner), 12/16 px.
4. Run `build-hst-icon-theme.py --check`, `tests/brand/test-hst-icon-theme.py`, and
   `scripts/brand/audit-hst-icon-coverage.py` so that new commands show no Colibre fallback.

## Files
- Add new SVG masters under `icon-themes-src/hst/`.
- Edit the name and alias tables under `icon-themes-src/hst/metadata/`, including
  `integration-map.json`.

## Validation
- The coverage audit lists 0 fallbacks for commands added in 07–09 at scale 1 and 2, light and dark.
- The owner signs off on contact sheets.

## Risks
- **Medium:** design throughput is the real bottleneck for parity (an estimated 80–150 new or
  aliased glyphs; refined in phase 01). Mitigation: aliases first, then batches by app priority:
  Writer, Sheets, Slides.

## Rollback
- Masters are additive. Removing them makes the commands fall back to Colibre, which the audit
  flags, but nothing breaks.
