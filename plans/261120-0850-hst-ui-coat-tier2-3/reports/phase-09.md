# Phase 09 report — dialog inventory, layout rulebook, layout checkers

Date: 20/11 (Asia/Saigon). Executor: coat-p09 (Claude); cross-review: Codex Sol (2 passes).
Status: **done, waiting for the owner to approve `dialog-list.md`**. Code is committed and pushed on branch
`feat/hst-ui-coat-dialog-inventory` (worktree `/home/wt-coat-p09`, from `feat/hst-ui-skin-tier1` @2f06f1fd).
Not for 1.0.3; `rc/1.0.3` and `main` untouched; no series, `.po` or override edits; no build was needed.

## Deliverables

| File | What |
|---|---|
| [`../dialog-list.md`](../dialog-list.md) | Owner-facing list: 80 dialogs, Vietnamese title as seen on the pinned package + English, batch, rank, score, reason; the 64 cut candidates below for swaps |
| [`dialog-inventory.md`](dialog-inventory.md) / [`.json`](dialog-inventory.json) | Every candidate (144): components, evidence per source, verified `.ui` and `.cxx` paths, shared pages (`uses`), runtime results per run |
| [`dialog-inventory-score.py`](dialog-inventory-score.py) | The scorer (formula, hand tables with reasons, sources); `--write-list` writes `LIST` into the cases file |
| [`layout-rulebook.md`](layout-rulebook.md) | Rulebook (Vietnamese): tokens, S1–S7, L1–L5, V1–V5, F1–F3, T1–T2, tools, runtime thresholds, known limits |
| [`spacing-sweep-files.txt`](spacing-sweep-files.txt) / [`.tsv`](spacing-sweep-files.tsv) | Phase 10 manifest: 89 dialog `.ui` files; the `.tsv` gives file, container, rule, axis/px and the pair for each of the 397 findings |
| [`phase-09-codex-sol-review.md`](phase-09-codex-sol-review.md) | Both Codex passes verbatim + a resolution for every point |
| `/home/wt-coat-p09/tests/unit/test_ui_layout_rulebook.py` | Static `.ui` lint + catalogue tests + report CLI |
| `/home/wt-coat-p09/tests/unit/data/ui-layout-exceptions.json` | 18 intended exceptions, each with a reason (pair-level where the container has no id) |
| `/home/wt-coat-p09/tests/runtime/hst_dialog_layout_check.py` | Runtime gap / clipping / fit checker (gen, gtk3 via AT-SPI, win) |
| `/home/wt-coat-p09/tests/runtime/hst_dialog_layout_cases.py` | 144 candidate cases (command, setup recipe, `ui`, `uses`, batch) and the 80-entry `LIST` |

## Ranking

Formula (phase 09): 3P + 3R + 2M + 1K + 2F + 2L, components 0..1, max 13; top 80 taken (D12). Cut-off score 5.17.
Batches: **A 16, B 34, C 13, D 17**. Every `.ui` has one owner. Every shared page shown by a listed dialog is
owned by a listed dialog (`unowned_shared = []`). No `.cxx` is shared across batches. Hand inputs are in tables
with reasons: parity, feedback, extra ribbon routes the XML does not show, the Row Height/Column Width pair, and
extra controllers. There are no FORCE_IN/FORCE_OUT overrides.

Owner decisions worth a look (all in `dialog-list.md`):
- **Tie at the cut-off.** Chart Type (#80) and Slides Header/Footer (#81) both score 5.17. The tie is broken by P, then by id.
- **Borderline outs the owner may swap in:**
  - Autocorrect (#86)
  - Manage Track Changes (#90)
  - Move/Copy Sheet (#105)
  - classic Print (#132)
- **Batch B is the largest (34).** Sheets dialogs are many and small (row height, insert cells…).

## Names in the owner list

The Vietnamese name is the title measured on the package, cleaned of document parts (style, cell, file name). Where that title is not the dialog's name, a reviewed table (`VI_NAME` in the scorer) gives the name with a note:
- the first step of a multi-step dialog (Pivot: "Chọn nguồn" → "Bố trí bảng tổng hợp");
- a title filled from the selection (Format Chart Element → command name "Định dạng lựa chọn");
- a wrong shipped translation: Slides Insert Table shows **"Chèn tệp tin"** (cui `newtabledialog|NewTableDialog` msgstr). The list says "Chèn bảng"; the translation fix belongs to phase 15 (`l10n/vi-overrides.jsonl`), not edited here;
- dialogs without a measured title.

Same names in two apps get the app from the English name ("Thiết lập trang (Sheets)"). A capture whose window is a message box ("Thông tin", "Xác nhận"…) is no longer counted as the dialog: Hyphenation was measuring the "hyphenation complete" message and is now unmeasured (it needs a text with a word to hyphenate).

## Measurements (pinned package q261120-070716-f9c5, private Xvfb on this server)

| Run | Measured | Dialogs with gap < 4 px | Clipped (> 1 px across / > 2 px down) | Not fitting a hard target |
|---|---:|---:|---:|---|
| gen vi_VN 100 % | 127 of 144 | 31 | 3 (word-count, track-changes, bibliography-entry) | none |
| gen vi_VN 125 % | 126 | 29 | 2 | none |
| gtk3 vi_VN 100 % | 131 | 28 | n/a: AT-SPI gives no char boxes, counted as `unverified` | **Options 1120×861, Customize 944×766, Function Wizard 716×736 vs 1366×728** |

- **Unmeasured listed dialogs.** 77 of the 80 are measured. Chart Type, Chart Data Ranges and Format Chart Element need chart edit mode and have no automatic route; they are checked statically and by screenshot.
- **Red/green.**
  - Live self-test passes (3 px pair red, 6 px pair green).
  - Page Style (pageformatpage, 3 px) and Paragraph (paraindentspacing, 3 px) are red at both scales on gen and on gtk3.
  - Static lint on the patched tree is red:
    - min-gap: 132 findings in 49 files
    - row-gap: 17 in 7
    - list-gap: 248 in 56
- **Spacing does not scale at 125 %.** On gen with SAL_FORCEDPI=120 the `.ui` spacing stays the same. The rulebook therefore states the D3 thresholds as fixed device px. Windows at 125 % has not been measured; phase 10 confirms it on its first Windows run.
- **Correction of an earlier claim: the 2 px vertical clips were not real.** I previously reported 2 px vertical "clipped" labels as visually confirmed ("Thay thế bằng:"). 5× crops show whole glyphs there, as they do on Sort, Split Cells and Merge Cells. The a11y line box is 1–2 px taller than the label, but the glyphs are drawn whole. These cases are now `tight` warnings, and that cut gen 100 % clipped findings from about 60 to 3.
- **Gen-only crashes.** Insert Caption, Fontwork and Templates crashed the office on gen in some attempts. They open on gtk3, and the checker restarts the office after a crash. This was not investigated further; it is a VCL gen issue, not a layout one.

## Tests

- `python3 -m unittest tests.unit.test_ui_layout_rulebook` (no tree) passes: 13 tests OK, the tree class skipped.
- With `HST_LO_SRC=<patched tree>` or `HST_LO_PRISTINE=<pristine>` (temporary patched copy of `.ui` only, about 9 s), two tests are **red by design** until phases 10–14 land:
  - `test_spacing`
  - `test_labels_of_listed_dialogs` (ellipsize in listed files)
- `test_no_stale_exception`, `test_listed_ui_files_exist`, the exact-80 test and the ownership tests pass.
- `hst_dialog_layout_check.py --selftest` passes: the geometry tests, plus the live test with `--instdir`.

## Concerns / open points

1. **Ownership in phases 11–14 fixed (S0 authorised).** Their `.ui` ownership bullets are now the exact per-batch lists from the catalogue (A 70, B 69, C 24, D 45 files): sc `formatcellsdialog.ui` is B, cui `formatcellsdialog.ui` and `bulletandposition.ui` are C, Writer Page Style is `templatedialog8.ui` (A).
2. **Runtime coverage stops at the first state of some dialogs:**
   - multi-step dialogs: Pivot (Select Source), Chart and Function wizards
   - Options beyond its first node
   - a populated conditional-format manager
   - the CSV modes

   Each batch adds these cases in its own `tests/runtime/data/dialog-layout-<batch>.json`. They are listed in the rulebook's known limits.
3. **D2 fit on gtk3: three listed dialogs are too tall for 1366×768 @100 %.** They are Options, Customize and Function Wizard. Gen and Windows fonts differ, so batch D (Options, Customize) and B (Function Wizard) should confirm on Windows with a measured `--work-area`.
4. **Windows and macOS not run.** No Windows or macOS runs were done in phase 09 (no build needed, and the console lock was not used). Phase 10 should do the first Windows 100/125 % run.
5. **Background processes stopped.** Xvfb :129–:134 and every soffice started by this phase are stopped. The extracted package and runs remain in `/data/hst-agents/coat-p09/` (inst, uitree, run/*, lint.json).
