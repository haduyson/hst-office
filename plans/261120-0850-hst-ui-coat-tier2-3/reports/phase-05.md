# Phase 05 report: the status bar in the HST look

Updated 20/11/2026 21:30 (Asia/Saigon). Executor: coat-p05 (Claude). Codex Sol (`gpt-6.2-sol`) reviewed the diff.

## Outcome
**Done.** S0 accepted deviations 1–3 (see below). Follow-up done: the hover now sits behind every item that does something on a single click, in Writer, Sheets and Slides alike.
- The status bar of a document window now uses the frame tokens:
  - `aFrameSurface` background;
  - text in `aText`;
  - thin inset `aFrameDivider` dividers instead of the 3D separators;
  - an `aFrameDivider` top line;
  - an `aHover` hover with `radius::Row` behind every item a single click acts on (list below), none behind a blank text item whose slot is off;
  - a vector zoom slider.
- The bar's height, the items' widths and the click areas are unchanged (D9).
- High contrast, the bars of dialogs, and `FrameCoat/StatusBar=false` keep the platform look.
- Accessible names are unchanged. No `.ui` file changed, so gla11y does not apply.
- The patch is exactly one new file, `patches/libreoffice/hst-ui-coat-statusbar.patch`. I did not touch `series`, `.po` files, l10n overrides or `.suppr` files. It applies at fuzz 0 after `hst-ui-coat-frame-tokens.patch`.
- Branch `feat/hst-ui-coat-statusbar` (worktree `/home/wt-coat-p05`) starts from `feat/hst-ui-coat-tokens` @894407fc. It is pushed.
  - `49ad3d61`: red tests.
  - `b609ffaf`: implementation.
  - `41e27c18`: keep the bar's font.
  - `98cf8212`: review fixes.
  - `a4abfca1`: runtime check.
  - `c117b983`: the hover on every single-click item.
  - `6ee4bf44`: the unsigned signature item keeps the hover; AutoCalculate out of the list; the runtime hover sweep.
  - `1cffe374`: Writer's blank insert mode keeps its hover; the item drops its stale tip when its slot is off.
  - `15054296`: the sweep expects exactly the single-click items per app.
  - `9c86bff6`, `57de705f`, `68c11e05`: the check refuses to run while the stats server is reachable; typing cost by paired CPU rounds.
  - The patch file is unchanged since `1cffe374`; later commits touch only `tests/runtime/check-statusbar-coat.py`.
- Build branches (throwaway; never merge them): `build/hst-ui-coat-statusbar` and `build/hst-ui-coat-statusbar-red`. Each adds the series lines `hst-ui-coat-frame-tokens.patch` and `hst-ui-coat-statusbar.patch`.
- Not for 1.0.3. `rc/1.0.3` and `main` are untouched.

## What changed
- **`vcl/source/window/status.cxx`** (thin hooks, about 49 added lines):
  - `ApplySettings` chooses the coat (surface, text colour, no native background).
  - `ImplDrawItem` draws the hover in the off-screen item and the thin divider.
  - `Paint` draws the token top line. In the coat it repaints only the items that the invalidated area touches.
  - A new `MouseMove` tracks the hovered clickable item. A text item with neither text nor tip gets none: its slot is off (Sheets' insert mode outside cell editing). Writer's insert mode is blank in insert mode but keeps its tip and toggles on a click, so it keeps the hover. It invalidates only when that item changes, and `ImplFormat` clears it when the items move.
- **`include/vcl/status.hxx`:** one line, the `MouseMove` override. `FrameworkStatusBar::MouseMove` already calls the base.
- **New `include/vcl/hst/statusbarcoat.hxx` + `vcl/source/hst/coat/coat-statusbar.cxx`:**
  - activation: the parent is a `WorkWindow` (a document frame) + `FrameCoatActive(StatusBar)`;
  - the clickable list, from each item's controller `Click` and the view shell's `Execute` of its slot (26.8.3.1 sources):
    - every app: `.uno:ModifiedStatus` (saves when modified), `.uno:Signature` (signatures dialog), `.uno:LanguageStatus` (menu), `.uno:Zoom` (Zoom dialog);
    - Writer: `.uno:StatePageNumber` (Go to Page), `.uno:StateWordCount` (Word Count), `.uno:StateAccessibilityCheck` (a11y deck), `.uno:PageStyleName` (Page Style), `.uno:InsertMode` (toggle), `.uno:SelectionMode` (menu);
    - Sheets: `.uno:StatusDocPos` (Navigator), `.uno:StatusPageStyle` (Page Style), `.uno:StatusSelectionMode` (menu);
    - Slides/Draw: `.uno:PageStatus` (Go to Page), `.uno:LayoutStatus` (layouts), `.uno:ZoomPage` (fit slide).
  - Left out, because a click does nothing or the item has its own buttons: `.uno:Size` (Writer: only with a table/frame/object selected; Sheets, where it shows the sums: no Execute; Slides: Position and Size dialog only with an object selected), `.uno:RowColSelCount`, `.uno:Context`, `.uno:ViewLayout`, `.uno:ZoomSlider`, and `.uno:AutomaticCalculation` (acts only while AutoCalculate is off, and its control erases its own area, so a hover could not show anyway);
  - the painters, which use flat fills only, with no gradient and no bitmap.
  - The header is public because svx cannot include `vcl/inc`. Like phase 01's `framecoat.hxx`, it is a new file outside the ownership list that no other phase owns.
- **`svx/source/stbctrls/zoomsliderctrl.cxx`:**
  - In the coat, `Paint` hands its own layout to `DrawZoomSlider`: `Zoom2Offset` of the current zoom and of 100 %, the snapping offsets, and the unscaled 20 px end zones.
  - The slider is drawn as:
    - a groove of `aScrollTrack` outlined in `aFrameDivider`;
    - short snap marks;
    - a longer 100 % mark in `aText`;
    - a narrow upright `aAccent` pill as the thumb.
  - The mouse code is untouched.
- **`svx/source/stbctrls/insctrl.cxx`:** when the insert-mode slot is off, the item also clears its tip (it kept a stale "click to change" tip after cell editing in Sheets). Tips are not accessible names or descriptions (`VCLXAccessibleStatusBarItem` uses the item text and `GetHelpText`), so accessible names are unchanged. This is the only change outside the coat that also applies with the coat off.
- **`svx/source/stbctrls/xmlsecctrl.cxx`:** for an unsigned document, the signature control filled its area with the background, which hid the hover. In the coat it no longer does (the item is already the surface). Two lines.
- **`css/statusbar.cxx`** stays empty: the status bar is VCL-drawn on gtk3 as well.
- **Tests:** `vcl/CppunitTest_vcl_hst_statusbar_coat.mk` and `vcl/qa/cppunit/hst/statusbar-coat-test.cxx`, plus one line each in `vcl/Module_vcl.mk` and `vcl/Library_vcl.mk`. These are the shared files; their one-line conflicts are for phase 15. There is also `tests/runtime/check-statusbar-coat.py`.

## Deviations (for the owner / S0)
1. **The caption font (`type::Caption`, 0.85×) is not applied.** The bar keeps its tool font.
   - Applied to the bar, the caption font would shrink the bar's height (against D9). It would also shrink the width of every item whose text is wider than its xml width, which changes the click areas.
   - Applied only to the off-screen item device, it would garble the text: each item's glyph cache is laid out with the bar's font.
   - Colours follow the tokens. `aMuted` is not used for text, because `aMuted` on `aFrameSurface` is about 4.4:1, under 4.5:1.
2. **The −/+ buttons stay the icon theme's images** (S0: phase 08 is still calibrating; keep the icons and leave a hook).
   - The phase file asked for vector −/+.
   - The hook: `DrawZoomSlider` draws them in one place (`coat-statusbar.cxx`), exactly where the control takes their clicks. Phase 08 can override the theme names (`svx/res/slidezoomout_10.png`, `slidezoomin_10.png`) or swap that call for HST glyphs.
   - The other status-bar icons (saved state, selection mode, signature, view layout) are unchanged.
3. **The slider groove is `aScrollTrack` *outlined* with `aFrameDivider`.** `aScrollTrack` alone is about 1.0:1 against `aFrameSurface`, so the groove would be invisible.

## Tests (follow-up: hover on every single-click item)
- **Red:** q261120-192802-aeb4 (`build/…-red`, red patch as of 1cffe374). 8 tests, 7 failures, all assertions; `testPlatformLookWhereTheCoatIsOff` passes, as before.
- **Green:** q261120-192804-0980 (@1cffe374). `CppunitTest_vcl_hst_statusbar_coat` 8/8 and `CppunitTest_vcl_hst_coat` pass (2 of 2).
  - New `testEveryItemThatActsOnAClickIsClickable`: the 16 commands above are clickable; Size, RowColSelCount, Context, ViewLayout, ZoomSlider, AutomaticCalculation and the empty command are not.
  - `testHoverOnClickableItemsOnly` now uses the selection count (no click action) as the negative case, and checks that a blank clickable item with a tip hovers and one without a tip does not.
- **Runtime, Linux gtk3** (package q261120-192807-af73, @1cffe374, run through `no-hst-telemetry.sh`): PASS, 43 checks.
  - A sweep moves the real pointer over every item of the bar in Writer, Sheets and Slides (coat-light and coat-dark) and records which show the hover. Strips: `review/runtime/statusbar-coat-<theme>-sweep-<app>.png`.
  - The sweep matches the expected list exactly in all six runs (3 apps × light/dark). Writer: saved state, page, word count, accessibility check, page style, language, insert mode, selection mode, signature and zoom % hover; size, view layout and slider do not. Sheets: saved state, sheet, page style, language, selection mode, signature and zoom % hover; selection count, insert mode (off outside cell editing), AutoCalculate, sums and slider do not. Slides: saved state, slide, layout, signature, language, fit slide and zoom % hover; context, size and slider do not.
- **Repaint cost, measured again.** The old check (wall time, coat run then plain run) swung from 0.62 to 2.08 on this server (load 8–25, other agents' offices running), so a single number meant nothing. The check now starts a coat and a plain office side by side and types 1,000 characters in each in turn, five paired rounds, and compares the office's CPU time; the result is the median of the per-round ratios. Results: 0.719 and 0.992, both under the 1.10 limit. The unit test (no more item paints with the coat than without) is the exact bound; the runtime figure only rules out a gross cost.
  - The earlier checks still hold (tokens, Zoom dialog, slider 100/304 % in every look, geometry identical, high contrast uncoated). The page-count "no hover" check became "no hover on the zoom slider".

## Tests (first round)
- **Red:** q261120-150349-7b39 (`build/…-red` @1cf7b9ae). `CppunitTest_vcl_hst_statusbar_coat` ran 7 tests with 6 failures, all assertions and no crash.
  - The one that passes is `testPlatformLookWhereTheCoatIsOff`. It holds trivially with the stubs off.
- **Green:** q261120-150351-e6f5 (@321b79c3). `CppunitTest_vcl_hst_statusbar_coat` passed (7/7), and `CppunitTest_vcl_hst_coat` (tier 1 + phase 01) passed.
  - The tests cover:
    - frame colours, light and dark;
    - a thin divider with no 3D light line, inset from the top;
    - hover only on clickable items, cleared when the mouse leaves;
    - equal `CalcWindowSizePixel` height and equal `GetItemRect` with the coat on and off;
    - the platform look in high contrast, for a dialog's bar, and with the part switched off;
    - the slider thumb centred at `Zoom2Offset` for 50/100/200 % (36/64/74 px), the 100 % mark, the groove, and the buttons' positions in their click zones;
    - over 1,000 `SetItemText` updates, no more item paints with the coat than without.
- **Runtime, Linux gtk3** (`check-statusbar-coat.py`, package q261120-155724-2588, real X pointer events on my own Xvfb):
  - In coat-light and coat-dark, the surface, the top line and the hover on zoom % match the tokens exactly. The page count shows no hover.
  - In every look (coat, plain `HST_UI_COAT=0`, GTK HighContrast with the coat on), clicking zoom % opens the Zoom dialog. Clicking the slider's middle moves 150 % to 100 %, and a drag goes to 304 %, identical across the looks.
  - High contrast leaves the bar uncoated.
  - Bar height and item rectangles: identical coat vs plain.
- **Repaint cost:** typing 1,000 characters (the word count repaints on each) took 4.98 s with the coat against 8.02 s plain, a ratio of 0.62. A first run gave 0.61.
  - Because the coat repaints only invalidated items, a word-count update no longer redraws the other items (the slider among them). The platform look redraws them all.
  - This is not an HST1 measurement; that is phase 15's job.
- **Codex Sol review.** Fixed:
  - per-keystroke slider rasterising (→ repaint only invalidated items);
  - the hover sticking after a relayout (→ cleared in `ImplFormat`);
  - the thumb reaching into the button zones (→ a 6×14 pill);
  - the test's 100 % offset, which is 64 and not 65 (truncation).

  Not changed:
  - Windows `setenv`: check targets run on Linux only, and phase 01's coat test already uses it.
  - Reparenting: the layout manager only reparents to the frame's container, a `WorkWindow`.
  - Disabled selection mode still hovering: rare, and VCL cannot see the controller state. Noted.
  - Caption size: deviation 1.

## Shots (`/data/hst-agents/coat-p05/review/`)
- `frame-windows/` (HST5, 1920×1080, light/dark × 100/125 %) and `frame-linux/` (Xvfb 1366×768 gtk3, light/dark × 100/125 % via `GDK_DPI_SCALE`).
  - Each holds `<app>-statusbar-after-<theme>-<scale>.png` for Writer, Sheets and Slides. Raw window shots are under `raw/` / `frame-linux-raw/`.
  - Before = phase 01's `after` crops in `/data/hst-agents/coat-p01/review/frame-{windows,linux}`: coat on, status bar not yet coated.
  - Heights are equal to the baseline: Windows 22/26 px, Linux 25/28 px.
- `runtime/`: the hover shots from the runtime check, plus `statusbar-coat-<light|dark>-sweep-<writer|sheets|slides>.png`, one row per item with the pointer on it.
- Side by side: [phase-05-statusbar-before-after.png](phase-05-statusbar-before-after.png), 24 pairs, before above after.
- Re-shot for the follow-up with the final package (Linux q261120-192807-af73, MSI q261120-192810-2f12, both @1cffe374). Static shots look the same as before: the hover only shows under the pointer. Heights are unchanged.
- First round: HST5 console lock taken twice, for 8.5 and 10 min. Follow-up: the lock was held by coat-p03 and my runner stopped and waited, as required. It was then taken twice, 20:47–20:55 and 20:55–21:06 (at most 11 min). Scaling was 100 % before and was restored to 100 % (verified with `scale get`). `D:\hst-test\coatp05` is removed, and no processes of mine are left on HST5.
- Linux: from the S0 notice on, every office start ran through `tests/runtime/no-hst-telemetry.sh`, and `check-statusbar-coat.py` refuses to start without it (9c86bff6). **Earlier today, 4 runtime runs and 1 frame-shot run were unwrapped** (about 15:50–19:25), so they may have posted banner requests. Both Xvfb (:155, :156) are stopped, and no office of mine is running.
- Pinned builds: Linux package q261120-192807-af73 and MSI q261120-192810-2f12. The older pins are released.

## Unresolved questions
1. Should the owner choose the caption size anyway? It is possible only with the bar's own font made smaller, which reduces the bar's height and the item widths, against D9.
2. AutoCalculate (Sheets) is left without hover: it only acts while AutoCalculate is off, and its control paints over its own area. Making it hover would need a change in `sc` (outside this phase). Keep it as is?
