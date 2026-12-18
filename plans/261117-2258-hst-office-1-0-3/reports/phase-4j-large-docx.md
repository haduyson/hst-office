# Phase 4j: mở DOCX/PPTX lớn trên HST Office 1.0.3

Nhánh `perf/large-docx-1.0.3` (từ `feat/lo-26.8.3.1` 23a61a6b, HEAD b5757197), đã push. Thư mục làm việc: `/data/hst-agents/large-docx-103/`.

## Kết luận

| Mục tiêu | Trạng thái |
|---|---|
| **Mục tiêu mới (chủ dự án 08:40):** docx-text 50–200 MB mở được, không hết bộ nhớ trên máy 16 GB | 50 MB: **ĐẠT** (nạp 17–20 phút, 4,5 GB; dàn trang hết 8,2 GB). 200 MB: **KHÔNG ĐẠT, là blocker** (§7) |
| (cũ, đã bỏ) 50 MB < 2 phút, < 4 GB; 200 MB < 8 GB | không đạt |
| docx-images / pptx-images 200 MB không OOM | ĐẠT: mở 8,7 s / 9,7 s; cgroup 2,7 / 2,8 GB |
| Báo cáo 500/1000/3000 tr: trong ~2 lần Word | Mở: **KHÔNG ĐẠT** (5–7 lần); phân trang xong: ĐẠT (0,5–0,7 lần); RAM: cùng bậc (1,6–1,9 lần) |
| Số trang, chữ, round-trip không đổi | ĐẠT (xem §5) |

Kết quả chính:

- Dàn trang docx-text từ bậc hai về gần tuyến tính, số trang không đổi: 5 MB 601 → 133 s CPU (lưu DOCX 1010–1100 → 164 s); 10 MB 2690 → 299 s; 50 MB 3651 → 2502 s (bước §7). Import gần như không đổi (trong độ nhiễu).
- RAM giảm 11–21 %; Writer trống nhẹ hơn 40 MB.

## 1. Profile và nguyên nhân

**(a) Dàn trang bậc hai (nguyên nhân chính khiến tệp lớn "treo" và lưu chậm).**

- DOCX không có layout cache, nên `InsertCnt_` tạo mọi frame trên trang 1.
- Mỗi lần ngắt trang, `SwFlowFrame::MoveFwd` lại dời *toàn bộ phần còn lại* của tài liệu sang trang sau: `GetNextLeaf` duyệt 24 %, `PasteTree` 27 % mẫu của tệp 5 MB. Chi phí vì thế là O(frame × trang).
- 2 MB có 3938 trang, dàn trang mất 131 s; 5 MB có 9857 trang, mất 601 s, tức 2,5 lần số trang tốn 4,6 lần thời gian.
- Lưu DOCX chạy `CalcLayout` đầy đủ trước khi ghi, nên mỗi lần lưu lại trả lại toàn bộ chi phí này. Không liên quan footnote hay header/footer (docx-text không có).
- Bộ báo cáo thực tế ít bị ảnh hưởng vì H1 có ngắt trang, giới hạn quãng dời.

**(b) Import** ~30 s/MB, tuyến tính, trải đều trên đường writerfilter→UNO; lớn nhất là `ApplyParagraphPropertiesFromTableStyle` (30 %: đọc ~400 thuộc tính mỗi đoạn trong ô) và `convertToSwTable` (11 %). Không có backport upstream (đã soát master `DomainMapperTableHandler`).

**(c) RAM** (heaptrack docx-text 2 MB): cache dòng 130 MB, fill helper riêng mỗi đoạn 73, text node 44, liblangtag do AutoCorrect nạp khi khởi động 40, box format riêng mỗi ô 38, frame 34 MB.

## 2. Bản vá

Series append-only, `apply-patches --check` sạch ở fuzz 0. Cột "Hook" là số dòng +/- trong file LO; cột "HST" là số dòng trong file HST mới.

| Bản vá | Hook | HST | Test | Tác dụng |
|---|---|---|---|---|
| hst-docx-table-style-paragraph-cost | 47 | 0 | 0 | Đọc ParaStyleName 1 lần mỗi đoạn; cache danh sách tên thuộc tính; SwPaM lười trong getPropertyState |
| hst-docx-table-box-format-sharing | 5 | 80 | 61 | Ô cùng thuộc tính dùng chung một box format như bảng Writer/ODT. Ô có giá trị, công thức hoặc định dạng số giữ format riêng (theo review) |
| hst-writer-paragraph-property-walk | 5 | 70 | 31 | Tra thuộc tính theo thứ tự trong getPropertyValuesTolerant |
| hst-writer-shared-no-fill-attributes | 4 | 45 | 37 | Một fill helper dùng chung cho mọi đoạn không có nền |
| **hst-sw-large-docx-pagination** | 83 (gồm tách hàm ước lượng HST sẵn có trong laycache.cxx) | 158 | 124 | Mở rộng bộ ước lượng trang của hst-sw-large-text-pagination sang DOCX lớn |
| hst-editeng-autocorrect-language-without-liblangtag | 7 | 33 | 28 | Mã ngôn ngữ thuần (2–3 chữ thường, ngoài qaa–qtz) không cần liblangtag |
| hst-sw-page-count-above-65535 | 37 | 58 | 37 | Số trang/số trang hiện cho người dùng không quay vòng sau 65 535 (§7) |
| hst-sw-estimated-pagination-view-layout | 8 | 0 | 0 | Đặt vị trí trang một lần mỗi action khi phân trang ước lượng (§7) |

hst-sw-large-docx-pagination: chỉ DOCX ≥ 3000 node, không header/footer, cột, chú thích, fly/draw. Ước lượng bảng theo dòng (ô cao nhất + viền, đệm) và cỡ chữ cấp run; dừng ước lượng ở bảng lồng, ô tách, dòng tiêu đề lặp, section, đổi khổ trang. Trang ước lượng nối sau trang cuối O(1); `PrepareMake` đi từ trang đã định dạng gần nhất (cũng áp dụng cho văn bản thuần lớn). Phân trang cuối cùng vẫn do layout quyết định.

liblangtag: gdb cho thấy đúng một tệp acor_* đi vào `isValidBcp47`; bỏ qua nó thì `lt_db_initialize` không chạy lúc khởi động Writer. Review độc lập (code-reviewer) không thấy lỗi nghiêm trọng, cao, biên dịch hay con trỏ treo. Mục Medium đã sửa (ô công thức/giá trị). Mục còn mở là `FRMDirection` ghi lên format dùng chung qua macro (§6).

## 3. Trước/sau

Base và bản vá chạy **song song cùng lúc**, đo CPU giây của soffice và đỉnh RSS sau khi dàn trang hết. Wall time trên máy 32 lõi dùng chung dao động 30–50 % giữa các lượt nên không dùng.

| Tệp | Import CPU | Dàn trang hết | Tổng CPU | RAM đỉnh | Trang |
|---|---|---|---|---|---|
| docx-text 2 MB | 37,6 → 37,8 | 131 → 46 | 169 → 84 | 786 → 675 MB | 3938 = |
| docx-text 5 MB | 86 → 92 (nhiễu) | 601 → 131 | 687 → 224 | 1417 → 1152 MB | 9857 = |
| docx-text 10 MB | 162 → 156 | 2690 → 299 | 2851 → 455 | 2503 → 1907 MB | 19715 = |
| báo cáo 1000 tr | 10,4 → 9,9 | 18,0 → 18,6 | 28,4 → 28,5 | 460 → 441 MB | 977 = |
| báo cáo 3000 tr | 25,0 → 24,4 | 77 → 74 | 102 → 99 | 650 → 588 MB | 2932 = |
| Writer trống | – | – | – | 348 → 308, 401 → 361 MB | – |

Lưu tệp 5 MB (bộ harness, bản cuối): DOCX 1010–1100 → 164 s, ODT 380–400 → 145 s.

Bộ báo cáo đo bằng harness với **.deb của train** `train/1.0.3-003` (q261119-043816-bd61), chạy cùng lúc với base: RAM đỉnh cgroup 375/528/908 → 359/416/798 MB (500/1000/3000 tr); mở 21,0/9,8/56,6 → 20,2/10,6/62,0 s, tức như nhau trong độ nhiễu.

Tệp cực lớn (bộ harness memcap 8 GB, bản cuối):

- docx-text 50 MB (bản cuối d80dfee6, đo bằng /proc):
  - nạp 1018 s CPU, RAM đỉnh 4506 MB khi nạp xong (base p1–p4 trước đó: 1487 s, 5,7 GB);
  - dàn trang hết khoảng 98 600 trang trong 3651 s, RAM đỉnh 8249 MB. `getPageCount` trả 33075 vì kiểu sal_uInt16 bị tràn (98 611 mod 65 536).
  - perf ở ~100 000 trang: 44 % thời gian nằm trong `CheckPageDescs` (`CheckViewLayout`→`lcl_MoveAllLowers` 24 %, `SwPageFrame::Cut` 11 %), vẫn là bậc hai theo số trang. Phần này để lại cho 1.0.4 vì nó đụng tới mã view layout dùng chung.
  - Riêng cấu trúc node, frame và cache dòng đã tốn 3–4 GB, nên mốc 4 GB cần giảm RAM theo từng đoạn, không sửa được bằng bản vá hẹp.
- docx-text 200 MB: chạm 8 GB (đỉnh 8589 MB) khi vẫn đang import ở phút 46, bị dừng; base cũng 7,2 GB ở phút 30 khi bị dừng. RAM tăng tuyến tính khoảng 80 MB/MB tài liệu (ước tính gấp 4 lần tệp 50 MB: khoảng 9,4 triệu đoạn, 7,1 triệu ô bảng), nên tệp này cần khoảng 16 GB với mô hình hiện tại: mỗi đoạn có một node, một frame và cache dòng.
- docx-images / pptx-images 200 MB: mở 8,7 / 9,7 s, lưu 30 / 16 s, không OOM. Base: 13,7 / 23,2 s; 2,95 / 3,03 GB.

**So với Word 2021 trên HST4** (Win11, 32 GB; Word do agent benchmark đo, HST đo bằng cùng fixture trong phiên console; HST 1.0.2 cài sẵn và MSI nhánh q261119-041640-1167, chạy xen kẽ, profile đã warm-up):

| Báo cáo | Word: mở / phân trang xong (lạnh) | HST 1.0.2: mở / xong | Nhánh: mở / xong | RAM private Word / 1.0.2 / nhánh |
|---|---|---|---|---|
| 500 tr | 1,1 / 25,0 s | 5,8 / 16,0 s | 5,4 / 15,8 s | 113 / 269 / 214 MB |
| 1000 tr | 1,4 / 47,2 s | 8,4 / 25,6 s | 7,4 / 24,9 s | 142–282 / 307 / 249 MB |
| 3000 tr | 2,9 / 128,6 s | 20,1 / 88,0 s | 20,1 / 84,9 s | 247 / 481 / 398 MB |

- Hiện tài liệu: HST chậm hơn Word **5–7 lần** (Word hiện trước rồi phân trang nền; HST import xong mới hiện, xem §7). Phân trang xong: HST bằng 0,53–0,66 lần Word lạnh (Word ấm 3000 tr: 37 s).
- RAM: 1,6–1,9 lần Word; bản vá giảm 17–19 % private so với 1.0.2.
- docx-text 50 MB: Word 2021 **không mở được** (lỗi "sufficient free memory" sau ~90 s, cả 2 lượt); HST mở được sau 17 phút.

## 4. Lỗi crash khi lưu (5 MB)

**Không tái hiện được** (một SIGSEGV ~860 s sau khi bắt đầu lưu DOCX, lượt base 22:21 ngày 18/11). Đã thử 5 lần trên b061 (2 dưới gdb với hai filter DOCX, 1 harness có gdb, 2 harness thuần) và 1 lần trên bản cuối: đều sạch. Thời gian lưu nay ~3 phút thay vì ~18 phút. Chưa rõ nguyên nhân, không có test.

## 5. Kiểm thử

**CppunitTest qua queue** (Linux, q261119-001807-3604, q261119-015905-1a23, q261119-022229-008f, q261119-020309-212d):

- PASS: sw_writerfilter_dmapper, sw_core_unocore, sw_core_txtnode, sw_ooxmlimport, sw_ooxmlexport, sw_rtfimport, sw_core_layout, editeng_core.
- sw_core_layout `testLargeDocxPaginationUnchanged` (705 trang, 6000 đoạn, 80 bảng, run 18 pt): mọi đầu trang trùng layout không ước lượng; frame lớn nhất trên một trang sau khi nạp 6023 → 34.
- sw_layoutwriter: TestTdf150606 abort với "terminating test due to missing font: Gentium Basic". Đây là chốt chỉ có trong test: `SAL_NON_APPLICATION_FONT_USE=abort` trong `fontconfig.cxx:1299`. Người dùng thiếu font thì chỉ bị thay font. Tệp test là ODT nhỏ, không đi qua mã của tôi. Base `feat/lo-26.8.3.1`@81daa468 hỏng y hệt (q261119-025544-924b), đã báo chủ base kèm log.

**Round-trip corpus:** 2095 tệp docx từ sw/qa, chuyển sang odt và docx bằng b061 và bằng bản vá. Sau khi che id dễ thay đổi, so với nhiễu base/base2 chỉ còn style ô bằng nhau gộp lại trong ODT và trường ngày/giờ (lượt chạy vắt qua nửa đêm).

**Số trang và chữ:** khớp với base trên báo cáo 500/1000/3000 trang (489/977/2932) và trên docx-text 2/5 MB.

**Gói:** train/1.0.3-003 (nhánh tại c55df094, gộp base 4a32e4da) PASS: 10/10 test, .deb/.rpm/.AppImage và MSI có trong `/data/hst-build-queue/out/q261119-043816-{bd61,accf}`. **Tip d80dfee6: train/1.0.3-004 (sha 3abe5f81, base 218f815e) PASS 10/10**, gói tại `/data/hst-build-queue/out/q261119-061629-{8244,7908}`. MSI riêng của nhánh: q261119-041640-1167.

## 6. Rủi ro

- **Ước lượng trang (DOCX):** đúng đắn do layout bảo đảm; ước lượng sai chỉ ảnh hưởng tốc độ (bảng/đoạn rất dài dời dây chuyền vài chục trang). Hoãn vị trí trang nay kéo dài cả action idle: trong lúc đó vùng vẽ lại có thể lệch, sửa khi action kết thúc (trang dời được đánh dấu vẽ lại toàn bộ). Test chỉ phủ tài liệu tổng hợp; cần ma trận HST4/HST5 trên tài liệu thật không header/footer.
- **Box format dùng chung:** `SwXCell::setPropertyValue("FRMDirection")` ghi thẳng lên format, không claim trước. Với bảng DOCX, macro hoặc extension đổi hướng chữ ở một ô sẽ đổi cả các ô cùng format. Bảng Writer/ODT vốn đã như vậy.
- **liblangtag:** một tệp acor_ người dùng tự thêm với mã chưa đăng ký kiểu "zz" sẽ được nhận là hợp lệ.
- Các bản vá import không có lợi ích đo được về thời gian; giá trị của chúng là RAM. Ứng viên refactor: gỡ `hst-writer-paragraph-property-walk` nếu muốn giảm diện vá.

## 7. Sau quyết định 08:40

**docx-text 200 MB, cgroup 16 GB, không swap (gói train/1.0.3-004): KHÔNG MỞ ĐƯỢC.**
- RAM tăng đều suốt 73 phút import. 09:54 anon chạm trần 16,0 GiB, page cache bị ép còn 2 MB, tiến trình chạy 96 % CPU mà không xong import, không bị OOM-kill (chỉ thrash). Dừng tay lúc 10:05.
- Dự báo theo 50 MB (4,5 GB lúc nạp xong, 8,2 GB khi dàn trang hết): 200 MB cần ~18 GB chỉ để import, ~33 GB để dàn trang hết. Máy 16 GB thực còn ~12–13 GB cho ứng dụng.
- heaptrack lúc nạp xong 5 MB (heap 485 MB; 235 000 đoạn, 177 000 ô, 35 500 bảng): text node 109 MB (464 B/đoạn); text frame 81 MB (344 B); chuỗi 60 MB; cấu trúc bảng 52 MB; row frame 47 MB; tab frame 10 MB; line format riêng mỗi dòng bảng 13 MB. Frame layout ~30 %, node/chuỗi/bảng ~45 %.
- Không có bản vá hẹp: phải giảm ~35–40 % byte mỗi đoạn. Phương án cho chủ dự án (Blockers).

**Số trang vượt 65 535** (hst-sw-page-count-above-65535; hook 37 / HST 58 / test 37 dòng):
- Nguyên nhân: layout lưu số trang và số trang vật lý kiểu `sal_uInt16`; 98 611 trang hiện 33 075, xuất PDF và in dừng ở trang 33 075.
- Sửa: `HstPageCount` / `HstPhyPageNum` / `HstVirtPageNum` đếm frame trang, dùng cho thanh trạng thái "Trang X / Y", thống kê (Word Count, Properties, trường PageCount), thuộc tính `PageCount`, số trang chuẩn bị in và xuất PDF. Kiểu 16 bit trong layout giữ nguyên (~300 chỗ dùng, quá rủi ro sát phát hành).
- Chưa phủ (để 1.0.4, cần đổi API svx/trường): hộp Go To Page chỉ tới trang 65 535; trường số trang trên trang > 65 535 vẫn hiện số quay vòng.
- Test `testPageCountAbove65535Pages` (65 547 trang, giá trị 16 bit = 11, hàm HST và thống kê = 65 547, 20 s). Tệp thật 50 MB: `PageCount` = **98 611** (trước: 33 075).

**`CheckPageDescs` bậc hai** (hst-sw-estimated-pagination-view-layout; hook 8 dòng):
- Nguyên nhân (perf ở ~100 000 trang): mỗi lần bỏ trang ước lượng thừa, `CheckViewLayout` dời mọi trang sau và frame của chúng (26 %); `SwPageFrame::Cut` đánh số lại mọi trang sau (11 %); đổi format trái/phải của các trang sau (5 %).
- Sửa: action trọn vẹn/idle (không rút ngắn theo vùng nhìn thấy) đặt vị trí trang một lần khi vòng lặp trang kết thúc, trước phần định dạng theo vị trí khi bị ngắt; chỉ bật khi có phân trang ước lượng.
- `Cut` và trái/phải không sửa: phải hoãn đánh số trang trong lúc `CheckPageDescs` dùng chẵn/lẻ của trang sau để chèn/bỏ trang trắng, dễ làm sai số trang.
- Kết quả: 50 MB dàn trang hết **3651 → 2502 s CPU** (−31 %), RAM 8249 → 8235 MB, 98 611 trang; 10 MB 311 → 310 s, 19 715 trang = (chưa đáng kể ở 20 000 trang).
- Gate: `testLargeDocxPaginationUnchanged`, `testLargeTextPaginationUnchanged` PASS; sw_core_layout OK (122), q261119-092018-df36. Tip b5757197 đã `train add`.

**Hiện cửa sổ trước khi import xong (khả thi, chưa code):**
- Hiện nay lọc DOCX (fast parser → writerfilter → UNO) chạy đồng bộ trên luồng chính; view chỉ được tạo khi model nạp xong. Thời gian tới khi hiện cửa sổ ≈ thời gian import; layout phần còn lại đã chạy nền.
- Hạ tầng gần giống đã có: Writer HTML nạp bất đồng bộ (`SvParserState::Pending`, `SfxObjectShell::FinishedLoading`); fast parser tách luồng tokenizer (`ParserThread`) và giao sự kiện theo lô. Cách làm: dừng giữa các lô của `document.xml`, tạo view sau N trang đầu, tài liệu chỉ đọc "đang nạp" tới khi xong.
- Rủi ro: (1) `w:sectPr` của section cuối (thường là duy nhất) nằm **cuối** `document.xml` nên khổ giấy, lề, header/footer chỉ biết khi đọc hết, phải quét trước đuôi part; (2) writerfilter sửa nội dung đã chèn ở cuối import (bảng nổi, trường, mục lục, bookmark/tham chiếu, tracked changes, chú thích), trang đã hiện sẽ đổi; (3) mọi thao tác trong lúc nạp (gõ, undo, lưu, autosave, macro, đóng, API) phải bị chặn, `loadComponentFromURL` vẫn phải đồng bộ; (4) chạm sax, oox, writerfilter, sfx2, sw: nhiều tuần, rủi ro hồi quy cao.
- Kết luận: không hợp 1.0.3/1.0.4; là hạng mục kiến trúc cho 1.1. Ngắn hạn nên giảm chính thời gian import (§1b).

Status: BLOCKED
Summary: Theo mục tiêu mới, docx-text 50 MB mở được trên 16 GB nhưng 200 MB thì không: import cần ~18 GB. Đã sửa số trang quay vòng sau 65 535 (50 MB nay báo 98 611 trang, PDF/in đủ trang) và cắt 31 % thời gian dàn trang hết của 50 MB; test layout OK (122), tip b5757197 đã train add.
Concerns/Blockers:
- Blocker 200 MB / 16 GB. Phương án cho chủ dự án: (a) 1.0.3 ghi giới hạn đã biết: docx-text thuần ≥ ~120 MB cần máy 32 GB, kèm cảnh báo trước khi mở tệp DOCX > 100 MB; (b) 1.0.4: tạo frame layout lười cho phần chưa dàn trang (~30 % RAM) và dùng chung line format của dòng bảng, đủ cho ~200 MB trên 16 GB (ước tính, chưa chứng minh); (c) cả hai.
- Chưa phủ phần số trang >65 535 ở Go To Page và trường số trang (1.0.4).
- Train của tip b5757197 chưa chạy xong lúc bàn giao.
