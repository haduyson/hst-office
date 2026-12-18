# Phase 10: cổng duyệt cuối của chủ sở hữu, rồi mới dựng bản phát hành

Người làm: Lead + điều phối. Ước lượng: 2 giờ chuẩn bị, cộng thời gian chủ sở hữu duyệt. Phụ thuộc: P9 xanh.

## Bộ ảnh (thư mục `gate/` của plan)

Chụp trên **gói của train cuối cùng** (ghi id train và SHA trên mỗi tấm), `vi_VN`, tài liệu trống tổng hợp, cửa sổ đặt đúng bề rộng.

| Tấm | Nội dung |
|---|---|
| `gate-writer-home-{1366,1485,1920}.png` | trên: `reference/mockup-writer-home-W.png`; giữa: Linux gtk3; dưới: Windows HST5 100 % |
| `gate-writer-insert-{1366,1485,1920}.png` | như trên, thẻ Chèn |
| `gate-{calc,impress,draw}-home-{1366,1485,1920}.png` | trên: hình mẫu Writer cùng W (thước hình học: thân, tên nhóm, banner); giữa Linux; dưới Windows |
| `gate-{calc,impress,draw}-insert-{1366,1485,1920}.png` | như trên |
| `gate-writer-compact-{1366,1920}.png`, `gate-writer-overlay-{1366,1920}.png` | chế độ gọn và ribbon nổi cạnh hình mẫu |
| `gate-writer-backstage-1366.png`, `gate-writer-tooltip-1366.png`, `gate-writer-folded-popup-1100.png` | Tệp tin, tooltip, nhóm thu mở ra |
| `gate-win150-{writer,calc,impress,draw}-home-1920.png` | Windows 150 % cạnh hình mẫu 1280 |

Tổng: 24 tấm chính (4 ứng dụng × 2 thẻ × 3 bề rộng) + 11 tấm phụ (gọn, nổi, Tệp tin, tooltip, nhóm thu, 4 tấm 150 %). Mỗi tấm có bảng số đo tự động (thân, 147 px, đường tên nhóm, banner, vectơ bậc, % chỗ) và khung đỏ chỗ lệch > dung sai.
Kèm `gate/README.md`: bảng đạt/lệch theo mục 4 của plan, danh sách lệch đã biết và lý do, id train, đường dẫn .deb/.msi.

## Quy trình

1. Lead sinh tấm bằng `ribbon_mockup_contact.py`, tự rà từng tấm.
2. Điều phối gửi chủ sở hữu (một tin, đường dẫn thư mục, tóm tắt 5 dòng).
3. Chủ sở hữu duyệt hoặc ghi lệch. Lệch ⇒ quay về P9 (phase sở hữu tệp), train mới, chụp lại chỉ các tấm bị ảnh hưởng.
4. Duyệt xong mới chuyển cho người gộp: gộp `feat/ribbon-mockup-102` vào batch5 và dựng bản phát hành (danh sách kiểm `docs/RELEASE_CHECKLIST.md`). Chuẩn bị phát hành
   khác (phiên bản, banner, ghi chú, nguồn cập nhật) chạy song song từ 16/11, không chờ cổng này.

## Tiêu chí

Chủ sở hữu ghi "duyệt" cho bộ ảnh; mọi tiêu chí mục 4 của plan đạt, hoặc lệch đã được chủ sở hữu chấp nhận bằng văn bản (D9).
