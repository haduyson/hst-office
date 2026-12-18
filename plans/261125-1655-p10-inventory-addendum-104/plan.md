---
title: P-10 — bảng kiểm kê bổ sung HST Office 1.0.4
status: nháp xong, chờ S0/chủ dự án duyệt
created: 2026-11-25 16:55 (Asia/Saigon)
phạm vi: v1.0.3..v1.0.4 (tag v1.0.4 = af721b12), cộng các mục chưa phát hành
---

# P-10: kiểm kê bổ sung 1.0.4

Bảng: [inventory-addendum-1-0-4.csv](inventory-addendum-1-0-4.csv). UTF-8, có dòng tiêu đề, cùng cột với `/data/hst-office/plans/261118-1750-hst-office-suite/inventory-mapping.csv`: `inventory_id,target_phase,target_crate,action,notes`. ID từ `N104-001` tới `N104-064`. Bảng 205 dòng của repo Rust không bị sửa.

Phòng sạch: notes chỉ tả hành vi người dùng thấy (menu, nút, kết quả). Không trích mã, diff, tên hàm hay đoạn nào của LibreOffice hoặc patch.

## Số dòng theo nhóm (64 dòng)

| Nhóm | ID | Số dòng |
|---|---|---|
| Sửa lỗi quan trọng (Sheets lưới trắng, xoá mục gần đây, Linux locale C, tab nhảy cửa sổ, Windows thiếu OLE/COM) | 001–005 | 5 |
| Trang bắt đầu tự co, thẻ Định dạng ảnh | 006–007 | 2 |
| Chia cột như Word, giãn dòng "Nhiều" theo số dòng | 008–013 | 6 |
| MathType | 014–018 | 5 |
| Cập nhật (kể cả hạn chế khi lên từ 1.0.3) | 019–025 | 7 |
| Chế độ chỉ đọc và hộp Mở/Lưu, khôi phục, Bảo vệ trang tính (kể cả 1 hạn chế) | 026–032 | 7 |
| macOS toàn màn hình (kể cả 2 hạn chế) | 033–036 | 4 |
| Linux: hộp thoại đè hàng, hỏi đáp Hyprland, trình đọc màn hình | 037–039 | 3 |
| Lỗi khác, phiên bản, giấy phép, trợ giúp F1 | 040–044 | 5 |
| Hạn chế đã biết khác (kể cả 1 lỗi tìm thấy khi kiểm thử) | 045–055 | 11 |
| Chưa phát hành: OCR (5), catalog bản dịch (1), ribbon cố định, UAC, trộn đề thi | 056–064 | 9 |

- Gắn nhãn: 55 dòng `[1.0.4]` (001–055), 9 dòng `[chưa phát hành]` (056–064). Trong đó N104-059 (OCR cho Bảng tính) và N104-064 (trộn đề thi) chưa có cả nguyên mẫu.
- Các dòng hạn chế/lỗi còn tồn tại trong 1.0.4: 15 (025, 032, 035, 036, 045–055).
- **Mục [PDF]: 1** (N104-051, hạn chế ký số USB Token). 1.0.4 không đổi hành vi xem, tìm, in, ký số hay xuất PDF. OCR được chủ dự án chốt là không làm cho PDF.
- Action: respec-rewrite 28, new-core 25, reuse 6, port 5. Pha: 02 có 36 dòng, 06 có 13, 07 có 9, 05 có 4, 03 có 1, 08 có 1.

## Quy ước chọn giá trị

- `target_phase`, `action` và `target_crate` chỉ dùng giá trị đã có trong bảng 205 dòng. Riêng `hst-ocr` lấy từ `phase-07-cross-app.md` và `work-packages.md` (OCR-01) cùng thư mục, nơi đã ghi OCR sẽ là ID mới trong bảng bổ sung này.
- `respec-rewrite`: tính năng hoặc bản sửa 1.0.4 nằm trong bản vá lõi. Bản Rust viết lại theo đặc tả hành vi.
- `new-core`: bản sửa sập/treo, các hạn chế đã biết và lỗi tìm thấy khi kiểm thử. Bản Rust giữ chúng làm ca hồi quy hoặc mốc phải vượt (theo cách red-team-review dùng cho các hàng "bỏ").
- `port`: luồng cập nhật do HST tự viết. Cách này giống I-012..I-016 và phụ thuộc quyền P-03. Nếu chưa có quyền thì đổi sang respec-rewrite.
- `reuse`: sách trợ giúp (như X-004). Lõi OCR cũng dùng `reuse` khi P-03 xác nhận quyền, theo phase-07.

## Nguồn đã dùng

- `docs/releases/v1.0.4.md`, mục `#t-104` trong `website/office.hasontech.vn/diem-moi/index.html` (hai nguồn khớp nhau).
- `plans/261121-0550-hst-office-1-0-4/plan.md` (A1–A8, A-OCR, B, bảng điều phối, các mục dời 1.0.5).
- `git log --oneline v1.0.3..v1.0.4`, chỉ để xác định phạm vi.
- Báo cáo trong `plans/reports/`:
  - `fullstack-261122-1400-read-only-toggle.md`: nguồn của N104-030 (hộp Lưu vào Documents) và N104-031 (mẹo Bảo vệ trang tính). Hai mục này không có trong ghi chú phát hành.
  - `fullstack-261122-1400-core-ram-a11y.md`: mục B về hàm Sheets đã có từ 1.0.3, nên không đưa vào bảng.
  - `debugger-261122-1310-de5-image-select.md`
  - `fullstack-261122-1400-ocr-prototype.md`
  - `docs-1-0-4-help-audit.md`
  - `tester-261123-2310-smoke-1-0-4-final-linux.md`: nguồn của N104-055.
  - `researcher-261125-1613-desktop-network-privacy-104.md`: không có thay đổi mạng mới cho người dùng.
- Nhánh `feat/ocr-extension-prototype` (README của `ocr/`). Nhánh `refactor/hst-l10n-catalog` không có commit nào ngoài main, nên hành vi lấy theo `plans/261119-2312-hst-core-separation/plan.md`.
- Repo Rust, chỉ đọc: `inventory-mapping.csv`, `plan.md`, `phase-00-pre-t0-preparation.md` (P-10), `phase-07-cross-app.md`, `work-packages.md`, `red-team-review.md`.

## Câu hỏi còn mở

1. Crate `hst-ocr` chưa có trong bảng 205 dòng, chỉ có trong phase-07 và work-packages. Có chấp nhận cho N104-056..060 không?
2. N104-012 (hộp Đoạn văn dùng chung cho giãn dòng) đang gán `hst-text`. Nếu hộp thoại dùng chung thuộc `hst-shell` hoặc `hst-command` thì cần đổi.
3. N104-037 (bố cục hộp thoại trên Linux) đang gán `hst-shell`. Repo Rust chưa có crate riêng cho lớp hộp thoại.
4. N104-025 (cập nhật từ 1.0.3) đang gán 08/`hst-migration`. Nếu coi là việc của `hst-update` thì đổi sang 02.
5. Năm dòng `port` của cập nhật phụ thuộc kết quả P-03 về cấp quyền lại mã Python HST, nay theo `LicenseRef-HST-Proprietary`.
6. N104-064 (trộn đề thi, A1) đang tạm hoãn và chưa có mã. Có giữ trong bảng không? Nếu giữ thì pha nào: 07/`hst-viet-tools` hay 06/`hst-writer-app`?
7. N104-055: bấm đúp mục Gần đây mở hai thẻ. Lỗi này chỉ thấy trong smoke Linux, chưa kiểm trên Windows/macOS và chưa có trong ghi chú phát hành.
8. Theo P-10, bảng phải chốt lại theo tag tại T0 (24/11). Bảng này đã dựng theo tag v1.0.4, nên nếu S0 đồng ý thì có thể coi là bản chốt.
