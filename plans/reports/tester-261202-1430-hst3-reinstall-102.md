# HST3 cài lại HST Office 1.0.2 phát hành (02/12/2026 14:30–14:37)

## Kết quả
HST3 (U2U-SEO3) nay chạy đúng bản phát hành 1.0.2, thay bản build thử nhãn "1.0.4".

| Mục | Kết quả |
|---|---|
| Bản trước | HST Office 1.0.4 (build thử), 1.0.4.10000, `{379D0D24-9AE0-4396-AF36-9324A421A40A}` |
| Gỡ | `msiexec /x` EXIT 0; tìm mã sản phẩm bằng `RelatedProducts` theo UpgradeCode `{A1751BCB-2603-4428-A5DE-419B438ECFBC}` (một mã duy nhất) |
| Cài | `install-msi.ps1` EXIT 0 (không đè, cài sạch sau khi gỡ hẳn) |
| Sản phẩm nay | HST Office 1.0.2, ProductVersion 1.0.2.10000, `{31FFEB7C-E01E-4CBA-A3BF-ED3914199777}` |
| `soffice.exe` | thuộc tính tệp 1.0.2 |
| MSI | `HSTOffice_1.0.2_Win_x86-64_en-US_vi.msi`, tải từ GitHub release v1.0.2 (bộ đệm `/data/hst-agents/update-real-103/dl-102/` không còn). SHA256 `4d7992a1221e3b054563126fd372932298a8c55c2f4ae7cf524b59d0614917fb` khớp đủ với `SHA256SUMS` của release, và khớp lại trên HST3 sau khi chép |
| Khởi động | headless `--convert-to pdf` (txt sang pdf) EXIT 0, có tạo PDF; chạy dưới phiên SSH của tài khoản kiemtra |

## Kiểm HST3 có ai dùng không
- Lúc 14:32: tác tử chẩn đoán treo (`hang-diag`) đang chạy soffice từ bản riêng `D:\hst-test\hang-diag\inst-new` (không phải bản cài ở `C:\Program Files\HSTOffice`), khoá console `fullstack-hang-diagnostics` (13:36) đang giữ, job build hàng đợi `hst-build-q-261202-142731-0d12` đang chạy, task `hst-test-ui-374d3f69` đang chạy.
- Lúc 14:33 (sau ~1 phút): không còn soffice nào, task `hst-test-ui-*` về Ready. Không phải chờ 20 phút và **không dừng bất kỳ tiến trình nào của tác tử khác**. Việc cài chỉ đụng `C:\Program Files\HSTOffice`; trước khi gỡ đã kiểm không có tiến trình nào chạy từ thư mục đó.
- Không động vào job build, bản `hang-diag\inst-new`, khoá console (không dùng phiên console nên không cần giữ khoá; khoá `hang-diag` còn nguyên, đến 14:36 thì đã không còn tệp khoá).
- Có 2 tiến trình soffice mồ côi từ chính lần chạy thử của tôi (từ `C:\Program Files\HSTOffice`), đã dừng.

## Thư mục cài và hồ sơ
- Sau khi gỡ, `C:\Program Files\HSTOffice` còn 155 tệp (sinh lúc chạy bản 1.0.4); lần cài sạch sau đó đặt 5734 tệp. Không xoá tay thư mục cũ; MSI mới ghi đè nên không thấy lỗi thiếu tệp ở lần khởi động thử.
- Hồ sơ người dùng (Admin, kiemtra có thư mục `HSTOffice`): **không xoá gì**. Quét `*.xcu/*.xml/*.json` dưới `AppData\Roaming` của Admin, Administrator, kiemtra: **không tìm thấy** chuỗi `HstLightAppearanceApplied`. Có thể cờ nằm chỗ khác (registry hoặc đã bị bản 1.0.2 bỏ qua); chưa xác nhận giao diện Sáng còn hay không (xem câu hỏi).

## Dọn
Đã xoá `D:\hst-test\reinstall-102` (MSI, log, hồ sơ thử, PDF) và 5 script tạm của tôi ở `C:\hst-test\ps`. Không còn tiến trình nào của tôi. Máy dev: MSI tải ở thư mục scratchpad (ngoài repo). Không build, không commit, không đổi gì ngoài HST3.

## Câu hỏi còn mở
1. Cờ "HstLightAppearanceApplied" không thấy trong tệp hồ sơ; chủ dự án có muốn kiểm trực quan giao diện (Sáng/Tối) của hồ sơ Admin và kiemtra dưới phiên GUI không (cần giữ khoá console, hiện hang-diag có thể còn dùng)?
2. Chưa chạy khởi động GUI trong phiên console thật (chỉ headless qua SSH của kiemtra) vì khoá console thuộc tác tử hang-diag.
3. `--version` của soffice.exe không in gì (kể cả cảnh báo "Could not find platform independent libraries" khi chạy ngoài thư mục); phiên bản xác nhận bằng thuộc tính tệp và registry.
