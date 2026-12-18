# Báo cáo phase 11 — Đợt A: Writer và các trang chữ/đoạn/trang/viền/vùng dùng chung

Ngày 20/11/2026 (giờ Sài Gòn). Người làm: coat-p11 (Claude). Rà chéo: Codex Sol (`gpt-6.2-sol`).
Nhánh `feat/hst-ui-coat-dialogs-a` (worktree `/home/wt/coat-p11-dialogs-a`, từ `feat/hst-ui-coat-dialog-spacing`
@e6f6821f, đã gộp `feat/hst-ui-coat-dialog-inventory` @0a9ac20b để có bản sửa khung cửa sổ Windows của bộ kiểm).
Đúng một patch mới: `patches/libreoffice/hst-ui-coat-dialogs-a.patch`. Nhánh build tạm: `build/hst-ui-coat-dialogs-a`
(thêm hai dòng series: `hst-ui-coat-dialog-spacing.patch`, `hst-ui-coat-dialogs-a.patch` sau `hst-ui-coat.patch`;
không bao giờ gộp). Không sửa series, `.po`, `vi-overrides.jsonl`, `.suppr`; không đụng `rc/1.0.3`, `main`.

## Đã sửa gì (60 `.ui` + 1 `.cxx`)

| Nhóm | Sửa | Tệp |
|---|---|---|
| Lề trang thẻ (quy tắc S0 20:00) | gốc mọi trang thẻ `border-width` 12; khung hộp thoại có thẻ giữ 6; hộp thoại không thẻ 12; 6 trang có `margin-*` 6 ở gốc thì bỏ margin để mép đúng 12 (không 18) | 54 trang + 5 hộp thoại không thẻ |
| Đoạn văn — vừa 1366×768 (D2) | trang Căn chỉnh nâng cao: 6 nút chọn căn lề thành hai cột (Đầu/Giữa/Cuối — Trái/Phải/Đều) bằng hai hộp dọc, không phải ô lưới, nên thứ tự phím Tab/mũi tên và nhóm nút chọn giữ nguyên; tuỳ chọn Căn đều nằm dưới "Căn đều" | `paragalignpage.ui` |
| Thiết lập trang | ba trang con Lề/Giấy/Bố trí có lề 12 (trước sát viền thẻ con); hộp chọn ở Bố trí rộng tự nhiên, cùng cột | `pageformatpage.ui` |
| Đầu/Chân trang | ô đánh dấu trải hai cột, nhãn bỏ `hexpand` → ô số nằm ngay cạnh nhãn; bỏ `ellipsize` nhãn Chiều cao | `headfootformatpage.ui` (svx, dùng chung Sheets/Slides) |
| Cước chú › Vùng | nhãn của hai nhóm cùng một `GtkSizeGroup` → ô số thẳng cột | `footnoteareapage.ui` |
| Căn nhãn đầu dòng (L1) | Đếm từ (cột tên; số vẫn căn phải), Chữ hoa trang trí, Ngắt dòng và trang, Độ trong suốt | `wordcount.ui`, `dropcapspage.ui`, `textflowpage.ui`, `transparencytabpage.ui` |
| Nhãn khác | "Mô tả" căn dòng đầu của ô văn bản; bỏ `ellipsize` (Tuỳ chọn đánh số) | `frmaddpage.ui`, `numberingoptionspage.ui` |
| Hộp chọn kéo giãn (L4) | `halign start` | `hsttablecellpage.ui`, `tabletextflowpage.ui`, `columnpage.ui` |
| Viền trang | hàng Nghệ thuật/Chiều rộng/Áp dụng cho có lề 12 riêng (trang viền nhúng bên trong đã có 12), gốc không thêm 12 để hai thẻ không lệch | `hstpageborderpage.ui` |
| Mục lục › dòng cấu trúc | 4 px giữa các nút mã và ô chữ (trước 0 px, 12 cặp) | `tokenwidget.ui` (*) |
| Trường › Tài liệu | danh sách Loại rộng thêm 1/3 (`nWidth * 4 / 3`) vì "Số trang (không có kiểu dáng)" bị cắt; F3: mã đặt kích thước quá nhỏ cho bản dịch | `sw/source/ui/fldui/flddok.cxx` (2 dòng + chú thích, móc mỏng) |

(*) `tokenwidget.ui` không có trong danh sách sở hữu của phase 09 (chỉ Mục lục dùng; không đợt nào nhận). Đã thêm ca
`toc-entry-structure` trong `tests/runtime/data/dialog-layout-a.json` để tệp này thuộc đợt A (bài kiểm "mỗi .ui một đợt" đạt).

Không đổi id, handler, chuỗi, mnemonic, quan hệ a11y, thứ tự Tab. Móc/HST: 2 dòng logic trong 1 tệp LO `.cxx`, còn lại `.ui`.

## Cổng kiểm

| Cổng | Kết quả |
|---|---|
| Lint tĩnh (`test_ui_layout_rulebook`, cây series + phase 10 + đợt A) | 0 phát hiện trong tệp đợt A (trước: 3 `ellipsize`); 19 phát hiện còn lại thuộc đợt B/C/D và `hstbackstage.ui` (phase 03) |
| Unit test không cây | OK (17, 1 skip) |
| gla11y (tham số build, `.suppr` của series) | sw/svx/cui/sfx rc=0 fatal=0; đầu ra giống hệt bản gốc trừ số dòng |
| Patch | áp fuzz 0 trên series + `hst-ui-coat-dialog-spacing.patch` |
| Build Linux q261120-202505-c9b3 (`build/hst-ui-coat-dialogs-a` @78e0b894, build đủ gồm gla11y mọi module) | đạt; `CppunitTest_sw/cui/svx/sfx2_dialogs_test` 4/4 đạt (mở mọi hộp thoại của các module, gồm Trường) |
| Build gói Linux q261120-212847-acaf (cùng ref; **đã ghim** làm bản bằng chứng) | 71/71 `.ui` đợt A trong gói giống hệt lớp phủ đã đo; `libswuilo.so` của gói đặt vào bản đo: Trường mở được, 0 lỗi gtk3 100 % / gen 125 %, "Số trang (không có kiểu dáng)" hiện đủ ([ảnh](/data/hst-agents/coat-p11/review/fields-document-type-list-gtk3-100.png)) |

### Chạy thật Linux (đỏ → xanh), gói ghim q261120-070716-f9c5 + lớp phủ `.ui` (trước = phase 10, sau = phase 10 + đợt A)

Mọi lần chạy Linux sau 20:05 đều qua `no-hst-telemetry.sh` (xem Lưu ý 1). Lỗi = gap/clipped/fit; cảnh báo không tăng ở đâu.

| Lần chạy | Đỏ trước | Sau | Đoạn văn (khung ngoài) |
|---|---|---|---|
| gtk3 vi 100 % | Đoạn văn `fit` (9 trang), Mục lục 12 gap 0 px | 0 lỗi, 17 hộp thoại | 1127×700 → 1139×671 (giới hạn 689) |
| gtk3 vi 125 % | Mục lục 12 gap | 0 lỗi | 1296×765 → 1308×691 |
| gen vi 100 % | Mục lục 12 gap, Đếm từ `clipped` "Từ" (dấu móc ư bị cắt 2 px vì căn phải) | 0 lỗi | 873×495 → 885×485 |
| gen vi 125 % | Mục lục 12 gap | 0 lỗi | 979×548 → 991×532 |
| gtk3/gen en 100 % | như vi | 0 lỗi | như vi |
| gtk3 vi 100 % tối (4 hộp thoại) | Đoạn văn fit, Mục lục gap | 0 lỗi | như sáng |

Đoạn văn của Slides (C): 631 px trên gtk3 100 % (trước 700, đo của phase 10). Trang cao nhất của Đoạn văn Writer giờ là
"Ngắt dòng và trang". Chèn chú thích ảnh vẫn làm sập office trên gen (đã biết từ phase 09), đo trên gtk3.
Bảng đủ: `/data/hst-agents/coat-p11/review/linux-compare.txt`.

### Windows (bản MSI q261120-114312-295b = series + phase 10; sau = cùng cây + lớp phủ đã kiểm băm 60/60)

Chạy trên HST1 (console kiemtra, khoá console, môi trường sạch, đổi tỉ lệ bằng `windows_dpi` rồi trả về 100 %; không
đụng USB token). Màn hình 1920×1080, vùng làm việc 1920×1032 @100 % và 1920×1020 @125 %. Kết quả chấm lại bằng
`--reanalyse` với bộ kiểm đã sửa khung cửa sổ (0a9ac20b). HST3/HST5 bị phase 13/03/14 giữ khoá lâu nên chuyển sang HST1;
thư mục `D:\hst-test\coatp11` trên HST3/HST5 đã xoá.

| Lần chạy | Đỏ trước | Sau | Đoạn văn | Đoạn văn Slides |
|---|---|---|---|---|
| win vi 100 % (17 hộp thoại) | Mục lục 12 gap, Đếm từ 1 `clipped`, Thuộc tính bảng 1 `clipped` | Mục lục 0, Đếm từ 0; Thuộc tính bảng còn 1 (xem dưới) | 935×596 → 947×573 | 914×596 → 926×548 |
| win vi 125 % (17 hộp thoại) | 0 lỗi | 0 lỗi | 1077×689 → 1089×657 | 1028×689 → 1040×629 |

Thuộc tính bảng › Văn bản thay thế: tiêu đề nhóm đậm "Văn bản thay thế" bị báo `clipped` 2 px ngang, giống hệt trước
và sau (không phải do đợt A). Ảnh phóng 4× cho thấy chữ vẽ trọn
(`/data/hst-agents/coat-p11/review/win-100-table-properties-alt-title-4x.png`): dấu của "ế" cuối nhô quá hộp nhãn
đậm của VCL; đúng giới hạn đo đã ghi trong sổ quy tắc (tiêu đề nhóm đậm). Không sửa bằng độ rộng cố định (V2 cấm).
Bảng: `/data/hst-agents/coat-p11/review/windows-compare.txt`.

## Ảnh trước/sau (giao diện tiếng Việt)

- Một tờ cạnh nhau: [phase-11-dialogs-a-before-after.png](phase-11-dialogs-a-before-after.png)
- Từng hộp thoại, mọi trang: `/data/hst-agents/coat-p11/review/linux-gtk3-100-vi/`, `linux-gen-125-vi/`,
  `linux-gtk3-100-vi-dark/` (4 hộp thoại), `windows-*/`.

## Rà chéo Codex Sol

| # | Ý kiến | Xử lý |
|---|---|---|
| 1 | Lưới hai cột đổi thứ tự điều hướng nút chọn (VCL sắp con của lưới theo hàng) | Đúng — đổi sang hai hộp dọc trong một hộp ngang; thứ tự cửa sổ lại là Đầu, Giữa, Cuối, Trái, Phải, Đều, Dòng cuối, Mở rộng, Lưới |
| 2 | 6 trang có margin 6 ở gốc + border 12 = 18 px | Đúng — bỏ margin gốc |
| 3 | Thiết lập trang: 12 ở gốc + 12 trong trang con | Giữ: trang con nằm trong thẻ con có viền, cần lề riêng như trang thẻ; vừa 125 % |
| 4 | `flddok.cxx` chưa được kiểm trên bản build | Kiểm trên build Linux (bên trên) |
| 5 | Viền trang thiếu border 12 ở gốc | Giữ có chủ đích: trang viền nhúng đã có 12; thêm nữa làm lệch so với thẻ Viền |

## Đề xuất chuỗi cho phase 15
Không có. (Ghi nhận: "Vị trí", "Kiểu", "Bề rộng", "Màu" ở Cước chú › Vùng thiếu dấu hai chấm so với các trang khác.)

## Lưu ý

1. **Lỡ chạy không chặn thống kê:** 6 lượt chạy Linux đầu (19:30–20:05, gói q261120-070716-f9c5 trong
   `/data/hst-agents/coat-p11/inst-*`) chạy office trực tiếp, không qua `no-hst-telemetry.sh`, nên có thể đã gửi lượt
   hiện banner/thống kê lên `system.hasontech.vn`. Đã báo S0 lúc phát hiện; từ đó mọi lượt đều bọc. S0 giao tác tử khác xử lý số liệu.
2. Bộ kiểm chạy thật bỏ qua ca thêm của đợt khi có `--all` (chỉ tra `CANDIDATES`), nên trên Windows ca
   `toc-entry-structure` không chạy được; Mục lục vẫn được đo qua `table-of-contents`. Sửa ở tệp của phase 09 (không thuộc đợt A).
3. Trang dùng chung (`borderpage`, `areatabpage`, `paraindentspacing`, `pageformatpage`, `headfootformatpage`…) đổi lề
   12 cũng hiện ở Sheets/Slides; đợt B/C chụp và báo nếu xấu. Phase 13 đo Đoạn văn Slides với đợt A: 700 → 631 px, vừa.
4. Chưa làm: ảnh tối trên Windows (bộ kiểm không có cách bật giao diện tối cho hồ sơ riêng của nó; ảnh tối Linux có),
   ảnh macOS, đo thời gian mở hộp thoại trên HST1, UITest (hàng đợi từ chối UITest) — để phase 15.
5. Cảnh báo `tight`/`row-gap` (không làm đỏ) giữ nguyên số lượng ở mọi lượt; không lượt nào tăng.
6. Dọn dẹp: mọi Xvfb/soffice tôi chạy đã dừng; khoá console đã trả, tỉ lệ HST1 về 100 %; `D:\hst-test\coatp11` trên
   HST1/HST3/HST5 đã xoá; bản cài và cây tạm trên `/data` đã xoá, giữ `/data/hst-agents/coat-p11/{review,run}` (ảnh, JSON).
   Ghim duy nhất: q261120-212847-acaf.

Status: DONE_WITH_CONCERNS
Summary: 16 hộp thoại đợt A theo sổ quy tắc (lề trang 12, nhãn đầu dòng, cột thẳng, không cắt chữ); Đoạn văn vừa
1366×768 trên gtk3 (700 → 671 px); đỏ → xanh: Mục lục (gap 0 px), Đếm từ (cắt chữ), Đoạn văn (fit) trên Linux gen/gtk3 và
Windows; lint tĩnh, gla11y, build, 4 CppunitTest hộp thoại đạt.
Concerns/Blockers: lỡ 6 lượt chạy Linux không chặn thống kê (đã báo S0); một `clipped` 2 px giả ở tiêu đề nhóm đậm trên
Windows 100 % (có sẵn từ trước); thêm `tokenwidget.ui` ngoài danh sách; chưa có ảnh tối Windows, macOS, đo HST1, UITest.
