# VBA, add-in Office và gộp HST PDF với Draw trên lõi Rust (18/11/2026)

Người viết: researcher (Claude). Phạm vi: chỉ nghiên cứu, không sửa mã hay tệp kế hoạch. Mọi nguồn web truy cập ngày 18/11/2026 (Asia/Saigon), trừ khi ghi ngày khác. **[Đoán]** đánh dấu ước đoán chưa kiểm chứng.

Clean-room: với `patches/libreoffice/hst-vba-*.patch` và `hst-macro-save-guard.patch`, tôi chỉ đọc phần mô tả trước dòng `---`/`diff`, không đọc thân diff và không đọc mã LibreOffice.

## Kết luận trước

1. **VBA: nên tự viết trình thông dịch VBA bằng Rust (phương án a), làm theo từng nấc, lấy bộ kiểm 962 tệp HST đang có làm thước đo.** Không có thư viện mã nguồn mở nào vừa đủ trưởng thành vừa cho dùng trong sản phẩm mã đóng:
   - grammar ANTLR VBA/VB6 và Rubberduck theo GPL-3.0;
   - Wine VBScript theo LGPL;
   - `vb6parse` (MIT) chỉ phân tích cú pháp, không chạy mã;
   - `elixcee` (MIT) chạy được VBA nhưng mới 4 tháng tuổi, 5 sao trên GitHub.

   Microsoft ngừng cấp phép VBA cho khách hàng mới từ 1/7/2007, nên HST không nhúng được VBA thật. Trong lúc lõi Rust chưa có VBA, tệp có macro mở bằng HST Office bản LibreOffice, giống nút "Sửa trong HST Draw" hiện nay. Chạy macro bằng Office đã cài trên máy chỉ nên là tùy chọn phụ trên Windows.

2. **Add-in: việc nên làm trước không phải là "nạp add-in Microsoft", mà là làm cho tệp dùng add-in Việt Nam tính đúng mà không cần cài thêm gì.** Tức là cung cấp sẵn hàm tương thích `VND()`/`USD()`. Hai add-in phổ biến nhất cung cấp các hàm này: VnTools (.xla/.xlam, VBA) và AccHelper (.xll).
   - Thứ tự tiếp theo: nạp .xlam/.dotm (cần bộ máy VBA), rồi XLL chỉ trên Windows và chỉ phần UDF.
   - Không làm:
     - COM/VSTO: chỉ chạy trên Windows và phải dựng lại toàn bộ mô hình COM của Office;
     - Office Web Add-in: giấy phép Office.js chỉ cho dùng trong ứng dụng "tương tác với Microsoft 365";
     - Power Query/Power Pivot.

3. **PDF và Draw: nên gộp thành một ứng dụng, giữ tên "HST PDF", thêm chế độ "Sửa" và "Vẽ", chọn lọc tính năng của Draw.** Về nhận định "Draw chủ yếu dùng để sửa PDF": **chưa đủ dữ liệu để xác nhận hay bác bỏ.**
   - 31 báo lỗi người dùng 1.0.3: không cái nào ghi ứng dụng Draw hay nhắc tới PDF.
   - Thiết kế của chính HST nghiêng về nhận định này: HST PDF có nút "Sửa trong HST Draw", và thẻ PDF của Draw có nhóm "Sửa PDF" đứng đầu.
   - Bên ngoài HST, Draw được giới thiệu là công cụ vẽ vector, lưu đồ và bản vẽ kỹ thuật.
   - Ribbon Draw 1.0.3 có 20 thẻ, 379 mục, 256 lệnh. Chỉ 9 mục thuộc PDF; phần lớn còn lại là hình vẽ, chữ, sắp xếp, 3D, ảnh, bảng, biểu mẫu.

4. **Ảnh hưởng tới kế hoạch HST PDF (chỉ là gợi ý):** giữ nguyên phạm vi v1 (xem, ký), thêm ba điều chỉnh:
   - thiết kế crate `hst-pdf-model` sửa được ngay từ pha 03 (định danh đối tượng ổn định, bộ ghi gia tăng);
   - thêm phép thử "sửa chữ tiếng Việt trong PDF thật" vào pha 02;
   - thêm pha "Sửa" ở v1.1–v1.2 và pha "Vẽ" ở v2, có tiêu chí để bỏ Draw bản LibreOffice.

---

## A. VBA trong lõi Rust

### A1. HST hiện chạy được gì (nguồn nội bộ, 18/11/2026)

Nguồn:
- phần mô tả của 55 bản vá `hst-vba-*.patch` và `hst-macro-save-guard.patch`;
- `extensions/hst-vietnamese-tools/help/macro-vba.html`;
- `/home/wt-ribbon-mockup-102/plans/reports/vba-261105-1400-real-macro-coverage.md`;
- `tests/runtime/vba-corpus/` (chỉ có trong các worktree, không có trên `main`).

**Chạy được:**
- **Ngôn ngữ:**
  - `#If`/`#Const` (20 % tệp dùng), `Debug.Print` (18 %), tên có tiền tố thư viện như `VBA.Len` (13 %), `Option Compare Text`;
  - `Public Event`/`RaiseEvent`, `Implements`, `Friend`;
  - một mô-đun lỗi biên dịch không chặn các mô-đun khác (biên dịch theo yêu cầu);
  - `Err 9` đúng số lỗi;
  - `Sleep`/`GetTickCount` chạy khi không có Windows.
- **Thư viện:** `Scripting.Dictionary`, `FileSystemObject` (10 % tệp), `VBScript.RegExp` (6 %), đều viết lại để chạy trên cả 3 hệ điều hành; `SaveSetting`/`GetSetting`.
- **Excel:**
  - Range, Cells, Find, Sort, AutoFilter, FormatConditions, RemoveDuplicates, TextToColumns;
  - ListObjects (7 %), Shapes/OnAction, chuỗi số liệu biểu đồ;
  - thuộc tính Workbook, FileDialog, ThemeColor (4 %);
  - sự kiện `Workbook_Open`/`Worksheet_Change`; UDF dùng trong ô.
- **Word:** Range, Selection, Find, Paragraphs, Words, Tables, InlineShapes, Comments, Fields, Bookmarks, Footnotes, `Document_Open`.
- **UserForm:** tạo mới, sự kiện, ghi theo MS-OVBA/MS-OFORMS.
- **Tiếng Việt:** mã trang Windows-1258 được dựng thành NFC; tên mô-đun có dấu gọi được; lưu lại không đổi byte.
- **Bảo mật:** mức mặc định là Vừa, luôn hỏi trước khi chạy.

**Số đo trên 962 tệp** (container không mạng, báo cáo 05/11/2026, bản batch 3):
- 2.418 thủ tục được chạy, **53,3 % kết thúc không lỗi** (trước đợt sửa: 38,6 %). "Không lỗi" chưa có nghĩa là kết quả đúng.
- Bộ hồi quy 113/116. Bộ kiểm Word VBA của upstream 34/37.

**Lỗi đã biết:**
- 153 thủ tục không trả về, chủ yếu vì mô-đun chưa biên dịch được;
- 132 lỗi "object not set";
- 78 lỗi do `New` lớp chỉ có trên Windows;
- 55 thủ tục quá thời gian;
- `Declare` (trừ Sleep/GetTickCount);
- PivotCaches, QueryTables, SlicerCaches; Control.BackColor;
- văn phòng sập ngẫu nhiên ở 1/3 lượt chạy hồi quy.

**Với Office thật:**
- Word từ chối dự án VBA do HST ghi ("Could not open macro storage"). Vì vậy tệp Word giữ nguyên dự án gốc và bỏ phần sửa macro.
- Excel không nạp form do HST ghi, nên tệp có form cũng giữ dự án gốc.

Bộ kiểm có 773 tệp từ GitHub, nghiêng về tiếng Anh và **không đại diện cho macro của cơ quan hay doanh nghiệp Việt Nam**.

**Bài học:** hơn 55 bản vá trên một bộ máy VBA đã có sẵn mới đưa được tỉ lệ lên 53 %. Mang sang lõi mới được: bộ kiểm 962 tệp và hộp cát, các script `census.py`, `static_scan.py`, `macro_policy.py`, các ca hồi quy, và phần mô tả hành vi trong tiêu đề bản vá (dùng làm đặc tả). Không mang được thân diff, vì đó là mã MPL.

### A2. Một bộ máy tương thích cần những gì

| Phần | Đặc tả công khai | Quy mô đo được | Ghi chú |
|---|---|---|---|
| Ngôn ngữ | [MS-VBAL](https://learn.microsoft.com/en-us/openspecs/microsoft_general_purpose_programming_languages/MS-VBAL/d5418146-0bd2-45eb-9c7a-fd9502722c74), ứng với VBA 7.0/7.1 | Thư viện chuẩn: 136 trang hàm, 78 trang câu lệnh, 151 trang lỗi (đếm cây [MicrosoftDocs/VBA-Docs](https://github.com/MicrosoftDocs/VBA-Docs), 18/11/2026) | Phần khó: Variant và ép kiểu, `Let`/`Set`, thành viên mặc định, `ByRef` mặc định, `On Error Resume Next`, `WithEvents` |
| Lưu dự án | [MS-OVBA](https://learn.microsoft.com/en-us/openspecs/office_file_formats/ms-ovba/c66b58a6-f8ba-4141-9382-0612abce9926) | Luồng `dir`, `PROJECT`, các mô-đun, thuật toán nén, chữ ký | Có `cfb` (MIT, 88 triệu lượt tải) và [`ovba`](https://crates.io/crates/ovba) (MIT, chỉ đọc) |
| P-code và mã nguồn | MS-OVBA: PerformanceCache "version-dependent… MUST be ignored on read" | Không áp dụng | **Chỉ chạy từ mã nguồn.** Office chạy p-code khi khớp phiên bản, là cơ sở của [VBA stomping (MITRE T1564.007)](https://attack.mitre.org/techniques/T1564/007) |
| UserForm/MSForms | MS-OFORMS cộng MS-OVBA | Gộp trong VBA-Docs: thuộc tính 222, sự kiện 45, đối tượng 94 trang | Khó nhất về tương thích ngược (A1) |
| Mô hình Excel | Tài liệu tham khảo, không phải đặc tả | **627 đối tượng, 271 enum, 5.098 trang thành viên** (`api/Excel.*`) | Macro thường chỉ dùng vài chục đối tượng lõi **[Đoán: dưới 60]** |
| Mô hình Word | Như trên | **400 đối tượng, 300 enum, 5.521 trang thành viên** | Range/Selection theo vị trí ký tự khó hơn Excel |
| Thư viện Office dùng chung | Như trên | 1.241 trang thành viên (CommandBars, FileDialog…) | |
| Scripting/VBScript | Tài liệu tham khảo | Dictionary, FSO, TextStream, RegExp | HST đã có bản riêng (trên LibreOffice) |
| `Declare`/Win32 | Không áp dụng | Còn 28 thủ tục / 4 tệp lỗi | Chỉ giả lập các hàm hay dùng |
| ActiveX, `CreateObject` COM | Không áp dụng | 78 thủ tục lỗi | Chỉ làm được trên Windows qua cầu COM |

### A3. Mã nguồn mở hiện có

| Dự án | Làm được | Giấy phép | Độ trưởng thành | Dùng trong mã đóng? |
|---|---|---|---|---|
| [vb6parse](https://crates.io/crates/vb6parse) (Rust) | Phân tích VB6, không chạy | MIT | 1.2.4, 7.535 lượt tải, 12/9/2026 | **Được**, dùng làm nền hoặc tham khảo. Thiếu cú pháp riêng của VBA7 **[Đoán]** |
| [elixcee](https://github.com/kent-tokyo/elixcee) (Rust/Py/WASM) | Chạy "data-processing VBA" | MIT | Tạo 21/6/2026, 5 sao, 858 lượt tải | **Được**, nhưng còn non. Đưa vào phép thử, không dựa vào |
| [grammars-v4 vba6](https://github.com/antlr/grammars-v4/blob/master/vba/vba6/vba.g4) | Grammar | **GPL-3.0** (đầu tệp) | Ổn định | **Không** |
| [Rubberduck](https://github.com/rubberduck-vba/Rubberduck) | Grammar và phân tích VBA | **GPL-3.0**, archived | Ngừng | **Không** |
| [oletools/olevba](https://github.com/decalage2/oletools) | Trích mã, phát hiện IOC | BSD-2 | 3.452 sao | Được, nhưng chỉ trích mã |
| [ViperMonkey](https://github.com/decalage2/ViperMonkey) | Giả lập VBA để phân tích mã độc | Văn bản kiểu BSD **[Đoán]** | Cập nhật lần cuối 7/2024 | Chỉ tham khảo hành vi |
| [pcodedmp](https://github.com/bontchev/pcodedmp) | Dịch ngược p-code | **GPL-3.0** | Ngừng từ 2021 | Không |
| Wine `dlls/vbscript` | VBScript | **LGPL-2.1+** | Trưởng thành | Không |
| LibreOffice Basic | Basic có chế độ VBA | MPL-2.0 | Trưởng thành | Chỉ tham khảo qua tài liệu, không đọc mã |
| [twinBASIC](https://nolongerset.com/twinbasic-update-june-30-2026/) | Trình biên dịch VB6/VBA | Thương mại, mã đóng | Đang phát triển | Không nhúng được |

Kết luận: không có thành phần nào vừa dùng ngay được vừa hợp giấy phép. Phần tốn công nhất là mô hình đối tượng, mà phần này buộc phải gắn với mô hình tài liệu Rust của HST.

### A4. Đối thủ làm thế nào

| Sản phẩm | Cách làm | Nguồn |
|---|---|---|
| WPS | Năm 2013 thêm "vài trăm API macro VBA" cho bảng tính. Trang ngày 14/9/2026 lại viết "no longer supports the use of VBA". **Mâu thuẫn.** Có thể dùng runtime VBA của Microsoft qua giấy phép cũ **[Đoán]**. Có thêm macro JS | [Impress Watch](https://forest.watch.impress.co.jp/docs/news/648892.html), [WPS](https://www.wps.com/academy/how-to-download-vba-support-library-for-wps-office-a-detailed-guide-quick-tutorials-1878140/) |
| ONLYOFFICE | Chỉ macro JS. Từ 9.0 có AI chuyển VBA sang JS, kèm cảnh báo "not always perfect" | [api.onlyoffice.com](https://api.onlyoffice.com/docs/macros/guides/converting-vba-macros/) |
| Google Sheets | Apps Script. Macro Converter chỉ có cho gói Enterprise Plus/Education Plus; UserForm phải làm lại tay | [developers.google.com](https://developers.google.com/apps-script/guides/macro-converter/overview) |
| SoftMaker | BasicMaker, giống VBA, chỉ trên Windows | [help.softmaker.com](https://help.softmaker.com/basicmaker2024/en/welcome.html) |
| CHITUP | Giữ nguyên byte VBA/ActiveX, không chạy | report-claude-opus.md ([chitup.com/features](https://chitup.com/features/)) |
| Collabora | Lõi LibreOffice, VBA "not complete". Bản Online tắt macro mặc định | [collaboraonline.com](https://www.collaboraonline.com/blog/how-to-use-and-manage-macros-in-collabora-online/) |
| Microsoft | Ngừng cấp phép VBA cho khách hàng mới từ 1/7/2007 | [learn.microsoft.com bb190538](https://learn.microsoft.com/en-us/previous-versions/msdn10/bb190538(v=msdn.10)) |

### A5. Phương án kiến trúc

Mọi con số công sức đều là **[Đoán]**, tính theo đội có 1–2 người chuyên về ngôn ngữ.

| Phương án | Công sức | Độ phủ | Rủi ro | Đánh giá |
|---|---|---|---|---|
| **(a) Trình thông dịch Rust cộng mô hình đối tượng HST** | Lõi ngôn ngữ và thư viện 8–12 người-tháng; Excel lõi 6–10; Word lõi 6–10; UserForm 6–9; trình soạn và gỡ lỗi 4–6. **Tổng 30–47 người-tháng** | Bằng mức HST hiện nay sau khoảng 18–24 tháng; chạy trên 3 hệ điều hành và WASM | Ngữ nghĩa VBA lắt léo; mô hình đối tượng phải tự đo trên Office thật | **Chọn.** Là tài sản riêng, không vướng giấy phép, kiểm soát được bảo mật |
| (b) Chuyển mã sang JS/Rhai/Lua (Boa/QuickJS) | Trình chuyển 6–9; mô hình đối tượng tốn như (a) | Kém ở `On Error Resume Next`, `ByRef`, Variant | Khó gỡ lỗi từng dòng VBA | Không chọn. Có thể làm sau thành tính năng "xuất sang macro JS" |
| (c) HST Office bản LibreOffice làm tiến trình phụ | 1–2 | Mức hiện tại (53 %) | Phải mở rồi lưu lại qua bộ lọc nên mất độ trung thực; không chạy sự kiện trực tiếp; bộ cài thêm khoảng 300 MB **[Đoán]** | **Dùng làm cầu tạm thời.** MPL ràng buộc theo từng tệp nên không lây sang mã đóng; vẫn phải công bố các tệp MPL đã sửa |
| (d) Gọi Office đã cài qua COM (Windows) | 1–2 | 100 % nếu máy có Office, 0 % nếu không | Không nhúng được VBE7. Hợp pháp **[Đoán, cần luật sư]**, nhưng đi ngược mục tiêu thay Office | Chỉ làm tùy chọn, sau cùng |

**Tập con nên làm trước cho người Việt.**

Tín hiệu từ diễn đàn và hướng dẫn:
- đọc số thành chữ: hàm `DocSo` trên [GPE](https://www.giaiphapexcel.com/diendan/goto/post?id=242646); VnTools có 807.712 lượt tải theo [download.com.vn](https://download.com.vn/vntools-110998) (số liệu từ báo cáo HST ngày 06/11);
- gộp tệp hoặc sheet ([GPE](https://giaiphapexcel.com/diendan/goto/post?id=905856));
- in hàng loạt và xuất mỗi sheet ra một PDF ([GPE](https://giaiphapexcel.com/diendan/goto/post?id=905927), [DataNumen](https://www.datanumen.com/vi/blogs/2-methods-quickly-save-excel-worksheet-separate-pdf-file/));
- điền mẫu từ danh sách ([DataNumen](https://www.datanumen.com/vi/blogs/open-populate-template-excel-vba/)).

Các nấc:
- **Nấc 1:**
  - toàn bộ MS-VBAL trừ `Declare`;
  - UDF dùng trong ô;
  - Excel: Range, Cells, Worksheets, Workbooks.Open/Add/SaveAs/Close, `Dir()`, Copy/PasteSpecial, Sort, AutoFilter, Find, End, UsedRange, PageSetup, `PrintOut`, `ExportAsFixedFormat`;
  - Dictionary, FSO, RegExp;
  - MsgBox, InputBox, FileDialog;
  - sự kiện `Workbook_Open` và `Worksheet_Change`.
- **Nấc 2:** Word (Range, Find, Tables, Bookmarks) và trộn thư điều khiển từ Excel qua `CreateObject("Word.Application")`. HST có lợi thế vì cả hai mô hình nằm trong cùng một tiến trình.
- **Nấc 3:** UserForm.
- **Nấc 4:** biểu đồ, Pivot, `Declare`.

Nấc 1 có thể phủ phần lớn macro văn phòng Việt Nam **[Đoán, chưa có bộ tệp Việt Nam để đo]**.

### A6. Bảo mật

**Office hiện làm gì.** Từ bản 2203 (2022), Office chặn macro trong tệp tải từ Internet và bỏ nút "Enable Content" ([Tech Community](https://techcommunity.microsoft.com/t5/microsoft-365-blog/helping-users-stay-safe-blocking-internet-macros-by-default-in/ba-p/3071805), [Malwarebytes 02/2022](https://www.malwarebytes.com/blog/news/2022/02/microsoft-takes-macros-out-of-the-equation-for-five-office-apps)). Office cũng có ký số dự án VBA (luồng `\x05DigitalSignature*`) và Trusted Locations.

**Lõi Rust có thể an toàn hơn Office ở các điểm sau:**
1. Không chạy p-code nên miễn nhiễm với stomping; cảnh báo khi mã nguồn và p-code không khớp.
2. **Mô hình quyền theo năng lực.** Mặc định chỉ cho tính toán và sửa chính tài liệu. Các quyền dưới đây phải hỏi riêng từng loại và ghi nhật ký:
   - tệp ngoài tài liệu (FSO, Open, Kill);
   - mạng (XMLHTTP);
   - `Shell`, COM, `Declare`.
3. Không có `Declare` thật trên macOS/Linux; trên Windows chỉ cho phép danh sách hàm đã duyệt.
4. Giới hạn thời gian và bộ nhớ, có nút Dừng. HST hiện có 55 thủ tục treo.
5. Quét tĩnh khi mở tệp, bằng cách chuyển `static_scan.py`/`macro_policy.py` (mã HST tự viết) sang Rust, để hiện cho người dùng macro sẽ làm gì.
6. Kiểm chữ ký dự án bằng crate CMS dùng chung với HST PDF pha 04.
7. Đọc Mark of the Web như Office.

Phần "an toàn hơn" đến chủ yếu từ mô hình quyền, không phải từ việc viết bằng Rust.

---

## B. Add-in Microsoft Office

### B1. Các loại add-in và điều kiện để chạy

| Loại | Công nghệ | HST cần | Hệ điều hành và pháp lý |
|---|---|---|---|
| .xla/.xlam, .dot/.dotm | VBA, customUI, UDF, `Auto_Open`/`AutoExec` | Bộ máy VBA, trình quản lý add-in, đăng ký UDF, chuyển customUI sang ribbon v3 | Cả ba hệ điều hành, nếu có (a) |
| .wll | DLL native của Word | API C của Word | Chỉ Windows, hiếm. Bỏ |
| XLL | DLL dùng API C của Excel (`xlAutoOpen`, `Excel12`, `xlfRegister`, XLOPER12) ([Learn](https://learn.microsoft.com/en-us/office/client-developer/excel/creating-xlls)) | Nạp DLL, cài các hàm gọi lại, chuyển kiểu XLOPER | Chỉ Windows. Giấy phép phân phối lại `xlcall.h` **chưa rõ** ([SDK 35567](https://www.microsoft.com/en-us/download/details.aspx?id=35567)), nên tự viết khai báo theo clean-room **[Đoán pháp lý]** |
| COM, VSTO | `IDTExtensibility2`, mô hình đối tượng qua IDispatch, .NET | Toàn bộ mô hình Excel/Word dạng COM, tương thích PIA | "COM and VSTO add-ins can only be installed on Windows" ([Learn](https://learn.microsoft.com/office/dev/add-ins/develop/make-office-add-in-compatible-with-existing-com-add-in)) |
| Office Web Add-in | HTML/JS, Office.js, manifest | Webview, phía host của Office.js, SSO | Manifest có đặc tả mở ([MS-OWEMXML](https://learn.microsoft.com/en-us/openspecs/office_file_formats/MS-OWEMXML/849b5252-ded0-46ca-ac6d-d5de526927fd)). Nhưng **giấy phép Office.js** ghi "solely in apps… that interoperate with Microsoft 365 products", cấm sửa và cấm vượt giới hạn kỹ thuật ([LICENSE](https://github.com/OfficeDev/office-js/blob/release/LICENSE.md)) |
| Power Query, Power Pivot | M ([đặc tả](https://learn.microsoft.com/powerquery-m/power-query-m-language-specification)), DAX, VertiPaq | Hai bộ máy lớn, mã đóng | Bỏ; chỉ giữ dữ liệu khi lưu |
| Automation add-in | ProgID, IDispatch dùng làm UDF | Gọi COM từ công thức | Chỉ Windows, hiếm. Để sau |

### B2. Khả năng làm và đối thủ

- **LibreOffice/HST:** mở được .xlam (`hst-vba-language-3`), nhưng mở như một tài liệu, không phải add-in toàn cục có đăng ký UDF **[Đoán theo mô tả bản vá]**. Không có XLL hay COM.
- **ONLYOFFICE:** dùng plugin JS riêng ([FAQ](https://api.onlyoffice.com/docs/macros/more-information/faq/)).
- **WPS:** chỉ có trang quảng bá nói hỗ trợ "many standard COM add-ins" ([wps.com](https://www.wps.com/office-quick-solution/office-app-problems/how-to-fix-a-com-add-in-that-won-t-stay-enabled-in-excel-2019/)); không có tài liệu kỹ thuật về XLL. Độ tin cậy thấp.
- **Rủi ro pháp lý:**
  - Web Add-in: cao;
  - XLL: trung bình;
  - .xlam/.dotm: thấp, vì đọc tệp theo đặc tả công bố **[Đoán: cần luật sư xem Open Specifications Promise]**.

### B3. Add-in Việt Nam phổ biến

| Add-in | Công dụng | Công nghệ | Nguồn |
|---|---|---|---|
| VnTools | `VND()`, `USD()` | **.xla/.xlam (VBA)**, tệp `Ufunctions.xlam`. Gửi sang máy khác báo `#NAME?` hoặc công thức bị ghi lại kèm đường dẫn | `plans/reports/researcher-261106-0913-vntools-feature-survey.md` (06/11/2026), [fptshop](https://fptshop.com.vn/tin-tuc/thu-thuat/cach-doi-so-tien-thanh-chu-trong-excel-185068), [GPE](https://www.giaiphapexcel.com/diendan/threads/t%C3%B9y-ch%E1%BB%89nh-vntool.152017/) |
| AccHelper (BluesOfts) | `VND()`, `USD()`, đổi đơn vị | **XLL** (`AccHelper.xll`), cộng `AccHelperEx.xla` cho Office 2003 trở về trước; có bản cho Google Sheets | [VOH](https://voh.com.vn/van-phong/huong-dan-chi-tiet-cach-doi-so-thanh-chu-trong-excel-337388.html), [Marketplace](https://workspace.google.com/marketplace/app/bluesofts_acchelper_read_number_into_wor/106415974776) |
| A-Tools (BluesOfts) | Chia sẻ dữ liệu Excel qua LAN/Internet | **Chưa xác định**; hãng chỉ nói "chạy trong Excel" | [bluesofts.net](https://bluesofts.net/), [Softpedia](https://www.softpedia.com/get/Office-tools/Other-Office-Tools/A-Tools-Free-Edition.shtml) |
| "Ketoan" add-in | Không áp dụng | **Không tìm thấy nguồn** | Tìm trên webketoan/GPE không ra |
| `DocSo` (GPE) | Đọc số | Mã VBA thuần, dán vào mô-đun | [GPE](https://www.giaiphapexcel.com/diendan/goto/post?id=242161) |

**Đề xuất:**
1. Hàm có sẵn `VND()`/`USD()` có tham số đơn vị, và tự đổi tham chiếu `'...\Ufunctions.xlam'!VND(` thành hàm có sẵn. Dùng lại bộ máy DOCSO/DOCTIEN của HST 1.0.
2. Nạp .xlam/.dotm.
3. XLL chỉ phần UDF, chỉ trên Windows.
4. Không làm COM/VSTO, Web Add-in, Power Query. Thay bằng API phần mở rộng riêng của HST (WASM, dùng mô hình quyền ở A6).

Tránh dùng tên "VnTools"/"AccHelper" trên giao diện **[Đoán pháp lý]**.

---

## C. Gộp HST PDF và Draw

### C1. Tính năng Draw trong HST 1.0.3

Nguồn:
- `git show origin/feat/ribbon-1.0.3:data/ribbon/ribbon-v3.json` (trên `main` không có);
- `plans/261115-2225-ribbon-mockup-1-0-2/reports/p7-draw-report.md` và `mockup-sheets-slides-draw/notes-draw.md`;
- `help/lam-viec-voi-pdf.html`.

Đếm ngày 18/11: **20 thẻ (9 chính, 11 ngữ cảnh), 379 mục, 256 lệnh.**

| Nhóm | Thẻ hoặc vị trí | Số mục (xấp xỉ) |
|---|---|---|
| Chữ và đoạn văn | Trang đầu; Chữ nghệ thuật | 35 |
| Hình, đường, đường nối, khung thoại | Trang đầu, Chèn | 12 |
| Sắp xếp, nhóm, xoay/lật, phép trên hình | Sắp xếp; Định dạng hình dạng | 45 |
| Tô màu, viền, bóng, kiểu | Lặp ở 5 thẻ ngữ cảnh | 45 |
| 3D (extrusion, cảnh 3D) | Định dạng hình dạng; thẻ 3D | 32 |
| Sửa ảnh (cắt xén, nén, lọc, độ sáng, gamma, trong suốt) | Định dạng ảnh | 33 |
| Nhiều trang, trang cái | Trang; Trang cái | 20 |
| **PDF:** Hộp văn bản, Ảnh, Che thông tin; Xuất PDF và ảnh; Ký PDF, Chữ ký số; Mở HST PDF | Thẻ PDF ("Sửa PDF" đứng đầu theo quyết định 3) | **9** |
| Bảng, biểu đồ, đa phương tiện | Chèn và các thẻ ngữ cảnh | 73 |
| Điều khiển biểu mẫu (18 loại), macro | Biểu mẫu; Nhà phát triển | 35 |
| Xem lại, Xem, Trợ giúp | | 36 |

Không có trên ribbon:
- lớp (layer) và đường kích thước, dù Draw có hai tính năng này ([LibreOffice Help](https://help.libreoffice.org/latest/en-US/text/sdraw/main0503.html));
- lưu đồ, có lẽ chỉ nằm trong thư viện "Hình dạng" **[Đoán]**.

HST không có trang trợ giúp riêng cho Draw. Draw chỉ xuất hiện trong mục "Sửa nhẹ PDF bằng HST Draw", kèm cảnh báo "không phải trình sửa PDF đầy đủ… sửa PDF đã ký sẽ làm mất chữ ký".

### C2. Draw thực tế được dùng vào việc gì

**Báo lỗi HST 1.0.3** (`/data/hst-agents/user-reports-103/export.json`, 18/11 15:30; chỉ đếm, không chép nội dung):
- 31 báo lỗi: 25 lần sập, 6 do người dùng gửi;
- theo ứng dụng: unknown 16, writer 5, impress 5, start 3, calc 2, **draw 0**;
- phần mô tả: 0 nhắc "pdf", 0 nhắc "vẽ/sơ đồ", 1 nhắc ký số.

Mẫu quá nhỏ, **không kết luận được**.

**Nguồn bên ngoài:**
- Diễn đàn LibreOffice: nhiều người dùng Draw để sửa PDF. Giới hạn là "a PDF is a collection of separate text boxes", còn sửa liền cả đoạn thì "does not exist and is not planned" ([ask 83997](https://ask.libreoffice.org/t/pdf-editing-capabilities-in-free-writer/83997), [ask 129870](https://ask.libreoffice.org/t/pdf-text-editing-issue-all-sentences-imported-as-separate-text-boxes/129870)).
- Collabora giới thiệu Draw là để làm "flowcharts, technical drawings and brochures" ([19/3/2021](https://collaboraonline.com/?p=18602)).
- It's FOSS: Draw hợp với "minor editing" PDF ([itsfoss](https://itsfoss.com/edit-pdf-files-ubuntu-linux/)).
- Không tìm thấy khảo sát định lượng nào.

**Kết luận:** nhận định của chủ sở hữu **hợp lý nhưng chưa chứng minh được**. Thiết kế dưới đây lấy PDF làm trọng tâm, nhưng giữ việc vẽ lưu đồ và sơ đồ ở mốc sau.

### C3. Thiết kế một ứng dụng Rust

**Tên: giữ "HST PDF"**, thêm hai chế độ "Sửa" và "Vẽ". Người dùng vốn tìm "sửa PDF", và tên này đã gắn với kiểu tệp .pdf. Phương án thứ hai: "HST PDF & Vẽ".

| Mốc | Tính năng |
|---|---|
| v1 (giữ kế hoạch) | Xem, ký. Nút "Sửa trong HST Draw" làm cầu sang bản cũ |
| v1.1–1.2 "Sửa" | Thao tác trang; hộp văn bản, ảnh, hình cơ bản; tô sáng và chú thích; **che thông tin thật** (xóa nội dung bên dưới); phủ trắng; **sửa chữ tại chỗ theo dòng hoặc khối**; chèn chữ ký và con dấu |
| v2 "Vẽ" | Đường nối, lưu đồ, nhóm, căn, phân phối, lớp, phép trên hình, tài liệu vẽ nhiều trang lưu dạng PDF, sửa đoạn có dàn lại dòng (reflow) |
| Khi có yêu cầu | Đường kích thước, ODG, bảng, biểu đồ |
| Bỏ | 3D, chữ nghệ thuật, điều khiển biểu mẫu, đa phương tiện, macro Basic, trang cái (thay bằng "nền trang") |

**Mô hình dữ liệu:**
- Mỗi trang có hai lớp: **lớp gốc** (luồng nội dung, không đổi, render bằng PDFium/hayro) và **lớp đối tượng sửa được** (định danh ổn định).
- Sửa một đối tượng gốc: phân tích luồng nội dung thành danh sách đối tượng, gỡ các toán tử của đối tượng đó, rồi ghi đối tượng mới.
- Lưu bằng **cập nhật gia tăng**.
- Dữ liệu của chế độ Vẽ lưu trong từ điển PieceInfo để mở lại vẫn sửa được **[Đoán: cần thử với Adobe]**.

**Sửa chữ tiếng Việt:**
- Font nhúng thường là tập con nên thiếu glyph có dấu, và việc lấy tập con cản trở việc sửa ([pdf-tools](https://www.pdf-tools.com/pdf-knowledge/font-subsetting-how-it-works-when-use/), [Datalogics](https://kb.datalogics.com/article/managing-subset-characters-when-embedding-fonts-in-a-pdf-document-104.html)). Acrobat cũng chỉ sửa được bằng font có trên máy ([Adobe](https://helpx.adobe.com/acrobat/kb/error-no-available-system-font.html)).
- Đề xuất xử lý theo thứ tự:
  1. dùng lại font nhúng nếu đủ glyph;
  2. nếu không, thay bằng font hệ thống có tiếng Việt và độ rộng gần nhất, nhúng tập con mới (`subsetter`/`allsorts`) và báo cho người dùng;
  3. với PDF dùng font TCVN3/VNI, phát hiện ToUnicode sai và đề nghị chuyển mã **[Đoán về tỉ lệ gặp]**.
- Reflow để sang v2. Foxit chỉ có tính năng này ở bản Pro ([Foxit](https://resource-cms.foxit.com/foxit-pdf-editor-for-windows/reflow-editing-pro-only)).

**Chữ ký:**
- Sửa bằng cập nhật gia tăng thì chữ ký cũ vẫn đúng về mật mã trên ByteRange của nó, nhưng trình kiểm vẫn báo tài liệu đã sửa sau khi ký ([thesslstore](https://www.thesslstore.com/resources/how-to-fix-an-invalid-signature-in-pdf-adobe/)).
- Tài liệu chứng thực "no changes allowed" thì phải cấm sửa ([Adobe](https://helpx.adobe.com/acrobat/desktop/e-sign-documents/manage-digital-signatures/certify-pdfs.html)).
- Giao diện:
  - cảnh báo trước khi sửa tệp đã ký và mặc định lưu thành bản sao;
  - tôn trọng DocMDP;
  - lấy luồng "sửa xong rồi mới ký" làm đường chính.

**Đối thủ:**

| Sản phẩm | Cách sửa |
|---|---|
| Acrobat | Sửa theo đoạn, cần font có trên máy |
| Foxit | Sửa theo khối có xuống dòng, nối khối bằng Link; Reflow chỉ ở bản Pro ([Foxit](https://www.foxit.com/resource-hub/user-guide/foxit-pdf-editor-for-windows/edit-text-objects/)) |
| PDF-XChange | Bản miễn phí sửa chữ không có dấu nước; sửa nội dung khác thì có dấu nước; không sửa được bản quét ([pdf-xchange](https://www.pdf-xchange.com/product/pdf-xchange-editor/features-group/4/features)) |
| Xodo PDF Studio | Sửa tại chỗ có reflow ([xodo](https://xodo.com/edit-pdf-text)) |
| Okular | Chỉ chú thích; người bảo trì phản đối làm trình sửa PDF ([KDE 469058](https://bugs.kde.org/show_bug.cgi?id=469058)) |
| Stirling-PDF 2.0 | Có sửa chữ. Open-core: tổ chức trên 5 người phải trả phí ([v2.0.0](https://sourceforge.net/projects/stirling-pdf/files/v2.0.0/)) |
| CHITUP | Có crate `pdf-core`, `pdf-render`, `pdf-font`, `pdf-chu-ky` và các bộ giải mã hayro; không thấy chức năng sửa chữ; không lấy tập con font (report-chitup-analysis.md) |

**Crate Rust** (crates.io, 18/11), tất cả hợp với mã đóng:
- lopdf 0.47 (MIT, 31 triệu lượt tải): sửa cấu trúc;
- hayro-syntax 0.9 (Apache/MIT);
- pdfium-render 0.9.5 (MIT/Apache);
- pdf-writer 0.15 và krilla 0.8.2 (MIT/Apache);
- subsetter 0.2.6 (MIT/Apache) và allsorts 0.17 (Apache).

### C4. Ảnh hưởng tới kế hoạch HST PDF (gợi ý; không sửa tệp kế hoạch)

1. **Pha 02:** thêm phép thử sửa một dòng chữ tiếng Việt trên khoảng 30 PDF thật. Đo tỉ lệ dùng lại được font và tỉ lệ phải thay font. Khoảng 1 tuần **[Đoán]**.
2. **Pha 03:** `hst-pdf-model` có danh sách đối tượng trên trang với định danh ổn định, cộng bộ ghi gia tăng dùng chung cho ký và sửa. Tốn thêm 2–3 tuần **[Đoán]**.
3. **Pha 06:** giữ nút "Sửa trong HST Draw" làm cầu.
4. **Pha 08:** đưa nhóm "Sửa" vào v1.1–1.2, cùng với chú thích.
5. **Pha mới 09 (v2 "Vẽ"):** làm lớp vẽ, có tiêu chí bỏ Draw bản LibreOffice (ngang tính năng đã chọn và khảo sát người dùng).
6. **VBA không thuộc HST PDF.** Mở kế hoạch riêng sau khi có Sheets. Trước mắt chuyển bộ 962 tệp và census sang repo mới làm bộ nghiệm thu, sau khi đổi giấy phép các script AGPL do HST viết.

---

## Khuyến nghị theo mảng

| Mảng | Thứ hạng | Khuyến nghị |
|---|---|---|
| VBA | 1. (a) trình thông dịch Rust; 2. (c) cầu sang bản LibreOffice khi chuyển tiếp; 3. (d) gọi Excel đã cài, tùy chọn trên Windows; 4. (b) chuyển mã, chỉ làm công cụ xuất | Bắt đầu cùng hoặc sau Sheets. Nấc 1 chỉ Excel. Đo bằng bộ 962 tệp cộng bộ tệp Việt Nam. Có mô hình quyền ngay từ đầu |
| Add-in | 1. `VND()`/`USD()` có sẵn; 2. .xlam/.dotm; 3. XLL (UDF, Windows). Không làm COM/VSTO, Web, Power Query | Mục 1 làm ngay trong Sheets v1 |
| PDF và Draw | Gộp vào "HST PDF" với chế độ Sửa (v1.1–1.2) và Vẽ (v2) | Mô hình sửa được từ pha 03; bỏ 3D, chữ nghệ thuật, biểu mẫu, đa phương tiện |

## Năm điều chưa biết quan trọng nhất

1. Macro của người dùng Việt Nam thực sự trông thế nào: bộ kiểm hiện nghiêng về GitHub và tiếng Anh, chưa có tệp nào của cơ quan Việt Nam.
2. Người dùng HST dùng Draw vào việc gì: 0 báo lỗi về Draw và HST không đo đạc sử dụng.
3. Bao nhiêu phần trăm PDF Việt Nam sửa được chữ (font tập con, TCVN3, bản quét).
4. Pháp lý của việc tự viết khai báo XLL và phía host của Office.js; phạm vi của Open Specifications Promise với MS-OVBA/MS-OFORMS. Cần luật sư.
5. Excel/Word có chấp nhận dự án VBA do lõi mới ghi không: Word đang từ chối dự án do HST ghi, chưa rõ vì sao.

## Câu hỏi cho chủ sở hữu

1. Có đồng ý thứ tự VBA: Excel trước, Word sau, UserForm ở nấc 3 không? Trong lúc chuyển tiếp, tệp có macro mở bằng bản LibreOffice có được không?
2. Có lấy được tệp macro thật (đã ẩn danh) không, và lấy bao nhiêu?
3. Có chấp nhận dùng hàm có sẵn `VND()`/`USD()` thay cho việc nạp VnTools/AccHelper ở bước đầu không?
4. Giữ tên "HST PDF" cho ứng dụng gộp chứ?
5. Có cho phép khảo sát qua Bảng tin HST, hoặc một bộ đếm cục bộ ẩn danh có hỏi ý kiến người dùng, để đo cách dùng Draw và macro không?
6. Có đồng ý bỏ 3D, chữ nghệ thuật và điều khiển biểu mẫu khỏi ứng dụng gộp không?

## Giới hạn

- Chưa chạy thử elixcee, vb6parse, WPS, Foxit hay Xodo.
- Không đọc thân diff các bản vá VBA, không đọc mã LibreOffice.
- Ước tính người-tháng là ước đoán.
- Nguồn về WPS và A-Tools yếu hoặc mâu thuẫn; các kết luận pháp lý cần luật sư xác nhận.
