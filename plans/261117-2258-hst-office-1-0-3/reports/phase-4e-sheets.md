# Pha 4e — Sheets 1.0.3: Ctrl+E, mảng động, khác biệt so với Excel, ngày 1900

Cập nhật 19/11/2026 12:00 (giờ VN). Nhánh `feat/sheets-1.0.3` (đã đẩy, HEAD c507f80d), worktree `/home/wt-103-sheets`.
Series (cuối mục HST): `dynamic-array-hooks` → `-engine` → `flash-fill` → `-spill-barriers` → **`excel-parity`** →
**`bond-functions`** → **`excel-1900-dates`** → **`excel-1900-day-zero`** → `dynamic-array-acceptance-tests`. Mọi patch áp fuzz 0.

## 1. Pha 1 (đã xong, tóm tắt)
- Tự điền nhanh Ctrl+E (`hst-sheets-flash-fill`); mảng động tự tràn, `#SPILL!`, `A1#`, `@`, ô gộp/bảng chặn,
  xlsx `cm`/ANCHORARRAY/SINGLE (engine clean-room). Chi tiết và quét tương đồng: bản báo cáo trước, `simscan/`.

## 2. Dấu mảng động trong .ods — trong `hst-sheets-excel-parity`
- Nguyên nhân: ODF không có thuộc tính "mảng động", mở lại .ods thì mảng không co giãn.
- Sửa: namespace riêng `urn:hst-office:names:calc:xmlns:hstcalc:1.0`; `table:table-cell hstcalc:dynamic-array="true"`
  ở ô gốc; `office:spreadsheet hstcalc:logical-text="text"` đánh dấu tệp do HST lưu. Ứng dụng ODF khác bỏ qua.
  Logic ở `sc/source/filter/xml/hstodsextension.cxx`; móc ở xmlexprt/xmlbodyi/xmlcelli/xmlsubti.
- Test: `testOdsKeepsDynamicArrays` (acceptance), `testBooleansInTextOds`; runtime: lưu .ods, mở lại, SEQUENCE(K1) co giãn.

## 3. Khác biệt Excel P1/P2/P3 — `hst-sheets-excel-parity`
Phạm vi: tài liệu cú pháp Excel (mặc định HST) và .xlsx/.xls; .ods cũ (không có dấu HST) giữ kết quả cũ.
| Mục | Nguyên nhân | Sửa |
|---|---|---|
| TRUE/FALSE thành chữ (`&`, CONCAT(ENATE), TEXTJOIN, LEFT, LEN, UPPER, TEXT, SUBSTITUTE, EXACT), cả hằng lẫn ô chứa TRUE/FALSE hoặc công thức logic | GetString/GetCellString đổi giá trị logic thành "1" | hstlogicaltext.cxx; móc GetString, ScText, 6 chỗ trong CONCAT/TEXTJOIN |
| MROUND dấu khác nhau → #NUM! | add-in trả kết quả | add-in ném lỗi; OpenCL cũng vậy |
| `#CALC!` (FILTER/SEQUENCE/GROUPBY/PIVOTBY rỗng; ERROR.TYPE 14) | lõi không có lỗi này | `FormulaError::Calculation`=543, chuỗi `#CALC!`; xlsx ghi giá trị cache #VALUE!, công thức giữ nguyên |
| SUM("1",2)=3 | chữ số gõ trực tiếp bị bỏ | `HstDirectTextNumber` (hstexcelfunctions.cxx) |
| ISOMITTED qua LAMBDA là logic | kiểu định dạng bị mất | 2 dòng móc |
| FILTERXML trả số | luôn trả chữ | `FilterXmlNumber` |
- Test `CppunitTest_sc_hst_excel_parity` (9 ca, kết quả theo tài liệu Microsoft và Excel thật, có ô tham chiếu); `mround.fods` đổi 2 hàng thành
  ISERROR (MROUND(5,-2), MROUND(18,-2)), Excel thật cũng cho #NUM!.

## 4. DURATION/MDURATION, ODDFPRICE/ODDFYIELD — `hst-sheets-bond-functions` (clean-room)
- Nguyên nhân: basis ≠ 0 lệch Excel; ODDF* sai với kỳ đầu lẻ.
- Sửa: tác tử clean-room viết `scaddins/source/analysis/hstbondfunctions.cxx` từ tài liệu Microsoft (chỉ đọc chữ ký
  hàm LO và lỡ đọc một dòng kiểm tham số). Sau khi so với Excel thật: DURATION/MDURATION lấy DSC = E − A cho mọi basis
  (Excel bỏ qua basis khi ngày thanh toán trùng kỳ coupon). `mduration.fods` của LO sửa 6 giá trị kỳ vọng về số của Excel.
- Test `CppunitTest_sc_hst_bond_functions` (5 ca, trong đó 10 công thức lấy từ Excel 2021). Brief ghi 10.9191691 là sai;
  ví dụ Microsoft và Excel thật đều cho 10.9191453.

## 5. Ngày 1900 kiểu Excel — `hst-sheets-excel-1900-dates`
- Phạm vi: tài liệu cú pháp Excel và .xlsx/.xls. .ods, 1904, ngày gốc khác, Writer/Impress không đổi.
- Sửa:
  - svl: cờ trên SvNumberFormatter (móc mỏng), logic ở `svl/source/numbers/hstexcel1900.cxx`. Hiển thị, nhập, TEXT,
    DATEVALUE dùng chung; serial 60 = 29/02/1900.
  - sc: `SyncExcel1900Dates` khi tạo/mở tài liệu. YEAR/MONTH/DAY/WEEKDAY/DATE theo hệ 1900; .ods ghi ngày hiển thị.
  - Thêm (19/11, theo yêu cầu "sửa hết"), `sc/source/core/hst/hstexcel1900functions.cxx`: WEEKNUM, ISOWEEKNUM,
    WEEKNUM_OOO, DAYS360, DATEDIF, EDATE, EOMONTH (gọi add-in), nhóm ngày của lọc tự động và bảng tổng hợp,
    nhãn nhóm "ngày" của bảng tổng hợp (lỗi lệch 1 ngày do patch ngày gây ra, đã sửa).
  - NETWORKDAYS/WORKDAY/WEEKDAY: không cần sửa. Thứ trong tuần chỉ phụ thuộc serial và trùng ở hai hệ; Excel thật xác nhận.
  - Theo Excel: EDATE/EOMONTH coi tháng 2/1900 có 28 ngày; DATE/DAYS360/DATEDIF coi có 29 ngày.
- Test: `CppunitTest_svl_hst_excel1900`, `CppunitTest_sc_hst_excel1900_dates` (thêm `testDayCountFunctions`,
  45 công thức với kết quả của Excel 2021); runtime: TEXT(1/60/61), DAY(60), WEEKNUM, EOMONTH, DAYS360, gõ 1900-02-29.
- **Serial 0 = "00/01/1900"** (chủ sở hữu chọn B, 08:40) — `hst-sheets-excel-1900-day-zero`: hiển thị ngày 0
  ("0"/"00", tháng 1/1900, thứ Bảy), DAY(0)=0, MONTH(0)=1, YEAR(0)=1900, WEEKNUM(0)=0, WEEKNUM(0,2)=1, nhóm ngày.
  **Thay đổi nhìn thấy:** ô ngày trống hoặc =0 hiện 00/01/1900 như Excel; gõ 31/12/1899 cho serial 0 và hiện
  00/01/1900 (trước: 31/12/1899); ngày trước 31/12/1899 giữ như cũ; .ods vẫn ghi serial 0 là 1899-12-31.
- Ngoài phạm vi (chủ sở hữu: để nguyên): lịch không Gregory; tự điền chuỗi ngày theo tháng qua tháng 1–2/1900.

## 6. So với Excel thật (HST4, Excel 2021 16.0.15601, CalculateFull, tác tử benchmark)
- 5 sổ (`/data/hst-agents/sheets-103/excel-check/`), 225 hàng: ngày 1900 (serial 0/1/59/60/61 và mọi hàm ở mục 5),
  MROUND, TRUE/FALSE, SUM, ISOMITTED, FILTERXML, #CALC!, trái phiếu basis 0–4 (trùng kỳ và giữa kỳ).
- Lần 1 tìm ra: EDATE/EOMONTH tháng 2/1900 (sửa 4d71fa84); DURATION/MDURATION basis 1–3 (sửa 5ae16f3c).
- Lần 5 (ô chứa TRUE/FALSE trong hàm chữ) tìm ra `="a"&A1` cho "a1": sửa 4a3571b9.
- Bản có serial 0 kiểu Excel (acee2dca), cả .deb Linux lẫn MSI Windows: **224/225 giống**. Khác duy nhất:
  ISOMITTED qua LAMBDA (Excel 2021 không có LAMBDA, #NAME?; HST cho TRUE như Microsoft 365, S0 giữ).
  (Bản 4a3571b9 trước đó: 218/225, 6 hàng serial 0 khác.)
  - Hàng `_xlfn.NETWORKDAYS.INTL` do tôi tạo sai (Excel không ghi tiền tố này) đã bỏ khỏi sổ và kết quả.
- Kết quả: `excel-results*.csv` (Excel), `hst-linux-acee2dca.csv`, `hst-win-acee2dca.csv` (HST), `compare.py`.

## 7. Build / kiểm thử
- Queue Linux:
  - f280/51fa/813e: ucalc_formula, ucalc_formula2, text/logical/information, svl_qa_cppunit, datetime, bond,
    excel1900 (svl+sc), dynamic arrays, flash fill đạt.
  - Đã sửa ở efac22e5:
    - mround.fods (hàng 18,−2);
    - testBooleans: ô A1 được nhập trực tiếp, vì gõ phím Enter sau tên hàm sẽ nhận gợi ý tự hoàn tất của bộ test.
      Gõ thật qua `.uno:EnterString` cho "aTRUE" trên Linux và Windows.
  - financial_functions_test (mduration.fods): sửa ở 5ae16f3c. 7ce3 (5ae16f3c): 9/10, lỗi còn lại là ô logic, sửa ở 4a3571b9.
  - **5f75 (4a3571b9): 12/12 PASS**: hst_excel_parity, hst_excel1900_dates, hst_bond_functions, text/logical/
    information/financial/mathematical functions, ucalc_formula, ucalc_formula2, ucalc_pivottable, pivottable_filters.
  - **1092 (acee2dca, serial 0): 7/8**, lỗi test svl dùng "NNNN" (tên thứ + dấu phẩy); sửa "NNN" → **935f: PASS**.
  - **4666 (c507f80d, sau khi merge base): 12/12 PASS** (mọi test HST của pha, ucalc_formula/2, math/financial/datetime).
- `subsequent_export_test` testFormulaRefSheetNameODS/testFormulaReferenceXLS: lỗi có sẵn (các nhánh khác cũng lỗi,
  fcad/4552). S0 đã chuyển cho chủ nhánh gốc.
- Windows HST3 (q261119-020539-5620, giải nén MSI riêng, không cài, giữ khóa console < 20 phút):
  `check-sheets-1-0-3.py` **23/23 PASS** (Ctrl+E, `=D1:D5*2`, #SPILL!, booleans, MROUND, #CALC!, ngày 1900, .ods).
- **Windows HST3, MSI 77f3 (acee2dca): 26/26 PASS** (thêm TEXT(0)=00/01/1900, DAY(0)=0).
- **Linux .deb 44439233138 (acee2dca): 26/26 PASS** (thêm gõ 1899-12-31 → serial 0, hiện 1900-01-00).
- Linux .deb GitHub 44395072000 (4a3571b9): 23/23 PASS (Ctrl+E, `=D1:D5*2`, lưu .ods mở lại co giãn, ngày 1900…).
  Bản trước 44326068083 (51f956f2) 17/23, 6 ca ngày lỗi đúng dự kiến (chưa có patch ngày).
- Fuzz: integrator thấy `excel-1900-dates` cần fuzz 2 (docsh2.cxx hunk 2). Nguyên nhân: base mới thêm
  `hst-sheets-clipboard-shell-no-row-heights.patch` sửa đúng dòng ngữ cảnh. Đã merge `origin/feat/lo-26.8.3.1`
  (không rebase) và sinh lại patch ngày (c507f80d). Toàn series 456/456 áp `--fuzz=0` trên cây tarball mới;
  `apply-patches.sh --check` báo đủ "already applied".
- Kiểm cú pháp cục bộ mọi tệp; kiểm fuzz 0 cho từng patch đã sinh lại.

## 8. Thin-hook và clean-room (dòng thêm)
| Patch | Móc trong tệp LO | Tệp HST mới | Test |
|---|---|---|---|
| excel-parity | 120 (27 tệp) | 415 (5 tệp) | 380 |
| bond-functions | 11 (3 tệp) | 338 (2 tệp) | 246 |
| excel-1900-dates | 94 (21 tệp) | 832 (6 tệp) | 731 |
| excel-1900-day-zero | 6 (2 tệp) | 37 (5 tệp) | 12 |
- Quét tương đồng: hstbondfunctions 7,7% thô / 3,3% chuẩn hóa (chỉ chữ ký tham số);
  hstexcelfunctions/hstlogicaltext/hstodsextension 0–2,5%; hstexcel1900 2,4%; hstexcel1900dates 0%;
  hstexcel1900functions 1,2%/1,3% (chỉ đoạn `approxFloor(GetDouble()); if (nGlobalError…)`). Phần thêm cho ô logic
  trong hstlogicaltext (~60 dòng, chỉ gọi API) chưa quét lại vì cây tham chiếu đã dọn.
- Hàm ngày ở mục 5 viết từ hành vi Excel (tài liệu Microsoft và kết quả Excel thật), không chép thân hàm LO.
- Ứng viên tách sau (logic còn trong tệp LO): `hst-sheets-lambda-functions` (~1670 dòng interpr1/4),
  `hst-calc-conditional-format-menu` (184), `hst-sheets-print-scaling` (138), `hst-sheets-num-errors` (78).

## 9. Quyết định của chủ sở hữu (19/11 08:40)
1. Serial 0: **B** (00/01/1900 như Excel) — đã làm, xem mục 5.
2. Ctrl+E: giữ Tự điền nhanh.
3. Tự điền chuỗi ngày qua tháng 1–2/1900: để nguyên.
4. ISOMITTED/LAMBDA: giữ hành vi Microsoft 365 (S0).

Status: DONE
Summary: Dấu .ods mảng động, toàn bộ khác biệt P1–P3, ngày 1900 (kể cả hàm tuần/DAYS360/DATEDIF/EDATE/EOMONTH,
nhóm ngày) và serial 0 kiểu Excel đã vào `feat/sheets-1.0.3` @ c507f80d. Excel 2021 thật: 224/225 giống (khác duy
nhất ISOMITTED, có chủ ý). Runtime Linux 26/26, Windows HST3 26/26. Series 456/456 fuzz 0.
Concerns/Blockers: không có. 2 lỗi `subsequent_export_test` có sẵn thuộc chủ nhánh gốc (S0 đã chuyển).
