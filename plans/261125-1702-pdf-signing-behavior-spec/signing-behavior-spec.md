# Đặc tả hành vi: ký số trong HST PDF (HST Office 1.0.x, tag v1.0.4)

Ngày viết: 25/11/2026 (Asia/Saigon). Đối tượng đọc: nhóm viết mã HST PDF (Rust) phía sau cổng phòng sạch.

## 0. Quy ước

- Tài liệu chỉ mô tả **hành vi, luồng, dữ liệu và giao thức**. Không có mã, diff, tên hàm, tên lớp hay cấu trúc mã của LibreOffice hoặc của các patch HST. Khi cần, tài liệu nêu chuẩn công khai: ISO 32000-1/-2 (PDF), ETSI EN 319 142 (PAdES), RFC 5652 (CMS), RFC 5035 (ESS signingCertificateV2), RFC 3161 (TSA), PKCS#11, RFC 7512 (URI PKCS#11), tài liệu công khai của Microsoft (CNG/NCrypt, CryptoAPI) và p11-kit.
- Không có PIN, mật khẩu, khóa hay bí mật nào trong tài liệu. Tên công ty trên chứng thư thật được che.
- Mỗi mục có dòng **Nguồn**. Các nhãn bằng chứng:
  - **[ĐÃ KIỂM]**: có lần chạy thật được ghi trong báo cáo. Nền tảng và loại token ghi kèm.
  - **[SOFTHSM]**: chỉ kiểm bằng token ảo SoftHSM2 trên Linux.
  - **[TÀI LIỆU]**: chỉ có trong trợ giúp, mô tả patch hoặc kế hoạch; chưa thấy lần chạy.
  - **[CHƯA XÁC MINH]**: không có bằng chứng.
- "HST PDF" là trình xem PDF trong HST Office 1.0.x (cửa sổ riêng, vẽ trang bằng PDFium, nút **Ký số** màu xanh).
- Tên báo cáo viết tắt như sau. Tất cả nằm trong `plans/reports/` nếu không ghi khác.

| Viết tắt | Tệp |
|---|---|
| R-ARCH | `pdf-viewer-261104-architecture-decision.md` |
| R-USB | `digital-signature-261031-0700-usb-token.md` |
| R-SETUP | `codex-usb-token-setup.md` (và `codex-usb-token-review*.md`) |
| R-WINLIST | `debugger-261112-1808-windows-token-cert-list-empty.md` |
| R-WINPDF | `debugger-261112-2207-token-pdf-sign-fail.md` |
| R-HST4 | `tester-261112-1735-hst4-document-signing-real-token.md` |
| R-OVERLAP | `debugger-261113-1203-pdf-signature-overlap.md` |
| R-PERM | `researcher-261107-1757-pdf-signing-permissions.md` |
| R-S1 | `code-reviewer-261107-1245-s1-pdf.md` |
| R-INCR | `debugger-261118-1711-hst-pdf-incremental-signing-integrity.md` |
| R-INCOMPLETE | `code-reviewer-261118-2055-pdf-signature-incomplete.md` |
| H-USB | trợ giúp `extensions/hst-vietnamese-tools/help/ky-so-usb-token.html` (v1.0.4) |
| H-PDF | trợ giúp `extensions/hst-vietnamese-tools/help/lam-viec-voi-pdf.html` (v1.0.4) |
| P-DESC | phần mô tả (văn xuôi, đầu tệp) của các patch ký số ở v1.0.4. Chỉ đọc phần mô tả và chuỗi người dùng thấy. |
| P-STR | chuỗi giao diện tiếng Anh và bản dịch tiếng Việt trong các patch ở v1.0.4 |
| CAT | `data/hst/pkcs11-modules.json` (v1.0.4) |
| PLAN-SA | `plans/261118-1700-hst-pdf-standalone/` (`research-notes.md`, `phase-05-signing.md`) |

## 1. Phạm vi và các đường ký trong HST Office 1.0.x

| Đường ký | Mô tả | Thuộc phạm vi HST PDF mới? |
|---|---|---|
| A. HST PDF: **Ký số** trên PDF có sẵn | Đường chính của đặc tả này | Có |
| B. Writer/Sheets/Slides: **Xuất dạng PDF** có thẻ Chữ ký số | Hành vi gốc của LibreOffice: Vị trí, Thông tin liên hệ, Lý do, TSA | Không (HST PDF không xuất PDF). Chỉ dùng làm tham chiếu cho TSA. |
| C. Ký ODF/OOXML (XAdES) | Dùng chung kho chứng thư và token với A | Không. Chỉ tham chiếu cách lấy khóa trên Windows. |
| D. HST Draw: **Ký tệp PDF có sẵn** (lệnh cũ) | Cùng lõi ký với A, không có bảng ký của HST PDF | Không |

Nguồn: R-ARCH, H-USB mục 6–7, H-PDF mục 3.

## 2. Luồng ký trong HST PDF, từ lúc bấm Ký tới lúc lưu

### 2.1 Mở tệp

- Mọi đường mở PDF (Tệp tin ▸ Mở, nhấp đúp, Trang bắt đầu, Gần đây) đều vào HST PDF khi tùy chọn "Mở tệp PDF bằng HST PDF" đang bật (mặc định bật).
- Tệp mở chỉ để đọc. HST PDF giữ nguyên các byte đọc từ đĩa để ký. Nó **không** dùng bản do trình vẽ lưu lại.
- Tệp có mật khẩu mở thì hỏi mật khẩu lúc xem. Mật khẩu này được dùng lại khi ký.
- Ngay khi mở, HST PDF tự kiểm chữ ký có sẵn (mục 5). Thanh trạng thái hiện "Đang kiểm tra chữ ký số…", sau đó hiện kết quả.

Nguồn: R-ARCH, R-INCR mục 2 (đoạn "viewer truyền đúng byte đọc từ đĩa"), H-PDF mục 2–3, P-STR. Mức: [ĐÃ KIỂM] Linux; Windows (HST4/HST5) qua R-OVERLAP.

### 2.2 Nút Ký số và bảng "Ký số tài liệu"

1. Nút xanh **Ký số** nằm ở góc phải thanh công cụ. Chú thích: "Ký tệp PDF này bằng chứng thư số của bạn (USB Token)".
2. Bấm nút thì bảng **Ký số tài liệu** hiện bên phải. Bảng gồm, theo thứ tự:
   - Khối **Chứng thư**:
     - chưa chọn: "Chưa chọn chứng thư số", gợi ý "Cắm USB Token rồi chọn chứng thư số.", nút "Chọn chứng thư số…";
     - đã chọn: tên chứng thư, "hết hạn %1" hoặc "đã hết hạn %1", nút "Chọn chứng thư khác…".
   - Ô **Lý do ký**, có chữ mờ ví dụ "Đồng ý".
   - Ô chọn **Hiện hình chữ ký trên trang** (mặc định bật), kèm hướng dẫn: kéo khung trên trang để đặt chữ ký, hoặc ký không hiện hình.
   - Nhóm **ảnh**: ô "Chèn ảnh chữ ký/con dấu", nút "Ảnh chữ ký…" và "Ảnh con dấu…" có ảnh xem trước, danh sách bố cục, nút "Không dùng ảnh" (mục 2.6.4).
   - Nút **Ký và lưu bản sao…**.
3. Khi bảng mở và "Hiện hình chữ ký trên trang" đang bật, một khung đặt chỗ mặc định hiện trên trang: nền xanh mờ, viền nét đứt, chữ "Vị trí chữ ký số" ở giữa.

Nguồn: H-PDF mục 3, P-STR (nhãn `.ui` và chuỗi), R-OVERLAP. Mức: [ĐÃ KIỂM] Linux, Windows.

### 2.3 Chọn token và chứng thư

- **Chọn chứng thư số…** mở hộp thoại hệ thống "Lựa chọn chứng thư". Hộp thoại này dùng chung với ký văn bản. Cột "Cấp cho" ghi tên chủ thể; người dùng chọn một dòng.
- Danh sách chỉ có chứng thư **có khóa riêng**:
  - Windows: kho `CurrentUser\My` (mục 6.1);
  - Linux/macOS: kho chứng thư NSS mà HST Office dùng, gồm cả các token PKCS#11 đã đăng ký vào kho đó (mục 6.3–6.4). HST PDF Rust **không** dùng NSS (PLAN-SA phase 05); xem mục 8 cho cách dò module trực tiếp.
- Lập danh sách **không mở token và không hỏi PIN**. Trên Windows, chứng thư có khóa ở CSP được nhận chỉ dựa vào thuộc tính "nhà cung cấp khóa" của chứng thư (mục 6.1).
- HST PDF nhớ chứng thư đã ký lần trước bằng dấu vân tay SHA-1 (hex) trong hồ sơ người dùng và tự đề xuất nó ở lần sau. Người dùng bấm "Chọn chứng thư khác…" để đổi.
- Bảng hiện ngày hết hạn. **[CHƯA XÁC MINH]**: chứng thư đã hết hạn có bị chặn ký không, và danh sách có lọc theo EKU (ví dụ Document Signing) hay keyUsage không.

Nguồn: H-USB mục 5, 7; H-PDF mục 3; R-ARCH ("chứng thư dùng lần trước theo SHA-1"); R-WINLIST; P-DESC (`hst-windows-csp-token-keys`). Mức:
- Windows có token VNPT-CA thật: [ĐÃ KIỂM] liệt kê 2 chứng thư, không hỏi PIN (R-HST4);
- Linux: [SOFTHSM];
- macOS: [CHƯA XÁC MINH] với token thật.

### 2.4 Nhập PIN

| Nền tảng | Ai hỏi PIN | Hành vi |
|---|---|---|
| Windows | Hộp thoại **của driver/CSP nhà cung cấp** (ví dụ VNPT-CA) | HST không thấy PIN. Mỗi lần ký chỉ hỏi một lần. |
| Linux, macOS (HST Office 1.0.x) | Hộp thoại của HST: tiêu đề "Nhập mã PIN"; nội dung "Nhập mã PIN của thiết bị ký số (USB Token hoặc thẻ thông minh) “<tên token>”."; nhãn "Mã PIN:" | Ô PIN không hiện ký tự. PIN sai: "Mã PIN không đúng. Hãy nhập lại. Thiết bị có thể tự khóa nếu nhập sai nhiều lần." rồi hỏi lại. Bấm Hủy: không ký, tệp không đổi, không đóng chương trình. |

- Thông báo PIN phải nêu **tên thiết bị ký**. Không được nói "tệp … được bảo vệ bằng mật khẩu" (đây là lỗi của bản beta.2). Yêu cầu PIN được gọi theo dạng URI PKCS#11 RFC 7512 (`pkcs11:token=<tên>`).
- Thiết lập token (mục 6.3) **không bao giờ** hỏi PIN hay đăng nhập token.
- Yêu cầu cho bản mới (PLAN-SA phase 05, không phải hành vi 1.0.x):
  - không bao giờ tự thử lại PIN;
  - mỗi lần ký đăng nhập một lần, không lưu PIN;
  - khi token báo PIN sắp bị khóa (cờ PKCS#11 `CKF_USER_PIN_COUNT_LOW` / `CKF_USER_PIN_FINAL_TRY`), cảnh báo người dùng.

Nguồn: R-USB (bảng PIN), P-DESC (`hst-digital-signature`), P-STR, H-USB mục 2, 5, 9; R-WINPDF mục 4. Mức: Linux [SOFTHSM] (sai PIN rồi đúng PIN; hủy); Windows [ĐÃ KIỂM] với VNPT-CA (R-WINPDF, R-OVERLAP); macOS [CHƯA XÁC MINH].

### 2.5 Lý do và địa điểm

- **Lý do**: ô tự do, không bắt buộc. Giá trị được ghi vào trường Reason của từ điển chữ ký và in ở dòng "Lý do:" trong hình chữ ký (chỉ khi có lý do).
- **Địa điểm, thông tin liên hệ**: HST PDF **không có** các ô này. Chỉ đường B (Xuất PDF) có Vị trí và Thông tin liên hệ.
- Khi kiểm chữ ký, bảng chữ ký hiện "Lý do: %1" nếu tệp có.

Nguồn: nhãn `.ui` (P-STR), H-PDF mục 3, H-USB mục 6. Mức: [ĐÃ KIỂM] Linux.

### 2.6 Hình chữ ký hiển thị

#### 2.6.1 Đặt khung

- Kéo chuột trên trang để vẽ khung. Bấm một lần để đặt khung cỡ mặc định.
- Bỏ chọn "Hiện hình chữ ký trên trang" thì ký không hiện hình. Khi đó **không được còn khung nào** trên trang.
- Khung mặc định là 200 × 70 pt, ở góc dưới phải, cách mép phải 56 pt và cách mép dưới khoảng 90 pt (đo trên trang A4).
- Từ người ký thứ hai trở đi, khung mặc định được **đẩy lên** 80 pt (70 + 10) cho mỗi chữ ký đã có, để không đè lên chữ ký trước.
- Sau khi ký xong và mở lại bản đã ký, **không** đặt lại khung mặc định. Ô "Hiện hình" và chế độ đặt khung được tắt trước khi mở lại. Đây là lỗi đã sửa: trước đó khung đặt chỗ đè lên chữ ký vừa ký.
- **[CHƯA XÁC MINH]**: khung mặc định đặt trên trang đang xem hay trên trang cuối.

Nguồn: H-PDF mục 3, R-OVERLAP, P-DESC (`hst-pdf-signature-placement-after-sign`). Mức: [ĐÃ KIỂM] Linux và Windows HST5 (`check-pdf-signature-box.py` 6/6).

#### 2.6.2 Nội dung và kiểu chữ (mẫu B, theo NĐ 30/2020)

```
Ký bởi: <CN của chủ thể chứng thư>
Cơ quan: <O của chủ thể>          (chỉ khi có O và O khác CN)
Thời gian ký: dd/mm/yyyy hh:mm:ss +07:00   (độ lệch theo giờ máy)
Lý do: <lý do>                     (chỉ khi có)
```

- Chữ đen, nền trắng, viền xám đậm 0,5 pt, lề trong 6/3 pt. **Không** vẽ dấu tích hay chữ "hợp lệ", vì chỉ phần mềm kiểm chữ ký mới nói được điều đó.
- Phông có chân, nhúng tập con. Thứ tự chọn: Liberation Serif, rồi Noto Serif, Times New Roman, DejaVu Serif. Lấy phông đầu tiên đã cài và có **đủ mọi glyph** của chuỗi, để không bị thay phông ngầm. Nếu không phông nào đạt thì vẫn dùng Liberation Serif.
- Cỡ chữ bắt đầu 10 pt, giảm từng 0,5 pt tới tối thiểu 5 pt cho tới khi chữ (đã ngắt dòng) vừa khung.

Nguồn: R-OVERLAP, P-DESC (`hst-pdf-signature-appearance-layout`). Mức: [ĐÃ KIỂM] Linux (pdffonts thấy Liberation Serif nhúng; pdfsig Valid).

#### 2.6.3 Đặc điểm quan sát được của hình chữ ký (1.0.x), không bắt buộc giữ

- Trong tệp do 1.0.x ký, widget và XObject hình chữ ký phủ **cả trang** (Rect bằng kích thước trang), còn khung được vẽ ở đúng vị trí bên trong. Hệ quả là không xác định được vị trí khung của chữ ký trước, nên mới phải "xếp chồng 80 pt".
- **Khuyến nghị cho bản mới:** đặt Rect của widget đúng bằng khung chữ ký, để đọc lại được vị trí các chữ ký có sẵn.

Nguồn: R-OVERLAP (mục Evidence, Fix).

#### 2.6.4 Ảnh chữ ký và con dấu (tùy chọn)

- Mặc định tắt. Chọn một ảnh thì tự bật. "Không dùng ảnh" xóa cả hai ảnh và tắt tùy chọn.
- Ảnh nhận vào:
  - PNG (giữ nền trong suốt) hoặc JPEG;
  - tệp tối đa 5 MB;
  - mỗi cạnh tối đa 6000 điểm ảnh, đọc từ **header trước khi giải mã**.
- Thông báo lỗi ảnh:
  - "Tệp ảnh lớn hơn 5 MB. Hãy chọn ảnh nhỏ hơn."
  - "Ảnh quá lớn: tối đa 6000 × 6000 điểm ảnh. Hãy chọn ảnh nhỏ hơn."
  - "Không đọc được tệp này dưới dạng ảnh PNG hoặc JPEG."
- Bố cục:
  - "Ảnh bên trái, chữ bên phải" (mặc định): ảnh chiếm tối đa 45% bề rộng khung;
  - "Ảnh phía trên, chữ phía dưới": ảnh chiếm nửa trên.
  
  Ảnh giữ tỉ lệ. Chữ thu nhỏ vào phần còn lại.
- Có cả hai ảnh: con dấu in đè lên một phần ba bên trái của chữ ký; chữ ký vẽ bằng 60% chiều cao con dấu (NĐ 30/2020 Phụ lục I).
- Khung mặc định khi có ảnh: 240 × 90 pt (ảnh bên trái) hoặc 200 × 120 pt (ảnh phía trên). Khung người dùng tự vẽ giữ nguyên cỡ.
- Mỗi ảnh nhúng **một lần** (một image XObject; kênh alpha thành SMask), giảm còn 300 dpi theo cỡ vẽ.
- Chỉ lưu trong hồ sơ người dùng trên máy: bật/tắt ảnh, đường dẫn ảnh chữ ký, đường dẫn ảnh con dấu, bố cục. Ảnh chỉ đi vào PDF người dùng ký, không gửi đi đâu. Ảnh mất hoặc hỏng ở lần mở sau thì để trống ô tương ứng.

Nguồn: H-USB mục 7, R-OVERLAP, P-DESC (`hst-pdf-signature-image`), P-STR. Mức: [ĐÃ KIỂM] Linux, 6 trường hợp, chữ ký đều hợp lệ.

### 2.7 Ký và lưu bản sao

1. Bấm **Ký và lưu bản sao…**. Hộp thoại lưu có tiêu đề "Lưu bản đã ký", tên gợi ý `<tên-tệp>-da-ky.pdf`.
2. Nếu người dùng chọn đúng tệp đang mở: "Tệp PDF đã ký được lưu thành bản sao: hãy chọn tên tệp mới. Tệp gốc giữ nguyên." **Không bao giờ ghi đè tệp đang xem.** Ghi đè một tệp khác thì hỏi xác nhận.
3. Kiểm quyền và mã hóa (mục 2.9). Nếu không được phép thì dừng; tệp không đổi.
4. Ký (mục 3). Lúc này hỏi PIN (mục 2.4).
5. Thành công: "Đã ký và lưu thành %1". Bản đã ký **mở ngay** trong cửa sổ và tự kiểm. Thanh trạng thái ghi "Đã ký: 1 chữ ký số hợp lệ".
6. Thất bại: hiện thông báo theo loại lỗi (mục 9.1). Không để lại tệp hỏng.
7. **[CHƯA XÁC MINH]**: 1.0.x có xóa bản sao khi bước ký lỗi giữa chừng không. Kế hoạch mới yêu cầu tự kiểm bản vừa ký và xóa bản sao nếu kiểm không đạt (PLAN-SA phase 05, bước 7).

Nguồn: H-PDF mục 3, P-STR, R-ARCH. Mức: [ĐÃ KIỂM] Linux; Windows có token VNPT-CA thật (R-OVERLAP: tệp `writer-da-ky.pdf` hợp lệ).

### 2.8 Ký gia tăng và nhiều chữ ký

- Mỗi lần ký nối **một bản cập nhật gia tăng** (incremental update) vào cuối tệp, tức thêm đúng một `%%EOF`. Không viết lại byte nào của bản trước.
- Bất biến: `sha256(tệp_cũ) == sha256(tệp_mới[0..len(tệp_cũ)])`.
- Mọi chữ ký có trước, kể cả của công cụ khác (pyHanko) và trên tệp mã hóa, vẫn hợp lệ với pdfsig, pyHanko và digest tự tính.
- Số đối tượng mới bắt đầu sau **số lớn nhất** đang dùng và sau `/Size` của trailer. Không lấy theo số mục xref, vì xref stream thường có lỗ. Tên trường chữ ký mới không trùng tên đã có, kể cả tên nằm trong chuỗi bị mã hóa.
- Bảng xref mới cùng kiểu với tệp (bảng hoặc stream). Trailer giữ `/Encrypt` và `/ID`. Đối tượng trang, catalog hay AcroForm nằm trong object stream được chép ra thành mục không nén trong bản cập nhật.
- Đã kiểm hai chữ ký liên tiếp ở cả hai đường (API và giao diện HST PDF) trên: PDF thường, AES-128 có object stream, AES-256 (R6), PDF đã có chữ ký bên thứ ba.
- **[CHƯA XÁC MINH]**:
  - ký 3 lần trở lên bằng HST PDF (kế hoạch mới yêu cầu 6 lần liên tiếp đều hợp lệ trong Adobe, pdfsig, pyHanko);
  - kiểm bằng Adobe Reader;
  - chạy trên Windows.
- HST tạo chữ ký **phê duyệt** (approval). Không thấy bằng chứng HST tạo chữ ký chứng nhận (DocMDP).
- **[CHƯA XÁC MINH]**: HST có tôn trọng DocMDP P=1 (cấm mọi thay đổi) của chữ ký chứng nhận có sẵn không.

Nguồn: R-INCR, P-DESC (`hst-pdf-sign-encrypted`). Mức: [ĐÃ KIỂM] Linux (khóa mềm NSS).

### 2.9 PDF mã hóa và quyền

- Bộ xử lý bảo mật chuẩn (Standard security handler) R2–R6: RC4 40, RC4 128, AES-128 (V4/R4, kể cả object stream), AES-256 (R6).
- Khóa tệp tìm từ mật khẩu rỗng, mật khẩu người dùng hoặc mật khẩu chủ.
- Mọi chuỗi và stream trong phần cập nhật được mã hóa bằng khóa của tệp. Riêng `/Contents` của chữ ký **không** mã hóa (theo ISO 32000). Không giải mã rồi ghi lại bản cũ.
- Quyền theo ISO 32000-2 Bảng 22 (giống Acrobat):

| Trường hợp | Bit /P cần | Hành vi |
|---|---|---|
| Tạo trường chữ ký mới | bit 4 **và** bit 6 | Ký như tệp thường |
| Ký vào trường chữ ký trống có sẵn | bit 6 **hoặc** bit 9 | Ký vào trường trống, hình theo cỡ của trường |
| Không đủ bit | — | Từ chối: "Tệp của người gửi không cho phép ký số: thiết lập bảo mật của tệp cấm sửa đổi và thêm ô chữ ký. Tệp không bị thay đổi. Hãy xin người gửi bản cho phép ký, hoặc nhập mật khẩu quyền." Có nút **Nhập mật khẩu quyền**, cho thử tối đa 3 lần. |
| Mật khẩu quyền đúng | — | Ký với toàn quyền, **giữ nguyên** cách mã hóa gốc |
| Mật khẩu quyền sai | — | "Mật khẩu quyền không đúng nên chưa ký được tệp. Tệp không bị thay đổi." |
| Tệp cần mật khẩu mở nhưng chưa có | — | "Tệp PDF này cần mật khẩu mới ký được. Hãy mở lại tệp bằng mật khẩu rồi ký." |
| Cấu trúc hoặc kiểu mã hóa không cập nhật được | — | "HST PDF không thêm được chữ ký vào tệp này vì không cập nhật được cấu trúc bên trong hoặc kiểu mã hóa của tệp. Tệp không bị thay đổi." |

- **[CHƯA XÁC MINH]**: khi được phép tạo trường mới mà tệp đã có trường trống, 1.0.x ưu tiên trường nào.
- Đối chiếu ngoài: Acrobat, Foxit, Preview từ chối. pyHanko, PDFBox, poppler, qpdf không kiểm bit. iText đòi mật khẩu chủ cho mọi lần ghi.
- **[CHƯA XÁC MINH]**: hành vi của công cụ CA Việt Nam (VGCA, VNPT SmartCA, Viettel MySign, FPT-CA, BKAV) với PDF mã hóa.

Nguồn: P-DESC (`hst-pdf-sign-encrypted`), R-PERM, H-PDF mục 3, P-STR, R-INCR (tệp mẫu quyền `-1324` bị từ chối, tệp không đổi). Mức: [ĐÃ KIỂM] Linux (CppUnit và runtime `check-pdf-sign-encrypted.py`).

## 3. Định dạng chữ ký (PAdES)

| Thuộc tính | Giá trị ở 1.0.x | Bằng chứng |
|---|---|---|
| `/Filter` / `/SubFilter` | `Adobe.PPKLite` / `ETSI.CAdES.detached` | pdfsig trên tệp ký bằng token VNPT-CA thật (R-OVERLAP); R-USB. Giá trị `/Filter` [CHƯA XÁC MINH] trực tiếp. |
| Mức PAdES | **B-B** (HST PDF không gắn dấu thời gian, mục 4) | R-ARCH ("chưa gắn dấu thời gian TSA"); các patch viewer ở v1.0.4 không có TSA |
| Băm | SHA-256 | pdfsig (R-OVERLAP); DigestInfo SHA-256 (R-WINPDF) |
| Thuật toán khóa | RSA PKCS#1 v1.5 (RSA 2048 trên token VNPT-CA) | R-WINPDF. ECDSA: [CHƯA XÁC MINH] |
| CMS (RFC 5652) | SignedData tách rời (detached), một SignerInfo, kèm chứng thư người ký | R-WINPDF |
| Thuộc tính ký (signedAttrs) | contentType, messageDigest, signingCertificateV2 (RFC 5035) | P-DESC (`hst-windows-csp-token-keys`). Không có signing-time trong CMS: [CHƯA XÁC MINH] trên Linux/macOS. |
| Thời điểm ký | Trường `/M` của từ điển chữ ký (pdfsig đọc "2026-11-13 12:01:43 +07:00") | R-OVERLAP |
| Chỗ giữ `/Contents` | 25 000 byte (50 000 ký tự hex; lỗ ByteRange 50 002 byte) | R-INCR |
| `/ByteRange` | 2 dải, phủ toàn tệp trừ lỗ `/Contents` ("Total document signed") | R-OVERLAP |
| Chuỗi chứng thư | Chỉ chứng thư người ký. Trung gian/gốc: [CHƯA XÁC MINH] | — |
| LTV (DSS, OCSP/CRL nhúng) | Không có. [CHƯA XÁC MINH] là không có | — |
| Ngày trong PDF | Dạng `D:YYYYMMDDHHmmSS+07'00'`. Lỗi biết trước: múi giờ UTC thì ghi sai dạng `Z'` (không đúng ISO 32000-1 §7.9.4). Máy giờ Việt Nam không gặp. | R-USB |

Kế hoạch mới (không phải hành vi 1.0.x; PLAN-SA phase 05):
- mặc định `ETSI.CAdES.detached` B-B; B-T khi có cấu hình URL TSA;
- có thể chọn `adbe.pkcs7.detached` nếu công cụ nhà nước cần (câu hỏi mở);
- chỗ giữ 16 KB khi không có TSA, 32 KB khi có.

## 4. Dấu thời gian (TSA, RFC 3161)

- **HST PDF (đường A) không gắn dấu thời gian** ở mọi bản 1.0.x tới v1.0.4.
- Chỉ đường B (Xuất PDF có chữ ký) có TSA:
  - người dùng tự thêm URL ở Công cụ ▸ Tùy chọn ▸ HST Office ▸ Bảo mật ▸ TSAs, rồi chọn trong hộp thoại xuất;
  - máy cần Internet lúc ký;
  - HST **không đặt sẵn** URL TSA nào (không có trong cấu hình ở v1.0.4).
- TSA đã thử: `http://timestamp.digicert.com`, chỉ trong kiểm thử Linux với SoftHSM. pdfsig và pyHanko đều báo token TSA hợp lệ.
- TSA của CA Việt Nam (VNPT-CA, Viettel-CA, BKAV-CA…): **[CHƯA XÁC MINH]**. Không có URL hay lần thử nào.
- Windows: đường ký CSP vẫn đi qua bước lấy dấu thời gian như cũ. Lỗi được ghi theo bước "timestamp" hoặc "timestamp-decode" (mục 9.1). Chưa có lần chạy thật: [CHƯA XÁC MINH].
- Kế hoạch mới (PLAN-SA phase 05):
  - TSA qua HTTP POST, timeout 10 giây;
  - dấu thời gian lấy trên SignatureValue, gắn làm unsignedAttr (signature-time-stamp);
  - TSA không truy cập được thì ký B-B và báo rõ "chưa có dấu thời gian".

Nguồn: H-USB mục 6, 8; R-USB (bảng kết quả); R-ARCH (Giới hạn); `git grep` ở v1.0.4 (không có URL TSA trong cấu hình); P-DESC (`hst-windows-csp-token-keys`).

## 5. Kiểm tra chữ ký khi mở

### 5.1 Trạng thái

| Trạng thái | Thanh trạng thái | Bảng chữ ký |
|---|---|---|
| Không có chữ ký | "Chưa ký" | — |
| Tất cả hợp lệ | "Đã ký: %1 chữ ký số hợp lệ" | "hợp lệ" |
| Hợp lệ, có nội dung thêm sau khi ký (bản cập nhật hợp lệ) | — | "hợp lệ, tệp có thêm nội dung sau khi ký" |
| Chữ ký đúng nhưng chứng thư chưa xác thực được (máy chưa tin cậy chứng thư gốc) | "Đã ký, chưa xác thực được chứng thư số" | "chưa xác thực được chứng thư" |
| Không hợp lệ | "Chữ ký số không hợp lệ" hoặc "Chữ ký số không hợp lệ: <lý do>" khi mọi chữ ký sai cùng một lý do | "không hợp lệ" kèm lý do |

Mỗi chữ ký trong bảng có:
- "Ký số bởi: %1";
- "Ngày ký: %1";
- "Lý do: %1" nếu có;
- trạng thái.

### 5.2 Lý do không hợp lệ (phân loại)

| Loại | Điều kiện | Câu ngắn (thanh trạng thái) | Giải thích (bảng) |
|---|---|---|---|
| Hỏng | ByteRange sai dạng, quá 16 dải, SubFilter không hỗ trợ, hoặc CMS không đọc được | "dữ liệu chữ ký bị hỏng" | "Dữ liệu chữ ký bị hỏng hoặc không đọc được." |
| Bị viết lại | Byte giữa hai dải không còn là chuỗi hex `/Contents`, hoặc tệp kết thúc trước lỗ | "nội dung tệp đã thay đổi sau khi ký…" | "Nội dung tệp đã thay đổi sau khi ký. Hãy xin tệp gốc từ người gửi để kiểm tra." |
| Thiếu (tải dở) | Lỗ còn trong tệp nhưng tệp kết thúc trước cuối dữ liệu đã ký | "tệp ngắn hơn phần dữ liệu đã ký" | "Tệp kết thúc trước phần dữ liệu đã ký, ví dụ do tải về chưa hết. Hãy tải lại hoặc xin tệp gốc từ người gửi." |
| Sửa sau khi ký | Byte đã ký còn nguyên, nhưng bản cập nhật sau đổi trang theo cách chữ ký không cho phép | "tệp đã được sửa thêm sau khi ký" | "Sau khi ký, tệp đã được sửa thêm theo cách mà chữ ký không cho phép…" |
| Nội dung không khớp | Cấu trúc nguyên vẹn nhưng digest không khớp | "nội dung không khớp với chữ ký" | "Nội dung tệp không còn khớp với chữ ký: tệp đã bị sửa sau khi ký hoặc chữ ký bị hỏng." |

### 5.3 Quy tắc an toàn

- Phán quyết "hợp lệ" chỉ đến từ việc kiểm mật mã thành công. Giải thích lý do không bao giờ đổi phán quyết.
- Với chữ ký **không hợp lệ**:
  - tên và thời điểm lấy từ CMS chỉ là lời khai, hiển thị là "Ký bởi (chưa xác minh): %1" và "Thời điểm ký (chưa xác minh): %1";
  - không đọc được người ký thì ghi "Không rõ người ký".
- Chứng thư của chữ ký không hợp lệ **không** được kiểm chuỗi, và **không** kích hoạt truy cập mạng (AIA/OCSP), để tệp giả không làm máy gọi ra ngoài. Trạng thái chứng thư của nó giữ là không hợp lệ.
- ByteRange luôn bị giới hạn: tối đa 16 dải; tổng độ dài không vượt cỡ tệp; kiểm tràn số khi cộng. Dải vượt cuối tệp: chỉ đọc phần tệp có, đọc người ký để hiển thị, và kết quả **luôn** là "chưa xác minh", kể cả khi phần byte còn lại khớp CMS.
- Hộp thoại chữ ký số chung (ký văn bản) thêm "(chưa xác minh)" sau tên khi chữ ký hoặc chứng thư không hợp lệ. Trình xem chứng thư mở từ dòng đó báo "Chữ ký không hợp lệ hoặc chưa được xác minh. Thông tin bên dưới chỉ nói về chứng chỉ, không xác nhận chữ ký." và không tự kiểm chứng thư.
- Kiểm chuỗi chứng thư dùng kho tin cậy của hệ thống: Windows store trên Windows, kho NSS trên Linux/macOS. Chứng thư gốc VNPT-CA không có trong kho thì báo "chưa xác thực được chứng thư". Cách xử lý: cài chứng thư gốc theo hướng dẫn của nhà cung cấp.
- **[CHƯA XÁC MINH]**: kiểm thu hồi (OCSP/CRL) và kiểm ở thời điểm ký hay thời điểm hiện tại.

Nguồn: P-DESC (`hst-pdf-signature-reason`, `hst-pdf-signature-incomplete-signer`, `hst-signature-not-verified-label`), R-S1, R-INCOMPLETE, H-PDF mục 3, H-USB mục 9, P-STR. Mức: [ĐÃ KIỂM] Linux (CppUnit, `check-pdf-signature-reasons.py`, `check-signature-not-verified.py`).

## 6. Kho khóa theo hệ điều hành

### 6.1 Windows (10/11 64-bit): CNG và CryptoAPI CSP

**Thực tế token VNPT-CA (HST4, 12/11/2026):**
- Middleware VNPT-CA ("VNPT-CA Ace PKI Token CSP v1.0") chỉ có **CSP CryptoAPI cũ**: kiểu PROV_RSA_FULL, keySpec AT_KEYEXCHANGE. Không có CNG KSP, không có smart card minidriver.
- Công cụ nền của hãng (mục Run của HKLM, tên `SecureToken_VNPT_CA_ST3`, chương trình `vnpt-ca_ace_certd.exe`) ghi chứng thư của token vào `CurrentUser\My` của **mọi phiên đang đăng nhập**. Việc này mất **khoảng 2 phút** sau khi đăng nhập hoặc cắm token.
- Mỗi chứng thư có thuộc tính KEY_PROV_INFO trỏ tới CSP đó, kèm tên container.
- Đầu đọc hiện là "Microsoft Usbccid Smartcard Reader (WUDF)", USB vendor 096E.

**Hành vi bắt buộc** (HST Office từ 1.0.2; bản gốc chỉ dùng CNG nên danh sách chứng thư trống):

1. **Liệt kê:**
   - chứng thư được nhận là "có khóa riêng" khi CNG mở được khóa;
   - **hoặc** khi KEY_PROV_INFO ghi tên một CSP CryptoAPI đang cài trên máy (đối chiếu danh sách CSP của hệ thống);
   - trường hợp CSP chỉ đọc thuộc tính, **không mở token, không hỏi PIN**.
2. **Lấy khóa khi ký:** thử CNG (NCrypt) trước, rồi dùng handle CSP.
3. **Ký PDF bằng khóa CNG:** dùng bộ ký CMS của hệ thống như bình thường.
4. **Ký PDF bằng khóa CSP:** **không** giao cho bộ ký CMS của crypt32. Trên token VNPT-CA cách đó thất bại; nguyên nhân có khả năng nhất nhưng chưa quan sát trực tiếp. Thay vào đó:
   - tính messageDigest SHA-256 trên các dải ByteRange;
   - dựng signedAttrs (contentType, messageDigest, signingCertificateV2), mã hóa DER và băm SHA-256;
   - ký giá trị băm có sẵn bằng CSP: tạo đối tượng băm SHA-256 trên handle CSP, nạp giá trị băm, ký với keySpec của chứng thư;
   - **đảo thứ tự byte** của chữ ký (CryptoAPI trả little-endian, CMS cần big-endian);
   - dựng SignedData bằng DER đầy đủ, **có** digestAlgorithms (bộ dựng của crypt32 để trống trường này, khiến OpenSSL từ chối), rồi gắn SignerInfo.
5. **Ký ODF/OOXML bằng khóa CSP** (đường C, để tham chiếu): cũng ký giá trị băm có sẵn với RSA PKCS#1 v1.5 và đảo byte. Khi sao chép ngữ cảnh khóa thì giữ tham chiếu, nên **không hỏi PIN lần hai**.
6. **PIN** do hộp thoại của CSP hãng hỏi.
7. **Lỗi:** ghi lại bước hỏng và mã lỗi Windows (mục 9.1).
8. Kho NSS và đường dẫn chứng thư trong Tùy chọn **không có tác dụng** với việc ký trên Windows.
9. Nút "Thiết lập USB Token" trên Windows chỉ báo: "Không cần thiết lập NSS trên Windows. Cài driver của nhà cung cấp, cắm token rồi vào Tệp tin ▸ Chữ ký số." Nó không dò token hay driver.

**Kết quả đã kiểm:**
- [ĐÃ KIỂM] Danh sách: bản sửa liệt kê 2 chứng thư VNPT-CA; bản chưa sửa liệt kê 0. Cùng điều kiện, không có hộp PIN (R-HST4).
- [ĐÃ KIỂM] ODF: chữ ký XAdES rsa-sha256 do chủ dự án ký bằng token thật được LibreOffice và một bộ kiểm độc lập xác nhận hợp lệ (R-WINPDF).
- [ĐÃ KIỂM] PDF: tệp `writer-da-ky.pdf` (13/11/2026) do HST PDF ký bằng token VNPT-CA thật. pdfsig báo Valid, ETSI.CAdES.detached, SHA-256, "Total document signed". Chuỗi chứng thư "unknown" vì máy kiểm không có gốc VNPT-CA (R-OVERLAP).
- [ĐÃ KIỂM] Đường CSP dựng CMS: thử bằng khóa mềm trong CSP cũ của Microsoft; OpenSSL `cms -verify` chấp nhận, nội dung bị sửa thì thất bại (R-WINPDF).
- [CHƯA XÁC MINH]:
  - Adobe/Foxit có chấp nhận CMS dựng theo đường CSP không;
  - chứng thư cũ có còn trong My sau khi rút token không (nếu còn, chúng vẫn hiện trong danh sách và ký sẽ lỗi CSP);
  - token chạy bằng tài khoản người dùng thường (máy kiểm `kiemtra` thuộc nhóm Administrators).

**Khuyến nghị cho bản mới** (PLAN-SA phase 05, R-WINLIST):
- nút "Làm mới danh sách";
- gợi ý "chờ phần mềm token nạp chứng thư (1–2 phút)".

Nguồn: R-WINLIST, R-WINPDF, R-HST4, R-OVERLAP, P-DESC (`hst-windows-csp-token-keys`, `hst-pdf-sign-failure-detail`), `usbToken.windows` trong `locales/*.json`.

### 6.2 Windows 7

- HST Office 1.0.x chỉ công bố hỗ trợ **Windows 10/11 64-bit** (`docs/releases/v1.0.4.md`, bảng tải về).
- Ngày 10/11/2026 chủ dự án hỏi điều kiện hỗ trợ Windows 7. Có phân tích nhưng không ghi kết quả (`plans/261107-1049-hst-office-1-0-0/plan.md`).
- **[CHƯA XÁC MINH]**: chưa có lần chạy, báo cáo hay đánh giá nào về ký số trên Windows 7, CNG trên Windows 7 hay CSP VNPT-CA trên Windows 7.
- Ghi chú để quyết định sau (theo chuẩn công khai, chưa kiểm): CNG có từ Windows Vista, nên đường "CNG trước, CSP sau" về nguyên tắc áp dụng được. SHA-256 trên CSP cũ phụ thuộc CSP của hãng.

### 6.3 Linux

**Hành vi 1.0.x** (dùng kho NSS):
- Kho chứng thư được tìm theo thứ tự:
  1. đường dẫn người dùng chọn ở Công cụ ▸ Tùy chọn ▸ HST Office ▸ Bảo mật ▸ Chứng thư;
  2. hồ sơ Thunderbird, Firefox, SeaMonkey, kể cả bản cài Snap (mặc định của Ubuntu) và Flatpak;
  3. kho dùng chung `~/.pki/nssdb`;
  4. nếu không có, kho tạm.
- Biến môi trường `MOZILLA_CERTIFICATE_FOLDER`, nếu đặt, ghim cố định kho.
- Lệnh **HST ▸ Thiết lập USB Token** (cũng có ở Tệp tin ▸ Thông tin):
  - dò thư viện PKCS#11 đã cài (mục 8), không mở token, không hỏi PIN;
  - đăng ký thư viện vào kho NSS **chỉ bằng cách thêm**: không xóa, không đổi tên đăng ký cũ; chạy lại không tạo bản trùng;
  - báo kết quả (mục 9.2).
- HST không kèm và không tải driver.
- Nếu NSS đã khởi tạo trong phiên (ví dụ sau khi xuất PDF), phải khởi động lại HST Office mới nạp được module mới.
- Nếu không khóa được tệp module một cách an toàn, HST tạo kho riêng `~/.local/share/hst-office/nssdb`. Kho cũ giữ nguyên, các đăng ký module cũ được giữ trong kho mới.
- Lỗi đã sửa: xuất PDF trước rồi mới ký thì không thấy token. NSS bị khởi tạo không kèm kho; nay khởi tạo dùng chung kho với phần ký.

**Hành vi bắt buộc cho bản mới:** PLAN-SA chọn không dùng NSS. Chỉ giữ:
- dò module (mục 8);
- nạp trực tiếp module PKCS#11 (C_Initialize, C_GetSlotList có token, đọc chứng thư CKO_CERTIFICATE kèm khóa riêng CKO_PRIVATE_KEY cùng CKA_ID; C_Login khi ký; C_Sign với CKM_RSA_PKCS trên DigestInfo hoặc cơ chế tương đương).

Phần PKCS#11 cụ thể này là đề xuất theo chuẩn, [CHƯA XÁC MINH] với token thật.

**Kết quả đã kiểm:** [SOFTHSM]
- ký ODT/DOCX/ODS/XLSX/ODP/PPTX/PDF;
- PAdES, có và không có TSA;
- sai PIN, hủy PIN;
- thiết lập token với `modutil` và không có `modutil`;
- tệp module CRLF bị từ chối mà không sửa gì.

Token Việt Nam thật trên Linux: [CHƯA XÁC MINH].

Nguồn: R-USB, R-SETUP, H-USB mục 3–4, P-DESC (`hst-digital-signature`), PLAN-SA.

### 6.4 macOS

- Cũng dùng kho NSS. HST tự tạo và chọn kho riêng `~/Library/Application Support/HST Office/nssdb`. Khi cần thêm driver vào kho đã dùng, HST tạo `nssdb-2`, `nssdb-3`… Kho cũ giữ nguyên; mọi đăng ký module cũ được giữ trong kho mới.
- Không cần cài công cụ NSS qua Homebrew.
- VNPT-CA:
  - cài **VNPT-CA Token Manager** từ `https://vnpt-ca.vn/download-page`, chọn đúng bản Apple Silicon hoặc Intel;
  - HST ưu tiên thư viện VNPT (mục 7);
  - token VNPT Feitian **ePass2003Auto** không đọc được qua OpenSC, phải dùng thư viện VNPT.
- Kết quả:
  - [ĐÃ KIỂM ở mức gói cài]: gói VNPT-CA Token Manager 1.0.1 có thư viện PKCS#11 universal (arm64 + x86_64). Chỉ kiểm tĩnh, không chạy bộ cài;
  - ký thật trên macOS với token VNPT-CA: **[CHƯA XÁC MINH]**. Không có báo cáo nào.

Nguồn: H-USB mục 4, CAT, R-SETUP, `codex-usb-token-review.md`.

## 7. Nhận diện token VNPT-CA

| HĐH | Cách HST nhận | Tên/đường dẫn | Cách dò | Mức |
|---|---|---|---|---|
| Windows | Không dùng PKCS#11. Đọc chứng thư từ `CurrentUser\My` do công cụ VNPT ghi; khóa qua CSP "VNPT-CA Ace PKI Token CSP v1.0" | Thư viện PKCS#11 Windows của VNPT là `vnptca_p11_v8.dll` (chỉ nêu trong R-WINLIST như phương án B; đường dẫn cài [CHƯA XÁC MINH]) | Duyệt kho My; chứng thư có KEY_PROV_INFO ghi tên CSP đã cài | [ĐÃ KIỂM] HST4 |
| macOS | PKCS#11 | 1) `/usr/local/lib/libvnptca_p11_v8.dylib` (bước postinstall chép vào); 2) `/Applications/VNPT-CA Token Manager.app/Contents/Resources/libvnptca_p11_v8.dylib` | Kiểm hai đường dẫn theo thứ tự trên (CAT), ưu tiên trước OpenSC | Gói: [ĐÃ KIỂM tĩnh]; ký: [CHƯA XÁC MINH] |
| Linux | PKCS#11 | **Không có** tên thư viện Linux riêng của VNPT-CA đã kiểm (CAT để trống, cấm đoán tên) | Thử các thư viện của hãng token (Feitian `libcastle.so.1.0.0`, …) và đăng ký p11-kit (mục 8) | [CHƯA XÁC MINH] |

Nguồn dữ liệu: CAT (trường `source` ghi: "VNPT-CA Token Manager 1.0.1; owner inspected Apple Silicon/Intel packages, 2026-10-31"), R-SETUP, R-WINLIST, R-HST4.

## 8. Danh mục module PKCS#11 và thuật toán dò

### 8.1 Dữ liệu

`data/hst/pkcs11-modules.json`, schema_version 1, nghiên cứu ngày 31/10/2026. Các trường:
- `official_ca_domains`: tên miền chính thức của các CA;
- `driver_guidance`: câu hướng dẫn tiếng Việt;
- `modules[]`, mỗi mục gồm `vendor`, `label`, `platform` (`linux` hoặc `macos`), `paths[]` (đường dẫn tuyệt đối, có thể có ký tự đại diện glob) và `source` (nguồn của đường dẫn).

Danh mục có 20 mục cho 10 nhà cung cấp.

| Nhà cung cấp | Linux | macOS |
|---|---|---|
| VNPT-CA | (trống) | `libvnptca_p11_v8.dylib` (2 đường dẫn, mục 7) |
| Feitian ePass2003 | `libcastle.so.1.0.0` ở `/usr/lib`, `/usr/lib/x86_64-linux-gnu`, `/usr/local/lib` | `/usr/local/lib/libcastle*.dylib` |
| Thales SafeNet eToken | `libeTPkcs11.so` ở `/usr/lib`, `/usr/lib64`, `/usr/lib/x86_64-linux-gnu`, `/usr/local/lib` | `/usr/local/lib/libeTPkcs11.dylib` |
| Bit4id | `libbit4xpki.so` ở `/usr/lib/bit4id`, `/usr/share/bit4id`, `/usr/lib`, `/usr/local/lib` | `/System/Library/bit4id/libbit4xpki.dylib`, `/usr/local/lib/libbit4xpki.dylib` |
| OpenSC | `opensc-pkcs11.so` ở `/usr/lib/x86_64-linux-gnu[/pkcs11]`, `/usr/lib[/pkcs11]`, `/usr/lib64/pkcs11` | `/Library/OpenSC/lib/opensc-pkcs11.so`, `/opt/homebrew/lib/…`, `/usr/local/lib/…` |
| MISA-CA Token Manager V2 | (trống) | `/usr/local/lib/misaca_csp11_v2.dylib` |
| EasyCA | (trống) | `/usr/local/lib/easyca_csp11_v1.dylib` |
| Viettel-CA, BKAV-CA, FPT-CA | (trống) | (trống) |

Đường dẫn là **dữ liệu của bên thứ ba**. Nguồn từng mục nằm trong trường `source`:
- trang tải của VNPT-CA, MISA, EasyCA, Bit4id, OpenSC;
- bản đồ module của dự án PeculiarVentures webcrypto-local;
- hướng dẫn của CertDigital và DigiCert.

Một số thư mục Linux chỉ là vị trí thông thường, chưa kiểm bằng gói cài (`codex-usb-token-review.md`).

### 8.2 Thuật toán dò (Linux, macOS)

1. Lấy các mục của danh mục có `platform` trùng HĐH hiện tại. Mở rộng glob của từng đường dẫn.
2. **Chỉ Linux:** đọc thêm đăng ký p11-kit.
   - Chính sách `user-config` lấy từ `/etc/pkcs11/pkcs11.conf` (mặc định `merge`). Nếu chính sách khác `none`, tệp `pkcs11.conf` của người dùng có thể ghi đè nó.
   - Thư mục cấu hình người dùng là `$XDG_CONFIG_HOME/pkcs11` hoặc `~/.config/pkcs11`.
   - Giá trị khác `none`, `merge`, `only` thì báo lỗi "Chính sách p11-kit không hợp lệ; chưa thay đổi kho chứng thư." và dừng.
   - Thư mục `*.module` được đọc:
     - `only`: chỉ của người dùng;
     - `none`: `/usr/share/p11-kit/modules` và `/etc/pkcs11/modules`;
     - `merge`: cả ba.
     
     Tệp cùng tên ở thư mục sau ghi đè thư mục trước.
   - Trường `module` không tuyệt đối được tìm trong `/usr/lib/*/pkcs11/`, `/usr/lib/pkcs11/`, `/usr/lib64/pkcs11/`.
   - Loại module có `trust-policy: yes`. Loại module có `enable-in` mà không chứa chương trình của ứng dụng, hoặc có `disable-in` chứa nó. Bản 1.0.x so với `soffice` và `soffice.bin`; bản mới thay bằng tên tệp chạy của HST PDF.
   - Đường dẫn bị một đăng ký ghi đè loại bỏ thì cũng bị loại.
3. Chuẩn hóa mỗi đường dẫn về dạng thật (giải symlink). Bỏ trùng; giữ nhãn của lần gặp đầu, theo thứ tự danh mục, nên VNPT-CA đứng trước OpenSC trên macOS. Chỉ giữ tệp tồn tại và đọc được.
4. Không nạp, không mở token, không hỏi PIN trong bước dò.
5. Windows: không dò; hiện thông báo riêng (mục 6.1).

Nguồn: CAT, R-SETUP, mô tả hành vi rút từ `usb_token_detect.py` (mã HST thuần, Python, giấy phép HST), tài liệu p11-kit (`https://p11-glue.github.io/p11-glue/p11-kit/manual/pkcs11-conf.html`). Mức: [ĐÃ KIỂM] bằng unit test và runtime với thư viện SoftHSM giả tên Feitian; [CHƯA XÁC MINH] với driver hãng thật.

## 9. Lỗi thường gặp và cách đã xử lý

### 9.1 Khi ký PDF

| Hiện tượng / loại | Thông báo người dùng thấy (vi) | Nguyên nhân và cách xử lý | Nguồn |
|---|---|---|---|
| Không thấy token hoặc khóa (Windows: NTE_BAD_KEYSET, NTE_NOT_FOUND, SCARD_E_NO_SMARTCARD, thẻ bị rút…) | "Không ký được tệp PDF: không tìm thấy USB Token hoặc khóa bí mật của chứng thư số. Hãy cắm USB Token, chờ vài giây rồi thử lại." | Cắm lại token, chờ công cụ hãng nạp chứng thư | P-DESC, P-STR |
| Hủy nhập PIN (SCARD_W_CANCELLED_BY_USER, ERROR_CANCELLED) | "Đã hủy ký: chưa nhập mã PIN. Tệp PDF chưa được ký." | — | như trên |
| Sai PIN hoặc token bị khóa (SCARD_W_WRONG_CHV, SCARD_W_CHV_BLOCKED, ERROR_INVALID_PASSWORD) | "Không ký được tệp PDF: mã PIN không đúng hoặc USB Token đã bị khóa. Hãy nhập lại mã PIN; nếu USB Token đã bị khóa, hãy liên hệ nhà cung cấp chứng thư số." | Không thử lại nhiều lần | như trên |
| Lỗi khác | "Không ký được tệp PDF. Hãy kiểm tra USB Token đã cắm và mã PIN đúng, rồi thử lại." | — | như trên |
| Chi tiết (Windows) | Dòng phụ "Thông tin kỹ thuật: <bước> 0x<mã>". Bước, ví dụ: `acquire-key`, `sign-hash`, `add-signer`, `timestamp`, `timestamp-decode`. | Nhật ký `<hồ sơ>/user/hst-office/hst-office.log` thêm dòng `<UTC> ERROR pdf-sign: signing failed: <loại> at <bước> 0x<mã>`. **Không** ghi tên, đường dẫn hay PIN. Linux/macOS ở 1.0.x chỉ có thông báo chung, không ghi nhật ký. | R-WINPDF, P-DESC |
| Tệp không cho ký, sai mật khẩu quyền, cần mật khẩu, cấu trúc không cập nhật được | Xem bảng mục 2.9 | — | P-STR |
| Chọn trùng tệp đang mở khi lưu | "Tệp PDF đã ký được lưu thành bản sao: hãy chọn tên tệp mới. Tệp gốc giữ nguyên." | — | P-STR |

### 9.2 Khi thiết lập token và chọn chứng thư

| Hiện tượng | Nguyên nhân | Cách đã xử lý | Nguồn |
|---|---|---|---|
| Windows: danh sách chứng thư trống dù token đã cắm | Bản gốc chỉ nhận khóa CNG; token VNPT-CA chỉ có CSP | Liệt kê và ký qua CSP (mục 6.1), từ 1.0.2 | R-WINLIST, R-HST4 |
| Windows: danh sách trống ngay sau khi đăng nhập | Công cụ VNPT cần khoảng 2 phút để ghi chứng thư vào My | Chờ 1–2 phút; rút cắm lại; mở phần mềm quản lý token | R-WINLIST, H-USB mục 2 |
| Windows: ký PDF thất bại dù ký ODF được | Bộ ký CMS của hệ thống không chạy được với CSP của hãng (có khả năng nhất) | Tự dựng CMS và ký giá trị băm có sẵn (mục 6.1) | R-WINPDF |
| Linux/macOS: không thấy token sau khi xuất PDF trong cùng phiên | NSS đã khởi tạo không kèm kho | Sửa trong 1.0.0-beta.3 | R-USB |
| Linux/macOS: hộp PIN ghi "Tập tin “nssdb” được bảo vệ bằng mật khẩu" | Tên yêu cầu PIN bị hiểu như đường dẫn tệp | Đổi sang URI `pkcs11:token=<tên>` và hộp "Nhập mã PIN" | R-USB |
| Linux: không tìm thấy kho của Firefox Snap/Flatpak | Thiếu đường dẫn hồ sơ | Thêm Snap, Flatpak và `~/.pki/nssdb` | R-USB |
| Chưa tìm thấy thư viện | Chưa cài driver | "Chưa tìm thấy thư viện USB Token đã cài. HST Office không kèm trình điều khiển token." kèm `driver_guidance` | `locales/*.json` (`usbToken`), CAT |
| Tìm thấy nhưng không đăng ký được | Kho bị khóa, tệp module lạ (ví dụ CRLF), quyền | "Đã tìm thấy nhưng chưa đăng ký được: <nhãn> <đường dẫn>" và "Kiểm tra driver có phù hợp với hệ điều hành và kiến trúc máy không, rồi chạy lại thiết lập…" | như trên, R-SETUP |
| Cần khởi động lại | NSS đã nạp kho cũ | "Khởi động lại HST Office rồi vào Tệp tin ▸ Chữ ký số." | như trên |
| Ký hợp lệ nhưng "chưa xác thực được chứng thư" | Máy chưa tin cậy chứng thư gốc của CA | Cài chứng thư gốc theo nhà cung cấp | H-USB mục 9 |
| PDF ký bởi hệ thống khác báo "không hợp lệ" sau khi tải về | Tệp bị công cụ khác viết lại toàn bộ sau khi ký: gộp revision, đưa từ điển chữ ký vào object stream mã hóa, ByteRange vượt cuối tệp | Không phải lỗi HST. HST giải thích lý do "Bị viết lại" hoặc "Thiếu". Hãy xin tệp gốc. | R-INCR |
| Khung "Vị trí chữ ký số" đè lên chữ ký vừa ký | Mở lại bản đã ký lại đặt khung mặc định | Sửa ở 1.0.2 (mục 2.6.1) | R-OVERLAP |
| Chương trình đóng đột ngột khi ký có khung (bản build giữa chừng a96a417) | Lỗi định dạng thời gian ký | Đã sửa trước khi phát hành, có kiểm thử 6 ca | R-OVERLAP |

## 10. Kết quả kiểm bằng công cụ NEAC hoặc công cụ nhà nước

- **Không có kết quả nào.** Không báo cáo nào ghi lần kiểm chữ ký HST bằng công cụ của NEAC (Trung tâm Chứng thực điện tử quốc gia) hay Ban Cơ yếu Chính phủ.
- Mục duy nhất nhắc NEAC là một đường dẫn tham khảo trong R-WINLIST, tới trang hướng dẫn cài chữ ký số Viettel-CA trên `neac.gov.vn`. Đó không phải kết quả kiểm.
- PLAN-SA (`research-notes.md`, câu hỏi 3) còn hỏi chủ dự án: dùng công cụ kiểm nào của nhà nước để nghiệm thu, kèm tên và đường dẫn chính xác.
- Các công cụ đã dùng để kiểm: pdfsig (poppler 24.02), pyHanko 0.38.1, OpenSSL `cms -verify`, bộ kiểm độc lập tự viết, và bộ kiểm của chính HST Office.
- **[CHƯA XÁC MINH]**: chữ ký PAdES của HST có được công cụ NEAC hay công cụ nhà nước chấp nhận không, và cần `ETSI.CAdES.detached` hay `adbe.pkcs7.detached`.

## 11. Viettel-CA và BKAV-CA: những gì đã thử

| Việc | Viettel-CA | BKAV-CA | Nguồn |
|---|---|---|---|
| Tìm tên thư viện PKCS#11 Linux/macOS | Trang chính thức `https://viettel-ca.vn/tai-ve/viettel-ca-download` có Token Manager V6 cho macOS qua một tệp nén bên ngoài. **Không** xác định được tên thư viện. Danh mục để trống, cấm đoán tên. | Trang `https://bkavca.vn/tai-ve` chỉ có bản Windows. Không có tên thư viện Linux/macOS. Danh mục để trống. | CAT, R-SETUP |
| Windows | Chưa thử. Giả thuyết: nếu middleware chỉ có CSP thì đường CSP (mục 6.1) dùng được; nếu có KSP hoặc minidriver thì đi đường CNG sẵn có. Loại middleware hiện tại của từng hãng [CHƯA XÁC MINH]. Đề xuất kiểm bằng `certutil -csplist` trên máy có token. | Như Viettel | R-WINLIST (giả thuyết 3, câu hỏi mở 3) |
| Token thật | Không có lần thử | Không có lần thử | — |
| Hành vi công cụ của hãng với PDF mã hóa | Viettel MySign: không tìm được tài liệu | BKAV: không tìm được tài liệu | R-PERM |
| Kiểu hình chữ ký của công cụ CA | Công cụ CA (ví dụ Viettel MySign, plugin VGCA) cho chọn ảnh + thông tin, chỉ ảnh, hoặc chỉ thông tin; trường gồm Ký bởi, email, Cơ quan, Chức vụ, Thời gian ký. Đây là kết quả nghiên cứu web, không phải thử nghiệm. | — | R-OVERLAP (Research summary) |

FPT-CA, MISA, EasyCA:
- chỉ có đường dẫn macOS của MISA và EasyCA, kiểm từ tài liệu hoặc gói cài;
- chưa thử token thật nào.

## 12. Giới hạn đã biết (ở v1.0.4)

1. HST PDF **không có TSA**, chỉ ký PAdES B-B. Không có LTV (DSS, OCSP/CRL nhúng).
2. HST PDF không có ô Địa điểm và Thông tin liên hệ.
3. Chỉ RSA được kiểm. ECDSA [CHƯA XÁC MINH].
4. Token thật chỉ kiểm với **VNPT-CA trên Windows** (HST4). Linux chỉ SoftHSM. macOS chưa ký thật. Viettel, BKAV, FPT, MISA, EasyCA chưa thử.
5. Windows: danh sách có thể còn chứng thư cũ sau khi rút token, và chỉ biết sau khi bấm ký [CHƯA XÁC MINH]. Phải chờ công cụ hãng nạp chứng thư, khoảng 2 phút.
6. Windows: chưa kiểm CMS đường CSP bằng Adobe/Foxit. Lỗi ký ODF/OOXML không được ghi nhật ký.
7. Linux/macOS 1.0.x phụ thuộc kho NSS. Đăng ký module mới có thể cần khởi động lại. Chứng thư nhập riêng vào kho cũ không được chép sang kho riêng mới.
8. Chưa kiểm với công cụ NEAC hay công cụ nhà nước (mục 10).
9. Khi chưa có quyền, chỉ ký được tệp mã hóa bằng chuẩn Standard security handler. Handler khác (chứng thư/public-key) [CHƯA XÁC MINH], có khả năng bị từ chối với thông báo "không cập nhật được cấu trúc…".
10. Widget hình chữ ký phủ cả trang (mục 2.6.3), nên khung người ký sau chỉ được xếp chồng theo số chữ ký, không theo vị trí thật.
11. Ngày PDF sai dạng khi múi giờ máy là UTC (mục 3).
12. Hộp thoại chọn chứng thư là hộp thoại chung của bộ ký văn bản, không lọc theo EKU [CHƯA XÁC MINH]. Không có nút "Làm mới danh sách".
13. Chỉ hỗ trợ Windows 10/11 64-bit. Windows 7 chưa đánh giá.
14. Chưa có kiểm thử tự động cho đường CSP trên CI Windows. CI chỉ có SoftHSM trên Linux.

## 13. Tiêu chí chấp nhận gợi ý cho bản mới (rút từ hành vi 1.0.x và PLAN-SA phase 05)

1. Ký và lưu bản sao. Tệp gốc giữ nguyên sha256. Bản sao có tiền tố byte bằng tệp cũ.
2. Ứng dụng báo "1 chữ ký số hợp lệ". pdfsig và pyHanko kiểm độc lập đều hợp lệ. Mở lại vẫn hợp lệ.
3. Hình chữ ký vẽ được: độ sáng trung bình vùng khung < 0,97. Phông nhúng. Không tràn khung với tên và lý do dài.
4. Ký nhiều lần liên tiếp: mọi chữ ký trước vẫn hợp lệ, kể cả trên AES-128 có object stream, AES-256, RC4, và tệp có chữ ký bên thứ ba.
5. Ma trận quyền bit 4, 6, 9, mật khẩu chủ đúng và sai, đúng như bảng mục 2.9.
6. Kiểm chữ ký: 5 loại lý do ở mục 5.2. Chữ ký sai không gọi mạng, người ký mang nhãn "(chưa xác minh)". ByteRange vượt cuối tệp không bao giờ được báo hợp lệ.
7. Windows có token chỉ CSP: liệt kê không hỏi PIN, ký hợp lệ, phân biệt 4 loại lỗi.
8. Dò module: danh mục và p11-kit đúng thuật toán mục 8.2. Không mở token khi dò.
9. Token thật của mọi CA có sẵn (chủ dự án thao tác, PIN chỉ do chủ dự án gõ): Adobe và công cụ nhà nước công nhận.

## 14. Tổng hợp các điểm chưa xác minh

| # | Điểm | Mục |
|---|---|---|
| 1 | Ký PDF bằng token thật trên macOS (VNPT-CA hoặc khác) | 6.4, 7 |
| 2 | Token Việt Nam thật trên Linux; tên thư viện PKCS#11 Linux của VNPT-CA | 6.3, 7 |
| 3 | Đường dẫn cài `vnptca_p11_v8.dll` trên Windows | 7 |
| 4 | Viettel-CA, BKAV-CA, FPT-CA: tên thư viện, loại middleware Windows, lần thử token thật | 11 |
| 5 | Kiểm bằng công cụ NEAC hoặc Ban Cơ yếu; SubFilter mà công cụ nhà nước cần | 10 |
| 6 | TSA của CA Việt Nam; TSA trên Windows đường CSP | 4 |
| 7 | Windows 7 (mọi khía cạnh) | 6.2 |
| 8 | Adobe/Foxit với CMS đường CSP; chứng thư cũ còn sau khi rút token | 6.1 |
| 9 | Chặn chứng thư hết hạn và lọc EKU khi chọn chứng thư | 2.3 |
| 10 | Có xóa bản sao khi ký lỗi giữa chừng không | 2.7 |
| 11 | Khung mặc định đặt ở trang nào; ưu tiên trường trống hay trường mới | 2.6.1, 2.9 |
| 12 | Ký 3 lần trở lên, kiểm bằng Adobe, ký gia tăng trên Windows | 2.8 |
| 13 | DocMDP của chữ ký chứng nhận có sẵn | 2.8 |
| 14 | ECDSA; signing-time trong CMS trên Linux/macOS; `/Filter`; chuỗi chứng thư nhúng | 3 |
| 15 | Kiểm thu hồi (OCSP/CRL) và thời điểm kiểm | 5.3 |
| 16 | Hành vi của công cụ CA Việt Nam với PDF mã hóa | 2.9, 11 |

## 15. Chi tiết cho người viết Rust

Phần này gom đủ dữ liệu để viết lại mà không cần đọc mã C++. Có hai loại nội dung:
- **[1.0.x]**: hành vi đã có ở v1.0.4, mức bằng chứng như các mục trên;
- **[ĐỀ XUẤT]**: suy từ chuẩn công khai cho bản Rust (không dùng NSS). Chưa chạy với token thật.

### 15.1 Cấu trúc dữ liệu

```text
ModuleCatalog            // = data/hst/pkcs11-modules.json, dùng lại nguyên
  schema_version: u32 (=1)
  researched_on: date
  official_ca_domains: [string]
  driver_guidance: [string (vi)]
  modules: [ModuleEntry]
ModuleEntry
  vendor: string, label: string
  platform: "linux" | "macos"        // Windows không dùng danh mục ở 1.0.x
  paths: [abs path | glob]           // có thể rỗng (chưa có tên đã kiểm)
  source: string                     // nguồn bên thứ ba, giữ để truy vết
DetectedModule { vendor, label, path (đã chuẩn hóa), origin: catalog | p11-kit }

CertificateInfo                      // một dòng trong hộp chọn chứng thư
  der: bytes
  sha1_thumbprint_hex: string        // khóa nhớ "chứng thư dùng lần trước"
  subject_cn, subject_o, issuer_cn: string
  not_before, not_after: datetime
  key_ref: KeyRef
KeyRef = Pkcs11 { module_path, slot_id, token_label, ckaid: bytes }
       | WinCng { cert_context }     // NCrypt mở được khóa
       | WinCsp { provider_name, prov_type, container, key_spec }  // từ KEY_PROV_INFO

SignRequest
  input_bytes: bytes                 // đúng byte trên đĩa
  open_password: option<secret>      // không log, không lưu
  owner_password: option<secret>     // "mật khẩu quyền", tối đa 3 lần
  cert: CertificateInfo
  reason: option<string>
  appearance: option<Appearance>     // None = ký không hiện hình
  target_path: path                  // khác tệp đang mở
Appearance
  page_index: u32, rect_pt: (x, y, w, h)   // mặc định 200×70, 240×90, 200×120 (mục 2.6)
  signature_image: option<path>, seal_image: option<path>
  images_above: bool                 // false = ảnh bên trái
SignOutcome = Saved(path) | NotPermitted | WrongOwnerPassword | NeedsOpenPassword
            | Unsupported | Failed { kind: KeyNotFound|Cancelled|WrongPin|Other, step: string, code: u32 }

SignatureReport (mỗi chữ ký khi kiểm)
  status: Valid | ValidPartial | Untrusted | Invalid(reason)
  reason: Broken | Rewritten | Incomplete | ModifiedAfterSigning | ContentChanged
  signer_cn, signing_time, reason_text: string   // "chưa xác minh" nếu Invalid
UserSettings (hồ sơ người dùng)
  open_pdf_in_viewer: bool = true
  last_certificate_sha1: string = ""
  use_images: bool = false, signature_image_url, seal_image_url: string = ""
  images_above: bool = false
```

Các giá trị mặc định của UserSettings khớp lược đồ cấu hình của HST PDF ở 1.0.x [1.0.x].

### 15.2 Thứ tự lời gọi PKCS#11 [ĐỀ XUẤT; 1.0.x đi qua NSS]

Liệt kê (không đăng nhập):
1. Nạp thư viện từ `DetectedModule.path`, lấy `C_GetFunctionList`.
2. `C_Initialize`, truyền `CKF_OS_LOCKING_OK`. Chấp nhận `CKR_CRYPTOKI_ALREADY_INITIALIZED`.
3. `C_GetSlotList(tokenPresent=TRUE)`, rồi `C_GetTokenInfo` để lấy nhãn token (dùng cho câu hỏi PIN).
4. `C_OpenSession(CKF_SERIAL_SESSION)`, chỉ đọc.
5. Tìm chứng thư: `C_FindObjectsInit({CKA_CLASS=CKO_CERTIFICATE, CKA_CERTIFICATE_TYPE=CKC_X_509})` → `C_FindObjects` → `C_FindObjectsFinal`. Lấy `CKA_VALUE`, `CKA_ID`, `CKA_LABEL`.
6. Chỉ giữ chứng thư có khóa riêng cùng `CKA_ID`. Nhiều token chỉ cho thấy khóa riêng sau khi đăng nhập. Khi đó đánh dấu "có thể có khóa" và xác nhận lúc ký. Đây là chỗ khác 1.0.x, [CHƯA XÁC MINH] với token VNPT.
7. `C_CloseSession`. Không gọi `C_Login` trong bước này.

Ký (mỗi lần ký):
1. `C_OpenSession(CKF_SERIAL_SESSION | CKF_RW_SESSION)`.
2. Nếu token có `CKF_PROTECTED_AUTHENTICATION_PATH`: `C_Login(CKU_USER, NULL)`, PIN gõ trên thiết bị. Nếu không: hỏi PIN bằng hộp thoại HST ("Nhập mã PIN", nêu tên token), rồi `C_Login(CKU_USER, pin)`.
3. Xử lý kết quả đăng nhập:
   - `CKR_PIN_INCORRECT`: báo sai PIN và hỏi lại theo ý người dùng; **không** tự thử lại;
   - `CKR_PIN_LOCKED`: báo token bị khóa;
   - người dùng bấm Hủy: Cancelled.
   - Đọc `C_GetTokenInfo` để cảnh báo `CKF_USER_PIN_COUNT_LOW` / `CKF_USER_PIN_FINAL_TRY`.
4. `C_FindObjects` khóa riêng: `CKA_CLASS=CKO_PRIVATE_KEY`, `CKA_ID` bằng của chứng thư.
5. `C_SignInit(CKM_RSA_PKCS)` → `C_Sign(DigestInfo SHA-256 của signedAttrs DER)`. Chữ ký trả về dạng big-endian, dùng ngay. Nếu khóa là EC thì dùng `CKM_ECDSA` trên giá trị băm, rồi đổi r‖s sang DER [CHƯA XÁC MINH].
6. `C_Logout`, `C_CloseSession`. Không giữ PIN.
7. Mọi lời gọi thư viện hãng chạy trong luồng riêng, có giới hạn thời gian (PLAN-SA phase 05, rủi ro "thư viện treo").
8. `C_Finalize` khi thoát ứng dụng.

### 15.3 Thứ tự lời gọi Windows (CNG trước, CSP sau)

Đây là API công khai của Microsoft. [1.0.x], đã kiểm với VNPT-CA trên HST4.

Liệt kê:
1. `CertOpenStore` cho `CurrentUser\My`, rồi `CertEnumCertificatesInStore`.
2. Với mỗi chứng thư:
   - thử lấy khóa riêng bằng CNG ở chế độ chỉ so khớp, không hiện giao diện: `CryptAcquireCertificatePrivateKey` với cờ COMPARE, ONLY_NCRYPT, SILENT;
   - nếu không được: đọc thuộc tính `CERT_KEY_PROV_INFO_PROP_ID`; nếu tên provider có trong danh sách CSP đã cài (`CryptEnumProviders`) thì nhận chứng thư;
   - **không** mở khóa CSP khi liệt kê.

Ký:
1. `CryptAcquireCertificatePrivateKey`, cờ CACHE và PREFER_NCRYPT.
2. Kết quả là handle NCrypt (keySpec = `CERT_NCRYPT_KEY_SPEC`): ký giá trị băm bằng `NCryptSignHash` với padding PKCS#1 (`BCRYPT_PAD_PKCS1`, thuật toán SHA-256). 1.0.x đi qua bộ ký CMS của hệ thống; bản Rust có thể tự dựng CMS như với CSP.
3. Kết quả là handle CSP (`AT_KEYEXCHANGE` hoặc `AT_SIGNATURE`):
   1. `CryptCreateHash(hProv, CALG_SHA_256)`;
   2. `CryptSetHashParam(HP_HASHVAL, <SHA-256 của signedAttrs DER>)`;
   3. `CryptSignHash(keySpec)`. PIN do CSP hãng hỏi tại đây;
   4. **đảo byte** kết quả;
   5. `CryptDestroyHash`, giải phóng handle.
4. Phân loại lỗi theo mã Windows (mục 9.1). Ghi `<bước> 0x<mã>`.

Tên bước dùng trong thông báo và nhật ký: `acquire-key`, `sign-hash`, `add-signer`, `timestamp`, `timestamp-decode` [1.0.x].

### 15.4 Định dạng chữ ký chi tiết

Từ điển chữ ký: `/Type /Sig`, `/Filter /Adobe.PPKLite`, `/SubFilter /ETSI.CAdES.detached`, `/ByteRange [0 a b c]`, `/Contents <hex…>`, `/M (D:…+07'00')`, `/Reason` nếu có.
- `/Name`, `/Location`, `/ContactInfo`: HST PDF không ghi.
- `/Filter`: [CHƯA XÁC MINH] trực tiếp.

Trường và widget:
- trường `/FT /Sig`, tên không trùng (dạng `SignatureN`);
- widget `/Subtype /Widget`, cờ `/F 132` (Print + Locked) [CHƯA XÁC MINH], `/P` trỏ trang, `/AP /N` là XObject hình chữ ký;
- AcroForm: `/SigFlags 3` [ĐỀ XUẤT theo PLAN-SA].

Chỗ chừa và ByteRange:
- `/Contents` chừa 25 000 byte (50 000 chữ số hex, kèm `<>` là 50 002 byte). [1.0.x]
- CMS DER được viết hex, đệm `0` cho đủ chỗ. Thiếu chỗ thì báo lỗi, không cắt ngắn.
- ByteRange = `[0, vị trí '<', vị trí sau '>', phần còn lại tới hết tệp]`.

CMS SignedData (RFC 5652):
- version 1;
- digestAlgorithms = {sha-256} (**bắt buộc có**, mục 6.1);
- encapContentInfo: id-data, **không** có nội dung (detached);
- certificates: chứng thư người ký;
- một SignerInfo:
  - sid là issuerAndSerialNumber;
  - digestAlgorithm sha-256;
  - signatureAlgorithm rsaEncryption;
  - signature: RSA PKCS#1 v1.5 trên DER của signedAttrs (dạng SET OF).

| Thuộc tính | Loại | Nội dung |
|---|---|---|
| contentType (1.2.840.113549.1.9.3) | signed | id-data |
| messageDigest (1.2.840.113549.1.9.4) | signed | SHA-256 của các dải ByteRange nối lại |
| signingCertificateV2 (1.2.840.113549.1.9.16.2.47, RFC 5035) | signed | ESSCertIDv2: SHA-256 của chứng thư (theo RFC 5035, hashAlgorithm mặc định SHA-256 thì bỏ qua), kèm issuerSerial |
| signing-time | — | **Không** dùng (PAdES quy định thời điểm ở `/M`) [1.0.x trên Windows; Linux/macOS CHƯA XÁC MINH] |
| signature-time-stamp (1.2.840.113549.1.9.16.2.14) | unsigned | Chỉ khi có TSA: TimeStampToken RFC 3161 trên giá trị `signature` |

Cập nhật gia tăng: xem mục 2.8 và 2.9 (số đối tượng, xref cùng kiểu, mã hóa lại bằng khóa tệp, `/Contents` không mã hóa, giữ `/Encrypt` và `/ID`).

### 15.5 Dựng hình chữ ký

Mục 2.6 là nguồn chính. Tóm tắt thuật toán bố cục:
1. Khung = rect người dùng vẽ, hoặc rect mặc định theo ảnh: 200×70, 240×90 hoặc 200×120 pt. Gốc mặc định cách mép phải 56 pt, cách mép dưới 90 pt, đẩy lên 80 pt cho mỗi chữ ký đã có.
2. Nền trắng, viền 0,5 pt xám đậm. Vùng nội dung = khung trừ lề 6 pt (ngang) và 3 pt (dọc).
3. Nếu có ảnh:
   - bên trái: vùng ảnh ≤ 45% bề rộng;
   - phía trên: nửa trên.
   
   Trong vùng ảnh, ảnh giữ tỉ lệ. Có cả hai ảnh thì con dấu đè 1/3 trái của chữ ký, chữ ký cao 60% con dấu. Ảnh giảm còn 300 dpi theo cỡ vẽ; alpha thành SMask; mỗi ảnh một XObject.
4. Chữ: các dòng "Ký bởi: CN" / "Cơ quan: O" (khi O khác CN) / "Thời gian ký: dd/mm/yyyy hh:mm:ss ±hh:mm" / "Lý do: …" (khi có), ngắt dòng theo từ, căn trái, màu đen.
5. Phông: phông có chân đầu tiên trong danh sách (Liberation Serif, Noto Serif, Times New Roman, DejaVu Serif) có đủ glyph. Nhúng tập con. Cỡ 10 pt, giảm 0,5 pt tới 5 pt cho tới khi vừa.
6. Không vẽ dấu tích hay chữ "hợp lệ".
7. Kiểm ảnh trước khi dùng: ≤ 5 MB; kích thước đọc từ header ≤ 6000 px mỗi cạnh; chỉ PNG hoặc JPEG.

Tài nguyên: **không có** tệp mẫu hình chữ ký dạng dữ liệu ở 1.0.x. Bố cục nằm trong mã, nay được mô tả ở trên. Phông Liberation Serif dùng giấy phép SIL OFL 1.1, lấy từ nguồn gốc của phông, không lấy từ LO.

### 15.6 TSA

- [1.0.x] HST PDF: không có TSA. Đường xuất PDF: URL người dùng tự thêm, không có URL mặc định. Đã thử `http://timestamp.digicert.com`.
- [ĐỀ XUẤT] Gọi TSA:
  1. Dựng `TimeStampReq` (RFC 3161): version 1; messageImprint = SHA-256 của giá trị `signature` trong SignerInfo; nonce ngẫu nhiên 64 bit; `certReq = TRUE`.
  2. Gửi `HTTP POST` với `Content-Type: application/timestamp-query`, nhận `application/timestamp-reply`, timeout 10 giây.
  3. Kiểm `PKIStatus` là granted (0) hoặc grantedWithMods (1). Kiểm messageImprint và nonce khớp.
  4. Gắn `timeStampToken` vào unsignedAttrs.
  5. Nới chỗ chừa `/Contents` (PLAN-SA đề xuất 32 KB).
- Xử lý lỗi:
  - mạng, HTTP hoặc trạng thái từ chối: ký B-B, báo rõ "chưa có dấu thời gian" (PLAN-SA);
  - ghi nhật ký bước `timestamp` hoặc `timestamp-decode` kèm mã.
  
  1.0.x Windows coi lỗi TSA là lỗi ký [1.0.x, P-DESC]. Chọn hành vi nào cho bản mới là câu hỏi mở.

### 15.7 Mã lỗi và thông báo

Mục 2.9, 9.1 và 9.2 đã liệt kê đủ chuỗi tiếng Việt người dùng thấy. Bảng ánh xạ cho bản mới [ĐỀ XUẤT]:

| Loại | Windows | PKCS#11 |
|---|---|---|
| KeyNotFound | NTE_BAD_KEYSET, NTE_NOT_FOUND, SCARD_E_NO_SMARTCARD, SCARD_W_REMOVED_CARD | CKR_TOKEN_NOT_PRESENT, CKR_DEVICE_REMOVED, không thấy CKO_PRIVATE_KEY |
| Cancelled | SCARD_W_CANCELLED_BY_USER, ERROR_CANCELLED | người dùng Hủy hộp PIN, CKR_FUNCTION_CANCELED |
| WrongPin | SCARD_W_WRONG_CHV, SCARD_W_CHV_BLOCKED, ERROR_INVALID_PASSWORD | CKR_PIN_INCORRECT, CKR_PIN_LOCKED, CKR_PIN_EXPIRED |
| Other | còn lại | còn lại |

Nhật ký: `<UTC ISO> ERROR pdf-sign: signing failed: <loại> at <bước> 0x<mã>`. Không ghi tên, đường dẫn, PIN hay dữ liệu ký.

## 16. Kiểm nguồn gốc mã: cổng 3 điều kiện (bổ sung theo S0, 25/11 17:12)

**Kết luận: phần ký số và kiểm chữ ký của HST PDF 1.0.x DỰA TRÊN LibreOffice, không phải mã HST viết độc lập.** Không tệp C++ nào của phần ký đạt điều kiện THUẦN HST. Bằng chứng ở v1.0.4, đọc từ danh sách include và makefile, không theo lời khẳng định:

1. **Vị trí:** toàn bộ mã HST PDF (`pdfviewersigning`, `pdfviewerwindow`, `pdfviewerdocument`, `pdfpageview`, `pdfviewerprint`, `pdfviewercontroller`) do `hst-pdf-viewer.patch` tạo **trong cây LO**, ở `xmlsecurity/source/hstpdf/`. Nhãn trạng thái chữ ký `xmlsecurity/source/hst/signaturestatus.*` cũng nằm trong `xmlsecurity`. Bộ xử lý mã hóa PDF `vcl/source/filter/ipdf/pdfstandardsecurity.*` nằm trong `vcl`.
2. **Liên kết:** patch thêm các đối tượng trên vào **thư viện LO `xmlsecurity`** (`xmlsecurity/Library_xmlsecurity.mk`, ghi chú "needs the signing back-end above"), link với comphelper, cppu, sfx, svt, svxcore, tk, tl, utl… Không có CMake hay thư viện HST riêng.
3. **Include** (`pdfviewersigning.cxx`): header nội bộ xmlsecurity (quản lý chữ ký tài liệu, trợ giúp chữ ký PDF), `svl/cryptosign.hxx`, `vcl/filter/pdfdocument.hxx`, `vcl/pdfwriter.hxx`, `vcl/gdimtf.hxx`, `vcl/virdev.hxx`, `comphelper/*`, `sal/log.hxx`, `tools/*`, `unotools/tempfile.hxx`, UNO `com/sun/star/security/*`. Còn `pdfstandardsecurity.cxx` include `comphelper/crypto`, `comphelper/hash`, `rtl/cipher.h` và bộ mã hóa PDF R6 của vcl.
4. **Luồng ký:** ký bằng bộ ghi PDF gia tăng của vcl và bộ dựng CMS của svl (cùng mã với "Ký PDF có sẵn" của Draw). Chọn chứng thư bằng dịch vụ chữ ký tài liệu của xmlsecurity. Trên Windows dùng mscrypt và xmlsec mscng do patch sửa; trên Linux/macOS dùng NSS. Nguồn: R-ARCH ("Ký bằng … chính mã 'Ký PDF có sẵn' của Draw"), R-WINPDF (đường gọi).

Hệ quả:
- **Đã dừng chép mã** theo chỉ thị S0 và báo lại.
- Ứng viên dữ liệu thuần HST được liệt kê ở `FILES.csv` (24 tệp, ngoài cây LO, không phải mã): danh mục PKCS#11, chuỗi `usbToken`, biểu tượng SVG, trợ giúp và ảnh trợ giúp.
- **Chưa chép** sang `/data/hst-1x-handoff/pdf-signing/source/`, vì quyền ghi ngoài thư mục kế hoạch bị từ chối trong phiên này (xem `plan.md`).
- Mọi tệp còn lại nằm trong `EXCLUDED.csv`, kèm lý do.
- Mã Python thiết lập token có 7 tệp đạt 3 điều kiện (không import `uno`). Chúng là mã thiết lập kho NSS, không phải mã ký, nên chưa chép và chờ S0 quyết.

### 16.1 Thư viện bên thứ ba mà phần ký 1.0.x dùng

| Thư viện | Vai trò | Phiên bản | Giấy phép | Ghi chú |
|---|---|---|---|---|
| LibreOffice (xmlsecurity, svl, vcl, comphelper, sfx2, uui…) | Toàn bộ khung ký, PDF và hộp thoại | 26.8.3.1 (`docs/UPSTREAM_BASELINE.md`) | MPL-2.0 | Không mang |
| NSS / NSPR | Kho chứng thư và PKCS#11 trên Linux/macOS; băm | Linux: `libnss3` của hệ thống (gói deb phụ thuộc `libnss3`, `libnspr4`). Windows/macOS: bản LO đóng gói, `nss-3.129` theo `download.lst` của cây upstream cục bộ (chưa đối chiếu lock) | MPL-2.0 | Bản Rust không dùng |
| xmlsec1 (mscng backend) | Ký ODF/OOXML trên Windows (đường C) | 1.3.12 | MIT | Có patch lồng HST |
| PDFium | Vẽ trang trong HST PDF (không dùng để ký) | `pdfium-7681` theo `download.lst` cục bộ | BSD-3-Clause (kèm thành phần bên thứ ba) | PLAN-SA dùng pdfium-binaries riêng |
| Windows CryptoAPI / CNG (crypt32, ncrypt) | Kho `CurrentUser\My`, ký CSP/CNG | thư viện hệ điều hành | Microsoft (hệ điều hành) | — |
| gpgme | Có trong gói, không dùng cho PDF | — | LGPL-2.1+ | — |
| Phông Liberation Serif | Hình chữ ký | đi kèm LO (`MORE_FONTS`) | SIL OFL 1.1 | Lấy lại từ nguồn gốc |
| Python stdlib (thiết lập token) | Dò module, ghi `pkcs11.txt` | Python đi kèm LO | PSF | — |

OpenSSL, PoDoFo, qpdf và header PKCS#11 riêng: **không** thấy trong phần ký 1.0.x. Chỉ có qpdf/pyHanko/pikepdf/OpenSSL CLI trong công cụ kiểm của các báo cáo, không nằm trong sản phẩm.
