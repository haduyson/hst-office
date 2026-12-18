# Phase 4: khung ribbon — thân 106 px, banner, trang Tệp tin, thanh thẻ tài liệu

Người làm: agent sfx2. Ước lượng: 5 giờ (1–2 lần dựng `--modules sfx2 vcl`). Phụ thuộc: P0.

## Bối cảnh (đã kiểm)

- Chiều cao: `HST_RIBBON_HEIGHT = 165` px logic gồm hàng thẻ và trang cao nhất (`F/sfx2/source/notebookbar/NotebookbarTabControl.cxx:1072-1079`,
  `hst-ribbon-equal-height.patch`: "thân cố định 106 px để 1.0.3"). Hình mẫu: hàng thẻ 35 + 3 + 106 + 3 = 147.
- Banner: `windowSlotWidth` đúng luật 260 → 360 (`F/include/vcl/HstBannerGeometry.hxx:156-167`); vị trí do `slotFor` (dòng 111-126) với lề dọc 2 px và lề phải 4 px,
  căn giữa trang. Với thân 106 px: chỗ dọc 102 ⇒ banner 1920 chỉ 353 × 102 (đặc tả 360 × 104).
  Khoảng trống nhóm: `pageWidthBeside` = slot.x − 8 − page.x (dòng 129-132); hình mẫu: banner cách mép phải 8 px, nhóm dừng trước banner 8 px.
- Chế độ gọn: `HstLayoutBanner` nhánh gọn (`NotebookbarTabControl.cxx:563-580`) đặt banner `stripSlot(BandHeight)`, đỉnh `(nBand − h)/2`.
- Phím Ctrl+F1: `NotebookbarTabControl.cxx:767-776`.
- Thanh thẻ tài liệu: 32 px (`F/framework/source/uielement/documenttabbar.cxx:79`).

## Yêu cầu

1. Thân ribbon **đúng 106 px logic** ở mọi thẻ, mọi ứng dụng (không chỉ "tối thiểu"), hai dải 3 px trên/dưới; trang tab cao 106; tổng đỉnh hàng thẻ → đỉnh thanh thẻ
   tài liệu = 147 px logic. Thẻ nào nội dung cao hơn 106 là lỗi `.ui` (P7), không được làm thân cao lên.
2. Banner trong thân: rộng `windowSlotWidth(W)`, cao `w × 104 / 360`, căn giữa dọc trong 106 px (lề dọc 1 px khi cần), cách mép phải cửa sổ 8 px; nhóm dừng trước
   banner 8 px. Kết quả: 1366 → 260 × 75; 1485 → 269 × 77; 1920 → 360 × 104; 150 % theo px thiết bị.
3. Trang Tệp tin: phủ dưới hàng thẻ; banner giữ góc trên phải với cùng kích thước như thân (G13); kiểm lại `hst-ribbon-adaptive-backstage*.patch` (chỉ sửa nếu lệch).
4. Chế độ gọn (phần khung, vì nằm trong tệp này): dải 80 px; banner 260 × 75 căn giữa dọc dải; hàng thẻ và hàng lệnh dừng trước banner 8 px. P5 lo nội dung hàng lệnh
   và ribbon nổi; P5 gửi yêu cầu thay đổi tệp này qua P4.
5. macOS (D10): thêm ⌘⌥R cùng xử lý với Ctrl+F1 trong `HstKeyHdl` khi chạy trên macOS.
6. Thanh thẻ tài liệu 32 px: chỉ kiểm, sửa nếu lệch.

## Tệp sở hữu

`sfx2/source/notebookbar/NotebookbarTabControl.cxx`, `sfx2/inc/notebookbar/NotebookbarTabControl.hxx`, `include/vcl/HstBannerGeometry.hxx`,
`vcl/source/control/tabctrl.cxx`, `include/vcl/tabctrl.hxx`, `framework/source/uielement/documenttabbar.cxx` → patch `hst-ribbon-mockup-frame.patch`;
`tests/unit/test_ribbon_banner_geometry.py`, `test_ribbon_equal_height.py`, `test_ribbon_backstage_cover.py`, `test_ribbon_banner_compact.py`, `test_ribbon_file_button.py`.
Đọc chỉ: `vcl/source/control/HstBannerWidget.cxx`, `brdwin.cxx`, `toolbarlayoutmanager.cxx` (dùng `stripSlot`, không đổi).

## Bước

1. Unit test hình học banner (`test_ribbon_banner_geometry.py` biên dịch header) với bảng bề rộng 1100…1920 và DPI 1,0/1,25/1,5.
2. Sửa `slotFor`/gọi `slotFor` cho thân 106; đổi `HST_RIBBON_HEIGHT` thành chiều cao cố định hàng thẻ + 112.
3. Trang Tệp tin, chế độ gọn (khung), ⌘⌥R.
4. Dựng `--modules sfx2 vcl framework`, đo 4 ứng dụng × 3 bề rộng.

## Kiểm

Bảng 4.1/4.2 của plan: thân 106, 147, banner 3 bề rộng, banner gọn 260 × 75 ở y 2–3, Tệp tin giữ banner. `check-ribbon-equal-height.py`, `check-ribbon-banner.py`.

## Rủi ro

- Nội dung `.ui` hiện cao hơn 106 (Slides từng 124 px trên Windows) bị cắt: P8 thêm kiểm "nội dung trang vượt 106" để P7 sửa; đây là lý do P9 không train P4 riêng.
- HST PDF và dải banner cửa sổ dùng `stripSlot`/`minStripHeight` (không đổi) — kiểm lại ảnh HST PDF 260 × 75 ở P9.
- 150 %: 106 × 1,5 = 159 chẵn; 1,25 × 106 = 132,5 → làm tròn một lần ở thân, tên nhóm tính theo cùng gốc.

## Rollback

Gỡ dòng `hst-ribbon-mockup-frame` khỏi `series`; thân trở về 165 tổng.
