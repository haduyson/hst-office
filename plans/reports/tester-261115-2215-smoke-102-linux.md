# Smoke test HST Office 1.0.2 trên Linux (VM103, Ubuntu 24.04.3)

**Ứng viên:** rc/1.0.2-batch5 @ 3f3a7555. Gói: `HSTOffice_1.0.2_Linux_x86-64.{deb,rpm,AppImage}` trong `/data/hst-agents/release-1.0.2-prep/artifacts/`. AppImage sha256 `b913ebc3…`, deb `9b247b47…`, rpm `3a393e86…`.

**Kết luận:** Phần cài đặt, nâng cấp, đối tượng nhúng Calc, mẫu .dotx, AppImage và rpm đạt. Hai điểm cần xem trước khi phát hành: (a) đối tượng nhúng Impress chưa được xác minh; (b) hộp Giới thiệu chưa kiểm trên giao diện, và có chuỗi `26.8.1.1` trong cấu hình và trong thư viện. Các mục 4, 6, 7, 8 chỉ kiểm được mức tĩnh hoặc UNO, chưa chạy giao diện. Mục 6 và 7 phải chạy lại trên bản dựng lại theo chỉ đạo của coordinator.

## Bảng 9 mục

| # | Mục | Kết quả | Bằng chứng |
|---|-----|---------|------------|
| 1 | Cài mới 1.0.2 | ĐẠT | Sau khi purge, `apt install ./HSTOffice_1.0.2…deb` thoát 0, `hst-office 1:1.0.2-1` đã cài. Có 9 launcher `vn.hasontech.hstoffice-*.desktop`. Writer, Sheets, Slides mở dưới Xvfb `:102`, mỗi cửa sổ vẽ được và tiến trình dừng sạch. Ảnh xwd khác nhau theo từng app; chưa xem trực quan vì VM không có công cụ chuyển xwd sang PNG. Log: `/data/hst-test/smoke-102/logs/08-fresh-install-102.log` (đã dọn sau khi kiểm). |
| 2 | Nâng cấp từ 1.0.1 và chặn hạ cấp | ĐẠT | 1.0.1 → 1.0.2 bằng `apt install ./…`: thoát 0, không lỗi. `soffice --version` = `HST Office 1.0.2 680(Build:1)`. Profile giữ nguyên: 135 tệp trước và sau nâng cấp, khác biệt 0, marker profile còn nguyên. Hạ cấp không cờ bị từ chối: exit 100, "Packages were downgraded and -y was used without --allow-downgrades". Hạ cấp có `--allow-downgrades` thì thành công (exit 0), rồi nâng lại 1.0.2 thành công. |
| 3 | Đối tượng nhúng Calc trong Writer (.odt, .docx) | ĐẠT cho Calc; Impress CHƯA XÁC MINH | Script `/tmp/claude-0/-home-office/9b7a3a59-b584-43cf-95a7-4b248497ec7a/scratchpad/release-1.0.2-prep/linux/embed-roundtrip.py`. Hai lần chạy trên 1.0.2, cả .odt và .docx: sau khi lưu, đóng, mở lại, đối tượng nhúng vẫn có A2 = "Doanh thu", B2 = 1250.5, B3 = 430.25, công thức B4 = 1680.75. soffice vẫn sống sau mỗi lần lưu. **Đối chứng 1.0.1:** .odt mở lại thì đối tượng nhúng không có component (`'NoneType' object has no attribute 'supportsService'`), dữ liệu mất. .docx lưu thì soffice abort, Signal 6, `DisposedException: Binary URP bridge disposed during call`. Lỗi 1.0.1 được tái hiện và 1.0.2 đã sửa cho Calc. Impress: CLSID đoán `9176D3B2-…` không tạo được đối tượng, lỗi rỗng; không tìm được CLSID đúng trong mã nguồn hay tài liệu công khai nên chưa xác minh. |
| 4 | Lề trang (Thiết lập trang, menu Lề) | BỎ QUA (chưa chạy giao diện) | Tĩnh: `swriter/ui/notebookbar.ui` có `boxMargin`, `btnLayoutMargin`. Không tìm thấy id menu các mức Bình thường/Hẹp/Vừa/Rộng, nên chưa kết luận. Cần chạy `check-backstage-print-margins.py` trên giao diện. |
| 5 | Nhập mẫu .dotx | ĐẠT (mức UNO) | Script `template-roundtrip.py`: lưu Writer thành `MS Word 2007 XML Template` (.dotx), mở bằng `AsTemplate=True` thì được tài liệu mới không có đường dẫn, chứa đúng nội dung mẫu. Chưa kiểm hộp Tệp ▸ Mẫu ▸ Nhập trên giao diện. |
| 6 | Menu ▾ và KeyTips | BỎ QUA chạy giao diện; **PHẢI CHẠY LẠI TRÊN BẢN DỰNG LẠI** | Tĩnh: có menu `Menu HstLayoutAlign` (Căn chỉnh), `Menu HstLayoutRotate` (Xoay), `Menu HstReviewAccept` và `Menu HstReviewReject` (Chấp nhận/Từ chối) trong Writer. Calc có `Menu HstDataAnalysis`. Writer có 22 `ManagedMenuButton` trong notebookbar.ui. Chưa kiểm KeyTips Alt và việc nút ▾ có mở đúng menu. |
| 7 | F1 trợ giúp | BỎ QUA chạy giao diện; **PHẢI CHẠY LẠI TRÊN BẢN DỰNG LẠI** | Tĩnh: `share/extensions/hst-vietnamese-tools/help/` có 94 tệp trong 1.0.2, so với 65 trong 1.0.1. Có 29 tệp mới, gồm `index.html`, `van-ban-trang-in.html`, `bang-tinh-in.html`, `trich-dan.html`, `tron-thu.html`. Gói không có trợ giúp LibreOffice gốc. Chưa kiểm F1 có mở đúng trang cục bộ không, và chưa kiểm liên kết nội bộ. |
| 8 | Banner bộ 7 thương hiệu | CHƯA XÁC MINH trên giao diện | Dữ liệu `share/extensions/hst-vietnamese-tools/data/banners.json` và `banners/brands.json` đều có đủ 7 id: hasontech, aios, echatbot, zalo-mini-app, hst-seo, hst-post, ai-de-lam. Chưa xác nhận banner hiển thị trên dải lệnh. |
| 9 | Phiên bản hiển thị | CHƯA XÁC MINH hộp Giới thiệu; `--version` ĐẠT | `soffice --version` = 1.0.2 (đạt). UNO đọc `org.openoffice.Setup/Product`: `ooName` = "HST Office", `ooSetupVersion` = "26.8", `ooSetupVersionAboutBox` = "26.8.1.1". Patch `hst-hide-engine-version.patch` thay phiên bản Giới thiệu bằng hằng `HST_RELEASE`, và `libmergedlo.so` có chuỗi "1.0.2", nên Giới thiệu có khả năng hiện 1.0.2. Chưa xác nhận trên giao diện. Ngoài ra `libmergedlo.so` có chuỗi "LibreOffice 26.8.1.1 denylistedbackend", chưa rõ có hiện cho người dùng không. |

## AppImage (mục 3 của brief)

- `--appimage-extract-and-run --version` và chạy trực tiếp (FUSE có sẵn): cả hai đều in `HST Office 1.0.2 680(Build:1)`.
- Chuyển đổi headless .odt → .docx với HOME tạm: thoát 0, tạo đủ tệp.
- Mở Writer với tài liệu dưới Xvfb: cửa sổ vẽ được, tiến trình còn sống sau 30 giây, dừng sạch khi kết thúc.

Kết quả: ĐẠT. Script: `/tmp/claude-0/-home-office/9b7a3a59-b584-43cf-95a7-4b248497ec7a/scratchpad/release-1.0.2-prep/linux/appimage-gui-writer.sh`.

## rpm (chạy trên dev server, container fedora:42)

Chạy `tests/runtime/check-rpm-install.sh` trong `/home/wt-release-102` với đầu ra ở `/data/hst-agents/release-1.0.2-prep/rpm-check/out`, không ghi vào repo. Kết quả thoát 0, tất cả PASS: cài, vendor HASON TECH, `rpm -V` sạch, không có tệp tên libreoffice, launcher và icon của 4 ứng dụng, mở và lưu .docx/.xlsx có tiếng Việt, khởi động GUI dưới Xvfb 25 giây, cài lại bằng `rpm -U --replacepkgs`, gỡ sạch và giữ tài liệu người dùng. Log: `/data/hst-agents/release-1.0.2-prep/rpm-check/run.log`. Lưu ý: gói rpm không có chữ ký (`Signature: (none)`), không có RPM_KEY.

## Dọn dẹp VM103

- Xvfb `:102` đã dừng. Không còn tiến trình soffice nào.
- Đã cài thêm 109 gói qua apt: Xvfb và phụ thuộc, x11-apps, HST Office 1.0.1 và 1.0.2 cùng phụ thuộc. Đã mô phỏng purge trước khi thực hiện, thấy đúng 109 gói, không gói ngoài danh sách. Đã purge, và `dpkg -l` sau khi dọn trùng với trạng thái ban đầu (diff rỗng). Danh sách: `/tmp/claude-0/-home-office/9b7a3a59-b584-43cf-95a7-4b248497ec7a/scratchpad/release-1.0.2-prep/linux/packages-added-by-smoke.txt`.
- Thư mục `/data/hst-test/smoke-102/` còn log, script, `.hst-owner`, 228 KB. Đã xóa các gói .deb, AppImage, profile và thư mục tạm.
- Apt cache có thể còn tệp .deb đã tải (`/var/cache/apt/archives`). Không chạy `apt-get clean` để tránh ảnh hưởng máy build.

## Vấn đề và lỗi tái hiện

1. **Đối tượng nhúng Impress chưa xác minh.** Tái hiện: chạy `embed-roundtrip.py` với CLSID của Impress; `impress_before_save` có lỗi rỗng. Cần tìm CLSID đúng trong mã nguồn đầy đủ hoặc chèn trình chiếu bằng giao diện.
2. **Chuỗi phiên bản engine.** `ooSetupVersionAboutBox` = 26.8.1.1 nằm trong `share/registry/main.xcd`. Cần chạy Giới thiệu trên giao diện để xác nhận không hiện 26.8.1.1 và chuỗi "LibreOffice 26.8.1.1 denylistedbackend" trong `libmergedlo.so` không hiện cho người dùng.
3. **Cảnh báo khởi tạo Python.** Mỗi lần chạy python đi kèm đều in "Could not find platform independent libraries <prefix>". Không ảnh hưởng chức năng đã kiểm, nhưng là nhiễu trong log.
4. **Sai sót của tôi khi dọn dẹp.** Lệnh dọn dẹp đã xóa các tệp JSON kết quả của thử nghiệm nhúng và log mở ứng dụng. Các giá trị đã kiểm được nêu trong bảng ở trên.

## Đề xuất

1. Chạy lại mục 6 và 7 trên bản dựng lại (theo chỉ đạo coordinator), kèm hộp Giới thiệu và F1 trên giao diện.
2. Thêm kiểm tra Impress nhúng khi có CLSID đúng.
3. Chạy `check-backstage-print-margins.py` và `check-banner-everywhere.py` khi có pyatspi, xdotool và tài khoản build, để xác nhận mục 4 và 8.

## Câu hỏi chưa giải quyết

- CLSID đúng của Impress trong nhúng Writer là gì?
- Chuỗi "LibreOffice 26.8.1.1 denylistedbackend" có hiện cho người dùng ở hộp thoại nào không?
- Hộp Giới thiệu trên 1.0.2 hiện chuỗi nào?
- F1 có mở đúng `index.html` cục bộ không, và các liên kết trong trang trợ giúp có hợp lệ không?

Status: DONE_WITH_CONCERNS
Summary: Cài đặt, nâng cấp, chặn hạ cấp, nhúng Calc (ODT/DOCX), mẫu .dotx, AppImage và rpm đạt. Impress nhúng, Lề trang, menu/KeyTips, F1, banner và hộp Giới thiệu chưa xác minh trên giao diện, và mục 6–7 cần chạy lại trên bản dựng lại.
