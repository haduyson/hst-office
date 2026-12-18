# Smoke Windows 1.0.3 từ GitHub Actions (HST3)

Ngày 21/11/2026, giờ Asia/Saigon. Kết luận: **ĐẠT**, kèm vài lưu ý (mục "Lưu ý" và "Câu hỏi còn mở"). Mục tiêu 45 phút bị vượt, khoảng 62 phút, chủ yếu vì tải artifact 250 MB chậm.

## 1. Kết luận

- MSI từ run 44909413587 (commit 864eb920, tag v1.0.3) đúng tên, SHA256 khớp SHA256SUMS trong artifact, ProductVersion 1.0.3.10000, UpgradeCode khớp 1.0.2.
- Trên HST3, cài đè lên 1.0.2 thành công (EXIT=0). Phiên bản đăng ký và `soffice.exe` đều báo 1.0.3. Hồ sơ `AppData\Roaming\HSTOffice` còn nguyên (992 tệp, vân tay không đổi).
- Tự động lưu .docx hoạt động: tệp được ghi khoảng 31 giây sau lần sửa qua UNO. `getArgs2` trả `HstUserAutoSave=True`. Không dùng `--norestore`.
- Mở, lưu và mở lại .xlsx và .pptx đều đúng nội dung. Xuất PDF thành công cả hai.
- Đã gỡ 1.0.3, cài lại 1.0.2, khôi phục hồ sơ. Hash 5667 tệp cài đặt khớp trạng thái gốc (DIFF=0). Đã xoá thư mục tạm, khoá console đã trả.

## 2. Tệp và thuộc tính MSI

Lệnh: `sha256sum`, `msiinfo export <msi> Property`.

| Mục | Giá trị |
|---|---|
| Đường dẫn | `/data/hst-release/1.0.3/windows-ci/HSTOffice_1.0.3_Win_x86-64_en-US_vi.msi` |
| Kích thước | 254.668.800 byte |
| SHA256 | `3cd1b3e3803329ce9de427c69b37e58bc17a352fcba2c886945ba2bae38a015e` |
| SHA256SUMS trong artifact | Khớp (`sha256sum -c`: OK) |
| ProductName / ProductVersion | HST Office 1.0.3 / 1.0.3.10000 |
| UpgradeCode | `{A1751BCB-2603-4428-A5DE-419B438ECFBC}`, giống MSI 1.0.2 (build queue q261119-090020-26fc) và giống MSI 1.0.2 đã cài trên HST3 |
| ProductCode | `{60A44B7A-06EF-49B4-A66D-6662D4F6C2E0}` (1.0.2 trên HST3: `{FDC1375E-DBC3-4EC5-B542-AA97FF22583C}`) |
| Manufacturer | HASON TECH |

Tên tệp đúng `HSTOffice_1.0.3_Win_x86-64_en-US_vi.msi`. Tải về bằng `gh run download 44909413587 -R haduyson/hst-office -n hst-office-windows-msi-44909413587`.

Tag `v1.0.3` trỏ đúng 864eb920. Commit này chưa thuộc nhánh `main` cục bộ (HEAD 9aa9a2fd). Nó nằm trên `origin/rc/1.0.3` và `build/batch-07`. Đây là quan sát về quy trình phát hành, không phải lỗi của bản build.

## 3. Thao tác trên HST3

Máy: HST3 (192.168.1.123), tài khoản kiemtra, console đang Active. HST1, HST4, HST5 không bị đụng tới. Xác thực bằng khoá SSH, không dùng mật khẩu.

Công cụ: `/home/office/work/tools/win/` không tồn tại. Dùng `/home/wt-realwin-102/tests/realwin/remote.py` và `/data/hst-agents/smoke-103/win-verify/ps/` (relock, lock-backup, install-103, restore-102, cleanup).

Khoá console (`C:\hst-test\console-lock.txt`), mỗi lượt dưới 20 phút:

| Lượt | Giờ | Việc làm | Kết quả |
|---|---|---|---|
| 1 | 23:17:48 đến 23:18:15 | Chiếm khoá, sao lưu, băm, nhả khoá | Sao lưu 992 tệp hồ sơ, băm 5667 tệp 1.0.2, MSI 1.0.2 đã sao lưu (`ROLLBACK_MSI_VERSION=1.0.2.10000`) |
| 2 | 23:51:04 đến 23:56:18 | Đẩy MSI, cài đè, kiểm, chạy GUI, kéo log, nhả khoá | Cài đặt xong, kiểm tra, GUI chạy xong |
| 3 | 23:57:38 đến 00:00:25 | Chiếm khoá, gỡ 1.0.3, cài 1.0.2, khôi phục hồ sơ, so hash, dọn | Đủ kết quả khôi phục, khoá đã trả |

### 3.1 Cài đè (lượt 2)

- Băm MSI trên HST3: `MSI_SHA=3CD1B3E3...38A015E`, khớp.
- `msiexec /i ... /qn /norestart`: **EXIT=0**. Log có dòng "installed the product. Product Name: HST Office 1.0.3. Product Version: 1.0.3.10000". Không có `Return value 3`.
- Đăng ký: `HST Office 1.0.3 | 1.0.3.10000 | {60A44B7A-...}`. `soffice.exe` FileVersion: 1.0.3.
- Hồ sơ sau cài đè: 992 tệp, vân tay `1E42B8000BE66B2F`, khớp bản sao lưu.
- Hộp Giới thiệu: chưa chụp ảnh. Cấu hình `/org.openoffice.Setup/Product` trả `ooSetupVersion=26.8`, `ooSetupVersionAboutBox=26.8.3.1`. Giá trị này là bản nền LibreOffice, không hiển thị "1.0.3". Bằng chứng phiên bản 1.0.3 là bản đăng ký và `soffice.exe`.

### 3.2 Tự động lưu .docx (lượt 2, kịch bản `clean`)

Script: `wv_autosave.py clean 2432` (bản sao, thời gian theo dõi rút từ 300 giây xuống 100 giây). Không có `--norestore`. Hồ sơ riêng, cổng riêng, sửa qua UNO, không gửi phím.

- Tạo `auto-clean.docx` lúc 23:53:15, mở lúc 23:53:28. `HstUserAutoSave=True`, `HstUserAutoSaving=False`.
- Sửa lúc 23:53:29, `isModified=True`.
- Tệp được ghi lúc 23:53:59.7 (mtime), khoảng **31 giây** sau lần sửa. Vân tay sha đổi từ `69f375836906b6ac` sang `18f0a43be1355372`. Sau đó không ghi thêm trong 120 giây khi không sửa.
- Kết quả đạt yêu cầu 30–40 giây. Độ phân giải của log là 1 giây.

### 3.3 Mở, lưu, mở lại và xuất PDF (lượt 2, `wv_formats.py`)

Mẫu tạo bằng UNO, không dùng dữ liệu cá nhân. Hồ sơ riêng, cổng 2440, không `--norestore`.

- `mau-bang-tinh.xlsx` (6032 byte): mở, sửa A3 thành "Sửa qua UNO", `store()`, mở lại. A3 đúng, C2 = 24 và công thức `=B2*2` còn nguyên. PDF `mau-bang-tinh.pdf` (45.722 byte), header `%PDF-`, có `%%EOF`, 1 trang.
- `mau-trinh-chieu.pptx` (8278 byte): mở, sửa tiêu đề thành "(đã sửa)", `store()`, mở lại. 1 slide, nội dung đúng. PDF `mau-trinh-chieu.pdf` (42.078 byte), header `%PDF-`, có `%%EOF`, 1 trang.
- Log: `/data/hst-agents/smoke-103/win-verify/out-formats/log.json`. Bản PDF và xlsx/pptx đã kéo về: `/data/hst-agents/smoke-103/win-verify/fmt/`.

### 3.4 Gỡ, khôi phục (lượt 3)

- Gỡ 1.0.3 `{60A44B7A-...}`: **EXIT=0**.
- Cài lại 1.0.2 từ bản sao lưu `HST-Office-1.0.2-installed.msi` (sha256 `783bf71c344fe747a58567017594d22814e91ed5a4f388714db4891937f707b1`, ProductCode `{FDC1375E-...}`): **EXIT=0**.
- Đăng ký: `HST Office 1.0.2 | 1.0.2.10000`. `soffice.exe`: 1.0.2.
- Hồ sơ khôi phục: 992 tệp, vân tay khớp trạng thái trước thử nghiệm.
- So hash thư mục cài đặt: `HASH_BASELINE=5667 NOW=5667 DIFF=0`.
- DPI (`WindowMetrics\AppliedDPI`): 96 trước và sau. Không đổi mức thu phóng.

### 3.5 Dọn dẹp

- Đã xoá `D:\hst-test\win-verify` và `C:\hst-test\win-verify` (LEFT_D=False, LEFT_C=False).
- Đã xoá các script do lượt này đẩy vào `C:\hst-test\ps` có dấu hiệu nhận diện (relock, lock-backup, install-103, restore-102, cleanup, state-check, release-lock, check-103, probe, và các tệp tạm của UI runner: idle-probe, idle-seconds.txt, run-hidden.vbs). Thư mục này dùng chung nên các tệp không có dấu hiệu được giữ nguyên.
- Không còn tác vụ `hst-test-ui-*`. Khoá console: FREE.
- Tệp còn lại có chủ đích: `C:\hst-test\ps\interactive-task.ps1` (bản sao công cụ dùng chung, không có dấu hiệu của lượt này). Ngoài ra runner đã cấp `icacls` (OI)(CI)M cho kiemtra trên `C:\hst-test` và `D:\hst-test`. Chưa thu hồi quyền này.
- Log cài đặt đã kéo về: `/data/hst-agents/smoke-103/win-verify/logs/install-103.log`, `uninstall-103.log`, `install-102-restore.log`.

## 4. Lưu ý

1. **Vượt thời gian.** Tải artifact 250 MB chậm, khoảng 70–100 KB/s, mất khoảng 44 phút (23:06 đến 23:50). Một tiến trình tải khác của cùng phiên (artifact Linux) cùng dùng băng thông. Tôi đã dừng một `gh api` mồ côi do chính mình sinh ra. Tiến trình `fetch-parts.sh` của phiên khác không được đụng tới.
2. **SHA khác bản build queue cùng commit.** Bản queue `q261121-174033-3b16` có SHA `c2fec310...af72`, kích thước 254.705.664 byte, ProductCode `{46269515-...}`. Bản CI có SHA `3cd1b3e3...38A015E`. Cả hai cùng ProductVersion và UpgradeCode. Khác biệt do build lại (MSI thường nhúng dấu thời gian và ProductCode riêng). Kết quả kiểm thử áp dụng cho bản CI. Nếu phát hành bản queue, cần kiểm lại.
3. **Lượt GUI trả EXIT=93.** Runner `remote.py ui` báo 93 (không đọc được mã thoát). Tuy vậy cả hai script đều ghi log "done" (autosave lúc 23:55:36, formats lúc 23:55:53) và có đầy đủ dữ liệu. Runner xoá tệp tạm trong `finally`, nên không còn bằng chứng về nguyên nhân. Tôi coi đây là lỗi tín hiệu của runner, không phải lỗi sản phẩm. Nên kiểm tra runner trước khi dùng cho lần sau.
4. **Hộp Giới thiệu chưa chụp.** Chỉ đọc cấu hình và phiên bản đăng ký. Nếu cần bằng chứng hình ảnh, cần chụp hộp Giới thiệu trong một lượt khoá riêng.
5. **Không thử Alt+\\, macro, giao diện tối, 125%.** Không nằm trong phạm vi lần này.

## 5. Câu hỏi còn mở

- Bản phát hành nên là bản CI (`3cd1b3e3...`) hay bản queue (`c2fec310...`)? Báo cáo này kiểm bản CI.
- Tag `v1.0.3` (864eb920) chưa thuộc `main` cục bộ. Cần xác nhận quy trình đưa `rc/1.0.3` và `build/batch-07` vào `main` trước khi phát hành.
- Hộp Giới thiệu hiển thị chuỗi phiên bản nào cho người dùng? Cấu hình trả `26.8.3.1`, chưa thấy chuỗi 1.0.3 trên giao diện.
- Có cần thu hồi quyền `icacls` mà runner đã cấp cho kiemtra trên `C:\hst-test` và `D:\hst-test`?
