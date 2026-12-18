# Kiểm kê hộp thoại tầng 3 — xếp hạng đầy đủ (phase 09)

Sinh bởi `reports/dialog-inventory-score.py`; dữ liệu máy đọc: `dialog-inventory.json`. Điểm = 3P + 3R + 2M + 1K + 2F + 2L (mỗi thành phần 0..1, tối đa 13). P parity (chấm tay), R ribbon, M menu/chuột phải, K phím tắt, F phản hồi, L hỏng bố cục đo được (gen, vi_VN, 100 %).

| Hạng | Đợt | id | Tên (VI / EN) | Lệnh | Điểm | P R M K F L | Nguồn | Trong danh sách |
|---:|:-:|---|---|---|---:|---|---:|:-:|
| 1 | B | `format-cells` | Định dạng ô / Format Cells | `.uno:FormatCellDialog` | 12.00 | 1 1 1 1 1 0.5 | 6 | ✓ |
| 2 | A | `character` | Phông chữ / Character | `.uno:FontDialog` | 11.67 | 1 1 0.83 1 1 0.5 | 6 | ✓ |
| 3 | A | `page-style` | Thiết lập trang: Kiểu dáng trang mặc định / Page Style | `.uno:PageDialog` | 11.50 | 1 1 0.5 1 1 0.75 | 6 | ✓ |
| 4 | A | `paragraph` | Đoạn văn / Paragraph | `.uno:ParagraphDialog` | 11.17 | 1 1 0.83 0 1 0.75 | 5 | ✓ |
| 5 | A | `picture` | Ảnh / Picture / Image Properties | `.uno:GraphicDialog` | 11.17 | 1 1 0.33 1 1 0.75 | 6 | ✓ |
| 6 | B | `insert-cells` | Chèn ô / Insert Cells | `.uno:InsertCell` | 10.83 | 1 1 0.67 1 0.5 0.75 | 6 | ✓ |
| 7 | B | `sheet-page-setup` | Thiết lập trang: Mặc định / Page Style (Sheets) | `.uno:PageFormatDialog` | 10.33 | 1 1 0.67 0 1 0.5 | 5 | ✓ |
| 8 | D | `find-replace` | Tìm và thay thế / Find and Replace | `.uno:SearchDialog` | 10.25 | 1 0.75 1 1 1 0 | 5 | ✓ |
| 9 | D | `hyperlink` | Chèn siêu kết nối / Hyperlink | `.uno:HyperlinkDialog` | 10.25 | 1 0.75 1 1 1 0 | 5 | ✓ |
| 10 | B | `sort` | Sắp xếp / Sort | `.uno:DataSort` | 10.17 | 1 1 0.33 0 1 0.75 | 5 | ✓ |
| 11 | B | `function-wizard` | Chèn hàm / Function Wizard (Insert Function) | `.uno:FunctionDialog` | 10.00 | 1 1 0.5 1 0.5 0.5 | 6 | ✓ |
| 12 | D | `options` | Tùy chọn - HST Office - Dữ liệu người dùng / Options | `.uno:OptionsTreeDialog` | 10.00 | 1 0.5 1 1 0.5 0.75 | 6 | ✓ |
| 13 | C | `slide-properties` | Thuộc tính trang / Slide Properties / Page Setup | `.uno:PageSetup` | 10.00 | 1 1 1 0 0.5 0.5 | 5 | ✓ |
| 14 | C | `slides-character` | Ký tự / Character (Slides/Draw) | `.uno:FontDialog` | 10.00 | 1 1 1 1 0.5 0 | 5 | ✓ |
| 15 | C | `slides-paragraph` | Đoạn văn / Paragraph (Slides/Draw) | `.uno:ParagraphDialog` | 10.00 | 1 1 1 0 0.5 0.5 | 5 | ✓ |
| 16 | D | `special-characters` | Ký tự đặc biệt / Special Characters | `.uno:InsertSymbol` | 10.00 | 1 0.5 1 0 1 0.75 | 5 | ✓ |
| 17 | A | `table-properties` | Thuộc tính Bảng / Table Properties | `.uno:TableDialog` | 10.00 | 1 1 0.5 0 1 0.5 | 5 | ✓ |
| 18 | C | `area` | Khu vực / Area | `.uno:FormatArea` | 9.50 | 1 1 1 0 0 0.75 | 4 | ✓ |
| 19 | C | `position-size` | Vị trí và kích thước / Position and Size | `.uno:TransformDialog` | 9.50 | 1 1 1 1 0 0.25 | 5 | ✓ |
| 20 | B | `delete-cells` | Xóa ô / Delete Cells | `.uno:DeleteCell` | 9.33 | 1 1 0.67 1 0.5 0 | 5 | ✓ |
| 21 | D | `spelling` | Chính tả: Việt / Spelling and Grammar | `.uno:SpellingAndGrammarDialog` | 9.25 | 1 0.75 1 1 0.5 0 | 5 | ✓ |
| 22 | D | `export-pdf` | Tùy chọn PDF / PDF Options | `.uno:ExportToPDF` | 9.04 | 1 0.62 0.83 0 0.5 0.75 | 5 | ✓ |
| 23 | A | `borders` | Viền và Tô bóng / Borders and Shading | `.uno:BorderDialog` | 9.00 | 1 1 0 0 1 0.5 | 4 | ✓ |
| 24 | B | `insert-chart` | Trợ lý biểu đồ / Chart Wizard | `.uno:InsertObjectChart` | 8.88 | 1 0.62 1 0 0.5 0.5 | 5 | ✓ |
| 25 | A | `page-number` | Số trang / Page Number | `.uno:PageNumberWizard` | 8.67 | 1 1 0.33 0 1 0 | 4 | ✓ |
| 26 | A | `fields` | Trường / Fields / Cross-reference | `.uno:InsertField` | 8.50 | 0.67 1 1 1 0 0.25 | 5 | ✓ |
| 27 | C | `line` | Đường / Line | `.uno:FormatLine` | 8.50 | 0.67 1 1 0 0 0.75 | 4 | ✓ |
| 28 | B | `manage-names` | Trình quản lý tên / Manage Names | `.uno:DefineName` | 8.33 | 0.67 1 0.17 1 1 0 | 5 | ✓ |
| 29 | A | `insert-table` | Chèn bảng / Insert Table | `.uno:InsertTable` | 8.17 | 1 0.5 0.33 1 1 0 | 5 | ✓ |
| 30 | A | `insert-caption` | Chèn chú thích ảnh / Insert Caption | `.uno:InsertCaptionDialog` | 8.00 | 1 1 1 0 0 0 | 3 | ✓ |
| 31 | B | `paste-special-sheets` | Dán đặc biệt / Paste Special (Sheets) | `.uno:PasteSpecial` | 8.00 | 1 0.5 1 1 0 0.25 | 5 | ✓ |
| 32 | B | `pivot-table` | Chọn nguồn / Pivot Table | `.uno:DataDataPilotRun` | 7.83 | 1 1 0.67 0 0 0.25 | 4 | ✓ |
| 33 | C | `slides-insert-table` | Chèn tệp tin / Insert Table (Slides) | `.uno:InsertTable` | 7.83 | 1 0.5 0.67 1 0.5 0 | 5 | ✓ |
| 34 | C | `slide-show-settings` | Thiết lập trình chiếu / Slide Show Settings | `.uno:PresentationDialog` | 7.67 | 1 0.5 0.33 0 1 0.25 | 5 | ✓ |
| 35 | B | `validation` | Xác thực dữ liệu / Data Validation | `.uno:Validation` | 7.67 | 1 1 0.33 0 0.5 0 | 4 | ✓ |
| 36 | A | `word-count` | Đếm từ / Word Count | `.uno:WordCountDialog` | 7.67 | 1 0.5 0.33 0 1 0.25 | 5 | ✓ |
| 37 | C | `slides-bullets` | Dấu đầu dòng và đánh số / Bullets and Numbering (Slides) | `.uno:OutlineBullet` | 7.50 | 1 0 1 0 0.5 0.75 | 4 | ✓ |
| 38 | A | `table-of-contents` | Mục lục, chỉ mục hoặc thư mục tham khảo / Table of Contents, Index or Bibliography | `.uno:InsertMultiIndex` | 7.33 | 1 1 0.17 0 0 0.5 | 4 | ✓ |
| 39 | D | `thesaurus` | Từ điển gần nghĩa (Anh (Mỹ)) / Thesaurus | `.uno:ThesaurusDialog` | 7.25 | 0.67 0.75 1 1 0 0 | 4 | ✓ |
| 40 | D | `templates` | Mẫu / Templates | `.uno:NewDoc` | 7.21 | 0.67 0.62 0.67 1 0 0.5 | 5 | ✓ |
| 41 | D | `paste-special` | Dán đặc biệt / Paste Special | `.uno:PasteSpecial` | 7.12 | 1 0.38 1 1 0 0 | 4 | ✓ |
| 42 | D | `document-properties` | Thuộc tính của “Không tên 1” / Document Properties | `.uno:SetDocumentProperties` | 7.12 | 0.67 0.88 1 0 0 0.25 | 4 | ✓ |
| 43 | B | `conditional-format` | Định dạng có điều kiện cho A1 / Conditional Formatting | `.uno:ConditionalFormatDialog` | 7.00 | 1 0 1 0 1 0 | 3 | ✓ |
| 44 | B | `protect-sheet` | Bảo vệ trang tính / Protect Sheet | `.uno:Protect` | 7.00 | 1 1 0.5 0 0 0 | 3 | ✓ |
| 45 | D | `alt-text` | Văn bản thay thế / Alt Text (Title and Description) | `.uno:ObjectTitleDescription` | 7.00 | 0.67 1 1 0 0 0 | 3 | ✓ |
| 46 | D | `extension-manager` | Tiện ích mở rộng / Extension Manager | `.uno:ExtensionManager` | 7.00 | 0.33 1 1 1 0 0 | 3 | ✓ |
| 47 | A | `bullets-numbering` | Dấu đầu dòng và đánh số / Bullets and Numbering | `.uno:BulletsAndNumberingDialog` | 6.83 | 1 0 0.67 0 0.5 0.75 | 4 | ✓ |
| 48 | B | `remove-duplicates` | Xử lý bản ghi trùng lặp / Handle Duplicate Records | `.uno:HandleDuplicateRecords` | 6.67 | 1 1 0.33 0 0 0 | 3 | ✓ |
| 49 | B | `text-to-columns` | Văn bản sang Cột / Text to Columns / Text Import | `.uno:TextToColumns` | 6.67 | 1 1 0.33 0 0 0 | 3 | ✓ |
| 50 | C | `slides-table-properties` | Thuộc tính Bảng / Table Properties (Slides) | `.uno:TableDialog` | 6.58 | 0.67 0.25 0.67 0 0.5 0.75 | 5 | ✓ |
| 51 | B | `advanced-filter` | Bộ lọc nâng cao / Advanced Filter | `.uno:DataFilterSpecialFilter` | 6.33 | 0.67 1 0.17 0 0.5 0 | 4 | ✓ |
| 52 | B | `define-name` | Xác định tên / Define Name | `.uno:AddName` | 6.33 | 0.67 1 0.17 0 0.5 0 | 4 | ✓ |
| 53 | D | `digital-signatures` | Chữ ký số / Digital Signatures | `.uno:Signature` | 6.33 | 0.67 1 0.67 0 0 0 | 3 | ✓ |
| 54 | C | `fontwork` | Bộ sưu tập chữ nghệ thuật / Fontwork Gallery | `.uno:FontworkGalleryFloater` | 6.33 | 0.67 1 0.67 0 0 0 | 3 | ✓ |
| 55 | B | `standard-filter` | Bộ lọc chuẩn / Standard Filter | `.uno:DataFilterStandardFilter` | 6.33 | 0.67 1 0.17 0 0.5 0 | 4 | ✓ |
| 56 | D | `compress-image` | Nén ảnh / Compress Image | `.uno:CompressGraphic` | 6.25 | 0.67 0.75 1 0 0 0 | 3 | ✓ |
| 57 | C | `duplicate` | Nhân đôi / Duplicate | `.uno:CopyObjects` | 6.25 | 0.33 0.25 1 1 0 0.75 | 4 | ✓ |
| 58 | B | `create-table` | Tạo bảng / Define Table Range (Insert Table) | `.uno:InsertCalcTable` | 6.17 | 1 0.5 0.33 1 0 0 | 4 | ✓ |
| 59 | B | `define-db-range` | Xác định phạm vi cơ sở dữ liệu / Define Database Range | `.uno:DefineDBName` | 6.17 | 0.33 1 0.33 0 0 0.75 | 3 | ✓ |
| 60 | D | `customize` | Tùy biến / Customize | `.uno:ConfigureDialog` | 6.00 | 0.67 0 1 0 0 1 | 3 | ✓ |
| 61 | B | `show-sheet` | Hiện trang / Show Sheet | `.uno:Show` | 6.00 | 0.67 1 0.5 0 0 0 | 3 | ✓ |
| 62 | B | `sparkline` | Thuộc tính biểu đồ thu nhỏ / Sparkline Properties | `.uno:InsertSparkline` | 6.00 | 0.67 0.5 0.5 0 0 0.75 | 4 | ✓ |
| 63 | B | `optimal-row-height` | Bề cao hàng tối ưu / Optimal Row Height / Column Width | `.uno:SetOptimalRowHeight` | 6.00 | 0.33 1 1 0 0 0 | 2 | ✓ |
| 64 | B | `chart-format-selection` | — / Format Chart Element (axis, series, labels) | `.uno:FormatSelection` | 5.67 | 1 0.5 0.33 0 0 0.25 | 4 | ✓ |
| 65 | B | `consolidate` | Kết hợp / Consolidate | `.uno:DataConsolidate` | 5.67 | 0.67 1 0.33 0 0 0 | 3 | ✓ |
| 66 | A | `envelope` | Phong bì / Envelope | `.uno:InsertEnvelope` | 5.67 | 0.67 1 0.33 0 0 0 | 3 | ✓ |
| 67 | A | `footnote-settings` | Thiết lập cước chú và chú thích cuối / Footnote and Endnote Settings | `.uno:FootnoteDialog` | 5.67 | 0.67 0.5 0.33 0 0 0.75 | 4 | ✓ |
| 68 | B | `goal-seek` | Tìm mục tiêu / Goal Seek | `.uno:GoalSeekDialog` | 5.67 | 0.67 1 0.33 0 0 0 | 3 | ✓ |
| 69 | B | `sheet-header-footer` | Đầu/Chân trang (Kiểu dáng trang: Mặc định) / Headers/Footers (Sheets) | `.uno:EditHeaderAndFooter` | 5.67 | 0.67 1 0.33 0 0 0 | 3 | ✓ |
| 70 | B | `solver` | Giải phương trình / Solver | `.uno:SolverDialog` | 5.67 | 0.67 1 0.33 0 0 0 | 3 | ✓ |
| 71 | B | `subtotals` | Tổng phụ / Subtotals | `.uno:DataSubTotals` | 5.67 | 0.67 1 0.33 0 0 0 | 3 | ✓ |
| 72 | A | `autotext` | Văn bản mẫu / AutoText | `.uno:EditGlossary` | 5.67 | 0.33 1 0.33 1 0 0 | 3 | ✓ |
| 73 | D | `about` | Giới thiệu HST Office / About HST Office | `.uno:About` | 5.62 | 0.33 0.88 1 0 0 0 | 2 | ✓ |
| 74 | B | `column-width` | Bề rộng cột / Column Width | `.uno:ColumnWidth` | 5.50 | 1 0.5 0.5 0 0 0 | 3 | ✓ |
| 75 | B | `row-height` | Bề cao hàng / Row Height | `.uno:RowHeight` | 5.50 | 1 0.5 0.5 0 0 0 | 3 | ✓ |
| 76 | C | `interaction` | Tương tác / Interaction (Action Settings) | `.uno:AnimationEffects` | 5.50 | 0.67 0.5 1 0 0 0 | 3 | ✓ |
| 77 | B | `conditional-format-manager` | Trình quản lý quy tắc định dạng có điều kiện / Manage Conditional Formatting | `.uno:ConditionalFormatManagerDialog` | 5.33 | 1 0 0.17 0 1 0 | 3 | ✓ |
| 78 | D | `macro-selector` | Bộ chọn macro / Macro Selector | `.uno:RunMacro` | 5.33 | 0.33 1 0.67 0 0 0 | 2 | ✓ |
| 79 | B | `chart-data-ranges` | Phạm vi Dữ liệu / Chart Data Ranges | `.uno:DataRanges` | 5.17 | 1 0.5 0.33 0 0 0 | 3 | ✓ |
| 80 | B | `chart-type` | Kiểu Biểu đồ / Chart Type | `.uno:DiagramType` | 5.17 | 1 0.5 0.33 0 0 0 | 3 | ✓ |
| 81 | C | `slides-header-footer` | Đầu trang và chân trang / Header and Footer (Slides) | `.uno:HeaderAndFooter` | 5.17 | 1 0.5 0.33 0 0 0 | 3 |  |
| 82 | A | `mail-merge-wizard` | Trợ lý trộn thư / Mail Merge Wizard | `.uno:MailMergeWizard` | 5.17 | 0.67 0.5 0.33 0 0 0.5 | 4 |  |
| 83 | D | `go-to-page` | Đi tới trang / Go to Page | `.uno:GotoPage` | 5.00 | 0.67 0 0.5 1 0.5 0 | 4 |  |
| 84 | D | `macros` | Macro BASIC / Basic Macros | `.uno:MacroDialog` | 5.00 | 0.67 0.5 0 1 0 0.25 | 4 |  |
| 85 | D | `new-style` | Kiểu dáng mới từ lựa chọn / New Style from Selection | `.uno:StyleNewByExample` | 5.00 | 0.67 0 1 1 0 0 | 3 |  |
| 86 | D | `autocorrect` | Tự động sửa chữa / AutoCorrect Options | `.uno:AutoCorrectDlg` | 4.88 | 0.67 0.12 1 0 0 0.25 | 4 |  |
| 87 | A | `frame` | Khung / Frame | `.uno:InsertFrame` | 4.83 | 0.33 0.5 0.67 0 0 0.5 | 3 |  |
| 88 | D | `zoom` | Thu phóng và Dàn trang / Zoom and View Layout | `.uno:Zoom` | 4.79 | 0.67 0.38 0.83 0 0 0 | 3 |  |
| 89 | D | `signature-line` | Dòng chữ ký / Signature Line | `.uno:InsertSignatureLine` | 4.75 | 0.67 0.25 1 0 0 0 | 3 |  |
| 90 | D | `track-changes` | Quản lý thay đổi / Manage Track Changes | `.uno:AcceptTrackedChanges` | 4.71 | 0.67 0.12 0.17 0 0 1 | 4 |  |
| 91 | B | `insert-name` | Dán tên / Paste Names | `.uno:InsertName` | 4.67 | 0.33 1 0.33 0 0 0 | 2 |  |
| 92 | D | `insert-ole-object` | Chèn đối tượng OLE / Insert OLE Object | `.uno:InsertObject` | 4.58 | 0.33 0.75 0.67 0 0 0 | 2 |  |
| 93 | B | `fill-series` | Điền chuỗi / Fill Series | `.uno:FillSeries` | 4.50 | 0.67 0.5 0.5 0 0 0 | 3 |  |
| 94 | A | `split-cells` | Xẻ ô / Split Cells | `.uno:SplitCell` | 4.50 | 0.67 0.5 0.5 0 0 0 | 3 |  |
| 95 | B | `insert-sheet` | Chèn trang / Insert Sheet | `.uno:Insert` | 4.50 | 0.33 0.5 0.5 1 0 0 | 3 |  |
| 96 | A | `paragraph-style` | Kiểu dáng đoạn văn / Paragraph Style | `.uno:EditStyle?Param:string=Standard&Family:short=2` | 4.33 | 0.67 0 0.67 1 0 0 | 3 |  |
| 97 | C | `snap-point` | Đường đính mới / New Snap Object | `.uno:CapturePoint` | 4.25 | 0 0.75 1 0 0 0 | 2 |  |
| 98 | A | `bookmark` | Đánh dấu trang / Bookmark | `.uno:InsertBookmark` | 4.17 | 0.67 0.5 0.33 0 0 0 | 3 |  |
| 99 | C | `custom-slide-show` | Trình chiếu tùy chọn / Custom Slide Shows | `.uno:CustomShowDialog` | 4.17 | 0.67 0.5 0.33 0 0 0 | 3 |  |
| 100 | C | `import-slides` | Chèn trang chiếu / Insert Slides/Objects (from file) | `.uno:ImportSlideFromFile` | 4.17 | 0.67 0.5 0.33 0 0 0 | 3 |  |
| 101 | B | `merge-cells` | Gộp ô / Merge Cells (keep contents?) | `.uno:ToggleMergeCells` | 4.17 | 0.67 0.5 0.33 0 0 0 | 3 |  |
| 102 | A | `watermark` | Hình mờ / Watermark | `.uno:Watermark` | 4.17 | 0.67 0.5 0.33 0 0 0 | 3 |  |
| 103 | A | `writer-sort` | Sắp xếp / Sort (Writer) | `.uno:SortDialog` | 4.17 | 0.33 0.5 0.33 0 0.5 0 | 3 |  |
| 104 | D | `printer-setup` | Thiết lập máy in / Printer Settings | `.uno:PrinterSetup` | 4.12 | 0.33 0.38 1 0 0 0 | 2 |  |
| 105 | B | `move-copy-sheet` | Chuyển/Sao chép trang tính / Move/Copy Sheet | `.uno:Move` | 4.00 | 1 0 0.5 0 0 0 | 2 |  |
| 106 | C | `text-attributes` | Văn bản / Text Attributes | `.uno:TextAttributes` | 4.00 | 0.67 0 1 0 0 0 | 2 |  |
| 107 | C | `photo-album` | Tạo album ảnh / Photo Album | `.uno:PhotoAlbumDialog` | 3.83 | 0.67 0.5 0.17 0 0 0 | 3 |  |
| 108 | A | `hyphenation` | Thông tin / Hyphenation | `.uno:Hyphenate` | 3.83 | 0.33 0.5 0.17 0 0.5 0 | 4 |  |
| 109 | A | `insert-rows-columns` | Chèn hàng / Insert Rows/Columns (table) | `.uno:InsertRowDialog` | 3.83 | 0.33 0.5 0.67 0 0 0 | 2 |  |
| 110 | D | `save-as-template` | Lưu thành mẫu / Save as Template | `.uno:SaveAsTemplate` | 3.83 | 0.33 0.5 0.67 0 0 0 | 2 |  |
| 111 | C | `slide-design` | Các trang chiếu mẫu có sẵn / Available Master Slides | `.uno:PresentationLayout` | 3.83 | 0.33 0.5 0.67 0 0 0 | 2 |  |
| 112 | D | `object-name` | Tên / Name (object) | `.uno:NameGroup` | 3.75 | 0.33 0.25 1 0 0 0 | 2 |  |
| 113 | A | `columns` | Cột / Columns | `.uno:FormatColumns` | 3.67 | 0.67 0 0.33 0 0.5 0 | 3 |  |
| 114 | D | `color-picker` | Chọn một màu / Pick a Color | `—` | 3.50 | 1 0 0 0 0 0.25 | 2 |  |
| 115 | A | `labels` | Nhãn / Labels / Business Cards | `.uno:InsertLabels` | 3.50 | 0.67 0.5 0 0 0 0 | 2 |  |
| 116 | B | `rename-sheet` | Đổi tên Trang tính / Rename Sheet | `.uno:RenameTable` | 3.50 | 0.33 0.5 0.5 0 0 0 | 2 |  |
| 117 | B | `tab-color` | Màu Thẻ / Tab Color | `.uno:SetTabBgColor` | 3.50 | 0.33 0.5 0.5 0 0 0 | 2 |  |
| 118 | B | `chart-data-table` | Bảng dữ liệu / Chart Data Table | `.uno:DiagramData` | 3.17 | 0.33 0.5 0.33 0 0 0 | 2 |  |
| 119 | B | `data-form` | Mẫu dữ liệu / Data Form | `.uno:DataForm` | 3.17 | 0.33 0.5 0.33 0 0 0 | 2 |  |
| 120 | A | `line-numbering` | Đánh số dòng / Line Numbering | `.uno:LineNumberingDialog` | 3.17 | 0.33 0.5 0.33 0 0 0 | 2 |  |
| 121 | B | `print-ranges` | Sửa phạm vi in / Edit Print Ranges | `.uno:EditPrintArea` | 3.17 | 0.33 0.5 0.33 0 0 0 | 2 |  |
| 122 | A | `section` | Chèn phần / Insert Section | `.uno:InsertSection` | 3.17 | 0.33 0 0.33 0 0 0.75 | 2 |  |
| 123 | B | `share-document` | Chia sẻ tài liệu / Share Document | `.uno:ShareDocument` | 3.17 | 0.33 0.5 0.33 0 0 0 | 2 |  |
| 124 | A | `split-table` | Xẻ bảng / Split Table | `.uno:SplitTable` | 3.17 | 0.33 0.5 0.33 0 0 0 | 2 |  |
| 125 | A | `title-page` | Trang tiêu đề / Title Page | `.uno:TitlePageDialog` | 3.17 | 0.33 0.5 0.33 0 0 0 | 2 |  |
| 126 | D | `number-format` | Định dạng Số / Number Format | `.uno:TableNumberFormatDialog` | 3.04 | 0.67 0.12 0.33 0 0 0 | 3 |  |
| 127 | D | `save-changes` | Lưu tài liệu? / Save Changes? | `.uno:CloseDoc` | 3.00 | 1 0 0 0 0 0 | 1 |  |
| 128 | C | `animation-effect-options` | — / Animation Effect Options | `—` | 3.00 | 0.67 0 0 0 0.5 0 | 2 |  |
| 129 | D | `versions` | — / Versions | `.uno:VersionDialog` | 3.00 | 0.33 0 1 0 0 0 | 1 |  |
| 130 | A | `index-entry` | Chèn mục nhập chỉ mục / Insert Index Entry | `.uno:InsertIndexesEntry` | 2.83 | 0.33 0.5 0.17 0 0 0 | 2 |  |
| 131 | A | `insert-break` | Chèn chỗ ngắt / Insert Break | `.uno:InsertBreak` | 2.83 | 0.33 0.5 0.17 0 0 0 | 2 |  |
| 132 | D | `print-dialog` | In / Print (classic dialog) | `—` | 2.50 | 0.33 0 0 0 0.5 0.25 | 2 |  |
| 133 | A | `insert-footnote` | Thêm Cước chú/ chú thích cuối / Insert Footnote/Endnote | `.uno:InsertFootnoteDialog` | 2.33 | 0.67 0 0.17 0 0 0 | 2 |  |
| 134 | A | `text-to-table` | Chuyển đổi văn bản thành bảng / Convert Text to Table | `.uno:ConvertTextToTable` | 2.33 | 0.67 0 0.17 0 0 0 | 2 |  |
| 135 | B | `csv-export-options` | Nhập tệp tin / Export Text File (CSV options) | `—` | 2.00 | 0.67 0 0 0 0 0 | 1 |  |
| 136 | D | `document-recovery` | Khôi phục tài liệu %PRODUCTNAME / Document Recovery | `—` | 2.00 | 0.67 0 0 0 0 0 | 1 |  |
| 137 | D | `password` | Bảo vệ bằng mật khẩu / Password (open / set) | `—` | 2.00 | 0.67 0 0 0 0 0 | 1 |  |
| 138 | D | `ribbon-customize` | — / Customize Ribbon (HST) | `—` | 2.00 | 0.67 0 0 0 0 0 | 1 |  |
| 139 | A | `bibliography-entry` | Chèn trích dẫn / Bibliography Entry | `.uno:InsertAuthoritiesEntry` | 1.83 | 0.33 0 0.17 0 0 0.25 | 2 |  |
| 140 | A | `outline-numbering` | Đánh số tiêu đề / Heading Numbering | `.uno:ChapterNumberingDialog` | 1.67 | 0.33 0 0.33 0 0 0 | 1 |  |
| 141 | C | `insert-layer` | Chèn lớp / Insert Layer (Draw) | `.uno:InsertLayer` | 1.50 | 0 0 0.5 0 0 0.25 | 2 |  |
| 142 | D | `edit-dictionary` | Chỉnh sửa từ điển tùy chỉnh / Edit Custom Dictionary | `—` | 1.00 | 0.33 0 0 0 0 0 | 0 |  |
| 143 | B | `sheets-text-format` | Ký tự / Character/Paragraph of text in shapes (Sheets) | `—` | 1.00 | 0.33 0 0 0 0 0 | 0 |  |
| 144 | C | `dimension-line` | — / Dimension Lines | `.uno:MeasureAttributes` | 0.33 | 0 0 0.17 0 0 0 | 1 |  |

## Bằng chứng và tệp từng mục

### 1. Định dạng ô / Format Cells (`format-cells`, đợt B, 12.00)

- Lệnh: `.uno:FormatCellDialog`
- `.ui` sở hữu: `sc/uiconfig/scalc/ui/formatcellsdialog.ui`, `sc/uiconfig/scalc/ui/cellprotectionpage.ui`, `cui/uiconfig/ui/numberingformatpage.ui`, `cui/uiconfig/ui/cellalignment.ui`
- `.ui` dùng chung (đợt khác sở hữu): `cui/uiconfig/ui/charnamepage.ui`, `cui/uiconfig/ui/effectspage.ui`, `cui/uiconfig/ui/borderpage.ui`, `cui/uiconfig/ui/areatabpage.ui`, `cui/uiconfig/ui/asiantypography.ui`
- `.cxx` điều khiển: `cui/source/tabpages/align.cxx`, `cui/source/tabpages/numfmt.cxx`, `sc/source/ui/attrdlg/attrdlg.cxx`, `sc/source/ui/attrdlg/tabpages.cxx`
- Ribbon: scalc:FormatCellDialog×4 (↘3)
- Menu: scalc FormatMenu›FormatCellDialog (L1); scalc context: cell, colheader, pagebreak, rowheader, sparkline
- Phím tắt: 1_MOD1; F_SHIFT_MOD1
- Phản hồi: hst-dlg-sheets-format-cells.patch (reworked on request); plans/reports/dialogs-msoffice-survey-261104.md: formatcellsdialog, .uno:FormatCellDialog
- Bố cục: runtime (gen-vi-100+gtk3-vi-100): 13 gap(s) < 4 px (min 3 px)

### 2. Phông chữ / Character (`character`, đợt A, 11.67)

- Lệnh: `.uno:FontDialog`
- `.ui` sở hữu: `sw/uiconfig/swriter/ui/characterproperties.ui`, `cui/uiconfig/ui/charnamepage.ui`, `cui/uiconfig/ui/effectspage.ui`, `cui/uiconfig/ui/positionpage.ui`, `cui/uiconfig/ui/twolinespage.ui`
- `.ui` dùng chung (đợt khác sở hữu): `cui/uiconfig/ui/borderpage.ui`, `cui/uiconfig/ui/areatabpage.ui`
- `.cxx` điều khiển: `cui/source/tabpages/chardlg.cxx`, `sw/source/ui/chrdlg/chardlg.cxx`
- Ribbon: swriter:FontDialog×1 (↘1)
- Menu: swriter FormatMenu›FontDialog (L1); swriter context: drawtext, table, text
- Phím tắt: C_MOD2; D_MOD1; T_MOD1
- Phản hồi: hst-dlg-font.patch (reworked on request); plans/reports/dialogs-msoffice-survey-261104.md: characterproperties, .uno:FontDialog
- Bố cục: runtime (gen-vi-100+gtk3-vi-100): 13 gap(s) < 4 px (min 3 px)

### 3. Thiết lập trang: Kiểu dáng trang mặc định / Page Style (`page-style`, đợt A, 11.50)

- Lệnh: `.uno:PageDialog`; cùng hộp thoại: `.uno:PageStyleName`
- `.ui` sở hữu: `sw/uiconfig/swriter/ui/templatedialog8.ui`, `sw/uiconfig/swriter/ui/columnpage.ui`, `sw/uiconfig/swriter/ui/footnoteareapage.ui`, `sw/uiconfig/swriter/ui/textgridpage.ui`, `cui/uiconfig/ui/pageformatpage.ui`, `svx/uiconfig/ui/headfootformatpage.ui`, `sfx2/uiconfig/ui/managestylepage.ui`
- `.ui` dùng chung (đợt khác sở hữu): `cui/uiconfig/ui/borderpage.ui`, `cui/uiconfig/ui/areatabpage.ui`, `cui/uiconfig/ui/transparencytabpage.ui`
- `.cxx` điều khiển: `cui/source/tabpages/page.cxx`, `sfx2/source/dialog/mgetempl.cxx`, `svx/source/dialog/hdft.cxx`, `sw/source/ui/fmtui/tmpdlg.cxx`, `sw/source/ui/frmdlg/column.cxx`, `sw/source/ui/misc/pgfnote.cxx`, `sw/source/ui/misc/pggrid.cxx`
- Ribbon: swriter:PageDialog×3
- Menu: swriter FormatMenu›PageDialog (L1); swriter context: text
- Phím tắt: P_SHIFT_MOD2
- Phản hồi: owner 20/11: margin spin boxes 3 px apart (plan.md); hst-dlg-page-setup.patch (reworked on request); hst-dlg-header-footer.patch (reworked on request); plans/reports/dialogs-msoffice-survey-261104.md: templatedialog8, .uno:PageDialog
- Bố cục: runtime (gen-vi-100+gtk3-vi-100): 29 gap(s) < 4 px (min 3 px); static: 11 (list-gap, min-gap) in 2 .ui

### 4. Đoạn văn / Paragraph (`paragraph`, đợt A, 11.17)

- Lệnh: `.uno:ParagraphDialog`; cùng hộp thoại: `.uno:FormatDropcap`
- `.ui` sở hữu: `sw/uiconfig/swriter/ui/paradialog.ui`, `sw/uiconfig/swriter/ui/numparapage.ui`, `sw/uiconfig/swriter/ui/dropcapspage.ui`, `cui/uiconfig/ui/paraindentspacing.ui`, `cui/uiconfig/ui/paragalignpage.ui`, `cui/uiconfig/ui/textflowpage.ui`, `cui/uiconfig/ui/asiantypography.ui`, `cui/uiconfig/ui/paratabspage.ui`, `cui/uiconfig/ui/borderpage.ui`, `cui/uiconfig/ui/areatabpage.ui`, `cui/uiconfig/ui/transparencytabpage.ui`
- `.cxx` điều khiển: `cui/source/tabpages/border.cxx`, `cui/source/tabpages/paragrph.cxx`, `cui/source/tabpages/tabstpge.cxx`, `cui/source/tabpages/tparea.cxx`, `cui/source/tabpages/tptrans.cxx`, `sw/source/ui/chrdlg/drpcps.cxx`, `sw/source/ui/chrdlg/numpara.cxx`, `sw/source/ui/chrdlg/pardlg.cxx`
- Ribbon: swriter:FormatDropcap×1; swriter:ParagraphDialog×2 (↘2)
- Menu: swriter FormatMenu›ParagraphDialog (L1); swriter context: drawtext, table, text
- Phản hồi: owner 20/11: indent/spacing spin boxes 3 px apart (plan.md); hst-dlg-paragraph.patch (reworked on request); hst-dlg-tabs.patch (reworked on request); plans/reports/dialogs-msoffice-survey-261104.md: paradialog, .uno:ParagraphDialog; plans/reports/dialogs-writer-progress.md: .uno:ParagraphDialog
- Bố cục: runtime (gen-vi-100+gtk3-vi-100): 29 gap(s) < 4 px (min 3 px); static: 28 (list-gap, min-gap) in 5 .ui

### 5. Ảnh / Picture / Image Properties (`picture`, đợt A, 11.17)

- Lệnh: `.uno:GraphicDialog`
- `.ui` sở hữu: `sw/uiconfig/swriter/ui/picturedialog.ui`, `sw/uiconfig/swriter/ui/hstframesizepage.ui`, `sw/uiconfig/swriter/ui/frmtypepage.ui`, `sw/uiconfig/swriter/ui/frmaddpage.ui`, `sw/uiconfig/swriter/ui/wrappage.ui`, `sw/uiconfig/swriter/ui/frmurlpage.ui`, `sw/uiconfig/swriter/ui/picturepage.ui`, `cui/uiconfig/ui/croppage.ui`
- `.ui` dùng chung (đợt khác sở hữu): `cui/uiconfig/ui/borderpage.ui`, `cui/uiconfig/ui/areatabpage.ui`, `cui/uiconfig/ui/transparencytabpage.ui`
- `.cxx` điều khiển: `cui/source/tabpages/grfpage.cxx`, `sw/source/ui/frmdlg/frmdlg.cxx (HST patch)`, `sw/source/ui/frmdlg/frmpage.cxx`, `sw/source/ui/frmdlg/wrap.cxx`
- Ribbon: swriter:GraphicDialog×3 (↘2)
- Menu: swriter FormatMenu›GraphicDialog (L2); swriter context: graphic
- Phím tắt: F4
- Phản hồi: hst-dlg-picture.patch (reworked on request); plans/reports/dialogs-msoffice-survey-261104.md: picturedialog, .uno:GraphicDialog
- Bố cục: runtime (gen-vi-100+gtk3-vi-100): 13 gap(s) < 4 px (min 3 px); static: 6 (list-gap) in 2 .ui

### 6. Chèn ô / Insert Cells (`insert-cells`, đợt B, 10.83)

- Lệnh: `.uno:InsertCell`
- `.ui` sở hữu: `sc/uiconfig/scalc/ui/insertcells.ui`
- `.cxx` điều khiển: `sc/source/ui/miscdlgs/inscldlg.cxx`
- Ribbon: scalc:InsertCell×2
- Menu: scalc SheetMenu›InsertCell (L1); scalc context: cell, sparkline
- Phím tắt: ADD_MOD1; ADD_SHIFT_MOD1; EQUAL_SHIFT_MOD1
- Phản hồi: plans/reports/dialogs-msoffice-survey-261104.md: insertcells
- Bố cục: runtime (gen-vi-100+gtk3-vi-100): 2 gap(s) < 4 px (min 3 px); static: 4 (list-gap, min-gap) in 1 .ui

### 7. Thiết lập trang: Mặc định / Page Style (Sheets) (`sheet-page-setup`, đợt B, 10.33)

- Lệnh: `.uno:PageFormatDialog`
- `.ui` sở hữu: `sc/uiconfig/scalc/ui/pagetemplatedialog.ui`, `sc/uiconfig/scalc/ui/sheetprintpage.ui`, `sc/uiconfig/scalc/ui/pagescalepage.ui`
- `.ui` dùng chung (đợt khác sở hữu): `cui/uiconfig/ui/pageformatpage.ui`, `svx/uiconfig/ui/headfootformatpage.ui`, `cui/uiconfig/ui/borderpage.ui`, `cui/uiconfig/ui/areatabpage.ui`
- `.cxx` điều khiển: `sc/source/ui/pagedlg/tppagescale.cxx (HST patch)`, `sc/source/ui/pagedlg/tptable.cxx`, `sc/source/ui/styleui/styledlg.cxx`
- Ribbon: scalc:PageFormatDialog×7 (↘1)
- Menu: scalc FormatMenu›PageFormatDialog (L1); scalc context: pagebreak, preview
- Phản hồi: hst-dlg-sheets-page-setup.patch (reworked on request); plans/reports/dialogs-msoffice-survey-261104.md: pagetemplatedialog, .uno:PageFormatDialog
- Bố cục: runtime (gen-vi-100+gtk3-vi-100): 25 gap(s) < 4 px (min 3 px)

### 8. Tìm và thay thế / Find and Replace (`find-replace`, đợt D, 10.25)

- Lệnh: `.uno:SearchDialog`
- `.ui` sở hữu: `svx/uiconfig/ui/findreplacedialog.ui`
- `.cxx` điều khiển: `svx/source/dialog/srchdlg.cxx`
- Ribbon: swriter:SearchDialog×1; scalc:SearchDialog×2; simpress:SearchDialog×2; sdraw:SearchDialog×1
- Menu: swriter EditMenu›SearchDialog (L1); scalc EditMenu›SearchDialog (L1); simpress EditMenu›SearchDialog (L1); sdraw EditMenu›SearchDialog (L1)
- Phím tắt: H_MOD1
- Phản hồi: hst-dlg-find-replace.patch (reworked on request); plans/reports/dialogs-msoffice-survey-261104.md: findreplacedialog, .uno:SearchDialog

### 9. Chèn siêu kết nối / Hyperlink (`hyperlink`, đợt D, 10.25)

- Lệnh: `.uno:HyperlinkDialog`
- `.ui` sở hữu: `cui/uiconfig/ui/hyperlinkdlg.ui`, `cui/uiconfig/ui/hyperlinkinternetpage.ui`, `cui/uiconfig/ui/hyperlinkdocpage.ui`, `cui/uiconfig/ui/hyperlinkmailpage.ui`, `cui/uiconfig/ui/hyperlinknewdocpage.ui`
- `.cxx` điều khiển: `cui/source/dialogs/hyperlinkdlg.cxx`, `cui/source/dialogs/hyperlinkdoctabpage.cxx`, `cui/source/dialogs/hyperlinkinternettabpage.cxx`, `cui/source/dialogs/hyperlinkmailtabpage.cxx`, `cui/source/dialogs/hyperlinknewdoctabpage.cxx`
- Ribbon: swriter:HyperlinkDialog×1; scalc:HyperlinkDialog×2; simpress:HyperlinkDialog×2; sdraw:HyperlinkDialog×1
- Menu: swriter InsertMenu›HyperlinkDialog (L1); scalc InsertMenu›HyperlinkDialog (L1); simpress InsertMenu›HyperlinkDialog (L1); sdraw InsertMenu›HyperlinkDialog (L1)
- Phím tắt: K_MOD1
- Phản hồi: hst-dlg-hyperlink.patch (reworked on request); plans/reports/dialogs-msoffice-survey-261104.md: hyperlinkdlg, .uno:HyperlinkDialog

### 10. Sắp xếp / Sort (`sort`, đợt B, 10.17)

- Lệnh: `.uno:DataSort`
- `.ui` sở hữu: `sc/uiconfig/scalc/ui/sortdialog.ui`, `sc/uiconfig/scalc/ui/sortcriteriapage.ui`, `sc/uiconfig/scalc/ui/sortkey.ui`, `sc/uiconfig/scalc/ui/sortoptionspage.ui`
- `.cxx` điều khiển: `sc/source/ui/dbgui/sortdlg.cxx`, `sc/source/ui/dbgui/sortkeydlg.cxx`, `sc/source/ui/dbgui/tpsort.cxx`
- Ribbon: scalc:DataSort×4
- Menu: scalc DataMenu›DataSort (L1)
- Phản hồi: hst-dlg-sheets-sort.patch (reworked on request); plans/reports/dialogs-msoffice-survey-261104.md: sortdialog, .uno:DataSort
- Bố cục: runtime (gen-vi-100+gtk3-vi-100): 4 gap(s) < 4 px (min 3 px); static: 7 (list-gap, min-gap) in 2 .ui

### 11. Chèn hàm / Function Wizard (Insert Function) (`function-wizard`, đợt B, 10.00)

- Lệnh: `.uno:FunctionDialog`
- `.ui` sở hữu: `formula/uiconfig/ui/formuladialog.ui`, `formula/uiconfig/ui/functionpage.ui`, `formula/uiconfig/ui/parameter.ui`, `formula/uiconfig/ui/structpage.ui`
- `.cxx` điều khiển: `formula/source/ui/dlg/formula.cxx`, `formula/source/ui/dlg/funcpage.cxx`, `formula/source/ui/dlg/parawin.cxx`, `formula/source/ui/dlg/structpg.cxx`
- Ribbon: scalc:FunctionDialog×8
- Menu: scalc InsertMenu›FunctionDialog (L1); scalc context: hstautosum
- Phím tắt: F3_SHIFT
- Phản hồi: plans/reports/dialogs-msoffice-survey-261104.md: formuladialog, .uno:FunctionDialog
- Bố cục: runtime (gtk3-vi-100): larger than 1366x768@100 (716x736)

### 12. Tùy chọn - HST Office - Dữ liệu người dùng / Options (`options`, đợt D, 10.00)

- Lệnh: `.uno:OptionsTreeDialog`
- `.ui` sở hữu: `cui/uiconfig/ui/optionsdialog.ui`, `cui/uiconfig/ui/optgeneralpage.ui`, `cui/uiconfig/ui/optuserpage.ui`, `cui/uiconfig/ui/optviewpage.ui`, `cui/uiconfig/ui/optsavepage.ui`, `cui/uiconfig/ui/optlanguagespage.ui`, `cui/uiconfig/ui/optsecuritypage.ui`, `cui/uiconfig/ui/securityoptionsdialog.ui`, `cui/uiconfig/ui/optpathspage.ui`
- `.cxx` điều khiển: `cui/source/options/optgdlg.cxx`, `cui/source/options/optgenrl.cxx`, `cui/source/options/optinet2.cxx`, `cui/source/options/optpath.cxx`, `cui/source/options/optsave.cxx`, `cui/source/options/securityoptions.cxx`, `cui/source/options/treeopt.cxx`
- Ribbon: swriter:OptionsTreeDialog×1; scalc:OptionsTreeDialog×1; simpress:OptionsTreeDialog×1; sdraw:OptionsTreeDialog×1
- Menu: swriter ToolsMenu›OptionsTreeDialog (L1); swriter context: notebookbar; scalc ToolsMenu›OptionsTreeDialog (L1); scalc context: notebookbar; simpress ToolsMenu›OptionsTreeDialog (L1); simpress context: notebookbar; sdraw ToolsMenu›OptionsTreeDialog (L1); sdraw context: notebookbar
- Phím tắt: F12_MOD2
- Phản hồi: runtime audit: Options 1104x822 on a 1600x1000 screen (codex-ux-audit-261031-runtime-review)
- Bố cục: runtime (gtk3-vi-100): larger than 1366x768@100 (1120x861); runtime (gen-vi-100+gtk3-vi-100): 2 row gap(s) < 6 px; static: 21 (list-gap, min-gap, row-gap) in 4 .ui

### 13. Thuộc tính trang / Slide Properties / Page Setup (`slide-properties`, đợt C, 10.00)

- Lệnh: `.uno:PageSetup`; cùng hộp thoại: `.uno:SlideSetup`
- `.ui` sở hữu: `sd/uiconfig/sdraw/ui/drawpagedialog.ui`
- `.ui` dùng chung (đợt khác sở hữu): `cui/uiconfig/ui/pageformatpage.ui`, `cui/uiconfig/ui/areatabpage.ui`, `cui/uiconfig/ui/transparencytabpage.ui`
- `.cxx` điều khiển: `sd/source/ui/dlg/dlgpage.cxx`
- Ribbon: simpress:SlideSetup×3; sdraw:PageSetup×2
- Menu: simpress SlideMenu›SlideSetup (L1); simpress context: page, pagepane; sdraw PageMenu›PageSetup (L1); sdraw context: page
- Phản hồi: plans/reports/dialogs-msoffice-survey-261104.md: drawpagedialog, .uno:PageSetup
- Bố cục: runtime (gen-vi-100+gtk3-vi-100): 4 gap(s) < 4 px (min 3 px)

### 14. Ký tự / Character (Slides/Draw) (`slides-character`, đợt C, 10.00)

- Lệnh: `.uno:FontDialog`
- `.ui` sở hữu: `sd/uiconfig/sdraw/ui/drawchardialog.ui`
- `.ui` dùng chung (đợt khác sở hữu): `cui/uiconfig/ui/charnamepage.ui`, `cui/uiconfig/ui/effectspage.ui`, `cui/uiconfig/ui/positionpage.ui`, `cui/uiconfig/ui/twolinespage.ui`, `cui/uiconfig/ui/areatabpage.ui`
- `.cxx` điều khiển: `sd/source/ui/dlg/dlgchar.cxx`
- Ribbon: simpress:FontDialog×2 (↘1); sdraw:FontDialog×1 (↘1)
- Menu: simpress FormatMenu›FontDialog (L1); simpress context: curve, drawtext, measure, outline, table, textbox; sdraw FormatMenu›FontDialog (L1); sdraw context: curve, drawtext, measure, table, textbox
- Phím tắt: C_MOD2; D_MOD1; T_MOD1
- Phản hồi: plans/reports/dialogs-msoffice-survey-261104.md: .uno:FontDialog

### 15. Đoạn văn / Paragraph (Slides/Draw) (`slides-paragraph`, đợt C, 10.00)

- Lệnh: `.uno:ParagraphDialog`
- `.ui` sở hữu: `sd/uiconfig/sdraw/ui/drawparadialog.ui`, `sd/uiconfig/sdraw/ui/paranumberingtab.ui`
- `.ui` dùng chung (đợt khác sở hữu): `cui/uiconfig/ui/paraindentspacing.ui`, `cui/uiconfig/ui/paragalignpage.ui`, `cui/uiconfig/ui/textflowpage.ui`, `cui/uiconfig/ui/asiantypography.ui`, `cui/uiconfig/ui/paratabspage.ui`
- `.cxx` điều khiển: `sd/source/ui/dlg/paragr.cxx`
- Ribbon: simpress:ParagraphDialog×2 (↘1); sdraw:ParagraphDialog×1 (↘1)
- Menu: simpress FormatMenu›ParagraphDialog (L1); simpress context: curve, drawtext, measure, table, textbox; sdraw FormatMenu›ParagraphDialog (L1); sdraw context: curve, drawtext, measure, table, textbox
- Phản hồi: plans/reports/dialogs-msoffice-survey-261104.md: .uno:ParagraphDialog; plans/reports/dialogs-writer-progress.md: .uno:ParagraphDialog
- Bố cục: runtime (gen-vi-100+gtk3-vi-100): 10 gap(s) < 4 px (min 3 px)

### 16. Ký tự đặc biệt / Special Characters (`special-characters`, đợt D, 10.00)

- Lệnh: `.uno:InsertSymbol`; cùng hộp thoại: `.uno:CharmapControl`
- `.ui` sở hữu: `cui/uiconfig/ui/specialcharacters.ui`
- `.cxx` điều khiển: `svx/source/dialog/cuicharmap.cxx`
- Ribbon: swriter:CharmapControl×1; scalc:CharmapControl×1; simpress:CharmapControl×1; sdraw:CharmapControl×1
- Menu: swriter InsertMenu›InsertSymbol (L1); scalc InsertMenu›InsertSymbol (L1); scalc context: celledit, formulabar; simpress InsertMenu›InsertSymbol (L1); sdraw InsertMenu›InsertSymbol (L1)
- Phản hồi: hst-dlg-special-character.patch (reworked on request); plans/reports/dialogs-msoffice-survey-261104.md: specialcharacters, .uno:InsertSymbol
- Bố cục: runtime (gen-vi-100+gtk3-vi-100): 4 gap(s) < 4 px (min 3 px); static: 2 (min-gap) in 1 .ui

### 17. Thuộc tính Bảng / Table Properties (`table-properties`, đợt A, 10.00)

- Lệnh: `.uno:TableDialog`
- `.ui` sở hữu: `sw/uiconfig/swriter/ui/tableproperties.ui`, `sw/uiconfig/swriter/ui/formattablepage.ui`, `sw/uiconfig/swriter/ui/tablecolumnpage.ui`, `sw/uiconfig/swriter/ui/tabletextflowpage.ui`, `sw/uiconfig/swriter/ui/hsttablerowpage.ui`, `sw/uiconfig/swriter/ui/hsttablecellpage.ui`, `sw/uiconfig/swriter/ui/hsttablealtpage.ui`
- `.ui` dùng chung (đợt khác sở hữu): `cui/uiconfig/ui/borderpage.ui`, `cui/uiconfig/ui/areatabpage.ui`
- `.cxx` điều khiển: `sw/source/ui/table/hsttablealtpage.cxx (HST patch)`, `sw/source/ui/table/hsttablecellpage.cxx (HST patch)`, `sw/source/ui/table/hsttablerowpage.cxx (HST patch)`, `sw/source/ui/table/tabledlg.cxx`
- Ribbon: swriter:TableDialog×2 (↘1)
- Menu: swriter TableMenu›TableDialog (L1); swriter context: table
- Phản hồi: hst-dlg-table-properties.patch (reworked on request); plans/reports/dialogs-msoffice-survey-261104.md: tableproperties, .uno:TableDialog
- Bố cục: runtime (gen-vi-100+gtk3-vi-100): 13 gap(s) < 4 px (min 3 px)

### 18. Khu vực / Area (`area`, đợt C, 9.50)

- Lệnh: `.uno:FormatArea`
- `.ui` sở hữu: `cui/uiconfig/ui/areadialog.ui`, `cui/uiconfig/ui/shadowtabpage.ui`
- `.ui` dùng chung (đợt khác sở hữu): `cui/uiconfig/ui/areatabpage.ui`, `cui/uiconfig/ui/transparencytabpage.ui`
- `.cxx` điều khiển: `cui/source/tabpages/tabarea.cxx`, `cui/source/tabpages/tpshadow.cxx`
- Ribbon: simpress:FormatArea×7 (↘2); sdraw:FormatArea×7 (↘2)
- Menu: simpress FormatMenu›FormatArea (L2); simpress context: 3dobject, 3dscene, 3dscene2, draw, group, multiselect, oleobject, textbox; sdraw FormatMenu›FormatArea (L1); sdraw context: 3dobject, 3dscene, 3dscene2, draw, group, multiselect, oleobject, textbox
- Bố cục: runtime (gen-vi-100+gtk3-vi-100): 2 gap(s) < 4 px (min 3 px); runtime (gen-vi-100+gtk3-vi-100): 6 row gap(s) < 6 px; static: 5 (list-gap, row-gap) in 1 .ui

### 19. Vị trí và kích thước / Position and Size (`position-size`, đợt C, 9.50)

- Lệnh: `.uno:TransformDialog`
- `.ui` sở hữu: `cui/uiconfig/ui/positionsizedialog.ui`, `cui/uiconfig/ui/possizetabpage.ui`, `cui/uiconfig/ui/rotationtabpage.ui`, `cui/uiconfig/ui/slantcornertabpage.ui`, `cui/uiconfig/ui/swpossizepage.ui`
- `.cxx` điều khiển: `cui/source/tabpages/swpossizetabpage.cxx`, `cui/source/tabpages/transfrm.cxx`
- Ribbon: simpress:TransformDialog×8 (↘1); sdraw:TransformDialog×10 (↘2)
- Menu: simpress FormatMenu›TransformDialog (L2); simpress context: 3dobject, 3dscene, 3dscene2, connector, curve, draw, form, graphic, group, line, measure, media, multiselect, oleobject, textbox; sdraw FormatMenu›TransformDialog (L1); sdraw context: 3dobject, 3dscene, 3dscene2, connector, curve, draw, form, graphic, group, line, measure, media, multiselect, oleobject, textbox
- Phím tắt: F4
- Bố cục: static: 1 (min-gap) in 1 .ui

### 20. Xóa ô / Delete Cells (`delete-cells`, đợt B, 9.33)

- Lệnh: `.uno:DeleteCell`
- `.ui` sở hữu: `sc/uiconfig/scalc/ui/deletecells.ui`
- `.cxx` điều khiển: `sc/source/ui/miscdlgs/delcldlg.cxx`
- Ribbon: scalc:DeleteCell×2
- Menu: scalc SheetMenu›DeleteCell (L1); scalc context: cell, sparkline
- Phím tắt: SUBTRACT_MOD1
- Phản hồi: plans/reports/dialogs-msoffice-survey-261104.md: deletecells

### 21. Chính tả: Việt / Spelling and Grammar (`spelling`, đợt D, 9.25)

- Lệnh: `.uno:SpellingAndGrammarDialog`; cùng hộp thoại: `.uno:SpellDialog`
- `.ui` sở hữu: `cui/uiconfig/ui/spellingdialog.ui`
- `.cxx` điều khiển: `cui/source/dialogs/SpellDialog.cxx`
- Ribbon: swriter:SpellingAndGrammarDialog×1; scalc:SpellDialog×2; simpress:SpellDialog×2; sdraw:SpellDialog×1
- Menu: swriter ToolsMenu›SpellingAndGrammarDialog (L1); scalc ToolsMenu›SpellDialog (L1); simpress ToolsMenu›SpellDialog (L1); sdraw ToolsMenu›SpellDialog (L1)
- Phím tắt: F7
- Phản hồi: user screenshot docs/feedback/loiviet.jpeg (Vietnamese spelling marks)

### 22. Tùy chọn PDF / PDF Options (`export-pdf`, đợt D, 9.04)

- Lệnh: `.uno:ExportToPDF`
- `.ui` sở hữu: `filter/uiconfig/ui/pdfoptionsdialog.ui`, `filter/uiconfig/ui/pdfgeneralpage.ui`, `filter/uiconfig/ui/pdfviewpage.ui`, `filter/uiconfig/ui/pdfuserinterfacepage.ui`, `filter/uiconfig/ui/pdflinkspage.ui`, `filter/uiconfig/ui/pdfsecuritypage.ui`, `filter/uiconfig/ui/pdfsignpage.ui`
- `.cxx` điều khiển: `filter/source/pdf/impdialog.cxx`
- Ribbon: swriter:ExportToPDF×2; scalc:ExportToPDF×1; simpress:ExportToPDF×1; sdraw:ExportToPDF×1
- Menu: swriter PickList›ExportToPDF (L2); scalc PickList›ExportToPDF (L1); simpress PickList›ExportToPDF (L2); sdraw PickList›ExportToPDF (L2)
- Phản hồi: plans/reports/dialogs-msoffice-survey-261104.md: pdfoptionsdialog, .uno:ExportToPDF
- Bố cục: runtime (gen-vi-100+gtk3-vi-100): 2 gap(s) < 4 px (min 3 px); static: 17 (list-gap, min-gap) in 1 .ui

### 23. Viền và Tô bóng / Borders and Shading (`borders`, đợt A, 9.00)

- Lệnh: `.uno:BorderDialog`
- `.ui` sở hữu: `sw/uiconfig/swriter/ui/hstbordersdialog.ui`, `sw/uiconfig/swriter/ui/hstpageborderpage.ui`
- `.ui` dùng chung (đợt khác sở hữu): `cui/uiconfig/ui/borderpage.ui`, `cui/uiconfig/ui/areatabpage.ui`
- `.cxx` điều khiển: `sw/source/ui/frmdlg/uiborder.cxx (HST patch)`
- Ribbon: swriter:BorderDialog×4 (↘2)
- Phản hồi: hst-dlg-borders.patch (reworked on request); plans/reports/dialogs-msoffice-survey-261104.md: .uno:BorderDialog
- Bố cục: runtime (gen-vi-100+gtk3-vi-100): 26 gap(s) < 4 px (min 3 px)

### 24. Trợ lý biểu đồ / Chart Wizard (`insert-chart`, đợt B, 8.88)

- Lệnh: `.uno:InsertObjectChart`
- `.ui` sở hữu: `vcl/uiconfig/ui/wizard.ui`, `chart2/uiconfig/ui/tp_ChartType.ui`, `chart2/uiconfig/ui/tp_RangeChooser.ui`, `chart2/uiconfig/ui/tp_DataSource.ui`, `chart2/uiconfig/ui/wizelementspage.ui`
- `.cxx` điều khiển: `chart2/source/controller/dialogs/dlg_CreationWizard.cxx`, `chart2/source/controller/dialogs/tp_ChartType.cxx`, `chart2/source/controller/dialogs/tp_DataSource.cxx`, `chart2/source/controller/dialogs/tp_PointGeometry.cxx`, `chart2/source/controller/dialogs/tp_RangeChooser.cxx`, `chart2/source/controller/dialogs/tp_Wizard_TitlesAndObjects.cxx`, `vcl/source/control/wizardmachine.cxx`
- Ribbon: swriter:InsertObjectChart×1; scalc:InsertObjectChart×32; simpress:InsertObjectChart×1; sdraw:InsertObjectChart×1
- Menu: swriter InsertMenu›InsertObjectChart (L1); scalc InsertMenu›InsertObjectChart (L1); simpress InsertMenu›InsertObjectChart (L1); sdraw InsertMenu›InsertObjectChart (L1)
- Phản hồi: plans/reports/codex-ux-audit-261031-display-static.md: wizard; plans/reports/codex-ux-audit-261031-features-static.md: wizard; plans/reports/codex-ux-audit-261031-runtime-review.md: wizard; plans/reports/ux-audit-261031-0714-codex-review-fixes.md: wizard; plans/reports/dialogs-msoffice-survey-261104.md: wizard, .uno:InsertObjectChart
- Bố cục: runtime (gen-vi-100): 1 gap(s) < 4 px (min 3 px)

### 25. Số trang / Page Number (`page-number`, đợt A, 8.67)

- Lệnh: `.uno:PageNumberWizard`
- `.ui` sở hữu: `sw/uiconfig/swriter/ui/pagenumberdlg.ui`
- `.cxx` điều khiển: `sw/source/ui/misc/pagenumberdlg.cxx`
- Ribbon: swriter:PageNumberWizard×2
- Menu: swriter InsertMenu›PageNumberWizard (L1)
- Phản hồi: hst-dlg-page-number.patch (reworked on request); plans/reports/dialogs-msoffice-survey-261104.md: pagenumberdlg, .uno:PageNumberWizard

### 26. Trường / Fields / Cross-reference (`fields`, đợt A, 8.50)

- Lệnh: `.uno:InsertField`; cùng hộp thoại: `.uno:FieldDialog`, `.uno:InsertReferenceField`, `.uno:InsertFieldCtrl`
- `.ui` sở hữu: `sw/uiconfig/swriter/ui/fielddialog.ui`, `sw/uiconfig/swriter/ui/flddocumentpage.ui`, `sw/uiconfig/swriter/ui/fldrefpage.ui`, `sw/uiconfig/swriter/ui/fldfuncpage.ui`, `sw/uiconfig/swriter/ui/flddocinfopage.ui`, `sw/uiconfig/swriter/ui/fldvarpage.ui`, `sw/uiconfig/swriter/ui/flddbpage.ui`
- `.cxx` điều khiển: `sw/source/ui/fldui/flddb.cxx`, `sw/source/ui/fldui/flddinf.cxx`, `sw/source/ui/fldui/flddok.cxx`, `sw/source/ui/fldui/fldfunc.cxx`, `sw/source/ui/fldui/fldref.cxx`, `sw/source/ui/fldui/fldtdlg.cxx`, `sw/source/ui/fldui/fldvar.cxx`
- Ribbon: swriter:InsertFieldCtrl×2; swriter:InsertReferenceField×2
- Menu: swriter EditMenu›FieldDialog (L1); swriter context: table, text; swriter InsertMenu›InsertFieldCtrl (L1); swriter context: insertfield; swriter InsertMenu›InsertReferenceField (L1)
- Phím tắt: F2_MOD1; R_SHIFT_MOD1
- Bố cục: static: 1 (list-gap) in 1 .ui

### 27. Đường / Line (`line`, đợt C, 8.50)

- Lệnh: `.uno:FormatLine`
- `.ui` sở hữu: `cui/uiconfig/ui/linedialog.ui`, `cui/uiconfig/ui/linetabpage.ui`, `cui/uiconfig/ui/linestyletabpage.ui`, `cui/uiconfig/ui/lineendstabpage.ui`
- `.cxx` điều khiển: `cui/source/tabpages/tabline.cxx`, `cui/source/tabpages/tpline.cxx`, `cui/source/tabpages/tplnedef.cxx`, `cui/source/tabpages/tplneend.cxx`
- Ribbon: simpress:FormatLine×4; sdraw:FormatLine×4
- Menu: simpress FormatMenu›FormatLine (L2); simpress context: 3dobject, 3dscene, 3dscene2, connector, curve, draw, graphic, group, line, measure, multiselect, oleobject, textbox; sdraw FormatMenu›FormatLine (L1); sdraw context: 3dobject, 3dscene, 3dscene2, connector, curve, draw, graphic, group, line, measure, multiselect, oleobject, textbox
- Bố cục: runtime (gen-vi-100+gtk3-vi-100): 12 gap(s) < 4 px (min 3 px); static: 9 (list-gap, min-gap) in 1 .ui

### 28. Trình quản lý tên / Manage Names (`manage-names`, đợt B, 8.33)

- Lệnh: `.uno:DefineName`
- `.ui` sở hữu: `sc/uiconfig/scalc/ui/managenamesdialog.ui`
- `.cxx` điều khiển: `sc/source/ui/namedlg/namedlg.cxx`
- Ribbon: scalc:DefineName×2
- Menu: scalc SheetMenu›DefineName (L2)
- Phím tắt: F3_MOD1
- Phản hồi: hst-dlg-sheets-name-manager.patch (reworked on request); plans/reports/dialogs-msoffice-survey-261104.md: managenamesdialog, .uno:DefineName

### 29. Chèn bảng / Insert Table (`insert-table`, đợt A, 8.17)

- Lệnh: `.uno:InsertTable`
- `.ui` sở hữu: `sw/uiconfig/swriter/ui/inserttable.ui`
- `.cxx` điều khiển: `sw/source/ui/table/instable.cxx`
- Ribbon: swriter:InsertTable×1
- Menu: swriter TableMenu›InsertTable (L1)
- Phím tắt: F12_MOD1
- Phản hồi: hst-dlg-insert-table.patch (reworked on request); plans/reports/dialogs-msoffice-survey-261104.md: inserttable, .uno:InsertTable

### 30. Chèn chú thích ảnh / Insert Caption (`insert-caption`, đợt A, 8.00)

- Lệnh: `.uno:InsertCaptionDialog`
- `.ui` sở hữu: `sw/uiconfig/swriter/ui/insertcaption.ui`
- `.cxx` điều khiển: `sw/source/ui/frmdlg/cption.cxx`
- Ribbon: swriter:InsertCaptionDialog×5
- Menu: swriter InsertMenu›InsertCaptionDialog (L1); swriter context: draw, frame, graphic, media, oleobject, table

### 31. Dán đặc biệt / Paste Special (Sheets) (`paste-special-sheets`, đợt B, 8.00)

- Lệnh: `.uno:PasteSpecial`
- `.ui` sở hữu: `sc/uiconfig/scalc/ui/pastespecial.ui`
- `.cxx` điều khiển: `sc/source/ui/miscdlgs/inscodlg.cxx`
- Ribbon: Dán ▾ (menu built in C++, sc cellsh1.cxx Calc clipboard)
- Menu: scalc EditMenu›PasteSpecial (L2); scalc context: cell, colheader, drawtext, pagebreak, rowheader, sparkline
- Phím tắt: V_MOD1_MOD2; V_SHIFT_MOD1
- Bố cục: static: 6 (list-gap) in 1 .ui

### 32. Chọn nguồn / Pivot Table (`pivot-table`, đợt B, 7.83)

- Lệnh: `.uno:DataDataPilotRun`; cùng hộp thoại: `.uno:InsertPivotTable`
- `.ui` sở hữu: `sc/uiconfig/scalc/ui/selectsource.ui`, `sc/uiconfig/scalc/ui/pivottablelayoutdialog.ui`, `sc/uiconfig/scalc/ui/datafielddialog.ui`
- `.cxx` điều khiển: `sc/source/ui/dbgui/PivotLayoutDialog.cxx`, `sc/source/ui/dbgui/dapitype.cxx`, `sc/source/ui/dbgui/pvfundlg.cxx`
- Ribbon: scalc:DataDataPilotRun×3
- Menu: scalc DataMenu›InsertPivotTable (L2); scalc InsertMenu›DataDataPilotRun (L1); scalc context: pivot
- Bố cục: static: 13 (list-gap, min-gap) in 1 .ui

### 33. Chèn tệp tin / Insert Table (Slides) (`slides-insert-table`, đợt C, 7.83)

- Lệnh: `.uno:InsertTable`
- `.ui` sở hữu: `cui/uiconfig/ui/newtabledialog.ui`
- `.cxx` điều khiển: `cui/source/dialogs/newtabledlg.cxx`
- Ribbon: simpress:InsertTable×1; sdraw:InsertTable×1
- Menu: simpress InsertMenu›InsertTable (L1); sdraw InsertMenu›InsertTable (L1)
- Phím tắt: F12_MOD1
- Phản hồi: plans/reports/dialogs-msoffice-survey-261104.md: .uno:InsertTable

### 34. Thiết lập trình chiếu / Slide Show Settings (`slide-show-settings`, đợt C, 7.67)

- Lệnh: `.uno:PresentationDialog`
- `.ui` sở hữu: `sd/uiconfig/simpress/ui/presentationdialog.ui`
- `.cxx` điều khiển: `sd/source/ui/dlg/present.cxx`
- Ribbon: simpress:PresentationDialog×2
- Menu: simpress SlideShowMenu›PresentationDialog (L1)
- Phản hồi: hst-dlg-slides.patch (reworked on request); plans/reports/dialogs-msoffice-survey-261104.md: presentationdialog, .uno:PresentationDialog
- Bố cục: static: 1 (list-gap) in 1 .ui

### 35. Xác thực dữ liệu / Data Validation (`validation`, đợt B, 7.67)

- Lệnh: `.uno:Validation`
- `.ui` sở hữu: `sc/uiconfig/scalc/ui/validationdialog.ui`, `sc/uiconfig/scalc/ui/validationcriteriapage.ui`, `sc/uiconfig/scalc/ui/validationhelptabpage.ui`, `sc/uiconfig/scalc/ui/erroralerttabpage.ui`
- `.cxx` điều khiển: `sc/source/ui/dbgui/validate.cxx`
- Ribbon: scalc:Validation×2
- Menu: scalc DataMenu›Validation (L1)
- Phản hồi: plans/reports/dialogs-msoffice-survey-261104.md: validationdialog, .uno:Validation

### 36. Đếm từ / Word Count (`word-count`, đợt A, 7.67)

- Lệnh: `.uno:WordCountDialog`
- `.ui` sở hữu: `sw/uiconfig/swriter/ui/wordcount.ui`
- `.cxx` điều khiển: `sw/source/ui/dialog/wordcountdialog.cxx`
- Ribbon: swriter:WordCountDialog×1
- Menu: swriter ToolsMenu›WordCountDialog (L1)
- Phản hồi: hst-dlg-word-count.patch (reworked on request); plans/reports/dialogs-msoffice-survey-261104.md: wordcount, .uno:WordCountDialog
- Bố cục: runtime (gen-vi-100): 1 clipped text ('Từ')

### 37. Dấu đầu dòng và đánh số / Bullets and Numbering (Slides) (`slides-bullets`, đợt C, 7.50)

- Lệnh: `.uno:OutlineBullet`
- `.ui` sở hữu: `sd/uiconfig/sdraw/ui/bulletsandnumbering.ui`, `cui/uiconfig/ui/bulletandposition.ui`
- `.cxx` điều khiển: `sd/source/ui/dlg/BulletAndPositionDlg.cxx`, `sd/source/ui/dlg/dlgolbul.cxx`
- Menu: simpress FormatMenu›OutlineBullet (L1); simpress context: drawtext, outline; sdraw FormatMenu›OutlineBullet (L1); sdraw context: drawtext
- Phản hồi: plans/reports/dialogs-msoffice-survey-261104.md: bulletsandnumbering
- Bố cục: runtime (gen-vi-100+gtk3-vi-100): 6 gap(s) < 4 px (min 3 px); static: 11 (list-gap, min-gap) in 1 .ui

### 38. Mục lục, chỉ mục hoặc thư mục tham khảo / Table of Contents, Index or Bibliography (`table-of-contents`, đợt A, 7.33)

- Lệnh: `.uno:InsertMultiIndex`
- `.ui` sở hữu: `sw/uiconfig/swriter/ui/tocdialog.ui`, `sw/uiconfig/swriter/ui/tocindexpage.ui`, `sw/uiconfig/swriter/ui/tocentriespage.ui`, `sw/uiconfig/swriter/ui/tocstylespage.ui`
- `.cxx` điều khiển: `sw/source/ui/index/cnttab.cxx`
- Ribbon: swriter:InsertMultiIndex×2
- Menu: swriter InsertMenu›InsertMultiIndex (L2)
- Bố cục: runtime (gen-vi-100+gtk3-vi-100): 24 gap(s) < 4 px (min 0 px)

### 39. Từ điển gần nghĩa (Anh (Mỹ)) / Thesaurus (`thesaurus`, đợt D, 7.25)

- Lệnh: `.uno:ThesaurusDialog`
- `.ui` sở hữu: `cui/uiconfig/ui/thesaurus.ui`
- `.cxx` điều khiển: `cui/source/dialogs/thesdlg.cxx`
- Ribbon: swriter:ThesaurusDialog×1; scalc:ThesaurusDialog×2; simpress:ThesaurusDialog×2; sdraw:ThesaurusDialog×1
- Menu: swriter ToolsMenu›ThesaurusDialog (L1); scalc ToolsMenu›ThesaurusDialog (L1); simpress ToolsMenu›ThesaurusDialog (L1); sdraw ToolsMenu›ThesaurusDialog (L1)
- Phím tắt: F7_MOD1; F7_SHIFT

### 40. Mẫu / Templates (`templates`, đợt D, 7.21)

- Lệnh: `.uno:NewDoc`; cùng hộp thoại: `.uno:TemplateManager`
- `.ui` sở hữu: `sfx2/uiconfig/ui/templatedlg.ui`
- `.cxx` điều khiển: `sfx2/source/doc/templatedlg.cxx`
- Ribbon: swriter:NewDoc×1; swriter:TemplateManager×1; scalc:NewDoc×1; simpress:NewDoc×1; sdraw:NewDoc×1
- Menu: swriter PickList›NewDoc (L2); scalc PickList›NewDoc (L2); simpress PickList›NewDoc (L2); sdraw PickList›NewDoc (L2)
- Phím tắt: N_SHIFT_MOD1
- Bố cục: runtime (gtk3-vi-100): 3 gap(s) < 4 px (min 0 px)

### 41. Dán đặc biệt / Paste Special (`paste-special`, đợt D, 7.12)

- Lệnh: `.uno:PasteSpecial`
- `.ui` sở hữu: `cui/uiconfig/ui/pastespecial.ui`
- `.cxx` điều khiển: `cui/source/dialogs/pastedlg.cxx`
- Ribbon: Dán ▾ (menu built in C++, hst-ribbon-ux-writer-commands.patch)
- Menu: swriter EditMenu›PasteSpecial (L2); swriter context: annotation, drawtext, table, text; scalc EditMenu›PasteSpecial (L2); scalc context: cell, colheader, drawtext, pagebreak, rowheader, sparkline; simpress EditMenu›PasteSpecial (L2); simpress context: drawtext; sdraw EditMenu›PasteSpecial (L2)
- Phím tắt: V_MOD1_MOD2; V_SHIFT_MOD1

### 42. Thuộc tính của “Không tên 1” / Document Properties (`document-properties`, đợt D, 7.12)

- Lệnh: `.uno:SetDocumentProperties`
- `.ui` sở hữu: `sfx2/uiconfig/ui/documentpropertiesdialog.ui`, `sfx2/uiconfig/ui/descriptioninfopage.ui`, `sfx2/uiconfig/ui/documentinfopage.ui`, `sfx2/uiconfig/ui/custominfopage.ui`, `sfx2/uiconfig/ui/documentfontspage.ui`, `sfx2/uiconfig/ui/securityinfopage.ui`, `sw/uiconfig/swriter/ui/statisticsinfopage.ui`
- `.cxx` điều khiển: `sfx2/source/dialog/dinfdlg.cxx`, `sfx2/source/dialog/documentfontsdialog.cxx`, `sfx2/source/dialog/securitypage.cxx`, `sw/source/ui/dialog/docstdlg.cxx`
- Ribbon: swriter:SetDocumentProperties×2; scalc:SetDocumentProperties×2; simpress:SetDocumentProperties×2; sdraw:SetDocumentProperties×1
- Menu: swriter PickList›SetDocumentProperties (L1); scalc PickList›SetDocumentProperties (L1); simpress PickList›SetDocumentProperties (L1); sdraw PickList›SetDocumentProperties (L1)
- Bố cục: static: 3 (list-gap) in 1 .ui

### 43. Định dạng có điều kiện cho A1 / Conditional Formatting (`conditional-format`, đợt B, 7.00)

- Lệnh: `.uno:ConditionalFormatDialog`; cùng hộp thoại: `.uno:ColorScaleFormatDialog`, `.uno:DataBarFormatDialog`, `.uno:IconSetFormatDialog`, `.uno:CondDateFormatDialog`
- `.ui` sở hữu: `sc/uiconfig/scalc/ui/conditionalformatdialog.ui`, `sc/uiconfig/scalc/ui/conditionalentry.ui`
- `.cxx` điều khiển: `sc/source/ui/condformat/condformatdlg.cxx`, `sc/source/ui/condformat/condformatdlgentry.cxx`
- Menu: scalc context: conditional; scalc context: conditional, conditional_easy; scalc context: conditional; scalc context: conditional; scalc context: conditional
- Phản hồi: hst-dlg-sheets-cond-format.patch (reworked on request); plans/reports/dialogs-msoffice-survey-261104.md: conditionalformatdialog, .uno:ConditionalFormatDialog

### 44. Bảo vệ trang tính / Protect Sheet (`protect-sheet`, đợt B, 7.00)

- Lệnh: `.uno:Protect`
- `.ui` sở hữu: `sc/uiconfig/scalc/ui/protectsheetdlg.ui`
- `.cxx` điều khiển: `sc/source/ui/miscdlgs/protectiondlg.cxx`
- Ribbon: scalc:Protect×2
- Menu: scalc ToolsMenu›Protect (L1); scalc context: sheettab

### 45. Văn bản thay thế / Alt Text (Title and Description) (`alt-text`, đợt D, 7.00)

- Lệnh: `.uno:ObjectTitleDescription`
- `.ui` sở hữu: `cui/uiconfig/ui/objecttitledescdialog.ui`
- `.cxx` điều khiển: `svtools/source/dialogs/dlgname.cxx`
- Ribbon: swriter:ObjectTitleDescription×2; scalc:ObjectTitleDescription×5; simpress:ObjectTitleDescription×6; sdraw:ObjectTitleDescription×2
- Menu: swriter FormatMenu›ObjectTitleDescription (L1); swriter context: draw, form, media; scalc FormatMenu›ObjectTitleDescription (L1); scalc context: draw, form, graphic, media, oleobject; simpress FormatMenu›ObjectTitleDescription (L1); simpress context: annotation, curve, draw, form, graphic, group, measure, media, multiselect, oleobject; sdraw FormatMenu›ObjectTitleDescription (L1); sdraw context: annotation, curve, draw, form, graphic, group, measure, media, multiselect, oleobject

### 46. Tiện ích mở rộng / Extension Manager (`extension-manager`, đợt D, 7.00)

- Lệnh: `.uno:ExtensionManager`
- `.ui` sở hữu: `desktop/uiconfig/ui/extensionmanager.ui`
- `.cxx` điều khiển: `desktop/source/deployment/gui/dp_gui_dialog2.cxx`
- Ribbon: swriter:ExtensionManager×2; scalc:ExtensionManager×2; simpress:ExtensionManager×2; sdraw:ExtensionManager×2
- Menu: swriter ToolsMenu›ExtensionManager (L1); scalc ToolsMenu›ExtensionManager (L1); simpress ToolsMenu›ExtensionManager (L1); sdraw ToolsMenu›ExtensionManager (L1)
- Phím tắt: E_MOD1_MOD2

### 47. Dấu đầu dòng và đánh số / Bullets and Numbering (`bullets-numbering`, đợt A, 6.83)

- Lệnh: `.uno:BulletsAndNumberingDialog`; cùng hộp thoại: `.uno:OutlineBullet`
- `.ui` sở hữu: `sw/uiconfig/swriter/ui/bulletsandnumbering.ui`, `cui/uiconfig/ui/pickbulletpage.ui`, `cui/uiconfig/ui/picknumberingpage.ui`, `cui/uiconfig/ui/pickoutlinepage.ui`, `cui/uiconfig/ui/pickgraphicpage.ui`, `cui/uiconfig/ui/numberingoptionspage.ui`, `cui/uiconfig/ui/numberingpositionpage.ui`
- `.cxx` điều khiển: `cui/source/tabpages/numpages.cxx`, `sw/source/ui/misc/num.cxx`
- Menu: swriter FormatMenu›OutlineBullet (L1); swriter context: table, text
- Phản hồi: plans/reports/dialogs-msoffice-survey-261104.md: bulletsandnumbering, .uno:BulletsAndNumberingDialog
- Bố cục: runtime (gen-vi-100+gtk3-vi-100): 2 gap(s) < 4 px (min 0 px); static: 1 (min-gap) in 1 .ui

### 48. Xử lý bản ghi trùng lặp / Handle Duplicate Records (`remove-duplicates`, đợt B, 6.67)

- Lệnh: `.uno:HandleDuplicateRecords`
- `.ui` sở hữu: `sc/uiconfig/scalc/ui/duplicaterecordsdlg.ui`
- `.cxx` điều khiển: `sc/source/ui/miscdlgs/duplicaterecordsdlg.cxx`
- Ribbon: scalc:HandleDuplicateRecords×2
- Menu: scalc DataMenu›HandleDuplicateRecords (L1)

### 49. Văn bản sang Cột / Text to Columns / Text Import (`text-to-columns`, đợt B, 6.67)

- Lệnh: `.uno:TextToColumns`
- `.ui` sở hữu: `sc/uiconfig/scalc/ui/textimportcsv.ui`
- `.cxx` điều khiển: `sc/source/ui/dbgui/scuiasciiopt.cxx`
- Ribbon: scalc:TextToColumns×2
- Menu: scalc DataMenu›TextToColumns (L1)

### 50. Thuộc tính Bảng / Table Properties (Slides) (`slides-table-properties`, đợt C, 6.58)

- Lệnh: `.uno:TableDialog`
- `.ui` sở hữu: `cui/uiconfig/ui/formatcellsdialog.ui`
- `.ui` dùng chung (đợt khác sở hữu): `cui/uiconfig/ui/charnamepage.ui`, `cui/uiconfig/ui/effectspage.ui`, `cui/uiconfig/ui/borderpage.ui`, `cui/uiconfig/ui/areatabpage.ui`
- `.cxx` điều khiển: `cui/source/dialogs/sdrcelldlg.cxx`
- Ribbon: simpress:TableDialog×1
- Menu: simpress FormatMenu›TableDialog (L2); simpress context: table; sdraw FormatMenu›TableDialog (L2); sdraw context: table
- Phản hồi: plans/reports/dialogs-msoffice-survey-261104.md: formatcellsdialog, .uno:TableDialog
- Bố cục: runtime (gen-vi-100+gtk3-vi-100): 10 gap(s) < 4 px (min 3 px); runtime (gen-vi-100+gtk3-vi-100): 6 row gap(s) < 6 px

### 51. Bộ lọc nâng cao / Advanced Filter (`advanced-filter`, đợt B, 6.33)

- Lệnh: `.uno:DataFilterSpecialFilter`
- `.ui` sở hữu: `sc/uiconfig/scalc/ui/advancedfilterdialog.ui`
- `.cxx` điều khiển: `sc/source/ui/dbgui/sfiltdlg.cxx`
- Ribbon: scalc:DataFilterSpecialFilter×2
- Menu: scalc DataMenu›DataFilterSpecialFilter (L2)
- Phản hồi: plans/reports/dialogs-msoffice-survey-261104.md: advancedfilterdialog

### 52. Xác định tên / Define Name (`define-name`, đợt B, 6.33)

- Lệnh: `.uno:AddName`
- `.ui` sở hữu: `sc/uiconfig/scalc/ui/definename.ui`
- `.cxx` điều khiển: `sc/source/ui/namedlg/namedefdlg.cxx`
- Ribbon: scalc:AddName×2
- Menu: scalc SheetMenu›AddName (L2)
- Phản hồi: plans/reports/dialogs-msoffice-survey-261104.md: definename

### 53. Chữ ký số / Digital Signatures (`digital-signatures`, đợt D, 6.33)

- Lệnh: `.uno:Signature`
- `.ui` sở hữu: `xmlsecurity/uiconfig/ui/digitalsignaturesdialog.ui`, `xmlsecurity/uiconfig/ui/selectcertificatedialog.ui`
- `.cxx` điều khiển: `xmlsecurity/source/dialogs/certificatechooser.cxx`, `xmlsecurity/source/dialogs/digitalsignaturesdialog.cxx`
- Ribbon: swriter:Signature×3; scalc:Signature×2; simpress:Signature×2; sdraw:Signature×2
- Menu: swriter PickList›Signature (L2); scalc PickList›Signature (L2); simpress PickList›Signature (L2); sdraw PickList›Signature (L2)

### 54. Bộ sưu tập chữ nghệ thuật / Fontwork Gallery (`fontwork`, đợt C, 6.33)

- Lệnh: `.uno:FontworkGalleryFloater`
- `.ui` sở hữu: `svx/uiconfig/ui/fontworkgallerydialog.ui`
- `.cxx` điều khiển: `svx/source/tbxctrls/fontworkgallery.cxx`
- Ribbon: simpress:FontworkGalleryFloater×3; sdraw:FontworkGalleryFloater×2
- Menu: simpress InsertMenu›FontworkGalleryFloater (L1); sdraw InsertMenu›FontworkGalleryFloater (L1)

### 55. Bộ lọc chuẩn / Standard Filter (`standard-filter`, đợt B, 6.33)

- Lệnh: `.uno:DataFilterStandardFilter`
- `.ui` sở hữu: `sc/uiconfig/scalc/ui/standardfilterdialog.ui`
- `.cxx` điều khiển: `sc/source/ui/dbgui/filtdlg.cxx`
- Ribbon: scalc:DataFilterStandardFilter×3
- Menu: scalc DataMenu›DataFilterStandardFilter (L2)
- Phản hồi: plans/reports/dialogs-msoffice-survey-261104.md: standardfilterdialog

### 56. Nén ảnh / Compress Image (`compress-image`, đợt D, 6.25)

- Lệnh: `.uno:CompressGraphic`
- `.ui` sở hữu: `svx/uiconfig/ui/compressgraphicdialog.ui`
- `.cxx` điều khiển: `svx/source/dialog/compressgraphicdialog.cxx`
- Ribbon: swriter:CompressGraphic×1; scalc:CompressGraphic×2; simpress:CompressGraphic×2; sdraw:CompressGraphic×1
- Menu: swriter FormatMenu›CompressGraphic (L2); swriter context: graphic; scalc FormatMenu›CompressGraphic (L2); scalc context: graphic; simpress FormatMenu›CompressGraphic (L2); simpress context: graphic; sdraw FormatMenu›CompressGraphic (L2); sdraw context: graphic

### 57. Nhân đôi / Duplicate (`duplicate`, đợt C, 6.25)

- Lệnh: `.uno:CopyObjects`
- `.ui` sở hữu: `sd/uiconfig/sdraw/ui/copydlg.ui`
- `.cxx` điều khiển: `sd/source/ui/dlg/copydlg.cxx`
- Ribbon: simpress:CopyObjects×1
- Menu: simpress EditMenu›CopyObjects (L1); sdraw EditMenu›CopyObjects (L1); sdraw ShapeMenu›CopyObjects (L1)
- Phím tắt: F3_SHIFT
- Bố cục: runtime (gen-vi-100+gtk3-vi-100): 8 gap(s) < 4 px (min 3 px); static: 4 (min-gap) in 1 .ui

### 58. Tạo bảng / Define Table Range (Insert Table) (`create-table`, đợt B, 6.17)

- Lệnh: `.uno:InsertCalcTable`
- `.ui` sở hữu: `sc/uiconfig/scalc/ui/definetablerangedialog.ui`
- `.cxx` điều khiển: `sc/source/ui/dbgui/dbtabledlg.cxx`
- Ribbon: scalc:InsertCalcTable×1
- Menu: scalc InsertMenu›InsertCalcTable (L1)
- Phím tắt: T_MOD1

### 59. Xác định phạm vi cơ sở dữ liệu / Define Database Range (`define-db-range`, đợt B, 6.17)

- Lệnh: `.uno:DefineDBName`
- `.ui` sở hữu: `sc/uiconfig/scalc/ui/definedatabaserangedialog.ui`
- `.cxx` điều khiển: `sc/source/ui/dbgui/dbnamdlg.cxx`
- Ribbon: scalc:DefineDBName×2
- Menu: scalc DataMenu›DefineDBName (L1)
- Bố cục: runtime (gen-vi-100): 1 gap(s) < 4 px (min 3 px); static: 5 (list-gap, min-gap) in 1 .ui

### 60. Tùy biến / Customize (`customize`, đợt D, 6.00)

- Lệnh: `.uno:ConfigureDialog`
- `.ui` sở hữu: `cui/uiconfig/ui/customizedialog.ui`, `cui/uiconfig/ui/menuassignpage.ui`, `cui/uiconfig/ui/accelconfigpage.ui`, `cui/uiconfig/ui/eventsconfigpage.ui`
- `.cxx` điều khiển: `cui/source/customize/acccfg.cxx`, `cui/source/customize/cfg.cxx`, `cui/source/customize/eventdlg.cxx`
- Menu: swriter ToolsMenu›ConfigureDialog (L1); swriter context: notebookbar; scalc ToolsMenu›ConfigureDialog (L1); scalc context: notebookbar; simpress ToolsMenu›ConfigureDialog (L1); simpress context: notebookbar; sdraw ToolsMenu›ConfigureDialog (L1); sdraw context: notebookbar
- Bố cục: runtime (gen-vi-100+gtk3-vi-100): 4 gap(s) < 4 px (min 1 px); runtime (gtk3-vi-100): larger than 1366x768@100 (944x766)

### 61. Hiện trang / Show Sheet (`show-sheet`, đợt B, 6.00)

- Lệnh: `.uno:Show`
- `.ui` sở hữu: `sc/uiconfig/scalc/ui/showsheetdialog.ui`
- `.cxx` điều khiển: `sc/source/ui/miscdlgs/shtabdlg.cxx`
- Ribbon: scalc:Show×2
- Menu: scalc SheetMenu›Show (L1); scalc context: sheettab

### 62. Thuộc tính biểu đồ thu nhỏ / Sparkline Properties (`sparkline`, đợt B, 6.00)

- Lệnh: `.uno:InsertSparkline`
- `.ui` sở hữu: `sc/uiconfig/scalc/ui/sparklinedialog.ui`
- `.cxx` điều khiển: `sc/source/ui/dialogs/SparklineDialog.cxx`
- Ribbon: scalc:InsertSparkline×1
- Menu: scalc InsertMenu›InsertSparkline (L1); scalc context: sparklinemenu
- Bố cục: runtime (gen-vi-100): 10 gap(s) < 4 px (min 3 px); static: 19 (list-gap, min-gap) in 1 .ui

### 63. Bề cao hàng tối ưu / Optimal Row Height / Column Width (`optimal-row-height`, đợt B, 6.00)

- Lệnh: `.uno:SetOptimalRowHeight`; cùng hộp thoại: `.uno:SetOptimalColumnWidth`
- `.ui` sở hữu: `sc/uiconfig/scalc/ui/optimalrowheightdialog.ui`, `sc/uiconfig/scalc/ui/optimalcolwidthdialog.ui`
- `.cxx` điều khiển: —
- Ribbon: scalc:SetOptimalRowHeight×1; scalc:SetOptimalColumnWidth×1
- Menu: scalc FormatMenu›SetOptimalRowHeight (L2); scalc context: row_operations, rowheader; scalc FormatMenu›SetOptimalColumnWidth (L2); scalc context: colheader, column_operations

### 64. Format Chart Element (axis, series, labels) / Format Chart Element (axis, series, labels) (`chart-format-selection`, đợt B, 5.67)

- Lệnh: `—`; cùng hộp thoại: `.uno:FormatSelection`, `.uno:FormatAxis`, `.uno:FormatDataSeries`
- `.ui` sở hữu: `chart2/uiconfig/ui/attributedialog.ui`, `chart2/uiconfig/ui/tp_Scale.ui`, `chart2/uiconfig/ui/tp_axisLabel.ui`, `chart2/uiconfig/ui/tp_AxisPositions.ui`, `chart2/uiconfig/ui/tp_SeriesToAxis.ui`, `chart2/uiconfig/ui/tp_DataLabel.ui`, `chart2/uiconfig/ui/tp_ErrorBars.ui`, `chart2/uiconfig/ui/tp_Trendline.ui`, `chart2/uiconfig/ui/tp_LegendPosition.ui`, `chart2/uiconfig/ui/tp_PolarOptions.ui`, `chart2/uiconfig/ui/tp_DataPointOption.ui`
- `.ui` dùng chung (đợt khác sở hữu): `cui/uiconfig/ui/linetabpage.ui`, `cui/uiconfig/ui/numberingformatpage.ui`, `cui/uiconfig/ui/charnamepage.ui`, `cui/uiconfig/ui/effectspage.ui`, `cui/uiconfig/ui/areatabpage.ui`, `cui/uiconfig/ui/transparencytabpage.ui`
- `.cxx` điều khiển: `chart2/source/controller/dialogs/dlg_ObjectProperties.cxx`, `chart2/source/controller/dialogs/tp_AxisLabel.cxx`, `chart2/source/controller/dialogs/tp_AxisPositions.cxx`, `chart2/source/controller/dialogs/tp_DataLabel.cxx`, `chart2/source/controller/dialogs/tp_DataPointOption.cxx`, `chart2/source/controller/dialogs/tp_ErrorBars.cxx`, `chart2/source/controller/dialogs/tp_LegendPosition.cxx`, `chart2/source/controller/dialogs/tp_PolarOptions.cxx`, `chart2/source/controller/dialogs/tp_Scale.cxx`, `chart2/source/controller/dialogs/tp_SeriesToAxis.cxx`, `chart2/source/controller/dialogs/tp_Trendline.cxx`
- Ribbon: swriter:FormatSelection×1; scalc:FormatSelection×1; simpress:FormatSelection×1; sdraw:FormatSelection×1
- Menu: uiconfig FormatMenu›FormatSelection (L1)
- Bố cục: runtime: no automatic route (static only); static: 1 (min-gap) in 1 .ui

### 65. Kết hợp / Consolidate (`consolidate`, đợt B, 5.67)

- Lệnh: `.uno:DataConsolidate`
- `.ui` sở hữu: `sc/uiconfig/scalc/ui/consolidatedialog.ui`
- `.cxx` điều khiển: `sc/source/ui/dbgui/consdlg.cxx`
- Ribbon: scalc:DataConsolidate×2
- Menu: scalc DataMenu›DataConsolidate (L1)

### 66. Phong bì / Envelope (`envelope`, đợt A, 5.67)

- Lệnh: `.uno:InsertEnvelope`
- `.ui` sở hữu: `sw/uiconfig/swriter/ui/envdialog.ui`, `sw/uiconfig/swriter/ui/envaddresspage.ui`, `sw/uiconfig/swriter/ui/envformatpage.ui`, `sw/uiconfig/swriter/ui/envprinterpage.ui`
- `.cxx` điều khiển: `sw/source/ui/envelp/envfmt.cxx`, `sw/source/ui/envelp/envlop1.cxx`, `sw/source/ui/envelp/envprt.cxx`
- Ribbon: swriter:InsertEnvelope×2
- Menu: swriter InsertMenu›InsertEnvelope (L1)

### 67. Thiết lập cước chú và chú thích cuối / Footnote and Endnote Settings (`footnote-settings`, đợt A, 5.67)

- Lệnh: `.uno:FootnoteDialog`
- `.ui` sở hữu: `sw/uiconfig/swriter/ui/footendnotedialog.ui`, `sw/uiconfig/swriter/ui/footnotepage.ui`, `sw/uiconfig/swriter/ui/endnotepage.ui`
- `.cxx` điều khiển: `sw/source/ui/misc/docfnote.cxx`
- Ribbon: swriter:FootnoteDialog×1
- Menu: swriter ToolsMenu›FootnoteDialog (L1)
- Bố cục: runtime (gen-vi-100+gtk3-vi-100): 14 gap(s) < 4 px (min 3 px); static: 9 (list-gap, min-gap) in 1 .ui

### 68. Tìm mục tiêu / Goal Seek (`goal-seek`, đợt B, 5.67)

- Lệnh: `.uno:GoalSeekDialog`
- `.ui` sở hữu: `sc/uiconfig/scalc/ui/goalseekdlg.ui`
- `.cxx` điều khiển: `sc/source/ui/miscdlgs/solvrdlg.cxx`
- Ribbon: scalc:GoalSeekDialog×2
- Menu: scalc ToolsMenu›GoalSeekDialog (L1)

### 69. Đầu/Chân trang (Kiểu dáng trang: Mặc định) / Headers/Footers (Sheets) (`sheet-header-footer`, đợt B, 5.67)

- Lệnh: `.uno:EditHeaderAndFooter`
- `.ui` sở hữu: `sc/uiconfig/scalc/ui/headerfooterdialog.ui`, `sc/uiconfig/scalc/ui/headerfootercontent.ui`
- `.cxx` điều khiển: `sc/source/ui/pagedlg/hfedtdlg.cxx`, `sc/source/ui/pagedlg/scuitphfedit.cxx`
- Ribbon: scalc:EditHeaderAndFooter×4
- Menu: scalc InsertMenu›EditHeaderAndFooter (L1)

### 70. Giải phương trình / Solver (`solver`, đợt B, 5.67)

- Lệnh: `.uno:SolverDialog`
- `.ui` sở hữu: `sc/uiconfig/scalc/ui/solverdlg.ui`
- `.cxx` điều khiển: `sc/source/ui/miscdlgs/optsolver.cxx`
- Ribbon: scalc:SolverDialog×2
- Menu: scalc ToolsMenu›SolverDialog (L1)

### 71. Tổng phụ / Subtotals (`subtotals`, đợt B, 5.67)

- Lệnh: `.uno:DataSubTotals`
- `.ui` sở hữu: `sc/uiconfig/scalc/ui/subtotaldialog.ui`, `sc/uiconfig/scalc/ui/subtotalgrppage.ui`, `sc/uiconfig/scalc/ui/subtotaloptionspage.ui`
- `.cxx` điều khiển: `sc/source/ui/dbgui/subtdlg.cxx`, `sc/source/ui/dbgui/tpsubt.cxx`
- Ribbon: scalc:DataSubTotals×3
- Menu: scalc DataMenu›DataSubTotals (L1)

### 72. Văn bản mẫu / AutoText (`autotext`, đợt A, 5.67)

- Lệnh: `.uno:EditGlossary`
- `.ui` sở hữu: `sw/uiconfig/swriter/ui/autotext.ui`
- `.cxx` điều khiển: `sw/source/ui/misc/glossary.cxx`
- Ribbon: swriter:EditGlossary×2
- Menu: swriter ToolsMenu›EditGlossary (L1)
- Phím tắt: F3_MOD1

### 73. Giới thiệu HST Office / About HST Office (`about`, đợt D, 5.62)

- Lệnh: `.uno:About`
- `.ui` sở hữu: `cui/uiconfig/ui/aboutdialog.ui`
- `.cxx` điều khiển: `cui/source/dialogs/about.cxx`
- Ribbon: swriter:About×2; scalc:About×2; simpress:About×2; sdraw:About×1
- Menu: swriter HelpMenu›About (L1); swriter context: notebookbar; scalc HelpMenu›About (L1); scalc context: notebookbar; simpress HelpMenu›About (L1); simpress context: notebookbar; sdraw HelpMenu›About (L1); sdraw context: notebookbar

### 74. Bề rộng cột / Column Width (`column-width`, đợt B, 5.50)

- Lệnh: `.uno:ColumnWidth`
- `.ui` sở hữu: `sc/uiconfig/scalc/ui/colwidthdialog.ui`
- `.cxx` điều khiển: —
- Ribbon: scalc:ColumnWidth×1
- Menu: scalc FormatMenu›ColumnWidth (L2); scalc context: colheader, column_operations

### 75. Bề cao hàng / Row Height (`row-height`, đợt B, 5.50)

- Lệnh: `.uno:RowHeight`
- `.ui` sở hữu: `sc/uiconfig/scalc/ui/rowheightdialog.ui`
- `.cxx` điều khiển: —
- Ribbon: scalc:RowHeight×1
- Menu: scalc FormatMenu›RowHeight (L2); scalc context: row_operations, rowheader

### 76. Tương tác / Interaction (Action Settings) (`interaction`, đợt C, 5.50)

- Lệnh: `.uno:AnimationEffects`
- `.ui` sở hữu: `sd/uiconfig/simpress/ui/interactiondialog.ui`, `sd/uiconfig/simpress/ui/interactionpage.ui`
- `.cxx` điều khiển: `sd/source/ui/dlg/tpaction.cxx`
- Ribbon: simpress:AnimationEffects×3
- Menu: simpress FormatMenu›AnimationEffects (L1); simpress context: 3dobject, 3dscene, 3dscene2, connector, curve, draw, graphic, group, line, measure, media, multiselect, oleobject, textbox

### 77. Trình quản lý quy tắc định dạng có điều kiện / Manage Conditional Formatting (`conditional-format-manager`, đợt B, 5.33)

- Lệnh: `.uno:ConditionalFormatManagerDialog`
- `.ui` sở hữu: `sc/uiconfig/scalc/ui/condformatmanager.ui`
- `.cxx` điều khiển: `sc/source/ui/condformat/condformatmgr.cxx`
- Menu: scalc context: conditional
- Phản hồi: hst-dlg-sheets-cond-format.patch (reworked on request); plans/reports/dialogs-msoffice-survey-261104.md: condformatmanager

### 78. Bộ chọn macro / Macro Selector (`macro-selector`, đợt D, 5.33)

- Lệnh: `.uno:RunMacro`
- `.ui` sở hữu: `cui/uiconfig/ui/macroselectordialog.ui`
- `.cxx` điều khiển: `cui/source/customize/cfgutil.cxx`
- Ribbon: swriter:RunMacro×3; scalc:RunMacro×2; simpress:RunMacro×2; sdraw:RunMacro×2
- Menu: swriter ToolsMenu›RunMacro (L2); scalc ToolsMenu›RunMacro (L2); simpress ToolsMenu›RunMacro (L2); sdraw ToolsMenu›RunMacro (L2)

### 79. Phạm vi Dữ liệu / Chart Data Ranges (`chart-data-ranges`, đợt B, 5.17)

- Lệnh: `—`; cùng hộp thoại: `.uno:DataRanges`
- `.ui` sở hữu: `chart2/uiconfig/ui/datarangedialog.ui`
- `.ui` dùng chung (đợt khác sở hữu): `chart2/uiconfig/ui/tp_RangeChooser.ui`, `chart2/uiconfig/ui/tp_DataSource.ui`
- `.cxx` điều khiển: `chart2/source/controller/dialogs/dlg_DataSource.cxx`
- Ribbon: swriter:DataRanges×1; scalc:DataRanges×1; simpress:DataRanges×1; sdraw:DataRanges×1
- Menu: uiconfig FormatMenu›DataRanges (L1)
- Bố cục: runtime: no automatic route (static only)

### 80. Kiểu Biểu đồ / Chart Type (`chart-type`, đợt B, 5.17)

- Lệnh: `—`; cùng hộp thoại: `.uno:DiagramType`
- `.ui` sở hữu: `chart2/uiconfig/ui/charttypedialog.ui`
- `.ui` dùng chung (đợt khác sở hữu): `chart2/uiconfig/ui/tp_ChartType.ui`
- `.cxx` điều khiển: `chart2/source/controller/dialogs/dlg_ChartType.cxx`
- Ribbon: swriter:DiagramType×1; scalc:DiagramType×1; simpress:DiagramType×1; sdraw:DiagramType×1
- Menu: uiconfig FormatMenu›DiagramType (L1)
- Bố cục: runtime: no automatic route (static only)

### 81. Đầu trang và chân trang / Header and Footer (Slides) (`slides-header-footer`, đợt C, 5.17)

- Lệnh: `.uno:HeaderAndFooter`
- `.ui` sở hữu: `sd/uiconfig/simpress/ui/headerfooterdialog.ui`, `sd/uiconfig/simpress/ui/headerfootertab.ui`
- `.cxx` điều khiển: `sd/source/ui/dlg/headerfooterdlg.cxx`
- Ribbon: simpress:HeaderAndFooter×2
- Menu: simpress InsertMenu›HeaderAndFooter (L1)

### 82. Trợ lý trộn thư / Mail Merge Wizard (`mail-merge-wizard`, đợt A, 5.17)

- Lệnh: `.uno:MailMergeWizard`
- `.ui` sở hữu: `sw/uiconfig/swriter/ui/mmselectpage.ui`, `sw/uiconfig/swriter/ui/mmlayoutpage.ui`
- `.ui` dùng chung (đợt khác sở hữu): `vcl/uiconfig/ui/wizard.ui`
- `.cxx` điều khiển: `sw/source/ui/dbui/mmdocselectpage.cxx`, `sw/source/ui/dbui/mmlayoutpage.cxx`
- Ribbon: swriter:MailMergeWizard×1
- Menu: swriter ToolsMenu›MailMergeWizard (L1)
- Bố cục: runtime (gen-vi-100): 1 gap(s) < 4 px (min 3 px)

### 83. Đi tới trang / Go to Page (`go-to-page`, đợt D, 5.00)

- Lệnh: `.uno:GotoPage`
- `.ui` sở hữu: `svx/uiconfig/ui/gotopagedialog.ui`
- `.cxx` điều khiển: `svx/source/dialog/gotodlg.cxx`
- Menu: swriter EditMenu›GotoPage (L1); sdraw PageMenu›GotoPage (L2)
- Phím tắt: F5_SHIFT_MOD1; G_MOD1
- Phản hồi: plans/reports/dialogs-msoffice-survey-261104.md: .uno:GotoPage

### 84. Macro BASIC / Basic Macros (`macros`, đợt D, 5.00)

- Lệnh: `.uno:MacroDialog`
- `.ui` sở hữu: `basctl/uiconfig/basicide/ui/basicmacrodialog.ui`
- `.cxx` điều khiển: —
- Ribbon: swriter:MacroDialog×1; scalc:MacroDialog×1; simpress:MacroDialog×1; sdraw:MacroDialog×1
- Phím tắt: F11_MOD2; F8_MOD2
- Bố cục: runtime (gen-vi-100+gtk3-vi-100): 6 row gap(s) < 6 px; static: 3 (row-gap) in 1 .ui

### 85. Kiểu dáng mới từ lựa chọn / New Style from Selection (`new-style`, đợt D, 5.00)

- Lệnh: `.uno:StyleNewByExample`
- `.ui` sở hữu: `sfx2/uiconfig/ui/newstyle.ui`
- `.cxx` điều khiển: `sfx2/source/dialog/newstyle.cxx`
- Menu: swriter FormatStylesMenu›StyleNewByExample (L1); scalc FormatStylesMenu›StyleNewByExample (L1); simpress FormatMenu›StyleNewByExample (L2); sdraw FormatMenu›StyleNewByExample (L2)
- Phím tắt: F11_SHIFT

### 86. Tự động sửa chữa / AutoCorrect Options (`autocorrect`, đợt D, 4.88)

- Lệnh: `.uno:AutoCorrectDlg`
- `.ui` sở hữu: `cui/uiconfig/ui/autocorrectdialog.ui`, `cui/uiconfig/ui/acorreplacepage.ui`, `cui/uiconfig/ui/acorexceptpage.ui`, `cui/uiconfig/ui/applyautofmtpage.ui`, `cui/uiconfig/ui/applylocalizedpage.ui`, `cui/uiconfig/ui/wordcompletionpage.ui`, `cui/uiconfig/ui/smarttagoptionspage.ui`
- `.cxx` điều khiển: `cui/source/tabpages/autocdlg.cxx`
- Ribbon: swriter:AutoCorrectDlg×1
- Menu: swriter ToolsMenu›AutoCorrectDlg (L2); scalc ToolsMenu›AutoCorrectDlg (L1); simpress ToolsMenu›AutoCorrectDlg (L1); sdraw ToolsMenu›AutoCorrectDlg (L1)
- Bố cục: static: 1 (min-gap) in 1 .ui

### 87. Khung / Frame (`frame`, đợt A, 4.83)

- Lệnh: `.uno:InsertFrame`; cùng hộp thoại: `.uno:FrameDialog`
- `.ui` sở hữu: `sw/uiconfig/swriter/ui/framedialog.ui`
- `.ui` dùng chung (đợt khác sở hữu): `sw/uiconfig/swriter/ui/frmtypepage.ui`, `sw/uiconfig/swriter/ui/frmaddpage.ui`, `sw/uiconfig/swriter/ui/wrappage.ui`, `sw/uiconfig/swriter/ui/columnpage.ui`, `cui/uiconfig/ui/borderpage.ui`, `cui/uiconfig/ui/areatabpage.ui`, `cui/uiconfig/ui/transparencytabpage.ui`
- `.cxx` điều khiển: —
- Ribbon: swriter:FrameDialog×1
- Menu: swriter InsertMenu›InsertFrame (L2); swriter FormatMenu›FrameDialog (L2); swriter context: frame, oleobject
- Bố cục: runtime (gen-vi-100+gtk3-vi-100): 13 gap(s) < 4 px (min 3 px)

### 88. Thu phóng và Dàn trang / Zoom and View Layout (`zoom`, đợt D, 4.79)

- Lệnh: `.uno:Zoom`
- `.ui` sở hữu: `cui/uiconfig/ui/zoomdialog.ui`
- `.cxx` điều khiển: `cui/source/dialogs/zoom.cxx`
- Ribbon: swriter:Zoom×1; scalc:Zoom×1; simpress:Zoom×1
- Menu: swriter ViewMenu›Zoom (L2); swriter context: preview; scalc ViewMenu›Zoom (L2); simpress ViewMenu›Zoom (L2); sdraw ViewMenu›Zoom (L2)

### 89. Dòng chữ ký / Signature Line (`signature-line`, đợt D, 4.75)

- Lệnh: `.uno:InsertSignatureLine`
- `.ui` sở hữu: `cui/uiconfig/ui/signatureline.ui`, `cui/uiconfig/ui/signsignatureline.ui`
- `.cxx` điều khiển: `cui/source/dialogs/SignSignatureLineDialog.cxx`, `cui/source/dialogs/SignatureLineDialog.cxx`
- Ribbon: swriter:InsertSignatureLine×1; scalc:InsertSignatureLine×1
- Menu: swriter InsertMenu›InsertSignatureLine (L1); scalc InsertMenu›InsertSignatureLine (L1); sdraw InsertMenu›InsertSignatureLine (L1)

### 90. Quản lý thay đổi / Manage Track Changes (`track-changes`, đợt D, 4.71)

- Lệnh: `.uno:AcceptTrackedChanges`
- `.ui` sở hữu: `svx/uiconfig/ui/acceptrejectchangesdialog.ui`, `svx/uiconfig/ui/redlineviewpage.ui`, `svx/uiconfig/ui/redlinefilterpage.ui`
- `.cxx` điều khiển: `sc/source/ui/miscdlgs/acredlin.cxx`, `svx/source/dialog/ctredlin.cxx`, `sw/source/ui/misc/swmodalredlineacceptdlg.cxx`, `sw/source/uibase/misc/redlndlg.cxx`
- Ribbon: swriter:AcceptTrackedChanges×1
- Menu: swriter EditMenu›AcceptTrackedChanges (L2)
- Bố cục: runtime (gen-vi-100+gtk3-vi-100): 6 gap(s) < 4 px (min 3 px); runtime (gen-vi-100): 1 clipped text ('và'); static: 3 (min-gap) in 1 .ui

### 91. Dán tên / Paste Names (`insert-name`, đợt B, 4.67)

- Lệnh: `.uno:InsertName`
- `.ui` sở hữu: `sc/uiconfig/scalc/ui/insertname.ui`
- `.cxx` điều khiển: `sc/source/ui/namedlg/namepast.cxx`
- Ribbon: scalc:InsertName×2
- Menu: scalc InsertMenu›InsertName (L1)

### 92. Chèn đối tượng OLE / Insert OLE Object (`insert-ole-object`, đợt D, 4.58)

- Lệnh: `.uno:InsertObject`
- `.ui` sở hữu: `cui/uiconfig/ui/insertoleobject.ui`
- `.cxx` điều khiển: `cui/source/dialogs/insdlg.cxx`
- Ribbon: swriter:InsertObject×1; scalc:InsertObject×2; simpress:InsertObject×2; sdraw:InsertObject×1
- Menu: swriter InsertMenu›InsertObject (L2); scalc InsertMenu›InsertObject (L2); simpress InsertMenu›InsertObject (L2); sdraw InsertMenu›InsertObject (L2)

### 93. Điền chuỗi / Fill Series (`fill-series`, đợt B, 4.50)

- Lệnh: `.uno:FillSeries`
- `.ui` sở hữu: `sc/uiconfig/scalc/ui/filldlg.ui`
- `.cxx` điều khiển: `sc/source/ui/miscdlgs/filldlg.cxx`
- Ribbon: scalc:FillSeries×1
- Menu: scalc SheetMenu›FillSeries (L2); scalc context: column_operations, row_operations

### 94. Xẻ ô / Split Cells (`split-cells`, đợt A, 4.50)

- Lệnh: `.uno:SplitCell`
- `.ui` sở hữu: `cui/uiconfig/ui/splitcellsdialog.ui`
- `.cxx` điều khiển: `cui/source/dialogs/splitcelldlg.cxx`
- Ribbon: swriter:SplitCell×1
- Menu: swriter TableMenu›SplitCell (L1); swriter context: table

### 95. Chèn trang / Insert Sheet (`insert-sheet`, đợt B, 4.50)

- Lệnh: `.uno:Insert`
- `.ui` sở hữu: `sc/uiconfig/scalc/ui/insertsheet.ui`
- `.cxx` điều khiển: `sc/source/ui/miscdlgs/instbdlg.cxx`
- Ribbon: scalc:Insert×1
- Menu: scalc SheetMenu›Insert (L1); scalc context: sheettab
- Phím tắt: F11_SHIFT

### 96. Kiểu dáng đoạn văn / Paragraph Style (`paragraph-style`, đợt A, 4.33)

- Lệnh: `.uno:EditStyle?Param:string=Standard&Family:short=2`
- `.ui` sở hữu: `sw/uiconfig/swriter/ui/templatedialog2.ui`, `sw/uiconfig/swriter/ui/templatedialog1.ui`
- `.ui` dùng chung (đợt khác sở hữu): `cui/uiconfig/ui/paraindentspacing.ui`, `cui/uiconfig/ui/paragalignpage.ui`, `cui/uiconfig/ui/textflowpage.ui`, `cui/uiconfig/ui/asiantypography.ui`, `cui/uiconfig/ui/paratabspage.ui`, `cui/uiconfig/ui/charnamepage.ui`, `cui/uiconfig/ui/effectspage.ui`, `cui/uiconfig/ui/positionpage.ui`, `cui/uiconfig/ui/twolinespage.ui`
- `.cxx` điều khiển: —
- Menu: swriter FormatStylesMenu›EditStyle (L1); swriter context: table, text
- Phím tắt: P_MOD2
- Bố cục: runtime: no dialog window

### 97. Đường đính mới / New Snap Object (`snap-point`, đợt C, 4.25)

- Lệnh: `.uno:CapturePoint`
- `.ui` sở hữu: `sd/uiconfig/sdraw/ui/dlgsnap.ui`
- `.cxx` điều khiển: `sd/source/ui/dlg/dlgsnap.cxx`
- Ribbon: simpress:CapturePoint×2; sdraw:CapturePoint×1
- Menu: simpress InsertMenu›CapturePoint (L1); simpress context: page; sdraw InsertMenu›CapturePoint (L1); sdraw context: page

### 98. Đánh dấu trang / Bookmark (`bookmark`, đợt A, 4.17)

- Lệnh: `.uno:InsertBookmark`
- `.ui` sở hữu: `sw/uiconfig/swriter/ui/insertbookmark.ui`
- `.cxx` điều khiển: `sw/source/ui/misc/bookmark.cxx`
- Ribbon: swriter:InsertBookmark×1
- Menu: swriter InsertMenu›InsertBookmark (L1)

### 99. Trình chiếu tùy chọn / Custom Slide Shows (`custom-slide-show`, đợt C, 4.17)

- Lệnh: `.uno:CustomShowDialog`
- `.ui` sở hữu: `sd/uiconfig/simpress/ui/customslideshows.ui`, `sd/uiconfig/simpress/ui/definecustomslideshow.ui`
- `.cxx` điều khiển: `sd/source/ui/dlg/custsdlg.cxx`
- Ribbon: simpress:CustomShowDialog×2
- Menu: simpress SlideShowMenu›CustomShowDialog (L1)

### 100. Chèn trang chiếu / Insert Slides/Objects (from file) (`import-slides`, đợt C, 4.17)

- Lệnh: `—`; cùng hộp thoại: `.uno:ImportSlideFromFile`
- `.ui` sở hữu: `sd/uiconfig/simpress/ui/insertslides.ui`
- `.cxx` điều khiển: `sd/source/ui/dlg/ins_paste.cxx`
- Ribbon: simpress:ImportSlideFromFile×3
- Menu: simpress SlideMenu›ImportSlideFromFile (L1)
- Bố cục: runtime: no automatic route (static only)

### 101. Gộp ô / Merge Cells (keep contents?) (`merge-cells`, đợt B, 4.17)

- Lệnh: `.uno:ToggleMergeCells`
- `.ui` sở hữu: `sc/uiconfig/scalc/ui/mergecellsdialog.ui`
- `.cxx` điều khiển: `sc/source/ui/miscdlgs/mergecellsdialog.cxx`
- Ribbon: scalc:ToggleMergeCells×1
- Menu: scalc FormatMenu›ToggleMergeCells (L2); scalc context: hstmergecells

### 102. Hình mờ / Watermark (`watermark`, đợt A, 4.17)

- Lệnh: `.uno:Watermark`
- `.ui` sở hữu: `sw/uiconfig/swriter/ui/watermarkdialog.ui`
- `.cxx` điều khiển: `sw/source/uibase/dialog/watermarkdialog.cxx`
- Ribbon: swriter:Watermark×1
- Menu: swriter FormatMenu›Watermark (L1)

### 103. Sắp xếp / Sort (Writer) (`writer-sort`, đợt A, 4.17)

- Lệnh: `.uno:SortDialog`
- `.ui` sở hữu: `sw/uiconfig/swriter/ui/sortdialog.ui`
- `.cxx` điều khiển: `sw/source/ui/misc/srtdlg.cxx`
- Ribbon: swriter:SortDialog×1
- Menu: swriter ToolsMenu›SortDialog (L1)
- Phản hồi: plans/reports/dialogs-msoffice-survey-261104.md: sortdialog

### 104. Thiết lập máy in / Printer Settings (`printer-setup`, đợt D, 4.12)

- Lệnh: `.uno:PrinterSetup`
- `.ui` sở hữu: `svtools/uiconfig/ui/printersetupdialog.ui`
- `.cxx` điều khiển: `svtools/source/dialogs/prnsetup.cxx`
- Ribbon: swriter:PrinterSetup×1; scalc:PrinterSetup×1; simpress:PrinterSetup×1
- Menu: swriter PickList›PrinterSetup (L1); scalc PickList›PrinterSetup (L1); simpress PickList›PrinterSetup (L1); sdraw PickList›PrinterSetup (L1)

### 105. Chuyển/Sao chép trang tính / Move/Copy Sheet (`move-copy-sheet`, đợt B, 4.00)

- Lệnh: `.uno:Move`
- `.ui` sở hữu: `sc/uiconfig/scalc/ui/movecopysheet.ui`
- `.cxx` điều khiển: `sc/source/ui/miscdlgs/mvtabdlg.cxx`
- Menu: scalc SheetMenu›Move (L1); scalc context: sheettab

### 106. Văn bản / Text Attributes (`text-attributes`, đợt C, 4.00)

- Lệnh: `.uno:TextAttributes`
- `.ui` sở hữu: `cui/uiconfig/ui/textdialog.ui`, `cui/uiconfig/ui/textattrtabpage.ui`, `cui/uiconfig/ui/textanimtabpage.ui`, `cui/uiconfig/ui/textcolumnstabpage.ui`
- `.cxx` điều khiển: `cui/source/tabpages/TextColumnsPage.cxx`, `cui/source/tabpages/textanim.cxx`, `cui/source/tabpages/textattr.cxx`
- Menu: simpress FormatMenu›TextAttributes (L2); simpress context: drawtext, measure, textbox; sdraw FormatMenu›TextAttributes (L1); sdraw context: drawtext, measure, textbox

### 107. Tạo album ảnh / Photo Album (`photo-album`, đợt C, 3.83)

- Lệnh: `.uno:PhotoAlbumDialog`
- `.ui` sở hữu: `sd/uiconfig/simpress/ui/photoalbum.ui`
- `.cxx` điều khiển: `sd/source/ui/dlg/PhotoAlbumDialog.cxx`
- Ribbon: simpress:PhotoAlbumDialog×2
- Menu: simpress InsertMenu›PhotoAlbumDialog (L2)

### 108. Thông tin / Hyphenation (`hyphenation`, đợt A, 3.83)

- Lệnh: `.uno:Hyphenate`
- `.ui` sở hữu: `cui/uiconfig/ui/hyphenate.ui`
- `.cxx` điều khiển: `cui/source/dialogs/hyphen.cxx`
- Ribbon: swriter:Hyphenate×1
- Menu: swriter ToolsMenu›Hyphenate (L2)
- Phản hồi: plans/reports/dialogs-msoffice-survey-261104.md: hyphenate
- Bố cục: runtime: message box instead of the dialog: Thông tin

### 109. Chèn hàng / Insert Rows/Columns (table) (`insert-rows-columns`, đợt A, 3.83)

- Lệnh: `.uno:InsertRowDialog`; cùng hộp thoại: `.uno:InsertColumnDialog`
- `.ui` sở hữu: `cui/uiconfig/ui/insertrowcolumn.ui`
- `.cxx` điều khiển: `cui/source/dialogs/insrc.cxx`
- Ribbon: swriter:InsertRowDialog×1
- Menu: swriter TableMenu›InsertRowDialog (L2); swriter context: table; swriter TableMenu›InsertColumnDialog (L2); swriter context: table

### 110. Lưu thành mẫu / Save as Template (`save-as-template`, đợt D, 3.83)

- Lệnh: `.uno:SaveAsTemplate`
- `.ui` sở hữu: `sfx2/uiconfig/ui/saveastemplatedlg.ui`
- `.cxx` điều khiển: `sfx2/source/doc/saveastemplatedlg.cxx`
- Ribbon: swriter:SaveAsTemplate×1; scalc:SaveAsTemplate×1; simpress:SaveAsTemplate×1; sdraw:SaveAsTemplate×1
- Menu: swriter PickList›SaveAsTemplate (L2); scalc PickList›SaveAsTemplate (L2); simpress PickList›SaveAsTemplate (L2); sdraw PickList›SaveAsTemplate (L2)

### 111. Các trang chiếu mẫu có sẵn / Available Master Slides (`slide-design`, đợt C, 3.83)

- Lệnh: `.uno:PresentationLayout`
- `.ui` sở hữu: `sd/uiconfig/simpress/ui/slidedesigndialog.ui`
- `.cxx` điều khiển: `sd/source/ui/dlg/sdpreslt.cxx`
- Ribbon: simpress:PresentationLayout×2
- Menu: simpress SlideMenu›PresentationLayout (L1); simpress context: page, pagepane

### 112. Tên / Name (object) (`object-name`, đợt D, 3.75)

- Lệnh: `.uno:NameGroup`
- `.ui` sở hữu: `cui/uiconfig/ui/objectnamedialog.ui`
- `.cxx` điều khiển: `svtools/source/dialogs/dlgname.cxx`
- Ribbon: simpress:NameGroup×4
- Menu: swriter FormatMenu›NameGroup (L1); swriter context: form, media; simpress FormatMenu›NameGroup (L1); simpress context: curve, draw, form, graphic, group, measure, media, multiselect, oleobject; sdraw FormatMenu›NameGroup (L1); sdraw context: curve, draw, form, graphic, group, measure, media, multiselect, oleobject

### 113. Cột / Columns (`columns`, đợt A, 3.67)

- Lệnh: `.uno:FormatColumns`
- `.ui` sở hữu: `sw/uiconfig/swriter/ui/columndialog.ui`
- `.ui` dùng chung (đợt khác sở hữu): `sw/uiconfig/swriter/ui/columnpage.ui`
- `.cxx` điều khiển: `sw/source/ui/frmdlg/column.cxx`
- Menu: swriter FormatMenu›FormatColumns (L1)
- Phản hồi: plans/reports/dialogs-msoffice-survey-261104.md: columndialog, .uno:FormatColumns

### 114. Chọn một màu / Pick a Color (`color-picker`, đợt D, 3.50)

- Lệnh: `—`
- `.ui` sở hữu: `cui/uiconfig/ui/colorpickerdialog.ui`
- `.cxx` điều khiển: `vcl/source/window/colorpicker.cxx`
- Bố cục: runtime: no automatic route (static only); static: 12 (list-gap, min-gap) in 1 .ui

### 115. Nhãn / Labels / Business Cards (`labels`, đợt A, 3.50)

- Lệnh: `.uno:InsertLabels`; cùng hộp thoại: `.uno:InsertBusinessCard`
- `.ui` sở hữu: `sw/uiconfig/swriter/ui/labeldialog.ui`, `sw/uiconfig/swriter/ui/cardmediumpage.ui`, `sw/uiconfig/swriter/ui/labelformatpage.ui`, `sw/uiconfig/swriter/ui/labeloptionspage.ui`, `sw/uiconfig/swriter/ui/privateuserpage.ui`, `sw/uiconfig/swriter/ui/businessdatapage.ui`
- `.cxx` điều khiển: `sw/source/ui/envelp/label1.cxx`, `sw/source/ui/envelp/labfmt.cxx`, `sw/source/ui/envelp/labprt.cxx`
- Ribbon: swriter:InsertLabels×1

### 116. Đổi tên Trang tính / Rename Sheet (`rename-sheet`, đợt B, 3.50)

- Lệnh: `.uno:RenameTable`
- `.ui` sở hữu: `sc/uiconfig/scalc/ui/inputstringdialog.ui`
- `.cxx` điều khiển: `sc/source/ui/miscdlgs/strindlg.cxx`
- Ribbon: scalc:RenameTable×1
- Menu: scalc SheetMenu›RenameTable (L1); scalc context: sheettab

### 117. Màu Thẻ / Tab Color (`tab-color`, đợt B, 3.50)

- Lệnh: `.uno:SetTabBgColor`
- `.ui` sở hữu: `sc/uiconfig/scalc/ui/tabcolordialog.ui`
- `.cxx` điều khiển: `sc/source/ui/miscdlgs/tabbgcolordlg.cxx`
- Ribbon: scalc:SetTabBgColor×1
- Menu: scalc SheetMenu›SetTabBgColor (L1); scalc context: sheettab

### 118. Bảng dữ liệu / Chart Data Table (`chart-data-table`, đợt B, 3.17)

- Lệnh: `—`; cùng hộp thoại: `.uno:DiagramData`
- `.ui` sở hữu: `chart2/uiconfig/ui/chartdatadialog.ui`
- `.cxx` điều khiển: `chart2/source/controller/dialogs/dlg_DataEditor.cxx`
- Ribbon: swriter:DiagramData×1; scalc:DiagramData×1; simpress:DiagramData×1; sdraw:DiagramData×1
- Menu: uiconfig ViewMenu›DiagramData (L1)
- Bố cục: runtime: no automatic route (static only)

### 119. Mẫu dữ liệu / Data Form (`data-form`, đợt B, 3.17)

- Lệnh: `.uno:DataForm`
- `.ui` sở hữu: `sc/uiconfig/scalc/ui/dataform.ui`
- `.cxx` điều khiển: `sc/source/ui/miscdlgs/datafdlg.cxx`
- Ribbon: scalc:DataForm×1
- Menu: scalc DataMenu›DataForm (L1)

### 120. Đánh số dòng / Line Numbering (`line-numbering`, đợt A, 3.17)

- Lệnh: `.uno:LineNumberingDialog`
- `.ui` sở hữu: `sw/uiconfig/swriter/ui/linenumbering.ui`
- `.cxx` điều khiển: `sw/source/ui/misc/linenum.cxx`
- Ribbon: swriter:LineNumberingDialog×1
- Menu: swriter ToolsMenu›LineNumberingDialog (L1)

### 121. Sửa phạm vi in / Edit Print Ranges (`print-ranges`, đợt B, 3.17)

- Lệnh: `.uno:EditPrintArea`
- `.ui` sở hữu: `sc/uiconfig/scalc/ui/printareasdialog.ui`
- `.cxx` điều khiển: `sc/source/ui/pagedlg/areasdlg.cxx`
- Ribbon: scalc:EditPrintArea×1
- Menu: scalc context: pagebreak, printranges

### 122. Chèn phần / Insert Section (`section`, đợt A, 3.17)

- Lệnh: `.uno:InsertSection`
- `.ui` sở hữu: `sw/uiconfig/swriter/ui/insertsectiondialog.ui`, `sw/uiconfig/swriter/ui/sectionpage.ui`, `sw/uiconfig/swriter/ui/indentpage.ui`, `sw/uiconfig/swriter/ui/footnotesendnotestabpage.ui`
- `.ui` dùng chung (đợt khác sở hữu): `sw/uiconfig/swriter/ui/columnpage.ui`, `cui/uiconfig/ui/areatabpage.ui`
- `.cxx` điều khiển: `sw/source/ui/dialog/uiregionsw.cxx`
- Menu: swriter InsertMenu›InsertSection (L1)
- Bố cục: runtime (gen-vi-100+gtk3-vi-100): 2 gap(s) < 4 px (min 3 px); static: 1 (min-gap) in 1 .ui

### 123. Chia sẻ tài liệu / Share Document (`share-document`, đợt B, 3.17)

- Lệnh: `.uno:ShareDocument`
- `.ui` sở hữu: `sc/uiconfig/scalc/ui/sharedocumentdlg.ui`
- `.cxx` điều khiển: `sc/source/ui/miscdlgs/sharedocdlg.cxx`
- Ribbon: scalc:ShareDocument×1
- Menu: scalc ToolsMenu›ShareDocument (L1)

### 124. Xẻ bảng / Split Table (`split-table`, đợt A, 3.17)

- Lệnh: `.uno:SplitTable`
- `.ui` sở hữu: `sw/uiconfig/swriter/ui/splittable.ui`
- `.cxx` điều khiển: `sw/source/ui/table/splittbl.cxx`
- Ribbon: swriter:SplitTable×1
- Menu: swriter TableMenu›SplitTable (L1)

### 125. Trang tiêu đề / Title Page (`title-page`, đợt A, 3.17)

- Lệnh: `.uno:TitlePageDialog`
- `.ui` sở hữu: `sw/uiconfig/swriter/ui/titlepage.ui`
- `.cxx` điều khiển: `sw/source/ui/misc/titlepage.cxx`
- Ribbon: swriter:TitlePageDialog×1
- Menu: swriter FormatMenu›TitlePageDialog (L1)

### 126. Định dạng Số / Number Format (`number-format`, đợt D, 3.04)

- Lệnh: `.uno:TableNumberFormatDialog`
- `.ui` sở hữu: `cui/uiconfig/ui/formatnumberdialog.ui`
- `.ui` dùng chung (đợt khác sở hữu): `cui/uiconfig/ui/numberingformatpage.ui`
- `.cxx` điều khiển: `chart2/source/controller/dialogs/dlg_NumberFormat.cxx`, `extensions/source/propctrlr/formcomponenthandler.cxx`, `sw/source/ui/chrdlg/tblnumfm.cxx`
- Ribbon: swriter:TableNumberFormatDialog×1
- Menu: swriter TableMenu›TableNumberFormatDialog (L1)

### 127. Lưu tài liệu? / Save Changes? (`save-changes`, đợt D, 3.00)

- Lệnh: `.uno:CloseDoc`
- `.ui` sở hữu: `sfx2/uiconfig/ui/querysavedialog.ui`
- `.cxx` điều khiển: `sfx2/source/doc/QuerySaveDocument.cxx`

### 128. Animation Effect Options / Animation Effect Options (`animation-effect-options`, đợt C, 3.00)

- Lệnh: `—`
- `.ui` sở hữu: `sd/uiconfig/simpress/ui/customanimationeffecttab.ui`, `sd/uiconfig/simpress/ui/customanimationtimingtab.ui`, `sd/uiconfig/simpress/ui/customanimationtexttab.ui`, `sd/uiconfig/simpress/ui/customanimationproperties.ui`
- `.cxx` điều khiển: `sd/source/ui/animations/CustomAnimationDialog.cxx`
- Phản hồi: plans/reports/dialogs-msoffice-survey-261104.md: customanimationeffecttab
- Bố cục: runtime: no automatic route (static only)

### 129. Versions / Versions (`versions`, đợt D, 3.00)

- Lệnh: `.uno:VersionDialog`
- `.ui` sở hữu: `sfx2/uiconfig/ui/versionsofdialog.ui`
- `.cxx` điều khiển: `sfx2/source/dialog/versdlg.cxx`
- Menu: swriter PickList›VersionDialog (L1); scalc PickList›VersionDialog (L1); simpress PickList›VersionDialog (L1); sdraw PickList›VersionDialog (L1)
- Bố cục: runtime: no dialog window

### 130. Chèn mục nhập chỉ mục / Insert Index Entry (`index-entry`, đợt A, 2.83)

- Lệnh: `.uno:InsertIndexesEntry`
- `.ui` sở hữu: `sw/uiconfig/swriter/ui/indexentry.ui`
- `.cxx` điều khiển: `sw/source/ui/index/swuiidxmrk.cxx`
- Ribbon: swriter:InsertIndexesEntry×1
- Menu: swriter InsertMenu›InsertIndexesEntry (L2)

### 131. Chèn chỗ ngắt / Insert Break (`insert-break`, đợt A, 2.83)

- Lệnh: `.uno:InsertBreak`
- `.ui` sở hữu: `sw/uiconfig/swriter/ui/insertbreak.ui`
- `.cxx` điều khiển: `sw/source/ui/chrdlg/break.cxx`
- Ribbon: swriter:InsertBreak×1
- Menu: swriter InsertMenu›InsertBreak (L2)

### 132. In / Print (classic dialog) (`print-dialog`, đợt D, 2.50)

- Lệnh: `—`
- `.ui` sở hữu: `vcl/uiconfig/ui/printdialog.ui`
- `.cxx` điều khiển: `vcl/source/window/printdlg.cxx`, `vcl/source/window/printdlg.cxx (HST patch)`
- Phản hồi: plans/reports/dialogs-msoffice-survey-261104.md: printdialog
- Bố cục: runtime: no automatic route (static only); static: 5 (list-gap, min-gap) in 1 .ui

### 133. Thêm Cước chú/ chú thích cuối / Insert Footnote/Endnote (`insert-footnote`, đợt A, 2.33)

- Lệnh: `.uno:InsertFootnoteDialog`
- `.ui` sở hữu: `sw/uiconfig/swriter/ui/insertfootnote.ui`
- `.cxx` điều khiển: `sw/source/ui/misc/insfnote.cxx`
- Menu: swriter InsertMenu›InsertFootnoteDialog (L2)

### 134. Chuyển đổi văn bản thành bảng / Convert Text to Table (`text-to-table`, đợt A, 2.33)

- Lệnh: `.uno:ConvertTextToTable`
- `.ui` sở hữu: `sw/uiconfig/swriter/ui/converttexttable.ui`
- `.cxx` điều khiển: `sw/source/ui/table/convert.cxx`
- Menu: swriter TableMenu›ConvertTextToTable (L2)

### 135. Nhập tệp tin / Export Text File (CSV options) (`csv-export-options`, đợt B, 2.00)

- Lệnh: `—`
- `.ui` sở hữu: `sc/uiconfig/scalc/ui/imoptdialog.ui`
- `.cxx` điều khiển: `sc/source/ui/dbgui/scuiimoptdlg.cxx`
- Bố cục: runtime: no automatic route (static only)

### 136. Khôi phục tài liệu %PRODUCTNAME / Document Recovery (`document-recovery`, đợt D, 2.00)

- Lệnh: `—`
- `.ui` sở hữu: `svx/uiconfig/ui/docrecoveryrecoverdialog.ui`, `svx/uiconfig/ui/docrecoverysavedialog.ui`
- `.cxx` điều khiển: `svx/source/dialog/docrecovery.cxx`
- Bố cục: runtime: no automatic route (static only)

### 137. Bảo vệ bằng mật khẩu / Password (open / set) (`password`, đợt D, 2.00)

- Lệnh: `—`
- `.ui` sở hữu: `uui/uiconfig/ui/password.ui`, `sfx2/uiconfig/ui/password.ui`
- `.cxx` điều khiển: `sfx2/source/dialog/passwd.cxx`, `uui/source/passworddlg.cxx`
- Bố cục: runtime: no automatic route (static only)

### 138. Customize Ribbon (HST) / Customize Ribbon (HST) (`ribbon-customize`, đợt D, 2.00)

- Lệnh: `—`
- `.ui` sở hữu: `sfx2/uiconfig/ui/hstribboncustomizedialog.ui`
- `.cxx` điều khiển: `hst/ribbon/lo/ribbon-customize-dialog.cxx (HST patch)`
- Bố cục: runtime: no automatic route (static only)

### 139. Chèn trích dẫn / Bibliography Entry (`bibliography-entry`, đợt A, 1.83)

- Lệnh: `.uno:InsertAuthoritiesEntry`
- `.ui` sở hữu: `sw/uiconfig/swriter/ui/bibliographyentry.ui`
- `.cxx` điều khiển: `sw/source/ui/index/swuiidxmrk.cxx`
- Menu: swriter InsertMenu›InsertAuthoritiesEntry (L2)
- Bố cục: runtime (gen-vi-100): 1 clipped text ('Tác giả')

### 140. Đánh số tiêu đề / Heading Numbering (`outline-numbering`, đợt A, 1.67)

- Lệnh: `.uno:ChapterNumberingDialog`
- `.ui` sở hữu: `sw/uiconfig/swriter/ui/outlinenumbering.ui`, `sw/uiconfig/swriter/ui/outlinenumberingpage.ui`, `sw/uiconfig/swriter/ui/outlinepositionpage.ui`
- `.cxx` điều khiển: `sw/source/ui/misc/num.cxx`, `sw/source/ui/misc/outline.cxx`
- Menu: swriter ToolsMenu›ChapterNumberingDialog (L1)

### 141. Chèn lớp / Insert Layer (Draw) (`insert-layer`, đợt C, 1.50)

- Lệnh: `.uno:InsertLayer`
- `.ui` sở hữu: `sd/uiconfig/sdraw/ui/insertlayer.ui`
- `.cxx` điều khiển: `sd/source/ui/dlg/layeroptionsdlg.cxx`
- Menu: sdraw InsertMenu›InsertLayer (L1); sdraw context: layertab
- Bố cục: static: 2 (list-gap) in 1 .ui

### 142. Chỉnh sửa từ điển tùy chỉnh / Edit Custom Dictionary (`edit-dictionary`, đợt D, 1.00)

- Lệnh: `—`
- `.ui` sở hữu: `cui/uiconfig/ui/editdictionarydialog.ui`
- `.cxx` điều khiển: `cui/source/options/optdict.cxx`
- Bố cục: runtime: no automatic route (static only)

### 143. Ký tự / Character/Paragraph of text in shapes (Sheets) (`sheets-text-format`, đợt B, 1.00)

- Lệnh: `—`
- `.ui` sở hữu: `sc/uiconfig/scalc/ui/chardialog.ui`, `sc/uiconfig/scalc/ui/paradialog.ui`
- `.ui` dùng chung (đợt khác sở hữu): `cui/uiconfig/ui/charnamepage.ui`, `cui/uiconfig/ui/effectspage.ui`, `cui/uiconfig/ui/positionpage.ui`, `cui/uiconfig/ui/twolinespage.ui`, `cui/uiconfig/ui/paraindentspacing.ui`, `cui/uiconfig/ui/paragalignpage.ui`, `cui/uiconfig/ui/textflowpage.ui`, `cui/uiconfig/ui/asiantypography.ui`, `cui/uiconfig/ui/paratabspage.ui`
- `.cxx` điều khiển: `sc/source/ui/miscdlgs/textdlgs.cxx`
- Bố cục: runtime: no automatic route (static only)

### 144. Dimension Lines / Dimension Lines (`dimension-line`, đợt C, 0.33)

- Lệnh: `.uno:MeasureAttributes`
- `.ui` sở hữu: `cui/uiconfig/ui/dimensionlinestabpage.ui`
- `.cxx` điều khiển: `cui/source/tabpages/measure.cxx`
- Menu: sdraw context: measure
- Bố cục: runtime: no dialog window
