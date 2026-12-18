# Thanh tiến trình và cửa sổ vẽ được khi mở .xlsx phải tính lại toàn bộ (1.0.5)

Nhánh `fix/xlsx-open-recalc-progress-1.0.5` (từ `origin/rc/1.0.5-test`, đã đẩy, chưa gộp rc, không đổi VERSION).
Patch riêng, gỡ được độc lập, nối cuối series: `patches/libreoffice/hst-calc-xlsx-recalc-progress.patch`.
Commit: `e7281a30`, `b45d094e` (bản đã build và đo), `6e2f0091` (khúc tính dài ~1 s, **chưa build**).

## Kết quả

- **Cửa sổ vẽ được trong lúc tính lại.** Trên Linux (Xvfb), đổi cỡ cửa sổ ở giây 26: bản rc giữ vùng xám trống, mất
  luôn thanh trạng thái tới khi mở xong. Bản vá vẽ lại trong 1,5 s, thanh trạng thái ở đúng đáy mới, có chữ
  "Đang tính lại công thức…" và thanh tiến trình chạy theo số ô công thức đã tính.
- **Kết quả công thức không đổi.** SHA-256 toàn bộ giá trị hai trang của `fheavy-nocache.xlsx` (528 000 số + 5 000 số)
  trùng hệt bản rc ở cả 6 lần mở bằng bản vá.
- **Chống tái nhập.** Trong lúc tính, script bấm chuột, gõ Ctrl+N, Ctrl+W, Ctrl+Q và gửi WM_DELETE_WINDOW. Kết quả:
  không mở thêm cửa sổ, không đóng, tệp mở xong, giá trị vẫn trùng.
- **Infobar sau khi mở** (khi tính lại từ 3 s): "Tệp không có kết quả công thức lưu sẵn nên đã được tính lại
  (453,000 công thức, 140 giây). Lưu lại tệp để lần sau mở nhanh hơn." Profile thử dùng locale en-US nên số có dấu phẩy;
  với vi-VN sẽ là 453.000.
- **CppUnit:** `CppunitTest_sc_parallelism` PASS, có test mới `testHstLoadRecalcChunksKeepResults` (job
  `q261204-101021-7b90`, `--modules sc`). Đây là lượt build nặng duy nhất. Python: test mới 6/6 đạt. Toàn bộ
  `tests/unit` có 6 lỗi, đúng 6 lỗi đó cũng có trên `rc/1.0.5-test` (không phát sinh mới).
- **Chưa đạt: thời gian mở tăng.** Bản đã build chia khúc ~200 ms. Đo trên dev server (đang quá tải vì rustc và
  soffice của agent khác) thì chậm hơn rõ (bảng dưới). Bộ lấy mẫu /proc cho thấy nguyên nhân: mỗi khúc phải chờ luồng
  chậm nhất. Bản rc giữ đủ 32 luồng làm việc ở trạng thái chạy suốt pha tính; bản vá trung bình chỉ khoảng 22/32,
  luồng chính gần như không chạy (khoảng 2 %). Commit `6e2f0091` nâng khúc lên ~1 s (5 nhịp) để bớt 5 lần số lần chờ.
  Commit này **chưa được build/đo** vì lượt build thứ hai bị chặn (giới hạn một lượt build nặng).
- **Windows (IsHungAppWindow trên HST5): chưa kiểm.** Lệnh gửi overlay sc cho Windows bị chặn vì cùng giới hạn. Bộ đo
  đã chuẩn bị sẵn: `/data/hst-agents/xlsx-recalc-progress-105/win/rcp-probe.ps1` (probe.ps1 thêm `-Inst`).

## Số đo (Linux .deb rc + overlay sc, Xvfb, `fheavy-nocache.xlsx` 5,7 MB, tới lúc tiêu đề có tên tệp)

| Lần | rc (gốc) | bản vá (khúc 200 ms) | Ghi chú |
|---|---|---|---|
| 1 (32 luồng) | 111 s | 191 s | tải máy 26 rồi 35 |
| 2 (taskset 0-15) | 166 s | 205 s | |
| 3 (taskset 0-15) | 95 s | 203 s | |
| 5 (32 luồng, đo liền nhau, lấy mẫu /proc) | 93 s | 152 s | rc: 32/32 luồng chạy trong pha tính; vá: ~22/32 |

Tổng thời gian CPU hai bản bằng nhau (khoảng 1 650–1 960 giây CPU). Như vậy bản vá không tính thêm, chỉ để luồng rảnh
nhiều hơn. Máy đo bị agent khác (`xlsx-recalc-speed-105`) và rustc dùng CPU song song, nên chưa thể ra kết luận
chắc về mức tăng thật trên PC. Mục tiêu "< 5 %" **chưa chứng minh được**.

## Cách làm

- `sc::LoadRecalcProgress` (`sc/inc|source/core/tool/hstloadrecalcprogress.*`) bao quanh `DoHardRecalc` trong
  `WorkbookFragment::recalcFormulaCells`, chỉ khi lượt nạp có status indicator (tức là mở hiện cửa sổ). Lượt nạp ẩn,
  headless hoặc qua UNO bridge vẫn tính như cũ. Đối tượng chỉ đăng ký trên luồng chính, mỗi lúc một cái.
- Trong `ScFormulaCell::InterpretFormulaGroupThreading`, khi có progress thì nhóm công thức đa luồng được tính theo
  khúc hàng liên tiếp. Mỗi ô vẫn tính đúng một lần như cũ; context được dựng và gộp lại theo từng khúc;
  `HandleStuffAfterParallelCalculation` chạy theo từng khúc. Khi không có progress, nhóm vẫn tính một lượt như cũ.
- Giữa hai khúc, và sau mỗi ô tính trên luồng chính, nếu đã quá 200 ms thì cập nhật thanh tiến trình và gọi
  `Application::Reschedule`. Việc này **không bao giờ** xảy ra khi đang tính đa luồng, vì
  `ScGlobal::bThreadedGroupCalcInProgress` là cờ toàn cục và các luồng đang giữ context.
- Lần đầu xử lý sự kiện, `TopLevelWindowLocker` khóa mọi cửa sổ cấp trên (tăng modal count, nên không nhận chuột,
  bàn phím hay lệnh đóng) cho tới khi tính xong. Sau đó thanh trạng thái trả về chữ "Nạp tài liệu".
- Chuỗi mới nằm trong `sc/inc/strings.hrc` và `translations/source/vi/sc/messages.po` (được giữ "…" vì là chữ báo
  đang làm, theo `vi_ellipsis`).

## Rủi ro đã xử lý

- Không xử lý sự kiện khi đang tính đa luồng: tránh để tài liệu khác bị tính trong lúc cờ toàn cục đang bật.
- Không cho người dùng thao tác trong lúc tính (khóa cửa sổ, đã thử trên Linux). Không xử lý sự kiện lồng nhau:
  `Get()` trả về null khi đang trong lượt xử lý sự kiện.
- Ô của tài liệu khác không bị đụng. Lượt nạp trên luồng khác luồng chính, hoặc nạp lồng trong lượt xử lý sự kiện,
  không dùng cơ chế này.
- Ngoại lệ UNO từ indicator được bắt và ghi log. Khóa cửa sổ được mở trong destructor (RAII).

## Trả lời câu hỏi của agent tối ưu tốc độ (perf/xlsx-open-recalc-speed-1.0.5)

Giả định "sự kiện xử lý giữa hai khúc không sửa ô của tài liệu đang nạp": **đúng trong mã của tôi, với các điều kiện
sau.**

- `Reschedule(true)` **không** chỉ xử lý paint và timer. Nó xử lý mọi sự kiện đang chờ: paint, timer/idle, user
  event, yêu cầu IPC mở tệp. Nhưng chuột, bàn phím và lệnh đóng đều bị chặn với mọi cửa sổ có sẵn.
- Tài liệu đang nạp không ai với tới được trong lúc đó:
  - Nó chưa có view hay controller, chưa gắn vào frame, chưa có trong `Desktop.Components`.
  - Sự kiện OnLoad/OnLoadFinished chưa phát. Vì vậy macro tài liệu và job `ExcelAddinCallsJob` (chạy ở
    OnLoadFinished; mẫu gdb thấy `findAll` chạy **sau** khi nạp xong) chưa chạy.
  - Cập nhật liên kết (DDE, web, SID_UPDATETABLINKS) chỉ chạy sau khi view tạo xong.
  - `aTrackIdle` chỉ được bật bởi cập nhật DDE/webservice.
  - Idle biểu đồ tự hoãn khi `IsInInterpreter()`.
  - Idle `ScModule` chỉ làm việc với tài liệu của view hiện tại.
  - Không có thao tác nhập liệu nên không có auto-calc do sửa ô.
- Giữa hai khúc vẫn có hai việc chạy trên luồng chính:
  1. `HandleStuffAfterParallelCalculation` của khúc vừa xong đặt **định dạng số** cho ô kết quả. Việc này sửa thuộc
     tính, không sửa giá trị.
  2. Các ô tính tuần tự trên luồng chính (trong hoặc giữa các nhóm) vẫn ghi kết quả công thức như bản gốc. Tuy nhiên,
     trong cùng một nhóm, các vùng mà nhóm phụ thuộc đã được tính xong (bước `CheckComputeDependencies` chạy cho cả
     span trước khi chia khúc), nên giá trị cột tiêu chí của nhóm đó không đổi qua các khúc.
- Ngoại lệ cần biết: yêu cầu IPC (người dùng nhấp đúp một tệp khác) có thể làm **một tài liệu khác** được nạp lồng
  trong lượt Reschedule. Tài liệu đó không dùng progress và không chia khúc. Chỉ mục gắn theo từng tài liệu thì không
  bị ảnh hưởng; cache toàn cục dùng chung giữa các tài liệu thì phải tự bảo vệ.
- Lưu ý: commit `6e2f0091` đổi khúc thành ~1 s. Giả định ở trên vẫn giữ nguyên.

## Dọn dẹp

- Đã xóa worktree `/home/wt/xlsx-recalc-progress-105` và `-base`.
- Đã xóa cây nguồn riêng, bản cài vá và overlay trong `/data/hst-agents/xlsx-recalc-progress-105`. Còn giữ `runs/`
  (timeline, ảnh, values.json), `tools/` (run_open.sh, dump_values.py, proc_sampler.py) và `win/`.
- Không còn Xvfb hay soffice nào do tôi khởi động.

## Câu hỏi còn mở

1. Cho phép một lượt build `--modules sc` (Linux) để đo commit `6e2f0091` (khúc ~1 s) so với rc không? Nếu vẫn chậm
   quá 5 %, hướng tiếp theo là chia hàng động bằng bộ đếm atomic trong khúc, để luồng rảnh lấy phần việc của luồng
   chậm.
2. IsHungAppWindow trên HST5: cần MSI hoặc overlay Windows của nhánh. Đợi lần build MSI chung sau lần gộp rc thứ hai,
   hay cho phép một overlay sc riêng?
3. Khi tính đa luồng, cửa sổ được phục vụ khoảng 1 s một lần (sau mỗi khúc). Độ trễ này có chấp nhận được không?

Status: DONE_WITH_CONCERNS
