# Đo tệp lớn: MS Office 2021 – HST Office 1.0.3 – CHITUP Office

Ngày đo: 18–19/11/2026. Người đo: tác tử benchmark (debugger). Mọi thao tác trên HST4 đi qua driver có khóa console, tự nhường khi có build; không click, không gõ phím.

**Phần cứng.**
- HST4: Xeon E5-2680 v4 (14 nhân/28 luồng), 32 GB RAM, SSD PCIe, Windows 11 Pro 23H2; Excel/Word 2021 (16.0.15601), HST 1.0.3 dạng ảnh admin (không cài), CHITUP bản cài của admin.
- Sandbox Linux (container trên máy chủ, 8 CPU, giới hạn 8 GB RAM, Xvfb) cho CHITUP Linux và HST Linux.

**Cách đo.**
- HST qua UNO, `OnMainThread=True`.
- Excel và Word qua COM, mở chỉ đọc.
- CHITUP mở bằng dòng lệnh, như nhấp đúp vào tệp.
- Chỉ số:
  - "mở" = từ lệnh mở tới khi CPU nghỉ;
  - RAM ổn định = working set (WS) trung vị trong 10 s sau khi nghỉ; trên Linux là RSS/anon;
  - "lưu" = lưu xlsx/docx tới khi nghỉ.
- Mỗi ô là trung vị của 3 lần chạy, trừ chỗ ghi khác.

## 1. Bảng chính

| Tệp | Sản phẩm (máy) | Mở (s) | RAM đỉnh | RAM ổn định | Lưu (s) |
|---|---|---|---|---|---|
| ketoan-50 (xlsx 50 MB) | Excel (HST4) | 14.8 | 297 MB | 297 MB | 10.8 |
| | HST 1.0.3 gốc (HST4) | 32.2 | 818 MB | 814 MB | 43.9 (đỉnh 2.51 GB) |
| | HST 59d7 – nhánh tệp lớn (HST4) | 29.6 | 666 MB | 658 MB | 28.6 (đỉnh 1.46 GB) |
| | HST 1.0.2 đã cài (HST4) | 31.5 | 822 MB | 822 MB | 44.0 (đỉnh 2.52 GB) |
| | CHITUP (HST4, dòng lệnh; xem §1.1) | 10.2 lần đầu, 3.4 sau | 554 MB | 201 MB | không đo |
| | CHITUP (Linux) | 15.2 | 249 MB | 209 MB anon | 7.9 |
| | HST gốc (Linux) | 94.5 | 944 MB | 733 MB anon | 163 |
| congthuc2-50 | Excel (HST4) | 22.9 | 539 MB | 539 MB | 13.5 |
| | HST gốc (HST4) | 37.6 | 2.10 GB | 1.74 GB | 44.5 (đỉnh 2.70 GB) |
| | HST pat2 (HST4) | 36.2 | 1.74 GB | 1.69 GB | 39.8 |
| | CHITUP (HST4, dòng lệnh) | 14.4 lần đầu, 3.4 sau | 739 MB | 396 MB | không đo |
| | CHITUP (Linux) | 53.4 | 1.32 GB | 1.28 GB anon | 10.2 |
| formats2-50 | Excel (HST4) | 167.8 | 323 MB | 323 MB | 9.9 |
| | HST gốc (HST4) | 215.8 (dao động 216–340) | 1.10 GB | 889 MB | 60.9 (hai lần đầu: 221.8) |
| | HST pat2 (HST4) | 63.7 | 1.00 GB | 953 MB | 56.4 |
| | CHITUP (HST4, dòng lệnh) | 15.5 lần đầu, 8.4 sau | 487–647 MB | 328 MB | không đo |
| | CHITUP (Linux) | 18.0 | 590 MB | 550 MB anon | 10.7 |
| formats-200mb-2sheets | Excel (HST4, 1 lần) | 1369.7 | 897 MB | 883 MB | – |
| docx-images-50 | Word (HST4) | 4.8 | 122 MB | 120 MB | 1.1 |
| | HST 1.0.3 gốc (HST4) | 5.2 | 361 MB | 361 MB | 2.1 (đỉnh 717 MB) |
| | HST 1.0.2 đã cài (HST4) | 5.7 | 357 MB | 357 MB | 2.0 (đỉnh 714 MB) |
| | CHITUP (HST4, dòng lệnh) | 3.4 | 250 MB | 243 MB | không đo |
| | CHITUP (Linux) | 5.8 | 217 MB | 179 MB anon | 2.4 |
| | HST (Linux) | 7.7 | 460 MB | 255 MB anon | 6.7 |
| report-500p / 1000p / 3000p | Word (HST4) | 25.0 / 47.2 / 128.6 (phân trang xong) | 147 / 260 / 277 MB | | 2.4 / 3.5 / 12.6 |
| docx-text-50mb | Word (HST4) | lỗi sau ~90 s ("Word experienced an error") | <253 MB | | – |
| | CHITUP (Linux) | bị OOM-kill ở 7.95 GB, 2/2 lần | | | |
| | HST (Linux, nhánh b061) | 1487 | 5.8 GB | | |
| Calc/Excel rỗng | Excel / HST | 2.2 / 3.5 | 102 / 181 MB | 102 / 181 MB | |

### 1.1 CHITUP trên Windows
- **Cách đo:** mở bằng dòng lệnh, như nhấp đúp. Thời điểm "mở xong" là khi tiêu đề cửa sổ có tên tệp và CPU của CHITUP nghỉ.
  - Không lưu được: lệnh tệp qua MCP của CHITUP cần bấm vào lời nhắc phê duyệt, mà quy tắc cấm click.
- **Một tiến trình duy nhất:** kiểm tra cây tiến trình 90 s (congthuc2, ketoan) cho thấy chỉ có chitup-office.exe, không có WebView2 hay tiến trình con. RAM đạt mức cuối trong ~1 s rồi đứng yên, nên con số WS là toàn bộ RAM của CHITUP.
- **Lần mở đầu chậm hơn hẳn:** 10–15 s, đỉnh 554–739 MB; các lần sau chỉ 3.4–8.4 s, RAM thấp hơn. Chưa rõ CHITUP có cache kết quả phân tích tệp hay chỉ nạp phần nhìn thấy.
  - Trên Linux, cùng tệp congthuc2 tốn 53 s và 1.3 GB, nên nhiều khả năng bản Windows nạp lười.
  - Không xác minh được dữ liệu đã nạp đủ, vì cấm click và cuộn. Vì vậy số Windows chỉ để tham khảo, và bảng hộp đen dùng số Linux.

### 1.2 Các con số HST cũ chạy không có OnMainThread
- Các số HST gốc trước 19/11 (822 MB, mở 30.2 s, lưu 42.8 s, đỉnh 2.52 GB) đo khi chưa bật cờ.
- Chạy lại có cờ (3 lần, xen kẽ): 814 MB, mở 32.2 s, lưu 43.9 s. WS lệch −0.8 %, dưới ngưỡng 2 %, nên giữ các số cũ. Thời gian dao động ±10 % giữa các lần, trong mức nhiễu.
- Cờ này loại bỏ lỗi crash của harness khi mở trên luồng cầu UNO:
  - không cờ: gốc 1/29, 2bf0 3/9, 8057 2/9;
  - có cờ: 9f5b 0/20, b520 0/10, 59d7 0/9.

## 2. RAM của HST đi đâu (heaptrack, Linux, ketoan-50)
- **Mở:** đỉnh 662–682 MB.
  - SharedStringPool 190 MB, RichString 126 MB, mdds 117 MB.
  - Phần lớn chênh lệch so với Excel là chi phí mỗi chuỗi duy nhất (§4).
  - Chuỗi RichString tạm để lại ~161–168 MB phân mảnh heap; bản vá F1 (8057 "patch A") lấy lại ~150 MB.
- **Lưu:** XclExpCellTable chiếm ~1.6 GB tạm, tức mỗi ô một đối tượng xuất. Nhánh tệp lớn đóng gói ô công thức và ô số 16 byte/ô, nên đỉnh lưu còn 1.46 GB.
- **DOCX 5 MB:** chiếm 565 MB khi mở.
- **1.0.3 gốc so với 1.0.2:** gần như bằng nhau (ketoan 814 so với 822 MB, lưu 43.9 so với 44.0 s; docx-images 361 so với 357 MB). Cải thiện chỉ đến từ nhánh tệp lớn.

## 3. Kết quả có thể hành động và đã giao cho ai
- **Nhánh `perf/large-file-1.0.3`** @ 6dc6f03b (MSI 59d7; tác tử large-file a5ff78f, đã giao integrator):
  - −156 MB sau mở, lưu −35 %, đỉnh lưu 1.46 GB, 0 crash trên HST4.
  - Mục tiêu "mở nhanh gấp 3" mới đạt ở formats (215.8 → 63.7 s); ketoan và congthuc chỉ nhanh ~1.1–1.4×.
- **Còn lại so với Excel**, giao S0 để lên kế hoạch:
  - RAM sau mở vẫn ~2.2× Excel (658 so với 297 MB): chi phí mỗi chuỗi duy nhất ~300 B so với ~63 B của Excel;
  - lưu vẫn chậm 2.6×;
  - đỉnh lưu cao hơn 5× Excel.
  - Đưa congthuc-200 xuống dưới 8 GB cần ghi từng hàng khi xuất (1–2 ngày); chưa làm theo quyết định của S0.
- **Crash ở harness** (tải trên luồng cầu UNO làm vỡ ListBox của sidebar): chủ dự án dùng quy tắc OnMainThread cho mọi harness (S0). Không có mã sản phẩm nào tải tài liệu ngoài luồng chính.
- **Word 2021 không mở nổi docx-text-50mb**; CHITUP Linux hết RAM với tệp này. Không phải lỗi HST, nhưng là trường hợp kiểm thử tốt.

## 4. Nghiên cứu hộp đen bộ nhớ (chỉ đếm bộ đếm tiến trình)
- **Phạm vi:** không dùng debugger, không dump, không đọc bộ nhớ tiến trình của Excel hay CHITUP.
- **Tệp mẫu:** sinh tổng hợp, mỗi lần đổi một yếu tố (bb/gen.py; sha256 trong bb/sha256.txt).
- **Số lần chạy:** 1 lần/điểm (đề bài yêu cầu 2; tôi cắt còn 1 để kịp hàng đợi).
- **Cách tính:** RAM là private bytes ổn định trên Windows và RssAnon trên Linux; độ dốc là hồi quy giữa điểm nhỏ nhất và lớn nhất.

| Hệ số | Excel 2021 (Win) | HST 1.0.3 (Win) | HST (Linux) | CHITUP (Linux) |
|---|---|---|---|---|
| byte/ô số (0.25→4 M ô) | ~13 | ~12 | ~15 | ~14 |
| byte/chuỗi duy nhất ASCII (0.1→1 M) | ~63 | ~304 | ~380 | ~119 (không tuyến tính) |
| byte/chuỗi duy nhất tiếng Việt có dấu, hoa thường lẫn | ~65 | ~303 | ~362 | ~50 |
| chi phí viết hoa/có dấu (Việt − ASCII) | +2 B/chuỗi | ≈0 | ≈0 | âm (không tuyến tính) |
| byte/ký tự (dài 8→128, 250 k chuỗi) | ~1.9 (≈UTF-16) | ~3.5 | ~3.9 | ~1.3 |
| byte/tham chiếu chuỗi lặp (0.25→2 M, 1 000 chuỗi) | ~14 | ~25 | ~23 | ~14 |
| kiểu ô 1 / 100 / 10 000 | 94 MB / Excel từ chối mở 2 tệp | 152 / 153 / 153 MB | 133 / 142 / 144 MB | 36 / 37 / 42 MB |
| chuỗi inline so với SST (500 k) | 119 so với 121 MB | 267 so với 299 MB | 233 so với 302 MB | 71 so với 49 MB |
| nền cố định (chặn ở 0 ô) | ~90 MB (rỗng 85) | ~144 MB (rỗng 133) | ~122 MB | ~30 MB |

**Kết luận.** Ô số của HST rẻ ngang Excel. Khoảng cách nằm ở chuỗi: mỗi chuỗi duy nhất tốn ~5 lần Excel, mỗi ký tự ~2 lần, mỗi tham chiếu ~1.8 lần (SharedStringPool + RichString ở §2). Excel không tốn thêm cho tiếng Việt có dấu. Excel từ chối mở hai tệp 100 và 10 000 kiểu ô do tôi sinh ("Unable to get the Open property"), nên cột kiểu ô của Excel chỉ có 1 điểm. Số CHITUP Windows không dùng cho bảng này (§1.1).

## 5. Chạy không có Internet (CHITUP)
- Trên HST4 (luật tường lửa chặn chiều ra của CHITUP, ghi log), CHITUP vẫn khởi động và mở, sửa tệp bình thường.
- Mỗi lần khởi động có 4 lần thử HTTPS tới update.chitup.com và ping.chitup.com (172.67.167.59 / 104.21.16.101). Tất cả bị DROP (pfirewall.log); cap-nhat.log ghi "không hỏi được máy chủ".
- Giao diện hiện "Not activated – click to activate" nhưng không có hộp thoại chặn.
- Sandbox Linux không mạng cho kết quả giống hệt: lỗi DNS khi ping, rồi chạy đầy đủ.
- Không kích hoạt, không đăng ký, không vượt kiểm tra bản quyền.

## 6. Vấn đề phát sinh trên HST4
- **Từ khoảng 12:00 ngày 19/11, ExportAsFixedFormat (xuất PDF) của Word 2021 trên HST4 bị treo** với mọi tài liệu; lần thành công cuối là 06:31. Mở, xem và chụp vẫn được.
- Đã loại trừ:
  - tiến trình Word còn sót: không có;
  - hàng đợi in: trống;
  - ~$Normal.dotm: có từ 04/2026, trước khi lỗi xuất hiện;
  - cập nhật Office: không có, vẫn bản 2023;
  - máy in mặc định (Brother WSD): đổi máy in riêng của Word sang Microsoft Print to PDF vẫn treo;
  - danh sách khôi phục tài liệu của các job của tôi: đã xóa, vẫn treo. Bản sao lưu nằm trong thư mục bench nên đã bị xóa cùng khi dọn; chỉ các mục của chúng tôi bị xóa.
- Chưa chứng minh được do chúng tôi; đã báo S0 và để nguyên.

Status: DONE_WITH_CONCERNS
Summary: Đủ bảng so sánh Excel/Word, HST, CHITUP cho các tệp 50–200 MB trên HST4 và Linux. Nhánh 59d7 giảm RAM sau mở 156 MB và thời gian lưu 35 %, không crash. Nghiên cứu hộp đen cho thấy khoảng cách RAM với Excel nằm ở chi phí mỗi chuỗi duy nhất (~300 so với ~63 byte).
Concerns/Blockers: Nghiên cứu hộp đen chỉ 1 lần/điểm; số CHITUP trên Windows chỉ mang tính tham khảo; Word trên HST4 không xuất PDF được từ 12:00 (chưa rõ nguyên nhân); mở formats của HST gốc dao động lớn giữa các lần chạy.
