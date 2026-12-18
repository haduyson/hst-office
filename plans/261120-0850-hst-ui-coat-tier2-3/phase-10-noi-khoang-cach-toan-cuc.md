# Phase 10 — Nới khoảng cách toàn cục (mọi .ui có hàng chật)

Executor: **Codex Astra** — việc cơ học theo sổ quy tắc (đổi `row-spacing` 0–3 → 6 giữa các điều khiển nhập liệu), dễ kiểm bằng công cụ tĩnh; tách tệp rõ với worker Claude (phase này chạy trước các đợt 11–14, không song song với chúng). Rà chéo: Claude worker của phase 09.
Phụ thuộc: 09 (sổ quy tắc, công cụ, danh sách ngoại lệ, D3). Ước lượng: 1 ngày + 1 lượt build/ảnh.

## Bối cảnh
- 74 tệp có `row-spacing` = 3 (360 chỗ) + 11 tệp 0–2 trong pristine; một số đã bị `hst-dlg-*.patch` sửa (pageformatpage.ui, paraindentspacing.ui, cellalignment.ui…) → sửa trên cây đã áp series.
- Lợi ích: phủ cả hộp thoại ngoài danh sách 60–100 với một thay đổi minh bạch, giống nhau mọi nền tảng (cùng .ui cho VCL và gtk3). Chọn sửa .ui thay vì kẹp giá trị lúc chạy (cần hai móc: `VclGrid::set_property` ở `vcl/source/window/layout.cxx:1399` và một lượt duyệt widget sau `gtk_builder_add_from_file` ở `vcl/unx/gtk3/gtkinst.cxx:23170`) vì dễ đọc, dễ kiểm và không ẩn luật.

## Yêu cầu
- Mọi lưới/hộp chứa ≥ 2 điều khiển có viền (ô nhập, ô số, combo, list) xếp dọc: `row-spacing` ≥ `RowGap` (6). Lưới chỉ có nhãn/ô đánh dấu/nút chọn: ≥ 4 (giữ 6 nếu đã là 6).
- Không đổi gì khác (id, thứ tự, thuộc tính khác). Ngoại lệ có lý do giữ nguyên (`ui-layout-exceptions.json`).
- Hộp thoại cao lên không được vượt mục tiêu màn hình (D2); hộp thoại vượt → ghi vào báo cáo cho đợt sở hữu (11–14) xử lý, không tự đổi bố cục khác.

## Tệp sở hữu
- Mọi `.ui` mà `test_ui_layout_rulebook.py` báo lỗi khoảng cách (danh sách chính xác do phase 09 sinh vào `reports/spacing-sweep-files.txt`), **trong thời gian phase chạy**; sau khi gộp, quyền sở hữu chuyển cho đợt 11–14 theo phân đợt.
- Patch: `patches/libreoffice/hst-ui-coat-dialog-spacing.patch`

## Các bước
1. Áp series lên cây scratch thưa (không chép cả cây — dùng cây slot chỉ đọc + build-queue); sinh danh sách tệp.
2. Script sửa có kiểm (đọc XML, chỉ đổi thuộc tính spacing), Codex rà từng tệp lỗi đặc biệt.
3. gla11y trước khi gửi build; `test_ui_layout_rulebook.py` xanh.
4. Build Linux + MSI (prio 0); chạy `hst_dialog_layout_check.py` trên ~120 ứng viên và 10 hộp thoại mẫu tầng 1; ảnh trước/sau.

## Kiểm tra
- Đỏ: `test_ui_layout_rulebook.py` đỏ trước (từ phase 09). Xanh: sau sweep 0 lỗi ngoài ngoại lệ.
- Chạy thật: Trang (lề) và Đoạn văn (thụt lề, giãn cách) khoảng hở ≥ 4 px ở 100/125 %, Linux và Windows.
- Không hộp thoại nào trong danh sách vượt mục tiêu màn hình vì sweep (nếu có: liệt kê).
- UITest hiện có của các module đạt (`UITest_*` liên quan cui/sw/sc/sd chạy qua build-queue `--test`).

## Rủi ro
| Rủi ro | K × T | Giảm thiểu |
|---|---|---|
| Hộp thoại dài (Tùy chọn, Định dạng ô) cao thêm và tràn 1366×768 | Trung bình × Trung bình | Đo trước/sau; đợt sở hữu chia/cuộn |
| Patch sweep xung đột với `hst-dlg-*` khi rebase | Thấp × Trung bình | Đặt sau mọi patch hộp thoại; `apply-patches.sh --check` |
| Sửa nhầm lưới cố ý chật (bảng màu, ký tự) | Thấp × Thấp | Ngoại lệ có lý do; chỉ sửa khi có điều khiển có viền |

## Hoàn tác
Revert một patch; không có mã.
