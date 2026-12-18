# P5: chế độ gọn Ctrl+F1, ribbon nổi, hàng lệnh nhanh, QAT, KeyTips khi gọn

Nhánh `rm102/p5-compact` (đã push; commit cuối `6811da35`). Nhánh dựng thử `rm102/p5-build` = P5 + chuỗi `STR_HST_RIBBON_PIN` của P6 (cherry-pick `8c538087`), chỉ dùng để dựng, không gộp. Lead đặt `hst-ribbon-mockup-compact-keytips.patch` ngay sau `hst-ribbon-mockup-compact.patch` trong series.

## Patch

1. `hst-ribbon-mockup-compact.patch`
   - `HstRibbonCompact.cxx/.hxx`, `HstRibbonCompactWidgets.cxx`:
     - nút lệnh nhanh cao 30 px; vạch ngăn 1 × 22 px trong ô 9 px;
     - nút đầu cách mép trái 6 px, căn giữa hàng 45 px;
     - ˅ 18 × 16 cách góc dưới phải hàng 4 px;
     - lệnh không có icon riêng (findbar, lệnh HST) lấy icon 16 px theo bảng `icons`.
   - `HstRibbonDrop.cxx`:
     - ribbon nổi = thân 106 px (cao hơn chỉ khi nội dung trang cần) giữa hai dải 3 px;
     - nút ghim ˅ "Ghim thanh công cụ (Ctrl+F1)" nằm trong popup, cách mép phải 4 px, cách đáy trang 3 px;
     - bấm vào một thẻ khác thì ribbon nổi chuyển sang thẻ đó;
     - Esc, bấm ra ngoài, chạy lệnh, bấm lại thẻ đang mở đều đóng.
   - `tabctrl.cxx` (điều phối giao): ở chế độ gọn, ô "Tìm tính năng" thu về kính lúp trước khi nút QAT nào bị đẩy vào ». Chế độ đầy đủ không đổi.
   - `HstQuickAccess.cxx/.hxx`: nút Mới (`.uno:AddDirect`, Ctrl+N) không có ▾. Lệnh `.uno:New` không tồn tại trong lõi.
   - `notebookbarshortcuts.xml` × 4:
     - QAT 6 nút: Mới, Mở ▾, Lưu ▾, Hoàn tác ▾, Làm lại ▾, In;
     - KeyTip theo vị trí: Alt,1…6;
     - hồ sơ người dùng đã tùy chỉnh QAT giữ nguyên.
   - `HstRibbonQuickRows.hxx` sinh lại từ `quick-rows.json`:
     - Tìm của Writer/Slides/Draw đổi thành `vnd.sun.star.findbar:FocusToFindbar` (Ctrl+F, như nút Tìm trên ribbon); Sheets giữ `SearchDialog`;
     - Writer: Trang đầu 10 lệnh, Chèn 12 lệnh (D8); các thẻ khác 1–10 lệnh, không thẻ nào trống.
2. `hst-ribbon-mockup-compact-keytips.patch` (`HstRibbonKeyTips.cxx`)
   - Ở chế độ gọn, Alt rồi chữ của một thẻ thì thả trang thẻ đó; mẹo của nhóm hiện trên ribbon nổi sau khi nó dựng xong.
   - Với thẻ đang chọn: gửi một cú nhấn chuột lên thẻ (không gửi phần nhả, vì phần nhả sẽ đóng popup).

## Kiểm (bằng chứng ở `/data/hst-agents/rm102/p5/`)

- Unit test: `test_ribbon_compact`, `test_ribbon_mockup_compact` (mới), `test_ribbon_qat`, `test_ribbon_qat_keytip_split`: 38 test, xanh.
- `check-authored-lines`: 0 lỗi. fresh-apply2: 0. `generate-ribbon-quick-rows.py --check`: 82 hàng, đạt.
- Linux gtk3 1366, Xvfb (ảnh ở `run-before/`, `run-after4/`):

| Kiểm | Trước (batch5) | Sau (gói `q261116-045548-3fdb`) |
|---|---|---|
| Alt,N với thẻ đang chọn khi gọn | không có ribbon nổi; 25 mẹo dồn lên dải 80 px | ribbon nổi Chèn, 25 mẹo trên đó |
| Alt,H với thẻ khác khi gọn | ribbon nổi mở, không thấy mẹo nào | ribbon nổi mở, 28 mẹo trên đó |
| Mẹo QAT khi gọn | 1–3 | 1–6 |
| Ribbon nổi Chèn | đủ nhóm, không có nút ghim | đủ nhóm và tên nhóm, có nút ghim ở 1058,125 |

- Windows HST5 1366, bản cuối (overlay `q261116-052330-5515`, ảnh ở `run-win2/out/`): Alt,H với thẻ đang chọn và Alt,N với thẻ khác đều mở ribbon nổi kèm mẹo nhóm, các nhóm và tên nhóm đầy đủ, có nút ghim; Esc đóng; QAT gọn đủ 6 nút. Đã dọn ảnh trên HST5/HST3 và trả khóa console.
- Windows HST5 1366, lần đầu (overlay `8a466c35`, ảnh ở `run-win/out/`; giữ và trả khóa console đúng quy tắc):
  - Alt,H với thẻ đang chọn và Alt,N với thẻ khác đều mở ribbon nổi kèm mẹo nhóm; Esc đóng;
  - QAT gọn đủ 6 nút.
  - HST3 không chạy được: một cửa sổ hệ thống "Microsoft account" chiếm tiền cảnh; cổng nhập đã chặn, không phím nào được gửi.

- Train 044 và 045: Ctrl+F1 thu gọn được (`run-train/`, `run-045/`). Ảnh "không thu gọn" của P8 trên 045 thật ra là hàng lệnh gọn; so sánh ở `compare-045-p5-top-p8-bottom.png`. Lead đã gộp `6811da35` (tip `2935ae3f`).

## Lỗi của chính P5 đã sửa trong lúc kiểm

- Bản modules sfx2,vcl cho overlay rỗng, vì gói dùng `libmergedlo.so`; phải dựng kèm `Library_merged` hoặc dựng đủ gói.
- `GetPopupModeEndFlags` không tồn tại; thay bằng `IsPopupModeCanceled()`.
- Cú bấm giả có phần nhả làm ribbon nổi đóng ngay.
- Nút ghim làm con của trang khiến `TabPage` tắt bố trí (nó chỉ bố trí khi có đúng một con), nên các nhóm bị bóp. Nay nút ghim nằm trong popup.

## Việc của phase khác

- P6: nhãn ribbon (hàng lệnh nhanh lấy nhãn ribbon đang hiện): "Gạch dưới" thành Gạch chân, "Giữa" thành Căn giữa, "Danh sách không có thứ tự" thành Gạch đầu dòng.
- P8: `check-windows-quick-access.py` đổi sang Alt,4/Alt,5; Mới = `.uno:AddDirect` (đã làm).
- Lead: `docs/releases/v1.0.2.md` dòng 21 ("Alt, 2 chạy Hoàn tác").
- Ảnh ribbon nổi trên Windows lần đầu (bản trước `6811da35`) cho thấy nhóm bị bóp; nguyên nhân là lỗi nút ghim ở trên, áp cho mọi nền tảng.

## Trợ năng (sau báo cáo đầu)

- Commit `5e12b724`: hàng lệnh nhanh, QAT trên hàng thẻ và ˄/˅ vào cây AT-SPI/MSAA. Sửa `lcl_getExtraChildren` trong `vcl/source/accessibility/vclxaccessibletabcontrol.cxx`: các con đang hiện là ToolBox hoặc PUSH_BUTTON được lộ sau các thẻ.
- Lead giao việc này; tên và role đã gửi P8.
- Chưa dựng (Lead yêu cầu không xếp job; sẽ chạy qua train).
