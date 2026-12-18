# Phase 08: Sheets command parity with Excel

**Effort:** 10–12 days · **Stream:** B · **Depends on:** 01. Can run in parallel with 07 and 09: they touch different files, and only the shared snapshot is serialized.

## Context
- The list is in `gap-inventory.md` § Sheets.
- Contexts that exist already: `Pivot`, `Sparkline`, `Chart`, `Graphic`, `Draw`
  (`include/vcl/EnumContext.hxx`).
- No Cell Styles gallery yet. Excel Home → Styles → Kiểu Ô becomes a dropdown with the
  `.uno:StyleApply` controller (Calc cell styles) plus the Calc preset styles.

## Files (new patch `hst-ribbon-parity-calc.patch`, same series position as the Writer one)
- Edit `sc/uiconfig/scalc/ui/notebookbar.ui`, `translations/source/vi/sc/messages.po`, and
  `CalcCommands.xcu` labels where needed.
- New contextual tabs **PivotTable Analyze** and **Design** (Vietnamese UNVERIFIED) on
  `Context::Pivot`. They use the existing commands: `RecalcPivotTable`, `DeletePivotTable`,
  `DataDataPilotRun`, plus filter and subtotal commands.
- Formulas tab: a Function Library split into categories. Each category button opens the Function
  Wizard (`.uno:FunctionDialog`) pre-filtered, if the dialog takes a category argument (UNVERIFIED).
  Otherwise one button per category opens the wizard and the category is chosen by hand; this is
  marked "partial" in the inventory.
- Data tab: Get & Transform equivalents are the existing data provider and data stream commands;
  Forecast Sheet and Data Types are infeasible.
- New **Trợ giúp** tab, the same as Writer.
- Shared: `HstKeyTipTable.hxx`, `vi-overrides.jsonl`, `access-keys-snapshot.json`. These are stream
  B files; edit them serially with 07 and 09, one commit per app.

## Validation
- Same as phase 07, with Sheets in place of Writer. `check-ribbon-home-fit.py`: Number group
  visible at 1366 px.
- `check-ribbon-contextual.py`: the pivot tabs appear when the cursor is in a pivot table.

## Risks
- **Medium:** Sheets Home is the widest Home tab (7 groups). The ladder must keep Font, Alignment and
  Number at `M` at 976 px. If it cannot, show it as a scorecard fail; do not drop commands.

## Rollback
- Remove `hst-ribbon-parity-calc.patch` and regenerate.
