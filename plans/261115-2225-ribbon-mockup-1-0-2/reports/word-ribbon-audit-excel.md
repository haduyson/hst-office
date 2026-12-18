# Báo cáo ribbon bảng tính tham chiếu: nhãn từng nút (HST4, 16/11/2026)

## Kết quả chính

Đã lập bảng nhãn cho bốn thẻ bảng tính: Home, Insert (đủ các nhóm), Formulas và Data, ở 1920, 1485 và 1366 px. Phát hiện chính:
- Ở 1366 px, ribbon rút gọn nhiều nút thành icon-only. Nhóm Clipboard, Editing và Data Tools của Trang đầu và Dữ liệu đổi nhiều nhất.
- Nhóm Charts của Insert giữ nguyên bố cục ở 1485 và 1366. Tám nút biểu đồ nhỏ luôn chỉ có icon và ▾, không có nhãn.
- Nhóm Illustrations và Text của Insert gộp thành một nút có nhãn ở 1366 px (và Text ở 1485 có nhiều nút icon-only).
- Calculation (Formulas): Calculate Now và Calculate Sheet mất nhãn ở 1366 px.

## Nguồn và phương pháp

- Ảnh PrintWindow ở 1920, 1485, 1366 px, đọc từng ảnh: `reference/word-reference/excel/excel-{Home,Insert,Formulas,Data}-{1920,1485,1366}.png`.
- Vị trí nút trong nhóm Charts đo bằng UIA (`excel-charts-1920.txt`), đã khớp ảnh.
- Icon size là ước lượng từ ảnh: lớn khoảng 32 px, nhỏ khoảng 16 px. UIA không cho kích thước icon nên không dùng số đo.
- Nhãn "có" nghĩa là chữ hiện trên nút. "Chỉ icon" nghĩa là nút không có chữ. Tên nhóm và nút dùng tiếng Anh như trong giao diện tham chiếu.

## Quy ước dùng trong các bảng

- Kiểu lớn: icon lớn, nhãn nằm dưới icon. Kiểu nhỏ: icon nhỏ, nhãn nằm cạnh icon hoặc icon đứng một mình.
- ▾: có mũi tên menu. "dưới nhãn" là mũi tên nằm dưới nhãn; "bên phải icon" là mũi tên nằm cạnh icon.
- "Gộp" nghĩa là nhóm bị gộp thành một nút có menu ở bề rộng đó.

## Thẻ Home

| Nhóm | Nút | Kiểu | 1920 | 1485 | 1366 | ▾ |
|---|---|---|---|---|---|---|
| Undo | Undo | nhỏ, icon | chỉ icon | chỉ icon | chỉ icon | bên phải icon |
| Undo | Redo | nhỏ, icon | chỉ icon | chỉ icon | chỉ icon | bên phải icon |
| Clipboard | Paste | lớn | có | có | có | dưới nhãn |
| Clipboard | Cut | nhỏ | có | chỉ icon | chỉ icon | không |
| Clipboard | Copy | nhỏ | có | chỉ icon | chỉ icon | bên phải icon |
| Clipboard | Format Painter | nhỏ | có | chỉ icon | chỉ icon | không |
| Font | Font name, Font size (combo) | combo | không có nhãn | không có nhãn | không có nhãn | có |
| Font | Increase Font Size, Decrease Font Size | nhỏ, icon | chỉ icon | chỉ icon | chỉ icon | không |
| Font | Change Case (Aa) | nhỏ, icon | chỉ icon | chỉ icon | chỉ icon | bên phải icon |
| Font | Clear All Formatting | nhỏ, icon | chỉ icon | chỉ icon | chỉ icon | không |
| Font | Bold, Italic, Underline, Strikethrough, Subscript, Superscript | nhỏ, icon | chỉ icon | chỉ icon | chỉ icon | Underline có ▾ |
| Font | Borders | nhỏ, icon | chỉ icon | chỉ icon | chỉ icon | bên phải icon |
| Font | Fill Color | nhỏ, icon | chỉ icon | chỉ icon | chỉ icon | bên phải icon |
| Font | Font Color | nhỏ, icon | chỉ icon | chỉ icon | chỉ icon | bên phải icon |
| Alignment | Top, Middle, Bottom Align | nhỏ, icon | chỉ icon | chỉ icon | chỉ icon | không |
| Alignment | Orientation | nhỏ, icon | chỉ icon | chỉ icon | chỉ icon | bên phải icon |
| Alignment | Align Left, Center, Right; Decrease/Increase Indent | nhỏ, icon | chỉ icon | chỉ icon | chỉ icon | không |
| Alignment | Wrap Text | nhỏ | có | có | có | không |
| Alignment | Merge & Center | nhỏ | có | có | có | bên phải nhãn |
| Number | Number Format (combo) | combo | không có nhãn | không có nhãn | không có nhãn | có |
| Number | Accounting Number Format ($) | nhỏ, icon | chỉ icon | chỉ icon | chỉ icon | bên phải icon |
| Number | Percent Style, Comma Style | nhỏ, icon | chỉ icon | chỉ icon | chỉ icon | không |
| Number | Increase Decimal, Decrease Decimal | nhỏ, icon | chỉ icon | chỉ icon | chỉ icon | không |
| Styles | Conditional Formatting | lớn | có | có | có | có, dưới nhãn |
| Styles | Format as Table | lớn | có | có | có | có, dưới nhãn |
| Styles | Cell Styles (gallery ở 1920) | gallery ở 1920, lớn ở 1485 và 1366 | gallery có nhãn từng ô (Normal, Bad, Good, Neutral, Calculation, Check Cell) | có "Cell Styles" | có "Cell Styles" | có |
| Cells | Insert | lớn ở 1920, nhỏ ở 1485 và 1366 | có | có | có | có |
| Cells | Delete | lớn ở 1920, nhỏ ở 1485 và 1366 | có | có | có | có |
| Cells | Format | lớn ở 1920, nhỏ ở 1485 và 1366 | có | có | có | có |
| Editing | AutoSum | nhỏ | có | có | chỉ icon | có |
| Editing | Fill | nhỏ | có | có | chỉ icon | có |
| Editing | Clear | nhỏ | có | có | chỉ icon | có |
| Editing | Sort & Filter | lớn | có | có | có | có |
| Editing | Find & Select | lớn | có | có | có | có |

## Thẻ Insert

| Nhóm | Nút | Kiểu | 1920 | 1485 | 1366 | ▾ |
|---|---|---|---|---|---|---|
| Tables | PivotTable | lớn | có | có | có | có |
| Tables | Recommended PivotTables | lớn | có | có | có | không |
| Tables | Table | lớn | có | có | có | không |
| Illustrations | Pictures, Shapes, Icons, 3D Models, SmartArt, Screenshot | 1920: lớn, nhãn đầy đủ; 1485 và 1366: gộp thành "Illustrations" | có ở 1920; gộp ở 1485 và 1366 | gộp | gộp | có ở các nút con |
| Add-ins | Get Add-ins | nhỏ | có | có | có | không |
| Add-ins | My Add-ins | nhỏ | có | có | có | có |
| Charts | Recommended Charts | lớn | có, hai dòng | có | có | không |
| Charts | Column or Bar Chart, Line or Area Chart, Pie or Doughnut Chart, Hierarchy Chart, Statistic Chart, Scatter (X, Y) or Bubble Chart, Waterfall/Funnel/Stock/Surface/Radar Chart, Combo Chart | nhỏ, icon, lưới 3 × 3 | chỉ icon | chỉ icon | chỉ icon | có, bên phải icon |
| Charts | Maps | lớn | có | có | có | có, dưới nhãn |
| Charts | PivotChart | lớn | có | có | có | có, dưới nhãn |
| Tours | 3D Map | lớn | có | có | có | có |
| Sparklines | Line, Column, Win/Loss | lớn | có | có | có | không |
| Filters | Slicer, Timeline | lớn | có | có | có | không |
| Links | Link | lớn | có | có | có | không |
| Text | Text Box | lớn | có | có | có | có |
| Text | Header & Footer, WordArt, Signature Line, Date & Time, Object | 1920: nhỏ, có nhãn; 1485: chỉ icon; 1366: gộp thành "Text" | có ở 1920; chỉ icon ở 1485; gộp ở 1366 | chỉ icon | gộp | có |
| Symbols | Equation, Symbol | 1920 và 1485: lớn, có nhãn; 1366: gộp thành "Symbols" | có | có | gộp | có |

## Thẻ Formulas

| Nhóm | Nút | Kiểu | 1920 | 1485 | 1366 | ▾ |
|---|---|---|---|---|---|---|
| Function Library | Insert Function | lớn | có | có | có | không |
| Function Library | AutoSum, Recently Used, Financial, Logical, Text, Date & Time, Lookup & Reference, Math & Trig, More Functions | lớn | có | có | có | có ở hầu hết |
| Defined Names | Name Manager | lớn | có | có | có | không |
| Defined Names | Define Name, Use in Formula (mờ), Create from Selection | nhỏ | có | có | có | có ở Define Name và Use in Formula |
| Formula Auditing | Trace Precedents, Trace Dependents, Remove Arrows | nhỏ | có | có | có | có ở Remove Arrows |
| Formula Auditing | Show Formulas, Error Checking, Evaluate Formula | nhỏ | có | có | có | có ở Error Checking |
| Formula Auditing | Watch Window | lớn | có | có | có | không |
| Calculation | Calculation Options | lớn | có | có | có | có |
| Calculation | Calculate Now | nhỏ | có | có | chỉ icon | không |
| Calculation | Calculate Sheet | nhỏ | có | có | chỉ icon | không |

## Thẻ Data

| Nhóm | Nút | Kiểu | 1920 | 1485 | 1366 | ▾ |
|---|---|---|---|---|---|---|
| Get & Transform Data | Get Data | lớn | có | có | có | có |
| Get & Transform Data | From Text/CSV, From Web, From Table/Range, Recent Sources, Existing Connections | nhỏ | có | có | có | không |
| Queries & Connections | Refresh All | lớn | có | có | có | có |
| Queries & Connections | Queries & Connections, Properties (mờ), Edit Links (mờ) | nhỏ | có | có | có | không |
| Sort & Filter | Sort A→Z, Sort Z→A | nhỏ, icon | chỉ icon | chỉ icon | chỉ icon | không |
| Sort & Filter | Sort | lớn | có | có | có | có |
| Sort & Filter | Filter | lớn | có | có | có | không |
| Sort & Filter | Clear, Reapply (mờ), Advanced | nhỏ | có | có | có | không |
| Data Tools | Text to Columns | lớn | có | có | có | không |
| Data Tools | Flash Fill, Remove Duplicates, Data Validation, Consolidate, Relationships, Manage Data Model | 1920 và 1485: nhỏ, có nhãn; 1366: chỉ icon | có | có | chỉ icon | Data Validation có ▾ |
| Forecast | What-If Analysis | lớn | có | có | có | có |
| Forecast | Forecast Sheet | lớn | có | có | có | không |
| Outline | Group, Ungroup | nhỏ | có | có | có | có |
| Outline | Subtotal | nhỏ | có | có | có | không |
| Outline | Show Detail, Hide Detail (mờ) | nhỏ, icon | có | chỉ icon | chỉ icon | không |

## Nhóm Charts: chi tiết từng nút

Đây là bảng yêu cầu riêng. Vị trí đo bằng UIA ở 1920 px, khớp ảnh.

| # | Nút | Vị trí 1920 (x, y, w, h) | Nhãn 1920 | Nhãn 1485 | Nhãn 1366 | Icon | Nội dung ▾ |
|---|---|---|---|---|---|---|---|
| 1 | Recommended Charts | 674, 265, 86, 76 | có, hai dòng | có | có | lớn, biểu đồ cột và dấu hỏi | không có |
| 2 | Column or Bar Chart | 762, 265, 40, 24 | không | không | không | nhỏ, cột xanh và xám | 2-D Column (3), 3-D Column (4), 2-D Bar (3), 3-D Bar (3), More Column Charts... |
| 3 | Line or Area Chart | 762, 291, 40, 24 | không | không | không | nhỏ, đường có điểm | 2-D Line (nhiều biểu tượng), 3-D Line (1), 2-D Area (3), 3-D Area, More Line Charts... |
| 4 | Pie or Doughnut Chart | 762, 317, 40, 24 | không | không | không | nhỏ, hình tròn có phần tách | 2-D Pie (3), 3-D Pie (1), Doughnut (1), More Pie Charts... |
| 5 | Hierarchy Chart | 804, 265, 40, 24 | không | không | không | nhỏ, lưới ô | Treemap (1), Sunburst (1), More Hierarchy Charts... |
| 6 | Statistic Chart | 804, 291, 40, 24 | không | không | không | nhỏ, cột histogram | Histogram (2: Histogram và Pareto), Box and Whisker (1), More Statistical Charts... |
| 7 | Scatter (X, Y) or Bubble Chart | 804, 317, 40, 24 | không | không | không | nhỏ, chấm rải rác | Scatter (6), Bubble (2), More Scatter Charts... |
| 8 | Waterfall, Funnel, Stock, Surface, or Radar Chart | 846, 265, 40, 24 | không | không | không | nhỏ, bậc thang | Waterfall (1), Funnel (1), Stock (4), Surface (4), More Stock Charts... Radar không thấy trong ảnh popup |
| 9 | Combo Chart | 846, 291, 40, 24 | không | không | không | nhỏ, cột và đường | Combo (3), Create Custom Combo Chart... |
| 10 | Maps | 888, 265, 42, 76 | có, dưới icon | có | có | lớn, quả địa cầu | Filled Map (1), More Map Charts... |
| 11 | PivotChart | 932, 265, 61, 76 | có, dưới icon | có | có | lớn, bảng và cột | PivotChart, PivotChart & PivotTable |

Ghi chú nhóm Charts: ô lưới 3 × 3 có thứ tự hàng 1 là Column, Hierarchy, Waterfall; hàng 2 là Line, Statistic, Combo; hàng 3 là Pie, Scatter, trống. Tiêu đề nhóm "Charts" và nút mở hộp thoại nằm ở dưới.

## Khác biệt với HST hiện tại

- Icon Column, Line và Pie trong HST giống nhau. Trong tham chiếu, mỗi loại có icon riêng: cột, đường có điểm, và hình tròn có phần tách.
- Thứ tự và số nút của lưới Charts (3 × 3 cộng hai nút lớn Maps và PivotChart) cần đối chiếu với HST trước khi sửa.
- Ở 1366 px tham chiếu gộp nhiều nhóm (Illustrations, Text, Symbols) thành nút có menu. Cần kiểm tra HST có gộp cùng nhóm ở cùng bề rộng hay không.

## Hạn chế

- Icon size là ước lượng. Không có số đo pixel chính xác của icon.
- Danh sách trong ▾ đọc từ ảnh popup. Tên từng biến thể không đọc được rõ ở mọi mục.
- Các thẻ đo ở 1920, 1485, 1366 px. Không có ảnh 1100 đến 1320 px và không đo 150%.
- Radar chưa thấy trong popup số 8.

## Thẻ Review và View

Nguồn: `reference/word-reference/rest/excel-rest-{Review,View}-{1920,1485,1366}.png`, đọc từng ảnh.

| Thẻ | Nhóm | Nút | 1920 | 1485 | 1366 | ▾ |
|---|---|---|---|---|---|---|
| Review | Proofing | Spelling, Thesaurus, Workbook Statistics | có nhãn | có nhãn | có nhãn | không |
| Review | Accessibility | Check Accessibility | lớn, có nhãn | lớn, có nhãn | lớn, có nhãn | có |
| Review | Insights | Smart Lookup | lớn, có nhãn | lớn, có nhãn | lớn, có nhãn | không |
| Review | Language | Translate | lớn, có nhãn | lớn, có nhãn | lớn, có nhãn | không |
| Review | Comments | New Comment | lớn, có nhãn | lớn, có nhãn | lớn, có nhãn | không |
| Review | Comments | Delete (mờ) | lớn, có nhãn | lớn, có nhãn | lớn, có nhãn | có |
| Review | Comments | Previous, Next (mờ) | lớn, có nhãn | lớn, có nhãn | lớn, có nhãn | không |
| Review | Comments | Show/Hide Comment (mờ), Show All Comments | có nhãn | có nhãn | có nhãn | không |
| Review | Protect | Protect Sheet, Protect Workbook, Allow Edit Ranges | lớn, có nhãn | lớn, có nhãn | lớn, có nhãn | không |
| Review | Protect | Unshare Workbook (mờ) | lớn, có nhãn | lớn, có nhãn | lớn, có nhãn | không |
| Review | Ink | Hide Ink | lớn, có nhãn | lớn, có nhãn | lớn, có nhãn | có |
| View | Workbook Views | Normal, Page Break Preview, Page Layout, Custom Views | lớn, có nhãn | lớn, có nhãn | lớn, có nhãn | Custom Views có ▾ |
| View | Show | Ruler (mờ), Gridlines, Headings, Formula Bar (ô chọn) | có nhãn | có nhãn | có nhãn | không |
| View | Zoom | Zoom, 100%, Zoom to Selection | lớn, có nhãn | lớn, có nhãn | lớn, có nhãn | không |
| View | Window | New Window, Arrange All, Freeze Panes | lớn, có nhãn | lớn, có nhãn | lớn, có nhãn | Freeze Panes có ▾ |
| View | Window | Split, Hide, Unhide (mờ) | nhỏ, có nhãn | nhỏ, có nhãn | nhỏ, có nhãn | không |
| View | Window | Switch Windows | lớn, có nhãn | lớn, có nhãn | lớn, có nhãn | có |
| View | Macros | Macros | lớn, có nhãn | lớn, có nhãn | lớn, có nhãn | có |

Ghi chú: mọi nút trong Review và View có nhãn ở cả ba bề rộng. Không có gộp nhóm trong hai thẻ này.

## Quét hẹp 1320 → 1100 px: Home và Insert

Nguồn: `reference/word-reference/narrow/excel-narrow-{Home,Insert}-{1320…1100}.png`, đọc từng ảnh.

| Thẻ | Bề rộng | Thay đổi so với bề rộng liền trên |
|---|---|---|
| Home | 1320 | Wrap Text, Merge & Center chỉ icon. Editing: AutoSum, Fill, Clear chỉ icon; Sort & Filter, Find & Select có nhãn. Styles và Cells có nhãn. |
| Home | 1280 | Giữ như 1320; Cells chuyển sang nhãn nhỏ xếp dọc. |
| Home | 1240 và 1200 | Styles: Conditional Formatting, Format as Table, Cell Styles có nhãn nhỏ. Cells có nhãn. Editing giữ như 1280. |
| Home | 1160 | Editing: Sort & Filter, Find & Select chỉ icon. |
| Home | 1120 và 1100 | Giữ như 1160; Styles và Cells vẫn có nhãn. |
| Insert | 1320 | Tables có nhãn; Illustrations gộp thành "Illustrations"; Charts: chỉ Recommended Charts, Maps, PivotChart có nhãn; Sparklines có nhãn Line, Column, Win/Loss; Filters có nhãn Slicer, Timeline; Text gộp thành "Text ▾"; Symbols gộp thành "Symbols ▾". |
| Insert | 1280 và 1240 | Giữ như 1320; Sparklines và Filters xếp dọc. |
| Insert | 1200 | Add-ins gộp thành "Add-ins ▾". Tours có nhãn "3D Map ▾". |
| Insert | 1160 | Filters gộp thành "Filters ▾" có nhãn. Sparklines vẫn có Line, Column, Win/Loss. |
| Insert | 1120 | Sparklines gộp thành "Sparklines ▾" có nhãn. |
| Insert | 1100 | Tables gộp thành "Tables ▾" có nhãn; Illustrations gộp thành "Illustrations ▾" có nhãn; Add-ins gộp; Charts giữ chỉ ba nút có nhãn. |

## Unresolved questions

- Radar nằm ở popup nào trong nhóm Waterfall, Funnel, Stock, Surface?
- Có cần đo lại ở 1100 đến 1320 px để xác nhận thứ tự gộp của Illustrations và Text không?
