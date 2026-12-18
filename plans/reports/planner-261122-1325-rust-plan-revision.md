# Sửa kế hoạch "HST Office trên lõi Rust" theo quyết định 22/11/2026

Kế hoạch: /home/office/plans/261118-1750-hst-office-rust-suite/plan.md (status `pending`, updated 2026-11-22, `ak plan validate` đạt). Không sửa mã, không build, không commit.

## Những gì đã đổi

- **Mục tiêu và T0.** Chuyển hẳn sang Rust, đích cuối là không còn LibreOffice. T0 = ngày phát hành 1.0.4 (trước là 1.0.3). Mỗi app Rust đạt cổng thì thay phần tương ứng. **Cổng Writer v1 chính là cổng gỡ LibreOffice**, gồm hai chu kỳ ổn định và thử trên máy không có LibreOffice.
- **Tệp mới `agent-operating-model.md`.** Thay giả định đội 2–5 dev bằng tác tử: chủ dự án duyệt cổng; Claude Opus làm bên A (đặc tả); Codex `gpt-6.2-astra` làm bên B chính, Claude phiên sạch làm phụ; người soát khác họ mô hình; Fable cố vấn. Phòng sạch có ba vùng (cũ / trao đổi đặc tả / container B):
  - container B không mount `/home/office` hay `/data`, HOME rỗng (không có bộ nhớ tác tử, vốn chứa dữ kiện về LibreOffice), danh tính API tách theo vùng;
  - có nhật ký chỉ-thêm, chuỗi mồi, quét tương đồng k=12/k=20 đã hiệu chuẩn, và cổng cách ly ở G0;
  - nói thẳng rủi ro pháp lý và cách giảm: chủ dự án hoặc luật sư duyệt mẫu ngẫu nhiên 5% (tối thiểu 10 PR/tháng), luật sư kiểm 20 mẫu trước PDF v1;
  - liệt kê bảy loại bước bắt buộc có người thật.
- **Tệp mới `phase-00-pre-t0-preparation.md`.** Việc chuẩn bị P-01..P-13, ghi ai làm, điều kiện xong và điều kiện vào T0.
- **Cùng tồn tại (pha 08).** Thêm LG-01..LG-06: các thay đổi phía bộ cũ phát hành trong 1.0.x (nhường liên kết `.pdf` và preview handler, updater không giành lại liên kết, chuyển giao ngược, xuất profile, bản 1.0.x cuối). Bảo trì bộ cũ giữ 25–35% năng lực.
- **Liên hệ 1.0.4.**
  - A3 ghi kèm đặc tả cho từng đợt (P-05) và tách module HST ra khỏi patch (P-04).
  - OCR có lõi trung lập: không dùng UNO, giao tiếp JSON, mã HST đóng. Bộ Rust dùng lại lõi này qua crate `hst-ocr`.
  - A6, A8 và design token đi vào bảng kiểm kê bổ sung.
- **Áp dụng quyết định 18/11 chưa từng được đưa vào.** Brief vòng 2 và vòng 3 chưa chạy (`codex-run-r2.log` chỉ có một dòng). Bản này đã đưa vào:
  - danh sách giấy phép mới (Unicode-3.0, OFL-1.1 cho phông, MPL-2.0 dùng nguyên) kèm cargo-about;
  - PDFium là ứng viên ngang hayro ở phép thử S2;
  - tách module HST khỏi patch;
  - tách crate `hst-ovba` để gỡ vòng VBA;
  - chuyển feed banner sang `hst-update`;
  - bảng đổi tên crate so với kế hoạch PDF gốc;
  - CI kiểm WASM, iOS và Android cho mọi crate lõi.
- **Bảng ánh xạ.** Vẫn đủ 205/205 ID, đúng thứ tự CSV gốc. Sửa 11 dòng:
  - X-053, W-026, M-009, M-010 đổi sang `port-if-export-else-respec`;
  - E-020 chuyển sang `hst-update`, V-002 và V-003 sang `hst-ovba`;
  - cập nhật ghi chú của X-016, I-015, X-028, X-033.
- **Phản biện Codex.** Chạy `gpt-6.2-astra`, chế độ chỉ đọc, xhigh, được 14 góp ý. Nhận hết, riêng R2 và R13 nhận một phần. Đã bác lập ngay lộ trình mobile và bác coi câu hỏi mobile là đã chốt, vì hai quyết định ngày 18/11 và 22/11 mâu thuẫn về thời gian. Chi tiết ở `codex-redteam-r4-disposition.md`, log ở `codex-redteam-r4.log` (đã kiểm, không chứa bí mật).

## Lịch mới (tích lũy từ T0, đều là [Đoán])

| Mốc | Tháng sau T0 |
|---|---|
| G0 | tuần 3–6 |
| PDF v1 Xem/Ký (thay trình xem PDF) | 4–8 |
| PDF v1.1 / v1.2 | 6–10 / 9–14 |
| Slides v1 (thay Impress) | 8–14 |
| PDF v2 Vẽ (thay Draw) | 12–20 |
| Sheets v1 (thay Calc) | 12–22 |
| Writer beta | 20–36 |
| **Cổng Writer v1 = gỡ LibreOffice** | 24–42 |
| VBA Excel / Word / UserForm | 16–28 / 24–40 / 30–48 |
| Add-in VBA / XLL | 36–54 / 42–60 |

Cơ sở tính: 4–8 phiên B, mỗi phiên làm 2–3 "ngày tác tử" trong một ngày lịch, ra 3–10 phiếu nhập trunk mỗi ngày. Chủ dự án duyệt 1–2 giờ/ngày. Các khoảng không nén được (token, beta, Office thật, đơn vị thí điểm) được cộng riêng. Lịch đo lại sau G0, PDF v1 và Slides v1. Nếu giữ mobile trước, mỗi app cộng 3–6 tháng, hoặc cổng Writer lùi 18–30 tháng.

## Việc chuẩn bị trước T0

| ID | Việc | Ai làm |
|---|---|---|
| P-01 | Giao thức phòng sạch, dựng thử container B trên máy dev | Opus viết, Codex soát |
| P-02 | Hồ sơ pháp lý | Claude soạn, chủ dự án quyết |
| P-03 | Kiểm quyền tác giả theo tệp | Opus, chủ dự án ký |
| P-04 | Tách module HST khỏi patch (trong A3) | Tác tử 1.0.x, chủ dự án duyệt |
| P-05 | Đặc tả trích từ A3 | Tác tử làm A3 |
| P-06 | Đặc tả ưu tiên cho PDF và nền tảng | Opus, chủ dự án ký gói chữ ký số |
| P-07 | Kho mẫu | Claude soạn, chủ dự án xin mẫu |
| P-08 | Thiết kế crate và hợp đồng trên giấy | Opus, Fable, Codex soát |
| P-09 | Lập phiếu việc cho G0 và PDF v1 | Điều phối |
| P-10 | Bảng kiểm kê bổ sung 1.0.4 | Claude |
| P-11 | Danh mục lab và tài khoản | Claude soạn, chủ dự án xác nhận |
| P-12 | Kịch bản spike G0 | Opus, Codex soát |
| P-13 | Đo năng lực tác tử | Điều phối |

Điều kiện vào T0:
- 1.0.4 đã phát hành;
- xong P-01, P-06 (phần PDF), P-08, P-09 và P-12;
- có ý kiến luật sư, hoặc chủ dự án chấp nhận rủi ro quy trình có thời hạn;
- đầu vào G0 có số cụ thể: mẫu đã có quyền, người giữ token và người gõ IME có tên, ngày lab.

## Câu hỏi còn mở (6)

1. Quyết định ngày 22/11 có thay quyết định 18/11 "làm mobile trước" không? Nếu không, mobile đi trước theo từng app hay cả bốn app?
2. Có thuê luật sư (duyệt giao thức trước G0, kiểm 20 mẫu trước PDF v1) không? Chủ dự án có ký cấp lại giấy phép cho Python AGPL và module C++ do HST tự viết không?
3. Ai giữ token, ai cấp máy macOS, giấy phép Office và chứng thư ký? Hạn mức chi phí API cho tác tử mỗi tháng là bao nhiêu?
4. Đơn vị nào cấp mẫu và tham gia thí điểm? Dùng công cụ kiểm chữ ký và CA nào làm chuẩn, SubFilter mặc định nào?
5. Khi gỡ LibreOffice, chấp nhận những tác vụ nào chưa làm được (chạy macro Word, UserForm, add-in, OXT, ODF/`.odb` phức tạp)? Có duyệt bỏ X-006, X-010, X-027, I-017, I-018 không, và chính sách cho E-023 là gì?
6. Khóa cập nhật dùng Ed25519 mới hay khóa cũ với namespace riêng? Ai duyệt xoay và thu hồi khóa?
