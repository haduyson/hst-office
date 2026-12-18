# HST PDF 1.0.2: ký thêm có làm hỏng chữ ký trước không? (18/11/2026)

## Kết luận
- **Không phải lỗi sản phẩm.** HST Office 1.0.2 (cả API ký UNO lẫn trình xem HST PDF thật, `.uno:HSTPdfSign`) ký thêm theo kiểu incremental update. Mọi byte của bản trước được giữ nguyên. Mọi chữ ký trước đó (kể cả chữ ký của công cụ khác) vẫn hợp lệ với hai validator độc lập. Kết quả giống nhau trên PDF thường, AES-128 có object stream, AES-256 (R6) và PDF đã có chữ ký bên thứ ba.
- **Hai tệp mẫu đã bị một công cụ khác (không phải LibreOffice/HST) viết lại toàn bộ sau khi ký.** Vì vậy digest không khớp. Các mẫu không do HST tạo ra:
  - chỉ còn 1 revision;
  - từ điển chữ ký nằm trong object stream nén và mã hóa;
  - ByteRange trỏ quá cuối tệp;
  - chuỗi Producer chỉ có Word + iTextSharp 5.5.9 + iText 7.2.3;
  - mọi chữ ký có trước khi HST PDF tồn tại.
- Mức độ: **không có sự cố bảo mật/toàn vẹn trong 1.0.2.** Tệp mẫu hỏng là do quy trình phát hành của bên gửi, không sửa được ở phía HST.

## 1. Mẫu: mismatch là thật, nhưng do viết lại toàn tệp
Validator dùng:
- pdfsig 24.02;
- pyHanko 0.38.1 (giải mã bằng mật khẩu rỗng, AuthStatus.USER);
- script tự viết: tính lại SHA-256 trên ByteRange, so với messageDigest trong CMS bằng asn1crypto.

Cả ba đều đồng ý. Chú ý về tệp mã hóa:
- pdfsig và pyHanko xử lý đúng.
- pypdf "giải mã" nhầm `/Contents` của từ điển chữ ký (theo đặc tả trường này không mã hóa). Vì vậy script của tôi lấy `/Contents` trực tiếp từ lỗ ByteRange.
- Không có qpdf CLI trên máy chủ (chỉ có libqpdf); thay bằng pikepdf/pyHanko.

| Tệp | Chữ ký | ByteRange kết thúc / cỡ tệp | Digest (3 validator) | Chữ ký CMS |
|---|---|---|---|---|
| filekyso (2 tr., 6 chữ ký) | #1–#5 | trong tệp | KHÔNG khớp | hợp lệ (pyHanko `valid=True`) |
| | #6 | 1166855 > 1008501 | không khớp / pdfsig "not yet verified" | hợp lệ |
| 7667…signed.signed.signed (3 tr., 5 chữ ký) | #1–#3 | trong tệp | KHÔNG khớp | hợp lệ |
| | #4, #5 | 687303, 802947 > 672684 | không khớp / "not yet verified" | hợp lệ |

Bằng chứng cấu trúc (cả hai tệp):
- Chỉ 1 `%%EOF`, 1 `startxref`, 1 xref stream có `/Index` thủng; pyHanko báo `revisions=1`. Bản gốc phải có ≥6 (hoặc ≥5) revision incremental.
- Từ điển `/V` của **mọi** chữ ký nằm trong object stream (nén + mã hóa AES). Chuỗi hex `/Contents` không còn ở offset ByteRange chỉ tới (`hole_is_hex_string=False`). Không bộ ký nào tạo ra được trạng thái này. Đây là dấu hiệu "lưu lại/tối ưu hóa toàn tệp" sau khi ký.
- ByteRange của chữ ký cuối vượt quá cỡ tệp. Tệp đã bị viết lại nhỏ hơn: object stream đã nén các object lại. Đây chính là 1–2 chữ ký pdfsig không kiểm được ("Illegal values in ByteRange array").
- Mã hóa: V4/R4 AESV2 128-bit, chỉ owner password. `/P=-1324` không có bit 4, 6, 9 (sửa / chú thích-biểu mẫu / điền biểu mẫu).
- DocMDP: chữ ký #1 là chữ ký chứng nhận (`/Perms /DocMDP`, `P=2`: cho phép điền biểu mẫu và ký thêm). Các chữ ký sau là chữ ký phê duyệt, hợp lệ về mặt DocMDP. Nhưng không thể phân tích diff giữa các revision vì các revision đã bị gộp mất. pyHanko báo `modlevel=OTHER` và coverage `CONTIGUOUS_BLOCK_FROM_START`.
- Producer/Creator: chỉ có metadata cuối, của revision duy nhất còn lại. Chuỗi là "Microsoft Word 2016/2013; modified using iTextSharp 5.5.9; modified using iText Core 7.2.3" (×3 hoặc ×4). Không có "LibreOffice"/"HST".
- `ModDate` = đúng giờ chữ ký cuối (20/10 15:40:17; 29/10 22:00:20). Nghĩa là công cụ viết lại không cập nhật Info.
- Header `%PDF-1.6\n%\xF6\xE4\xFC\xDF`: không phải header của LibreOffice (LO viết `%` + UTF-8 "äüöß"). Chưa xác định được công cụ viết lại.

Dấu hiệu chữ ký không phải của HST/LO:
- `/Contents` của mọi chữ ký mẫu là 12384 byte (lỗ 24770). HST/LO luôn dành 25000 byte (`MAX_SIGNATURE_CONTENT_LENGTH 50000` hex, `include/svl/cryptosign.hxx:37`). Tệp HST ký ra có lỗ 50002.
- Chữ ký #4–#6 (filekyso) và #3–#5 (7667) cách nhau 1–20 giây. Điều này giống ký hàng loạt phía máy chủ.

Dòng thời gian:
- 15/10–29/10/2026: các chữ ký trên mẫu.
- 04/11: HST PDF viewer ra đời (`6fb732e4`).
- 07/11 10:13 và 15:55: mẫu được chép vào `/home/img`.
- 07/11 19:41: thêm tính năng ký PDF mã hóa (`64ffee0c`, `hst-pdf-sign-encrypted.patch`).
- 16/11: phát hành 1.0.2.

Như vậy không phiên bản HST nào ở thời điểm ký có thể tạo ra các chữ ký này.

Đuôi ".signed.signed.signed" khớp với cách đặt tên của plugin ký của bên phát hành, không phải HST. HST lưu theo tên người dùng chọn.

## 2. Tái hiện với 1.0.2
Môi trường:
- Gói phát hành `/data/hst-agents/integrator-102/release-1.0.2/HSTOffice_1.0.2_Linux_x86-64.deb` (Version 1.0.2-1). `libxmlsecurity.so` và `libmergedlo.so` giống hệt `equation-103/hst102`. Đã giải nén vào scratch, sau đó đã xóa.
- Chứng thư tự ký dùng một lần trong NSS sql DB ở scratch (`certutil -S`, không PIN). Không đụng token/chứng thư thật.
- Không build gì.

Các bước:
1. `gs` tạo PDF 2 trang (t1). pikepdf tạo t2 (AES-128 R4 + object stream, chỉ owner pw) và t4 (AES-256 R6).
2. pyHanko ký trước bằng chứng thư bên thứ ba dùng một lần: t3 (từ t1) và t3e (từ t2, giữ mã hóa).
3. Đường A, API UNO: `DocumentDigitalSignatures.signDocumentWithCertificate`, đi qua `PDFSignatureHelper::Sign` rồi `vcl::filter::PDFDocument::Read/Sign/Write`. Chạy soffice headless và `tools/uno-sign-pdf.py`, ký 2 lần liên tiếp.
4. Đường B, trình xem HST PDF thật: soffice trên Xvfb, plugin gen. Đặt `HSTPdfViewer/Signing/LastCertificateThumbprint`, mở PDF trong viewer, rồi `.uno:HSTPdfSign` (TargetURL, khung hiển thị 200×70) qua `hstpdf::signPdf`. Lần 2 mở tệp đã ký và ký tiếp. Script: `tools/viewer-sign-pdf.py`.
5. Sau mỗi bước chạy `cmp -n <cỡ bản trước>`, pdfsig và `tools/validate-all-signatures.py` (tự tính digest + pyHanko).

Kết quả (scratch `/data/hst-agents/pdf-sign-integrity/{work,vwork}`):

| Trường hợp | Đường | Tiền tố byte bản trước | pdfsig | Tự tính digest | pyHanko |
|---|---|---|---|---|---|
| t1 thường, ký ×2 | A, B | giữ nguyên | 2/2 Valid | 2/2 khớp | intact; sig1 FORM_FILLING |
| t2 AES-128 objstm, ký ×2 | A, B | giữ nguyên | 2/2 Valid | 2/2 khớp | intact; sig1 LTA_UPDATES |
| t3 thường + chữ ký pyHanko, ký ×2 | A | giữ nguyên | 3/3 Valid | 3/3 khớp | intact; FORM_FILLING |
| t3e AES-128 + chữ ký pyHanko, ký ×2 | A, B | giữ nguyên | 3/3 Valid | 3/3 khớp | intact; LTA_UPDATES |
| t4 AES-256 R6, ký ×2 | A, B | giữ nguyên | 2/2 Valid | 2/2 khớp | intact; LTA_UPDATES |

- Mỗi lần ký thêm đúng một `%%EOF` (revision 2→3→4). Tệp mã hóa vẫn còn `/Encrypt`. pyHanko không ghi nhận sửa đổi vượt mức điền biểu mẫu.
- Bản sao của hai mẫu (quyền `-1324`): 1.0.2 **từ chối ký** (`signDocumentWithCertificate` trả về False). Tệp giữ nguyên từng byte. Điều này khớp với kiểm tra quyền ISO 32000-2 trong `hst-pdf-sign-encrypted.patch`. Trên viewer, người dùng sẽ thấy thông báo "Tệp của người gửi không cho phép ký số".
- Hai đường dùng chung cơ chế: viewer truyền đúng byte đọc từ đĩa (`m_aData`, không qua PDFium lưu lại) vào `signPdf`. `signPdf` gọi cùng `PDFDocument::Read/Sign(bAdES=true)/Write` như `PDFSignatureHelper::Sign`. Viewer chỉ thêm appearance và chọn trường trống.

## 3. Cơ chế hỏng
Không có cơ chế hỏng trong 1.0.2. Những gì quan sát được:
- không viết lại toàn tệp;
- không mã hóa lại revision cũ;
- xref/trailer mới chỉ được nối thêm và giữ `/Encrypt` và `/ID`.

Cơ chế làm hỏng các mẫu là việc viết lại toàn tệp (gộp revision, đưa từ điển chữ ký vào object stream) bởi một công cụ không phải LO/HST, sau chữ ký cuối cùng.

## 4. Nhánh 1.0.3
- Trên `origin/feat/lo-26.8.3.1` (a5f0111b) và `origin/fix/core-bugs-1.0.3` (ee3ba30e), so với release `9aa9a2fd`, không có commit nào sửa `hst-pdf-sign-encrypted.patch`, `hst-pdf-viewer.patch`, `hst-digital-signature.patch` hay `hst-pdf-sign*`/`hst-pdf-signature-*`.
- Commit duy nhất liên quan chữ ký: `a0d06ba5` (làm mới `hst-windows-csp-token-keys.patch`: tìm khóa token CSP trên Windows). Nó không đụng tới việc ghi PDF incremental.
- Lõi 26.8.3.1 mang theo `pdfdocument.cxx` của upstream, sau đó vá cùng patch. Chưa chạy lại bài test này trên bản build 1.0.3.

## Khuyến nghị (không sửa code)
- Phản hồi người gửi mẫu: tệp đã bị hệ thống phát hành/tải về của bên gửi (iText hoặc công cụ tối ưu/mã hóa) viết lại sau khi ký. Cần lấy bản gốc có đủ các revision.
- Tùy chọn cải thiện UX (định tuyến sau): khi mở tệp có ByteRange vượt cuối tệp hoặc từ điển `/Sig` nằm trong object stream, HST PDF có thể hiện "tệp đã bị viết lại sau khi ký (không phải do HST)", thay vì chỉ báo "không hợp lệ".
- Có thể thêm `tests/runtime/check-pdf-sign-encrypted.py` (đã có case `signed-before`) vào smoke 1.0.3 để chặn hồi quy.

## Dọn dẹp
- Đã xóa bằng `shred -u` bản sao 2 mẫu (`a.pdf`, `b.pdf`, `work/*-try.pdf`). Đã xóa thư mục giải nén gói và profile.
- Đã dừng soffice và Xvfb :187 do tôi khởi chạy.
- Còn lại trong scratch chỉ có dữ liệu tổng hợp, NSS/khóa dùng một lần và script (108 MB).

## Câu hỏi còn mở
- Công cụ nào viết lại các mẫu (header `%öäüß`, không cập nhật Info)? Cần hỏi bên gửi về luồng tải/phát hành văn bản.
- Đường B chưa chạy trên Windows (MSCrypto) và chưa chạy trên bản build 1.0.3. Mã ghi incremental dùng chung, nhưng chưa kiểm chứng thực tế.

Status: DONE
Summary: 1.0.2 ký thêm theo kiểu incremental. Qua cả API UNO lẫn viewer HST PDF thật, mọi chữ ký trước (cả của bên thứ ba, cả tệp AES-128/256) vẫn hợp lệ với pdfsig, pyHanko và digest tự tính. Hai tệp mẫu bị một công cụ khác (iText/khác, không phải LO/HST) viết lại toàn bộ sau chữ ký cuối, nên digest không khớp.
Concerns/Blockers: Chưa xác định công cụ viết lại mẫu. Chưa thử trên Windows và bản build 1.0.3. Tệp mẫu (quyền -1324) bị 1.0.2 từ chối ký nếu không có owner password, đúng thiết kế.
