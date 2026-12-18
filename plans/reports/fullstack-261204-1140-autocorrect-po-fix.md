# Sửa vị trí bản dịch vi của `.uno:HstAutoListWhileTyping` (1.0.5)

Nhánh `fix/autocorrect-po-entries-1.0.5` (commit 3fb0cfc3, tạo từ origin/rc/1.0.5-test @ a36fab3f) đã được đẩy lên. Chưa gộp vào rc và không đổi VERSION.

## Nguyên nhân
`hst-autocorrect-ribbon-switch.patch` nối hai mục WriterCommands.xcu (Label "Danh sách tự ~động" và TooltipLabel "Tự tạo danh sách dấu đầu dòng và danh sách đánh số khi nhập") vào cuối `translations/source/vi/officecfg/registry/data/org/openoffice/Office/UI.po`, tức sau khối XFormsWindowState. cfgex chỉ đọc khối liền mạch đầu tiên của mỗi tệp nguồn, nên bỏ qua hai mục này. Vì vậy menu Công cụ ▸ Tự động sửa và Tìm tính năng hiện tiếng Anh.

## Cách sửa
Tôi chọn thêm một patch mới thay vì sửa patch cũ. Lý do: patch cũ đã đóng và đã gộp vào rc, còn patch mới không làm thay đổi hash hay các test đang khóa patch cũ.
- `patches/libreoffice/hst-autocorrect-po-entries-fix.patch` (mới, nằm cuối `series`, sau `hst-autocorrect-options-button.patch`) có hai hunk:
  1. Thêm hai mục, giữ nguyên msgctxt, msgid và msgstr, ngay sau mục `.uno:OnlineAutoFormat` ("Tr~ong khi gõ", hash EV2yB) trong khối WriterCommands (dòng 34006–41413 sau khi áp).
  2. Xóa hai mục ở cuối tệp.
- Kiểm tra áp patch: tôi giải nén UI.po vi gốc từ tarball translations 26.8.3.1, áp phần UI.po của cả series theo thứ tự với `-F0`, rồi áp patch mới. Tất cả đều sạch, fuzz 0. Kết quả: 34 tệp nguồn, mỗi tệp đúng một khối; hai mục nằm ở dòng 36281 và 36291.
- `hst-autocorrect-options-keyboard.patch` (nhánh keyboard, chưa gộp) vẫn áp được fuzz 0 khi đặt sau patch mới, chỉ lệch 20 dòng. Hai nhánh sẽ xung đột nhẹ ở dòng cuối `series`, vì cùng thêm một dòng ở đó.
- `scripts/l10n/check-ui-po-runs.py`: trước đây `replay` xử lý theo từng hunk. Khi một patch thêm mục ở hunk trước và xóa chính mục đó ở hunk sau, mục bị loại khỏi danh sách kiểm, nên bộ kiểm báo đạt mà thực ra không kiểm gì. Nay nó áp mọi phần xóa của một patch trước rồi mới tới phần thêm, và có thêm hàm `placements()` để test dùng. Trên series thật, kết quả không đổi ngoài lỗi đã sửa.
- `tests/unit/test_check_ui_po_runs.py` có thêm 3 test:
  - Mục được dời lên dòng trước trong cùng một patch vẫn bị kiểm theo hàng xóm mới.
  - Phát lại series thật: `uno:HstAutoListWhileTyping` cuối cùng do patch mới đặt, nằm cạnh WriterCommands.xcu.
  - Patch mới chỉ dời đúng hai mục, nội dung không đổi, và đặt cạnh "Tr~ong khi gõ".

## Kiểm tra
- `check-ui-po-runs.py`: 0 lỗi (trước khi sửa: 1). Khi chạy với `--tree` trên bản UI.po đã áp, cũng 0 lỗi. cfgex chưa build nên chưa đếm được nhãn.
- Đã chạy unit test: `test_check_ui_po_runs`, `test_patch_series_complete`, `test_apply_patches_check`, `test_authored_lines`, `test_build_queue_patch_lint`, `test_check_access_keys`, các test `test_feature_search_*`, `test_ribbon_feature_search`, các test `test_vi_*`, `test_vietnamese_utilities`, `test_keytips_office_parity`, `test_ribbon_keytip_table`, `test_license_policy`. Tổng 141 test đạt, 1 bỏ qua.
- `check-access-keys.py --strict`: 0 lỗi.
- `check-authored-lines.py` có 15 lỗi, tất cả đều có sẵn trên rc và không liên quan đến tệp của nhánh này.
- Không build và không tạo MSI.

## Câu hỏi mở
- Chưa kiểm chứng trong chương trình chạy thật (cần build để cfgex sinh registry tiếng Việt). Nên xem menu Công cụ ▸ Tự động sửa ở bản build rc kế tiếp.

Status: DONE
