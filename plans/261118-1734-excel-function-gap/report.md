# Kiểm kê hàm Excel so với HST Sheets (18/11/2026)

Bảng đầy đủ 530 hàm: `excel-functions.csv` (cùng thư mục). Mỗi dòng có nhóm, phiên bản Excel, trạng thái HST, tên .xlsx
HST ghi ra, kết quả chạy thử, độ khả thi, mức hữu ích, IronCalc có hay không, ưu tiên và ghi chú.

## 1. Kết luận

- HST Sheets đã có **507/530** hàm của Excel, gọi đúng tên Excel. Trong đó 484 hàm cho kết quả khớp tài liệu Microsoft và
  23 hàm có sai khác đo được (`có-khác`).
- Không hàm nào phải dùng tên khác (`có-tên-khác` = 0), vì 1.0.2 đã đổi B thành BINOM.DIST.RANGE. Nhánh 1.0.3 Sheets
  không thêm hàm mới (`thiếu-trong-1.0.3` = 0). Nhánh này chỉ thêm engine mảng động (tự tràn, `A1#`, `@`) và Ctrl+E.
- 23 hàm còn thiếu chia làm hai loại:
  - 17 hàm cần dịch vụ của Microsoft hoặc chỉ chạy trên Windows; chủ dự án đã quyết không làm ở 1.0.2.
  - 6 hàm Microsoft mới đưa ra cho Insider Beta năm 2026: IMPORTCSV, IMPORTTEXT, FLATTEN, HAS, HASANY, HASALL.
- Việc nên làm trước ở 1.0.4 là sửa các sai khác, không phải thêm hàm. Lỗi quan trọng nhất là TRUE/FALSE bị đổi
  thành 1/0 khi ghép chữ (`="a"&TRUE` ra `a1`, Excel ra `aTRUE`). Lỗi này lặp lại ở CONCAT, TEXTJOIN, LEFT, LEN,
  UPPER, TEXT, SUBSTITUTE, EXACT…, cho kết quả sai mà không báo lỗi.

## 2. Nguồn và cách làm

- **Danh sách Excel** (tải ngày 18/11/2026):
  - Trang "Excel functions (alphabetical)" có 514 dòng; 7 dòng gộp như FIND/FINDB được tách thành 521 hàm. Phiên bản
    lấy theo nhãn (2010)…(Microsoft 365) trên trang; dòng không có nhãn ghi là ≤2007.
    https://support.microsoft.com/en-us/office/excel-functions-alphabetical-b3944572-255d-4efb-bb96-c6d90033e188
  - Thanh mục lục của các trang hàm mới (support.microsoft.com/excel/functions/…) có thêm 9 hàm mà trang alphabetical
    chưa ghi: COPILOT, PY, FIELDVALUE, FLATTEN, HAS, HASANY, HASALL, IMPORTCSV, IMPORTTEXT.
    - IMPORTCSV/IMPORTTEXT: "Insiders Beta, Version 2502 (Build 18604.20002)".
      https://support.microsoft.com/en-us/excel/importcsv-function
    - COPILOT: "Starting September 14, 2026, the COPILOT function is no longer available".
      https://support.microsoft.com/en-us/excel/functions/copilot-function
    - FLATTEN/HAS*: bài Excel blog tháng 9/2026, "multiple values in a single cell".
      https://techcommunity.microsoft.com/blog/excelblog/excel-now-supports-multiple-values-in-a-single-cell/4549756
    - Mục "HIDDEN" chỉ là trang giữ chỗ ("available only in another language version"), nên không tính.
  - Trang "by category" đã tải về (`/data/hst-agents/excel-functions/web/cat.html`) nhưng không phân tích riêng; cột
    nhóm lấy theo nhãn nhóm trên trang alphabetical.
- **HST** (clean-room, không đọc mã C++ của LO):
  - Chạy headless với profile riêng, en-US, trên hai gói:
    - 1.0.2 phát hành (`/data/hst-agents/equation-103/hst102`);
    - deb lõi 26.8.3.1 (job q261118-080145-4b77, nhánh `feat/lo-26.8.3.1` @0d192ed4), giải nén vào scratch.
  - Liệt kê qua UNO: `FunctionDescriptions` (555 mục) và `FormulaOpCodeMapper` (OOXML 688 tên, NATIVE 562).
  - Chạy 585 công thức mẫu qua `FormulaLocal` (cú pháp Excel, dấu phẩy) cho cả 507 hàm có mặt, ít nhất 1 mẫu mỗi
    hàm, và so với kết quả trong tài liệu Microsoft. Hai gói cho kết quả giống hệt nhau: 553/585 đạt, sai khác giống
    nhau. Không còn tiến trình soffice nào chạy sau khi đo.
  - Với các mẫu lệch, số đúng được tính lại độc lập (Python cmath, chuỗi Bessel, công thức DURATION/ODDLPRICE).
  - Script và kết quả thô ở `/data/hst-agents/excel-functions/` (`scripts/`, `run-102/`, `run-2683/`, `cases.json`).
- **IronCalc**: enum `Function` trong `base/src/functions/mod.rs` (main e7c67aca, 17/11/2026, v0.9.1, Apache-2.0/MIT)
  có 497 hàm, khớp 496/530 tên Excel (thêm ECMA.CEILING). Bảng trạng thái trong docs của IronCalc rỗng, nên
  tôi đọc thẳng từ mã nguồn.

## 3. Số liệu

| Trạng thái | Số hàm |
|---|---:|
| có | 484 |
| có-khác | 23 |
| có-tên-khác | 0 |
| thiếu-trong-1.0.3 | 0 |
| thiếu | 23 |

| Nhóm | Tổng | có | có-khác | thiếu |
|---|---:|---:|---:|---:|
| Thống kê | 111 | 111 | 0 | 0 |
| Toán & lượng giác | 80 | 77 | 3 | 0 |
| Tài chính | 55 | 51 | 4 | 0 |
| Kỹ thuật | 54 | 54 | 0 | 0 |
| Văn bản | 50 | 39 | 9 | 2 |
| Tra cứu & tham chiếu | 45 | 35 | 3 | 7 |
| Tương thích (hàm cũ) | 40 | 40 | 0 | 0 |
| Ngày & giờ | 25 | 24 | 1 | 0 |
| Thông tin | 22 | 19 | 2 | 1 |
| Logic | 19 | 19 | 0 | 0 |
| Cơ sở dữ liệu | 12 | 12 | 0 | 0 |
| Cube (OLAP) | 7 | 0 | 0 | 7 |
| Web | 5 | 2 | 1 | 2 |
| Add-in & tự động hóa | 3 | 1 | 0 | 2 |
| AI (COPILOT), Python (PY) | 2 | 0 | 0 | 2 |

- **Theo phiên bản Excel**: hàm từ ≤2007 tới 2021 đều đã có, trừ các hàm Cube, RTD, CALL, REGISTER.ID và
  STOCKHISTORY. Hàm 2024 thiếu duy nhất IMAGE. Nhóm Microsoft 365 thiếu 4 hàm, Insider 2026 thiếu cả 6.
- **IronCalc** thiếu 34 hàm. Ngoài 23 hàm HST cũng thiếu, còn 11 hàm HST đang có: AGGREGATE, BAHTTEXT, DBCS,
  EUROCONVERT, FILTERXML, GETPIVOTDATA, GROUPBY, JIS, PHONETIC, PIVOTBY, WEBSERVICE.

## 4. Hàm thiếu và ưu tiên

Không hàm thiếu nào xếp P1, vì không hàm nào vừa đã phát hành chính thức (GA) vừa làm được ngoại tuyến.

| Hàm | Ưu tiên | Khả thi | Lý do |
|---|---|---|---|
| IMPORTCSV, IMPORTTEXT | P2 | trung bình | Văn phòng VN hay nhập CSV/TXT từ phần mềm kế toán, ngân hàng, thuế. Chạy cục bộ được: đọc tệp → mảng động (1.0.3), làm mới thủ công. Cần thêm mã hóa TCVN3/1258 và kiểm soát đường dẫn. Chờ GA vì cú pháp còn có thể đổi |
| HAS, HASANY, HASALL | P2 | dễ | Tính toán thuần, khoảng 1 ngày công. Chỉ có ở Insider Beta và gắn với "lists in cells", nên chờ GA để khỏi làm lại |
| IMAGE | P2 | khó | Có ở Excel 2024/365, dùng cho danh mục hàng hóa, thẻ học sinh. Lõi chưa có ảnh trong ô; muốn làm phải có thêm tải URL (cần người dùng đồng ý) hoặc đường dẫn tệp |
| TRANSLATE | P2 | khó (cần dịch vụ) | Có thể nối vào mô-đun AI 1.0.3 (khóa API, tắt mặc định). Cần chủ dự án quyết |
| FLATTEN | P3 | trung bình | Chỉ có nghĩa khi có mảng lồng; trên mảng phẳng đã có TOCOL/TOROW |
| DETECTLANGUAGE | P3 | khó | Ít giá trị cho người dùng VN |
| COPILOT, PY, STOCKHISTORY, FIELDVALUE, 7 hàm CUBE*, RTD, CALL, REGISTER.ID | P3 | không thể | Xem mục 6 |

## 5. Hàm `có-khác`: sai khác đo được (26.8.3.1 = 1.0.2)

| # | Hàm | Khác biệt (HST → Excel) | Ưu tiên |
|---|---|---|---|
| 1 | CONCAT, CONCATENATE, TEXTJOIN, LEFT, LEN, UPPER, TEXT, SUBSTITUTE, EXACT (và toán tử `&`) | Giá trị logic bị đổi thành số khi chuyển sang chữ: `CONCATENATE("x",TRUE)` x1→xTRUE; `TEXTJOIN(",",TRUE,TRUE,1)` "1,1"→"TRUE,1"; `LEN(TRUE)` 1→4; `LEFT(TRUE,2)` "1"→"TR"; `UPPER(FALSE)` "0"→"FALSE"; `EXACT(TRUE,"TRUE")` FALSE→TRUE; `"a"&TRUE` a1→aTRUE. Đây là lỗi ở lớp chuyển kiểu của engine, có thể gặp ở mọi hàm văn bản | P1 |
| 2 | MROUND | `MROUND(5,-2)` 6 và `MROUND(-5,2)` -6, trong khi Excel trả #NUM! khi hai đối số khác dấu | P1 |
| 3 | FILTER, SEQUENCE, GROUPBY, PIVOTBY, ERROR.TYPE | Thiếu mã lỗi #CALC!. FILTER rỗng và SEQUENCE(0) ra #VALUE!. `ERROR.TYPE` của lỗi đó ra #N/A (Excel 14). GROUPBY/PIVOTBY báo #VALUE! thay cho #CALC!, và bố cục tiêu đề PIVOTBY có thể khác (báo cáo 14/11). Mẫu cơ bản của GROUPBY/PIVOTBY đạt | P2 |
| 4 | DURATION, MDURATION | Sai khi basis 1 (thực tế/thực tế): 10.92157 thay vì 10.91915; 5.73392 thay vì 5.73567. Số đúng đã tính độc lập. Basis 0 đúng | P2 |
| 5 | ODDFPRICE, ODDFYIELD | Luôn trả #VALUE!: upstream đã tắt thuật toán từ 2001 (tdf#100749, tdf#138388). Có công thức công khai trong tài liệu Microsoft để làm lại | P2 |
| 6 | SUM | `SUM("1",2)` ra #VALUE! (Excel 3). Còn `"1"+1` và ô chữ "1"+1 thì đúng | P2 |
| 7 | ISOMITTED (kết quả logic trả qua LAMBDA) | Hiện 1 thay cho TRUE: giá trị đúng nhưng mất định dạng logic | P2 |
| 8 | FILTERXML | Trả số dưới dạng chữ: `ISNUMBER(FILTERXML("<a><b>1</b></a>","//b"))` FALSE, Excel TRUE | P3 |
| 9 | DATE | Số sê-ri trước 01/03/1900 lệch 1 (`DATE(1900,1,1)` 2, Excel 1), do Excel tính năm 1900 là năm nhuận. Hiếm gặp | P3 |

Các hàm có ghi chú nhưng vẫn xếp `có`:

- **Mảng động**: 25 hàm mảng (SORT, UNIQUE, MAP, BYROW, TAKE…) và SEQUENCE ở 1.0.2/26.8.3.1 khi gõ vào một ô chỉ hiện
  phần tử đầu, phải nhập bằng Ctrl+Shift+Enter. 1.0.3 tự tràn.
- **Bốn hàm lệch với số trong trang Microsoft nhưng HST đúng**: ODDLPRICE, BESSELJ, IMTAN, IMCSCH. Các số này đã kiểm
  lại bằng công thức Microsoft công bố hoặc bằng Python. Đề nghị không "sửa" theo tài liệu.
- **Các bản sửa của 1.0.2 vẫn giữ trên 26.8.3.1**: CHAR/CODE theo bảng mã ANSI (`CODE("Đ")`=63 ở en-US, `CHAR(233)`=é),
  INFO("system")=pcdos, CELL("filename") của tệp chưa lưu là "". CEILING/FLOOR/CEILING.MATH/FLOOR.MATH/ISO.CEILING
  với số âm và lỗi #NUM! đều khớp Excel.
- **FORECAST.ETS\***: mẫu có quy luật mùa vụ cho kết quả hợp lý (mùa vụ 2, dự báo 7), nhưng chưa đối chiếu được số
  với Excel thật.

## 6. Hàm không thể làm (cần dịch vụ Microsoft hoặc Windows) và cách thay thế

| Hàm | Lý do | Làm gì thay |
|---|---|---|
| COPILOT | Microsoft đã gỡ từ 14/09/2026 | Giữ công thức và giá trị đệm (đã có). Nếu cần AI trong ô, làm một hàm mang tên HST nối vào mô-đun AI 1.0.3, không dùng lại tên COPILOT |
| PY | Python chạy trên đám mây Microsoft | Giữ giá trị đệm. Muốn tự động hóa thì dùng macro Python/VBA cục bộ của HST |
| STOCKHISTORY, FIELDVALUE | Dữ liệu Stocks/Geography của Microsoft; không có dữ liệu sàn VN | Giữ giá trị đệm; nhập dữ liệu bằng IMPORTCSV (P2) hoặc WEBSERVICE |
| CUBEKPIMEMBER, CUBEMEMBER, CUBEMEMBERPROPERTY, CUBERANKEDMEMBER, CUBESET, CUBESETCOUNT, CUBEVALUE | Cần máy chủ OLAP / mô hình dữ liệu Power Pivot | Giữ giá trị đệm; dùng Bảng tổng hợp (pivot) với GROUPBY/PIVOTBY |
| RTD, CALL, REGISTER.ID | COM/DLL chỉ chạy trên Windows, rủi ro bảo mật | Không làm. Hàm riêng thì viết dưới dạng add-in UNO (như calc_functions.py) |
| DETECTLANGUAGE, TRANSLATE | Dịch vụ dịch của Microsoft | Tùy chọn qua mô-đun AI 1.0.3 (TRANSLATE P2) |
| IMAGE (phần ảnh từ URL) | Tải ảnh trực tuyến | Bản ngoại tuyến đọc ảnh từ tệp cục bộ (P2), sau khi lõi có ảnh trong ô |

1.0.2 đã đảm bảo: khi mở .xlsx dùng các hàm này, công thức và giá trị đệm được giữ, lưu lại thì không đổi. Khi tính
lại, ô ra #NAME?.

## 7. Khuyến nghị (xếp theo thứ tự)

1. **1.0.4, P1: sửa chuyển TRUE/FALSE → "TRUE"/"FALSE" trong ngữ cảnh chữ** (toán tử `&` và mọi hàm văn bản).
   - Sửa một chỗ ở engine, không sửa từng hàm. Làm theo thin-hook, viết test cho cả .xlsx và .ods.
   - Rủi ro: hồ sơ .ods cũ có thể đang dựa vào ra "1". Đề nghị chỉ bật khi tài liệu dùng cú pháp Excel hoặc mở từ .xlsx.
2. **1.0.4, P1: MROUND khác dấu → #NUM!**. Sửa nhỏ, dễ kiểm.
3. **1.0.4/1.0.5, P2: thêm mã lỗi #CALC!**.
   - Ánh xạ khi đọc/ghi .xlsx và ERROR.TYPE=14.
   - Dùng cho FILTER, SEQUENCE, UNIQUE, GROUPBY, PIVOTBY, LAMBDA. Nên làm chung đợt với mảng động 1.0.3, vì Excel
     dùng #CALC! cho mảng rỗng.
4. **P2**:
   - DURATION/MDURATION basis 1.
   - ODDFPRICE/ODDFYIELD, viết clean-room theo công thức Microsoft công bố.
   - SUM("1",…).
   - Giữ kiểu logic cho kết quả LAMBDA.
5. **P2, khi Microsoft đưa ra GA**:
   - IMPORTCSV/IMPORTTEXT. Có giá trị thật cho văn phòng; cần mảng động 1.0.3.
   - HAS/HASANY/HASALL. Rẻ, nhưng nên chờ cú pháp chốt.
6. **Không làm (P3)**: các hàm ở mục 6, FLATTEN, DETECTLANGUAGE, FILTERXML-số, DATE trước 1900-03.
7. **Lõi Rust sau này**:
   - IronCalc đã có 496/530 hàm, kể cả LAMBDA, REGEX\*, TRIMRANGE và các hàm mảng. Còn thiếu GROUPBY/PIVOTBY,
     AGGREGATE, GETPIVOTDATA, WEBSERVICE/FILTERXML và các hàm Nhật/Thái.
   - Phần HST cần tự bù nếu dùng lõi này: GROUPBY/PIVOTBY và AGGREGATE (người dùng VN dùng nhiều), cùng các hàm tiếng
     Việt (DOCSO, DOCTIEN…).
   - Bộ 585 mẫu này dùng lại được làm bài kiểm thử so sánh hai lõi.

## 8. Hạn chế

- **Chưa đo trên Excel thật.** "Kết quả Excel" lấy từ ví dụ trong tài liệu Microsoft. Bốn chỗ tài liệu sai đã được tính
  lại. Các hàm FORECAST.ETS\*, DISC, PIVOTBY (bố cục) chỉ kiểm "không lỗi, giá trị hợp lý".
- **Mỗi hàm chỉ có 1–5 mẫu, chủ yếu ở en-US.** Chưa đo vi-VN cho DOLLAR/FIXED/TEXT (định dạng tiền ₫, dấu phẩy thập
  phân). CODE/CHAR ở vi-VN đã được kiểm ở báo cáo 14/11 (`CODE("Đ")`=208).
- **Chưa đo trên bản build có patch mảng động 1.0.3** vì job q261118-144928-886b chỉ dựng module, không có deb. Kết
  luận "1.0.3 không thêm hàm" dựa trên series patch và plan §4e.
- **Cột "hữu ích" là đánh giá theo nhóm và theo kinh nghiệm**, không dựa trên khảo sát người dùng.
- **Không đọc mã C++ LibreOffice.** Nguyên nhân các lỗi chỉ được suy ra từ hành vi đo được và từ bug tracker công khai.

## 9. Câu hỏi mở

1. Sửa TRUE/FALSE→chữ: áp dụng cho mọi tài liệu, hay chỉ cho tài liệu cú pháp Excel/.xlsx (để giữ .ods cũ)?
2. Có đưa TRANSLATE (và một hàm AI mang tên HST) vào mô-đun AI 1.0.3 không? Việc này cần chủ dự án quyết vì liên quan
   chi phí API và quyền riêng tư dữ liệu ô.
3. IMPORTCSV/IMPORTTEXT có nên làm trước khi Microsoft GA không? Lợi ích là người dùng VN có ngay; rủi ro là cú pháp
   còn đổi.
4. #CALC! nên vào cùng nhánh mảng động 1.0.3 (G-list) hay để sang 1.0.4?
