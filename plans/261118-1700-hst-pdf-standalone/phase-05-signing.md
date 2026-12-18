# Pha 05 — Ký: kho khóa, PAdES, hình chữ ký, ký gia tăng, TSA (tháng 4–6)

## Bối cảnh
- **Đặc tả clean-room** do nhóm A viết:
  - `specs/sign-pades.md`;
  - `specs/keystore-pkcs11.md`, `specs/keystore-windows.md`, `specs/keystore-macos.md`;
  - `specs/signature-appearance.md`.
- **Nguồn:** ETSI EN 319 142-1/-2, ETSI EN 319 122-1, RFC 5652, RFC 5035, RFC 3161, ISO 32000-2 §12.8, PKCS#11 3.x, tài liệu Microsoft NCrypt/CryptoAPI, tài liệu Apple Security framework.
- **Phần ký là mã viết mới hoàn toàn.** Không dùng NSS.

## Bài học phải có trong đặc tả (nhóm A rút từ báo cáo; người cài đặt chỉ đọc đặc tả)
1. **Windows, VNPT-CA:**
   - Token chỉ có CSP CryptoAPI cũ, không có KSP CNG hay minidriver.
   - Chứng thư được công cụ của hãng ghi vào `CurrentUser\My` mỗi khi có người đăng nhập, sau vài chục giây đến vài phút.
   - Do đó phải:
     - liệt kê chứng thư theo thuộc tính nhà cung cấp khóa mà không mở thẻ;
     - thử NCrypt trước, rồi chuyển sang CryptoAPI;
     - ký bằng hash dựng sẵn, rồi đảo thứ tự byte của chữ ký từ little-endian;
     - có nút "Làm mới danh sách" và gợi ý "chờ phần mềm token nạp chứng thư".
2. **Phân biệt lỗi:**
   - không thấy token hoặc khóa;
   - người dùng hủy nhập PIN;
   - sai PIN, kèm cảnh báo token có thể bị khóa và số lần còn lại nếu token báo `CKF_USER_PIN_COUNT_LOW`/`FINAL_TRY`;
   - PIN đã bị khóa;
   - lỗi khác, kèm bước và mã lỗi.
   
   Mọi trường hợp ghi vào `hst-pdf.log`, không ghi PIN hay dữ liệu ký.
3. **Hộp hỏi PIN** ghi tên thiết bị ký, không ghi "tệp … được bảo vệ bằng mật khẩu".
4. **Linux:** tìm mô-đun PKCS#11 theo danh mục `data/hst/pkcs11-modules.json` (20 mục, 10 nhà cung cấp; do HST soạn) và chính sách p11-kit (`user-config` none/merge/only, `enable-in`/`disable-in`). Logic phát hiện này lấy theo hành vi của `usb_token_detect.py`. Không cần cơ sở dữ liệu NSS.
5. **Hình chữ ký theo NĐ30, mẫu B:**
   - chữ đen, phông có chân nhúng tập con, nền trắng, viền xám 0,5 pt, không có dấu tích;
   - các dòng: "Ký bởi", "Cơ quan" (chỉ khi khác tên người ký), "Thời gian ký: dd/mm/yyyy hh:mm:ss +07:00", "Lý do";
   - cỡ chữ 10 pt, tự thu nhỏ cho vừa khung.
6. **Ảnh chữ ký và con dấu (tùy chọn):**
   - PNG/JPG, tối đa 5 MB và 6000 điểm ảnh mỗi cạnh; giữ nền trong suốt; nhúng mỗi ảnh một lần;
   - bố cục ảnh bên trái hoặc ảnh phía trên; con dấu đè lên 1/3 bên trái;
   - khung tự lớn tới 240×90 hoặc 200×120;
   - đường dẫn ảnh chỉ lưu trong hồ sơ người dùng.
7. **Đặt khung chữ ký:**
   - kéo chuột trên trang để vẽ khung, hoặc bấm một lần để đặt khung cỡ thường;
   - bỏ chọn "Hiện hình chữ ký trên trang" thì không có khung nào còn lại;
   - người ký thứ hai: khung mặc định xếp lên trên chữ ký trước, không đè lên;
   - sau khi ký xong, mở lại tệp không đặt lại khung.
8. **Lưu:** luôn là "Ký và lưu bản sao…", tên gợi ý `tên-tệp-da-ky.pdf`. Tệp gốc giữ nguyên từng byte. Bản đã ký mở ngay và tự kiểm (pha 04).
9. **Quyền và mã hóa:**
   - tôn trọng bit /P: ký vào trường có sẵn cần bit 9 hoặc 6; tạo trường mới cần bit 4 và 6;
   - nếu thiếu quyền, từ chối kèm thông báo rõ và có lối "Nhập mật khẩu quyền";
   - bản cập nhật gia tăng của tệp mã hóa phải mã hóa lại bằng đúng `/Encrypt` gốc (`researcher-261107-1757`).
10. **Chứng thư đã dùng gần nhất** được tự đề xuất, kèm nút "Chọn chứng thư khác…".

## Yêu cầu
- **Kho khóa** (`hst-keystore`, trait `KeySource` → `SigningKey { cert_chain, sign(digest_info|hash, alg) }`):

  | Backend | Hệ điều hành | Crate |
  |---|---|---|
  | PKCS#11 (thư viện của hãng, theo danh mục) | Windows, macOS, Linux | `cryptoki` 0.12 (Apache-2.0) |
  | CNG (NCrypt) và CryptoAPI CSP | Windows | `windows` 0.62 (MIT/Apache) |
  | Keychain và CryptoTokenKit | macOS | `security-framework` 3.7 (MIT/Apache) |
  | Tệp .pfx/.p12 | Mọi hệ điều hành | crate PKCS#12 MIT/Apache, chọn ở pha 02 [UNVERIFIED tên crate] |

- **PAdES:**
  - Mặc định `ETSI.CAdES.detached` B-B; B-T khi có cấu hình URL TSA (RFC 3161, HTTP POST, timeout 10 s).
  - Chọn được `adbe.pkcs7.detached` nếu S3 cho thấy công cụ nhà nước cần. Mặc định nào được dùng là câu hỏi cho chủ sở hữu.
  - Giữ chỗ `/Contents` 16 KB khi không có TSA, 32 KB khi có. Nếu thiếu chỗ thì báo lỗi rõ.
- **Ký gia tăng:**
  - chỉ nối thêm vào cuối tệp: trường chữ ký, widget, AP stream, cập nhật AcroForm (đặt `SigFlags` 3), xref hoặc xref stream cùng kiểu với tệp;
  - không bao giờ ghi đè byte cũ.
- **Không bao giờ tự đăng nhập token.** Mỗi lần ký chỉ đăng nhập một lần, PIN không lưu lại. Người dùng có thể bật tùy chọn "nhớ trong phiên", nhưng mặc định tắt.

## Crate và quyền sở hữu
- `hst-pdf-sign`, `hst-keystore` (pha 05 làm chủ).
- `apps/hst-pdf/src/sign_panel` (pha 05).
- Ghi gia tăng dùng API `hst-pdf-model::IncrementalWriter`. API này do pha 03 làm; pha 05 gửi yêu cầu nếu cần thêm.

## Luồng dữ liệu
1. Người dùng chọn chứng thư. `KeySource::list()` trả về các chứng thư có khóa riêng, không mở thẻ.
2. Bước chuẩn bị:
   - dựng hình chữ ký (dùng `krilla`/`pdf-writer` để vẽ AP stream, phông nhúng tập con);
   - dùng `IncrementalWriter` dựng bản sửa mới có chỗ giữ `/Contents`;
   - tính ByteRange, rồi SHA-256 của dữ liệu.
3. Dựng `signedAttrs`: content-type, message-digest, signing-certificate-v2 (thêm signing-time ở biến thể adbe). Tính hash của signedAttrs.
4. Ký: `SigningKey::sign`. Đây là lúc hỏi PIN, qua hộp thoại của HST hoặc của hãng tùy backend.
5. Thêm TSA nếu có cấu hình: lấy dấu thời gian cho SignatureValue, gắn làm unsignedAttr.
6. Ghi CMS (DER, hex) vào chỗ giữ, ghi ra bản sao.
7. Tự kiểm bản vừa ký bằng `hst-pdf-verify`. Nếu không đạt thì xóa bản sao và báo lỗi.

## Các bước
1. CMS/PAdES cùng khóa mềm, chạy được bằng dòng lệnh `hst-pdf --sign` (cho test).
2. Backend PKCS#11 + SoftHSM2 trên CI Linux và Windows.
3. CNG/CryptoAPI (Windows), Keychain (macOS), .pfx.
4. Hình chữ ký, ảnh, đặt khung, bảng Ký số (bố cục theo `.ui` cũ cộng phần ảnh chữ ký và con dấu).
5. Ký gia tăng nhiều lần, tệp mã hóa, quyền /P.
6. TSA.
7. Buổi ký với token thật cùng chủ sở hữu: từng loại token có được, trên HST4, HST5 và máy Mac.

## Kiểm tra
- **CI:** chuyển các khẳng định ký của `check-pdf-viewer.py` và `check-pdf-signature-box.py` (6 ca) thành test Rust:
  - chọn chứng thư token;
  - bản sao được tạo, tệp gốc giữ nguyên sha256;
  - ứng dụng báo 1 chữ ký hợp lệ;
  - `pdfsig` và pyHanko kiểm độc lập đều hợp lệ;
  - hình chữ ký vẽ được (độ sáng trung bình < 0,97);
  - mở lại vẫn hợp lệ.
- **Đa chữ ký:** ký 6 lần liên tiếp thì cả 6 hợp lệ trong Adobe, `pdfsig`, pyHanko và ứng dụng.
- **Bất biến byte:** với mọi lần ký, `sha256(tệp_cũ) == sha256(tệp_mới[..len(tệp_cũ)])`.
- **Token thật** (chủ sở hữu thao tác): mỗi CA có token trong tay đều cho chữ ký được Adobe và công cụ kiểm nhà nước công nhận. Kết quả ghi ở `/data/hst-samples/refs/sign-<CA>-<ngày>/`, chỉ ghi CN đã che.
- **Bộ gõ:** ô Lý do ký qua ma trận S1, 0 lỗi.

## Rủi ro
| Rủi ro | Khả năng × tác động | Giảm thiểu |
|---|---|---|
| Thư viện PKCS#11 của hãng lỗi hoặc treo | Cao × Cao | Gọi trong luồng riêng có timeout; ghi rõ thư viện nào lỗi; danh mục có "đã kiểm" theo phiên bản |
| Token bị khóa vì thử PIN | Thấp × Rất cao | Không bao giờ thử lại PIN tự động; cảnh báo lần cuối; test chỉ dùng SoftHSM2 |
| CSP cũ ký ra thứ tự byte sai | Trung bình × Cao | Tự kiểm sau khi ký (bước 7 của luồng dữ liệu) |
| Hỏng tệp mã hóa khi ký gia tăng | Trung bình × Cao | Test trên mẫu AES-128/256; tự kiểm; chỉ ghi bản sao |
| TSA của CA không truy cập được | Trung bình × Thấp | Ký B-B và báo rõ "chưa có dấu thời gian" |

## Quay lui
Ký luôn ghi ra bản sao, nên tệp của người dùng không bao giờ bị sửa. Từng backend có cờ tính năng riêng: nếu một backend lỗi trên thực tế thì có thể tắt backend đó qua bản cập nhật, các backend khác vẫn chạy. Nếu phải lùi toàn bộ phần ký, người dùng vẫn ký được bằng HST Office (bản LibreOffice), và HST PDF chỉ xem.
