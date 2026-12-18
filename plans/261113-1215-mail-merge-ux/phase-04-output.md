# Phase 4 — Output

## Files (owned)
- `extensions/hst-vietnamese-tools/python/hst_office/mail_merge_output.py` — re-stage, then `com.sun.star.text.MailMerge`: one merged document (edit,
  print → print dialog on it), separate PDF (`writer_pdf_Export`) / DOCX (`MS Word 2007 XML`) named from
  the computed file-name column, email (OutputType MAIL with the engine's SMTP settings).

## Validation
Runtime: 3 checked of 4 → 3 PDFs named by pattern; merged document text matches preview.
