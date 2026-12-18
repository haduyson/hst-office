Đã hoàn thành kế hoạch cho `hst-core` theo thứ tự **PDF → Slides → Sheets → Writer**. Mỗi ứng dụng có cổng phát hành riêng và đường chuyển về HST Office hiện hành khi chưa thể mở, sửa hoặc lưu tệp an toàn.

Đã đối chiếu **205/205 tính năng**, mỗi ID xuất hiện đúng một lần. Có 6 mục tái sử dụng, 36 mục chuyển mã, 126 mục viết lại từ đặc tả, 30 mục xây mới và 7 mục đánh dấu bỏ. Trong 7 mục này, 2 mục đo mức sử dụng đã bị loại theo quyết định của chủ dự án, 5 mục còn chờ xác nhận.

Lịch cho đội 2–3 người và đội 5 người đều tính từ T0 và có nhãn `[Đoán]`. Kế hoạch giữ PDFium làm đối chứng trong phòng thử. Việc chọn IronCalc hay tự viết bộ tính phụ thuộc vào kết quả Excel thật và quyền phân phối toàn bộ thành phần, kể cả dữ liệu CLDR.

**11 tệp đã viết**

| Tệp | Nội dung |
|---|---|
| [plan.md](/home/office/plans/261118-1750-hst-office-rust-suite/plan.md) | Chỉ mục 108 dòng, lịch T0, đồ thị phụ thuộc, cổng phát hành và quyết định còn mở |
| [work-packages.md](/home/office/plans/261118-1750-hst-office-rust-suite/work-packages.md) | Gói việc 1–5 ngày tác tử, quyền ghi, đầu vào, phép thử, reviewer và hàng đợi nhập mã |
| [inventory-mapping.csv](/home/office/plans/261118-1750-hst-office-rust-suite/inventory-mapping.csv) | Ánh xạ 205 ID sang pha, crate, hành động và ghi chú nghiệm thu |
| [phase-01-foundation.md](/home/office/plans/261118-1750-hst-office-rust-suite/phase-01-foundation.md) | Workspace, phòng sạch, CI, kho mẫu, đo hiệu năng và bộ kiểm IME |
| [phase-02-platform.md](/home/office/plans/261118-1750-hst-office-rust-suite/phase-02-platform.md) | Hợp đồng dùng chung, ribbon v3, vi/en, dịch vụ desktop, phiên bản và giấy phép crate |
| [phase-03-pdf-draw.md](/home/office/plans/261118-1750-hst-office-rust-suite/phase-03-pdf-draw.md) | Tích hợp tám pha PDF hiện có, bổ sung Sửa, Vẽ, Explorer preview và xuất sách gấp |
| [phase-04-slides.md](/home/office/plans/261118-1750-hst-office-rust-suite/phase-04-slides.md) | PPTX, trình chiếu, vòng đời media và xuất PDF có lớp chữ |
| [phase-05-sheets.md](/home/office/plans/261118-1750-hst-office-rust-suite/phase-05-sheets.md) | XLSX, khảo sát 530 hàm Excel, mảng động, Flash Fill và hàm Việt |
| [phase-06-writer.md](/home/office/plans/261118-1750-hst-office-rust-suite/phase-06-writer.md) | DOCX, phân trang, NĐ30, trộn thư, phương trình, trích dẫn và theo dõi sửa đổi |
| [phase-07-cross-app.md](/home/office/plans/261118-1750-hst-office-rust-suite/phase-07-cross-app.md) | Công cụ tiếng Việt, MathType, VBA theo tầng và add-in |
| [phase-08-migration.md](/home/office/plans/261118-1750-hst-office-rust-suite/phase-08-migration.md) | Cài cạnh, chuyển giao tài liệu, đổi mặc định, quay lui và nghỉ hưu bộ cũ |

**Các câu hỏi chủ dự án cần chốt**

1. Tag nào xác lập T0? Ai phụ trách đặc tả, triển khai phòng sạch, kiểm độc lập và cấp máy có Microsoft Office để đối chứng?
2. Đơn vị nào cung cấp bộ mẫu có quyền sử dụng, giữ USB token và xác nhận danh sách CA, TSA, công cụ kiểm chữ ký nhà nước?
3. HST có thể cấp lại quyền cho những module Python/C++, mẫu, phông và biểu tượng nào?
4. Bộ Rust dùng khóa cập nhật Ed25519 mới hay giữ khóa hiện hành với manifest riêng? Ai phụ trách ký, xoay và thu hồi khóa?
5. Có duyệt bỏ X-006, X-010, X-027, I-017, I-018 không? Khách hàng cần OXT, giao diện cũ hoặc tích hợp SharePoint sẽ được hỗ trợ theo tuyến nào?
6. E-023 được phép gửi nội dung nào tới nhà cung cấp AI, với cơ chế đồng ý nào?
7. Chủ dự án duyệt phạm vi biểu đồ và hiệu ứng v1, ngưỡng nghiệm thu, đơn vị thí điểm và thời hạn duy trì bộ cũ như thế nào?