# macOS: toàn màn hình + nhiều thẻ làm app "treo" (1.0.4/1.0.5, macOS 27.2.1)

Ngày 05/12/2026, Asia/Saigon. Chỉ phân tích dữ liệu và mã, chưa chạy workflow nào.

## Kết luận đã chỉnh sau dữ liệu 1.0.5 (20:35)

- **Chắc chắn:**
  - Lỗi nằm ở cửa sổ thẻ của HST trên macOS. Patch `hst-macos-tab-windows.patch` (có từ 1.0.3) dùng nhóm tab NSWindow native cho các thẻ. Không phải lỗi gốc của LibreOffice.
  - App không treo theo nghĩa CPU hay deadlock. Sample 1.0.5 cho thấy luồng chính rảnh 6473/6474 mẫu, CPU 0 %.
  - Giả thuyết tắt cập nhật màn hình bị loại hẳn: sample 1.0.5 không có hàng đợi đó.
  - 1.0.5 không sửa gì ở phần này.
- **Phát hiện mới:**
  - Chỉ cần ≥2 thẻ trong cửa sổ rồi bấm vào toàn màn hình là kẹt; không cần bấm "+" lúc đang toàn màn hình.
  - `v105/windows.txt` có hai cửa sổ thẻ, 22376 (1152×656) và 22377 (1152×690). Cả hai vẫn ở khung cửa sổ thường và `onscreen false`. Không có cửa sổ 1440×900 nào. Nghĩa là AppKit không hoàn tất việc đưa cửa sổ vào Space toàn màn hình: người dùng đứng trên một Space không có cửa sổ nào của app.
  - Kịch bản này trên macOS 15 thì đạt. Probe ngày 23/11 (run 45140586739, job 137577300275) mở Writer và Sheets, tức "frames 2->3" trước dấu "+", rồi vào toàn màn hình bằng AX, và "+" lần 1 vẫn chọn được thẻ.
  - **Vậy đây là tương tác phụ thuộc phiên bản macOS** (27.2.1) giữa AppKit và cách HST làm thẻ.
- **Nghi phạm chính mới, H5 (chưa chứng minh, khoảng 60 %):**
  - Mọi cửa sổ thẻ đều được đặt `setTabbingIdentifier:@"org.hasontech.hstoffice.document.<nhóm>"` (`salframe.cxx:413` và `:427` trong `SetTabGroupId`), dù đang ở cửa sổ thường.
  - Thẻ bị cất thì `orderOut` chứ không `close` (`:667`, `:672`; `close` gốc ở `:681`). Ngược lại, LibreOffice gốc luôn `close` (tdf#161623).
  - Khi cửa sổ vào toàn màn hình, AppKit trên macOS 27 có thể xét cả các cửa sổ cùng tabbingIdentifier, kể cả cửa sổ đã orderOut, vì cài đặt "Prefer tabs when opening documents" mặc định là "In Full Screen". Lúc đó quá trình chuyển Space bị bỏ dở.
  - `vclnsapp.mm:87` đặt `allowsAutomaticWindowTabbing = NO`, nhưng HST lại tự đặt tabbingIdentifier, và `tabbingMode` vẫn để Automatic.
- **Lỗi cũ H1 vẫn đúng** (chứng minh ngày 23/11 trên macOS 15): bấm "+" khi đang toàn màn hình thì `Hide` gỡ cửa sổ sở hữu Space ra khỏi nhóm. H1 và H5 cùng nằm ở chỗ dùng nhóm tab native. Vì thế hướng sửa B (bỏ hẳn nhóm native và tabbingIdentifier, đặt `tabbingMode = NSWindowTabbingModeDisallowed` cho cửa sổ thẻ) xử lý được cả hai.
- **Phép thử rẻ nhất cho H5, không cần build:** chủ dự án vào System Settings ▸ Desktop & Dock ▸ "Prefer tabs when opening documents", đặt "Never", mở lại HST, tạo 2 thẻ rồi bấm toàn màn hình. Làm xong thì trả lại cài đặt cũ. Nếu hết kẹt, H5 gần như được chứng minh. trolyhds có thể đọc giá trị hiện tại bằng lệnh `defaults read -g AppleWindowTabbingMode` (chỉ đọc).
- Runner `macos-15` không tái hiện được kịch bản mới. Cần chạy probe với `-f runner=macos-26` (nhánh `probe/mac-fullscreen-new-tab-1.0.6`; giai đoạn đầu của probe đã đúng kịch bản "2 thẻ rồi toàn màn hình"). Nếu macos-26 cũng không tái hiện, chỉ còn cách kiểm trên Mac thật.

## Kết luận ban đầu (dữ liệu 1.0.4, trước 20:35) — giữ để tham chiếu

- **Đây không phải lỗi mới.** Đây là lỗi "+" ở toàn màn hình đã tìm ra nguyên nhân ngày 23/11 (`plans/reports/debugger-261123-1425-macos-new-tab-hang.md`). Lỗi có từ 1.0.3. Lúc đó chủ dự án quyết định để 1.0.4 phát hành kèm ghi chú tạm tránh (`docs/releases/v1.0.4.md`, mục "macOS, chế độ toàn màn hình và tab") và hẹn sửa ở 1.0.5. Nhưng **1.0.5 không có bản sửa**: từ v1.0.4 đến origin/main, không patch nào đổi `vcl/osx`. `hst-ribbon-stable-tab-switch.patch` ghi rõ "macOS keeps the order it had".
- **Nguyên nhân** là lỗi của HST, không phải của LibreOffice gốc. Nó nằm trong `hst-macos-tab-windows.patch`, tại `AquaSalFrame::Hide`. Số dòng dưới đây tính trên `vcl/osx/salframe.cxx` sau khi áp `hst-macos-tab-windows` và `hst-module-window-groups` lên tarball 26.8.3.1:
  - `:614`: tab mới gọi `joinNativeFullScreenTabs()`, rồi `:454` `addTabbedWindow` vào nhóm tab native của cửa sổ toàn màn hình. Cửa sổ đó là cửa sổ sở hữu Space.
  - `:660-672`: khi cất tab cũ, mã dùng `[mpNSWindow isVisible]` để đoán tab cũ còn được chọn hay không. Tab cũ vẫn trả `isVisible=YES` dù đã bị bỏ chọn, nên mã chạy `removeWindow` rồi `orderOut` trên chính cửa sổ sở hữu Space. Tab mới bị bỏ lại ngoài Space đang hoạt động: nó vẫn là cửa sổ key, nhưng `isOnActiveSpace=NO`. Màn hình không còn cửa sổ nào của app để nhận chuột, trông như app bị đứng. Bàn phím vẫn vào tab mới.
  - Cơ chế này đã được chứng minh ngày 23/11 bằng bản ghi NSWindow mỗi 100 ms trong tiến trình (probe run 45140586739).
- **Giả thuyết trong README sai.** Theo README, app tắt cập nhật màn hình và chờ mãi không bật lại được. Sample bác bỏ điều này: hàng đợi `NSCGSDisableUpdates` chỉ có mặt trong 858/7054 mẫu của sample-1 (khoảng 0,86 s, kiểu chờ `semaphore_timedwait` có hạn) và **không có trong sample-2**. Không có mã vcl nào gọi Disable/EnableScreenUpdates: grep `vcl/osx` không thấy. Đó là AppKit tự làm khi đổi Space hoặc khi app mất và nhận lại kích hoạt.
- Lý do chỉ nói 80 % mà không nói 100 %: với 1.0.4 trên macOS 27, chưa có bản ghi NSWindow nào. `windows.txt` ghi cửa sổ mới là 1152×724, trong khi ở run 23/11 tab mới đã nhận khung toàn màn hình. Vì vậy chưa loại được nhánh phụ "tab mới không vào nhóm native" (mục H4). Cả hai nhánh đều do mã tab HST trong `Show`/`Hide`. Cách khép lại: xem mục Tái hiện.

## Bằng chứng từ sample

- Mốc thời gian: app khởi động lúc 20:16:16, sample-1 lúc 20:16:53 (dài 7 s), `ps` cùng lúc (ELAPSED 00:37, CPU 7,1 %), sample-2 lúc 20:17:33 (4 s).
- **Luồng chính:**
  - sample-1: 6775/7054 mẫu (96 %) ở `nextEventMatchingMask → mach_msg`. Phần còn lại là việc bình thường: vẽ (`ImplHandlePaint`, `hst::doctabs::PaintStrip`, `hst::ribbon::DrawSurface`, banner), `windowDidResignKey`/`windowDidBecomeKey` (sample-1 dòng 169 và 913, qua `_handleDeactivateEvent`/`_handleActivatedEvent`, tức app mất rồi nhận lại kích hoạt), `windowDidChangeScreen` → `screenParametersChanged` (dòng 1256) và `spacesNotificationHandler` (dòng 85 và 1510).
  - sample-2: 4046/4126 mẫu (98 %) rảnh; timer vẽ của vcl và banner vẫn chạy.
  - Không có deadlock, không có vòng lặp.
- **NSCGSDisableUpdates:** chuỗi `___disable_updates_sync_block_invoke.121 → SLSReenableUpdateToken → enable_updates_common → semaphore_timedwait` (sample-1 dòng 2026-2041). Đây là khối AppKit bật lại cập nhật màn hình sau một thao tác cửa sổ hoặc Space. Nó có hạn chờ và biến mất trong sample-2, nên không phải nguyên nhân màn hình đứng.
- **Không bắt được tại trận `AquaSalFrame::Hide`/`addTabbedWindow`.** Cả hai sample đều lấy sau khi bấm "+", tức đúng hình mẫu của lỗi đã biết: vòng sự kiện rảnh mà chuột không ăn.
- **windows.txt:**
  - Mọi cửa sổ của app đều `onscreen false`: trên Space đang hoạt động không có cửa sổ nào của HST.
  - Cửa sổ 22122 (1152×684 tại 144,84; popup ribbon tại 144,112, tức gốc vùng nội dung với titlebar 28 px) là tài liệu đầu.
  - Cửa sổ 22163 (1152×724 tại 144,89; bộ popup cùng kích thước tại 144,117) là tài liệu mới.
  - 22159/22186 (1440×900) và 22161 (1440×44) khớp với các cửa sổ phụ toàn màn hình của AppKit, nhưng không xác định chắc được từ CGWindowList.
  - 22115 (644×199) có id sớm nhất, nhiều khả năng là splash, không liên quan.

## Giả thuyết và cách loại

| Giả thuyết | Kết quả | Bằng chứng |
|---|---|---|
| H1. `Hide` gỡ cửa sổ sở hữu Space ra khỏi nhóm (dựa vào `isVisible`) | **Khả dĩ nhất** | Đã chứng minh 23/11 trên 1.0.3 và 1.0.4-rc.1; mã không đổi tới 1.0.5; triệu chứng giống hệt (rảnh, chỉ khi toàn màn hình, không cửa sổ nào onscreen) |
| H2. App tắt cập nhật màn hình, WindowServer không bật lại (README) | Loại | Chỉ 12 % mẫu sample-1, 0 % sample-2, kiểu chờ có hạn; vcl không gọi API này |
| H3. Luồng chính deadlock hoặc lặp | Loại | 96-98 % rảnh, CPU 0-7 %, vẫn vẽ |
| H4. Tab mới không vào nhóm (bị chặn ở `:449` vì `attachedSheet`/`modalWindow` hoặc lệch `mnTabGroupId`), hiện dạng cửa sổ thường; tab cũ đang toàn màn hình rơi vào nhánh `close` (`:675` trở đi) | Chưa loại | Cửa sổ mới 1152×724. Dù vậy, đây vẫn là đường Show/Hide của patch HST |
| Hồi quy từ patch 1.0.5 (`hst-plus-tab-window-geometry`, `hst-ribbon-stable-tab-switch`) | Loại cho bản 1.0.4 của chủ dự án | Chủ dự án chạy 1.0.4, mà cả hai patch chỉ có từ 1.0.5; patch thứ nhất chỉ sửa framework (PersistentWindowState) và Windows |

## Nguồn gốc

- `hst-macos-tab-windows.patch` (series dòng 27; các commit 518fe687, 4053b7bc, 89145646 ngày 31/10-01/11) thêm `joinNativeFullScreenTabs` và nhánh `bTabGroupHide`. Hai thứ này có mặt từ 1.0.3.
- LibreOffice gốc (`salframe.cxx:479-593`, tarball) không có nhóm tab native: cửa sổ thứ hai hiện ra ở Space desktop và `Hide` luôn `close` (tdf#161623).
- `hst-module-window-groups.patch` thêm điều kiện cùng `mnTabGroupId` khi join.

## Tái hiện (chưa chạy)

- Workflow sẵn có: `macos-tab-probe.yml` trên nhánh probe. Vừa đẩy nhánh `probe/mac-fullscreen-new-tab-1.0.6` @ 2d0408aa (tách từ `probe/mac-new-tab-hang`). Nhánh này chỉ đổi workflow: mặc định tag v1.0.5; `run_id` để trống thì chỉ probe dmg phát hành; thêm ô chọn runner `macos-15`/`macos-26`.
- Probe khởi động từ Start Center, mở Writer và Sheets, bật toàn màn hình bằng AX, bấm "+" thật, gõ phím, và ghi trạng thái NSWindow trong tiến trình (`fs-new-tab-inproc.py`: isVisible, isOnActiveSpace, key, tabbedWindows, selectedWindow).
- Lệnh chạy, mỗi lệnh khoảng 6 phút (các run 23/11 mất 5-6 phút):
  ```
  gh workflow run macos-tab-probe.yml --ref probe/mac-fullscreen-new-tab-1.0.6 -f tag=v1.0.5 -f layouts=fullscreen -f runner=macos-15
  gh workflow run macos-tab-probe.yml --ref probe/mac-fullscreen-new-tab-1.0.6 -f tag=v1.0.4 -f layouts=fullscreen -f runner=macos-26
  ```
  Nếu runner `macos-26` không có, job sẽ chờ hoặc bị huỷ; khi đó chỉ chạy `macos-15`. GitHub không có runner macOS 27.
- Kết quả mong đợi nếu H1 đúng: sau "+", tab cũ `hS t[]` và tab mới `VFoK`, giống run 45140586739. Nếu H4 đúng: tab mới không có `t[...]`, khung 1152×…, và tab cũ đi qua nhánh close.

## Cần thêm từ Mac thật (trolyhds, chỉ đọc, làm lúc đang kẹt)

1. Trạng thái cửa sổ qua AX:
   ```
   osascript -e 'tell application "System Events" to tell (first process whose unix id is <PID>) to get {name, position, size, value of attribute "AXFullScreen", value of attribute "AXMain"} of windows'
   ```
2. Log WindowServer/Space trong 5 phút (log-3m.txt lần này rỗng):
   ```
   log show --last 5m --style compact --predicate 'process == "soffice" OR (process == "WindowServer" AND (eventMessage CONTAINS[c] "space" OR eventMessage CONTAINS[c] "fullscreen"))' > ws.txt
   ```
3. CGWindowList có thêm số Space. Nếu có `python3` + pyobjc thì chạy `Quartz.CGWindowListCopyWindowInfo(kCGWindowListOptionAll, 0)` và lấy kCGWindowNumber, kCGWindowLayer, kCGWindowBounds, kCGWindowIsOnscreen, kCGWindowName. Nếu không có thì bỏ qua.
4. Hỏi chủ dự án (thao tác tay, không cần trolyhds):
   - Lúc kẹt, gõ phím có hiện chữ vào tài liệu mới không?
   - ⌃⌘F có thoát được không?
   - Lúc bấm "+", cửa sổ toàn màn hình là tài liệu hay Trang bắt đầu? Mở Văn bản hay Bảng tính?
   - Chuỗi 4 trả lời này phân biệt được H1 với H4.

## Đề xuất sửa (1.0.6)

Ngày 23/11 đã thử hai cách và cả hai không đạt:
- v1 (3c98b583): hỏi `tabGroup.selectedWindow`. Chuột ăn lại, nhưng thanh tab native của macOS hiện ra.
- v2 (354b9fb2): `toggleTabBar`. Thanh tab native vẫn hiện, ⌘W hỏng, không thoát được toàn màn hình.

AppKit bắt buộc hiện thanh tab khi nhóm native có từ 2 cửa sổ trở lên. Vì vậy chỉ còn ba hướng:

- **B, khuyến nghị: bỏ nhóm native ở toàn màn hình**, mỗi tab có Space riêng. Chỉ dùng API công khai.
  - `Show` của tab, khi tab đang hiện cùng nhóm là cửa sổ toàn màn hình: hiện tab mới rồi `toggleFullScreen:` cho nó, thay cho `joinNativeFullScreenTabs`.
  - `Hide` tab cũ đang toàn màn hình: giữ nhánh `close` của gốc (tdf#161623), không bao giờ `removeWindow`/`orderOut` cửa sổ sở hữu Space.
  - Khi chuyển về tab cũ: vào lại toàn màn hình theo cùng quy tắc. Không dùng `isVisible` mà dùng `mbShown`.
  - Cái giá: mỗi lần đổi tab có hiệu ứng trượt Space, khoảng 0,5 s.
  - Công sức: khoảng 1 ngày viết, cộng 2-3 vòng build macOS (mỗi vòng `desktop-macos` 1-1,5 giờ) và probe (6 phút).
  - Rủi ro trung bình: ⌘W ở toàn màn hình, thoát toàn màn hình, hộp thoại theo tài liệu (`mac_full_screen_dialogs`), mở tệp qua sheet.
- **C, dự phòng: thoát toàn màn hình trước khi mở tab thứ hai** (`toggleFullScreen:` trên tab đang toàn màn hình rồi mới hiện tab mới; `Hide` chờ `windowDidExitFullScreen`). Đơn giản nhất và rủi ro thấp, nhưng người dùng mất chế độ toàn màn hình khi bấm "+". Cần chủ dự án duyệt về trải nghiệm.
- **A: giữ nhóm native, ẩn view `NSTabBar`** của AppKit (lớp nội bộ). Rủi ro cao, nhất là trên macOS 27, nơi chưa kiểm được.
- **Cách kiểm, cho mọi hướng:** probe trên `probe/mac-fullscreen-new-tab-1.0.6` với dmg của run build nhánh sửa (`-f run_id=<id>`).
  - Ma trận đã nêu ngày 23/11: "+" ba lần, chuyển về tab gốc, ⌘W tab đang hiện và tab gốc, thoát rồi vào lại toàn màn hình, mở tệp qua sheet, khởi động lại ở chế độ cửa sổ.
  - Thêm: bấm chuột được vào tab mới (AX và ảnh chụp), không còn tab nào ngoài Space đang hoạt động.
  - Cuối cùng chủ dự án thử trên Mac thật.

**Chưa viết patch sửa và chưa tạo nhánh fix.** Nguyên nhân thì chắc, nhưng hướng sửa nào cũng cần ít nhất một vòng build macOS để biết có đạt không, và hướng B hay C là quyết định về trải nghiệm. Viết ObjC chưa biên dịch được (vcl/osx chỉ build trên macOS) rồi đẩy lên thì không đủ chắc.

## Phòng tái diễn

- Đưa `fs-new-tab-probe` vào main làm cổng phát hành macOS. Ngày 23/11 đã đề xuất việc này nhưng chưa làm, nên 1.0.5 phát hành mà lỗi vẫn còn và không ai thấy.
- Một mục "đã hẹn sửa ở bản sau" trong ghi chú phát hành phải có mục tương ứng trong plan/BACKLOG của bản đó. Mục 1.0.5 cho lỗi này đã bị rơi.
- Không dùng `NSWindow isVisible` để biết tab nào đang hiện; dùng `mbShown` của vcl.

## Câu hỏi và dữ liệu còn thiếu

0. Kết quả phép thử "Prefer tabs = Never" (mục kết luận) và giá trị `defaults read -g AppleWindowTabbingMode`. Thêm `log show --last 5m --style compact --predicate 'process == "soffice" AND (eventMessage CONTAINS[c] "full" OR eventMessage CONTAINS[c] "tab")'` đúng lúc kẹt trên 1.0.5.
1. Chủ dự án chọn hướng B (đổi tab có trượt Space) hay C (thoát toàn màn hình khi mở tab thứ hai)?
2. Cho phép chạy 2 probe ở trên không (khoảng 6 phút mỗi run, chỉ đọc)?
3. Các câu trả lời ở mục 4 phần "Cần thêm từ Mac thật" (phím có ăn không, ⌃⌘F, cửa sổ nào đang toàn màn hình) và lệnh AX/log ở mục 1-2.
4. Ghi chú phát hành 1.0.5 (website) có còn mục tạm tránh này không? `docs/releases/v1.0.5.md` không có trong repo nên chưa kiểm được.

Status: DONE_WITH_CONCERNS
