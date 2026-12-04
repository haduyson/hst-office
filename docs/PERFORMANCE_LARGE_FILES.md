# Mở tệp lớn: bộ đo và các bản vá

Bộ đo thời gian mở tài liệu lớn (bảng tính, văn bản, tệp văn bản thuần) của một bản build HST Office, dùng
được với đầu ra của [hàng đợi build](BUILD_MATRIX.md#hàng-đợi-build-cục-bộ-agent-tự-dùng) trên máy Linux
và trên máy thử Windows (HST4, HST5). Mọi tệp thử đều là dữ liệu tổng hợp, không đọc tệp của người dùng.

## Chạy

```bash
# Linux: .deb của một job trong hàng đợi (hoặc đường dẫn .deb); không cài gì, chạy dưới Xvfb riêng (:73)
scripts/perf/large-file-open-local.sh linux <job-id|.deb> /data/hst-agents/<việc>/runs/after --label after
# Windows: MSI được bung thành ảnh quản trị (msiexec /a) trong D:\hst-test\large-open, chạy trong phiên SSH
scripts/perf/large-file-open-local.sh hst4 <job-id|.msi> /data/hst-agents/<việc>/runs/win-after \
  --label win-after --mode cli --cpus 4
```

- Tuỳ chọn chuyển cho [`large-file-open.py`](../scripts/perf/large-file-open.py): `--only a,b` (chỉ một số
  tệp), `--mode gui|cli|headless` (cửa sổ thường / mở như nhấp đúp / ẩn), `--seed spell` (bật kiểm tra chính tả
  tự động), `--seed norowheight|nothreads|toolbar|tabbed`, `--cpus N` (chỉ dùng N bộ xử lý logic, như máy 4 nhân),
  `--repeat N`, `--timeout S`, `--save` (đo thêm lưu lại và bản sao ODF của AutoRecovery), `--full-layout` (Writer:
  thời gian tới khi toàn bộ văn bản được dàn trang), `--probe S` (độ trễ một lệnh cần khoá chính trong S giây sau khi mở).
- Mở nhiều bảng tính cùng lúc trên Windows và đo thời gian cửa sổ "Not responding":
  [`large-file-open-multi.py`](../scripts/perf/large-file-open-multi.py) (chạy bằng Python của bản cài, trong phiên
  có màn hình: `remote.py hst5 ui ...`; phiên SSH không có cửa sổ hiển thị).
- Tệp thử: [`large_file_fixtures.py`](../scripts/perf/large_file_fixtures.py) ghi một lần vào
  `$LFO_FIXTURES` (mặc định `<out>/../fixtures`); `FIXTURE_ARGS="--rows 60000"` đổi kích thước.
- Kết quả: `<out>/<label>.jsonl` (mỗi lần mở một dòng: `load` = tải xong, `idle` = văn phòng rảnh sau đó,
  `peak_mb`, `office_exit` khi văn phòng thoát với mã lỗi, `error: timeout`) và `<out>/summary.md`
  ([`large-file-open-summary.py`](../scripts/perf/large-file-open-summary.py), nhiều nhãn trong một thư mục thì
  thành nhiều cột: trước/sau).
- Trên Windows phiên SSH không có màn hình: dùng `--mode headless` hoặc `cli`; không dùng phiên của Admin.
  `HST_REMOTE` trỏ tới `remote.py` của bộ thử máy Windows thật.

## Nguyên nhân đã tìm và bản vá (1.0.2)

| Bản vá | Triệu chứng | Nguyên nhân |
|---|---|---|
| `hst-calc-xlsx-shared-formula-results.patch` | `.xlsx` nhiều cột công thức kéo xuống (SUMIF, VLOOKUP…) mở rất lâu, máy 4 nhân như treo | Kết quả lưu sẵn của công thức dùng chung bị để "bẩn", bước tính chiều cao dòng cuối lúc nhập đọc mọi ô nên tính lại cả bảng |
| `hst-threadpool-no-timeout-abort.patch` | Sau 10 phút tính toán, HST Sheets tự thoát (Windows: mã 0xC0000409) | Bản phát hành ném ngoại lệ khi chờ nhóm luồng quá 10 phút, trong khi các luồng còn dùng dữ liệu của khung đang chờ; nay chờ tiếp và ghi cảnh báo |
| `hst-calc-pattern-registry-hash-index.patch` | Bảng tính có hàng nghìn định dạng ô mở mất vài phút | Mỗi lần đăng ký định dạng quét tuyến tính mọi định dạng cùng kiểu ô; nay tra bằng chỉ mục băm |
| `hst-writer-layout-nexts-only-with-objects.patch` | Tệp `.txt` 50 MB tải xong nhưng văn phòng bận 100 % CPU hơn 15 phút ("mở mãi không xong") | Lần dàn trang đầu gom mọi đoạn phía sau cho từng đoạn (bậc hai theo số đoạn); nay chỉ gom khi trang có đối tượng neo |

Còn lại (gốc LibreOffice, chưa sửa): tệp văn bản thuần rất lớn không có bộ nhớ đệm dàn trang, nên mọi đoạn ban đầu
nằm ở trang 1 và mỗi lần chuyển phần còn lại sang trang sau tốn thời gian tỉ lệ với số đoạn còn lại. Văn bản 50 MB
(~550 000 đoạn, ~11 500 trang) vẫn cần khoảng 20 phút để dàn trang hết trên máy chủ Linux (trước bản vá: hơn 25 phút
chưa xong); tệp 10 MB từ 190 s xuống 61 s.

## Tính lại toàn bộ lúc mở `.xlsx` không có kết quả lưu sẵn (1.0.5)

Tệp `.xlsx` do phần mềm kế toán/ERP hay thư viện xuất ra thường không lưu kết quả công thức, nên bộ nhập tính lại
toàn bộ ngay lúc mở (`WorkbookFragment::recalcFormulaCells` → `ScDocShell::DoHardRecalc`). Với SUMIF/COUNTIFS viết
cho từng dòng trên cả cột, mỗi công thức quét cả cột tiêu chí (`ScQueryCellIteratorDirect`): thời gian tăng theo bình
phương số dòng. Bộ nhớ đệm của LibreOffice cho việc này (`ScSortedRangeCache`) bị tắt cứng trong mã nguồn gốc
(`CanBeUsedForSorterCache` trả về `false`, tdf#151958: sai kết quả với chuỗi).

| Bản vá | Việc làm |
|---|---|
| `hst-calc-xlsx-recalc-progress.patch` | Hiện tiến trình "đang tính lại" và để cửa sổ vẽ lại trong lúc tính: nhóm công thức đa luồng được tính theo khúc khoảng 500 ms, giữa hai khúc luồng chính cập nhật thanh tiến trình và xử lý sự kiện. Trong một khúc các luồng lấy dòng theo từng khối nhỏ từ một bộ đếm chung và thôi lấy khi hết giờ, nên không luồng nào ngồi chờ luồng chậm nhất (chia cố định mỗi luồng một phần dòng làm mở chậm hơn một nửa) |
| `hst-calc-open-recalc-speed.patch` | SUMIF, AVERAGEIF, COUNTIF, COUNTIFS, SUMIFS… của một nhóm công thức tính đa luồng lấy các dòng khớp từ một chỉ mục của cột tiêu chí (`sc/source/core/hst/hstequalmatchindex.cxx`) thay vì quét cột cho từng công thức |
| `hst-calc-open-recalc-match-index.patch` | `MATCH(x; vùng; 0)`, VLOOKUP, XLOOKUP, XMATCH khớp chính xác lấy dòng từ cùng chỉ mục đó thay vì quét vùng tra cho từng công thức. MATCH không bao giờ được tính đa luồng, nên ngoài lúc tính nhóm đa luồng chỉ mục còn sống trong lúc `ScDocument::CalcAll()` (tính lại toàn bộ: lúc mở tệp không có kết quả lưu sẵn, Ctrl+Shift+F9) |

Chỉ mục chỉ **đề xuất** dòng (mọi ô có thể bằng tiêu chí); từng dòng đề xuất vẫn do chính `ScQueryCellIteratorDirect`
quyết định trên vùng một dòng, và các dòng được trả theo đúng thứ tự phép quét, nên kết quả không thể khác phép quét.
Chỉ phục vụ một tiêu chí "bằng" (số, hoặc chữ khớp cả ô, không ký tự đại diện, không khớp ô trống) trên một cột, từ
256 dòng và nhóm từ 10 công thức; mọi trường hợp khác quét như cũ. Chỉ mục chỉ tồn tại trong lúc một nhóm công thức
đang được tính đa luồng (các ô nhóm đọc khi đó đã tính xong và không đổi), không giữ qua lần sửa nào nên không có việc
làm mất hiệu lực. Công thức tính không đa luồng (ô lẻ, tắt đa luồng) quét như cũ.

Tra cứu khớp chính xác (`hst-calc-open-recalc-match-index.patch`) dùng cùng nguyên tắc: chỉ mục đề xuất các dòng có
thể chứa ô bằng giá trị cần tìm theo thứ tự tăng dần, rồi chính `lcl_LookupQuery` (hàm tra cứu gốc, cùng tham số)
quyết định từng dòng trên vùng một dòng; dòng đầu tiên nó nhận là dòng phép quét cả vùng tìm thấy đầu tiên. Không
phục vụ (quét như cũ): giá trị tìm có ký tự đại diện/regex khi tài liệu bật chúng, tuỳ chọn "tiêu chí tìm phải khớp
cả ô" tắt, chuỗi rỗng, khớp gần đúng và tìm nhị phân, tìm từ cuối, HLOOKUP, mảng, công thức volatile. Trong
`CalcAll()` mỗi ô công thức được tính đúng một lần, lần lượt, và không gì khác sửa ô, nên vùng không còn ô công thức
chưa tính thì giữ nguyên nội dung; vùng còn ô chưa tính không được lập chỉ mục (thử lại sau 64, 128… lần tra). Mọi
chỉ mục bị xoá khi `CalcAll()` bắt đầu và kết thúc, khi một lượt tính nhóm đa luồng bắt đầu hoặc kết thúc, và khi
một vùng đã được tra báo thay đổi (`ScLookupCache::Notify`). Không dùng khi tài liệu bật lặp tham chiếu vòng, và
không dùng ngoài `CalcAll()`: tính lại sau khi sửa ô vẫn quét như cũ.

Số đo (máy chủ Linux 32 luồng, `soffice --headless --convert-to csv`, tệp `fheavy-nocache.xlsx` 5,7 MB/75 000 dòng:
SUMIF và COUNTIFS cả cột, INDEX/MATCH, VLOOKUP sang trang khác, SUMPRODUCT 3 000 dòng; không có kết quả lưu sẵn):
| Phép đo | Trước (rc 1.0.5) | Sau |
|---|---|---|
| Cả tệp, 32 luồng (máy đang có tải khác) | 93–112 s, khoảng 1 700 s CPU | 30–35 s, khoảng 190 s CPU |
| Cả tệp, giới hạn 4 lõi (`taskset`, `MAX_CONCURRENCY=4`) | 349 s, 1 184 s CPU | 41 s, 100 s CPU |
| Mở bằng giao diện (Xvfb), tới lúc tiêu đề có tên tệp | 91 s | 30 s |
| Chỉ cột SUMIF | 31 s | 7 s |
| Chỉ cột COUNTIFS | 61 s | 8 s |
| Chỉ cột COUNTIF | 26 s | 5 s |

Kết quả xuất CSV (giá trị thô) của mọi ô giống hệt bản trước bản vá và giống LibreOffice gốc 26.8.3, trên tệp mẫu và
trên một tệp kiểm 4 000 dòng trộn chữ hoa/thường, số, số dạng chữ, lỗi, ô trống, tiêu chí có ký tự đại diện và toán tử.

Thêm `hst-calc-open-recalc-match-index.patch` (cùng máy, cùng tệp; "chỉ SUMIF" = rc + `hst-calc-open-recalc-speed.patch`):

| Phép đo | rc 1.0.5 | Chỉ chỉ mục SUMIF/COUNTIFS | Thêm chỉ mục tra cứu |
|---|---|---|---|
| Cả tệp, `--convert-to csv`, 32 luồng | 93–112 s | 29,4 / 29,7 s, 178 s CPU | 17,5 / 17,5 s, 150–157 s CPU |
| Chỉ cột INDEX/MATCH | – | 16,1 s | 5,5 s |
| Chỉ cột VLOOKUP (đa luồng) | – | 4,9–7,2 s, 19–29 s CPU | 5,0–5,7 s, 6,3–7,2 s CPU |
| Mở bằng giao diện, 32 luồng, tới lúc tiêu đề có tên tệp | 114 s | 28,3 / 33,0 s | 18,3 / 18,4 s (có thanh tiến trình) |
| Mở bằng giao diện, giới hạn 4 lõi | 292 s | 48,5 s | 30,2 / 33,1 s (có thanh tiến trình) |

Chi phí của thanh tiến trình (cùng một bản build, `HST_LOAD_RECALC_TICK_MS=off` là tính như không có bản vá tiến
trình): với nhịp 200 ms, mở bằng giao diện lâu hơn khoảng 5 % (4 lõi: 36,5 s so với 34,8 s, trung bình 3 lần mỗi
bên; 32 luồng: 19,9 s so với 18,6 s, 5 lần mỗi bên, máy có tải khác). Mỗi lần phục vụ cửa sổ phải dừng các luồng,
gộp và dựng lại ngữ cảnh của chúng, nên nhịp mặc định là 500 ms. `HST_LOAD_RECALC_TICK_MS=<ms>` đổi nhịp để đo.

Kết quả mọi ô (xuất CSV giá trị thô) của bản có cả ba bản vá giống hệt rc trên tệp mẫu, trên tệp kiểm 4 000 dòng ở
trên và trên tệp kiểm tra cứu `edge-lookup.xlsx` (3 trang, 2 500 câu hỏi × 16–18 công thức trên 3 000 khoá trùng
lặp: chữ hoa/thường, "a"/"A", số 1 và chuỗi "1", TRUE/FALSE, ô `#N/A` và `#DIV/0!`, ô trống, chuỗi rỗng, ký tự đại
diện, khớp một phần, khoá là công thức chưa tính; MATCH, INDEX/MATCH, VLOOKUP, XLOOKUP, XMATCH và các dạng không
dùng chỉ mục).

Còn lại (chưa sửa): SUMPRODUCT mảng (3 000 công thức × 75 000 dòng: phần lớn thời gian còn lại, nhất là trên máy 4
lõi); COUNTIFS trên N dòng vẫn cộng một mảng N phần tử cho từng công thức; tiêu chí rỗng trên cả cột (`$A:$A`) duyệt
đủ 1 048 576 dòng cho từng công thức; tra cứu khớp chính xác ngoài lúc tính lại toàn bộ (sau khi sửa ô) vẫn quét.

Kiểm thử: `CppunitTest_sc_ucalc_parallelism` (`testHstEqualMatchIndexSameAsScan`,
`testHstEqualLookupIndexSameAsScan`), `CppunitTest_sc_parallelism` (`testHstLoadRecalcChunksKeepResults`),
`tests/unit/test_calc_open_recalc_speed_patch.py`, `tests/unit/test_calc_open_recalc_match_index_patch.py`,
`tests/unit/test_calc_xlsx_recalc_progress_patch.py`.

## Kiểm thử các bản vá 1.0.2

`tests/unit/test_large_file_open_patches.py`, `tests/unit/test_large_file_open_harness.py`; các
CppunitTest `sc_subsequent_filters_test5` (`testXlsxSharedFormulaCachedResults`) và `sc_ucalc`
(`testCellAttributeRegistryManyFormats`) nằm trong chính bản vá.

## Văn bản `.docx` rất dài: số trang đo được (bản 1.0.4)

Đo với MSI 1.0.4 phát hành (bung bằng `msiexec /a`, không cài) trên các máy Windows thử nghiệm, mỗi cỡ một lần, tệp
tổng hợp A4, Times New Roman 13 pt. "Mở" là lúc `loadComponentFromURL` trả về; "dàn trang xong" là lúc `PageCount`
trả về sau khi cửa sổ rảnh. Ghi chú phát hành chỉ dùng các số chữ thuần, dạng khuyến nghị thận trọng; không hứa số
trang tối đa cho tài liệu có bảng hay ảnh.

| Loại | Trang | Mở | Dàn trang xong | RAM đỉnh | Chuỗi "Not responding" dài nhất |
|---|---|---|---|---|---|
| Chữ thuần | 4 931 | 4,5 s | 102 s | 445 MB | 5,6 s |
| Chữ thuần | 19 721 | 11,6 s | 159 s | 874 MB | 5,5 s |
| Chữ thuần | 69 006 | 27–30 s | 573–601 s (hai máy) | 1,46–1,70 GB | 5,8 s |
| Hỗn hợp (tiêu đề, mục lục, bảng, ảnh nhỏ, số trang) | 5 019 | 27,7 s | 152 s | 656 MB | 5,6 s |
| Hỗn hợp | ~20 000 | 109 s | chưa xong sau 19 phút | 1,42 GB | 5,4 s |
| Hỗn hợp | ~70 000 | 367–376 s | chưa xong sau 30 phút | 2,77 GB | 5,9 s |

Chưa rõ vì sao tài liệu hỗn hợp dàn trang chậm hơn nhiều lần, và chưa chứng minh đánh số trang đúng sau trang 65 535.
Tệp thử sinh bằng script, không phải tài liệu thật; số đo là ảnh chụp tại bản 1.0.4, đo lại khi đổi mã dàn trang.
