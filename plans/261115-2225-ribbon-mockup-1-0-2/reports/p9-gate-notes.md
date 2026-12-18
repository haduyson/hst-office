# P9: ghi chú cổng tích hợp (Lead gom từ tin điều phối, 16/11)

1. Bàn phím 100 % như bộ tham chiếu (quy tắc chủ sở hữu): sinh lại KeyTips, rồi chạy keytips parity và shortcut parity. Cả hai phải đạt 100 % trên Linux và Windows, gồm:
   - nút ▾ mới, thư viện Kiểu;
   - hàng lệnh nhanh của chế độ gọn, ribbon nổi;
   - QAT theo vị trí Alt,1…n;
   - Ctrl+F1 (⌘⌥R trên macOS).

   Mọi chỗ lệch cần chủ sở hữu duyệt qua điều phối.
2. QAT 6 nút, KeyTip theo vị trí (Alt,3 Lưu, Alt,4 Hoàn tác, Alt,5 Làm lại). Sửa docs/releases/v1.0.2.md dòng 21 ("Alt, 2 chạy Hoàn tác") và mọi ghi chú phát hành hay trợ giúp nào nhắc KeyTip của QAT.
3. Giao diện sản phẩm không được nói "ribbon": P6 thay các chuỗi đó. Kiểm lại khi gộp.
4. Hình học, đo được:
   - thân 106 px; từ đỉnh cửa sổ tới thanh thẻ tài liệu 147 px;
   - banner 260×75 ở 1366, 269×78 ở 1485, 360×104 ở 1920, 390×113 ở 150 %; khe 8 px.
5. Mọi notebookbar.ui: GtkBox gốc "box" bỏ margin-top, margin-bottom, margin-end (6 → 0). Writer do P7 làm; Sheets, Slides, Draw do các agent P7 sau làm. Kiểm ở cổng.
6. Khi tích hợp, gộp thêm docs/help-thanh-cong-cu @98a5c7b5 (trang trợ giúp đổi "ribbon"/"dải lệnh" thành "thanh công cụ"; nhánh này đã vào train).

## Quyết định của chủ sở hữu cho P7 Sheets (chuyển cho agent khi bắt đầu)
- Không tách "Kiểu ô" ra khỏi nhóm "Kiểu"; ở 1366 cả nhóm Kiểu được thu về C.
- Ở 1920 giữ bố cục như hình mẫu: Bảng tạm, Căn chỉnh và Số chỉ hiện biểu tượng.
- Đổi tên kiểu ô "Tệ" thành "Xấu", "Trung lập" thành "Trung tính"; giữ "Tốt".
- Bỏ nút RTL/LTR khỏi nhóm Căn chỉnh.
- Thẻ Phần mở rộng chia nhóm như hình mẫu.
- Mọi GtkBox gốc "box": margin-top, margin-bottom, margin-end = 0.

## Từ P7 Writer (rm102/p7-writer: 0bd6be94 .ui, 162b4ebe icon HST cho Tìm/Thay thế)
7. scripts/ribbon/build-keytips-parity.py: thêm "btnHstHomeTextEffectsMenu": ["FT", "Text Effects and Typography"] vào MENU_KEYS["swriter"]["HomeLabel"], rồi sinh lại. Sửa check-keytips-parity để báo lỗi khi một KeyTip parity không có nút đích (hiện bỏ sót trường hợp này).
8. hst-ribbon-mockup-writer.patch đứng sau geometry (423/423a) và trước calc.
9. Patch Writer thêm 5 mục msgstr rỗng vào cuối translations/source/vi/sw/messages.po; P6 (rm102/p6-vi-batch) điền nội dung. Coi chừng xung đột ở cuối tệp .po: hợp nhất các mục của cả hai.
10. Lề gốc của Writer: margin-start 4, các lề khác 0. Không thêm đệm ở PriorityMergedHBox (a6c98b31). P2 đưa khung nhóm từ 3 lên 4 px để tổng là 8 px. Đo kiểm ở cổng.

## Từ P7 Sheets (rm102/p7-sheets @ e13aad0c, dòng 429)
11. Patch calc cần P3 (424, rm102/p3-gallery-combos @ d190e661) đứng trước. Nếu thiếu, Calc sẽ hiện thư viện kiểu đoạn văn.
12. KeyTip: btnHomeHstCellStyles (J) không còn. Thêm MENU_KEYS["scalc"]["HomeLabel"]["StylesPreview"] = ["J", "Cell Styles"] (hoặc gán J cho nút thu "Kiểu ▾"), sinh lại, rồi kiểm.
13. GtkBox gốc của Calc có id "box1"; lề đã đặt.
14. vi-overrides.jsonl: thêm 2 dòng ở cuối tệp (STR_STYLENAME_NEUTRAL "Trung tính", STR_STYLENAME_BAD "Xấu"). Khi gộp, hợp nhất phần cuối tệp.
15. P7 phải đứng sau P2: luật bố cục mới của P2 (c7fb4b1e).

## 16/11 01:30: tích hợp, train 039

16. Train 039 dựng nhánh tích hợp ở 7ee10dc2. Tip ebd351c6 có thêm:
    - KeyTip biểu đồ Sheets: R, C, N1, Q, D, I1, SD;
    - margin gốc Slides/Draw;
    - thang Sheets theo bảng Excel;
    - P2 c1008020, P3 3ee35237, P7 Sheets e7e56d4f, batch5 a9e2ef03.
    Tip này add vào train sau khi 039 có kết quả.
17. Ctrl+F1 có status "handler" (bộ nghe phím NotebookbarTabControl); check --tree kiểm chuỗi phím trong cây.
18. Gate dữ liệu parity còn đỏ ở các dòng Impress/Draw. Các dòng này thuộc fix/shortcut-parity, đi batch5.
19. Nhãn theo bảng tham chiếu (quyết định chủ sở hữu 16/11, 00:45):
    - thang Writer 68f0697d và Sheets e4c0b860 đã đổi;
    - .ui: P7 Writer và P7 Sheets;
    - kiểm runtime nhãn: P8.
    Writer Trang đầu 1366: theo bề rộng hình mẫu thiếu 28 px để Bảng tạm giữ L. Số đo thật của train sẽ quyết định.
20. Mục chết btnHomeHstCellStyles=J trong HstKeyTipTable (hst-ribbon-ux-keytips.patch): cần dọn.
21. P4:
    - kiểm thân 106 không cắt nội dung ở mọi thẻ của 4 ứng dụng;
    - dải tiêu đề Tệp thiếu tên trợ năng.
22. Calc box1 margin-start là 6, Writer là 4. Cần đo khoảng 8 px của Sheets; nếu thành 10 px thì P7 Sheets phải sửa.

## 16/11 02:30

23. Windows HST5: bấm Alt+F11 trong Slides và Draw (mở trình soạn VBA), Alt+F8 trong Draw (mở hộp Macro). Mục menu "Macro VBA" của Slides/Draw đã bỏ theo quyết định cuối (fa68e352).
24. Khi train của feat/ribbon-mockup-102 có gói: gửi đường dẫn cho P8 (ae6711b19bfac84f5) để chạy cổng parity, nhãn theo bảng tham chiếu, compact GUI, lưới icon.
25. Lưới icon (yêu cầu chủ sở hữu, xem reference/icon-grid-invariants.md): top-y theo hàng ±0,5 px, left-x theo cột, inset (4,4) cho nút có nhãn lẫn chỉ icon, icon nhỏ 16×16, icon lớn căn giữa ô 32, chân nhãn chung; ở 100 % và 150 %, cả 4 ứng dụng. P2 sửa bộ máy, P8 đo.
26. Train 039: Linux hỏng (DrawButtonFlags, 423a thiếu include; đã sửa ở deb2fb18), Windows đạt. Dùng MSI q261116-011216-071d cho các kiểm Windows.
27. Ghi chú phát hành: đã thêm dòng Tự điền theo mẫu (Ctrl+E) vào mục Hạn chế đã biết của docs/releases/v1.0.2.md.
28. KeyTip J dùng chung cho thư viện kiểu ô và nút "Kiểu ô ▾" (chỉ một trong hai hiện). Cần kiểm trên runtime ở cả L và M.
29. Ghi chú phát hành có dòng "Phím tắt quen thuộc": Ctrl+Shift+A, Shift+F12/Ctrl+F12, Ctrl+Alt+L, Ctrl+Shift+F, Ctrl+Shift+C/V. Các phím này đến từ fix/shortcut-parity (vào batch5). Trước bản phát hành phải gộp batch5 có 6ea6679a vào nhánh tích hợp và kiểm trên Linux và Windows. Khi gộp sẽ xung đột ở shortcuts-office-parity.json và check-keytips-parity.py (status "handler" của Ctrl+F1).
30. Lệch đã được chấp nhận (điều phối, 16/11): Slides "Bố cục ▾" là nút lớn; Draw Kiểu hình là nút; "Kiểu ô ▾" mượn icon colibre. Icon Ngày giờ của Slides: P7 Slides thêm liên kết datefield.
31. Draw: các chữ KeyTip riêng của HST (thẻ O/P/D, lệnh của Sắp xếp/Trang/PDF; xem p7-draw-report.md) chưa nằm trong bảng. Cần kiểm runtime để biết chữ tự sinh có trùng tiền tố hay không.
32. Lưới icon theo ô (train 046): Linux 82/84 và Windows 100 % 82/84. Hai lỗi NumberToWords và ConvertEncoding là icon 16 px căn đúng giữa ô 32; lỗi nằm ở kiểm, P8 sửa theo quy tắc của P2. Còn một lỗi tài nguyên: hai lệnh của tiện ích tiếng Việt (extensions/hst-vietnamese-tools/Addons.xcu) thiếu ảnh lớn 24 px, trong khi luật L là icon 24. Cần người sở hữu tiện ích hoặc bộ icon thêm ảnh.
33. Nút của hàng lệnh nhanh (chế độ gọn) không có trong cây trợ năng: đã giao P5.
34. Bảng ảnh 15:00 phải nêu cho chủ sở hữu hai icon thay thế: "Tìm lệnh ở đâu" dùng lc_helpindex; hai nút Xem trước của Slides (Chuyển trang, Hiệu ứng) dùng lc_presentationcurrentslide. Dán 32 px là ngoại lệ đã duyệt.
35. Các cổng của P9 đã có trong mã: check-ribbon-large-icons.py --tree (đã nối vào gla11y-fresh-tree.sh), kiểm lưới icon theo ô (P8), parity, nhãn Writer/Sheets, compact theo vị trí.
