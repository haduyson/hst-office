# Vietnamese utilities for HST Office 1.0.0-beta.5: implementation report

Date: 2026-11-06 (Asia/Saigon). Worktree `/home/wt-vnutil`, pushed to GitHub `main` as `c17d85a`, `086adad`, `7a45889`. Quality CI on GitHub passed for `7a45889`.

## What was built

- **Engine.** `python/hst_office/number_words.py` (Vietnamese) and `number_words_en.py` (English) are pure Python.
  - Defaults are "nghìn", "lẻ" and "bốn"; the options are "ngàn", "linh", "tư" and "en".
  - It handles "mốt", "lăm" and "mười"/"mươi" correctly. 1.000.001 reads "một triệu không trăm lẻ một".
  - Negative numbers read "âm …". Plain-number decimals read "phẩy" plus digits. Money sub-units are read as their own unit.
  - The first letter is capitalised. More than 15 integer digits raises an error. 10.000.000 đồng reads "Mười triệu đồng chẵn".
  - It also parses Vietnamese and English number text for the Writer command.
- **Sheets functions** DOCSO, DOCTIEN (unit and sub-unit arguments), BODAU, TACHHO and TACHTEN.
  - They are a Python add-in: `idl/XCalcFunctions.idl` is compiled with the build's `unoidl-write` into the committed `types/hst-calc-functions.rdb` by `scripts/build-calc-functions-rdb.py`, and described in `CalcAddIns.xcu`.
  - The help text is in Vietnamese. `CompatibilityName` makes .xlsx files store `DOCSO(…)`, and HST reads that back as the same function.
  - The .rdb is platform-neutral and packaged by `build-extensions.py`, so the same package works on Windows, macOS and Linux.
- **New patch `hst-calc-vietnamese-category.patch`.** It adds category 12 "Vietnamese" ("Tiếng Việt") to the Function Wizard and the Functions sidebar. Calc's category list is fixed in core code, so this could not be done in the extension.
- **"Đọc số thành chữ" dialog (Sheets).** It has fields for the source cell and the target cell (default: the cell to the right), number or money, unit preset or custom units, nghìn/ngàn, lẻ/linh, bốn/tư, and Vietnamese/English. It writes either plain text (the default, which Excel keeps) or a formula, and shows a live preview.
- **Writer "Đổi số thành chữ".** Same engine and options; it replaces the selected number.
- **Sheets commands:**
  - Bỏ dấu: text cells only, in place, one undo step.
  - Tách họ tên: two new columns "Họ đệm" and "Tên", with headers when the column has one.
  - Sắp xếp theo tên: Vietnamese alphabet and tone order, by given name and then family name. It also handles separate Họ đệm/Tên columns, and formats and formulas move with their rows.
  - Xóa dòng trống: in the selection or the used area, one undo step. Few blocks of blank rows use Calc's own Delete Rows on a multi-range selection, which keeps references exact. On plain data with many blocks it uses one stable sort plus one block delete: 50 000 rows take 1.5 s.
- **Date formats.** "ngày "dd" tháng "mm" năm "yyyy, "tháng "mm" năm "yyyy and dd-mm-yyyy are added as number formats, so they survive in .xlsx. The existing FormatDate command is unchanged.
- **Excel save warning.** The new patch `hst-save-format-check.patch` makes the core ask the optional extension service `org.hst.office.vi.SaveFormatCheck` (an XJob) right before storing, on Save, Save As and Save a Copy (not on PDF or EPUB export).
  - The warning reads "Microsoft Excel sẽ không hiểu các hàm riêng của HST Office…" and appears for Excel filters when cells use the HST functions.
  - "Đổi thành chữ rồi lưu" writes values to the saved file, and the open document gets its formulas back afterwards with no undo entry and in the saved state. A check box converts the open document too, as one undo step.
  - "Vẫn lưu" saves unchanged. "Hủy" or Esc saves nothing.
  - A core patch was needed because jobs on OnSave/OnSaveAs cannot cancel a save and cannot see the format chosen in Save As. Committed patches are byte-identical.
- **Menus and search.** The classic HST menu has a new submenu "Tiện ích tiếng Việt":
  - Sheets: Đọc số thành chữ, Bỏ dấu, Tách họ tên, Sắp xếp theo tên, Xóa dòng trống, and "Định dạng ngày tháng" with 4 formats.
  - Writer: Đổi số thành chữ.
  - No new label has "...". No OfficeNotebookBar entries were added.
  - FeatureSearch.xcu has keywords such as "doc so", "bo dau", "tach ten" and "xoa dong trong".
- **Help.** New page `help/tien-ich-tieng-viet.html`, linked from the index and from every page's navigation, explains the .xlsx behaviour. README and the beta.5 release notes are updated, and new strings use "Tệp tin".
- "VnTools" appears nowhere in code, labels, help, tests or commits; only plan and report files under `plans/` mention it.

## Dispatch URLs (the agreed contract with the ribbon task)

| URL | Command |
|---|---|
| `org.hst.office.vi:NumberToWords` | Sheets: "Đọc số thành chữ" dialog; Writer: replaces the selected number |
| `org.hst.office.vi:RemoveDiacritics` | Bỏ dấu |
| `org.hst.office.vi:SplitName` | Tách họ tên |
| `org.hst.office.vi:SortByGivenName` | Sắp xếp theo tên |
| `org.hst.office.vi:DeleteBlankRows` | Xóa dòng trống |
| `org.hst.office.vi:FormatDate` | dd/mm/yyyy (existing command, unchanged) |
| `org.hst.office.vi:FormatDateLong` | ngày dd tháng mm năm yyyy |
| `org.hst.office.vi:FormatMonthYear` | tháng mm năm yyyy |
| `org.hst.office.vi:FormatDateDash` | dd-mm-yyyy |

`hst-ribbon-extensions-tab.patch`, now on main, uses exactly these URLs.

## Tests

- **Unit tests** `tests/unit/test_number_words.py` (14 tests) and `tests/unit/test_vietnamese_utilities.py` (13 tests): all pass. They cover:
  - round numbers, 105, 1.000.001, 1.000.000.005, negatives, decimals, 0.1+0.2, the 15-digit limit, đồng/xu, custom units, English;
  - number-text parsing, the formulas the dialog writes, BODAU, TACHHO and TACHTEN, Vietnamese order;
  - blank-row runs at 50k rows, header and name-column detection;
  - the add-in contract: the xcu matches the IDL, the .rdb contains the IDL names, and the manifest registers the .rdb before the component.
- **Runtime test** `tests/runtime/check-vietnamese-utilities.py`, using Xvfb on :94: 44 of 44 checks pass. It covers:
  - functions set through the API and typed into a cell, category 12, the error for 1E15, and that all 9 URLs resolve;
  - every command and each command's undo;
  - Xóa dòng trống on 50 000 rows (1.5 s, the fast way) and on 3 000 rows with `=SUM` (exact way, the reference is updated);
  - both dialogs, including formula output;
  - the .xlsx warning: Hủy, Vẫn lưu (the file keeps `DOCSO(105)`), Đổi thành chữ rồi lưu (the file has text, the document keeps its formulas and is unmodified), the in-document check box plus undo, and Ctrl+S;
  - the HST menu in Sheets and in Writer, read through AT-SPI.
- **Local quality suite** `scripts/ci-quality.sh`: 84 commands, 0 failures. Quality CI on GitHub succeeded.
- **Patch checks:**
  - A fresh tree extracted from the pinned tarballs took the full series (`apply-patches.sh`) and then gave `--check` = 0.
  - `check-access-keys.py --strict` = 0.
  - `apply-patches --check` on the shared tree fails with "inconsistent tree" because of `hst-ribbon-extensions-tab.patch`: the shared tree has an older version of the ribbon agent's patch applied, not the one on main. My two patches are applied there and built (sc, sfx2, extension).
- **Screenshots** (light mode) are in `/tmp/claude-0/-home-office/9b7a3a59-b584-43cf-95a7-4b248497ec7a/scratchpad/vn-utilities/`: `doc-so-thanh-chu.png`, `doc-so-thanh-chu-cong-thuc.png`, `doi-so-thanh-chu-writer.png`, `canh-bao-luu-xlsx.png`, `menu-hst-sheets.png` and `menu-hst-writer.png`.

## Commits

- `c17d85a` feat(sheets): Vietnamese utilities: number words, DOCSO/DOCTIEN/BODAU/TACHHO/TACHTEN and sheet commands
- `086adad` docs(help): Tiện ích tiếng Việt page, with how .xlsx files keep the Vietnamese functions
- `7a45889` test(runtime): Vietnamese utilities in a running HST Office

## Limits

- Tested on Linux only. The patches and the .rdb are platform-neutral, but Windows and macOS builds still have to pick up the two new patches.
- Excel's behaviour was not checked in real Excel. Saved .xlsx files carry the cached result plus `DOCSO(…)`, and Excel shows `#NAME?` once it recalculates.
- Bỏ dấu rewrites a cell's text, so formatting inside a cell (mixed bold within one cell) is lost; cell-level formatting stays.
- Xóa dòng trống uses the fast way only on plain data with more than 300 blocks: no formula on the sheet, no formula or named range elsewhere naming it, no notes, drawings, conditional formats or hidden rows. Manual row heights do not follow sorted rows. Every other sheet uses the exact way, which can be slow with tens of thousands of separate blocks (about 90 s for 16 667 blocks).
- The convert-to-text cell lookup matches function names in formula text, so a text literal such as `"DOCSO("` inside another formula also counts.
- On the save warning, a cell whose result is an error keeps its formula.
- The API shows formulas with the programmatic name `ORG.HST.OFFICE.VI.CALCFUNCTIONS.DOCSO(…)`; the cell input line and .xlsx files use `DOCSO(…)`.

## Unresolved questions

1. The shared build tree carries other agents' unpushed patch versions, so `apply-patches --check` there is not 0. Should the orchestrator re-sync the tree to main?
2. Should the HST menu keep "Tiện ích tiếng Việt" after "Ngôn ngữ giao diện"? The configmgr name order forced renumbering the last four nodes (m9–m12 to m10–m13).
