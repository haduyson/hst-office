# Phase 1 — Data: source, staging, data source, metadata

## Files (owned)
- `extensions/hst-vietnamese-tools/python/hst_office/mail_merge_source.py` — read .xlsx/.xls/.ods/.csv through a hidden Sheets document (CSV: UTF-8 or
  detected legacy charset, separator guess, all columns as text so leading zeros stay); sheet names.
- `extensions/hst-vietnamese-tools/python/hst_office/mail_merge_table.py` (pure) — header cleanup (empty/duplicate → "Cột n"), row keys, Vietnamese
  sort (column / given name), search, checked rows, computed columns ("… (bằng chữ)", "… (tiền bằng chữ)").
- `extensions/hst-vietnamese-tools/python/hst_office/mail_merge_store.py` — staging .ods (unique file per write, old ones removed), data source
  "HST Trộn thư <id>" (calc driver) registered under `$(user)/hst/mail-merge/<id>/`, document metadata
  (user-defined property `HSTMailMerge`), document's current data source (DocumentSettings).

## Steps
1. Pure table logic + unit tests. 2. Source reader. 3. Store/registration. 4. Probe on the local build.

## Validation
Unit tests; runtime probe: staging columns typed (VARCHAR phone, DECIMAL amount, DATE birthday).

## Risk / rollback
Profile-local files only; deleting `user/hst/mail-merge` and the registration resets everything.
