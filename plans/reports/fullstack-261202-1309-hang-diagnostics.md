# Chẩn đoán khi HST Office treo (1.0.5)

Ngày 02/12/2026, tác tử fullstack-developer. Nhánh `feat/hang-diagnostics-1.0.5` (worktree `/home/wt/hang-diagnostics`,
2 commit trên `main` 18f54b5f; chưa push, chưa merge, không nâng VERSION).

## Kết quả

- Bản 1.0.5 ghi được luồng giao diện chính đang làm gì lúc treo, và lần mở sau đưa dữ liệu đó vào phần `crash` của báo
  cáo lỗi. Schema 1 giữ nguyên: dữ liệu nằm trong `diagnostics.crash` (≤ 16 KiB), không thêm trường mới, nên không phải
  sửa hợp đồng API.
- Đã thử thật trên HST3 (Windows 11 23H2, 1.0.4 bung từ MSI phát hành rồi chép đè mã mới) với hai kiểu treo cố ý.
  Cả hai lần, bản xem trước báo cáo đều có đủ chuỗi chờ, ngăn xếp luồng chính dạng "thư viện +độ lệch" và ngăn xếp
  Python; `schema_errors` rỗng. Lần thử thứ hai còn bắt được một ca treo xảy ra ngay trong vòng lặp modal của hộp thoại
  hỏi gửi báo lỗi: báo cáo có cửa sổ `SALSUBFRAME 576x163, owned (dialog)`, và ngăn xếp Python đi qua `dialogs.py` và
  `error_report_crash.py`.
- Đã thử thật trên Linux (bản .deb 1.0.4 chạy headless, với mã mới chép đè): báo cáo có trạng thái luồng, lời gọi hệ
  thống đang chạy kèm vị trí và ngăn xếp Python.
- Lúc không treo, chi phí không đo được: CPU lúc rảnh bằng 0 ở cả hai bản theo GetProcessTimes, bộ nhớ riêng tăng
  khoảng 1,8 MB, thời gian khởi động như nhau (số đo ở mục 4).

## 1. Cơ chế có sẵn và cách nối vào

- `session_heartbeat` (từ 1.0.2): luồng nền gửi một callback (`AsyncCallback`) vào luồng chính mỗi 10 giây, không bao
  giờ gửi chồng khi callback trước còn chờ. Callback chạy từ mọi vòng lặp sự kiện, kể cả vòng lặp của hộp thoại modal,
  nên một callback chờ lâu nghĩa là luồng chính không xử lý sự kiện nào.
- `diag_crash` giữ `session.json` (session marker) trong khi chạy và xoá khi đóng bình thường. Lần mở sau,
  `diag_crash.facts` cùng `session_facts` biến marker thành các dòng của `diagnostics.crash`. Bản vá
  `hst-windows-silent-crash-note.patch` chỉ ghi lỗi sập, không ghi lúc treo.
- Cách nối mới: luồng nhịp tim đo tuổi của callback đang chờ (`hang_watch`). Đủ 15 giây thì gọi `hang_capture` để ghi
  một lần, đủ 60 giây thì ghi thêm một lần. Mỗi lần ghi được lưu ngay vào marker dưới khoá `unresponsive`. Khi luồng
  chính trả lời lại, marker ghi thêm `answered_after` và nhật ký có một dòng. Luồng chính chỉ làm thêm hai phép gán
  mỗi nhịp tim, cùng một listener sự kiện tài liệu giữ trong bộ nhớ (`hang_activity`).
- Toàn bộ viết bằng Python/ctypes, không đụng bản vá lõi, nên không cần build qua hàng đợi.

## 2. Một lần ghi gồm gì

| Phần | Windows | Linux | macOS |
|---|---|---|---|
| (a) Chuỗi chờ (`GetThreadWaitChain`, có đăng ký callback COM) | có: loại nút, trạng thái, số lần chuyển ngữ cảnh; luồng của tiến trình này hoặc tên tệp .exe của chương trình khác | không | không |
| (b) Ngăn xếp luồng chính dạng "thư viện +độ lệch" | đủ khung (tối đa 48); thêm tối đa hai luồng HST mà luồng chính đang chờ | chỉ lời gọi hệ thống, vị trí gọi, `wchan`, trạng thái, CPU | không |
| (c) Ngăn xếp Python mọi luồng | có | có | có |
| (d) Dấu hiệu | cửa sổ hiện của luồng chính (lớp, kích thước, bị khoá vì modal, owned), CPU luồng chính và phần tăng giữa hai lần ghi, 12 thao tác tài liệu gần nhất, 4 dòng đầu mục nhật ký gần nhất, build Windows kèm UBR | thao tác tài liệu, nhật ký, phiên bản nhân | thao tác tài liệu, nhật ký, phiên bản macOS |

Cách lấy ngăn xếp trên Windows:
- Luồng chính chỉ bị tạm dừng trong lúc đọc thanh ghi và chép ngăn xếp. Đo được khoảng 0,8–0,9 ms.
- Trong lúc tạm dừng, chỉ gọi các hàm qua `PyDLL`, nên không nhả khoá interpreter và không cấp phát bộ nhớ lớn.
- Có thêm một bộ hẹn giờ của thread pool hệ thống gọi `ResumeThread` sau 2 giây, phòng trường hợp luồng ghi bị kẹt.
- Việc giải ngăn xếp chạy sau khi luồng chính đã chạy lại, trên bản sao, bằng bộ đọc unwind x64 viết bằng Python thuần
  (`hang_unwind_x64`, đọc `.pdata`/UNWIND_INFO, mọi lần đọc đều kiểm biên). Vì vậy dữ liệu hỏng chỉ làm dừng phép đi
  ngăn xếp, không làm sập ứng dụng.
- Mọi điểm vào Win32 được nạp sẵn ở nhịp tim đầu tiên, nên lúc ghi không cần khoá loader.

Lần ghi thứ hai thu gọn mọi phần trùng với lần đầu thành "… same as capture 1". Đoạn trích thật từ HST3, kiểu
SendMessage sang chương trình khác đã ngừng bơm thông điệp:

```
Wait chain of the main thread (3 nodes):
  main thread (blocked), 3290 context switches
  SendMessage to a window of another thread (owned)
  thread 5460 of another program: python.exe (blocked), 67 context switches
Native stack of the main thread (top first):
  win32u.dll +0x15a7
  user32.dll +0x182e8
  ...
  vclplug_winlo.dll +0x95a6
  mergedlo.dll +0x24174eb
  ...
  soffice.bin +0x105b
Main thread CPU time: 1125 ms; 0 ms since the previous capture
Python on the main thread (innermost first):
  hangtest.py:124 in block
```

Kiểu khoá trong tiến trình (critical section): chuỗi chờ chỉ ra `critical section (owned)` → `thread 20016
(hang-test-holder) of this process`, kèm ngăn xếp gốc và ngăn xếp Python của luồng giữ khoá.

## 3. Quyền riêng tư

- Chương trình khác chỉ được ghi khi nó nằm trong chuỗi chờ, và chỉ ghi tên tệp: `QueryFullProcessImageNameW` →
  `safe_name`, bỏ thư mục, giữ một bộ ký tự an toàn, tối đa 64 ký tự. Không ghi tên đối tượng của các nút khoá/ALPC.
  Không đọc tiêu đề cửa sổ; việc đọc tiêu đề cũng sẽ gửi thông điệp vào luồng đang treo.
- Ngăn xếp Python chỉ có tên tệp, số dòng và tên hàm, không đọc biến. Không ghi tên hay nội dung tài liệu, đường dẫn,
  clipboard. Mọi dòng đi qua `error_report_filter.scrub` với chuỗi cá nhân đã biết.
- Kích thước có giới hạn: lần ghi đầu ≤ 6000 byte, lần sau ≤ 4000 byte, `session_facts.hang_facts` ≤ 10000 byte. Test
  chứng minh báo cáo lớn nhất vẫn ≤ 16 KiB và không bị cắt.
- Dữ liệu chỉ đi ra ngoài khi người dùng bấm Gửi với ô "Gửi kèm thông tin chẩn đoán" được chọn. "Xem nội dung sẽ gửi"
  dùng cùng `build_payload` và `preview_text`, nên bản xem trước trên HST3 đúng là nội dung gửi.
- Không có kết nối mạng mới: các mô-đun `hang_*` không có mã socket, HTTP hay URL. `GetThreadWaitChain` không bật
  `WCT_NETWORK_IO_FLAG`.
- Đã cập nhật `docs/PRIVACY.md`: thêm mục "Chẩn đoán khi HST Office treo" và một câu trong mục Báo cáo lỗi.
- Trang website `quyen-rieng-tu/index.html`, mục 3 "Báo lỗi", chỉ nói chung về "thông tin kỹ thuật về lỗi". Tôi chưa
  sửa trang này vì nó nên đổi cùng lúc phát hành 1.0.5, trên một nhánh `website/...`. Đề xuất thêm một câu: "Từ bản
  1.0.5, nếu HST Office treo rồi bị tắt, báo cáo có thêm luồng chính đang chờ gì (chương trình khác chỉ ghi tên tệp
  .exe) và ngăn xếp chương trình; không có tên hay nội dung tài liệu."

## 4. Ngưỡng và chi phí (HST3: Xeon E5-2680 v4, 14 nhân, 32 GB)

Thời gian chờ tối đa của callback, đo bằng cách gửi callback mỗi 0,2 giây trong lúc thao tác chạy trên luồng chính:

| Thao tác | Chờ tối đa |
|---|---|
| Mở `big-text-300p.docx` (358 trang) | 6,2 s |
| Lưu thành .docx | 0,6 s |
| Hộp thoại Tùy chọn mở 12 s (đã xác nhận 1 cửa sổ owned được đóng) | 0,1 s |

- Ngưỡng 15 giây cao gấp khoảng 2,4 lần mức mở tệp lớn trên máy này.
- Trên máy yếu, một thao tác dài hơn 15 giây sẽ được ghi rồi đánh dấu "answered again after N s". Bản ghi này chỉ vào
  báo cáo nếu phiên đó sau cùng cũng không đóng bình thường.

| Đo | 1.0.4 gốc | 1.0.4 + mã mới |
|---|---|---|
| Khởi động tới khi có khung, lần 2–6, giây (lần 1 tạo hồ sơ mới) | 3,66 / 2,17 / 2,06 / 2,15 / 2,06 | 3,17 / 2,07 / 2,07 / 2,16 / 2,06 |
| CPU 180 s rảnh (Trang bắt đầu, GetProcessTimes) | 0,000 s | 0,000 s |
| Bộ nhớ riêng sau 210 s | 70,5 MB | 72,3 MB |
| Chu kỳ CPU của soffice.bin trong 300 s rảnh, 1 tài liệu Writer 358 trang đang mở (QueryProcessCycleTime) | 339 triệu | 239 triệu (nhiễu, không tăng) |
| Bộ nhớ riêng sau đó | 88,2 MB | 88,8 MB |
| Một lần ghi (trên luồng nhịp tim) | – | 274–416 ms; luồng chính chỉ dừng 0,7–1,1 ms |

Kết luận: không làm khởi động chậm hơn (lần 3–6 bằng nhau trong vòng 0,1 s), không tốn thêm CPU lúc rảnh, bộ nhớ tăng
dưới 2 MB (mã Python nạp thêm). Script và kết quả đo: `/data/hst-agents/fullstack-hang-diag/`.

## 5. Linux, macOS: giới hạn

- Linux chỉ có khung trên cùng: lời gọi hệ thống, vị trí gọi dạng `libc.so.6 +0x98e31`, `wchan`, trạng thái và CPU.
  Muốn có ngăn xếp gốc đầy đủ thì phải ptrace từ tiến trình ngoài, mà `ptrace_scope` của nhiều bản phân phối chặn việc
  này. Thử thật: tài khoản `hstbuild`, kill -9 sau 80 s, mở lại, báo cáo có đủ hai lần ghi.
- macOS không có `/proc`. Đọc luồng khác cần task port hoặc công cụ `sample`, nên chỉ có ngăn xếp Python, thao tác tài
  liệu và nhật ký. Chưa thử trên máy Mac.
- Mọi nền tảng: nếu luồng chính giữ khoá interpreter Python mãi (đứng trong mã C mà không nhả GIL) thì luồng nhịp tim
  cũng đứng, và không ghi được gì. Đường này hiếm: pyuno nhả GIL trong mọi lời gọi UNO.
- Treo sau `OnCloseApp` (lúc đóng) không được ghi, vì nhịp tim đã dừng và marker đã bị xoá. Hành vi này giữ như trước.

## 6. Test

- `tests/unit/test_hang_diagnostics.py`: 26 test, gồm:
  - bộ đọc unwind: push/alloc, đang trong prolog, frame pointer cộng chained info, ngăn xếp bị cắt hoặc rác, tra
    `.pdata`;
  - bộ lọc riêng tư của chuỗi chờ: chỉ hỏi tên tiến trình đang ở trong chuỗi, bỏ đường dẫn và tên người dùng;
  - ngăn xếp Python chỉ có tên tệp;
  - `scrub` trên mọi dòng;
  - ngân sách byte cho từng lần ghi và cho cả `diagnostics.crash`, kèm `schema_errors` rỗng;
  - máy trạng thái 15/60 giây, đóng đợt treo, giới hạn 20 lần ghi mỗi phiên;
  - marker hỏng được bỏ qua;
  - parser `/proc` và đọc một luồng thật trên Linux;
  - listener thao tác tài liệu.
- Bộ `tests/unit` đầy đủ: 3410 test. Có 2 lỗi, cả hai đã có sẵn trên main và không liên quan
  (`test_hst_icon_frame_set` thiếu bộ biểu tượng gốc; `test_pdf_open` lỗi khi chạy chung với test khác).
- Script thử thật không đưa vào sản phẩm: `hangtest.py` (macro trong profile) và `hangdrive.py`, lưu ở
  `/data/hst-agents/fullstack-hang-diag/`. Trên HST3, thư mục `D:\hst-test\hang-diag` và `C:\hst-test\hang-diag` đã
  được xoá, tiến trình thử đã dừng và khoá console đã được nhả. Không dùng HST1, HST4, và không dùng HST5 (đang bị
  khoá).

## Câu hỏi còn mở

1. Ngưỡng 15 giây được đo trên máy 14 nhân. Chủ dự án có muốn đo thêm trên một máy yếu, hoặc trên HST5 khi khoá
   console được nhả, trước khi chốt không? HST5 bị tác tử khác giữ khoá từ 12:58 nên lần này chỉ dùng HST3.
2. Website: sửa trang Quyền riêng tư cùng đợt phát hành 1.0.5 (đề xuất ở mục 3), hay sửa ngay trên nhánh `website/...`?
3. Ghi chú phát hành 1.0.5 nên có một dòng về dữ liệu chẩn đoán mới. Ai sẽ viết `docs/releases/v1.0.5.md`?
