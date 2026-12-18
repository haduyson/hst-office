# Phase 12 report: batch B (Sheets and charts) dialog layout

Date 20/11/2026 (Asia/Saigon). Executor: coat-p12 (Claude) with Codex Astra (`gpt-6.2-astra`, 4 rounds of .ui
edits). Cross-review: Codex Sol (`gpt-6.2-sol`). Status: **done with concerns** (see the end).

Branch `feat/hst-ui-coat-dialogs-b` (worktree `/home/wt/coat-p12`, from `feat/hst-ui-coat-dialog-spacing`
@e6f6821f, plus a merge of `feat/hst-ui-coat-dialog-inventory` @0a9ac20b for batch D's Windows checker fix).
Head 8639b964. Exactly one new patch: `patches/libreoffice/hst-ui-coat-dialogs-b.patch`. It touches 60 .ui files and
2 .cxx files and applies at fuzz 0 after `hst-ui-coat-dialog-spacing.patch`. Data file
`tests/runtime/data/dialog-layout-b.json` adds one case.
Throwaway build branches, never to be merged: `build/hst-ui-coat-dialogs-b` (0f0ae56b) and `-v2` (66996f67). Each
adds the series lines `hst-ui-coat-dialog-spacing.patch` and `hst-ui-coat-dialogs-b.patch` after `hst-ui-coat.patch`.
I did not touch the series, `.po` files, overrides or `.suppr`. `rc/1.0.3` and `main` are untouched.

## What changed (rulebook, S0's margin decision of 20/11 19:45)

| Rule | Edits | Notes |
|---|---:|---|
| L1 label starts its column (`xalign 0`; 6 labels `halign end→start`) | 52 | Goal Seek, Sort, Solver/Function Wizard arguments, Protect Sheet, Subtotals, chart pages… The Function Wizard's two "Kết quả" labels keep `halign end` on purpose: they sit next to their result field |
| L5 / DialogMargin 12 once | 56 | Tab and step pages get a 12 px root border (Sort criteria and Page Scale get 6, because their frames already add 6). Dialogs without tabs get 12. Tabbed shells, the wizard, Chart Type and the Function Wizard keep 6 |
| S5 GroupGap 12 / IndentGroup 12 | 9 | Paste Special, chart Axis/Polar/Data Label/Error Bars/Options pages, Sort |
| V1 no ellipsis | 6 | Chart Type and pivot data field labels. The conditional-format rule summary, which holds user formulas, wraps at `max-width-chars 60` instead (Sol blocker) |
| S1 radios side by side | 2 | Handle Duplicate Records: 12 px |
| Document Properties pages (S0, 21:40) | 2 | `statisticsinfopage.ui`, `cmisinfopage.ui`: 6 → 12 |

Two code hooks (S0 approved), 3 lines in LO files, no HST-owned file:
- `formula/source/ui/dlg/funcpage.cxx`: the function list is `get_height_rows(13)` instead of 15, so the Function
  Wizard fits 1366×768 with GTK rows (gtk3 @100 % was 700×697, frame 716×736 > 728).
- `vcl/source/control/roadmapwizard.cxx`: Back→Next uses the standard 6 px offset instead of 3 (the unused define is
  removed). This fixes the Insert Chart wizard on gen/Windows and batch A's Mail Merge Wizard (A was told).

Process: a static audit (`/data/hst-agents/coat-p12/tools/audit.py`) wrote `plan-final.tsv` (118 rows). Codex
applied it and the judgment items. My guard (`tools/guard.py`) checks every Codex round: only layout properties
change, the same objects and packing, no string, a11y or handler change, and every plan row holds its value. Result:
0 problems on 60 files.

I reviewed every Codex diff and rejected two items of round 1 that did nothing:
- Solver radio valign: the row height comes from a vertical `GtkSizeGroup`, so this would be structural;
- the CSV quote combo `width-chars`: VCL ignores the inner entry's width.

## Gates

| Gate | Result |
|---|---|
| Static lint on my 71 files | 6 open → **0** (repo-wide: what remains belongs to other batches and to hstbackstage) |
| gla11y (`gla11y-fresh-tree.sh`, the series' `.suppr` applied) | 8 modules rc=0 fatal=0. Full Linux build q261120-201145-a54c (all modules): passed |
| CppunitTests (q261120-201145-a54c) | **5/5 pass**: sc_screenshots, chart2_dialogs_test, formula_dialogs_test, vcl_dialogs_test, cui_dialogs_test |
| Unit tests without a tree | OK (1 skipped) |
| Patch | fuzz 0; the result equals the scratch trees file by file |

### Runtime check, red → green (`hst_dialog_layout_check.py`, 32 of 35 cases measurable)
Before = pinned package + phase 10 overlay. After:
- Linux: package q261120-210112-45fb (rounds 1–3 built) with the 2 Document Properties pages laid over it, hash-checked.
- Windows: HST1, 1920×1080, scaling set and restored.

| Run | Before (errors) | After |
|---|---|---|
| gen vi 100 / 125, gen en 100 | Insert Chart gap 3 px | **0 errors** |
| gtk3 vi 100 | Function Wizard fit (716×736 > 728) | **0 errors** (Function Wizard 700×661, frame 716×700) |
| gtk3 vi 125 | 0 | **0 errors** |
| win vi 100 / 125 (my MSI q261120-201148-302c) | Insert Chart gap 3 px | **0 errors** |
| win vi 100 / 125 (phase 10 MSI + my .ui, clean strings) | Insert Chart gap (old binary) | only that gap; nothing new |

- Report-only 1366×768 @125 % misses: same set before and after (gtk3: Function Wizard 776→732 px tall, Manage Names, Conditional Formatting and its manager +12 px; Windows: Conditional Formatting). Insert Chart has no automatic route on gtk3 (known checker limit); it is measured on gen and Windows.
- `tight`/`row-gap` warnings: unchanged (61 → 61 on gen 100).
- Sizes: dialogs grow by +12 px per axis at most. Format Cells, Page Style and Document Properties do not grow.

Not measurable automatically: Chart Type, Chart Data Ranges and Format Chart Element (they need chart edit mode).
They are covered by the static check and by the wizard pages they share (Chart Type and Range Chooser pages measured
inside Insert Chart).

## Shots (Vietnamese UI)
`/data/hst-agents/coat-p12/review/`:
- `sheet1-gen-100.png`, `s-gen100-{2..6}.png`: gen, 34 dialogs;
- `g1.png`: gtk3 100 %;
- `gtk3-dark-100.png`: dark;
- `win-100-a.png`, `win-125-a.png`, `win-insert-chart*.png`: Windows.

Red outlines mark controls whose position or width changed beyond the margin shift. The outlines are approximate on
Windows (frame offset), and noisy where whole columns move.

Side-by-side for the owner: [phase-12-dialogs-b-before-after.png](phase-12-dialogs-b-before-after.png).
Raw runs: `/data/hst-agents/coat-p12/run/`, `/data/hst-agents/coat-p12/win/results/`.

## Codex Sol cross-review (`/data/hst-agents/coat-p12/codex-sol.log`)
- Blocker: the rule summary's ellipsis was removed → fixed (wrap at 60).
- Should, fixed: Page Scale margin doubled; Error Bars group gap; `halign end` on 6 field labels.
- Should, rejected, with reasons:
  - Chart Type and Number Format as single-page dialogs: shell 6 + page 12 is the tabbed rule S0 confirmed.
  - Sort separator at 6 px: a hairline, accepted.
  - "Kết quả" labels: they sit next to their field by design.
  - Use a token in `roadmapwizard.cxx`: the hook reuses LO's own 6 px constant; no 6 px button token exists.
- Nit, fixed: a stale sentence in the patch header.

## For phase 15 / owner
- **String (V5, for `l10n/vi-overrides.jsonl`):** Sheets Header/Footer page labels "Preset", "Format", "Field" show
  in English in the Vietnamese UI.
- **Windows build slot hst5 was contaminated** (reported 21:20, S0's debugger is on it). My MSI q261120-201148-302c
  has 1,135 .ui files with a foreign `domain="hst-*"`, so dialogs I did not change partly lost Vietnamese. The phase
  10 MSI had 0. Windows layout evidence therefore uses the clean phase 10 MSI plus my hash-checked .ui overlay; the
  wizard hook is proven on my MSI (wizard strings intact). The final proof is phase 15's clean build.
- **`tests/runtime/data/dialog-layout-b.json`:** adds `function-wizard-tabs` (measures the Structure tab too).

## Concerns
1. Windows numbers for the .ui changes come from an overlay on the phase 10 MSI, not from a clean MSI of this branch
   (see the slot contamination above).
2. The three chart dialogs that need chart edit mode were checked only statically and through shared pages; the
   rest of the Pivot (layout, data field) and Chart wizard steps were not opened.
3. Housekeeping:
   - Display scaling on HST1 was set and restored by the runner (logged).
   - Every soffice and Xvfb (:241–:249) I started is stopped. `D:\hst-test\coatp12` was removed on HST1 and HST5;
     my HST5 turn was cancelled before it took the lock.
   - My cleanup script, adapted from phase 10's, also removed phase 10's leftover `C:\hst-test\ps\p10-*.ps1`
     copies on HST1/HST5.
   - Worktree `/home/wt/coat-p12` removed after the push. Linux evidence package q261120-210112-45fb is pinned.
   - Two logs of mine landed in plan folders by a cwd slip. Both were moved to `/data/hst-agents/coat-p12/`.
   - `ak plan phase update` has no record of phase 12 (foreign-key error), so the evidence is in plan.md and here.
