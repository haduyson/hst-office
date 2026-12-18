# Pha 04 — Kiểm chữ ký và hiển thị (tháng 3–4, song song với 03 từ tuần thứ 3)

## Bối cảnh
- **Đặc tả:** `specs/verify-status.md` do nhóm A viết.
- **Nguồn:**
  - ISO 32000-2 §12.8 (chữ ký, ByteRange, DocMDP);
  - ETSI EN 319 142-1;
  - RFC 5652 (SignedData), RFC 5035 (ESS signing-certificate-v2), RFC 5280 (đường dẫn chứng thư), RFC 6960 (OCSP);
  - hành vi hộp đen của HST PDF 1.0.3 và Adobe;
  - bài học trong các báo cáo lỗi (nhóm A rút ra).
- **Bài học bắt buộc có trong đặc tả:**
  - Tên người ký và thời gian ký của chữ ký **không hợp lệ** chưa được xác thực. Không được trình bày như thật hay dùng lời lẽ trấn an. Phải ghi "chưa xác thực" (`code-reviewer-261107-1245-s1-pdf.md`, mục 1).
  - Tệp bị ghi lại sau khi ký (thêm hình mờ, mã hóa lại) là không hợp lệ thật, không phải báo nhầm. Hai tệp mẫu S001 và S002 thuộc loại này theo `pdfsig`. Cần thông báo giải thích dễ hiểu, kèm gợi ý "lấy bản gốc từ người gửi".
  - Mở tệp đã ký không được tự đặt khung chữ ký mặc định đè lên chữ ký có sẵn (`debugger-261113-1203`).

## Yêu cầu
- **Liệt kê chữ ký:**
  - mọi trường `/Sig` và `/DocTimeStamp` theo thứ tự bản sửa;
  - SubFilter `adbe.pkcs7.detached`, `ETSI.CAdES.detached`, `ETSI.RFC3161`;
  - nhận diện `adbe.pkcs7.sha1` (cũ), báo "không hỗ trợ" nếu gặp.
- **Kiểm mỗi chữ ký:**
  1. ByteRange hợp lệ, phủ toàn bộ bản sửa của nó trừ `/Contents`. Không nới ByteRange để "cho khớp".
  2. Digest của dữ liệu khớp messageDigest.
  3. Chữ ký trên signedAttrs đúng (RSA PKCS#1 v1.5, RSA-PSS, ECDSA P-256/384).
  4. Chứng thư người ký khớp signing-certificate(-v2).
  5. Chuỗi chứng thư tới gốc tin cậy, gồm kho của hệ điều hành và danh sách gốc CA Việt Nam do HST đóng gói. Danh sách và nguồn chính thức do nhóm A xác minh.
  6. Dấu thời gian (nếu có) hợp lệ, thời điểm ký nằm trong hạn chứng thư.
  7. Những thay đổi sau bản sửa của chữ ký: phân loại "chỉ thêm chữ ký hoặc chú thích được phép" hay "nội dung bị sửa", theo DocMDP/FieldMDP.
  8. Thu hồi (OCSP/CRL): chỉ khi trực tuyến và người dùng bật. Mặc định ngoại tuyến, đúng chính sách "không cần Internet". Khi không kiểm thì ghi "chưa kiểm tra thu hồi".
- **Kết luận cho người dùng** (tiếng Việt, cố định trong `hst-i18n`):

  | Mã | Hiển thị | Khi nào |
  |---|---|---|
  | `Valid` | Hợp lệ | 1–6 đạt, không có sửa đổi không được phép |
  | `ValidUntrustedRoot` | Chưa xác thực được chứng thư | 1–4 đạt nhưng không tới được gốc tin cậy |
  | `ValidWithLaterChanges` | Hợp lệ cho bản đã ký; tệp có thay đổi sau đó | 1–6 đạt, mục 7 thấy có thêm nội dung |
  | `Invalid` | Không hợp lệ: tệp bị sửa sau khi ký | Mục 1 hoặc 2 sai |
  | `InvalidSignature` | Không hợp lệ: chữ ký sai | Mục 3 hoặc 4 sai |
  | `Unsupported` | Không kiểm được | Định dạng hoặc thuật toán không hỗ trợ |

- **Trình bày:**
  - thanh trạng thái ghi "Đã ký: n chữ ký số hợp lệ" hoặc số không hợp lệ;
  - bảng bên phải liệt kê mỗi chữ ký: người ký (chỉ ghi là đã xác thực khi `Valid*`), cơ quan, thời gian, lý do, kết luận;
  - bấm vào một chữ ký thì nhảy tới khung của nó;
  - có nút "Xem chi tiết chứng thư".

## Crate và quyền sở hữu
- `hst-pdf-verify` (pha 04 làm chủ).
- `apps/hst-pdf/src/signatures_panel` (pha 04).
- Dùng `hst-pdf-model` chỉ qua API.
- Crate ngoài: `cms`, `x509-cert`, `der`, `rsa`, `p256`/`p384`, `sha2`, `spki` (đều Apache-2.0 hoặc MIT). Gốc tin cậy của hệ điều hành lấy qua `rustls-native-certs` [UNVERIFIED giấy phép; kiểm khi thêm].

## Luồng dữ liệu
1. `Document` cho ra danh sách `SignatureField` (bản sửa, ByteRange, Contents, SubFilter).
2. `verify(sig, &bytes, &TrustStore, VerifyOptions{online:false})` trả về `SignatureReport`, gồm mã kết luận, người ký (kèm cờ `authenticated`) và chi tiết.
3. `SignatureReport` đi tới UI (thanh trạng thái, bảng chữ ký) và AccessKit.

## Các bước
1. Đọc CMS, kiểm ByteRange và digest.
2. Kiểm chữ ký thuật toán; đường dẫn chứng thư (giới hạn: không theo AIA khi ngoại tuyến).
3. Phân tích sửa đổi giữa các bản sửa.
4. Giao diện và chuỗi tiếng Việt.
5. Ma trận kiểm thử (dưới đây). Chạy được độc lập bằng dòng lệnh: `hst-pdf --verify <tệp> --json`.

## Kiểm tra (ma trận chữ ký)
- **Bộ tổng hợp trên CI:** PKI thử nghiệm và SoftHSM2. Các ca:
  - RSA-2048, RSA-3072, ECDSA P-256;
  - SHA-256/384;
  - có hoặc không có TSA;
  - 1, 2, 6 chữ ký;
  - sửa 1 byte trong vùng ký, sửa ngoài vùng ký;
  - ByteRange ngắn hơn hoặc dài hơn tệp;
  - kéo dài thêm bản sửa có chú thích hoặc có nội dung;
  - chứng thư hết hạn, chưa có hiệu lực;
  - gốc không tin cậy;
  - tệp AES chỉ có mật khẩu chủ.
- **Bộ vàng:** `hst-pdf --verify` cho kết luận khớp Adobe Reader và công cụ kiểm của nhà nước ở **100 %** chữ ký. Mỗi chữ ký lệch phải được giải thích trong `refs/` và chủ sở hữu duyệt.
- **Bất biến an toàn:** fuzz CMS và ByteRange không bao giờ cho ra `Valid` với dữ liệu đã bị sửa. Test thuộc tính (proptest): đổi bất kỳ byte nào trong vùng ký thì kết luận phải là `Invalid`.
- **Thời gian kiểm:** S001 và S002 mỗi tệp ≤ 1 s (S6).

## Rủi ro
| Rủi ro | Khả năng × tác động | Giảm thiểu |
|---|---|---|
| Báo hợp lệ sai (lỗi an ninh) | Thấp × Rất cao | Bất biến, fuzz, test thuộc tính; người rà soát độc lập; không bao giờ "sửa" ByteRange |
| Danh sách gốc CA Việt Nam sai hoặc cũ | Trung bình × Cao | Lấy từ nguồn chính thức, có ngày và sha256; cập nhật qua kênh cập nhật có chữ ký |
| Lệch kết luận với công cụ nhà nước | Trung bình × Trung bình | Ghi rõ lý do, cho người dùng xem chi tiết |

## Quay lui
Có thể tắt hẳn phần kiểm bằng cờ tính năng: thanh trạng thái chỉ ghi "Tệp có n chữ ký số (chưa kiểm)". Không ghi gì vào tệp, nên không có rủi ro dữ liệu.
