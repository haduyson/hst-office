# Pha 07 — Hàm tiếng Việt, công thức toán, VBA và add-in

## Bối cảnh và thứ tự bàn giao

Pha này có các mốc riêng. Hàm tiếng Việt phải có trước cổng Sheets v1. Bộ công thức toán bàn giao cho ứng dụng đầu tiên dùng đối tượng công thức. Trình thông dịch VBA dùng mô hình Excel trước, Word sau, rồi mới đến UserForm. Tệp có macro nằm ngoài tập đã nghiệm thu tiếp tục mở được trong HST Office cũ cho tới khi bỏ LibreOffice. Sau mốc đó, phạm vi macro theo câu hỏi 5 của [plan.md](plan.md): mặc định đề xuất là bảo toàn byte macro và báo rõ phần chưa chạy được. Mốc T0 (phát hành 1.0.4) và năng lực tác tử theo [lịch chung](plan.md). Dữ kiện phân nấc và bộ đo nằm trong [nghiên cứu VBA, add-in, Draw](../261118-1615-office-core-replacement-research/report-vba-addins-draw.md).

## Quyền sở hữu và giao diện

| Crate và vùng ghi duy nhất | Cung cấp | Đầu vào và nơi tích hợp |
|---|---|---|
| `crates/hst-viet-tools/**` | Hàm thuần đọc số, đọc tiền, bỏ dấu, tách họ tên, chuyển mã qua bảng có nguồn. Trả giá trị hoặc mã lỗi có kiểu. | Logic Python HST sau khi đủ quyền, dữ liệu từ `data/vietnamese/`, vector đã duyệt. Bộ tính hst-calc đăng ký hàm và chuyển đối số ô. Adapter XLSX của Sheets xử lý tên và liên kết bên ngoài. Writer/Sheets thực hiện chọn vùng, đổi phông và undo. |
| `crates/hst-equation/**` | AST toán, kết quả đọc có trạng thái giữ nguyên OLE, OMML ↔ AST, chuyển MTEF v5, bố trí baseline/advance và lệnh vẽ vector có lớp chữ. | Dữ liệu phông, hình học và layout pha 02. App chủ định dạng giữ quan hệ OOXML, binary OLE/ảnh dự phòng, neo và giao diện chuyển đổi. |
| `crates/hst-ovba/**` | Đọc/ghi CFB và dự án VBA (OVBA), giữ byte nguồn, stream lạ và chữ ký macro. Không có interpreter. | Sheets/Writer dùng để bảo toàn macro (V0) mà không phụ thuộc `hst-vba`. |
| `crates/hst-vba/**` | Phân tích khả năng của dự án, lexer/parser/interpreter Rust, `Variant`, lưu dự án, hợp đồng `MacroHost`, capability, lỗi `Unsupported`, điều khiển dừng. | Đặc tả đã duyệt MS-VBAL/OVBA/OFORMS. Đọc dự án qua `hst-ovba`. Host Excel nằm ở `crates/hst-sheets/desktop/src/macro_host/excel/**`, host Word ở `crates/hst-writer/desktop/src/macro_host/word/**`, nối handle Range/Document với giao dịch sửa mô hình, không đưa UI hoặc crate app vào interpreter. |
| `crates/hst-addins/**` | Trình quản lý cài từ tệp, định danh nhà phát hành, bảng UDF/callback/ribbon, đọc `.xlam/.dotm`, helper Windows XLL và giao thức giá trị UDF. | `hst-vba` sau cổng host, ID lệnh và giao diện ribbon pha 02. Nhận tệp qua lựa chọn rõ ràng, chế độ tin cậy/profile và kho khóa OS của pha 02 khi cần. |

Chỉ các cây trên (thêm `crates/hst-ocr/**` ở mục OCR) chứa mã và test của pha này. Hai thư mục host VBA thuộc pha 07 dù nằm trong gói desktop của app; chủ app giữ manifest và điểm đăng ký. Mỗi target kiểm hợp đồng thuộc cùng crate, code tích hợp của mỗi app do chủ app viết. Các trait/types và vector có version phải vào trunk trước phần cài đặt. Ví dụ, cùng phép gán Range qua `MacroHost` trả một giao dịch hoặc lỗi có mã. Host Excel đổi tập ô, host Word đổi khoảng ký tự theo quy tắc Word. Cả hai phải chạy cùng ca từ chối quyền, hủy giữa chừng và giữ nguyên tài liệu.

## Hàm tiếng Việt và tái dùng extension

1. Bên A khóa bộ vào/ra theo bản phát hành mốc T0 (1.0.4), gồm cả hành vi beta1–1.0.3. Rà quyền tác giả từng tệp Python, bản dịch, bảng mã, mẫu và bộ kiểm. Trường hợp Python đang AGPL chỉ port từ mã sau khi chủ sở hữu có quyền và cấp thêm giấy phép bằng văn bản. Nếu chưa, nhóm B viết theo đặc tả hành vi đã duyệt và kết quả thử hộp đen độc lập. Không trích mã từ hook hay thân patch. [Kiểm kê và nguồn quyền](../261118-1615-office-core-replacement-research/feature-inventory.md)
2. E-008/009/010 cấp hàm `DOCSO`, `DOCTIEN`, `BODAU`, `TACHHO`, `TACHTEN` cho Sheets v1. Kiểm dấu dựng sẵn/tổ hợp, tên đệm, khoảng trắng, giá trị âm, không, phần lẻ, đơn vị tự chọn, tiếng Anh, mặc định theo tệp. E-004/005 cùng bảng TCVN3/VNI → Unicode, một giao dịch undo cho vùng chọn. Sheets chỉ chuyển ô chữ, giữ công thức và số. Writer giữ nguyên định dạng ngoài vùng và đổi phông thích hợp. Các hàm thuần chạy offline cả khi mọi trình chạy macro bị tắt.
3. **VND()/USD() thuộc Sheets v1.** Giữ cả hai bố cục đối số của add-in workbook và XLL. Theo vector 4i, phân biệt cờ đọc đơn vị, charset, tên đơn vị/phần lẻ, hệ số và tách nhóm. Dùng số thập phân và quy tắc làm tròn của bản 1.0.3, nhận tối đa 15 chữ số nguyên, trả Unicode. Test ngôn ngữ đầu ra theo đối số dù đổi ngôn ngữ giao diện. Ví dụ cố định `VND(9.5)` cho “Chín phẩy năm mươi” ở bố cục mặc định. Kiểm biên tràn, đối số bỏ trống và lỗi thật theo bảng vector của phiên bản phát hành. [Quyết định 4i](../261117-2258-hst-office-1-0-3/plan.md)
4. Pha 05 phân giải đúng lời gọi tới `Ufunctions.xla/.xlam`, `AccHelperEx.xla`, `AccHelper.xll`, `_xll.VND` và `_xll.USD` trong cây công thức và quan hệ tệp. Đối chiếu `test_excel_addin_calls.py` và bộ tệp của nhánh 4i tại T0. Giữ công thức có tên giống trong chuỗi ký tự, tên sheet, add-in lạ, tham chiếu ô ngoài hoặc workbook do người dùng định nghĩa. Mở → tính → lưu bản sao → mở lại cho cùng giá trị khi máy chưa cài add-in. Ghi nhận hành vi xung đột tên và định dạng lưu với Excel thật trong corpus trước khi bật đường chuyển đổi.

Quyết định theo từng ID nằm tại [inventory-mapping.csv](inventory-mapping.csv). Bảng dưới ghi đích thực thi để tác tử không port cùng extension hai lần.

| ID E | Nơi thực hiện và vật liệu chọn lọc |
|---|---|
| E-001, E-002, E-013, E-014, E-015 | [Writer](phase-06-writer.md) nhận dữ liệu NĐ30/mẫu lề đôi, CSL và ca trích dẫn theo kiểu, quy tắc/trường trộn thư Word. Pha 02 gọi thiết bị in. |
| E-003 | [Nền tảng](phase-02-platform.md) giữ catalog/mẫu HST có quyền và lối Tệp tin → Mẫu. App thử mở đúng loại và số trang. |
| E-004, E-005, E-008, E-009, E-010 | Pha 07 giữ logic và vector ở trên. Hộp thoại, mặc định theo tệp, lưu undo và đăng ký lệnh nằm tại app. |
| E-006, E-007, E-011, E-012 | [Sheets](phase-05-sheets.md) giữ quy tắc định dạng, CSV UTF-8 không đổi kiểu, xóa dòng trắng và chuyển hàm HST thành giá trị khi xuất bản sao. Bổ sung ca E-011 chọn/vùng dùng, một Undo, không xóa số 0 hoặc công thức trả chuỗi rỗng ngoài quy tắc HST đã đo. |
| E-016, E-017, E-018, E-019, E-020, E-021, E-022, E-024, E-025 | Pha 02 giữ các giới hạn phiên bản cũ/khôi phục, báo lỗi và crash, chào mừng, Tùy chọn, trạng thái lệnh, manifest banner/kích thước và khởi chạy tự động. Tái dùng vector feed đã ký, lược bỏ click, impression, ID máy và tham số theo dõi. |
| E-023 | Pha 07 giao `hst-addins` tiếp nhận luồng trợ lý OpenAI/Gemini/Claude sẵn có sau khi chủ dự án duyệt quyền riêng tư và quyền chuyển mã. Mặc định tắt. Người dùng chọn nội dung, nhà cung cấp và xác nhận trước khi gửi. Khóa nằm trong kho OS. Ghi lựa chọn và chủ thực thi tại CSV, giữ đường dùng bản cũ khi chưa được duyệt. |

**I/X liên quan.** [Nền tảng](phase-02-platform.md) thực hiện nhận diện, shell, ribbon v3, KeyTips, hồ sơ, banner, trợ giúp, cập nhật có chữ ký theo kênh/khóa quản trị và bộ cài từng OS. [Di trú](phase-08-migration.md) kiểm cài song song, giữ lựa chọn loại tệp và rollback. [Nền móng](phase-01-foundation.md) xử lý công việc build và chuẩn giấy phép. Với X-006, đăng ký add-in chỉ sau khi chọn tệp và xác nhận, nút Hủy là mặc định. Tệp `.oxt` hiện cần chuyển giao cho bộ cũ, đề nghị bỏ runtime UNO chờ chủ sở hữu ký. X-016 và I-015 là bộ đếm sử dụng bị loại theo quyết định ngày 18/11. Từng dòng I-001–018, X-001–057 có một chủ, một hành động và ghi chú tương thích trong CSV. Pha 07 chỉ đăng ký lệnh qua các hợp đồng này.

## OCR mang từ 1.0.4 sang

Quyết định 22/11/2026: tiện ích OCR của 1.0.4 là phần mở rộng, chạy trên máy người dùng, nhận chữ, công thức và bảng cho Writer và Sheets, không làm cho PDF.
- **Yêu cầu với 1.0.4 (để mang sang được):** lõi nhận dạng (tiền xử lý, mô hình, hậu xử lý) là thư viện hoặc tiến trình riêng, không import UNO, nhận ảnh và trả JSON có phiên bản: khối chữ kèm tọa độ, công thức dạng LaTeX, bảng dạng lưới ô. Mã lõi theo `LicenseRef-HST-Proprietary`, không theo AGPL như Python extension cũ. Mô hình và runtime (ví dụ ONNX Runtime MIT, Tesseract Apache-2.0) phải có giấy phép thương mại và ghi vào danh mục notices. Lớp UNO chỉ chèn kết quả và đăng ký lệnh.
- **Trong bộ Rust:** crate `hst-ocr` (dịch vụ native) gọi lõi qua đúng giao tiếp JSON đó, ban đầu dùng lại tiến trình lõi nguyên vẹn (action `reuse` nếu P-03 xác nhận quyền), sau đó mới xét viết lại phần tiền/hậu xử lý bằng Rust. Writer chèn khối chữ, công thức (LaTeX → AST của `hst-equation`) và bảng. Sheets chèn lưới ô. Kiểm vi/en, máy cấu hình thấp và hủy giữa chừng.
- **Kiểm kê:** OCR là ID mới trong `inventory-addendum-1-0-4.csv` (P-10), không sửa bảng 205 dòng.

## Công thức toán dùng chung

1. Chốt đầu vào độc lập theo hồ sơ 1.0.3. Chỉ port phần HST sở hữu của bộ đọc clean-room MTEF **v5** dùng cho MathType **4–7**, cùng nguồn gốc, quyền và ca số đo. Bài đo cũ có 3.845 đối tượng v5 và 369 v3. Phân biệt phiên bản MTEF với phiên bản sản phẩm. Giữ Equation.3/v3 theo hợp đồng tự chuyển hiện hành. Kiểm 15 vector cấu trúc, mẫu hỏng/cụt, cấu trúc lồng và các báo cáo corpus sau khi khóa với bản 1.0.3 đã phát hành. [Kết quả 1.0.3](../261117-2258-hst-office-1-0-3/reports/phase-4a-equation-feasibility.md) · [Bộ đo và các lỗi OMML](../261117-2258-hst-office-1-0-3/reports/phase-4a-equation-feasibility-appendix.md)
2. M-001–005 trả hình vector và đoạn chữ có thể tìm khi in/xuất. Giải mã TCVN3/VNI cho preview WMF/EMF, ánh xạ Euclid và Symbol, đo mũi tên liền trên Linux thiếu phông, dùng cỡ chữ bao quanh cho OMML. Chọn phông hệ thống hay phông có quyền phân phối đúng allowlist. M-006–008 thuộc Writer, gồm căn đối tượng inline, RTF `\up`/`\dn` và nhấp đúp OLE khi thiếu ứng dụng. Pha 07 cung cấp baseline, giới hạn và nguyên nhân thất bại cho Writer.
3. M-009–011 bao gồm cung, mũi tên phản ứng co giãn, chỉ số trước, ma trận, mẫu Toán/Lý/Hóa và ngữ nghĩa định dạng hóa học (giữ F1/B2 thường khi thích hợp). Host app đặt nút, áp chỉ số trên/dưới thật, chuyển cả tài liệu theo một bước Undo, có tiến độ. Chuyển khi mở mặc định tắt. Gặp OLE chưa đọc được, giữ nguyên cả binary và preview. File `.doc/.xls/.ppt` dùng đường cũ nếu chưa đảm bảo chỉnh sửa được. Với bản đã chuyển, Word phải mở và sửa được OMML, mở lại không mất dấu bằng đầu dòng, chỉ số trước hoặc ô ma trận. Dùng cùng display list cho màn hình, in, xuất PDF.

## Tầng VBA và add-in

| Cổng và quan hệ phụ thuộc | Hành vi phải có trước khi bật |
|---|---|
| **V0 — bảo toàn**, trước Sheets v1 và Writer v1 | Đọc project, module, codepage và form từ `vbaProject.bin`, kiểm cả các part chữ ký liên quan. Giữ nguyên byte project, chữ ký và quan hệ gói khi không sửa macro. Xác nhận hoặc hủy trước khi mất macro do đổi định dạng. Khi sửa dự án đã ký, không được giữ dấu hiệu “chữ ký hợp lệ” cũ. Tệp cần chạy macro ngoài ma trận đi qua `hst-handoff`. |
| **V1 — ngôn ngữ, rồi host Excel**, sau khi API sổ/ô và giao dịch ổn định | Tự viết parser và interpreter theo MS-VBAL. Variant/Empty/Null/Error, ép kiểu, ByRef/ByVal, Let/Set/thành viên mặc định, Option Compare, On Error, mảng/lớp/sự kiện, biên dịch theo yêu cầu, UDF. Hỗ trợ Alt+F11/chỉnh module qua host. Đối chiếu danh mục thực thi V-001–013, giữ ODT/ODS, DOC/XLS trong bộ cũ cho tới khi đủ cổng lưu và mở lại. Range/Cells, Workbook/Worksheets, tên/codename, Find/Sort/AutoFilter/ListObjects, thuộc tính và sự kiện Open/Change. Dictionary, RegExp, FSO theo quyền. Đưa Open/Add/SaveAs/Close, Copy/PasteSpecial, End/UsedRange, PageSetup, PrintOut và xuất PDF vào ca có oracle. Mỗi thao tác tệp/in hỏi quyền tương ứng. Tách API đã có kết quả đúng khỏi API cần chuyển giao. |
| **V2 — host Word**, sau V1 và mô hình Writer | Range/Selection, Find, paragraphs, tables, bookmarks, inline shapes, fields, footnotes, Document_Open. Kiểm thứ tự ký tự, kết quả trộn thư, Find dừng đúng. Cross-app gọi bằng mô hình nội bộ được duyệt. Giữ dự án Word gốc cho tới khi tệp mới do HST ghi qua kiểm mở/sửa/chạy trong Word thật. |
| **V3 — UserForm**, sau V2 | Đọc/ghi MS-OFORMS, dựng layout/sự kiện và thuộc tính ở V-005/010, hỗ trợ IME và nhãn trợ năng cả hai locale. Excel/Word thật phải nạp, hiện, chạy, sửa và lưu lại form mới. Form cũ giữ nguyên stream nếu chưa có thay đổi. Clipboard/UI do app qua shell. |
| **Add-in VBA** | Sau khi thông qua cả V1, V2 và V3, mới phát hành trình nạp `.xlam` cho Excel rồi `.dotm` cho Word. Có thể chuẩn bị corpus và hợp đồng sau khi từng host ổn định. Cài/gỡ từ tệp do người dùng chọn, đăng ký UDF và callback, chuyển customUI sang ID ribbon ổn định, dùng policy chung cho Auto_Open/AutoExec. Kiểm trùng tên/tên nội tại, phiên bản, ngắt callback khi gỡ, khởi động lại và UDF sau mở lại. |
| **XLL — chỉ UDF Windows**, sau add-in VBA | Dựng khai báo ABI clean-room theo tài liệu công khai có quyền, kiểm kiến trúc DLL/ABI trước khi nạp. Chỉ nhận UDF được hỗ trợ và kiểu XLOPER12 đã khóa, tách helper tiến trình giới hạn quyền. Crash, timeout, ABI sai hoặc callback ngoài tập trả lỗi và tắt add-in. Trên macOS/Linux báo rõ không thể thực thi XLL. HST cũ cũng chưa có runtime XLL. Chỉ chuyển để xem/bảo toàn sổ khi đích đã qua phép thử ấy. Không tính mở sổ là đã thực thi UDF. COM/VSTO, Office Web Add-ins và Power Query nằm ngoài phạm vi. |

Nguồn chuẩn công khai đọc được bởi cả bên A và B theo danh sách cho phép. [MS-VBAL](https://learn.microsoft.com/en-us/openspecs/microsoft_general_purpose_programming_languages/ms-vbal/d5418146-0bd2-45eb-9c7a-fd9502722c74) · [MS-OVBA, module và PerformanceCache](https://learn.microsoft.com/en-us/openspecs/office_file_formats/ms-ovba/c66b58a6-f8ba-4141-9382-0612abce9926) · [MS-OFORMS](https://learn.microsoft.com/en-us/openspecs/office_file_formats/ms-oforms/9c79701a-8c3e-4429-a139-b60ac3a1d50a) · [Microsoft Excel XLL](https://learn.microsoft.com/en-us/office/client-developer/excel/creating-xlls)

### Thực thi và giám sát quyền

- Chỉ diễn giải nguồn VBA đã giải nén. Bỏ qua PerformanceCache/p-code khi đọc. Nếu không có nguồn tin cậy, thiếu tính năng, tài liệu từ Internet bị chặn hoặc người dùng chưa cho chạy, giữ macro bất hoạt, hiển thị lý do ở vi/en. Chỉ phát sự kiện Auto_Open sau khi chính sách cho phép chạy tài liệu đó. Kiểm tin cậy từ nguồn tệp, chữ ký project và chính sách quản trị trước khi hỏi cấp quyền.
- Dùng worker native tách tiến trình, không giữ handle file tài liệu hoặc khóa ký. Chủ tài liệu chỉ cung cấp handle tài liệu đang mở và một tập thao tác có kiểu. Broker kiểm quyền cho mỗi thao tác. Quyền đọc/ghi tệp ngoài chỉ cấp cho đường dẫn cụ thể do người dùng chọn. Giới hạn CPU, bộ nhớ, độ sâu, số sự kiện lồng và thời gian. Có nút Dừng. Chỉ commit giao dịch đã xác nhận thành công, bỏ giao dịch dở khi hủy/worker chết. Mạng, shell, COM, `Declare` tùy ý và khởi chạy tiến trình bị chặn trong tập này. UDF tính lại chỉ nhận dữ liệu ô và trả giá trị/lỗi.
- Thiết lập sandbox Windows cho tiến trình XLL trước khi nạp DLL. Hệ điều hành giới hạn tệp, mạng và tiến trình con ngay cả trong mã khởi tạo của DLL. Duyệt từng binary bằng danh sách nhà phát hành/hash và xác nhận người dùng. Broker truyền giá trị có giới hạn kích thước, không truyền con trỏ trong bộ nhớ của host. Không bật XLL trên cấu hình chưa kiểm chứng các giới hạn. Log cục bộ chỉ ghi quyết định, loại quyền/mã lỗi, loại bỏ mã macro, giá trị ô và nội dung tài liệu.

## Kiểm thử và cổng đi tiếp

Đây là tên test target mà chủ từng crate phải cung cấp sau T0. Oracle Excel/Word thật dùng máy cách ly, bản ghi kết quả có phiên bản, SHA-256 mẫu và profile. Ca từ cơ quan có đồng ý chỉ chạy trên runner riêng.

```sh
cargo test --locked -p hst-viet-tools --test vietnamese_vectors
cargo test --locked -p hst-equation --test equation_roundtrip
cargo test --locked -p hst-ovba --test vba_storage
cargo test --locked -p hst-vba --test vba_language
cargo test --locked -p hst-vba --test vba_hosts
cargo test --locked -p hst-vba --test vba_forms
cargo test --locked -p hst-vba --test macro_policy
cargo test --locked -p hst-addins --test addin_packages
cargo test --locked -p hst-addins --test xll_udf
```

- **Sheets v1.** 100% vector hàm tiếng Việt ra đúng giá trị hoặc lỗi với vi/en. 100% fixture tham chiếu add-in 4i giữ đúng đối số và cho kết quả khi tắt VBA, kể cả lưu và mở lại. Cài, nạp hoặc gỡ add-in không được thay đổi công thức trước đó ngoài lựa chọn đã duyệt.
- **Công thức toán.** Đọc đúng độ dài mọi fixture đã phân lớp, ca hỏng trả lý do và giữ OLE. So nội dung AST và ảnh với Word/MathType, kiểm có lớp văn bản ở PDF. Nghiệm thu hồi quy mới cho M-004/005/008, cùng Writer so baseline, số trang, khả năng sửa OMML trong Word và cờ chưa sửa sau khi mở.
- **V0–V3.** Chạy census 962 tệp, 2.418 thủ tục làm chuẩn hồi quy và tách kết quả theo ngôn ngữ/host/form. Số nền cũ 53,3% hoàn tất không lỗi chưa đo đúng đầu ra. Bổ sung bộ macro Việt đã ẩn danh có quyền dùng, chia tập phát triển/giữ kín và khóa danh mục hỗ trợ từng tầng **trước** khi chạy. Báo đủ mẫu số cho đúng giá trị/side effect như Office, sai, không hỗ trợ, timeout, crash. Không gộp “chạy xong” vào tỷ lệ đúng. Từng ca trong danh mục phải đúng 100%, 0 sửa mất dữ liệu, 0 leo quyền, có trạng thái bảo toàn/chuyển giao theo năng lực thực của đích cho mọi lớp chưa hỗ trợ. Số lượng và độ đại diện mẫu cơ quan cần chủ sở hữu ký tại G0. Thiếu oracle thì tầng tương ứng chưa phát hành.
- **Bảo mật và tương thích.** Test giữ byte VBA và form/chữ ký khi chỉ sửa ô hoặc đoạn, Windows-1258 ↔ NFC cả tên module, xử lý lưu định dạng mất macro, phát hiện module lỗi, dừng vô hạn và tài liệu còn mở được sau crash worker. Dùng macro đã ký và chưa ký, tệp tải về, cùng tệp bị biến đổi để kiểm không tự chạy. XLL phải chứng minh chặn truy cập cấm từ DLL, xử lý timeout/startup/gỡ sạch và hoàn trả lỗi ô có thể truy nguyên. Rà quyền SDK trước khi ra Windows. Mẫu Windows chạy trong VM cách ly với tệp thử và mạng bị chặn. Gói việc quyền/ABI do người chuyên trách duyệt trước merge.

## Rủi ro và quay lui

Bộ 962 tệp nghiêng về macro tiếng Anh, nên ghi tỷ lệ riêng cho tệp cơ quan và phát hành theo tập chức năng đã ký duyệt. Giữ byte gốc cho Word VBA/UserForm và định dạng chưa qua Office thật. Không lưu đè khi không chứng minh được bảo toàn. Nếu một tầng không đạt, tắt đăng ký của tầng đó, giữ hàm thuần tiếng Việt, hiển thị lựa chọn mở bằng HST Office cũ. Nếu chưa có quyền port một module, quay lại đặc tả đã xét của nhóm A. Chưa được phép bỏ hành vi kiểm kê cho tới khi chủ sở hữu xác nhận bằng văn bản trong cổng di trú.
