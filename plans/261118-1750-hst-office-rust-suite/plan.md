---
title: "Chuyển HST Office sang lõi Rust, thay LibreOffice từng ứng dụng"
description: "Lộ trình bỏ hẳn LibreOffice: chuẩn bị tới 1.0.4, viết mã từ T0 = ngày phát hành 1.0.4, PDF → Slides → Sheets → Writer, nhân lực chủ yếu là tác tử AI."
status: pending
priority: P1
effort: "[Đoán] 24–42 tháng từ T0 tới khi bỏ LibreOffice"
branch: main
tags: [rust, hst-core, clean-room, migration, ai-agents]
created: 2026-11-18
updated: 2026-11-22
---

# HST Office trên lõi Rust

**Kết quả cần đạt.** HST chuyển hẳn từ C++/LibreOffice sang Rust. Bốn ứng dụng mã đóng dựng từ Cargo workspace riêng tư `hst-core`, theo thứ tự **HST PDF → HST Slides → HST Sheets → HST Writer**. Mỗi app đạt cổng thì thay phần tương ứng của bộ hiện hành. **Khi Writer Rust đạt cổng thì bỏ hẳn LibreOffice.** Mỗi app có bản Việt mặc định và bản Anh đầy đủ. Trong lúc chuyển, bộ HST Office nền LibreOffice vẫn được vá lỗi và bảo mật, và nhận tệp/lệnh mà app Rust chưa làm được.

**Nhân lực.** Chủ yếu là tác tử AI: Claude (Opus, Fable) và Codex CLI (`gpt-6.2-astra`). Chủ dự án duyệt. Vai, phòng sạch, rủi ro pháp lý và các bước bắt buộc có người thật nằm ở [mô hình vận hành tác tử](agent-operating-model.md).

Bắt đầu giao việc ở [danh mục gói](work-packages.md). Tra một tính năng beta1–1.0.3 theo ID trong [bảng ánh xạ 205 dòng](inventory-mapping.csv). Số pha là mã chủ sở hữu, không bắt chạy tuần tự.

| Pha | Đầu ra và điểm giao |
|---|---|
| [00 · Chuẩn bị trước T0](phase-00-pre-t0-preparation.md) | Đặc tả, kho mẫu, thiết kế crate và hợp đồng, phiếu việc, hồ sơ pháp lý. Không viết mã, không dùng máy build sản phẩm. |
| [01 · Nền móng](phase-01-foundation.md) | Repo, đồ thị crate, CI, phòng sạch, kho mẫu, bộ đo, IME và bằng chứng giấy phép. |
| [02 · Nền tảng](phase-02-platform.md) | Hợp đồng model, OOXML, chữ/phông, render/xuất PDF, lệnh, ribbon/4g, i18n, profile và dịch vụ desktop. |
| [03 · PDF và Draw](phase-03-pdf-draw.md) | Dùng [tám pha PDF đã lập](../261118-1700-hst-pdf-standalone/plan.md). Một HST PDF cho Xem/Ký, Sửa rồi Vẽ. |
| [04 · Slides](phase-04-slides.md) | PPTX, trình chiếu, người trình bày, mẫu HST và PDF có lớp chữ. |
| [05 · Sheets](phase-05-sheets.md) | XLSX, chọn bộ tính, mảng động, Flash Fill, biểu đồ, in và hàm tiếng Việt. [Khoảng trống 530 hàm](../261118-1734-excel-function-gap/report.md) |
| [06 · Writer](phase-06-writer.md) | DOCX phân trang theo Word, trộn thư, NĐ30, công thức toán, trích dẫn, chuyển mã, theo dõi sửa đổi. |
| [07 · Công cụ dùng chung, VBA và add-in](phase-07-cross-app.md) | Hàm Việt, toán, OCR, VBA theo tầng Excel → Word → UserForm, rồi .xlam/.dotm và XLL UDF. |
| [08 · Cùng tồn tại và bỏ LibreOffice](phase-08-migration.md) | Cài cạnh, chuyển giao, việc phía bộ cũ trong các bản 1.0.x, thí điểm, bỏ LibreOffice sau cổng Writer. |

## Phạm vi đã chốt

- **Giấy phép** (18/11 18:37): mã HST dùng `LicenseRef-HST-Proprietary`. Thư viện ngoài được dùng: MIT, Apache-2.0, BSD-2/3-Clause, ISC, Zlib, Unicode-3.0, OFL-1.1 (chỉ phông) và MPL-2.0 khi dùng nguyên, không sửa. Cấm GPL/LGPL/AGPL và cấm chép mã LibreOffice. Sinh notices bên thứ ba tự động (cargo-about) và kiểm trong gói thật.
- **Bộ hiển thị PDF:** PDFium hay hayro chọn bằng phép thử S2 ở G0, không loại trước.
- **Module HST trong patch** được tác giả gốc tách ra tệp độc lập, có quét tương đồng (18/11 18:37). Dù tách được, chuyển C++ sang Rust vẫn đi qua đặc tả.
- **UI:** ribbon v3, Bảng tin HST 360–960 px, KeyTips, tùy chỉnh, Sử dụng gần đây cục bộ. Kiểm vi/en cho giao diện, công cụ nghiệp vụ và định dạng số/ngày.
- **Không telemetry:** không thu sự kiện sử dụng, mã cài đặt hay số lượt banner (X-016, I-015 đã loại). Chỉ báo sập khi người dùng xem trước và bấm Gửi.

**Ngoài phạm vi:** lõi LibreOffice/UNO trong binary mới, 3D, Fontwork, điều khiển biểu mẫu và media của Draw. COM/VSTO, Office Web Add-ins, Power Query. Web và cộng tác trực tuyến. Mobile: quyết định 18/11 18:37 và 18:43 (mobile trước, bốn app riêng trên cửa hàng) **chưa bị hủy** nhưng mâu thuẫn về thời gian với mục tiêu bỏ LibreOffice của 22/11; bản này lập đường desktop và chờ câu hỏi 1. Khi có trả lời, thêm pha mobile với phiếu và cổng riêng. Mọi crate lõi vẫn phải biên dịch được cho WASM, iOS và Android để không đóng đường mobile.

## Lịch có điều kiện

**T0 là ngày HST Office 1.0.4 thực sự phát hành.** Từ 22/11/2026 tới T0 chỉ làm [việc chuẩn bị pha 00](phase-00-pre-t0-preparation.md). Mốc dưới đây tính **tích lũy từ T0**. Tất cả là [Đoán], dựa trên năng lực tác tử ở [mô hình vận hành](agent-operating-model.md#năng-lực-và-cách-ước-lịch): 4–8 phiên B song song, 25–35% sức giữ cho bộ 1.0.x, chủ dự án duyệt 1–2 giờ/ngày. Cột "phần không nén được" là thời gian chờ người, máy và thí điểm mà thêm tác tử không rút ngắn được.

| Mốc sau T0 | Tác tử AI [Đoán] | Phần không nén được | Điều kiện chuyển |
|---|---|---|---|
| G0, nền tảng đủ cho PDF | tuần 3–6 | Phiên token S3, gõ tay S1 trên máy thật | Mẫu, nguồn quyền, IME và sáu spike PDF có kết quả thực. Chủ dự án ký G0. |
| PDF v1 Xem/Ký | tháng 4–8 | Beta 8 tuần ở 3–5 đơn vị (theo kế hoạch PDF) | Token thật, cài cạnh, preview/booklet, thí điểm đạt. **Thay trình xem PDF của bộ cũ.** |
| PDF v1.1 / v1.2 Sửa | tháng 6–10 / 9–14 | Oracle Adobe, AcroForm, ký dài hạn | Trang/quyền rồi chữ Việt, đối tượng, AcroForm, LTV. |
| Slides v1 | tháng 8–14 | PowerPoint thật, máy chiếu, beta 8 tuần (đề xuất) | PDF v1 đã đạt. **Thay Impress.** |
| PDF v2 Vẽ | tháng 12–20 | Mẫu Draw/ODG | **Thay Draw.** Không đảo thứ tự v1 của các app. |
| Sheets v1 | tháng 12–22 | Excel thật, mẫu kế toán, beta 8 tuần (đề xuất) | Slides v1 đã đạt. Bộ tính đã chọn, VBA V0 bảo toàn macro, hàm Việt đạt. **Thay Calc.** |
| VBA Excel V1 | tháng 16–28 | Tệp macro thật của cơ quan | Host Excel trên giao dịch Sheets. Mở tệp có macro không tự chạy. |
| Writer beta | tháng 20–36 | Word thật, mẫu NĐ30, beta 8 tuần (đề xuất) | Sheets v1 đã đạt. Phân trang, toán, trộn thư đạt. |
| **Cổng Writer v1 = bỏ hẳn LibreOffice** | tháng 24–42 | Hai chu kỳ ổn định, thử trên máy không có LibreOffice, biên bản đơn vị | Điều kiện ở [pha 08](phase-08-migration.md#bỏ-hẳn-libreoffice) nằm trong cổng Writer. **Thay Writer và gỡ LibreOffice.** |
| VBA Word V2 / UserForm V3 | tháng 24–40 / 30–48 | Tệp macro Word/form thật | Sau mô hình Writer. Xem câu hỏi 5 về tệp macro khi đã bỏ LibreOffice. |
| Add-in VBA / XLL UDF | tháng 36–54 / 42–60 | Add-in thật của đơn vị | .xlam/.dotm sau V3. XLL sau add-in VBA. |

So với bản 18/11 (Writer tháng 66–108 với 2–3 dev), lịch rút khoảng ba lần nhờ chạy song song, nhưng độ bất định cao hơn vì chưa có số đo tác tử viết mã Rust mới. **Cổng hiệu chỉnh:** sau G0, PDF v1 và Slides v1, đo phiếu/ngày, tỷ lệ trả lại, thời gian chờ lab và phát hiện tương đồng, rồi lập lại lịch và chủ dự án xét lại phạm vi/ngân sách. Nếu giữ mobile trước theo quyết định 18/11 (câu hỏi 1), mỗi app cộng thêm 3–6 tháng trước bản desktop nếu làm theo từng app, hoặc lùi cổng Writer 18–30 tháng nếu làm cả bốn app mobile trước [Đoán].

## Đồ thị phụ thuộc

```mermaid
flowchart LR
    Z["00: chuẩn bị (tới 1.0.4)"] --> T["T0: phát hành 1.0.4"]
    T --> F["01: CI, mẫu, phòng sạch"]
    F --> C["02: hợp đồng và desktop"]
    C --> H["08: cài cạnh, việc bộ cũ 1.0.x"]
    C --> P["03: PDF v1"]
    H --> P
    P --> E["PDF v1.1, v1.2, v2"]
    P --> L["04: Slides v1"]
    L --> S["05: Sheets v1"]
    S --> W["06: Writer v1"]
    C --> V["07: hàm Việt, hst-ovba"]
    V --> S
    C --> M["07: công thức toán"]
    M --> W
    S --> X["07: VBA Excel"]
    X --> Y["07: VBA Word"]
    W --> Y
    Y --> U["07: UserForm"]
    U --> A["07: add-in rồi XLL"]
    W --> R["08: bỏ hẳn LibreOffice"]
    E --> R
```

Mũi tên giữa các bản v1 là cổng phát hành. Hợp đồng và fixture của app kế tiếp được làm trước khi có chủ riêng. Điều phối chỉ giao gói triển khai khi điều kiện đầu vào trong danh mục đã đạt.

## Nghiệm thu và rủi ro

| App | Điều kiện tối thiểu để phát hành và thay phần tương ứng của bộ cũ |
|---|---|
| PDF | Không chữ ký sai nào báo hợp lệ. 100% kết luận mẫu đối chứng khớp Adobe và công cụ nhà nước đã chỉ định. Ký gia tăng không đổi tiền tố, mẫu token/AES đạt. Cổng ảnh, hiệu năng, in, Explorer, sách gấp, thí điểm ở pha 03. Sửa/Vẽ có cổng riêng. |
| Slides | PowerPoint mở lại không yêu cầu sửa, giữ master/media/chart và phần không sửa. Phát media không sập/treo. Người trình bày đúng màn hình. Chữ Việt trong PDF tìm và chép được. |
| Sheets | 100% ca tiền/điểm bắt buộc đúng sau Excel tính lại. Bảo toàn công thức và phần lạ. Spill, Ctrl+E, VND/USD và 5 hàm Việt đạt khi VBA tắt. Đúng số trang in trên mẫu cố định font. |
| Writer | Word mở, sửa tiếp được. Dòng ký/ngắt trang/hàng bảng/footnote đúng mẫu chuẩn. Không mất đoạn, revision, OMML/OLE, VML hay trường trộn thư. |

Cổng chung: 0 hỏng tệp/mất dữ liệu âm thầm, 0 mất dấu IME, vi/en đầy đủ, glyph và trợ năng trên máy thật, ribbon đạt luật v3, bộ cài có chữ ký, đã kiểm quyền và quét tương đồng sạch, đường cũ mở được trong thời gian cùng tồn tại, có biên bản phục hồi. Mẫu thiếu oracle hoặc phép thử bị bỏ qua chưa đủ để thông qua.

| Rủi ro | Mức | Cách xử lý |
|---|---|---|
| Mã LibreOffice lọt vào qua trí nhớ mô hình hoặc rò container | Cao × Cao | Container B không mount vùng cũ, nhật ký chỉ-thêm, quét tương đồng mỗi PR, chuỗi mồi, duyệt mẫu ngẫu nhiên, luật sư duyệt giao thức. Xem [rủi ro pháp lý](agent-operating-model.md#rủi-ro-pháp-lý-khi-không-có-người-độc-lập). |
| Không có người độc lập, mã AI có thể không được bảo hộ | Trung bình × Cao | Bảo vệ bằng bí mật kinh doanh và hợp đồng, lưu dấu vết đóng góp của người, ý kiến luật sư trước PDF v1. |
| Chủ dự án là nút thắt duyệt | Cao × Trung bình | Duyệt theo cổng và mẫu ngẫu nhiên, không duyệt từng PR. Soát mã khác họ mô hình làm lớp đầu. |
| Máy lab, token, Office thật dùng chung với 1.0.x | Cao × Trung bình | Lịch lab trong P-11, ưu tiên phát hành 1.0.x, phiên token đặt trước. |
| Bỏ LibreOffice khi VBA Word/UserForm/add-in chưa có | Trung bình × Cao | Câu hỏi 5. Mặc định đề xuất giữ đường đọc và bảo toàn macro, công bố rõ phần chưa chạy được. |
| Thay font sai trang, biểu đồ/macro mất khi lưu | Trung bình × Cao | Kiểm ảnh, ngữ nghĩa, mở lại bằng Office. Từ chối ghi và chuyển giao trước khi mất dữ liệu. |
| API đổi làm hỏng nhiều nhánh song song | Trung bình × Trung bình | Hợp đồng trước, merge queue chạy lại trên trunk, giới hạn số phiếu đang mở. |

## Liên hệ với 1.0.4

1.0.4 giữ A3, A4 và B (chủ dự án quyết định giữ, 22/11). Những việc 1.0.4 nên làm để chuẩn bị cho Rust:
- **A3 (tách sửa đổi HST khỏi LibreOffice):** mỗi đợt tách ghi kèm đặc tả hành vi (P-05). Catalog dịch HST riêng vi/en là đầu vào trực tiếp cho `hst-i18n`. Tệp HST độc lập giúp P-04 tách module và kiểm quyền.
- **Tiện ích OCR:** viết dạng phần mở rộng có lõi nhận dạng trung lập (thư viện hoặc tiến trình riêng, giao tiếp dữ liệu JSON, không phụ thuộc UNO), mã theo `LicenseRef-HST-Proprietary`, mô hình có giấy phép thương mại. Lớp tích hợp UNO mỏng. Bộ Rust dùng lại lõi qua `hst-ocr` ([pha 07](phase-07-cross-app.md#ocr-mang-từ-104-sang)).
- **Chỉ đọc (A6), lỗi cập nhật macOS (A8), design token của lớp áo giao diện:** ghi thành ca kiểm kê bổ sung (P-10) và đặc tả cho `hst-update`, `hst-shell`.
- Tính năng mới của 1.0.x từ nay viết thành module HST riêng với móc mỏng (khuyến nghị S0 ở [synthesis](../261118-1615-office-core-replacement-research/synthesis.md)).

## Đối chiếu và lịch sử sửa

Bảng ánh xạ giữ đúng thứ tự và đủ 205 ID của [CSV gốc](../261118-1615-office-core-replacement-research/feature-inventory.csv), SHA-256 `1287c7e86a4805fd57dfbd5709dc2893478b51a14480bc933ea480ac62369b9a`.
- 18/11: bản đầu, [phản biện](red-team-review.md).
- 18/11 18:40: [brief vòng 2](revision-brief.md) và [vòng 3](revision-brief-r3.md) không được áp dụng (`codex-run-r2.log` chỉ có một dòng). Bản 22/11 áp dụng quyết định giấy phép, PDFium, tách module và tách crate `hst-ovba`. Phần mobile để ở câu hỏi 1.
- 22/11: chuyển hẳn sang Rust, T0 = 1.0.4, cùng tồn tại, nhân lực tác tử AI. [Phản biện Codex và xử lý](codex-redteam-r4-disposition.md).

## Chủ dự án cần chốt

1. **Mobile:** quyết định 22/11 (bỏ LibreOffice khi Writer đạt cổng) có thay quyết định 18/11 "làm mobile trước" không? Nếu không, mobile đi trước theo từng app hay cả bốn app?
2. **Pháp lý:** có thuê luật sư duyệt giao thức phòng sạch trước G0 và kiểm 20 mẫu trước PDF v1 không? (Phần cấp lại giấy phép đã có trả lời: 22/11 13:30 chủ dự án quyết định bỏ AGPL, mã HST chuyển sang `LicenseRef-HST-Proprietary` từ 1.0.4; còn thiếu văn bản ký chính thức nếu luật sư yêu cầu.)
3. **Nguồn lực có người:** ai giữ token và dự phiên ký, ai cấp máy macOS Intel/arm64, giấy phép Word/Excel/PowerPoint, chứng thư Authenticode/Apple, và hạn mức chi phí API tác tử mỗi tháng?
4. **Mẫu và chuẩn ký:** đơn vị nào cấp mẫu (PDF đã ký, tệp macro, holdout) và thí điểm, công cụ kiểm chữ ký nhà nước/CA nào làm chuẩn, SubFilter mặc định nào?
5. **Phạm vi khi gỡ LibreOffice:** những tác vụ nào được chấp nhận chưa làm được trong bộ Rust lúc cổng Writer (chạy macro Word/UserForm/add-in, OXT, ODF/`.odb` phức tạp), cùng việc bỏ X-006, X-010, X-027, I-017, I-018 và chính sách E-023 (trợ lý AI gửi gì, đồng ý thế nào)?
6. **Khóa cập nhật:** bộ Rust dùng khóa Ed25519 mới hay khóa hiện hành với namespace riêng, và ai duyệt xoay/thu hồi?
