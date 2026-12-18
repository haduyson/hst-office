# 1.0.6: tự sửa (i), Enter sau Ctrl+Z), "Trang mới" trong Draw, Option+Shift+F10, thanh tiêu đề macOS

Ngày 05/12/2026 (Asia/Saigon). Nhánh `feat/106-autocorrect-draw-mac` (từ origin/main @8a23b05a), đã đẩy lên origin. Không gộp main/rc, không đổi VERSION, không đụng web/tag, không gửi build-queue (VM103 đã bị xóa, điều phối cấm build Linux trên DevServer). Worktree `/home/wt/106-autocorrect-draw` đã xóa (cả sau lượt bổ sung).

**Bổ sung theo quyết định của chủ dự án (05/12 tối):** (1) "i." cũng giữ chữ thường (81eec340, sửa trong `hst-autocorrect-roman-list-lower-case.patch`, chưa phát hành); (2) ghi fn+Option+Shift+F10 vào trợ giúp và danh sách phím tắt (efdff706); (3) cách sửa nhãn "Trang mới" qua CommandInfoProvider được chấp nhận; mục 17 vào 1.0.6 nhưng điều phối giao sau khi nhánh toàn màn hình macOS xong.

## Bảng kết quả

| Mục | Kết quả | Commit / patch | Kiểm đã làm | Chưa làm |
|---|---|---|---|---|
| 9. "i) abc" / "i. abc" ra i), ii) / i., ii. chữ thường | Đã sửa | c9434608 + 81eec340, `hst-autocorrect-roman-list-lower-case.patch` | Python 4/4; áp series fuzz 0 | C++ **chưa build, chờ rc**; CppUnit viết sẵn (đích `CppunitTest_sw_core_doc`) |
| 10. "Trang chiếu mới" sót trong Draw | Đã sửa (4 chỗ), Slides giữ nguyên | 7f820d74, `hst-slides-insert-page-label.patch` + `l10n/vi-overrides.jsonl` | Python 12/12; check-access-keys --strict 0 lỗi; fuzz 0 | C++ **chưa build, chờ rc**; chưa xem giao diện thật (không có bản build) |
| 16a. Enter ở dòng trống sau Ctrl+Z tạo lại danh sách | Đã sửa | a3cd1c0f, `hst-autocorrect-no-list-from-empty-enter.patch` | Python 3/3; fuzz 0 | C++ **chưa build, chờ rc**; CppUnit viết sẵn |
| 16b. Option+Shift+F10 trên macOS | Kiểm bằng cấu hình và mã: đường phím đúng. **Chưa thử trên Mac thật, không coi là đạt**. Đã ghi fn+Option+Shift+F10 vào trợ giúp | efdff706 (trợ giúp, tài liệu) | Accelerators sau series (macosx); đọc vcl/osx | Thử trên Mac thật (cách ở dưới) |
| 17. macOS thanh tiêu đề tràn nội dung | Chỉ điều tra và nêu thiết kế, **chưa sửa**; vào 1.0.6, điều phối giao sau | không | Đọc mã sau series | Chờ nhánh toàn màn hình macOS xong |

Đích CppUnit cần chạy khi build rc: `CppunitTest_sw_core_doc` (testHstAutoRomanListKeepsLowerCaseLabel, testHstOneLetterLabelReplacedWhileListsAreNotMade, testHstAutoLetterListKinds, testHstAutoListNotRemadeByEnterInEmptyParagraph, testHstAutoListNotMadeOfTextTypedWhileOff) và `CppunitTest_sd_uiimpress` (testHstInsertPageLabelPerApp).

## 9. "i) abc" và "i. abc" giữ chữ thường

Nguyên nhân: ngôn ngữ văn bản mặc định là Anh (Mỹ). Khi gõ dấu cách sau "i)", bảng thay thế của tự sửa bỏ ")" rồi tra từ "i" và đổi thành "I" (en-US DocumentList có `i → I`). Lúc Enter, nhãn đã là "I)" nên danh sách thành La Mã hoa. Chức năng viết hoa đầu câu không dính vào: LibreOffice đã bỏ qua từ ≤ 2 ký tự đứng trước ")".

Sửa trong `SwAutoCorrDoc::ChgAutoCorrWord` (`sw/source/core/edit/acorrect.cxx`): khi đang bật tự tạo danh sách (AutoFormat by input + `bSetNumRule`), đoạn chưa ở trong danh sách, và từ cần thay là đúng một chữ cái Latin làm nhãn "x)", "(x)" hoặc "x." ở đầu đoạn (sau nó chỉ có khoảng trắng vừa gõ, hoặc chưa có gì: với "x." bảng tra ngay lúc gõ dấu chấm), thì không thay. "x." chỉ được giữ khi đứng ngay đầu đoạn, nên "i." giữa câu tiếng Anh ("we saw i.") vẫn thành "I.". Kết quả: i), ii), iii); (i), (ii); i., ii., iii. Gõ "I) " vẫn ra I), II). Khi tắt tự tạo danh sách (mặc định), "i) abc" và "i. abc" vẫn thành "I) abc", "I. abc" như trước. "i.e." ở đầu đoạn khi đang bật tự tạo danh sách: lúc gõ dấu chấm đầu không thay "i" (đằng nào "i.e." cũng viết thường); bảng vẫn xét cả "i.e." khi gõ xong. Không đổi mặc định AutoCorrect.

Test:
- CppUnit `testHstAutoRomanListKeepsLowerCaseLabel`: kiểm trước rằng bảng thay thế có hiệu lực trong môi trường test ("so i do" ra "So I do"), rồi gõ "i) abc", Enter, "def", Enter ra i), ii), iii); kết thúc danh sách, gõ "i. abc", Enter, "def", Enter ra i., ii., iii.; rồi "we saw i. it" vẫn có "saw I.".
- `testHstAutoLetterListKinds`: ca "i)" bỏ so sánh không phân biệt hoa thường, thêm "(i)" và "i.".
- `testHstOneLetterLabelReplacedWhileListsAreNotMade`: khi tắt, vẫn "I) abc" và "I. abc".
- Python `tests/unit/test_autocorrect_roman_list_lower_case.py`.

Lượt đầu chưa làm "i."; đã bổ sung theo quyết định của chủ dự án (81eec340). Sửa thẳng vào patch mới của nhánh (chưa phát hành) thay vì thêm patch, vì cùng một hàm và cùng bộ test; patch 16a phía sau vẫn áp fuzz 0.

## 16a. Enter ở dòng trống không tạo lại danh sách

Nguyên nhân: `SwEditShell::AutoFormatBySplitNode` (`sw/source/core/edit/autofmt.cxx`). Khi Enter ở đoạn rỗng, lõi định dạng lại đoạn phía trên. Nhánh này có để phục vụ nhận dạng tiêu đề. Nhưng nó cũng tạo danh sách từ "1. abc" phía trên, nên cả hai tình huống tester báo đều xảy ra: Ctrl+Z rồi Enter, và dòng "1. abc" gõ lúc công tắc còn tắt.

Sửa: trong nhánh "đoạn phía trên", chỉ tắt `bSetNumRule` trong bản sao cờ; các định dạng khác của đoạn giữ nguyên. Danh sách vẫn được tạo bằng Enter kết thúc đoạn vừa gõ, giống Word.

Test:
- CppUnit `testHstAutoListNotRemadeByEnterInEmptyParagraph`: với "1. abc", "a) abc" và "- abc", tạo danh sách, Ctrl+Z, rồi Enter hai lần. Đoạn giữ đúng chữ đã trả lại, không có danh sách, không có nút Tự sửa, hai đoạn rỗng không có danh sách. Sau đó gõ lại thì vẫn tạo được danh sách và nút.
- `testHstAutoListNotMadeOfTextTypedWhileOff`.
- Python `test_autocorrect_no_list_from_empty_enter.py`.

## 10. "Trang mới" trong HST Draw, Slides giữ "Trang chiếu mới"

- `l10n/vi-overrides.jsonl`: nhãn chung `.uno:InsertPage` đổi "Trang chiếu mới" → "Trang mới" (sửa đúng dòng cũ, ghi lý do). Bốn chỗ của Draw đều đọc nhãn lệnh này: menu Trang (menubar.xml), menu chuột phải ngăn trang/thẻ trang (page.xml, pagepane.xml, pagepanenosel.xml, pagetab.xml), Tìm tính năng (gợi ý `draw` và kết quả) và tooltip hàng lệnh nhanh (`HstRibbonCompact::Fill` → `ToolBox::InsertItem` → nhãn lệnh).
- Giữ Slides: tôi **không** theo cách thêm `app_titles` mà báo cáo 04/12 gợi ý. Cách đó chỉ sửa tooltip ribbon, phải sửa thêm mã hàng lệnh nhanh và Tìm tính năng, lại vướng bảng `HstRibbonTooltipTable.hrc` của patch đã phát hành (test bắt dữ liệu khớp patch). Thay vào đó, `hst-slides-insert-page-label.patch` sửa một chỗ chung: `vcl::CommandInfoProvider::GetCommandProperties`. Với `.uno:InsertPage` trong module `com.sun.star.presentation.PresentationDocument`, Name/Label lấy nhãn của `.uno:InsertSlide` của chính Slides ("~Trang chiếu mới", bỏ ký tự phím tắt). Lệnh, các thuộc tính khác và phím Ctrl+M giữ của InsertPage. Mọi nơi đọc nhãn lệnh trong Slides (tooltip ribbon "Trang chiếu mới (Ctrl+M)", hàng lệnh nhanh, Tìm tính năng, hộp Tùy biến, thanh công cụ cổ điển) vì thế hiện y như 1.0.5. Nút ribbon Slides vẫn dùng nhãn .ui riêng. Không cần chuỗi dịch mới.
- Test: CppUnit `sd_uiimpress` `testHstInsertPageLabelPerApp` (nhãn, nhãn popup, tooltip trong tài liệu Impress và Draw; lệnh không thành alias); Python `test_slides_insert_page_label.py`; cập nhật `test_draw_new_page_label_patch.py` (nhãn chung giờ là "Trang mới").
- `check-access-keys.py --strict`: 0 lỗi. `check-source-lock`, `check-branding`: OK.
- Chưa kiểm giao diện thật trên Xvfb, vì không có bản build nào chứa thay đổi (VM103 đã xóa, cấm build trên DevServer). Khi có build rc, cần xem: Draw → menu Trang, chuột phải ngăn trang và thẻ trang, Alt+Q (ô trống và gõ "trang mới"), Ctrl+F1 tab Trang. Slides → tooltip "Trang chiếu mới (Ctrl+M)" ở tab Trang đầu và tab Chèn, hàng lệnh nhanh Ctrl+F1, Alt+Q "trang chiếu".

## 16b. Option+Shift+F10 trên macOS: kiểm bằng cấu hình/mã

Kết luận: theo cấu hình và mã, phím đi đúng đường. Nhưng **chưa thử trên Mac thật**, nên chưa coi là đạt.

- Cấu hình: `Accelerators.xcu` sau toàn bộ series, đọc bằng `scripts/ribbon/accelerators_model.py` với platform `macosx`. TextDocument và GlobalDocument có `F10_SHIFT_MOD2 → .uno:HstAutoCorrectOptionsMenu`, không có `install:module` nên áp cho mọi nền tảng. Không có ràng buộc Global hay extension nào trùng. Kết quả giống hệt `unxwnt`.
- Mã vcl/osx: `ImplGetModifierMask` đổi Option thành `KEY_MOD2` và Shift thành `KEY_SHIFT`. F10 đi qua `interpretKeyEvents` → `doCommandBySelector`/`noop:` → `sendSingleCharacter`: ký tự `NSF10FunctionKey` (0xF70D) được bảng `aFunctionKeyCodeMap` đổi thành `KEY_F10`, kèm modifier của sự kiện. Lệnh không có trong menu nên menubar macOS không chặn. `winproc.cxx` chỉ đổi Shift+F10 thành menu ngữ cảnh khi **không** có Mod1/Mod2. Tooltip của nút lấy tên phím bằng `GetCommandShortcut`, trên macOS sẽ hiện ký hiệu ⌥⇧F10.
- Rủi ro thật trên Mac:
  - Bàn phím Apple mặc định dùng F10 làm phím tắt tiếng. Người dùng phải bấm **fn+Option+Shift+F10**, hoặc bật "Use F1, F2, etc. keys as standard function keys". Không có fn thì ứng dụng không nhận F10. Đã ghi (efdff706): trợ giúp offline `extensions/hst-vietnamese-tools/help/phim-tat.html` thêm dòng vào bảng "Các phím khác trên macOS"; `docs/SHORTCUTS-MSOFFICE.md` ghi "MacBook: fn+Option+Shift+F10"; `test_autocorrect_options_keyboard.py` kiểm cả hai. Trang hướng dẫn trên web không đụng (đồng bộ khi phát hành).
  - Bộ gõ tiếng Việt (Telex/VNI của macOS, EVKey) có thể giữ tổ hợp Option. Cần thử khi đang bật bộ gõ.
- Cách kiểm trên Mac thật (phiên Mac/trolyhds), khoảng 2 phút: mở HST Writer, bật Xem lại ▸ Tự sửa ▸ "Danh sách dấu đầu dòng và đánh số tự động", gõ "1. abc" Enter. Rồi bấm fn+Option+Shift+F10: menu nút phải mở với "Hoàn tác đánh số tự động" được chọn sẵn, Enter hoàn tác, Esc đóng. Thử lại với bộ gõ tiếng Việt bật, và rê chuột lên nút xem tooltip có "⌥⇧F10".
- Cách kiểm trên runner GitHub macOS (chưa chạy, cần chủ dự án đồng ý): thêm vào `scripts/macos/*-probe` một bước gửi phím bằng CGEvent (keycode 109 = F10, cờ Option|Shift) qua helper Swift như `tab-probe-sampler.swift`, hoặc `osascript … key code 109 using {option down, shift down}` nếu runner cho quyền Accessibility. Sau đó đọc qua UNO trạng thái đoạn ("1. abc" trở về chữ) sau khi gửi Enter. Lưu ý: runner chạy bàn phím ảo, không có lớp fn/phím đa phương tiện. Vậy runner chỉ chứng minh đường vcl, còn câu hỏi fn phải kiểm trên máy thật.

## 17. macOS thanh tiêu đề tràn nội dung: chỉ điều tra, nêu thiết kế

Không sửa. Lý do:
- Việc này đụng đúng vùng mà tác tử khác đang sửa cho lỗi "+"/toàn màn hình (`plans/reports/debugger-261205-2030-macos-fullscreen-newtab-hang.md`, `hst-macos-tab-windows.patch`): style mask của NSWindow, `doShowFullScreen`, nhóm thẻ native (`setTabbingIdentifier`, thanh thẻ nằm trong vùng tiêu đề), và cách tính hình học content/frame.
- Không có Mac để build và thử. Kế hoạch 1.0.5 cũng đã để lại vì lý do này.

Hiện trạng (cây sau series): `include/vcl/hst/titlebar.hxx` có `hst::titlebar::SetOwnTitleBar` (Start Center gọi ở `hststartcenterwindow.cxx:499`). `SalFrame::HstSetOwnTitleBar` mặc định trả false; chỉ Windows cài đặt (`vcl/win/window/hst-own-titlebar.cxx`). Trên macOS, Start Center vì thế giữ thanh tiêu đề hệ thống.

Thiết kế đề xuất (`hst-macos-fullsize-titlebar.patch`, làm sau khi bản sửa toàn màn hình đã gộp):
1. `AquaSalFrame::HstSetOwnTitleBar(bool)` (salframe.cxx/.h): bật thì thêm `NSWindowStyleMaskFullSizeContentView`, đặt `titlebarAppearsTransparent = YES`, `titleVisibility = NSWindowTitleHidden`, giữ đèn giao thông. Trả false khi đang toàn màn hình, khi là cửa sổ thẻ (`mbTabGroupMember`, thanh thẻ native cần vùng tiêu đề) và với frame không có tiêu đề. Tắt thì gỡ mọi thứ trên.
2. Hình học: với FullSizeContentView, `contentRectForFrameRect` trùng frame. Các chỗ tính `maGeometry` (`salframe.cxx` khoảng :843–917, :2009–2062, :2247) phải dùng chiều cao tiêu đề thật (`frame.height − contentLayoutRect.height`) cho phần decoration, để `GetWorkArea`, lưu/khôi phục vị trí cửa sổ (PersistentWindowState) và popup không lệch 28 px.
3. Kéo cửa sổ: `SalFrameView` trả `mouseDownCanMoveWindow = NO`. Vùng `Caption` của `aHitTest` gọi `[window performWindowDragWithEvent:]` trong `mouseDown`. Nhấp đúp làm theo `AppleActionOnDoubleClick` (Maximize/Minimize).
4. `OwnTitleBar.nButtonsWidth` trên macOS là phần chừa bên trái cho đèn giao thông (lấy từ `standardWindowButton:NSWindowZoomButton` frame.maxX + lề). Start Center dời nội dung hàng tiêu đề sang phải chừng đó thay vì vẽ nút riêng.
5. Toàn màn hình: trong `windowWillEnterFullScreen` gỡ FullSizeContentView, trong `windowDidExitFullScreen` gắn lại. Không bọc bằng Disable/EnableScreenUpdates (khớp hướng của báo cáo lỗi "+").
6. Thử: probe macOS (`macos-start-center-probe`) chụp Start Center sáng/tối, kéo cửa sổ bằng hàng tiêu đề, nhấp đúp, vào/ra toàn màn hình, mở tài liệu từ Start Center (frame chuyển sang tài liệu phải trả lại thanh tiêu đề hệ thống), VoiceOver đọc được đèn giao thông.

## Kiểm tra chung

- Cây tạm dựng từ tarball 26.8.3.1 (`libreoffice`, `-translations`, `-help`, `-dictionaries`; chỉ các tệp mà series đụng tới, cộng `acorrect.cxx` và `sd/qa/unit/uiimpress.cxx` lấy từ tarball) trong scratchpad, không dùng `/data/hst-upstream/libreoffice-26.8.3.1`. Toàn bộ series, kể cả 3 patch mới ở cuối, áp sạch với `--fuzz=0` (kiểm lại trên cây tạm mới sau lượt bổ sung "i.").
- C++: soát lỗi biên dịch bằng cách đọc header. Đã kiểm: `SwEditShell::GetAutoFormatFlags` (static, editsh.hxx), `SvxSwAutoFormatFlags` (thêm `editeng/swafopt.hxx`), `rtl::isAsciiAlpha` (`rtl/character.hxx`), `vcl::CommandInfoProvider::{GetCommandProperties, GetLabelForCommand, GetPopupLabelForCommand, GetTooltipForCommand, GetRealCommandForCommand, GetModuleIdentifier}` (VCL_DLLPUBLIC), `UnoApiTest::dispose`, `createSdDrawDoc()`, các include `frame/XModel|XController|XFrame` trong test sd. **Chưa biên dịch, chờ build rc.**
- Python `tests/unit` toàn bộ: 3615 test OK (21 skip), 0 lỗi. Sau lượt bổ sung: 3615 test, 1 lỗi `test_version_capture` (rmdir thư mục tạm "Directory not empty" lúc máy quá tải, không liên quan); chạy riêng 3 lần đều OK.

## Câu hỏi còn mở

Câu 1–4 của lượt đầu đã được chủ dự án trả lời (xem đầu báo cáo). Còn lại:
1. Có cho chạy probe Option+Shift+F10 trên runner GitHub macOS không, hay chỉ kiểm trên Mac thật?
2. Ca "i.e." ở đầu đoạn khi đang bật tự tạo danh sách: bảng thay "i" không chạy ở dấu chấm đầu tiên. Chưa thấy hại (vẫn viết thường), nhưng chưa thử trên bản build.

Status: DONE_WITH_CONCERNS
