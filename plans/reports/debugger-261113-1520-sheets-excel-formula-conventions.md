# HST Sheets: formula conventions vs the leading spreadsheet application (1.0.2)

Branch `fix/sheets-excel-formula-conventions` (worktree /home/wt-sheets-formula, base rc/1.0.2-batch4 d071caa).
Commits 6317010 (fix), e989cd7 (test tightening), ddc0bb4 (FORMULATEXT/SKEW.P/FORECAST.ETS names), 68f9812 (.xlsx export skips formulas with syntax errors). Patch: `patches/libreoffice/hst-sheets-excel-formula-conventions.patch`.

## Tóm tắt (tiếng Việt)

Tên hàm KHÔNG bị Việt hóa: cả giao diện tiếng Việt và tiếng Anh đều hiện cùng 543 tên hàm tiếng Anh (đã đo
trên bản dựng batch4). Thứ người dùng thấy "kiểu LibreOffice" nằm ở chỗ khác:
1. **TRUE/FALSE**: dữ liệu vùng vi-VN của LibreOffice dùng chữ "đúng/sai", nên ô logic hiện **ĐÚNG/SAI**, gõ TRUE ra chữ,
   và `=FALSE`, `VLOOKUP(...;FALSE)`, `AND(TRUE;...)` báo **#NAME?**. Đây là lỗi nặng nhất với người quen bảng tính phổ biến.
2. **Lỗi hiện "Lỗi:502", "Lỗi:509"...**: bảng tính phổ biến không có các mã này, chỉ có #VALUE!, #NUM!, #NAME?...
3. **Tham chiếu kiểu Calc** (`$Sheet1.A1`): gõ `Sheet1!A1` hoặc `'Trang tính1'!A1` báo #NAME?.
4. **CEILING/FLOOR**: gõ CEILING ra hàm làm tròn kiểu OpenDocument (lưu .xlsx thành CEILING.MATH, `CEILING(-2,5;2)` lỗi),
   còn hàm đúng nghĩa thì mang tên lạ CEILING.XCL.

Đã sửa trong bản vá mới: TRUE/FALSE ở mọi vùng, lỗi hiện đúng tên quen thuộc, cú pháp A1 mặc định có dấu `!`, CEILING/FLOOR
đúng như tệp .xlsx; kèm sửa mô tả sai của 9 hàm số phức trong Trình hướng dẫn hàm. Dấu phân cách đối số giữ theo vùng
(vi-VN `;`, en-US `,`) vì trùng với cách bảng tính phổ biến làm với thiết lập vùng mặc định. Tệp ODF vẫn lưu OpenFormula.

## Evidence (batch4 build d071caad9a, Linux deb, fresh profiles; tests/runtime/check-sheets-excel-formula-conventions.py)

- Function names: NATIVE opcode map under UI vi == UI en-US (543 names, all ASCII). vi `for.mo`/`sca.mo`: 0 of 489/869
  entries translate a function name. HST l10n has only identity rows (`l10n/vi/formula.jsonl`, scaddins `*_FUNCNAME_*`).
  So EnglishFunctionName is not the problem. Turning it on would make things worse: the ENGLISH list shows `ZGZ` for RRI and `TABLE` for MULTIPLE.OPERATIONS.
- Booleans: `i18npool/source/localedata/data/vi_VN.xml:367` `<trueWord>đúng</trueWord>`. `ScCompiler::ParseValue`
  (compiler.cxx ~3366) parses non-array booleans only through the number formatter of the document locale.
  `ParseBoolean` runs only inside inline arrays (`bAllowBooleans = bInArray`). Measured with vi-VN: typed `TRUE` = text,
  `=1=1` shows `ĐÚNG`, `=FALSE`/`=AND(TRUE;FALSE)`/`=VLOOKUP(2;F1:G3;2;FALSE)`/`=N(TRUE)` = `#NAME?`. With en-US `=TRUE`
  shows `1`.
- Errors: `ScGlobal::GetErrorString` default branch = `STR_ERROR_STR` + code, translated "Lỗi:". Measured: SQRT(-1),
  VALUE("abc"), CEILING(-2,5;2) give `Lỗi:502`; `=1+*2` gives `Lỗi:510`; `=A1:A2 B3:B4` gives `Lỗi:509`.
- Syntax: `Calc.xcs` Formula/Syntax/Grammar has no default (Calc A1). `='Trang tính1'!A1`, `=SUM(Sheet1!A1:A3)` give #NAME?.
  `INDIRECT("'Trang tính1'!A2")` gives #REF!.
- Separators (`ScFormulaOptions::GetDefaultFormulaSeparators`): vi-VN arg `;`, array col `.`, row `;`. en-US arg `,`,
  array col `,`, row `;`. Windows (HST4 .NET, no user override): vi-VN decimal `,` and list `,` (they clash, and the
  leading application falls back to `;`). en-US list `,`. So HST already matches the leading application with default
  regional settings in both cases. Not matched: custom Windows overrides (for example vi-VN with decimal `.`). LO reads
  decimal and list separators from its own locale data, not from the OS overrides, so following only the OS list
  separator would clash with LO's decimal. Not changed; see open questions.
- Typed constants: in vi-VN `13/11/2026` displays `13/11/26` (vi_VN medium date `DD/MM/YY`). Windows vi-VN short date is
  `dd/MM/yyyy`. This is a cell-format item and is not in this patch.
- Wizard (536 functions): LO-only or odd names CEILING.XCL, FLOOR.XCL, *_ADD, *_EXCEL2003, WEEKNUM_OOO, CONVERT_OOO,
  OPT_*. LO-only built-ins exported as _xlfn.ORG.*: EASTERSUNDAY, ERRORTYPE, MULTIRANGE, GOALSEEK, STYLE,
  CURRENT, REGEX, ROUNDSIG, FOURIER, RAWSUBTRACT, RAND.NV, FORECAST.ETS.*MULT, WEEKNUM_OOO; LO add-ins ROT13 and the
  OPT_* pricing functions. Renamed vs .xlsx:
  FORMULA (FORMULATEXT), SKEWP (SKEW.P), MULTIPLE.OPERATIONS (TABLE), FORECAST.ETS.ADD/PI.ADD/STAT.ADD.
  XLOOKUP, LET, FILTER, SORT, UNIQUE, SEQUENCE, IFS, SWITCH, CONCAT, TEXTJOIN, MAXIFS, NETWORKDAYS.INTL and DATEDIF all
  work. `LAMBDA(x;x+1)(2)` gives an error (not supported).
- Wizard descriptions are Vietnamese, but 9 scaddins descriptions were wrong: IMTAN/IMSEC said "Sin", IMCSC/IMCOT/IMSINH/
  IMCOSH/IMSECH/IMCSCH said "Cosin", and HEX2DEC had the typo "thạp". CEILING.XCL/FLOOR.XCL/*_EXCEL2003 descriptions name
  the product ("Microsoft Excel 2007").
- HST add-in functions DOCSO/DOCTIEN/BODAU/TACHHO/TACHTEN work in every phase (category "Vietnamese").

## Differences table

| Item | HST now (1.0.1 / batch4) | Leading suite | Fix |
|---|---|---|---|
| Function names, vi UI | English, same as en UI | English | none needed; unit guard against localized names (built-in + add-in, HST l10n + upstream vi .po) |
| Boolean display, vi-VN | ĐÚNG / SAI | TRUE / FALSE | vi_VN.xml trueWord/falseWord = true/false |
| Typing TRUE in a cell, vi-VN | text "TRUE" | boolean | same locale change |
| `=FALSE`, `VLOOKUP(..;FALSE)`, `AND(TRUE;..)`, vi-VN | #NAME? | works | compiler: TRUE/FALSE are constants in every locale |
| `=TRUE` result, any locale | number 1 | TRUE | compiler emits TRUE()/FALSE() opcodes (boolean result; formula bar shows `=TRUE()`) |
| Error values | Err:502 / Lỗi:502, #ADDIN?, #MACRO? | #VALUE!, #NUM!, #NAME?, #NULL!... only | GetErrorString maps every code to a #-value (same as .xlsx export; NoConvergence = #NUM!) |
| Reference syntax | Calc A1 `$Sheet1.A1` | `Sheet1!A1` | Calc.xcs Grammar default 1 (Excel A1), user can still switch |
| INDIRECT("Sheet1!A2") | #REF! | works | follows from Excel A1 default (verify on build) |
| CEILING / FLOOR typed | ODF rounding; .xlsx gets CEILING.MATH; CEILING(-2,5;2) error | Excel rounding, -2 | UI name CEILING/FLOOR = .xlsx functions; ODF ones CEILING.ODF/FLOOR.ODF |
| CEILING.XCL / FLOOR.XCL names | shown in wizard and in .xlsx files | do not exist | gone (renamed as above) |
| Arg separator vi-VN / en-US | `;` / `,` | `;` (decimal clash) / `,` | unchanged (matches) |
| Custom Windows separators | ignored | followed | not changed (LO decimal comes from locale data) |
| ODF storage | OpenFormula | n/a | unchanged; verified by runtime check (.ods has no `!` refs, COM.MICROSOFT.CEILING) |
| vi date entry 13/11/2026 | shows 13/11/26 | 13/11/2026 | not changed (cell format; owner decision) |
| _ADD / _EXCEL2003 / *_OOO duplicates | listed in wizard | absent | not changed (only affect people who pick them) |
| LAMBDA | not supported | 365 only | not changed |
| Wrong vi descriptions (9 IM*/HEX2DEC) | wrong | n/a | vi-overrides.jsonl rows |
| FORMULA / SKEWP / FORECAST.ETS.ADD (.PI.ADD, .STAT.ADD) | LO names in UI | FORMULATEXT / SKEW.P / FORECAST.ETS (.CONFINT, .STAT) | UI names = .xlsx names (ODF names unchanged) |
| Formula with a syntax error (`=1+*2`) saved as .xlsx | written verbatim; Office 2021 cannot open the file at all, even with repair | input refused | xetable.cxx: formula not written, error result kept |
| Formula bar after typing =TRUE | `=TRUE()` | `=TRUE` | accepted difference (TRUE() is valid in both) |

## Fix details

- `hst-sheets-excel-formula-conventions.patch` changes i18npool vi_VN.xml, officecfg Calc.xcs (Grammar `<value>1</value>`),
  formula core_resource.hrc (native and English-function-name lists only; ODFF, OOXML, PODF and API lists are unchanged, so files and
  macros keep their names), sc scfuncs.hrc plus the vi sc/messages.po hunk (CEILING/FLOOR help without the product line),
  sc global.cxx and sc compiler.cxx.
- l10n: `l10n/vi/sc.jsonl` 2 rows follow the new msgids. `l10n/vi-overrides.jsonl` adds 9 rows.
- Old files: booleans are stored as values (ODF boolean, .xlsx t="b"), so files that showed ĐÚNG/SAI open as TRUE/FALSE.
  Formulas are stored in ODFF/OOXML, which these changes do not touch.
- Tests: `tests/unit/test_sheets_excel_formula_conventions.py` (9 tests). `tests/runtime/check-sheets-excel-formula-conventions.py`
  (+ `sheets_formula_profile.py`) runs the phases vi:vi-VN, en-US:vi-VN and en-US:en-US. It enters formulas through
  .uno:EnterString and checks names, booleans, errors, A1 refs, HST functions, and the .ods/.xlsx save plus reload.

## Verification

- fresh-apply2.sh: 0 failures (new patch last in series). vi merge + overrides on a fresh vi tree: new msgids get
  Vietnamese, 9 IM* overrides applied.
- tests/unit: 1411 OK (10 skipped). check-authored-lines: 0 failures.
- Runtime check on the pre-fix batch4 build: fails as expected (vi:vi-VN 22 FAIL, 67 in total).
- Runtime check on build q261113-160944-9890 (e989cd7): every check passes in vi/vi-VN, en-US/vi-VN and en-US/en-US,
  except the 3 rename checks (that build predates ddc0bb4). Measured in vi-VN: typed TRUE gives boolean TRUE; =FALSE,
  AND(TRUE;FALSE), VLOOKUP(..;FALSE) work; =1=1 shows TRUE; SQRT(-1) gives #VALUE!; `=1+*2` gives #VALUE!;
  `=A1:A2 B3:B4` gives #NULL!; `='Trang tính1'!A1`, SUM(...) and INDIRECT("'Trang tính1'!A2") work;
  CEILING(-2,5;2) = -2, FLOOR(-2,5;-2) = -2 (Excel values); DOCSO, BODAU and TACHTEN work. The .ods stores `of:` formulas
  with no `!` references. The .xlsx has CEILING(-2.5,2), TRUE(), FALSE(), `'Trang tính1'!A1` and t="b" booleans, and both
  files reload with identical results. The API property FormulaLocal always prints Calc A1 (`$'Trang tính1'.A1`),
  because cellsuno uses mapAPItoGrammar. That is not what the input line shows; the input line uses the document grammar,
  which the parse of `'Trang tính1'!A1` and the #NULL! intersection prove.
- Interop with Office 2021: Excel cannot open HST's .xlsx of this corpus, before or after the fix, even with
  CorruptLoad repair. Bisected to the single cell `=1+*2` (removing its `<f>` makes the file open). This was
  pre-existing and is fixed in 68f9812.
- Excel 2021 COM comparison on HST4 (16.0, en-US UI, en-US region; kiemtra session, EULA accepted by the owner at 16:18).
  The corpus has 158 formulas. 45 results differ from HST batch4 en-US:en-US; all differences are explained below:
  - booleans: Excel shows TRUE/FALSE for =TRUE, =1=1, AND/OR/XOR/NOT, ISEVEN, ISERROR, ISBLANK. HST showed 1/0 through
    the API path (no inferred format), and =TRUE stays a number even in the UI. Fixed (ocTrue/ocFalse).
  - errors: SQRT(-1)/LOG(-1) give #NUM! in Excel and Err:502 in HST (#VALUE! after the fix, see open questions).
    VALUE("abc") gives #VALUE! in both after the fix. `=A1:A2 B3:B4` gives #NULL! in Excel; with Excel A1 the runtime check
    expects #NULL!.
  - references: Sheet1!A1, SUM(Sheet1!A1:A3), INDIRECT("Sheet1!A2") work in Excel and gave #NAME?/#REF! in HST (fixed by
    the Excel A1 default). Excel rejects $Sheet1.A1.
  - CEILING(-2.5,2) = -2 and FLOOR(-2.5,-2) = -2 in Excel; HST gave Err:502 and -4 (fixed by the CEILING/FLOOR rename).
  - typed values: TRUE/FALSE become Boolean, while đúng/sai, 1,5 and 13/11/2026 (en-US region) stay text. This matches HST
    en-US, and HST vi-VN after the fix (đúng/sai become text there too).
  - HST-only functions give #NAME? in Excel: DOCSO, DOCTIEN, BODAU, TACHHO, TACHTEN (expected), EASTERSUNDAY, ROT13,
    CEILING.XCL, FLOOR.XCL.
  - Not fixed: LAMBDA works in Excel 2021 and is not supported in HST. CODE("Đ") is 63 in Excel (ANSI) and 196 in HST.
    DATE(2026,2,30) is 3/2/2026 in Excel and 46083 in HST (API path, no date format inferred).
  - Display formats from API entry ($87.92, 13%) come from Excel's format inference for financial functions; this is
    not a formula difference.
- Function names, probed in Excel 2021 with =NAME(): Excel functions missing or renamed in HST are FORMULATEXT
  (HST FORMULA), SKEW.P (SKEWP), FORECAST.ETS/.CONFINT/.STAT (HST FORECAST.ETS.ADD/.PI.ADD/.STAT.ADD), TABLE
  (MULTIPLE.OPERATIONS, which is not a function in Excel), LAMBDA, ARRAYTOTEXT, VALUETOTEXT, BINOM.DIST.RANGE, PHONETIC,
  DBCS, CUBE*, RTD, CALL, REGISTER.ID and STOCKHISTORY. Commit ddc0bb4 renames FORMULA, SKEWP and FORECAST.ETS* to their
  .xlsx names in the UI. The rest are not implemented in LO; LAMBDA is the only one Vietnamese office users are likely
  to hit.
- Builds: q261113-160944-9890 (e989cd7). q261113-162652-f393 (ddc0bb4) failed on infra: local-build.sh was being edited
  live. q261113-170652-eb80 (68f9812) is the final build.
- **Final, 68f9812 (q261113-170652-eb80)**: the three-phase runtime check gives 127 PASS, 0 FAIL, and the function names
  are identical in vi and en UIs. Evidence: /data/hst-agents/sheets-formula/rt-after2/evidence.json.
  - Office 2021 opens HST's vi-VN and en-US .xlsx of the corpus normally (it refused them before). The results after
    its recalculation equal HST's for every cell except: SQRT(-1) is #NUM! vs #VALUE! (open question); DOCSO, DOCTIEN,
    BODAU, TACHHO and TACHTEN become #NAME? in Excel, because they are HST-only functions and Excel recalculates them on
    open; the decimal comma is only the vi locale display. Excel adds an implicit-intersection `@` to some formulas
    (INDIRECT, unknown and HST functions, the space intersection) because they have no dynamic-array metadata. This is
    cosmetic.
  - Full corpus, API path (FormulaLocal, no format inference): 35 of 158 differ from Excel. All are explained: booleans
    show 1/0 only in this API path (the UI path shows TRUE/FALSE); #NUM! vs #VALUE!; HST-only functions; LAMBDA is not
    supported; CODE("Đ") is 196 vs 63 (Excel uses the ANSI code page); DATE serial display; Excel's currency or percent
    formats for financial functions; inputs Excel rejects at entry (DATE("x"), ODDFPRICE(1), $Sheet1.A1, Table1[Col]).
    vi-VN and en-US now give identical results.


## Final state (2026-11-13 21:30): owner decisions of 18:00 implemented

Branch `fix/sheets-excel-formula-conventions` HEAD 5f74f49 (build tested at 59037ac; 5f74f49 only changes a unit test).
Patches in the series: hst-sheets-excel-formula-conventions, hst-save-hst-functions-as-values, hst-windows-regional-separators,
hst-sheets-num-errors.

| Item | Before | Leading suite | Now (verified) |
|---|---|---|---|
| Typed =TRUE in the input line | =TRUE() | =TRUE | =TRUE (native grammar prints argument-less TRUE()/FALSE() as TRUE/FALSE; ODFF and OOXML still write TRUE()) |
| vi-VN date display | 13/11/26 | 13/11/2026 | 13/11/2026 for typed dates, TODAY(), DATE(), A1+1, autofill and CSV import (vi_VN medium default is index 21 DD/MM/YYYY; index 18 is DD/MM/YYYY) |
| Domain errors | #VALUE! (Err:502) | #NUM! | #NUM! for SQRT, LOG/LN, ASIN/ACOSH..., FACT, POWER, distributions, financial, BESSEL and add-ins; type errors stay #VALUE!; CHAR(0) gives #VALUE!; mismatched array sizes give #N/A; FLOOR(x;0) gives #DIV/0! |
| HST functions saved as .xlsx/.xls | warn, then convert and restore the open document | n/a | "Chuyển thành giá trị khi lưu": the export writes values for the listed functions; the open document, undo, URL, title and modified state are untouched; "Không hỏi lại" is remembered only when ticked; can be re-enabled in Options |
| Windows separators | LO locale data | Windows regional settings | decimal, thousands and list from GetLocaleInfoEx, custom values included; clash (list == decimal) gives ';'; array column '\' with decimal ',' else ','; rows ';' |

Verification on builds q261113-201233-de51 (Linux) and q261113-201234-ffbb (Windows MSI), both at 59037ac:
- Three-phase runtime check `check-sheets-excel-formula-conventions.py`: 181 PASS, 0 FAIL. New rows cover #NUM!/#VALUE!/#DIV/0!,
  vi dates and the input-line text of TRUE/FALSE. Evidence: /data/hst-agents/sheets-formula/rt-final/evidence.json.
- `check-sheets-save-hst-values.py` (Xvfb GUI path): 30/30 PASS.
- Office 2021 COM corpus, 170 formulas: every #NUM!/#VALUE!/#DIV/0! row equals Excel (SQRT(-1), LOG(0), LN(-1), ASIN(2),
  POWER(-1,0.5), FACT(-1), NORM.DIST(..0..), CEILING(2.5,-2), BESSELJ(1,-1), CHAR(0), REPT("a",-1), COMPLEX(1,1,"k"),
  FLOOR(2.5,0)). The 33 remaining API-path differences are the known, explained ones: booleans 1/0 without format
  inference on the API path, Excel currency/percent formats, HST-only functions, LAMBDA, CODE("Đ") ANSI, R1C1, and inputs
  Excel rejects at entry.
- HST4 regional check (MSI admin-extracted under D:\hst-test\regional\inst, run in kiemtra's own session): vi-default,
  vi-custom, en-default, en-custom and en-semicolon each give failed: 0 in the default and explicit phases, 100 PASS in
  total, and match Excel `International()` (de-DE, fr-FR, es-ES and the vi variants were measured on Excel). kiemtra's
  International key was restored (0 diff lines) and the extracted install removed.
- fresh-apply2: 0. Unit tests: 1451 OK (10 skipped). check-authored-lines: 0 failures. gla11y: no .ui file is touched by
  these patches.
- One unit test changed: test_windows_regional_separators required its patch to be last in the series. It now requires
  it to be in the series; none of the later patches touches its files, and fresh-apply verifies the order.

Decisions (coordinator, following the owner's "follow the leading suite's conventions"):
- en-US keeps '.' and ',' even if the Windows region customises them (only its list separator follows). en-US is the
  fixed locale the .xlsx/.xls filters convert number format codes through.
- The array column separator is '\' when the decimal is ',', as measured from Excel; it is not '.'.
- An HST function whose result is an error keeps its formula in the saved .xlsx.
- A Region change applies after restarting HST (separators are read once per process).
- Separators saved explicitly in Options ▸ Formula, and an explicit locale in Options, win over Windows.

Remaining concerns (OpenCL, PROB, WRAPROWS, weekend numbers, CONVERT and OPT_* are closed below):
- The status-bar text for #NUM! is upstream's "invalid floating point operation".
- The macOS separator code is untested (macOS build blocked).
- LibreOffice's own sc/qa tests expecting Err:502 were not run.
- Files using DOCSO etc. opened in the leading suite show #NAME? unless saved with "Chuyển thành giá trị khi lưu".


## Gap closure (2026-11-14 02:30), HEAD a7c4d00

New patches: `hst-sheets-error-parity.patch` and `hst-sheets-qa-expectations.patch`.

| Gap | Leading suite (Office 2021, measured on HST4) | HST now |
|---|---|---|
| OpenCL | n/a | `ScCalcConfig::isOpenCLEnabled()` returns false unless SC_FORCE_CALCULATION=opencl, and the Options box is disabled, so results never depend on a GPU driver. Fixing the kernels was rejected: about 66 error sites, each with its own codes and NaN handling. |
| PROB, sum of probabilities is not 1 | #NUM! | #NUM! |
| PROB with p values -0.5 and 1.5 | -0.5 (no range check per value) | -0.5 |
| NETWORKDAYS.INTL / WORKDAY.INTL with an invalid weekend number (8, 99) | #NUM! | #NUM! |
| Invalid weekend string ("00000x0", wrong length, "1111111" in WORKDAY.INTL) | #VALUE! | #VALUE! |
| WRAPROWS / WRAPCOLS with a count below 1 | #NUM! per the vendor's documentation (the 2021 version has no WRAPROWS) | #NUM!; a negative count no longer wraps around to a huge size |
| CONVERT with an unknown unit or units of different kinds | #N/A | #N/A (the add-in throws RuntimeException "#N/A", which addincol maps to #N/A) |
| OPT_* option word or non-numeric strike | no counterpart | #VALUE!; numbers outside the model stay #NUM! |
| GCD/LCM with a negative number in an inline array | #NUM! | #NUM! (scmatrix; was #VALUE!, found by the upstream test) |

Upstream sc tests ran through build-queue `--modules` (no tree copies):
- **Pass at a7c4d00:** CppunitTest_sc_ucalc, sc_ucalc_formula, sc_ucalc_formula2, sc_ucalc_copypaste, and the 11 function-document suites: sc_{addin,array,database,datetime,financial,information,logical,mathematical,spreadsheet,statistical,text}_functions_test. `sc_old_functions_test` also passes; the old target name `CppunitTest_sc_functions_test_old` does not exist as a make target.
- **uicalc2:** every formula-related test passes. It then crashes in testTdf124818 (cut and undo of a drawing object). The crash also happens on the base branch rc/1.0.2-batch4 d071caa (job q261114-010442-dc9a), so it is pre-existing and not caused by these patches.
- **Not run:** the OpenCL suites, because HST never computes formulas with OpenCL.
- **Expectations updated** in `hst-sheets-qa-expectations.patch`; only expected values changed, no test was removed:
  - function lists (CEILING/CEILING.ODF, FLOOR/FLOOR.ODF, FORMULATEXT, SKEW.P, FORECAST.ETS*, the "Vietnamese" category);
  - Err:5xx strings replaced by #VALUE!/#NUM!;
  - DATEDIF with the start after the end, GCD/LCM negatives, no convergence: #NUM!;
  - RRI ERRORTYPE 502 becomes 503;
  - uicalc2: `=FALSE` and the range symbol `Test!$A$3:$D$7`.
- **Regressions found and fixed:** the inline-array GCD/LCM error code, and the upstream FORMULA test, which now uses FORMULATEXT.

Final builds at a7c4d00: Linux q261114-013850-6219 and Windows q261114-013851-3e4f (built on hst5).
- Three-phase runtime check: 208 PASS, 0 FAIL (rt-final3).
- check-sheets-save-hst-values: 30/30.
- Excel corpus (183 formulas): every new row equals Excel 2021. The 35 differences are the known ones; WRAPROWS/WRAPCOLS are #NAME? in the 2021 version.
- Excel opens HST's vi-VN .xlsx normally. After its recalculation, the only differences are HST-only functions (DOCSO, BODAU, TACHTEN, OPT_*) and WRAPROWS (#NAME? in Excel 2021).
- fresh-apply2: 0. Unit tests: 1456 OK. check-authored-lines: 0 failures.
- The earlier Windows build q261113-212406-5a07 was invalidated by an infra bug (old vi .mo catalogues). It was replaced by 3e4f; the Windows MSI was not re-run on HST4 this round because the regional patch is unchanged since the 100/0 run.

## Interop note

Files that use DOCSO/DOCTIEN/BODAU/TACHHO/TACHTEN show #NAME? when opened in the leading application, because it
recalculates on open. If users share such files, the HST tools could offer "convert to values" before sending. That
is not in scope here.

## Open questions

None open. The four questions of 15:20 were decided by the owner at 18:00 and are implemented above.
