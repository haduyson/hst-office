# Đặc tả hành vi ký số HST PDF (v1.0.4), phục vụ cổng phòng sạch

Trạng thái: xong phần đặc tả và phân loại. Chưa chép sang `/data/hst-1x-handoff/pdf-signing/`, xem mục "Còn chặn". Ngày 25/11/2026.

## Tệp

| Tệp | Nội dung |
|---|---|
| `signing-behavior-spec.md` | Đặc tả hành vi, mục 0–16: luồng ký, PAdES/CMS, TSA, kiểm chữ ký, kho khóa Windows/Linux/macOS, nhận diện VNPT-CA, danh mục và thuật toán dò PKCS#11, lỗi, NEAC, Viettel/BKAV, giới hạn, chi tiết cho người viết Rust, kiểm nguồn gốc mã |
| `signing-files.csv` | 181 tệp: 88 THUẦN HST, 93 LẪN/DỰA TRÊN LO. Đề xuất: 38 mang nguyên, 59 viết lại theo đặc tả, 84 không mang. Tệp do patch tạo ghi theo vị trí trong cây LO, cột nguồn ghi tên patch. |
| `FILES.csv` | 24 tệp dữ liệu và tài liệu thuần HST đạt 3 điều kiện, kèm sha256 ở v1.0.4. "DUNG LAI NGUYEN" đánh dấu dữ liệu dùng lại nguyên. |
| `EXCLUDED.csv` | 157 tệp không chép, kèm lý do |

## Kết luận chính

- Phần ký số và kiểm chữ ký của HST PDF 1.0.x **dựa trên LibreOffice**:
  - mã nằm trong `xmlsecurity/source/hstpdf/` của cây LO, được biên dịch vào thư viện LO `xmlsecurity`;
  - mã include header của svl, vcl, comphelper, sal, tools và UNO;
  - ký bằng bộ ghi PDF của vcl và bộ dựng CMS của svl.
  
  Điều này **mâu thuẫn** với nhận định "HST PDF cũ do HST tự viết từ đầu, không dựa trên mã LO". Đã dừng chép mã theo chỉ thị S0. Bằng chứng ở mục 16 của spec.
- Dữ liệu dùng lại nguyên được: `data/hst/pkcs11-modules.json`, mục `usbToken` trong `locales/{vi,en}.json`, biểu tượng SVG ký số. Không có tệp mẫu hình chữ ký dạng dữ liệu; bố cục nằm trong mã và đã được mô tả ở spec mục 2.6 và 15.5.
- Token thật chỉ được kiểm với VNPT-CA trên Windows (HST4): liệt kê chứng thư, ký ODF và ký PDF đều hợp lệ. Linux chỉ kiểm bằng SoftHSM. macOS, Viettel, BKAV, FPT và NEAC chưa có kết quả.
- HST PDF không có TSA (chỉ PAdES B-B). Không có URL TSA mặc định.

## Còn chặn

- Việc ghi vào `/data/hst-1x-handoff/pdf-signing/` (gồm `source/`, `spec.md`, `signing-files.csv`, `FILES.csv`, `EXCLUDED.csv`) **bị từ chối quyền** trong phiên này. Đề bài gốc cũng chỉ cho sửa trong thư mục này. Cần chủ dự án cho phép, hoặc S0 tự chép. Các tệp nguồn của `FILES.csv` lấy bằng `git show v1.0.4:<đường dẫn>`, rồi so khớp với sha256 trong `FILES.csv`.

## Câu hỏi còn mở

1. Phần ký dựa trên LO: S0 hoặc chủ dự án xác nhận rằng bản Rust viết lại hoàn toàn theo spec, không chép mã C++ nào?
2. Có chép 7 tệp Python thiết lập token đạt 3 điều kiện (`usb_token_detect`, `_errors`, `_binding`, `_transaction`, `_nss`, `_store`, `_worker`) làm tài liệu tham khảo không? Chúng xoay quanh kho NSS mà bản Rust không dùng.
3. 13 mẫu PDF mã hóa `.b64` nằm trong cây LO (`xmlsecurity/qa`) nhưng do HST sinh. Nên tái tạo bằng `tests/runtime/pdf_encrypted_samples.py` hay chép nguyên?
4. Dùng công cụ kiểm của nhà nước nào để nghiệm thu (NEAC hay Ban Cơ yếu), và nó cần SubFilter `ETSI.CAdES.detached` hay `adbe.pkcs7.detached`?
5. Dùng URL TSA của CA nào? Lỗi TSA thì ký B-B kèm cảnh báo, hay dừng không ký (1.0.x Windows coi là lỗi ký)?
6. Token Viettel-CA, BKAV-CA, FPT-CA có sẵn để thử không? Middleware Windows của chúng chỉ có CSP hay có KSP/minidriver?
7. Có hỗ trợ Windows 7 không? Hiện 1.0.x chỉ có Windows 10/11.
8. Tên thư viện PKCS#11 Linux của VNPT-CA, và đường dẫn cài `vnptca_p11_v8.dll` trên Windows.
