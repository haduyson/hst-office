# 1.0.6: thanh tiêu đề riêng cho Start Center trên macOS

Ngày 05–06/12/2026, giờ Asia/Saigon.

## Kết quả

- **Làm xong và đã đẩy nhánh.** Nhánh `feat/106-macos-start-center-titlebar` gồm 3 commit nằm chồng lên `origin/fix/macos-fullscreen-new-tab-1.0.6` @ 87b1df84. Tôi đã fetch lại trước khi đẩy: nhánh nền không có commit mới nên không phải rebase. Chưa gộp vào main hay rc, không đổi VERSION, không đụng web hay tag.
  - Commit 6d5c9727 chứa patch, series và test.
  - Commit 79fd535f và 5ba6df48 chỉ sửa probe.
- **Patch mới** `patches/libreoffice/hst-macos-start-center-titlebar.patch` nằm cuối series. Tôi không sửa patch nào của nhánh nền.
- **Build:** `desktop-macos.yml` mode=full, không ký, **run 47543210040**, đây là vòng 1 trong 2 vòng được phép.
  - Job arm64 biên dịch và đóng gói thành công.
  - Job x86_64 vẫn đang chạy lúc viết báo cáo.
  - Job ký chỉ chạy khi `github.ref == refs/heads/main`, nên run này không ký.
- **Probe:** `macos-start-center-probe.yml` với `checks=titlebar`, dùng dmg arm64 của run 47543210040.
  - Vòng cuối: **run 47548857828** (runner macOS 15.8.2) và **run 47548869068** (runner macOS 26.7.2). Cả 15/15 kiểm tra đều PASS trên hai runner.
  - Các run probe trước (47546829229, 47546841734, 47547969540, 47547982059) chỉ hỏng ở phần kịch bản của probe, sau đó tôi đã sửa probe. Phần code của patch không có kiểm tra nào hỏng.

| Kiểm tra (macOS 15 và 26) | Kết quả |
|---|---|
| Start Center có hàng tiêu đề riêng: FullSizeContentView, thanh tiêu đề trong suốt, ẩn tên; vùng client của vcl bằng cả cửa sổ | PASS |
| Kéo hàng tiêu đề (cliclick): cửa sổ dời đúng +120/−60 | PASS |
| Nhấp đúp (AppleActionOnDoubleClick chưa đặt, tức zoom): phóng to, nhấp đúp lần nữa thì trở về đúng khung cũ | PASS |
| Vào/ra toàn màn hình (AXFullScreen) từ Start Center: cửa sổ trở về đúng chỗ và đúng cỡ, vẫn còn hàng tiêu đề | PASS |
| Chế độ tối hệ thống: vẫn có hàng tiêu đề, có ảnh chụp | PASS |
| Mở tài liệu từ Start Center: thanh tiêu đề hệ thống trở lại (client 1000×612 trong cửa sổ 1000×640), khung cửa sổ giữ nguyên | PASS |
| Mở tài liệu khi Start Center đang toàn màn hình, rồi ra toàn màn hình: thanh tiêu đề hệ thống trở lại, khung giữ nguyên | PASS |

Ảnh chụp nằm trong artifact `macos-start-center-probe-<run>`: `titlebar-01-light.png`, `titlebar-06-dark.png` và các ảnh khác. Đèn giao thông nằm trên hàng tiêu đề; logo và menu bắt đầu ngay bên dưới.

## Đã làm gì (khác đề xuất ở mục 17)

- **vcl/osx:**
  - `AquaSalFrame::HstSetOwnTitleBar` chỉ áp cho cửa sổ cấp cao nhất, có tiêu đề, đổi được cỡ và không đang trình chiếu. Khi bật: `NSWindowStyleMaskFullSizeContentView`, `titlebarAppearsTransparent`, `NSWindowTitleHidden`, giữ đèn giao thông. Khi tắt thì trả lại như cũ. Khung cửa sổ giữ nguyên, chỉ vùng nội dung đổi, sau đó gửi Resize cho vcl.
  - **Khác bước 5 của đề xuất:** không gỡ hay gắn lại mask trong `windowWillEnterFullScreen`/`windowDidExitFullScreen`.
    - Từ lúc bắt đầu vào cho đến lúc ra hẳn toàn màn hình (`mbNativeFullScreen`), style mask **không bao giờ đổi**.
    - Nếu có yêu cầu bật/tắt trong khoảng đó, yêu cầu được hoãn và áp sau `windowDidExitFullScreen` hoặc `windowDidFailToEnterFullScreen`.
    - Đổi style mask ngay giữa lúc chuyển toàn màn hình là chỗ dễ làm hỏng quá trình chuyển. Không dùng Disable/EnableScreenUpdates.
  - **Bước 2, cách làm khác đề xuất:** hình học vcl lấy đúng vùng nội dung, nên client bắt đầu ở mép trên cửa sổ; popup, con trỏ và work area không phải chỉnh. Riêng các giá trị sau được giữ theo hệ "như có thanh tiêu đề hệ thống", nên cửa sổ không bao giờ lệch 28 px:
    - `GetWindowState`/`SetWindowState`;
    - các hình chữ nhật khôi phục khi ra toàn màn hình (native và của LibreOffice);
    - `SetPosSize` khi đang toàn màn hình;
    - lần resize đồng bộ trong `SystemWindow::SetWindowState`.
  - **Bước 3:** `SalFrameView` xử lý nhấp chuột trái vào phần Caption theo hit test của cửa sổ, giống Windows.
    - Nhấp đơn gọi `performWindowDragWithEvent:`.
    - Nhấp đúp theo `AppleActionOnDoubleClick`: Minimize thì thu nhỏ, None thì không làm gì, các giá trị khác thì zoom.
    - Control-click, khi đang capture chuột, và khi toàn màn hình thì sự kiện đi thẳng xuống vcl.
    - `mouseDownCanMoveWindow` trả NO khi có hàng tiêu đề riêng.
- **sfx2:**
  - `UpdateOwnTitleBar` nay chạy cả trên macOS.
  - Chỉ bật khi Start Center nằm ở mép trên của frame. Start Center là một thẻ nằm dưới dải thẻ tài liệu thì giữ thanh tiêu đề hệ thống, để đèn giao thông không đè lên dải thẻ.
  - Không bật khi high contrast.
  - Hàng tiêu đề cao 28 pt trên macOS, không vẽ nút caption.
  - `dispose` trả thanh tiêu đề trong cùng cờ chống gọi lặp (`mbUpdatingTitleBar`).
- **Bước 4:** không cần chừa chỗ cho đèn giao thông vì hàng tiêu đề không có nội dung nào; `nButtonsWidth` = 0.
- **Hướng B được giữ nguyên.** Không dùng API nhóm thẻ native. Logic thẻ toàn màn hình của nhánh nền không bị đụng tới.
- **Kiểm tra:**
  - Cả 631 patch áp với fuzz 0 trên cây tạm dựng từ tarball 26.8.3.1 trong scratchpad, không dùng `/data/hst-upstream/libreoffice-26.8.3.1`.
  - `tests/unit/test_macos_start_center_titlebar.py`: 11 test. Toàn bộ `tests/unit`: 3623 test OK (21 skip).
  - Một reviewer độc lập đọc mã Objective-C++ với header: không thấy lỗi biên dịch. Tôi đã sửa 3 trong 4 điểm mức trung bình reviewer nêu. Điểm còn lại là kiểm tra lại vị trí "ở mép trên" chỉ khi relayout; trường hợp thường gặp (dải thẻ hiện ra làm Start Center bị thu nhỏ) vẫn đúng.
- **Probe mới:**
  - `scripts/macos/start-center-titlebar-probe.{sh,py}`, `-probe-lib.py`, `-inproc.py`.
  - Workflow có thêm input `checks` (sizes/titlebar) và `runner` (macos-15/macos-26).

## Cách chủ dự án thử (khoảng 3 phút, trên Mac thật)

Lấy dmg arm64 từ artifact `hst-office-macos-arm64-dmg-47543210040` (bản không ký, phải mở bằng chuột phải ▸ Open). Sau đó:

1. Mở HST Office. Start Center không còn thanh tiêu đề xám; đèn giao thông nằm trên nền Start Center.
2. Kéo dải trống ở trên cùng để di chuyển cửa sổ. Nhấp đúp vào dải đó để phóng to, nhấp đúp lần nữa để trở về.
3. Bấm nút xanh để vào toàn màn hình rồi thoát ra. Cửa sổ phải về đúng chỗ cũ.
4. Bấm "Văn bản". Tài liệu mở ra phải có lại thanh tiêu đề hệ thống, kèm tên tệp.
5. Thử lại bước 4 khi đang toàn màn hình, rồi thoát toàn màn hình.
6. Bấm "+" tạo thẻ mới. Start Center trong thẻ đó vẫn giữ thanh tiêu đề hệ thống; đây là chủ ý.

## Rủi ro

- Runner chỉ có macOS 15 và 26. macOS 27 (máy của chủ dự án) chưa được thử. Trên diễn đàn Apple có báo cáo về macOS 26.0: thanh tiêu đề vẫn bị vẽ dù đã đặt `titlebarAppearsTransparent` (báo là đã sửa ở 26.1). Trên runner 26.7.2 thì không thấy lỗi này.
- Khi chọn "Fill" (macOS 15+) cho nhấp đúp, cửa sổ zoom chuẩn chứ không xếp kiểu Fill của hệ thống.
- Khi Start Center ở toàn màn hình, hàng tiêu đề 28 pt hiện thành một dải nền trống ở trên cùng.
- Probe không kiểm được VoiceOver đọc đèn giao thông. Đèn giao thông vẫn là nút của hệ thống nên rủi ro thấp.
- Ở chế độ tối của hệ thống, Start Center vẫn giữ giao diện sáng (ảnh `titlebar-06-dark.png`). Điều này đã có từ trước, không do patch này.
- Chưa chạy lại probe thẻ toàn màn hình (`macos-tab-probe`) trên build này.
- Đóng tài liệu cuối cùng trên macOS thì không còn cửa sổ nào. Đây là hành vi sẵn có, nên probe dùng một lần khởi động thứ hai cho kịch bản toàn màn hình.

Worktree `/home/wt/106-mac-titlebar` đã được xoá; nhánh vẫn còn trên origin.

## Câu hỏi

1. Có cần chạy `macos-tab-probe` (layouts fullscreen) trên dmg của run 47543210040 để chắc patch này không ảnh hưởng tới thẻ toàn màn hình không?
2. Có muốn Start Center trong thẻ (nằm dưới dải thẻ) cũng có hàng tiêu đề riêng không? Nếu có, dải thẻ phải chừa chỗ cho đèn giao thông, tức phải sửa cả framework.

Status: DONE_WITH_CONCERNS
