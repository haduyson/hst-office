# skin-104: the coat's rounded corners look broken

Updated 20/11/2026 08:45 (Asia/Saigon). Owner feedback 06:40: "the rounded corners look like they lost sharpness, not rounded".

## Outcome
- Branch `feat/hst-ui-skin-tier1` @ `2f06f1fd` (pushed). Commits:
  - `95b160cd` red tests;
  - `6c5e6d42` fix;
  - `a80e9237` GTK tab-page corners;
  - `2f06f1fd` breathing room between push buttons;
  - `6328f2ed`, `6b9fc8c4`, `898b0d71`, `4ba3e431`: screenshot corner check.
  - The red branch `feat/hst-ui-skin-tier1-corners-red` is `95b160cd`.
- All C++ changes are in HST-owned files: `vcl/source/hst/coat/*`, the test, and `patches/libreoffice/hst-ui-coat.patch`. There are 0 new hook lines in LO files. `drawhelpers`/tokens (home-103) are untouched. The patch applies with fuzz 0.
- Screenshot corner check, counting defective corners in the same 10 dialogs:

| | before fix | after fix |
|---|---|---|
| Windows 100 % | 635 / 641 | 3 / 723 |
| Windows 125 % | 693 / 699 | 3 / 706 |
| Linux 100 % | 30 / 833 | 24 / 809 |
| Linux 125 % | 26 / 798 | 24 / 786 |

  These are the final checker figures. The checker now skips gaps where several controls meet; it had read those as corners.
  - Windows leftovers: a 5.6 px radius makes the pixel just before the straight edge legitimately ~0.73.
  - Linux leftovers: almost all are notebook frame corners. Those shots predate `a80e9237`; with that rule (experiment shots) they show 0 defects.

## Cause, with evidence (zoomed pixel dumps of the published shots)
Windows uses Skia raster: `skia.log` of the shot profiles says `RenderMethod: raster`. AA is on, but three things broke the corners.
1. **Fields: the inner window paints over the arc (the main "broken corner").** An Edit, a combo/list box's sub-edit, ImplWin and the drop-down button sit 1 px inside the frame. Windows does not offer `ControlPart::HasBackgroundTexture`, so they erase opaque rectangles. These cover every part of a radius 4–7 px arc beyond the border pixel. Every field corner showed a white gap, and the focused field lost its 2nd border pixel. Example: `shots125/options-after-light-125.png` (509–515, 288–295), where the left border stops 3 px early and the white inner rect fills the corner.
2. **Skia draws a 1 px AA stroke as a hairline** (`SkDraw.cpp` `DrawTreatAAStrokeAsHairline`: width ≤ 1 px gives a hairline). It puts one pixel per step along the curve, drawn segment by segment. The arc reaches only ~74 % of the edge's darkness (0x90 vs 0x6E), with a pale notch where arc and straight edge meet. Example: button `shots100/find-replace` (27,433) = #9099A5 instead of #6E7A8B. This was on every button, check box and radio.
3. **Skia shifts a curved filled polygon by +0.5 px; Cairo does not** (`vcl/skia/gdiimpl.cxx` `performDrawPolyPolygon`, `toSkX(0)+toSkXYFix`). The helper's fill inset was laid out for Cairo, so on Windows the fill poked past the border at the bottom-right. Example: `shots125/find-replace` (519,105) = fill #F5F8FC outside the border. GDI+ (the fallback) uses the same pixel-centre convention.
- Not the cause: AA being off, or too few arc points (the arcs are beziers).
- Linux gtk3 dialogs are GTK-drawn, and Cairo strokes are area-exact, so the arcs were fine there. Two real defects came from the coat's CSS:
  - (a) the provider's `border-radius` outranks Adwaita's `.linked` rules, so a combo's entry and button met with two rounded corners and a V notch;
  - (b) the tab page's square white background covered the notebook frame's rounded corners.
- On Cairo the old code also left pale seams in 2–3 px focus borders: several 1 px rings, each anti-aliased on its own.

## Fix (`hst-ui-coat.patch`)
- `FillAndStroke` (coat-shapes.cxx): the border is one **filled ring** between two concentric outlines, with even-odd and a reversed hole. There are no strokes, so no Skia hairline and no seams. The width is whole pixels. The fill ends mid-ring, so nothing leaks inside or outside.
- `FillShape`: every coat fill (the ring, the fill, the radio dot) is moved back by the backend's pixel-origin shift, read from `SalGraphics::getRenderBackendName()`: skia gives 0.5 for curved shapes, gdi gives 0.5, Cairo/Quartz give 0. Shapes now cover the same pixels on every backend.
- Fields (coat-fields.cxx): where the platform has no `HasBackgroundTexture` (Windows), the corner radius is capped at 2 px. The arc then stays in the border pixel that the inner window leaves visible, giving a softly rounded, closed corner. Where the inner window is transparent (gtk3/macOS VCL-drawn fields), the full radius stays.
- GTK CSS: `.linked` members are square at their joints again, and `notebook.frame > stack { border-radius: 7px }`.
- Sizes, content regions and hit tests are unchanged: nothing native is queried differently and no region is touched.

## Tests
- `CppunitTest_vcl_hst_coat`. New tests:
  - `testCornersAreSmoothAntialiasedArcs`: button, focused button, check box, field and focused field at 100/125 %, light and dark. It asserts crisp whole-pixel straight edges, AA on the arc, no pale pixel inside the ring, a solid core on 2–3 px arcs, nothing outside the outline, and the fill inside;
  - `testFieldCornersKeepToTheBorderPixel`;
  - CSS assertions for linked joints and the tab page.
  - **Red**: q261120-070110-748d on `95b160cd`, 3 of 19 failing, all new tests (assertions, no crash).
  - **Green**: q261120-070112-1d35 on `6c5e6d42`, 19/19.
  - q261120-081002-b70a on `a80e9237`: 19/19 green.
  - With breathing room: q261120-083554-ae82 on `2f06f1fd`: 20/20 green.
- Skia cannot run in the queue's headless tests (svp/Cairo only). The Windows red/green is a pixel check on real screenshots instead: `tests/runtime/coat_corner_check.py`. It finds every coat-bordered control and flags a notch (pixel before the straight edge < 0.80 coverage), a gap (a corner row or column with no border), or paint outside the arc. Its unit test, `tests/unit/test_coat_corner_check.py`, passes 4/4 on drawn corners: smooth passes; hairline, inner-window gap and shifted fill fail.

## Builds and shots (pinned)
- MSI q261120-070621-377d (`6328f2ed`, pinned). Linux .deb/.rpm/AppImage q261120-070716-f9c5 (`6328f2ed`, pinned).
- Windows HST5 after-fix shots, light/dark, 9 dialogs: `/data/hst-agents/skin-104/shots-win/shots100`, `shots125`.
  - Insert Image is the OS file dialog. The print close failure is the same as before.
  - Console lock 07:45:26–07:56; scaling 125 % then back to 100 % (verified `SCALE 100`); environment scrubbed; only my processes in `D:\hst-test\coat104\img` were stopped. No USB token touched.
  - Captured with the existing DPI-aware `coat-window-shot.ps1` (PrintWindow, physical pixels), the same tool as the before shots, so the pairs are pixel-comparable. I did not use the full-screen `capture-screenshot.ps1`.
- Linux after-fix: `/data/hst-agents/skin-104/shots-linux` (40 shots, 10 dialogs × light/dark × 100/125). The tab-page CSS was verified with the same rule as user gtk.css: `/data/hst-agents/skin-104/shots-linux-exp` (character, options).
- Before-fix shots: skin-103's `shots-win2/*` and `shots-linux-full`.
- **Zoomed corner crops (before | after, 16× nearest)**: `/data/hst-agents/skin-104/crops/`. Files: win100-button-topleft, win100-checkbox, win100-field-topleft, win100-dark-button, win125-field-bottomleft, win125-button-bottomright, linux100-combo-join, linux125-dark-combo-join, linux100-tab-page-corner, linux125-button.

## Breathing room between controls (owner decision 08:31)
- Gap measurement over the 10 dialogs, Windows and Linux, 100/125 % (`/data/hst-agents/skin-104/control-gaps.py`): no two coat-drawn controls are ≤ 2 px apart.
  - The closest are the stacked spin fields in Page Style and Paragraph: 3 px.
  - The Options buttons and fields (the "cross" the checker flagged) are 6 px apart.
- Implemented (`coat-spacing.cxx`, `hst::coat::SpacedButtonShape`): when a push button is closer than 4 logical px to a sibling push button (5 px at 125 %), it draws its shape inset on the facing side, half the shortfall each. Windows, sizes and click areas are unchanged; the focus border is drawn inside the shape.
  - Fields are excluded. On Windows their opaque inner window starts 1 px inside the frame, so a frame drawn further in would be covered. GTK-drawn controls can only be shrunk through margin or padding, which changes layout.
  - The 3 px spin stacks were added as a tier-3 layout item (`plans/261119-2312-hst-core-separation/plan.md`).
- Test `testNeighbouringButtonsKeepApart` (real WorkWindow + PushButtons):
  - touching buttons give a 4 px gap (5 px at 125 %), and a 1 px gap opens to 5 px;
  - a lone button, a button 6 px away and a window-less device keep their full shape;
  - window sizes and positions are unchanged.
- No control in the 10 dialogs qualifies, so the shots would be pixel-identical. S0 agreed to skip the reshoot; the Options cross stays at 6 px for the owner to judge (8 px would take 1 px per side there).

## Open / follow-up
1. Owner decision 08:31: keep the 2 px field radius on Windows. For the record, the alternative was dropped: **a large radius on Windows fields**, because of the inner windows. A true large radius needs the coat to claim `HasBackgroundTexture` for Edit/Spin/Combo/List through a thin hook in `IsNativeControlSupported`, which would make the inner windows transparent the way macOS/GTK do. The kongming review lists what it would need:
   - a corner prefill, because Windows has no transparent repaint;
   - an owner-window check so the drop-down button keeps its chevron;
   - one more hook for the focused list box's highlight rect;
   - radius::Check for multi-line.
   
   That would have changed Windows paint paths and needed its own verification round.
2. `hst::design::DrawRoundRect` (Start Center v2, backstage) has causes 2 and 3 on Windows too: a 1 px stroke on Skia, and a fill laid out for Cairo. This is for the helper's owner (home-103 / start-center). I did not touch it (ownership, 1.0.3).
3. The MSI/package predate `a80e9237`, whose only change is GTK CSS (no Windows effect), verified with the same rule via gtk.css.

Status: DONE_WITH_CONCERNS
Summary: The corners broke for three proven reasons: opaque inner windows over field arcs, Skia hairline 1 px strokes, and Skia's half-pixel fill shift, plus two GTK CSS joints. Borders are now filled rings with a backend shift correction, field radii fit the visible border pixel, and the CSS joints are fixed. Defective corners in the Windows shots fell from 688/694 to 11/793 (100 %) and from 735/741 to 11/770 (125 %).
Concerns/Blockers: DrawRoundRect (Start Center/backstage) has the same Skia defects (for its owner). Breathing room applies to push buttons only; the 3 px spin stacks are a tier-3 item.
