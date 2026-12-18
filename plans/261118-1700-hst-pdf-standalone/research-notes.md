# Ghi chú nghiên cứu (kiểm tra ngày 18/11/2026)

## Phiên bản crate và giấy phép
Nguồn: API crates.io, `https://crates.io/api/v1/crates/<tên>`, gọi ngày 18/11/2026. Các cột lấy theo bản ổn định mới nhất.

| Crate | Bản | Giấy phép | Ngày ra | Repo | Dùng cho |
|---|---|---|---|---|---|
| pdfium-render | 0.9.5 | MIT OR Apache-2.0 | 2026-11-01 | https://github.com/ajrcarey/pdfium-render | backend render A |
| hayro | 0.9.0 | Apache-2.0 OR MIT | 2026-11-02 | https://github.com/LaurenzV/hayro | backend render B |
| lopdf | 0.47.0 | MIT | 2026-11-04 | https://github.com/J-F-Liu/lopdf | mô hình PDF |
| krilla | 0.8.2 | MIT OR Apache-2.0 | 2026-06-04 | https://github.com/LaurenzV/krilla | vẽ AP stream, sinh mẫu, PDF/A (không ký) |
| pdf-writer | 0.15.0 | MIT OR Apache-2.0 | 2026-05-27 | https://github.com/typst/pdf-writer | ghi đối tượng mức thấp |
| cryptoki | 0.12.1 | Apache-2.0 | 2026-09-16 | https://github.com/parallaxsecond/rust-cryptoki | PKCS#11 |
| cms | 0.2.3 | Apache-2.0 OR MIT | 2026-11-09 | https://github.com/RustCrypto/formats | CMS SignedData |
| x509-cert | 0.3.0 | Apache-2.0 OR MIT | 2026-07-09 | https://github.com/RustCrypto/formats | chứng thư |
| der | 0.8.3 | Apache-2.0 OR MIT | 2026-10-25 | https://github.com/RustCrypto/formats | DER |
| rsa | 0.10.0 | MIT OR Apache-2.0 | 2026-11-08 | https://github.com/RustCrypto/RSA | kiểm và ký RSA |
| p256 | 0.14.0 | Apache-2.0 OR MIT | 2026-07-03 | https://github.com/RustCrypto/elliptic-curves | ECDSA |
| sha2 | 0.11.1 | MIT OR Apache-2.0 | 2026-10-12 | https://github.com/RustCrypto/hashes | băm |
| egui / eframe | 0.37.0 | MIT OR Apache-2.0 | 2026-10-15 | https://github.com/emilk/egui | UI, lựa chọn A |
| winit | 0.30.13 | Apache-2.0 | 2026-10-24 | https://github.com/rust-windowing/winit | cửa sổ, IME |
| accesskit | 0.25.2 | MIT OR Apache-2.0 | 2026-10-25 | https://github.com/AccessKit/accesskit | hỗ trợ tiếp cận |
| tauri | 2.12.6 | Apache-2.0 OR MIT | 2026-11-16 | https://github.com/tauri-apps/tauri | UI, lựa chọn B |
| vello / vello_cpu | 0.12.0 / 0.4.0 | Apache-2.0 OR MIT | 2026-11-11 | https://github.com/linebender/vello | vẽ (nếu cần) |
| parley | 0.13.0 | Apache-2.0 OR MIT | 2026-11-12 | https://github.com/linebender/parley | bố cục chữ UI |
| windows | 0.62.2 | MIT OR Apache-2.0 | 2025-10-06 | https://github.com/microsoft/windows-rs | CNG, CryptoAPI, in, đăng ký |
| security-framework | 3.7.0 | MIT OR Apache-2.0 | 2026-02-20 | https://github.com/kornelski/rust-security-framework | Keychain |
| rfd | 0.18.0 | MIT | 2026-11-07 | https://github.com/PolyMeilex/rfd | hộp thoại mở/lưu |
| cargo-deny | 0.21.0 | MIT OR Apache-2.0 | 2026-11-16 | https://github.com/EmbarkStudios/cargo-deny | kiểm giấy phép |

Chưa kiểm (đánh dấu [UNVERIFIED] trong các pha): crate PKCS#12, `rustls-native-certs`, `ashpd`, `cargo-wix`, `cargo-about`, `interprocess`. Phải chạy `cargo deny` khi thêm từng crate.

## PDFium
- Nhị phân dựng sẵn: https://github.com/bblanchon/pdfium-binaries. Bản `chromium/8165` ra ngày 16/11/2026. Kịch bản build theo giấy phép MIT.
- Kích thước bản nén không kèm V8:
  - `pdfium-win-x64.tgz` 4.043.420 B;
  - `pdfium-mac-univ.tgz` 7.394.247 B;
  - `pdfium-linux-x64.tgz` 3.951.977 B.
- Bản kèm V8 (JavaScript) lớn hơn 3–4 lần và **không dùng**, vì ứng dụng không chạy JavaScript trong PDF.
- PDFium dùng giấy phép BSD-3, kèm các thành phần bên thứ ba (FreeType, libjpeg-turbo, OpenJPEG, lcms2, zlib, abseil, ICU…). Khi đóng gói phải sinh danh sách đầy đủ từ `LICENSE` trong gói tải về.

## Dữ kiện cấu trúc của mẫu sẵn có
Đo bằng `pdfinfo` và `pdfsig -nocert`, không ghi nội dung hay người ký.

| Mã | Tệp | Trang | PDF | Mã hóa | Chữ ký | Kết quả `pdfsig` |
|---|---|---|---|---|---|---|
| S001 | `/home/img/filekyso.pdf` | 2 | 1.6, tagged, AcroForm | AES; in và chép được; không được sửa hay thêm chú thích | 6 × adbe.pkcs7.detached | 5 Digest Mismatch, 1 chưa kiểm (hash "unknown") |
| S002 | `/home/img/7667…signed.signed.signed.pdf` | 3 | 1.6, AcroForm | AES; quyền như S001 | 2 × adbe.pkcs7.detached + 3 × ETSI.CAdES.detached | 3 Digest Mismatch, 2 chưa kiểm |
| S003 | `/home/img/api-gopy.pdf` | 79 | 1.7, tagged | không | 0 | — |

Hệ quả:
- **S001 và S002 là mẫu "bị sửa sau khi ký".** Cần thêm mẫu ký thật còn hợp lệ từ cơ quan để làm mẫu dương.
- **Cả hai tệp ký đều mã hóa AES** và chỉ có mật khẩu chủ. Vì vậy mở không cần mật khẩu và ký gia tăng có mã hóa lại là yêu cầu của v1, không phải trường hợp hiếm.

## Đầu vào đã đọc (chỉ để lấy hành vi)
- Synthesis và hai báo cáo nghiên cứu ở `plans/261118-1615-office-core-replacement-research/`.
- Từ `hst-pdf-viewer.patch`:
  - 5 dòng đầu;
  - danh sách tệp trong patch;
  - định danh và nhãn của `hstpdfviewer.ui`.
- Trợ giúp `lam-viec-voi-pdf.html`.
- Docstring và các khẳng định trong `tests/runtime/check-pdf-viewer.py` và `pdf_samples.py`.
- Phần chữ (bỏ khối mã) của các báo cáo:
  - `debugger-261113-1203`, `-261107-1006`, `-261112-1808`, `-261112-2207`, `-261108-1349`, `-261110-1500`, `-261114-0945`;
  - `code-reviewer-261107-1245`, `tester-261112-1735`, `researcher-261107-1757`, `pdf-viewer-261104-architecture-decision`.
- Docstring và tên hàm trong `usb_token*.py`; `data/hst/pkcs11-modules.json` (khóa và tên nhà cung cấp).
- Phần đầu (bài học) của `hst-digital-signature.patch`.
- Ribbon: `de-xuat-chot-v3.md`, docstring và tên hàm của `ribbon_mockup_rules.py` và `ribbon_v3_rules.py` (nhánh `feat/ribbon-1.0.3`, commit 0044bdd1).

**Lưu ý clean-room:** khi in phần đầu của `hst-digital-signature.patch`, tôi đã thấy khoảng 10 dòng thân diff C++ của `comphelper` (khởi tạo NSS). Vì vậy người lập kế hoạch được xếp vào nhóm A. Thiết kế mới không dùng NSS.

**Sai lệch so với đề bài:** `tests/runtime/ribbon_mockup_rules.py` không có trên `main`. Tệp này, cùng `ribbon_v3_rules.py` và `data/ribbon/ribbon-v3.json`, chỉ có trên nhánh `feat/ribbon-1.0.3`. Pha 02 dùng bản ở nhánh đó, hoặc bản trên `main` sau khi 1.0.3 được gộp.

## Câu hỏi cho chủ sở hữu
1. **Quy mô đội:** 2 hay 3 dev, có tuyển thêm không? Ai đủ điều kiện nhóm B, tức chưa từng đọc mã LibreOffice phần ký, PDF và NSS? Mốc v1 phụ thuộc trực tiếp vào câu trả lời này.
2. **Ngày T0:** ngày dự kiến phát hành 1.0.3. Sau T0, máy nào được dùng cho đo và kiểm thử: VM103, HST4, HST5, máy Mac nào?
3. **Công cụ kiểm chữ ký của nhà nước dùng để nghiệm thu:** ví dụ công cụ của Ban Cơ yếu Chính phủ hoặc cổng kiểm tra của cơ quan quản lý chứng thực số. Cần tên và đường dẫn chính xác.
4. **Token thật:** những CA nào có token sẵn để thử (VNPT-CA, Viettel-CA, BKAV-CA, FPT-CA, MISA, EasyCA, Ban Cơ yếu…)? Lịch các buổi ký có chủ sở hữu ngồi tại máy?
5. **Ribbon:** HST PDF có dùng ribbon v3 đầy đủ (các thẻ và Bảng tin HST) thay cho thanh công cụ một hàng như hiện nay không? Kế hoạch đang giả định là có.
6. **SubFilter mặc định khi ký:** `ETSI.CAdES.detached` (PAdES) hay `adbe.pkcs7.detached`? Quyết định sau S3.
7. **Ngưỡng ở S5 và S6:** chấp nhận các con số đề xuất (MSI ≤ 30 MB, RAM đỉnh ≤ 250 MB, khởi động lạnh ≤ 1 s…) hay đặt con số khác?
8. **Mẫu từ cơ quan:**
   - có văn bản đồng ý cho dùng không;
   - thời hạn lưu giữ;
   - ai trong nhóm `hst-samples` được đọc;
   - có cho dùng mẫu đã che nội dung trên máy chạy CI tự quản (self-hosted) không?
9. **Repo và hạ tầng:** tên repo (đề xuất `hasontech/hst-core`, private), số phút CI GitHub cho ba hệ điều hành, chứng thư ký mã Windows và tài khoản Apple Developer có dùng chung với HST Office không?
10. **Cập nhật:** dùng khóa Ed25519 riêng cho HST PDF hay dùng chung khóa của HST Office? Đề xuất dùng khóa riêng.
11. **Pháp lý:**
    - cấp thêm giấy phép `LicenseRef-HST-Proprietary` cho `usb_token*.py` và `pkcs11-modules.json`;
    - đăng ký nhãn hiệu "HST PDF";
    - hỏi luật sư về quyền tác giả với mã do AI viết.
12. **Bước thanh ghi phía HST Office** (tùy chọn "Mở tệp PDF bằng HST PDF riêng") đi vào bản HST Office nào?
