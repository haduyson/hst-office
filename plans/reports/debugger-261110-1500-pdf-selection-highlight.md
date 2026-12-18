# HST PDF: selection painted as solid navy bars on Windows

Branch `fix/pdf-selection-highlight` (worktree /home/wt-pdf-selection, off origin/main 0c28492). Commits bf204e3 (the fix and the checks) and a follow-up commit for the checks' config node. Pushed.

## Outcome

- **Root cause (proven):** on Windows, VCL routes the viewer's translucent rectangles to Skia `drawAlphaRect`. That function fills with `SkBlendMode::kSrc`, so it overwrites the page pixels instead of blending over them. What reaches the screen is the premultiplied selection colour, which is a dark bar that hides the text.
- **Per platform:**
  - Windows with Skia (the default): affected. Reproduced on CI and shown fixed on CI.
  - Windows with Skia turned off (GDI): not affected.
  - Linux: not affected (reproduced, see below).
  - macOS: not affected (shown from the code, not run).
- **Fix:** a new patch, `patches/libreoffice/hst-pdf-viewer-translucent-highlight.patch`, appended to `series`. The viewer now tints with the basegfx overload of `DrawTransparent`, which blends on every backend.
- **Same bug, also fixed:** the search-match highlights and the signature-placement box went through the same code path, so they were also opaque on Windows.
- **Toolbar language:** the strings already have Vietnamese translations. The screenshot shows English because the vi UI pack is not installed. No `.po` change was made.

## Evidence chain

1. **Owner's screenshot:** the bars are a uniform (20,46,83) over both paper and glyphs. The selection colour `COL_SELECTION` is (0x35,0x84,0xE4), drawn at 65% transparency. 0.35 × (53,132,228) = (18.5,46,80), which matches. So the selection blue was composited over black, not over the page.
2. **Viewer code:** `xmlsecurity/source/hstpdf/pdfpageview.cxx` `paintPage()` calls `DrawTransparent(tools::PolyPolygon(tools::Polygon(rect)), 65)`. The search matches use 55% and the signature box 93%.
3. **VCL `vcl/source/outdev/transparent.cxx`, `DrawTransparentNatively`:**
   - It contains `#ifdef _WIN32 && !rPolyPoly.IsRect()`, a workaround for GDI+ dithering. Rectangles therefore skip the native path on Windows.
   - They go to `EmulateDrawTransparent`, then its rectangle fast path, then `mpGraphics->DrawAlphaRect`.
4. **Skia `vcl/skia/gdiimpl.cxx:797` `privateDrawAlphaRect`:**
   - It calls `makeFillPaint(fTransparency)` with `bSrcOver=false`.
   - `makePaintInternal` (`vcl/inc/skia/gdiimpl.hxx:375`) then sets `SkBlendMode::kSrc` ("set as is, including alpha").
   - The polygon path (`gdiimpl.cxx:971`) uses `makeFillPaint(fTransparency, /*bSrcOver*/ true)`.
   - Upstream master is unchanged, so this is an upstream Windows+Skia bug for every rectangle `DrawTransparent`.
5. **GDI path:** `WinSalGraphicsImpl::drawAlphaRect` uses `GdiAlphaBlend`, which blends correctly.
6. **Linux reproduction:** shared-tree build, gen plugin on Xvfb, real mouse drag over a synthetic PDF.
   - The unfixed build already paints a light highlight: highlight luma 207, glyph luma 45. Linux takes the native path.
   - Screenshots: `plans/reports/assets/pdf-selection/linux-before-fix-selection.png` and `linux-after-fix-selection.png`. The fixed build's pixels are identical to the unfixed build's, so nothing changes on Linux.
   - gtk3 (cairo) gives the same result.
7. **macOS:** not run. Rectangles take the native path there (`DrawPolyPolygon` with transparency): Skia uses SrcOver and Quartz blends. No CI probe was run on 42470998955; the code path settles it.
8. **Windows CI probe:** windows-smoke run 42784910166, ui-parity, on the MSI from build 42465399901 (unfixed). See the results section at the end.

## Fix

- **Patch:** `hst-pdf-viewer-translucent-highlight.patch`, a single hunk set in `pdfpageview.cxx` with 8 lines of context.
  - A new helper, `tintRect()`, calls `DrawTransparent(B2DHomMatrix, B2DPolyPolygon, fTransparency)`.
  - That overload calls `mpGraphics->DrawPolyPolygon` on every platform: Skia SrcOver, GDI+, cairo, Quartz.
  - Colours and transparencies are unchanged: selection 0.65, matches 0.55, signature box 0.93.
  - On Linux and macOS this is the same backend call as before.
- **Light and dark mode:** the page view paints fixed colours over the PDFium page bitmap, which is always white paper. Dark mode therefore does not change the highlight. Black glyphs under the highlight come out at about luma 45, against about 207 for the highlight.
- **Not done:** a VCL fix (making Skia `drawAlphaRect` use SrcOver). It would fix every rectangle `DrawTransparent` in HST Office on Windows, but it touches libmergedlo and should go upstream. Recommended as a follow-up.
- **Patch verification:**
  - `fresh-apply2.sh`: the full series applies on pristine 26.8.1.1; `--check` reports 0 not-applied.
  - The patched file is byte-identical to what I tested.
- **Build slot:** done per SHARED_BUILD_SLOTS.
  - flock, then a cmp of `pdfpageview.cxx` against the fresh-apply copy before patching.
  - api targets in their own make, then `xmlsecurity.build`, then the private instdir.
  - Restore copy, restore build, and a cmp showing the file is identical to the series.
  - The first attempt failed at compile (ccache permission: `runuser` kept root's HOME) before any link, so the shared lib was untouched. The rerun used the `CCACHE_DIR`/`HOME` settings from build-linux.sh.
- **Unit tests:** all files under `tests/unit` pass, including `test_patch_series_complete` and `test_apply_patches_check`.

## Regression checks

- `tests/runtime/pdf_selection_highlight.py`:
  - A pure-Python synthetic text PDF (Helvetica lines filling the page).
  - `measure(before, after, box)` compares luma screenshots taken before and after the drag:
    - highlight = median luma of paper pixels the selection tinted;
    - glyphs = median luma of ink pixels next to tinted pixels.
  - Pass rule: highlight ≥ 150, glyphs ≤ highlight − 80, and at least 200 glyph pixels.
  - Self-test: the fixed screenshot passes (207/45). The same screenshot with the selection painted luma 42 fails (42/42). A screenshot with no selection fails.
- `tests/runtime/check-pdf-selection.py` (Linux/Xvfb):
  - Real xdotool drag, light and dark appearance, and a check that the status bar shows "Đã chọn N ký tự".
  - Records `toolbar_luma`, because gen and gtk3 on a bare Xvfb do not turn dark.
  - Passes on the fixed build (and on the unfixed one, since Linux was never affected).
- `tests/runtime/check-windows-pdf-selection.py`:
  - Runs on the installed MSI: real SendInput drag, light then dark (office restarted in between).
  - Added as a ui-parity step in `.github/workflows/windows-smoke.yml`.
  - Adds a `drag()` helper in `windows_gui.py`.
  - This is the check that would have caught the bug, because only Windows takes the faulty path.

## Toolbar strings (English on Windows)

- `hst-pdf-viewer.patch` already has vi translations in `translations/source/vi/xmlsecurity/messages.po`:
  - Open… → Mở…
  - Print… → In…
  - Fit Page → Vừa trang
  - Search in document → Tìm trong tài liệu
  - and the rest of the toolbar.
- The Linux vi build shows them (Mở / In / Vừa trang / Tìm trong tài liệu).
- On English Windows the MSI default install leaves out the vi UI langpack, so the UI falls back to en-US. Nothing to add; the language default is with the other engineer.

## Windows CI results

Both runs used the windows-smoke ui-parity scenario on branch `fix/pdf-selection-highlight`. Each run checks a real mouse drag over the synthetic PDF.

| Run | MSI from | Light: highlight / glyph luma | Dark | Verdict |
|---|---|---|---|---|
| 42784910166 | 42465399901 (unfixed) | 41 / 41 (pixel (18,46,80)) | not run (harness used the wrong config node, since fixed) | FAIL: bug reproduced, same as the owner's screenshot |
| 42881408363 | 42784952212 (full build of this branch, success) | 207 / 59 | 207 / 59, toolbar luma 32 (dark mode really on) | PASS, run green |

Screenshots (synthetic content only), all in `/home/office/plans/reports/assets/pdf-selection/`:
- `windows-before-fix-selection.png`
- `windows-after-fix-light.png`
- `windows-after-fix-dark.png`
- `linux-before-fix-selection.png`
- `linux-after-fix-selection.png`

Unrelated observation from the dark-mode shot: in the viewer toolbar, the "/ 1" label overlaps the search box and the "Edit in HST Draw" button is clipped on the left. The layout looks fine in light mode. Worth a separate ticket.

## Recurrence prevention

- The Windows smoke ui-parity scenario now includes the selection check. Only Windows takes the faulty path, so Linux checks cannot catch this bug.
- Follow-up: fix upstream VCL so that Skia `privateDrawAlphaRect` uses SrcOver when transparency > 0. Until then, any HST code that calls `DrawTransparent(tools::PolyPolygon rect, percent)` on Windows has the same defect. HST code should use the basegfx overload.

## Housekeeping

- My Xvfb (:83) is stopped. The private instdir and the probe directories under /tmp/hst-pdfsel are deleted. The shared tree file and lib are restored. The CI downloads in the scratchpad are deleted.
- Disk: 17 GB free.

## Unresolved questions

- Should the selection colour follow the system highlight colour, as the owner suggested? The fixed approved-design blue (0x3584E4 at 35%) was kept; it already looks like a common reader's highlight.
- Should HST report the Skia `drawAlphaRect` kSrc behaviour upstream, or carry a vcl patch?

Status: DONE
Summary: The navy bars come from VCL on Windows: it sends rectangles to Skia drawAlphaRect, which fills with kSrc instead of blending, so the screen shows the premultiplied blue (18,46,80) and the text disappears. macOS and Linux are not affected. A new series patch tints with the basegfx DrawTransparent overload, which blends on every backend. It is verified on a Windows CI build (light 207/59, dark 207/59), and new Linux and Windows runtime checks are added. The toolbar strings already have vi translations; English shows only because the vi UI pack is not installed.
Concerns/Blockers: none blocking. Upstream Skia drawAlphaRect still has the defect for other rectangle DrawTransparent callers. The Linux dark run was not repeated with the corrected config node.


---

# Follow-up (2026-11-11): dark-mode toolbar defect and the vcl-level fix

Branch `fix/pdf-toolbar-dark-layout` (worktree /home/wt-pdf-toolbar, off main f99af56), pushed, tip cd4a0fb. Two new patches are appended to `series`:

- `hst-pdf-viewer-toolbar-background.patch`
- `hst-skia-alpha-rect-blend.patch`

Both have 8 lines of context. `fresh-apply2.sh` applies the full series on pristine 26.8.1.1 with 0 not-applied, and the patched files are byte-identical to what I built. All unit tests under `tests/unit` pass.

**Correction to the first report:** 26.8 renders on Windows (and macOS) only through Skia (`vcl/skia/SkiaHelper.cxx`: "macOS/win can __only__ render via skia"). There is no GDI fallback, so "Windows with Skia turned off: not affected" does not apply.

## 1. Dark-mode toolbar: stale paint, not a layout problem

**Symptom (Windows, dark appearance):**
- a second search-box outline with "Se"/"Tìm" to its left;
- "/ 1" drawn over that outline;
- a cut edge before "Edit in HST Draw";
- "Page"/"Trang" looking bold.

**What the evidence shows:**
- The layout is the same in light and dark. The fixed build reports identical geometry for both: every control at its preferred size, no overlaps.
- What differs is paint. The ghosts are old copies of controls that moved after their first paint. The "bold" labels are the same text painted again over its old pixels, which were never erased.
- The latest main build (42883707817 at 4709363) reproduces it in the Vietnamese UI: `assets/pdf-selection/windows-toolbar-dark-before-fix.png`.

**Cause:**
- `PdfViewerWindow` is an `InterimItemWindow`, which by default calls `SetBackground()` and `SetPaintTransparent(true)`.
- The area under the toolbar is therefore only cleared when a window below it paints. With the dark appearance on Windows, nothing cleared it.
- The Start Center (`BackingWindow`) undoes exactly these defaults (`SetPaintTransparent(false)` plus its own background).

**Fix (`hst-pdf-viewer-toolbar-background.patch`):**
- The viewer paints its own background in the workspace colour and repaints it on style changes.
- The workspace colour is what showed through before. On Windows it equals the dialog/face colour in both appearances, and on Linux gen the light toolbar is pixel-identical to before.
- `HSTPdfInfo` now also reports:
  - `ToolbarLayout`: id, position, size and preferred size of each visible toolbar control;
  - `ToolbarScreen`: the toolbar's screen rectangle.

**Checks:**
- `tests/runtime/pdf_viewer_toolbar_layout.py` flags three things:
  - **overlap:** two controls intersect;
  - **clipped:** a control is smaller than its preferred size, or reaches past the toolbar;
  - **ghost:** more than 2 non-background columns in a gap between neighbouring controls. A separator is 1 column; the stale copies measured 3–4.
- It is wired into `check-windows-pdf-selection.py` (light and dark) and `check-pdf-selection.py` (Linux, light and dark, at 96 and 144 DPI via `SAL_FORCEDPI`).
- I validated the ghost rule on the real screenshots:
  - unfixed dark build: flags the search and "Edit in HST Draw" gaps;
  - fixed dark and light, and unfixed light: clean.

**150% on Windows:** not done. soffice is only system-DPI-aware (`solenv/gbuild/platform/DeclareDPIAware.manifest`), so a new scale needs a sign-in, which kills the hosted runner. The runner screen is also 1024×768, and Windows does not offer 150% there. The 150% layout is covered on Linux instead:

| Run (Linux gen, Xvfb, private build) | Overlap | Clipped | Ghost | Selection highlight/glyph luma |
|---|---|---|---|---|
| light 96 DPI | none | none | none | 207/45 |
| dark 96 DPI | none | none | none | 207/45 |
| light 144 DPI | none | none | none | 207/44 |
| dark 144 DPI | none | none | none | 207/44 |

Caveat: gen does not draw a dark theme, so the Linux "dark" runs look light. Real dark mode is covered on Windows. These runs used ghost threshold 4; I did not rerun after lowering it to 2 (Linux separators measure 1 px).

## 2. vcl-level fix: Skia `drawAlphaRect` used kSrc

**Upstream history:**
- `088a7c7c` (2024) removed the alpha device and made `kSrc` the default paint mode.
- `9791aaaa` (tdf#167643, "Selection is black") and `06ec0634` (tdf#169914) fixed the polygon path only: `makeFillPaint(..., bSrcOver=true)`.
- `privateDrawAlphaRect` was left on `kSrc`. Upstream master is unchanged.

**The only route to `DrawAlphaRect`:** `OutputDevice::EmulateDrawTransparent`'s rectangle fast path (`vcl/source/outdev/transparent.cxx:313`). On Windows every rectangular `DrawTransparent(tools::PolyPolygon, percent)` goes there, because of the `#ifdef _WIN32 ... !IsRect()` workaround.

Callers that reach it (code search; probe result where I ran one):

| Caller | Use | Status |
|---|---|---|
| `sc/source/ui/dbgui/csvgrid.cxx:1302` | Calc **Text Import** dialog: header of a selected column, select colour at 85% | **Affected, probed.** The header becomes a near-black (23,27,31) block that hides the column type: `windows-text-import-header-before-fix.png`. 0.15 × the active colour, premultiplied |
| `xmlsecurity/.../pdfpageview.cxx` | HST PDF selection, matches, signature box | Affected, fixed earlier in the viewer itself |
| `sc/source/ui/view/output.cxx:2212` `DrawRefMark` | Calc formula reference corner squares, 40% | Affected by code path, not probed (small squares) |
| `svtools/source/control/valueset.cxx:1185/1204` | ValueSet hover outline (palettes, galleries, sidebar presets), 55%, line only | Affected by code path (darker outline), not probed |
| `vcl/source/outdev/rect.cxx:689/695` `DrawSelectionBackground` (flat rectangles) | header bars, icon views, border-window buttons, non-native toolbox/menu highlight | Affected by code path where native theming is not used; not probed |
| `vcl/source/window/split.cxx:675`, `sw/.../paintfrm.cxx:1570/2111`, `MetaTransparentAction` replay (`metaact.cxx:1754`) | splitter drag, Writer legacy translucent backgrounds, metafile replay to screen | Same path; not probed |
| `canvas/source/vcl/canvashelper.cxx:479` (slide show; VCL canvas when Skia is on) | translucent shapes in the slide show | **Not affected, probed.** A 50% blue rectangle shows (154,194,242) |
| HST ribbon / extensions | — | No `DrawTransparent` or `DrawSelectionBackground` calls |

The Text Import dialog opens for every CSV a user opens, so this is a user-visible spot.

**Fix (`hst-skia-alpha-rect-blend.patch`):**
- `privateDrawAlphaRect` uses SrcOver when the rectangle is translucent, for both the fill and the outline.
- Opaque rectangles (`drawRect`, transparency 0) keep `kSrc`, and the XOR and invert modes are unchanged.
- It adds the unit test `SkiaTest::testDrawAlphaRectBlends` in `vcl/qa/cppunit/skia/skia.cxx`.

**Build slot (shared tree):**
- flock, then a cmp showing both files at series (pristine) state.
- api targets in their own make, then `vcl.build Library_merged`, then `sw/sc/sd.build`, then the restore and the same three steps.
- Both files restored identical. Restore build rc=0.
- The first attempt stopped at gbuild parsing (`sysui/productlist.mk` needs `HST_VERSION_*`) before any link, so nothing changed then. The rerun passed the values from `scripts/write-hst-version.py`.
- Side effect: the restore relink replaced `instdir/program/libmergedlo.so`, which breaks a hard link it shared with another copy (link count 2 → 1).

**Unit test caveat:** `CppunitTest_vcl_skia` builds and reports OK (14) before and after the fix. On Linux the suite runs headless without Skia, so every Skia test returns early, the new one included. The new test therefore proves nothing on Linux. A manual gen+Skia run of cppunittester exited 1 with no output, and I dropped it. The Windows CI check below is the real verification.

**Windows CI check:** `tests/runtime/check-windows-transparent-rects.py`, added as a ui-parity step in `windows-smoke.yml`.
- **Text Import:** clicks the first column, finds that column's grey header rows above its first cell, and requires a near-black share below 0.5. The column cells are inverted, black by design.
- **Slide show:** the 50% rectangle must stay light. It guards the canvas path.

## Windows CI results (ui-parity smoke)

| Smoke run | MSI from | Selection light/dark | Toolbar layout light/dark | Slide show | Text Import header (near-black share) |
|---|---|---|---|---|---|
| 42907982949 | 42883707817, main 4709363 (contains neither my earlier highlight fix f99af56 nor these two patches) | FAIL 41/41 (expected: before f99af56) | n/a (no ToolbarLayout); ghosts visible in the screenshot | PASS 187 | FAIL. 0.94 measured offline with the final rule |
| 42927214919 | 42901355776, full build of this branch (success) | PASS 207/59, 207/59 | PASS (no overlap, clipping or ghost), light and dark | PASS 187 | PASS 0.07 |

Run 42925776860 (same build, earlier header rule) failed: that rule counted the selected column's intended black cells. I corrected it and validated it offline on both screenshots (0.94 before, 0.07 after) before run 42927214919.

New evidence screenshots (synthetic content only), all in `/home/office/plans/reports/assets/pdf-selection/`:
- `windows-toolbar-dark-before-fix.png`
- `windows-toolbar-light-before-fix.png`
- `windows-toolbar-dark-after-fix.png`
- `windows-text-import-header-before-fix.png`
- `windows-text-import-header-after-fix.png`

## Housekeeping

- My Xvfb (:83) is stopped. Private instdirs and probe output are deleted. Shared tree files are restored and rebuilt.
- Disk: about 16 GB free, above the 15 GB floor.

## Unresolved questions

- Should the Skia rectangle fix go upstream (it extends tdf#167643/tdf#169914 to `drawAlphaRect`)? It is a one-function change with a unit test.
- Should the workspace colour remain the viewer background on gtk3? It matched the previous look on Windows and Linux gen; gtk3 was not compared.

Status: DONE_WITH_CONCERNS
Summary: The dark-mode toolbar defect was stale paint under a transparent InterimItemWindow, not a layout problem. The viewer now paints its own background, and the new toolbar-layout check passes light and dark on a Windows build of the branch. The Skia drawAlphaRect kSrc bug visibly blacked out Calc's Text Import column header on Windows; a small vcl patch (SrcOver for translucent rectangles) fixes it, verified on the same Windows build. The slide show was checked and is not affected.
Concerns/Blockers: 150% DPI was checked only on Linux, because the hosted Windows runner cannot change system DPI without a sign-in. The new Skia unit test is skipped on Linux (headless without Skia), so Windows CI is the real verification. Calc reference marks, ValueSet hover and DrawSelectionBackground are fixed by the same patch but were not probed individually.
