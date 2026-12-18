# HST icons vs upstream LibreOffice sets: measured sharpness in the real ribbon (2026-11-07)

Owner's question (translated): upstream LibreOffice icons look much sharper than HST's own icons; should we switch to the upstream set?

## Answer first

The blur the owner sees comes from **beta.5**. Those glyphs are not snapped to the pixel grid (median 68 % soft edge pixels at 16 px). On macOS they are also drawn at 1x and then stretched to 2x. Upstream looks sharp next to that. The **1.0.0 HST glyphs on branch s7/icons** remove most of the gap:
- At 1x, **HST modern scores a median 0.22, the same as Colibre (0.22)**. HST classic snapped scores 0.30.
- At 2x, HST modern scores 0.16. Colibre PNG scores 0.22, and the pixel doubling makes it look blocky. Colibre SVG scores 0.18 and Sukapura SVG 0.17.

On the 30 shared Home commands, HST modern is clearly softer than Colibre on 6 to 7 glyphs and clearly sharper on 5 to 9.

**Recommendation: (B).** Keep HST modern as the default, and redraw the handful of glyphs that measure softer than Colibre. Do not make Colibre the default. Option (C) is cheap but optional, and it has a coverage hole: 45 ribbon commands have an icon only in HST.

## Method

- **Build.** I used a `cp -a` copy of the beta.5 rc instdir (`scratchpad/rc-inst/instdir`; its `images_hst.zip` is byte-identical to the shared tree's beta.5 archive). The 1.0.0 themes were built from `/home/wt-s7-icons` (`scripts/brand/build-hst-icon-theme.py --out`, HEAD 4a09fb2) into scratch. The worktree was not modified.
- **Rendering.** GTK3 VCL, my own Xvfb (`:247`, `:248`), fresh profile, light mode, vi_VN. SymbolStyle was set in the profile, the window was 1920×1000 logical, and the Home tab was clicked before each screenshot. Shots were taken at `GDK_SCALE=1` and `2` for Writer, Sheets and Slides: 8 sets × 2 scales × 3 apps = 48 GUI starts.
- **No 1.0.0 C++ build exists.** No instdir contains `HstIconTheme.hxx` code (no `hst-icon-cache-version` string in any `libvcllo.so`). I did not build anything. Sets 2 and 3 therefore ran on beta.5 C++. On Linux this changes only two things:
  - Icons HST lacks fall back to PNG Colibre instead of `colibre_svg`, so they are pixel-doubled at 2x.
  - `hst_modern` has no `hst` fallback. This made no difference here, because the built `images_hst_modern.zip` already substitutes classic glyphs (1450 entries).
- **macOS not reproduced.** The macOS fix (`isSvgIconTheme`, which rasterises at the backing scale) only applies on macOS and could not be reproduced here. The 2x Linux numbers show what HST looks like once that fix is in.
- **Metric.** I used the "fringe share" of `tests/runtime/hst_vcl_icon_raster.py`: among inked pixels (alpha ≥ 8 %), the share that is only partly covered (alpha < 80 %). Lower is sharper.
  - SVG sets were rasterised through VCL's own pipeline (SvgTools + Primitive2DTools, the same calls as `loadFromSvg`). I checked these against VCL's icon cache from the GUI runs: 315 of 315 overlapping rasters match within 2/255 alpha.
  - PNG sets use the archive PNG at 1x. At 2x they use VCL's cached raster or the nearest-neighbour double, which is what VCL draws.
  - A second metric, "half-tone share" (luminance anti-aliasing at edges, which also catches colour edges), is in `metric.json`.

## Comparison sheets

All in `/tmp/claude-0/-home-office/9b7a3a59-b584-43cf-95a7-4b248497ec7a/scratchpad/icon-compare/`:
- `compare-1x.png` and `compare-2x.png`: Writer, Sheets and Slides stacked. Each lists sets 1–4e. Crops are upscaled 3× nearest-neighbour.
- `compare-{1x,2x}-{writer,calc,impress}.png`: one sheet per app.
- Regions: Clipboard + Font + Paragraph. In Sheets the third group is Alignment ("Căn chỉnh"). Slides also includes the Slide group, which sits between Clipboard and Font.
- Sets shown:
  1. beta.5 hst
  2. s7 hst snapped
  3. s7 hst_modern
  - 4a. colibre (PNG)
  - 4b. colibre_svg
  - 4c. sukapura_svg (the upstream macOS default)
  - 4d. sukapura (PNG)
  - 4e. breeze (PNG)

Visual notes:
- beta.5 strokes are visibly grey and doubled.
- s7 snapped and modern are crisp on bullets, indents, alignment, save, print and bold.
- At 2x, Colibre PNG is blocky (doubled pixels).
- Sukapura and Colibre also look "sharper" because their **ink is heavier and darker, with colour accents**. HST's thin #294159 strokes have lower contrast at 16 px even when they are equally snapped.

## Median fringe share, 30 Home commands at their ribbon size (16 px; Paste 24 px)

| Set | 1x | 2x |
|---|---:|---:|
| 1 HST classic beta.5 (shipped) | **0.68** | 0.45 |
| 2 HST classic 1.0.0 snapped | 0.30 | 0.23 |
| 3 HST modern 1.0.0 | **0.22** | **0.16** |
| 4a Colibre PNG (upstream Windows default) | 0.22 | 0.22 (blocky) |
| 4b Colibre SVG | 0.22 | 0.18 |
| 4c Sukapura SVG (upstream macOS default) | 0.23 | 0.17 |
| 4d Sukapura PNG | 0.16 | 0.16 (blocky) |
| 4e Breeze PNG | 0.18 | 0.18 (blocky) |

Upstream defaults are platform-specific (`vcl/source/app/IconThemeSelector.cxx:54-100`): sukapura_svg on macOS, colibre on Windows, elementary on GNOME and breeze on KDE. The owner's Mac would therefore show **Sukapura SVG**, not Colibre.

### Per icon, 1x

| Command | beta5 | s7 hst | s7 modern | colibre | colibre_svg | sukapura_svg |
|---|---:|---:|---:|---:|---:|---:|
| paste (24) | 0.60 | 0.13 | 0.03 | 0.06 | 0.06 | 0.18 |
| cut | 0.64 | 0.65 | 0.65 | 0.68 | 0.68 | 0.68 |
| copy | 0.69 | 0.06 | 0.05 | 0.05 | 0.05 | 0.06 |
| formatpaintbrush | 0.49 | 0.41 | 0.35 | 0.16 | 0.16 | 0.24 |
| setdefault | 0.63 | 0.58 | 0.23 | 0.47 | 0.47 | 0.37 |
| bold | 0.63 | 0.14 | 0.14 | 0.24 | 0.24 | 0.15 |
| italic | 0.63 | 0.48 | 0.48 | 0.48 | 0.48 | 0.50 |
| underline | 0.35 | 0.33 | 0.33 | 0.21 | 0.21 | 0.16 |
| strikeout | 0.56 | 0.59 | 0.59 | 0.44 | 0.44 | 0.49 |
| superscript | 0.63 | 0.62 | 0.62 | 0.72 | 0.72 | 0.58 |
| subscript | 0.71 | 0.62 | 0.62 | 0.62 | 0.62 | 0.58 |
| color | 0.66 | 0.42 | 0.42 | 0.26 | 0.26 | 0.32 |
| charbackcolor | 0.59 | 0.45 | 0.21 | 0.64 | 0.64 | 0.35 |
| grow | 0.70 | 0.51 | 0.51 | 0.51 | 0.51 | 0.46 |
| shrink | 0.75 | 0.56 | 0.56 | 0.58 | 0.58 | 0.38 |
| defaultbullet | 0.77 | 0.00 | 0.00 | 0.16 | 0.16 | 0.16 |
| defaultnumbering | 0.79 | 0.27 | 0.27 | 0.21 | 0.21 | 0.23 |
| incrementindent | 0.85 | 0.10 | 0.10 | 0.16 | 0.16 | 0.07 |
| decrementindent | 0.84 | 0.10 | 0.10 | 0.16 | 0.16 | 0.07 |
| objectalignleft | 0.73 | 0.13 | 0.08 | 0.00 | 0.00 | 0.47 |
| centerpara | 0.89 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| objectalignright | 0.73 | 0.13 | 0.13 | 0.00 | 0.00 | 0.49 |
| justifypara | 0.86 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| linespacing | 0.79 | 0.22 | 0.22 | 0.26 | 0.26 | 0.13 |
| controlcodes | 0.60 | 0.23 | 0.08 | 0.16 | 0.16 | 0.10 |
| searchdialog | 0.79 | 0.52 | 0.29 | 0.39 | 0.42 | 0.05 |
| undo | 0.68 | 0.62 | 0.62 | 0.58 | 0.58 | 0.28 |
| redo | 0.67 | 0.58 | 0.58 | 0.58 | 0.58 | 0.28 |
| save | 0.52 | 0.07 | 0.02 | 0.03 | 0.03 | 0.03 |
| print | 0.61 | 0.00 | 0.00 | 0.04 | 0.04 | 0.17 |

The full 2x table is in `table.md` next to the sheets.

Diagonal and curved glyphs (cut, italic, superscript and subscript) are inherently anti-aliased in every set, at about 0.5–0.7.

**Where HST modern is softer than Colibre by more than 0.05:**
- vs Colibre SVG at 1x (7): formatpaintbrush, underline, strikeout, color, defaultnumbering, objectalignleft, objectalignright.
- vs Colibre SVG at 2x (6): formatpaintbrush, underline, strikeout, color, grow, objectalignright.
- vs Colibre PNG at 1x: the same 7.

**Where HST modern is sharper by more than 0.05:**
- at 1x: 9 icons, including setdefault, charbackcolor, bold, bullets and indents, controlcodes and searchdialog.
- at 2x: 5 icons.

## Coverage: commands in the three `notebookbar.ui` (beta.5 instdir, `action-name`)

| Scope | Commands | HST beta.5 | HST 1.0.0 (s7) | Colibre (= colibre_svg = colibre_dark) | Sukapura | Breeze |
|---|---:|---:|---:|---:|---:|---:|
| Writer | 443 | 296 | 307 | 369 | 372 | 372 |
| Sheets | 408 | 288 | 291 | 321 | 325 | 325 |
| Slides | 410 | 281 | 290 | 353 | 356 | 356 |
| All, unique | 728 | 506 | 517 | 594 | 598 | 597 |

- **45 commands have an icon in HST but not in Colibre.** These are:
  - 13 `org.hst.office.vi:*` (Nd30Wizard, ConvertEncoding, FormatVnd, ShowSolutions, …)
  - the statistics dialogs
  - ClearContents, TextWrap, ThemeDialog, SetRowHeight/ColumnWidth, InsertSparkline and others.

  Colibre alone would show these as text or blanks.
- **122 commands have an icon in Colibre but not in HST.** Today these already fall back to Colibre inside the HST theme, so the ribbon is already mixed.
- **89 commands have an icon in neither.**
- **colibre_dark covers every command colibre covers** (0 missing), and colibre_dark_svg ships too. HST has hst_dark and hst_modern_dark.
- HST modern draws a colourful glyph for only **50 of the 517** HST-covered ribbon commands (87 stage-1 masters). The rest are classic shapes in the modern theme. No newer Codex batches exist in the worktree: it is clean, with only `glyphs/stage-1`.
- Coverage counts follow VCL's `cmd/{sc_,lc_,32/}<command>` naming plus `links.txt`. Some paragraph-alignment buttons render under other names (`objectalignleft` / `objectalignright`), so counts are ±a few.

## Trade-offs

| | (A) Colibre default + HST glyphs for HST-only | (B) HST modern default, redraw glyphs softer than Colibre | (C) Colibre offered as "Cổ điển" |
|---|---|---|---|
| Sharpness | Same median as HST modern at 1x. On macOS it must be `colibre_svg`: plain `colibre` is PNG, which is drawn at 1x and stretched on Retina with stock code, and pixel-doubled on Windows and Linux at 200 %. | Already equal to or better than Colibre on median. About 7 glyphs to redraw. | Same as A for the user who opts in |
| Brand and look | Looks like LibreOffice. Mixed style with the HST-only glyphs. Loses the deliberate colourful identity the owner chose. | HST identity kept. Remaining weakness: thin, low-contrast ink. | Brand default kept |
| Licence | Colibre is **CC0** (`icon-themes/colibre*/COPYING-ICONS`: no attribution required). Sukapura is MPL-2.0. Breeze is GPL-2.0+. HST glyphs are CC-BY-4.0 (HASON TECH), with the mark as a trademark. | No change | Colibre CC0: no obligation |
| HST-only commands | Need an overlay theme (Colibre base + HST glyphs) and a fallback chain change in C++ | Covered | **45 commands lose their icon** unless Colibre is overlaid with the HST glyphs (same work as A) |
| Dark mode | colibre_dark / colibre_dark_svg available, full parity | hst_modern_dark / hst_dark already built | colibre_dark available |
| Effort | Medium: selector and fallback patch, overlay archive build, re-test all three ribbons | Low: redraw or re-tune about 7 masters at 16 px, rerun `check-hst-icon-sharpness.py` | Low for the plain theme; medium to cover the HST-only gap |

## Recommendation: (B)

1. Ship the 1.0.0 icon work: the C++ hidpi and fallback patches plus the snapped glyphs. This is what removes the blur the owner sees on the Mac.
2. Redraw or re-tune the glyphs that measure softer than Colibre: formatpaintbrush, underline, strikeout, color (font colour), defaultnumbering, grow, and objectalign left/right. Add a CI gate so that every stage-1 glyph scores at most Colibre SVG + 0.05 at 16 px.
3. Consider a slightly heavier or darker ink for 16 px. Much of the "upstream looks sharper" impression is contrast, not edge quality.
4. (C) is optional and should only be added with the HST-glyph overlay, and only as `colibre_svg` on macOS.

## Housekeeping

- Started and stopped: Xvfb `:247` and `:248`, all soffice instances, and the orphaned at-spi/dbus helpers from the first, aborted run. None remain.
- Instdir copies (`icon-compare/instdir`, `instdir2`) were deleted.
- `/home/office` and `/home/wt-s7-icons` were not modified.
- Scripts are in `scratchpad/icon-compare/tools/`: `shoot.py`, `rasterise.py`, `metric.py`, `coverage.py`, `sheet.py`, `table.py`, `compared_commands.py`.

## Unresolved questions

- I could not reproduce macOS Retina here. Confirming on the owner's Mac needs a 1.0.0 build that includes the C++ patches.
- Should option (C) exist at all, given the 45-command coverage hole? This is a product decision for the owner.
