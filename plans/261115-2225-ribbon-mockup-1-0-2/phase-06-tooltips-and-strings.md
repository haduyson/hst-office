# Phase 6: tooltip dưới mép ribbon, câu mô tả, chuỗi tiếng Việt

Người làm: agent strings. Ước lượng: 5 giờ (1 dựng `--modules sfx2`). Phụ thuộc: P0.

## Bối cảnh (đã kiểm)

- Tooltip giàu đã có (`hst-ribbon-rich-tooltips.patch`): dòng đầu đậm "Tên (Phím tắt)", câu mô tả từ `data/ribbon/tooltip-descriptions.json`;
  `HstRibbonTooltip.cxx` gọi `Help::ShowQuickHelp(&rToolBox, aScreenRect, aText, QuickHelpFlags::RichTitle)` (`F/sfx2/source/notebookbar/HstRibbonTooltip.cxx:99`)
  với vùng của nút, nên tip hiện cạnh chuột, đè lên dải tên nhóm. Patch ghi rõ "vị trí không đổi".
- Nút ▾ (ManagedMenuButton) có tooltip 2 dòng thường, dòng đầu chưa đậm (câu hỏi 4 của báo cáo g10-menus).

## Yêu cầu

1. Vị trí: mép trên tip = mép dưới ribbon (thân, hoặc ribbon nổi khi gọn, hoặc hàng lệnh khi gọn) + 2 px; mép trái = mép trái nút, kẹp trong cửa sổ (4 px).
   Cách làm: vùng truyền cho `ShowQuickHelp` là [trái nút, đỉnh nút] → [phải nút, đáy ribbon] cộng cờ đặt dưới; gtk3 dùng vùng tip (`ShowTooltip` với rect).
2. Rộng tối đa 300 px; trễ 450 ms (hình mẫu) nếu VCL cho chỉnh riêng ribbon, không thì giữ trễ hệ thống và ghi lại.
3. Nút ▾ và nút nhóm thu: cùng kiểu tip giàu (dòng đầu đậm).
4. Câu mô tả: đủ cho mọi lệnh của Writer Trang đầu/Chèn đúng lời hình mẫu (`CMD` trong spec dòng 339–412); 4 ứng dụng: mọi lệnh trên Trang đầu và Chèn có câu
   (lời riêng, không chép lời bộ tham chiếu). Sinh lại `tooltip-inventory.json` và `hst-ribbon-tooltip-descriptions.patch`.
5. Chủ sở hữu duy nhất của `l10n/vi-overrides.jsonl` trong kế hoạch: nhận danh sách nhãn mới từ P3 (tên ngắn Kiểu), P5 (hàng lệnh), P7 (nhãn nút) và thêm một lần
   mỗi đợt; nhãn Writer lấy sẵn từ `CMD` của hình mẫu ngay từ đầu.

## Tệp sở hữu

`sfx2/source/notebookbar/HstRibbonTooltip.cxx`, `HstRibbonTooltip.hxx`, `vcl/source/app/help.cxx`, `vcl/inc/helpwin.hxx`, `vcl/unx/gtk3/gtkframe.cxx`
(chỉ nếu cần cho vị trí) → patch `hst-ribbon-mockup-tooltip.patch`; `data/ribbon/tooltip-descriptions.json`, `data/ribbon/tooltip-inventory.json`,
`patches/libreoffice/hst-ribbon-tooltip-descriptions.patch` (sinh lại), `l10n/vi-overrides.jsonl`; `tests/unit/test_ribbon_tooltips.py`.

## Bước

1. Thêm câu mô tả và nhãn từ hình mẫu; `generate-ribbon-tooltips --check` khớp.
2. Vị trí tip; tip của nút ▾.
3. Dựng `--modules sfx2 vcl`; kiểm Linux (ảnh `reference/mockup-writer-tooltip-1366.png`), Windows ở P9.

## Kiểm

`check-windows-ribbon-tooltips.py` và kiểm Linux mới trong P8: mép trên tip = đáy ribbon + 2 ±2 px, dòng đầu đậm, ≤ 300 px, có câu với 100 % lệnh Trang đầu/Chèn của 4 ứng dụng.

## Rủi ro

- gtk3 tooltip gốc do GTK đặt chỗ, có thể lật lên trên khi gần mép màn hình dưới; chấp nhận khi không đủ chỗ.
- Windows HelpTextWindow ở 150 %: kiểm cỡ chữ đậm.
- `vi-overrides.jsonl` là điểm nghẽn: gom yêu cầu theo đợt (09:00, 13:00 ngày 16/11).

## Rollback

Gỡ dòng `hst-ribbon-mockup-tooltip`; revert dữ liệu.
