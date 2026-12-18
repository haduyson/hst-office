# Nhóm 4 – Writer, mẫu, hộp thoại In, MathType (HST Office 1.0.5)

Ngày 02/12/2026. Bản đang dùng: HST Office 1.0.4.10000 trên HST5 (Windows 11, MathType 7.12.3 dùng thử) và bản Linux 1.0.4. Không dùng HST3, vì ở đó đang có phiên UltraViewer của người khác và một soffice.bin chạy trong session 0. Không dùng HST1/HST4.

Theo nguyên tắc của chủ dự án, mọi chỗ sửa đều bám theo cách Word làm.

## Tóm tắt

| Lỗi | Tái hiện | Nguyên nhân | Nhánh | Kiểm thử đỏ/xanh |
|---|---|---|---|---|
| 1. Tạo mẫu riêng | Có, qua mã nguồn và kiểm thử đỏ; chưa chụp GUI | Đã chứng minh | fix/save-as-template-1.0.5 (+ -red) | Phần định dạng mẫu: đỏ→xanh. Phần "mẫu vừa lưu hiện ở trang Mới": chưa xanh (môi trường CppUnit không có vùng mẫu nào) |
| 2. Ảnh trong Writer, Enter | Có, trên HST5 và Linux | Đã chứng minh | fix/inline-picture-enter-1.0.5 (+ -red) | Neo mặc định và Enter sau ảnh: đỏ→xanh. Bước chèn ảnh thứ hai trong kiểm thử: chưa xanh |
| 3. Dán Writer→Writer mất phông (#40) | Có, trên HST5 và Linux | Đã chứng minh | fix/paste-keep-source-look-1.0.5 (+ -red) | Đỏ→xanh: đỏ q261202-143645-6607 trượt 3/3 (Times New Roman), xanh q261202-143634-c3d0 qua 3/3 |
| 4. Hộp thoại In (#32, #80) | Không tái hiện được trên 1.0.4 | Chưa rõ | Không có | Không có |
| 5a. MathType tự thoát sau 10–15 giây | Không tái hiện được | Chưa rõ | Không có | Không có |
| 5b. Công thức MathType lệch dòng | Có, trên HST5 | Đã chứng minh phần dữ liệu | fix/mathtype-new-equation-1.0.5 | Kiểm thử đơn vị đỏ/xanh; chưa chứng minh được khi chạy thật |
| 6. #52 cuộn chậm, vệt mờ | Chưa làm | Không có | Không có | Không có |

Các patch mới đều được thêm vào cuối `series` với tên riêng: `hst-backstage-save-as-template.patch`, `hst-writer-inline-picture-enter.patch` và `hst-writer-paste-keep-source-look.patch`. Tôi không merge, không đẩy main và không đổi VERSION.

## 1. Tạo mẫu riêng (Save as template)

Bằng chứng, đọc từ cây slot 1.0.4:

- Từ khi có backstage (`sfx2/source/backstage`), thẻ Tệp tin của ribbon không còn hiện. Lệnh `.uno:SaveAsTemplate` (nút `btnFileSaveAsTemplate`) chỉ có ở thẻ đó và trong thanh menu đã bị ẩn. Vì vậy trong cả Writer, Sheets lẫn Slides không còn đường nào bằng chuột để lưu thành mẫu.
- Phím tắt Shift+F11 (SaveAsTemplate trong Calc) đã bị patch phím tắt gán sang việc khác.
- Danh sách định dạng ở trang "Lưu thành" (`aSaveFormats` trong `hstbackstagedata.cxx`) không có định dạng mẫu nào: không .dotx/.ott, không .xltx/.ots, không .potx/.otp.
- `GetTemplateList` (trang Mới) đọc danh sách mẫu đã lưu trong bộ nhớ đệm. Một mẫu vừa lưu sẽ không hiện ra cho đến khi khởi động lại. `SfxDocumentTemplates::Update` cũng không giúp được, vì nó ghi trạng thái thư mục lại trước khi dịch vụ mẫu kịp đọc, nên dịch vụ thấy "không có gì thay đổi".

Cách sửa theo Word ("Save As > Word Template", rồi mẫu nằm trong mục Personal):

- Trang "Lưu thành" thêm các định dạng mẫu: Mẫu DOTX (.dotx) và Mẫu văn bản ODF (.ott) cho Writer; XLTX/ODS-mẫu (.xltx/.ots) cho Sheets; POTX/ODP-mẫu (.potx/.otp) cho Slides. Khi chọn một định dạng mẫu, hộp lưu mở sẵn ở thư mục mẫu của người dùng (`Template_writable`).
- Trang Mới cập nhật lại danh sách khi thư mục mẫu thay đổi: dùng `svt::TemplateFolderCache::needsUpdate`, sau đó gọi `XDocumentTemplates::update` và `ReInitFromComponent`.
- Đã thêm chuỗi tiếng Việt vào `translations/source/vi/sfx2/messages.po`.

Kiểm thử `CppunitTest_sfx2_hst_backstage_templates`:

- Bản đỏ (q261202-122926-c8a9) trượt cả hai phép kiểm: không có "MS Word 2007 XML Template", và mẫu vừa lưu không được liệt kê.
- Bản xanh: phép kiểm định dạng đã qua. Phép kiểm "mẫu vừa lưu được liệt kê" vẫn trượt hai lần (q261202-122929-a665, q261202-130913-b95d). Nguyên nhân là danh sách trả về rỗng hoàn toàn trong môi trường kiểm thử. Tôi đã thêm thông tin chẩn đoán (đường dẫn Template, số vùng mẫu) và gửi chạy lại (q261202-135351-637b, kèm bản đỏ q261202-135359-8f2f).

Kết quả lần chạy lại (q261202-135351-637b xanh, q261202-135359-8f2f đỏ):

- Bản đỏ trượt cả hai phép kiểm như mong đợi. Bản xanh qua phép kiểm định dạng.
- Phép kiểm liệt kê vẫn trượt ở bản xanh, và thông tin chẩn đoán cho thấy lý do: trong CppUnit, đường dẫn Template có đủ thư mục người dùng (`.../user/template`), nhưng `SfxDocumentTemplates` có 0 vùng mẫu kể cả trước khi lưu. Tức là dịch vụ mẫu trong môi trường này không dựng được cây mẫu nào, nên phép kiểm này không đo được cách sửa.
- Muốn chứng minh, cần chạy thật trên HST5 bằng bản dựng có patch (Lưu thành > Mẫu văn bản ODF, rồi mở trang Mới). Việc này chưa làm vì chưa có gói cài Windows.

Chưa chứng minh:

- Chưa chụp được màn hình GUI trên HST5 cho lỗi này.
- Trang Mới hiện mẫu ngay trong phiên chạy thật hay chưa vẫn chờ kết quả kiểm thử. Start Center không thuộc phạm vi của tôi nên tôi không sửa.

## 2. Ảnh trong Writer: Enter sau ảnh, ảnh thứ hai

Tái hiện:

- Trên HST5 (console, 1.0.4) và trên Linux 1.0.4: DefaultAnchor = 1 nên ảnh được neo vào ký tự (AT_CHARACTER), bao quanh kiểu DYNAMIC. Sau khi chèn, ảnh đang được chọn. Lúc đó cả Enter lẫn gõ chữ đều không có tác dụng.
- Lệnh chèn ảnh thứ hai thay luôn ảnh thứ nhất (cuối cùng chỉ còn một ảnh).
- Word mặc định chèn ảnh "In line with text", và Enter sau ảnh xuống dòng bình thường.

Nguyên nhân:

- (a) Giá trị mặc định `Writer.xcs Content/Display/DefaultAnchor` là 1 (neo vào ký tự), không phải 2 (như ký tự).
- (b) Trong `SwEditWin::KeyInput`, nhánh KEY_RETURN không xử lý trường hợp `SelectionType::Graphic`. Tôi đã thử trên Linux: chỉ đặt DefaultAnchor = 2 thì Enter vẫn không làm gì.

Cách sửa:

- DefaultAnchor được đặt là 2.
- Enter khi đang chọn một ảnh neo như ký tự sẽ bỏ chọn ảnh, đặt con trỏ ngay sau ảnh và tách đoạn. Kết quả giống Word.

Kiểm thử `CppunitTest_sw_hst_inline_picture_enter`:

- Bản đỏ (q261202-131409-493b): DefaultAnchor là 1 trong khi mong 2, và kiểu neo là AT_CHARACTER (4) trong khi mong AS_CHARACTER (1). Bản đỏ trượt đúng chỗ.
- Bản xanh (q261202-131413-132d): DefaultAnchor qua, Enter + "Line 2" cho đúng 2 đoạn. Nhưng sau lần chèn ảnh thứ hai vẫn chỉ đếm được 1 hình. Tôi đã thêm các phép kiểm từng bước (ảnh còn sau Enter, không còn khung nào được chọn, đủ 3 đoạn) và gửi chạy lại (q261202-135410-bb67, kèm bản đỏ q261202-135419-cdb7).
- Lưu ý: `SwView::InsertGraphic` chỉ thay ảnh khi kiểu chọn là Frame. Vì vậy chỗ trượt ở bước ảnh thứ hai chưa được giải thích.
- Lần chạy lại: bản đỏ trượt ở DefaultAnchor (1 thay vì 2) và ở kiểu neo (AT_CHARACTER thay vì AS_CHARACTER). Ở bản xanh, các phép kiểm sau đều qua: DefaultAnchor = 2, ảnh neo như ký tự, Enter sau ảnh cho "Line 1"/"Line 2" ở hai đoạn, ảnh vẫn còn sau Enter, không còn khung nào được chọn, và có đủ 3 đoạn trước khi chèn ảnh thứ hai. Phép kiểm duy nhất trượt là sau lệnh `.uno:InsertGraphic` thứ hai, vẫn chỉ có 1 hình (dòng 92).
- Như vậy phần lỗi người dùng gặp (Enter không làm gì, ảnh bị đẩy, ảnh mới thay ảnh cũ do ảnh còn được chọn) đã được sửa và có bằng chứng. Lần chèn thứ hai bằng dispatch trong môi trường CppUnit thì chưa rõ vì sao không ra ảnh mới; cần thử lại trên GUI thật.

## 3. Dán Writer → Writer mất phông (#40)

Tái hiện trên Linux và HST5. Văn bản nguồn có kiểu "Mặc định" là Arial 16. Khi dán sang tài liệu khác bằng Ctrl+V, `.uno:Paste`, RTF hay HTML, chữ đều thành Times New Roman 12 (kiểu của tài liệu đích). Dán trong cùng một tài liệu thì giữ nguyên. Định dạng trực tiếp (Courier 12 đậm đỏ) cũng giữ nguyên.

Nguyên nhân: `SwFEShell::Paste(SwDoc&)` ghép kiểu đoạn theo tên. Khi tài liệu đích có kiểu cùng tên, định nghĩa kiểu của đích được dùng. Word mặc định dùng "Keep Source Formatting" khi dán giữa hai tài liệu.

Cách sửa (`fecopy.cxx`, lớp `KeepSourceStyleLook`):

- Trong lúc dán, với mỗi đoạn trong bộ nhớ tạm có kiểu trùng tên ở đích, các thuộc tính ký tự và đoạn khác với kiểu đích được đặt thành định dạng trực tiếp.
- Sau khi dán, bộ nhớ tạm được trả lại đúng như cũ.
- Dán trong cùng tài liệu không bị ảnh hưởng.

Kiểm thử `CppunitTest_sw_hst_paste_keep_source_look`:

- Lần chạy đầu cả đỏ lẫn xanh đều trượt. Lỗi nằm ở chính kiểm thử: tài liệu tạm trong kiểm thử không chép kiểu của nguồn sang như `SwTransferable` vẫn làm (ReplaceStyles/ReplaceDefaults). Vì thế bản đỏ cho Times New Roman, còn bản xanh cho Liberation Serif, tức là bản xanh lấy đúng kiểu của bộ nhớ tạm.
- Lần sửa thứ nhất của kiểm thử (gọi `SwDoc::ReplaceStyles`) không liên kết được, vì hàm đó không được xuất khỏi libsw.
- Kiểm thử hiện sao chép và dán qua bộ nhớ tạm thật của office (`.uno:SelectAll`, `.uno:Copy`, rồi `.uno:Paste` ở tài liệu khác), đúng như người dùng làm. Kết quả: bản đỏ (q261202-143645-6607) trượt cả 3 phép kiểm, chữ dán ra là Times New Roman thay vì Arial. Bản xanh (q261202-143634-c3d0) qua cả 3.

## 4. Hộp thoại In (#32, #80) và hộp "In hai mặt"

Đo trên HST5 (console, 1.0.4), ở chế độ một cửa sổ và cả chế độ hai thẻ tài liệu. Ctrl+P và `.uno:Print` mở trang In của backstage, không mở cửa sổ riêng. Từ trang In, tôi kiểm tra ba hộp:

- **"Thêm tùy chọn"** mở hộp In cổ điển (SALSUBFRAME). Hộp do cửa sổ tài liệu sở hữu, nằm trước cửa sổ đó theo thứ tự z, đang ở tiền cảnh, và kéo được (135,91 → 285,191).
- **"Thuộc tính"** mở hộp của trình điều khiển máy in ("Microsoft Print to PDF Document Properties", #32770). Hộp do cửa sổ tài liệu sở hữu, nằm trước, ở tiền cảnh. Bộ kiểm thử từ chối kéo cửa sổ hệ thống nên chưa đo được việc kéo.
- **"In hai mặt"** mở hộp "Công cụ tiếng Việt HST". Hộp do cửa sổ tài liệu sở hữu, nằm trước, và kéo được.

Kết luận: không tái hiện được lỗi "không kéo được, bị che sau cửa sổ" trên 1.0.4 với máy in PDF. Có thể lỗi chỉ xảy ra với một trình điều khiển máy in thật, với nhiều màn hình, hoặc với bản cũ hơn. Tôi chưa đọc được nội dung #32/#80 vì không vào được cơ sở dữ liệu báo lỗi, nên chưa có bước tái hiện từ người dùng. Không có nhánh sửa.

## 5. MathType

**5a. Bị đẩy ra sau 10–15 giây.** Không tái hiện được. Tôi đã thử nhiều lần Ctrl+Alt+Q trên HST5, mỗi lần MathType mở trong khoảng 5 giây. Các lần thử:

- Chạy 60 giây với AutoRecovery bật và tắt.
- Chạy 150 giây với tài liệu đã lưu, và với tài liệu chưa đặt tên.
- Chạy 100 giây có gõ vào MathType.
- Chạy 120 giây với một đề thi có 138 công thức.

Lần nào cửa sổ MathType cũng ở yên tới hết, không có bản lưu AutoRecovery nào làm đóng nó, và nó luôn ở tiền cảnh. Giả thuyết "AutoRecovery lưu khi đối tượng OLE đang ACTIVE" vì vậy chưa được xác nhận nên tôi không sửa. Bản dùng thử còn hiện hộp "MathType is not activated", nên máy có giấy phép thật có thể hành xử khác.

**5b. Công thức đặt lệch dòng.**

- Đối tượng mới tạo bằng Ctrl+Alt+Q được neo như ký tự với VertOrient = TOP (1) và VertOrientPosition = −chiều cao (−552). Nghĩa là đáy công thức nằm trên đường cơ sở, nên phân số hay tổng đứng cao hơn chữ.
- Công thức trong tệp Word thật (đề s011, 121 công thức) có VertOrient = NONE và vị trí ≈ −0,58 đến −0,79 lần chiều cao, tức là được hạ xuống theo đường cơ sở của MathType.
- Cách sửa (`formula_baseline.py`, gọi từ `formula_action._insert_mathtype`): theo dõi trạng thái của đối tượng OLE. Mỗi khi MathType trả công thức về (rời khỏi trạng thái ACTIVE), công thức được đọc bằng bộ nhập MathType của HST, và lấy BaseLine/chiều cao để đặt VertOrient = NONE với vị trí tương ứng. Việc này chạy trên luồng chính qua AsyncCallback.
- Kiểm thử đơn vị `tests/unit/test_formula_baseline.py` qua cả 47 kiểm thử formula; bản đỏ (bỏ phần trong `formula_action`) thì trượt. Bộ kiểm thử đơn vị đầy đủ (3391) còn 2 lỗi không liên quan, cả hai tệp đều giống hệt main: kiểm thử biểu tượng Colibre, lỗi do môi trường; và kiểm thử `test_pdf_open`, chạy riêng thì qua.
- Kiểm tra chạy thật trên HST5 (chép đè tạm lên bản cài, đã trả lại nguyên trạng, MD5 khớp): MathType đóng và trả về một công thức rỗng (318×492), nhưng VertOrient vẫn là TOP. Lý do là không gõ được nội dung vào MathType bằng tự động hoá (cả SendInput lẫn WM_CHAR đều không vào), nên công thức rỗng không đọc được BaseLine và `place()` không làm gì. Cả trình nghe lẫn `place()` đều không ghi lỗi nào vào hst-office.log. Vì vậy cách sửa chỉ mới được chứng minh ở mức đơn vị, chưa chứng minh khi chạy thật với một công thức có nội dung.

## 6. #52 cuộn chậm, vệt mờ

Chưa làm vì hết thời gian. Hướng đề xuất: trên HST5, so sánh khi cuộn giữa Skia raster, Vulkan và GDI (SAL_SKIA=raster, SAL_DISABLESKIA=1), đo thời gian vẽ và chụp vệt mờ.

## Dọn dẹp

- Đã nhả khoá console HST5. Bản cài trên HST5 đã được trả lại nguyên trạng. Xvfb :187 đã được dừng.
- Đã xoá worktree /home/wt/writer-templates-mathtype, thư mục /data/hst-agents/wtm-105 và C:\hst-test\wtm105 trên HST5. Mọi nhánh đều đã được đẩy lên origin.

## Câu hỏi còn mở

1. Trong CppUnit, dịch vụ mẫu không có vùng mẫu nào (0 vùng), nên chưa có bằng chứng tự động rằng trang Mới hiện mẫu vừa lưu. Cần chạy thật trên HST5 sau khi có gói cài, hoặc viết kiểm thử UITest.
2. Vì sao lần `.uno:InsertGraphic` thứ hai trong CppUnit không tạo hình mới, dù không còn khung nào được chọn và con trỏ đang ở một đoạn trống?
3. Ai có bước tái hiện cụ thể cho #32/#80 (máy in nào, mấy màn hình, bản nào) và cho MathType tự thoát (giấy phép thật hay dùng thử, đã lưu hay chưa)? Hai lỗi này cần máy có MathType bản quyền, hoặc cần người dùng quay màn hình.
4. Cần một tài liệu Word có công thức MathType OLE thật (không phải ảnh) để kiểm tra `place()` khi chạy thật. Đề s011 khi mở trên HST5 chỉ có TextGraphicObject.
