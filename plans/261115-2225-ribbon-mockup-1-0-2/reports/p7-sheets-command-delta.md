# P7 Sheets: lệnh thêm, bỏ, chuyển chỗ trên thanh công cụ (cho Lead sinh lại KeyTip ở P9)

Nhánh `rm102/p7-sheets` @ `e13aad0c` `ae39cb77` và `e7e56d4f` (menu biểu đồ theo đo Excel), patch `hst-ribbon-mockup-calc.patch` (chỉ `sc/uiconfig/scalc/ui/notebookbar.ui`). Không id nhóm `gd…` nào đổi hay bỏ.

## Bỏ khỏi thanh công cụ

| Thẻ ▸ nhóm | Widget / lệnh | KeyTip trước | Ghi chú |
|---|---|---|---|
| Trang đầu ▸ Căn chỉnh | `btnHomeParaLeftToRight` `.uno:ParaLeftToRight` | không có | quyết định chủ sở hữu; nút vốn đã ẩn |
| Trang đầu ▸ Căn chỉnh | `btnHomeParaRightToLeft` `.uno:ParaRightToLeft` | không có | như trên |
| Trang đầu ▸ Bảng tạm | `bxHstPasteSpecial` `.uno:PasteSpecial` | PS (HstKeyTipTable, không có trong keytips-office-parity.json) | vẫn có trong menu Dán ▾ (`svx/source/mnuctrls/clipboardctl.cxx:79`), như bộ tham chiếu (V rồi S) |
| Trang đầu ▸ Kiểu | `btnHomeHstCellStyles` (menu "Kiểu ô ▾") và GtkMenu `Menu HstCellStyles` | **J** (HstKeyTipTable) | thay bằng thư viện `.uno:StylesPreview` (P3). Xin gán J cho `StylesPreview` trên thẻ Trang đầu của Sheets |

## Thêm

| Thẻ ▸ nhóm | Widget / lệnh | Ghi chú |
|---|---|---|
| Trang đầu ▸ Kiểu | `bxHomeStylesPreview` / `btnHomeStylesPreview` `.uno:StylesPreview` | thư viện Kiểu ô 6/4/3 ô, cần `hst-ribbon-mockup-gallery-combos.patch` |
| Phần mở rộng ▸ HASON TECH | `btnExtensionHstSetupUsbToken` `org.hst.office.vi:SetupUsbToken` | theo hình mẫu; icon `cmd/32/signature.png` (hình mẫu dùng cùng icon) |

## Chèn ▸ Biểu đồ (commit ae39cb77, lỗi chủ sở hữu báo: Cột/Đường/Tròn cùng icon)

Bỏ 3 nút `bxInsertHstChartColumn`, `bxInsertHstChartLine`, `bxInsertHstChartPie` (không có KeyTip trong bảng tham chiếu). Thêm 6 nút thả xuống chỉ có icon (bộ tham chiếu không có chữ trên các nút này), khóa KeyTip theo id widget. Mỗi mục chạy `.uno:InsertObjectChart?ChartType:string=<template chart2>` và mở trình hướng dẫn ở đúng loại đó.

| Widget | Icon (colibre) | KeyTip tham chiếu | Mục |
|---|---|---|---|
| `btnHstInsertChartColumn` | `chart2/res/typecolumn_16.png` | C | Cột nhóm, Cột chồng, Cột chồng 100%, Cột 3-D, Thanh nhóm, Thanh chồng, Thanh chồng 100% |
| `btnHstInsertChartLine` | `typepointline_16` | N1 | Đường, Đường có điểm đánh dấu, Đường chồng, Vùng, Vùng chồng, Vùng chồng 100% |
| `btnHstInsertChartPie` | `typepie_16` | Q | Tròn, Tròn trong tròn, Thanh trong tròn, Tròn tách miếng, Tròn 3-D, Vành khuyên |
| `btnHstInsertChartScatter` | `typexy_16` | D | Phân tán, Phân tán có đường và điểm đánh dấu, Phân tán có đường thẳng, Bong bóng |
| `btnHstInsertChartOther` | `typestock_16` | I1 | Chứng khoán Cao-Thấp-Đóng, Mở-Cao-Thấp-Đóng, Mạng nhện, Mạng nhện có điểm đánh dấu, Mạng nhện tô màu |
| `btnHstInsertChartCombo` | `typecolumnline_16` | SD | Cột nhóm và đường, Cột chồng và đường |

**Xung đột cần duyệt:** `keytips-office-parity.json` gán `InsertObjectChart` = C. Trong bộ tham chiếu, C là "Insert Column or Bar Chart", còn nút Biểu đồ lớn ứng với "Recommended Charts" (R). Đề xuất: `InsertObjectChart` = R, `btnHstInsertChartColumn` = C. Lead sinh lại ở P9 sau khi được duyệt.

Bỏ vì HST không có loại biểu đồ thật (chỉ giữ loại mà trình hướng dẫn biểu đồ có):
- Hierarchy (HI).
- Statistic (SA). Histogram chỉ có ở chế độ thử nghiệm.
- Waterfall, Funnel, Surface trong nút I1. Nút này chỉ giữ Chứng khoán và Mạng nhện.
- Maps (M2).
- PivotChart (SZ). Calc tạo biểu đồ tổng hợp qua nút Biểu đồ khi con trỏ đứng trong bảng tổng hợp.

Recommended Charts (R) không có lệnh thật, nên dùng nút lớn "Biểu đồ" có nhãn, mở trình hướng dẫn. Các mục bỏ không có trong `keytips-office-parity.json` hay `shortcuts-office-parity.json`, nên không KeyTip hay phím tắt nào trỏ tới chúng.

## Chuyển chỗ (lệnh giữ nguyên, KeyTip theo lệnh nên không đổi)

- Sao chép định dạng: Phông chữ → Bảng tạm (cột 3 hàng cạnh Dán).
- Chữ dọc (`.uno:VerticalText`): tách khỏi toolbox Hộp văn bản thành toolbox nhỏ `bxHstInsertVerticalText`.
- Phần mở rộng: Bỏ dấu, Tách họ tên, Sắp xếp theo tên → nhóm Văn bản (toolbox mới `bxHstExtRemoveDiacritics`, `bxHstExtSplitName`, `bxHstExtSortByGivenName`); Xóa dòng trống → nhóm Dữ liệu (`bxHstExtDeleteBlankRows`); Tiện ích tiếng Việt còn Đọc số thành chữ, Chuyển mã.

## Kiểm

`scripts/check-keytips-parity.py --tree` trên cây fresh-apply: 0 lỗi (424 chữ lệnh, 39 chữ thẻ, 211 phím tắt).
