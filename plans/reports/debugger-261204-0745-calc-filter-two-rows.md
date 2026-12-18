# Sheets: lọc chỉ ra 1 dòng thay vì 2 (phản hồi người dùng 1.0.4)

Ngày 2026-12-04, Asia/Saigon. Chỉ điều tra và tái hiện, chưa sửa code.

## Kết luận

- Tình huống chủ dự án mô tả (A1 = A2 = "đổ mực máy in A", không có dòng tiêu đề riêng, bật Autofilter) đã tái hiện được trên cả 1.0.4 và 1.0.5-beta.1. Hộp hỏi "Phạm vi không chứa phần đầu cột. Bạn có muốn dùng dòng đầu tiên là phần đầu của cột không?" có nút mặc định là **Có**. Nếu bấm Có (hoặc Enter), A1 thành tiêu đề có nút thả xuống và chỉ còn A2 là dữ liệu, nên danh sách lọc có 1 mục và kết quả chỉ ra 1 dòng. Đây là hành vi gốc của LibreOffice, **không phải lỗi riêng của HST**, và khớp Excel: Excel (Ctrl+Shift+L) luôn coi dòng đầu là tiêu đề, không hỏi.
- Khi bảng có dòng tiêu đề thật và 2 ô dữ liệu giống hệt nhau, chọn giá trị trong hộp lọc ra **đủ 2 dòng** trên cả hai bản. Cách lọc nào cũng vậy: chọn trong danh sách, gõ ô tìm kiếm, Bộ lọc chuẩn "=" hoặc "Chứa". Ngày ở dạng số hay dạng văn bản đều không ảnh hưởng, đi qua lưu/mở lại xlsx hoặc ods cũng vậy. Không có lỗi ở trường hợp này.
- Trường hợp thật sự chỉ ra 1 dòng dù hai ô "trông giống hệt" là khi chữ khác nhau ở mức ký tự: **dấu tổ hợp (NFD) với dấu dựng sẵn (NFC)**, khoảng trắng ở cuối, hoặc nbsp. Danh sách lọc khi đó có 2 mục nhìn y hệt nhau, nên chọn một mục thì chỉ ra 1 dòng. Với NFD, ô tìm kiếm trong hộp lọc và "Chứa" cũng bỏ sót dòng đó. Đây cũng là hành vi gốc của LibreOffice.
- Không có patch HST nào thay đổi đường lọc. Tôi đã quét 587 patch. Không patch nào sửa queryevaluator, table3, typedstrdata, documen3, dbfunc hay dbdocfun. Có ba patch đi gần nhưng đã loại trừ:
  - `hst-sheets-excel-1900-dates.patch` chỉ đổi cách hiện ngày trong cây ngày của hộp lọc (checklistmenu.cxx:1247).
  - `hst-svl-string-pool-open-addressing.patch` (có trong 1.0.4): tôi đọc mã thì `intern()` vẫn trả cùng con trỏ cho chuỗi bằng nhau và chuỗi chữ hoa dùng chung. Lọc so sánh đúng hai con trỏ này. Thử nghiệm: chuỗi giống hệt ra đủ dòng, kể cả 400 dòng đi qua xlsx/ods.
  - `hst-calc-xlsx-sst-plain-strings.patch` vẫn đưa chuỗi qua `rPool.intern` (bước F1 ra đủ dòng).

## Ma trận tái hiện

Cả hai bản (deb q261204-030542-a33c 1.0.5-beta.1 và q261203-151255-556b 1.0.4) cho kết quả giống nhau, trừ dòng Q4 ghi chú bên dưới.

| Ca | Thao tác | Kết quả | Đánh giá |
|---|---|---|---|
| Q1/Q3 | A1, A2 cùng chữ, không có tiêu đề; Ctrl+Shift+L; bấm **Có** | A1 thành tiêu đề; danh sách có 1 mục; ra 1 dòng dữ liệu | đúng như LO gốc và Excel |
| Q2/Q4 | như trên, bấm **Không** | header=False; chọn giá trị thì hiện cả hàng 1 và 2 | đúng |
| A1, G1 | có tiêu đề "Dịch vụ", 2 ô giống hệt; chọn giá trị / gõ ô tìm kiếm | ra 2 dòng | đúng |
| G2, K2 | "Ngày 01 mình đổ mực máy in A" và "Ngày 02 ..."; gõ tìm kiếm hoặc dùng "Chứa" | ra 2 dòng | đúng |
| B1, B2 | Bộ lọc chuẩn "=", có hoặc không bật "Không trùng lặp" (cả bảng) | ra 2 dòng | đúng |
| B3 | Bộ lọc chuẩn chỉ trên cột chữ + "Không trùng lặp" | ra 1 dòng | đúng (Excel "Unique records only" cũng vậy) |
| A2, A4 | dòng thứ hai có khoảng trắng cuối / nbsp | ra 1 dòng; danh sách có 2 mục nhìn giống nhau | LO gốc |
| A3, G3, K3 | dòng thứ hai là NFD | ra 1 dòng; tìm kiếm và "Chứa" cũng bỏ sót | LO gốc |
| A5 | khác hoa/thường | ra 2 dòng | đúng |
| D1 | ô chữ gộp qua 2 dòng ngày | ra 1 dòng (ô dưới rỗng) | giống Excel |
| C1, A6, A7, G1(ngày) | hàng đã bị ẩn trước; ngày dạng văn bản; chữ do công thức tạo; lọc 2 ngày | đủ dòng | đúng |
| F1, F2 | 400 dòng, lưu/mở lại xlsx/ods rồi lọc | đủ dòng | đúng |

Ghi chú:
- E1/E2 trong script là ca giả do harness: `controller.select()` tạo vùng đánh dấu nên phạm vi tự nhận khác thao tác bấm chuột thật. Không dùng làm bằng chứng.
- Q4 trên 1.0.4 ra [0,1,2] vì phím tìm kiếm chưa kịp áp dụng. Trên 1.0.5 cùng ca ra [0,1]; đây là thời gian chờ của harness.

## Chuỗi bằng chứng (mã gốc, /data/hst-upstream/libreoffice-26.8.3.1)

- `sc/source/core/data/table3.cxx:3046-3071` `HasColHeader`: dòng 1 và dòng 2 đều là chữ thì trả false.
- `sc/source/ui/view/dbfunc.cxx:346-366` `ToggleAutoFilter`: khi trên trả false thì hiện hộp `STR_MSSG_MAKEAUTOFILTER_0`, nút mặc định `RET_YES`, và Có thì gọi `SetHeader(true)`. Nút lọc luôn nằm ở dòng đầu (`nRow = aParam.nRow1`).
- `sc/source/core/data/queryevaluator.cxx:370-376, 740-790`: phép "=" so con trỏ chuỗi trong pool (chữ hoa dùng chung). Chuỗi khác nhau ở bất kỳ code point nào (NFD, khoảng trắng, nbsp) thì không khớp.
- `sc/source/core/tool/typedstrdata.cxx:142-155`: danh sách trong hộp lọc gộp trùng bằng `compareIgnoreCase` theo code point, nên NFC và NFD thành 2 mục riêng.
- `sc/source/ui/cctrl/checklistmenu.cxx:1069`: ô tìm kiếm dùng `lowercase().indexOf()` theo code point, không chuẩn hóa Unicode.

## Đề xuất (chưa làm)

1. Trường hợp (a) không phải lỗi. Trả lời người dùng: thêm một dòng tiêu đề (ví dụ "Dịch vụ", "Ngày") trên dữ liệu rồi bật lọc lại; hoặc khi hộp hỏi hiện ra thì chọn "Không". Nếu muốn cải thiện trải nghiệm (P3), có thể sửa câu hỏi cho rõ, ví dụ "Dòng 1 ('…') sẽ thành tiêu đề và không được lọc". Không nên đổi nút mặc định, vì Excel luôn lấy dòng đầu làm tiêu đề.
2. Trường hợp (b) không có lỗi.
3. Văn bản lẫn NFC/NFD (thường do dán từ web/Zalo/PDF, hoặc gõ Unikey chế độ tổ hợp), P2 nếu được xác nhận: chuẩn hóa NFC khi so sánh trong lọc và danh sách lọc, hoặc tốt hơn là khi nhập/dán. Cách thứ hai gọn hơn, nhưng làm đổi dữ liệu của người dùng. Cần kiểm Excel trên HST5/HST3 trước khi quyết.

## Việc còn thiếu / câu hỏi cho người dùng

- File mẫu thật (xlsx/ods), hoặc ảnh chụp hộp lọc đang mở: danh sách có 1 hay 2 mục "đổ mực máy in A"?
- Bảng có dòng tiêu đề riêng không? Khi bật lọc có hiện hộp hỏi "Phạm vi không chứa phần đầu cột…" không, và đã bấm gì?
- Dữ liệu được gõ hay dán từ đâu? Unikey đang ở bảng mã/kiểu gõ nào (Unicode dựng sẵn hay tổ hợp)?
- Chưa kiểm Excel với NFC/NFD trên HST5/HST3. Tôi chưa xác nhận Excel có coi hai chuỗi tương đương chuẩn là bằng nhau không.

Script tái hiện (scratchpad, không commit): filtertest.py (API), filtergui.py (hộp lọc gõ tìm kiếm, "Chứa"), filtergui2.py (A1:A2 không có tiêu đề), run.sh.

Status: DONE_WITH_CONCERNS
