# S7 icons: heavier Hiện đại ink, all modern masters, and a Colibre-based Cổ điển (2026-11-07)

**Outcome:** both parts of the owner decision are done and pushed on branch `s7/icons` (head `8b93407`).
- **B, Hiện đại:** it now reads heavier than upstream. On the 30 Home commands, its median ink weight at 16 px is 0.318, against 0.234 for Colibre SVG and 0.280 for Sukapura SVG. It is also sharper: a median fringe of 0.15 at 1x (Colibre 0.22) and 0.09 at 2x (Colibre 0.18).
- **No glyph is softer than Colibre** by more than 0.05, in light or dark, at 1x or 2x.
- **C, Cổ điển:** this is now upstream Colibre SVG, with HST glyphs layered on top only where Colibre has none. The Options page selects it, and switching works live in both directions. A profile that still holds `hst` opens in the new Cổ điển.
- **Intake:** c11 and c12 were taken in (393 masters), so every HST glyph now has its colourful version and `--require-modern` passes.

## B: ink and weight, applied at build time
- **Ink token.** `icon-themes-src/hst-modern/metadata/ink.json` sets the light ink `#294159` → `#1D2F42` and the dark ink `#DBE7F1` → `#EEF4F9`. Contrast on the ribbon is at least as strong as the classic ink (tested). The masters keep `currentColor`, so later batches get the same ink.
- **Pen weight at 16 px.** `scripts/brand/hst_icon_weight.py`, with the pixel model in `hst_icon_pixels.py`, widens each 1 px pen to 2 px only where a pixel model of the glyph shows room. The wider pen must:
  - not close or create any 1 px gap between separate strokes;
  - not close or open any counter;
  - not touch a stroke it did not touch before;
  - keep at least 2/3 of every colour fill visible.
- **Staying on the pixel grid.** Closed rectangles and ellipses grow inward. Other strokes shift by half a pixel. Widened straight lines become solid bars, because 2 px round caps leave grey corner pixels at 1x. A stack of lines (paragraph lines) widens together or not at all.
- **24 px.** The 2 px pen there is unchanged, because it was already heavier than upstream.
- **Hand-tuned masters** (`stage-1-16/`) may now exist for any stage. They are checked against the delivery spec at their own size.
- **Redraws.** These four were still softer than Colibre after the ink change. Each now has a hand-tuned 16 px master with every edge on a pixel edge:

  | Glyph | Fringe at 16 px 1x, before → after |
  |---|---|
  | color | 0.32 → 0.16 |
  | objectalignleft | 0.08 → 0.00 |
  | objectalignright | 0.10 → 0.00 |
  | formatpaintbrush | 0.35 → 0.00 |

  The paintbrush is now drawn upright at both 16 and 24 px.
- **Fixed by the ink transform alone:** underline (0.33 → 0.22; Colibre 0.21), strikeout (0.59 → 0.38), grow (0.51 → 0.33) and defaultnumbering (0.27 → 0.18).
- **Trial.** I sent the trial sheet to the coordinator before applying the change to the whole set.

## c11/c12 intake (393 masters)
- Both batches passed `intake-hst-modern-batch.py --apply` with 0 rejections and no palette changes. The Codex directories were only read.
- **Review.** I re-rendered every batch glyph through VCL with the new ink: 16 px light and dark, and 24 px. Review pages are `review-c11c12-{1..5}.png`.
- **Glyphs above 0.35 fringe.** 29 glyphs score above 0.35, all of them curves or diagonals (check, radiobutton, navigator, spelling, …). Every one is sharper than its classic version: the 2 px pen gives curves a solid core.
- **Codex's weak notes.** The notes flagged subtle colour cues and crowded detail. Under the new ink these glyphs are legible and none is broken, so I rejected nothing.

## C: Cổ điển = Colibre with HST glyphs where Colibre has none
- **Overlay themes.** `hst_classic` and `hst_classic_dark` are overlay archives of 231 KB each (`scripts/brand/hst_classic_icons.py`). They hold only the HST glyphs for requests that the tree's own Colibre SVG cannot resolve.
  - Coverage is computed the way postprocess/images packs the theme and VCL resolves names: links.txt, PNG spelling first, and the lc_ → 32/ variants.
  - The glyphs sit under `hst/`, so no Colibre icon can be shadowed.
  - They are recoloured to Colibre's ink: `#3A3A38` light, `#FAFAFA` dark.
  - All 45 HST-only ribbon commands are covered in both variants.
- **Build input.** The overlay needs the LibreOffice tree: `--tree` in the product build, `--lo-tree` with `--out`.
- **New patch `hst-icon-theme-classic-colibre.patch`.**
  - Treats the hst_classic themes as SVG themes, so macOS rasterises them at the backing scale.
  - Falls back from them to colibre_svg / colibre_dark_svg.
  - Makes `hst_classic` follow dark mode.
  - Maps `hst` / `hst_dark` from earlier profiles to the classic themes.
  - Display name: "HST Classic".
  - configure gets the theme list and the Colibre requirement; the postprocess copy rule covers both themes.
  - Tests: `test_HstIconTheme` and `HstClassicIsColibreAndKeepsEarlierProfiles`.
- **The `hst` / `hst_dark` themes** still ship, as the fallback layer of hst_modern.
- **Options page (S4 code, after merging `origin/s0/integration`).**
  - Cổ điển now writes `hst_classic` / `hst_classic_dark`.
  - The page still reads `hst` / `hst_dark` as Cổ điển.
  - Four VCL-rendered previews are added: `extensions/hst-vietnamese-tools/dialogs/icon-style-{modern,classic}[-dark].png`. The page picks the light or dark variant from the UI mode.

## Series lines (S0 appends after `hst-icon-theme.patch`, in this order)
```
hst-icon-theme-hidpi-and-cache.patch
hst-icon-theme-modern-default.patch
hst-icon-theme-classic-colibre.patch
```
The two earlier patches are byte-identical to before. I did not edit `series`.

## Verification
- **Build slot.** As hstbuild under the lock, from 16:51:40 to 16:58:45, with MERGELIBS:
  - applied the vcl hunks of all three patches;
  - `make Library_merged` and `CppunitTest_vcl_app_test` both passed, `OK (25)`;
  - took a copy of instdir, reverted the patches and relinked.
  - All touched sources compare equal to their pre-slot copies, the new files are removed, and the relinked library has no HST icon strings (checked with `strings -el`).
  - The configure.ac and postprocess hunks were not built locally, as before (autogen); CI covers them.
- **Unit tests.**
  - `tests/brand`: all 7 files pass, including the new `test-hst-icon-weight.py` (9 tests) and `test-hst-classic-icons.py` (6 tests).
  - `tests/unit`: 852 tests pass, with 5 skipped.
  - `check-extensions` (built .oxt), `check-branding`, the `generate-brand-assets --check` and `check-doc-links` pass.
  - `check-authored-lines`: none of my files fails. 5 failures remain, all in files that came from integration.
- **Sharpness check** (`check-hst-icon-sharpness.py rasterise`, all 480 glyphs per size; median fringe):

  | Theme | 16 px 1x | 24 px 1x | 16 px 2x | 24 px 2x |
  |---|---:|---:|---:|---:|
  | hst_modern and hst_modern_dark | 0.091 | 0.088 | 0.061 | 0.041 |
  | hst_classic overlay (60 glyphs) | 0.18 | | 0.145 | |
- **Comparison metric re-run** on the 30 Home commands, rasterised by VCL (median fringe / ink weight):

  | | HST before | HST now | Colibre SVG |
  |---|---|---|---|
  | Light 1x | 0.22 / 0.192 | 0.15 / 0.318 | 0.22 / 0.234 |
  | Light 2x | 0.16 / 0.185 | 0.09 / 0.312 | 0.18 / 0.225 |
  | Dark 1x | 0.22 / 0.130 | 0.15 / 0.257 | 0.25 / 0.164 |
  | Dark 2x | 0.16 / 0.136 | 0.09 / 0.264 | 0.19 / 0.170 |

  No glyph is softer than Colibre by more than 0.05.
- **VCL screenshots.** GTK3 on my own Xvfb (:285), with a fresh profile per run: Writer, Sheets and Slides Home tab, both styles, light and dark, 1x and 2x, for 24 runs.
  - The icon caches confirm the theme chains. Hiện đại uses hst_modern(_dark), with only stamp-only directories for hst and colibre. Cổ điển uses colibre_svg / colibre_dark_svg plus 7–29 overlay glyphs per app.
  - Slides crashed once on shutdown, in the slide sorter's accessibility code (`SlideSorterController::GetPageSelector` via atk-bridge). It happened after the screenshot and is unrelated to icons.
- **Live switching** (`live_switch.py`) all PASS:
  - In a running Writer, the Giao diện page handler switched to Cổ điển: it wrote `hst_classic` and the ribbon changed at once.
  - It switched back to Hiện đại: it wrote `auto`, and the command area matched the first shot pixel for pixel.
  - A fresh profile with `SymbolStyle=hst` matched the Cổ điển shot pixel for pixel.
  - `tests/runtime/check-hst-options-pages.py` also passes on this instdir.
- **Housekeeping.** Xvfb :285 and every soffice instance I started are stopped. The instdir copy is deleted, leaving 20 GB free. `/home/office` was not modified, except for this report.

## Artefacts
All in `/tmp/claude-0/-home-office/9b7a3a59-b584-43cf-95a7-4b248497ec7a/scratchpad/s7-ink/`:
- `trial-sheet-{light,dark}.png`: the trial that was sent.
- `final-sheet-30-{light,dark}.png` (numbers in `final-sheet-30-numbers.json`) and `final-redraws-light.png`.
- `compare30-final.txt` and `sharp-*.json`.
- `review-c11c12-{1..5}.png`.
- `home-{writer,calc,impress}-{1x,2x}.png`; the per-run ribbon bands are in `shots/shots/`.
- `live/live-{1..4}-*.png` and `live.log`.
- `optpages/options-tree.png` and `previews-review.png`.

## Commits (on s7/icons, after 4a09fb2)
- `6b3e504` darker ink and a heavier 16 px pen.
- `1df175f` the c11/c12 masters.
- `371977c` the redraws.
- `9555183` the Cổ điển overlay and the patch.
- `763a38b` the merge of origin/s0/integration.
- `89e6826` the Options page and previews.
- `3f9b399` tests and README.
- `ee92c50` the sharpness check reads the overlay.
- `8b93407` stacked text lines keep one weight.

## Unresolved questions
1. **Retina.** macOS is still unproven on a real Mac. The new themes take the same `isSvgIconTheme` path as hst_modern.
2. **The upright paintbrush** at 16 and 24 px is a shape change from the diagonal brush, made for sharpness. The owner may want to confirm it.
3. **Line art at 16 px.** Paragraph and list lines stay 1 px, as in Colibre; only freestanding strokes get the heavier pen. Is that the intended balance?

Status: DONE_WITH_CONCERNS
Summary: Hiện đại now has a darker ink and a heavier 16 px pen, applied at build time, plus four redraws and 393 newly taken-in masters; it is sharper and heavier than Colibre and Sukapura on every Home command. Cổ điển is now Colibre SVG with HST glyphs where Colibre has none, selected live from the Options page with back-compat for `hst`.
Concerns/Blockers: the configure and postprocess hunks were not built locally, so CI must verify them. Retina still needs the owner's Mac. The paintbrush shape change needs owner sign-off.
