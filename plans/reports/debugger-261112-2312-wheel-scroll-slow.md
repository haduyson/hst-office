# Wheel scrolling (and Ctrl+wheel zoom) in HST PDF is slow and laggy

Date: 2026-11-12/13 (Asia/Saigon). Branch: `fix/wheel-scroll-speed`, pushed, not merged. Commits: 44d2a88, then dbf9a5f with the owner's decisions. Worktree: `/home/wt-wheel-scroll`.

**Series line (one patch, last line of `series`):** `hst-pdf-viewer-wheel-scroll.patch`

## Outcome

The problem is in **HST PDF only**. It is in HST's own wheel handler, `PdfPageView::Command` in `xmlsecurity/source/hstpdf/pdfpageview.cxx`, which `hst-pdf-viewer.patch` adds. Each scroll event is cheap, so the cause is not expensive work per event. The handler had four defects:

1. **The step glides for too long.** One notch moved 54 px and was eased by one third of the remaining distance per 16 ms timer tick. That takes 11 ticks, and the last ones move 1 px each.
   - Under Xvfb a notch took **195–225 ms** to stop.
   - On Windows it takes **about 340 ms**: the VCL timer runs on the 15.6 ms clock tick and HST never calls `timeBeginPeriod`, so a 16 ms timeout fires at about 31 ms. This comes from reading `vcl/win/app/saltimer.cxx` and a timer model; it was not run on Windows.
   - The scrollbar drag has no animation, which is why the owner finds it smooth.
2. **Touchpads and high-resolution wheels are scaled down twice.** The handler computes `-GetDelta()/120 * max(1, GetScrollLines()) * 18`. On Windows, `GetScrollLines()` already holds the fraction of a notch (`vcl/win/window/salframe.cxx:3394-3420`), so the fraction is applied a second time, and the result is rounded per event.
   - A precision-touchpad gesture worth 3 notches scrolls **60 px** instead of 162.
   - One notch of a high-resolution wheel scrolls **16 px** instead of 54.
   - On macOS the delta is about 1 point per notch (`vcl/osx/salframeview.mm:1676`), so a mouse notch scrolls **0 px**. Source reading only.
3. **Ctrl+wheel zooms 10% for every event**, whatever the event's size. A touchpad pinch arrives as many small Ctrl+wheel events, so it jumps 10% per event. The zoom also keeps the top of the view in place instead of the point under the pointer.
4. **Every zoom event renders the visible pages again through PDFium.** That costs about 70–90 ms of CPU per event here, which is too slow for a pinch.

Writer, Sheets, Slides and Draw are **not affected**. They use vcl's `Window::HandleScrollCommand`, and I measured their scrolling as instant:

| App | Distance per notch | Time |
|---|---|---|
| Writer (100%) | 48–56 px | 13 ms |
| Sheets | 54 px | 11 ms |
| Draw (66%) | 58 px | 14 ms |

Slides uses the same view code as Draw. No HST patch hooks wheel or view-change events; I searched all 265 patches.

## Fix (owner decisions of 00:2x applied)

All changes are in `pdfpageview.cxx` and `pdfpageview.hxx`.

**Scrolling**
- **Distance:** notches × lines per notch, the same rule as `HandleScrollCommand`, at **50/3 px a line, so 50 px per 3-line notch**.
- **Sub-pixel rest:** the part of a step below one pixel is kept per axis and added to the next event.
- **Glide:** a notch of 2 lines or more is eased with a cubic curve over a **fixed 100 ms** measured by `GetMonotonicTicks`, on a 10 ms timer. It ends on time whatever the timer resolution.
- **Touchpads and pixel deltas:** applied directly, without the glide.
- **Jumps:** a zoom, search or page jump stops a running glide (`scrollTo` stops the timer).
- **"One screen at a time":** the Windows setting now scrolls 9/10 of the view, like Page Down.

**Ctrl+wheel zoom**
- **Factor:** `1.1^(delta/120)`. A full notch is still one 10% step, and a part of a notch zooms by the same part of a step.
- **macOS:** a pinch (pixel delta = magnification × 125) zooms by its magnification, and a Cmd+mouse notch is one step per event. Neither was tested on a Mac.
- **Anchor:** the document point under the pointer stays under it. Vertically this always holds; horizontally it holds when the page is wider than the view, otherwise the page stays centred.
- **Limits:** the zoom is clamped to 10%..640%. A zoom that does not change (at a limit) renders nothing.
- **Zoom box:** stays in sync through the existing `ZoomChangedHdl` → `updateZoomWidget`.
- **Rendering:** a wheel or pinch zoom shows the pages scaled from their last rendering and renders them once, 150 ms after the last event. The old renderings are then dropped, so memory use is as before. Zoom from the toolbar or zoom box still renders immediately.

**Checks**
- `fresh-apply2.sh /home/wt-wheel-scroll <out>`: last line `0`, and the applied files are identical to the edited copies.
- Syntax compile with `-Wall -Wextra`: clean.
- The private libxmlsecurity build links with `-z defs` against the 1.0.1 deb.
- `test_apply_patches_check` and `test_hst_own_policy_paths`: OK.
- CI was not dispatched, as the coordinator asked.

## Numbers before and after

Setup: Xvfb with the gen plugin, the cached 1.0.1 deb and a synthetic 120-page PDF. The "before" and "after" libraries are both built privately from the fresh-apply output, without and with the patch, and dropped into the same deb, so the comparison is like for like.

- **Scroll positions** come from ctypes XGetImage frames at about 150 fps.
- **Zoom values** come from gdb attached to soffice: it prints `m_fZoom` at each `Command` call and counts `PdfViewerDocument::renderPage` calls.
- **Touchpad pinch:** gdb rewrites each Ctrl+wheel event to delta 12 and 0.3 lines, which is what a Windows precision touchpad sends. X11 itself can only send whole notches.

| Case | Before | After |
|---|---|---|
| Scroll, 1 notch | 54 px, stops at 193–225 ms | **50 px, stops at 101–116 ms** |
| Ctrl+wheel, 1 notch, zoom | 100% → 110% | 100% → **110%** (unchanged as decided) |
| Ctrl+wheel, 1 notch, point under the pointer (image corner y = 232) | moves to y 248 (keeps the view top) | **stays at y 232** |
| Touchpad pinch, 10 events of delta 12 (one notch's worth), zoom | 100% → **236%** for the 9 events that arrived (X11 merged two); 10 events would give 259% | 100% → **110.0%**, in steps of +0.96% per event (1.0096, 1.0192 … 1.0896, 1.1000) |
| Same pinch, point under the pointer | y 232 → 453 | y 232 → 228 (4 px of rounding over 10 events) |
| Same pinch, PDFium page renders | 9 (one per event) | **1** (after the pinch settles) |

**Timer model for Windows** (timer quantised to 15.6 ms; computed for the earlier 100 px step, so the after-distances now halve, while the times and ratios still hold):

| Scenario | Before | After |
|---|---|---|
| Mouse notch | 54 px, 344 ms | about 94 ms |
| Touchpad gesture worth 3 notches | 60 px, 500 ms | full distance, follows the fingers |
| High-resolution wheel notch | 16 px | full notch |
| macOS mouse notch | 0 px | one line |

## Risks

- **Windows and macOS were not run.** Their behaviour (timer granularity, WM_MOUSEWHEEL fractions, macOS deltas and pinch) comes from reading the source and from the gdb-injected deltas. It needs a check on a real Windows touchpad. HST4 was not used.
- **During a wheel or pinch zoom the pages are briefly blurry or white.** For up to 150 ms after the last event they are drawn scaled from the old rendering. A page that was never rendered stays white until the render, the same placeholder as before.
- **The after-numbers come from a private g++ 13 build**, not a CI deb. Please queue the Linux and Windows builds.
- **GTK pinch is not covered.** It arrives as a gesture event, not a wheel event, so this patch does not handle it. That is unchanged from before.

## Incident during the work

At about 00:30 my scratch directories `scratchpad/wheel` and some files in `scratchpad/wheel-tools` were deleted by someone else while I was working. I lost an intermediate edit, redid it in `scratchpad/dbg-ad5af67f-wheel`, and re-verified it. The committed patch was produced and fresh-apply-checked after the redo.

## Recurrence prevention

- Custom HST widgets should use the `HandleScrollCommand` rule (notches × lines) and should never treat `GetDelta()` as a distance or as "one event = one step", because its units differ by platform.
- Animations should end after a fixed time, not after a fixed number of ticks, because the Windows timer resolution is about 15.6 ms.
- An expensive re-render triggered by an input stream should be deferred until the stream settles.
- A Windows check should inject `WM_MOUSEWHEEL` with delta 12 and with delta 120, plain and with MK_CONTROL, and assert the scroll position and zoom.

## Unresolved questions

1. Windows and macOS need hands-on confirmation once CI builds exist.
