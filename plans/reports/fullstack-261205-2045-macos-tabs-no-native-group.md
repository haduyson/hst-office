# macOS: thẻ không dùng nhóm tab NSWindow; ở toàn màn hình mỗi thẻ có Space riêng (hướng B, cho 1.0.6)

Thực hiện 05–06/12/2026, giờ Asia/Saigon.

## Kết quả

- **Lỗi đã hết trên runner macos-26 và macos-15**, với cả ba giá trị "Prefer tabs" (mặc định là "In Full Screen", Never, Always).
  - Bản 1.0.5 (đối chứng): đổi thẻ khi đang toàn màn hình là kẹt ngay.
  - Bản sửa: mọi bước của ma trận đều đạt, trừ các BAD do cách probe tính (xem mục Kiểm chứng).
- Chưa có kiểm chứng trên macOS 27, vì GitHub không có runner macOS 27. Chủ dự án cần thử tay (xem mục Cách thử).
- **Nhánh:** `fix/macos-fullscreen-new-tab-1.0.6` @ `87b1df84`, tách từ origin/main 8a23b05a.
  - Patch mới `patches/libreoffice/hst-macos-tab-full-screen-spaces.patch` nối ở cuối `series`. Patch cũ không bị sửa.
  - Test tĩnh: `tests/unit/test_macos_tab_full_screen_spaces.py`.
  - Chưa gộp vào main hay rc. Không đổi VERSION, không đụng web hay tag.
- **Build "Desktop macOS" full, không ký:** run **47528621137**. Cả hai job arm64 và x86_64 đều thành công; job ký bị bỏ qua, đúng như dự kiến.
  - Run 47527848841 đã bị huỷ khi còn ở bước áp patch, chưa biên dịch gì, để thay bằng bản có các sửa theo review. Tính ra là 1 vòng build thật.
- **Đường tải dmg chưa ký:**
  - arm64 (Apple Silicon): https://github.com/haduyson/hst-office/actions/runs/47528621137/artifacts/15937911114 (artifact `hst-office-macos-arm64-dmg-47528621137`, hết hạn 19/12).
  - x86_64 (Intel): https://github.com/haduyson/hst-office/actions/runs/47528621137/artifacts/15942329301.
  - Hoặc tải bằng lệnh: `gh run download 47528621137 -n hst-office-macos-arm64-dmg-47528621137`.
  - Lưu ý: bản dựng ghi số phiên bản 1.0.5, vì VERSION không đổi.
- **Các run probe**, đều trên nhánh `probe/mac-fullscreen-new-tab-1.0.6` @ b1955c21 và đều so dmg của run 47528621137 với dmg phát hành v1.0.5:
  - 47545239022: macos-26, layouts `fullscreen spaces`, tabbing `default manual always`.
  - 47545253634: macos-15, các tuỳ chọn như trên.
  - 47549150902: macos-26, layouts `windowed switch`.

## Thay đổi (chỉ trong vcl/osx; Windows và Linux không đổi)

- **Thẻ không còn là thẻ native.**
  - Cửa sổ thẻ đặt `tabbingMode = NSWindowTabbingModeDisallowed`, và trở lại Automatic khi rời nhóm.
  - Bỏ `setTabbingIdentifier`, `addTabbedWindow`, `removeWindow`, `toggleTabBar` và `joinNativeFullScreenTabs`.
- **Hiện một thẻ khi thẻ đang hiện cùng cửa sổ thẻ ở toàn màn hình:** thẻ mới tự `toggleFullScreen:` sau vòng sự kiện hiện tại.
  - Nó chờ nếu đang có sheet hoặc phiên modal (hộp thoại mở tệp), hoặc nếu một thẻ khác đang chuyển vào toàn màn hình.
  - Đổi thẻ ở toàn màn hình có hiệu ứng trượt Space.
- **Ẩn một thẻ đang sở hữu Space:** không bao giờ `orderOut` hay `removeWindow`.
  - Thẻ đó chỉ được `close` (tdf#161623) sau khi thẻ mới đã vào Space của nó. Điều này dựa vào `windowDidEnterFullScreen`, `windowDidFailToEnterFullScreen` và `windowDidExitFullScreen`, và chậm nhất 4 s sau khi chuyển cảnh bắt đầu (có số thứ tự riêng nên timeout cũ không cắt nhầm lần chuyển sau).
  - Trong lúc chờ, cửa sổ đó bỏ qua chuột, không còn là key và không bị `ToTop`.
  - Đóng xong thì đưa thẻ đang hiện ra trước, để AppKit chuyển về Space của nó.
- **⌘W hoặc nút x trên thẻ đang sở hữu Space:** framework gỡ thẻ khỏi nhóm trước rồi mới hiện thẻ bên cạnh. Vì vậy frame ghi lại "bàn giao toàn màn hình" trong cùng lượt gọi, và xoá ghi nhận này ở vòng sự kiện kế tiếp.
- **Dùng `mbShown` thay cho `isVisible`** ở chỗ chọn key sau khi ẩn (ưu tiên thẻ cùng cửa sổ thẻ) và ở chỗ xét toàn màn hình.
- Cửa sổ không thuộc nhóm thẻ vẫn đi đường cũ của upstream.

## Kiểm chứng

- **Áp series:** 630 patch áp được với `--fuzz=0` lên cây dựng từ tarball 26.8.3.1 trong thư mục tạm (core, translations, dictionaries, help); không có `.rej`.
- **Kiểm cú pháp ObjC++:** đoạn mã mới được biên dịch bằng `clang++ -x objective-c++ -fblocks -fsyntax-only -Wall -Wextra -Wshadow` với header giả lập AppKit, không có lỗi mới. Có thêm một reviewer độc lập đọc code và cũng không thấy lỗi biên dịch. Bảy góp ý logic của reviewer (H1, H2, M1–M4, L1) đã được sửa trong 87b1df84.
- **Unit test:** `python3 -m unittest discover tests/unit` chạy 3613 test, OK (21 skip). Test mới có 11 test, OK.
- **Probe toàn màn hình, so sánh trước và sau.** Bảng đếm VERDICT/RESULT (OK/BAD) của layout `spaces` (19 bước) cộng layout `fullscreen`, gộp 3 giá trị tabbing:

| Runner | 1.0.5 phát hành | Bản sửa (run 47528621137) |
|---|---|---|
| macos-26 (47545239022) | 15 OK / 42 BAD | 48 OK / 9 BAD |
| macos-15 (47545253634) | 15 OK / 42 BAD | 48 OK / 9 BAD |

- **Trên 1.0.5,** bước `03-switch-to-tab-1` (có 2 thẻ, vào toàn màn hình, rồi bấm đổi thẻ) đã BAD: cửa sổ key `FoK` nằm ngoài Space đang hoạt động, System Events không thấy cửa sổ nào, và các bước sau kẹt hết. Kết quả này đúng với cả Never, tức không chỉ phụ thuộc cài đặt Prefer tabs.
  - Probe đối chứng 47525435018 (1.0.5, macos-26) cho cùng hình mẫu: sau "+", thẻ mới ở trạng thái `VFoK`, bấm thẻ không chuyển được, thoát toàn màn hình qua AX báo lỗi "Can't get window 1", và sau khi thoát vẫn không đổi được thẻ.
  - Vì vậy lỗi đã **tái hiện được** trên runner, và probe sau sửa có giá trị chứng minh, trong giới hạn của macOS 15 và 26.
- **Trên bản sửa,** các bước sau đều OK, cửa sổ `FSK` (toàn màn hình, trên Space, key):
  - có 2 thẻ rồi vào toàn màn hình;
  - đổi thẻ 3 lần;
  - "+" thêm thẻ;
  - đổi thẻ sau "+";
  - hộp thoại Phông chữ của tài liệu (mở và đóng);
  - mở tệp qua hộp thoại (sheet);
  - ⌘W đóng thẻ sở hữu Space;
  - nút x đóng thẻ sở hữu Space;
  - thoát toàn màn hình (cửa sổ trở về 819×569);
  - vào lại toàn màn hình.
  - Không thấy thanh tab native trên ảnh chụp.
  - Layout `fullscreen` cũ cũng đạt: "+" lần 1 và lần 2 rồi bấm thẻ đều chuyển được; ⌘W ở toàn màn hình đạt; thoát toàn màn hình xong cửa sổ nằm trên Space với khung thường. Trước đó 1.0.5 ở trạng thái `F o` toàn màn hình.
- **9 BAD còn lại của bản sửa** (3 cho mỗi giá trị tabbing) đều không phải lỗi app:
  - `11-opened-from-finder`: tài liệu mở từ Finder vào **cửa sổ thẻ riêng** theo nhóm module (hst-module-window-groups), có Space toàn màn hình riêng. Cửa sổ cũ vẫn ở Space của nó. Bản 1.0.5 cũng như vậy. Probe tính trường hợp này là "cửa sổ ngoài Space". Tài liệu mới vẫn `FSK` và dùng được, và ⌘W ở bước 12 đưa người dùng về đúng cửa sổ cũ.
  - `16-windowed-switch` và `19-switch-in-full-screen-again`: probe không nhận ra thẻ có tên dài, vì nó dò chấm màu và dấu x cách nhau 60–130 px, nên chỉ đếm được 1 trong 2 thẻ. Ảnh chụp bước 14 cho thấy vẫn còn 2 thẻ.
- **Hình học thẻ không hồi quy** (patch 44890a35 / hst-plus-tab-window-geometry). Probe 47549150902 (macos-26, windowed và switch): 2 vòng × 4 thẻ, khung luôn là 102,129,819,569, giống hệt 1.0.5; "+" ở cửa sổ thường chuyển thẻ được.

## Cách chủ dự án thử trên macOS 27

1. Tải dmg arm64 theo đường ở trên, giải nén, kéo HST Office vào một thư mục thử. Nên tránh đè bản đang dùng; nếu đè thì sau khi thử cài lại 1.0.5.
2. Bản chưa ký: lần đầu mở bằng chuột phải ▸ Mở. Nếu bị chặn, vào System Settings ▸ Privacy & Security ▸ "Open Anyway".
3. Giữ "Prefer tabs" ở mặc định, rồi thử lần lượt:
   1. Mở 2 thẻ, bấm nút xanh vào toàn màn hình.
   2. Bấm qua lại giữa các thẻ: mỗi lần có hiệu ứng trượt khoảng 0,5–1 s và chuột vẫn ăn.
   3. Bấm "+" thêm thẻ Văn bản.
   4. ⌘W thẻ đang hiện.
   5. Bấm x trên một thẻ.
   6. ⌘O mở một tệp.
   7. Mở một tệp từ Finder.
   8. Mở hộp thoại Định dạng ▸ Phông chữ rồi Esc.
   9. ⌃⌘F để thoát toàn màn hình, rồi đổi thẻ ở cửa sổ thường.
   10. Vào lại toàn màn hình khi đang có ≥2 thẻ.
4. Đạt khi không lúc nào màn hình trống hay chuột bị "chết", và không thấy thanh tab xám của macOS phía trên thanh thẻ HST.

## Rủi ro

- **Chưa kiểm chứng trên macOS 27.** Ở bản 1.0.5, chính macOS 27.2.1 làm hỏng cả kịch bản "2 thẻ rồi toàn màn hình", trong khi trên runner kịch bản này vẫn đạt. Cơ chế hỏng trên 27 (H5) dựa vào tabbingIdentifier và nhóm native, và bản sửa đã bỏ hẳn cả hai. Dù vậy, chỉ thử tay mới xác nhận được.
- **Đổi thẻ ở toàn màn hình trượt Space**, khoảng 0,5–1 s, có thể là hai nhịp: về desktop rồi vào Space mới. Hướng B đã chấp nhận điều này.
- **Bấm chuột trong lúc đang trượt có thể mất.** Ở layout `fullscreen`, có 3 trên 6 lần "⌘W rồi bấm thẻ 1" mà thẻ chưa đổi, vì cú bấm rơi đúng lúc Space đang chuyển. Các bước còn lại của ma trận vẫn đạt.
- **Thẻ ẩn chờ đóng** vẫn nằm trong Space cũ tối đa khoảng 4 s (hoặc tới 5 s cộng 4 s nếu có sheet). Trong thời gian đó nó bỏ qua chuột.
- **Mở từ Finder khi đang toàn màn hình** ra cửa sổ thẻ riêng với Space riêng. Hành vi này có từ trước, không đổi.

## Dọn dẹp

- Đã xoá các worktree `/home/wt/mac-tabs-b` và `/home/wt/mac-tabs-b-probe`, cùng cây áp patch tạm trong scratchpad.
- Không còn tiến trình nền nào.
- Nhánh probe đã đẩy thêm 3 commit: layout `spaces`, input `tabbing`, và các hàm `dispatch`/`save_copy` trong tiến trình.

## Câu hỏi

1. Chủ dự án thử trên macOS 27 với dmg arm64 của run 47528621137. Nếu còn lỗi, cần gửi ảnh màn hình, trả lời "⌃⌘F có thoát được không", và cho biết bước nào trong mục Cách thử bị kẹt. Việc này không cần osascript.
2. Có đưa layout `spaces` của probe vào main làm cổng phát hành macOS không? Trước đó cần sửa cách dò thẻ có tên dài, và coi "mở từ Finder ra cửa sổ riêng" là kết quả đúng.
3. Mở tệp từ Finder khi đang toàn màn hình hiện ra cửa sổ riêng với Space riêng, giống 1.0.5. Có muốn đổi thành mở thành thẻ của cửa sổ đang toàn màn hình không? Đây là việc ngoài phạm vi hướng B.

Status: DONE_WITH_CONCERNS (đạt trên macOS 15 và 26; macOS 27 cần chủ dự án thử tay)
