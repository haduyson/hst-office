# Phase 15 — Tích hợp, hiệu năng, duyệt ảnh, chuỗi

Executor: **Claude (S0 hoặc worker tích hợp do S0 chỉ định)** — giữ `series`, chuỗi dịch, rebase lên rc/1.0.3 và quyết định gộp; Codex Sol rà chéo diff tổng.
Phụ thuộc: các phase được gộp dần (có thể chạy nhiều lần: sau tầng 2, sau tầng 3). Ước lượng: 1 ngày mỗi lượt.

## Yêu cầu
1. **Series:** thêm dòng theo thứ tự cố định, sau `hst-ui-coat.patch`: `hst-ui-coat-frame-tokens`, `-ribbon`, `-backstage`, `-sidebar`, `-statusbar`, `-menus`, `-doctabs`, `-dialog-spacing`, `-dialogs-a`, `-dialogs-b`, `-dialogs-c`, `-dialogs-d`. `apply-patches.sh --check` fuzz 0.
2. **Chuỗi:** áp đề xuất đổi chuỗi từ báo cáo các phase vào `translations/source/vi/**` / `l10n/vi-overrides.jsonl` (một commit riêng), chạy `check-access-keys.py`.
3. **Rebase** nhánh gốc lên rc/1.0.3 sau khi 1.0.3 phát hành; xử lý xung đột patch (đặc biệt Start Center nếu 1.0.3 đổi `drawhelpers`).
4. **Hiệu năng trên HST1** (khi S0 báo console trống): khởi động lạnh/ấm Writer, Sheets, Slides; mở 10 hộp thoại mẫu tầng 1 + 10 hộp thoại đầu danh sách tầng 3; vẽ lại ribbon; mở menu chuột phải; đổi tab tài liệu; cuộn. So `HST_UI_COAT=0` với `1` cùng gói, 10 lần mỗi phép đo, trung vị; ngưỡng ≤ 2 %.
5. **Bộ ảnh tổng:** mọi thành phần tầng 2 và mọi hộp thoại tầng 3 — Windows (HST4/HST5/HST1 theo khoá console), Linux, macOS (bản RC macOS qua GitHub sau khi gộp nhánh rc, không dispatch theo nhánh), sáng/tối, 100/125 %; trang so sánh HTML cho chủ dự án.
6. **Toàn bộ test:** `CppunitTest_vcl_hst_coat`, các CppunitTest mới của 02–07, `CppunitTest_sfx2_hst_startcenter`, `test_ui_layout_rulebook.py`, `hst_dialog_layout_check.py`, `tests/runtime/check-ribbon-*.py`, `check-backstage*.py`, `check-document-tabs.py`, gla11y toàn cây.
7. Không gộp vào main; chỉ đề xuất cho chủ dự án sau khi ảnh được duyệt.

## Tệp sở hữu
`patches/libreoffice/series`, `translations/source/vi/**` (chỉ chuỗi do các phase đề xuất), `l10n/vi-overrides.jsonl`, trang so sánh ảnh trong `/data/hst-agents/coat-23/`, báo cáo tích hợp trong thư mục kế hoạch.

## Rủi ro
| Rủi ro | K × T | Giảm thiểu |
|---|---|---|
| Hiệu năng vượt 2 % do cộng dồn nhiều thành phần | Trung bình × Cao | Đo từng thành phần trong phase của nó; công tắc riêng để chỉ ra thủ phạm |
| HST1 không sẵn | Cao × Trung bình | Đo sơ bộ trên hst4; số chính thức chờ HST1 |
| Rebase đụng thay đổi muộn của 1.0.3 | Trung bình × Trung bình | Rebase sớm ngay khi rc cuối được gắn thẻ |

## Hoàn tác
Mỗi thành phần là một patch và một công tắc; bỏ dòng series hoặc đặt `FrameCoat/<X>=false`. Tầng 3 revert theo đợt.

## Ghi chú (S0, 20/11 17:50)
- Tầng 1: CSS gtk3 của lớp áo cài trước khi LibreOffice áp chế độ tương phản cao → có thể còn hiện lớp áo ở High Contrast (hst-coat-gtk.cxx). Phase 15 sửa và kiểm.
- coat.cxx readSwitch cache giá trị mặc định khi không đọc được cấu hình (phase 01 nêu) → phase 15 sửa.
- Series (phase 15): hst-ui-coat-icons.patch ngay sau hst-icon-theme-fractional-scale.patch.
- Phase 15 Windows (bản build sạch): kiểm Tùy chọn và Tùy biến vừa 1366×768 @100 % (chặn số dòng treeopt/acccfg của phase 14 chỉ mới kiểm trên Linux). Kiểm mọi gói: 0 tệp .ui có domain="hst-".
- Phase 15: sửa checker phase 09 để --all chạy cả case phụ của từng đợt (toc-entry-structure); ảnh tối Windows, macOS, đo thời gian mở hộp thoại trên HST1.
- Phase 15: 2 lỗi a11y có sẵn ở file đợt C (xem reports/phase-13.md); swpossizepage.ui chạy thật; "Chèn tệp tin" đã sửa ở fix/vi-insert-table-title-1.0.3 (gộp vòng rc).
- Phase 15: sửa tests/runtime/hst_dialog_layout_check.py theo 6 đề xuất trong plans/261117-2258-hst-office-1-0-3/reports/templates-dialog.md (không gửi close cho tooltip, lấy lại danh sách cửa sổ sau khi chờ, endExecute chỉ trên XDialog, dispatch trên luồng chính...).
- Phase 15: phase 04 chưa gọi hst::ribbon::SetButtonLook(ButtonLook::SidebarTab) cho nút ngăn trong TabBar.cxx; khi ráp: thêm lời gọi + bỏ vạch Theme::DrawHstTabBarFrame vẽ trùng (báo cáo phase-02.md).
- Phase 15: hòa giải Library_vcl.mk/Module_vcl.mk (HstRibbonCoat.cxx của phase 02).

- (S0, 21/11 02:20) GTK: khi bật lớp áo, cột điều hướng tab Tệp (Trang chủ/Mới/Mở/…/In) trống trên Linux — CSS màn hình của lớp áo (APPLICATION+1) đặt `button { background-image: none }` xóa nội dung set_custom_button. Bản sửa nằm trong patch tier-1 batch 2 (0b421de9: mức ưu tiên riêng coat+1 cho set_custom_button/set_background trong gtkinst.cxx, hằng số trong hst-coat-gtk.hxx). Khi tích hợp: kiểm lại ảnh Linux tab Tệp của p01/p05 sau khi ráp patch này; Windows không bị.
- (S0, 21/11 04:00) Tầng 1 đợt 2 xong: feat/hst-ui-skin-tier1-controls2 @0b421de9, patch hst-ui-skin-tier1-controls2.patch sau hst-ui-coat-frame-tokens.patch. Câu hỏi chủ dự án 9h: rê chuột qua dòng +9 % (~49 µs) vượt ngưỡng 2 %. Lưu ý: set_background tường minh trên GTK nay thắng lớp áo. Phase 06 bắt đầu 04:00 trên nền 0b421de9.
- (S0, 21/11 06:05) Phase 07 xong: feat/hst-ui-coat-doctabs @596c885e, patch hst-ui-coat-doctabs.patch (cần dòng series cùng hst-ui-coat-icons.patch). Khối AppMark (designtokens) chuyển vào patch token dùng chung khi tích hợp. Rebuild MSI cuối (MSI pin chưa có bản sửa font cuối). Chụp High Contrast thật cho thanh tab. Tệp ngoài sở hữu: Library_fwk.mk (3 dòng), tests/runtime/hst_frame_shot_cases.py, hst_gui_x11.py, hst_doctabs_shots.py mới.
