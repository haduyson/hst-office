# Pha 06 — In, gắn kiểu tệp, chuyển giao HST Office, cập nhật, bộ cài (tháng 5–7)

## Bối cảnh
- HST PDF hiện tại nằm trong tiến trình HST Office. Nó dùng frame loader của LibreOffice, và có lối "Sửa trong HST Draw" chuyển tệp sang Draw rồi đóng cửa sổ xem (trợ giúp, mục 4).
- Ứng dụng mới là một chương trình riêng. Vì vậy cần một giao thức chuyển giao, và hai sản phẩm phải cùng tồn tại trên một máy.
- Kênh cập nhật của HST đã có (`docs/UPDATE_CHECK.md`, `docs/UPDATE_INSTALL.md`):
  - manifest có chữ ký Ed25519 tại `office.hasontech.vn/update/`, schema 2 có `installers`;
  - banner theo `docs/BANNERS.md`.

## Yêu cầu
**In (`hst-print`):**
- **Windows:**
  - hộp thoại hệ thống `PrintDlgEx`;
  - vẽ trang ra HDC: nếu chọn PDFium thì dùng `FPDF_RenderPage` lên HDC, ngược lại dùng ảnh 300 dpi qua `StretchDIBits`;
  - in hai mặt và khổ giấy lấy từ DEVMODE.
- **macOS:** `NSPrintOperation` với một view vẽ từng trang. Bảng in là của hệ thống.
- **Linux:** xdg-desktop-portal Print qua `ashpd` (MIT), gửi tệp PDF đã cắt đúng khoảng trang. Nếu không có portal thì dùng IPP/CUPS qua `lp`.
- **Tùy chọn:**
  - tất cả các trang, một khoảng trang, hoặc trang hiện tại;
  - co vừa trang hoặc giữ cỡ thật;
  - tôn trọng bit in (bit 3, và bit 12 cho in chất lượng cao).
- **Màu:** đúng (bài test màu đỏ thuần áp dụng cho cả bản in).

**Gắn kiểu tệp và chạy một phiên bản:**
- **Windows:**
  - ProgID `HASONTECH.HSTPDF.1`;
  - đăng ký Capabilities và RegisteredApplications; không ép làm ứng dụng mặc định, vì Windows 10/11 không cho phép;
  - trang chào lần đầu có nút mở Cài đặt → Ứng dụng mặc định;
  - ProgID không trùng ProgID của HST Office.
- **macOS:** `CFBundleDocumentTypes` cho `com.adobe.pdf`, `LSHandlerRank=Alternate`, bundle id `vn.hasontech.hstpdf`.
- **Linux:** `vn.hasontech.HstPdf.desktop` với `MimeType=application/pdf`.
- **Một phiên bản chạy:** mở tệp thứ hai thì gửi đường dẫn qua named pipe (Windows) hoặc Unix socket. Ứng dụng đang chạy mở tệp đó trong cửa sổ mới.

**Cùng tồn tại với HST Office:**
- Tên hiển thị:
  - ứng dụng mới là "HST PDF";
  - trình xem nằm trong HST Office cần đổi nhãn launcher, ví dụ "HST PDF (trong HST Office)", trong bản HST Office phát hành sau khi HST PDF mới ra. Hai biểu tượng không được trùng tên.
- **Bước "thanh ghi" phía HST Office** (việc riêng của đội HST Office, có trong lịch phát hành của họ):
  - thêm tùy chọn "Mở tệp PDF bằng": HST PDF (ứng dụng riêng, nếu đã cài) / trình xem trong HST Office / HST Draw;
  - nếu chọn ứng dụng riêng, frame loader gọi `hst-pdf <tệp>`.
  
  Bước này là thay đổi mỏng ở HST Office, không thuộc mã lõi mới. Người làm không cần đọc mã viewer.

**Giao thức chuyển giao "Sửa trong HST Draw":**
1. Tìm HST Office:
   - Windows: khóa registry của bộ cài HST Office [UNVERIFIED tên khóa; xác định bằng cách xem registry trên máy đã cài HST Office 1.0.3, không đọc diff bộ cài trong `patches/`];
   - macOS: `LSCopyApplicationURLsForBundleIdentifier`;
   - Linux: `/opt/hst-office1.0/program/soffice` hoặc `hst-office` trong `PATH`.
2. Nếu tệp đã ký: hỏi xác nhận "Sửa tệp đã ký sẽ làm mất chữ ký. Tiếp tục?".
3. Chạy `soffice --nologo --draw "<đường dẫn tuyệt đối>"`. Cờ `--draw` đã được kiểm mở đúng Draw 10/10 lần (`debugger-261114-0945`). Không truyền qua shell.
4. Thành công nghĩa là tiến trình chạy được và không thoát với lỗi trong 3 s. Khi đó đóng cửa sổ HST PDF đang xem tệp này.
5. Nếu chưa cài HST Office: nút bị mờ, chú thích "Cần cài HST Office".

Chiều ngược lại, HST Office gọi `hst-pdf [--page N] <tệp>`. Giao diện dòng lệnh này có phiên bản (`hst-pdf --protocol-version` trả về `1`).

**Cập nhật:**
- `hst-update` đọc manifest riêng `https://office.hasontech.vn/update/hst-pdf/latest.json` + `.sig`, cùng schema 2 và cùng công cụ ký `scripts/release/sign-update-manifest.py`.
- Có khóa Ed25519 riêng hay dùng chung là câu hỏi cho chủ sở hữu. Đề xuất dùng khóa riêng.
- Quy tắc kênh, SemVer, giới hạn 64 KiB, timeout 5 s, chỉ HTTPS tới `hasontech.vn`, "Cập nhật ngay" kiểm lại chữ ký và sha256: giữ đúng như HST Office.
- Bảng tin HST đọc `banners-online.json` schema 2 (`variants` 360/480/640/960 × 96) theo `de-xuat-chot-v3.md` mục 5.

**Bộ cài:**
- Windows: MSI dựng bằng `cargo-wix`, cài cho máy hoặc cho người dùng, ký Authenticode.
- macOS: dmg universal, ký và notarize.
- Linux: `.deb`, cài vào `/opt/hst-pdf`.
- Không telemetry. Chỉ kiểm cập nhật khi được bật, giống HST Office.

## Crate và quyền sở hữu
`hst-print`, `hst-platform`, `hst-update`, `xtask/package`, `packaging/{wix,macos,deb}` (pha 06). Thay đổi phía HST Office nằm trong repo `/home/office`, theo lịch phát hành của HST Office, không trong repo lõi.

## Các bước
1. In trên 3 hệ điều hành và test in ra tệp: Microsoft Print to PDF, CUPS-PDF, macOS "Lưu thành PDF".
2. Gắn kiểu tệp, chạy một phiên bản, giao diện dòng lệnh.
3. Chuyển giao sang HST Office, thử với HST Office 1.0.3 đã cài.
4. Cập nhật, banner.
5. Bộ cài, ký số, notarize; CI xuất gói.
6. Viết đặc tả bước thanh ghi cho đội HST Office và nộp vào backlog của họ.

## Kiểm tra
- **In ra PDF:** so ảnh với trang gốc, SSIM ≥ 0,95. Đúng khoảng trang, đúng hướng giấy.
- **In giấy thật:** in trên ít nhất 3 mẫu máy in của khách hàng (chủ sở hữu chọn).
- **Cài và gỡ:** cài, gỡ, nâng cấp trên máy sạch và trên máy đã có HST Office. Sau khi gỡ HST PDF, PDF vẫn mở được bằng HST Office. Không còn khóa registry hay tệp nào sót lại.
- **Chuyển giao:** mở được trong Draw; cửa sổ HST PDF đóng; tệp đã ký có cảnh báo. Thử với tên tệp có dấu, có khoảng trắng, đường dẫn UNC.
- **Cập nhật:** manifest sai chữ ký thì bị bỏ qua im lặng; manifest đúng thì hiện thông báo. Unit test dùng chung vector của `tests/unit/test_update_installer.py` (chuyển sang Rust).
- **Kích thước gói:** đạt ngưỡng S5.

## Rủi ro
| Rủi ro | Khả năng × tác động | Giảm thiểu |
|---|---|---|
| Hai sản phẩm giành kiểu tệp .pdf | Trung bình × Trung bình | Không ép mặc định; ProgID riêng; tùy chọn ở HST Office |
| Tên khóa cài HST Office khác nhau giữa các bản | Trung bình × Thấp | Dò nhiều nguồn (registry, App Paths, `PATH`); nếu không thấy thì cho người dùng tự chọn đường dẫn |
| Chứng thư ký mã Windows hoặc tài khoản Apple Developer chưa sẵn | Thấp × Cao | Dùng chung chứng thư HST Office đang dùng (câu hỏi cho chủ sở hữu) |

## Quay lui
- Gỡ ứng dụng sẽ trả lại liên kết .pdf cho ứng dụng trước đó (Windows tự xử lý qua ProgID; .desktop bị xóa).
- Bước thanh ghi phía HST Office có tùy chọn quay về trình xem trong HST Office.
- Bản cập nhật lỗi được thay bằng manifest trỏ về bản trước, có `critical: true`.
