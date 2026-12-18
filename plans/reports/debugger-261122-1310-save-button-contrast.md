# Nút "Lưu" chữ trắng trong hộp "Lưu tài liệu?" (macOS, 1.0.3)

Ngày 22/11/2026. Nhánh `fix/save-button-contrast-1.0.4` (commit 16182206, đã push, chưa merge). Nhánh probe: `probe/mac-save-button-contrast` (không merge).

## Kết luận
Lỗi đến từ lớp coat HST (`hst-ui-coat.patch`, `coat-buttons.cxx`). Coat tô mọi nút bằng nền sáng `aControlFill` #F5F8FC và chỉ đánh dấu nút mặc định bằng viền accent. Tuy vậy, chữ trên nút vẫn do `PushButton::ImplDrawPushButtonContent` vẽ theo màu nền tảng đặt cho bezel gốc của nó. Trên macOS, `vcl/osx/salframe.cxx` (khoảng dòng 1897–1909) đặt `DefaultButtonTextColor`, `DefaultButtonRolloverTextColor`, `DefaultButtonPressedRolloverTextColor` và các màu `DefaultAction*` là `alternateSelectedControlTextColor`, tức màu trắng, vì nút mặc định gốc của macOS có nền xanh. Kết quả là chữ trắng trên nền gần trắng. Nút Lưu có `has-default` trong `sfx2/uiconfig/ui/querysavedialog.ui`, nên nó dùng đúng các màu này.

## Bằng chứng (ảnh thật, macOS 15, bản phát hành v1.0.3 arm64)
Probe `macos-tab-probe.yml --ref probe/mac-save-button-contrast` (run 44993855814) mở Writer, gõ chữ, gọi `.uno:CloseDoc` rồi đo nút mặc định:

| Chế độ | Trạng thái | Nền nút | Chữ | Tương phản |
|---|---|---|---|---|
| Sáng | thường | #F5F8FC | #FFFFFF | **1.05–1.19** |
| Sáng | hover | #E1ECFB | #FFFFFF | **1.19** |
| Sáng | nhấn | #CCDFF8 | #FFFFFF | **1.36** |
| Tối | thường | #263042 | #FFFFFF | 13.26 |
| Tối | hover | #223047 | #FFFFFF | 13.28 |
| Tối | nhấn | #2A3D5C | #FFFFFF | 10.93 |

Ảnh "trước" nằm ở `plans/reports/assets/save-button-contrast-261122/` (`before-1.0.3-macos-light-rest.png`, `-light-hover`, `-light-pressed`, `-dark-rest`, `-dark-pressed`). Ở chế độ sáng, chữ "Lưu" gần như biến mất. Ở chế độ tối, chữ đọc tốt.

## Các giả thuyết đã loại
- Coat tự đặt màu chữ cho nút: không đúng. Grep các patch coat/skin không thấy chỗ nào gọi `Set*ButtonTextColor`.
- Lỗi do `suggested-action`: không đúng. Nút Lưu chỉ là nút mặc định, `isAction()` false. Quy tắc CSS `suggested-action` chỉ áp dụng cho gtk3.
- Windows: không bị. `vcl/win/window/salframe.cxx:2788` đặt màu chữ nút mặc định bằng `aControlTextColor` khi không bật tương phản cao. Màu này tối ở chế độ sáng, sáng ở chế độ tối, khớp với nền coat. Khi bật tương phản cao, coat tự tắt (`IsActive`). Điểm này chỉ kiểm qua mã, chưa chụp ảnh.
- Linux gtk3: hộp thoại là GtkMessageDialog gốc. CSS coat chỉ đổi viền của `button.default`, chữ lấy theo theme nên đọc được với Adwaita. Rủi ro còn lại là theme nào đó dùng chữ sáng cho nút mặc định; phần sửa đã chặn luôn trường hợp này.
- macOS trước Big Sur: nút thường khi nhấn cũng dùng chữ trắng. Phần sửa xử lý chung trường hợp này.

## Cách sửa (patch mới `hst-ui-coat-button-label-contrast.patch`, nằm sau `hst-ui-coat-dialogs-d.patch`)
- Hàm mới `hst::coat::ReadablePushButtonText` trong `coat-buttons.cxx`. Khi coat đang vẽ, hàm giữ màu chữ của nền tảng nếu màu đó đạt ≥ 4.5:1 trên nền coat của trạng thái hiện tại (thường, hover, nhấn). Nếu không đạt, hàm dùng `aText` của bảng màu: #1F2937 cho chế độ sáng, #E5E7EB cho chế độ tối.
- `button.cxx` gọi hàm này đúng một lần, ngay trước `SetTextColor`. Hàm không chạy cho nút có màu chữ hoặc màu nền riêng, và không chạy khi in đơn sắc. Focus và trạng thái mặc định chỉ đổi viền, nên dùng chung nền với trạng thái thường. Nút bị tắt vẫn giữ màu disabled của VCL.
- gtk3: thêm `button.default:not(:disabled):not(.suggested-action)` cùng label của nó, đặt màu `aText`. Nút vừa mặc định vừa là `suggested-action` vẫn giữ nền accent với chữ trắng.
- Không đổi màu, hình hay kích thước nào của coat. Không sửa tệp .ui nào, nên không cần gla11y.
- Test: `CoatTest::testPushButtonLabelReadable`. Test kiểm cả chế độ sáng và tối, ba trạng thái, với chữ nền tảng trắng, đen và #F5F5F5: chữ cuối cùng phải đạt ≥ 4.5:1, và màu vốn đã đọc được thì giữ nguyên. Test cũng kiểm khi coat tắt hoặc ở chế độ tương phản cao thì màu không đổi, và kiểm thứ tự quy tắc CSS.
- Tương phản sau khi sửa (tính từ token): sáng 13.8 / 12.3 / 10.8:1, tối 10.7 / 10.7 / 8.8:1 (thường / hover / nhấn).

## Kiểm thử
- Hàng đợi build Linux `q261122-134728-2db3`: `CppunitTest_vcl_hst_coat` PASS, `CppunitTest_vcl_hst_coat_controls2` PASS. Lần đầu (`q261122-132223-2eaf`) bị lỗi link: `coat-buttons.cxx` thiếu `#include <hst/coat.hxx>` nên symbol bị ẩn. Đã sửa ở commit 16182206.
- Python: `test_patch_series_complete`, `test_apply_patches_check`, `test_coat_corner_check` đạt.

## Việc còn lại
1. **Ảnh "sau" trên macOS chưa có.** Cần bản build macOS đầy đủ (`desktop-macos.yml`, khoảng 5 giờ) của nhánh này. Theo quy ước, integrator chạy bản build này. Khi có run id, chạy `gh workflow run macos-tab-probe.yml --ref probe/mac-save-button-contrast -f run_id=<id>` để có ảnh và số đo sau khi sửa, ở cả chế độ sáng và tối.
2. Windows mới được kiểm qua mã. Nếu muốn có ảnh, chụp hộp thoại trên HST5 bằng bản 1.0.3.
3. Xoá nhánh probe sau khi đã có ảnh "sau".
