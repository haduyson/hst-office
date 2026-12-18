# Chỉ mục cho MATCH/VLOOKUP khớp chính xác và sửa cách chia việc của thanh tiến trình (HST Sheets 1.0.5)

Ngày 04/12/2026, tác tử fullstack (Fable). Nhánh `perf/xlsx-open-recalc-match-1.0.5` (đã đẩy, đầu nhánh `821dc025`),
tách từ `origin/perf/xlsx-open-recalc-speed-1.0.5` @ `05aecfdf`. Không gộp rc, không đổi VERSION, không ký, không gửi
MSI. Công cụ, tệp mẫu, kết quả đo: `/data/hst-agents/xlsx-recalc-speed-105/` (`scripts/`, `fx/`, `runs/`).

## Kết quả

1. **Chỉ mục tra cứu: giữ.** Patch mới `hst-calc-open-recalc-match-index.patch` (cuối series) làm tệp mẫu mở nhanh
   hơn 41 % so với bản chỉ có chỉ mục SUMIF/COUNTIFS (ngưỡng giữ là 30 %), kết quả mọi ô giống hệt rc và giống
   LibreOffice gốc 26.8.3.
2. **Thanh tiến trình: đã sửa cách chia việc**, nhưng mục tiêu "< 5 %" **chưa chứng minh được cho mã ở đầu nhánh**.
   Với nhịp 200 ms (bản đã build), mở lâu hơn khoảng 5 % so với tắt tiến trình trên cùng một bản build: sát ngưỡng.
   Vì vậy tôi đổi nhịp mặc định thành 500 ms. Thay đổi một hằng số này **chưa được build**, và lượt đo nhịp 500 ms
   (qua biến môi trường, trên bản đã build) rơi đúng lúc máy bị tác tử khác chiếm (load 30–49) nên không dùng được.
3. CppUnit: `CppunitTest_sc_ucalc_parallelism` PASS (cả `testHstEqualMatchIndexSameAsScan` của lượt trước, nay đã
   biên dịch và chạy, lẫn test mới `testHstEqualLookupIndexSameAsScan`), `CppunitTest_sc_parallelism` PASS hai lần.

### Số đo (máy chủ Linux 32 luồng, tệp `fheavy-nocache.xlsx` 5,7 MB/75 000 dòng)

"Chỉ SUMIF" = rc + `hst-calc-open-recalc-speed.patch` (overlay của job `q261204-102453-f42f`, không có patch tiến
trình). "Mới" = cả ba patch (job `q261204-112502-b162`, nhịp 200 ms).

| Phép đo | rc 1.0.5 | Chỉ SUMIF | Mới | Mới so với chỉ SUMIF |
|---|---|---|---|---|
| Nạp + tính + xuất CSV, không giao diện, 32 luồng | 93–112 s (lượt trước) | 29,4 / 29,7 s; 178 s CPU | 17,5 / 17,5 s; 150–157 s CPU | −41 % |
| Tệp chỉ có cột INDEX/MATCH | – | 16,1 s | 5,5 s | −66 % |
| Tệp chỉ có cột VLOOKUP (tính đa luồng) | – | 4,9 / 5,5 / 7,2 s; 19–29 s CPU | 5,7 / 5,0 / 5,2 s; 6,3–7,2 s CPU | thời gian như cũ, CPU giảm khoảng 3,7 lần |
| Mở bằng giao diện, 32 luồng, tới lúc tiêu đề có tên tệp | 114 s | 33,0 / 28,3 s | 18,4 / 18,3 s | −40 % |
| Mở bằng giao diện, giới hạn 4 lõi (`taskset -c 0-3`, `MAX_CONCURRENCY=4`) | 292 s | 48,5 s | 30,2 / 33,1 s | −35 % |

Cột VLOOKUP không nhanh hơn về thời gian vì tệp biến thể đó gần như chỉ còn thời gian nạp (khoảng 5 s).

### Chi phí của thanh tiến trình (cùng một bản build, job `q261204-115231-88d4`)

`HST_LOAD_RECALC_TICK_MS=off` làm bản build tính như không có patch tiến trình (không đăng ký tiến trình, không chia
khúc). Đo xen kẽ tắt/bật, thời gian tới lúc tiêu đề có tên tệp, lấy mẫu mỗi 0,1 s:

| Điều kiện | Tắt tiến trình | Nhịp 200 ms | Chênh |
|---|---|---|---|
| 32 luồng, 5 lần mỗi bên, load máy 12–19 | 18,5 / 19,1 / 19,6 / 18,2 / 17,5 s (TB 18,6) | 19,2 / 19,2 / 19,8 / 20,9 / 20,2 s (TB 19,9) | +6,9 % theo trung bình, +3,8 % theo trung vị từng cặp |
| 4 lõi, 3 lần mỗi bên, load 8–17 | 33,0 / 35,2 / 36,3 s (TB 34,8); 102 s CPU | 36,6 / 36,7 / 36,2 s (TB 36,5); 107 s CPU | +5,0 % (CPU +4,8 %) |

So với bản chia khúc cũ của tác tử tiến trình (rc 93–166 s so với 152–205 s, tức chậm hơn khoảng một nửa), phần mất
vì luồng ngồi chờ đã hết; phần còn lại là chi phí của mỗi lần phục vụ cửa sổ (dừng các luồng, gộp và dựng lại ngữ
cảnh của chúng, xử lý sự kiện), tỉ lệ với số lần phục vụ. Bằng chứng: trên bản build đầu, nhịp 1 000 ms và
10 000 ms cho 17,0 s và 17,3 s so với 18,3–18,4 s của nhịp 200 ms (mỗi loại một lần, bộ đo thô hơn, khoảng 0,8 s).

Lượt đo nhịp 500 ms và 1 000 ms so với tắt (`runs/measure-gui-h.log`) **không dùng được**: load máy lên 30–49 giữa
chừng, "tắt" dao động 21,6 → 37,4 s (32 luồng) và 36 → 57 s (4 lõi). Một điều đáng ghi từ lượt đó: khi máy quá tải,
bản tắt tiến trình bị chậm nhiều hơn bản chia khúc (37,4 s so với 29,8 s và 22,4 s), nhiều khả năng vì cách chia
cố định của mã gốc phải chờ luồng chậm nhất ở cuối nhóm; đây là một lần đo, chưa phải kết luận.

## Việc đã làm

### (1) Patch mới `hst-calc-open-recalc-match-index.patch`

- Tái dùng chỉ mục của patch trước (`sc/source/core/hst/hstequalmatchindex.cxx`); không tạo tệp mới, gỡ riêng được
  (patch cuối series).
- Một chỗ móc trong `ScInterpreter::LookupQueryWithCache`: chỉ mục đề xuất các dòng có thể chứa ô bằng giá trị cần
  tìm, theo thứ tự tăng dần; **chính `lcl_LookupQuery` (hàm gốc, cùng tham số) quyết định từng dòng** trên vùng một
  dòng. Dòng đầu tiên nó nhận là dòng phép quét cả vùng tìm thấy đầu tiên. Phép so sánh không được viết lại, nên
  chữ hoa/thường, số và chuỗi số, lỗi, boolean, ô trống do đúng mã cũ quyết định.
- Phục vụ: `MATCH(x; vùng; 0)`, VLOOKUP, XLOOKUP, XMATCH khớp chính xác, tìm từ đầu, một cột từ 256 dòng, công thức
  thuộc nhóm từ 10 ô. Không phục vụ (quét như cũ): giá trị tìm có ký tự đại diện/regex khi tài liệu bật chúng, tuỳ
  chọn "khớp cả ô" tắt, chuỗi rỗng, khớp gần đúng và tìm nhị phân, tìm từ cuối, HLOOKUP, mảng, công thức volatile.
- Vòng đời. MATCH bị LibreOffice gốc cấm tính đa luồng (`ocMatch` trong danh sách cấm của
  `ScTokenArray::CheckForThreading`), nên phạm vi "lượt tính nhóm đa luồng" của patch trước không áp dụng được. Phạm
  vi mới: `sc::hst::EqualLookupRecalcScope`, sống trong `ScDocument::CalcAll()` (tính lại toàn bộ: lúc mở tệp không
  có kết quả lưu sẵn, Ctrl+Shift+F9), trên đúng luồng đang chạy nó. Trong đó mỗi ô công thức được tính một lần,
  lần lượt, không gì khác sửa ô. Vùng còn ô công thức chưa tính thì không lập chỉ mục (thử lại sau 64, 128… lần
  tra). Mọi chỉ mục bị xoá khi `CalcAll()` bắt đầu/kết thúc, khi một lượt tính nhóm đa luồng bắt đầu/kết thúc, và
  khi một vùng đã tra báo thay đổi (`ScLookupCache::Notify`). Không dùng khi tài liệu bật lặp tham chiếu vòng.
  Tính lại sau khi sửa ô (ngoài `CalcAll()`) vẫn quét như cũ: "tham chiếu đã đổi sau chỉnh sửa" không đi qua chỉ mục.
- VLOOKUP/XLOOKUP trong nhóm đa luồng dùng vòng đời của patch trước.

### (2) Sửa `hst-calc-xlsx-recalc-progress.patch` (sửa trực tiếp, chưa phát hành)

- Bỏ cách chia "mỗi khúc một phần dòng cố định cho mỗi luồng". Nay trong một khúc các luồng lấy dòng theo khối nhỏ
  từ một bộ đếm atomic (khối tự chỉnh quanh 1 ms việc) và thôi lấy khi hết giờ của khúc; luồng chậm chỉ giữ lại
  khối đang làm. Mỗi dòng vẫn được tính đúng một lần. Không có tiến trình thì nhóm vẫn tính một lượt như mã gốc.
- Giữ nguyên các điều kiện an toàn của tác tử tiến trình: không xử lý sự kiện khi luồng đang tính, khoá cửa sổ,
  một tiến trình mỗi lúc. `FirstChunkRows`/`NextChunkRows` bỏ, thay bằng `GetChunkTime`/`ChunkDone`.
- Thêm biến môi trường `HST_LOAD_RECALC_TICK_MS` (số: đổi nhịp; `off`: tính như không có tiến trình) để đo trên
  cùng một bản build. Đây là phần tôi thêm ngoài yêu cầu, vì giới hạn số lượt build.
- Commit `6e2f0091` của tác tử tiến trình (khúc 1 s) không được gộp; cách mới thay thế nó.

### Commit nào đổi patch nào

| Commit | Patch |
|---|---|
| `efacb4a8` | `hst-calc-xlsx-recalc-progress.patch` (chia việc theo khối); `hst-calc-open-recalc-speed.patch` chỉ đổi dòng ngữ cảnh của hunk `formulacell.cxx` và một câu trong phần mô tả, không đổi mã |
| `647d7b21` | thêm `hst-calc-open-recalc-match-index.patch`, `series`, test Python |
| `665ccf8e` | `hst-calc-xlsx-recalc-progress.patch`: `HST_LOAD_RECALC_TICK_MS=off` |
| `821dc025` | `hst-calc-xlsx-recalc-progress.patch`: nhịp mặc định 200 → 500 ms (**chưa build**); `docs/PERFORMANCE_LARGE_FILES.md` |

## Kiểm đúng kết quả

- Tệp mẫu (75 000 dòng × 12 cột, 2 trang): CSV giá trị thô của bản cuối giống từng byte rc và LibreOffice gốc; bản
  chạy 4 lõi giống rc; 20 lần mở bằng giao diện có đọc lại giá trị (rc, chỉ SUMIF, mới; tắt/200/500/1 000/10 000 ms; 32 luồng và 4 lõi) đều
  cho cùng SHA-256 giá trị với rc.
- `fx/edge.xlsx` (4 000 dòng × 24 cột của lượt trước): giống từng byte rc và LibreOffice gốc, cả 3 trang.
- Tệp mới `fx/edge-lookup.xlsx` (`scripts/make_edge_lookup_xlsx.py`): 3 000 khoá trùng lặp nhiều lần, 2 500 câu hỏi
  × 16–18 công thức, hai trang hỏi (một trang tính trước khi các khoá dạng công thức được tính, một trang sau). Có
  chữ hoa/thường, "a"/"A", ß/SS, i/İ, số 1 và chuỗi "1", TRUE/FALSE, ô `#N/A` và `#DIV/0!`, ô trống, chuỗi rỗng,
  ký tự đại diện, khớp một phần, khoảng trắng cuối; MATCH vùng giới hạn và cả cột, INDEX/MATCH, VLOOKUP, XLOOKUP,
  XMATCH, giá trị tìm viết thẳng trong công thức, và các dạng không dùng chỉ mục. Bản cuối **giống từng byte rc** cả
  3 trang.
- So với LibreOffice gốc, `edge-lookup.xlsx` khác đúng một cột (`MATCH(A2&"";…)`, 273 ô trên trang đầu), và rc cũng
  khác y như vậy: đó là khác biệt sẵn có của rc ở phép nối boolean với chuỗi, không do nhánh này. Tôi chưa truy
  patch HST nào gây ra.
- `tests/unit`: ba tệp test của ba patch, `test_patch_series_complete`, `test_build_queue_patch_lint` đạt (32 test).
  Chưa chạy toàn bộ `tests/unit`.
- Ba patch áp sạch (fuzz 0) lên cây đã có phần còn lại của series; cây sau khi áp trùng cây tôi biên soạn.

## Build đã dùng

- `q261204-112502-b162` (lượt nặng duy nhất, `--modules sc`, commit `647d7b21`): build + hai CppunitTest, đều PASS.
  Có đủ patch tiến trình và hai patch tối ưu.
- `q261204-115231-88d4` (lượt nhẹ được phép, commit `665ccf8e`): thêm công tắc `off`, `CppunitTest_sc_parallelism`
  PASS. Mọi số đo "tắt/bật" và lượt so toàn bộ ô cuối cùng là của bản này.
- Đầu nhánh `821dc025` khác bản đã build đúng một hằng số (500 thay 200 trong tham số mặc định) và chú thích.

## Rủi ro

1. **Nhịp 500 ms chưa build, chưa đo sạch.** Kỳ vọng chi phí khoảng 2 % (chi phí tỉ lệ với số lần phục vụ), nhưng
   đó là suy ra, không phải số đo. Nếu lượt build chung cho thấy vẫn trên 5 %, nâng lên 1 000 ms là một hằng số.
2. **Phạm vi sống mới của chỉ mục rộng hơn patch trước**: cả `CalcAll()` thay vì một lượt tính nhóm. Điều nó dựa
   vào: trong `CalcAll()` một ô đã tính không đổi giá trị nữa. Trường hợp tôi biết có thể phá điều đó là macro
   BASIC gọi từ công thức ghi vào ô của vùng tra; khi đó ô phát thông báo thay đổi và chỉ mục bị xoá qua
   `ScLookupCache::Notify`, nhưng đường này **chưa có test**. Lặp tham chiếu vòng thì tắt hẳn chỉ mục.
3. Với patch tiến trình, sự kiện được xử lý giữa các ô tính trên luồng chính. Chỉ mục dựa đúng giả định của tác tử
   tiến trình (sự kiện không sửa ô của tài liệu đang nạp). Tài liệu khác nạp lồng qua IPC có `CalcAll()` riêng, xoá
   mọi chỉ mục khi vào và ra; khoá chỉ mục có con trỏ tài liệu. Đã đọc mã, chưa có test tái hiện.
4. Chưa đo Windows (chờ MSI chung). `thread_local` và `std::shared_mutex` đã có trong patch trước hoặc là C++ chuẩn,
   nhưng mã mới chưa qua MSVC.
5. Thanh tiến trình tiến theo số ô, không theo thời gian: trên 4 lõi nó đứng ở khoảng 83 % suốt lúc tính cột
   SUMPRODUCT (khoảng 13 s trên 30 s). Cửa sổ vẫn vẽ lại: đổi cỡ ở giây 26 thì thanh trạng thái hiện ở đáy mới
   trong 1,5 s (`runs/g-new-c4-2/resize-after1500ms.png`).
6. Chữ trên thanh trạng thái bị cắt bên trái trong ảnh chụp Xvfb ("…ông thức…" thay vì "Đang tính lại công
   thức…"). Tôi không sửa và chưa kiểm bản của tác tử tiến trình có bị vậy không; cần xem trên Windows.
7. Máy đo có tải của tác tử khác suốt buổi; chênh lệch dưới khoảng 5 % nằm trong nhiễu của từng lần đo.

## Dọn dẹp

Đã xoá worktree `/home/wt/xlsx-recalc-speed2-105`, cây nguồn riêng, hai bản cài thử, overlay và profile trong
`/data/hst-agents/xlsx-recalc-speed-105/`; còn giữ `scripts/`, `fx/`, `runs/` (253 MB). Không còn Xvfb hay soffice
nào do tôi khởi động.

## Trả lời các câu mở của lượt trước

- (a) Lượt đo: đã dùng (một lượt nặng, một lượt nhẹ).
- (b) Overlay Windows riêng: không làm, chờ MSI chung.
- (c) Độ trễ phục vụ cửa sổ: nay 500 ms (mặc định ở đầu nhánh), dưới mức 2 s được chấp nhận.

## Câu hỏi còn mở

1. Nhịp mặc định: giữ 500 ms (chưa build), hay quay về 200 ms đã build và đo (khoảng +5 %, sát ngưỡng), hay
   1 000 ms cho chắc dưới ngưỡng?
2. Giữ biến `HST_LOAD_RECALC_TICK_MS` trong bản phát hành (tiện đo trên HST5/HST3 bằng MSI chung) hay gỡ trước khi
   phát hành?
3. Khác biệt rc so với LibreOffice gốc ở `MATCH(A2&"";…)` với ô boolean: có phải hành vi HST cố ý không?

Status: DONE_WITH_CONCERNS
