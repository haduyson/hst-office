# 00 · Chuẩn bị trước T0 (từ 22/11/2026 tới ngày phát hành 1.0.4)

## Bối cảnh

T0 là ngày HST Office 1.0.4 thực sự phát hành (quyết định 22/11/2026). Trước T0 không viết mã sản phẩm Rust, không dùng máy build sản phẩm (khe build, HST4/HST5, runner phát hành) cho bộ Rust. Chỉ làm việc trên giấy và dữ liệu: đặc tả, kho mẫu, thiết kế crate và hợp đồng, phiếu việc. Việc chuẩn bị dùng chung tác tử với 1.0.4 nên **không được chiếm chỗ của 1.0.4**: khi hai bên tranh nhau, 1.0.4 được ưu tiên.

Vai theo [mô hình vận hành tác tử](agent-operating-model.md). Mọi đầu ra ghi trong thư mục kế hoạch này hoặc repo `hst-specs` (tạo ở P-01), không ghi vào repo HST Office.

## Danh sách việc

| ID | Việc | Ai làm | Điều kiện xong (quan sát được) | Phụ thuộc |
|---|---|---|---|---|
| P-01 | Thiết kế giao thức phòng sạch và container B: danh sách mount, proxy allowlist, HOME rỗng, auditd/fanotify, chuỗi mồi, bộ lọc đặc tả, định dạng gói ký. Dựng thử container trên máy chủ dev bằng công cụ sẵn có (podman, auditd), ngoài hạ tầng build sản phẩm (khe build, hàng đợi build, HST4/HST5), **không biên dịch mã sản phẩm** | Claude Opus viết, Codex Astra soát | Tệp `clean-room-protocol.md` trong `hst-specs`. Bản chạy thử chứng minh: đọc `/home/office` và tệp mồi bị từ chối, log auditd ghi đủ, transcript lưu vào kho chỉ-thêm | — |
| P-02 | Hồ sơ cho luật sư: giao thức P-01, bảng rủi ro pháp lý, câu hỏi về quyền tác giả của mã AI và cấp lại giấy phép AGPL/MPL cho tệp HST tự viết | Claude soạn, chủ dự án gửi và quyết | Có ý kiến bằng văn bản của luật sư về giao thức và mẫu văn bản cấp lại giấy phép. Nếu chưa thuê kịp: chủ dự án ghi chấp nhận rủi ro *quy trình* có hạn (trước PDF v1 công khai phải có luật sư). Chấp nhận rủi ro không thay được quyền còn thiếu của tệp | P-01 |
| P-03 | Kiểm quyền tác giả: liệt kê tệp HST tự viết (Python `extensions/**`, module C++ HST trong patch, dữ liệu, mẫu, phông, biểu tượng) kèm `git log` tác giả và giấy phép hiện tại. Đề xuất danh sách cấp lại `LicenseRef-HST-Proprietary` | Claude Opus (bên A, vùng cũ) | Bảng theo ID kiểm kê và theo tệp, lưu chứng từ (tác giả, hợp đồng người đóng góp nếu có). Chủ dự án ký văn bản cấp lại cho các dòng đủ chứng cứ. Dòng thiếu chứng cứ ghi "đặc tả lại" | — |
| P-04 | Tách module HST khỏi patch (quyết định 18/11 18:37): xuất các module HST tự viết đang chỉ nằm trong `.patch` (lõi ribbon-custom 4g, `hstwordmerge`, bộ đọc MTEF5, HST PDF viewer) ra tệp độc lập có SPDX và lịch sử | Làm trong A3 của 1.0.4, bởi tác tử bảo trì thay mặt HST là tác giả gốc (mã do tác tử viết theo chỉ đạo của chủ dự án). Chủ dự án duyệt. Phía Rust chỉ kiểm hồ sơ | Mỗi module có tệp độc lập, hash, SPDX `LicenseRef-HST-Proprietary`, quét tương đồng với mã LibreOffice bằng 0 phát hiện chưa giải thích. Đây là đầu vào để bên A viết đặc tả, **không** đưa thẳng vào container B | P-03 |
| P-05 | Đặc tả trích từ A3 của 1.0.4: mỗi đợt A3 dời mã HST ra tệp riêng thì ghi kèm một đặc tả hành vi ngắn (đầu vào, đầu ra, ca thử, ID kiểm kê) | Tác tử làm A3 (vai A). Codex soát | Mỗi đợt A3 đã nhập có tệp đặc tả trong `hst-specs/a3/<đợt>.md`, liên kết ID kiểm kê. Không chậm A3 quá 10% thời gian [Đoán] | A3 của 1.0.4 |
| P-06 | Đặc tả ưu tiên cho PDF và nền tảng: xem/tìm/in/ký từ HST PDF viewer chạy như hộp đen, kiểm chữ ký theo ISO 32000-2 và ETSI EN 319 142, nhận diện token từ dữ liệu `data/hst/pkcs11-modules.json`, luật ribbon v3, IME, chuẩn tiếng Việt | Claude Opus (A). Codex soát. Chủ dự án ký hash gói chữ ký số | Gói đặc tả qua bộ lọc P-01, có vector vào/ra và ca phản ví dụ, đã ký | P-01 |
| P-07 | Kho mẫu: schema manifest, mẫu giấy đồng ý, quy tắc khử danh tính, chia holdout 20%. Xin mẫu PDF ký thật (≥ 40, ≥ 5 CA), 60 PDF xem, 120 XLSX, 100 DOCX, 40 PPTX, tệp macro | Claude soạn schema và thư xin mẫu. Chủ dự án liên hệ đơn vị | Schema và quy trình đã duyệt. Có ít nhất lô PDF đầu tiên kèm đồng ý. Mẫu thật nằm ngoài Git, chỉ trên máy lab | — |
| P-08 | Thiết kế crate và hợp đồng trên giấy: bản đồ crate, luật tầng, chữ ký trait/kiểu chính dạng Markdown, chính sách lỗi, `deny.toml` dạng văn bản theo danh sách giấy phép 18/11 18:37. Mọi crate lõi phải biên dịch được cho WASM và iOS/Android (giữ đường mobile mở, xem câu hỏi 1) | Claude Opus. Fable cho điểm khó. Codex soát | ADR cho từng crate có bên dùng và test hợp đồng dự kiến. Không có vòng phụ thuộc (kiểm bằng sơ đồ). `hst-ovba` tách khỏi `hst-vba` | P-06 một phần |
| P-09 | Phiếu việc: chuyển F-*, G0/*, PL-* và PDF-* trong [danh mục gói](work-packages.md) thành phiếu có lease, đầu vào, DoD và test target. Mẫu phiếu cho tác tử B | Điều phối (S0) | Backlog của G0 và PDF v1 đủ để giao ngay ngày T0. Mỗi phiếu ≤ 5 ngày tác tử [Đoán] | P-08 |
| P-10 | Kiểm kê bổ sung 1.0.4: các tính năng mới của 1.0.4 (chỉ đọc A6, OCR, sửa A8, catalog HST tách riêng của A3) thành ID mới trong tệp riêng | Claude | Bản nháp trước T0 theo phạm vi 1.0.4 đã chốt; chốt lại theo tag 1.0.4 tại T0 (không chặn T0). Tệp `inventory-addendum-1-0-4.csv` cùng cột với bảng 205 dòng. Bảng 205 dòng không đổi | Phạm vi 1.0.4 |
| P-11 | Danh mục lab và tài khoản: máy, giấy phép Office, token, chứng thư, runner CI, lịch dùng chung với 1.0.x | Claude soạn, chủ dự án xác nhận | Bảng ai giữ cái gì, ngày có. Ghi rõ chỗ còn thiếu | — |
| P-12 | Kịch bản spike G0 trên giấy: ma trận IME S1, tiêu chí renderer S2 (PDFium và hayro), phiên token S3, ribbon S4, gói cài S5, hiệu năng S6 | Claude Opus. Codex soát | Mỗi spike có bước, số đo, ngưỡng go/no-go và người thật cần có mặt | P-06 |
| P-13 | Số đo năng lực: ghi phiếu/ngày, tỷ lệ bị trả lại, thời gian chờ lab của 1.0.4 để hiệu chỉnh lịch | Điều phối | Bảng số đo tuần đưa vào báo cáo T0 | — |

## Điều kiện để bắt đầu T0

- 1.0.4 đã phát hành: tag, SHA, bộ cài đã ký được ghi làm mốc chuẩn.
- P-01, P-06 (phần PDF), P-08, P-09, P-12 xong. P-02 có ý kiến luật sư hoặc quyết định chấp nhận rủi ro của chủ dự án.
- Đầu vào G0 đã có và ghi số cụ thể: số PDF ký **đã có quyền** (mục tiêu 40, ≥ 5 CA, có mẫu dương), số PDF xem (mục tiêu 60), công cụ kiểm chữ ký đối chứng đã chọn, người giữ token và người gõ IME có tên, ngày lab đã xác nhận (P-07, P-11). T0 không lùi vì thiếu mẫu; nếu thiếu, dự báo G0 dời theo ngày có đủ đầu vào.
- Việc chưa xong không chặn T0 nếu không thuộc đường của G0, nhưng phải ghi người nhận và hạn.

## Rủi ro và quay lui

- **1.0.4 kéo dài:** T0 lùi theo. Việc chuẩn bị không đổi, chỉ thêm thời gian. Không bắt đầu viết mã Rust sớm để bù.
- **Tác tử chuẩn bị chiếm sức của 1.0.4:** điều phối tạm dừng P-*, trừ P-05 vốn đi cùng A3.
- **Đặc tả bị nhiễm** (có mã LibreOffice): gói bị loại, bên A khác viết lại. Không có gì phải gỡ vì chưa có mã B.
- Quay lui toàn bộ pha này chỉ là bỏ tài liệu. Không chạm sản phẩm 1.0.x.
