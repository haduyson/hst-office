# Phase 05: Dialog launchers (↘) and KeyTips for groups and launchers

**Effort:** 5–7 days · **Stream:** A for the structure; B owns the key letters in `HstKeyTipTable.hxx` · **Depends on:** 03 (caption row exists), 10 (launcher glyph)

## Context
- Office puts a launcher in the caption corner of groups that have a full dialog. The list per app
  is in `gap-inventory.md` § Dialog launchers.
- A launcher is a normal `GtkToolButton` with an `action-name` inside a `sfxlo-NotebookbarToolBox`.
  It gets dispatch, enable state and tooltip from the command. No new C++ is needed beyond paint
  (phase 04) and layout (it sits in the `HstRibbonGroup` caption row).
- Targets exist for every planned launcher except Clipboard (checked against the UNO command list):
  - Writer: Clipboard → none. Office opens the Office Clipboard pane, a multi-item clipboard history
    that LibreOffice does not have. Either omit this launcher or map it to `.uno:PasteSpecial`
    (open question Q6),
    Font → `.uno:FontDialog`, Paragraph → `.uno:ParagraphDialog`, Styles → `.uno:DesignerDialog`
    (Styles deck), Page Setup → `.uno:PageDialog`, Footnotes → `.uno:FootnoteDialog`,
    Table of Contents → `.uno:InsertMultiIndex`.
  - Sheets: Font, Alignment and Number → `.uno:FormatCellDialog` (each opens its own tab; needs a
    tab-id parameter, see Steps), Page Setup → `.uno:PageFormatDialog`.
  - Slides: Font → `.uno:FontDialog`, Paragraph → `.uno:ParagraphDialog`, Drawing → `.uno:FormatArea`.

## Files
- Create `data/ribbon/launchers.json`: app, tab, group, command, tooltip in vi, keytip. The phase 03
  generator reads it.
- Edit `scripts/patches/generate-ribbon-scale.py`: emit the launcher in the caption row.
- Edit `sfx2/source/notebookbar/HstRibbonKeyTips.cxx`, **stream A**:
  - launchers and collapsed group buttons get tips;
  - tips are placed at the caption-row corner.
- Edit `sfx2/source/notebookbar/HstKeyTipTable.hxx`, **stream B**:
  - new table `GROUP_KEYS`, for example Word Home Font `FN` and Paragraph `PG`, all marked UNVERIFIED
    until checked against Office;
  - launcher keys;
  - extend `tests/unit/test_ribbon_keytip_table.py` with no-prefix-clash checks.
- Sheets "open on a tab" (opening Format Cells on the Font, Alignment or Number tab): check
  `.uno:FormatCellDialog` for a page argument. If it has none, add an optional `PageId`/tab argument
  in `sc/source/ui/view/cellsh1.cxx` (UNVERIFIED that it is needed). The fallback is the dialog's
  last-used tab, which is already the LibreOffice behaviour.

## Validation
- `check-ribbon-keytips.py` is extended: Alt, H, then FN opens the Font dialog; no tip prefix clash
  on any level, including collapsed states at 1024 px.
- `check-ribbon-tabs.py` is extended: every launcher resolves to a dispatch in its module.
- Strict access-key check is clean.

## Risks
- **Medium:** the caption row adds height. The launcher is 12×12 px inside the existing caption
  line height; `check-ribbon-tabs.py` pins the height.

## Rollback
- Empty `launchers.json` and regenerate. KeyTips ignore launchers that are absent.
