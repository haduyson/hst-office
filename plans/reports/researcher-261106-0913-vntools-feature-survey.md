# VnTools feature survey for HST Office 1.0.0

Date: 2026-11-06 (Asia/Saigon). Research only. No VnTools binary was downloaded or run, and no code was copied.

## Bottom line

- Vietnamese users know VnTools for one thing: **đọc số thành chữ** (reading numbers as words). Every mainstream tutorial found covers only that. download.com.vn reports **807,712 downloads** of v2.0. The other utilities (sheet tools, print helpers and so on) have almost no tutorial coverage, and LibreOffice core already covers most of them.
- HST's 1.0.0 decisions (DOCSO, DOCTIEN, BODAU, TACHHO, TACHTEN) already cover what VnTools is really used for. Four small additions are worth putting into 1.0.0:
  1. A **"Đọc số thành chữ…" dialog that writes static text** as well as the formula (VnTools calls these "Bằng chữ" and "Gọi hàm"). This is the only way to send an `.xlsx` to an Excel user without `#NAME?`.
  2. **Optional unit and sub-unit arguments in DOCTIEN** (đồng/xu, custom units).
  3. A **Writer command that replaces a selected number with words**, reusing the same engine. VnTools also ships this as a separate Word add-in.
  4. A **"ngày dd tháng mm năm yyyy" date-format preset**. A number format survives in Excel, unlike a function.
- Skip or defer everything else. In particular, skip the reverse Unicode→TCVN3/VNI conversion, the sheet, name and scroll-area tools, and the output encoding option for the number words.

## Identity and version conflicts (read before trusting any feature list)

| Source | What it says | Credibility |
|---|---|---|
| Author blog dieunt.blogspot.com (Nguyễn Thanh Điểu) | 2007-01: Excel add-in v1 (no feature list). 2007-01: separate Word add-in that converts a number to words and inserts today's date (Word XP+). 2008-01: **v1.1.4** for Excel and Word, adding "Convert fonts" and "Change Case", and changing how the Vietnamese date function displays. 2009-02 (edited 2009-03): **v1.2.0**, rewritten for Excel 2007, VND()/USD() signature changed but kept backward-compatible, separate wizards for VND() and USD(), separate builds for Excel 2000–2003 and 2007. **No later post.** | Highest (primary source), but stale |
| giaiphapexcel.com thread 106992, poster "giaiphap", 2015-08 to 2015-10, edited 2021 | "VnTools Excel" **v3.0** (fixes bugs in v2.0) for Excel 2007–2016, 32- and 64-bit, with four groups: text, number/cell, workbook/sheet and print utilities (rows below). The thread **never names Nguyễn Thanh Điểu**, so it may be a different product with the same name. | Medium (forum, author replies to bug reports) |
| download.com.vn/vntools-110998 | "VnTools 2.0", 685.6 KB, author Nguyễn Thanh Điểu, 807,712 downloads. It merges the blog's feature set with the GPE v3.0 feature set. Its own FAQ contradicts it on Excel versions and on decimal support. | Low–medium (aggregator) |
| thegioididong.com | v2.0 "updated 18/10/2021", 5.82 MB, plus v1.2.0 (661 KB). Says it works "only with Excel 2007 and earlier". | Low (the size differs from download.com.vn; the version claim is wrong for 2.0) |
| xehanoi.info (2020-03) | Title mentions "vnTool v3.02" | Not read (TLS certificate expired) |
| viettopreview.vn | Lists `=VND.VNI()`, `=VND.TCVN3()` and also `=UNI()`/`=VNI()` | Low (probably mixes in other add-ins; not corroborated) |

**Conclusion:** the author-confirmed line ends at v1.2.0 (2009). The "2.0/3.x" builds with the large utility menu are attributed inconsistently. Treat the utility list as "what Vietnamese users expect from a VnTools-class add-in", not as one vendor's spec. Add-in file `Ufunctions.xla/.xlam`, add-in name "NTD's Tools", default folder `C:\Program Files (x86)\vnTools`.

**Function signature evidence:**
- Tutorials agree on `=VND(n)`, `=VND(n, TRUE)` (appends "đồng"), `=USD(n)` and `=USD(n, TRUE)` (appends "Dollar").
- A GPE answer from 2020 shows a longer form, `VND(F10;true;1;"đồng";"xu")`. That means unit and sub-unit are arguments, and a third numeric argument whose meaning is undocumented (possibly the output encoding or a style setting).
- Limits stated by aggregators: up to **15 digits**, up to **2 decimals**, negative numbers via a leading minus, units **đồng/xu and dollar/cent plus user-defined units**.

## Feature matrix

"Has" = HST/LibreOffice 26.8 already covers it. Effort = engineer-days on top of the already-planned DOCSO/DOCTIEN engine.

| # | VnTools feature | Usage evidence | HST status | LO feasibility | Office-file impact | Effort | Rec. |
|---|---|---|---|---|---|---|---|
| 1 | VND(): number → Vietnamese words, optional "đồng" | Very high: 807k downloads; all tutorials (TGDĐ, MISA AMIS, Viettel Store, QuanTriMang, cellphones, ketoanleanh) | Planned (DOCSO, DOCTIEN) | Python UNO Calc add-in; engine own code or libnumbertext vi.sor | `#NAME?` in Excel once Excel recalculates | planned | **1.0.0** (decided) |
| 2 | Wizard with "Gọi hàm" (insert formula) vs "Bằng chữ" (write static text); input cell plus output cell | High (every tutorial shows this dialog) | No | Small Calc dialog (UNO dialog, same pattern as the CSV/convert wizards) | Static mode is **xlsx-safe** | 1 | **1.0.0**: the only clean answer to #NAME? |
| 3 | Unit and sub-unit arguments (đồng/xu, dollar/cent, custom units) | Medium (GPE 2020 formula uses them) | Partly ("đồng"/"chẵn" fixed) | Optional args on DOCTIEN | Same as #1 | 0.5 | **1.0.0**: cheap; makes DOCTIEN useful for USD amounts written in Vietnamese |
| 4 | USD(): English money words | Low–medium (export invoices) | No | libnumbertext en.sor ships; NatNum12 money format exists in core | Same as #1 | 0.5–1 | Later (1.1) |
| 5 | Output words in TCVN3/VNI encodings | Low (legacy fonts are disappearing) | No | Trivial with an encoding table, but it spreads legacy text | n/a | 0.5 | **Skip** (conflicts with HST's Unicode-first direction) |
| 6 | Word add-in: select a number in text → replace with words | Medium (contracts, payment slips: "Bằng chữ: …") | No | Writer Python command on the selection, sharing the engine | None (writes plain text) | 1 | **1.0.0** if the engine lands on time, otherwise 1.0.x |
| 7 | Word add-in: insert today's date | Low | Has (Insert ▸ Field ▸ Date; the ND30 wizard writes the date line) | native | none | 0 | Skip |
| 8 | Vietnamese date display ("ngày … tháng … năm …"), from v1.1.4 | Medium (administrative and accounting forms) | No preset | Number format `"ngày "dd" tháng "mm" năm "yyyy` added to the existing date-format action | **Round-trips to Excel** (format, not function) | 0.25 | **1.0.0** |
| 9 | Font/encoding conversion Unicode ↔ TCVN3 ↔ VNI, keeping formatting; .VnTime → Arial/Times remap | Medium for legacy→Unicode | Has legacy→Unicode in Writer and Calc, with font remap and one-step undo (beta.4) | Reverse direction possible in `encoding.py` | none | 1–1.5 (reverse) | Skip the reverse for 1.0.0; revisit only on user demand |
| 10 | Change case: upper, lower, sentence, title | Medium | Has (LO core Format ▸ Text; UPPER/LOWER/PROPER) | native | PROPER etc. are Excel functions | 0 | Skip |
| 11 | Remove diacritics (for staff codes, emails) | Medium | Planned (BODAU) | Calc function | #NAME? risk as in #1 | planned | 1.0.0 (decided). An in-place "Bỏ dấu vùng chọn" command can come later (0.5 d) |
| 12 | Split / merge full name | Medium–high (HR, school lists) | Split planned (TACHHO/TACHTEN); merge = `&`, CONCAT, TEXTJOIN | native + planned | Merge is Excel-native | 0 | 1.0.0 (decided) |
| 13 | Sort Vietnamese names (by given name, then family name) | Medium–high (class and staff lists; many "sắp xếp tên theo ABC" tutorials) | Partly: Data ▸ Sort follows locale collation; no "by given name" option | Command: sort the selection by TACHTEN → middle name → TACHHO with vi-VN collation | none (sorts values) | 1.5–2 | Later (1.1). TACHTEN + native sort is a working path in 1.0.0; document it in F1 help |
| 14 | Delete blank rows | Medium (common tutorial topic) | No one-click command; AutoFilter "empty" workaround | Python command over the selection | none | 1 | Later (1.1). GPE users reported VnTools freezing Excel here; needs care on large ranges |
| 15 | Alternate row colours | Low | Has (AutoFormat/table styles, conditional format with MOD(ROW())) | native | native | 0 | Skip |
| 16 | Hide values matching a chosen value / data masking | Low | Has (conditional format, `;;;` format) | native | native | 0 | Skip |
| 17 | Highlight duplicates | Medium | Has (conditional format "Duplicate"; `Data ▸ Duplicates…` = `.uno:HandleDuplicateRecords` in the 26.8 tree) | native | native | 0 | Skip |
| 18 | Merge cells keeping content | Medium | Has (Calc offers to move hidden cell contents into the first cell) | native | native | 0 | Skip |
| 19 | Quick formats: number, date, time, text, clear | Medium | Has (HST date/VND/percent actions plus core) | native | native | 0 | Skip |
| 20 | Insert date/time stamp | Low | Has (Ctrl+; / Ctrl+Shift+;) | native | native | 0 | Skip |
| 21 | Sheet tools: very hidden, hide all but active, unhide all, delete unused sheets, sort sheets, bulk protect/unprotect | Low (power users) | Partly (Show Sheet multi-select, protect per sheet) | Possible via UNO; "very hidden" has no ODF equivalent | very hidden is lost in ODS | 2–3 | **Skip** for 1.0.0 (low demand, VBA support already covers macro users) |
| 22 | Name tools: delete #REF names, delete all/hidden names | Low | Partly (Manage Names dialog) | UNO | none | 0.5 | Skip |
| 23 | Scroll area set/clear, limit used range | Low | No equivalent in Calc | Not cleanly feasible | none | n/a | Skip |
| 24 | Gridlines toggle, clear formula errors | Low | Gridlines native; errors → IFERROR | native | native | 0 | Skip |
| 25 | Save/close all, close without saving, auto-save | Low | Has (core autosave/recovery, tab close) | native | none | 0 | Skip |
| 26 | Excel 2003-style menu ("Mini Options") | Low | Has (HST ribbon plus classic menu) | native | none | 0 | Skip |
| 27 | Print selection, odd/even pages, page ranges | Low | Has (print dialog) | native | none | 0 | Skip |

Effort for the four 1.0.0 additions (#2, #3, #6, #8): about **2.75–3 days** beyond the planned functions.

## Office compatibility note (applies to all custom functions)

- Any HST-only function saved to `.xlsx` shows `#NAME?` in Excel once Excel recalculates the cell. Excel is likely to fully recalculate a workbook last calculated by another application (calcId check). This is unverified here; test it with real Excel. VnTools has the same problem: GPE threads show `#NAME?` and formulas rewritten to the full `C:\Program Files (x86)\vnTools\Ufunctions.xlam` path when the receiver's install path differs.
- Mitigation, in order: (1) the static-text mode of the dialog (#2); (2) document "Dán đặc biệt ▸ Chỉ giá trị" before sending to Excel users, as Vietnamese tutorials already advise; (3) give the add-in functions a stable programmatic/compatibility name, so that if HST ever ships an Excel helper the names match.
- Number formats (#8) and Writer static text (#6) have no compatibility cost.

## UX details worth copying

1. **Two output modes in one dialog** ("Gọi hàm" / "Bằng chữ") with input and output cell pickers. The checkbox "Dùng đơn vị cho hàm VND" switches between plain count and money; this maps to DOCSO vs DOCTIEN.
2. **Explicit limits**: 15 significant digits (Excel/Calc double precision) and 2 decimals. HST should return an error beyond 15 digits instead of reading a rounded wrong number.
3. **Negative numbers**: a leading minus is read as "âm …".
4. **Decimals**: for money, the 2 decimals become the sub-unit ("… đồng … xu", "… dollar … cent"). For plain numbers, read "phẩy" + digits. Suggested HST default for DOCTIEN: round VND to an integer unless a sub-unit argument is given, since VND has no circulating sub-unit.
5. **User-defined units**: the unit and sub-unit strings are arguments, not hard-coded.
6. **Capitalised first letter** in outputs ("Một triệu năm trăm nghìn đồng"). This suits "Bằng chữ:" lines; consider an optional flag for lowercase when used mid-sentence.
7. **Lesson from VnTools' bug reports**: round numbers produced "Mười triệu, đồng" (stray comma), and dates were converted twice ("08/12/08/2015"). Add round-number cases (10⁶, 10⁹, 10⁹+1, 1 000 000 005) to tests.
8. **"lẻ"/"linh"**: no source documents VnTools' choice. libnumbertext vi.sor uses "linh" and "ngàn", and reads 15/25 as "lăm" and x1 as "mốt". HST already chose "nghìn". Consider an optional dialect argument ("linh" vs "lẻ", "nghìn" vs "ngàn"), and confirm whether "tư" or "bốn" is used for x4 (e.g. "hai mươi tư").
9. **Separate wizards per currency** (v1.2.0) and Function Wizard help. In HST, make sure the add-in function and argument descriptions are localised in Vietnamese so Calc's Function Wizard acts as the "wizard" for free.

## Sources

- Author blog, posts and dates: https://dieunt.blogspot.com/2009/02/excel-add-in-vntools-v120.html , https://dieunt.blogspot.com/2008/01/excel-word-add-in-vntools.html , https://dieunt.blogspot.com/2007/01/word-add-in-chuyn-s-thnh-ch.html , https://dieunt.blogspot.com/2007/01/about-vntools.html (read via the Blogger JSON feed)
- GPE v3.0 feature list and bug reports: https://www.giaiphapexcel.com/diendan/threads/add-ins-cho-excel-2007-2016-32bit-v%C3%A0-64bit.106992/
- GPE VND() long signature and path/#NAME? issue: https://www.giaiphapexcel.com/diendan/threads/t%C3%B9y-ch%E1%BB%89nh-vntool.152017/
- download.com.vn listing (downloads, features, limits): https://download.com.vn/vntools-110998
- download.com.vn guide (dialog fields, VND/USD syntax): https://download.com.vn/huong-dan-cai-dat-va-tich-hop-vntools-168587
- Thegioididong listing (versions, conflicting Excel claim): https://www.thegioididong.com/game-app/tai-vntools-phan-mem-chuyen-doi-so-thanh-chu-trong-253816
- Ketoanleanh (dialog: charset, "Gọi hàm"/"Bằng chữ", paste-as-values advice): https://ketoanleanh.edu.vn/kinh-nghiem-ke-toan/cach-doi-so-thanh-chu-trong-excel-ke-toan-can-biet.html
- QuanTriMang (wizard flow; AccHelper/Doiso alternatives): https://quantrimang.com/cong-nghe/lam-the-nao-de-chuyen-so-thanh-chu-trong-excel-116985
- Cellphones (#NAME? causes): https://cellphones.com.vn/sforum/ham-vnd-trong-excel-bi-loi-name
- Viettopreview (low credibility, VND.VNI/TCVN3 claims): https://viettopreview.vn/tai-phan-mem-vntool-2.html
- Local: `/home/wt-rc5/extensions/hst-vietnamese-tools/Addons.xcu`, `/home/wt-rc5/docs/releases/v1.0.0-beta.{1..5}.md`, `/home/wt-rc5/extensions/hst-vietnamese-tools/python/hst_office/encoding.py`, `/home/office/upstream/libreoffice/instdir/share/numbertext/vi.sor`, `/home/office/upstream/libreoffice/officecfg/registry/data/org/openoffice/Office/UI/CalcCommands.xcu`

## Limitations

- VnTools was not run, so exact output strings (lẻ/linh, tư/bốn, comma placement, capitalisation) come from secondary sources or are undocumented.
- The xehanoi v3.02 page could not be read (expired certificate). The 2.0/3.x authorship is unresolved.
- Usage figures are aggregator download counters, not telemetry. Per-feature usage beyond number-to-words is inferred from tutorial volume.
- Excel's recalculation behaviour on HST-saved `.xlsx` files was not tested with real Excel.
- Native LO coverage claims (Duplicates dialog, case change, merge prompt, collation) were checked against the 26.8 source tree or are known core behaviour. They were not re-tested in the HST build.

## Unresolved questions

1. What is the meaning of the third numeric argument in `VND(x; true; 1; "đồng"; "xu")`? It only matters if HST wants formula-level familiarity with VnTools; it is not needed for HST's own API.
2. Should the dialect defaults be "nghìn" + "linh" (northern/official) with "lẻ"/"ngàn" as options? "nghìn" is decided; "linh" vs "lẻ" is not stated in the brief.
3. Do we want a warning on save to `.xlsx` when a sheet contains HST-only functions, or is the static-text mode enough?
4. Is the Writer number-to-words command (#6) inside the 1.0.0 freeze window, or 1.0.x?
