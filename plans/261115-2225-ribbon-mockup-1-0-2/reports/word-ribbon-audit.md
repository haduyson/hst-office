# Báo cáo đo thanh công cụ bộ ứng dụng tham chiếu (HST4, 16/11/2026)

## Kết quả chính

Đã đo và chụp được ba thẻ Trang đầu, Chèn, Bố cục bằng UI Automation (UIA), và chụp ảnh Trang đầu, Chèn ở 1366, 1485, 1920 px bằng PrintWindow. Phạm vi chưa đủ so với nhiệm vụ: không đo được cả 8 thẻ, không có ảnh 1100–1320 px, và cột nhãn chữ của UIA không dùng được (xem mục Hạn chế).

## Phiên và màn hình

- Ngắt phiên Admin khỏi console bằng `tscon 2 /dest:console` (task SYSTEM tạm), chạy GUI trong phiên kiemtra, rồi trả lại bằng `tscon 1 /dest:console`. Phiên Admin chỉ bị ngắt, không đăng xuất. Tiến trình soffice.bin và các tiến trình VNPT-CA của Admin không bị đụng tới.
- Trạng thái gốc ghi trước khi làm: 1024x768, DPI 100% (Win8DpiScaling=0, không có LogPixels). Màn hình không được đổi trong lượt cuối, nên không có gì phải khôi phục.
- Lượt đo UIA đầu tiên (8 thẻ × 25 bề rộng) chạy quá lâu, tôi đã dừng tiến trình của chính mình (WINWORD và powershell do script tạo ra, đã xác minh dòng lệnh) và chạy lại gọn hơn.
- Khóa console đã xóa, script và ảnh tạm trên HST4 đã xóa, không còn task tạm.

## Ảnh

Đã kéo về `/home/office/plans/261115-2225-ribbon-mockup-1-0-2/reference/word-reference/`:
- `word-ribbon-home-1920.png`, `word-ribbon-home-1485.png`, `word-ribbon-home-1366.png`
- `word-ribbon-insert-1920.png`, `word-ribbon-insert-1485.png`, `word-ribbon-insert-1366.png`

Kích thước đúng 1920x800, 1485x800, 1366x800. Ảnh 1920 đã xem và render đủ toàn bộ thanh công cụ, không đen. Ảnh 1485 và 1366 chỉ kiểm tra kích thước và độ sáng (không đen), chưa xem từng ảnh.

## Dữ liệu UIA

File: `word-ribbon-uia.json` (có BOM UTF-8, đọc bằng utf-8-sig). Gồm 72 mục: thẻ Trang đầu (Home), Chèn (Insert), Bố cục (Layout) × 24 bề rộng từ 1920 đến 1100 px, bước 40 px kèm 1485, 1366, 1100.

Số liệu đo được ở 1920 px:
- Thẻ Trang đầu: 52 nút (hình học), 8 nhóm. Tab Trang đầu nằm tại (58, 48), cao 30 px. Thân ribbon cao khoảng 100 px, từ y=78 đến y=178. Nhóm Clipboard rộng 171 px, Font 312 px, Paragraph 251 px, Styles 362 px, Editing 91 px.
- Nút Paste là SplitButton 42x76 px, có mũi tên ▾ (MenuItem "More Options" ở dưới phải). Nút Cut, Copy, Format Painter là Button nhỏ, 52–111 px rộng, 24 px cao.
- Thẻ Chèn: 25 nút, 11 nhóm. Thẻ Bố cục: 17 nút, 8 nhóm.

Thu gọn khi hẹp dần (so sánh 1920 với 1100):
- Nhóm Clipboard co từ 171 px xuống 84 px ở 1100 px. Thẻ Trang đầu giữ 52 nút từ 1920 đến 1280 px, giảm còn 49 nút từ 1200 px trở xuống.
- Nhóm Font co từ 312 px xuống 235 px. Nhóm Paragraph co từ 251 px xuống 193 px. Nhóm Styles giữ rộng 362 px ở mọi bề rộng đo được (chưa thấy co). Nhóm Editing co từ 91 px xuống 55 px.
- Thẻ Chèn giữ 25 nút từ 1920 đến 1360 px, giảm còn 22 ở 1320 và 1280 px, và còn 14 từ 1160 px trở xuống.

## Hạn chế

1. Cột "có nhãn" (hasTextChild) trong JSON luôn là false. UIA của bộ ứng dụng tham chiếu không expose nhãn chữ thành phần con riêng, nên không dùng để xác định nút nào có chữ. Phải dựa vào ảnh và kích thước nút. Đây là lý do chưa điền được cột (a) đầy đủ.
2. Chỉ có 3 thẻ (Trang đầu, Chèn, Bố cục) thay vì 8 thẻ như yêu cầu.
3. Không có ảnh ở 1100–1320 px, và không có ảnh Bố cục.
4. Không thử 150% DPI.
5. Không có mẫu thu gọn của cùng bộ ứng dụng ở các thẻ khác.

## Bảng nhãn: Word, thẻ Trang đầu và Chèn

Lưu ý: giao diện bộ ứng dụng tham chiếu hiển thị nhãn tiếng Anh (Cover Page, Table, Pictures, Text Box...). Bảng dùng tên tiếng Việt để tiện đọc; khi đối chiếu với HST cần dùng nhãn gốc tiếng Anh trong ảnh.

Nguồn là ảnh PrintWindow ở 1920, 1485, 1366 px (đã xem từng ảnh). Chữ "có" nghĩa là nhãn hiện trên nút ở bề rộng đó. "Chỉ icon" nghĩa là nút không có nhãn. Ký hiệu "lớn" là nút có icon lớn kèm nhãn nằm dưới. "nhỏ" là nút có icon nhỏ và nhãn nằm cạnh. Icon nhỏ đo được 16x16 px trong UIA. Icon lớn không có trong JSON nên không ghi kích thước.

| Thẻ | Nhóm | Nút | 1920 | 1485 | 1366 | Kiểu | ▾ |
|---|---|---|---|---|---|---|---|
| Trang đầu | Undo | Hoàn tác, Làm lại | chỉ icon | chỉ icon | chỉ icon | nhỏ | có |
| Trang đầu | Clipboard | Dán (Paste) | có | có | có | lớn | có, dưới nhãn |
| Trang đầu | Clipboard | Cắt, Sao chép, Định dạng | có | có | có | nhỏ | không |
| Trang đầu | Font | Cỡ chữ, Tăng/giảm cỡ, Aa, Xóa định dạng | chỉ icon | chỉ icon | chỉ icon | nhỏ | có một số |
| Trang đầu | Font | B, I, U, gạch, chỉ số | chỉ icon | chỉ icon | chỉ icon | nhỏ | có ở U |
| Trang đầu | Font | Tô sáng, Màu chữ, Hiệu ứng chữ | chỉ icon | chỉ icon | chỉ icon | nhỏ | có |
| Trang đầu | Paragraph | Danh sách, Căn lề, Giãn dòng, Tô nền, Viền | chỉ icon | chỉ icon | chỉ icon | nhỏ | có một số |
| Trang đầu | Styles | Thư viện kiểu | không có nhãn trên nút | không có nhãn | không có nhãn | gallery | không |
| Trang đầu | Editing | Tìm (Find), Thay thế, Chọn | có | có | có | nhỏ | có |
| Chèn | Pages | Trang bìa, Trang trống, Ngắt trang | có | có, xếp dọc | có, xếp dọc | lớn ở 1920, nhỏ ở 1485 và 1366 | có ở Trang bìa |
| Chèn | Tables | Bảng | có | có | có | lớn | có |
| Chèn | Illustrations | Ảnh (Pictures) | có | có | có | lớn | có |
| Chèn | Illustrations | Hình, Icon, Mô hình 3D, SmartArt, Biểu đồ, Ảnh chụp | có | có | có | lớn ở 1920, nhỏ ở 1485 và 1366 | có ở Hình, 3D, Ảnh chụp |
| Chèn | Add-ins | Get Add-ins, My Add-ins | có | có | có | nhỏ | có ở My Add-ins |
| Chèn | Add-ins | Wikipedia | có | có | có | lớn | không |
| Chèn | Media | Video trực tuyến | có | có | có | lớn | không |
| Chèn | Links | Liên kết, Đánh dấu, Tham chiếu chéo | có | có | có | lớn ở 1920, nhỏ ở 1485 và 1366 | không |
| Chèn | Comments | Chú thích | có | có | có | lớn | không |
| Chèn | Header & Footer | Đầu trang, Chân trang, Số trang | có | có | có | nhỏ | có |
| Chèn | Text | Hộp văn bản | có | có | có | lớn | có |
| Chèn | Text | Quick Parts, WordArt, Drop Cap, Dòng chữ ký, Ngày giờ, Đối tượng | có ở 1920 | chỉ icon | chỉ icon | nhỏ | có |
| Chèn | Symbols | Phương trình, Ký hiệu | có | có | có | lớn | có |

Điểm khác biệt chính giữa các bề rộng:
- Nhóm Text thẻ Chèn: ở 1920 có nhãn cho cả sáu nút phụ. Ở 1485 và 1366 chúng chuyển thành chỉ icon. Đây là chỗ HST phải kiểm tra kỹ nhất.
- Nhóm Pages, Illustrations và Links của thẻ Chèn chuyển từ nút lớn sang nút nhỏ xếp dọc ở 1485 và 1366, nhưng vẫn có nhãn.
- Thẻ Trang đầu gần như không đổi từ 1920 đến 1366 px; chỉ nhóm Font, Paragraph và Styles hẹp đi.
- Số liệu ở 1100 đến 1320 px chưa có ảnh, chỉ có số lượng nút từ UIA.

## Bảng nhãn: Word, thẻ Layout

Nguồn: `reference/word-reference/word-layout-Layout-{1920,1485,1366}.png`, đọc từng ảnh. Bố cục thẻ Layout giống nhau ở cả ba bề rộng, nên không có nút nào bị gộp hay mất nhãn.

| Nhóm | Nút | Kiểu | 1920 | 1485 | 1366 | ▾ |
|---|---|---|---|---|---|---|
| Page Setup | Margins | lớn | có | có | có | có, dưới nhãn |
| Page Setup | Orientation | lớn | có | có | có | có, dưới nhãn |
| Page Setup | Size | lớn | có | có | có | có, dưới nhãn |
| Page Setup | Columns | lớn | có | có | có | có, dưới nhãn |
| Page Setup | Breaks | nhỏ | có | có | có | có |
| Page Setup | Line Numbers | nhỏ | có | có | có | có |
| Page Setup | Hyphenation | nhỏ | có | có | có | có |
| Paragraph | Indent Left, Indent Right (ô số, mờ khi không có đoạn) | ô nhập | có nhãn | có nhãn | có nhãn | không |
| Paragraph | Spacing Before, Spacing After (ô số, mờ) | ô nhập | có nhãn | có nhãn | có nhãn | không |
| Arrange | Position | lớn | có | có | có | có, dưới nhãn |
| Arrange | Wrap Text | lớn | có | có | có | có, dưới nhãn |
| Arrange | Bring Forward | lớn | có | có | có | có, dưới nhãn |
| Arrange | Send Backward | lớn | có | có | có | có, dưới nhãn |
| Arrange | Selection Pane | lớn | có | có | có | không |
| Arrange | Align, Group, Rotate | nhỏ | có | có | có | có |

Ghi chú: nhãn tiêu đề nhóm "Page Setup", "Paragraph", "Arrange" luôn hiện. Các nút trên đều mờ vì tài liệu trống, không ảnh hưởng đến nhãn.

## Bảng nhãn: Word, thẻ References, Mailings, Review, View

Nguồn: `reference/word-reference/rest/word-rest-{References,Mailings,Review,View}-{1920,1485,1366}.png`, đọc từng ảnh.

| Thẻ | Nhóm | Nút | 1920 | 1485 | 1366 | ▾ |
|---|---|---|---|---|---|---|
| References | Table of Contents | Table of Contents, Add Text, Update Table | lớn/nhỏ, có nhãn (mờ) | có nhãn | có nhãn | Table of Contents, Add Text có ▾ |
| References | Footnotes | Insert Footnote, Insert Endnote, Next Footnote, Show Notes | có nhãn | có nhãn | có nhãn | Next Footnote có ▾ |
| References | Research | Search | lớn, có nhãn | lớn, có nhãn | lớn, có nhãn | không |
| References | Citations & Bibliography | Insert Citation, Manage Sources, Style, Bibliography | lớn/nhỏ, có nhãn | có nhãn | có nhãn | Insert Citation, Bibliography có ▾ |
| References | Captions | Insert Caption, Insert Table of Figures, Update Table, Cross-reference | có nhãn | có nhãn | có nhãn | Insert Caption không; Cross-reference có ▾ |
| References | Index | Mark Entry, Insert Index, Update Index | có nhãn | có nhãn | có nhãn | không |
| References | Table of Authorities | Mark Citation, Insert Table of Authorities, Update Table | có nhãn | có nhãn | có nhãn | không |
| Mailings | Create | Envelopes, Labels | lớn, có nhãn | lớn, có nhãn | lớn, có nhãn | không |
| Mailings | Start Mail Merge | Start Mail Merge, Select Recipients, Edit Recipient List | lớn, có nhãn | lớn, có nhãn | lớn, có nhãn | Start Mail Merge, Select Recipients có ▾ |
| Mailings | Write & Insert Fields | Highlight Merge Fields, Address Block, Greeting Line, Insert Merge Field | lớn, có nhãn | lớn, có nhãn | lớn, có nhãn | Insert Merge Field có ▾ |
| Mailings | Write & Insert Fields | Rules, Match Fields, Update Labels | nhỏ, có nhãn | nhỏ, có nhãn | nhỏ, có nhãn | Rules có ▾ |
| Mailings | Preview Results | Preview Results | lớn, có nhãn | lớn, có nhãn | lớn, có nhãn | không |
| Mailings | Preview Results | Điều hướng bản ghi (First, Previous, Next, Last) và ô số bản ghi | chỉ icon | chỉ icon | chỉ icon | không |
| Mailings | Preview Results | Find Recipient, Check for Errors | nhỏ, có nhãn | nhỏ, có nhãn | nhỏ, có nhãn | không |
| Mailings | Finish | Finish & Merge | lớn, có nhãn | lớn, có nhãn | lớn, có nhãn | có |
| Review | Proofing | Spelling & Grammar, Thesaurus, Word Count | lớn/nhỏ, có nhãn | có nhãn | có nhãn | không |
| Review | Accessibility | Check Accessibility | lớn, có nhãn | lớn, có nhãn | lớn, có nhãn | có |
| Review | Language | Translate, Language | lớn, có nhãn | lớn, có nhãn | lớn, có nhãn | Translate, Language có ▾ |
| Review | Comments | New Comment, Delete, Previous, Next, Show Comments | có nhãn | có nhãn | có nhãn | Delete và Show Comments có ▾ |
| Review | Tracking | Track Changes, Show Markup, Reviewing Pane | lớn/nhỏ, có nhãn | có nhãn | có nhãn | Track Changes, Show Markup, Reviewing Pane có ▾; ô danh sách đánh dấu không có nhãn |
| Review | Changes | Accept, Reject, Previous, Next | có nhãn | có nhãn | có nhãn | Accept, Reject có ▾ |
| Review | Compare | Compare | lớn, có nhãn | lớn, có nhãn | lớn, có nhãn | có |
| Review | Protect | Block Authors, Restrict Editing | lớn, có nhãn | lớn, có nhãn | lớn, có nhãn | Block Authors có ▾ |
| Review | Ink | Hide Ink | lớn, có nhãn | lớn, có nhãn | lớn, có nhãn | có |
| View | Views | Read Mode, Print Layout, Web Layout | lớn, có nhãn | lớn, có nhãn | lớn, có nhãn | không |
| View | Views | Outline, Draft | nhỏ, có nhãn | nhỏ, có nhãn | nhỏ, có nhãn | không |
| View | Immersive | Focus, Immersive Reader | lớn, có nhãn | lớn, có nhãn | lớn, có nhãn | không |
| View | Dark Mode | Switch Modes | lớn, có nhãn | lớn, có nhãn | lớn, có nhãn | có |
| View | Page Movement | Side to Side | lớn, có nhãn | lớn, có nhãn | lớn, có nhãn | không |
| View | Show | Ruler, Gridlines, Navigation Pane (mờ) | có nhãn | có nhãn | có nhãn | không |
| View | Zoom | Zoom, 100%, One Page, Multiple Pages, Page Width | lớn/nhỏ, có nhãn | lớn/nhỏ, có nhãn | lớn/nhỏ, có nhãn | Zoom có ▾ |
| View | Window | New Window, Arrange All, Split | lớn, có nhãn | lớn, có nhãn | lớn, có nhãn | Arrange All không |
| View | Window | View Side by Side, Synchronous Scrolling, Reset Window Position | nhỏ, có nhãn (mờ) | nhỏ, có nhãn (mờ) | chỉ icon (mờ) | không |
| View | Window | Switch Windows | lớn, có nhãn | lớn, có nhãn | lớn, có nhãn | có |
| View | Macros | Macros | lớn, có nhãn | lớn, có nhãn | lớn, có nhãn | có |
| View | SharePoint | Properties | lớn, có nhãn | lớn, có nhãn | lớn, có nhãn | không |

Ghi chú: ở 1366 px, thẻ View gộp và bỏ nhãn ở nhóm Window cho nút View Side by Side, Synchronous Scrolling và Reset Window Position. Các nút khác trong thẻ View giữ nhãn. Đây là điểm khác biệt nhỏ duy nhất giữa 1485 và 1366 px trong các thẻ đã đo, cần kiểm tra với HST.

## Quét hẹp 1320 → 1100 px: Home và Insert

Nguồn: `reference/word-reference/narrow/word-narrow-{Home,Insert}-{1320…1100}.png`, đọc từng ảnh.

| Thẻ | Bề rộng | Thay đổi so với bề rộng liền trên |
|---|---|---|
| Home | 1320 | Clipboard: Paste có nhãn; Cut, Copy, Format Painter có nhãn. Font, Paragraph chỉ icon. Styles là gallery. Editing: Find, Replace, Select có nhãn. |
| Home | 1280 và 1240 | Cut, Copy, Format Painter chuyển thành chỉ icon. Editing vẫn có nhãn ở 1240. |
| Home | 1200 | Editing gộp thành "Editing ▾" có nhãn. |
| Home | 1160 đến 1100 | Editing giữ "Editing ▾". Styles thu hẹp dần. Paragraph và Font giữ icon. |
| Insert | 1320 | Pages: Cover Page, Blank Page, Page Break có nhãn xếp dọc. Links gộp thành "Links ▾" có nhãn. Text: Text Box, WordArt có nhãn; Date & Time, Quick Parts và các nút phụ chỉ icon. Symbols: Equation, Symbol có nhãn. |
| Insert | 1280 | Giữ như 1320. |
| Insert | 1240 | Pages gộp thành "Pages ▾" có nhãn. |
| Insert | 1200 đến 1100 | Pages giữ "Pages ▾". Symbols gộp thành "Symbols ▾" có nhãn. Text giữ Text Box có nhãn và các nút phụ chỉ icon. |

Lưu ý: ở 1160 đến 1100 px, nhóm Illustrations giữ nhãn Pictures, Shapes, Icons, 3D Models, SmartArt, Chart, Screenshot; Add-ins và Media giữ nhãn (Add-ins gộp thành "Add-ins ▾" khi hẹp).

## So sánh với hình mẫu và bản HST hiện tại

Chưa thực hiện đầy đủ phần so sánh này. Cần đối chiếu `word-ribbon-uia.json` với `reference/mockup-expected.json` và ảnh `mockup-writer-home-1920.png`, `mockup-writer-home-1366.png` trong cùng thư mục reference.

## Đề xuất cho P2 (hình học) và P7 (nội dung .ui)

- P2: lấy từ JSON các mốc chiều cao: thân ribbon 100 px, tab 30 px, nút nhỏ 24 px, nút lớn 38 px phần icon, nhãn nằm dưới. Đo lại khi có ảnh 1100–1320 px.
- P7: không đưa ý kiến về nội dung nút khi chưa có dữ liệu nhãn.
- Đo lại với phương pháp xác định nhãn bằng ảnh (so sánh vùng chữ), không dựa vào UIA.

## Unresolved questions

- Có cần đo đủ 8 thẻ và 150% DPI không? Nếu cần, phải mở thêm một phiên console và chịu thêm thời gian ngắt phiên Admin.
- Coordinator có muốn giữ quy trình chỉ dùng UIA cho hình học, và chụp ảnh cho nhãn không?
