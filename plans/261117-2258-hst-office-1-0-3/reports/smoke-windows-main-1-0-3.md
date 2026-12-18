# Smoke Windows 1.0.3 từ GitHub Actions run 44930115792 (HST3)

Ngày 22/11/2026, giờ Asia/Saigon (03:47 đến 04:31). Kết luận: **ĐẠT** cho toàn bộ mục smoke, kèm vài lưu ý ở mục 4 và 5. Ảnh About đã chụp, phiên bản hiển thị là 1.0.3.

## 1. Kết luận

- MSI từ run 44930115792 (commit `3690dce0`, đầu `origin/main`) đúng tên, SHA256 khớp SHA256SUMS, ProductVersion 1.0.3.10000, UpgradeCode khớp 1.0.2.
- Cài đè lên 1.0.2 trên HST3: EXIT=0. Đăng ký và `soffice.exe` đều báo 1.0.3.
- Hộp Giới thiệu (Trợ giúp, Giới thiệu) hiển thị **"Phiên bản: 1.0.3 (X86_64)"**. Giá trị `ooSetupVersionAboutBox=26.8.3.1` lần trước chỉ là cấu hình nền, không phải chuỗi người dùng thấy.
- Tự động lưu .docx hoạt động: tệp được ghi 31 giây sau lần sửa.
- Mở, lưu, mở lại .xlsx và .pptx đều đúng nội dung. Xuất PDF thành công cả hai, PDF có Producer "HST Office 1.0.3 (X86_64)".
- Đã gỡ 1.0.3, cài lại 1.0.2, khôi phục hồ sơ. Hash 5667 tệp cài đặt khớp trạng thái gốc (DIFF=0). Đã xoá thư mục tạm, khoá console đã trả (FREE).

## 2. Tệp và thuộc tính MSI

Lệnh: `gh run download`, `sha256sum -c`, `msiinfo export <msi> Property`.

| Mục | Giá trị |
|---|---|
| Đường dẫn | `/data/hst-release/1.0.3/windows-main/HSTOffice_1.0.3_Win_x86-64_en-US_vi.msi` |
| Artifact | `hst-office-windows-msi-44930115792` (250.032.420 byte) |
| Kích thước MSI | 254.996.480 byte |
| SHA256 | `ee5329bc36899860efe9b9ba0013b7785c1af53dfa07ff899ef8f3ddb31e6593` |
| SHA256SUMS | Khớp (`sha256sum -c`: OK) |
| SHA256 trên HST3 | Khớp, sau khi đẩy qua SSH (`D:\hst-test\win-verify\HSTOffice_1.0.3_Win_x86-64_en-US_vi.msi`) |
| ProductName / ProductVersion | HST Office 1.0.3 / 1.0.3.10000 |
| UpgradeCode | `{A1751BCB-2603-4428-A5DE-419B438ECFBC}`, khớp 1.0.2 |
| ProductCode | `{F40CE6D1-F3D5-407A-87FF-3990B566EF2D}` (1.0.2 trên HST3: `{FDC1375E-DBC3-4EC5-B542-AA97FF22583C}`) |
| Manufacturer | HASON TECH |

Thời gian tải artifact: khoảng 28 phút (03:48 đến 04:17), nhanh hơn lần trước (44 phút).

## 3. Kết quả từng mục trên HST3

Máy HST3 (192.168.1.123), tài khoản kiemtra, console Active. Không đụng HST1, HST4, HST5, USB token, máy in, driver. Xác thực bằng khoá SSH.

Khoá console (`C:\hst-test\console-lock.txt`), mỗi lượt dưới 20 phút:

| Lượt | Giờ (+07) | Việc làm | Kết quả |
|---|---|---|---|
| 1 | 04:17:59 đến 04:19:09 | Sao lưu 1.0.2 (MSI, 992 tệp hồ sơ, băm 5667 tệp), DPI | ROLLBACK_MSI_VERSION=1.0.2.10000, HASHES_1.0.2=5667, DPI_BEFORE=96 |
| 2 | 04:19:24 đến 04:28:06 | Cài đè, kiểm, chạy UI (autosave, formats, About), kéo mẫu về, nhả khoá | Xong. Runner báo EXIT=93, xem mục 4 |
| 3 | 04:28:31 đến 04:31 | Gỡ 1.0.3, cài 1.0.2, khôi phục hồ sơ, so hash, dọn dẹp | Đủ kết quả, khoá đã trả |

### 3.1 Cài đè (lượt 2)

- `msiexec /i ... /qn /norestart`: **EXIT=0**.
- Đăng ký: `HST Office 1.0.3 | 1.0.3.10000 | {F40CE6D1-...}`. `soffice.exe` ProductVersion: 1.0.3.
- DPI sau cài: 96 (không đổi).
- Hồ sơ `AppData\Roaming\HSTOffice`: 992 tệp, không có `AppData\Local\HSTOffice`.

### 3.2 Tự động lưu .docx (lượt 2, kịch bản `clean`)

Script: `wv_autosave_main.py clean 2432` (bản sao của script lần trước, thời gian theo dõi rút từ 300 giây xuống 120 giây). Không có `--norestore`. Hồ sơ riêng `prof-clean`, sửa qua UNO, không gửi phím.

- Tạo `auto-clean.docx` lúc 04:21:28, mở lúc 04:21:41. `HstUserAutoSave=True`, `HstUserAutoSaving=False`.
- Sửa lúc 04:21:43, `isModified=True`.
- Tệp ghi lúc 04:22:13.6 (mtime), tức khoảng **31 giây** sau lần sửa. Không ghi thêm trong 60 giây sau đó khi không sửa.
- Nội dung đã lưu (đọc `word/document.xml`): "Kiểm Tự động lưu 1.0.3 trên Windows (clean). sửa-qua-UNO".

### 3.3 Mở, lưu, mở lại và xuất PDF (lượt 2)

Script: `wv_formats_main.py`, mẫu tạo bằng UNO, không dùng dữ liệu cá nhân. Hồ sơ riêng `prof-formats`, cổng 2440, không `--norestore`. Script này viết lại vì bản `wv_formats.py` lần trước không còn trong thư mục.

- `mau-bang-tinh.xlsx` (6.005 byte): sửa A3 thành "Sửa qua UNO", `store()`, mở lại. A3 đúng. C2 đọc qua UNO là 24 với công thức `=B2*2`. PDF `mau-bang-tinh.pdf` (44.545 byte): header `%PDF-`, có `%%EOF`, 1 trang.
- `mau-trinh-chieu.pptx` (8.133 byte): sửa tiêu đề thành "Tiêu đề (đã sửa)", `store()`, mở lại. 1 slide, đúng nội dung. PDF `mau-trinh-chieu.pdf` (23.449 byte): header `%PDF-`, có `%%EOF`, 1 trang.

### 3.4 Hộp About (lượt 2, mục bổ sung)

Script: `wv_about_main.py`, cổng 2450, mở Writer rồi gọi `.uno:About` trên khung hiển thị. Chụp bằng chính cửa sổ của soffice.bin, đóng hộp bằng WM_CLOSE.

- Tiêu đề hộp: "Giới thiệu HST Office".
- Dòng "Phiên bản:" hiển thị **1.0.3 (X86_64)**. Dòng "Môi trường" báo Windows 11, build 22631. Dòng "Giao diện người dùng" báo Skia/Raster, VCL win. Khu vực en-US, UI vi-VN.
- Ảnh đã lưu:
  - `/data/hst-agents/smoke-103/main/about-hop-about-103.png` (chỉ hộp Giới thiệu, 41 KB).
  - `/data/hst-agents/smoke-103/main/about-ngu-canh-103.png` (cả cửa sổ Writer phía sau, 180 KB).
- Hộp đã đóng sau khi chụp. Không còn hộp nào sót lại trong tiến trình thử.

### 3.5 Gỡ, khôi phục (lượt 3)

- Gỡ 1.0.3 `{F40CE6D1-...}`: **EXIT=0**.
- Cài lại 1.0.2 từ bản sao lưu `HST-Office-1.0.2-installed.msi` (ProductCode `{FDC1375E-...}`): **EXIT=0**.
- Đăng ký: `HST Office 1.0.2 | 1.0.2.10000`. `soffice.exe`: 1.0.2.
- Hồ sơ khôi phục: 992 tệp (so số lượng; không so vân tay sau khôi phục).
- `HASH_BASELINE=5667 NOW=5667 DIFF=0`.
- DPI: 96 trước, sau cài và sau dọn dẹp (`DPI_FINAL=96`). Không đổi mức thu phóng.

### 3.6 Dọn dẹp

- Đã xoá `D:\hst-test\win-verify` và `C:\hst-test\win-verify` (LEFT_D=False, LEFT_C=False). Gồm cả bản sao hồ sơ sao lưu, không để lại trên máy.
- Đã xoá các script do lượt này đẩy vào `C:\hst-test\ps`: install-main, acquire-backup-main, restore-102, cleanup-main, lock-main, release-main, check-msi-main, list-main, idle-probe, idle-seconds.txt, run-hidden.vbs.
- Giữ lại `C:\hst-test\ps\interactive-task.ps1` (công cụ dùng chung, không có dấu hiệu của lượt này).
- Không còn tác vụ `hst-test-ui-*`, không còn tiến trình soffice hay python.
- Log đã kéo về: `/data/hst-agents/smoke-103/main/logs/` (`install-103.log`, `uninstall-103.log`, `install-102-restore.log`).
- Mẫu, PDF và log UI: `/data/hst-agents/smoke-103/main/fmt/`, `/data/hst-agents/smoke-103/main/pull1/` (gồm `out-main/` có log và ảnh, và `clean/log.json`).
- Script của lượt này: `/data/hst-agents/smoke-103/main/ps/`.

## 4. Lưu ý

1. **Runner trả EXIT=93 ở lượt UI.** `interactive-task.ps1` báo 93 dù cả ba script đã chạy xong: autosave kết thúc 04:23:50, formats 04:24:20, About 04:25:02, và đều có log "done". Đây là lỗi tín hiệu của runner, giống lần 21/11. Không lấy được mã thoát thật của `run_main.cmd`. Cần sửa hoặc kiểm `interactive-task.ps1` trước lần sau, vì công cụ này dùng chung.
2. **Build từ origin/main, không phải nhánh main cục bộ.** Commit `3690dce0` là đầu `origin/main`. Nhánh `main` cục bộ đang ở `9aa9a2fd`, lùi 884 commit so với `origin/main`. Tôi không kéo, không đẩy, không đổi git.
3. **Bản CI khác bản queue và bản CI lần trước.** SHA của bản này là `ee5329bc...`. Bản CI 21/11 là `3cd1b3e3...` (commit 864eb920). ProductCode cũng khác. Kết quả kiểm chỉ áp dụng cho MSI `ee5329bc...`.
4. **Thời gian autosave.** Theo dõi 120 giây thay vì 300 giây (đã nêu ở mục 3.2). Đủ để thấy lần ghi thứ nhất, không kiểm được lần ghi thứ hai khi không sửa lâu hơn.
5. **Vân tay hồ sơ không so được với lần trước.** Lần này dùng phương pháp băm danh sách tệp và kích thước khác, nên không đối chiếu được với `1E42B8000BE66B2F` của báo cáo 21/11. Sau khôi phục chỉ đối chiếu số tệp (992).
6. **Quyền `icacls` chưa thu hồi.** Runner cấp `(OI)(CI)M` cho kiemtra trên `C:\hst-test` và `D:\hst-test`. Giữ nguyên như lần trước.
7. **Không thử** Alt+\\, macro, giao diện tối, 125%. Không nằm trong phạm vi.

## 5. Câu hỏi còn mở

- Runner `interactive-task.ps1` trả EXIT=93 đều hai lần. Ai sở hữu công cụ này và có sửa trước lần smoke tiếp theo không?
- Bản phát hành nên dựa trên `origin/main` (`3690dce0`) hay nhánh `main` cục bộ? Nếu là `origin/main`, cần đồng bộ nhánh local trước khi ghi nhận phiên bản.
- Quyền `icacls` mà runner cấp cho kiemtra trên `C:\hst-test` và `D:\hst-test` có cần thu hồi không?
- Có cần chạy autosave lâu hơn (300 giây) và lần ghi thứ hai như lượt 21/11 để so sánh trực tiếp không?

Status: DONE_WITH_CONCERNS
Summary: MSI 1.0.3 từ run 44930115792 (SHA256 ee5329bc...) cài đè, chạy được autosave, mở/lưu/xuất PDF xlsx và pptx, và hộp About hiển thị 1.0.3 (X86_64). HST3 đã trở về 1.0.2 với DIFF=0, khoá FREE. Còn lưu ý runner trả EXIT=93 và build từ origin/main lệch nhánh main cục bộ 884 commit.
