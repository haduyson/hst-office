# Tổng hợp hai báo cáo nghiên cứu lõi office riêng (18/11/2026)

Hai nguồn, viết độc lập và cùng một đề bài (`research-brief.md`):
- `report-claude-opus.md`: Claude Opus, có tìm kiếm web.
- `report-codex-astra.md`: Codex GPT-6.2 Astra, có tìm kiếm web.

Phần phân tích CHITUP trong máy ảo (`report-chitup-analysis.md`) đang làm.

## Hai bên thống nhất
1. **Giữ HST Office trên LibreOffice làm sản phẩm chính.** Lõi mới làm song song và thay dần từng ứng dụng. Không viết lại toàn bộ một lần.
2. **Lõi mới viết bằng Rust**, biên dịch được cả native lẫn WebAssembly. Mô hình tài liệu, bộ tính và dàn trang dùng chung cho màn hình, in ấn và PDF.
3. **Dùng thư viện MIT/Apache/BSD làm linh kiện** (IronCalc, parley/cosmic-text, vello, krilla, AccessKit, docx-rs, calamine…). **Loại ONLYOFFICE** vì giấy phép AGPL và điều khoản giữ logo.
4. **Writer khó nhất nên làm cuối.** Phần khó nằm ở dàn trang và phân trang giống Word.
5. **Tài sản quyết định là bộ tệp mẫu Việt Nam cùng khung so sánh tự động** với Word, Excel và bản HST hiện hành. Phải có trước khi chọn lõi.
6. **CHITUP 0.7.3** là phần mềm độc quyền. Bộ cài Windows 26,19 MB, cài xong chiếm khoảng 160 MB. Hãng nói chạy native và tự viết bộ tính. Chưa có kiểm chứng độc lập về độ tương thích; tỉ lệ 99,5 % là con số hãng tự công bố.
7. **Phải xử lý trước:**
   - kiểm thử bộ gõ tiếng Việt (Unikey, EVKey, OpenKey; kiểu Telex và VNI) — đây là điều kiện chặn;
   - ký số PDF bằng token Việt Nam phải tự làm;
   - hồ sơ clean-room và hồ sơ quyền tác giả cho mã HST.

## Hai bên khác nhau
| Điểm | Opus | Codex Astra | Nhận xét của S0 |
|---|---|---|---|
| Ứng dụng làm trước | PDF (6 tháng), sau đó Sheets | Sheets trước, PDF làm song song nếu cần ra sản phẩm sớm | Sheets kiểm chứng được bằng cách so từng ô và tận dụng được mảng động HST đã làm. PDF ra sản phẩm sớm nhưng chứng minh được ít. Đề xuất: **giai đoạn 0 đo Sheets**, PDF chạy song song như sản phẩm phụ |
| Giao diện | Native (egui) | Giao diện web trên lõi Rust/WASM (Tauri dùng WebView2) | Cần thử nghiệm IME tiếng Việt cho cả hai trước khi chọn. Tauri trên Windows bị cộng khoảng 127 MB nếu phải đóng gói WebView2 |
| Thư viện nhắc tới riêng | Bộ ArtCraft (WordCraft, GridCraft, DeckCraft, PdfCraft; Rust, Apache, alpha) | OpenOOXML / betteroffice (MIT/Apache) | Đưa cả hai vào phép thử giai đoạn 0, cùng IronCalc |
| Chi phí tới đủ 4 ứng dụng ở mức MVP | 120–250 người-tháng, 4–18 tỉ đồng, khoảng 2–3 năm | 300–600 người-tháng, 18–65 tỉ đồng, 5–10 năm nếu đội 5 người (tính cả bảo trì song song) | Codex dùng đơn giá cao hơn (60–108 triệu/người-tháng so với 35–70 triệu) và phạm vi rộng hơn. Lấy **dải của Codex làm dự phòng, của Opus làm mục tiêu**. Cả hai đều là ước đoán |
| Bước đầu tiên | Lập bộ mẫu và khung so sánh (quý tới) | Duyệt giai đoạn 0: 6–8 tuần, 0,36–1,08 tỉ đồng, 300 tệp mẫu, thử IronCalc và OpenOOXML | Hai bên trùng ý. Codex cụ thể hơn |

## Khuyến nghị của S0
1. **Duyệt riêng giai đoạn 0** (6–8 tuần), sau khi phát hành 1.0.3. Gồm:
   - bộ khoảng 300 tệp mẫu Việt Nam đã ẩn danh;
   - khung so sánh tự động với Excel/Word/HST;
   - thử IME tiếng Việt trên egui và Tauri;
   - chạy IronCalc, GridCraft và OpenOOXML trên bộ XLSX mẫu;
   - hồ sơ quyền tác giả cho 438 bản vá và các module HST.
2. **Điều kiện đi tiếp** sang Sheets thử nghiệm:
   - kết quả tiền và điểm đúng 100 % trên bộ mẫu;
   - 0 tệp bị hỏng khi sửa rồi lưu;
   - IME không mất ký tự;
   - giấy phép đúng mô hình Hason Tech chọn.
3. **Trong lúc đó**, mọi tính năng mới của 1.0.x tiếp tục viết thành module HST riêng (quy tắc móc nối mỏng), để mang được sang lõi mới.

## Câu hỏi cho chủ dự án
1. "Sở hữu 100 %" nghĩa là gì?
   - (a) được đóng mã và tự quyết lộ trình;
   - (b) tự viết toàn bộ phần lõi;
   - (c) mọi dòng mã phân phối đều của HST, kể cả thư viện.

   Lựa chọn (c) làm chi phí tăng mạnh.
2. Ngân sách và nhân sự dự kiến cho lõi mới: số người, có tuyển thêm không.
3. Có lấy được bộ tệp mẫu thật (đã ẩn danh) từ khách hàng, trường học hay cơ quan không.
4. Ứng dụng nào làm trước: Sheets (khuyến nghị) hay PDF.

## Quyết định của chủ dự án (18/11/2026 16:51)
- "Sở hữu 100 %" = **(a) đóng mã, tự quyết lộ trình**; được dùng thư viện MIT/Apache/BSD.
- **Làm HST PDF trước.**
- UI/UX (ribbon v3, quy tắc bố cục, banner, KeyTips) lấy theo chuẩn HST Office hiện tại và chuyển sang lõi mới.

## HST PDF hiện có: tận dụng được gì (S0 kiểm tra 18/11 16:55)
- Nằm trong `patches/libreoffice/hst-pdf-viewer.patch` (4.966 dòng):
  - khoảng 4.000 dòng C++ và .ui mới do HST viết, ở `xmlsecurity/source/hstpdf/` (cửa sổ xem, trang, in, ký) cùng `hstpdfviewer.ui`;
  - khoảng 600 dòng móc vào LibreOffice (tùy chọn, bộ nạp khung, menu, bộ cài).
- Không phải bản sửa từ Draw, nhưng **chạy hoàn toàn trên API LibreOffice**:
  - giao diện VCL/weld;
  - render qua lớp bọc PDFium của LibreOffice (`vcl::pdf`);
  - ký bằng `PDFSignatureHelper` và `svl::crypto` của LibreOffice;
  - in qua `vcl/print`.
- Tệp mới mang tiêu đề "part of the LibreOffice project / MPL-2.0".
- Ký số bằng USB token:
  - `hst-digital-signature.patch` sửa NSS/PKCS#11 trong LibreOffice;
  - 965 dòng Python `usb_token_*.py` của HST (AGPL-3.0-only).
- **Kết luận:**
  - Mã C++ không chuyển nguyên sang lõi Rust được. Lý do: phụ thuộc VCL, UNO và crypto của LibreOffice, đồng thời mang tiêu đề MPL.
  - **Tận dụng được:**
    - bộ tính năng và luồng UX đã được người dùng kiểm (xem, tìm, in, ký, dấu hiện);
    - bố cục `hstpdfviewer.ui` làm đặc tả giao diện;
    - logic phát hiện và cấu hình token VN trong Python (đổi giấy phép sang LicenseRef-HST-Proprietary nếu HST giữ toàn quyền tác giả);
    - bộ kiểm `check-pdf-viewer.py` / `pdf_samples.py` và các báo cáo lỗi cũ (chồng chữ ký, dấu đỏ thành xanh, token mất chứng thư);
    - PDFium (BSD/Apache), dùng trực tiếp từ Rust.
  - **Phải viết mới:** phần ký PAdES (gồm ký gia tăng), cầu PKCS#11/CNG/Keychain, render và in. Cách làm: clean-room, theo đặc tả ISO 32000 và ETSI EN 319 142, không nhìn mã MPL.

## Quyết định của chủ dự án (18/11/2026 17:35), về report-vba-addins-draw.md
1. VBA: tự viết trình thông dịch bằng Rust, làm Excel trước, Word sau, UserForm ở nấc 3. Trong thời gian chuyển tiếp, tệp có macro mở bằng HST Office bản LibreOffice.
2. Thu tệp macro thật (đã ẩn danh) từ cơ quan làm bộ nghiệm thu.
3. Hàm có sẵn `VND()`/`USD()` đưa vào **1.0.3**. Hai pha tiếp theo: nạp .xlam/.dotm, rồi XLL (UDF, Windows). Không làm COM/VSTO, Web Add-in, Power Query.
4. Gộp PDF và Draw thành "HST PDF" có chế độ Sửa (v1.1–1.2) và Vẽ (v2). Bỏ 3D, chữ nghệ thuật, điều khiển biểu mẫu và đa phương tiện.
5. Không đo cách người dùng dùng Draw và macro (không đo đạc sử dụng).
6. Kiểm kê các hàm Excel để xem hàm nào đưa được sang HST Sheets.

## Quyết định của chủ dự án (18/11/2026 17:50)
- Thứ tự ứng dụng trên lõi Rust: **PDF → Slides → Sheets → Writer**, ứng dụng nào chắc chắn mới ra ứng dụng đó.
- Hai ngôn ngữ giao diện chính là tiếng Việt (mặc định) và tiếng Anh.
- Chọn lọc và mang sang các tính năng HST đã làm từ beta1, ánh xạ theo feature-inventory.csv.
- Kế hoạch tổng do Codex GPT-6.2 Astra lập: plans/261118-1750-hst-office-rust-suite/.

## Quyết định của chủ dự án (18/11/2026 18:37), sau phản biện kế hoạch Rust
1. Giấy phép phụ thuộc: cho phép thêm **Unicode-3.0**, **OFL-1.1** (phông) và **MPL-2.0 khi dùng nguyên, không sửa**. Vẫn cấm GPL/LGPL/AGPL. Mã HST đóng hoàn toàn.
2. Bộ hiển thị PDF (PDFium hay hayro) chọn bằng phép thử ở giai đoạn 0.
3. **Làm mobile trước toàn bộ:** cả 4 ứng dụng có bản mobile (iOS/Android) trước, rồi mới tới desktop. Thứ tự ứng dụng vẫn là PDF → Slides → Sheets → Writer. S0 đã khuyên giữ desktop làm chính; chủ dự án quyết định mobile trước.
4. Cho phép tác giả gốc tách các module HST tự viết đang nằm trong tệp .patch ra thành tệp độc lập, gắn LicenseRef-HST-Proprietary, kèm quét bảo đảm không lẫn mã LibreOffice.

## Quyết định của chủ dự án (18/11/2026 18:43)
- Trên mobile **không gộp thành một bộ**. Mỗi ứng dụng là một app riêng trên App Store và Google Play: **HST PDF, HST Writer, HST Sheets, HST Slides**. Có thể ra từng app một.
- Desktop vẫn là một bộ như hiện nay.
