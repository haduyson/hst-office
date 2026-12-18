# Phase 5: chế độ gọn Ctrl+F1, ribbon nổi, hàng lệnh nhanh, QAT

Người làm: agent sfx2-compact. Ước lượng: 6 giờ (1–2 lần dựng `--modules sfx2 vcl`). Phụ thuộc: P0; số đo hàng thẻ của P4 (35 px).

## Bối cảnh (đã kiểm)

- `hst-ribbon-adaptive-compact.patch` đã có: dải 80 px (`F/sfx2/source/notebookbar/HstRibbonCompact.cxx:55`), hàng lệnh từ `data/ribbon/quick-rows.json`
  (sinh `HstRibbonQuickRows.hxx`), bấm thẻ thả trang đầy đủ đè tài liệu bên trái banner (`F/vcl/source/control/HstRibbonDrop.cxx`), Esc/bấm ngoài/chạy lệnh đóng,
  Ctrl+F1, bấm đúp thẻ, chevron ˄/˅, mục trong ≡, nhớ trạng thái từng ứng dụng.
- `quick-rows.json`: Writer Trang đầu 10 lệnh, Chèn 12 (đúng dữ liệu hình mẫu); nhiều thẻ khác 1–9 lệnh.
- QAT mặc định 3 nút (Lưu, Hoàn tác, Làm lại) theo `hst-ribbon-adaptive-qat.patch`; hình mẫu 6 nút (D3).

## Yêu cầu (số đo hình mẫu)

1. Hàng lệnh nhanh cao 45 px; nút 30 px, icon 16 + khoảng 6 px + nhãn, đệm ngang 7 px; vạch ngăn 1 × 22 px cách 4 px; hàng dừng trước banner 8 px; chevron ˅
   18 × 16 ở góc dưới phải hàng, bên trái banner.
2. Ribbon nổi: đỉnh = đáy hàng thẻ; rộng W − (260 + 16); thân 106 + dải 3 px; bóng đổ; các nhóm chọn bậc cho bề rộng của nó (khác chế độ đầy đủ, như hình mẫu
   `ovW − 4`, spec dòng 594-595); nút ghim ˅ ở góc dưới phải; Esc, bấm ngoài, chạy lệnh, bấm lại thẻ đang mở đều đóng; banner 260 × 75 vẫn hiện.
3. Thứ tự lệnh, nhãn đúng hình mẫu cho Writer Trang đầu/Chèn; thẻ khác ≤ 10 lệnh hay dùng (theo luật đã có: lệnh đầu mỗi nhóm), không có thẻ nào hàng trống.
4. QAT (D3): Mới, Mở ▾, Lưu ▾, Hoàn tác ▾, Làm lại ▾, In ở cả 4 ứng dụng (Slides giữ thêm Trình chiếu nếu đang có); KeyTip 1–6 không đổi thứ tự cũ cho 3 nút có sẵn
   — kiểm `test_ribbon_qat_keytip_split.py`.
5. Mọi thay đổi cần trong `NotebookbarTabControl.cxx` (đặt chỗ, chiều cao) gửi P4, không tự sửa.

## Tệp sở hữu

`sfx2/source/notebookbar/HstRibbonCompact.cxx`, `HstRibbonCompact.hxx`, `HstRibbonCompactWidgets.cxx`, `HstRibbonQuickRows.hxx` (sinh),
`vcl/source/control/HstRibbonDrop.cxx`, `sw|sc|sd(simpress, sdraw)/uiconfig/*/toolbar/notebookbarshortcuts.xml` → patch `hst-ribbon-mockup-compact.patch`;
`data/ribbon/quick-rows.json`, `scripts/patches/generate-ribbon-quick-rows.py`; `tests/unit/test_ribbon_compact.py`, `test_ribbon_qat.py`.

## Bước

1. Chụp chế độ gọn và ribbon nổi hiện tại (Writer 1366/1920), đo, so `reference/mockup-writer-collapsed-*.png`, `mockup-writer-overlay-*.png`.
2. Sửa kích thước hàng lệnh, ribbon nổi; dữ liệu hàng lệnh; QAT.
3. Dựng `--modules sfx2 vcl`, kiểm Linux; Windows ở P9 (popup trên Windows là cửa sổ riêng).

## Kiểm

`check-ribbon-mockup.py --mode compact` (P8): dải 80, banner 260 × 75 y 2–3, hàng lệnh đúng danh sách, ribbon nổi đúng vị trí/bề rộng, Esc đóng; Alt khi đang gọn mở
ribbon nổi kèm KeyTip (giữ hành vi cũ).

## Rủi ro

- gtk3/Wayland: popup nổi có thể bị dời hoặc mất focus; dự phòng đã ghi ở plan cũ: mở rộng tại chỗ. Kiểm trên Xvfb và HST5.
- Windows: popup không chụp được bằng PrintWindow của cửa sổ chính; chụp màn hình console HST5/HST3 (giữ khóa).
- Thay QAT mặc định có thể đè lên cấu hình người dùng đã lưu: chỉ đổi mặc định, không ghi đè hồ sơ có sẵn.

## Rollback

Gỡ dòng `hst-ribbon-mockup-compact` khỏi `series`; khôi phục `quick-rows.json`.
