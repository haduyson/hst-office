# Phase 5 — Commands, ribbon, help, tests

## Files (owned)
- `extensions/hst-vietnamese-tools/python/hst_office/mail_merge_handler.py` + `extensions/hst-vietnamese-tools/python/hst_office/mail_merge_commands.py` — protocol `org.hst.office.mailmerge:`
  (Recipients, EditRecipients, InsertField, FieldFormat, Preview, First, Prev, Next, Last, Record, Find,
  Finish) with status (preview check state, "Bản ghi n / N" label, enabled states).
- Shared, append-only: `hst_office_component.py` (one service line), `ProtocolHandler.xcu` (one node).
- `patches/libreoffice/hst-ribbon-mail-merge.patch` (new, appended to `series`): Gửi thư tab groups in
  `sw/uiconfig/swriter/ui/notebookbar.ui` + vi strings in `translations/source/vi/sw/messages.po`.
- `extensions/hst-vietnamese-tools/help/tron-thu.html` + index link.
- `tests/unit/test_mail_merge_*.py`.

## Validation
unittest, scripts/l10n/check-access-keys.py --strict, fresh-apply exit 0, runtime screenshots of the tab.
