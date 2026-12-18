# Blurry HST icons: root cause and 1.0.0 fix (2026-11-07)

Owner report (translated from Vietnamese): "The icons/emoji across the HST Office apps look not sharp, as if blurred or smeared, not crisp like the text."

Scope: investigation only. No product code was changed or pushed. Sources are origin/main (f2e6cbd) plus the upstream tree pinned in `upstream/libreoffice` (series applied). The runtime check used a `cp -a` copy of the shared instdir (beta.5 series) under Xvfb with GTK3 and a fresh profile, at `GDK_SCALE=1` and `GDK_SCALE=2`. All processes and displays were stopped afterwards.

## Executive summary

There are three independent causes. Which one the user sees depends on the platform and the scale factor.

1. **macOS Retina, the owner's platform (Mac M2): every HST icon is rasterised at 1x and then upscaled 2x.** VCL rasterises icons at the surface scale on macOS only when the theme name ends in `_svg` (`vcl/source/image/ImplImage.cxx:67-77`). The theme is named `hst` / `hst_dark`, so the SVGs are rendered at 100 % (`CountDPIScaleFactor` always returns 100 on macOS, `vcl/source/window/window.cxx:924-943`). Quartz or Skia then stretches that 16/24 px bitmap into the 2x backing store with a smooth filter (`vcl/inc/skia/utils.hxx:241-259`). Text is drawn natively at 2x by CoreText, which is exactly the contrast the owner describes. This is the primary root cause.
2. **All platforms at 1x: the glyph geometry is not on the pixel grid.** The masters use a 24-unit grid with a 1.65-unit stroke (`icon-themes-src/hst/glyphs/*/*.svg`, e.g. `stage-1/save.svg:6`). `scripts/brand/build-hst-icon-theme.py:55-59` ships the same geometry for 16, 24 and 32 px and only changes `width`/`height`. That gives strokes of 1.10, 1.65 and 2.20 px, and at 16 px the coordinates fall on thirds of a pixel. VCL's own rasteriser output, read from its icon cache, shows **a median of 68 % of inked pixels at 16 px and 60 % at 24 px are partial-alpha fringe**. Each stroke becomes a grey band or a doubled line instead of a solid 1 px line.
3. **Windows and Linux at 150/200 %: Colibre fallback PNGs are pixel-doubled.** Icons that HST does not draw fall back to Colibre PNGs. These are upscaled with `BmpScaleFlag::Fast`, which is nearest neighbour (`vcl/source/image/ImplImageTree.cxx:211-218`). Every cached `colibre/200/*` raster consists of 100 % uniform 2x2 blocks, so they look blocky or jaggy next to the crisp HST SVGs.

**Emoji:** the product UI contains no colour emoji. The only emoji-presentation character in shipped UI is ✅ in the Basic IDE object-browser status (`l10n/vi/basctl.jsonl:37`, an upstream string), and it is a developer-only surface. The other "symbols" are text arrows (◂ ▸ ▾ →) set as ordinary font glyphs. They are not the cause.

**Fix direction for 1.0.0:**
- (P0) Treat `hst`/`hst_dark` as SVG themes on macOS, so icons are rasterised at the backing scale.
- (P0) Fall back to `colibre_svg` / `colibre_dark_svg` instead of the PNG Colibre.
- (P0) Purge the per-profile icon raster cache on version change.
- (P1) Emit size-specific, pixel-snapped glyphs (hand-tuned 16 px for the Home/QAT families, automatic snapping for 24/32 px), checked against VCL's real rasteriser.

## Q1. Format and requested sizes

| Item | Evidence |
|---|---|
| Shipped format | **SVG only.** `images_hst.zip` / `images_hst_dark.zip` contain `cmd/sc_*.svg` (16 px viewport), `cmd/lc_*.svg` (24 px) and `cmd/32/*.svg` (32 px); the instdir zip has 0 PNGs. `links.txt` aliases the `.png` request names to the `.svg` files (`build-hst-icon-theme.py:62-70`). |
| `_svg` theme path | Not used. The theme ids are `hst`/`hst_dark` (`hst-icon-theme.patch`, configure and IconThemeInfo hunks). This SVG-in-zip theme loads through `ImplImageTree::getPaths` (`.png` first, then `.svg`, `ImplImageTree.cxx:240-249`), and its `.svg` entries are rasterised by `vcl::bitmap::loadFromSvg` (`ImplImageTree.cxx:182-192` → `vcl/source/bitmap/BitmapTools.cxx:75-118`, drawinglayer with AA). |
| Ribbon (notebookbar) | Small buttons use `sc_` 16 px (B/I/U measured as 15 rows tall at 100 %). Large buttons (Paste "Dán") use `lc_` 24 px (measured 20 rows, which matches the 1.7-21.8 unit extent). `sw/uiconfig/swriter/ui/notebookbar.ui` uses `icon_size` 1 (×16), 3 (×70) and 5 (×2). |
| QAT, sidebar tab bar | 16 px (QAT) and 24 px (sidebar `lc_`), seen in the icon cache (`cache/hst/100/cmd/lc_sidebar.png`, `lc_navigator.png`). |
| Menus | GTK3 menus show no icons by default (the 100 %/200 % context-menu screenshots have none). macOS native menus convert the image at 1x (`vcl/osx/salinst.cxx:1050-1073`, `CreateNSImage` uses `rImage.GetSizePixel()`), so menu icons would be blurry on Retina whenever menu icons are enabled. |
| 32 px | Only extension-tab large buttons and `fixed_aliases`. 4 of 372 cached 100 % rasters were 32 px. |

## Q2. Runtime scaling: where and which filter

Decision code: `ImplImage::loadStockAtScale` (`vcl/source/image/ImplImage.cxx:58-108`), `ImplImage::getBitmapForHiDPI` (`:163-175`), `ImageRequestParameters::scalePercentage` (`ImplImageTree.cxx:76-85`) and `loadImageFromStream` (`ImplImageTree.cxx:170-219`).

| Platform / scale | What happens | Result |
|---|---|---|
| Linux GTK3, scale 1 | SVG rasterised at 1x, drawn 1:1 | No resampling. Softness comes from geometry (cause 2) only. |
| Linux GTK3, `GDK_SCALE=2` | `SvpSalGraphics::ShouldDownscaleIconsAtSurface` returns true with 2.0 (`vcl/headless/svpgdi.cxx:49-55`), and the SVG is rasterised at 200 % | **Crisp HST.** Proven: `cache/hst/200/cmd/sc_bold.png` is 32×32 and 2x2 block uniformity in the ribbon is only 0.15. Colibre PNG fallbacks are nearest-doubled (cause 3). |
| Linux GNOME fractional | GTK3 supports only integer scales. Wayland: renders at 2x and the compositor downsamples the whole window, text included. X11 with `Xft.dpi` 120/144: cairo scale 1, so the svp path forces icons to 100 % while text follows the DPI | Whole-window softness (not icon-specific), or icons smaller than text. |
| Windows 100/125/150/175/200 % | No surface override, so `scalePercentage = CountDPIScaleFactor(frame DPI)` steps **100 / 100 / 150 / 150 / 200** (`window.cxx:932-937`). The SVG is rasterised at that step and drawn 1:1 (Windows VCL pixels are device pixels, cf. `HstRibbonBanner.cxx:217`) | 100/125 %: geometry softness, and icons are relatively small at 125 %. 150/200 %: HST is crisp-ish, but Colibre PNG fallbacks are pixel-doubled. 175 %: icons stay at 150 % size. The manifest is `dpiAware=true` (system-aware, not per-monitor, `solenv/gbuild/platform/DeclareDPIAware.manifest`), so DWM bitmap-stretches the whole window on a monitor with a different scale. That affects text as well, so it is not this report. |
| **macOS Retina 2x** | `AquaSalGraphics::ShouldDownscaleIconsAtSurface` returns 2.0 (`vcl/quartz/salgdi.cxx:356-361`), but `#ifdef MACOSX if (aIconTheme.endsWith("_svg"))` (`ImplImage.cxx:67-77`) skips it for `hst`. `getBitmapForHiDPI` asks for 2x, reloads, and still gets 1x. `Image::Draw` (`vcl/source/image/Image.cxx:134,173`) draws the 1x bitmap into the 2x context, and Skia upscales it with Mitchell/linear (`utils.hxx:241-259`) or Quartz with its default interpolation | **Every HST icon is blurry** at 2x. This is the owner's case. |
| Downscale | `OutputDevice::DrawBitmap` subsamples only when the destination is smaller (`vcl/source/outdev/bitmap.cxx:171-191`). No icon path downscales in normal use. | Not a factor. |

No HST patch touches `ImplImage.cxx` or `ShouldDownscaleIconsAtSurface`. I grepped all of `patches/libreoffice/*.patch` to confirm this.

## Q3. Pixel-grid alignment (rendered PNGs at 1x)

Sharpness was measured on VCL's **own** rasters, read from `user/cache/hst/<scale>/cmd/*.png`, which VCL writes for every SVG it rasterises:

| Raster set | n | Median share of inked pixels at 8-80 % alpha |
|---|---:|---:|
| 100 %, 16 px | 251 | **0.68** |
| 100 %, 24 px | 117 | **0.60** |
| 100 %, 32 px | 4 | 0.40 |
| 200 %, 32 px (16 px logical) | 39 | 0.45 |
| 200 %, 48 px (24 px logical) | 25 | 0.37 |

- The stroke is 1.65 units, so it comes out at 1.10 px (16), 1.65 px (24) and 2.20 px (32). No size gets an integer stroke.
- At 16 px a 24-grid coordinate c lands at 2c/3, so two thirds of all lines sit on 1/3 or 2/3 of a pixel. `sc_save` renders as doubled grey lines (52 % partial). `lc_paste` has a faint ghost row and column outside each stroke (60 % partial).
- **VCL's drawinglayer uses a pixel-centre convention.** A 24-unit line at x=6 renders as `.#.` (cached `lc_underline`), and at 16 px a line at 4.0 px renders as a solid single column (`sc_underline`). So in VCL, odd-width strokes are crisp on **integer** coordinates. In rsvg and browsers they are crisp on .5 coordinates. Any snapping must target VCL's convention and be verified with the VCL cache method, not with rsvg alone.
- A hand-snapped demo (rsvg, 1 px stroke, 16-unit grid) drops the partial share from 52 % to 7 % for `sc_save`, and from 60 % to 22 % for `lc_paste` at a 2 px stroke.

## Q4. Emoji usage

A scan of every tracked text file on origin/main for emoji and symbol code points found no colour emoji in HST UI strings, `.ui` patches, the extension, dialogs, the banner or Feature Search. Findings:
- ✅ U+2705 in the Basic IDE object browser "Sẵn sàng" status (`l10n/vi/basctl.jsonl:37`, upstream msgid). It renders through the colour emoji font fallback: Noto Color Emoji CBDT bitmaps (136 px strikes, scaled down) on Linux, Apple Color Emoji sbix on macOS. This is a developer-only surface.
- ◂ ▸ ▾ (U+25C2/25B8/25BE) are used as **text labels** of the style-gallery scroll buttons (`hst-style-gallery.patch:58,75,92`; `hst-ribbon-home-fit.patch:1988-2030`). ▸ is also the Feature Search path separator (`hst-feature-search.patch:293`) and → appears in the Start Center link (`hst-start-center-banner.patch:674`). None of these has emoji presentation. They render as normal hinted font glyphs.
- So the owner's "emoji" most likely means the coloured icons: HST glyphs with fills (e.g. the golden paint-brush bristles) and the multi-colour Colibre fallbacks in the sidebar and status bar. The owner should confirm this (see unresolved questions).

## Timeline

- beta.5 integration (`docs/design/ribbon-look/INTEGRATION.md`) chose SVG-only packaging "so HST strokes stay sharp at 200 %". This was verified only on Linux GTK3 under Xvfb, which takes the svp surface-scale path. The doc states that Windows and macOS were not run.
- The macOS `_svg` guard in `ImplImage.cxx` is upstream behaviour. Upstream macOS ships PNG Colibre by default, so the guard is harmless there. It became harmful when HST shipped an SVG-only theme without the `_svg` suffix.
- 2026-11-07: owner report on Mac M2 (the earlier macOS updater report confirms the owner's hardware).

## Hypotheses tested

| Hypothesis | Verdict | Evidence |
|---|---|---|
| H1: 16 px PNG drawn stretched to 24/32 in large ribbon buttons | **Eliminated** | No PNGs are shipped. Large buttons request `lc_` and get a native 24 px raster (20-row paste). `Image::Draw` draws at `getSizePixel`. |
| H2: HiDPI rasterised at 1x then upscaled | **Confirmed on macOS** (code path); **eliminated on Linux GTK3** (200 % cache rasters exist at 2x); **not applicable on Windows** (raster at the DPI step, drawn 1:1) | `ImplImage.cxx:67-77`, `quartz/salgdi.cxx:356-361`, `window.cxx:938-942`; the cache contains `hst/200/*` at 32/48 px. |
| H3: Non-grid geometry or fractional stroke at 1x | **Confirmed, all platforms** | 1.65 stroke, 24→16 scaling, median 60-68 % fringe in VCL's own rasters. |
| H4: PNG fallbacks resampled | **Confirmed at ≥150 %** (nearest, jaggy) | Every `cache/colibre/200/*` raster has 2x2-uniform blocks = 1.00. |
| H5: Colour emoji bitmaps scaled | **Eliminated for the product UI** | Only ✅ in the Basic IDE. |

## Additional finding: stale raster cache will hide the fix

VCL caches every rasterised SVG at `UserInstallation/cache/<theme>/<scale>/<name>` (`ImplImageTree.cxx:119-124`). The key has no theme version or hash. `RemoveIconCacheDirectory` runs only on a restart request (`desktop/source/app/app.cxx:348-355,1749-1752`), and HST has no purge (grep of patches, extension and scripts). So users upgrading to 1.0.0 would keep their beta.5 rasters, and redrawn icons would not appear. 1.0.0 must purge `cache/` on version change, or put a theme hash into the cache key.

## Recommended fix for 1.0.0 (agent wall-clock estimates)

| Pri | Change | Where | Effort |
|---|---|---|---|
| P0 | Treat HST as an SVG theme on macOS: extend the guard to `endsWith("_svg") \|\| == "hst" \|\| == "hst_dark"` (or a helper `isSvgIconTheme`), plus a CppUnit test | new hunk in `patches/libreoffice/hst-icon-theme.patch` against `vcl/source/image/ImplImage.cxx:67-77` | ~1 h, plus one macOS CI build and an owner Retina check |
| P0 | Fallback `hst` → `colibre_svg`, `hst_dark` → `colibre_dark_svg` (both already ship, since the default `with_theme` list includes them), so fallbacks are rasterised at scale rather than nearest-doubled. On macOS this also avoids the PNG Fast path that P0-1 would otherwise expose. | `ImplImageTree.cxx` fallback hunk in `hst-icon-theme.patch` (currently `hst_dark` → `colibre_dark`) | ~30 min, same build |
| P0 | Purge the icon raster cache on first start after an HST version change | desktop first-start path or the HST extension's version-change hook | ~1 h |
| P1 | Pixel-snapped, size-specific glyphs. 16 px: hand-tuned 16-unit masters, 1 px stroke on VCL-integer coordinates, for the 78 Stage-1 (Home/QAT) families. 24/32 px: automatic stroke snap in `build-hst-icon-theme.py` (integer stroke, offset so line centres land on VCL pixel centres) with a contact-sheet review. Then the remaining 368 families at 16 px. | `icon-themes-src/hst/glyphs/` (new `sc` masters), `scripts/brand/build-hst-icon-theme.py:55-59` | ~5-6 h for Stage-1 16 px plus owner review, ~3-4 h for automation and remaining families |
| P1 | Regression check: rasterise through VCL (fresh profile, read `cache/hst/{100,200}`) and fail when the median partial-alpha share is above about 0.35 at 16/24 px. Add a macOS 2x check that `cache/hst/200` exists. | `tests/runtime/` | ~1 h |
| P2 | macOS menus: `CreateNSImage` uses 1x. Only matters if menu icons are enabled; send upstream. | `vcl/osx/salinst.cxx:1050-1073` | ~1 h |
| P2 | Windows 125 %/175 %: icons stay at 100/150 % size (quantised `CountDPIScaleFactor`). They are not blurry, only small. Decide after P0/P1. | `window.cxx:924-943` | decision only |

**Rejected options:** shipping PNG @1.5x/@2x sets would bring back resampling at 125/175 % and double the package size, and SVG is already the right source. Rendering the 24 px large icons from 32 px sources would add a downscale and more fringe.

## Supporting images

All files are in `/tmp/claude-0/-home-office/9b7a3a59-b584-43cf-95a7-4b248497ec7a/scratchpad/blurry-icons/`:
- `cmp-retina-sim-1x-upscaled-vs-native-2x-x4.png`: macOS today (VCL 1x raster, 2x smooth upscale) next to native 2x VCL raster, for sc_bold, sc_underline, sc_save, lc_paste, lc_copy and lc_undo.
- `cmp-100pct-vcl-vs-pixelsnapped-x8.png`: VCL 1x rasters next to the pixel-snapped demo, with partial-alpha shares.
- `cmp-200pct-colibre-nearest-x2-vs-hst-svg-x8.png`: nearest-doubled Colibre fallbacks next to HST SVG at 2x.
- `cmp-qat-text-vs-icons-100-over-200.png`, `crop-100pct-qat-and-tab-text-x4.png`, `crop-200pct-qat-and-tab-text-x2.png`: QAT icons beside tab text at 100 % (4x) and 200 % (2x).
- `crop-100pct-font-group-x4.png`, `crop-200pct-font-group-x2.png`, `cmp-sidebar-100-vs-200.png`, `crop-200pct-statusbar-colibre-png-fallback-x3.png`.
- Raw screens: `raw-117-*` (100 %) and `raw-118-*` (200 %), including the context menus `raw-11{7,8}-ctx.png`.

## Unresolved questions

1. What does the owner mean by "emoji": the coloured icons (fills or Colibre fallbacks), or something specific? A screenshot from the Mac would settle it.
2. Does the macOS build use Skia or Quartz? Both upscale smoothly, so the fix is the same, but the check should record which one.
3. The pixel-snap demo was rendered with rsvg. The snapped masters must be re-verified through VCL's rasteriser, because of its pixel-centre convention, before the design is approved.
4. Is a lighter 1 px stroke at 24 px acceptable to the owner, or should it be 2 px? This is a design decision that needs the owner's review.
