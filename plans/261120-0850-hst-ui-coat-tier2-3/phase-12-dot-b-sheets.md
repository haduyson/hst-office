# Phase 12 — Đợt B: Sheets và biểu đồ

Executor: **Codex Astra** — phần lớn là `.ui` của sc/chart2 sửa theo sổ quy tắc, ít `.cxx`; tệp không giao với đợt Claude (A, D). Rà chéo: Claude worker. Kết quả qua cùng cổng gla11y, kiểm đỏ/xanh, ảnh.
Phụ thuộc: 10 đã gộp; danh sách đợt B được duyệt. Ước lượng: 3 ngày (~20 hộp thoại).

## Quy trình
Như "Quy trình chung cho mọi đợt 11–14" trong [phase 11](phase-11-dot-a-writer.md).

## Phạm vi (sơ bộ)
Định dạng ô (khung + Số, Căn chỉnh, Bảo vệ; trang Viền/Nền thuộc đợt A), Sắp xếp, Lọc chuẩn, Chèn/Xoá ô, Quản lý tên/Định nghĩa tên/Chèn tên, Kiểm tra dữ liệu, Định dạng có điều kiện (+ Quản lý quy tắc), Trang tính in, Đầu/chân trang Sheets, Chèn trang tính, Cao hàng/Rộng cột, Nhập CSV, Tìm giá trị đích, Bảng tổng hợp (bố cục, trường dữ liệu), Chia sẻ bảng tính, Đoạn văn Sheets, Kiểu biểu đồ, Bảng dữ liệu biểu đồ.

## Tệp sở hữu
- `.ui` (69 tệp; danh sách chính xác của phase 09 cho các hộp thoại đợt B trong [dialog-list.md](dialog-list.md), sinh từ `reports/dialog-inventory.json` — đổi danh sách thì sinh lại; trang dùng chung chỉ đợt sở hữu sửa, đợt khác chụp và báo):
  - `chart2/uiconfig/ui/{attributedialog,charttypedialog,datarangedialog,tp_AxisPositions,tp_ChartType,tp_DataLabel,tp_DataPointOption,tp_DataSource,tp_ErrorBars,tp_LegendPosition,tp_PolarOptions,tp_RangeChooser,tp_Scale,tp_SeriesToAxis,tp_Trendline,tp_axisLabel,wizelementspage}.ui`
  - `cui/uiconfig/ui/{cellalignment,numberingformatpage}.ui`
  - `formula/uiconfig/ui/{formuladialog,functionpage,parameter,structpage}.ui`
  - `sc/uiconfig/scalc/ui/{advancedfilterdialog,cellprotectionpage,colwidthdialog,condformatmanager,conditionalentry,conditionalformatdialog,consolidatedialog,datafielddialog,definedatabaserangedialog,definename,definetablerangedialog,deletecells,duplicaterecordsdlg,erroralerttabpage,formatcellsdialog,goalseekdlg,headerfootercontent,headerfooterdialog,insertcells,managenamesdialog,optimalcolwidthdialog,optimalrowheightdialog,pagescalepage,pagetemplatedialog,pastespecial,pivottablelayoutdialog,protectsheetdlg,rowheightdialog,selectsource,sheetprintpage,showsheetdialog,solverdlg,sortcriteriapage,sortdialog,sortkey,sortoptionspage,sparklinedialog,standardfilterdialog,subtotaldialog,subtotalgrppage,subtotaloptionspage,textimportcsv,validationcriteriapage,validationdialog,validationhelptabpage}.ui`
  - `vcl/uiconfig/ui/wizard.ui`
- `.cxx` chỉ khi cần (ví dụ `sc/source/ui/condformat/*`, `cui/source/tabpages/numfmt.cxx`, `align.cxx`), liệt kê trong báo cáo.
- `tests/runtime/data/dialog-layout-b.json`
- Patch: `patches/libreoffice/hst-ui-coat-dialogs-b.patch`

## Kiểm tra
- Đỏ/xanh `hst_dialog_layout_check.py` cho mọi hộp thoại B; gla11y; `check-sheets-page-tab.py`, `check-ribbon-launchers.py` (Phông chữ/Căn chỉnh/Số mở đúng thẻ) đạt; UITest sc liên quan (sort, condformat, validity, csv) đạt.

## Rủi ro
| Rủi ro | K × T | Giảm thiểu |
|---|---|---|
| Định dạng có điều kiện có hàng động dựng bằng mã (`conditionalentry.ui` lặp) | Trung bình × Trung bình | Đo với 5 quy tắc; không đổi mã thêm hàng |
| Nhập CSV có bảng xem trước rộng, khó vừa 1366 | Trung bình × Thấp | Xem trước co giãn, tối thiểu giữ như cũ |
| Codex đổi ngoài phạm vi (id, chuỗi) | Thấp × Trung bình | Script kiểm diff chỉ thuộc tính bố cục; rà chéo Claude |

## Hoàn tác
Revert `hst-ui-coat-dialogs-b.patch`.
