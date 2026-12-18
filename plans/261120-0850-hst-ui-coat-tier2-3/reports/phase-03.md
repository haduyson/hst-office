# Phase 03 report: the File tab (backstage) in the HST frame coat

Updated 20/11/2026 (Asia/Saigon). Executor: coat-p03 (Claude). Codex Sol (`gpt-6.2-sol`) reviewed the diff.

## Outcome
**Done, with documented deviations (below).**
- The File tab's left column now looks like the Start Center menu:
  - a side panel background (`aSide`);
  - the selected item is a token pill (`DrawPill`);
  - the focused item has `DrawFocusRing`;
  - items are 40 px tall, with a 24 px floor so the column fits a short window, and 4 px apart;
  - icons come from the icon theme, and Home is phase 08's `hst-frame/16/home.svg`. The drawn house is kept as the fallback when a theme lacks it.
- The pages are coloured from the tokens:
  - page titles in `type::Title`, headings in `type::Strong`;
  - the Home tiles, the Info grid and the Export grid are cards (`aCard`, and on GTK a `radius::Card` corner with an `aCardBorder` ring);
  - template pages are `radius::Check` round rects;
  - the title band follows the tokens.
- No colour literal is left in the backstage code. The old colours live in `hstbackstagelegacycolors.hxx` as the fallback, and a cppunit grep test guards this.
- Rollback: `FrameCoat/Backstage=false`, high contrast, or `HST_UI_COAT=0` give the old colours and drawing. The old colours come from the same formulas, and a test pins them.
- The patch is exactly one new file, `patches/libreoffice/hst-ui-coat-backstage.patch`. It applies at fuzz 0 after `hst-ui-coat-frame-tokens.patch`, both with and without rc/1.0.3's two backstage patches. I did not touch `series`, `.po` files, l10n overrides or `.suppr` files.
- Branch `feat/hst-ui-coat-backstage` (worktree `/home/wt-coat-p03`) starts from `feat/hst-ui-coat-tokens` @894407fc. It is pushed. Not for 1.0.3; `rc/1.0.3` and `main` are untouched.

## Commits (feat/hst-ui-coat-backstage)
| Commit | What |
|---|---|
| `3f310aba` | red: the tests with stubs |
| `b4889df3` | the coat |
| `4f21607e` | GTK: the column is drawn as button images; cached text height; runtime pill check |
| `73bd64da` | the cppunit fixture runs without UCB |
| `139b25e4` | the GTK CSS sets no size (the global coat test forbids `padding`); the theme padding is counted when the column fits its height |
| `04aa0a34` | a tile's column is as wide as its button, so the page's right edge is no longer cut on Windows (a pre-existing clip that the coat's paper border made visible) |
| `16339633` | GTK: the buttons' labels no longer show beside the drawn items |
| `fdd46990` | Home and the extension's four command icons from the icon theme (S0, phase 08) |
| `5215decd` | the Info page's buttons wrap onto two rows (S0: no cut labels), and the ids test now ignores indentation |
| `eca2286f` | the runtime hover and pill checks sample inside the inset pill (on GTK the button's theme padding lies outside the drawn item) |

## Build branches (throwaway; never merge)
Each is the head plus one series commit. That commit adds rc/1.0.3's `hst-backstage-panel-beside-banner` and `hst-backstage-print-job-ends-before-close` patches after `hst-backstage-booklet-update.patch`, and adds `hst-ui-coat-frame-tokens.patch` and `hst-ui-coat-backstage.patch` at the end.
- `build/hst-ui-coat-backstage-red-v2`: the red run.
- `-v4`: green tests.
- `-v5` / `-v6`: the shot packages.
- `-v7`: the final tests.
- `-v7i`: also merges `feat/hst-ui-coat-icons` to show the phase 08 glyphs.
- `-v8i`: same as `-v7i`, plus the Info rows. These are the final shot packages: Linux `q261120-215040-b0e8` and Windows `q261120-215046-431a` (the Windows one built on hst4). The installed MSI was checked: `hstbackstage.ui` has `domain="sfx"` and the two rows, and no `.ui` has a `domain="hst-…"`.
- The stale `build/hst-ui-coat-backstage`, `-v2` and `-v3` are deleted. `-red` no longer existed on the remote.

## Tests
- **cppunit `CppunitTest_sfx2_hst_backstagecoat` (8 tests):**
  - token colours;
  - the earlier look's colours, which are pinned;
  - the selected item is a token pill (100/125 %, light/dark);
  - the focus ring;
  - 40 px items that still fit the panel;
  - no colour literal in the backstage code;
  - high contrast has no coat;
  - theme image names.
- **Red:** `q261120-155429-7272` failed 7 of 7, as intended. The first red, `q261120-150355-d67b`, failed for a setUp/UCB reason and does not count. `testThemeImageNames` came with the phase 08 addendum after the red run.
- **Green:** `q261120-164659-85ec` passed 3 of 3: `sfx2_hst_backstagecoat`, `sfx2_hst_startcenter` and `vcl_hst_coat`. The final job `q261120-193524-fb1c` (v7) passed 2 of 2: `sfx2_hst_backstagecoat` with 8 tests, and `vcl_hst_coat`.
- **Python `tests/unit/test_backstage_coat.py` (10 tests) passes:**
  - spacing 4 and the classes;
  - ids, accessible names and keys unchanged;
  - helpers used;
  - no literals;
  - the CSS comes from the tokens and sets no size;
  - three cards;
  - the Info buttons on two rows;
  - the theme images;
  - scope;
  - registration.
- **Full unit suite:** only the two known items remain:
  - `test_patch_series_complete` lists the new patch, by design, because phase 15 adds the series lines;
  - `test_pdf_open.test_the_hold_refuses_termination` errors; it is unrelated to this phase.
- **Spacing lint:** the 9 nav-pair findings at 0 px in `hstbackstage.ui` are now 0 (spacing 4).
- **gla11y:** `gla11y-fresh-tree.sh` reports fatal 0 for every module, also after the Info rows. The spacing lint has 0 findings in `hstbackstage.ui`.
- **Fuzz:** 0 with RC=0 and RC=1.

## Runtime checks
- **Windows (HST5, v5 MSI `q261120-173340-68f8`):**
  - rc/1.0.3's `check-backstage-print-fits.py` at 125 % for widths 1024, 1042 and 1366, in Writer and Sheets: 36 PASS, 0 FAIL. Print, Cancel and Back sit inside the panel, the printer status fits, and Back closes the panel.
  - `check-backstage-print-close.py` (Esc, Ctrl+W, the close button, Quit): 0 FAIL.
  - `check-backstage-print.py`: 0 FAIL.
  - Scaling was restored to 100 % (logged).
- **Linux (Xvfb :149, GTK).** Every launch went through `no-hst-telemetry.sh` from 20:15. The earlier shot and check runs were not wrapped; I reported this to S0.
  - `check-backstage-print-margins.py`: 21 PASS, 0 FAIL.
  - `check-backstage-print.py`: 4 PASS, 0 FAIL.
  - rc's `check-backstage-print-close-linux.py`: 24 PASS, 0 FAIL.
  - `check-backstage-flows.py`, light and dark: 36 PASS each. This includes the new pill check and the left-column hover. One FAIL remains in each: "the classic menu bar has the File menu". This is an AT-SPI timing read 3 s after the mode switch. The menu bar does show "Tệp tin", and Alt+T opens it (both PASS, and the screenshot `checks-v7i/flows-light/menu-tap-tin.png` shows it). The p01 package passed this check once, so this is a flake to watch rather than a proven regression.
  - `check-backstage.py` on v7i: 83 PASS and 13 FAIL. The p01 baseline is 123 PASS and 0 FAIL.
    - **All 13 FAILs were the check's own expectations, not product bugs: 123/123 PASS with the updated check (below).**
    - **9 of the FAILs come from rc/1.0.3's `hst-backstage-panel-beside-banner.patch`, not from this phase.** In all three apps: "the document stays visible beside the panel", "a click outside closes the panel", and "Alt+F opens the panel". The panel now spans the window's width, so there is no document beside it and no outside to click (the logs show panel (12, 185, 1787, 792) against document (26, 211, 1708, 746)), and Alt+F then toggles from the wrong state. This is exactly what rc's patch is meant to do, so rc/1.0.3's `check-backstage.py` needs updating for it.
    - **Cause of the 4 Slides FAILs, proven:**
      - The check clicks "outside" at the panel's right + 120 px. With the full-width panel, that is x = 12 + 1774 + 120 = 1906, outside the 1806 px office window. The click lands on the bare Xvfb root, so the panel stays open.
      - "Alt+F opens" then starts from the wrong state. In Writer and Sheets, Alt+F closes the panel and the keyboard block is skipped. In Slides, focus stays in the page, so Down, Enter and Alt+F run against the wrong focus, and the follow-up page loop hits the KeyError.
    - **Updated check:** branch `test/backstage-full-width-panel` @342474a9 (from rc/1.0.3 b1b94421, pushed).
      - `backstage_guardrails.py` expects the panel to take the window's width below the document tab strip. The old "document beside the panel" check is kept for windows without the strip.
      - The outside click lands on the empty right end of the tab strip.
      - On the v8i package (Xvfb, wrapped) it gives 123 PASS, 0 FAIL. Every Slides keyboard step passes, which proves the cause above.
- **Opening time** (median reopen of the File panel, ms, Linux Xvfb with AT-SPI, wrapped):

  | | Writer | Sheets | Slides |
  |---|---|---|---|
  | before (p01) | 76 | 59 | 91 |
  | after (v7i) | 90 | 65 | 85 |

  Single opens spread from 45 to 194 ms, so this does not prove the ±2 % target on HST1 either way. I did not run a Windows timing on HST1.

## Shots
- Before (the p01 packages) and after, for Writer and Sheets (every page) and Slides (Home and Print):
  - light/dark × 100/125 %, Linux and Windows;
  - plus the Print page at 1042 px.
- They are in `/data/hst-agents/coat-p03/review/{linux,windows}`: 76 before and 76 after on each platform, all from the final v8i packages (phase 08 icons, Info rows). There is one side-by-side PNG per view in `review/pairs/` (152).
- The overview is `reports/phase-03-backstage-before-after.png`.
- The "before" packages are p01 builds, which lack rc/1.0.3's Print-panel fix. The Print-page difference at 1042 px/125 % therefore comes from rc's patch, not from this phase.
- Linux print1042: Xvfb did not always resize to 1042, so that label is unreliable on Linux. The Windows shots are exact.
- In the Linux "before" shots the GTK column is blank. This is the pre-existing tier-1 bug: the coat's `button { background-image: none }` hides `set_custom_button` images. The coat fixes it here by drawing the items as button images.

## Deviations and decisions
1. **Print panel cut at 125 %/1042 px:** I did not change the layout. S0 confirmed that phase 15 integrates onto rc/1.0.3. rc/1.0.3's `hst-backstage-panel-beside-banner.patch` already fixes it (panel at full width below the tab strip), and the fits check above passes with this phase's wider column. Wrapping the panel in a scroll window would break the vertical squeeze, because `VclViewport` gives its child max(req, alloc). Phase 03 therefore needs rc/1.0.3 merged into the coat line.
2. **File-list row hover with `radius::Row`:** not done. The recent and pinned lists are `weld::TreeView`s, whose hover is drawn by vcl's treelist and GTK. That code is outside this phase's files, so it belongs to a shared tree-view coat item.
3. **Fallback geometry:** the 4 px nav spacing and the 12 px border of the three cards are `.ui` properties, so they also apply with the coat off (Codex P2). S0 decided to keep this, with no lint exception. The colours of the earlier look are unchanged.
4. **Cards on VCL (Windows):** these are rectangular `aCard` blocks. Rounded corners and the border ring are GTK CSS only, because `set_background` on a VCL container is a flat wallpaper. On VCL the `.ui` style class only raises a SAL_WARN.
5. **GTK nav:** the items are button images (`set_image`) with the label emptied. The fragment `css/backstage.cxx` makes the column's buttons transparent, with no frame or outline. The theme's padding stays (the global coat test forbids size properties) and is counted when the column fits its height.
6. **Focus ring:** it follows real widget focus, so after a mouse or accessibility action the first item can show it.
7. **Dark template pages:** these are `aFrameSurface`/`aCard` paper instead of white, so the earlier white page in dark mode is gone.
8. **Ownership:** `sfx2/Library_sfx.mk` and `sfx2/Module_sfx2.mk` each gained one line, needed to build the new source file and register the test. Both are in-module registration files that no other phase owns.

9. **Info page buttons:** fixed (S0). The buttons now sit on two rows:
   - row 1: Thuộc tính, Chữ ký số, Thiết lập USB Token, Phiên bản trước;
   - row 2: Tài liệu chưa lưu, Cập nhật HST Office and its note.

   The ids, labels, accessible names and Tab order are unchanged. On Windows (v8i, 1040 px window), every label shows in full at 100 % and at 125 % (`review/windows/writer-info-after-*-{100,125}.png`). The other pages (New, Save As, Export, Print at 1042 px) also show no cut label at 125 %.
10. **Banner looks garbled in `writer-print1042-after-dark-125`:** this is the banner's crossfade, captured mid-transition, not a paint bug in the coat.
   - The banner has a fade timer (`maFadeTimer`/`FadeHdl` in `hst-ribbon-banner.patch`).
   - The phase 01 "before" shot of the same view shows the same doubled "Zalo Mini App" text. That build has no backstage coat, and this phase does not paint the banner.
   - The v8i 125 % Print shot catches the fade again, with the "Zalo Mini App" texts overlapping.
11. **Print button text on GTK:** the "In" button's label is invisible, white on a missing accent fill. The p01 shots show the same, so this is a tier-1 GTK `suggested-action` issue rather than this phase.

## Follow-ups
- The tier-1 controls agent takes the row hover and the GTK "In" button text (S0).
- A tree-view row hover with `radius::Row`, shared with the other lists.
- Rounded cards on VCL, either by drawing them with `DrawCard` in a custom container, or through a vcl hook.
- Opening time on HST1, if the ±2 % target needs a Windows figure.

## Unresolved questions
None. S0 answered all three (20/11):
- the Info rows go into this patch;
- phase 15 integrates onto rc/1.0.3, so depending on its Print patch is fine;
- the 4 px nav spacing stays with the coat off too, with no lint exception.
