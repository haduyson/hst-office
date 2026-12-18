# S6 ribbon engine and look: report (D0, 2026-11-07)

Branch `s6/ribbon-engine` (worktree `/home/wt-s6-engine`), based on `origin/main` f2e6cbd. Nothing published,
nothing merged to `main`, `series` untouched, no committed patch changed (`git diff --name-status origin/main --
patches/libreoffice` shows only `A` lines).

## Done

1. **Pure ladder helper** `vcl/inc/HstRibbonScaling.hxx` (new patch `hst-ribbon-scaling-helper.patch`, header only,
   no LibreOffice types) and `tests/unit/test_ribbon_scaling.py`: monotonic sweep 2000..-10 px, exact boundary,
   skipped steps (unknown group/state, growing, non-shrinking), overflow into "»" with the pinned right block, empty
   ladder (default right-to-left, one state at a time), no groups, unmeasured groups, determinism.
2. **Compact banner, data layer** (files granted by S0): optional `imageCompact` {1x,2x,3x} in the v1 manifest
   (c-prefixed keys rejected in the manifest; `c1x..c3x` are internal cache keys only), exact 160x104·n art,
   cache/store/snapshot/feed carry it, `Compact` argument in `banner_uno`, per-mode fallback (online, cache,
   installed defaults; never a crop). Test feed: `HST_BANNER_TEST_URL` (plain HTTP to 127.0.0.1 only) and
   `HST_BANNER_TEST_KEY`, honoured only with the `update_test_mode` package stamp; separate test cache. A release
   package ignores both (unit test builds the real `release_json()`). Live run against the hstsystem feed on
   127.0.0.1:8032 with the test key: 6 items, compact rotation of 3, 320x208 art at 2x, click URLs on 127.0.0.1.
3. **Banner art**: removed the one-sided 3 px accent strip (`template.html` `.card::before`; it was in the art, not
   the client), re-rendered 21 PNGs, added 21 compact PNGs (7 items x 3 scales, logo + name + owner line),
   made `render-banners.py --check` deterministic (the CTA arrow fell back to a system font that rasterised
   differently per run; now an inline SVG). Review set: `/tmp/claude-0/-home-office/9b7a3a59-b584-43cf-95a7-4b248497ec7a/scratchpad/s6-banners/`.
4. **Release-gate self-test** (`scripts/check-extensions.py --self-test`, "invalid banner key"): stale fixture, not
   a gap. Probed: identity and short keys rejected by default and `--require-banner-key`; empty key rejected by
   `--require-banner-key`. Fixture now replaces any key; a case that does not change the package now fails loudly.
5. **Compact banner, client** (`hst-ribbon-banner-compact.patch`): `modeFor()` Wide (>= 1280 logical px) /
   Compact / Hidden (one-row ribbons), slot keeps the exact art ratio and is centred (also fixes the 360x125
   backlog slot), compact requests to the service and the installed defaults, hide + re-ask after 10 min when
   no compact art exists anywhere. `tests/unit/test_ribbon_banner_compact.py`; `check-ribbon-banner.py` now
   expects the compact banner at 1100x700.
6. **Rollback switches** (`hst-ribbon-switches.patch`): new `org.openoffice.Office.HSTRibbon` with
   CollapseLadder, OwnerDraw, StyleHoverPreview, SlidesEffectGalleries, all true (owner: everything ships on).
   The plan's path `org.openoffice.Office.UI/Notebookbar/Hst` does not exist; this follows HSTUpdate/HSTPdfViewer.
7. **Owner-draw painting of buttons and tabs** (`hst-ribbon-paint.patch`): palette from PROPOSAL.md tokens
   (light/dark), high contrast stays native, notebookbar-scoped. No change to the public `toolbox.hxx`/
   `tabctrl.hxx` (avoids rebuilding every includer): a per-toolbox flag in private `ImplToolBoxPrivateData`,
   `NotebookbarToolBox` opts in, notebookbar tabs detected by type. Checked buttons have an even 1 px border.
   `tests/unit/test_ribbon_paint_palette.py` checks contrast (WCAG 1.4.11/1.4.3) and state strength.
8. **Tab-row feature search box** (owner decision 12:17; `hst-ribbon-tab-search.patch` +
   `hst-ribbon-tab-search-strings.patch`): after the last tab, fills to the menu button, >= ~200 px, then shrinks,
   then a magnifier; even 1 px border; calls S5's `sfx2::hst::ShowFeatureSearch()` when
   `<notebookbar/HstFeatureSearch.hxx>` exists, else `.uno:CommandPopup`; placeholder from `STR_HST_TAB_SEARCH`
   with the vi `.po` entry at the end of the file.

(Results, series lines, tests, spikes and risks follow below.)

## Builds (shared tree, under `flock lo-make.lock`, as hstbuild)
- 12:15 slot: apply, then module builds. Found that the tree uses `MERGELIBS=TRUE`: `vcl.build`/`sfx2.build` alone
  do not relink `libmergedlo.so`, so instdir is not updated. Nothing of S6 stayed in the shared tree.
- 12:16-12:22: compact banner + switches + paint, `officecfg.build vcl.build sfx2.build Library_merged`, private
  hard-linked instdir copy, revert, restore build. Restore verified (no S6 strings in the shared `libmergedlo.so`).
- 12:34 slot: failed on an invalid make target (`AllLangMoTarget_sfx2`), reverted, restore verified.
- 12:41-12:47: all five native patches built, copy taken, reverted, restored, verified (series state proven by
  reverse-applying every series patch that touches the files at fuzz 0).
- Each slot dry-runs the whole chain on a scratch copy of the verified base before touching the tree.

## Runtime evidence (private instdir copies, own Xvfb :186/:187, stopped afterwards)
- `check-ribbon-banner.py` (updated for compact mode): 94/94 for Writer, Sheets and Slides at 1x and 2x, then the
  known Slides close-time abort (libsdlo via atk-bridge); Writer re-run incl. fallback, dark, reduced motion:
  65/65 on the final build.
- `check-ribbon-chevron.py` and `check-ribbon-keytips.py` (all apps): pass with paint + tab search.
- Compact slots at 1100x700, 100 %: Writer and Slides (927, 48, 160x104), Sheets (927, 56, 160x104); wide at
  1485x900: (1112, 56, 360x104) in every app. Ribbon height unchanged wide vs compact (182 / 364 / 442).
- Test feed run (127.0.0.1:8032, test key): clicks and Enter open the test URLs; its compact art is a crop
  (reported to S0).
- Screenshots: `/tmp/claude-0/-home-office/9b7a3a59-b584-43cf-95a7-4b248497ec7a/scratchpad/s6-banners/`
  (compact mode for all apps, 2x, test feed) and `.../s6-banners/engine/` (15 wide/narrow light/dark shots).

## Tests run
- `python3 -m unittest discover -s tests/unit`: 759 tests OK (4 skipped) on the branch head.
- `tests/brand/*.py`: OK. `render-banners.py --check`: OK (three in-process renders byte-identical).
- `check-extensions.py --require-banner-key`: PASS; `--self-test`: 30/30.
- New unit tests: `test_ribbon_scaling.py`, `test_banner_compact_schema.py`, `test_banner_test_mode.py`,
  `test_ribbon_banner_compact.py`, `test_ribbon_paint_palette.py`.

## Spike results
- **Hover live preview (G1, Mon 18:00): design checked against the source; not built yet.** Mechanism: a
  `SwView::PreviewParaStyle()` slot applies the paragraph style to the selection with
  `SetEnableSetModified(false)` (sw's `SetModified()` returns early, verified in DocumentStateManager.cxx:1777),
  `DoUndo(false)` (no undo or redo entries), and `SetRedlineFlags_intern()` without `RedlineFlags::On`; it stores the
  previous style of each paragraph and restores it under the same guards. The preview ends before any key or mouse
  input in the document, on SaveDoc/SaveAsDoc/SaveToDoc events (broadcast in sfxbasemodel.cxx before saving), on
  view change and on dispose. It is refused on read-only documents, in protected sections and in LibreOfficeKit.
  Residual risk: `storeToRecoveryFile` broadcasts nothing; the risk is small because a preview never sets the
  autosave flag, so it only arises if the document was already modified and autorecovery fires during a hover.
  Verdict so far: feasible. Go/no-go needs the build and the four G1 checks (unmodified, undo unchanged, track
  changes, read-only).
- **Slides effect galleries: design checked, not built.** Transition presets come from
  `TransitionPreset::getTransitionPresetList()`. The apply and undo helpers are private to `SlideTransitionPane.cxx`
  (anonymous namespace), so the gallery needs a small sd command (`.uno:HstSlideTransition?Preset=`) that applies
  the preset to the selected slides with undo, plus a ribbon toolbox controller with a ValueSet, like the Styles
  gallery. Animations use `CustomAnimationPresets` (entrance/emphasis lists). Feasible; about 1-2 days per gallery.

## Not done yet (next)
- Collapse engine (`HstRibbonTab`/`HstRibbonGroup`) on the developer fixture; ladder migration waits for S5's content
  freeze (D4 18:00).
- Hover-preview spike code + build (G1), galleries spike code.
- Group separators and captions paint belong to `HstRibbonGroup` (after the engine).

## Series lines (for S0, append in this order after the current last line)
```
hst-ribbon-scaling-helper.patch
hst-ribbon-banner-compact.patch
hst-ribbon-switches.patch
hst-ribbon-paint.patch
hst-ribbon-tab-search.patch
hst-ribbon-tab-search-strings.patch
```
`hst-ribbon-tab-search-strings.patch` goes after S1's patches (vi sfx2 `.po`; its hunk is at the end of the file).

## Risks
- Owner-draw on Windows and macOS has been seen only through Linux gtk3; R2/R3 must look at it. The switch is the
  rollback.
- The 2 px accent bar under the selected tab is a selection marker, not a box border; owner to confirm it is
  acceptable under the "no thick one-sided borders" rule.
- The new vi string needs the full l10n build (`sfx2.build` does not rebuild `sfx.mo`).
- Slides close-time abort (known flake) can cut runtime runs short.
- MERGELIBS: every stream's local slot must relink `Library_merged`, or its runtime checks test stale code.
- The collapse engine and both spikes are the critical path; the build slots are short (about 6 min per native round).

## Round 2 (D0 afternoon, after S0's 13:0x brief)

Owner decisions: per-app vertical centring of the compact slot stays (now one constant, `SLOT_CENTRED`);
the 2 px selected-tab bar is approved.

### 1. Collapse engine: done, checked on Linux
- `hst-ribbon-collapse-ladder.patch`: before anything folds, the groups of a tab shrink one state at a
  time from the right (large → medium: small icons with the label on the right → small: icons only),
  chosen by `HstRibbonScaling.hxx`; only what still does not fit folds into "»". It runs inside the
  existing `PriorityMergedHBox`, so no `.ui` change is needed before the content freeze. Paste keeps
  its size; a folded group opens at full size; per-state widths are cached by group content; behind
  `HSTRibbon/CollapseLadder`.
- `hst-ribbon-collapse-ladder-measure.patch` (found by the runtime check): toolbox style changes did
  not clear VCL's cached preferred size, so every state measured the same and only the fold happened;
  a changed toolbox now queues a resize.
- `tests/runtime/check-ribbon-scaling.py`, 15/15 at 1920/1600/1485/1366/1280/1100/1000/900 px in
  Writer, Sheets and Slides: groups shrink before the first fold; the chevron only when every group on
  the ribbon is at its narrowest (judged per group panel); nothing clipped or under the banner slot;
  monotone; ribbon height constant (182/182/221). First fold: Writer 1000 px, Sheets 1485, Slides 1100.

### 2. Gate G1 hover preview: GO
- `hst-style-hover-preview.patch` (UNO-level in svx, no sw slot): after 300 ms over a gallery style
  the paragraphs of the selection take that style; leaving, clicking, saving, store-to or unload put
  the previous styles back. Both steps run with the undo manager locked, change tracking suspended and
  the modified state frozen (`XModifiable2`). Read-only, non-text and >200-paragraph selections get no
  preview. Behind `HSTRibbon/StyleHoverPreview`.
- Follow-ups found by probes: `hst-style-hover-preview-names.patch` (the gallery lists display names;
  `ParaStyleName` needs the style's own name, so nothing was previewed) and
  `hst-style-hover-preview-recovery.patch` (autorecovery's store announces `OnCopyTo`, not
  `OnSaveTo`).
- `tests/runtime/check-style-hover-preview.py`, 7/7: preview shown then reverted; modified false;
  undo and redo stacks unchanged; track changes on: 0 tracked changes, recording still on; a recovery
  store during a hover ends the preview first; read-only document: no preview.

### 3. Slides effect gallery: not started (next)
Plan unchanged: a small sd apply-preset command with undo, then one ribbon gallery (transitions).

### Re-runs on the final build
chevron PASS; banner (Writer) 65/65; keytips: one false positive in S5's check (Sheets keeps the Cells
group visible now, and its one-letter caption "Ô" is taken for a key tip) — reported to S0 for S5.

### Series lines (append after the six of round 1, in this order)
```
hst-ribbon-collapse-ladder.patch
hst-ribbon-banner-slot-anchor.patch
hst-style-hover-preview.patch
hst-style-hover-preview-names.patch
hst-ribbon-collapse-ladder-measure.patch
hst-style-hover-preview-recovery.patch
```

### Builds and housekeeping
Five slots; each applies the whole S6 chain to a verified base, builds `officecfg vcl sfx2 svx` +
`Library_merged` (MERGELIBS), takes a private copy, reverts, relinks and is verified (series state, no S6
strings in the shared `libmergedlo.so`). A false "left behind" warning in my slot script (wrong base
path after a rename) was found and fixed; the tree was verified independently each time. Disk: / was at
8.5-12 GB free in the afternoon (below S0's 15 GB floor); my scratch is down to 97 MB.

## Round 3 and the review fixes (D0 evening)

### Done

- **Ladder data for S5's content.** The generator is run against s5/ribbon-content: `hst-ribbon-ladder-order` and `hst-ribbon-scale-ladders`.
- **Ladder engine fixes, found on the combined build:**
  - Refill after a fold, and Tools keeps its place while the groups can still shrink: `ladder-refill`.
  - The box lays out its own groups by their real width, so Styles is no longer squeezed to 0 px at 1366 and is no longer clipped at 1600: `ladder-own-allocation`.
  - A nested merged box (the Extension tab) is no longer driven by two ladders: `ladder-nested-box`.
  - Groups folded before a wide group come back when they fit: `ladder-best-fit`.
  - Beside the search box, tabs keep their own width: `tabs-compact`.
- **Header & Footer context.** This is a vcl `Context::HeaderFooter` sub-context that Writer sends directly to the Tabbed notebookbar; the sidebar is untouched.
  - Entering a header opens the tab.
  - The patch is `header-footer-context` and can be dropped on its own.
  - Pivot is now a selection context: `pivot-selection-context`.
  - Alt, then Q opens the search box: `keytips-search`.
- **Slides transitions gallery.**
  - Command `.uno:HstApplyTransition?Transition:string=<set>`, undoable as one action, with the selected set as its state, handled in normal view and in the slide sorter.
  - Gallery control: thumbnails, paging ◂ ▸, ▾ opens the deck, and the rollback switch hides it.
  - Patches: `hst-slides-transition-gallery` and `-strings` (vi).
  - Placing it in the Slides .ui is S5's patch; I sent them the snippet.
- **Codex brief for the animations gallery:** `plans/reports/orchestrate-261107-1130-codex/c15-slides-animation-gallery-spec.md`.
- **Review fixes (c14)**, each in its own patch with a regression test:
  1. hover preview keeps direct formatting (`style-hover-preview-keep-direct`, runtime check 7);
  2. series registration is S0's job;
  3. group order after the chevron round trip (`fold-keeps-order`);
  4. small icons on the M and S rungs (`ladder-small-images`);
  5. the banner generation now comes from integration at 12:45Z, with an upgrade test from the 11-05 manifests;
  6. the search box is accessible with a "press" action (`tab-search-a11y`);
  7. unsigned content key (`ladder-key-unsigned`);
  8. the scaling check fails on a blind scan.
- **Shared-tree incident.** A restore build failed at 18:19 and I repaired it at 18:26 (libmergedlo md5 a27ac540…). The cause and the rule are in `docs/SHARED_BUILD_SLOTS.md`: build udkapi, offapi and oovbaapi first, in their own invocation.

### Runtime evidence

Last build 19:23, then sd-only slots up to 20:07. All runs used a private instdir with S5's five content .ui files, gtk3, vi_VN, and a private Xvfb on :276 and :277.

- **Hover preview G1:** 8/8, including byte-identical flat ODF after a hover over a paragraph with direct formatting.
- **Search box accessibility:** 4/4.
- **Transitions gallery:** 6/6. The command checks pass, and so do the on-screen click checks.
- **Scaling (my check), 24 checks:**
  - every app passes clipping, "folds only when it would not fit", monotonicity, the chevron round trip and height;
  - 3 failures remain under "stays folded". These are best-fit refits, where a narrow group comes back as a wide one folds, and the check has since been updated to allow them.
- **S5 home-fit:** 31/44.
  - All MUST_SHOW pass, Công cụ shows at 1920, and the menu button is found.
  - The remaining failures are content-bound: "Xoay vòng kiểu chữ" is still text until S7's icon, so Paintbrush and Clear have no labels at 1485. The "Tìm tính năng" button needs S5's feature-search .ui.

### Series lines (append after the current line 194, `hst-style-hover-preview-recovery.patch`)
```
hst-ribbon-parity-writer.patch            # S5
hst-ribbon-parity-calc.patch              # S5
hst-ribbon-parity-impress.patch           # S5
hst-ribbon-chart-commands.patch           # S5
hst-ribbon-page-color.patch               # S5
hst-ribbon-ladder-order.patch
hst-ribbon-scale-ladders.patch
hst-ribbon-feature-search.patch           # S5
hst-ribbon-pivot-context.patch            # S5
hst-ribbon-header-footer-tab.patch        # S5
hst-ribbon-ladder-refill.patch
hst-ribbon-header-footer-context.patch
hst-ribbon-pivot-selection-context.patch
hst-ribbon-keytips-search.patch
hst-slides-transition-gallery.patch
hst-slides-transition-gallery-strings.patch
hst-ribbon-ladder-key-unsigned.patch
hst-ribbon-fold-keeps-order.patch
hst-ribbon-ladder-small-images.patch
hst-ribbon-tab-search-a11y.patch
hst-style-hover-preview-keep-direct.patch
hst-ribbon-tabs-compact.patch
hst-ribbon-ladder-own-allocation.patch
hst-ribbon-ladder-nested-box.patch
hst-ribbon-ladder-best-fit.patch
```

### Tests run

- Unit: 891 OK (5 skipped), including 6 new test files.
- `check-extensions`: PASS.
- Runtime: as listed above.

## Status
DONE_WITH_CONCERNS.
- Branch `s6/ribbon-engine` is pushed; head 093f119 includes a merge of s0/integration.
- The S6 chain is green on Linux with S5's five content patches.
- S5's feature-search, pivot and header-footer-tab patches were not in my slots. S0's fuzz-0 `--check` of the full order above is still needed.

## Unresolved questions
1. gdExtensionHstControls is about 950 px even at its smallest, so it always folds. Should S5 make it a dropdown?
2. Paintbrush and Clear labels at 1485 depend on S7's Change Case icon. Is that acceptable for 1.0.0?
3. The online banner feed must be re-signed for generation 2026-11-07T12:45:00Z. S0 is to tell the hstsystem session.

## Slides animation gallery (Codex c15), review and verification (D1 morning)

The gallery from Codex is now on s6/ribbon-engine at 79fd170, rebased onto s0/integration f7bc59c. It is built and passes the runtime check.

Review findings, all fixed:
- **Disposed window.** `HstAnimationGalleryControl::statusChanged` checked only `!m_xWindow` before it called `Enable()` and `SetCurrent()`. A toolbox can dispose its item window before the controller does, which is the same order that crashed the style box on Windows, so a late status update would reach a disposed `vcl::Window`. It now returns when `m_xWindow->isDisposed()`. My transitions gallery had the same code; the follow-up patch `hst-slides-transition-gallery-disposed-window.patch` fixes it. `dispose()` already stops the refill Idle and resets the weld widgets, and `ShowPage()`, `Resize()` and `SetCurrent()` guard on them.
- **Empty undo step.** "None" on shapes that have no effects added an empty undo step. It now returns before `AddUndoAction`.
- **Verified correct.** The apply logic matches `CustomAnimationPane::onAdd`: `append`, then `createTextGroup(…,1,-1.0,false,false)`, then `WITH_PREVIOUS`. It records one `UndoAnimation` before any change. Because the rebuild guard is released first, the flush and SetModified happen after the rebuild. The accessible names give the label plus the class, and the controls have names. Every sd API call exists in this tree.
- **Patch line numbers.** I regenerated the gallery patch on the full series, where it had an 11-line offset in Controller.xcu. I regenerated the strings patch on the pristine tarball plus the series; it now applies with zero offset, no fuzz, and `msgfmt --check` is clean. The vi terms match upstream sd: Vào, Nhấn mạnh, Thoát. The tab name Hoạt hình matches the glossary.
- **Placement.** `hst-ribbon-animation-gallery-ui.patch` puts the gallery first in the Hoạt hình group and adds the simpress.suppr entry.
- **Runtime check fixes.** pyuno returned no targets or user data through `hasattr` and `getUserData`, so the check now reads the `Target` and `UserData` attributes. The tool item's command label in Vietnamese ("Hiệu ứng hoạt hình") equals the icon view's name, so the check now selects the node whose children are list items.

Slot: I ran one flock slot from 05:45 to 05:57. It applied the 46 integration patches that the shared tree lacks, excluding the MSI, Windows-shell and sdext ones, plus the 4 new patches. Every touched file was restored byte for byte, and the restore build passed.

Results on the private copy `instdir-s6g`, using services.rdb and the vi .mo files built from the patched sources:
- check-slides-animation-gallery: 26/26 PASS. This covers dispatch, undo and redo, replacement, multi-shape `WITH_PREVIOUS`, None, disabled, mixed, paragraph grouping, immediate undo and redo, click, Enter, paging, and the More deck.
- check-slides-transition-gallery: 6/6 PASS.
- Unit tests: 944. The only failure is test_windows_app_user_model_ids, which depends on the shared tree's state, because hst-windows-own-automation-names is not applied there.

## R2 ribbon engine (D1 morning)

R2 is at s6/ribbon-engine f205246, on top of dd4a5aa. The split of the animation gallery checks is a pure-move commit, 7f362ce.

New patches:
- **hst-ribbon-group-button.** Ladder state C turns a group into a captioned button ("Kiểu ▾"), which opens the group in a popup. Tools gives way first, based on the full width only, and DropdownBox keeps its content height. The Styles gallery reserves room for 4 or 2 previews. A later collapse can bring back a group collapsed earlier.
- **hst-ribbon-scale-ladders-collapse.** Generated follow-up to hst-ribbon-scale-ladders.patch, which stays as committed. It holds the new Home ladders.
- **hst-slides-gallery-height.** Small paging buttons, so the Transitions and Animations pages are 120 px high instead of 134.
- **hst-ribbon-banner-frame-width.** The 1280 threshold now allows 16 px for the frame. The gtk3 client area is 12 px narrower than the window, which is why every app showed the compact banner at 1280.

Causes I found for the reported symptoms:
- **Heights.** The tallest page sets the ribbon height. The Home Tools grid is taller than the groups (Writer 129, Calc 134 before command-images), so the height changed whenever Tools collapsed. My galleries made the Slides pages 134 px.
- **Banner y.** The banner is centred on the page height, so y followed those changes.

Verified on a slot build (integration + S5 command-images + R2):
- check-ribbon-scaling: 24/24 in all three apps. Heights are constant: Writer 182, Calc 173, Impress 212.
- Banner y is constant per app: Writer 56, Calc 52, Impress 52. A 1280 px window shows the wide banner.
- Nothing is folded at 1485 or 1366 in any app. At 1485 the Writer gallery shows 2 tiles.
- The group-button popup opens and closes correctly. The animation gallery check passes 26/26 and the transition gallery check 6/6.
- Unit tests: 956 run, 1 failure, which depends on the shared tree's state.
- I tried letting the galleries take the free tab width and dropped it. GtkIconView lays out from an earlier width, so items wrap into a hidden second row.

## D6 probes (D1 midday)

Branch s6/d6-keyboard is at 9528fa8, on s0/integration cf46f7c. One series line:
`hst-style-gallery-keyboard-apply.patch`.

### 1. two_tiles_1485: does not fit, reverted

I tried a table entry that drops the Tools caption whenever that keeps the Writer Styles gallery at two previews. Slot 20 built it, with the ladder trace on.

At 1485 the merged box has 1010–1011 px. The row is 1006 px, so 5 px are left over:
- Clipboard S 124, Font S 528, Paragraph 293, Kiểu button 61.

Measured costs:
- The gallery needs +75 px for one preview (S) and +181 px for two (M).
- The bare ▾ frees about 64 px.
- Two previews are about 112 px short, so the rung never fired.

As instructed, I reverted the entry. No patch was added, and 1 tile at 1485 is accepted for RC1. That 1 tile matches S5's final copy. On my build the gallery was a button at 1485, because the margin there is only a few px.

### 2. keyboard_apply: fixed in hst-style-gallery-keyboard-apply.patch

Root cause, in StylesPreviewWindow:
- The view holds one page of previews, so Right/Left stop at the page edge. With one preview they do nothing at all.
- Enter fires item_activated, which DoubleClick handles by dispatching .uno:EditStyle (the Modify Style dialog).

Fix:
- At the page edge, the arrows page on and apply the next or previous style.
- Enter and double click apply the focused style.
- Modify Style stays in the context menu ("edit").

The patch has 6 lines of context. It does not reverse-apply on its pre-state, and it applies at fuzz 0 with no offset. Its base is the pristine 26.8.1.1 tarball plus the series. It has no .po or .ui hunks.

New runtime probe tests/runtime/check-style-gallery-keyboard.py: 8/8 at 1600 (one preview) and 1920. Click, Right, Right past the page, Enter with no dialog, and Left back all pass.

### 3. more_popup: known and deferred

Not built, and the probe is unchanged.

### Slot evidence

Slot 20, at 10:52–10:59, under the flock:
- Base was integration plus r3, plus the gallery rung, the keyboard patch and an env-gated trace (private only).
- The script ran apply-patches --check first and proved the touched files.
- Build order: API targets, then Library_merged, then the dependent modules. 67 patches applied.
- Restore: touched files restored byte for byte, then the full restore build.

### D6

A Writer-only scorecard on my build gave 0.25. That number is not representative: on my build the gallery was a button at 1485, so the keyboard and More probes found "no gallery", and Calc/Impress paste_32 were not measured.

On S5's final layout (1 tile at 1485), the only change is keyboard_apply now passing: 5/8 becomes 6/8 = 0.75. With more_popup listed as deferred, D6 is 6/7 = 0.857. This needs S5's rescore to confirm.

Risk: 1485 is within a few px of the gallery collapsing. When it collapses, column_shrink reads [4,0,1] (Kiểu returns at 1366 once Paragraph collapses) and the keyboard probes find no gallery.

## Rescore on clean 1ecdef1

### Build
Built on slot 22 (11:44–11:48) under the flock, following SHARED_BUILD_SLOTS:
- The base is exactly 1ecdef1, with no private trace and no reverted rung. apply-patches --check passed against an archive of the commit, and all 71 pending patches applied at fuzz 0.
- Build order: API targets in their own make run, then Library_merged, then the dependent modules.
- I took a private copy, restored the touched files byte for byte, restored the shared instdir, and ran the restore build. Exit code 0.
- HstKeyPressHdl is present in libmergedlo.

The 625dc19 head is not rebuilt. It differs from 1ecdef1 only by the framework patch hst-toolbar-no-update-while-removing-controllers (one new series line). The other changes are Windows smoke diagnostics and a series-completeness unit test, none of which reach the ribbon or the gallery.

### Checks
- check-ribbon-scaling: 24/24.
- check-style-gallery-keyboard: 8/8.
- check-ribbon-home-fit: 71 pass, 0 fail. The script has 71 checks on this build, not 72: in Calc at 1485 the Alignment group is collapsed, so the conditional "'Tìm và thay thế' is a button of 'Căn chỉnh'" check is skipped. One earlier run aborted inside upstream sd accessibility (`AccessibleSlideSorterObject::GetPage` via ATK `wrapper_get_name`). That is unrelated to the ribbon, and the rerun passed.

### Scorecard
Writer, Sheets and Slides, light and dark: total 89.1 %.

| D1 | D2 | D3 | D4 | D5 | D6 |
|---|---|---|---|---|---|
| 0.996 | 0.873 | 0.845 | 1.0 | 0.783 | 0.500 |

D3 is below the 0.85 floor. The Writer miss "Trang đầu 1366 b Kiểu" has the same root cause as the 1485 collapse below.

D6 probes:

| Probe | Result |
|---|---|
| two_tiles_1485 | false (0) |
| four_tiles_1920 | true (4) |
| column_shrink | false ([4,0,1]) |
| more_popup | deferred (no gallery) |
| keyboard_apply | false (no gallery) |
| paste_32 ×3 | true |

D6 is 4/8 raw, or 4/7 = 0.571 with more_popup deferred.

### Gallery at 1485 (Writer)
- The gallery does not hold 1 tile. It collapses to the Kiểu button (954,44,61,120), with about 5 px left over. Showing 1 tile (Kiểu S, 136 px) needs 75 px more, so a 16 px margin needs 86 px.
- column_shrink is not clean: [4,0,1].
- For comparison, the gallery is visible at 1366 (138 px) and at 1600 (171 px).

### Proposed trim (not merged)
Make the Change Case button in the Writer Font group icon-only. It currently renders as a 118 px text button "Xoay vòng kiểu chữ" at (536,53,118,28).

The cause: `.uno:ChangeCaseRotateCase` has no image in any shipped theme, including hst, hst_dark and colibre (they have only changecasetoupper and changecasetolower). The toolbar therefore falls back to the label.

The fix is to add `cmd/{sc,lc,32}_changecaserotatecase.png` to the hst themes, either as links.txt aliases or as real icons. That brings the button to about 25 px, which saves about 93 px and leaves a margin of about 23 px. It is the smallest single change, and it also fixes a visibly odd text button.

After the fix I expect, but have not measured:
- the gallery shows at 1485;
- column_shrink reads [4,1,1];
- keyboard_apply passes;
- D6 rises to 6/8, or 6/7 = 0.857 with more_popup deferred;
- the D3 1366 miss likely clears.

Alternatives:
- Moving Change Case to row 1 saves only about 47 px.
- A bare Tools rung for the gallery saves 64 px, which needs another 22 px or more elsewhere.
- Narrowing the font name and size boxes (211 and 101 px) is a shared svx change and costs more.

The icon theme is not an S6 file. This needs an owner decision.

## Change Case icon, Cổ điển as default, gallery keyboard fix (branch s6/change-case-icon)

All results come from slot 26: 625dc19 plus the branch, 74 patches. On that build:
- the gallery holds 1 tile at 1485 with 23 px left over;
- column_shrink passes;
- keyboard 8/8, scaling 24/24 in both styles, home-fit 72/72;
- scorecard 90.5 %, with D3 at 0.851 (floor 0.85) and D6 at 6/7 = 0.857 with more_popup deferred (floor 0.80).

### Correction to the earlier diagnosis
The pipeline already shipped a Change Case glyph in all six themes (stage 3, e7d0777). The 118 px text button came from my test copies, not from the product.

The shared tree carries the four icon-theme patches as pending, so the slot build never re-ran configure or `apply-icon-overrides.py`. The shared instdir therefore had only stale `images_hst*.zip` files (6 Nov) and no hst_modern or hst_classic packs.

CI builds stage the packs through `apply-icon-overrides.py --tree`, so a CI build does show the icon. From now on, every private copy of mine stages the packs that `build-hst-icon-theme.py --out` generates, byte-identical to the CI path.

### Glyph redraw (e164f87)
The old glyph was legible as an icon but read poorly:
- the letters were 8 px tall at 16 px;
- the single forward arc read as "redo";
- in the colourful style the bowl of the a was filled.

The new glyph uses the grow/shrink layout: the letters sit left and bottom, and a closed cycle arrow with a solid head sits in the top-right corner. Pen is 1.65 on the 24 grid, the same as its neighbours. In the colourful style the arrow is palette blue.

No hand-tuned 16 px master is added, because the snap test pins the hand-tuned set to the 78 Stage-1 families. The pipeline is unchanged and there are no PNGs or aliases.

Tests:
- test-hst-icon-snap, -icon-theme, -modern-icons and -classic-icons all pass;
- `verify.py` exits 0 (it covers the Stage 1–2 handover set).

### Cổ điển as default (52feeea, 38f42f0)
- **New patch `hst-icon-theme-classic-default.patch`:** Automatic, including an unset style, now resolves to hst_classic / hst_classic_dark, then hst_modern, then hst. The CppUnit test HstModernIsTheDefaultStyle becomes HstClassicIsTheDefaultStyle and is flipped; it also covers a build without the classic packs. The "Automatic" assertion in HstClassicIsColibreAndKeepsEarlierProfiles is flipped too. `CppunitTest_vcl_app_test` passes in slot 26.
- **Options page:** Cổ điển comes first and is stored as "auto"; Hiện đại is stored as "hst_modern". Values that read as Cổ điển: "auto", "", hst_classic*, "hst" and "hst_dark". hst_modern* reads as Hiện đại. The module docstring, the unit test (8 tests OK) and `check-hst-options-pages.py` are updated. The runtime check passes 9/9 with the branch extension staged.
- **Docs:** `icon-themes-src/hst/README.md` and the docstring of `build-hst-icon-theme.py` are updated. No help page names a default style.

### Keyboard regression found and fixed (edf98d7)
On slot 23, `[1600] Left goes back` failed in 3 of 3 runs. With Change Case at 25 px, the 1600 gallery holds two previews per page. A page refill leaves the GtkIconView without a cursor, so GTK's move-cursor jumps to the page's last item and Left stays put. Right after paging on would stay put the same way.

New patch `hst-style-gallery-keyboard-cursor.patch`: `UpdateSelection` also calls `set_cursor` (notifications muted). Keyboard is 8/8 on slot 24 (twice) and on slot 26.

### Build slots
| Slot | Contents | Result |
|---|---|---|
| 23 | 625dc19 + icon | 72 patches; clean |
| 24 | + cursor patch | 73 patches; clean |
| 25 | + classic-default | Failed in my own CppUnit test (a `vector::resize` needs IconThemeInfo's private constructor). Touched files restored and restore build done before any further change. |
| 26 | fixed | 74 patches; patched build, private copy, byte-for-byte restore, restore build; exit 0 |

All slots ran under the flock and the SHARED_BUILD_SLOTS order, and none left a restore warning.

Slots 23 and 24 were already done when the owner decision arrived. Slot 26 carries all of the work.

### Measurements on slot 26
- **Change Case button:** 25 px (was 118).
- **Writer Home at 1485:** the gallery holds 1 tile (149 px). Leftover is 23 px: the layout first changes at 1461 px. This is the same in Cổ điển and Hiện đại, light and dark.
- **Ribbon checks:**
  - check-style-gallery-keyboard: 8/8;
  - check-ribbon-scaling: 24/24 with the default (Cổ điển) and 24/24 with Hiện đại, forced through a temporary registry xcd in the private copy and confirmed on the screenshots;
  - check-ribbon-home-fit: 72/72. The Calc conditional check now runs because the layout has room.
- **Scorecard:** light and dark. The scorecard pins SymbolStyle "hst", which the classic patch maps to hst_classic, so it scores Cổ điển.

| Total | D1 | D2 | D3 | D4 | D5 | D6 |
|---|---|---|---|---|---|---|
| 90.5 % | 0.996 | 0.873 | 0.851 | 1.0 | 0.783 | 0.750 |

D3 clears its 0.85 floor. The Writer miss "Trang đầu 1366 b Kiểu" is gone; "1280 b Kiểu" remains.

D6 probes:
- two_tiles_1485: false (1 tile);
- four_tiles_1920: true;
- column_shrink: true, [4,1,0];
- more_popup: deferred;
- keyboard_apply: true;
- paste_32: true in all three apps.

D6 is 6/8 = 0.75 raw, below the 0.80 floor. With more_popup deferred it is 6/7 = 0.857, above the floor.

### Screenshots and render sheet
All files are in `/tmp/claude-0/-home-office/9b7a3a59-b584-43cf-95a7-4b248497ec7a/scratchpad/s6/owner-shots/`:
- `writer-home-1485-co-dien-light.png` and `writer-home-1485-co-dien-dark.png`;
- `writer-home-1920-co-dien-vs-hien-dai.png` (Cổ điển above Hiện đại), plus the full frames `writer-home-1920-co-dien-light.png` and `writer-home-1920-hien-dai-light.png`;
- `changecase-icons-16-24-32.png`: Change Case at 16, 24 and 32 next to upper, lower, grow and shrink, in all four themes. "fb" marks a Colibre fallback.

### Series lines, appended at the end in this order
```
hst-style-gallery-keyboard-cursor.patch
hst-icon-theme-classic-default.patch
```
Until they land, `tests/unit/test_patch_series_complete.py` fails on the branch, as expected.

## HST Draw ribbon (branch s6/draw-ribbon, off origin/main 7dc1340) — interim, 2026-11-11 05:55

Owner decision 11/11: HST Draw gets the HST ribbon. S0 later moved it to 1.0.2: it stays on my branch until 1.0.1 ships.

### Done and verified on slot 28 (7dc1340 plus 4 patches, private copy)
- **Ribbon:** Tệp tin, Trang đầu, Chèn, Sắp xếp, Trang, Xem, Xuất/PDF, Xem lại, Trợ giúp, Phần mở rộng, plus the contextual tabs. It opens on Trang đầu, with no menu bar.
- **Engine features:** the compact banner, Alt+Q feature search and keytips all attach to Draw. The Draw Home tab has its own collapse ladder and bare Tools rung. Launchers, accessibility groups and the Cổ điển/Hiện đại icons work as in Slides.
- **Mở trong HST PDF:** a new command with its own glyph. It shows an unchanged PDF as it is; anything else is exported to a temporary PDF first.
- **Backstage:** Tệp tin knows Draw: amber colour, "Bản vẽ trống", ODG under Lưu thành.
- **Checks so far:**
  - check-draw-pdf-edit (new): 10/10. It covers: HST PDF → Chỉnh sửa bằng HST Draw; tabs in order; nothing in » at 1485; a keyboard edit of a text box; PDF export containing the edit; save as .odg; Mở trong HST PDF.
  - check-ribbon-scaling, 4 apps: 32/32.
  - check-ribbon-tabs for Draw: 12/13. The one failure was a missing Draw entry in the test helper, now fixed.
  - Unit tests: 1058, all passing except series completeness.
- **Branding:** the window title is "… — HST Draw". Draw has no Start Center create button (already hidden). No "LibreOffice" or "26.8" appears in Draw's ribbon or in its Vietnamese strings.
- **Commands without a dispatcher:** probing every command in Draw's ribbon and tab menus finds 27. All 27 are also unresolved in Slides (Slides has 28): Writer table and update entries in the shared tab menus, plus the language submenus. Draw adds none of its own.

Home-fit, the gallery keyboard check and the 4-app light/dark scorecard are still running. Final numbers and the owner's screenshots will follow in this section.

### Final (2026-11-11 07:20): every check passes, Draw clears every scorecard floor

**Branch:** s6/draw-ribbon on origin/main 7dc1340, pushed and not merged. It targets 1.0.2.

**Series lines** (append at the end, in this order):
```
hst-ribbon-draw.patch
hst-ribbon-scale-ladders-draw.patch
hst-ribbon-tools-bare-draw.patch
hst-ribbon-draw-engine.patch
```
- fresh-apply2.sh: all four apply, 0 not applied.
- `.ui` and `.po` hunks are made against the tarball plus series, with 8 lines of context. The `.po` hunks sit where the tarball and an l10n-filled tree agree, so they apply to the shared tree too.

**What each patch does:**
- `hst-ribbon-draw.patch` is generated by `scripts/patches/generate-draw-ribbon.py`. It holds:
  - Draw's `notebookbar.ui`, built from the series' Slides ribbon. Slide-only tabs, groups and commands are removed; slide commands in the menus become their page equivalents.
  - The three new tabs: Sắp xếp, Trang, Xuất/PDF.
  - `sdraw.suppr`.
  - ToolbarMode: the ribbon is Draw's active mode, with no menu bar.
  - 9 Vietnamese strings.
- `hst-ribbon-scale-ladders-draw.patch` and `hst-ribbon-tools-bare-draw.patch` are follow-ups from the generators' new `--since draw` stage. They add Draw's Home ladder (Slides' ladder without the Slide group) and its bare Tools rung. The committed ladder patches are unchanged.
- `hst-ribbon-draw-engine.patch`:
  - The banner, Alt+Q search and keytips also attach to Draw's notebookbar.
  - The Tệp tin backstage gets a Draw case: amber, "Bản vẽ trống", ODG (.odg).
- Extension: `org.hst.office.vi:OpenInHstPdf` (Mở trong HST PDF) with search words, and an `openinhstpdf` glyph in hst, hst_modern and hst_classic.

**Builds:**
- Slot 27 (3 patches) and slot 28 (all 4) both ran under the flock in SHARED_BUILD_SLOTS order: private copy, byte-for-byte restore, restore build, exit 0.
- Disk was at the floor, so each private copy was hard links plus real copies of the 83 files the build wrote. Every file I changed afterwards was unlinked first.
- The `.ui` changes made after slot 28 (slide-show commands removed, menu bar off) are data only. They were tested by placing the generated file in the private copy; `generate-draw-ribbon.py --check` confirms the committed patch produces that exact file.

**Checks on slot 28:**

| Check | Result |
|---|---|
| check-draw-pdf-edit (new) | 10/10 |
| check-ribbon-tabs, Draw | 13/13 (all 49 added HST commands resolve) |
| check-ribbon-scaling, 4 apps | 32/32 |
| check-ribbon-home-fit, 4 apps | 97/97; Draw has nothing in » at 1366 or 1485 |
| check-style-gallery-keyboard | 8/8 |
| Unit tests | 1058 run; the only failure is series completeness, until the 4 lines are added |
| Icon tests | snap, theme, modern and classic all pass |

**Scorecard, 4 apps, light and dark:** total 91.2 %.

| | Writer | Sheets | Slides | Draw | Mean | Floor |
|---|---|---|---|---|---|---|
| D1 | 0.988 | 1.0 | 1.0 | 1.0 | 0.997 | 0.9 |
| D2 | 0.872 | 0.890 | 0.855 | 1.0 | 0.904 | 0.85 |
| D3 | 0.846 | 0.821 | 0.886 | 0.897 | 0.863 | 0.85 |
| D4 | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 | 0.9 |
| D5 | 0.85 | 0.75 | 0.75 | 0.75 | 0.775 | 0.75 |

- D6 is 0.778 raw, or 7/8 = 0.875 with more_popup deferred (floor 0.8); paste_32 passes in all four apps.
- Draw's D1 and D2 are measured against a new Draw entry in `office-parity.json`: the owner's brief, with the commands each tab must hold.
- Draw's D3 misses are folds into » on the Chèn, Xem and Xem lại tabs, the same pattern Slides shows.
- The scorecard now counts D6 Paste only for the apps it scores.

**Screenshots:** in `/tmp/claude-0/-home-office/9b7a3a59-b584-43cf-95a7-4b248497ec7a/scratchpad/s6/owner-shots-draw/`:
- Draw at 1920 and 1485, light and dark;
- each tab at 1920;
- the PDF edited in HST Draw at 1485.

**Branding:**
- The title reads "<tệp> — HST Draw".
- Draw stays out of the Start Center's "Tạo" list (already hidden).
- Draw's ribbon and its Vietnamese strings contain no "LibreOffice" or "26.8".

**Open items:**
- Mở trong HST PDF follows Tùy chọn ▸ HST PDF. If the user turned HST PDF off, the PDF opens in HST Draw again.
- 27 menu commands of the shared tab menus (Writer table and update entries, language submenus) have no dispatcher in Slides either. Fixing them is a separate Slides and Draw task.

### Follow-up (2026-11-11 07:00): Mở trong HST PDF forces the viewer
S0 decided that an explicit command must open HST PDF even when "Mở tệp PDF trong HST PDF" is off.

- **5th patch, `hst-pdf-open-in-viewer-explicit.patch`:** the viewer's frame loader skips the Options setting when the load carries `HSTPdfOpenInViewer=true`. Headless, hidden and preview loads still go to Draw.
- **Extension:** `open_in_hst_pdf.run` passes that flag.
- **Tests:**
  - unit tests updated;
  - check-draw-pdf-edit now also turns the option off and expects HST PDF.
- **Verification on slot 29** (7dc1340 plus 5 patches; full slot order; exit 0):
  - check-draw-pdf-edit: 11/11;
  - the flag is in `libxmlsecurity.so`;
  - fresh-apply2.sh: all 5 apply.

**Series lines** (append at the end after 1.0.1 ships, in this order):
```
hst-ribbon-draw.patch
hst-ribbon-scale-ladders-draw.patch
hst-ribbon-tools-bare-draw.patch
hst-ribbon-draw-engine.patch
hst-pdf-open-in-viewer-explicit.patch
```

### 1.0.2 backlog: 27 ribbon menu commands with no dispatcher in Slides and Draw
The tab menus that Draw shares with Slides list commands that no dispatcher of a Slides or Draw frame resolves:
- AutoFormat, CalculateSel, ChainFrames, UnhainFrames;
- ConvertTableToText, ConvertTextToTable, FrameDialog, HeadingRowsRepeat, InsertFootnoteDialog, MergeTable, Protect, Repaginate, RowSplit, SetColumnWidth, SetRowHeight, TableBoundaries, TableNumberRecognition, UnsetCellsReadOnly;
- UpdateAll, UpdateAllIndexes, UpdateAllLinks, UpdateCharts, UpdateCurIndex, UpdateFields;
- SetLanguageAllTextMenu, SetLanguageParagraphMenu, SetLanguageSelectionMenu (popup controllers, not dispatches).

Slides also has ThemeSelectorPanel. Draw adds none of its own. Not fixed now, per S0.
