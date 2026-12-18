# Phase 07: Writer command parity with Word

**Effort:** 12–15 days · **Stream:** B (content) · **Depends on:** 01. Lands before each re-run of 03. Icons for new commands come from 10.

## Context
- The command-by-command list is in `gap-inventory.md` § Writer. Every `missing` item marked
  feasible is added on its Office tab and group. Every `elsewhere` item is moved to, or duplicated
  on, its Office place; nothing is removed from the tab menus (≡). `infeasible` items are listed,
  not built.
- The HST-command relocation (VBA, UI language, USB Token, update check) is **done in beta.5, in
  progress by another agent**. This phase only re-checks it in the scorecard.

## Files (new patch `hst-ribbon-parity-writer.patch`, placed after `hst-ribbon-contextual.patch` and before `hst-ribbon-scale-ui.patch`)
- Edit `sw/uiconfig/swriter/ui/notebookbar.ui`: groups and buttons per the inventory, with IDs
  `btnHst*` so that `check-ribbon-tabs.py` checks the dispatch of each.
- Edit `translations/source/vi/sw/messages.po`: new captions and tab names inside the patch, the
  same pattern as `hst-ribbon-tabs.patch`.
- Edit `officecfg/registry/data/org/openoffice/Office/UI/WriterCommands.xcu`, only where a ribbon
  label must differ from the menu label (`ContextLabel`/`TooltipLabel`), plus `vi-overrides.jsonl` lines.
- New contextual tab **Đầu trang & Chân trang** (Header & Footer, UNVERIFIED Vietnamese) on the
  header/footer cursor context:
  - add `Context::HeaderFooter` to `include/vcl/EnumContext.hxx` and `vcl/source/window/EnumContext.cxx`;
  - report it from Writer's text shell when the cursor is in a header or footer
    (`sw/source/uibase/shells/textsh.cxx`/`basesh.cxx`, UNVERIFIED exact place);
  - extend `sfx2/source/notebookbar/SfxNotebookBar.cxx`, which `hst-ribbon-contextual.patch`
    already patches; this hunk goes after it.
- New **Trợ giúp** tab (Help): `.uno:HelpIndex`, the HST report-a-bug command (beta.5), `.uno:About`,
  `.uno:TipOfTheDay`, and the update check (placed by beta.5).
- Edit `sfx2/source/notebookbar/HstKeyTipTable.hxx` (owned by stream B): letters for new commands,
  following Office where documented.
- Edit `l10n/access-keys-snapshot.json`: regenerate it, and fix duplicates through
  `vi-overrides.jsonl` (move `~` only).

## Steps
1. For each tab in Word order (Home, Insert, Design, Layout, References, Mailings, Review, View,
   Help, then the contextual tabs), apply the inventory rows.
2. Each new button gets: the UNO command, an icon key (alias or a new glyph request to phase 10),
   the Vietnamese label, scaling hints, and a keytip.
3. Regenerate the scale patch (phase 03 owner) and the access-key snapshot, then run the checks.

## Validation
- `scripts/ribbon/check-office-parity.py`: Writer parity score at or above the target in plan.md.
- `check-ribbon-tabs.py`: tab order and names, and every `btnHst*` dispatches.
- `check-ribbon-contextual.py` gains Header & Footer: the tab appears when the cursor enters a
  header and is gone when it leaves; the height is unchanged.
- Strict access-key check is clean. `check-ribbon-keytips.py` shows no prefix clashes on the new tabs.

## Risks
- **Medium:** the new `EnumContext` value touches vcl, sfx2 and sw. Missing context reporting means
  the tab never shows. Mitigation: a runtime test, and the fallback that the tab menu still offers
  the commands.
- **Medium:** the tab strip gets crowded: adding Help (and Draw, if approved) makes the strip wider
  than 1366 − banner. The tab strip sits above the banner row, so the banner does not narrow it;
  measured in phase 11.

## Rollback
- Remove `hst-ribbon-parity-writer.patch`, regenerate 03, and restore the snapshot.
