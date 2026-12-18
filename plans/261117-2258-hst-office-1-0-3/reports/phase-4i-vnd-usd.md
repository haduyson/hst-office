# Phase 4i: hàm VND() và USD() có sẵn trong HST Sheets 1.0.3

Nhánh `feat/vnd-usd-1.0.3` (đã push; merge `origin/feat/lo-26.8.3.1` lúc 18/11 ~18:40, HEAD `b00ecc73`). Commit: `469f49f8` ci(linux) nhóm concurrency theo nhánh, `6170e705` hàm VND/USD, `3df79aaa` đổi lời gọi add-in khi mở tệp.

## 1. Cú pháp hỗ trợ (nguồn công khai, không đọc mã add-in)
- **VnTools** (`Ufunctions.xlam`): `VND(số)`, `VND(số; TRUE)` (thêm "đồng"), `VND(số; TRUE; x; "đồng"; "xu")`, `USD(số)`, `USD(số; TRUE)`. Đối số thứ 3 (x) không có tài liệu nào giải thích; hộp thoại của add-in ghi `=VND(C3; FALSE;1)` cạnh lựa chọn bảng mã, nên HST coi đó là bảng mã và bỏ qua. Nguồn: [minh.forumotion (bản sao trợ giúp)](https://minh.forumotion.com/t460-topic), [GPE 152017](https://www.giaiphapexcel.com/diendan/threads/t%C3%B9y-ch%E1%BB%89nh-vntool.152017/), [download.com.vn](https://download.com.vn/huong-dan-cai-dat-va-tich-hop-vntools-168587), [VOH](https://voh.com.vn/van-phong/huong-dan-chi-tiet-cach-doi-so-thanh-chu-trong-excel-337388.html), ảnh chụp của ketoanleanh, [blog tác giả](https://dieunt.blogspot.com/2009/02/excel-add-in-vntools-v120.html).
- **AccHelper** (`AccHelper.xll`): `VND(Amount; OutputType; Unit1; Unit2; MUnit2; HasGroupingSymbol)` và `USD(Amount; Unit1; Unit2; MUnit2; HasGroupingSymbol)`. Nguồn: [luồng GPE của tác giả](https://www.giaiphapexcel.com/diendan/threads/xll-add-in-%C4%90%E1%BB%95i-s%E1%BB%91-th%C3%A0nh-ch%E1%BB%AF-t%E1%BB%91c-%C4%91%E1%BB%99-nhanh-t%E1%BB%91i-%C4%91a-nhanh-h%C6%A1n-80-c%C3%A1c-addins-kh%C3%A1c.1047/), [bluesofts.net](http://bluesofts.net/giai-phap-phan-mem/Phan-mem-mien-phi/accounting-helper.html), [Google Workspace](https://workspace.google.com/marketplace/app/bluesofts_acchelper_read_number_into_wor/106415974776).
- **HST nhận cả hai cách viết**, phân biệt theo kiểu đối số. Với VND: đối số 3 là chữ, hoặc có đối số 6, thì theo AccHelper. Với USD: đối số 2 là chữ thì theo AccHelper. Các trường hợp còn lại theo VnTools.
  - Theo VnTools: TRUE hoặc một số khác 0 (1–3, tức bảng mã của AccHelper) ở đối số 2 thì đọc kèm đơn vị. Vì vậy `VND(n; 3)` của AccHelper vẫn đọc ra đơn vị.
  - Hệ số MUnit2 và dấu phẩy phân nhóm đều được hỗ trợ.
  - Bảng mã TCVN3/VNI bị bỏ qua: kết quả luôn là Unicode.
- Function Wizard có mô tả hàm và từng đối số bằng tiếng Việt và tiếng Anh (`CalcAddIns.xcu`), CompatibilityName là `VND`/`USD`.

## 2. Ví dụ kết quả (mọi dòng đều có trong unit test)
| Công thức | Kết quả HST | Kết quả công bố của add-in |
|---|---|---|
| `=VND(9;FALSE;1)` / `-9` / `9,5` | Chín / Âm chín / Chín phẩy năm mươi | VnTools: giống hệt |
| `=VND(123000;TRUE)` | Một trăm hai mươi ba ngàn đồng | VnTools: giống hệt |
| `=VND(1234)` | Một ngàn hai trăm ba mươi bốn | VnTools bản Excel 2003 có thêm "." ở cuối |
| `=VND(15,79;TRUE)` | Mười lăm đồng bảy mươi chín xu | VnTools: có thêm "." |
| `=VND(125000;3)` | Một trăm hai mươi lăm ngàn đồng | AccHelper: "… đồng chẵn." |
| `=VND(9,25;3;"đồng";"xu")` | Chín đồng hai mươi lăm xu | AccHelper: "… đồng và hai mươi lăm xu." |
| `=VND(120,53;;"giờ";"phút";60)` | Một trăm hai mươi giờ ba mươi hai phút | AccHelper: có thêm "và" và "." |
| `=VND(309848560;;;;;TRUE)` | Ba trăm lẻ chín triệu, tám trăm bốn mươi tám ngàn, năm trăm sáu mươi đồng | AccHelper: có thêm "." |
| `=USD(123,45;TRUE)` | One hundred and twenty-three dollars and forty-five cents | AccHelper v1.1: không có "and"; bản 2.0 trở đi có |
| `=USD(11000;"VND")` | Eleven thousand VND | AccHelper: giống hệt |

**Chỗ hai add-in khác nhau và lựa chọn của HST.** Khi tài liệu không nói gì, HST dùng quy tắc của DOCSO/DOCTIEN: "lẻ", "mốt", "lăm", "bốn", "không trăm", "tỷ".
1. `VND(n)`: VnTools chỉ đọc số, AccHelper luôn thêm "đồng chẵn". HST theo VnTools; lời gọi AccHelper một đối số khi mở tệp được thêm `TRUE()`.
2. "chẵn": AccHelper 3.x thêm, VnTools không. HST không thêm.
3. Dấu "." cuối: AccHelper có, VnTools bản mới không. HST không thêm.
4. "và" trước đơn vị lẻ: AccHelper có, VnTools không. HST không thêm.
5. "ngàn": cả hai add-in đều dùng mặc định này, khác "nghìn" của DOCSO. HST theo add-in.
6. Đối số 2: VnTools là TRUE/FALSE, AccHelper là bảng mã 1–3. Mọi giá trị khác 0 đều đọc kèm đơn vị, đúng với cả hai.
7. Số âm: AccHelper không có tài liệu; HST đọc "Âm" như VnTools.
8. Giới hạn chữ số: AccHelper 18, VnTools 15. HST báo lỗi khi quá 15 chữ số, vì bảng tính không giữ chính xác số lớn hơn.
9. USD: không tìm thấy ví dụ nào của VnTools. HST dùng bộ đọc tiếng Anh của DOCTIEN ("twenty-five" có gạch nối, có "and"), không thêm "only." như AccHelper.

## 3. Đổi lời gọi khi mở tệp (toàn bộ trong extension, không có hook LibreOffice)
- **Cách Excel lưu lời gọi** (nguồn: ECMA-376 §18.14/§18.17, [MS-OI29500 các kiểu quan hệ](https://learn.microsoft.com/en-us/openspecs/office_standards/ms-oi29500/69a5e5d3-7894-49c2-99d7-db87b61f4302), [MS-XLS SupBook](https://learn.microsoft.com/en-us/openspecs/office_file_formats/ms-xls/31ed3738-e4ff-4b60-804c-ac49ac1ee6c0)/[ExternName](https://learn.microsoft.com/en-us/openspecs/office_file_formats/ms-xls/95495582-1465-4bdd-8183-b16f8e8eaf74), tệp mẫu do Excel ghi trong dự án mã nguồn mở yeroo/docxy PR #889/#902):
  - xla/xlam: `[1]!VND(A1)` + `externalLink` + `definedName`, quan hệ externalLinkPath, xlLibrary, xlStartup…;
  - XLL: `_xll.VND(A1)`, không có liên kết;
  - .xls: SupBook add-in (0x3A01), hoặc SupBook sổ ngoài kèm ExternName, với ptgNameX và ptgFuncVar(255).
- **Hiện trạng của LO 26.8.3.1** (đo trên gói 26.8.3.1):
  - xla/xlam: thành `'file:///…/Ufunctions.xlam'#VND(A1)` và báo #VALUE!;
  - xlLibrary/xlAlternateStartup: thành `[1]!VND(A1)`, mất đường dẫn;
  - `_xll.VND`: #NAME?;
  - `VND(` trơn trong .xlsx và .xls (SupBook add-in): CompatibilityName đã đưa thẳng về hàm HST.
- **Cách làm:**
  - `excel_addin_calls.py`: logic thuần, unit test được.
  - `excel_addin_calls_job.py`: job trên `OnLoadFinished`, chỉ cho Calc, chạy trước khi tài liệu có cửa sổ. Tìm ô ứng viên bằng `findAll` (regex trên công thức) rồi `setFormula`/`setArrayFormula`. Khi chạy, undo bị khóa và cờ modified được trả lại, nên tài liệu không đổi trạng thái.
  - Chỉ đổi VND/USD của `ufunctions.xla(m)`, `acchelper.xll`, `acchelperex.xla(m)`. Các liên kết ngoài khác giữ nguyên.
  - `[n]!` (xlLibrary): tên tệp được đọc từ `externalLink*.xml.rels` trong gói .xlsx.
  - `VND(` chưa phân giải (gặp trong .ods): chỉ đổi khi macro của tài liệu không tự định nghĩa VND/USD.
- **Thanh "tự động cập nhật liên kết ngoài đã bị tắt":** LO vẫn giữ tệp add-in trong danh sách tệp ngoài, và không có API nào gỡ. Job trên `OnLoad` gỡ thanh này khi các liên kết ngoài chỉ còn là tệp add-in, không ô nào còn tham chiếu tới chúng, và tài liệu không có liên kết loại khác. Lần lưu kế tiếp không ghi liên kết add-in nữa.

## 4. Lưu tệp
- .xlsx/.xls: VND và USD đã vào `FUNCTION_NAMES`, nên được ghi thành giá trị như các hàm HST khác (hộp thoại save-format, `hst-save-hst-functions-as-values.patch`). Tệp .xlsx ghi xong không còn công thức VND/USD và không còn liên kết Ufunctions; liên kết Other.xlam vẫn giữ.
- .ods: giữ công thức `ORG.HST.OFFICE.VI.CALCFUNCTIONS.VND(…)`; mở lại tính đúng.
- Khi lưu bằng API, hoặc khi người dùng chọn "Vẫn lưu", .xlsx ghi `VND(A1)` trơn và HST mở lại tính đúng.

## 5. Hook và mã của HST
- Hook trong tệp LibreOffice: **0 dòng** (không có patch mới).
- Mã mới của HST: khoảng 1.420 dòng thêm trên 25 tệp, kể cả test, help, xcu và 2 fixture .xls. Logic Python khoảng 550 dòng.

## 6. Build, chạy và kết quả test
- Unit:
  - `test_number_words_addin.py`: 10 test, chứa mọi dạng đối số và ví dụ tutorial;
  - `test_excel_addin_calls.py`: 9 test.
  - Toàn bộ `tests/unit`: **2486 test OK** (14 skipped).
- Runtime `tests/runtime/check-sheets-vnd-usd.py`: chạy GUI (Xvfb) trên **gói HST 26.8.3.1** (build 18/11 11:44 của nhánh excel-functions) với extension thay bằng extension của nhánh này. Kết quả **120/120 PASS**. Các trường hợp kiểm:
  - công thức gõ tay;
  - mở VnTools .xlsx với đường dẫn tuyệt đối, xlLibrary, XLSTART, AccHelper `_xll`;
  - mở fixture .xls cho cả hai dạng;
  - không bật modified, không có bước undo, giữ liên kết khác, thanh liên kết hiện/ẩn đúng;
  - Save As .xlsx (giá trị, không còn liên kết add-in) và .ods (giữ công thức), rồi mở lại;
  - lưu .xlsx giữ công thức rồi mở lại.
- Fixture .xlsx do `tests/runtime/excel_addin_fixtures.py` ghi từng phần XML. Fixture .xls do `tests/fixtures/excel-addins/make-xls-fixtures.py` tạo; script này mô tả nguồn gốc từng bản ghi BIFF.
- GitHub Linux full: run **44292933454** (https://github.com/haduyson/hst-office/actions/runs/44292933454), SHA `b00ecc73`: **success**. Đã tải `HSTOffice_1.0.2_Linux_x86-64.deb` của run này, giải nén, rồi chạy lại `check-sheets-vnd-usd.py` trên gói đó (Xvfb riêng :187, đã tắt sau khi chạy): **120/120 PASS**. Không gửi build VM103: nhánh không đổi C++ nên không có CppunitTest.
- Không có `.ui` thay đổi, không cần gla11y. HST5 (Windows) không chạy (tùy chọn).

## 7. Câu hỏi cho chủ dự án
1. **Giữ công thức VND() khi lưu .xlsx cho người có VnTools trong Excel?** Theo tệp mẫu do Excel ghi, Excel cần `[1]!VND(` kèm externalLink đúng đường dẫn add-in trên máy người nhận; tên trơn `VND(` báo #NAME? ngay cả khi add-in đã cài. AccHelper cần `_xll.VND(`. Nếu giữ công thức thì HST phải ghi đúng một trong hai dạng và đoán đường dẫn cài đặt, còn nghĩa đối số 2 của hai add-in lại khác nhau. Đề xuất giữ quy tắc hiện tại (ghi giá trị, có hộp thoại). Phương án khác là thêm một lựa chọn "giữ VND cho máy có add-in" ghi `_xll.VND(` hoặc `[1]!VND(`. Tôi chưa đổi chính sách.
2. **Kiểu chữ AccHelper** ("đồng chẵn.", "và", dấu chấm): HST đang đọc theo VnTools. Có cần một tùy chọn kiểu đọc riêng cho tệp AccHelper không?
3. **Lời gọi AccHelper một đối số trong .xls, và `VND(` trơn trong .xlsx:** LO ánh xạ qua CompatibilityName ngay lúc nhập, nên job không phân biệt được tệp AccHelper với tệp HST tự lưu. Kết quả là chỉ đọc số, không có "đồng". Có chấp nhận không?
4. **Tệp .xlsm/.xls có VBA tự định nghĩa `Function VND`:** với tên trơn, hàm có sẵn được ưu tiên hơn macro của tệp (thứ tự phân giải của Calc). Có chấp nhận không?

Status: DONE_WITH_CONCERNS
Summary: Đã có VND()/USD() trong Sheets, nhận cả hai cách viết đối số VnTools và AccHelper. Khi mở .xlsx/.xls/.ods, lời gọi qua add-in tự đổi sang hàm có sẵn bằng job Python, không có hook C++. Khi lưu áp dụng quy tắc giá trị hiện có. Unit 2486 OK; runtime 120/120 trên gói 26.8.3.1 và 120/120 trên .deb của run 44292933454.
Concerns/Blockers: Còn 4 câu hỏi cho chủ dự án ở mục 7 (điều phối viên chuyển cho chủ dự án).
