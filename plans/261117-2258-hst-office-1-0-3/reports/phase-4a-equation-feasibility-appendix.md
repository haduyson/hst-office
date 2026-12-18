# Pha 4c: HST Công thức, phụ lục nghiên cứu khả thi (18/11/2026)

Chuyển nguyên văn từ báo cáo chính `phase-4a-equation-feasibility.md` khi bắt đầu làm (mục 1–3 và kế hoạch ban đầu). Số liệu đo trên HST 1.0.2 và bộ đọc Python thử nghiệm.

## Kết luận
- Pha 1 làm được trong 1.0.3. Lõi hiện tại không chuyển được công thức MathType 4–7: `starmath/source/mathtype.cxx:572` bỏ qua mọi MTEF có phiên bản lớn hơn 3. Vì vậy 0/3845 đối tượng "Equation.DSMT4" của bộ tệp được chuyển, kể cả trên HST 1.0.2.
- Bộ đọc MTEF v5 viết thử (Python, đã đưa vào nhánh) đọc đúng cả 3845/3845 công thức:
  - 97,0% chuyển không mất cấu trúc hay nội dung;
  - 3,0% có sai khác nhỏ, chủ yếu là mũi tên phản ứng có ghi điều kiện;
  - 0% hỏng.
- Lưu .docx từ công thức đã chuyển cho ra OMML (công thức Word sửa được) ở 3845/3845 công thức. Khi HST mở lại tệp đó, 99,3% giữ nguyên.
- Nên chuyển theo yêu cầu, không tự động: giữ đối tượng OLE gốc, cho người dùng "Chuyển thành công thức sửa được" (nhấp đúp, hoặc lệnh cho cả tài liệu). Cách này sửa luôn lỗi #4 ("Lỗi OLE chung").
- Trình soạn trực quan kiểu MathType (gõ thẳng vào công thức) không kịp 1.0.3. Trong 1.0.3 chỉ đưa vào bộ mẫu Toán/Lý/Hoá trong bảng Phần tử và phím tắt kiểu MathType.

## 1. Chất lượng chuyển đổi, đo trên bộ tệp
Bộ tệp gồm 27 tệp STEM (sha256 khớp cả 27, tải mỗi tệp vào một thư mục riêng, không chạy macro) cộng 3 tệp của người dùng: `lechhangcongthuc.docx` (454 công thức), `chuong3.docx` (16) và `bai15.docx` (không có công thức OLE). Tổng cộng có 4214 công thức OLE:

| Loại | Số | MTEF | Phần mềm tạo | Hiện trạng trên HST 1.0.2 |
|---|---|---|---|---|
| Equation.DSMT4 | 3845 | v5 | MathType 6 (1958), MathType 7 (1780), MathType 5 (95), MathType 4 (12) | Giữ OLE, chỉ xem/in, nhấp đúp báo lỗi |
| Equation.3 và DSMT4 MTEF v3 | 369 | v3 | Equation Editor 3.x | Tự chuyển thành Math (ví dụ s031: 193/193; 10 DSMT4 còn lại vẫn là OLE) |

Cách đo (công cụ trong `scripts/equation/` của nhánh):
1. Đọc OLE bằng bộ đọc CFB chỉ dùng thư viện chuẩn.
2. Chuyển MTEF v5 sang mã StarMath (`mtef5_starmath.py`).
3. Kiểm tra bằng HST 1.0.2 thật qua UNO (tách gói .deb ra thư mục tạm, không build):
   - Cấu trúc nhị phân: trình đọc dừng đúng tại `cbObject` ở cả 3845/3845 công thức.
   - Nội dung: chữ, số, `=` và `+` của MathML do LibreOffice Math vẽ ra phải trùng với MTEF gốc. Sau khi sửa trình chuyển: 0/3845 lệch. Đối chứng âm: một công thức cố ý làm hỏng bị bắt đúng.
   - Hình: lấy 101 mẫu phân tầng, đặt ảnh xem trước WMF gốc cạnh công thức đã chuyển (`visual/sheet-00..09.png`). Cấu trúc đúng 101/101. Ở ≥10 mẫu, chính ảnh WMF gốc mất ký tự (mũ, cung, vectơ hiện "□" vì thiếu phông MT Extra), còn bản chuyển hiện đúng.

| Thành phần | Số công thức | Không mất | Sai khác nhỏ | Hỏng | Sai khác chính |
|---|---|---|---|---|---|
| Phân số | 799 | 762 | 37 | 0 | do mũi tên hoặc toán tử tự chế trong cùng công thức |
| Căn | 265 | 264 | 1 | 0 | |
| Ma trận | 5 | 5 | 0 | 0 | |
| Pile / hệ phương trình nhiều dòng | 180 | 155 | 25 | 0 | mũi tên có chữ (19), căn theo tab (2), khung (2) |
| Dấu trang trí (mũ, vectơ, góc, gạch, dấu phẩy trên) | 379 | 370 | 9 | 0 | cung ⌒ thay bằng mũ rộng (4) |
| Ngoặc | 1029 | 1003 | 26 | 0 | |
| Chỉ số trên/dưới (kể cả chỉ số trước, đồng vị) | 1302 | 1239 | 63 | 0 | |
| Toán tử lớn (∫, ∑, lim) | 66 | 38 | 28 | 0 | 27 là chữ thường đặt vào khuôn toán tử để làm chỉ số, cỡ chữ lệch |
| Mũi tên có điều kiện phản ứng | 71 | 0 | 71 | 0 | mũi tên không giãn theo chữ, vì StarMath không có mũi tên co giãn |
| Chữ thường (text) | 214 | 196 | 18 | 0 | |
| Tiếng Việt Unicode | 40 | 28 | 12 | 0 | đúng chữ; sai khác là do mũi tên |
| Phông TCVN3/VNI (.VnTime, VNI-Times) | 52 | 44 | 8 | 0 | giải mã đúng ("rắn", "đặc", "Giả sử"); nếu không giải mã thì ra "r¾n", "®Æc" |
| Hoá học (nhận diện theo mẫu) | 210 | 138 | 72 | 0 | mũi tên |
| Phông riêng khác | 10 | 10 | 0 | 0 | |
| Công thức đơn giản (không thuộc nhóm nào) | 1392 | 1391 | 1 | 0 | |

- "Không mất" nghĩa là đúng cấu trúc và đủ ký tự. Khoảng cách chữ và cỡ ngoặc theo phông của LibreOffice nên nhìn hơi khác MathType ở mọi công thức.
- Có 27 công thức lệch khi HST mở lại tệp .docx:
  - 12 công thức mất chỉ số trước (đồng vị) do lỗi nhập `m:sPre` của lõi;
  - 14 công thức mất dấu `=` ở đầu dòng do lỗi nhập OMML;
  - 1 ma trận có hàng thiếu ô.
  
  Word đọc OMML này đúng, vì XML xuất ra hợp lệ.

## 2. Điểm tích hợp
- **.doc:**
  - `sw/source/filter/ww8/ww8par.cxx:511` bật cờ `OLE_MATHTYPE_2_STARMATH`.
  - `filter/source/msfilter/msdffimp.cxx:7133` chỉ khai báo CLSID của Equation 2/3. DSMT4 có CLSID `0002CE03-…-C000-000000000046` và CompObj "MathType EF", trong khi bộ lọc lại tìm theo định dạng clipboard "DS Equation" (`math_MathType_3x.xcu`).
  - Cần làm: thêm CLSID DSMT4 và chọn thẳng bộ lọc "MathType 3.x".
- **.docx/.rtf:**
  - `sw/source/writerfilter/dmapper/OLEHandler.cxx` có `getCLSID` và `importStream`, nhưng chỉ cho ProgID "Equation.3".
  - `DomainMapper_Impl::appendOLE` (khoảng dòng 3720–3830) tạo đối tượng Math trước, rồi mới nhập luồng. Nếu bộ lọc thất bại thì còn lại một công thức rỗng, tức là mất dữ liệu. Phải kiểm tra kết quả và giữ lại OLE.
- **Bộ đọc:**
  - `MathType::Parse` (mathtype.cxx) chỉ hiểu v2/v3. Ở v5, cờ nằm ở byte riêng, có thêm bản ghi mới, và số hiệu khuôn đổi khác (v3: 13 = căn, 14 = phân số; v5: 10 = căn, 11 = phân số). Vì vậy cần viết bộ đọc mới (`mathtype5.cxx`), không chỉ nới điều kiện phiên bản.
  - Các đường gọi `SmDocShell::ConvertFrom` (document.cxx:643) và `MathTypeFilter` (unofilter.cxx) giữ nguyên.
- **Giữ bản gốc:**
  - Cách khuyến nghị: không đổi gì ở bộ nhập. Một lệnh trong sw đọc luồng OLE của đối tượng, gọi đúng đường nhập trên để tạo đối tượng Math cùng neo và cỡ, rồi thay đối tượng cũ, có hoàn tác (Undo).
  - Nhấp đúp vào DSMT4 khi không mở được trình chủ (Linux, macOS, hay Windows không cài MathType) sẽ hỏi "Chuyển thành công thức sửa được?" thay cho "Lỗi OLE chung". Trên Windows có MathType thì vẫn mở MathType.
- **Lưu:**
  - .docx: công thức Math được ghi thành OMML (`DocxAttributeOutput::WriteOLEMath`, docxattributeoutput.cxx:5975), đã đo ở mục 1. Công thức chưa chuyển vẫn được ghi là OLE như 1.0.2.
  - .doc: công thức Math được ghi thành "Equation.3" (wrtww8gr.cxx:248). Word từ 01/2018 không còn sửa được loại này vì Microsoft đã gỡ Equation Editor 3.0. Cách chuyển theo yêu cầu giữ nguyên DSMT4 gốc cho những công thức người dùng không chuyển.
- **Rủi ro:**
  - (a) Bản vá ảnh xem trước vector (`hst-sw-ole-vector-preview-pdf.patch`) và phần giải mã TCVN3/VNI trong WMF chỉ áp cho OLE chưa chuyển, nên không bị ảnh hưởng. Công thức đã chuyển cần giải mã phông riêng; bộ thử đã làm việc này bằng bảng `data/vietnamese/encoding-maps.json`.
  - (b) `hst-docx-inline-object-position.patch` gọi `applyRunPositionToInlineObject` theo chiều cao OLE trước khi nhập. Đối tượng đã chuyển phải bỏ dịch `w:position` và dùng canh theo đường chân chữ của Math, nếu không công thức sẽ lệch dòng (rủi ro gây lại lỗi #2/#3, "8 trang").
  - (c) Cỡ công thức đổi theo phông LibreOffice nên trang có thể chảy lại. Cách chuyển theo yêu cầu tránh được việc số trang đổi ngay khi mở tệp.

## 3. Trình soạn trực quan: LibreOffice Math so với MathType
LibreOffice Math 26.8 đã có:
- bảng Phần tử ở thanh bên (11 nhóm, khoảng 300 mẫu, có nhóm "Do người dùng định nghĩa"), dùng chỗ trống `<?>` và F4 để nhảy tới chỗ trống tiếp theo;
- cửa sổ lệnh xem trước trực tiếp, danh mục ký hiệu, định dạng phông/cỡ/khoảng cách, nhập/xuất OMML/MathML;
- soạn trực tiếp trên công thức (`Misc/InlineEditEnable`), nhưng chỉ là tính năng thử nghiệm và còn lỗi;
- chưa có bản vá HST nào cho giao diện Math, nên không xung đột.

| Thiếu so với MathType | Công sức | Bản |
|---|---|---|
| Mẫu THPT Toán/Lý/Hoá (hệ, hệ tuyển, góc, vectơ, lim, tích phân, đơn vị, phương trình hoá học) thành nhóm mới trong bảng Phần tử | 5 giờ | 1.0.3 |
| Phím tắt kiểu MathType: Ctrl+F phân số, Ctrl+R căn, Ctrl+H mũ, Ctrl+L chỉ số dưới, Ctrl+J cả hai, Ctrl+9 ngoặc… (accelerator gọi `.uno:InsertCommandText`) | 3 giờ | 1.0.3 |
| Thanh khuôn mẫu dạng hộp thả kiểu MathType | 1,5 ngày | 1.0.4 |
| Gõ trực tiếp trên công thức, ổn định đủ để phát hành | nhiều tuần | ngoài 1.0.4 |
| Cung ⌒ và mũi tên giãn theo chữ điều kiện (nhập, vẽ, OMML) | 2 ngày | 1.0.4 |
| Canh nhiều dòng theo dấu "=" | cần sửa trình phân tích của lõi | ngoài 1.0.4 |

Pha 3 (hoá/lý): nút công thức hoá học đã có trên `feat/features-engine-1.0.3`, không làm trùng. Trong 1.0.3 chỉ thêm mẫu Lý/Hoá vào bảng Phần tử.

## 4. Kế hoạch 1.0.3
Ước lượng theo giờ làm của tác tử; thời gian thực có cộng thêm thời gian chờ hàng đợi build.

| # | Việc | Giờ |
|---|---|---|
| 1 | Bộ đọc MTEF v5 bằng C++ (`starmath/source/mathtype5.cxx`, gọi khi version = 5), giải mã TCVN3/VNI, lấy cỡ chữ gốc từ EQN_PREFS | 8 |
| 2 | CppunitTest starmath với khoảng 20 mẫu MTEF tự soạn bằng byte (bộ tệp không được phép phân phối lại) | 3 |
| 3 | Định tuyến nhập (.doc CLSID, .docx/.rtf ProgID), giữ OLE nếu chuyển thất bại, bỏ dịch `w:position` cho đối tượng đã chuyển | 5 |
| 4 | Lệnh chuyển theo yêu cầu (cả tài liệu hoặc đối tượng đang chọn) và hộp hỏi khi nhấp đúp, có Undo, sửa lỗi #4 | 10 |
| 5 | Sửa nhập OMML: `m:sPre`, dấu quan hệ ở đầu dòng, ma trận thiếu ô | 3 |
| 6 | Nhóm mẫu Toán/Lý/Hoá trong bảng Phần tử, kèm chuỗi tiếng Việt | 5 |
| 7 | Phím tắt kiểu MathType | 3 |
| 8 | Build Linux (`--modules starmath sw` và test) và Windows; probe so số trang 27 tệp trước/sau; kiểm trên HST5 và macOS CI | 3 + chờ |

- Tổng khoảng 40 giờ, tức khoảng 3 ngày thực.
- Thứ tự đề xuất: 1 → 2 → 3 → 5 (gộp một lô build), rồi 4, rồi 6 + 7 (lô thứ hai), cuối cùng 8.
- Nếu cần cắt bớt: giữ 1–5 (khoảng 29 giờ); 6–7 chuyển sang 1.0.4.
- Chuyển sang 1.0.4:
  - thanh khuôn mẫu;
  - cung và mũi tên co giãn;
  - chuyển công thức trong Sheets/Slides;
  - tự chuyển khi mở tệp (nếu chủ sở hữu muốn, sau khi có phản hồi thực tế);
  - giữ DSMT4 gốc khi lưu .doc mà công thức chưa sửa.
- Nút trên ribbon ("Chuyển công thức", "Mẫu công thức") ghi lại làm việc tiếp theo sau pha 2. Lệnh UNO và mục menu sẽ làm trong việc 4.
