# HST Sheets theo Excel (1.0.5, Nhóm 4): DOCTIEN/VND, tên thứ/tháng, nút điền, xuất PDF/ảnh

Nhánh `feat/sheets-parity-1.0.5` (đã đẩy lên origin để HST3 build MSI; chưa merge, không đụng main, không nâng VERSION). Worktree `/home/wt/sheets-parity` đã xoá khi xong.

## Kết quả từng việc

### 1. DOCTIEN và VND cho cùng kết quả, bỏ "chẵn" (xong)

- `read_money` không còn thêm "chẵn": kết quả kết thúc ở "đồng" (hoặc đơn vị được ghi). Thay đổi này áp dụng cho DOCTIEN, trộn thư (`money_words`) và hộp thoại/lệnh Đọc số thành chữ. Đường tiếng Anh vốn không có "chẵn" nên không đổi.
- `=VND(số)` và `=VND(số; TRUE)` (không ghi thêm đối số nào) nay đi qua đúng đường của `=DOCTIEN(số)` trong cùng tệp, gồm cả mặc định của tệp (đơn vị, "ngàn", "en"). Vì vậy `=VND(1234)` ra "Một nghìn hai trăm ba mươi bốn đồng". `VND(số; FALSE)` và mọi lời gọi có ghi đơn vị, đơn vị lẻ, hệ số hoặc phân nhóm vẫn đọc như add-in ("ngàn", "xu").
- Để tệp Excel dùng add-in không đổi kết quả, lúc mở tệp các lời gọi add-in được ghi thêm đối số: VnTools `VND(A1)` thành `VND(A1;FALSE())`, `VND(A1;TRUE())` thành `VND(A1;TRUE();;"đồng";"xu")`, và `_xll.VND(A1)` thành `VND(A1;TRUE();;"đồng";"xu")`.
- Kỹ thuật: hàm `vnd` của component nhận thêm đối số ẩn `Document` như `doctien`. Đã sửa IDL và dựng lại `types/hst-calc-functions.rdb` bằng `unoidl-write`; bản dựng lại khớp với bản cũ khi IDL chưa đổi (đã kiểm `--check`).
- Phương án do tác tử tư vấn (kongming) đề xuất, tôi chọn theo. Lý do: VND không phải hàm của Excel, và hai add-in đọc khác nhau ở dạng một đối số.
- Đã cập nhật trang F1 `tien-ich-tieng-viet.html`, `tron-thu.html`, mô tả hàm trong `CalcAddIns.xcu` và ghi chú phát hành nháp `docs/releases/v1.0.5-sheets-parity-notes-draft.md`.
- Kiểm thử:
  - Thêm `tests/unit/test_vnd_reads_like_doctien.py`, chạy qua chính component với UNO giả lập: DOCTIEN, VND và VND;TRUE cho cùng chuỗi ở 10 giá trị, cả khi có mặc định của tệp; trường hợp quá 15 chữ số báo lỗi ở cả ba hàm.
  - Đã sửa kỳ vọng trong các test unit và runtime.
  - Chạy thật bằng LibreOffice headless (bản 1.0.4 cài extension mới) cho đúng kết quả; mở tệp .xlsx có lời gọi add-in vẫn ra kết quả của add-in.

### 2. `DDD` = "T2", `DDDD` = "Thứ Hai" (xong, đã sửa cả tên tháng)

- Tái hiện được trên 1.0.4: `DDD` ra "Thứ Hai", giống hệt `DDDD`; `MMM` và `MMMM` đều ra "Tháng 12".
- Nguồn lỗi nằm ở dữ liệu ngôn ngữ của lõi, `i18npool/.../vi_VN.xml`: tên viết tắt của thứ được đặt bằng tên đầy đủ. Không phải do bản dịch hay mã HST.
- Đối chiếu bằng dữ liệu vi-VN của Windows trên HST5 (Excel và Word lấy tên từ đây):
  - thứ viết tắt: CN, T2 … T7
  - thứ đầy đủ: Chủ Nhật, Thứ Hai … Thứ Bảy
  - tháng viết tắt: Thg1 … Thg12
  - tháng đầy đủ: Tháng Giêng … Tháng Mười Hai
- Patch `hst-vi-day-month-names-like-windows.patch` (cuối series) thay các tên này và thêm `CppunitTest_svl_hst_vi_date_names`.
- Lần build đầu: phần tên thứ và mã `[$-42A]DDD` (định dạng đọc từ .xlsx) đã PASS trên bản dựng thật. Phần tên tháng hỏng do lỗi trong chính test (mã có sẵn làm `PutEntry` trả false); đã sửa test và đang chạy lại (xem mục Kiểm thử).
- Lưu .xlsx rồi mở lại: mã được giữ nguyên là `[$-42A]ddd/dddd/mmm/mmmm`, nên tên hiển thị luôn theo dữ liệu ngôn ngữ.

### 3. Nhấp đúp nút điền (xong; xem lưu ý)

- Tái hiện:
  - Linux, bản 1.0.4, chạy GUI thật trên Xvfb bằng xdotool: nhấp đúp nút điền của B1 (A1:A10 có số, B1 `=A1*2`) **điền đúng B1:B10**.
  - Windows HST3, bản 1.0.2, trong phiên kiemtra riêng, gửi chuột bằng thông điệp: một lần nhấp ở D5 chuyển ô đúng, và nhấp đúp nút điền cũng **điền đúng B1:B10**.
  - Kết luận: thao tác cơ bản đã có sẵn trong lõi (`ScViewFunc::FillCrossDblClick`).
- Chỗ khác Excel: Calc chỉ dựa vào cột ngay bên trái (nếu không có thì cột bên phải) và dừng ở ô trống đầu tiên của cột đó. Excel 2013 trở đi điền tới đáy khối dữ liệu quanh vùng chọn (tdf#126189). Vì vậy chỉ cần một ô trống, hoặc cột bên trái ngắn hơn, là phần lớn bảng không được điền. Đây nhiều khả năng là điều người dùng #49 gặp.
- Patch `hst-sheets-fill-handle-double-click.patch`: phần điền không ghi đè nay đi tới dòng cuối của vùng dữ liệu hiện tại (`ScDocument::GetDataArea`, đúng vùng mà Ctrl+* chọn), và vẫn dừng ngay trên dữ liệu đã có trong cột được điền (giữ hành vi của tdf#108209). Trường hợp ô ngay dưới đã có dữ liệu (điền ghi đè) giữ như cũ.
- Thêm `CppunitTest_sc_hst_fill_double_click` gồm 6 ca: cơ bản, ô trống trong cột trái, cột trái ngắn hơn cột phải, dừng trên dữ liệu bên dưới, ô đứng riêng không điền gì, và điền ghi đè.

### 4. Xuất PDF/ảnh chọn phạm vi (xong; chốt theo Excel)

- **Đánh giá đề xuất:** đề xuất hợp lý vì trùng với Excel. Hộp Tùy chọn của Excel có mục "Publish what" gồm Selection, Active sheet(s) (mặc định) và Entire workbook, cùng mục Page range. Calc 26.8 đã có Tất cả / Trang / Trang tính / "Lựa chọn/(Các) trang tính đã chọn", nhưng gộp vùng chọn với trang tính: khi đang chọn một vùng ô thì không xuất được cả trang tính.
- Excel **không** có xuất ảnh, nên với ảnh chỉ sửa lỗi xuất nhầm trang tính đầu tiên; không thêm lựa chọn nào khác.
- Patch `hst-sheets-export-active-sheet.patch`:
  - Hộp Tùy chọn PDF của bảng tính có các mục:
    - "Toàn bộ sổ làm việc"
    - "Trang tính đang chọn": mục mới, là mặc định; gửi `SheetRange` của các trang tính đang chọn ở thanh thẻ
    - "Vùng chọn": chỉ bật khi đang chọn vùng nhiều ô hoặc hình
    - "Trang" và "Trang tính"
  - Writer, Slides và Draw giữ nguyên.
  - Đã thêm chuỗi tiếng Việt và hai dòng suppress cho nhãn ẩn trong gla11y. Đã chạy gla11y với tham số của bản build: 0 cảnh báo mới.
  - Xuất ảnh (PNG, JPG, …) của bảng tính khi không có vùng chọn nay xuất trang tính đang mở: thêm cờ `bCurrentSheet` cho `DocumentToGraphicRenderer`. Bộ lọc xuất ảnh và hộp thoại Xuất bật cờ này; chức năng Redaction vẫn render cả tài liệu.
- Thêm 2 test vào `CppunitTest_filter_pdf`: `testCalcPictureExportsCurrentSheet` và `testCalcPdfActiveSheets`.
- Đã cập nhật F1: `bang-tinh-in.html#xuat-pdf`, `bang-tinh-co-ban.html#nut-dien` và `bang-tinh-dinh-dang.html`.

## Commit (nhánh feat/sheets-parity-1.0.5)

d0a04652 (VND/DOCTIEN), def6b0ca + d4a992ce (tên thứ/tháng + sửa test), 013e5616 (xuất PDF/ảnh), 5ff8556d (nút điền), 0bac6bdc (F1 + ghi chú phát hành), 54d81c5e (sửa test nút điền và test xuất).

## Kiểm thử

- Unit Python: các bộ liên quan đều OK. Chạy toàn bộ `tests/unit` (3390 test) có 2 lỗi ở `test_pdf_open`; bộ này chạy riêng thì OK và trên main cũng OK. Nguyên nhân là stub UNO của test khác để lại khi chạy chung, không liên quan thay đổi của tôi; test mới của tôi chạy trong tiến trình con.
- Build Linux q261202-115743-ea43 (i18npool, svl): `testDayNames` và `testExcelLocaleCodeInAnotherFormatter` PASS; `testMonthNames` hỏng do lỗi trong test, đã sửa.
- Build Linux q261202-122853-ff39 (đủ, tại 5ff8556d):
  - `CppunitTest_svl_hst_vi_date_names` PASS (cả 3 ca).
  - Test nút điền không link được vì `FillCrossDblClick` chưa được export khỏi thư viện sc.
  - Hai test xuất bị hỏng do chính cách kiểm trong test. Ảnh PNG luôn là cả một trang, nên hai ảnh cao bằng nhau. Chữ trong PDF bắt đầu bằng đầu trang, không phải nội dung ô.
  - Đã sửa ở commit 54d81c5e: thêm `SC_DLLPUBLIC` cho `FillCrossDblClick`. Test ảnh nay so dung lượng tệp: trang có 40 dòng phải lớn hơn trang một ô ít nhất 10%, còn trước khi sửa hai tệp giống hệt nhau. Test PDF nay kiểm có "S2" và không có "S1"; số trang bằng 1 đã PASS ngay từ lần trước.
- Build Linux q261202-132439-14f1 (tại 54d81c5e): `CppunitTest_sc_hst_fill_double_click` PASS (6 ca), `CppunitTest_filter_pdf` PASS (17 ca, gồm 2 ca mới).
- Build Windows q261202-123419-db21 (HST3, tại 0bac6bdc): build xong, ra `/data/hst-build-queue/out/q261202-123419-db21/HSTOffice_1.0.4_Win_x86-64_en-US_vi.msi`. Tên có 1.0.4 vì tôi không nâng VERSION.
  - Commit 54d81c5e sau đó chỉ sửa test và thêm một export, nên không đổi hành vi của bản cài.
  - Tôi **chưa cài MSI này lên HST3 để kiểm tay** vì hết thời gian. Phần cần kiểm: tên thứ và tháng, nhấp đúp nút điền với ô trống trong cột trái, hộp Tùy chọn PDF và xuất PNG khi đang mở trang tính thứ hai.

## Câu hỏi còn mở

- Đổi kết quả VND dạng ngắn (thêm "đồng", đọc "nghìn", làm tròn tới đồng) là cách hiểu của tôi cho yêu cầu "cùng kết quả". Chủ dự án có muốn `VND(số; TRUE)` vẫn đọc phần "xu" như add-in không?
- Tên tháng đầy đủ "Tháng Giêng … Tháng Mười Hai" là theo dữ liệu Windows; tôi chưa kiểm được trên Excel thật vì HST3 và HST5 không cài Office. Có cần đối chiếu trên một máy có Excel không?
- Bản MSI Windows chưa được kiểm tay trên HST3 (xem mục Kiểm thử). Có cần tôi hoặc người tích hợp làm việc này trước khi merge không?
- Quy tắc điền theo khối dữ liệu dựa trên mô tả của tdf#126189, chưa đối chiếu trên Excel thật. Riêng ca "cả cột bên cạnh trống hoàn toàn" (Excel được cho là vẫn điền) vẫn không điền.
- Trộn thư trong Writer có bảng tên thứ/tháng riêng ("Th 2", "thg 1" trong `mail_merge_word_pictures.py`), khác Word ("T2", "Thg1"). Phần này nằm ngoài phạm vi tôi được giao, chưa sửa.
- "Xuất PDF ngay" (không hộp thoại) vẫn xuất toàn bộ sổ. Có cần đổi sang trang tính đang chọn như mặc định của Excel không?
- Trang web hướng dẫn (`website/.../tien-ich-tieng-viet/`) vẫn còn "chẵn"; trang này đồng bộ khi phát hành nên chưa sửa.

## Bổ sung sau trả lời của chủ dự án (02/12 15:14)

Commit mới cuối cùng: **ecf6c317** (trên nhánh `feat/sheets-parity-1.0.5`, đã đẩy lên origin). Các commit bổ sung: 27c40e32 (VND), cc6e379e (trộn thư), ecf6c317 (Xuất PDF).

### (1) VND chỉ đọc tới "đồng"

- Mọi dạng `VND(...)` nay cho đúng kết quả của `DOCTIEN(số)` trong cùng tệp, đọc tới "đồng", không còn phần "xu". Ví dụ `=VND(15,79; TRUE; ; "đồng"; "xu")` ra "Mười sáu đồng" và `=VND(-9; FALSE)` ra "Âm chín đồng".
- Các đối số sau số tiền vẫn được nhận (công thức cũ không báo lỗi) nhưng bị bỏ qua. Cách đọc của tệp ("ngàn", "linh", "tư") vẫn áp dụng.
- Tôi tự quyết một điểm: khi mặc định của tệp làm DOCTIEN đọc đơn vị khác, có "xu" hay đọc tiếng Anh, VND vẫn đọc tiếng Việt và chỉ tới "đồng". Lý do là yêu cầu "VND chỉ có đồng". Trong trường hợp này DOCTIEN và VND khác nhau; ở mặc định chung thì hai hàm luôn trùng.
- Đã bỏ phần đọc kiểu add-in của VND (`number_words_addin.vnd`) và các đối số tự ghi thêm khi mở tệp add-in (chỉ còn đổi tên hàm). USD giữ nguyên.
- Tệp .xlsx đã lưu: thử thật trên bản 1.0.4 cài extension mới. Tệp .xlsx do HST lưu, trong đó kết quả ghi sẵn có chữ "chẵn", khi mở **giữ nguyên** kết quả đã lưu (OOXMLRecalcMode "never") cho tới khi ô được tính lại.
  - Ngoại lệ 1: tệp .ods được tính lại khi mở.
  - Ngoại lệ 2: tệp Excel gọi VND qua add-in (VnTools, AccHelper) được đổi công thức khi mở, nên ô tính lại theo VND mới. Chữ "xu" hay "phẩy" mà add-in đã ghi không còn.
- Đã cập nhật test unit và runtime, `CalcAddIns.xcu` (mô tả hàm và từng đối số, tiếng Việt và tiếng Anh), F1 `tien-ich-tieng-viet.html` và ghi chú phát hành nháp.

### (2) "Xuất PDF ngay" đổi thành "Xuất PDF", xuất trang tính đang chọn

- Patch mới `hst-backstage-export-pdf-labels.patch`, đặt cuối series. Trên trang Tệp tin → Xuất:
  - Nút xuất ngay nay là "Xuất PDF" / "Export as PDF", trùng tên ruy-băng đã đặt cho `.uno:ExportDirectToPDF`.
  - Nút mở hộp thoại trước đây cũng tên "Xuất PDF", nên đổi thành "Tùy chọn xuất PDF…" / "PDF Export Options…" để không trùng. Đây là tên ruy-băng của `.uno:ExportToPDF`.
  - Đã cập nhật lời giải thích của nút. gla11y trên `hstbackstage.ui`: kết quả giống hệt trước khi sửa (exit 0).
- Mở rộng `hst-sheets-export-active-sheet.patch`: khi xuất PDF không qua hộp thoại từ cửa sổ bảng tính, bộ lọc PDF thêm `SheetRange` là các trang tính đang chọn.
  - Bộ lọc nhận biết lệnh từ cửa sổ qua `SelectionOnly` mà hộp thoại lưu tệp gửi kèm.
  - Chuyển đổi bằng dòng lệnh (`--convert-to pdf`) không có `SelectionOnly` nên vẫn xuất cả sổ.
  - Writer, Slides và Draw không đổi.
  - Hàm đọc trang tính đang chọn dùng chung với hộp thoại (`HstActiveSheetsRange`).
- Áp dụng cho mọi chỗ gọi lệnh này trong HST Sheets: nút trên trang Xuất và nút "Xuất PDF" trên ruy-băng. Lệnh không có phím tắt mặc định.
- Test mới `testCalcDirectPdfExportsActiveSheet`: xuất trực tiếp khi đang mở trang tính 2 cho 1 trang chỉ có "S2"; không có `SelectionOnly` thì vẫn ra 2 trang.
- Đã cập nhật F1 `bang-tinh-in.html#xuat-pdf`, `lam-viec-voi-pdf.html`, kỳ vọng của `tests/runtime/check-backstage.py` và ghi chú phát hành.

### (3) Tên thứ và tháng trong trộn thư

- `mail_merge_word_pictures.py`:
  - `ddd` từ "Th 2" đổi thành "T2" … "T7", "CN".
  - `MMM` từ "thg 1" đổi thành "Thg1" … "Thg12".
  - `MMMM` từ "tháng 1" đổi thành "Tháng Giêng" … "Tháng Mười Hai".
  - `dddd` giữ "Thứ Hai" … "Chủ Nhật".
- Các tên này khớp dữ liệu vi-VN của Windows (nguồn tên của Word) và định dạng số mới của HST Sheets. Định dạng "ngày 07 tháng 03 năm 1985" ghi chữ "tháng" cố định trong mẫu nên không đổi.
- Thêm kiểm thử vào `test_mail_merge_word_fields.py` và một dòng vào F1 `tron-thu.html`.

### (4) Chữ "chẵn" trong F1 và trang hướng dẫn trong repo

- Đã sửa đoạn VND/USD của `tien-ich-tieng-viet.html` và docstring trong `number_words.py`.
- Trong `extensions/`, `docs/` và `l10n/` không còn chữ "chẵn" nào nói về số tiền; các chữ "chẵn" còn lại là "trang chẵn lẻ".
- Trang web chưa sửa (theo yêu cầu): `website/.../tien-ich-tieng-viet/` và `website/.../tron-thu/` vẫn còn chữ "chẵn" và phần VND cũ.

### Kiểm thử bổ sung

- Unit Python toàn bộ: 3382 test, 2 lỗi. Lỗi `test_pdf_open` đã có từ trước và chạy riêng thì OK. Lỗi `test_hst_icon_frame_set` do máy này thiếu cây icon pristine, không liên quan thay đổi của tôi.
- Chạy thật VND bằng bản 1.0.4 cài extension mới (headless): kết quả đúng như trên, kể cả mở tệp .xlsx.
- Build Linux q261202-153902-4495 (commit ecf6c317): `CppunitTest_filter_pdf` PASS, gồm test xuất trực tiếp mới.
- Build Windows q261202-153906-e3ce (hst5, commit ecf6c317): build thành công (rc=0), ra `/data/hst-build-queue/out/q261202-153906-e3ce/HSTOffice_1.0.4_Win_x86-64_en-US_vi.msi`. Tôi chưa cài bản này lên máy kiểm thử để bấm thử tay.

### Câu hỏi còn mở (bổ sung)

- Khi mặc định của tệp đặt đơn vị khác, có "xu" hay đọc tiếng Anh cho DOCTIEN, tôi để VND vẫn đọc tiếng Việt tới "đồng". Khi đó hai hàm khác nhau. Chủ dự án có đồng ý không?
- Tệp Excel dùng add-in VND được tính lại theo VND mới khi mở, nên chữ "xu" mà add-in đã ghi không còn. Giữ được kết quả đã lưu cho các ô này thì phải giữ lại cách đọc add-in, trái với "VND không có xu". Có chấp nhận cách hiện tại không?
- Nhãn tiếng Anh của lệnh trên ruy-băng và menu vẫn là của upstream ("Export Directly as PDF", "Export as PDF"); tôi chỉ đổi nhãn trên trang Tệp tin → Xuất. Có cần đổi cả nhãn tiếng Anh của lệnh chung không? Việc này đụng tới dữ liệu ruy-băng và officecfg, ngoài phạm vi tôi được giao.
- Ảnh `images/pdf-dang-sach.png` trong F1 còn chụp nhãn cũ; tôi chỉ sửa alt text.
- Chưa bấm thử tay trên Windows: nút "Xuất PDF" trong HST Sheets và nhãn mới của trang Xuất.
