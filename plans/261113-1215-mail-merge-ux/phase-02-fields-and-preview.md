# Phase 2 — Fields, formats, preview

## Files (owned)
- `extensions/hst-vietnamese-tools/python/hst_office/mail_merge_format.py` (pure) — format kinds (auto, number, number2, date, date_long, words,
  money_words, text), vi-VN format codes, Python rendering for preview (1.234.567; 07/03/1985;
  "ngày 07 tháng 03 năm 1985"; words via number_words with the file/user defaults).
- `extensions/hst-vietnamese-tools/python/hst_office/mail_merge_fields.py` — insert a database field at the cursor with its format; read/change format
  of the selected field; preview on/off (write `Content`, undo locked); restore "<Cột>".

## Validation
Unit tests for the formats; runtime: engine merge output equals preview text.
