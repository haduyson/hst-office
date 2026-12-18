# Kiểm kê tính năng HST Office (beta1 → 1.0.3 đang làm)

Ngày 18/11/2026. Mục đích: danh sách nghiệm thu khi chuyển từng ứng dụng sang lõi Rust của HST. Một ứng dụng chỉ được chuyển khi mọi mục của nó đã **có trong lõi mới** hoặc được chủ dự án **ghi rõ là bỏ**.

- Dữ liệu đầy đủ: [`feature-inventory.csv`](feature-inventory.csv) (205 dòng, UTF-8, 10 cột theo đề bài). Tệp này chỉ tóm tắt.
- Nguồn đã dùng: series bản vá trên `main` đã commit (440 bản vá), 26 bản vá mới trên 13 nhánh 1.0.3, extension `hst-vietnamese-tools`, `data/`, `assets/`, `templates/`, `scripts/` (đóng gói, cập nhật, ký), ghi chú phát hành `docs/releases/`, `tests/`.
- **Clean-room:** với bản vá chỉ đọc phần mô tả đầu tệp và danh sách tệp `+++ b/`, không đọc thân diff.
- Tên bản vá trong cột `nguồn` bỏ tiền tố `hst-` và đuôi `.patch`. Mọi bản vá của series `main` và 1.0.3 đều có trong ít nhất một dòng (đã kiểm bằng script).
- Phiên bản xác định theo series tại tag `v1.0.0-beta.1…5`, commit `8bb775b0` (1.0.0, bản dựng nội bộ 08/11, không có ghi chú phát hành riêng), nhánh `origin/release/1.0.1-final` (1.0.1, phát hành 12/11) và tag `v1.0.2`. `1.0.3*` = **1.0.3 (chưa phát hành)**. Dòng gộp ghi bản đầu tiên, các bản cải tiến sau trong ngoặc.
- Loại logic: **thuần** = HST thuần; **API LO** = HST trên API LO; **sửa LO** = sửa hành vi LO.

## 1. Số lượng

### Theo ứng dụng

| Ứng dụng | Số dòng | thuần | API LO | sửa LO | dùng lại | chuyển mã | viết lại theo đặc tả | lõi mới tự có | bỏ | trong đó 1.0.3* | chưa có bài kiểm |
|---|---|---|---|---|---|---|---|---|---|---|---|
| W Writer | 26 | 0 | 1 | 25 | 0 | 1 | 23 | 1 | 1 | 3 | 0 |
| S Sheets | 22 | 0 | 2 | 20 | 0 | 2 | 16 | 4 | 0 | 4 | 0 |
| P Slides | 9 | 0 | 0 | 9 | 0 | 0 | 5 | 1 | 3 | 1 | 2 |
| D Draw | 4 | 0 | 1 | 3 | 0 | 0 | 3 | 0 | 1 | 1 | 0 |
| F PDF | 20 | 0 | 9 | 11 | 0 | 2 | 16 | 1 | 1 | 2 | 4 |
| M Math/công thức | 11 | 0 | 3 | 8 | 0 | 3 | 8 | 0 | 0 | 5 | 3 |
| X Chung | 57 | 5 | 3 | 49 | 5 | 2 | 39 | 0 | 11 | 6 | 2 |
| I Cài đặt/hạ tầng | 18 | 2 | 7 | 9 | 0 | 9 | 0 | 0 | 9 | 2 | 0 |
| V VBA/macro | 13 | 0 | 0 | 13 | 0 | 0 | 12 | 0 | 1 | 0 | 0 |
| E Công cụ extension | 25 | 5 | 20 | 0 | 1 | 23 | 1 | 0 | 0 | 3 | 1 |
| **Tổng** | **205** | **12** | **46** | **147** | **6** | **42** | **123** | **7** | **27** | **27** | **12** |

### Loại logic × chuyển sang Rust

| | dùng lại | chuyển mã | viết lại theo đặc tả | lõi mới tự có | bỏ |
|---|---|---|---|---|---|
| HST thuần | 6 | 6 | 0 | 0 | 0 |
| HST trên API LO | 0 | 36 | 10 | 0 | 0 |
| sửa hành vi LO | 0 | 0 | 113 | 7 | 27 |

### Nhận xét chính
1. **147/205 dòng là bản vá sửa LibreOffice.** Đa số (113) phải viết lại từ đặc tả. Mô tả đầu bản vá đủ chi tiết để làm đặc tả. Mã C++ HST nằm trong bản vá MPL (trình xem PDF, thuật toán co giãn ribbon, viền trang nghệ thuật, GROUPBY/PIVOTBY) cũng thuộc nhóm này, không chép sang.
2. **Chuyển mã trực tiếp được 42 dòng**, gần hết là Python của extension: NĐ 30, chuyển mã, đọc số, trích dẫn, trộn thư, phiên bản trước, cập nhật, USB token, banner, báo lỗi. Thêm vài tệp C++ HST có `LicenseRef-HST-Proprietary` ở 1.0.3: mảng động, Tự điền nhanh, lõi tùy chỉnh ribbon, bộ đọc MTEF5. Python đang theo AGPL-3.0-only, phải đổi giấy phép nếu HST giữ toàn quyền.
3. **Tài sản dùng lại nguyên:** `data/ribbon/*.json` (gồm `ribbon-v3.json`, KeyTips, phím tắt, câu chú giải), `data/vietnamese/*` (NĐ 30, bảng mã TCVN3/VNI), `data/citation/styles`, mẫu, glyph biểu tượng, bản dịch và bảng thuật ngữ.
4. **Bài kiểm:** 193/205 dòng có bài kiểm, nhưng phần lớn chạy qua UNO hoặc là CppunitTest của LibreOffice. Cần chuyển sang dạng độc lập với lõi (tệp vào, kết quả ra) thì mới nghiệm thu được lõi mới. Xem mục 5.
5. **27 dòng "bỏ"** là quirk, sự cố sập riêng của LibreOffice, hoặc việc chỉ cần để cùng tồn tại với LibreOffice. Các kịch bản sập vẫn nên giữ làm bài kiểm ổn định.

## 2. Danh mục theo ứng dụng

### W — Writer (26)

| id | tính năng | phiên bản | loại | Rust |
|---|---|---|---|---|
| W-001 | Hộp Đoạn văn kiểu Word: thẻ "Thụt lề và giãn cách", "Ngắt dòng và trang", Tab; Đặc biệt (Dòng đầu/Treo)… | beta5 | sửa LO | viết lại theo đặc tả |
| W-002 | Hộp Phông chữ kiểu Word: thẻ Phông chữ gồm màu, gạch chân, hiệu ứng, chỉ số trên/dưới; thẻ Nâng cao | beta5 | sửa LO | viết lại theo đặc tả |
| W-003 | Đếm từ hiện Số trang và Số đoạn theo thứ tự của Word | beta5 | sửa LO | viết lại theo đặc tả |
| W-004 | Chèn siêu liên kết dùng thứ tự "Liên kết tới" của Word; tiêu đề và nút dịch được | beta5 | sửa LO | viết lại theo đặc tả |
| W-005 | Thiết lập trang kiểu Word: thẻ Lề, Giấy, Bố cục, xem trước dưới mọi thẻ; hướng giấy ở thẻ Lề; trang đi… | beta5 | sửa LO | viết lại theo đặc tả |
| W-006 | Đầu trang/Chân trang có "Trang chẵn lẻ khác nhau" và "Trang đầu khác" | beta5 | sửa LO | viết lại theo đặc tả |
| W-007 | Ký hiệu có thẻ Ký tự đặc biệt (gạch, khoảng trắng, dấu) theo tên | beta5 | sửa LO | viết lại theo đặc tả |
| W-008 | Chèn số trang có "Bắt đầu từ" (đặt số trang đầu) trong cùng bước hoàn tác | beta5 | sửa LO | viết lại theo đặc tả |
| W-009 | Thuộc tính bảng kiểu Word: thẻ Bảng, Hàng, Cột, Ô, Văn bản thay thế; Viền, Tô bóng, Nâng cao; văn bản… | beta5 | sửa LO | viết lại theo đặc tả |
| W-010 | Ảnh, khung, đối tượng có thẻ Bố cục kiểu Word: Vị trí, Bao quanh văn bản (7 kiểu của Word), Kích thước | beta5 | sửa LO | viết lại theo đặc tả |
| W-011 | Viền và tô bóng kiểu Word (thẻ Viền, Viền trang, Tô bóng; áp dụng cho Văn bản/Đoạn/Phần/Trang đầu)… | beta5 | sửa LO | viết lại theo đặc tả |
| W-012 | Viền trang nghệ thuật: giữ đủ 164 tên của Word qua DOCX, danh sách Art, vẽ trên màn hình/in/PDF bằng 24… | beta5 | sửa LO | viết lại theo đặc tả |
| W-013 | Chèn bảng có Tự động khớp kiểu Word và Nhớ kích thước; tên kiểu bảng dịch; Tự khớp nội dung co giãn cả… | beta5 (+1.0.0) | sửa LO | viết lại theo đặc tả |
| W-014 | Tìm và thay thế có thẻ Tìm, Thay thế, Đi tới (trang, phần, dòng, thẻ đánh dấu, chú thích, ghi chú… | beta5 | sửa LO | viết lại theo đặc tả |
| W-015 | Lệnh mở Đoạn văn ở thẻ Tab với điểm dừng mặc định kiểu Word | beta5 | sửa LO | viết lại theo đặc tả |
| W-016 | Menu Lề có mẫu "Vừa" của Word (trên/dưới 2,54 cm, trái/phải 1,91 cm) | 1.0.2 | sửa LO | viết lại theo đặc tả |
| W-017 | Writer hiện cả thước ngang và thước dọc mặc định | beta5 | sửa LO | viết lại theo đặc tả |
| W-018 | Ctrl+Alt+C / Ctrl+Alt+V sao/dán định dạng, Ctrl+Q xóa định dạng đoạn, Ctrl+Alt+M chú thích (như Word) | beta5 | sửa LO | viết lại theo đặc tả |
| W-019 | Ctrl+Shift+A bật/tắt chữ in hoa (thuộc tính, không đổi chữ) | 1.0.2 | sửa LO | viết lại theo đặc tả |
| W-020 | Bộ sưu tập Kiểu trên ribbon: ô xem trước lớn một hàng, lật trang, 6/4/3 ô theo độ rộng, xem trước khi rê… | beta2 (+1.0.0, 1.0.1, 1.0.2) | sửa LO | viết lại theo đặc tả |
| W-021 | Nội dung ribbon Writer theo Word: thẻ Thiết kế (Màu trang), Bố cục, Tham khảo (Chèn trích dẫn ▾), Gửi… | beta5 (+1.0.0, 1.0.1, 1.0.2) | sửa LO | viết lại theo đặc tả |
| W-022 | Mở .docx lớn nhanh: hàng nghìn chú thích (~5 giây thay vì >2 phút), nhiều màu chữ, hàng nghìn bảng, run… | 1.0.2 | sửa LO | lõi mới tự có |
| W-023 | DOCX tiếng Việt mở nhanh trong Word: phông Đông Á mặc định không phải phông CJK, sửa tệp cũ còn tên CJK… | 1.0.2 | sửa LO | viết lại theo đặc tả |
| W-024 | Khoảng trắng không ngắt chỉ tô xám khi đang hiện dấu định dạng (như Word) | 1.0.3* | sửa LO | viết lại theo đặc tả |
| W-025 | "Đặt làm mặc định" trong Kiểu trang có đầu trang không còn làm sập Writer | 1.0.3* | sửa LO | bỏ |
| W-026 | Tài liệu trộn thư của Word giữ trường MERGEFIELD có công tắc và IF lồng; kết quả trộn theo quy tắc Word… | 1.0.3* | API LO | chuyển mã |

### S — Sheets (22)

| id | tính năng | phiên bản | loại | Rust |
|---|---|---|---|---|
| S-001 | Định dạng ô theo Excel: thẻ Số, Căn chỉnh (có Gộp ô), Phông (có hiệu ứng), Viền, Tô màu, Bảo vệ; loại Kế… | beta5 | sửa LO | viết lại theo đặc tả |
| S-002 | Thiết lập trang theo Excel: Trang (có thu phóng in), Đầu/Chân trang, Trang tính (Tiêu đề in hàng/cột… | beta5 (+1.0.2) | sửa LO | viết lại theo đặc tả |
| S-003 | Định dạng có điều kiện theo loại quy tắc của Excel, Trình quản lý quy tắc theo thứ tự Excel; menu thả… | beta5 (+1.0.2) | sửa LO | viết lại theo đặc tả |
| S-004 | Quản lý tên có cột Giá trị như Excel | beta5 | sửa LO | viết lại theo đặc tả |
| S-005 | Sắp xếp theo danh sách cấp, có Thêm cấp/Xóa cấp | beta5 | sửa LO | viết lại theo đặc tả |
| S-006 | Danh sách loại biểu đồ theo thứ tự Excel (cột, đường, tròn, thanh, vùng, phân tán…) | beta5 | sửa LO | viết lại theo đặc tả |
| S-007 | Bảng tính mới dùng cỡ chữ 11 pt và chiều cao hàng tương ứng như Excel | beta5 | sửa LO | viết lại theo đặc tả |
| S-008 | Alt+Enter xuống dòng trong ô, Ctrl+Enter điền vùng chọn, Ctrl+T chèn bảng trong sổ mới (như Excel) | beta5 | sửa LO | viết lại theo đặc tả |
| S-009 | Công thức theo quy ước Excel ở mọi ngôn ngữ: cú pháp Excel A1 mặc định, dấu phân cách, tên hàm .xlsx… | 1.0.2 | sửa LO | viết lại theo đặc tả |
| S-010 | Dấu thập phân và phân cách nghìn theo cài đặt vùng của Windows/macOS; ngày mặc định DD/MM/YYYY | 1.0.2 | sửa LO | viết lại theo đặc tả |
| S-011 | Giá trị lỗi giống Excel (#NUM! cho ngoài miền xác định, #VALUE!…, không còn Err:5xx); kết quả không phụ… | 1.0.2 | sửa LO | viết lại theo đặc tả |
| S-012 | Hàm Excel còn thiếu: REGEXTEST, REGEXEXTRACT, REGEXREPLACE, TRIMRANGE, PERCENTOF, ARRAYTOTEXT… | 1.0.2 | sửa LO | lõi mới tự có |
| S-013 | LAMBDA, ISOMITTED, MAP, REDUCE, SCAN, BYROW, BYCOL, MAKEARRAY; danh sách tham số LET/LAMBDA nhận cả hai… | 1.0.2 | sửa LO | lõi mới tự có |
| S-014 | GROUPBY và PIVOTBY (mã HST trên cơ chế LAMBDA), round-trip XLSX/ODS | 1.0.2 | sửa LO | viết lại theo đặc tả |
| S-015 | Số lưu dạng văn bản có tam giác xanh và nút cảnh báo (Chuyển thành số, Bỏ qua lỗi…); "Bỏ qua lỗi" lưu… | 1.0.2 | sửa LO | viết lại theo đặc tả |
| S-016 | Thu phóng khi in (vừa mọi cột/hàng/trang tính trên một trang) có ở hộp In, menu Định dạng và xem trước… | 1.0.2 | sửa LO | viết lại theo đặc tả |
| S-017 | Mở .xlsx lớn nhanh (10 MB nhiều công thức: 14 s Windows thay vì >10 phút): giữ kết quả công thức dùng… | 1.0.2 | sửa LO | lõi mới tự có |
| S-018 | Nội dung ribbon Sheets theo Excel: Trang đầu (Chỉnh sửa: AutoSum, Điền, Xóa, Sắp xếp và lọc, Tìm), Kiểu… | 1.0.0 (+1.0.2) | sửa LO | viết lại theo đặc tả |
| S-019 | Mảng động như Excel: mọi kết quả nhiều ô tự tràn khi gõ, #SPILL! khi bị chặn (kể cả ô gộp và bảng), toán… | 1.0.3* | API LO | chuyển mã |
| S-020 | Tự điền nhanh (Ctrl+E, Dữ liệu ▸ Tự điền nhanh): suy ra mẫu từ ví dụ (tách họ tên tiếng Việt, ghép cột… | 1.0.3* | API LO | chuyển mã |
| S-021 | Bảng tự mở rộng khi gõ ngay dưới/bên phải, cột tính toán tự điền công thức; mỗi việc là một bước hoàn… | 1.0.3* | sửa LO | viết lại theo đặc tả |
| S-022 | Mở .xlsx nhiều định dạng ô nhanh hơn (không sao chép vùng của mỗi kiểu khi tra) | 1.0.3* | sửa LO | lõi mới tự có |

### P — Slides (9)

| id | tính năng | phiên bản | loại | Rust |
|---|---|---|---|---|
| P-001 | Hộp thoại và thanh bên Slides theo PowerPoint: Định dạng nền, cài đặt trình chiếu, thứ tự Chuyển… | beta5 | sửa LO | viết lại theo đặc tả |
| P-002 | Ô Định dạng của thanh bên Trang chiếu không còn trống | beta4 | sửa LO | bỏ |
| P-003 | Bộ sưu tập hiệu ứng chuyển tiếp trên thẻ Chuyển tiếp: ảnh thu nhỏ, lật trang, áp dụng cho trang đã chọn… | 1.0.0 (+1.0.1) | sửa LO | viết lại theo đặc tả |
| P-004 | Bộ sưu tập hiệu ứng hoạt hình (Vào, Nhấn mạnh, Thoát) thay hiệu ứng của đối tượng đã chọn trong một bước… | 1.0.1 | sửa LO | viết lại theo đặc tả |
| P-005 | Nội dung ribbon Slides theo PowerPoint: Áp dụng cho tất cả, Xem trước, thời gian chuyển tiếp/hoạt hình… | 1.0.0 (+1.0.2) | sửa LO | viết lại theo đặc tả |
| P-006 | Ctrl+Shift+C / Ctrl+Shift+V sao/dán định dạng trong Slides | 1.0.2 | sửa LO | viết lại theo đặc tả |
| P-007 | PPTX giữ chuyển tiếp như PowerPoint ghi; hiệu ứng mới của PowerPoint 2024 thành mờ dần; video lặp được… | 1.0.2 | sửa LO | lõi mới tự có |
| P-008 | Windows: lỗi phát media không mở hộp thoại chặn trình chiếu; MFPlay được tắt đúng cách (hết sập khi mở… | 1.0.2 (+1.0.3) | sửa LO | bỏ |
| P-009 | Gallery chủ đề hiện 6/4/3 cột trên Windows và macOS như Linux | 1.0.3* | sửa LO | bỏ |

### M — Math/công thức (11)

| id | tính năng | phiên bản | loại | Rust |
|---|---|---|---|---|
| M-001 | Công thức OLE (MathType, Equation, ChemDraw) xuất PDF và in dạng vector: chữ tìm được, nhanh hơn nhiều… | beta5 | sửa LO | viết lại theo đặc tả |
| M-002 | Chữ TCVN3/VNI (.VnTime, VNI-Times) trong ảnh xem trước WMF/EMF của công thức được giải mã và vẽ bằng… | beta5 | sửa LO | viết lại theo đặc tả |
| M-003 | Phông Euclid của MathType cũ (Math One/Two, Fraktur, Symbol, Extra) đổi sang ký tự toán Unicode vẽ bằng… | beta5 | sửa LO | viết lại theo đặc tả |
| M-004 | Linux không có phông Symbol: dùng URW Standard Symbols PS để mũi tên dài trong công thức nối liền | beta5 | sửa LO | viết lại theo đặc tả |
| M-005 | Công thức OMML nhập từ Word lấy cỡ chữ bao quanh (thường 14 pt) làm cỡ gốc | beta5 | sửa LO | viết lại theo đặc tả |
| M-006 | Công thức inline (MathType) giữ độ nâng/hạ dòng w:position khi mở DOCX và ghi lại khi xuất DOCX/DOC | 1.0.2 | sửa LO | viết lại theo đặc tả |
| M-007 | RTF \up/\dn đặt đúng vị trí công thức và ảnh inline (đề 6 trang không thành 8 trang) | 1.0.3* | sửa LO | viết lại theo đặc tả |
| M-008 | Nhấp đúp đối tượng OLE không mở được (MathType không cài, Linux/macOS) hiện thông báo dễ hiểu thay vì… | 1.0.3* | sửa LO | viết lại theo đặc tả |
| M-009 | Cấu trúc công thức mới (widearc, mũi tên có chữ trên/dưới cho phản ứng hoá học) ghi/đọc OMML và RTF; bộ… | 1.0.3* | API LO | chuyển mã |
| M-010 | Chuyển công thức MathType thành công thức Math theo yêu cầu, khi mở (tùy chọn MathType5ToMath, mặc định… | 1.0.3* | API LO | chuyển mã |
| M-011 | Định dạng công thức hoá học bằng chỉ số dưới/trên thật (H2O, SO4 2−), giữ F1, B2… khi là văn bản thường… | 1.0.3* | API LO | chuyển mã |

### E — Công cụ extension (25, xem CSV; 23/25 dòng chuyển mã được)

- NĐ 30, in hai mặt, bộ mẫu HST: E-001…E-003.
- Chuyển mã TCVN3/VNI (Writer, Sheets), định dạng VND/ngày, nhập CSV UTF-8: E-004…E-007.
- Đọc số thành chữ, hàm DOCSO/DOCTIEN/BODAU/TACHHO/TACHTEN, bỏ dấu, tách họ tên, xóa dòng trống, kiểm hàm HST khi lưu .xlsx: E-008…E-012.
- Trích dẫn (bộ máy CSL và trường trong Writer), trộn thư kiểu Word: E-013…E-015 (1.0.3 mở rộng ở W-026).
- Phiên bản trước, tài liệu chưa lưu: E-016, E-017.
- Báo lỗi, chào mừng và câu hỏi lần đầu, trang Tùy chọn HST, menu và lệnh HST: E-018, E-019, E-021, E-022, E-025 (1.0.3).
- Dữ liệu banner (feed ký số, bộ đệm, cỡ chuẩn): E-020, E-024 (1.0.3).
- Trợ lý AI: E-023 (1.0.3).

### X — Chung: vỏ ứng dụng, ribbon, nhận diện (57, xem CSV)

- Nhận diện, trợ giúp: X-001…X-005, X-029, X-037, X-038.
- Extension và chính sách cài: X-006.
- Thẻ tài liệu và cửa sổ: X-007…X-010.
- Ribbon 1.0.2 (ribbon mặc định, vẽ, co giãn, hình học, KeyTips, Tìm tính năng, thẻ ngữ cảnh, QAT, thu gọn, chú giải, nút ↘, menu ≡, kiểu ảnh/bảng): X-011…X-014, X-017…X-019, X-022…X-026, X-057.
- Banner: X-015, X-016. Trang Tệp tin và In: X-020, X-021, X-055.
- Ribbon v3 và 1.0.3: X-051…X-054. **v3 là chuẩn UI chủ dự án chọn cho lõi mới.**
- Mặc định, phím tắt, ngôn ngữ, chính tả, phông: X-030…X-036, X-039.
- "Đặt làm mặc định", Thiết lập trang: X-040, X-041.
- Khôi phục, lưu an toàn, kết thúc phiên, chẩn đoán sập: X-042…X-045.
- Sửa lỗi riêng LibreOffice, bỏ khi chuyển: X-046…X-050, X-056.
- Giao diện không-ribbon: X-010, X-027.

### I — Cài đặt, cập nhật, hạ tầng (18, xem CSV)

- Đóng gói Linux: I-001, I-002. Bộ cài Windows: I-003, I-006, I-009, I-010. macOS: I-011.
- Cùng tồn tại với LibreOffice: I-004, I-005 (bỏ khi lõi mới có định danh riêng).
- Ứng dụng mặc định và lối tắt: I-007, I-008.
- Cập nhật: I-012…I-016 (chữ ký Ed25519, cài trong ứng dụng, khóa cho quản trị viên, mã cài đặt ẩn danh, cải tiến 1.0.3).
- Lõi 26.8.3.1 và bản vá chỉ phục vụ build: I-017, I-018.

## 3. HST PDF + HST Draw (gộp thành một ứng dụng Rust)

Chủ dự án muốn gộp HST PDF và HST Draw thành một ứng dụng Rust. Bảng dưới liệt kê mọi mục F và D. Đối chiếu với [`plans/261118-1700-hst-pdf-standalone/plan.md`](../261118-1700-hst-pdf-standalone/plan.md): v1 của plan phủ phần lớn mục F (xem, tìm, in, kiểm và ký, ký tệp mã hóa, hình chữ ký, ảnh con dấu, token CSP/CNG, banner) và D-003. **Chưa có trong v1 của plan:** D-001 (ribbon sửa PDF của Draw), D-002 (nhập PDF giữ hình mờ và thứ tự vẽ), F-019 (xem trước trong Explorer), F-020 (xuất booklet). F-008 (ảnh thu nhỏ trong Tài liệu gần đây) cần quyết định riêng, vì ứng dụng PDF độc lập không có Start Center.

| id | tính năng | phiên bản | loại | Rust |
|---|---|---|---|---|
| D-001 | HST Draw có ribbon HST cho việc sửa PDF (Tệp tin, Trang đầu, Chèn, Sắp xếp, Trang, Xuất/PDF, Xem lại… | 1.0.2 | sửa LO | viết lại theo đặc tả |
| D-002 | Mở PDF trong HST Draw: chữ trong suốt (hình mờ) giữ độ mờ và thứ tự vẽ; hình mờ không thành chữ đậm che… | 1.0.0 | sửa LO | viết lại theo đặc tả |
| D-003 | "Mở trong HST PDF" từ Draw luôn mở trình xem HST PDF, kể cả khi PDF đặt mở bằng Draw | 1.0.2 | API LO | viết lại theo đặc tả |
| D-004 | HST Draw hiện lại ribbon (bỏ ảnh thừa làm notebookbar mất bố cục từ 1.0.2) | 1.0.3* | sửa LO | bỏ |
| F-001 | HST PDF: trình xem PDF nhẹ (PDFium) mở thay Draw: trang, ảnh thu nhỏ, tìm có dấu, chép chữ, in, lưu bản… | beta5 | API LO | viết lại theo đặc tả |
| F-002 | Bảng "Ký số" trong HST PDF: ký bằng USB token có khung chữ ký hiện trên trang, kiểm và hiện kết quả chữ… | beta5 | API LO | viết lại theo đặc tả |
| F-003 | USB token trên Linux/macOS: chứng thư không mất sau khi xuất PDF (NSS khởi tạo đúng), tìm CSDL NSS của… | beta3 | sửa LO | viết lại theo đặc tả |
| F-004 | HST ▸ Thiết lập USB Token: nhận diện driver token đã cài (VNPT-CA, Feitian, SafeNet, Bit4id, OpenSC…) và… | beta5 | API LO | chuyển mã |
| F-005 | Con dấu đỏ hiện đúng màu đỏ (ảnh PDFium BGRx) trên màn hình, ảnh thu nhỏ, khi in và sau khi ký | 1.0.0 | sửa LO | lõi mới tự có |
| F-006 | Giải thích vì sao chữ ký không hợp lệ; luôn hiện người ký và thời điểm ký kèm "(chưa xác minh)", hoặc… | 1.0.0 | sửa LO | viết lại theo đặc tả |
| F-007 | Ký tệp PDF đã mã hóa (AES-128/256, RC4, chỉ mật khẩu chủ), giữ nguyên mã hóa và các chữ ký cũ, tôn trọng… | 1.0.0 | sửa LO | viết lại theo đặc tả |
| F-008 | Ảnh thu nhỏ của PDF trong Tài liệu gần đây vẽ bằng PDFium, giống khi mở tệp (kể cả tệp đã ký) | 1.0.1 | API LO | viết lại theo đặc tả |
| F-009 | Vùng chọn, kết quả tìm và khung chữ ký trong suốt trên Windows (không còn vạch tối che chữ) | 1.0.1 | sửa LO | viết lại theo đặc tả |
| F-010 | Thanh công cụ HST PDF: sạch ở chế độ tối Windows, 6 mức theo bề rộng cửa sổ, vừa chiều rộng, trang… | 1.0.1 (+1.0.2) | API LO | viết lại theo đặc tả |
| F-011 | Không đóng được trình xem khi hộp thoại In của nó đang mở | 1.0.1 | sửa LO | bỏ |
| F-012 | Cuộn bánh xe mượt theo bánh xe/bàn di chuột, Ctrl+cuộn và chụm để phóng to | 1.0.2 | API LO | viết lại theo đặc tả |
| F-013 | Khung chữ ký hiện kiểu văn bản hành chính (người ký, tổ chức, thời điểm có UTC, lý do; chữ đen serif, tự… | 1.0.2 | API LO | viết lại theo đặc tả |
| F-014 | Chèn ảnh chữ ký và/hoặc ảnh con dấu vào khung chữ ký (bố cục ảnh trái/chữ phải hoặc ảnh trên/chữ dưới) | 1.0.2 | API LO | viết lại theo đặc tả |
| F-015 | Windows: liệt kê và ký bằng chứng thư có khóa trong CryptoAPI CSP cũ (VNPT-CA "Ace PKI Token CSP" và… | 1.0.2 (+1.0.3) | sửa LO | viết lại theo đặc tả |
| F-016 | Nói rõ vì sao ký thất bại (không thấy token/khóa, hủy PIN, sai PIN) và ghi log | 1.0.2 | sửa LO | viết lại theo đặc tả |
| F-017 | Cửa sổ HST PDF có mục taskbar riêng (AppUserModelID HASONTECH.HSTOffice.Pdf, app id Linux riêng); áp… | 1.0.2 | sửa LO | viết lại theo đặc tả |
| F-018 | HST PDF có banner HASON TECH luôn hiện cạnh thanh công cụ hai hàng | 1.0.2 | sửa LO | viết lại theo đặc tả |
| F-019 | Windows Explorer: khung xem trước (mọi trang, cuộn) và ảnh thu nhỏ cho tệp PDF bằng PDFium của office… | 1.0.3* | API LO | chuyển mã |
| F-020 | Xuất PDF dạng sách gấp (booklet): 2 trang mỗi mặt theo thứ tự gấp, đệm trang trắng tới bội số 4, tùy… | 1.0.3* | sửa LO | viết lại theo đặc tả |

Mục ở nhóm khác cũng phải có trong ứng dụng PDF/Draw mới: cửa sổ và nhóm taskbar (X-008, X-009, F-017); banner (X-015, X-016); KeyTips, Tìm tính năng, trang Tệp tin (X-017, X-018, X-020); ribbon v3 của Draw (X-051); gắn kiểu .pdf (I-007); cập nhật (I-012…I-016); trợ giúp `ky-so-usb-token.html`, `lam-viec-voi-pdf.html` (X-004); báo lỗi (E-018); xuất công thức dạng vector (M-001).

## 4. VBA và macro (50 bản vá trên `main`)

50 bản vá (49 bản tên `vba-*` và `macro-save-guard`), đều ra từ beta5 (V-008 thêm `vba-word-paragraph-scope` ở 1.0.0). Chúng gộp thành 13 dòng V dưới đây. Tất cả đều sửa module của LibreOffice (`basic`, `basctl`, `oox`, `oovbaapi`, `vbahelper`, `sw`, `sc`, `sfx2`). Không có mã nào chuyển trực tiếp được.

| id | tính năng | phiên bản | loại | Rust |
|---|---|---|---|---|
| V-001 | Nút "Macro VBA" (HST ▸ Macro VBA, Alt+F11) mở IDE trên module VBA của tài liệu, tạo module "Option… | beta5 | sửa LO | viết lại theo đặc tả |
| V-002 | Macro viết/sửa trong HST lưu vào .docm, .xlsm, .doc (VbaExport); .xlsx/.xlsm ghi codeName để… | beta5 | sửa LO | viết lại theo đặc tả |
| V-003 | Giữ nguyên dự án VBA đọc từ tệp Word/Excel khi không sửa (byte-for-byte), phát hiện chính xác "đã sửa… | beta5 | sửa LO | viết lại theo đặc tả |
| V-004 | Lưu thành đề xuất định dạng giữ được macro (.docm/.xlsm/ODF) và cảnh báo trước định dạng làm mất macro… | beta5 | sửa LO | viết lại theo đặc tả |
| V-005 | Tạo UserForm trong IDE (UserForm1…, module form đi kèm); ghi form vào .xlsm/.xls/.docm/.doc theo… | beta5 | sửa LO | viết lại theo đặc tả |
| V-006 | Mã VBA tiếng Việt: dự án Windows-1258 được ghép NFC (cả tên module), ghi lại đúng byte; dự án không chứa… | beta5 | sửa LO | viết lại theo đặc tả |
| V-007 | Tài liệu .odt/.ods giữ chế độ VBA và tên dự án nên form và Document_Open vẫn chạy sau khi lưu ODF | beta5 | sửa LO | viết lại theo đặc tả |
| V-008 | Mô hình đối tượng Word: sự kiện tài liệu cho .docx/.docm, Range/Selection (Words, Sentences, Paragraphs… | beta5 (+1.0.0) | sửa LO | viết lại theo đặc tả |
| V-009 | Mô hình đối tượng Excel: ListObjects, CommandBars, ThemeColor/TintAndShade, Evaluate, Sort, FindNext… | beta5 | sửa LO | viết lại theo đặc tả |
| V-010 | Thuộc tính điều khiển form thường dùng (PasswordChar, ForeColor, SelStart/SelLength/SelText, ScrollBars… | beta5 | sửa LO | viết lại theo đặc tả |
| V-011 | Ngôn ngữ VBA: #If/#Const, Debug.Print, Option Compare Text, biên dịch theo yêu cầu, Filter, SaveSetting… | beta5 | sửa LO | viết lại theo đặc tả |
| V-012 | Scripting.Dictionary, VBScript.RegExp, Scripting.FileSystemObject/TextStream chạy trên mọi hệ điều hành… | beta5 | sửa LO | viết lại theo đặc tả |
| V-013 | Lỗi trong module VBA không làm sập office khi Basic IDE hiển thị nó | beta5 | sửa LO | bỏ |

- Lõi mới muốn giữ VBA thì phải viết từ đầu ba thứ: trình thông dịch VBA, mô hình đối tượng Word/Excel, và bộ ghi MS-OVBA/MS-OFORMS. Đặc tả: mô tả bản vá cùng hai đặc tả công khai MS-OVBA và MS-OFORMS.
- **Dùng lại được:** khung đo `tests/runtime/vba-corpus/` (manifest và script tải gần 1.000 tệp macro thật; tệp không nằm trong repo), các case `language_cases.py`, `regression_*.py`, `object_model_*.py`, và `tests/runtime/vba_cases*.py`. Đây là chuẩn đo: release notes ghi khoảng một nửa số macro chạy hết mà không báo lỗi.
- Lưu ý từ phép thử của chủ dự án: Word chưa mở được dự án VBA do HST ghi. Excel chạy được macro thường do HST ghi. Giữ dự án gốc byte-for-byte (V-003) là yêu cầu bắt buộc.

## 5. Lỗ hổng: mục chưa có bài kiểm

12 dòng không có bài kiểm tự động:

- X-049 Lối tắt HST Writer/Sheets/Slides mở tài liệu mới trong office đang chạy mà không chờ… (`ipc-new-document-no-wait`)
- X-056 Bộ chọn tệp GTK không sập khi có cửa sổ khác mở lúc nó đang hiện (Linux) (`gtk-file-picker-cancel-source`)
- P-002 Ô Định dạng của thanh bên Trang chiếu không còn trống (`impress-slide-format`)
- P-008 Windows: lỗi phát media không mở hộp thoại chặn trình chiếu; MFPlay được tắt đúng cách… (`avmedia-win-no-error-box`)
- F-011 Không đóng được trình xem khi hộp thoại In của nó đang mở (`pdf-viewer-print-frame-lock`)
- F-012 Cuộn bánh xe mượt theo bánh xe/bàn di chuột, Ctrl+cuộn và chụm để phóng to (`pdf-viewer-wheel-scroll`)
- F-015 Windows: liệt kê và ký bằng chứng thư có khóa trong CryptoAPI CSP cũ (VNPT-CA "Ace PKI… (`windows-csp-token-keys`)
- F-016 Nói rõ vì sao ký thất bại (không thấy token/khóa, hủy PIN, sai PIN) và ghi log (`pdf-sign-failure-detail`)
- M-004 Linux không có phông Symbol: dùng URW Standard Symbols PS để mũi tên dài trong công thức… (`vcl-symbol-urw-substitute`)
- M-005 Công thức OMML nhập từ Word lấy cỡ chữ bao quanh (thường 14 pt) làm cỡ gốc (`writerfilter-omml-text-size`)
- M-008 Nhấp đúp đối tượng OLE không mở được (MathType không cài, Linux/macOS) hiện thông báo dễ… (`ole-activation-message`)
- E-011 Xóa dòng trống trong vùng dùng hoặc dòng đã chọn, một bước hoàn tác (`extension blank_rows_calc.py`)

Các nhóm có bài kiểm nhưng yếu:
- **Chỉ kiểm bản vá đã áp vào cây:** `ribbon-ux-calc-commands`, `ribbon-ux-banner-yield`, `ribbon-ux-few-command-groups`, `ribbon-ux-gallery-fit` có header ghi "Test: build only".
- **Kiểm chứa văn bản bản vá thay vì hành vi:** nhiều `tests/unit/test_*_patch.py`. Những bài này không dùng lại được cho lõi mới.
- **Cần phần cứng hoặc OS thật:** token CSP (F-015), token PKCS#11 thật (release notes 1.0.1 ghi chưa thử lại), thử trong Word/Excel thật (V-003, V-005), IME tiếng Việt (Unikey, EVKey, OpenKey; synthesis coi là điều kiện chặn). Hiện **chưa có bài kiểm bộ gõ nào** trong `tests/`.
- **Hiệu năng** (W-022, S-017, S-022) chỉ có số đo trong release notes và script `scripts/perf/`, chưa có ngưỡng tự động.

## 6. Câu hỏi mở cho chủ dự án
1. **VBA trong lõi mới:** viết lại trình thông dịch và mô hình đối tượng (13 dòng V, công lớn), làm bản giới hạn, hay ghi "bỏ" cho Sheets/Writer v1?
2. **Cơ chế extension:** lõi mới có cần cài `.oxt` hoặc plugin (X-006) không? Công cụ HST trong extension sẽ thành chức năng gốc (E-022).
3. **Giấy phép Python HST** (AGPL-3.0-only): xác nhận đổi sang `LicenseRef-HST-Proprietary` trước khi chuyển mã E/I/F-004.
4. **Mã C++ HST trong bản vá MPL** (`pdf-viewer`, `HstRibbonScaling`, `hstpageart*`, GROUPBY/PIVOTBY): xác nhận chỉ dùng làm đặc tả, viết lại clean-room. `pdf-explorer-preview` (F-019) chưa ghi giấy phép trong header.
5. **Giao diện không-ribbon** (X-010, X-027): lõi mới có cần "một thanh công cụ" hay "Thanh bên" không, hay chỉ ribbon v3?
6. **Ribbon 1.0.2 và v3:** X-013, X-014 và nội dung ribbon từng ứng dụng (W-021, S-018, P-005) có được coi là thay hết bởi `ribbon-v3.json` (X-051) không?
7. **COM automation** `HSTOffice.*` và SharePoint (I-004): có phải giữ cho lõi mới trên Windows?
8. **Phạm vi Draw trong ứng dụng PDF/Draw:** chỉ sửa PDF (ribbon D-001) hay đủ tính năng vẽ của Draw?
9. **Đặc tả mảng động** đang ở `/data/hst-agents/sheets-103/cleanroom/spec-dynamic-arrays.md`, ngoài repo. Có đưa vào repo làm tài sản clean-room không?
10. **Bộ biểu tượng "Cổ điển"** dựa trên Colibre của upstream (X-028). Giấy phép có hợp với lõi đóng mã không?
11. **Trợ lý AI** (E-023, 1.0.3) gửi nội dung tài liệu tới OpenAI/Gemini/Claude. Cần quyết định về quyền riêng tư trước khi đưa vào lõi mới.
12. **Nhãn 1.0.0:** đây là bản dựng nội bộ, không có ghi chú phát hành; release notes 1.0.1 so với beta 5. Có cần giữ 1.0.0 như một mốc riêng không?
