---
title: "HST PDF độc lập: ứng dụng đầu tiên trên lõi HST (Rust)"
description: "HST PDF v1 ngang bản hiện tại (xem, tìm, in, ký token, ký gia tăng) viết mới clean-room bằng Rust, không phụ thuộc LibreOffice"
status: pending
priority: P1
effort: "G0 6–8 tuần; tới v1 thêm 6–8 tháng (đội 2–3 dev + AI agent)"
branch: main
tags: [hst-pdf, rust, new-core, pades, pkcs11, clean-room, ribbon-v3]
created: 2026-11-18
---

# HST PDF độc lập (lõi HST, Rust)

Trạng thái: **chờ duyệt**. Chỉ là kế hoạch; chưa có mã, chưa build gì. **Ngày T0 = ngày HST Office 1.0.3 phát hành.** Trước T0 không dùng VM103, HST4, HST5 hay hàng đợi build (quyết định 4 của chủ sở hữu).

## Kết quả mong muốn
HST PDF là ứng dụng riêng, mã đóng (`LicenseRef-HST-Proprietary`), cài cạnh HST Office. v1 ngang bản HST PDF hiện có:
- xem, ảnh thu nhỏ, tìm có dấu, chép chữ, in;
- hiển thị kết quả kiểm chữ ký;
- ký số có hình chữ ký và ảnh con dấu, bằng USB token, tệp .pfx hoặc kho chứng thư Windows;
- ký gia tăng nhiều lần; nút "Sửa trong HST Draw" chuyển sang HST Office; gắn kiểu tệp .pdf.

Giao diện: ribbon v3, Bảng tin HST, KeyTips, tiếng Việt, nhận diện HST. Các crate lõi không phụ thuộc UI, để Sheets/Writer dùng lại.

## Không làm trong v1
Sửa nội dung trang, OCR, cộng tác, bản web, bản di động. Ký LTV (B-LT/B-LTA) và các tính năng ở bảng dưới được làm sau v1.

| Tính năng | Mốc |
|---|---|
| Xem, ảnh thu nhỏ, tìm, chép, in, mở tệp mã hóa (mật khẩu người dùng) | v1 |
| Kiểm chữ ký (adbe.pkcs7.detached, ETSI.CAdES.detached), nhiều bản sửa | v1 |
| Ký: token PKCS#11, CNG + CryptoAPI CSP cũ, Keychain, .pfx; hình chữ ký NĐ30 mẫu B; ảnh chữ ký/con dấu; dấu thời gian TSA (B-T) | v1 |
| Ký gia tăng, giữ mã hóa gốc, tôn trọng quyền /P | v1 |
| Sửa trong HST Draw, gắn kiểu tệp, cập nhật, Bảng tin HST, AccessKit | v1 |
| Xoay, xóa, sắp lại trang; gộp và tách tệp | v1.1 |
| Đặt hoặc gỡ mật khẩu | v1.1 |
| Chú thích (tô sáng, ghi chú, gạch); điền biểu mẫu AcroForm | v1.2 |
| Kiểm PDF/A (báo cáo), ký LTV (DSS, OCSP/CRL) | v1.2 |
| Xuất PDF/A từ ảnh hoặc tệp khác; so sánh hai bản | sau v1.2 |

## Các pha
| Pha | Nội dung | Thời gian (sau T0) | Phụ thuộc | Tệp |
|---|---|---|---|---|
| 01 | G0-A: repo, clean-room, bộ mẫu, khung đo, số nền | tuần 1–2 | T0 | [phase-01](phase-01-g0a-foundation-cleanroom-samples.md) |
| 02 | G0-B: 6 phép thử (spike) và quyết định đi tiếp | tuần 2–8 | 01 | [phase-02](phase-02-g0b-spikes-go-no-go.md) |
| 03 | Lõi xem: mô hình PDF, render, chữ, khung ứng dụng, ribbon | tháng 3–4 | 02 đạt | [phase-03](phase-03-core-viewing.md) |
| 04 | Kiểm chữ ký và hiển thị | tháng 3–4 (song song với 03 từ tuần thứ 3) | 03 (crate mô hình) | [phase-04](phase-04-signature-validation.md) |
| 05 | Ký: kho khóa, PAdES, hình chữ ký, ký gia tăng, TSA | tháng 4–6 | 04 | [phase-05](phase-05-signing.md) |
| 06 | In, gắn kiểu tệp, chuyển giao HST Office, cập nhật, bộ cài | tháng 5–7 | 03 | [phase-06](phase-06-print-integration-installer.md) |
| 07 | Beta tại 3–5 cơ quan, rà clean-room, giấy phép, phát hành v1 | tháng 7–9 | 04, 05, 06 | [phase-07](phase-07-beta-hardening-release.md) |
| 08 | Sau v1: trang, gộp/tách, mật khẩu, chú thích, biểu mẫu, PDF/A, LTV | tháng 9–14 | 07 | [phase-08](phase-08-post-v1-features.md) |

v1 dự kiến vào khoảng **T0 + 8 đến 10 tháng**. Với đội 2 dev thì tính theo mốc cuối; với đội 3 dev thì có thể sớm hơn chừng 1 tháng. Mọi con số là ước đoán, sẽ chỉnh lại khi có tốc độ đo được ở pha 03.

## Đồ thị phụ thuộc
- T0 → 01 → 02. Pha 02 phải được chủ sở hữu duyệt quyết định đi tiếp.
- Sau 02, pha 03 làm trước. Pha 04 bắt đầu sau khi crate `hst-pdf-model` đọc được bản sửa và ByteRange.
- 04 → 05: phần ký dùng lại bộ đọc CMS và bộ kiểm để tự kiểm chữ ký vừa ký.
- 03 → 06. Pha 07 cần 04, 05 và 06 đều xong.
- Phân quyền sở hữu tệp: mỗi crate chỉ có một pha làm chủ (xem từng pha). Hai pha chạy song song không cùng sửa một crate.

## Tiêu chí nghiệm thu v1
1. Bộ mẫu vàng: mọi trang khác ảnh tham chiếu Adobe dưới ngưỡng ở pha 02. Không có tệp nào làm chương trình sập hay treo quá 10 giây.
2. Ma trận chữ ký:
   - kết luận khớp Adobe Reader và công cụ kiểm của nhà nước trên 100 % tệp mẫu;
   - không có trường hợp nào chữ ký sai bị báo là hợp lệ;
   - chữ ký HST tạo ra được Adobe và công cụ kiểm của nhà nước công nhận, với mỗi loại token đã thử.
3. Ký gia tăng: các byte cũ giữ nguyên (sha256 của phần đầu tệp không đổi), chữ ký trước vẫn hợp lệ, kể cả với tệp AES chỉ có mật khẩu chủ.
4. Bộ gõ: 0 ký tự mất hoặc lặp trên toàn bộ ma trận IME.
5. Ribbon: mọi luật v3 cho 0 lỗi ở 9 bề rộng; banner 360–960 × 96, không bao giờ ẩn; KeyTips hoạt động.
6. Hiệu năng: đạt ngưỡng trong bảng ở pha 02, đo trên cùng máy với HST PDF 1.0.3 và Adobe Reader.
7. Pháp lý:
   - `cargo deny check` sạch, không có giấy phép copyleft;
   - quét tương đồng không có phát hiện nào chưa được giải thích;
   - nhật ký clean-room đầy đủ;
   - có tệp THIRD_PARTY_NOTICES.
8. CI xanh trên Linux, Windows và macOS; bộ cài đã ký số (Authenticode, Apple notarization).

## Chiến lược kiểm thử (chi tiết ở từng pha)
| Lớp | Nội dung | Chạy ở |
|---|---|---|
| Đơn vị và thuộc tính | Bộ đọc PDF, CMS, ByteRange (proptest), bộ dàn ribbon | CI GitHub: Linux, Windows, macOS |
| Fuzz | Bộ đọc PDF, CMS, mã hóa (cargo-fuzz) | CI hằng đêm (Linux) |
| Tích hợp ký | SoftHSM2, PKI thử nghiệm, `.pfx`; kiểm chéo bằng `pdfsig` và pyHanko | CI ba hệ điều hành |
| Visual diff | Bộ tổng hợp trên CI. Bộ vàng chạy trên máy nội bộ, không đưa lên GitHub | CI và máy đo |
| Ma trận chữ ký | So kết luận với Adobe và công cụ nhà nước; bất biến "không bao giờ hợp lệ sai" | Máy đo (pha 04, 05) |
| Ma trận bộ gõ | 3 hệ điều hành × các bộ gõ × Telex/VNI, phím bấm bằng scan code | HST4, HST5, máy Mac, Linux (pha 02, lặp lại ở 03, 05, 07) |
| Ribbon | `ribbon_v3_rules` trên dump bố cục, 9 bề rộng × 4 tỉ lệ | CI |
| Hiệu năng | `perf-probe` so với HST 1.0.3 và Adobe | Máy đo (pha 02, 07) |
| Clean-room | Nhật ký đọc của agent, quét k-gram, chuỗi và định danh; `cargo deny`; scancode | CI và trước mỗi mốc |

## Rủi ro lớn nhất
1. **Bộ gõ trên toolkit tự vẽ** (cao × cao): thử cả hai toolkit ngay từ G0 và chặn tiến độ nếu không đạt (pha 02).
2. **Chữ ký không được công cụ nhà nước công nhận** (trung bình × cao): thử cả hai SubFilter và dùng token thật từ G0.
3. **Thiếu người đủ điều kiện clean-room** (cao × cao): tuyển dev mới cho nhóm B; AI agent chạy với deny rule; người kiểm clean-room độc lập.
4. **Báo chữ ký hợp lệ sai** (thấp × rất cao): bất biến, fuzz, rà soát độc lập (pha 04).
5. **Tranh máy với 1.0.3** (cao nếu vi phạm): mọi việc gắn với T0; trước T0 chỉ làm việc giấy tờ không cần máy (xin mẫu, pháp lý).

## Nguyên tắc bắt buộc
- **Clean-room:** người cài đặt không đọc mã C++ của LibreOffice, kể cả thân diff trong `patches/`. Chi tiết ở pha 01.
- **Token thật:** chỉ dùng khi chủ sở hữu đồng ý và có mặt. Không tác tử nào tự đăng nhập token hay nhập PIN. Kiểm thử tự động dùng SoftHSM2.
- **Tài liệu thật của cơ quan:** không chép nội dung hay danh tính người ký vào kế hoạch, báo cáo, issue hay CI công khai.

## Tài liệu
- Ghi chú nghiên cứu, phiên bản crate và giấy phép (kiểm tra 18/11/2026): [research-notes.md](research-notes.md).
- Đầu vào:
  - `plans/261118-1615-office-core-replacement-research/synthesis.md`;
  - đặc tả ribbon v3: `/data/hst-agents/ribbon-103-redesign/claude-final/de-xuat-chot-v3.md`.

## Câu hỏi cho chủ sở hữu
Xem cuối [research-notes.md](research-notes.md#câu-hỏi-cho-chủ-sở-hữu). Các câu chặn tiến độ:
- quy mô đội;
- ngày T0;
- danh sách công cụ kiểm chữ ký của nhà nước dùng để nghiệm thu;
- máy macOS dùng để đo;
- xác nhận HST PDF dùng ribbon có banner.
