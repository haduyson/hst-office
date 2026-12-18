# Rà soát 20 nhãn tiếng Việt của Tìm tính năng — 1.0.5

Nhánh `fix/labels-review-1.0.5` (tách từ `origin/rc/1.0.5-test` @ `ff83b766`; rc không đổi trong lúc làm), commit
`6ff05143`, đã đẩy lên origin. Không gộp rc, không đổi VERSION, không build, không đụng máy thử. Worktree
`/home/wt/labels-review-105` đã gỡ.

Cách đọc nhãn: Tìm tính năng hiện `Label` của lệnh (`GetLabelForCommand` trả về `Name`, tức `Label` đã bỏ `~`;
mã nguồn `uicommanddescription.cxx`/`commandinfoprovider.cxx`), còn trình đơn hiện `ContextLabel`. Nhãn hiệu lực
tính theo thứ tự: bản dịch lõi 26.8.3.1 → lớp AI `l10n/vi/officecfg.jsonl` (chỉ điền chỗ trống) →
`l10n/vi-overrides.jsonl`. Đối chiếu: ribbon chốt v3 (`data/ribbon/ribbon-v3.json`), `docs/L10N_GLOSSARY.md`,
trang hỗ trợ vi-vn của Microsoft (Excel AutoSum "Tự động Tính tổng", Remove Duplicates "Loại bỏ các Nội dung Trùng lặp",
Word "Theo dõi Thay đổi", "Hiển thị Đánh dấu", "Số trang").

## Bảng 20 nhãn

| # | Lệnh | Nhãn hiện tại (nguồn) | Đề xuất / chuẩn Office | Lý do | Chắc chắn | Xử lý |
|---|---|---|---|---|---|---|
| 1 | CharBackColor | Màu tô sáng (override, ribbon 1.0.2) | Màu tô sáng (Word: Màu Tô sáng Văn bản) | Đúng, gọn | Cao | Giữ |
| 2 | ResetAttributes | Writer/Sheets: Xóa định dạng (override); biểu đồ: **Xóa** (AI) | Xóa định dạng (Word: Xóa Tất cả Định dạng) | "Xóa" trơn trùng nút Xóa (Delete) | Cao | Sửa nhãn biểu đồ |
| 3 | FormatPaintbrush | Sao chép định dạng (AI; ribbon chốt, test runtime khóa) | Office: Cọ định dạng | Nhãn đúng nghĩa, đã chốt trong thiết kế ribbon | Cao (giữ) | Giữ nhãn; thêm từ khóa "cọ định dạng" |
| 4 | IncrementIndent | Tăng thụt lề (override); trình đơn: **Tăng căn lề** (lõi) | Tăng thụt lề (Word: Tăng Thụt lề) | "căn lề" là căn chỉnh/lề trang | Cao | Sửa ContextLabel |
| 5 | DecrementIndent | Giảm thụt lề; trình đơn: **Giảm căn lề** (lõi) | Giảm thụt lề | như trên | Cao | Sửa ContextLabel |
| 6 | InsertSection | **Cột** (AI, msgid "Columns"); trình đơn: Phần | Phần (Word: Phần/Ngắt phần) | Tìm tính năng hiện "Chèn ▸ Cột" cho hộp thoại Phần, lẫn với cột bảng và Định dạng ▸ Cột | Cao | Sửa Label |
| 7 | InsertPageNumberField | Trường số trang (AI) | Trường số trang (Office: Số trang là nút, "Trường" là field) | Dịch đúng; trình đơn hiện "Số trang" | Cao | Giữ |
| 8 | InsertObjectStarMath | Công thức mới (owner 21/11) | Office: Phương trình | Quyết định chủ dự án; "phương trình" đã là từ khóa | Cao (giữ) | Giữ |
| 9 | InsertReferenceField | Tham chiếu chéo (override) | Tham chiếu chéo (Word) | Trùng Office | Cao | Giữ |
| 10 | InsertDateField | Ngày (override, ribbon 1.0.2) | Office: Ngày & Giờ | Thiết kế đã duyệt; đường dẫn "Chèn ▸ Trường ▸ Ngày" đủ rõ | Trung bình | Giữ |
| 11 | PageDialog | Thiết lập trang (owner 13/11) | Thiết lập Trang (Word) | Trùng Office | Cao | Giữ |
| 12 | WordCountDialog | Đếm từ (owner 13/11) | Đếm Từ (Word Windows) | Trùng Office | Cao | Giữ |
| 13 | ExportDirectToPDF | Xuất PDF (override, ribbon) | Xuất PDF | Gọn, khác "Tùy chọn xuất PDF" (ExportToPDF) | Cao | Giữ |
| 14 | ShowTrackedChanges | Hiện thay đổi được theo dõi (AI); ribbon: Hiện thay đổi | Office: Hiển thị Đánh dấu | Dịch đúng, hơi dài, không sai | Trung bình | Giữ nhãn; thêm từ khóa "hiển thị đánh dấu" |
| 15 | MacroManager | Trình quản lý macro (owner 13/11) | Office: Macro / Xem Macro | Quyết định chủ dự án | Cao (giữ) | Giữ |
| 16 | AutoSum | Tự tính tổng (owner 13/11) | Excel: Tự động Tính tổng | Quyết định chủ dự án; "tự động tính tổng" đã là từ khóa | Cao (giữ) | Giữ |
| 17 | InsertRowsBefore | Sheets: **Chèn hàng ở trên**, popup **Chèn Hàng Ở trên** (viết hoa từng chữ); Writer/Slides: Chèn hàng phía trên | Chèn hàng phía trên (Word: Chèn Phía trên; ribbon Sheets HST đã ghi "Chèn hàng phía trên") | Sheets lệch chữ với ribbon của chính nó và với Writer | Cao | Sửa Sheets (+ InsertRowsAfter "phía dưới" cho đồng bộ) |
| 18 | InsertColumnsBefore | Sheets: **Chèn cột ở trước**; Writer/Slides: **Chèn cột phía trước** | Chèn cột bên trái (Word: Chèn Bên trái; ribbon Sheets HST "Chèn cột bên trái", ribbon Writer/Slides "Chèn trái"; chú giải ribbon "Chèn một cột bên trái.") | "trước/sau" khó hiểu với cột | Cao | Sửa cả 3 ứng dụng (+ InsertColumnsAfter "bên phải") |
| 19 | HandleDuplicateRecords | Xóa trùng lặp (owner 13/11) | Excel: Loại bỏ các Nội dung Trùng lặp | Quyết định chủ dự án; "loại bỏ trùng lặp" đã là từ khóa | Cao (giữ) | Giữ |
| 20 | CommandPopup | Tìm tính năng (owner 04/11) | Office: Cho tôi biết / Tìm kiếm | Quyết định chủ dự án | Cao (giữ) | Giữ |

## Đã sửa

`l10n/vi-overrides.jsonl` (16 dòng mới, 8 dòng Sheets thay lời, mỗi dòng có `reason`):

- ChartCommands `ResetAttributes` Label: Xóa → Xóa định dạng.
- GenericCommands `IncrementIndent`/`DecrementIndent` ContextLabel: Tăng/Giảm căn lề → Tăng/Giảm thụt lề.
- WriterCommands `InsertSection` Label: Cột → Phần.
- Sheets `InsertRowsBefore/After`, `InsertColumnsBefore/After` (Label, ContextLabel, PopupLabel): Chèn ~hàng phía trên/dưới,
  Hàng phía ~trên/~dưới, Chèn cộ~t bên trái/phải, Cột bên ~trái/~phải; PopupLabel bỏ viết hoa từng chữ. Giữ chữ phím tắt cũ.
- Writer `InsertColumnsBefore/After` (Label, ContextLabel, TooltipLabel): Chèn cột bên trái/phải; ContextLabel
  "Cột bên ~trái", "Cột ~bên phải" (P đã là "Hàng ~phía trên", H là "~Hàng" trong Bảng ▸ Chèn).
- Slides/Draw `InsertColumnsBefore/After` (Popups Label): Chèn cột bên trái/phải.

Khác:

- `FeatureSearch.xcu`: từ khóa "cọ định dạng", "hiển thị đánh dấu", "chèn phía trên", "chèn bên trái".
- `data/l10n/vi-glossary.json`: `terms` + `corrections` cho Increase/Decrease Indent, Insert Rows Above/Below, Insert Columns
  Before/After.
- `docs/L10N_GLOSSARY.md`: mục "Nhãn trong Tìm tính năng (rà soát 2026-12-04)".
- Test mới `tests/unit/test_vi_feature_search_labels.py` (24 nhãn sửa, 9 nhãn giữ, một lối viết cho chèn hàng/cột, thụt lề
  không "căn lề"); đột biến (trả "Chèn ~hàng ở trên") làm test thất bại. `test_feature_search_keywords.py` thêm 4 truy vấn.

Kiểm tra: `check-access-keys.py --strict` 0 lỗi strict, danh sách cảnh báo y hệt trước khi sửa;
`check-translations.py --strict` số lỗi không đổi (26, có sẵn); `apply-overrides.py` trên `UI.po` 26.8.3.1 áp đúng các
dòng mới, không dòng nào "no entry". Unit test (88 tệp: tiếng Việt, FeatureSearch, l10n, tooltip, ribbon, keytip):
675 test, OK (6 skip).

## Để nguyên

CharBackColor, FormatPaintbrush (nhãn), InsertPageNumberField, InsertObjectStarMath, InsertReferenceField,
InsertDateField, PageDialog, WordCountDialog, ExportDirectToPDF, ShowTrackedChanges (nhãn), MacroManager, AutoSum,
HandleDuplicateRecords, CommandPopup; nhãn chính của ResetAttributes (Writer/Sheets), Increment/DecrementIndent và
InsertRowsBefore của Writer/Slides vốn đã đúng. Các nhãn theo quyết định chủ dự án khác tên Office (Công thức mới, Tự tính
tổng, Xóa trùng lặp, Tìm tính năng, Trình quản lý macro, Sao chép định dạng) không đổi; tên Office là từ khóa tìm.

## Status

Status: DONE_WITH_CONCERNS
Summary: 20 nhãn đã rà; sửa 4 nhóm (chèn hàng/cột, thụt lề trong trình đơn, InsertSection "Phần", Xóa định dạng của biểu đồ) bằng override, 14 nhãn giữ nguyên; nhánh đã đẩy, test liên quan qua.
Concerns/Blockers: chưa thấy trên bản dựng (không build theo yêu cầu); "bên trái/bên phải" sai hướng với bảng/trang tính viết từ phải sang trái (Before = bên phải), hiếm gặp với giao diện tiếng Việt.

## Câu hỏi mở

1. Chủ dự án có muốn đổi các nhãn theo quyết định riêng sang đúng tên Office không: "Tự tính tổng" → "Tự động tính tổng",
   "Xóa trùng lặp" → "Loại bỏ trùng lặp", "Công thức mới" → "Phương trình"? (Hiện giữ, tên Office là từ khóa.)
2. `.uno:TrackChanges` (ngoài 20 nhãn) có Label lõi "~Bản ghi" cho "~Record" — nên là "~Ghi lại thay đổi"; sửa ở việc riêng?
3. `vi-glossary.json` còn `terms` cũ sai: "Insert Columns" = "Chèn dòng", "Insert Rows" = "Chèn dòng" (bản dịch thật đã
   sửa bằng override 2026-10-30); có cần dọn bảng thuật ngữ máy đọc không?
4. ShowTrackedChanges: rút Label về "Hiện thay đổi" cho khớp ribbon v3?
