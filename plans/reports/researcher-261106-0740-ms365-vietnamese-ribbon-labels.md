# Microsoft 365 Vietnamese ribbon labels (Word, Excel, PowerPoint, Windows): evidence report

Date: 2026-11-06 (Asia/Saigon). Scope: tab and group labels listed in
`plans/261106-0251-ribbon-office-parity/gap-inventory.md`. Read-only research.

## Bottom line

1. **No public source quotes the current M365 strings with certainty.** Microsoft's vi-vn support pages contradict
   each other, even within one article. For example, the 2026 Excel shortcuts page uses "Trang đầu" and "Trang chủ",
   and the Word shortcuts page uses "Bố cục" and "Bố trí", and "Tham khảo" and "Tham chiếu". Many pages are machine
   translated (for example "tab Nhà", "nhóm Mục Chính quyền", "Chiếu hình"). The `ms.date` stamps on vi pages are all
   2025–2026 and cannot separate old text from new.
2. **The real product strings are downloadable but encoded.** I pulled the current Current Channel build 16.0.20527.20150
   vi-vn language stream from the public Office CDN, using HTTP Range requests and no install:
   `WWINTL.DLL`, `XLINTL32.DLL`, `PPINTL.DLL` and `MSOINTL.DLL`. The UI strings are in a proprietary compressed
   resource (PE type 234, magic `03 02 CE FA`, a 296-char alphabet followed by an LZ/Huffman-style stream), which is
   undocumented. Plain-text search finds no ribbon labels. Decoding it, or taking screenshots of a real vi-vn install,
   is the only way to reach a VERIFIED state (see Unresolved questions).
3. **Best current evidence: which way it points.** For most labels, the majority across about 1,700 vi-vn support pages
   agrees with the Vietnamese Office 2010/2016 UI screenshots. Localized strings normally persist unless the English
   source string changes. So the old labels are the best bet for M365 where both sources agree. This contradicts
   several "(V)/(C)" picks in gap-inventory.md:
   - **Home = "Trang đầu"**, not "Trang chủ". There are 145 pages with "tab Trang đầu" and 23 with "tab Trang chủ"
     (another 57 have the MT artefact "Nhà"), and the 2016 and 2010 screenshots both show "Trang đầu". HST already uses
     Trang đầu, so keep it.
   - **Word Layout = "Bố trí"**, not "Bố cục". Word pages say "tab Bố trí" 26 times and "Bố cục" once, and the Word 2016
     screenshot shows "Bố trí". HST currently uses "Bố cục", so change it to "Bố trí".
   - **References: conflicted.** "Tham chiếu" appears in 10 pages and "Tham khảo" in 6. The en/vi-aligned pairs favour
     Tham khảo 4–2, and the 2016 screenshot shows "Tham khảo". Keep HST "Tham khảo" with confidence L until a screenshot
     settles it.
   - **View: conflicted, and it differs by app.** Excel pages say "Dạng xem" 31 times and "Xem" 3 times. PowerPoint
     says "Xem" 61 to "Dạng xem" 43, and Word 10 to 12. The 2010 and 2016 screenshots show "Xem". Keep "Xem"
     everywhere with confidence L. One label across apps is simpler and is what the screenshots show.
   - **Font group: "Phông chữ" or "Phông".** Docs have 32 pages with "nhóm Phông chữ" and none with a bare "nhóm Phông".
     The 2010 and 2016 screenshots show "Phông", and the Microsoft Terminology Collection's term for "font" is
     "phông chữ". This looks like a later terminology change, so use "Phông chữ" (confidence M).
   - **Editing group: "Chỉnh sửa"** (10 pages). The Excel 2010 screenshot shows "Soạn thảo", which looks like an old
     string. Use "Chỉnh sửa" (M).
   - **Get & Transform Data = "Tải & Chuyển đổi Dữ liệu"** (5 pages), not "Lấy & Chuyển đổi Dữ liệu" (0 pages).
   - **Queries & Connections**: the docs show "Kết nối & Truy vấn" (1 page) and the older "Kết nối" (18). Low
     confidence.
   - **Outline (Excel Data tab) = "Đại cương"** (3 pages and 6 aligned pairs), not "Dàn bài".
   - **Sort & Filter: conflicted.** "Sắp xếp & Bộ lọc" appears 4 times in aligned pairs and "Sắp xếp & Lọc" 2 times.
     The Excel 2010 screenshot's Home Editing button reads "Sắp xếp & Lọc", but that is a button, not this Data-tab
     group. Low confidence.
   - **Captions: conflicted** between "Chú thích" (2) and "Phụ đề" (1). Captions & Subtitles (PowerPoint) is "Phụ đề"
     (L).
   - **Table of Authorities**: the docs only give the MT-garbled "Mục Chính quyền". The Terminology Collection gives
     "danh mục các căn cứ", so use "Danh mục Căn cứ" (U).
   - **Mailings = "Gửi thư"** (12 pages). "tab Thư" on vi-vn pages is always the **Outlook** Message tab, never Word
     Mailings.

Confidence scale:
- **H**: at least 5 independent vi-vn pages plus agreement from screenshots or aligned pairs, with no real conflict.
- **M**: at least 2 pages, or 1 page plus a screenshot, with no conflict.
- **L**: a single page, or conflicting sources.
- **U**: no UI-context hit. The best guess comes from the Microsoft Terminology Collection (TC) or a sibling label.

URL prefix `sm:/` stands for `https://support.microsoft.com/vi-vn/`. Counts are the number of vi-vn pages containing
`tab X` or `nhóm X` in UI context. "A" marks en-us/vi-vn aligned pairs: the same article's `<b>X</b> tab/group` in
English, zipped with `tab/nhóm <b>Y</b>` in Vietnamese.

## Word (Windows, M365)

| English | Current vi (recommended) | Conf. | Evidence / source URLs |
|---|---|---|---|
| **Tab** File | Tệp | H | 77 pages; sm:/office/95ef89dd-7142-4b50-afb2-f762f663ceb2 |
| **Tab** Home | Trang đầu (alt "Trang chủ") | M | 145 vs 23 pages; A: 72 vs 11; X16. sm:/word/use-the-format-painter, sm:/office/95ef89dd-7142-4b50-afb2-f762f663ceb2 (uses both) |
| **Tab** Insert | Chèn | H | 117 pages; X16 |
| **Tab** Draw | Vẽ | H | 12 pages; sm:/word/edit-your-document-with-natural-gestures |
| **Tab** Design | Thiết kế | H | A: 73; X16 |
| **Tab** Layout | Bố trí (alt "Bố cục") | M | Word pages 26 vs 1; X16. sm:/word/control-hyphenation, sm:/word/add-or-remove-line-numbers |
| **Tab** References | Tham khảo / Tham chiếu (conflict) | L | Tham chiếu 10 pages (sm:/word/add-or-change-sources-citations-and-bibliographies); Tham khảo 6 pages (sm:/word/create-a-table-of-authorities, sm:/word/add-format-or-delete-captions-in-word); X16 = Tham khảo; TC "reference" = tham khảo |
| **Tab** Mailings | Gửi thư | H | 12 pages, A: 11; X16. sm:/word/create-and-print-a-single-envelope-in-word |
| **Tab** Review | Xem lại | H | 40 pages; X16. sm:/word/using-modern-comments-in-word |
| **Tab** View | Xem (alt "Dạng xem") | L | Word pages 10 vs 12; X16 = Xem. sm:/word/view-and-compare-documents-side-by-side |
| **Tab** Help | Trợ giúp | M | PowerPoint shortcuts page (sm:/office/ebb3d20e-dcd4-444f-a38e-bb5c5ed180f4); "Trợ giúp>" breadcrumbs, 6 pages |
| **Tab** Developer | Nhà phát triển | H | 16 pages; sm:/office/add-ins/show-the-developer-tab, sm:/word/about-content-controls |
| ctx Table Design | Thiết kế Bảng | M | A: 3; sm:/powerpoint/change-the-look-of-a-table |
| ctx Table Layout | Bố trí Bảng | H | 12+ pages; sm:/word/resize-a-table-column-or-row |
| ctx Picture Format | Định dạng Ảnh | M | A: "Định dạng ảnh" 14, "Định dạng Ảnh" 3 (case varies); sm:/office/graphics-visuals/crop-a-picture-in-office |
| ctx Shape Format | Định dạng Hình dạng | H | A: 28; sm:/word/add-a-drawing-to-a-document |
| ctx Header & Footer | Đầu trang & Chân trang | L | A: 2 |
| ctx Chart Design | Thiết kế Biểu đồ | H | A: 25; sm:/word/present-data-in-a-chart |
| ctx Chart Format | Định dạng | L | sibling contextual tabs; no aligned hit |
| Clipboard | Bảng tạm | H | 14 pages; X16, X10. sm:/word/use-the-format-painter |
| Font | Phông chữ (UI 2016: "Phông") | M | 32 pages; TC. sm:/word/change-the-default-font-in-word |
| Paragraph | Đoạn văn | H | 28 pages; X16. sm:/word/define-new-bullets-numbers-and-multilevel-lists |
| Styles | Kiểu | H | X16, X10; A: 5 |
| Editing | Chỉnh sửa | M | 10 pages; A: 5 |
| Voice | Giọng nói | U | TC "voice" |
| Editor | Trình soạn thảo | U | TC "Editor" = Trình soạn thảo |
| Add-ins | Phần bổ trợ | L | sm:/word/add-clip-art-to-your-file |
| Pages | Trang | M | sm:/word/add-a-cover-page-in-word (2 pages) |
| Tables | Bảng | L | sm:/word/add-a-signature-line |
| Illustrations | Hình minh họa (alt "Minh họa") | M | 7 vs 6 pages. sm:/word/add-a-drawing-to-a-document vs sm:/office/graphics-visuals/create-a-flow-chart-with-smartart |
| Media | Phương tiện | L | sm:/powerpoint/training/insert-a-video-from-youtube-or-another-site |
| Links | Liên kết (alt "Nối kết") | M | 3 vs 2 pages. sm:/powerpoint/create-and-present-a-custom-show |
| Comments | Nhận xét | U | TC; "Nhận xét" is used for the commands |
| Header & Footer | Đầu trang & Chân trang | L | 1 page |
| Text | Văn bản | H | 12 pages |
| Symbols | Ký hiệu | M | sm:/word/insert-mathematical-symbols, sm:/word/keep-text-together-in-word |
| Document Formatting | Định dạng Tài liệu | L | sm:/word/word-for-new-users |
| Page Background | Nền Trang | M | sm:/word/insert-a-picture-watermark, sm:/word/use-a-custom-watermark |
| Page Setup | Thiết lập Trang | H | 13 pages; X10. sm:/word/add-or-remove-line-numbers |
| Paragraph (Layout tab) | Đoạn văn | H | as Home |
| Arrange | Sắp xếp | H | 7 pages; A: 19 |
| Table of Contents | Mục lục | L | breadcrumb "Tham khảo>Mục lục": sm:/word/delete-a-table-of-contents, sm:/word/format-or-customize-a-table-of-contents-in-word |
| Footnotes | Cước chú | L | command "Chèn Cước chú" (sm:/word/add-footnotes-and-endnotes); no group hit |
| Research | Nghiên cứu | U | TC |
| Citations & Bibliography | Trích dẫn & Danh mục tham khảo | M | sm:/word/add-citations-in-a-word-document, sm:/word/apa-mla-chicago-automatically-format-bibliographies |
| Captions | Chú thích (alt "Phụ đề") | L | sm:/word/add-chapter-numbers-to-captions-in-word vs sm:/word/add-format-or-delete-captions-in-word |
| Index | Chỉ mục | L | breadcrumb "Tham khảo > Cập nhật Chỉ mục": sm:/word/create-and-update-an-index |
| Table of Authorities | Danh mục Căn cứ | U | TC "table of authorities" = danh mục các căn cứ; docs MT "Mục Chính quyền" |
| Create | Tạo | M | sm:/word/create-and-print-a-single-envelope-in-word |
| Start Mail Merge | Bắt đầu Phối Thư | L | button name "Bắt đầu Phối Thư": sm:/word/how-to-restore-a-mail-merge-main-document-to-a-normal-word-document-in-word |
| Write & Insert Fields | Viết & Chèn Trường | M | sm:/word/insert-mail-merge-fields; A: 1 |
| Preview Results | Xem trước Kết quả | M | sm:/word/mail-merge-preview-results; A: 1 |
| Finish | Hoàn tất | U | TC |
| Proofing | Soát lỗi (2007 string "Kiểm lỗi") | U | only "nhóm Kiểm lỗi" for Word 2007 (sm:/word/troubleshoot-checking-spelling-and-grammar-in-multiple-languages) |
| Speech | Giọng nói | U | TC |
| Accessibility | Trợ năng | L | "Kiểm tra Trợ năng", "tab Trợ năng" (Excel) |
| Language | Ngôn ngữ | M | sm:/word/troubleshoot-checking-spelling-and-grammar-in-multiple-languages |
| Tracking | Theo dõi | M | sm:/office/collab-files/turn-on-track-changes, sm:/word/basic-tasks-in-word |
| Changes | Thay đổi | L | sm:/word/training/track-changes-in-word |
| Compare | So sánh | L | sm:/word/compare-document-differences-using-the-legal-blackline-option |
| Protect | Bảo vệ | M | 6 pages (mostly Excel) |
| Ink | Viết tay | U | TC "ink" = mực; "Trình soạn thảo Viết tay" is the feature name |
| Views | Dạng xem | L | A: 1 |
| Immersive | Chân thực | U | TC "Immersive Reader" = Trình đọc Chân thực |
| Page Movement | Di chuyển Trang | U | — |
| Show | Hiện (alt "Hiển thị") | L | 6 pages (Excel); "nhóm Hiển thị" in View context: sm:/powerpoint pages |
| Zoom | Thu phóng | M | sm:/excel/zoom-in-or-out-of-a-document-presentation-or-worksheet |
| Window | Cửa sổ | M | sm:/word/view-and-compare-documents-side-by-side |
| Macros | Macro | U | TC |
| Help (Help tab group) | Trợ giúp | U | — |
| Code | Mã | L | sm:/excel/macro-error |
| Controls | Điều khiển | H | 5 pages; sm:/word/about-content-controls |
| Mapping | Ánh xạ | U | — |
| Templates | Mẫu | U | TC |
| Table Style Options | Tùy chọn Kiểu Bảng | M | 3 pages; sm:/powerpoint/change-the-look-of-a-table |
| Table Styles | Kiểu Bảng | L | sm:/powerpoint/change-the-look-of-a-table |
| Borders | Viền | U | — |
| Table (Layout ctx) | Bảng | L | sm:/word/add-a-signature-line ("tab Bố trí, nhóm Bảng") |
| Draw (Layout ctx) | Vẽ | U | — |
| Rows & Columns | Hàng & Cột (alt "Hàng và Cột") | M | 9 vs 4 hits. sm:/word/delete-a-table-1 |
| Merge | Phối | M | sm:/powerpoint/merge-or-split-table-cells-in-powerpoint; A had "Sáp nhập" once (MT) |
| Cell Size | Kích cỡ Ô | H | 12 hits; sm:/word/resize-a-table-column-or-row |
| Alignment | Căn chỉnh | H | X10; 4 pages |
| Data | Dữ liệu | H | 9 pages |
| Adjust | Điều chỉnh | M | sm:/office/graphics-visuals/crop-a-picture-in-office |
| Picture Styles | Kiểu Ảnh | U | TC "picture styles" = Kiểu Ảnh |
| Size | Kích cỡ | H | 6 pages; A: 20 |
| Insert Shapes | Chèn Hình dạng | M | sm:/word/add-a-drawing-to-a-document |
| Shape Styles | Kiểu Hình dạng | H | 14 pages |
| WordArt Styles | Kiểu WordArt | H | 7 pages; A: 17 |
| Insert (H&F ctx) | Chèn | L | sibling |
| Navigation | Dẫn hướng | U | TC |
| Options | Tùy chọn | M | A: 2 |
| Position | Vị trí | M | sm:/word/present-data-in-a-chart (chart) |
| Close | Đóng | L | sm:/powerpoint/rename-a-slide-layout (master view) |
| Chart Layouts | Bố trí Biểu đồ | H | 6 pages |
| Chart Styles | Kiểu Biểu đồ | M | sm:/word/present-data-in-a-chart |
| Type | Loại | M | sm:/excel/change-the-chart-type-of-an-existing-chart |
| Current Selection | Vùng chọn Hiện tại | H | 16 pages |

## Excel (Windows, M365)

| English | Current vi (recommended) | Conf. | Evidence / source URLs |
|---|---|---|---|
| **Tab** Home | Trang đầu (alt "Trang chủ") | M | Excel pages 38 vs 5; A: 31 vs 2; X10. sm:/office/1798d9d5-842a-42b8-9c99-9b7213f0040f (both) |
| **Tab** Insert | Chèn | H | X10; A: 14 |
| **Tab** Draw | Vẽ | M | as Word |
| **Tab** Page Layout | Bố trí Trang | H | A: 23; X10. sm:/excel/scale-a-worksheet |
| **Tab** Formulas | Công thức | H | A: 15; X10 |
| **Tab** Data | Dữ liệu | H | A: 44; X10 |
| **Tab** Review | Xem lại | H | X10; sm:/excel/lock-cells-to-protect-them-in-excel |
| **Tab** View | Dạng xem (screenshot 2010: "Xem") | L | Excel pages 31 vs 3; A: 25 vs 2; X10 = Xem. sm:/excel/compare-two-or-more-worksheets-at-the-same-time |
| **Tab** Help | Trợ giúp | M | "Trợ giúp>Phản hồi" breadcrumbs: sm:/excel/python/python-in-excel-code-editor |
| **Tab** Developer | Nhà phát triển | H | A: 9; sm:/excel/group-copy-move-or-align-controls-on-a-worksheet |
| ctx Table Design | Thiết kế Bảng | M | A: 3 |
| ctx PivotTable Analyze | Phân tích PivotTable | H | A: 64; sm:/excel/expand-collapse-or-show-details-in-a-pivottable-or-pivotchart |
| ctx Chart Design | Thiết kế Biểu đồ | H | A: 13 (+9 lower-case "biểu đồ"); sm:/excel/move-or-resize-a-chart |
| ctx Chart Format | Định dạng | L | sibling |
| ctx Picture Format / Shape Format | Định dạng Ảnh / Định dạng Hình dạng | M/H | as Word |
| Clipboard | Bảng tạm | H | A: 4; X10 |
| Font | Phông chữ (2010: "Phông") | M | A: 3; X10 = Phông |
| Alignment | Căn chỉnh | H | A: 5; X10; sm:/excel/wrap-text-in-a-cell-in-excel |
| Number | Số | H | X10; sm:/excel/insert-julian-dates-functions |
| Styles | Kiểu | H | X10; sm:/excel/copy-cell-styles-from-another-workbook |
| Cells | Ô | H | X10; sm:/excel/wrap-text-in-a-cell-in-excel |
| Editing | Chỉnh sửa (2010: "Soạn thảo") | M | A: 4; sm:/excel/how-to-compare-data-in-two-columns-to-find-duplicates-in-excel |
| Analysis | Phân tích | M | A: 3; sm:/excel/load-the-solver-add-in-in-excel |
| Tables | Bảng | U | sibling (Word Insert) |
| Illustrations | Minh họa (alt "Hình minh họa") | L | A in Excel: "Minh họa" 2 |
| Add-ins | Phần bổ trợ | L | as Word |
| Charts | Biểu đồ | L | sm:/excel/present-your-data-in-a-bubble-chart |
| Tours | Chuyến tham quan | U | — |
| Sparklines | Biểu đồ thu nhỏ | M | sm:/excel/analyze-trends-in-data-using-sparklines; A: 1 |
| Filters | Bộ lọc | U | TC |
| Links | Liên kết | M | as Word |
| Comments | Nhận xét | U | — |
| Text | Văn bản | H | — |
| Symbols | Ký hiệu | M | as Word |
| Themes | Chủ đề | H | 5 pages; sm:/excel/present-your-data-in-a-scatter-chart-or-a-line-chart |
| Page Setup | Thiết lập Trang | H | A: 9 |
| Scale to Fit | Co giãn cho vừa | L | sm:/excel/scale-a-worksheet; A: 1 |
| Sheet Options | Tùy chọn Trang tính | M | A: 3; sm:/excel/print-gridlines-in-a-worksheet |
| Arrange | Sắp xếp | H | — |
| Function Library | Thư viện Hàm | L | sm:/excel/what-s-new-changes-made-to-excel-functions; TC |
| Defined Names | Tên đã Xác định | M | A: 3; sm:/excel/use-the-name-manager-in-excel |
| Formula Auditing | Kiểm nghiệm Công thức | H | A: 4; sm:/excel/watch-a-formula-and-its-result-by-using-the-watch-window |
| Calculation | Tính toán | M | A: 3; sm:/excel/change-formula-recalculation-iteration-or-precision-in-excel |
| Get & Transform Data | Tải & Chuyển đổi Dữ liệu | M | 5 pages; A: 3; sm:/excel/get-started/split-data-into-multiple-columns |
| Queries & Connections | Truy vấn & Kết nối? (docs: "Kết nối & Truy vấn") | L | sm:/excel/refresh-an-external-data-connection-in-excel |
| Data Types | Kiểu Dữ liệu | L | sm:/excel/linked-data-types-faq-and-tips |
| Sort & Filter | Sắp xếp & Lọc (alt "Sắp xếp & Bộ lọc") | L | A: Bộ lọc 4; text: Lọc 2. sm:/excel/protect-a-worksheet |
| Data Tools | Công cụ Dữ liệu | M | A: 3; sm:/excel/get-started/apply-data-validation-to-cells |
| Forecast | Dự báo | L | sm:/excel/create-a-forecast-in-excel-for-windows |
| Outline | Đại cương | M | A: 6; sm:/excel/remove-subtotals-in-a-list-of-data-in-a-worksheet |
| Proofing | Soát lỗi | U | see Word |
| Accessibility | Trợ năng | L | — |
| Insights | Thông tin chuyên sâu | U | — |
| Language | Ngôn ngữ | M | — |
| Changes | Thay đổi | L | — |
| Notes | Ghi chú | U | — |
| Protect | Bảo vệ | H | sm:/excel/lock-cells-to-protect-them-in-excel |
| Ink | Viết tay | U | — |
| Sheet View | Dạng xem Trang tính | L | sm:/excel/create-and-manage-sheet-views-in-excel |
| Workbook Views | Dạng xem Sổ làm việc | M | sm:/excel/insert-move-or-delete-page-breaks-in-a-worksheet |
| Show | Hiện | M | sm:/excel/show-or-hide-gridlines-on-a-worksheet |
| Zoom | Thu phóng | M | sm:/excel/zoom-in-or-out-of-a-document-presentation-or-worksheet |
| Window | Cửa sổ | M | sm:/excel/compare-two-or-more-worksheets-at-the-same-time |
| Macros | Macro | U | — |
| Code | Mã | L | sm:/excel/macro-error |
| Controls | Điều khiển | H | sm:/excel/why-are-form-related-commands-or-controls-on-the-ribbon-disabled |
| XML | XML | L | sm:/excel/refresh-an-external-data-connection-in-excel |
| Properties | Thuộc tính | U | TC |
| Tools | Công cụ | M | A: 8; sm:/excel/apply-a-table-style-without-inserting-an-excel-table |
| Table Style Options / Table Styles | Tùy chọn Kiểu Bảng / Kiểu Bảng | M/L | as Word |
| PivotTable | PivotTable | H | A: 14 |
| Data (PivotTable Analyze) | Dữ liệu | H | A: 12; sm:/excel/change-the-source-data-for-a-pivottable |
| Actions | Hành động | M | A: 4; sm:/excel/select-data-in-a-pivottable |
| Filter (PivotTable Analyze) | Lọc | U | — |
| Calculations | Tính toán | H | A: 11; sm:/excel/calculate-values-in-a-pivottable |
| Chart Layouts / Chart Styles / Type / Location | Bố trí Biểu đồ / Kiểu Biểu đồ / Loại / Vị trí | H/M/M/M | sm:/excel/move-or-resize-a-chart |
| Current Selection | Vùng chọn Hiện tại | H | A: 5 |
| Adjust / Picture Styles / Size / Insert Shapes / Shape Styles | Điều chỉnh / Kiểu Ảnh / Kích cỡ / Chèn Hình dạng / Kiểu Hình dạng | M/U/H/M/H | as Word |

## PowerPoint (Windows, M365)

| English | Current vi (recommended) | Conf. | Evidence / source URLs |
|---|---|---|---|
| **Tab** Home | Trang đầu | M | PowerPoint pages 116 vs 6; A: 18 vs 1. sm:/powerpoint/add-text-bullets-and-sub-bullets |
| **Tab** Insert | Chèn | H | A: 27 |
| **Tab** Draw | Vẽ | H | sm:/office/ebb3d20e-dcd4-444f-a38e-bb5c5ed180f4 |
| **Tab** Design | Thiết kế | H | A: 30 |
| **Tab** Transitions | Chuyển tiếp | H | A: 14; sm:/powerpoint/training/add-change-or-remove-transitions-between-slides |
| **Tab** Animations | Hoạt hình | H | A: 37 |
| **Tab** Slide Show | Trình chiếu (docs often "Trình Chiếu") | H (case: L) | A: 13 vs 5; sm:/powerpoint/present-your-slide-show |
| **Tab** Record | Ghi | M | sm:/powerpoint/turn-your-presentation-into-a-video; shortcuts page |
| **Tab** Review | Xem lại | H | — |
| **Tab** View | Xem (alt "Dạng xem") | L | PowerPoint pages 61 vs 43; A: 12 vs 9. sm:/powerpoint/basic-tasks-for-creating-a-powerpoint-presentation vs sm:/powerpoint/turn-your-mouse-into-a-laser-pointer |
| **Tab** Help | Trợ giúp | M | sm:/office/ebb3d20e-dcd4-444f-a38e-bb5c5ed180f4 |
| **Tab** Developer | Nhà phát triển | M | as Word/Excel |
| ctx Table Design / Table Layout | Thiết kế Bảng / Bố trí Bảng | M/H | sm:/powerpoint/change-the-size-of-a-table-column-or-row-in-powerpoint |
| ctx Picture/Shape Format | Định dạng Ảnh / Định dạng Hình dạng | M/H | — |
| ctx Chart Design / Format | Thiết kế Biểu đồ / Định dạng | H/L | sm:/powerpoint/change-the-layout-or-style-of-a-chart |
| ctx Playback | Phát lại | H | A: 18; sm:/powerpoint/set-a-video-to-play-full-screen |
| Clipboard | Bảng tạm | H | sm:/powerpoint/import-content-from-other-applications-into-powerpoint |
| Slides | Trang chiếu | M | 2 hits (Home tab); TC |
| Font | Phông chữ | M | — |
| Paragraph | Đoạn văn | H | sm:/powerpoint/add-text-bullets-and-sub-bullets |
| Drawing | Vẽ (docs) / Bản vẽ | L | "tab Trang đầu, nhóm Vẽ": sm:/powerpoint/align-your-content-quickly-and-easily-with-auto-fix |
| Editing | Chỉnh sửa | M | sm:/powerpoint/select-individual-objects-on-a-slide |
| Voice | Giọng nói | U | — |
| Designer | Trình thiết kế | U | TC |
| Tables | Bảng | U | — |
| Images | Hình ảnh | M | 5 pages; A: 2 |
| Illustrations | Hình minh họa | M | sm:/powerpoint/change-the-layout-or-style-of-a-chart |
| Add-ins / Links / Comments / Text / Symbols | Phần bổ trợ / Liên kết / Nhận xét / Văn bản / Ký hiệu | L/M/U/H/M | sm:/powerpoint/add-sound-effects-to-an-animation-or-hyperlink |
| Media | Phương tiện | M | A: 2 |
| Themes | Chủ đề | H | sm:/powerpoint/training/add-color-and-design-to-your-slides-with-themes |
| Customize | Tùy chỉnh | H | 6 pages; sm:/powerpoint/change-the-page-layout |
| Variants | Biến thể | M | 4 hits (not in scope list) |
| Preview | Xem trước | U | no Transitions/Animations hit |
| Transition to This Slide | Chuyển tiếp sang Trang chiếu Này | L | text "nhóm Chuyển tiếp sang trang chiếu này" (lower-case) |
| Timing | Đặt thời gian | H | 5 pages; A: 3 |
| Animation | Hoạt hình | H | A: 7 |
| Advanced Animation | Hoạt hình Nâng cao | H | 6 pages; sm:/powerpoint/add-sound-effects-to-an-animation-or-hyperlink |
| Start Slide Show | Bắt đầu Trình chiếu | M | 7 pages, docs lower-case "Bắt đầu trình chiếu"; sm:/powerpoint/present-your-slide-show |
| Set Up | Thiết lập | M | sm:/powerpoint/turn-off-or-delete-narration-in-a-presentation |
| Monitors | Màn hình | M | sm:/powerpoint/present-on-multiple-monitors-and-view-speaker-notes-privately |
| Captions & Subtitles | Phụ đề | L | — |
| Proofing / Accessibility / Insights / Language | Soát lỗi / Trợ năng / Thông tin chuyên sâu / Ngôn ngữ | U/L/U/M | — |
| Compare / Ink | So sánh / Viết tay | L/U | — |
| Presentation Views | Dạng xem Bản trình bày | H | 10 pages; sm:/powerpoint/show-or-hide-slide-thumbnails |
| Master Views | Dạng xem Bản cái | H | 9 pages; sm:/powerpoint/add-edit-or-remove-a-placeholder-on-a-slide-layout (gap-inventory "Dạng xem Cái" is wrong) |
| Show | Hiện (alt "Hiển thị") | L | "Chọn Xem … nhóm Hiển thị" in PowerPoint pages |
| Zoom / Window | Thu phóng / Cửa sổ | M | — |
| Color/Grayscale | Màu/Thang xám | U | TC "grayscale" = tỉ lệ xám / mức xám |
| Macros / Code / Controls | Macro / Mã / Điều khiển | U/L/H | — |
| Table Style Options / Table Styles / WordArt Styles / Draw Borders | Tùy chọn Kiểu Bảng / Kiểu Bảng / Kiểu WordArt / Vẽ Viền | M/L/H/M | sm:/powerpoint/change-the-look-of-a-table |
| Table / Rows & Columns / Merge / Cell Size / Alignment / Table Size | Bảng / Hàng & Cột / Phối / Kích cỡ Ô / Căn chỉnh / Kích cỡ Bảng | L/M/M/H/H/L | sm:/powerpoint/merge-or-split-table-cells-in-powerpoint, sm:/powerpoint/add-or-delete-table-rows-and-columns |
| Arrange / Adjust / Picture Styles / Size / Insert Shapes / Shape Styles | Sắp xếp / Điều chỉnh / Kiểu Ảnh / Kích cỡ / Chèn Hình dạng / Kiểu Hình dạng | H/M/U/H/M/H | sm:/powerpoint/reduce-the-file-size-of-your-powerpoint-presentations |
| Chart Layouts / Chart Styles / Data / Type / Current Selection | Bố trí Biểu đồ / Kiểu Biểu đồ / Dữ liệu / Loại / Vùng chọn Hiện tại | H/M/H/M/H | sm:/powerpoint/change-the-plotting-order-of-categories-values-or-data-series |
| Bookmarks | Dấu trang | U | TC |
| Video Options / Audio Options | Tùy chọn Video / Tùy chọn Âm thanh | L | sm:/powerpoint/set-a-video-to-play-full-screen, sm:/powerpoint/play-music-or-other-sounds-automatically-when-a-slide-appears |

## Changes this implies for gap-inventory.md

| Item | gap-inventory now | Evidence says |
|---|---|---|
| Home tab | "Trang chủ" (C) | **Trang đầu** (M). The inventory's "most frequent" claim is reversed: 145 pages vs 23. |
| Word Layout tab | "Bố cục" (V) | **Bố trí** (M). HST uses Bố cục, so rename. |
| Word References tab | "Tham chiếu" (C) | Conflict; slight lean to **Tham khảo** (L). |
| Excel View tab | "Xem" (C) | Docs favour "Dạng xem"; screenshots show "Xem" (L) |
| Get & Transform Data | "Lấy & Chuyển đổi Dữ liệu" (U) | **Tải & Chuyển đổi Dữ liệu** (M) |
| Outline (Excel) | "Dàn bài" (V) | **Đại cương** (M) |
| Master Views | "Dạng xem Cái" (U) | **Dạng xem Bản cái** (H) |
| Illustrations | "Hình minh họa" (V) | Split: Hình minh họa 7 vs Minh họa 6 (M) |
| Rows & Columns | "Hàng và Cột" (V) | **Hàng & Cột** is more common (M) |
| Table of Authorities | "Bảng Trích dẫn" (U) | Use the TC term **Danh mục Căn cứ** (U) |
| Proofing | "Soát lỗi" (U) | Only Word 2007's "Kiểm lỗi" is attested; keep U |

## Screenshots of Vietnamese Office UI found

| URL | Version | Shows |
|---|---|---|
| https://st.quantrimang.com/photos/image/2017/03/21/Office-2016-tieng-viet.jpg (article https://quantrimang.com/cong-nghe/cach-cai-dat-giao-dien-ngon-ngu-tieng-viet-tren-microsoft-office-2016-131938, 2017) | Word 2016, vi LIP | Tabs: Tệp, Trang đầu, Chèn, Thiết kế, Bố trí, Tham khảo, Gửi thư, Xem lại, Xem. Groups: Bảng tạm, Phông, Đoạn văn, Kiểu |
| https://st.quantrimang.com/photos/image/2016/06/06/Office-2010-tieng-viet-giao-dien.jpg (article https://quantrimang.com/cong-nghe/cai-dat-giao-dien-tieng-viet-cho-microsoft-office-2010-76919, 2016) | Excel 2010, vi LIP | Tabs: Tệp, Trang đầu, Chèn, Bố trí Trang, Công thức, Dữ liệu, Xem lại, Xem. Groups: Bảng tạm, Phông, Căn chỉnh, Số, Kiểu, Ô, Soạn thảo |
| https://st.quantrimang.com/photos/image/2017/03/21/Office-2016-tieng-viet-File.jpg | Word 2016 | Backstage (File) |

There are no Microsoft 365 (2019+) Vietnamese ribbon screenshots: none on the vi-vn support pages (their images are
en-us) and none in web searches. Vietnamese tutorial sites overwhelmingly use English UI.

## Method and source credibility

- **vi-vn support corpus, medium credibility.** These are Microsoft's own text but partly machine translated and
  internally inconsistent. I fetched 1,735 vi-vn articles sequentially, one per second, from the Word, PowerPoint and
  Excel sitemaps (plus selected office/* pages), and 331 en-us counterparts for alignment. I counted `tab X` / `nhóm X`
  in UI context after NFC normalisation; some pages use decomposed Unicode, so un-normalised counts split.
- **Office 2010/2016 screenshots, high credibility for those versions only.** They show real UI strings but are 7–10
  years old.
- **Microsoft Terminology Collection (VIETNAMESE.tbx, 2024), medium credibility.** It holds generic terms, not ribbon
  strings. I used it only for U rows.
- **Office CDN vi-vn stream, highest credibility but not readable yet.** Current build 16.0.20527.20150 (CDN version
  descriptor dated 2026-11-05). Route: `Office/Data/v64.cab`, then `{ver}/s641066.cab`, then `stream.x64.vi-vn.db`
  (zlib, SQL dump with a Files/Blocks/BlockSource offset table), then a Range GET on `stream.x64.vi-vn.dat`, then zlib,
  which yields the PE DLL. The strings sit in resource type 234 in an undocumented compressed format.

## Limitations

- About 40% of the groups (the U and L rows) have no or only one UI-context occurrence. For these the recommended
  label is a best guess.
- Capitalisation in docs is inconsistent ("Định dạng Ảnh" vs "Định dạng ảnh", "Trình chiếu" vs "Trình Chiếu"). The
  real UI casing is unknown.
- Conditional tabs and groups (Copilot, Automate, Sensitivity, Python) were not researched.
- Mac and web ribbons differ and were excluded.

## Unresolved questions

1. Decoding resource type 234 in `WWINTL.DLL`, `XLINTL32.DLL` and `PPINTL.DLL` would settle every label. The en-us
   files of the same build share the first three sections byte-for-byte, so a known-plaintext attack is feasible but
   would take hours. Is that worth the effort, or is one screenshot pass on a Windows VM with the vi-vn language pack
   cheaper (it is gap-inventory open question Q1)?
2. References: "Tham khảo" or "Tham chiếu"? View: "Xem" or "Dạng xem", per app? Font: "Phông" or "Phông chữ"? These
   are the highest-visibility conflicts and need a current screenshot.
3. Should HST rename Word Layout from "Bố cục" to "Bố trí", given that the only "Bố cục" evidence is one line in the
   2026 Word shortcuts page and the same page also says "Bố trí"?
