# Mở tệp văn phòng lớn (docx/xlsx/pptx) trên HST Office 1.0.2: đo đạc, nguyên nhân, bản vá

Ngày 2026-11-15. Nhánh (không push lên main, không tự merge):
- `fix/large-office-open` (20ec113d) và `fix/linux-gst-dfb-sink` (c306d2f1): đã qua train/1.0.2-021.
- `fix/large-office-condformat-row-cache` (9477eca3): đã qua train/1.0.2-025, đã đo HST4; chờ điều phối viên cho merge.
- `fix/large-office-condformat-fill-cache` (e5069882, có cả bản vá row cache): đang ở trạng thái ready trong train (linux + windows).

## Tóm tắt

- Lỗi "treo khi mở tệp khoảng 10 MB" không phụ thuộc cỡ tệp mà phụ thuộc **nội dung** tệp. Có 5 nguyên nhân gốc đã được chứng minh bằng stack gdb:
  1. docx có nhiều comment: comments.xml bị parse lại một lần cho mỗi comment, nên chi phí là O(N²).
  2. docx dùng nhiều màu run khác nhau ("style nặng"): grab bag băm theo khóa, cộng với StylePool tìm kiếm tuyến tính, nên cũng O(N²).
  3. xlsx có định dạng điều kiện kiểu biểu thức: với mỗi ô, RPN được biên dịch lại trong lúc tính chiều cao dòng.
  4. docx có hàng nghìn bảng: GetUniqueTableName là O(T²).
  5. docx chữ dài: thời gian dàn trang là O(đoạn × trang).
- Ca 1, 2 và 4 đã có bản vá. Ca 3 sửa được khoảng 15%. Ca 5 là dàn trang nền và **không chặn** người dùng, đo bằng phím thật: độ trễ ≤75 ms.
- Ngoài ra còn hai phát hiện:
  - Lỗi hỏng heap có sẵn trong gói batch5, đi theo extension hst-vietnamese-tools. Đã giao cho một debugger khác.
  - Linux crash khi mở pptx có video do sink DirectFB của GStreamer. Đã có bản vá trên nhánh riêng.

## Bảng kết quả theo loại và cỡ tệp (trước sửa)

"Mở" là thời gian loadComponentFromURL, tính bằng giây. TO nghĩa là quá thời gian chờ (600–900 s). "NR" là thời gian dài nhất Windows báo "Not responding". Windows chạy trên PC 4 nhân, chế độ CLI/nhấp đúp. Linux chạy Xvfb + gen.

| Loại | 5 MB b5 Win | 5 MB 1.0.1 Win | 10 MB b5 Win | 10 MB 1.0.1 Win | 10 MB b5 Linux | 50 MB b5 Win | 50 MB b5 Linux | RAM đỉnh 10 MB b5 Win |
|---|---|---|---|---|---|---|---|---|
| docx-images | – | – | 9,7 | 5,3 | 1,7 | 8,5 | 2,0 | 357 MB |
| docx-review (comment) | TO, NR 709 | TO | TO, NR 716 | TO | TO | TO | TO | 192 MB |
| docx-styles | TO, NR 772 | TO | TO, NR 716 | TO | TO | TO | TO | 276 MB |
| docx-text (chữ + bảng) | 372, NR 359 | 435 | TO, NR 140 | TO | 384 | TO | TO | 1,45 GB |
| xlsx-formulas | – | – | 7,7 | **329** | 14,0 | 31,6 | 60,2 | 659 MB |
| xlsx-pivot | – | – | 9,5 | **185** | 27,7 | 39,7 | 86,6 | 682 MB |
| xlsx-formats (+ định dạng điều kiện) | 35,7, NR 18,5 | 104 | 59,8, NR 34,9 | 245 | 114 | 409 | 688 (TO) | 685 MB |
| xlsx-sheets | – | – | 6,1 | 11,1 | 10,1 | 22,5 | 35,6 | 860 MB |
| xlsx-images | – | – | 4,2 | 15,3 | 8,9 | 4,9 | 7,7 | 433 MB |
| pptx-images | – | – | 4,3 | 4,6 | 4,0 | 5,9 | – | 383 MB |
| pptx-media (video) | – | – | 4,2 | 4,1 | **crash 139** | 5,3 | **crash 139** | 304 MB |
| pptx-shapes (1639 slide) | TO, NR 29 | TO, 18,7 GB | TO | TO, 20,5 GB | TO | TO | – | **9,5 GB** |

Ghi chú:
- Cỡ 20/30 MB không chạy. Ngưỡng treo đã lộ ra từ 5–10 MB và không phụ thuộc cỡ tệp: xlsx 50 MB vẫn mở được trong 22–40 s.
- Lưu (save / save_odf) xlsx 10 MB trên Windows mất 8–15 s / 13–21 s; ở 50 MB là 48–71 s / 66–106 s.
- Cuộn/gõ sau khi mở: cuộn ≤0,09 s, gõ ≤0,9 s với mọi tệp mở được ≤10 MB. Với xlsx-formats 50 MB thì gõ mất 4,96 s.
- So với 1.0.1: các bản sửa trước đó trong batch5 đã đưa xlsx-formulas từ 329 s xuống 7,7 s, pivot từ 185 s xuống 9,5 s, formats từ 245 s xuống 60 s.

## Kết quả trước/sau theo bản vá

| Bản vá (series, nối thêm) | Tệp đo | Trước | Sau |
|---|---|---|---|
| hst-docx-comments-parse-once.patch | docx 2000 comment có trả lời | 144,7 s | 5,2 s |
| hst-writer-autostyle-hashed-lookup.patch | docx style nặng u500 (283 trang) | mở 244,6 s, dàn trang 256,8 s | 6,3 s / 12,6 s |
| hst-calc-condformat-row-height.patch (A+B) | xlsx-formats 10 MB / 5 MB, Linux | 74,2 s / 40,6 s | 63,2 s / 34,7 s |
| hst-writer-table-name-cache.patch | docx 4000 bảng, GUI / headless | 40,4 s / 81,1 s | 32,6 s / 75,5 s |
| fix/linux-gst-dfb-sink | pptx-media 5 MB, Linux | crash 139 | mở 10,9–11,2 s (2/2) |

## Bằng chứng không đổi hành vi

- **Comment**:
  - Dump qua UNO (text, tác giả, ngày, trả lời, chữ neo, thứ tự) giống hệt nhau trên 0/1/50/2000 comment.
  - Round-trip docx→docx giống từng byte; docx→odt chỉ khác id sinh ra.
- **docx→odt, 1602 tệp upstream, đủ 4 bản vá** (cùng gói, không có extension): 1577 tệp giống hệt.
  - 5 tệp khác nhau, đều giải thích được:
    - trường ngày giờ hiện tại (fdo76098, tdf8255, tdf89165);
    - officeooo:paragraph-rsid, là giá trị ngẫu nhiên theo phiên (tdf92157, tdf152200).
- **Chiều cao dòng (condformat)**: sha256 của danh sách chiều cao mọi dòng giống hệt trên 6 xlsx (formats 10 MB, manyfonts, noexprcf, nocf, formulas, pivot).
- **Tên bảng**: 1588 docx mở được ở cả hai phía, 682 bảng: tên và thứ tự giống hệt. 6 tệp không mở được ở cả hai phía (4 tệp mã hóa, math-malformed_xml).
- **Test**:
  - CppunitTest_sw_writerfilter_ooxml (testCommentsEachGetOwnText, testTableNamesDuringImport), CppunitTest_svl_items (test_grabbagitem), CppunitTest_sc_ucalc_condformat (testCondFormatRelativeExpressionCompiledOnce): build q261115-082918-d193 trên VM103, đạt 3/3.
  - tests/unit/test_large_office_open_patches.py và tests/unit/test_soffice_gstreamer_env.py đạt.
  - fresh-apply2 = 0 sau khi merge origin/rc/1.0.2-batch5.

## Nguyên nhân và đánh giá từng ca

1. **Comment**: OOXMLDocument::resolveComment tạo một sub-document cho mỗi comment, và mỗi sub-document parse lại toàn bộ comments.xml. Thời gian mở theo số comment 2 / 500 / 1000 / 2000 là 5,8 / 9,2 / 19,6 / 71 s.
   - Bản vá đọc part một lần, cắt theo `<w:comment>`, và mỗi comment chỉ parse phần của nó (giữ prolog và thẻ gốc).
   - Gặp UTF-16/NUL, DTD, phần tử lạ hoặc markup mất cân thì quay về đường cũ.
2. **Style nặng**: SfxGrabBagItem::hashCode() chỉ băm khóa, nên mọi CharThemeOriginalColor rơi vào cùng một bucket. StylePool::Node::findChildNode lại tìm tuyến tính.
   - Bản vá băm thêm giá trị chuỗi và thêm chỉ mục băm cho các con. Thứ tự mChildren giữ nguyên.
3. **Định dạng điều kiện**: UpdateAllRowHeights → GetNeededSize → GetCondResult. Với điều kiện tham chiếu tương đối, mỗi ô tạo một ScFormulaCell tạm và biên dịch lại RPN.
   - A: RPN tương đối được biên dịch một lần cho mỗi vị trí, nếu mã độc lập với vị trí.
   - B: bỏ qua điều kiện có style không thể đổi kích thước (chỉ màu, nền, viền).
   - Lợi ít, vì quy tắc biểu thức dùng in đậm, mà in đậm có thể đổi chiều cao.
   - Theo quyết định: cache theo dòng cho tham chiếu cột tuyệt đối dời sang 1.0.3; giữ nguyên hành vi in đậm/nghiêng.
4. **Nhiều bảng**: mỗi bảng mới, SwDoc::GetUniqueTableName quét mọi bảng đã có và gọi IsUsed (phát broadcast).
   - Bản vá chỉ dùng cache khi IsInWriterfilterImport(), sau khi kiểm tra kích thước mpTableFrameFormatTable và con trỏ định dạng mới nhất. Mọi sai khác thì quét đầy đủ như cũ; SetTableName làm cache mất hiệu lực.
   - Phần còn lại của thời gian nhập là đặt thuộc tính bảng/ô qua UNO (SwXCell::setPropertyValue → SetFormatAttr → broadcast). Đây là việc của 1.0.3.
5. **Chữ dài**: docx không có layout cache, nên dàn trang là O(đoạn × trang).
   - Đo bằng phím thật (XTEST) trong lúc dàn trang nền: 1111/2222 trang cho cuộn tối đa 75/64 ms, gõ tối đa 38/44 ms. Vì vậy sau khi tài liệu hiện ra, người dùng không bị chặn.
   - "Freeze 55–93 s" của probe UNO là giả: lời gọi UNO không phải input nên dàn trang không nhường.
   - Theo quyết định: A (ước lượng phân trang) dời sang 1.0.3; B và D bị loại.
6. **pptx 1639 slide (ca cực đoan, chưa sửa)**: 5 MB đã hết thời gian chờ, RAM 8,9 GB (b5) và 18,7 GB (1.0.1).
7. **pptx có video, Linux**: SIGSEGV trong luồng "Fusion Dispatch" (libfusion-1.7, thuộc DirectFB).
   - avmedia dùng autovideosink. Trên máy có gstreamer1.0-plugins-bad (có dfbvideosink) mà thiếu gstreamer1.0-x, autovideosink chọn dfbvideosink.
   - Nhánh fix/linux-gst-dfb-sink:
     - program/soffice dùng chung cho deb, rpm và AppImage. Nó đặt `GST_PLUGIN_FEATURE_RANK=dfbvideosink:NONE` nếu biến chưa được đặt, nối thêm vào giá trị người dùng nếu đã có, và giữ nguyên nếu người dùng đã tự xếp hạng dfbvideosink.
     - .deb Recommends gstreamer1.0-x; .rpm Recommends `(gstreamer1-plugins-base or gstreamer-plugins-base)`.
     - Có unit test chạy snippet thật bằng /bin/sh.

## Hỏng heap (không do các bản vá)

| Bản chạy | Kết quả |
|---|---|
| Gói train-009 chưa vá, chuyển 1602 docx trong một tiến trình, có gdb | crash 5/5 lần ("corrupted double-linked list", "malloc(): unsorted double linked list corrupted") ở các tệp 1425/312/413/32/715, stack ngẫu nhiên |
| Cùng gói, gỡ share/extensions/hst-vietnamese-tools | 1590+ tệp, không crash; bản có đủ 4 bản vá cũng không crash |
| Upstream 26.8.1.1 thuần | 1602 tệp, không crash |

- Valgrind không bắt được lỗi ghi; lỗi chỉ xuất hiện khi heap đã tích lũy trạng thái.
- Kết luận: lỗi gắn với extension, không dính svl/stylepool/grabbag. Điều phối viên đã giao một debugger riêng chia đôi theo thành phần của extension.

## AutoRecovery (chỉ báo cáo, sửa ở 1.0.3)

| Tệp 10 MB | Linux: đứng mỗi lần lưu | HST4: đứng / "Not responding" |
|---|---|---|
| xlsx-formulas | 15,7 s | 11,0 s / 5,2 s |
| xlsx-sheets | 21,3 s | 17,6 s / 12,6 s |
| docx-images | 0,8 s | 0,3 s / 0 |
| pptx-images | 0,6 s | lỗi đo (tệp .tmp biến mất; đã sửa bộ đo) |

- Lấy mẫu gdb trong lúc autosave xlsx-sheets: 9/9 mẫu nằm trong SfxBaseModel::storeToRecoveryFile → SaveAsOwnFormat → SvXMLExport::exportDoc.
- Như vậy gần như toàn bộ thời gian đứng là xuất ODF trên luồng chính; phần việc khác không đáng kể.
- Với khoảng lưu thích ứng của 1.0.2 (10 phút một lần cho tệp lớn), người dùng xlsx 10 MB sẽ bị đứng 11–21 s mỗi 10 phút.

## Bộ đo và dữ liệu

- scripts/perf/large-file-open*:
  - --freeze, --interact, --autosave;
  - LFO_REAL_KEYS (dùng xdotool);
  - LFO_WIN_SESSION, LFO_INST;
  - 12 loại fixture tổng hợp trong large_file_fixtures_*.py.
- Dữ liệu và bản cài: /data/hst-agents/large-office-open (runs/, corpus/, rh/, vg/).
- Đã xóa D:\hst-test\large-office-open trên HST1, HST3 và HST4 (chỉ xóa sau khi kiểm tag .hst-owner).

## Bổ sung: định dạng điều kiện theo dòng và độ trễ gõ (quyết định của chủ dự án)

**hst-calc-condformat-row-results-cache.patch** (nhánh row-cache):
- Trong một lượt tính chiều cao dòng (ScDocument::CondRowCacheScope, đặt ở GetOptimalHeightsInColumn), kết quả các công thức tương đối của ScConditionEntry được giữ theo (sheet, dòng).
- Chỉ áp dụng khi công thức chỉ có tham chiếu cột tuyệt đối, giá trị, toán tử và hàm.
- Đi đường cũ (từng ô) nếu có: name/label/table/DB/external, ROW, COLUMN, CELL, OFFSET, INDIRECT, SHEET, INFO, CURRENT, MULTIPLE.OPERATIONS, RAND, NOW, TODAY, hoặc chế độ tính lại luôn.
- Bằng chứng:
  - chiều cao mọi dòng giống hệt (sha256) trên 6 xlsx;
  - ucalc_condformat (test mới testCondFormatRowResultsInRowHeightPass), cond_format_merge, new_cond_format_api, tableconditionalformat đều đạt.
- sc_cond_format có 3 lỗi đã có từ trước. Batch5 thuần (q261115-124526-912e) cũng hỏng đúng 3 test đó: test cũ mong đợi cú pháp Calc A1, trong khi hst-sheets-excel-formula-conventions đổi mặc định sang Excel A1. Đã sửa bằng hst-sc-qa-excel-formula-syntax.patch.

**hst-calc-condformat-fill-cache-iterator.patch** (F1, nhánh fill-cache):
- ScConditionEntry::FillCache duyệt vùng bằng ScCellIterator thay vì tra từng địa chỉ. Bộ đếm cho ra như nhau.
- Test mới: testCondFormatDuplicateTopCacheCells.
- Build q261115-125316-e058: 2/2 test đạt.

| xlsx-formats | Máy | Mở | Đóng băng / Not responding | Gõ trung vị / max |
|---|---|---|---|---|
| 10 MB, 4 bản vá (train 021) | HST4 | 54,2 s | 35,0 / 30,4 s | 0,56 / 0,57 s |
| 10 MB, + row cache (train 025) | HST4 | 44,7 s | 25,2 / 19,9 s | 0,54 / 0,58 s |
| 50 MB, 4 bản vá (train 021) | HST4 | 277,9 s | 198,7 / 192,7 s | 2,69 / 2,76 s |
| 50 MB, + row cache (train 025) | HST4 | 234,9 s | 158,8 / 152,0 s | 2,58 / 2,81 s |
| 10 MB: 4 bản vá → + row cache → + F1 | Linux | 66,7 → 49,6 → 48,9 s | 61,9 → 30,4 → 29,4 s | 0,67 → 0,78 → 0,53 s |
| 50 MB: 4 bản vá → + row cache → + F1 | Linux | 351,5 → 305,5 → 263,5 s | 333,8 → 273,3 → 249,6 s | 3,01 → 3,34 → 3,06 s |

Gõ trên tệp 50 MB vẫn khoảng 2,6–3 s mỗi lần Enter. Nguyên nhân đã chứng minh bằng mẫu gdb lúc gõ: 9/14 mẫu nằm trong FillCache.
- Bộ đệm của quy tắc duplicate/top/average bị xóa ở mỗi lần vẽ (startRendering/endRendering từ ScDocument::FillInfo).
- Vì vậy mỗi lần Enter dựng lại khoảng 6 lần trên 300 nghìn dòng: 2 quy tắc nhân 3 lần (AdjustRowHeight, UpdateFormulas, Paint).
- 3/14 mẫu nằm trong ScDocument::HasAttrib gọi từ ScDocShell::PostPaint.

### Việc cho 1.0.3

- **F2, bộ đệm duplicate/top/average sống qua các lần vẽ:**
  - startRendering/endRendering không xóa mpCache nữa.
  - Mỗi entry có một listener vùng giống ScColorFormatCache của color scale (StartListeningArea trên các vùng của định dạng). Có hint thay đổi dữ liệu thì xóa mpCache. Ô công thức tự broadcast khi được tính lại.
  - SetRange/UpdateReference thì lắng nghe lại vùng mới. Vẫn xóa ở mọi chỗ hiện đang xóa mà không phải do vẽ.
  - Rủi ro: một đường thay đổi không broadcast sẽ để lại định dạng cũ. Đây là lỗi đúng/sai, nên không làm trong 1.0.2.
  - Kiểm chứng: CppunitTest sửa, xóa, chèn/xóa dòng, dán, undo; so kết quả định dạng điều kiện của mọi ô sau một chuỗi thao tác, trước so với sau.
- **HasAttrib trong ScDocShell::PostPaint:** mỗi lần Enter kiểm thuộc tính trên vùng lớn, khoảng 0,5 s trên tệp 50 MB. Cần lấy mẫu chi tiết, rồi giới hạn vùng hoặc cache kết quả.
- Cache theo dòng cho công thức có cột tương đối đã được thay bằng bản vá row cache ở trên, cho trường hợp cột tuyệt đối. Giữ nguyên hành vi in đậm/nghiêng.

## Câu hỏi còn mở

1. Merge fix/large-office-condformat-row-cache: số đo HST4 đã có ở trên, chờ anh cho phép.
2. fix/large-office-condformat-fill-cache: đang chờ train chạy. F1 chỉ cải thiện ít trên tệp 50 MB; muốn gõ dưới 1 s thì cần F2 (1.0.3).

Status: DONE_WITH_CONCERNS
Summary: Đã chứng minh nguyên nhân và vá các ca treo khi mở (comment, style nặng, định dạng điều kiện, nhiều bảng, crash video Linux, row cache, F1), có bằng chứng không đổi kết quả; ba nhánh đã qua train, nhánh fill-cache đang chờ train. Còn tồn: gõ khoảng 2,6–3 s mỗi lần Enter trên xlsx 50 MB có quy tắc duplicate/top (F2 và HasAttrib để 1.0.3), autosave xlsx lớn, pptx 1639 slide, hỏng heap do extension (đã có người khác xử lý).
