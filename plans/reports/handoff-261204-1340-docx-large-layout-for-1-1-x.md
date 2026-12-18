# Ghi chú cho HST Office 1.1.x: dàn trang tệp .docx rất dài (đã gặp ở 1.0.x)

Ngày 2026-12-04. Nguồn: `plans/reports/tester-261204-1130-docx-max-pages.md` (đo trên 1.0.4 chính thức), `plans/reports/debugger-261113-1625-large-file-open-ship.md`, `plans/reports/debugger-261114-1150-large-text-layout.md`. Chủ dự án (Telegram 328): gỡ lỗi để 1.0.6; chuyển ghi chú này cho 1.1.x để không mắc phải.

## Điều đã đo (1.0.4, Windows, 28 lõi, tệp .docx do script sinh)
- Chữ thuần: 5 000 trang mở 4,5 s, dàn trang xong 102 s; 20 000 trang mở 11,6 s, 159 s; 69 006 trang mở 27–30 s, dàn trang 573–601 s, RAM 1,5–1,7 GB. Số trang trùng nhau trên hai máy.
- Hỗn hợp (Heading 1/2/3, mục lục tự động, bảng, bullet, số trang chân trang, vài ảnh): 5 000 trang mở 27,7 s, dàn trang 152 s; 20 000 trang mở 109 s, chưa dàn xong sau 19 phút (PageCount tạm 11 008 tại 1 145 s); 70 000 trang mở 367–376 s, chưa xong sau 30 phút, RAM 2,8 GB.
- Không có treo cứng: chuỗi "Không phản hồi" dài nhất ≈ 6 s; tổng thời gian kém phản hồi có thể tới 225 s ở 70 000 trang chữ thuần vì chia nhiều đoạn ngắn.
- Chưa chứng minh được đánh số trang đúng vượt 65 535 (tệp chữ thuần không có trường số trang; tệp hỗn hợp 70 000 chưa xong). Từ 1.0.3 có sửa tràn số ở 65 535 trang, chưa có phép kiểm đo được tới cùng.

## Nguyên nhân nghi ngờ (chưa chứng minh)
- Dàn trang docx không có layout cache nên chi phí gần O(đoạn × trang) (`SwLayHelper::CheckInsert` không điền trước trang khi không có cache; xem debugger-261113-1625). Ước lượng phân trang (A) từng được đề xuất, chưa làm.
- Với tệp hỗn hợp, chi phí nhân thêm bởi bảng (mỗi hàng/ô dàn riêng, bảng tách trang), mục lục và trường số trang (cập nhật lặp khi số trang thay đổi), ảnh nội tuyến. Cần đo theo từng thành phần: sinh các biến thể chỉ có bảng / chỉ có ảnh / chỉ có TOC / chỉ có số trang ở chân trang.

## Tệp thử và cách đo
- Tệp ở `/data/hst-agents/docx-large-pages-261204/`: `A-5000p/20000p/70000p.docx` (chữ thuần), `B-…` (hỗn hợp), kèm `results/` (jsonl và PDF trang cuối). Tệp do script Python sinh, A4, Times New Roman 13 pt, văn bản tiếng Việt ngẫu nhiên; tệp B có TOC với số trang lưu sẵn ước lượng chưa cập nhật.
- Harness đo: `/data/hst-agents/debugger-calc-black/` (mở bằng `loadComponentFromURL` qua UNO, đo thời gian trả về; "dàn trang xong" = `PageCount` ổn định khi cửa sổ rảnh; RAM đỉnh bằng working set; chuỗi "Không phản hồi" bằng `IsHungAppWindow`). Mỗi ca giới hạn 30 phút. Chạy từng ca một trên mỗi máy, qua khóa console.
- Giới hạn của phép đo: mỗi cỡ chỉ đo một lần; độ trễ gõ và cuộn trên HST5/HST3 không đáng tin vì hộp thoại sao lưu OneDrive che màn hình lúc đó (đã dọn); thông báo "tài liệu lớn" chưa kiểm được.

## Đề xuất cho 1.1.x
1. Đưa phép đo này vào kiểm thử hiệu năng (ca A 20 000 trang ≤ 3 phút; ca B 5 000 trang ≤ 3 phút làm ngưỡng cảnh báo).
2. Tách từng thành phần của tệp B để tìm thành phần làm dàn trang chậm gấp nhiều lần.
3. Công bố số trang tối đa chỉ cho tài liệu chữ thuần cho đến khi có số đo của tài liệu có bảng/ảnh.
4. Thêm một ca đo đánh số trang đúng > 65 535 với tệp có trường số trang ở chân trang.
