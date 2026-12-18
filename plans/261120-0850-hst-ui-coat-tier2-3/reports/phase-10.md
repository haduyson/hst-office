# Phase 10 report: global dialog spacing sweep

Date: 20/11 (Asia/Saigon). Executor: coat-p10 (Claude). Codex Astra (`gpt-6.2-astra`) made the `.ui` edits in 6 batches.
Status: **done with concerns**. The concerns are the D2 fit on gtk3 @100 % for three dialogs and the File-tab nav owned by phase 03 (see the end).

Branch `feat/hst-ui-coat-dialog-spacing` (worktree `/home/wt-coat-p10`, from `feat/hst-ui-coat-dialog-inventory` @8459c55a). Commit e6f6821f adds exactly one new patch, `patches/libreoffice/hst-ui-coat-dialog-spacing.patch`.

Builds ran through the throwaway branch `build/hst-ui-coat-dialog-spacing` (e09e4095), which appends the patch to `series` after `hst-ui-coat.patch`. That branch is never merged.

Not for 1.0.3: `rc/1.0.3` and `main` are untouched. There are no series, `.po`, override or `.suppr` edits.

## What changed

The patch touches 88 dialog and tab-page `.ui` files and makes 172 property edits. Only `row-spacing`, `column-spacing` and `spacing` change: 124 values were changed and 48 missing properties were added.

| Module | Files | Module | Files |
|---|---:|---|---:|
| cui | 67 | sfx2 | 15 |
| sc | 29 | sw | 13 |
| svx | 11 | sd | 7 |
| svtools | 6 | filter | 5 |
| chart2 | 4 | basctl | 3 |
| dbaccess | 3 | extensions | 3 |
| vcl | 3 | starmath | 2 |
| desktop | 1 | | |

The module counts are the 172 property edits per module, not the number of files.

How the target values were chosen:
- **Two bordered controls stacked** (entry, spin, combo, list, button): RowGap 6. 3→6 in 51 grids. This includes the 3 px spin stacks:
  - `pageformatpage.ui` (Page Style margins);
  - `paraindentspacing.ui` (Paragraph indents and spacing).
- **Bordered controls side by side:** 6.
- **Other stacked controls** (labels, check and radio buttons): MinGap 4.
- **Margins already present:** only the missing part is added. There is one such case: `fourieranalysisdialog.ui` gets `row-spacing` 1, because 3 px of margins already exist.

The full list is in [phase-10-spacing-plan.tsv](phase-10-spacing-plan.tsv): file, line, container, property, old value → new value, and the lint pairs.

**Process:**
1. **Plan.** A planner ([phase-10-spacing-plan-guard.py](phase-10-spacing-plan-guard.py), using the phase 09 lint code) computed one row per container and axis from the lint findings, applying the exceptions. It ran on a `.ui`-only copy of the pristine tree with the series applied.
2. **Codex edits.** Codex applied the rows batch by batch.
3. **Guard.** The same script's `guard` mode checked each batch. Any changed line that is not a spacing property fails, and every planned container must hold exactly the planned value.
4. **Placement check.** Separately, I confirmed that every changed or added property is a direct child of a GtkGrid or GtkBox: 0 misplaced.

Result: 88 files, 0 problems. The patch applies at **fuzz 0** on the series-applied tree.

## Gates

| Gate | Result |
|---|---|
| Static lint (`test_ui_layout_rulebook.py --report`, series + patch) | min-gap 132→0, row-gap 17→0, list-gap 248→**9**. The 9 left are all `sfx2/hstbackstage.ui` `nav`, held back (see concerns). `test_no_stale_exception` passes; `test_spacing` is red only on those 9. `test_labels_of_listed_dialogs` (ellipsize, batches 11–14) is unchanged |
| Unit tests without a tree | 13 OK, the tree class skipped |
| gla11y (`gla11y-fresh-tree.sh`, the series' `.suppr` applied) | all 8 modules rc=0, fatal=0; ribbon checks 0 problems. The Linux build, which runs gla11y on every module, passed |
| Linux build q261120-111348-64b9 (prio 0, `--no-package`) | built. 13 dialog-opening CppunitTests **pass**: cui, sw, sc_screenshots, sd, chart2, sfx2, svx, filter, basctl, starmath, desktop, svtools and vcl `_dialogs_test`. 4 targets (`cui_dialogs_test_2/3/4`, `sw_dialogs_test_2`) fail with "No rule to make target": they are not in the slot's makefiles, so this is not a result. Baseline q261120-111350-9ff0 (tier1 2f06f1fd, same list): the same 13 pass and the same 4 missing targets, so no difference |
| UITest_* | the queue refuses them ("UITest needs a display", BUILD_MATRIX); the dialog CppunitTests above are the substitute. Phase 15 or a slot with a display should run UITest_cui_tabpages, sw_ui_fmtui and sc_options |
| Windows MSI q261120-114312-295b (hst4, prio 0) | built (`out/q261120-114312-295b/…msi`, not pinned). The Windows runtime runs used the hash-verified overlay of e233, started before this MSI existed, so the results are the same .ui files |

### Runtime (red → green)

Linux runs used `hst_dialog_layout_check.py --all` on the 126 runnable candidates, on my own Xvfb displays.
- **Before:** the pinned package q261120-070716-f9c5.
- **After:** the same package with the 88 patched `.ui` files laid over it. I checked that the package's 88 originals are byte-identical to the patch base, so this is the same as a build.

Windows ran on HST5 (console session kiemtra, console lock, scrubbed env).
- **Before:** an administrative install of MSI q261120-100228-e233.
- **After:** the same tree with the overlay; the base `.ui` hashes were checked: 88/88 identical.
- **Screen:** 1920×1080, work area 1920×1032 @100 % and 1920×1020 @125 %.
- **Scaling:** set with `windows_dpi` and restored to 100 % (logged).

| Run | Gap findings (< 4 px) | row-gap | Touched dialogs red → green | Fit made worse |
|---|---|---|---|---|
| gen vi 100 % | 152 → 16 | 10 → 0 | 24/24 | none |
| gen vi 125 % | 142 → 16 | 10 → 0 | 24/24 | none |
| gtk3 vi 100 % | 143 → 17 | 10 → 0 | 24/24 | **Paragraph, Slides Paragraph, Slide Show Settings** (see concerns) |
| gtk3 vi 125 % | 143 → 17 | 10 → 0 | 24/24 | none against the hard 1920×1080 target |
| win vi 100 % (6 dialogs) | 63 → 0 | 0 | 6/6 | none |
| win vi 125 % (10 dialogs) | 30 → 0 | 1 → 0 | 6/6 with gaps | none against the hard target |

- **Dialogs in the Windows runs:**
  - 100 %: Page Style, Paragraph, Sheets Page Setup, Slides Paragraph, Borders, Format Cells.
  - 125 % adds: Character, Slide Show Settings, Options, Special Characters.
- **Some dialogs miss only the report-only 1366×768 @125 % target**, and missed it before as well:
  - Paragraph
  - Slides Paragraph
  - Slide Show Settings
  - Options
  - Special Characters
- Per-dialog numbers are in `phase-10-runtime-{gen-100,gen-125,gtk3-100,gtk3-125,win-100,win-125}.tsv`.
- **Windows confirms the rulebook:** spacing is not scaled at 125 %. Paragraph is still 3 px apart before the sweep at 125 %, so the fixed device-px thresholds hold on Windows too.
- **Growth:** dialogs grow 0–19 px in height. Paragraph and Slides Paragraph grow by +13 and Slides Bullets by +19; widths do not change, apart from Track Changes, which is 9 px wider.
- **Gaps that remain are in untouched files.** They are runtime-only findings that the static lint does not see, for the owning batches:
  - Table of Contents: 12 pairs at 0 px;
  - Customize: 2 at 1 px;
  - Insert Chart: 1 at 3 px;
  - Mail Merge Wizard: 1 at 3 px;
  - Templates (gtk3): 3 at 0 px.

### Before/after crops (Page Style › Lề, Paragraph › Thụt lề và Giãn cách)

- Linux gen 100 %: ![](phase-10-crops-linux-gen-100.png)
- Linux gtk3 125 %: ![](phase-10-crops-linux-gtk3-125.png)
- Windows 100 %: ![](phase-10-crops-windows-100.png)
- Windows 125 %: ![](phase-10-crops-windows-125.png)

## Concerns

1. **D2 fit on gtk3 @100 % got worse for three dialogs.** The checker's default work area is 1366×728 with a 16×39 frame.
   - Paragraph (A) and Slides Paragraph (C): 687 → 700 px tall. They were 2 px under the limit before; the +13 comes from the 3 px → 6 px spin stacks of `paraindentspacing.ui`.
   - Slide Show Settings (C): 687 → 691 px tall. The +4 comes from the 0 → 4 px gap between two check buttons in `presentationdialog.ui`.

   No spacing-only change can fix both at once. As the phase file says, I did not change any other layout. Batch A (Paragraph) and batch C (Slides Paragraph, Slide Show Settings) should make these pages scroll or shorten them.

   On gen (VCL) the same dialogs are 495 px tall and fit easily. Windows @100 % (596 px) also fits.

   If S0 prefers "never worse" over the 3 px fix on gtk3, there are two options:
   - drop `paraindentspacing.ui` grid4/grid1 and `presentationdialog.ui` grid10 from this patch and hand them to A and C;
   - accept the overrun until A and C land.
2. **`sfx2/uiconfig/ui/hstbackstage.ui` was left out.** Phase 03 (backstage) owns it under parallelization.md. The lint flags its `nav` box: 9 list-gap pairs at 0 px between the nav buttons. Phase 03 should set `spacing` ≥ 4 there or add a reasoned exception. Until then `test_spacing` stays red on it.
3. **The Windows checker at 125 % does not walk every tab.**
   - Paragraph: only the first page was measured, so other pages had no Windows check at 125 %.
   - Page Style: only the inner Page tabs were measured.
   - Pages it missed were covered at 100 %, and on Linux at both scales.
   - The checker's final summary print crashes on cp1252 stdout. Per-dialog JSON and summary.json are written first. Running it with `PYTHONIOENCODING=utf-8` avoids the crash.
4. **No cross-review by the phase 09 Claude worker yet.** The phase file names that worker as cross-reviewer; it is not done.

## Artefacts and cleanup

- **Scratch** is in `/data/hst-agents/coat-p10/`: the `.ui` trees, overlay, runs and tools.
- **HST5:** `D:\hst-test\coatp10` (extract, overlay, runs) is removed after this report.
- **Processes:** every Xvfb (:161–:180) and soffice started by this phase is stopped, and the console lock was released both times.
- **Pins:** I pinned no queue job.
