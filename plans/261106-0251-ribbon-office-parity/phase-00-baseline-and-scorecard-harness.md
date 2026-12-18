# Phase 00: Baseline after beta.5 and the scorecard harness

**Effort:** 4–5 days · **Stream:** shared (it blocks everything else) · **Depends on:** the beta.5 tag

## Context
- The plan was read from `origin/main` 6199dee. The beta.5 build tree has uncommitted ribbon work:
  the `PriorityMergedHBox::Resize()` rewrite (see `collapse-design.md` §1). The HST-command
  relocation (Macro VBA, Ngôn ngữ giao diện, USB Token, Kiểm tra cập nhật) is also being done in
  beta.5 by another agent.
- No work may run in `/home/office/upstream/libreoffice` until beta.5 has shipped. 1.0 work uses its
  own source tree, for example `/home/office/work/lo-1.0`, built from the lock plus the series.

## Files
- Create `tests/runtime/ribbon_scorecard.py`. It drives the runs and computes the scorecard in
  `plan.md`.
- Create `tests/runtime/ribbon-scorecard-widths.json`: the widths 1920, 1600, 1485, 1366, 1280,
  1279 and 1024, the apps, and the tabs.
- Create `tests/unit/test_ribbon_scorecard.py`. It tests the scoring arithmetic on fixtures.
- Read-only: `tests/runtime/check-ribbon-tabs.py` (reuse its AT-SPI helpers, as `check-ribbon-home-fit.py` does).

## Steps
1. After the beta.5 tag, create a fresh source tree for 1.0. Apply the series with
   `HST_LO_SRC=<tree> scripts/apply-patches.sh`, build, and record the hashes of the three
   `notebookbar.ui` files and `libmergedlo`.
2. Capture the baseline with every existing `check-ribbon-*.py` run (gtk3, Xvfb, vi_VN, 1485×900,
   scale 1 and 2). Store the evidence JSON under `build/` (do not commit it).
3. Write `ribbon_scorecard.py`:
   - **Structure and parity:** dump the live AT-SPI tree for each tab, then group, then command.
     Match it against `data/ribbon/office-parity.json` from phase 01.
   - **Scaling:** at each width, record the size state of every group (the caption is visible, a
     group button is shown, or the group is in "»"). Record the right edge of the groups against the
     banner slot.
   - **Visual:** pixel probes on screenshots, for example hover fill of a known button, the
     separator column, caption baseline, and the size of the Paste icon.
   - Output: a per-app and per-dimension score plus the total, in JSON and Markdown.
4. Record the baseline score. The rough expectation is 45–55 %; that number has not been measured
   yet, which is why this step exists.

## Validation
- The unit test passes. Two runs on the same build give the same score (±0).
- All current `check-ribbon-*.py` pass on the new tree before any 1.0 change lands.

## Risks
- AT-SPI timeouts and flaky Slides abort on close (INTEGRATION.md). Reuse the hardened runner: a
  private accessibility bus and tab selection through Selection.

## Rollback
- Only new test files are added. Delete them.
