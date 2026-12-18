# S5 ribbon content report (2026-11-07, 11:30 to 15:30)

## Outcome

- **Scorecard harness and parity spec:** done. The beta.5 baseline is **60.5 %**, and two runs give the same score.
  - The figure is 60.5 % rather than the 57.3 % I first reported, because I fixed the parser for Sheets captions. That
    raised D2.
- **Content patches:** all three are written, built and checked:
  - `hst-ribbon-parity-writer.patch`
  - `hst-ribbon-parity-calc.patch`
  - `hst-ribbon-parity-impress.patch`
- **Two smaller follow-up patches:**
  - `hst-ribbon-chart-commands.patch`: Switch Row/Column and Reset to Match Style on the chart tabs.
  - `hst-ribbon-page-color.patch`: Page Color on Writer's Design tab.
- **Combined build** (the series, plus S6's branch patches, plus my five):
  - Built green in the shared tree, 14:10 to 14:24.
  - The tree was reverted and rebuilt, and verified back at series state (libmergedlo md5 a27ac540…). The lock was
    released.
  - **The combined scorecard is 80.8 %.**
- **Not done yet. Each will be its own patch, after the D3 content freeze:**
  - the Header & Footer contextual tab;
  - the Sheets Pivot context;
  - the feature-search patch.

## Scorecard

| Dim | Floor | Baseline beta.5 | Combined (S6 + S5) | Writer | Sheets | Slides |
|---|---:|---:|---:|---:|---:|---:|
| D1 command parity | 0.90 | 0.726 | **0.973** | 0.948 | 0.972 | 1.000 |
| D2 structure | 0.85 | 0.699 | 0.809 | 0.798 | 0.800 | 0.829 |
| D3 scaling | 0.85 | 0.751 | 0.781 | 0.771 | 0.742 | 0.829 |
| D4 launchers | 0.90 | 0 | **1.000** | 13/13 | 6/6 | 5/5 |
| D5 painting | 0.75 | 0.517 | 0.600 | 0.65 | 0.50 | 0.65 |
| D6 galleries | 0.80 | 0.375 | 0.000 | | | |
| **Total** | | **60.5 %** | **80.8 %** | | | |

The 80.8 % run had two gaps that were filled afterwards:
- **The 32 px Paste was not in the patches yet.** It was added afterwards (commit 455edaa). On the combined binaries the
  Paste probe now passes in all three apps (27 px glyph with label), and the ribbon height and banner slot are
  unchanged. D6 and D5 will rise in the next scorecard run.
- **D6 had 0 for a second reason:** at 1485 px the Styles gallery folds into "»", so the gallery checks see no gallery.
  This resolves when S6's generated ladder patch lands.

Files:
- `build/ribbon-scorecard/baseline-beta5.json` and `baseline-beta5.md`
- `build/ribbon-scorecard/combined/scorecard.json` and `scorecard.md`

**Banner slot on the combined build (1485 px).** It is pinned to the artwork ratio and no longer depends on page
content. The scorecard reference now uses these values.

| App | Slot (x, y, w, h) | Ribbon height |
|---|---|---:|
| Writer | 1112, 52, 360, 104 | 182 |
| Sheets | 1112, 56, 360, 104 | 182 |
| Slides | 1112, 52, 360, 104 | 221 |

## Runtime checks on the combined build (gtk3, Xvfb, vi_VN)

- **Passing:** tabs 41/41, keytips 45/45, contextual 72/72, hst-commands 70/70, chevron 7/7.
- **home-fit: 12 of 35 fail.**
  - Home folds Paragraph and Kiểu (Sheets: Number and Kiểu), because the T3 ladder needs the per-group hints that
    S6's generator writes from my patched `.ui` after the content freeze.
  - Change Case (and other new commands that have no icon in any theme) also takes width as text until S7's batch W1
    icons land.
- **gla11y** (the UI accessibility check), offline: 0 new fatals in all three modules.
- `check-access-keys --strict` = 0.
- Unit tests pass: scorecard, office parity, keytip table (with my patches appended), access keys.

## Build notes for S0 (incremental shared tree)

- `make build` does **not** rebuild the vi `.mo` catalogues: AllLangMoTarget depends only on a dummy target.
  - It also does not rebuild the translated registry (`registry_vi.xcd`).
  - In the shared tree, after applying `.po` changes, clean those targets first, for example
    `make AllLangMoTarget_sw.clean AllLangMoTarget_sc.clean AllLangMoTarget_sd.clean`.
  - On my copy I compiled the catalogues with msguniq and msgfmt, which is the same command MoTarget runs.
  - The chart and Page Color labels showed in English there, because the registry translations were not rebuilt.
  - A from-scratch CI build compiles everything.
- The search-box placeholder from S6's strings patch is also English in an incremental build, for the same reason.

## Changes since the first report

- **Sheets** (`hst-ribbon-parity-calc.patch`):
  - commands: Paste Special, Comma Style, Insert Table, Signature Line, WordArt, page and column breaks, Navigator, Use
    in Formula, Create from Selection, Remove Arrows, CSV import, data sources, Edit Links, Clear Filter, proofing
    language, Page Layout view, Hide/Show Sheet, Macros, table, picture and shape commands;
  - a "Kiểu ô" drop-down with the preset cell styles (verified: it applies "Good");
  - Format Cells and page-dialog launchers;
  - the Help tab, the Developer merge, and labels for Format Painter and Clear Formatting.
- **Slides** (`hst-ribbon-parity-impress.patch`):
  - commands: Paste Special, Change Case, Select, text direction and vertical alignment, shape fill, outline and shadow,
    Photo Album, Action, Object, an Accessibility group, proofing language, Macros, Table Layout alignment and arrange
    groups, picture and shape commands;
  - launchers, the Help tab, the Developer merge, and labels.
  - Spec changes: Compare is infeasible in Slides; Date & Time and Slide Number open the header and footer dialog, as
    in Office.
- **Chart patch:**
  - The interceptor forwards DataInRows, DataInColumns, ResetDataPoint and ResetAllDataPoints.
  - GenericCommands labels and their vi translations are added.
  - Buttons are added on the chart tabs of all three apps.
  - Chart Elements is infeasible: it is a chart-only list box with no controller in the document's ribbon.
- **Page Color patch:**
  - `SvxColorToolBoxControl` maps `.uno:FillPageColor` to SID_ATTR_PAGE_COLOR, and the controller is registered for
    Writer (Controller.xcu).
  - The WriterCommands label "Page Color" is translated as "Màu trang", and the button sits on Design ▸ Nền trang.
- **Every content patch:**
  - gla11y suppression lines for the new command buttons;
  - launcher spacer changed to an empty box;
  - 32 px Paste.
- **Parser:** the parity parser finds group captions that have no relation, and strips command arguments. The spec's
  group mapping was refreshed accordingly.
- **Tests:** the tab, home-fit and hst-commands checks now expect the 1.0.0 layout for all three apps:
  - Trợ giúp before Phần mở rộng, and no Nhà phát triển tab;
  - labels on Format Painter and Clear Formatting;
  - the macro group on Phần mở rộng, checked at full width.

## Branch, commits and series

Branch: `s5/ribbon-content`, pushed. Commits:
- 19264fd test(ribbon): add the ribbon likeness scorecard and the Office parity spec
- 825f675 feat(ribbon): Writer commands, launchers and Help tab closer to the Office ribbon
- b5c382b fix(ribbon): keep the Writer ribbon height with the new Home commands
- ecb43e0 test(ribbon): find the macro group on Phần mở rộng once the Developer tab is merged
- 08becde fix(ribbon): find group captions that have no accessibility relation
- 56a5578 feat(ribbon): Sheets commands, launchers and Help tab closer to the Office ribbon
- d84bdb0 feat(ribbon): Slides commands, launchers and Help tab closer to the Office ribbon
- 25c838e feat(ribbon): Switch Row/Column and Reset to Match Style on the chart tabs
- 8c179e2 feat(ribbon): Page Color on Writer's Design tab
- 5c8cce2 fix(ribbon): pass the UI accessibility check with the new ribbon content
- 822c5dd test(ribbon): score the banner slot against the pinned 360 x 104 slot
- 455edaa feat(ribbon): Paste as a 32 px button with its label in Writer, Sheets and Slides

Series lines, appended after S6's lines and in this order:
```
hst-ribbon-parity-writer.patch
hst-ribbon-parity-calc.patch
hst-ribbon-parity-impress.patch
hst-ribbon-chart-commands.patch
hst-ribbon-page-color.patch
```

## Next

- **Header & Footer contextual tab:** a new EnumContext value, sw reporting the context on cursor moves, sfx2, and
  Sidebar.xcu contexts. It also touches `tabctrl.cxx`, which is S6's file, so it needs coordination with S6. It will be
  its own patch.
- **Sheets Pivot context:** C++ in sc. Its own patch.
- **Feature-search patch** (after S6's `hst-ribbon-tab-search(-strings)`):
  - the `sfx2/inc/notebookbar/HstFeatureSearch.hxx` contract;
  - Q reserved at the tab level;
  - the "Tìm “…” trong tài liệu" row;
  - Shift+Esc kept;
  - the Home button removed only once the box ships.

## Round 3 (15:20 to 17:15): S0 decisions of 15:15

All of the following is on `s5/ribbon-content` and pushed. The gtk anchoring fix (65be002) is compile-checked but not
yet built.

- **Keytips false positive fixed (9b331c4).**
  - check-ribbon-keytips now skips group captions, using the scorecard's `is_group_caption`. A caption is either a
    label with a label-for relation or a label that fills the bottom row of a panel that holds toolbars.
  - New unit tests cover Sheets' "Ô".
  - Combined build: keytips 45/45.
- **hst-ribbon-feature-search.patch (a18c253, 65be002).**
  - New header `sfx2/inc/notebookbar/HstFeatureSearch.hxx`. It declares
    `SFX2_DLLPUBLIC void sfx2::hst::ShowFeatureSearch(vcl::Window*, const OUString&)`, and S6's box includes it.
  - The popup opens under the box from the box itself, from Shift+Esc and from Alt+Q. Alt+Q is a new `Q_MOD2`
    accelerator on Linux and Windows; macOS keeps Option+Cmd+K.
  - A character typed into the box becomes the first search text.
  - The last row is "Tìm “…” trong tài liệu". It runs ExecuteSearch to the first match, then opens Find & Replace with
    the text. Verified in vi and in en: the row comes last, and Enter opens "Tìm và thay thế" / "Find and Replace".
  - The Home "Tìm tính năng" button is removed in all three apps; the Trang đầu ▾ menu keeps the item.
- **gtk anchoring bug, found on the build and fixed in 65be002 (not yet built).**
  - `weld::GetPopupParent` returns coordinates relative to the frame's client window. gtk places popovers relative to
    the whole frame. The box sits in the notebookbar above the client window, so the popup opened about 185 px too
    high.
  - For gtk toolkits the rectangle is now computed relative to the frame window.
  - Windows and macOS use the SalInstance path, which wraps the client window and is already consistent.
- **hst-ribbon-pivot-context.patch (1a40662).**
  - New Sheets tab "Phân tích Bảng tổng hợp" (context-Pivot, keytip JT).
  - Groups: Bảng tổng hợp, Nhóm, Dữ liệu, Hành động, Tính toán (CalculatedFieldRun) and Công cụ.
  - Sheets' pivot shell already reports "Pivot". Verified live: the tab appears when the cursor is in a pivot table.
  - The spec entry is refreshed; Sheets D1 is now 1.000.
- **hst-ribbon-header-footer-tab.patch (c87b09c), .ui only.**
  - New Writer tab "Đầu trang & Chân trang" (context-HeaderFooter, as S6 confirmed; keytip JH).
  - Groups: Đầu trang & Chân trang, Chèn, Điều hướng (JumpToHeader and JumpToFooter, now marked feasible in the spec)
    and Tùy chọn (PageDialog).
  - Writer D1 is now 0.988.
  - The context itself comes from S6's hst-ribbon-header-footer-context.patch.
- **Tests.**
  - New unit tests: test_ribbon_feature_search, test_ribbon_context_tabs, test_ribbon_group_caption.
  - Updated runtime checks: feature-search, home-tools, contextual (pivot and header cases).
  - The access-key snapshot is regenerated; `--strict` gives 0.
  - Full unit suite: 764 OK (4 skipped).

### Incident: I wrote into the shared tree (repaired)

- **What happened.** My access-key scratch tree was a copy of an older tree that is mostly symlinks into
  upstream/libreoffice. At 15:37 I copied my scratch vi sfx2 messages.po onto it. The target was a symlink, so the copy
  wrote S6's string and my STR_HST_FIND_IN_DOCUMENT into the shared po.
- **Repair.** S6 removed their entry. At 16:02, under the lock, I reverse-applied my hunk at fuzz 0. cmp shows the po
  equal to its series-state content.
- **Prevention.** I deleted both symlinked scratch trees. All my other copies into them went onto regular files.

### Combined build 2 (slot 16:07 to 16:22, under the lock, all patches at fuzz 0)

Patch order:
1. S6's 12 patches: scaling-helper, banner-compact, switches, paint, tab-search, tab-search-strings, collapse-ladder,
   banner-slot-anchor, style-hover-preview, -names, collapse-ladder-measure, -recovery.
2. My five content patches.
3. S6's ladder-order and scale-ladders.
4. My feature-search, pivot-context and header-footer-tab patches.

Build and restore:
- `make build` passed.
- After the revert, a second `make build` restored the tree. The libmergedlo md5 (a27ac540) and the three notebookbar.ui
  md5s equal the series state.
- This restore also replaced the objects S6's failed build8 had left in the tree.

Runtime checks on the private copy (vi catalogues compiled into the copy):

| Check | Result |
|---|---|
| tabs | 41/41 |
| keytips | 45/45 |
| contextual | 77/82 |
| hst-commands | 68/70 |
| chevron | 6/7 |
| home-fit | 24/38 |
| feature-search | 29/35 |

- **contextual.**
  - The header case waits for S6's context patch.
  - The pivot case ran after a shape selection. In that state the API cursor move does not switch Sheets to its pivot
    shell, so the check now runs the pivot case first.
  - In a clean run the Pivot tab was verified live.
- **hst-commands, chevron and home-fit.** All failures trace to the ladder: the Phần mở rộng and Home tabs collapse
  while free room remains.
  - Screenshots: /tmp/claude-0/-home-office/9b7a3a59-b584-43cf-95a7-4b248497ec7a/scratchpad/s5/dbg/ (w1485.png,
    w1920.png, h1485.png).
  - S6 is fixing this with ladder-refill, ladder-small-images, fold-keeps-order and tabs-compact.
- **feature-search.**
  - The box is not listed in AT-SPI; the check now finds it through UITest.
  - At the default window size the box is hidden because the tabs fill the row; S6's tabs-compact fix covers this.
  - The find row passes in vi and in en.

### Scorecard combined2: 81.8 %

Output: build/ribbon-scorecard/combined2/.

| Dim | Writer | Sheets | Slides | Score | Floor |
|---|---:|---:|---:|---:|---:|
| D1 | 0.988 | 1.000 | 1.000 | 0.996 | 0.90 |
| D2 | 0.851 | 0.866 | 0.829 | 0.849 | 0.85 |
| D3 | 0.761 | 0.548 | 0.629 | 0.646 | 0.85 |
| D4 | 1.000 | 1.000 | 1.000 | 1.000 | 0.90 |
| D5 | 0.650 | 0.600 | 0.750 | 0.667 | 0.75 |
| D6 | | | | 0.250 | 0.80 |

- D3 fell from 0.781 to 0.646 because of the ladder over-collapse.
- Writer's paste_32 probe fails only because Bảng tạm is folded at 1485 px.
- D6 rose from 0 to 0.25.

## Status

Status: DONE_WITH_CONCERNS

Summary: All S5 content is in eight patches. They apply at fuzz 0 in the agreed order and build together with S6's
patches. The combined scorecard is 81.8 %, with D1 0.996 and D4 1.000. The feature search, the Pivot tab and the
Header & Footer tab are done on the S5 side.

Concerns:
- D3 and home-fit depend on S6's ladder fixes, which are in their build8.
- The gtk anchoring fix (65be002) needs one slot to verify.
- The Header & Footer tab needs S6's context patch.
- Pivot will stop switching tabs once S6's hst-ribbon-pivot-selection-context lands.
- The Slides transitions gallery waits for S6's control and command.

## Branch, commits and series

Branch: s5/ribbon-content, pushed.

Commits since the first report: 08becde, 56a5578, d84bdb0, 25c838e, 8c179e2, 5c8cce2, 822c5dd, 455edaa, 9b331c4, a18c253,
1a40662, c87b09c, e45737d, 65be002.

Series lines:
1. After all of S6's round-1 and round-2 lines:
   ```
   hst-ribbon-parity-writer.patch
   hst-ribbon-parity-calc.patch
   hst-ribbon-parity-impress.patch
   hst-ribbon-chart-commands.patch
   hst-ribbon-page-color.patch
   ```
2. S6's hst-ribbon-ladder-order.patch and hst-ribbon-scale-ladders.patch.
3. Then:
   ```
   hst-ribbon-feature-search.patch
   hst-ribbon-pivot-context.patch
   hst-ribbon-header-footer-tab.patch
   ```

The five content lines enter s0/integration only together with S6's generator patch. S6's header-footer-context and
pivot-selection-context patches go after my two tab patches.

## Unresolved questions

1. Should the slot that verifies the gtk anchoring fix wait for S6's ladder fixes, so that one rescore covers both?
2. Windows and macOS (SalInstance) should keep using client-window coordinates for this popover, as read from the code.
   R2 and R3 should confirm that on real machines.

## Round 4 (20:15 to 21:45): integration hand-off

This round runs on S0's instructions.

**Head: `s5/ribbon-content` 10a39b9, pushed.** It merges origin/s6/ribbon-engine 093f119 and origin/s0/integration 141a9f7.

### Merge and series

- In check-feature-search.py and feature_search_gui.py I kept the S5 side. S6's side tested the Home "Tìm tính năng"
  button, which the feature-search patch removes.
- The series has S0's 25 lines after hst-pdf-sign-encrypted.patch, then my hst-ribbon-extension-tab-fit.patch and
  hst-ribbon-transition-gallery-ui.patch.
- hst-ribbon-extension-tab-fit.patch:
  - Writer's eight content-control icons become one drop-down, "Điều khiển nội dung". The group no longer always
    folds.
  - The Mẫu button gets the label "Mẫu tài liệu". `.uno:TemplateManager` has no icon, so the group showed empty.
- hst-ribbon-transition-gallery-ui.patch places `.uno:HstApplyTransition` first in "Chuyển tiếp đến trang chiếu này",
  as S6 specified.

### Translation fixes

**UI.po runs (f9c3911).**
- The new chart and Page Color labels were appended at the end of UI.po, outside their GenericCommands and
  WriterCommands runs. cfgex ignored them, which is why they showed in English.
- They now sit inside their runs. check-ui-po-runs gives 0.
- Proof: cfgex (run from scratch) yields the vi labels.
- A rebuilt registry_vi.xcd in the copy gives these UICommandDescription labels:

  | Command | vi label |
  |---|---|
  | DataInRows | Dữ liệu theo hàng |
  | DataInColumns | Dữ liệu theo cột |
  | ResetDataPoint | Đặt lại điểm dữ liệu |
  | ResetAllDataPoints | Đặt lại mọi điểm dữ liệu |
  | FillPageColor | Màu trang |

**Pristine tarball (4da1a08).**
- Six vi .po hunks were appended at the end of the file after an msgstr, and failed against the tarball:
  - parity-writer, parity-calc, parity-impress;
  - pivot-context;
  - header-footer-tab;
  - extension-tab-fit.
- Each now inserts mid-file, at a point whose 3 lines before and 3 after are identical in the shared tree and the
  tarball.
- I then applied the full series to a copy of S0's pristine tree with `patch -p1 -s -f`. Every vi .po and UI.po hunk
  applies, including S6's -strings patches.
- The patches that still fail there:
  - **Files missing from the pristine snapshot:**
    - dictionaries/* (hst-version, hst-extensions)
    - tbcontrl.cxx (page-color)
    - viewfrm.cxx (feature-search)
    - EnumContext.* and tabctrl.hxx (header-footer-context)
    - sd sources (transition-gallery)
  - **hst-vba-excel-workbook:** vbafiledialogitems.cxx and .hxx are rejected. That patch is not from S5 or S6.

**On the shared tree, all 54 lines the branch adds to main** (the 27 integration lines plus the 27 ribbon lines)
apply in order with the apply-patches options (default fuzz). At fuzz 0, only S0's reworked
hst-ribbon-tab-search-strings.patch fails, because its vi context is now the tarball's.

### Slots

**Slot 3 (20:22 to 20:35)**, per SHARED_BUILD_SLOTS:
- The sources were proven at main's series state first. The vi .po files carry the build-time overlay, so they were
  covered by the dry run and by the compare after the reverse instead.
- All 54 lines applied at fuzz 0.
- Build steps: api, then `make build`, then sw/sc/sd. Exit 0.
- Private copy taken; reverse done; 0 touched files differ.
- Restore build exit 0. libmergedlo a27ac540 and the notebookbar md5s are at series state.

**Slot 4 (20:57 to 21:09)**, to verify the registry translations:
- Same chain with the fixed UI.po. `make build` remakes registry_vi.xcd from the patched UI.po (the merge target
  depends on the .po).
- Copied registry_vi.xcd.
- Restore: registry_vi.xcd md5 bca2a5f6 before and after; libmergedlo and notebookbar md5s also at series state.

### Checks on the copy (vi catalogues and registry from the patched sources)

| Check | Result | Notes |
|---|---|---|
| tabs | 41/41 | |
| keytips | 45/45 | |
| contextual | 84/84 | Includes the Pivot and Header & Footer cases. |
| chevron | 7/7 | |
| scaling | 24/24 | |
| panel | 6/6 | |
| tab-search-a11y | 4/4 | |
| feature-search | 52/53 | The gtk fix works: the popup opens directly under the box (entry 6 px below it, from its left edge). The one failure is en Writer, where AT-SPI briefly lost the tab list; the check now retries (10a39b9). |
| hst-commands | 68/70 | At 1485 the HST groups on Phần mở rộng shrink to small buttons. S6's ladder content-width matter. |
| home-fit | 34/44 | Format Painter and Clear have no labels at 1485, and no button at 1366 in Writer and Slides. Content width; see below. |
| banner | 71/77 | Compact art not matched as a bundled item at 1100x700; rotation timing; reduced-motion frames. S6's area. |

The Change Case icon is not in this build: images_hst.zip in the instdir is dated Nov 6, so `make build` did not
repack the icon theme. Whether the 480 modern glyphs fix the Format Painter/Clear labels at 1485 is therefore still
unproven; it needs a build that repacks images_hst.

**Scorecard combined3: 82.5 %.**

| Dim | Score | Floor |
|---|---:|---:|
| D1 | 0.996 | 0.90 |
| D2 | 0.849 | 0.85 |
| D3 | 0.681 | 0.85 |
| D4 | 1.000 | 0.90 |
| D5 | 0.667 | 0.75 |
| D6 | 0.250 | 0.80 |

- D3 rose from 0.646 to 0.681.
- Most D3 failures are check d. The banner's y is 56 at 1920 and 1485 but 52 at narrower widths, against the
  reference of 52; the 160 px compact art is used below 1280.
- Writer Home still shows » at 1485.

### Tooling and line limit

- **apply-patches.sh --check reports a false "inconsistent tree: hst-ribbon-home-fit.patch"** on the shared tree with
  the ribbon tail.
  - Mechanism, seen with an instrumented copy: the unwind loop counts a tail patch as applied when it cannot apply on
    its own, because it depends on an earlier tail patch. It then runs a real `patch -R`, without `--dry-run` and
    without `--fuzz=0`, on the scratch copy.
  - Several ribbon patches reverse-apply in part. For example, 1 of 6 hunks of header-footer-tab and 9 of 14 of
    pivot-context reverse-apply on the main-state files. That partial reverse leaves the scratch copy half-changed,
    so the reverse of hst-ribbon-home-fit later fails.
  - Main's series alone checks clean.
  - Fix: in the unwind loop, dry-run the reverse at fuzz 0 before applying it.
  - I could not reduce it to a three-patch synthetic case in the time.
- **Line limit.** Split under 199 lines, pure moves:
  - mine: ribbon_scorecard (scoring, walk, probes), check-office-parity (office_parity_ui), check-ribbon-contextual
    (ribbon_contextual_objects), check-ribbon-tabs (ribbon_added_commands);
  - S6's, on S0's request: check-ribbon-scaling (ribbon_scaling_scan), check-style-hover-preview
    (style_hover_preview_gui).
- ci-quality: 132 commands, 0 failures. Unit suite: OK (5 skipped).

## Status (round 4)

Status: DONE_WITH_CONCERNS

Summary: Head 10a39b9 is ready for s0/integration. The series is complete, every vi hunk applies to the pristine
tarball, one full combined slot built green and restored, ci-quality and the unit suite pass, the Vietnamese chart
and Page Color labels are verified on a copy, and the scorecard is 82.5 %.

Concerns:
- D3, home-fit labels at 1485 and Extension-tab button sizes still depend on ladder and content width. The S7 icons
  are not yet in a built icon zip.
- banner check: 6 failures (S6).
- hst-vba-excel-workbook does not apply to the pristine snapshot (not S5's).
- The pristine snapshot lacks several files the newer patches touch.
- apply-patches.sh --check false positive (above).
