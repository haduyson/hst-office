# Giao diện sáng mặc định (1.0.5): thiết kế và triển khai

Nhánh `feat/light-default-1.0.5` (worktree `/home/wt/light-default`). Quyết định chủ dự án 02/12/2026 11:31: Sáng cho
mọi người, kể cả người đã chọn Tối; đặt lại một lần khi cập nhật, sau đó giữ lựa chọn của người dùng.

## Nơi lưu và áp dụng diện mạo

- Chế độ giao diện là của lõi LibreOffice, không phải của extension:
  - `/org.openoffice.Office.Common/Appearance/ApplicationAppearance` (0 Tự động, 1 Sáng, 2 Tối; mặc định lõi 0).
    Đọc ở `MiscSettings::GetAppColorMode` (vcl), áp cho từng cửa sổ khi tạo (Windows `SetPreferredAppMode`
    ForceLight/ForceDark, macOS `NSApp setAppearance`, GTK color-scheme).
  - `/org.openoffice.Office.UI/ColorScheme/CurrentColorScheme` (`COLOR_SCHEME_LIBREOFFICE_AUTOMATIC|LIGHT|DARK`
    hoặc tên chủ đề riêng; mặc định AUTOMATIC).
- Công cụ ▸ Tùy chọn ▸ HST Office ▸ Diện mạo (trang lõi `cui/source/options/appearance.cxx`, `SchemeChangeHdl`) ghi cả
  hai giá trị. Nút **Giao diện** ở thẻ Xem là `.uno:ChangeTheme` (`sfx2/source/appl/appserv.cxx`), cũng ghi cả hai
  (Sáng ⇄ Tối).
- Trang **HST Office ▸ Giao diện** của extension (`appearance_options.py`) chỉ chọn kiểu biểu tượng, không liên quan.
- Đường cập nhật: MSI, .deb, .dmg chỉ thay thư mục cài; hồ sơ người dùng (`registrymodifications.xcu`) giữ nguyên.
  Vì vậy "di trú một lần" phải sống trong hồ sơ: một cờ trong cấu hình.

## Thiết kế

`patches/libreoffice/hst-light-appearance-default.patch` (cuối series):

1. Mặc định mới cho hồ sơ mới: `ApplicationAppearance` = 1, `CurrentColorScheme` = `COLOR_SCHEME_LIBREOFFICE_LIGHT`
   (đúng hai giá trị trang Diện mạo ghi khi chọn Sáng).
2. Cờ mới `/org.openoffice.Office.Common/Appearance/HstLightAppearanceApplied` (boolean, mặc định false).
3. `Desktop::Main` gọi `applyLightAppearanceOnce()` trước splash và trước mọi cửa sổ: cờ false thì ghi Sáng (hai giá
   trị) và cờ true trong cùng một commit; cờ true thì không làm gì. Cài mới cũng đi qua bước này (ghi đúng giá trị
   mặc định, vô hại). Lỗi cấu hình (giá trị bị khoá bởi quản trị) chỉ ghi cảnh báo, không chặn khởi động.

4. Sửa lỗi có sẵn từ 1.0.4 (`sfx2/source/appl/appserv.cxx`): nút **Giao diện** ở thẻ Xem không làm gì ở lần bấm
   đầu tiên sau mỗi lần mở (tên chủ đề chỉ được lưu đệm khi bật "application theming"; tên rỗng bị coi là chủ đề
   riêng). Đo trên HST5 bản 1.0.4: lần 1 không đổi, lần 2 Tối, lần 3 Sáng. Nay dùng tên bảng màu hiện tại khi tên
   rỗng, nên một lần bấm là đổi. Cần cho đường "chọn lại Tối" mà F1 hướng dẫn.

Kết quả: cài mới Sáng; cập nhật từ Tự động, Tối, Sáng hay chủ đề riêng đều thành Sáng một lần; từ lần mở thứ hai cờ đã
true nên lựa chọn Tối/Tự động người dùng đặt sau đó được giữ, kể cả qua các bản cập nhật sau. Người dùng đổi lại bất cứ
lúc nào bằng nút Giao diện (thẻ Xem) hoặc trang Diện mạo.

Lựa chọn đã cân nhắc: làm bằng job Python của extension lúc khởi động (bị loé giao diện tối rồi mới đổi, phải tự gọi
`.uno:ChangeTheme`); dựa vào "chưa có giá trị trong hồ sơ" (không cần nữa vì chủ dự án đặt lại cho mọi người).

## Kiểm thử

- `tests/unit/test_light_appearance_default.py` (9 test): đỏ khi chưa có patch (8 lỗi, 1 hỏng), xanh khi có. Hai test
  chặn "không patch nào sau được sửa app.cxx" (`test_crash_handler_bounded_flush.py`,
  `test_crash_recovery_ui_watchdog.py`) được cho phép riêng patch này (hunk ở đầu `Desktop::Main`, xa trình xử lý sự cố).
- `tests/runtime/check-light-appearance-default.py` (Windows: python của bộ cài; Linux: instdir): hồ sơ mới; cập nhật
  từ Tự động chưa đổi, Tự động đã chọn, Tối, Sáng; lần mở hai vẫn Sáng; chọn Tối bằng trang Tùy chọn hoặc nút thẻ Xem
  rồi mở lại vẫn Tối. Đỏ trên HST3 với 1.0.2 (`UnknownPropertyException: HstLightAppearanceApplied`).
- Xanh trên bản build `d30ead81`: Linux (.deb q261202-125053-6f37, headless) 29/29; Windows HST3 (MSI
  q261202-125056-a8c2) 29/29 ở hai lần chạy, một lần chạy trước đó có 1 FAIL chưa rõ nguyên nhân (log bị lần chạy sau ghi
  đè). Cập nhật thật trên HST3: hồ sơ tạo bằng 1.0.2 (Tự động chưa đổi, Tự động đã chọn, Tối, Sáng), cài MSI đè lên,
  lần mở đầu và lần mở hai đều Sáng, cờ ghi vào `registrymodifications.xcu`.

## Tài liệu

- F1 `giao-dien.html#sang-toi`: mặc định Sáng, 1.0.5 đặt lại một lần, cách chọn lại Tối.
- `docs/releases/v1.0.5-appearance-notes-draft.md`: đoạn ghi chú phát hành (gộp vào `v1.0.5.md`).
- `docs/BACKLOG.md` mục v1.0.5. README không đổi (không nhắc chế độ giao diện).
