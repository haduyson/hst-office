# Number words: remember the last choice, read a column, per-file default unit

All three items are built and pushed. Branch: `feat/number-words-range-defaults`, commit `4bfedab`, from `origin/rc/1.0.2-batch2`. Worktree: `/home/wt-number-words`. Nothing was pushed to main and no CI was dispatched.

Items 1 and 2 match the brief. Item 3 follows the 08:59 scope note: the file > user > program resolution is its own pure-Python module, `number_words_defaults.py`. It is not wired into DOCSO()/DOCTIEN(), which are unchanged, and there is no Options page yet.

## Files (all under `extensions/hst-vietnamese-tools/` unless noted)

New:
- `python/hst_office/number_words_defaults.py` (48 lines): the pure resolver. `resolve(*layers)` takes the layers highest first. Each layer is checked entry by entry, and a unit always comes with its own sub-unit. There is no UNO import, so the add-in functions can use it later.
- `python/hst_office/number_words_prefs.py` (50 lines): the user layer. Reads and writes `/org.hasontech.hstoffice.NumberWords` with the same ConfigurationProvider pattern as `default_apps.py`.
- `numberwords.xcs` (new schema, added to `META-INF/manifest.xml`): Money, Unit, SubUnit, Thousand, Odd, Four, Language, Formula. Its defaults are the program defaults ("đồng", no "xu").
- `python/hst_office/number_words_file_default.py` (65 lines): the file layer. Stores `HST.DocTien.DonVi` and `HST.DocTien.DonViLe` as removable user-defined properties. It writes only when the value changes and reports failure instead of raising.
- `python/hst_office/number_words_range.py` (67 lines): pure planning (address parsing, cutting at the used area, overlap check, the per-row plan, per-row formula references).
- `python/hst_office/number_words_calc.py` (95 lines): the UNO side in Sheets (selection fields, resolving source and target, reading cells, writing).

Changed:
- `number_words_action.py` (128 lines) and `number_words_dialog.py` (128 lines).
- `utilities_texts.py`: new messages. The output label "Chữ (giữ nguyên khi mở bằng Excel)" became "… bằng phần mềm khác" to follow the no-product-names rule.
- `help/tien-ich-tieng-viet.html`: two short paragraphs plus the "Ghi đè" step.

Tests:
- `tests/unit/test_number_words_range_defaults.py` (new, 16 tests): precedence, damaged layers, profile load/save with a mock, the schema matching the keys and manifest, address/clip/overlap/plan, the 15-digit guard, formula arguments, and file-default store/remove/failure with a fake property container.
- `tests/runtime/vietnamese_utilities_number_words.py` (new) and `check-vietnamese-utilities.py`: wire in the new step.
- `tests/runtime/vietnamese_utilities_dialogs.py`: the second dialog run now needs a second Return, because its target cell already holds data.

## Behaviour
- **1, remember the last choice.** Saved only when the user clicks Chèn or Thay thế. Writer saves everything except text/formula, so it never resets the Sheets output choice. Source and target cells are not remembered.
- **2, a selected range.** I chose to refuse a multi-column selection with a clear message. The column right of the first selected column is inside the selection itself, so writing there would overwrite the user's own data.
  - A single column writes row by row into the column to its right, starting at the "Ghi vào ô" cell.
  - A whole selected column stops at the last row with data.
  - Empty cells are left alone. Non-numbers and numbers over 15 digits are skipped and counted, then reported as "Đã ghi N ô, bỏ qua M ô …".
  - If any target cell holds data, the dialog stays open, shows a red notice with the count, and the button becomes "Ghi đè". The next click writes. Any change to the fields clears the notice.
  - The whole column is one undo step. The preview shows the first cell.
  - Also refused: a target overlapping the source, and a target column without enough rows.
  - A single cell keeps the old error messages.
- **3, file default.** Checkbox "Dùng làm mặc định cho tệp này". Ticking it stores the unit pair in the file; clearing it on a file that has a default removes the default.
  - When the dialog opens, the file's unit beats the user's last choice, which beats the program default.
  - The hint "Đang dùng mặc định của tệp" shows while the unit fields equal the file's default.
  - Formulas spell out non-default units, e.g. `=DOCTIEN(S1;"đồng";"xu")`, so the result never depends on the property.

## Verification
- Full unit suite: 1364 tests OK (10 skipped), run with nice.
- check-authored-lines: 59 files, 0 failures. check-doc-links: ok. build-extensions plus check-extensions: PASS.
- Runtime, using the batch2 .deb with the rebuilt .oxt swapped in, under Xvfb :147:
  - 51 PASS, 0 FAIL.
  - New checks that passed: the dialog reopens with the last choice; a column writes DOCTIEN only on number rows; the notice keeps the dialog open; one undo restores every target; the file-default formula spells out its units; the document properties are set.
  - The file default survives saving as .xlsx and as .ods, both for ("đồng","xu") and for ("USD","") with an empty sub-unit. That settles the .xlsx custom-property question.
  - The hint check was skipped: the bundled Python has no `pyatspi`. The screenshot shows the hint is displayed.
  - The run stops at the existing classic-menu step for the same `pyatspi` reason, so its Writer step did not run.
  - A separate Writer check passed: a remembered "ngàn" was applied, the profile saved money=true, and the remembered formula setting was left alone.
- I stopped the Xvfb I started and the soffice instances exited. The .deb extraction and profiles are deleted; only logs, screenshots and the built .oxt remain under `/data/hst-agents/number-words/` (8.8 MB).

## Issues found
- **Undo after writing a block.** In my measurement, a block written with `setDataArray`/`setFormulaArray` inside one undo step is undone only partly: one Undo restored only one cell of a two-cell block and left a one-cell block in place. That is why this feature writes cell by cell; per-cell writes undo fully. `vietnamese_calc.py` (Bỏ dấu, Tách họ tên) writes blocks with `setDataArray`, and its runtime undo check looks at a single cell only, so multi-cell undo there may be partial. I did not change it; it is worth a separate check.
- **"Đơn vị tiền" list.** The list does not switch to "Tùy chỉnh" while the user types a unit; it only follows the unit fields when the dialog opens. This was already the behaviour before my change.

Status: DONE_WITH_CONCERNS
Summary: Remember-last-choice (Sheets and Writer), column-range writing with an in-dialog overwrite confirmation and one undo step, and the per-file default unit (round-trip through .xlsx and .ods checked at runtime) are implemented on a separate pure resolver, and the branch is pushed.
Concerns/Blockers: Waiting on the owner's decision about DOCSO/DOCTIEN following the defaults and about the Options page. Block writes with `setDataArray` may undo only partly (could affect `vietnamese_calc.py`). The hint and menu runtime checks need `pyatspi`, which the bundled Python lacks.

---

# Follow-up: owner decision A1 (09:21)

All four points are done and pushed. Commit `2347a33` on `feat/number-words-range-defaults`. Nothing was pushed to main and no CI was dispatched.

## 1. Options page "Đọc số và tiền"
- New page under Tools > Options > HST Office. Files: `dialogs/NumberWords.xdl`, `python/hst_office/number_words_options.py`, a new leaf in `OptionsDialog.xcu` and a new service in `hst_office_component.py`.
- Two columns: DOCSO (hàng nghìn, số 0, số 4, ngôn ngữ) and DOCTIEN (the same four plus Đơn vị and Đơn vị lẻ). OK saves; Cancel keeps the old values.
- The values are stored in the `numberwords.xcs` node. Its keys changed to Money, Formula, Unit, SubUnit, MoneyOptions and NumberOptions; options are stored as the same option text DOCSO/DOCTIEN accept, for example "ngàn linh".
- **Decision to confirm:** the page and the dialog's "remember last choice" edit the same user default. The dialog writes back what it used, but only for the kind it read (numbers or money), and Writer never changes the text/formula choice. I did not keep a separate last-choice layer, because then a change made on the page would seem to have no effect once a last choice existed.

## 2. Per-file default for numbers and money
- Numbers: `HST.DocSo.CachDoc`. Money: `HST.DocTien.DonVi`, `HST.DocTien.DonViLe`, `HST.DocTien.CachDoc`.
- The checkbox stores or removes the group (numbers or money) currently shown in the dialog.
- In the dialog, numbers and money keep their own reading options. Switching "Đọc thành" shows the other kind's options and file-default state. This was checked at runtime.

## 3. DOCSO()/DOCTIEN() follow the file default
- **Mechanism.** The IDL now has `XPropertySet Document` as the first parameter of `docso` and `doctien`. Calc treats an XPropertySet parameter as its hidden caller argument (`sc/source/core/tool/addincol.cxx`, `SC_ADDINARG_CALLER`). It passes the calling document and leaves the parameter out of the visible arguments; the visible ones are still matched to `CalcAddIns.xcu` by name. So the formula syntax and the argument count are unchanged.
- **Type library.** I rebuilt the .rdb with `scripts/build-calc-functions-rdb.py` using `/home/office/upstream/libreoffice/instdir`, read-only. That toolchain reproduces the old .rdb byte for byte from the old IDL, and `--check` now passes.
- **Saved files still work.** Files saved by the previous build (.ods and .xlsx with DOCSO/DOCTIEN, including an old file default) load in the new build. After a full recalculation every formula reads as before with no error; only the existing 15-digit case is an error, as designed.
- **Rules, in the pure module `number_words_defaults.py`:**
  - An argument written in the formula always wins. An empty `""` counts as written.
  - A left-out unit takes the file's unit and sub-unit together; a written sub-unit still wins.
  - A written unit never picks up the file's sub-unit.
  - A left-out options argument takes the file's options for that kind.
  - With no file default, the program default applies ("đồng", no xu).
  - The user default is never read; a runtime check confirms the user's default does not reach a cell.
- **Formulas the dialog writes.** It writes the shortest formula that reads exactly like its preview under the file's default (counting the default it is about to store). For example, with a file default of "đồng"/"xu", a program-default choice gives `=DOCTIEN(A1;"đồng";"";"")`.
- **Recalculation.** Changing the properties does not recalculate by itself; I confirmed this at runtime. When the dialog stores or removes a file default it calls `calculateAll()`. After a change made elsewhere (File > Properties), the user presses Ctrl+Shift+F9. This is documented in the help page and in the parameter descriptions in `CalcAddIns.xcu`.

## 4. Undo risk in vietnamese_calc.py (investigated, not changed)
- I measured the cause: Calc never undoes `setDataArray` into cells that were empty, whether or not an undo context is used. Over non-empty cells it undoes correctly.
- Bỏ dấu writes only over existing text. Tách họ tên, Sắp xếp theo tên and Xóa dòng trống write empty cells only inside columns they insert in the same undo step, and Undo removes those columns.
- So one undo restores everything, both through the UndoManager and through `.uno:Undo` (what Ctrl+Z dispatches): 8 of 8 checks pass. The repro is in `tests/runtime/check-vietnamese-calc-undo.py`.
- No fix is needed today. A future change that writes a block into existing empty cells must write cell by cell, as this feature and `csv_calc.py` do.

## Checks
- Full unit suite: 1370 tests OK (10 skipped). New and changed test files: `test_number_words_defaults.py`, `test_number_words_range_file_default.py`, and `test_appearance_options.py` (the list of option pages).
- check-authored-lines (67 files, 0 failures), check-doc-links, the .rdb `--check`, and build-extensions plus check-extensions all pass.
- Runtime, using the batch2 .deb with the rebuilt .oxt under Xvfb: 58 checks passed, 0 failed.
  - New checks: arguments left out follow the file default after recalculation while written ones win; the file default and the formulas survive .xlsx and .ods; the options page loads and saves; the defaults survive .xlsx and .ods.
  - The existing classic-menu step stops on missing `pyatspi`, as before.
- Scratch checks, not committed:
  - Writer uses the user's number options.
  - Switching between numbers and money in the dialog shows each kind's own options.
  - Old saved files compute as before.
- I stopped the Xvfb I started. The .deb extraction and profiles are deleted; logs, probe scripts and the .oxt remain under `/data/hst-agents/number-words/` (9 MB).

## Open question for the owner
- Should the options page and the dialog's last choice stay one shared user default, as built?

Status: DONE_WITH_CONCERNS
Summary: Option A1 is implemented and pushed (`2347a33`): an options page for the user default, per-file defaults for numbers and money, and DOCSO/DOCTIEN following the file default through Calc's hidden caller argument without changing formula syntax. The undo investigation found no problem in vietnamese_calc.py.
Concerns/Blockers: Owner to confirm that the options page and the dialog's last choice share one user default. A file default changed outside the dialog needs Ctrl+Shift+F9. The hint and menu runtime checks need `pyatspi`, which the bundled Python lacks.
