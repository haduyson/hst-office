# Phase 6 — Full redesign (owner: everything in 1.0.2)

## Files (owned)
- Pure: `extensions/hst-vietnamese-tools/python/hst_office/mail_merge_address.py` (roles, block, greeting), `mail_merge_rules.py` (conditions, skip, computed
  columns), `mail_merge_check.py` (Kiểm tra lỗi), `mail_merge_table.py` (staging extra columns).
- UNO: `mail_merge_menu.py` (PopupMenuController), `mail_merge_context.py`, `mail_merge_design_commands.py`,
  `mail_merge_finish_commands.py`, `mail_merge_list_commands.py`, `mail_merge_addressbook.py`, dialogs
  `mail_merge_address_dialog.py`, `mail_merge_rule_dialog.py`, `mail_merge_list_editor.py`, texts
  `mail_merge_texts_design.py`.
- Registration: `Controller.xcu` + manifest line + component line.
- Ribbon: regenerated `hst-ribbon-mail-merge.patch` (Tạo compact; Start ▾, Recipients ▾, Insert ▾ split, Rules ▾,
  Finish ▾, Check); fits next to the banner at 1500 px.
- l10n: `l10n/vi-overrides.jsonl` (captions + wizard fixes; applied after the patches, so the .po hunk alone is not
  enough).
- Help: `help/tron-thu.html` rewritten; tests `tests/unit/test_mail_merge_design.py`.

## Validation
Unit tests; runtime probes on the 1.0.2-batch4 .deb (menus, list editor → .xlsx, address book, block, greeting,
rules, Hỏi prompt, check, merged output); fresh-apply 0; apply-overrides on a full vi tree (no "Tuổi tác",
"phối thư", "Cơ sở dữ liệu Exchange" left in sw).
