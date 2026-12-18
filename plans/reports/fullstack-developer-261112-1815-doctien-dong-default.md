# DOCTIEN: default reads whole đồng (no "xu")

Branch `feat/doctien-dong-default` @ 4eeafa8, pushed (worktree `/home/wt-doctien-dong`, from origin/main 64ca41f). Not merged to main.

## Outcome
- `read_money` (DOCTIEN, dialog, Writer command): Vietnamese default sub-unit is now none. `=DOCTIEN(A1)` and the dialog
  default preset read whole đồng. English default unchanged (dollar/cent).
- Rounding: existing behaviour for sub_unit "" is `Decimal.quantize(1, ROUND_HALF_UP)` on the decimal text of the value
  (float -> 15 significant digits first) = round half up, away from zero for negatives. Not truncation, not banker's.
  Kept as is. 1000.4 -> "Một nghìn đồng chẵn"; 1000.5 -> "Một nghìn không trăm lẻ một đồng chẵn"; 2.5 -> 3;
  0.5 -> "Một đồng chẵn"; -0.4 -> "Không đồng chẵn"; -0.5 -> "Âm một đồng chẵn".
- Explicit xu still works: `=DOCTIEN(A1;"đồng";"xu")` reads xu (old spreadsheets with that formula unchanged).
  Plain `=DOCTIEN(A1)` now reads whole đồng (owner's wish; documented in help).
- Dialog: preset "đồng / xu" -> "đồng" (PRESETS[0] = ("đồng", "")); "dollar / cent" unchanged; "Tùy chỉnh" + typing
  "xu" in "Đơn vị lẻ" still gives xu.
- `formula()` defaults now come from `number_words.DEFAULT_UNIT/DEFAULT_SUB_UNIT` (vi) and `number_words_en` (en):
  default choice -> `=DOCTIEN(A1)`; "đồng"+"xu" -> `=DOCTIEN(A1;"đồng";"xu")`; with options -> `"đồng";"";"ngàn"`.

## Files
- extensions/hst-vietnamese-tools/python/hst_office/number_words.py (DEFAULT_UNIT/DEFAULT_SUB_UNIT, docstring)
- extensions/hst-vietnamese-tools/python/hst_office/number_words_choice.py (defaults from constants)
- extensions/hst-vietnamese-tools/python/hst_office/utilities_texts.py (preset label + PRESETS)
- extensions/hst-vietnamese-tools/CalcAddIns.xcu (function + đơn_vị_lẻ descriptions, vi/en)
- extensions/hst-vietnamese-tools/help/tien-ich-tieng-viet.html and website/office.hasontech.vn/huong-dan/tien-ich-tieng-viet/index.html
  (new examples, rounding rule, how to get xu, compatibility note, dialog preset note)
- tests/unit/test_number_words.py (default whole đồng + rounding incl. negatives, explicit xu, English cents default,
  formula emission, presets)

## Gates
- `unittest -p 'test_number*'`: 17 OK. Full tests/unit: 1270 tests OK (10 skipped).
- check-authored-lines: 0 failures (number_words.py 197 lines). build-extensions + check-extensions: PASS.
  check-doc-links: ok. CalcAddIns.xcu parses.
- check-templates not run: no template/data file uses DOCTIEN (grep of templates/, data/ and .ods/.ots content.xml).
- Runtime GUI checks (tests/runtime) use integer amounts; their expectations are unchanged (not run here).

## Not done / notes
- No release-notes entry: there is no 1.0.2 notes file on main yet and version_* files belong to another agent.
  Suggested line for the next release notes: "DOCTIEN và Đọc số thành chữ mặc định chỉ đọc tới đồng (làm tròn); muốn
  đọc xu, ghi `=DOCTIEN(A1;"đồng";"xu")` hoặc chọn Tùy chỉnh."

## Unresolved questions
- None blocking. Owner may want to confirm away-from-zero rounding for negatives (-0.5 -> âm một đồng) — standard
  commercial rounding, chosen to match existing behaviour.
