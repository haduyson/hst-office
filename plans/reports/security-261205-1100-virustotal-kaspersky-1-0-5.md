# Quét VirusTotal HST Office 1.0.5 và nội dung báo cáo phát hiện nhầm cho Kaspersky

Ngày 05/12/2026 ~10:40. Khóa API VirusTotal do chủ dự án cấp trực tiếp; lưu tại `/root/.config/hst-office/vt-header.txt` (quyền 600), xóa được bất cứ lúc nào.

## Tệp quét

| Tệp | SHA-256 | Kết quả VirusTotal |
|---|---|---|
| `soffice.exe` 1.0.5 (310 272 byte, chưa ký Authenticode) | 53c1544d846b524cc1353a315e18d7d90c8d02ed11db3a6c302f2e984cea825d | 0 độc hại / 0 đáng ngờ / 69 không phát hiện; Kaspersky: không phát hiện |
| `HSTOffice_1.0.5_Win_x86-64_en-US_vi.msi` | 3576b3d19357d2221f824e642d4b2dedc9c2dbcb2f78e41d7eaee2bd06124d41 | 2 độc hại: TrendMicro và TrendMicro-HouseCall, cùng tên heuristic `HEUR_NAMETRICK.D`; 35 không phát hiện; 20 hết thời gian (có Kaspersky, tệp 256 MB) |
| `HSTOffice_1.0.4_Win_x86-64_en-US_vi.msi` (đối chứng, đã phát hành 23/11) | c04fc8f0f09242abd45f76768e83662729da25234a89ecbcd3a28567c732670f | 1 độc hại: TrendMicro-HouseCall `HEUR_NAMETRICK.D`; 34 không phát hiện |

Liên kết: https://www.virustotal.com/gui/file/<sha256 ở bảng trên>

## Nhận định
- Không có hãng nào khác dùng chữ ký/độc tố đặt tên "Trojan" cho `soffice.exe` 1.0.5. Kaspersky quét tĩnh `soffice.exe` không phát hiện.
- Tên `HEUR_NAMETRICK.D` của Trend Micro là heuristic chung cho tên tệp/bộ cài, có cả ở MSI 1.0.4 (đã phát hành nhiều ngày): không phải khác biệt mới của 1.0.5.
- Cảnh báo trên máy người dùng là `PDM:Trojan.Win32.Generic.nblk` của "Giám sát hệ thống" (Proactive Defense Module): PHÂN TÍCH HÀNH VI khi tiến trình chạy. VirusTotal quét tĩnh nên KHÔNG tái hiện được. Cần báo cáo hành vi chi tiết của Kaspersky trên máy người dùng và gửi nhầm cho Kaspersky.

## Nội dung gửi Kaspersky (False Positive) — bản tiếng Anh
Subject: False positive: PDM:Trojan.Win32.Generic.nblk on soffice.exe of HST Office 1.0.5 (HASON TECH)

Product: Kaspersky Plus, component "System Watcher / Giám sát hệ thống", detection `PDM:Trojan.Win32.Generic.nblk`, object `C:\Program Files\HSTOffice\program\soffice.exe`, 05/12/2026 09:44 (Vietnam time), triggered right after the application updated itself from 1.0.4 to 1.0.5.
File: soffice.exe, SHA-256 53c1544d846b524cc1353a315e18d7d90c8d02ed11db3a6c302f2e984cea825d, size 310272, version 1.0.5.10000. Installer: HSTOffice_1.0.5_Win_x86-64_en-US_vi.msi, SHA-256 3576b3d19357d2221f824e642d4b2dedc9c2dbcb2f78e41d7eaee2bd06124d41, downloaded from https://office.hasontech.vn (temporarily withdrawn while we investigate).
Software: HST Office, an office suite (word processor, spreadsheet, presentations, PDF) built from LibreOffice with HASON TECH patches. Publisher: HASON TECH, Da Nang, Vietnam. Source and patches are published. The installer is built on GitHub Actions; not yet Authenticode-signed.
Multi-engine scan (VirusTotal, 05/12/2026): soffice.exe 0/69 detections, Kaspersky undetected. Please whitelist/re-evaluate behaviour classification. The in-app updater verifies an Ed25519-signed manifest and SHA-256 before running msiexec (documented at office.hasontech.vn).
Contact: lienhe@hasontech.vn.

## Bản tiếng Việt (tóm tắt)
Phần mềm HST Office 1.0.5 của HASON TECH bị Kaspersky Plus (Giám sát hệ thống) báo `PDM:Trojan.Win32.Generic.nblk` trên `soffice.exe` ngay sau khi cập nhật từ 1.0.4. Quét VirusTotal: `soffice.exe` 0/69 phát hiện. Đề nghị đánh giá lại và loại khỏi danh sách hành vi đáng ngờ.

## Chưa làm được
- Gửi báo cáo tới Kaspersky: cổng của họ cần trình duyệt/tài khoản (OpenTIP: opentip.kaspersky.com; hỗ trợ phát hiện nhầm: support.kaspersky.com). Phiên này không có trình duyệt hay email. Cần người gửi tay bằng nội dung trên.
- Chưa có báo cáo hành vi chi tiết của Kaspersky từ máy người dùng.
