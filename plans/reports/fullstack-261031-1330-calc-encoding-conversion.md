# Calc encoding conversion ("Chuyển mã" in Sheets) - 261031

Commit 3b0d318 on main (pushed).

## Behaviour
- ConvertEncoding in Calc: selection = cell / range / several ranges / whole cols-rows (clipped to used area, overlaps made disjoint).
- Single active cell: dialog check box "Chuyển toàn bộ trang tính?" (off = active cell only). Check box "Chuyển cả tên trang tính và ghi chú" (default off).
- Same wizard as Writer (TCVN3, VNI; no VIQR in encoding-maps.json). Explicit source choice kept.
- Only string cells (queryContentCells STRING) are written; formulas/numbers/dates/empty never touched; formulas counted and reported.
- Fonts: uniform-font blocks (getPropertyState AMBIGUOUS_VALUE halving) -> font_policy (.VnTimeH upper rule included) -> Times New Roman/Arial.
- Rich text (edit cells, CellFlags.FORMATTED) converted per run via rewrite_portion (extracted from encoding_writer); cell-level font change skipped on those cells (it strips in-cell formatting).
- Bulk: getDataArray -> TextConverter (memoised) -> setDataArray per vertical run; chunks of 10k cells; status-bar progress.
- Single undo step "Chuyển mã"; summary "Đã chuyển N ô văn bản, bỏ qua M ô công thức" (+ Unicode-skipped, names/notes counts).
- Refusals: read-only, protected sheet, non-cell selection.

## Files
New: encoding_calc.py (183), encoding_calc_ranges.py (105, pure), convert_calc_action.py (59), tests/unit/test_encoding_calc_ranges.py, tests/runtime/check-convert-calc.py.
Edited: wizard_convert.py (calc options), actions.py (2-line hook), encoding_writer.py (rewrite_portion extracted, behaviour same), locales vi/en (own keys only), help/chuyen-ma.html (Calc section, Vietnamese).

## Tests
- unittest discover tests/unit: 212 OK (includes 11 new range/grid tests).
- Runtime (Xvfb :86 tracked task, soffice as hstbuild, both stopped after): 21/21 PASS: TCVN3 + VNI cells, fonts, formula text/number/text-number/Unicode untouched, rich bold kept, whole column, whole sheet + sheet name + note, single undo step titled "Chuyển mã", undo/redo, wizard builds + previews. 100,000 VNI cells: 4-8 s convert (remote bridge), undo 1 s.
- ci-quality.sh: 30/31 commands pass; the one failure is the access-key collision check of the LibreOffice menus (Writer/Calc menu mnemonics), unrelated to these files. Python modules all < 199 lines.
- Codex (gpt-6-astra) wrote the unit tests and help text; I reviewed and ran them.

## Notes
- Runtime test runs the command module from repo sources against the live office; the modal wizard is stubbed. The bundled extension in instdir was not rebuilt, so the real menu click path was not exercised.
- Profiling finding: mixed-font range returns the default font name, not empty (hence getPropertyState); EDITATTR=256 flag finds nothing, FORMATTED=512 selects edit cells.
- Formulas with string literals are not converted, only reported (counts all formula cells in the target).

Status: DONE_WITH_CONCERNS
Summary: Calc conversion implemented, tested at runtime and pushed.
Concerns: ci-quality access-key check fails independently; real menu->wizard click not run against a rebuilt bundled extension; formula count includes all formula cells, not just those with legacy literals.
