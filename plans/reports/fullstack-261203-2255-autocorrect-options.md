# Tự sửa kiểu Word cho HST Writer: Ctrl+Z, công tắc "Tự sửa", nút "Tùy chọn tự sửa"

Status: DONE
Summary: Đủ cả ba phần cho 1.0.5. Ctrl+Z đã đúng Word sẵn trong lõi 26.8, tôi bổ sung test chứng minh. Có công tắc và menu "Tự sửa" ở Xem lại ▸ Soát lỗi, và nút nổi "Tùy chọn tự sửa" cạnh danh sách vừa tự tạo. Mỗi phần là một patch riêng. Test CppUnit đạt trên Linux. MSI đã build. Có ảnh thật trên HST5 ở 100/125/150 % và trên Linux.
Concerns: Mặc định tự tạo danh sách vẫn TẮT theo quyết định của chủ dự án, nên người dùng phải tự bật. Nút nổi chỉ dùng được bằng chuột, người dùng bàn phím có Ctrl+Z và menu ribbon thay thế. Khi gộp với nhánh feat/feature-search-keywords-1.0.5 sẽ có xung đột nhỏ ở `series` và `FeatureSearch.xcu`.

Thiết kế: [fullstack-261203-2255-autocorrect-options-design.md](fullstack-261203-2255-autocorrect-options-design.md).

## Nhánh, commit, bản build

- Nhánh `feat/autocorrect-options-1.0.5`, tách từ `origin/rc/1.0.5-test` c6dfde8f, **đỉnh `ac8ca6dd`**. Gộp vào rc hiện tại không có xung đột. Tôi không tự gộp và không đổi VERSION.
- MSI: `/data/hst-build-queue/out/q261204-005404-092a/HSTOffice_1.0.5-beta.1_Win_x86-64_en-US_vi.msi` (sha ac8ca6dd, build trên hst5).
  SHA-256 `f51b9925b6d1e149a5cb8868269a7eec94cd460e91936e98f204d3d9e561c35a`.
- Linux: `/data/hst-build-queue/out/q261204-001919-6024/HSTOffice_1.0.5-beta.1_Linux_x86-64.deb` (sha ffade7c9). Từ ffade7c9 đến ac8ca6dd chỉ dời vị trí 2 node trong FeatureSearch.xcu.
- Slot `hst4:D:\hst-build` hỏng với mọi nhánh (mt.exe c101008d, xmlsecurity.dll). Điều phối đã drain slot này.

## Ba patch (cuối series, tách được)

| Patch | Nội dung | Gỡ riêng |
|---|---|---|
| `hst-autocorrect-list-undo.patch` | Chỉ có test: gõ "1. abc"/"- abc" + Enter thì tạo danh sách. Ctrl+Z bỏ danh sách, trả lại đúng chữ đã gõ, con trỏ ở dòng mới, không có vùng chọn. Ctrl+Z thêm một lần thì bỏ dòng mới. | được |
| `hst-autocorrect-ribbon-switch.patch` | Lệnh `.uno:HstAutoListWhileTyping` bật/tắt "Danh sách dấu đầu dòng và đánh số tự động" (ApplyNumbering), lưu vào hồ sơ và cập nhật cả bản cờ riêng mà Writer dùng khi gõ. Nút menu "Tự sửa" ở Xem lại ▸ Soát lỗi gồm: Tùy chọn tự sửa / Tự định dạng khi nhập ✓ / Danh sách dấu đầu dòng và đánh số tự động ✓. Thêm vào menu Công cụ ▸ Tự động sửa. Có nhãn và tooltip tiếng Việt. | được (phải gỡ kèm patch nút nổi) |
| `hst-autocorrect-options-button.patch` | Nút nổi (SwHstAutoCorrectOptionsWin, chỉ sửa trong sw, không đụng vcl). Nút hiện ở lề trái cạnh mục danh sách vừa tự tạo. Menu: Hoàn tác đánh số tự động / Hoàn tác dấu đầu dòng tự động, Ngừng tự động tạo danh sách, Điều khiển tùy chọn tự sửa. Nút ẩn khi bấm phím, gõ IME, nhấp chuột hoặc cuộn/thu phóng. | được |

Ngoài patch:
- `data/ribbon/ribbon-v3-later.json` (Writer `items_append`) và các bộ kiểm v3 (`items_append`, tổng 1640 lệnh, LATER_PATCHES).
- `FeatureSearch.xcu`: 2 node mới.
- `l10n/vi-overrides.jsonl`: 3 nhãn trong hộp thoại Tự sửa ▸ Tùy chọn được chỉnh theo bảng thuật ngữ. Các chuỗi mà tester báo "thiếu" thực ra đã có bản dịch trong gói dịch vi, vì tester chạy LibreOffice giao diện en-US.

Mặc định AutoCorrect giữ nguyên: ApplyNumbering = tắt, Tự định dạng khi nhập = bật.

## Kết quả kiểm

| Kiểm | Kết quả |
|---|---|
| CppunitTest_sw_core_doc (Linux q261203-235150-6aa8, 55 test, gồm 5 test mới) | PASS |
| Lần chạy đầu (q261203-231931-38c3) | Bắt được một lỗi thật: công tắc không tới được bản cờ mà Writer dùng khi gõ. Đã sửa ở ffade7c9. |
| check-ribbon-layout / v3 parity / large icons / gla11y (8 module) | 0 lỗi, 0 fatal |
| Unit test Python liên quan (ribbon, keytips, tooltips, vi, access keys, feature search, series) | OK |
| Linux Xvfb (.deb), AT-SPI | Menu Tự sửa, bật danh sách, nút nổi và menu của nó, Hoàn tác → "1. abc" và gõ tiếp ở dòng mới, gạch đầu dòng "–". Bật công tắc rồi khởi động lại vẫn còn dấu tích. |
| HST5 MSI (ảnh hành chính), 100/125/150 %, qua console_lock | Như trên ở cả ba mức. Tùy chọn được giữ qua các lần khởi động lại. HST5 đã trả về 100 %, khóa đã nhả, không còn soffice nào. Ảnh hành chính và MSI tôi chép lên đã xóa khỏi D:. |

Ảnh (`plans/reports/assets/autocorrect-options-261203/`):
- `hst5-menu-100-125-150.png`: menu Tự sửa. Ở 100 % chưa bật, ở 125/150 % đã có dấu tích do giữ từ lần trước.
- `hst5-button-100-125-150.png`: nút nổi và menu, sau khi hoàn tác, và với danh sách gạch đầu dòng.
- `hst5-after-*.png`: ảnh đầy đủ từng bước.
- `hst5-before-100-typed.png`: bản rc hiện tại. Gõ "1. abc" + Enter không tạo danh sách vì mặc định tắt. Ảnh tab Xem lại của bản rc bị cửa sổ chào mừng che.
- `linux-*.png`: các bước trên Linux.

## Vấn đề tồn

- Trên Windows, UIA không thấy cây trợ năng của HST (chỉ thấy tên cửa sổ). Vì vậy kịch bản chụp dùng KeyTip (Alt, R, F) và tọa độ đo từ ảnh. Ở 150 % nút Tự sửa co thành biểu tượng không nhãn; KeyTip vẫn là F.
- Nút nổi không với tới được bằng bàn phím, vì phím nào cũng làm nó ẩn để thao tác hoàn tác luôn đúng với danh sách vừa tạo. Word có Alt+Shift+F10; có thể thêm sau nếu chủ dự án muốn.
- Ký tự "- " tạo danh sách gạch "–", giống Word. "a) abc" không tạo danh sách; tôi không đổi vì không thuộc phạm vi đã duyệt.

## Câu hỏi mở

1. Có cần phím Alt+Shift+F10 để mở nút "Tùy chọn tự sửa" bằng bàn phím như Word không?
2. Khi gộp: xung đột nhỏ với feat/feature-search-keywords-1.0.5 ở `series` và cuối nhóm Keywords của `FeatureSearch.xcu`; giữ cả hai phía.
