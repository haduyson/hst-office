# Hộp báo lỗi khởi động khi bootstrap/URE hỏng (1.0.5), 02/12/2026

## Kết quả

Nhánh `fix/bootstrap-error-dialog-1.0.5` (đã đẩy lên origin, chưa gộp, VERSION giữ nguyên). Trên Windows, khi URE_BOOTSTRAP trỏ tới tệp không tồn tại, Office không còn sập `0xc0000409` mà không báo gì. Thay vào đó, Office hiện hộp MessageBox song ngữ, ghi stderr và log rồi thoát mã 77. Chạy headless thì chỉ ghi stderr và log, sau đó thoát 77. Linux (gtk3) cho kết quả giống hệt.

Commit:
- `8a1ea0b7`: patch mới `hst-desktop-bootstrap-error-message.patch`, nằm cuối `series`, cùng bài kiểm thử `tests/runtime/check-bootstrap-error-message.py`.
- `767db357`, `b4071c9a`: hai lần sửa phần gtk trong cùng patch (lý do ở mục "Phát hiện thêm").

## Nội dung patch

- `desktop/source/app/app.cxx`:
  - Bọc các bước kiểm tra safe mode và các lệnh `officecfg::…::get()` đầu tiên của `Desktop::Init` trong try/catch.
  - Lỗi khi tạo service manager trước đây gọi `HandleBootstrapErrors` rồi `std::abort()`. Hàm đó cần chuỗi dịch, tức là cần cấu hình, nên nay chuyển sang `HstStartupFailure`.
  - `HstStartupFailure` dựng thông báo tiếng Việt và tiếng Anh viết cứng: nêu tệp khởi động hỏng hoặc thiếu, khuyên cài lại, khuyên xóa URE_BOOTSTRAP nếu biến này đang được đặt, kèm chi tiết ngoại lệ. Thông báo được ghi vào stderr và vào log HST `<UserInstallation>/user/hst-office/hst-office.log` với dạng `<UTC> ERROR startup: …`, theo cùng định dạng với `hst-pdf-sign-failure-detail.patch`.
  - Nếu không chạy `--headless`, hàm gọi `Application::ShowNativeErrorBox`. Sau đó tiến trình `_exit(EXITHELPER_FATAL_ERROR)`, tức mã 77.
  - Toàn bộ đường xử lý này không dùng dịch vụ UNO hay chuỗi dịch nào.
- `vcl/unx/gtk3/gtksys.cxx`: nếu gtk chưa được khởi tạo, `ShowNativeMessageBox` tự mở display bằng `gtk_init_check`. Nếu không có display thì bỏ qua hộp, vì stderr đã có thông báo.
- Chuỗi song ngữ được viết thẳng trong C++. Cơ chế `.hrc`/`.po` mà các patch khác dùng phụ thuộc vào cấu hình, mà cấu hình chính là thứ đang hỏng.

## Phát hiện thêm (Linux)

Gọi hộp báo lỗi gốc từ `Desktop::Init` trên gtk3 vẫn sập. Lúc đó gtk chưa được khởi tạo, vì việc này chỉ diễn ra ở `AfterAppInit`, sau Init. Kết quả là `Gtk-ERROR … without a display connection`. Gọi `EnsureInit` cũng không giúp được, vì nó đọc tên sản phẩm từ cấu hình (`X11Helper::getFrameClassName` → `ConfigManager::getProductName`), cấu hình ném ngoại lệ lần nữa và chương trình rơi vào terminate (đã xác nhận bằng gdb). Vì vậy bản sửa chỉ mở display.

## Kiểm thử

Bài kiểm thử tự động `tests/runtime/check-bootstrap-error-message.py` có 8 kiểm tra, chạy headless với profile mới. Khi URE_BOOTSTRAP trỏ tới tệp thiếu: thoát mã 77, stderr có thông báo tiếng Việt, tiếng Anh, gợi ý về URE_BOOTSTRAP và chi tiết ngoại lệ, log có mục ERROR, và không sinh ra PDF. Sau đó dùng lại đúng profile đó với môi trường sạch, lệnh `--convert-to pdf` vẫn chạy đạt.

| Nền tảng | Bản build | Trước khi sửa | Sau khi sửa |
|---|---|---|---|
| Linux headless | before: `q261202-200805-3a45`; after: `q261202-221812-e157` (commit cuối) | 6/8 FAIL, exit 134 (`terminate … DeploymentException`) | 8/8 PASS |
| Windows HST3 headless, `soffice.exe`, ảnh `msiexec /a` | before: `q261202-185432-5d36`; after: `q261202-210232-1d4c` (commit `8a1ea0b7`; các commit sau chỉ sửa tệp gtk, Windows không biên dịch tệp này) | 6/8 FAIL, exit `0xc0000409` | 8/8 PASS (stderr đi qua được launcher) |
| Windows HST3 có giao diện, phiên console, giữ cả hai khóa | như trên | Không có cửa sổ nào trong 40 s, exit `0xc0000409`, không có log | Hộp `HST Office - Lỗi khởi động / Start-up error` (#32770), nội dung song ngữ đúng, bấm OK thì exit 77, log có mục ERROR. Ảnh: `assets/bootstrap-error-win-hst3-after.png` |
| Linux gtk3 trên Xvfb | after cuối | exit 133 hoặc 134 (Gtk-ERROR) | Hộp hiện đủ nội dung, bấm OK thì exit 77. Ảnh: `assets/bootstrap-error-linux-gtk3-after.png` |

Ghi chú: trong lượt thử giao diện, hộp nằm sau Explorer. Nguyên nhân là tác vụ lập lịch chạy ẩn nên không có quyền đưa cửa sổ lên trước; script thử phải tự đưa hộp lên trên cùng để chụp ảnh. Khi người dùng tự mở Office thì launcher có quyền này.

## Dọn dẹp

- HST3:
  - Khóa console `C:\hst-test\console-lock.txt` (nội dung `fullstack-bootstrap-error …`) và khóa desktop-lock (`C:\hst-test\ui-audit\desktop.lock`) đều đã nhả. Khi nhả, khóa console trống.
  - Đã xóa `D:\hst-test\bootdlg` (hai ảnh cài kiểu quản trị, MSI, profile) và `C:\hst-test\bootdlg`. Đã xóa các script tôi đẩy lên dưới `C:\hst-test\ps`.
  - Không còn soffice nào từ ảnh của tôi. Bản HST Office đã cài trên máy không bị động tới.
- Máy chủ: đã xóa worktree `/home/wt/bootstrap-error-dialog` và `/data/hst-agents/fullstack-bootstrap-error`. Xvfb `:93` do tôi khởi động đã dừng.

Status: DONE_WITH_CONCERNS
Summary: Patch `hst-desktop-bootstrap-error-message.patch` (nhánh `fix/bootstrap-error-dialog-1.0.5`) thay cú abort im lặng bằng hộp báo lỗi gốc song ngữ, kèm stderr, log HST và mã thoát 77. Kiểm thử tự động đạt 8/8 trên Linux và trên Windows HST3, còn trước khi sửa thì sập. Đã kiểm bằng tay hộp thoại trên Windows (HST3) và trên gtk3.
Concerns:
- Chưa thử trên macOS (NSRunAlertPanel, có thể cần NSApp đã sẵn sàng) và plugin gen/X11 (hộp của nó là dialog VCL, có thể cần cấu hình). Hai trường hợp này vẫn có stderr và log trước khi hộp hiện.
- Trên Linux, splash của `oosplash` vẫn hiển thị cạnh hộp báo lỗi cho tới khi bấm OK.
- `C:\hst-test\ps\desktop-lock.ps1` trên HST3 do tôi đẩy lên (bản từ `/root/tester-hst4`) và tôi để lại. Tôi không chắc tệp đã có ở đó từ trước hay chưa, và nó là hạ tầng khóa dùng chung.
- Patch sửa `app.cxx`, nên khi gộp có thể đụng các nhánh 1.0.5 khác cũng thêm patch vào cuối `series` (chỉ xung đột thứ tự dòng).
