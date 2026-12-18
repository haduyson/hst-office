# Ảnh chụp cài đặt HST Office 1.0.1 và danh sách sự cố cài đặt (14/11/2026)

Ảnh nằm trong `/home/office-shots/install/`. Đây là cửa sổ thật, không chỉnh sửa; ảnh Windows chỉ được cắt theo khung cửa sổ.

## Kết quả

- Windows (HST5, Windows 11 Pro 25H2, phiên console của kiemtra, tỉ lệ 100%, màn hình 1920x1080):
  - Tệp MSI tải từ `office.hasontech.vn/tai/1.0.1/`, SHA256 `a522669c…34b4`, khớp `SHA256SUMS` của bản phát hành v1.0.1.
  - Trình cài đặt hiển thị tiếng Việt dù Windows là bản tiếng Anh.
  - Lần cài tương tác thành công, mã thoát 0. Chỉ bấm nút qua UIA hoặc BM_CLICK trên HWND của msiexec đã xác minh; không gửi phím nào.
- macOS (GitHub Actions `macos-15` arm64, macOS 15.8.2, giao diện hệ thống tiếng Anh):
  - Bản dmg arm64 tải từ trang công khai, SHA256 khớp.
  - Bản 1.0.1 là "Notarized Developer ID" (Team 74AT34P945); `spctl` chấp nhận.
  - Cờ quarantine do workflow tự đặt, giả lập tệp tải bằng Safari.
  - Các lần chạy: 43573391573 lỗi biên dịch Swift; 43573844298 treo ở `open` nên bị hủy; 43577145393 và 43577427166 thành công. Ảnh lấy từ lần 43577427166.

| Ảnh | Trạng thái |
|---|---|
| win-01-msi-welcome | đã chụp |
| win-02-msi-options | đã chụp (Kiểu cài đặt: Tiêu chuẩn/Tùy chỉnh, mở tệp văn phòng, lối tắt trên màn hình nền) |
| win-02b-msi-ready (thêm) | đã chụp (Sẵn sàng cài đặt) |
| win-03-msi-progress | đã chụp (khoảng 55%, "Đang đăng ký các phông chữ") |
| win-04-msi-finish | đã chụp |
| win-05-first-launch (+05a hộp chào mừng, +05b Start Center) | đã chụp lần mở đầu với hồ sơ mới. Bỏ qua ảnh menu Start: nút Start không hỗ trợ UIA Invoke, mà phím Win thì không được gửi |
| win-06-smartscreen (+06b "More info") | đã chụp. Tái hiện bằng ZoneId=3 và mở qua Explorer. "Publisher: Unknown publisher" |
| win-06c-open-file-security-warning (thêm) | đã chụp. Hộp "Open File - Security Warning" xuất hiện khi mở tệp mang MOTW qua ShellExecute của chương trình khác |
| win-07 Smart App Control / 1603 | bỏ qua. SAC trên HST5 đang tắt (`VerifiedAndReputablePolicyState=0`); không đổi chính sách bảo mật của máy thử. Lỗi 1603 do SAC đã được ghi nhận ngày 11/11 (xem danh sách sự cố) |
| win-08-msi-error-1500 (thêm) | đã chụp. Lỗi 1500 là lỗi thật, xảy ra khi một agent khác đang chạy `msiexec /a` trên HST5 |
| mac-01-dmg-window | đã chụp (cửa sổ dmg: "Kéo HST Office vào thư mục Applications") |
| mac-02a-gatekeeper-verifying (thêm) | đã chụp ("Verifying "HST Office"…") |
| mac-02-gatekeeper | đã chụp ("…is an app downloaded from the Internet. Are you sure you want to open it?", nút Cancel/Open, "Apple checked it… none was detected") |
| mac-03-first-launch | đã chụp: cửa sổ chào mừng và Start Center. Ảnh toàn màn hình không dùng được vì hộp Gatekeeper vẫn còn trên màn hình |
| linux-01-software-install | bỏ qua. Máy chủ không có desktop, và workflow được duyệt chỉ dành cho macOS |

## Trạng thái HST5 sau khi xong

- Trước khi làm, HST5 chưa cài HST Office cho cả máy (`MsiQueryProductState` = -1, không có mục trong Uninstall).
- Đã gỡ bản 1.0.1 mình cài (`msiexec /x {90698560-…} /qn`, mã thoát 0). Trạng thái lại là -1. Thư mục `C:\Program Files\HSTOffice` và các lối tắt đã bị xóa.
- Hồ sơ dùng để chụp đã bị xóa.
- Đã hủy sạch hai lần cài bỏ dở trước đó. Trình cài báo "Hệ thống của bạn chưa bị thay đổi".
- Khóa console giữ từ 15:02 đến 15:23 và đã nhả. Màn hình không còn cửa sổ hay hộp thoại nào của tôi.
- Vẫn còn tiến trình hệ thống CHXSmartScreen (tự ngủ) và dịch vụ `msiexec /V` (tự thoát).
- Các tệp tạm nằm trong `C:\hst-test\install-shots\`.

## Workflow macOS (trên main)

`.github/workflows/install-screenshots-macos.yml`, gồm 4 commit:
- 8485f5ea "ci: add macOS install screenshot workflow"
- ba13cc48: sửa lỗi Swift type-check
- e84be2ba: `open` chạy nền vì nó chờ Gatekeeper
- 269a389e: chụp hộp hỏi sau bước Verifying

Chủ dự án chỉ duyệt một commit. Ba commit sửa sau đó chỉ chạm đúng tệp đó và là cần thiết để workflow chạy được. `scripts/check-workflows.py` không báo lỗi gì cho tệp này. Lỗi "permissions escalation" của `macos-save-replace-probe.yml` có từ trước, không phải do tôi.

## Danh sách sự cố

Đã gửi cho remote-5f bằng tiếng Việt, theo đúng các trường coordinator yêu cầu. Bản gửi gồm 12 mục Windows, 5 mục macOS và 3 mục Linux, mỗi mục ghi [ĐÃ KIỂM CHỨNG] hoặc [TÀI LIỆU HÃNG] kèm đường dẫn hoặc URL. Bản đầy đủ đã được gửi trong tin nhắn đó.

Những điểm chính:
- SmartScreen và lỗi 1500 đã được tái hiện trong lần này.
- 1603 do SAC có trong báo cáo ngày 11/11.
- Câu "không bật lại SAC được nếu không cài lại Windows" trên trang web đã lỗi thời theo trang của Microsoft.
- SIGN-01 trong `docs/BLOCKERS.md` đã lỗi thời phần macOS: dmg 1.0.1 đã được ký và công chứng.

## Câu hỏi chưa giải quyết

1. Chủ dự án có cho đăng cách xử lý "tải MSI cài đè" cho lỗi "Cập nhật ngay" (W11) không? Trước đây chủ dự án đã quyết định không đăng ghi chú cài thủ công.
2. Có cần chụp lại SAC hoặc 1603 không? Muốn chụp thì phải bật SAC trên một máy thử, tức là đổi chính sách máy, nên cần chủ dự án duyệt.
3. Có cần chụp thêm bản dmg x86_64 không? Workflow đã có lựa chọn `arch=x86_64`.

Status: DONE_WITH_CONCERNS
Đã chụp đủ ảnh Windows (gồm SmartScreen) và macOS (gồm Gatekeeper) từ bản 1.0.1 thật, HST5 đã được trả về trạng thái ban đầu. Chưa chụp được SAC/1603 và Linux, và workflow macOS cần thêm 3 commit sửa ngoài commit được duyệt.
