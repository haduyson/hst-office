# P0: thứ tự series đã chốt (Lead, 16/11/2026)

Nền: `rc/1.0.2-batch5` @ `080291a8`. Dòng cuối của series batch5 là `hst-ribbon-g10-menus.patch` (dòng 419).

## Thứ tự các dòng mới, nối sau dòng 419

| # | Dòng trong `patches/libreoffice/series` | Phase | Nhánh con | Ghi chú |
|---|---|---|---|---|
| 420 | `hst-ribbon-large-menu-labels.patch` | P2 | rm102/p2-… | đã có ở `fce43525` (`fix/ribbon-home-alignment`); P2 tiếp quản |
| 421 | `hst-ribbon-dump-widths.patch` | P0 | `rm102/p0-engine` | `e1136cd3`; sửa `PriorityMergedHBox.cxx` |
| 422 | `hst-ribbon-mockup-chain.patch` | P1 | `rm102/p0-engine` | sửa `PriorityMergedHBox.cxx/.hxx`, `HstRibbonRegrow.hxx`, `HstRibbonScaling.hxx`, `HSTRibbon.xcs` (chỉ khóa FixedChain) |
| 423 | `hst-ribbon-mockup-geometry.patch` | P2 | rm102/p2-… | |
| 423a | `hst-ribbon-mockup-folded-button.patch` | P1 | `rm102/p0-engine` | nút nhóm thu C vẽ bằng `FoldedButtonSize`/`DrawFoldedButton` của P2; đệm trái 5 px của hộp nhóm; cần 423 |
| 424 | `hst-ribbon-mockup-gallery-combos.patch` | P3 | rm102/p3-… | |
| 425 | `hst-ribbon-mockup-frame.patch` | P4 | rm102/p4-… | |
| 426 | `hst-ribbon-mockup-compact.patch` | P5 | rm102/p5-… | |
| 427 | `hst-ribbon-mockup-tooltip.patch` | P6 | rm102/p6-… | |
| 428 | `hst-ribbon-mockup-writer.patch` | P7 W | rm102/p7-… | chỉ `sw/.../notebookbar.ui` |
| 429 | `hst-ribbon-mockup-calc.patch` | P7 S | rm102/p7-… | |
| 430 | `hst-ribbon-mockup-impress.patch` | P7 I | rm102/p7-… | |
| 431 | `hst-ribbon-mockup-draw.patch` | P7 D | rm102/p7-… | |

## Quy tắc

- Trên nhánh con, mỗi agent nối dòng của mình **vào cuối** series (sau dòng 419), không cần đúng số dòng. Lead xếp lại theo bảng này khi gộp vào `feat/ribbon-mockup-102`.
- Các patch không được dựa vào nhau. Nếu cần đứng sau một patch khác (ví dụ P7 cần luật của P2), ghi rõ trong tin nhắn cho Lead.
- Hunk `.ui` và `.po` chỉ thêm patch mới và tính trên cây đã áp series tới dòng 419. Chuỗi tiếng Việt đi qua `l10n/vi-overrides.jsonl` (P6 sở hữu; ai cần thêm chuỗi thì gửi danh sách cho P6 hoặc tự thêm dòng vào cuối tệp, Lead gộp).
- **Patch sinh lại tại chỗ** (không đổi vị trí trong series), mỗi tệp chỉ một chủ:
  - `hst-ribbon-adaptive-ladders.patch`: P1 (từ `data/ribbon/adaptive-ladders.json`);
  - `hst-ribbon-tooltip-descriptions.patch`: P6;
  - `hst-ribbon-keytips-office.patch` và `data/ribbon/keytips-office-parity.json`: chỉ Lead, sinh lại một lần ở P9.
- **Bàn phím (quy tắc chủ sở hữu, 16/11):** mọi phím tắt và KeyTip phải khớp 100 % bộ tham chiếu, gồm cả nút ▾ mới, thư viện, hàng lệnh nhanh của chế độ gọn, ribbon nổi, QAT theo vị trí (Alt,1…n), Ctrl+F1 (⌘⌥R trên macOS). Nguồn: `data/ribbon/shortcuts-office-parity.json` và `keytips-office-parity.json`. Mọi chỗ lệch phải được chủ sở hữu duyệt qua điều phối. Đây là cổng ở P9 trên Linux và Windows.
- Đổi, thêm hoặc bỏ một nhóm `gd…`: báo Lead trước, vì thang khớp theo id.
