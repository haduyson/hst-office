# Pha 4j: mở/lưu tệp lớn (xlsx trước), HST Office 1.0.3

Cập nhật: 19/11/2026 13:40 (Asia/Saigon). Nhánh `perf/large-file-1.0.3` @6dc6f03b (đã merge `feat/lo-26.8.3.1` @5c696fa9), worktree
`/home/wt-103-large-file`, scratch `/data/hst-agents/large-file-103/`.

## 1. Nghiên cứu upstream (đã kiểm trên mã 26.8.3.1)

| Nguyên nhân | Sửa/ý tưởng upstream | Link, ngày | Có trong 26.8.3.1? | Áp dụng cho HST |
|---|---|---|---|---|
| xlsx tính lại chiều cao dòng tối ưu sau khi nhập (nguồn gốc chậm) | d15c4caaba, tdf#123026 | [commit](https://git.libreoffice.org/core/commit/d15c4caabaa21e0efe3a08ffbe145390e802bab9), 07/2023 | Có (`workbookhelper.cxx:658`) | Là hành vi hiện tại |
| Tính lại tốn kém | Tuỳ chọn `RecalcOptimalRowHeightMode` (luôn/không/hỏi), xlsx theo từ 24.8 | [2d2974f2](https://git.libreoffice.org/core/commit/2d2974f22ab59ea7dab1aee778308c4f50ff5464), [09d20ef6](https://git.libreoffice.org/core/commit/09d20ef6bd90d33a71b581d22d1312c5d26eb32b), 02–03/2024 | Có, mặc định "luôn" | Đổi mặc định = đổi chiều cao dòng → cần chủ sở hữu quyết |
| Mọi dòng đều customHeight vẫn đo | Thoát sớm khi mọi dòng thủ công, tdf#163872 | [1bc4835b](https://git.libreoffice.org/core/commit/1bc4835bd00d12bee93671a01423f4646f4622f0), 11/2024 | Có | Không giúp tệp không có `ht` |
| Nhiều định dạng/định dạng điều kiện/ghi chú: 500 s | Bỏ UNO, sửa O(n²), ScCondFormatItem băm được, tdf#166684 | [bug](https://bugs.documentfoundation.org/show_bug.cgi?id=166684), 05/2025 | Có | Đã có |
| Đăng ký định dạng ô O(n²) | Băm trong `registerAndCheck` | b1df578645, 01/2026 | Có (HST có bản vá riêng tương tự) | Đã có |
| `ht` không có customHeight | Upstream cố ý vẫn tính lại (tdf#174013, Justin Luth 27/10/2026) | [bug](https://bugs.documentfoundation.org/show_bug.cgi?id=174013) | — | "Tin `ht`" đi ngược ý upstream, đổi chiều cao → không làm khi chưa có quyết định |
| Tính chiều cao dòng đa luồng/lười | Không có ở upstream (26.8, master) | — | — | Rủi ro cao, không làm |

Collabora: không tìm thấy bài 2023–2026 về chiều cao dòng; CODE 25.04 chỉ ghi "xlsx nhanh hơn" (khớp tdf#166684).

## 2. Đo nền (Linux Xvfb, gói q261118-173127-b061, nice 19, gui, cgroup 8 GB, 1 lần; máy chung, nhiễu ±15 %)

| Tệp | Mở (s) | Lưu xlsx (s) | Lưu ODF (s) | RSS đỉnh (MB) | cgroup đỉnh (MB) |
|---|---|---|---|---|---|
| xlsx-formats 48 MB (ca ~270 s của 4d) | 391* | 178 | 138 | 2377 | 3314 |
| xlsx-formats 48 MB, tắt tính chiều cao dòng | 235* | 193 | 221 | 2338 | 3190 |
| xlsx-ketoan 50 MB | 43 | 99 | 65 | 2883 | — |
| xlsx-ketoan 50 MB, chỉ mở (không lưu) | 74* | — | — | **958** | — |
| xlsx-congthuc 50 MB | 58 | 85 | 105 | 3219 | 4467 |
| xlsx-ketoan 100 MB | 121 | 396 | 182 | 5417 | 7541 |
| xlsx-congthuc 100 MB | 156 | 285 | 477 | 6050 | 8545 |
| docx-text 50 MB | >1800 (chưa xong) | | | 5600+ | |

\* có lần đo/perf khác chạy song song. 200 MB xlsx và docx/pptx đang chạy (`runs/base/*.jsonl`).
Docx/pptx đã giao agent khác (S0, 21:55); số nền của tôi để ở `runs/base/base-dp*.jsonl`.

## 3. Nguyên nhân đã chứng minh (perf DWARF, thư viện sc không strip lấy từ slot VM103, build-id trùng gói)

- **Bộ nhớ:** mở ketoan-50 chỉ ~0,96 GB RSS (heaptrack không giao diện: heap 662 MB; ketoan-100: 1,22 GB, tuyến tính).
  **Đỉnh 2,9 GB là lúc lưu**: heaptrack lưu xlsx headless ketoan-50: heap đỉnh 2,11 GB, trong đó chuỗi `XclExpString`
  tạo cho từng ô chữ 553 MB + bộ đệm ký tự 192 MB (phần lớn trùng nhau), bản ghi ô `XclExpCellTable` 562 MB.
  **xlsx 200 MB "OOM" cũng là lúc lưu**: đường RSS ketoan-200 ~2,8 GB khi mở xong, rồi tăng ~1 GB/phút trong lúc
  lưu tới trần 8 GB (congthuc-200: oom_kill=1). Đang đo lại chỉ-mở 200 MB để xác nhận.
- **Mở xlsx-formats:** pha chiều cao dòng ≈ 40 % thời gian mở. Trong pha này: tra font lại cho mọi ô
  (`OutputDevice::ImplNewFont` qua `GetTextHeight`) 37 %; `memmove` O(n²) trong `ScCompressedArray::SetValue`
  của mảng chiều cao 9 % (chính là "memmove ẩn" của 4d); `GetScriptType` 13 %; `GetString` 11 %; định dạng điều kiện 8 %.
  Phần nhập (ngoài chiều cao dòng) ≈ 60 % → riêng chiều cao dòng không đủ 3×.
- **Lưu xlsx:** `XclExpString::IsLessThan` 17 % (bảng chuỗi dùng chung 2048 xô vector có thứ tự, băm 16 bit);
  dựng font Excel cho mỗi ô chữ 19 %.

## 4. Bản vá (cuối series)

| Bản vá | Nội dung | Hook (dòng trong tệp LO) | HST (tệp mới) |
|---|---|---|---|
| `hst-calc-optimal-row-height-pass.patch` | Cache chiều cao chữ theo (định dạng, style ĐKĐD, định dạng bảng, script) cho ô một dòng; mảng chiều cao một ô/dòng | ~25 (column.hxx, rowheightcontext.hxx, column2.cxx) | `sc/inc/hstrowheights.hxx`, `sc/inc/hsttextheightcache.hxx` (~190) |
| `hst-calc-xlsx-export-string-font-index.patch` | Chỉ mục băm cho bảng chuỗi dùng chung; cache font theo định dạng ô + script; ô chữ dùng chung bản sao của bảng | ~30 thêm, ~35 xoá mã chết (xecontent, xehelper, xetable, xecontent.hxx, xestyle.hxx) | `sc/source/filter/inc/hstxlsexportcache.hxx` (~100) |
| `hst-calc-condformat-apply-memo.patch` | Nhớ kết quả gộp định dạng ĐKĐD theo định dạng nguồn khi nhập | ~8 (attarray.cxx) | `sc/inc/hstpatternmemo.hxx` |
| `hst-calc-xlsx-style-ranges-no-copy.patch` | cherry-pick -x c6221321 (feat/misc-1.0.3), cùng vị trí series | — | — |
| `hst-calc-xlsx-release-shared-strings.patch` | Giải phóng bảng chuỗi oox ngay sau khi đọc xong các sheet | 4 | — |
| `hst-calc-xlsx-shared-formula-join-on-import.patch` | Gom nhóm công thức chia sẻ ngay khi tạo ô (bỏ bản sao token từng ô); chỉ khi tương đương mọi mặt, nếu không để đường cũ | 6 (formulabuffer.cxx) | `sc/source/filter/inc/hstsharedformulajoin.hxx` (~120) |
| `hst-calc-xlsx-export-packed-text-cells.patch` | Ô chữ thường của xlsx giữ 8 byte/ô trong "dải" của dòng thay vì một bản ghi ~90 byte; SaveXml ghi y hệt | 7 (xetable.cxx/.hxx) | `sc/source/filter/inc/hstxlsxpackedlabels.hxx` (~100) |
| `hst-calc-xlsx-sst-plain-strings.patch` | Mục SST thuần đưa vào pool ngay khi đọc, bỏ RichString trước mục kế (hết ~175 MB trang allocator bị giữ — phát hiện của Codex); ô lấy chuỗi đã pool, không intern lại từng ô | ~25 (sharedstringsbuffer, sheetdatabuffer, richstring.hxx, documentimport) | `sc/source/filter/inc/hstsstplainstrings.hxx` (~80) |
| `hst-calc-row-height-script-type-memo.patch` | Pha chiều cao dòng: hệ chữ (script type) tính một lần cho mỗi (chuỗi, định dạng số) trong một lần tìm ô edit | ~15 (column.hxx, column.cxx, column2.cxx, column3.cxx) | `sc/inc/hstscripttypememo.hxx` (~80) |
| `hst-calc-xlsx-export-packed-formula-cells.patch` | Ô công thức ngoài ma trận của xlsx: 16 byte/ô trong "dải" của dòng thay vì XclExpFormulaCell + token BIFF; ghi bằng cùng mã SaveXml | phần đuôi SaveXml tách thành helper, 8 dòng ở chỗ tạo ô (xetable.cxx), 5 khai báo (xetable.hxx) | `sc/source/filter/inc/hstxlsxpackedformulas.hxx` (~100) |
| `hst-calc-xlsx-release-freed-memory.patch` | `malloc_trim(0)` một lần sau import và một lần sau export xlsx (glibc; Windows không làm gì) | 2 lời gọi trong ExcelFilter::filter | `sc/source/filter/inc/hstreleasefreedmemory.hxx` |
| `hst-calc-xlsx-export-packed-number-cells.patch` | Ô số (RK/NUMBER) của xlsx: 16 byte/ô trong dải của dòng, giữ giá trị bản ghi sẽ ghi | 11 dòng (xetable.cxx) | `sc/source/filter/inc/hstxlsxpackednumbers.hxx` |
| ~~`hst-calc-import-shrink-cell-blocks.patch`~~ | **Bỏ**: test chèn 1000 dòng sau khi cắt khối cho ô sai dòng (lỗi đúng đắn); lợi ích ≤40 MB heap, ~0 RSS | — | — |

Không đổi hành vi: fuzz 400 lượt mảng mới so với `ScCompressedArray`; test `testOptimalRowHeightsOnePassEqualsRowByRow`;
test A/B trong cùng tiến trình (biến môi trường chọn đường cũ): `testXlsxSharedFormulaGroupsAsTheyAreCreated`
(nhóm, recalc mode, dirty, công thức, giá trị trước/sau CalcAll; 8 tình huống biên) và
`testXlsxPacked{Text,Formula,Number}CellsWriteTheSameSheet` (sheet1/sharedStrings/styles/workbook giống hệt);
`testOptimalRowHeightOfTheFirstRowAlone`, `testXlsxImportAndExportReleaseFreedMemory`. Mỗi bản vá có công tắc HST_SC_*_OFF.

**Fixture lỗi (đã sửa):** Excel 2021 từ chối congthuc/formats cũ: công thức chia sẻ có tham chiếu sheet khác
(VLOOKUP vào DanhMuc) — Excel chỉ nhận dạng từng ô (log sửa chữa: "Removed Records: Shared formula"). Thêm lỗi TEXT
tháng xấp xỉ trong congthuc. Bộ sinh sửa (b6de0479), `fixtures-v2/`; Excel mở sạch, tính lại 0 ô đổi. HST đọc đúng
tệp lỗi (VLOOKUP tính lại khớp giá trị lưu); export HST luôn ghi công thức từng ô (không có `t="shared"`).

## 5. Kết quả trước/sau (gói cuối 6dc6f03b: Linux q261119-112357-5f6b, MSI q261119-112400-59d7)

**ketoan-50, Windows HST4** (agent benchmark, OnMainThread=True, trung vị, nền feat/lo vs 9f5b; 59d7 đang đo lại):

| Chỉ số | Nền | Sau vá |
|---|---|---|
| WS ổn định sau mở | 815 MB | **657 MB** (−158 MB; gate ~660 MB đạt) |
| Mở lạnh / ấm | 32,3 / 30,8 s | 28,2 / 26,8 s |
| Lưu xlsx | 47,2 s | **29,1 s** (−38 %) |
| WS đỉnh khi lưu | 2,51 GB | **1,51 GB** (−1,0 GB) |

**200 MB xlsx, gate ship 16 GB** (Linux, cgroup 16 GB không swap, có giao diện; máy chung → thời gian nhiễu):

| Tệp | Nền | Sau vá (291c; congthuc lại trên 5f6b) |
|---|---|---|
| congthuc-200 | OOM khi lưu ở 8 GB | mở 230 s, lưu xlsx 245 s, ODF 373 s, RSS đỉnh **8,61 GB**, oom 0 |
| ketoan-200 | OOM khi lưu ở 8 GB | mở 230 s, lưu 373 s, đỉnh 5,74 GB (đạt cả 8 GB) |
| formats-200 (2 sheet, Excel mở sạch) | — | mở 390 s, lưu 624 s, đỉnh 5,01 GB (đạt cả 8 GB) |

Chủ sở hữu (12:58) chọn 16 GB làm mục tiêu 200 MB; congthuc-200 không vừa 8 GB (sau mở 6,6 GB; 5,4 GB sau trim;
lưu thêm ~3 GB). MALLOC_ARENA_MAX=1/2: vẫn OOM, không giảm đỉnh. malloc_trim trên heap 200 MB: ~0,05 s.

**Khác (Linux):** formats-50 mở 254–391 → 86–95 s (~3–4×); congthuc-50 58 → 41 s; ketoan-50 RSS sau mở 949 → 815 MB;
lưu 50 MB RSS đỉnh ketoan 2883 → 1716 MB; heap đỉnh lưu congthuc-50 2,05 → 1,72 GB; chèn 1000 dòng không chậm hơn.

**Đúng đắn:** A/B byte mọi đường đóng gói (text, SST, formulas, numbers) trên 244 tệp corpus: 220 giống, 24 khác = đúng
tập không tất định của nền (lưu hai lần cùng bản cũng khác); ketoan/congthuc-50 giống hệt; formats-50 chỉ khác GUID
`x14:id` ngẫu nhiên. Chiều cao dòng: 909 sheet, 0 khác, 0 crash.

## 6. Crash HST4 (ship blocker) — nguyên nhân là harness, không phải sản phẩm

- Dump đầy đủ: luồng lỗi là luồng cầu URP (binaryurplo/mscx_uno), luồng chính rảnh. `ListBox::ImplInit`+0x287 trên
  ListBox mà bộ nhớ `this` đã thành `ImplListBoxFloatingWindow` (giải phóng giữa lúc dựng). Tạo frame FloatingWindow từ
  luồng phụ → `SendWndMessage_impl` nhả SolarMutex → luồng chính chạy `maContextChangeUpdate` của sidebar, huỷ panel.
  `KERNELBASE+0x6567c` mã 0 = `SalAbort`; giống lỗi 15/11. Nền bddb4a2b cũng crash 1/29.
- Người dùng không đi đường này; rà mã HST: không mã sản phẩm nào load tài liệu ngoài luồng chính. S0 thêm quy tắc
  `OnMainThread=True` cho harness.
- **Gate:** 9f5b 0/20 (OnMainThread), b520 0/10, 9f5b không cờ 0/5; 59d7 kiểm tra lại 5 lần mở.

## 7. Lỗi thật của tôi đã sửa (f29738f5)

`hst-calc-optimal-row-height-pass`: vùng chiều cao chỉ gồm dòng 0 → hỏi dòng −2 → đọc trước đầu vector → crash khi mở
xlsx (gdb: `HstRowHeights::GetRangeData`). Trước đó tôi coi filters_test3 "lỗi giống nền" mà không so tên test. Sửa: dòng
âm đọc như dòng 0 (như `ScCompressedArray`) + test. Mọi gói trước f29738f5 có lỗi này.

## 8. Build/test

- @6dc6f03b (4742): **9/9 pass** (export_test 1–6, filters_test3, filters_test5, ucalc_condformat). @f29738f5 (7553):
  13/15, 2 lỗi = lỗi nền, đã sửa ở nền 5c696fa9 (đã merge). @441ca406 (d849): 6/6.
- memcap "bị bỏ qua" lúc đầu và nhiều lần treo sau: tệp `.~lock` do office bị kill/OOM để lại → hộp thoại "Tài liệu đang
  được dùng" chờ hết timeout. Bài học: xoá lock của mình sau mỗi lần kill/OOM, dùng bản sao fixture riêng cho chạy song song.
- Đã báo integrator (a8e7cd8a725a6255c) tip cuối 6dc6f03b cho rc/1.0.3.

## 9. Rủi ro / còn lại

- "Mở 50 MB nhanh ≥3×" chỉ đạt formats; ketoan/congthuc ~1,4× (Linux), ketoan HST4 mở −13 %.
- Lưu congthuc-200 cần ~8,6 GB RSS: máy 8 GB sẽ dùng swap/OOM; muốn 8 GB cần ghi từng dòng khi dựng (1–2 ngày).
- Cache chiều cao chữ bỏ `SetFont` khi trúng cache; SST index khác cũ chỉ khi cùng chữ khác cờ Unicode.

Status: DONE_WITH_CONCERNS
Summary: 11 bản vá xlsx; HST4 ketoan WS −158 MB, lưu −38 %, đỉnh lưu −1 GB; 200 MB đạt 16 GB; crash HST4 0/20 (do harness); sửa crash dòng 0.
Concerns: congthuc-200 không vừa 8 GB (chủ sở hữu chấp nhận 16 GB); 3× chỉ đạt formats; số 59d7 HST4 do agent benchmark gửi S0.
