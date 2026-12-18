# macOS: treo khi mở thêm tab ở toàn màn hình, cửa sổ nhảy khi chuyển tab

Ngày 23/11/2026 (Asia/Saigon). Báo lỗi của chủ dự án lúc 14:25, trên Mac arm64 macOS 14.6.1, bản 1.0.4-rc.1 (25d74d35, run 45105332888).

## Tóm tắt

- **Lỗi 1, toàn màn hình, bấm "+" trên thanh tab HST:** tab mới vẫn được tạo, nhưng sau đó mọi cú bấm chuột đều mất (thanh tab, ribbon, menu bar tự ẩn), kể cả bấm sang tab khác. Bàn phím vẫn vào tab mới. Vòng sự kiện vẫn rảnh, đúng như sample của chủ dự án (98 % chờ sự kiện). Nguyên nhân nằm trong `AquaSalFrame::Hide` (hst-macos-tab-windows.patch). Lỗi có từ 1.0.3, không phải hồi quy của 1.0.4.
- **Lỗi 2, cửa sổ thường:** mỗi tab mới, hoặc mỗi lần chuyển tab, cửa sổ nhảy xuống phải 28 px, đến mép màn hình thì bật về góc trên. Nguyên nhân là phép dời #96568 của upstream trong `SystemWindow::SetWindowState`, được gọi qua `DocumentTabGroup::copyGeometry`. Lỗi có từ 1.0.3 và áp cho mọi nền tảng, trừ cửa sổ đang phóng to.
- **Quyết định cho 1.0.4 (S0 và chủ dự án đã duyệt):** chỉ sửa lỗi 2, bằng nhánh `fix/mac-tab-geometry-1.0.4` @ 44890a35. Lỗi 1 giữ nguyên như 1.0.3, phát hành kèm chỉ dẫn tạm tránh, và làm tiếp ở 1.0.5. Nhánh `fix/mac-fullscreen-new-tab` @ 354b9fb2 giữ lại làm bằng chứng, không merge.

## Lỗi 1: nguyên nhân (đã chứng minh)

Khi đang ở toàn màn hình, tab mới vào nhóm tab native của cửa sổ toàn màn hình (`joinNativeFullScreenTabs`, `addTabbedWindow`). Khoảng 1 s sau, DocumentTabGroup cất tab cũ đi. Ở bước này `Hide` dùng `isVisible` để xem tab cũ có còn là tab được chọn hay không. Bản ghi NSWindow mỗi 100 ms trong tiến trình (probe run 45140586739 trên 1.0.3, rc.1 giống hệt) cho thấy tab mới đã được chọn, nhưng tab cũ vẫn trả lời `isVisible=YES`. Code vì thế `removeWindow` tab cũ, vốn là cửa sổ sở hữu Space toàn màn hình, rồi `orderOut`. Tab mới bị bỏ lại: nó là key window nhưng `isOnActiveSpace=NO`. Phím vẫn tới nó, còn chuột rơi vào Space trống.

```
4.3 s  key 105 | 68:VFS t[68,105] | 105:VFSK t[68,105]     (nhóm 2 tab, 105 đã được chọn)
5.2 s  key 105 | 68:hS  t[]       | 105:VFoK t[]          (68 bị rút khỏi nhóm, 105 ngoài Space)
```
Ký hiệu: V/h = hiện/ẩn, F = toàn màn hình, S/o = trong/ngoài Space đang hoạt động, K = key window, t = nhóm tab native.

Các giả thuyết đã loại trừ, mỗi cái đều có probe đối chứng:
- `mac_full_screen_dialogs` (mới ở 1.0.4): gỡ listener trong tiến trình vẫn bị, và nó chỉ nhận child window có titlebar.
- Mẹo trong ngày (dialog async): tắt ShowTipOfTheDay vẫn bị; `NSApp modalWindow` = nil; mọi frame đều enabled.
- Banner, vẽ lại, Skia: AX trả lời trong 0,1 s; phím vẫn vào tài liệu; các patch banner không đổi từ 1.0.3.
- cf998cf7 (Start Center) và các thay đổi tab của 1.0.4: 1.0.3 cho kết quả giống hệt trong mọi probe.
- Deadlock SolarMutex: không có trong sample; các callback trên luồng chính vẫn chạy.

## Vì sao bản sửa v1/v2 cho lỗi 1 không đạt

- **v1 (3c98b583):** `Hide` hỏi `tabGroup.selectedWindow` thay vì `isVisible`, nên tab cũ ở lại trong nhóm. Probe run 45148990231 xác nhận các tab đều nằm trên Space hoạt động. Nhưng thanh tab native của macOS hiện ra phía trên thanh tab HST: nội dung cao 740 thay vì 768, ribbon vẽ thiếu một dải. Sau khi thoát toàn màn hình, cửa sổ còn 3 tab native cạnh thanh tab HST. Ở 1.0.3 thanh này cũng hiện khoảng 1 s, rồi biến mất chỉ vì chính lỗi removeWindow làm nhóm rã.
- **v2 (354b9fb2):** thêm `toggleTabBar` ngay lúc join và ở vòng runloop sau, và tách nhóm trong `windowDidExitFullScreen`. Probe run 45157620399: thanh native vẫn hiện (BAR, 740). AppKit có vẻ ép thanh này hiện khi nhóm có từ 2 cửa sổ; toggle chỉ có tác dụng với nhóm 1 cửa sổ. Cmd+W ở toàn màn hình để các cửa sổ còn lại ngoài Space hoạt động, và thoát toàn màn hình qua AX thất bại. Nhìn bằng mắt thì tệ hơn 1.0.3.
- **Kết luận:** muốn giữ nhiều cửa sổ chung một Space toàn màn hình thì phải chấp nhận nhóm tab native, mà thanh tab native của nhóm này không tắt được bằng API công khai.

## Hai hướng cho 1.0.5

(a) **Giữ nhóm native, ẩn view thanh tab.**
- Lấy cách chọn tab của v1. Ở mọi điểm Show, Hide, join và thoát toàn màn hình, dùng một hàm đối chiếu duy nhất, giữ đúng bất biến "tab native được chọn = tab vcl đang hiện (mbShown)".
- Tìm view `NSTabBar` (trong `titlebarAccessoryViewControllers` hoặc dưới `contentView.superview`) rồi đặt `hidden = YES`. Sau đó gọi `UpdateFrameGeometry()` và gửi `SalEvent::Resize`, vì frame cửa sổ không đổi nên vcl không biết vùng nội dung đã đổi.
- Kèm theo: chặn `ToTop` với tab đã cất; vòng chọn key window trong Hide dùng `mbShown`; tách nhóm sau `windowDidExitFullScreen` một vòng runloop, giữ tab có `mbShown`, và dọn `mbNativeFullScreen`/`maNativeFullScreenRestoreRect` của các tab đã tham gia nhóm.
- Rủi ro: lớp `NSTabBar` là chi tiết nội bộ của AppKit.

(b) **Ở toàn màn hình, bỏ nhóm native.** Mỗi tab là một cửa sổ toàn màn hình riêng, mỗi lần đổi tab sẽ có hiệu ứng chuyển Space (khoảng 0,5 s). Tab cũ không được `close` khi nó đang sở hữu Space (tdf#161623). Cách này đơn giản và chỉ dùng API công khai, nhưng xấu hơn về trải nghiệm.

Hướng nào cũng cần 1-2 vòng build macOS, và probe kiểm phải gồm: "+" ba lần, chuyển về tab gốc, Cmd+W tab đang hiện và tab gốc, thoát rồi vào lại toàn màn hình, mở tệp qua sheet, và khởi động lại ở chế độ cửa sổ (xem thanh tab native có bị bật vĩnh viễn trong defaults không).

## Chỉ dẫn tạm tránh cho người dùng 1.0.4 (macOS)

- Trước khi bấm "+" hay mở thêm tài liệu, thoát toàn màn hình: nút xanh, hoặc Ctrl+⌘+F. Ở chế độ cửa sổ thường (kể cả khi phóng to) thì không bị.
- Nếu đã kẹt, đừng dùng chuột. Bàn phím vẫn vào tab mới: probe ghi được chữ gõ vào tài liệu ngay lúc chuột không ăn. Nên thử theo thứ tự: Ctrl+⌘+F để thoát toàn màn hình; nếu chưa được thì ⌘S để lưu rồi ⌘Q để thoát. Chưa probe riêng xem phím tắt toàn màn hình hay ⌘Q có gỡ được tình trạng kẹt không; điều đã chứng minh chỉ là phím vẫn tới cửa sổ key. Force Quit chỉ là cách cuối, và khi đó HST vẫn giữ bản khôi phục tự động.

## Lỗi 2: bản sửa và kiểm chứng

- `vcl/source/window/syswin.cxx`: hook xuất khẩu `hst_vcl_set_window_state_in_place`, tức `SetWindowState` không có phép dời #96568. `framework documenttabgroup.cxx copyGeometry` dùng hook này. Tách tab ra cửa sổ riêng vẫn giữ kiểu xếp bậc.
- Patch: `patches/libreoffice/hst-document-tab-geometry-in-place.patch` (cuối series), nhánh `fix/mac-tab-geometry-1.0.4` @ 44890a35.
- macOS (sampler 50 Hz, probe run 45148990231 và 45157620399): tab Writer mới luôn ở 102,65, còn 1.0.3 là 102,65 → 130,93 → 158,121. Chuyển tab 2 vòng × 4 tab, frame không đổi.
- Linux: `CppunitTest_vcl_hst_window_state_in_place` PASS (q261123-162011-2f1d); `CppunitTest_framework_hstdocumenttabmodal` và `CppunitTest_framework_hst_documenttabcoat` PASS (q261123-155223-26c7). Nhánh geometry @ 44890a35: q261123-174421-4bd9 PASS cả 3 test (window_state_in_place, hstdocumenttabmodal, hst_documenttabcoat).
- Ghi nhận, không sửa: tab Sheets mở ra ở trạng thái phóng to theo cấu hình cửa sổ của module Calc, rồi khi chuyển tab thì trạng thái này lan sang các tab khác. Hành vi này có từ trước.

## Dòng thời gian và bằng chứng

| Giờ | Probe / sự kiện | Kết quả |
|---|---|---|
| 15:29 | 45131504238, cửa sổ thường, ⌘N | 1.0.3 và rc.1 như nhau, 3-5 s mỗi tab |
| 15:05-15:06 | 2 sample của chủ dự án | luồng chính rảnh, đang ở toàn màn hình |
| 15:25 | 45139022243, 5 tổ hợp | toàn màn hình: bấm tab sau "+" không chuyển được; cửa sổ thường thì được |
| 15:27 | 45139252925, sampler | tab mới bị dời 28 px mỗi lần |
| 15:40 | 45140586739, bản ghi 100 ms | tab cũ isVisible=YES dù không được chọn → removeWindow → tab mới ngoài Space |
| 16:50 | 45148990231, bản v1 | lỗi 2 đã sửa; lỗi 1 không còn kẹt Space nhưng hiện thanh tab native |
| 17:40 | 45157620399, bản v2 | thanh tab native vẫn hiện; v2 không đạt |

Script probe nằm trên nhánh `probe/mac-new-tab-hang`, gồm `scripts/macos/fs-new-tab-probe.{sh,py}`, `fs-new-tab-inproc.py` và workflow `macos-tab-probe.yml` dispatch bằng `--ref`. Nên đưa vào main làm cổng phát hành khi làm hướng (a) hoặc (b). Nhánh probe vẫn giữ cho tới khi 1.0.5 dùng xong.

## Phòng tái diễn

- Ma trận GUI macOS phải luôn có chế độ toàn màn hình kèm nhiều tab.
- Không dùng `NSWindow isVisible` để biết một tab có đang hiện hay không; dùng `mbShown` của vcl và `tabGroup.selectedWindow`.
- Điểm hiệu năng phụ trong sample (không phải nguyên nhân): banner giải mã PNG trên luồng chính; `ImplImageTree::loadImage` gọi `macxp_resolveAlias` mỗi lần vẽ nút menu.

## Câu hỏi còn mở

- Chưa probe xem Ctrl+⌘+F hoặc ⌘Q có gỡ được tình trạng kẹt không.
- Footprint 601 MB, đỉnh 808 MB trong sample đầu chưa được xét.
- Hướng (a) phụ thuộc vào việc tìm được view `NSTabBar`; cần thử trên runner trước khi chọn.
