# HST Sheets: hàm của bảng tính phổ biến (HST Office 1.0.2)

Nhánh `feat/sheets-excel-functions` (worktree /home/wt-sheets-excel-fn) chứa patch 1. Nhánh `feat/sheets-lambda`
(worktree /home/wt-sheets-lambda) được dựng trên nhánh 1 và chứa patch 2 và 3. Cả hai nhánh đều đặt trên
`origin/rc/1.0.2-batch5` (4846cf97). Chưa merge và chưa push lên main.
Bảng rà soát nằm ở `plans/reports/fullstack-developer-261114-1645-excel-functions-audit.csv` trong nhánh 1. File gồm
524 dòng; mỗi dòng ghi nhóm hàm, phiên bản ra đời, phân loại, tên hàm trong UI, tên .xlsx, tên ODF, trạng thái 1.0.2
và ghi chú.

## Kết quả rà soát (Phase 1)

- **Danh sách chuẩn**: lấy từ hai trang "Excel functions (alphabetical)" và "by category" của Microsoft, tải ngày
  14/11. Tôi tách các tên gộp (FIND/FINDB…) và bổ sung COPILOT, PY, FIELDVALUE. Tổng cộng 524 hàm.
- **Danh sách hàm của HST**: lấy lúc chạy từ bản deb train/1.0.2-001 (batch5), gồm 536 mục FunctionDescriptions (đã
  tính add-in) và các bảng opcode NATIVE/OOXML/ODFF.
- **(a) 483 hàm cùng tên, ánh xạ .xlsx đúng.** Tôi lưu rồi mở lại .xlsx cho 51 hàm dễ lỗi: TEXTSPLIT, VSTACK, TAKE,
  SORT/FILTER (_xlws), LET (_xlpm), XLOOKUP (kể cả chế độ regex), CEILING.MATH, FORMULATEXT, FORECAST.ETS, AGGREGATE,
  ASC/JIS… Tất cả cho kết quả giống nhau trước và sau khi lưu.
- **(b) 5 hàm cùng tên nhưng khác ngữ nghĩa hoặc khác tên .xlsx.** Cả 5 đã sửa:
  - CHAR/CODE dùng sai bảng mã;
  - CELL("filename") trả về dạng `'file:///…'#$Sheet`;
  - INFO("system"/"osversion") trả về LINUX/WNT;
  - BINOM.DIST.RANGE vốn có sẵn dưới tên B, nhưng khi lưu .xlsx thì thành `B()`, bảng tính phổ biến không đọc được.
- **(c) 36 hàm thiếu**:
  - 9 hàm tính toán thuần: ARRAYTOTEXT, VALUETOTEXT, DBCS, PHONETIC, PERCENTOF, REGEXTEST, REGEXEXTRACT, REGEXREPLACE,
    TRIMRANGE. Đã thêm.
  - 10 hàm cần sửa engine: LAMBDA, ISOMITTED, MAP, REDUCE, SCAN, BYROW, BYCOL, MAKEARRAY, GROUPBY, PIVOTBY. Đã thêm.
  - 17 hàm cần dịch vụ trực tuyến của hãng hoặc chỉ chạy trên Windows: 7 hàm CUBE*, STOCKHISTORY, TRANSLATE,
    DETECTLANGUAGE, COPILOT, PY, FIELDVALUE, IMAGE, RTD, CALL, REGISTER.ID. Theo quyết định của chủ dự án, tôi không
    cài đặt các hàm này. Tệp .xlsx dùng chúng mở ra vẫn giữ công thức và giá trị đệm, lưu lại thì không đổi.

## Patch 1: `hst-sheets-excel-functions.patch` (nhánh feat/sheets-excel-functions)

- **9 hàm mới**:
  - ARRAYTOTEXT lấy nguyên bản upstream (21b9909af + a8e87aba0).
  - DBCS dùng lại phép chuyển của JIS.
  - PHONETIC trả về chính văn bản của ô, vì HST không lưu furigana.
  - REGEX\* dùng ICU, giống hàm REGEX().
  - TRIMRANGE trả về tham chiếu khi đối số là tham chiếu.
  - Lỗi trả về theo tài liệu của Microsoft: #VALUE!, #N/A, #REF!, #DIV/0!.
- **Tên hàm**: UI giữ tên tiếng Anh; .xlsx dùng `_xlfn.` (riêng PHONETIC không có tiền tố); ODF dùng
  `COM.MICROSOFT.*`; bảng .xls cũng được cập nhật.
- **Trình hướng dẫn hàm**: có mô tả tiếng Anh và tiếng Việt có dấu. Bản dịch là hunk .po viết trên tarball gốc.
- **BINOM.DIST.RANGE**: là tên UI và tên .xlsx của B. Tên B vẫn gõ được và vẫn đọc được trong .xlsx cũ; ODF giữ
  nguyên tên của mình.
- **CHAR/CODE dùng bảng mã ANSI của hệ thống**, giống bảng tính phổ biến:
  - Windows: lấy ANSI code page của locale mặc định hệ thống. Đo trên HST4 thấy tiến trình chạy UTF-8 do manifest,
    nên 1.0.1 cho CODE("é") = 195 và CHAR(233) ra ký tự hỏng.
  - Linux/macOS: không có ANSI code page, nên dùng code page Windows theo vùng (vi-VN 1258, en-US 1252).
  - Không cần tách riêng cho ODF, vì OpenFormula để bảng mã cho từng cài đặt tự quyết.
- **CELL("filename")**:
  - Trả về dạng `C:\thư mục\[tệp.xlsx]Trang` với đường dẫn gốc của hệ điều hành, và trả về "" khi tài liệu chưa lưu.
  - Tệp ODF vẫn giữ dạng `'file:///…'#$Trang`, để các công thức ODF đang tách tên trang theo "#$" không bị hỏng.
- **INFO**:
  - "system" trả về pcdos (macOS: mac).
  - "osversion" trên Windows trả về "Windows (64-bit) NT 10.00"; trên macOS trả về "Macintosh (Intel|ARM) Version x.y".
  - Linux vẫn trả về phiên bản thật, vì bảng tính phổ biến không có giá trị tham chiếu cho Linux.
- **Hàm dịch vụ trực tuyến trong .xlsx**: bộ biên dịch từng viết thường tên hàm lạ khi đọc (`_xlfn.stockhistory`).
  Nay công thức OOXML giữ nguyên cách viết trong tệp.
- **Test**:
  - CppunitTest_sc_excelcompat_functions_test: kiểm giá trị và lỗi, lưu/mở lại .xlsx (kiểm cả chuỗi `<f>`), lưu/mở lại
    .ods (kiểm tên `COM.MICROSOFT.*`), và CELL("filename").
  - Unit test: tests/unit/test_sheets_excel_functions.py.
  - Runtime: tests/runtime/check-sheets-excel-functions.py, chạy được trên Linux và Windows.

## Patch 2 và 3 (nhánh feat/sheets-lambda)

- **`hst-sheets-lambda-functions.patch`**: backport từ master LibreOffice 24 commit callable/LAMBDA
  (tdf#138749, MPL-2.0, tác giả Ben Urban, Tomaž Vajngerl, Caolán McNamara, Xisco Fauli…).
  - Gồm: callable, LAMBDA/ISOMITTED, BYCOL/BYROW/MAKEARRAY/MAP/REDUCE/SCAN, tham số tùy chọn `[x]`, đọc `_xlop.` và
    `_xleta.`, các bản sửa crash, kiểm tra trùng tên LET/LAMBDA, và các tài liệu FunctionsTest (.fods).
  - Chỗ phải chỉnh khi ghép với HST: bảng dispatch mới vẫn giữ 9 hàm của patch 1, opcode của chúng dời ra sau ocScan;
    iterator vẫn giữ FrontPop().
  - Không lấy:
    - e1d69c459 (xem phần tiếp theo);
    - phần test ucalc_formula2 và subsequent_filters của upstream, vì chúng cần test hoặc fixture .xlsx chỉ có trên master;
    - các commit ARRAYTOTEXT, vì patch 1 đã có hàm này.
- **`hst-sheets-groupby-pivotby.patch`**: GROUPBY và PIVOTBY do HST tự viết, vì upstream chưa có.
  - Đủ các đối số: headers 0–3 hoặc tự nhận; tổng chung và tổng phụ ±1/±2; sắp xếp theo khóa hoặc theo giá trị tổng
    hợp; mảng lọc; phân cấp hoặc dạng bảng; relative_to 0–4.
  - Hàm tổng hợp có thể là hàm có sẵn truyền làm giá trị hoặc một LAMBDA; PERCENTOF nhận 2 đối số.
  - Khi lưu .xlsx, hàm truyền làm giá trị được ghi `_xleta.SUM` / `_xleta.PERCENTOF`, giống bảng tính phổ biến.
  - Trình hướng dẫn hàm hỗ trợ tới 11 tham số.
  - Khác biệt đã biết: chỗ bảng tính phổ biến báo #CALC! thì HST báo #VALUE!; cách xếp các hàng tiêu đề khi hiện tiêu
    đề trong PIVOTBY có thể khác vài chi tiết.
- **Commit e1d69c459 bị bỏ qua**:
  - Commit này chỉ sửa đoạn phân tích "công thức gõ tay có tự tràn ra mảng động không" (3c95eed2b). Đoạn mã đó chỉ có
    trên master, 26.8 không có.
  - Đo trên batch5: =SEQUENCE(3), =SORT(…), =H1:H3*2 gõ vào một ô đều chỉ hiện phần tử đầu.
  - Vì vậy LAMBDA/MAP/BYROW/GROUPBY trong 1.0.2 hoạt động như SORT/FILTER/SEQUENCE hiện nay:
    - nhập dạng công thức mảng (Ctrl+Shift+Enter) thì hiện đủ kết quả;
    - bọc trong SUM/INDEX… thì chạy đúng;
    - gõ thẳng vào một ô thì chỉ hiện phần tử đầu.
  - Phần không bị ảnh hưởng: LAMBDA lồng trong LET (`=LET(f;LAMBDA(x;x+1);f(2))` = 3), công thức mảng, và lưu/mở lại
    .xlsx (ô mảng được ghi `t="array"`).
  - Test testLambdaCommonFormsXlsx kiểm `MAP(A1:A5;LAMBDA(x;x*2))`, `BYROW(B11:D13;LAMBDA(r;SUM(r)))` và GROUPBY dạng
    công thức mảng, cùng REDUCE và LET, trước và sau khi lưu/mở lại .xlsx.

## Kiểm chứng

- **Fresh-apply**: nhánh 1 và nhánh lambda (cả 3 patch) đều thoát mã 0; chạy lại sau mỗi lần sửa patch.
- **Unit test và giới hạn số dòng**: tests/unit có 2129 test, tất cả OK. check-authored-lines: 0 lỗi.
- **Nhánh 1**:
  - Build q261114-203731-5a1a (fb5afccd): CppunitTest_sc_excelcompat_functions_test và sc_ucalc_formula2 PASS.
  - Runtime trên Linux: 152 PASS, 0 FAIL ở cả vi:vi-VN và en-US:en-US. Kiểm giá trị, lưu/mở lại .xlsx và .ods, tên
    hàm ghi trong .xlsx, CODE/CHAR (vi-VN: CODE("Đ") = 208; en-US: 63 và CHAR(233) = "é"), CELL("filename"), mô tả
    tiếng Việt của 10 hàm, và tệp .xlsx có hàm dịch vụ trực tuyến được ghi lại không đổi.
  - HST4, trong session riêng của kiemtra (ACP 1252), chạy msi q261114-195735-9a5e: 152 PASS, 0 FAIL. Không dùng
    HST5.
- **Nhánh lambda**: build Linux q261114-203732-2684 đang chờ trong hàng đợi; kết quả ghi ở mục "Trạng thái nhánh
  lambda" phía dưới.
- **Build**: chỉ dựng `--modules formula,sc,Library_merged` ở mức ưu tiên 35/30. Bản Windows chỉ dựng cho nhánh 1, vì
  CHAR/CODE/INFO có nhánh mã riêng cho Windows.

## Trạng thái nhánh lambda

(cập nhật bên dưới)

## Câu hỏi còn mở

- 17 hàm cần dịch vụ trực tuyến hoặc chỉ chạy trên Windows: chủ dự án đã quyết không cài đặt. Hiện tệp chỉ được giữ
  nguyên công thức và giá trị đệm; tính lại thì ra #NAME?.
- Có nên làm tự tràn mảng động cho công thức gõ tay (backport 3c95eed2b, e1d69c459 và các commit liên quan) không?
  Đây là thay đổi lớn, ảnh hưởng mọi hàm mảng, không chỉ họ LAMBDA, nên tôi đề nghị để sau 1.0.2.
- Nhánh 1 nên được đưa vào train. Lệnh `train add` của tôi bị bộ phân loại quyền chặn, nên cần integrator thực hiện.
