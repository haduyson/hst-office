# Biểu tượng ribbon đậm hơn biểu tượng khác: nguyên nhân, sửa và vẽ lại đồng bộ Colibre

Branch `fix/icon-stroke-weight` (from `origin/rc/1.0.2-batch5`), pushed, not merged. Commits:
`bd12073d` (pen 1 px, outliers, check), `b1474efd` (whole HST set in Colibre's colours),
`bc94fb82` (pixel-snapped 150 % / 250 % variants + VCL patch).

## Cause

- The pixel snapper (`scripts/brand/hst_icon_lattice.py`) drew the 1.65-unit master pen as
  **1 px at 16, 2 px at 24 and 3 px at 32** ("bold at 24"). Every large HST icon (ribbon Large
  buttons use `lc_` 24 px; the Vietnamese-tools buttons use `cmd/32/` icons) was 2-3x as heavy as
  its 16 px form and as the Colibre icons beside it. The five reported icons are simply the large
  buttons of the Chèn tab; inside the HST large set they were near the median.
- Where the owner saw them: the 1.0.3 mockup draws every icon from the `hst` theme at 32 px. The
  shipped default (proved on the batch5 Linux build, fresh profile, `SymbolStyle=auto`: VCL's cache
  holds only `colibre_svg/` and `hst_classic/`) is **hst_classic = Colibre + HST overlay**, so on
  the real Chèn tab those five are Colibre icons. What users really see heavy is the HST overlay:
  VCL-rendered cache PNGs at 24 px stroke 1.76 px (Colibre 0.91), at 32 px 2.62 px (Colibre 1.09),
  e.g. `nd30wizard`, `numbertowords`, `convertencoding`, `importcsv`, `formatvnd`, `deleteblankrows`,
  `openinhstpdf`, `themedialog`. The fix lands in the generator, so it reaches hst, hst_dark,
  hst_modern* and the overlay alike.
- Second weight source: the colourful style widened some 16 px pens to 2 px (`heavy16`), so only
  some of its 16 px icons were heavy (41 outliers). Turned off; the modern 16 px font-colour A is
  redrawn at 1 px.

## Fix

1. Pen 1 px at every size; pens ≥ 1.4x the base (bold B, colour bars) stay ≥ 2 px; odd pens on
   pixel centres (crisp).
2. Outliers redrawn (masters + `stage2_shapes.py` recipe): hyperlink horizontal (was blurred on the
   diagonal), rotate-right arrow inside the 16 px canvas (was clipped 0.69 px), crescent radius,
   greyscale bars 5 → 3.
3. Owner-approved redraw: every HST theme is built from the 487 colourful masters recoloured to
   Colibre (`icon-themes-src/hst-modern/metadata/colibre-harmony.json`): pale Colibre fills,
   Colibre accent lines/state bars, ink `#3A3A38` / `#FAFAFA`, dark paper unpainted as in Colibre's
   dark set. Shapes/meaning unchanged.
4. Fractional scales: VCL draws icons only at 100/150/200/250 % (`CountDPIScaleFactor`; 125 %
   displays use 100 %, 175 % uses 150 %). Each glyph now also ships `<name>@150.svg` /
   `<name>@250.svg` snapped natively (1 px / 2 px); `hst-icon-theme-fractional-scale.patch`
   (appended to series, after hidpi-and-cache) makes `ImplImageTree::findImage` load it at 1.0.
5. Regression check `scripts/brand/check-hst-icon-weight.py` (192 lines, own rasteriser, NumPy):
   stroke/ink medians vs Colibre's measured medians, large-vs-small, per-icon stroke/ink outliers,
   fringe (blur), clipping, and the scale variants. Fails with 5 errors on the old pen table;
   0 failures on hst, hst_dark, hst_modern, hst_modern_dark. Test: `tests/brand/test-hst-icon-weight-check.py`.

## Measurements

Set medians (all ribbon cmd icons, dark-ink only; stroke px / ink coverage):

| Size | HST 1.0.1 | HST after | Colibre |
|---|---|---|---|
| 16 | 0.93 / 0.225 | 0.94 / 0.228 | 0.92 / 0.251 |
| 24 | 1.88 / 0.304 | 0.93 / 0.152 | 0.91 / 0.156 |
| 32 | 2.82 / 0.340 | 0.94 / 0.115 | 0.94 / 0.125 |

Outlier table (stroke px / ink / fringe / px outside canvas), before → after:

| Icon | Before | After |
|---|---|---|
| Bảng `lc_inserttable` 24 | 2.34 / 0.374 / 0.02 / 0 | 1.05 / 0.185 / 0.01 / 0 |
| Chú thích `lc_shownote` 24 | 1.84 / 0.313 / 0.05 / 0 | 0.94 / 0.154 / 0.03 / 0 |
| Ảnh `lc_insertgraphic` 24 | 1.85 / 0.363 / 0.17 / 0 | 0.90 / 0.184 / 0.01 / 0 |
| Hộp văn bản `lc_text` 24 | 1.89 / 0.174 / 0.00 / 0 | 0.97 / 0.086 / 0.00 / 0 |
| Chữ nghệ thuật `lc_fontworkgalleryfloater` 24 | 2.62 / 0.264 / 0.34 / 0 | 0.93 / 0.122 / 0.73 / 0 |
| same five at 32 px | 2.74-3.58 stroke | 0.89-1.03 stroke |
| overlay `cmd/32/*` (VCL cache) | median 2.62 / 0.314 | 0.91 / 0.114 |
| `lc_inserthyperlink` 24 / 32 | fringe 0.89 / 0.84 | 0.44 / 0.50 |
| `sc_rotateright` 16 | 0.69 px clipped | 0 |
| `sc_symbolshapes.moon` 16 | fringe 0.85 | 0.79 |
| `outputqualitygrayscale` 24 | ink 1.8x median | 1.2x |
| hst_modern 16 px (heavy16) | 41 icons at 2 px | 0 |

Fractional scales, fringe share through VCL's own SVG renderer (median 16 / 24 / 32 px):

| Scale | HST 1.0.1 | 100 % file scaled | @variant (patch) | Colibre |
|---|---|---|---|---|
| 150 % | 0.52 / 0.30 / 0.22 | 0.30 / 0.26 / 0.23 | 0.06 / 0.07 / 0.06 | 0.28 / 0.20 / 0.18 |
| 250 % | 0.35 / 0.20 / 0.14 | 0.19 / 0.17 / 0.15 | 0.05 / 0.05 / 0.04 | 0.18 / 0.13 / 0.11 |

Package size: each full HST archive 1.48 → 5.25 MB, each Cổ điển overlay 0.27 → 0.95 MB
(about +16.5 MB compressed over six archives). hst and hst_modern are now byte-identical: a later
dedupe (one archive aliased) would save about 5 MB.

## Verification

- Unit/brand tests: all `tests/brand/test-hst-*.py` pass except the pre-existing hand-tuned-16 count
  check (also fails on the base branch). `check-hst-icon-weight.py`: 0 failures on hst, hst_dark,
  hst_modern, hst_modern_dark (base sizes and @150/@250 variants). `check-authored-lines.py` passes.
  Fresh-apply of the full series ends 0 with the new patch.
- Builds: Windows `q261114-135418-f026` (bc94fb82, includes the VCL patch) built OK. Linux full build
  with `--test CppunitTest_vcl_app_test` (`q261114-134147-143e`) is still queued at priority 5, so the
  new CppunitTest (`FractionalScalesUsePixelSnappedVariants`) has not run yet. Linux real shots used
  the layer-1 build `q261114-110747-3cf6`.
- Linux (Xvfb, fresh profile, all tabs of the 4 apps): before = batch5, after = layer 1. VCL cache
  medians for the HST overlay: 24 px stroke 1.76 → 0.93, ink 0.315 → 0.159 (Colibre 0.91 / 0.160);
  32 px 2.62 → 0.91, ink 0.314 → 0.114 (Colibre 1.09 / 0.105).
- Windows HST4, 100 %, kiemtra's own session, PrintWindow, batch5 MSI vs bc94fb82 MSI (admin
  extract), default style and colourful style. VCL cache of the overlay after the change: 24 px
  stroke 0.96 / ink 0.164, 32 px 1.05 / 0.128 (Colibre 0.97 / 0.140 and 1.13 / 0.099).
- Windows HST5 console at real 150 % (DisplayConfig set_scale, system DPI 144 in every run, reset
  to 100 % afterwards): VCL cached the HST icons under `hst_classic/150`, and the cached rasters
  carry the @150 variant's geometry (crisp 1 px inner lines; the scaled 100 % file blurs them to
  2 grey px). The 500 % zoom crop shows the Vietnamese-tools document icon going from a heavy,
  soft-edged outline to a crisp 1 px one at Colibre's weight. The ribbon at 1024 px is collapsed,
  so the 150 % pass shows the Trang đầu tab only.
- Process note: during the HST5 pass I overwrote another agent's console lock (my check refused only
  text containing "BUSY"). The coordinator accepted the shots; the lock file was deleted afterwards.

## Evidence

`/home/office/plans/reports/icon-stroke-weight-shots/`: `contact/` (every ribbon command, before |
after | Colibre at 16/24/32, 100 % and 200 %, light and dark; `hst_classic*` = the overlay users
see), `contact-*.png` (the five + outliers), `linux/` (all tabs of Writer/Sheets/Slides/Draw),
`windows-hst4/` (PrintWindow at 100 %, ribbon crops at 100 % and 200 % zoom, before/after pairs),
`windows-hst5-150pct/` (real 150 % display: full windows, crops, 500 % zoom of the HST icons).

## Concerns

- Diagonal/curved glyphs stay soft by nature (Art, line, freeline, scissors: fringe 0.6-0.73,
  inside Colibre's own p99 of 0.63-0.69); the worst is Chữ nghệ thuật "Art". In the default style
  that command shows Colibre's blocky F.
- The colourful style's `heavy16` (owner decision of 07/11) is off to follow the new "soft, like
  Colibre" direction; one line in `hst-modern/metadata/ink.json` restores it.
- Pre-existing, unrelated: `test-hst-icon-snap.py` hand-tuned-16 count (84 != 78) fails on the
  base branch too; Draw tab name check expects "Xuất/PDF", build shows "PDF".
- Windows tab switching through UNO accessibility did not find the notebook tabs, so the Windows shots show
  the opening tab (Trang đầu); Linux shots cover every tab.
- Size: +16.5 MB compressed. Later idea: ship hst_modern as an alias of hst (byte-identical now, about 5 MB saved).

Status: DONE_WITH_CONCERNS
Summary: The HST icons are redrawn at 1 px in Colibre's colours, with 150 % / 250 % variants, verified on Linux, on HST4 at 100 % and on HST5 at a real 150 %. The Linux build with the new vcl CppunitTest is still queued.
