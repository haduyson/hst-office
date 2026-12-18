# Pha 4a: HST PDF xem trước PDF trong trình quản lý tệp

Nhánh `feat/pdf-preview-1.0.3` (worktree `/home/wt-103-pdfpreview`), đã push, đầu nhánh `44da0390`. Cập nhật ngày 18/11/2026, giờ Sài Gòn.

## Kết luận

- **Windows: XONG và đã kiểm trên HST5.**
  - Khung xem trước (Preview pane) hiện mọi trang và cuộn được.
  - Ảnh thu nhỏ (thumbnail) là trang 1 của tệp.
  - Cả hai dùng `pdfiumlo.dll` có sẵn trong bộ cài. Thêm đúng một DLL 200 KB.
  - Không chiếm trình xem PDF khác. Gỡ cài sạch.
- **macOS: không cần làm.** Finder và Quick Look đã sẵn có xem trước và thumbnail PDF.
- **Linux: không đóng gói thumbnailer.** Chủ sở hữu đã chọn phương án (A) ngày 18/11: dùng thumbnail PDF sẵn có của hệ thống.

## Windows

**Hiện trạng trước khi làm** (đo trên HST5, Windows 11 26200):
- Ứng dụng PDF mặc định (UserChoice) là `MSEdgePDF`.
- Edge đăng ký "Microsoft PDF Previewer" `{3A84F9C2…}` ở `HKCR\.pdf\ShellEx`.
- **Không có** thumbnail provider nào cho PDF.

**Explorer tra handler theo thứ tự nào** (đo bằng `AssocQueryString` với khóa HKCU tạm, đã xóa sau khi đo):
1. ProgID của UserChoice.
2. `.pdf\ShellEx`.
3. `SystemFileAssociations\.pdf\ShellEx`.

`HSTOffice.Pdf\ShellEx` không được dùng khi người dùng đã chọn Edge.

**Gốc của yêu cầu**: Windows chỉ có trình xem PDF của Edge, không có thumbnail PDF. Nếu chọn HST PDF làm mặc định, Explorer vẫn dùng trình xem của Edge (vì `HSTOffice.Pdf` không có ShellEx), hoặc không hiện gì nếu máy không có trình xem PDF nào.

**Cách làm**: bản vá `hst-pdf-explorer-preview.patch`, nối vào cuối `series`.

- **DLL mới `program\shlxthdl\hstpdfpreview.dll`**, thuộc tính năng tùy chọn "Windows Explorer extensions":
  - **Preview handler** (chạy trong `prevhost.exe`):
    - các trang xếp dọc, vừa bề rộng khung;
    - cuộn bằng thanh cuộn, con lăn chuột và các phím PgUp, PgDn, Home, End, mũi tên;
    - theo màu nền và màu chữ của khung;
    - bộ nhớ đệm giữ 6 trang;
    - tệp hỏng hoặc có mật khẩu thì hiện thông báo (tiếng Việt hoặc tiếng Anh, theo ngôn ngữ giao diện).
  - **Thumbnail provider**: dựng trang 1. Windows chạy nó trong tiến trình cách ly, không chạy trong `explorer.exe`.
  - Cả hai đọc tệp qua `IStream` và nạp `..\pdfiumlo.dll` lúc chạy. Không khởi động office.
- **Đăng ký trong MSI** (`registryitem_hstpdfpreview.scp`, cộng thêm các dòng AppSearch, RegLocator, Property):
  - CLSID riêng: `{6058E664…}` cho preview (AppID của prevhost), `{61440647…}` cho thumbnail. Có thêm mục `PreviewHandlers` và `Approved`.
  - ShellEx trên ProgID **của HST** là `HSTOffice.Pdf`: chỉ có tác dụng khi người dùng chọn HST PDF làm mặc định.
  - Dự phòng ở `SystemFileAssociations\.pdf\ShellEx`: mỗi giá trị nằm trong một component riêng, điều kiện là `NOT …SLOT OR …SLOT=…CLSID`. Chỗ đó đã có giá trị của chương trình khác thì không ghi, và khi gỡ cũng không xóa.
  - **Không đụng** `.pdf\ShellEx` (Edge, Adobe) hay ProgID của chương trình khác.
- **Người dùng thấy gì sau khi cài**:
  - Thumbnail PDF có ngay, vì chỗ đó trước đây trống.
  - Khung xem trước là của HST nếu chọn HST PDF làm mặc định. Nếu Edge hay Adobe là mặc định thì giữ trình xem của họ. Trên máy không có trình xem PDF nào thì là của HST.

**Hook và mã HST** (theo quy tắc thin-hook):
- Hook: **9 dòng trong 6 tệp LibreOffice**:
  - `Repository.mk`, `shell/Module_shell.mk`, `scp2/InstallModule_winexplorerext.mk`: mỗi tệp 1 dòng;
  - `AppSearc.idt`, `RegLocat.idt`, `Property.idt`: mỗi tệp 2 dòng.
- Mã HST: **1476 dòng trong 10 tệp mới**, header `LicenseRef-HST-Proprietary`:
  - thư mục `shell/source/win32/hstpdfpreview/` (7 tệp và `.def`);
  - `shell/Library_hstpdfpreview.mk`;
  - `scp2/source/winexplorerext/registryitem_hstpdfpreview.scp`.
- Không chép mã LibreOffice: chỉ gọi API công khai của PDFium và Win32/COM.

**Kiểm thử**:
- `scripts/check-msi-pdf-preview.py --msi`: kiểm bảng của MSI. Unit test `tests/unit/test_check_msi_pdf_preview.py` có 8 ca, đạt. Chạy trên MSI của build `q261118-115027-882f`: 0 lỗi.
- Lõi dựng trang `pdfdocument.cxx` chạy thử với `libpdfiumlo.so` của bản 1.0.2: đạt (3 trang dựng đúng vị trí, tệp hỏng báo Invalid).
- `tests/runtime/check-windows-pdf-preview.ps1` (chạy qua SSH, các chế độ Snapshot, Installed, Removed) và `check-windows-pdf-preview-explorer.ps1` (chạy trong phiên console, mở cửa sổ Explorer thật). Cả hai dùng chung `pdf-preview-fixture.ps1`.

**Build**:
- `q261118-103747-dd3f`: lỗi biên dịch. Nguyên nhân là kiểu ANSI của `IDC_ARROW`, đã sửa ở `bc171471`.
- `q261118-111842-2311`: xanh.
- `q261118-115027-882f` (`7f286caf`, bản sau khi tách tệp theo thin-hook): xanh. Đây là bản đã kiểm trên HST5.

**Kết quả trên HST5** (giữ console lock từ 13:24 đến khoảng 13:45; ảnh ở `/data/hst-agents/pdfpreview-103/shots/`):
1. Cài nâng cấp từ 1.0.2: exit 0. Chế độ `Installed` đạt 0 lỗi, gồm:
   - registry đủ, `.pdf\ShellEx` của Edge giữ nguyên;
   - thumbnail 181×256, cả gọi trực tiếp lẫn qua shell, đúng trang 1;
   - preview: phạm vi cuộn 1998 px cho 3 trang; Page Down cuộn 660 px, con lăn 780 px; cuộn đến cuối thì thấy trang 3;
   - `Unload` nhả tệp; tệp hỏng hiện thông báo.
2. Explorer thật, Edge là mặc định:
   - thumbnail là trang 1 do HST dựng (Windows tự gắn biểu tượng Edge ở góc);
   - khung xem trước vẫn là của Edge, **không bị chiếm**;
   - ảnh: `explorer/edge-preview.png`.
3. Explorer với khóa HKCU tạm trỏ preview `.pdf` về HST, giả lập máy không có trình xem của Edge:
   - Explorer nạp `HSTOfficePdfPreview` trong `prevhost`;
   - 12 nấc con lăn cuộn sang trang 2 và 3;
   - ảnh: `explorer/hst-preview-scrolled.png`;
   - khóa HKCU đã xóa.
4. Gỡ cài: exit 0, DLL đã xóa. Chế độ `Removed` đạt 0 lỗi: mọi giá trị trở về đúng ảnh chụp trước khi cài, các CLSID và mục `Approved` đã mất.
5. Ghi sẵn một thumbnail provider giả `{11111111…}` vào `SystemFileAssociations\.pdf` rồi cài: giá trị giả được giữ, HST chỉ ghi vào chỗ preview đang trống. Gỡ: giá trị giả vẫn còn. Đã xóa giá trị giả sau khi thử.
6. Đã cài lại bản đang có trên HST5 trước khi thử (`q261118-101420-a465`, của updater-103), xóa các bản sao MSI và nhả lock.

## macOS

Finder và Quick Look đã có xem trước nhiều trang và thumbnail PDF (dùng PDFKit). `QLSupportedContentTypes` không nhận những UTI hệ thống như `com.adobe.pdf` (Apple Developer Forums, luồng 745820). Vì vậy một `.appex` chỉ thêm việc ký và notarise mà không được dùng. Không thay đổi gì cho macOS, nên không chạy CI macOS. **Chưa kiểm bằng giao diện trên máy Mac thật**: kết luận dựa trên tài liệu và hành vi đã biết của macOS.

## Linux

Các số đo dưới đây lấy trên gói 1.0.2.
- Nautilus và Nemo chạy thumbnailer trong bubblewrap. Sandbox chỉ gắn `/usr`, một phần `/etc` và tệp đầu vào; **không có `/opt`** (theo mã nguồn `gnome-desktop-thumbnail-script.c`). HST cài ở `/opt/hst-office1.0`, nên trình dựng ảnh dùng `libpdfiumlo.so` ở đó không chạy được.
- Muốn đặt dưới `/usr` thì phải chép theo các thư viện, tổng **khoảng 40 MB**:
  - `libpdfiumlo` 4,9 MB;
  - `libicuuc` 2,2 MB;
  - `libicudata` 33 MB;
  - `liblcms2` 0,4 MB.
- Khi có nhiều thumbnailer, gnome-desktop dùng cái được đọc trước. Trong cùng một thư mục thì thứ tự không xác định. Đặt ở `/usr/local/share` thì luôn thắng, tức là chiếm chỗ của evince hay papers.
- Các bản phổ biến đã có thumbnail PDF sẵn:
  - Ubuntu: evince hoặc papers;
  - Mint: xreader;
  - Kubuntu: kdegraphics-thumbnailers;
  - KDE chỉ dùng tệp `.thumbnailer` khi người dùng tự bật.
- Đã thử trong container `ubuntu:24.04`: bwrap không tạo được namespace nếu container không có đặc quyền, nên chưa thử được Nautilus thật. Tôi không chạy container đặc quyền.

## Ghi chú

- Cây `/data/hst-upstream/libreoffice-26.8.3.1` (chỉ đọc, tưởng là bản gốc) **đã bị áp một phần các bản vá**: `apply-patches.sh --check` báo "inconsistent tree: hst-ribbon-mockup-draw.patch". Tôi giải nén lại từ tarball các thư mục cần dùng.
- Va chạm lock trên HST5 lúc 13:24: script của tôi chỉ ghi lock khi `Test-Path` thấy chưa có tệp, và vòng kiểm trước đó báo lock trống lúc 13:24:13. Điều phối viên cho biết ribbon-103 đã ghi lock lúc 13:14:37. Tôi đã chép lại các bước sau, kiểm nội dung lock là của mình trước mỗi bước. Chưa rõ vì sao lần kiểm lúc 13:24:13 không thấy lock của ribbon.
- CI: đã thêm `check-msi-pdf-preview.py --msi` vào `windows-smoke.yml`, cạnh các bước check-msi khác (commit `44da0390`). Chạy trên MSI `q261118-115027-882f`: 0 lỗi; `check-workflows.py` và Windows preflight đạt. Các bước kiểm cũ (coexist, no-cli, upgrade) chạy trên MSI mới cũng 0 lỗi.
- Thư mục nháp đã dọn, còn 756 KB (script, harness, ảnh chụp).

## Quyết định của chủ sở hữu (18/11)

1. **Linux**: chọn phương án (A), không đóng gói thumbnailer, dùng thumbnail PDF sẵn có của hệ thống. Đã chốt.
   - Các phương án không chọn: (B) chuyển pdfium/ICU/lcms2 sang `/usr/lib` (đổi bố cục gói, rủi ro cao); (C) chép theo thư viện vào `/usr` (thêm khoảng 40 MB).
2. **Windows**: giữ phần dự phòng ở `SystemFileAssociations\.pdf`, để có thumbnail PDF cả khi Edge là trình xem mặc định. Đã chốt.
3. **Hạn chế đã biết, chấp nhận**: nếu sau khi cài HST, một chương trình khác ghi đè đúng giá trị dự phòng của HST, thì khi gỡ HST, MSI vẫn xóa giá trị đó. Đây là cách Windows Installer quản lý registry; trường hợp này hiếm.

## Blockers

Không còn.

Status: DONE
Summary: Windows đã có thumbnail và khung xem trước PDF nhiều trang, cuộn được, dùng pdfium của HST (thêm 200 KB), không chiếm trình xem của Edge. Cài, gỡ và trường hợp đã có handler khác đều đã kiểm trên HST5 (build q261118-115027-882f). Bước kiểm MSI đã có trong windows-smoke CI. macOS không cần làm. Linux không đóng gói (chủ sở hữu chọn phương án A).
Concerns/Blockers: Chưa kiểm bằng giao diện trên máy Mac thật. Cây `/data/hst-upstream/libreoffice-26.8.3.1` đã bị áp bản vá, cần người phụ trách dựng lại. Hạn chế đã biết về MSI xóa giá trị dự phòng khi gỡ đã được chủ sở hữu chấp nhận.
