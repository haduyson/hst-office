# Số trang tối đa mở được tệp .docx trên HST Office 1.0.4

Ngày 2026-12-04. Không đổi mã, không gộp, không bump VERSION. Bản đo là HST Office 1.0.4 chính thức (`HSTOffice_1.0.4_Win_x86-64_en-US_vi.msi`, SHA256 `c04fc8f0…`, khớp `SHA256SUMS` đã công bố), giải nén dạng ảnh quản trị (`msiexec /a`) trên từng máy, không cài đặt. Không dùng bản đã cài sẵn (HST5 và HST3 đang có 1.0.5.100; HST1 1.0.3.10000; HST4 1.0.4.10000).

## Kết quả

Thời gian tính bằng giây hoặc phút. "Mở" là thời gian `loadComponentFromURL` trả về. "Dàn trang xong" là thời gian tới khi `PageCount` trả về sau khi cửa sổ đã rảnh (xem giới hạn). "Không phản hồi" là tổng thời gian Windows báo "Not responding" và chuỗi dài nhất.

| Cỡ | Loại | Tệp | Máy | Mở | Dàn trang xong | Trang đếm được | RAM đỉnh | Không phản hồi (tổng / dài nhất) | Lưu .docx | PDF trang cuối |
|---|---|---|---|---|---|---|---|---|---|---|
| 5 000 | A chữ thuần | 2,5 MB | HST5 | 4,5 s | 102 s | 4 931 | 445 MB | 16,5 s / 5,6 s | 3,5 s | Có (35 KB), Ctrl+End 3,0 s |
| 20 000 | A chữ thuần | 10,2 MB | HST3 | 11,6 s | 159 s | 19 721 | 874 MB | 66,4 s / 5,5 s | 9,6 s | Có (40 KB), Ctrl+End 104 s |
| 70 000 | A chữ thuần | 35,6 MB | HST5 | 27,4 s | 573 s | 69 006 | 1 462 MB | 225 s / 5,8 s | 32,8 s | Chưa đo |
| 70 000 | A chữ thuần | 35,6 MB | HST1 | 30,1 s | 601 s | 69 006 | 1 704 MB | 83 s / 5,7 s | 35,0 s | Chưa đo |
| 5 000 | B hỗn hợp | 3,0 MB | HST5 | 27,7 s | 152 s | 5 019 | 656 MB | 52,7 s / 5,6 s | 11,7 s | Có (52 KB), footer cuối "5019" đúng |
| 20 000 | B hỗn hợp | 11,9 MB | HST3 | 109 s | Chưa xong | 11 008 (tại 1 145 s, chưa phải tổng) | 1 422 MB | 26,8 s / 5,4 s | 388 s | Không: Ctrl+End chưa xong sau 19 phút, ca bị ngắt |
| 70 000 | B hỗn hợp | 41,4 MB | HST4 | 367 s | Chưa xong sau 30 phút | - | 2 770 MB | 126 s / 5,9 s | - | Không |
| 70 000 | B hỗn hợp | 41,4 MB | HST3 | 376 s | Chưa xong sau 30 phút | - | 2 760 MB | 26,3 s / 5,0 s | - | Không |

Kết luận: tối đa khoảng 20 000 trang chữ thuần mở dùng được (dàn trang khoảng 2,7 phút, Ctrl+End và PDF trang cuối đều có). 69 006 trang chữ thuần mở được nhưng chậm (dàn trang khoảng 10 phút, RAM đỉnh 1,5–1,7 GB). Tệp hỗn hợp chỉ đo chắc tới 5 000 trang; 20 000 trang hỗn hợp chưa dàn xong sau 19 phút và 70 000 trang hỗn hợp chưa xong sau 30 phút.

## Phát hiện chính

- **Trang vượt 65 535 mở được.** Tệp chữ thuần 69 006 trang mở và dàn trang trên hai máy khác nhau, số trang trùng nhau. Chưa có số đo nào xác nhận đánh số trang đúng vượt 65 535: tệp chữ thuần không có trường số trang, còn tệp hỗn hợp 70 000 trang chưa xong. Đây là khoảng trống chính của báo cáo.
- **Không có treo kéo dài.** Trong mọi ca, chuỗi "Không phản hồi" dài nhất là khoảng 6 giây. Tổng thời gian phản hồi kém cao hơn, nhưng bị chia thành nhiều đoạn ngắn.
- **Dàn trang tệp hỗn hợp chậm hơn chữ thuần nhiều.** Ở 20 000 trang, chữ thuần mất 159 s, hỗn hợp mất hơn 1 145 s và chưa xong. Nguyên nhân chưa được xác định (bảng, ảnh, mục lục, đánh số trang đều có mặt trong tệp hỗn hợp).
- **Bộ đếm trang của harness có thể là số tạm.** Với B 20 000, `PageCount` trả 11 008 trang sau 1 145 s, trong khi tỉ lệ đơn vị/trang của B 5 000 cho khoảng 20 000 trang. Đây là số trang đã dàn tại thời điểm đo, không phải tổng. Với A 5 000 và A 20 000, số của harness khớp số của bước Ctrl+End.
- **Nhận phím và thông báo tệp lớn chưa đo đáng tin.** Xem giới hạn 1 và 2.

## Tệp đo

Mọi tệp do script Python tự viết (không lấy dữ liệu thật), A4, Times New Roman 13 pt, văn bản tiếng Việt sinh ngẫu nhiên.

- A (chữ thuần): đoạn văn ~120 từ, không tiêu đề, bảng, ảnh, số trang. 17 391 / 69 565 / 243 478 đoạn cho 5 000 / 20 000 / 70 000 trang mục tiêu. Số trang thực tế là 4 931 / 19 721 / 69 006 (lệch -1,4 % đến -0,3 %).
- B (hỗn hợp): tiêu đề Heading 1/2/3, mục lục tự động (trường TOC có số trang lưu sẵn do bộ sinh ước lượng, chưa cập nhật), bảng có tiêu đề, bullet, số trang ở chân trang, vài ảnh nhỏ (480×320, một ảnh mỗi 2 000 đơn vị). Tệp 5 000 trang đếm được 5 019 trang.
- Ảnh tệp nằm ở `/tmp/claude-0/-home-office/0cc921e8-9cf4-4aee-9b85-cac626fcb52b/scratchpad/fx/` (A-5000p.docx, A-20000p.docx, A-70000p.docx, B-5000p.docx, B-20000p.docx, B-70000p.docx).

## Giới hạn đo

1. **Màn hình HST5 và HST3 có hộp thoại sao lưu OneDrive ("Protect your files and memories").** Khi chụp màn hình, cả hai máy đều hiện hộp thoại này che toàn bộ màn hình, không phải cửa sổ HST Office. Tôi không bấm gì trên hộp thoại (việc chọn sao lưu thuộc về chủ máy). Vì vậy số phím, cuộn và gõ đo trên HST5 và HST3 không đáng tin, và kiểm tra thông báo "tài liệu lớn" chưa làm được. HST1 và HST4 không chụp màn hình nên không biết có hộp thoại tương tự.
2. **Số đo độ trễ gõ phím** (`typing_median`, `typing_max`) của harness phụ thuộc cửa sổ nhận phím. Tôi không dùng chúng làm kết luận. Ca A 70 000 trên HST5 có độ trễ gõ tới 20 s khi đang dàn trang; HST1 cho 10 s. Đây là các số tham khảo.
3. **Cuộn và Ctrl+End** là lệnh `.uno:GoToEndOfDoc`, không phải phím thật. Thời gian Ctrl+End đo bằng lệnh này.
4. **Khoảng dừng 30 phút**: mọi ca đều có mốc 30 phút. B 70 000 (HST4, HST3) dừng ở 30 phút trong bước harness. Probe Ctrl+End của B 70 000 trên HST1 bị dừng ở 30 phút. Probe Ctrl+End của B 20 000 trên HST3 bị dừng ở 30 phút sau khi ca harness và probe đã chạy cùng lúc hết thời hạn ca (ca tổng 50 phút, ngắt tự động ở 20 phút của probe).
5. **Bước lưu .docx** do harness làm, tệp lưu chưa được mở lại để kiểm tra số trang.
6. **Harness lưu tệp sau khi gõ thử** (`--interact`): có thể đã thêm vài ký tự vào đầu tệp trước khi đếm trang. Không đo lại.
7. **Máy chưa khởi động lại:** HST5 và HST3 khởi động 2026-12-04 lúc 9:32 và 9:39 (đúng yêu cầu). HST1 khởi động 2026-11-28 14:51 và HST4 khởi động 2026-11-28 16:45 (coordinator không yêu cầu khởi động lại hai máy này, nên không làm).
8. **Số lượng ca.** Mỗi cỡ chỉ đo một lần. Hai máy HST5 và HST1 cho cùng số trang 69 006 và thời gian dàn trang 573 s và 601 s, nên sai số giữa máy đủ nhỏ để tin số trang. Thời gian chi tiết cần thêm lần đo để xác nhận.

## Khóa và dọn dẹp

- HST5 và HST3: dùng `console_lock.py` (bản trong `/data/hst-agents/debugger-calc-black/rw/tests/realwin/`, vì repo chưa có tệp này). Khóa desktop của hst-office-ba trên HST5 cũng được lấy và nhả.
- HST1 và HST4: dùng `hst-console-lock.ps1` (owner `tester-docx`), vì `console_lock.py` chỉ hỗ trợ HST3 và HST5. Tệp `/data/hst-locks/hst4-priority` (của lead, 2026-11-28) chưa được đụng tới.
- Đã xóa thư mục `D:\hst-test\large-open` (tệp thử, bộ cài admin image, fixture, kết quả) và các script phụ tôi đẩy vào `C:\hst-test\ps` trên cả bốn máy. Lúc kiểm tra cuối, cả hai khóa console đều rảnh. Không chạm `D:\hst-build` trên HST4.
- Kết quả gốc (jsonl và PDF trang cuối) đã kéo về `/tmp/claude-0/-home-office/0cc921e8-9cf4-4aee-9b85-cac626fcb52b/scratchpad/results/`.

## Câu hỏi còn mở

1. Chủ máy có muốn dọn hộp thoại OneDrive "Protect your files" trên HST5 và HST3, hoặc cho phép đo lại trên màn hình trống không?
2. Vì sao dàn trang tệp hỗn hợp chậm gấp nhiều lần chữ thuần ở 20 000 trang (159 s so với hơn 1 145 s)? Cần thêm bước gỡ lỗi hoặc đo theo từng thành phần (bảng, ảnh, mục lục, trường số trang).
3. Đánh số trang đúng vượt 65 535 trang chưa được chứng minh. Cần một tệp hỗn hợp đo được đến hết (dài hơn 30 phút cho mỗi ca) hoặc một tệp chữ thuần có trường số trang ở chân trang.
4. Thông báo "tài liệu lớn" có hiện trước khi mở không? Chưa đo được, vì cần ảnh chụp màn hình không bị hộp thoại che.
5. Có nên bổ sung `console_lock.py` và các tệp đi kèm vào repo (`tests/realwin/`)? Hiện chỉ có trong worktree của agent khác.
6. Có nên khởi động lại HST1 và HST4 để đồng bộ với HST5 và HST3 cho đợt đo sau?

Status: DONE_WITH_CONCERNS
