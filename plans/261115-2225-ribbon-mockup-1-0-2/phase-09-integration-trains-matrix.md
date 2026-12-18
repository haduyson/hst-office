# Phase 9: tích hợp, train, ma trận Linux / Windows / DPI

Người làm: Lead. Ước lượng: 8 giờ công (đồng hồ khoảng 16/11 15:00 → 17/11 12:00, gồm 2–3 train và 2 vòng sửa). Phụ thuộc: P1–P8.

## Việc

1. Gộp các nhánh con vào `feat/ribbon-mockup-102` theo thứ tự series đã chốt ở P0; xử lý xung đột `series` (chỉ thêm dòng).
2. Sinh lại một lần các patch sinh từ dữ liệu chung, sau khi điều phối đồng ý (tệp của nhánh keytips): `data/ribbon/keytips-office-parity.json`,
   `hst-ribbon-keytips-office.patch` (`scripts/ribbon/build-keytips-parity.py`) theo `reports/p7-*-command-delta.md`.
3. Kiểm tĩnh trên nhánh tích hợp: fresh-apply2 (`/data/hst-agents/rm102/integ/fresh`) 0; `gla11y-fresh-tree.sh` 0; `check-ribbon-layout.py --tree` 0; toàn bộ unit;
   `check-keytips-parity --tree` 0; `check-authored-lines.py` 0; `generate-ribbon-tooltips --check`.
4. Mô phỏng ngoại tuyến của P1 với số đo của cây tích hợp (dựng `--modules vcl sfx2 svx sw sc sd` một lần, đo bằng biến `HST_RIBBON_DUMP_WIDTHS`) → vectơ dự kiến
   khớp 4.2 trước khi tốn train.
5. `build-queue.sh train add feat/ribbon-mockup-102 --platform both`, ưu tiên theo mức (30, việc khó, phụ thuộc nhau; điều phối có thể nâng).
6. Ma trận Linux (Xvfb, nice 19): `check-ribbon-mockup.py` 4 ứng dụng × mọi thẻ × {1366, 1485, 1920}, quét đơn điệu; `check-ribbon-home-fit`, `-labels`, `-tabs`, `-chevron`,
   `-equal-height`, `-banner`, `check-keytips-office-parity`; `check-ribbon-layout.py --shots`.
7. Ma trận Windows (HST5 rồi HST3, theo khóa console, đặt `.hst-owner`, một ảnh cài mỗi máy): 100 % và 150 % × {1366, 1485, 1920} cho Writer, Sheets, Slides, Draw;
   chế độ gọn, ribbon nổi, tooltip, Tệp tin; `check-windows-keytips-office-parity` 10/10. Không gửi phím mù; đóng bằng WM_CLOSE tới HWND đã xác minh.
8. Phân loại lỗi về phase sở hữu tệp (bảng sở hữu ở plan mục 3); vòng sửa trên nhánh con, gộp lại, train tiếp. Không quá 3 train; nếu sau train 3 còn lệch vectơ do phông,
   gửi điều phối kèm ảnh để chủ sở hữu chọn (D9).
9. macOS (D7): chạy `.github/workflows/macos-ribbon-probe.yml` với dmg của train nếu CI macOS có sẵn, chỉ làm bằng chứng.
10. Cập nhật `docs/design/ribbon-ux-1.0.2.md` (bảng cơ chế: chuỗi thuần, thân 106, banner) và ghi chú phát hành ribbon (chỉ docs, không gửi build).

## Tệp sở hữu

`patches/libreoffice/series` (gộp), `data/ribbon/keytips-office-parity.json`, `patches/libreoffice/hst-ribbon-keytips-office.patch` (khi được đồng ý),
`docs/design/ribbon-ux-1.0.2.md`.

## Rủi ro

- Train bị loại do phần khác của batch5: đọc log, sửa, `train add` lại; không gửi lại cùng commit.
- Hai train song song đòi tệp rời nhau: nhánh tích hợp chạm nhiều mô-đun nên chạy một mình hoặc cùng nhánh không đụng tệp ribbon.
- Hết chỗ D: trên máy Windows (< 15 GiB thì slot ngưng nhận): dọn ảnh cài của mình sau mỗi lượt.

## Xong khi

Tiêu chí 4.1–4.4 đạt trên Linux và Windows 100 %; Windows 150 % đạt vectơ 1280 logic; danh sách lệch còn lại (nếu có) đã gửi điều phối.
