# Báo cáo ribbon trình chiếu tham chiếu: nhãn từng nút (HST4, 16/11/2026)

## Kết quả chính

Đã lập bảng nhãn cho ba thẻ trình chiếu: Home, Insert và Design, ở 1920, 1485 và 1366 px. Phát hiện chính:
- Ở 1366 px, nhóm Paragraph và Drawing mất hết nhãn ở các nút phụ. Nhóm Text của Insert gộp các nút phụ thành icon-only.
- Insert ở 1366 px gộp Symbols thành một nút có nhãn.
- Design giữ nguyên cấu trúc ở ba bề rộng. Chỉ số biến thể (Variants) và số ô Themes giảm dần khi hẹp.

## Nguồn và phương pháp

- Ảnh PrintWindow ở 1920, 1485, 1366 px, đọc từng ảnh: `reference/word-reference/powerpoint/ppt-{Home,Insert,Design}-{1920,1485,1366}.png`.
- Icon size là ước lượng từ ảnh: lớn khoảng 32 px, nhỏ khoảng 16 px. UIA không cho kích thước icon.
- Nhãn "có" nghĩa là chữ hiện trên nút. "Chỉ icon" nghĩa là nút không có chữ. Tên nhóm và nút dùng tiếng Anh như trong giao diện tham chiếu.

## Quy ước

- Kiểu lớn: icon lớn, nhãn nằm dưới icon. Kiểu nhỏ: icon nhỏ, nhãn nằm cạnh icon hoặc icon đứng một mình.
- ▾: có mũi tên menu. "dưới nhãn" là mũi tên nằm dưới nhãn; "bên phải icon" là mũi tên nằm cạnh icon.
- "Không hiện" nghĩa là nút không xuất hiện trong nhóm ở bề rộng đó.

## Thẻ Home

| Nhóm | Nút | Kiểu | 1920 | 1485 | 1366 | ▾ |
|---|---|---|---|---|---|---|
| Undo | Undo | nhỏ, icon | chỉ icon | chỉ icon | chỉ icon | bên phải icon |
| Undo | Redo | nhỏ, icon | chỉ icon | chỉ icon | chỉ icon | bên phải icon |
| Clipboard | Paste | lớn | có | có | có | dưới nhãn |
| Clipboard | Cut | nhỏ | có | chỉ icon | chỉ icon | không |
| Clipboard | Copy | nhỏ | có | chỉ icon | chỉ icon | bên phải icon |
| Clipboard | Format Painter | nhỏ | có | chỉ icon | chỉ icon | không |
| Slides | New Slide | lớn | có | có | có | có, dưới nhãn |
| Slides | Layout | nhỏ | có | có | có | có |
| Slides | Reset | nhỏ | có | có | có | không |
| Slides | Section | nhỏ | có | có | có | có |
| Font | Font name, Font size (combo) | combo | không có nhãn | không có nhãn | không có nhãn | có |
| Font | Increase Font Size, Decrease Font Size, Clear All Formatting | nhỏ, icon | chỉ icon | chỉ icon | chỉ icon | không |
| Font | Bold, Italic, Underline, Shadow, Strikethrough, Character Spacing | nhỏ, icon | chỉ icon | chỉ icon | chỉ icon | Character Spacing có ▾ |
| Font | Change Case (Aa) | nhỏ, icon | chỉ icon | chỉ icon | chỉ icon | bên phải icon |
| Font | Text Highlight Color, Font Color | nhỏ, icon | chỉ icon | chỉ icon | chỉ icon | bên phải icon |
| Paragraph | Bullets, Numbering, Decrease/Increase Indent, Line Spacing | nhỏ, icon | chỉ icon | chỉ icon | chỉ icon | có ở Bullets, Numbering, Line Spacing |
| Paragraph | Align Left, Center, Right, Justify | nhỏ, icon | chỉ icon | chỉ icon | chỉ icon | không |
| Paragraph | Add or Remove Columns | nhỏ, icon | chỉ icon | không hiện | không hiện | không |
| Paragraph | Text Direction | nhỏ | có | không hiện | chỉ icon | có |
| Paragraph | Align Text | nhỏ | có | không hiện | chỉ icon | có |
| Paragraph | Convert to SmartArt | nhỏ | có | không hiện | chỉ icon | có |
| Drawing | Shapes (gallery) | gallery | không có nhãn | không có nhãn | lớn "Shapes", có nhãn | có |
| Drawing | Arrange | lớn | có | có | có | có |
| Drawing | Quick Styles | lớn | có | có | có (mờ) | có |
| Drawing | Shape Fill, Shape Outline, Shape Effects | nhỏ | có (mờ) | có | có (mờ) | có |
| Editing | Find | nhỏ | có | có | có | không |
| Editing | Replace | nhỏ | có | có | có | có |
| Editing | Select | nhỏ | có | có | có | có |

## Thẻ Insert

| Nhóm | Nút | Kiểu | 1920 | 1485 | 1366 | ▾ |
|---|---|---|---|---|---|---|
| Slides | New Slide | lớn | có | có | có | có |
| Tables | Table | lớn | có | có | có | có |
| Images | Pictures | lớn | có | có | có | có |
| Images | Screenshot | nhỏ | có | có | có | có |
| Images | Photo Album | lớn | có | có | có | có |
| Illustrations | Shapes | lớn | có | có | có | có |
| Illustrations | Icons | lớn | có | có | có | không |
| Illustrations | 3D Models | lớn | có | có | có | có |
| Illustrations | SmartArt | lớn ở 1920; nhỏ ở 1485 và 1366 | có | có | có | không |
| Illustrations | Chart | lớn ở 1920; nhỏ ở 1485 và 1366 | có | có | có | không |
| Add-ins | Get Add-ins | nhỏ | có | có | có | không |
| Add-ins | My Add-ins | nhỏ | có | có | có | có |
| Links | Zoom | lớn | có | có | có | có |
| Links | Link | nhỏ | có (mờ) | có (mờ) | có (mờ) | không |
| Links | Action | nhỏ | có (mờ) | có | có | không |
| Comments | Comment | lớn | có | có | có | không |
| Text | Text Box | lớn | có | có | có | không |
| Text | Header & Footer | lớn | có | có | có | không |
| Text | WordArt | lớn | có | có | có | có |
| Text | Date & Time | nhỏ, icon | có ở 1920 | chỉ icon | chỉ icon | không |
| Text | Slide Number | nhỏ, icon | có ở 1920 | chỉ icon | chỉ icon | không |
| Text | Object | nhỏ, icon | có ở 1920 | chỉ icon | chỉ icon | không |
| Symbols | Equation | lớn | có | có | có | có |
| Symbols | Symbol | lớn (mờ) | có | có | gộp vào "Symbols" | không |
| Media | Video | lớn | có | có | có | có |
| Media | Audio | lớn | có | có | có | có |
| Media | Screen Recording | lớn | có | có | có | không |

Ghi chú: ở 1366 px nhóm Symbols gộp thành một nút "Symbols" có ▾ và nhãn. Dữ liệu nhóm Text ở 1366 px đọc từ ảnh: Date & Time, Slide Number và Object là ba icon bên phải, không có nhãn.

## Thẻ Design

| Nhóm | Nút | Kiểu | 1920 | 1485 | 1366 | ▾ |
|---|---|---|---|---|---|---|
| Themes | Gallery chủ đề | gallery | 10 ô, không nhãn | 9 ô, không nhãn | 7 ô, không nhãn | có nút cuộn và mở rộng |
| Variants | Gallery biến thể | gallery | 4 ô, không nhãn | 4 ô, không nhãn | 4 ô, không nhãn | có nút cuộn |
| Customize | Slide Size | lớn | có | có | có | có |
| Customize | Format Background | lớn | có | có | có | không |

Ghi chú: ô Themes "Aa" là ảnh thu nhỏ của chủ đề, không phải nhãn nút.

## Khác biệt với HST hiện tại và hình mẫu

- Ở 1366 px, nhóm Paragraph và Drawing của tham chiếu mất nhãn ở nhiều nút. Cần đối chiếu với HST, vì HST có thể giữ nhãn ở các nút này.
- Nhóm Text của Insert: tham chiếu có ba nút icon-only ở 1485 và 1366 px. Cần kiểm tra HST làm đúng như vậy.
- Symbols ở 1366 px gộp thành một nút. Cần kiểm tra HST có gộp cùng bề rộng hay không.
- Nhóm Paragraph ở 1485 px không hiện Add or Remove Columns, Text Direction, Align Text, Convert to SmartArt. Cần đối chiếu.
- Ánh xạ sang HST Draw: thẻ Draw của tham chiếu chưa được đo trong lượt này, nên bảng này chưa đối chiếu với HST Draw.

## Hạn chế

- Icon size là ước lượng. Không có số đo pixel chính xác của icon.
- Chỉ đo ba thẻ Home, Insert, Design ở 1920, 1485, 1366 px. Không có 1100 đến 1320 px, không có 150%.
- Chưa đo thẻ Transitions, Animations, Slide Show, Review, View của trình chiếu.
- Không có số đo UIA cho ribbon trình chiếu trong báo cáo này; bảng dựa trên ảnh.

## Thẻ Transitions, Animations, Slide Show, Review, View

Nguồn: `reference/word-reference/rest/ppt-rest-{Transitions,Animations,Slide_Show,Review,View}-{1920,1485,1366}.png`, đọc từng ảnh. Mỗi dòng ghi nút có nhãn hay không ở ba bề rộng.

| Thẻ | Nhóm | Nút | 1920 | 1485 | 1366 | ▾ |
|---|---|---|---|---|---|---|
| Transitions | Preview | Preview | lớn, có nhãn | lớn, có nhãn | lớn, có nhãn | có, dưới nhãn |
| Transitions | Transition to This Slide | gallery hiệu ứng (None, Morph, Fade, Push, Wipe, Split, Reveal, Cut, Random Bars, Shape, Uncover, Cover, Flash, Fall Over, Drape, Curtains) | 16 ô, mỗi ô có nhãn | 11 ô, có nhãn (đến Uncover) | 9 ô, có nhãn (đến Shape) | cuộn |
| Transitions | Transition to This Slide | Effect Options | lớn, có nhãn (mờ) | lớn, có nhãn (mờ) | lớn, có nhãn (mờ) | có, dưới nhãn |
| Transitions | Timing | Sound (combo), Duration (ô số), Apply To All | có nhãn | có nhãn | có nhãn | Sound có ▾ |
| Transitions | Timing | Advance Slide: On Mouse Click, After | có nhãn | có nhãn | có nhãn | không |
| Animations | Preview | Preview | lớn, có nhãn | lớn, có nhãn | lớn, có nhãn | có, dưới nhãn |
| Animations | Animation | gallery hiệu ứng (None, Replay, Rewind, Appear, Fade, Fly In, Float In, Split, Wipe, Shape, Wheel, Random Bars, Grow & Turn, Zoom) | 14 ô, mỗi ô có nhãn | 8 ô, có nhãn (đến Wipe) | 6 ô, có nhãn (đến Float In) | cuộn |
| Animations | Animation | Effect Options | lớn, có nhãn (mờ) | lớn, có nhãn (mờ) | lớn, có nhãn (mờ) | có, dưới nhãn |
| Animations | Advanced Animation | Add Animation | lớn, có nhãn | lớn, có nhãn | lớn, có nhãn | có, dưới nhãn |
| Animations | Advanced Animation | Animation Pane, Trigger, Animation Painter | nhỏ, có nhãn | nhỏ, có nhãn | nhỏ, có nhãn | Trigger có ▾ |
| Animations | Timing | Start, Duration, Delay | có nhãn (mờ) | có nhãn (mờ) | có nhãn (mờ) | Start có ▾ |
| Animations | Timing | Reorder Animation: Move Earlier, Move Later | có nhãn (mờ) | có nhãn (mờ) | có nhãn (mờ) | không |
| Slide Show | Start Slide Show | From Beginning, From Current Slide | lớn, có nhãn | lớn, có nhãn | lớn, có nhãn | không |
| Slide Show | Start Slide Show | Custom Slide Show | lớn, có nhãn | lớn, có nhãn | lớn, có nhãn | có, dưới nhãn |
| Slide Show | Set Up | Set Up Slide Show, Hide Slide, Rehearse Timings | lớn, có nhãn | lớn, có nhãn | lớn, có nhãn | không |
| Slide Show | Set Up | Record | lớn, có nhãn | lớn, có nhãn | lớn, có nhãn | có, dưới nhãn |
| Slide Show | Set Up | Play Narrations, Use Timings, Show Media Controls (ô chọn) | có nhãn | có nhãn | có nhãn | không |
| Slide Show | Monitors | Monitor (combo), Use Presenter View | có nhãn | có nhãn | có nhãn | Monitor có ▾ |
| Review | Proofing | Spelling, Thesaurus | lớn/nhỏ, có nhãn | có nhãn | có nhãn | không |
| Review | Accessibility | Check Accessibility | lớn, có nhãn | lớn, có nhãn | lớn, có nhãn | có |
| Review | Insights, Language | Search, Translate, Language | lớn, có nhãn | lớn, có nhãn | lớn, có nhãn | Language có ▾ |
| Review | Comments | New Comment, Delete, Previous, Next, Show Comments | có nhãn | có nhãn | có nhãn | Delete và Show Comments có ▾ |
| Review | Compare | Compare, Accept, Reject, Previous, Next, Reviewing Pane | có nhãn | có nhãn | có nhãn | Accept và Reject có ▾ |
| Review | Compare | End Review | lớn, có nhãn | lớn, có nhãn | lớn, có nhãn | không |
| Review | Ink | Hide Ink | lớn, có nhãn | lớn, có nhãn | lớn, có nhãn | có |
| View | Presentation Views | Normal, Outline View, Slide Sorter, Notes Page, Reading View | lớn, có nhãn | lớn, có nhãn | lớn, có nhãn | không |
| View | Master Views | Slide Master, Handout Master, Notes Master | lớn, có nhãn | lớn, có nhãn | lớn, có nhãn | không |
| View | Show | Ruler, Gridlines, Guides (ô chọn), Notes | có nhãn | có nhãn | có nhãn | không |
| View | Zoom | Zoom, Fit to Window | lớn, có nhãn | lớn, có nhãn | lớn, có nhãn | không |
| View | Color/Grayscale | Color, Grayscale, Black and White | có nhãn | có nhãn | có nhãn | Color có ▾ |
| View | Window | New Window, Arrange All, Cascade, Move Split | có nhãn | có nhãn | có nhãn | không |
| View | Window | Switch Windows | lớn, có nhãn | lớn, có nhãn | lớn, có nhãn | có |
| View | Macros | Macros | lớn, có nhãn | lớn, có nhãn | lớn, có nhãn | có |

Ghi chú: mọi nút ở năm thẻ đều có nhãn ở cả ba bề rộng. Thứ tự co lại chỉ làm gallery hiệu ứng (Transitions, Animations) bớt ô hiển thị, không gộp nút nào. Kiểu nút (lớn hay nhỏ) gần như không đổi giữa ba bề rộng; chỉ thẻ Animations ở 1366 bỏ bớt các nút phụ trong gallery.

## Quét hẹp 1320 → 1100 px: Home và Insert

Nguồn: `reference/word-reference/narrow/ppt-narrow-{Home,Insert}-{1320…1100}.png` (cách 40 px, thêm 1100), đọc từng ảnh. Thứ tự thu gọn:

| Thẻ | Bề rộng | Thay đổi so với bề rộng liền trên |
|---|---|---|
| Home | 1320 | Clipboard: Cut, Copy, Format Painter chỉ icon. Drawing: Shape Fill, Shape Outline, Shape Effects có nhãn; Quick Styles có nhãn. Editing: Find, Replace, Select có nhãn. |
| Home | 1280 | Drawing: Shape Fill, Shape Outline, Shape Effects chỉ icon. Editing vẫn có nhãn. |
| Home | 1240 | Quick Styles chỉ icon. |
| Home | 1200 | Slides: Layout, Reset, Section chỉ icon; New Slide có nhãn. Drawing: Shapes ▾, Arrange ▾, Quick Styles có nhãn. Editing vẫn có nhãn Find, Replace, Select. |
| Home | 1160 | Editing gộp thành một nút "Editing ▾" có nhãn. Paragraph chỉ icon. |
| Home | 1120 và 1100 | Giữ nguyên như 1160; Drawing vẫn có nhãn Shapes, Arrange, Quick Styles. |
| Insert | 1320 | Media chỉ có Video, Audio, Screen Recording có nhãn. Date & Time, Slide Number, Object chỉ icon. |
| Insert | 1280 | Media: Video, Audio, Screen Recording có nhãn, bố cục xếp ngang. |
| Insert | 1240 | Media gộp thành "Media ▾" có nhãn. |
| Insert | 1200 | Giữ như 1240. |
| Insert | 1160 | Links có nhãn Zoom, Link, Action. Text: Text Box, Header & Footer, WordArt có nhãn; ba nút phụ chỉ icon. |
| Insert | 1120 và 1100 | Links gộp thành "Links ▾" có nhãn. Comment có nhãn; Symbols gộp thành "Symbols ▾" có nhãn; Media giữ "Media ▾". |

## Unresolved questions

- Có cần đo tiếp các thẻ Transitions, Animations, Slide Show, Review và View cho trình chiếu không?
- Thẻ Draw của trình chiếu có cần đối chiếu với HST Draw trong cùng đợt không?
