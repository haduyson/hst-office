# Tăng tốc tính lại lúc mở .xlsx không có kết quả lưu sẵn (HST Sheets 1.0.5)

Ngày 04/12/2026, tác tử fullstack (Fable). Nhánh `perf/xlsx-open-recalc-speed-1.0.5` (đã đẩy, đầu nhánh `05aecfdf`),
patch `patches/libreoffice/hst-calc-open-recalc-speed.patch` nối cuối `series`, ngay sau
`hst-calc-xlsx-recalc-progress.patch`. Không gộp rc, không đổi VERSION, không ký.
Công cụ, tệp mẫu, kết quả đo: `/data/hst-agents/xlsx-recalc-speed-105/` (`scripts/`, `fx/`, `runs/`).

## Kết quả

Có một tối ưu an toàn và đáng kể: SUMIF, AVERAGEIF, COUNTIF, COUNTIFS, SUMIFS… của một nhóm công thức tính đa luồng
lấy dòng khớp từ một chỉ mục của cột tiêu chí thay vì quét cả cột cho từng công thức. Kết quả mọi ô giống hệt bản
trước patch và giống LibreOffice gốc 26.8.3.

Số đo trên máy chủ Linux 32 luồng (máy đang có tải của tác tử khác, load 20-40), tệp `fheavy-nocache.xlsx`
5,7 MB/75 000 dòng, bản trước = .deb rc `q261204-030542-a33c`, bản sau = cùng .deb + overlay sc của job
`q261204-102453-f42f`:

| Phép đo | Trước | Sau | Tỉ lệ |
|---|---|---|---|
| Nạp + tính + xuất CSV, 32 luồng (3 lần mỗi bên) | 93 / 108 / 112 s, 1 682-1 706 s CPU | 30 / 35 / 32 s, 177-205 s CPU | 3,2 lần (CPU 9 lần) |
| Như trên, giới hạn 4 lõi (`taskset -c 0-3`, `MAX_CONCURRENCY=4`) | 349 s, 1 184 s CPU | 41 s, 100 s CPU | 8,4 lần |
| Mở bằng giao diện (Xvfb), tới lúc tiêu đề có tên tệp | 91 s | 30 s | 3 lần |
| Tệp chỉ có cột SUMIF | 31 s, 477 s CPU | 7 s, 13 s CPU | 4,5 lần |
| Tệp chỉ có cột COUNTIFS | 61 s, 1 063 s CPU | 8 s, 33 s CPU | 7,6 lần |
| Tệp chỉ có cột COUNTIF | 26 s, 530 s CPU | 5 s, 8 s CPU | 5 lần |
| LibreOffice gốc 26.8.3, cả tệp (đối chứng) | 80 s, 1 419 s CPU | – | – |

Ba chỗ móc (SUMIF/AVERAGEIF, COUNTIF, COUNTIFS/SUMIFS…) là ba hunk độc lập trong `interpr1.cxx`, mỗi hunk đều vượt
ngưỡng 30 %. **Chưa đo trên Windows (HST5/HST3)**: chưa có bản build Windows của nhánh này (xem "Chưa làm").
Số 119 s/10,6 phút của HST5 là số gốc của báo cáo debugger; theo tỉ lệ Linux, kỳ vọng khoảng 40 s (28 luồng) và
khoảng 1-1,5 phút (4 lõi), cần đo lại bằng MSI chung.

## (a) Nguyên nhân O(N²)

- 91 % thời gian CPU của tệp mẫu là hai cột SUMIF và COUNTIFS (1 540 trên 1 690 s CPU; đo bằng các tệp biến thể
  chỉ chứa một loại công thức, `runs/base-*/time.txt`). Mỗi công thức so tiêu chí với cả 75 000 ô của cột
  (`ScQueryCellIteratorDirect`), 75 000 lần cho mỗi cột, khoảng 100 ns một ô.
- `ScSortedRangeCache` (cache sắp xếp cho COUNTIF/COUNTIFS/tra cứu) **bị LibreOffice gốc tắt cứng**:
  `CanBeUsedForSorterCache` trong `sc/source/core/data/queryiter.cxx` có `#if 1 … return false;` (tdf#151958: tìm nhị
  phân sai với chuỗi). SUMIF chưa bao giờ dùng cache này. Không phải do hard recalc hay do tính đa luồng tắt nó.
- `ScLookupCache` (MATCH/VLOOKUP) có được dùng, nhưng khoá theo địa chỉ ô hỏi, nên 75 000 công thức ở 75 000 ô khác
  nhau không dùng lại được gì; mỗi công thức vẫn quét vùng tra.
- Phần còn lại sau patch: INDEX/MATCH 17-18 s **một luồng** (nhóm công thức này không tính đa luồng), VLOOKUP 5-6 s,
  SUMPRODUCT 9-11 s, nạp tệp khoảng 5 s.

## (b) Hoãn tính (chỉ tính vùng đang hiển thị): bỏ

Không làm, và chưa đo thử; các lý do dưới đây suy từ mã và từ hai báo cáo trước. (1) Ngay sau khi nạp, bước tính
chiều cao dòng và job `ExcelAddinCallsJob` (`findAll` trên cả trang) đọc mọi ô, nên nhiều khả năng việc tính vẫn xảy
ra lúc mở, chỉ chuyển sang đường tính từng ô; (2) lưu, in, lọc, biểu đồ,
định dạng điều kiện đều phải kéo tính đủ, mỗi đường là một chỗ có thể sai; (3) phải sửa đúng chỗ tác tử thanh tiến
trình đang sửa (`workbookfragment.cxx`); (4) sau patch này phần tính còn 30-40 s nên lợi ích còn lại nhỏ so rủi ro.

## (c) Patch HST có chặn tối ưu của LO gốc không: không

Đã đọc các patch đụng `sc/source/core` (formula group, shared formula, threadpool, string pool, dynamic array, hàm
Excel). Không patch nào tắt cache hay tính đa luồng; cache sắp xếp bị tắt ngay trong mã gốc 26.8.3.1.

## Cách làm và vì sao kết quả không thể khác

Tệp mới `sc/source/core/hst/hstequalmatchindex.cxx` (+ header), ba chỗ móc trong `interpr1.cxx` (một `else if` đặt
trước phép quét cũ, phép quét giữ nguyên), hai lời gọi dọn trong `formulacell.cxx`, một dòng `Library_sc.mk`. Tệp
gốc chỉ thêm dòng, không sửa dòng nào.

- Công thức đầu tiên của nhóm dựng chỉ mục cột tiêu chí: ô số xếp theo giá trị; ô khác xếp theo định danh chuỗi
  (không phân biệt hoa thường) lấy bằng chính `ScQueryEvaluator::getCellSharedString`.
- Chỉ mục chỉ **đề xuất** dòng, là tập bao mọi ô bộ so khớp có thể coi là bằng (cửa sổ số rộng hơn
  `approxEqual`). Từng dòng đề xuất do chính `ScQueryCellIteratorDirect` quyết định trên vùng một dòng. Dòng được trả
  theo đúng thứ tự phép quét nên tổng cộng cùng các ô theo cùng thứ tự.
- Chỉ phục vụ một tiêu chí "bằng" trên một cột (số, hoặc chữ khớp cả ô; không ký tự đại diện/regex, không khớp ô
  trống), vùng từ 256 dòng, nhóm từ 10 công thức. Mọi trường hợp khác quét như cũ.
- Chỉ dùng trong các luồng của một lượt tính nhóm đa luồng và bị xoá trước và sau lượt đó. Không giữ qua lần sửa
  nào, nên không có cơ chế làm mất hiệu lực để sai. Vùng có ô chưa tính, hoặc chồng lên nhóm đang tính, không lập
  chỉ mục.
- Công thức tính không đa luồng (ô lẻ, tắt đa luồng) không đổi gì.

## Kiểm đúng kết quả

- Tệp mẫu 75 000 dòng × 12 cột: CSV giá trị thô của bản sau **giống từng byte** bản trước và LibreOffice gốc 26.8.3;
  cũng khớp 75 000/75 000 dòng với giá trị tính độc lập bằng Python (cách Excel tính trên số nguyên).
- Tệp kiểm `fx/edge.xlsx` (4 000 dòng × 24 cột, `scripts/make_edge_xlsx.py`): khoá trộn chữ hoa/thường tiếng Việt, số,
  số dạng chữ, boolean, lỗi #DIV/0!/#N/A, chuỗi rỗng, ô trống, 0,1+0,2 và 0,3, số lớn 1e15; tiêu chí thường, ký tự
  đại diện, toán tử, rỗng; SUMIF/COUNTIF/COUNTIFS/SUMIFS/AVERAGEIF/AVERAGEIFS/MAXIFS/MINIFS cả cột và vùng giới hạn,
  INDEX/MATCH chính xác, MATCH và VLOOKUP gần đúng, VLOOKUP chính xác, SUMPRODUCT mảng. Bản sau = bản trước =
  LibreOffice gốc, giống từng byte cả 3 trang (thời gian 170 s → 80 s).
- 6 tệp biến thể và bản chạy 4 lõi: CSV giống bản trước.
- `tests/unit/test_calc_open_recalc_speed_patch.py` (9 test) đạt; lint patch, `test_patch_series_complete` đạt; patch
  áp sạch fuzz 0 lên cây đã có patch thanh tiến trình.
- **CppUnit chưa chạy được.** `testHstEqualMatchIndexSameAsScan` (thêm vào `CppunitTest_sc_ucalc_parallelism`) hỏng
  biên dịch ở lượt build duy nhất: test gọi `setThreadingFlag`, hàm private của fixture. Đã sửa (test tự đặt cấu
  hình), nhưng bản sửa chưa được biên dịch.

## Trạng thái nhánh và build

- Một lượt build: `q261204-102453-f42f` (`--modules sc --test`, commit `c6d65156` = rc + patch). Thư viện sc biên dịch
  và liên kết sạch; mọi số đo ở trên là của bản này. Lượt gửi thứ hai (cùng loại, để chạy CppUnit) bị hệ thống
  quyền từ chối, tôi không tìm cách vượt.
- Nhánh thanh tiến trình đã đẩy nên tôi đưa nó vào nhánh của mình. Force-push bị từ chối, nên tôi **gộp (merge)**
  thay vì rebase: `2d25bcbe` gộp `origin/fix/xlsx-open-recalc-progress-1.0.5`, cây tệp trùng với bản rebase. Muốn
  lịch sử thẳng thì squash khi tích hợp.
- **Mã hiện trên nhánh khác bản đã build ở ba chỗ, đều chưa biên dịch:** (1) tệp test như trên; (2) hai lời gọi
  `ClearEqualMatchIndexes()` trong `formulacell.cxx` chuyển từ quanh từng lượt luồng ra quanh cả lượt tính nhóm;
  (3) ngữ cảnh hunk theo patch thanh tiến trình. Tệp chỉ mục và `interpr1.cxx` giống hệt bản đã build.

## Rủi ro

1. **Tương tác với patch thanh tiến trình (quan trọng).** Patch đó chia lượt tính nhóm thành các khúc khoảng 200 ms
   và xử lý sự kiện cửa sổ giữa các khúc; cỡ khúc tự chỉnh theo thời gian khúc trước. Nếu dựng lại chỉ mục cho từng
   khúc thì với cột dài (ước từ khoảng 500 000 dòng, dựng chỉ mục lâu hơn 200 ms) cỡ khúc co về tối thiểu và việc
   tính gần như đứng. Vì vậy chỉ mục được giữ qua các khúc của một nhóm. Điều này dựa trên đúng giả định của patch
   kia: sự kiện xử lý giữa hai khúc không sửa ô của tài liệu đang nạp. Tổ hợp hai patch **chưa được build và chưa
   đo**.
2. CppUnit và ba chỗ khác bản build nêu trên chưa qua biên dịch; cần lượt build chung kế tiếp xác nhận.
3. Chưa đo Windows.
4. Bộ nhớ: chỉ mục tốn khoảng 24-40 byte cho mỗi ô không trống của cột tiêu chí, giải phóng khi nhóm tính xong
   (RSS đỉnh tệp mẫu không đổi: 572 MB trước và sau).
5. Lợi ích phụ thuộc nhóm công thức có được tính đa luồng hay không; công thức không gộp nhóm hoặc máy tắt đa luồng
   không nhanh hơn (cũng không chậm hơn).
6. Máy đo đang có tải khác nên thời gian thực dao động khoảng ±10 %; giây CPU ổn định hơn.

## Chưa làm / đề xuất

- Build chung (Linux + MSI) của rc có cả hai patch, chạy `CppunitTest_sc_ucalc_parallelism` và
  `CppunitTest_sc_parallelism`, rồi đo trên HST5/HST3 bằng `D:\hst-test\calc-black` (28 luồng và 4 lõi).
- Bước kế tiếp đáng làm nhất: INDEX/MATCH khớp chính xác (17-18 s một luồng trên tệp mẫu, hơn nửa thời gian còn
  lại). Cần phạm vi sống khác (không đa luồng) nên rủi ro cao hơn; chưa làm.
- Tiêu chí rỗng trên cả cột (`$A:$A`) vẫn duyệt đủ 1 048 576 dòng cho từng công thức (thấy ở tệp kiểm); COUNTIFS
  vẫn cộng một mảng N phần tử cho từng công thức. Cả hai là hành vi gốc.

Dọn dẹp: đã xoá worktree `/home/wt/xlsx-recalc-speed-105` và các bản sao tạm (cây sc, bản cài thử, profile); còn
giữ `scripts/`, `fx/`, `runs/` (146 MB) trong `/data/hst-agents/xlsx-recalc-speed-105/` làm bằng chứng. Xvfb `:79`
và mọi soffice tôi khởi động đã dừng.

## Câu hỏi còn mở

1. Có cho gửi thêm một lượt `--modules sc --test CppunitTest_sc_ucalc_parallelism` (khoảng 13 phút, -j6) cho đầu
   nhánh hiện tại không, hay chờ lượt build chung sau lần gộp rc thứ hai?
2. Tác tử thanh tiến trình có xác nhận được rằng không sự kiện nào giữa hai khúc sửa ô của tài liệu đang nạp không?
   Chỉ mục giữ qua các khúc dựa trên điều đó.
3. Có làm tiếp INDEX/MATCH trong 1.0.5 không, hay để 1.0.6?

Status: DONE_WITH_CONCERNS
