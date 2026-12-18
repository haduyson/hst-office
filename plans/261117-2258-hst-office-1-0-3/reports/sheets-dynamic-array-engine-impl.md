# HST Sheets: engine mảng động (người triển khai clean-room)

Ngày 18/11/2026 (Asia/Saigon). Nhánh `feat/sheets-1.0.3-engine`, commit 07a12428, đã push. Nhánh đã merge `origin/feat/sheets-1.0.3` @ cdcbc711, tức là đã có spill-barriers và acceptance tests.

## Kết quả
- Patch: `patches/libreoffice/hst-sheets-dynamic-array-engine.patch`, nằm trong series giữa `hst-sheets-dynamic-array-hooks.patch` và `hst-sheets-flash-fill.patch`.
- Patch gồm 4 file engine (spec §6), test, và các dòng makefile:
  - `formula/source/core/hst/hstformulastrings.cxx`: viết công thức thành chuỗi.
    - Ở các ngữ pháp UI, ANCHORARRAY(A1) hiện thành `A1#`, còn `@(A1:A9)` hiện thành `@A1:A9`.
    - Khi ghi OOXML, `@X` thành `_xlfn.SINGLE(X)`. Toán hạng kết thúc trước dấu phân cách, `)` của cấp bao ngoài, `%`, hoặc toán tử hai ngôi không phải toán tử tham chiếu.
  - `sc/source/core/hst/hstspillrange.cxx`: phân tích `A1#`.
    - Hai đường đều xử lý: `#` nằm ngoài symbol, và `#` nằm trong symbol (tên sheet có dấu nháy hoặc ký tự không phải ASCII).
    - Hằng lỗi `#REF!`, `#N/A` không bị ảnh hưởng.
    - Khi autocorrect bật, công thức đã sửa vẫn giữ `A1#`.
  - `sc/source/core/hst/hstdynamicarrayinterpreter.cxx`:
    - `@` lấy giao của vùng với hàng/cột của ô công thức (không có ô giao thì `#VALUE!`), với mảng thì lấy phần tử trên-trái, giá trị đơn thì giữ nguyên.
    - `A1#` trả tham chiếu theo kích thước kết quả hiện tại của anchor. Trả `#REF!` khi A1 không phải công thức mảng, kết quả là giá trị đơn hoặc lỗi, hoặc anchor đang `#SPILL!`.
  - `sc/source/ui/hst/hstdynamicarrayinput.cxx`:
    - `FormulaSpills`: tính thử một lần dưới dạng mảng, trên một ô công thức tạm nằm ngoài sheet. Bỏ qua (không tính) khi đang chọn một vùng, công thức có lỗi biên dịch, gọi macro/add-in/DDE/webservice/TABLE, chỉ có thể cho một giá trị, hoặc bắt đầu bằng `@`.
    - `SpillEntryRange`: nếu vùng kết quả không sửa được thì nhập vào riêng ô con trỏ, nên ô đó hiện `#SPILL!`.
    - `StripDynamicArrayBraces`: bỏ dấu `{}` trên thanh nhập liệu cho anchor động và các ô trong vùng spill của nó.
- Hook so với mã HST: phần hook là 9 dòng trong file LO (Library_for.mk 1, Library_sc.mk 7, Module_sc.mk 1). Phần HST-owned gồm khoảng 747 dòng engine (4 file mới) và 631 dòng test (`sc/qa/unit/uicalc/hstdynamicarrays.cxx`, `sc/CppunitTest_sc_hst_dynamic_arrays.mk`).
- Kiểm tra patch:
  - Các hunk makefile của hooks → engine → flash-fill đều apply với fuzz 0 khi áp theo thứ tự series.
  - Chưa chạy hết `apply-patches.sh --check`: trên base 26.8.3.1 chỉ đọc, script dừng ở các patch ribbon/docx không liên quan (lỗi có sẵn, không do patch này).
  - `syntax.sh` cho kết quả ok với cả 5 file .cxx.

## Thay đổi theo spec §8.1 (fc95d5e0)
- `ScAnchorArray`:
  - chỉ nhận anchor của mảng động; mảng Ctrl+Shift+Enter cũ trả `#REF!`;
  - kết quả 1x1 hợp lệ: `A1#` là chính ô A1;
  - kết quả lỗi (vô hướng, hoặc ma trận 1x1 mà phần tử là lỗi) trả `#REF!`.
- `FormulaSpills`: nếu hàm ngoài cùng là một trong 26 hàm mảng của §8.1 thì trả true ngay, không tính thử, nên công thức trở thành anchor động kể cả khi kết quả 1x1.
- Test mới `testSpillRangeOfOneCellResult`: UNIQUE 1→2 dòng, FILTER với 1 kết quả rồi 2 kết quả, ROWS/COUNTA/`G1#*10`, và `#REF!` cho hằng, công thức thường, mảng cũ.

## Sửa sau build kết hợp q261118-144928-886b (c169981b, 07a12428)
- Lỗi 1: bản tính thử dùng lại mã đã biên dịch cho một ô, nên các vùng toán hạng đã bị giao ngầm (implicit intersection) với hàng của ô công thức. Kết quả là `=B1:B4*2` không spill. Cách sửa: biên dịch lại công thức từ văn bản ở chế độ mảng (bComputeII=false, bMatrixFlag=true), rồi tính đúng như một công thức mảng Ctrl+Shift+Enter.
- Lỗi 2 (dấu `{}` của mảng cũ) đã được spec agent rút lại vì là lỗi của test: `GetEditString()` không trả về chữ trên thanh nhập liệu khi không ở chế độ sửa ô. Test giờ kiểm tra trạng thái ô thay vì chữ trên thanh nhập liệu. Phần hiển thị trên thanh nhập liệu sẽ kiểm tra bằng tay trên gói cài đặt.
- Test dùng cú pháp Excel `=COUNTA(Sheet1!$A$1#)`, vì UI của HST Sheets dùng cú pháp Excel.

## Test (CppunitTest_sc_hst_dynamic_arrays)
Test phủ T1–T12:
- T1 spill tổng quát: con trỏ xuống ô dưới, không chọn vùng, thanh nhập liệu không có `{}`, undo xóa cả vùng spill. Thêm `IF(range…)` và `OFFSET`.
- T2 kết quả đơn không spill, và mảng Ctrl+Shift+Enter cũ không phải mảng động.
- T3 UNIQUE co giãn theo dữ liệu nguồn.
- T4 `#SPILL!`, xóa blocker thì spill lại, gõ vào vùng spill thì ô đó thành blocker.
- T5 bị mảng khác chặn: hiện `#SPILL!`, không có hộp thoại lỗi.
- T6 `A1#`: SUM, `*10`, co giãn, ROWS/INDEX/COUNTA, tên sheet có dấu nháy, `#REF!`.
- T7 `@`.
- T8 xuất xlsx: `cm`, `ref`, ANCHORARRAY/SINGLE, XLDAPR.
- T9 nhập fixture xlsx kiểu Excel (stored zip dựng ngay trong test) và round trip.
- T10 Spill.xlsx.
- T11 hằng lỗi.
- T12 dạng chữ ở Calc A1, Excel A1, OOXML và ODFF.

## Build
- q261118-121603-fb24: đã bị hủy trước khi chạy.
- Build kết hợp q261118-144928-886b (chạy trên fc95d5e0): trong test của tôi có 3 trường hợp lỗi, đã sửa ở c169981b và 07a12428. Spec agent sẽ merge rồi chạy lại.
- Chưa kiểm tra trên máy thật: phải đợi build Linux có kết quả, sau đó đến lượt Windows/HST5.

## Clean-room
- File đã đọc: spec, `common-rules-103.md`, diff hook, và các header `.hxx` (FormulaCompiler, tokenarray, token, grammar, opcode, compiler, interpre, formulacell, scmatrix, document, markdata, editable, simpleformulacalc, refdata, sheetlimits, inputhdl, tabvwsha, docsh, qahelper, unoapi_test, xmltesttools).
- Ngoài phần mã sản phẩm, tôi có đọc mã test của LO để học cách dùng API test:
  - phần thân các helper test trong `sc/qa/unit/helper/qahelper.cxx` (goToCell/typeString/insertStringToCell/insertArrayToCell);
  - một đoạn test Spill.xlsx trong `sc/qa/unit/subsequent_filters_test.cxx`;
  - một đoạn `uicalc.cxx`;
  - `test/source/xmltesttools.cxx` (bằng grep, để xem tiền tố namespace);
  - các makefile `CppunitTest_sc_*.mk` và `Module_sc.mk`.
- Đây đều là mã test và build, không phải phần triển khai mảng/spill. Tôi không mở thân `interpr*.cxx`, `formulacell.cxx`, `compiler.cxx`, `FormulaCompiler.cxx` hay mã formula của oox/xls.
- Có 3 câu hỏi về hành vi của các thân hàm LO. Spec agent đã trả lời ở spec §7.

## Lưu ý
- Bảng và ô gộp (§8.2): spec agent đã làm ở phía hook (`hst-sheets-dynamic-array-spill-barriers.patch`), engine không cần đổi.
- Khi xuất OOXML, `)` của `_xlfn.SINGLE(` được đóng ngay trước các khoảng trắng đứng trước toán tử kết thúc.

Status: DONE_WITH_CONCERNS
Summary: Engine mảng động đã viết theo kiểu clean-room, có patch và test cho T1–T12, đã push lên nhánh và đưa build vào hàng đợi.
Concerns/Blockers: Bản sửa 07a12428 chưa được build. Phải đợi spec agent merge rồi chạy lại 8 test.
