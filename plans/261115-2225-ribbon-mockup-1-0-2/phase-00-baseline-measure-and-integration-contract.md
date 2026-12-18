# Phase 0: nền, đo bề rộng thật, hợp đồng tích hợp

Người làm: Lead (agent engine, cũng làm P1). Ước lượng: 3 giờ (1 lần dựng `--modules vcl`, 1 lượt đo). Phụ thuộc: không.

## Bối cảnh

Lần thử chuỗi cố định trước (`feat/ribbon-regrow-chain`, báo cáo `plans/reports/fullstack-developer-261114-1150-ribbon-adaptive.md`) hỏng vì
không có số đo thật của từng nhóm ở từng bậc. Bản vá ghi số đo đã viết sẵn: `/data/hst-agents/radapt/mine/hst-ribbon-dump-widths.diff`
(1906 byte, 15/11 17:15): khi có biến môi trường `HST_RIBBON_DUMP_WIDTHS`, `PriorityMergedHBox` ghi ra stderr mỗi lần bố trí
`HST_RIBBON_WIDTHS box=… width=… gdX=L,M,S,C … priority=…`, không đặt biến thì không đổi gì.

## Việc

1. Tạo nhánh tích hợp `feat/ribbon-mockup-102` từ `origin/rc/1.0.2-batch5` (worktree riêng, không sửa `/home/office`).
2. Đọc diff của `fix/ribbon-home-alignment` (hoặc hỏi agent đó) và ghi vào `reports/home-align-files.txt` của plan tập tệp nguồn nó sửa.
   - Nếu chỉ `vcl/source/control/button.cxx` (▾ của MenuButton lớn) và sửa "thư viện trống ở 2400" nằm trong `StylesPreviewWindow.cxx`:
     P3 bắt đầu sau khi nhánh đó gộp (hoặc rebase lên nó).
   - Nếu nó đụng `toolbox.cxx`, `PriorityMergedHBox.cxx` hay `NotebookbarTabControl.cxx`: báo điều phối, đề nghị gộp nó vào P2/P1/P4 tương ứng.
3. Đưa bản vá ghi số đo thành `patches/libreoffice/hst-ribbon-dump-widths.patch`, mở rộng thêm: bậc đang chọn của từng nhóm, bề rộng hàng,
   chỗ có, tên thẻ (`box`), DPI. Dựng `build-queue.sh submit --platform linux --ref rm102/p0-dump --modules vcl --priority 30`, phủ lib lên
   gói batch5 mới nhất (cách làm của báo cáo g10-menus: "overlay vcl").
4. Đo trên Xvfb (nice 19, tắt mọi tiến trình mình bật): 4 ứng dụng × mọi thẻ × {1366, 1485, 1920}, cộng quét 1100→1920 bước 10 cho thẻ Trang đầu và Chèn.
   Lưu `reports/widths-baseline-linux.json`. Windows: một lượt HST3 hoặc HST5 (theo khóa console) ở 1366/1920 cho Writer Trang đầu + Chèn để biết chênh
   lệch phông Segoe UI, lưu `reports/widths-baseline-windows.json`.
5. So với `reference/mockup-expected.json` (`group_widths`): bảng chênh lệch từng nhóm/bậc. Đây là đầu vào của P1 (mô phỏng), P2, P3, P7.
6. Chốt thứ tự dòng `series` (thêm sau dòng cuối hiện có và sau patch của home-align):
   `hst-ribbon-dump-widths`, `hst-ribbon-mockup-chain`, `hst-ribbon-mockup-geometry`, `hst-ribbon-mockup-gallery-combos`, `hst-ribbon-mockup-frame`,
   `hst-ribbon-mockup-compact`, `hst-ribbon-mockup-tooltip`, `hst-ribbon-mockup-writer`, `-calc`, `-impress`, `-draw`.
7. Gửi điều phối tin mốc: bảng chênh lệch, danh sách tệp của home-align, thứ tự series.

## Tệp sở hữu

`patches/libreoffice/hst-ribbon-dump-widths.patch` (mới), dòng tương ứng trong `patches/libreoffice/series`. Chỉ đọc mọi thứ khác.

## Kiểm

fresh-apply2 với thư mục ra riêng `/data/hst-agents/rm102/p0/fresh` = 0; `check-authored-lines.py` 0; không đặt biến thì stderr không có dòng `HST_RIBBON_WIDTHS`.

## Rủi ro

- Số đo lệch do cache bề rộng (`m_aHstWidths`, `PriorityMergedHBox.cxx:446-456`): đo sau khi đổi kích cỡ ổn định 2 s, lấy dòng cuối mỗi thẻ.
- Không có máy Windows rảnh: dùng HST3 (console riêng) hoặc dời bước Windows sang P9, ghi rõ.

## Xong khi

Có hai tệp số đo, bảng chênh lệch, thứ tự series, tập tệp home-align; tin mốc đã gửi.
