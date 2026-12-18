# Pha 07 — Beta tại cơ quan, rà clean-room và giấy phép, phát hành v1 (tháng 7–9)

## Bối cảnh
- Pha 04, 05 và 06 đã xong.
- Sau báo cáo nghiên cứu, cần chứng minh hai điều: dùng thật tại 3–5 đơn vị, và hồ sơ pháp lý sạch (sở hữu theo mô hình a).

## Yêu cầu
1. **Beta 8 tuần tại 3–5 cơ quan hoặc đơn vị**, do chủ sở hữu chọn.
   - Cài cạnh HST Office.
   - Người dùng tự chọn mở PDF bằng ứng dụng nào.
   - Báo lỗi gửi qua email hoặc trang hỗ trợ. Không có telemetry.
2. **Rà clean-room cuối:**
   - **Quét tương đồng:**
     - k-gram token, k=12 với token thô và k=20 sau chuẩn hóa định danh và hằng, theo tiền lệ `/data/hst-agents/sheets-103/simscan/`;
     - cả `crates/` và `apps/` được so với mã LibreOffice gốc: `xmlsecurity/`, `svl/source/crypto/`, `vcl/source/pdf/`, `vcl/source/filter/ipdf/`, `sdext/source/pdfimport/`, phần NSS của `comphelper/`;
     - cộng thân diff của `hst-pdf-viewer.patch`, `hst-digital-signature.patch`, `hst-pdf-signature-*.patch`.
   - **Quét chuỗi:** chuỗi ký tự, chú thích và thông báo trùng nhau dài từ 40 ký tự trở lên (sau khi chuẩn hóa khoảng trắng). Không tính các thuật ngữ của chuẩn như `ByteRange`, `SubFilter`.
   - **Quét định danh:** chuyển camelCase và snake_case về cùng dạng; liệt kê định danh trùng mà không có trong chuẩn công khai.
   - **Người chạy quét:** người kiểm clean-room (nhóm A). Người cài đặt chỉ nhận danh sách vị trí cần giải thích, không nhận mã LibreOffice.
   - **Đạt:**
     - không có đoạn trùng thô ≥ 12 token nào chưa được giải thích;
     - không có chuỗi trùng ≥ 40 ký tự nào chưa được giải thích;
     - mọi giải thích ghi vào `clean-room/simscan-<ngày>.md`.
   - **Hồ sơ:** gồm nhật ký đọc của agent, cam kết của người nhóm B, danh sách đặc tả kèm người duyệt.
3. **Giấy phép:**
   - `cargo deny check licenses bans advisories sources` sạch;
   - `THIRD_PARTY_NOTICES.md` sinh bằng `cargo about` (MIT/Apache), cộng thông báo của PDFium (BSD-3 và các bên thứ ba của nó: FreeType, libjpeg-turbo, OpenJPEG, lcms2, zlib, ICU, abseil…) nếu chọn PDFium, và phông OFL;
   - scancode-toolkit quét repo, không thấy văn bản giấy phép lạ.
4. **Hồ sơ quyền tác giả:** xem mục riêng ở dưới.
5. **Nhãn hiệu:** xem mục riêng ở dưới.
6. **Phát hành v1:** đủ tiêu chí nghiệm thu ở `plan.md`, đo lại S6 trên bộ `holdout/`. Lịch phát hành không trùng đợt phát hành HST Office.

## Hồ sơ quyền tác giả (để mã token Python HST viết sang được LicenseRef-HST-Proprietary)
- **Phạm vi:** 9 tệp `extensions/hst-vietnamese-tools/python/hst_office/usb_token*.py` (1.308 dòng; hiện là `AGPL-3.0-only`) và `data/hst/pkcs11-modules.json`.
- **`git log`** cho thấy chỉ có 2 danh tính commit: "HST Office" và một tài khoản nhà phát triển của HST. Không có người đóng góp ngoài.
- **Các bước:**
  1. Liệt kê mọi commit theo người và theo AI agent đã viết (nếu có dấu vết), lưu vào `clean-room/authorship/usb-token.md`.
  2. Xác nhận không có đoạn nào chép từ mã bên thứ ba. Lưu ý:
     - `usb_token_db.py` mô phỏng *hành vi* chọn cơ sở dữ liệu NSS của LibreOffice (docstring có ghi);
     - `usb_token_nss.py` nhắc tới cú pháp của `utilmod.c` trong NSS (MPL-2.0).
     
     Cần rà xem có câu chữ nào chép nguyên văn không. Nếu nghi ngờ thì không mang tệp đó sang.
  3. Chủ sở hữu (Hason Tech, người nắm mọi quyền) ký quyết định cấp thêm giấy phép `LicenseRef-HST-Proprietary`. Bản AGPL đã phát hành vẫn giữ AGPL cho những ai đã nhận, vì không thể thu hồi.
  4. Ứng dụng mới chỉ cần *hành vi* của `usb_token_detect.py` và dữ liệu `pkcs11-modules.json`. Phần đăng ký vào NSS không cần nữa. Phần mang sang được viết lại bằng Rust theo đặc tả, nên không phụ thuộc vào việc đổi giấy phép tệp Python.
- **Mã do AI viết:** khả năng được bảo hộ theo luật Việt Nam chưa rõ (báo cáo Opus, mục 6). Cần ghi lại phần đóng góp sáng tạo của người (đặc tả, thiết kế, duyệt) trong hồ sơ. Đây là câu hỏi cho chủ sở hữu và luật sư.

## Nhãn hiệu
- Tra cứu và đăng ký "HST PDF" và "HST Office" cùng logo tại Cục Sở hữu trí tuệ (nhóm 9 và 42). Việc này cần chủ sở hữu và luật sư.
- Không dùng tên hay logo Adobe, PDFium hay LibreOffice trong tên sản phẩm. Chỉ dùng "PDF" như tên định dạng (ISO 32000).
- Ribbon: bằng sáng chế Backstage US 8,201,103 chỉ có hiệu lực tại Hoa Kỳ tới khoảng 06/2029. Ghi chú lại, không ảnh hưởng khi phân phối trong nước.

## Các bước
1. Phát bản beta, mở kênh báo lỗi, họp tuần với các đơn vị.
2. Sửa lỗi theo mức nghiêm trọng. Lỗi chữ ký (kết luận sai) là mức chặn.
3. Quét tương đồng, quét giấy phép, lập hồ sơ quyền tác giả.
4. Bản phát hành ứng viên (RC): đo S6 trên `holdout/`, kiểm cài và gỡ, chủ sở hữu duyệt.
5. Phát hành; cập nhật trợ giúp tiếng Việt (bản mới của trang "Làm việc với PDF" cho ứng dụng riêng).

## Kiểm tra
- **Beta:** trong 8 tuần, không có lỗi chữ ký nào bị báo sai thành hợp lệ, không làm hỏng tệp nào, không token nào bị khóa vì ứng dụng. Tỉ lệ sập dưới 1 lần trên 500 lần mở tệp (theo báo cáo của người dùng).
- **Hồ sơ clean-room và giấy phép:** đủ và được người kiểm ký duyệt.
- **Tiêu chí v1** trong `plan.md`: đạt hết.

## Rủi ro
| Rủi ro | Khả năng × tác động | Giảm thiểu |
|---|---|---|
| Quét tương đồng ra trùng lặp thật | Thấp × Cao | Viết lại đoạn đó bằng một người nhóm B khác, theo đặc tả; quét lại |
| Cơ quan dùng beta gặp sự cố với văn bản thật | Trung bình × Cao | Luôn ghi ra bản sao; HST Office vẫn có sẵn để quay về |
| Hồ sơ quyền tác giả không đủ cho phần AI viết | Trung bình × Trung bình | Lưu đặc tả, quyết định và bản duyệt của người; hỏi luật sư |

## Quay lui
- Beta: gỡ ứng dụng; HST Office vẫn mở PDF như cũ.
- Sau phát hành: đưa manifest về bản trước. Bước thanh ghi phía HST Office có tùy chọn quay về trình xem trong HST Office.
