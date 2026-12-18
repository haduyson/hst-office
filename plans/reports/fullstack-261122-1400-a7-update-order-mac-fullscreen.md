# A7 phần ứng dụng: thứ tự kiểm cập nhật, macOS toàn màn hình, nút "Để sau" (22/11/2026)

Nhánh `fix/a7-update-order-mac-fullscreen-1.0.4` (từ origin/main 069e9191), đã push, chưa merge main. Không chạy build gói nào. Toàn bộ phần macOS kiểm bằng workflow `macos-tab-probe.yml` trên GitHub, phủ mã Python mới lên dmg 1.0.3 đã ký.

## Kết quả

| Việc | Trạng thái | Bằng chứng |
|---|---|---|
| Kiểm cập nhật không đợi hộp "Mở tài liệu văn phòng bằng HST Office?" | xong | test đơn vị |
| Hộp Trích dẫn điền lại nội dung vừa gõ | xong | probe: bản gốc mất chữ ("Nguyen, An"), bản sửa giữ "Typed Author" |
| Màn hình phụ: hộp thoại có thể bị khuất | xong, chưa kiểm trên máy có 2 màn hình thật | probe: AppKit trả đúng handle và styleMask trên runner |
| Hộp thoại gốc LibreOffice (Format > Ký tự) | xong | probe: bản gốc hộp thoại bị khuất; bản sửa hiện trên tài liệu mới, Esc đóng được, gõ phím vào được tài liệu |
| Workflow chọn dmg chưa ký | xong | run 44997893773 tải đúng artifact `-signed-`, không phải rơi về bản chưa ký |
| Nút "Để sau" (thanh thông báo và hộp kiểm tay) | xong | test đơn vị; đã sửa trang hướng dẫn |

Các run probe: 44997868132 (lần đầu, xác nhận lỗi và cách sửa dời cửa sổ con), 45001813874 (bản cuối, mọi kịch bản qua). Các run 44998951200, 45000352721, 45001071476 là lần gỡ lỗi; từ đó tìm ra hằng `SYSTEM_MAC` = 5, không phải 3.

## Thay đổi

1. **Thứ tự cập nhật** (`startup_prompts.py`, `update_popup.py`)
   - `run()` khởi động bước kiểm cập nhật (chạy trên luồng phụ) trước chuỗi câu hỏi lúc mở, nên không còn chờ người dùng trả lời.
   - Trong lúc chuỗi câu hỏi chạy, `prompting()` trả về True. `update_popup._busy` đọc cờ này nên pop-up đợi, không đè lên câu hỏi.
   - Nếu đợi quá 10 phút mà vẫn bận thì hiện thanh thông báo thay cho pop-up. Trước đây pop-up vẫn hiện, đè lên câu hỏi.
2. **Trích dẫn** (`dialogs.py`, mới `dialog_model_state.py`)
   - Khi hộp thoại được dời sang tài liệu mới, `on_ready` chạy lại để gắn lại sự kiện cho các điều khiển.
   - Mọi thuộc tính của model mà `on_ready` vừa đổi được trả về giá trị trước đó, nên nội dung người dùng đã gõ được giữ.
3. **Màn hình phụ** (`dialog_on_screen.py`, mới `mac_native_window.py`)
   - Chế độ toàn màn hình được đọc từ styleMask của NSWindow, lấy qua `getWindowHandle(SYSTEM_MAC)`, không còn so kích thước cửa sổ với màn hình chính.
   - Khi không đọc được AppKit thì dùng lại cách so kích thước cũ.
4. **Hộp thoại gốc LibreOffice** (mới `mac_full_screen_dialogs.py`; khởi động trong `StartupPromptsJob.execute`)
   - Khi có tài liệu mở ra, chương trình tìm lại sau 1; 2,5 và 5 giây (chờ macOS chuyển Space xong).
   - Hộp thoại có thanh tiêu đề, là cửa sổ con của một cửa sổ toàn màn hình nằm ở Space khác, sẽ được gắn làm cửa sổ con của cửa sổ mới.
   - Bỏ qua khi đang có hộp thoại HST mở, vì hộp thoại HST đã tự dời.
   - Chỉ chạy trên macOS.
5. **Workflow** `macos-tab-probe.yml`: tải artifact `hst-office-macos-arm64-dmg-signed-<run>`; chỉ khi không có mới tải bản chưa ký (kèm cảnh báo). Bước sau yêu cầu đúng 1 tệp dmg.
6. **"Để sau"**
   - Thanh thông báo có thêm lệnh `org.hst.office.update:Later`; lệnh này chỉ đóng thanh thông báo.
   - Ở hộp kiểm tay, khi có bản mới, nút "Đóng" được thay bằng "Để sau" (vẫn là nút Hủy, Esc cũng có tác dụng như vậy). Hộp được nới rộng để các nút không còn chồng lên nhau như trước.
   - Không bỏ qua phiên bản; mục ở bảng Tệp vẫn còn; lần tự kiểm sau 24 giờ sẽ báo lại.
   - Chuỗi văn bản dùng khóa `later` có sẵn trong `update_texts.py` (vi: "Để sau", en: "Later").
   - Đã sửa trang `help/cap-nhat.html` và `website/.../huong-dan/cap-nhat/index.html`: thêm mục "Để sau" và sửa danh sách nút ở phần quản trị.

Tệp mới do HST viết dùng header `LicenseRef-HST-Proprietary`; tệp cũ giữ nguyên header.

## Tệp cần S0 lưu ý khi gộp

- **Có sửa `update_ui.py`** (1 dòng: thêm nút Later vào `show_infobar`).
- Không đụng `update_helper_scripts*.py`, `update_launch.py`, `update_install.py`.

## Test

- Test đơn vị mới: `test_dialog_model_state.py`, `test_mac_native_window.py`, `test_mac_full_screen_dialogs.py`, `test_startup_update_check_order.py`, `test_update_later.py`.
- Test đã sửa: `test_startup_prompts.py`, `test_update_popup.py`, `test_automation_start.py`, `test_dialog_on_screen.py`.
- Chạy riêng từng tệp trong tests/unit: tất cả qua, trừ `test_mail_merge_design.py`. Tệp này cũng lỗi trên origin/main nên không do nhánh này gây ra.
- Đã sửa luôn lỗi `test_dialog_on_screen.py` phụ thuộc thứ tự chạy (một mục trong A7 "Quy trình"). Nguyên nhân là stub `com.sun.star.document` được nạp sau khi bộ finder đã bị gỡ.

## Còn tồn tại / ghi nhận (không tự làm)

- `check-authored-lines.py` báo 4 tệp vượt 199 dòng: `dialogs.py`, `dialog_on_screen.py`, `startup_prompts.py`, `test_dialog_on_screen.py`. Cả 4 đã vượt từ trên main. Workflow quality trên main cũng đang đỏ.
- Hộp thoại lồng nhau của HST (ví dụ Chèn trích dẫn → Nguồn mới): chỉ hộp trong cùng được dời; hộp ngoài vẫn ở Space cũ. Chưa sửa.
- Cách dời của mục 4 cũng áp dụng cho hộp thoại không chặn (modeless) của LibreOffice, ví dụ Tìm và thay thế: hộp này sẽ đi theo tài liệu mới.
- Màn hình phụ chưa kiểm trên máy thật có 2 màn hình (runner chỉ có 1).
- Còn các nhánh probe trên remote: `probe/a7-mac-fullscreen-dialogs` và `-2` … `-5` (lệnh force-push bị chặn nên phải đổi tên nhánh). Chỉ dùng để thu bằng chứng, không gộp.

Status: DONE_WITH_CONCERNS
Summary: Đã xong cả bốn phần: kiểm cập nhật chạy độc lập với hộp hỏi lúc mở, ba lỗi toàn màn hình macOS, sửa workflow chọn dmg đã ký, và nút "Để sau"; phần macOS đã kiểm bằng probe trên GitHub, nhánh đã push. Còn lưu ý: có sửa update_ui.py (1 dòng), màn hình phụ chưa kiểm trên máy thật, và có 4 tệp vượt giới hạn dòng từ trước.
