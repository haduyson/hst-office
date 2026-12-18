# S7 icons — blurry-icon fix P0 and P1 (2026-11-07)

**Outcome:** P0 and P1 are done and pushed on branch `s7/icons`.
- P0 is one new appended patch. It passed the local build and its CppUnit test. At `GDK_SCALE=2` the cached icons are 2x, the fallbacks come from `colibre_svg`, and the version-change purge was proven on a real profile.
- P1 snaps every HST glyph to whole-pixel pens. VCL's own rasters now have a median fringe share of **0.18 at 16 px** (it was **0.68**) and **0.16–0.17 at 24 px** (it was **0.60**).
- The macOS Retina check is still open. It is queued for the owner's Mac on Mon 11-09.

## P0: patch `hst-icon-theme-hidpi-and-cache.patch` (new, appended)

- **The macOS guard.** At `vcl/source/image/ImplImage.cxx:67-77`, the guard now calls `vcl::hst::isSvgIconTheme()`. It accepts `*_svg`, `hst` and `hst_dark`, so HST icons are rasterised at the Retina backing scale.
- **Fallbacks.** `ImplImageTree::fallbackStyle` now sends `hst` to `colibre_svg` and `hst_dark` to `colibre_dark_svg`, and `colibre_dark_svg` falls back to `colibre_dark`. This replaces the `hst_dark` → `colibre_dark` hunk of `hst-icon-theme.patch`.
- **The cache purge.** It lives in `ImplImageTree.cxx`, which S7 owns, so no other stream's file is touched. Once per theme and process, `<UserInstallation>/cache/<theme>/hst-icon-cache-version` is compared with `HST_RELEASE+build` (e.g. `1.0.0-beta.5+500`). On a mismatch that theme's raster directory is deleted and stamped again. Other cache users (Skia, OpenGL) are untouched.
  - Upgraded profiles have no stamp, so they are purged once.
  - A switch to a new default theme writes into new `cache/<theme>` directories, so it can never show stale rasters.
- **New files.**
  - `vcl/inc/HstIconTheme.hxx`: header-only, so the test needs no new export.
  - `vcl/qa/cppunit/app/test_HstIconTheme.cxx`: 3 tests, covering the theme traits, the fallbacks and a purge on a temp directory.
  - `vcl/CppunitTest_vcl_app_test.mk` gains the new test object and `comphelper`.
- **Build.** I built as hstbuild under `flock lo-make.lock` with `make Library_merged CppunitTest_vcl_app_test`, which gave `OK (23)`. I then copied instdir to my scratchpad and reverted the patch. Finally I rebuilt `Library_merged`; the source files compare equal to the pre-patch copies. The lock was held from 11:30:44 to 11:40:04.

## P1: pixel snapping

- **The cause.** VCL draws stroked lines with a half-device-pixel offset but fills with none. I measured this through VCL itself:
  - a 1 px line on an integer coordinate is crisp at 1x but 0.5/1/0.5 at 2x;
  - a filled rectangle is crisp at both scales.

  A stroked SVG therefore cannot be sharp at both 1x and 2x. The build ships snapped strokes as **filled outlines**: one ribbon polygon per smooth run plus round-join discs. Overlapping parts are separate `<path>` elements, because VCL filled multi-contour paths even-odd in the test, with or without `fill-rule="nonzero"`.
- **The snapping rules.**
  - Pens: 1 px at 16, **2 px at 24 (owner decision)** and 3 px at 32. Heavier pens keep their ratio.
  - Line centres land on the pixel lattice.
  - Badge transforms are flattened.
  - Tiny round dots become solid squares.
  - The editable 24-unit masters are unchanged.
- **Code.** All under `scripts/brand/`:
  - `hst_icon_snap.py`, `hst_icon_lattice.py`, `hst_icon_outline.py`, `hst_icon_emit.py`, `hst_svg_math.py`, `hst_svg_path.py`;
  - `build-hst-icon-theme.py` uses them; trademark masters are shipped as drawn.
- **16 px Home and quick-access glyphs.**
  - 78 hand-tuned masters are in `icon-themes-src/hst/glyphs/stage-1-16/`, with viewBox 16 and whole-pixel pens.
  - 9 were redrawn by hand: bold (2 px), cut, datafilterautofilter, spacing, objectposition, togglemergecells, incrementindent, decrementindent and save.
  - The other 69 began as snapped drafts. I reviewed each one at 6x in VCL renders and accepted it as an editable 16-grid master.
- **Size.** `images_hst.zip` grows from 730 KB to 1.32 MB per theme.

### Measurements (VCL only, never rsvg)

All values are the median fringe share: of the inked pixels, the share that is only partly covered.

**Full theme**, 454 icons per size, through VCL's SVG pipeline:

| Scale | Size | Before | After |
|---|---|---:|---:|
| 1x | 16 px | 0.68 | **0.18** |
| 1x | 24 px | 0.61 | **0.16** |
| 1x | 32 px | 0.48 | **0.10** |
| 2x | 16 px | 0.48 | **0.15** |
| 2x | 24 px | 0.37 | **0.07** |
| 2x | 32 px | 0.29 | **0.05** |

The "before" figures reproduce the debugger report's 0.68 / 0.60, which validates the method.

**GUI cache**, read after a GTK3 start of Writer, Sheets and Slides:

| Scale | Size | Rasters | Median after |
|---|---|---:|---:|
| 1x | 16 px | 420 | **0.18** |
| 1x | 24 px | 210 | **0.17** |
| 2x | 16 px | 30 | **0.28** |
| 2x | 24 px | 42 | **0.14** |

In the GUI run at 2x:
- every raster is 2x its logical size;
- there is no `cache/colibre/200` directory, so the fallbacks are SVG Colibre;
- every theme cache directory carries the stamp.

The remaining fringe comes from diagonals and curves, which no pixel grid can make solid.

## Tests run
- `make CppunitTest_vcl_app_test`: OK (23), including `HstIconThemeTest` ×3.
- `tests/brand/test-hst-icon-snap.py` (10 tests, new) and `tests/brand/test-hst-icon-theme.py` (6): OK. `tests/unit/test_ribbon_extensions_tab.py`: OK.
- `scripts/generate-brand-assets.py --check`, `scripts/check-authored-lines.py` (0 failures) and `scripts/check-doc-links.py`: OK.
- `tests/runtime/check-hst-icon-sharpness.py` (new):
  - `rasterise` on the before and after themes;
  - `cache` with `--scales 1,2`: exit 0;
  - the purge on a real profile: a fake `beta.4` stamp plus a stale raster were dropped and the stamp rewritten on the next start.
- **The gen backend** ignores `GDK_SCALE`. Under gen nothing is cached at 200 %, so the 2x proof is the GTK3 (svp surface) run. Proving gen at 2x would need `Xft.dpi=192`, which I did not run.

## Review images
All are in `/tmp/claude-0/-home-office/9b7a3a59-b584-43cf-95a7-4b248497ec7a/scratchpad/s7-icons/`.

Every sheet is rendered by VCL. Each row has 4 columns: before 1x, after 1x, before 2x, after 2x, with the fringe share under each cell.
- `review-16px-home-qat-78.png`: all 78 at 16 px. For viewing it is split into `review-16px-page-1.png` … `review-16px-page-6.png`.
- `review-24px-home-qat-78.png`: the same 78 at 24 px with the 2 px pen. Pages: `review-24px-page-1.png` … `review-24px-page-6.png`.
- `ui-font-group-1x-zoom4-before-top-after-bottom.png`: the real Writer ribbon at 1x (B/I/U/S/x²/x₂), before on top and after below.

## Branch, commits and series line
- Branch `s7/icons`, pushed to origin and based on origin/main `f2e6cbd`:
  - `aa54663` fix(icons): rasterise HST icons at the backing scale on macOS and purge stale icon rasters
  - `dce558d` feat(icons): pixel-snapped HST glyphs with whole-pixel pens
  - `3f43432` test(icons): runtime sharpness check on VCL's own icon rasters
- **Series line** for S0 to append. It must come after `hst-icon-theme.patch`; appending at the end is fine:
  `hst-icon-theme-hidpi-and-cache.patch`
- **Integration note.** `scripts/brand/apply-icon-overrides.py` stages the new zips. Shipping P1 needs only the normal build of `postprocess` packimages, with no C++ change.

## Follow-up already agreed with the coordinator
- The hst_modern delivery spec was sent and accepted.
- **W1** is the next task, not part of this delivery: the launcher glyph plus the 22 commands that have no icon in any theme, plus aliases.
- **hst_modern** has a count of 476 modern glyphs. Its VCL hunk (SVG-theme guard, fallback chain, SymbolStyle `auto` → hst_modern) will be a later appended patch.

## Unresolved questions
1. Retina: the owner's Mac check on Mon 11-09 at 08:00 is the only real proof on macOS. The macOS backend (Skia or Quartz) may treat fill edges differently from svp/cairo, but fills are the least backend-dependent case.
2. At 24 px the 3 px bold B nearly closes its counters. Does the owner want a hand-tuned 24 px B?
3. Should the 362 Stage-2 families get hand-tuned 16 px masters later, or does auto-snap (median 0.18) suffice?

**Status:** DONE_WITH_CONCERNS
**Summary:** P0 patch built and tested, and P1 snapping shipped with a median 16 px fringe of 0.68 → 0.18 measured through VCL. Branch `s7/icons` is pushed (3 commits); the series line is `hst-icon-theme-hidpi-and-cache.patch`.
**Concerns:** macOS Retina is only verified by code path and Linux runs until the owner's Mac check on 11-09. The gen backend at 2x was not exercised (it ignores `GDK_SCALE`).

## Addendum, 12:58: W1, the hst_modern default and batch intake

- **W1** (`e7d0777`): 24 Writer commands that had no icon in any theme get classic glyphs in `glyphs/stage-3/`. The ribbon dialog launcher `sfx2/res/symphony/morebutton` gets an 11 px pixel glyph made of fills, so it is crisp at 1x and 2x. ReportError and the update Check addon command get glyphs, resolved by their URL path. Seven commands become aliases of existing glyphs (the four MailMerge navigation commands, FootnoteDialog, PasteSpecial, SortDialog). The 24 px bold B is hand-tuned with open counters.
- **hst_modern build** (`4eaa2f3`): `build-hst-icon-theme.py` writes `hst_modern` and `hst_modern_dark`. Each modern master is checked against the delivery spec, snapped, and recoloured light→dark from `palette.json`. A glyph not drawn yet keeps its classic shape and is listed. `--require-modern` is the release gate. `intake-hst-modern-batch.py` validates a delivered batch.
- **Intake**: c9 had 35/35 masters pass, c10 53/53, so 0 violations. All 87 stage-1 masters are in the tree (`88ca6e2`), including the white eraser.
- **New patch `hst-icon-theme-modern-default.patch`** (`52374aa`):
  - Automatic picks hst_modern / hst_modern_dark, then the classic hst / hst_dark.
  - The options page values `hst_modern` (Hiện đại) and `hst` (Cổ điển) follow the dark UI.
  - The modern themes are treated as SVG themes on macOS. A modern glyph falls back to hst, then to colibre_svg.
  - configure and postprocess install the two new themes.
  - Local build: the vcl hunks were applied on top of P0 under the lock. `Library_merged` passed and `vcl_app_test` gave OK (24), including the new `HstModernIsTheDefaultStyle`. The tree was reverted and relinked 12:49–12:56. The configure and postprocess hunks were not built locally, because changing `configure.ac` in the shared tree would make make re-run autogen; CI verifies them.
  - GUI check on a fresh profile: Automatic selected hst_modern. Median fringe was 0.17/0.16 at 1x and 0.18/0.11 at 2x, the cache directories are stamped, and the fallbacks come from SVG Colibre.
- **Series lines**, in order, after `hst-icon-theme.patch`:
  `hst-icon-theme-hidpi-and-cache.patch`
  `hst-icon-theme-modern-default.patch`
- **Review sheets**, in the scratchpad `s7-icons/`:
  - `review-w1-classic-1.png` and `review-w1-classic-2.png` (an earlier render: insertlabels, headingrowsrepeat, setcolumnwidth, setrowheight, sidebardeck.a11ycheckdeck and the 24 px B were revised after it, and only part of that was re-rendered, in `sheet-w1b.png`);
  - `review-modern-batch1-{light,dark}.png`, plus `-page-1..6`.
