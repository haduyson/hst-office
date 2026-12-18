# Phase 01 report: frame tokens, crisp shared corners, CSS per frame part, frame switches, shot tool

Updated 20/11/2026 14:25 (Asia/Saigon). Executor: coat-p01 (Claude).

## Outcome
- **Status: done; the Start Center pixels changed, so the owner needs to re-approve it.** The shared helper's corners are fixed on Windows, all tokens, switches and the CSS frame are in place, and the before/after shot sets are ready.
- One new patch: `patches/libreoffice/hst-ui-coat-frame-tokens.patch`. It applies at fuzz 0 on the whole series. I did not touch `series`, `.po` files, l10n overrides or `.suppr` files, and changed no `.ui` file (so gla11y does not apply).

### Branches
| Branch | What |
|---|---|
| `feat/hst-ui-coat-tier2-3` (pushed) | `2f06f1fd` + `origin/feat/hst-design-tokens-skin` @ `038783c1` (newer than `faf78135`, which it contains) + `feat/start-center-v2-1.0.3` @ `47b1e57b` (owner-approved Start Center without the banner, per S0). Both merges were clean. |
| `feat/hst-ui-coat-tokens` (pushed, phase branch) | `bcbb1132` red, `d469847a` green, `9abc7340` review fixes, `465d8a4f` / `2e101f3e` / `b4923bc7` / `894407fc` shot tool. |
| `build/hst-ui-coat-tokens` and `build/hst-ui-coat-tokens-red` | Throwaway branches: the phase commit plus one `series` line. Used only to submit builds; never merge them. The convention is recorded in phase-01's "Quy ước build" section. |

## What changed
- **Tokens** (`designtokens.hxx/.cxx`; no existing value changes):
  - Frame colours: `aFrameSurface`, `aFrameSurfaceRaised`, `aFrameDivider`, `aMenuSurface`, `aMenuBorder`, `aMenuHover`, `aMenuShortcut`, `aSelectedIndicator` (= `aAccent`).
    - Light divider/border #818B9A: 3.18:1 on the surface, 3.45:1 on white.
    - Dark divider/border #6B7689: ≥ 3.35:1.
    - Shortcut text: ≥ 4.5:1 on both the menu surface and the hover.
  - `size::FrameDivider 1`, `MenuItemHeight 28`, `StatusBarHeight 24`, `DocTabHeight 30`; `radius::Menu 8`, `MenuItem 4`.
  - `layout::RowGap 6`, `MinGap 4`, `GroupGap 12`, `DialogMargin 12`, `LabelGap 6`, `IndentGroup 12`, `ButtonGap 4` (D3 and D11 defaults).
  - `coat-spacing.cxx` now reads `layout::ButtonGap`.
- **Ribbon:** the colours moved 1:1 into `Palette::aRibbon` (`hst::design::RibbonColors`). `hst::ribbon::Palette` is now an alias of that struct. `paletteFor` keeps its signature, its dark test (dialog colour) and `HSTRibbon/OwnerDraw`.
- **Shared helper corners** (`drawhelpers.cxx`):
  - `DrawRoundRect`, and through it `DrawCard`, `DrawPill` and `DrawFocusRing`, use the coat's method:
    - the border is one even-odd filled ring of whole pixels;
    - the fill ends mid-ring;
    - every filled shape moves back by the backend's pixel-origin shift (Skia 0.5 unless all edges are axis-parallel, GDI 0.5, Cairo/Quartz 0). The card shadow moves back too.
  - New public helpers: `PixelOriginShift` and `FillPixelShape`.
  - The coat's `FillShape`/`FillAndStroke` now call the shared helper; the duplicate code is deleted from `coat-shapes.cxx`.
- **CSS frame:**
  - `CreateGtkCss` appends `vcl/source/hst/coat/css/{ribbon,backstage,sidebar,statusbar,menus,doctabs}.cxx`, each empty for now, after the dialogs' CSS.
  - The order is fixed. Each part follows a `/* hst frame: <part> */` comment and appears only while its switch is on.
  - The functions are in namespace `hst::coat::gtkcss`, not `css`, so they do not shadow the UNO `css` alias.
- **Switches:** new `HSTAppearance.xcs` group `FrameCoat/{Ribbon,Backstage,Sidebar,StatusBar,Menus,DocumentTabs}` (default true).
  - API: `hst::coat::FrameComponent`, `FrameCoatEnabled()` (also needs UiCoat/HST_UI_COAT), `FrameCoatActive()` (false in High Contrast).
  - The API is in a new public header, `include/vcl/hst/framecoat.hxx`, because sfx2/svx (phases 03–05) cannot include `vcl/inc`.
- **Shot tool:** `tests/runtime/hst_frame_shots.py` + `hst_frame_shot_cases.py`, plus unit test `tests/unit/test_hst_frame_shots.py` (5/5 pass).
  - Linux: Xvfb/gtk3. Windows: `coat-window-shot.ps1`.
  - Per app (Writer, Sheets, Slides) × look (before `HST_UI_COAT=0` / after × light/dark × 100/125): window, File tab and context-menu shots.
  - Ribbon, sidebar, status bar and document tabs are located through the accessibility tree and cropped (`crop` subcommand).
  - The context menu is opened with Shift+F10 posted through `XToolkitRobot`. This is a VCL-internal event, not an OS click.

## Tests
- **Red:** q261120-093318-6085 (`build/…-red` @ `c8844666`). `CppunitTest_vcl_hst_coat` ran 25 tests with 5 failures, all of them the new tests, all assertions with no crash:
  - `testFramePaletteContrast`
  - `testRibbonPaletteComesFromDesignTokens`
  - `testDrawRoundRectIsCrispOnEveryBackend`
  - `testCssFragmentsAreConcatenatedInOrder`
  - `testFrameCoatSwitches`

  `CppunitTest_sfx2_hst_startcenter` passed.
- **Green:** q261120-093320-4251 (`8a21ab87`): both targets pass. After the review fixes, q261120-100823-004b (`b1c20d4a`): both pass.
- **Review** (code-reviewer subagent). I fixed:
  - Skia's shift for slanted straight edges (axis-parallel test, matching `performDrawPolyPolygon`);
  - an unreadable `FrameCoat` switch is no longer cached;
  - `tearDown` now clears `HST_UI_COAT`;
  - the docs now state: opaque border, width 0 means no border, pixel map mode without RTL mirroring.

  Not fixed: the same cache-on-failure pattern in `coat.cxx` `readSwitch`. That file is not mine; it is a candidate for tier-1 or phase 15.
- **Windows corner check** (`coat_corner_check.py` with the Start Center border colours), HST5, 1920×1080:

| Start Center | before (old helper) | after |
|---|---|---|
| light 125 % | 8/8 corners defective (notches 0.72–0.75) | 1/8 |
| dark 125 % | 28/41 | 12/41 |
| light 100 % | — | 0/8 |
| dark 100 % | — | 16/46 |

  - Every remaining dark "defect" is "paint outside the arc" at the bottom corners of cards. That is the card shadow, which is intended.
  - The light 125 % leftover is the same kind of hit.
  - Zoom: `reports/phase-01-start-center-corner-win125-zoom.png`. Before shows a pale hairline arc with a notch; after shows an even, solid ring.

## Shots (all in `/data/hst-agents/coat-p01/review/`)
- **Start Center, for the owner's re-approval** (`start-center/`):
  - Windows light/dark 125 %: before and after side by side, plus 3 zoomed corners each.
  - Windows 100 %: after only.
  - Linux light/dark 100/125 %: before and after side by side.
  - Raw shots and a11y json are in `start-center/raw/`.
  - Linux (Cairo) changes only by a few anti-aliased corner pixels; the time column also differs.
  - Linux 125 % renders the same as 100 % for the Start Center (the Xft.dpi method), as it did in earlier rounds.
- **Frame baseline for phases 02–07:** `frame-linux/` and `frame-windows/`. Each holds 3 apps × 8 looks: window, File tab and context menu, plus 4 cropped parts and `regions.json`. Both have an empty `failures.txt`.
  - Before and after have the same sizes for every part on both platforms, so no layout changed.
  - Ribbon crops differ between before and after because of the tier-1 coat (`HST_UI_COAT=0`) and because the banner rotates at every start. The 1:1 ribbon colours are proven by the unit test, not by pixels.
- **Pinned builds:**
  - Linux packages: green q261120-100214-b4a7, red q261120-100218-aec2.
  - MSI: green q261120-100228-e233 (built on hst3: the dispatcher picked it), red q261120-100232-8b1c (hst4).
  - All of these are at the pre-review patch. The review fixes do not change the pixels of any current caller (rounded shapes were already treated as curved).

## Issues and deviations
- **New files outside the ownership list** (no other phase owns them): `include/vcl/hst/framecoat.hxx`, `vcl/source/hst/coat/coat-frame.cxx`, `vcl/source/hst/coat/css/css-fragments.hxx`, `tests/unit/test_hst_frame_shots.py`.
- **Console-lock incident at 11:19 on HST5:** my first chained session did not stop when `lock-take` reported BUSY (integrator-103 held the lock).
  - The two Start Center commands started in the console. Both exited at their first check ("display scaling is the label": the integrator's 125 %) before any office or input.
  - No process of mine was left, and the scaling was not touched.
  - Every later session ran through a runner that stops when it cannot take the lock. The lock was held at most 13 minutes, and scaling was restored to 100 % (verified).
- **Windows Start Center 100 % "before" is missing.** The red image at 100 % failed three times at connect ("cannot get value ServiceManager"; the start-up screenshot shows the welcome dialog up). The same image worked at 125 %.
- **Slides start-up hint in the window shots:** Slides shows a feature-search hint bubble ("Không thấy lệnh?…") over the ribbon at start-up. It appears in both the before and after window shots. The tool sends Escape before Shift+F10 so the menu still opens.
- HST5 work dir `D:\hst-test\coatp01` is removed. Xvfb :147/:148 are stopped. No office processes of mine are left. Local package extracts are deleted.

## Next steps
- Owner: re-approve the Start Center (Windows 125 % pair plus the zoom; the light 100 % "after" has 0 defective corners).
- Phases 02–07 can start from `feat/hst-ui-coat-tokens`. Each builds via `build/hst-ui-coat-<name>`, whose series carries `hst-ui-coat-frame-tokens.patch` and then its own patch.
- Phase 15 adds the series line right after `hst-ui-coat.patch`.

## Unresolved questions
1. Does the owner want Windows 100 % "before" Start Center shots as well? Getting them means diagnosing why the red image does not connect at 100 %.
2. Should the cache-on-failure of `UiCoat/Enabled` in `coat.cxx` be fixed in tier 1 or in phase 15?
