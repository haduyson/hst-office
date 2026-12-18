# Ribbon HST Office so với Microsoft Office 2021: so sánh song song và danh sách khoảng cách cho 1.0.3

Ngày 14/11/2026 (Asia/Saigon). Nghiên cứu chỉ đọc, không sửa mã sản phẩm.

## 1. Kết luận chính

1. **Cách co giãn khác nhau về bản chất.** Ở 1366 px, Word không thu nhóm nào: nó thu nhỏ thư viện (Styles 902 → 578 → 470 px) và chuyển nút lớn thành cột 3 hàng nút nhỏ **vẫn có chữ**. HST bỏ chữ trước (Writer "Chèn", "Xem lại"; Sheets "Dữ liệu" còn toàn biểu tượng) và thu nhóm thành nút "Tên ▾" sớm hơn: Sheets "Trang đầu" thu 3 nhóm, trong khi Excel không thu nhóm nào. Đây là khoảng cách lớn nhất về độ quen thuộc.
2. **HST có ít chỗ ngang hơn khoảng 12–18 %** vì banner (quyết định của chủ dự án, giữ nguyên). Ở 1366 px, nhóm của HST có khoảng 1075 px, Office có 1306 px. Ở 1920 px là khoảng 1630 so với 1860 px. Vì vậy HST phải xếp gọn hơn Office: lưới 3 hàng, nhãn nút lớn 2 dòng, ô chọn phông hẹp hơn, khoảng đệm nhỏ hơn. Không cần bớt banner.
3. **Chiều cao.** Office dùng 178 px cho tiêu đề, thẻ và ribbon (48 + 30 + 100), còn 78 px khi thu gọn. HST trên Windows dùng 35 px cho hàng thẻ, 117 px cho thân ribbon (Slides 124 px) và 39 px cho thanh thẻ tài liệu, cộng thanh tiêu đề của hệ điều hành. Tổng khoảng 220 px, nhiều hơn Office khoảng 40–45 px. Màn 1366×768 thì phần này đáng kể.
4. **Đã ngang Office:** danh sách và thứ tự thẻ (trừ Draw và Record, theo quyết định của chủ dự án), thứ tự nhóm của hầu hết các thẻ, thẻ ngữ cảnh (tên tô màu, nằm cuối hàng), nút mở hộp thoại ở góc nhóm, KeyTips dùng chữ của Office. **HST hơn Office ở:** hàng thẻ gộp với thanh truy cập nhanh và ô tìm, ô tìm tính năng gõ không dấu, nút "Tệp tin" nổi bật, thẻ tài liệu, nhóm "Tiện ích Việt" và các mẫu văn bản Việt trong Trang Tập tin.
5. **Ưu tiên cho 1.0.3** (top 15 ở mục 6): đổi thứ tự bước co giãn sang kiểu "giữ chữ" (lưới 3 hàng, nhãn 2 dòng), thu gọn ribbon bằng Ctrl+F1 mà vẫn giữ banner, co giãn mượt theo bậc có trễ (hysteresis), cố định chiều cao thân ribbon, và thư viện Kiểu không bị thu sớm.

## 2. Cách làm và giới hạn

- **Office:** HST4, Office 2021 LTSC 32-bit, giao diện tiếng Anh. Chụp trong phiên riêng (đang ngắt kết nối) của kiemtra, màn 1920×1080 ở 96 DPI. Mỗi ứng dụng mở một tài liệu trống mới qua COM, đặt cỡ cửa sổ bằng SetWindowPos (rộng × 1040), chụp bằng PrintWindow và ghi cây UIA của ribbon (toạ độ, kiểu điều khiển, KeyTip, tooltip). Excel phải chụp với cờ 0, vì cờ 2 cho ảnh ribbon cũ.
- **Đã chụp:** mọi thẻ chính của Word, Excel và PowerPoint ở 1366, 1485 và 1920 px; thẻ ngữ cảnh ảnh, bảng, biểu đồ ở 1920 px (Picture Format thêm 1366 px); Trang Tập tin; ribbon thu gọn ở 1920 và 1366 px. Tổng 134 ảnh và 131 tệp UIA JSON, mục lục ở `ribbon-vs-msoffice-shots/index.txt`.
- **HST:** dùng ảnh after-v2 có sẵn: Linux 59310cd/cf5e423, Windows HST5 4b8c211/cf5e423. Không cài HST mới.
- **Giới hạn:**
  - KeyTips và tooltip không hiện ra màn hình trong phiên đã ngắt kết nối (không có đầu vào bàn phím, chuột). Thay vào đó lấy từ UIA: `AccessKey` và `HelpText`, đủ 1272 điều khiển trong `ms-ribbon-controls-keytips-tooltips-1920.tsv`.
  - Ribbon nổi khi bấm thẻ lúc đang thu gọn là một cửa sổ popup riêng nên không chụp được. Hộp "Ribbon Display Options" cũng không mở được bằng UIA. Hai phần này mô tả theo hành vi đã biết của Office 2021.
  - Ảnh Trang Tập tin của HST chỉ có từ đợt audit 13/11, cần chụp lại trên build mới.
- **Đã dọn:** đã đóng mọi ứng dụng (có sót một EXCEL và một POWERPNT do tôi mở, đã dừng theo PID và thời điểm khởi động). Đã xoá `C:\hst-test\msribbon` và các script tạm trong `C:\hst-test\ps`. Không đụng phiên Admin, không mở tài liệu nào của chủ dự án.

## 3. Số đo Office 2021 (lấy từ UIA, 96 DPI)

| Hạng mục | Office 2021 |
|---|---|
| Thanh tiêu đề (QAT, tên tệp, ô Search, tài khoản, nút cửa sổ) | 48 px |
| Hàng thẻ | 30 px; nút File 54×30 |
| Thân ribbon ("Lower Ribbon") | 100 px; nhóm cao 96 px |
| Nút lớn | cao 76 px, rộng 40–60 px (nhãn 2 dòng, ▾ ở dòng 2) |
| Nút nhỏ | 24 px; xếp **3 hàng** (y = 83/109/135, cách nhau 2 px). Hai hàng chỉ dùng cho ô chọn (Font, Paragraph: y = 91/123) |
| Biểu tượng không chữ | 24×24; split nhỏ 39×24 (24 + mũi tên 15) |
| Nút mở hộp thoại | 16×16, góc phải hàng tên nhóm |
| Ô chọn phông / cỡ chữ | 125 px / 43 px |
| Tên nhóm | cùng một đường ở mọi thẻ và mọi ứng dụng |
| Lúc thu gọn | tổng 78 px (bớt 100 px) |
| Tỉ lệ dùng bề ngang ở 1366 px | Word 1264–1290/1306 px, Excel 1293/1306 px |

Các bậc co giãn thấy được (chi tiết trong `ms-group-scaling-*.txt`):

1. Thư viện thu nhỏ trước: Word Styles 902 → 578 → 470 px; PowerPoint Themes 1061 → 875 → 689 px; Transitions 1410 → 1000 → 918 px.
2. Nút lớn thành cột 3 hàng nút nhỏ có chữ: Word Insert ở 1485 px (Pages, Links, Header & Footer, Illustrations).
3. Nút nhỏ mất chữ: Clipboard ở 1485 px (Cut, Copy, Format Painter). Đây là bậc gần cuối.
4. Thư viện thành nút: Excel Styles ở 1485 px (492 → 198 px, còn 3 nút lớn).
5. Cả nhóm thành một nút, chỉ ở chỗ thật hẹp: Excel Insert ở 1485 px (Illustrations, Text, Symbols); PowerPoint Insert ở 1366 px (Symbols).

Ở 1366 px, số nhóm bị thu thành nút là: Word 0 ở mọi thẻ; Excel 3 (chỉ thẻ Insert); PowerPoint 1. Mỗi bậc chỉ đổi một nhóm, không có hiệu ứng động. Lưới luôn đều, không có cột so le.

## 4. So sánh theo ứng dụng

Ảnh song song: `ribbon-vs-msoffice-shots/side-by-side/cmp-<ms>-<thẻ>-vs-<hst>-w<rộng>.png`. Ở 1366 và 1920 px dùng ảnh HST trên Windows, ở 1485 px dùng ảnh Linux.

### 4.1 Danh sách và thứ tự thẻ, nhóm

| Ứng dụng | Thẻ Office | Thẻ HST | Nhận xét |
|---|---|---|---|
| Word / Writer | File, Home, Insert, Draw, Design, Layout, References, Mailings, Review, View, Help | Tệp tin, Trang đầu, Chèn, Thiết kế, Bố cục, Tham khảo, Gửi thư, Xem lại, Xem, Trợ giúp, Phần mở rộng | Cùng thứ tự; không có Draw (theo quyết định của chủ dự án). Nhóm của Home, Insert, Layout, Review cùng thứ tự với Word; Undo của Word 2021 nằm ở QAT của HST. |
| Excel / Sheets | File, Home, Insert, Draw, Page Layout, Formulas, Data, Review, View, Help | Tệp tin, Trang đầu, Chèn, Bố trí trang, Công thức, Dữ liệu, Xem lại, Xem, Trợ giúp, Phần mở rộng | Cùng thứ tự. Home: Bảng tạm, Phông chữ, Căn chỉnh, Số, Kiểu, Ô, Chỉnh sửa (giống Excel). |
| PowerPoint / Slides | File, Home, Insert, Draw, Design, Transitions, Animations, Slide Show, Record, Review, View, Help | Tệp tin, Trang đầu, Chèn, Thiết kế, Chuyển tiếp, Hoạt hình, Trình chiếu, Xem lại, Xem, Trợ giúp, Phần mở rộng | Cùng thứ tự; không có Draw và Record. Chuyển tiếp đã có Thời lượng, Tự chuyển sau, Áp dụng cho tất cả (cf5e423). |
| (không có) / Draw | So với Insert và Draw của PowerPoint | Trang đầu, Chèn, Sắp xếp, Trang, PDF, … | Thẻ Chèn của Draw gần đúng thứ tự Insert của PowerPoint (Bảng, Hình ảnh, Minh họa, Liên kết, Chú thích, Văn bản, Ký hiệu, Đa phương tiện): `cmp-powerpoint-02-insert-vs-draw-w1920.png`. Office không có ứng dụng tương ứng cho thẻ PDF. |

Thiếu lệnh trong từng nhóm đã có trong audit 13/11 (`fable52-261113-1224-ribbon-ux-audit.md`) và `data/ribbon/office-parity.json`, báo cáo này không lặp lại. Báo cáo này tập trung vào **hành vi, bố cục, kích thước và khoảng cách**.

### 4.2 Những điểm nhìn thấy trong ảnh song song

- **Word Home 1366/1485** (`cmp-word-01-home-vs-writer-w1366.png`, `-w1485.png`). Word giữ đủ 6 nhóm; thư viện Styles còn 4–5 ô một dòng. HST trên Windows ở 1366 px thu "Kiểu ▾". Ở 1485 px trên Linux, thư viện chỉ còn **1 ô** "Kiểu dáng đoạn văn mặc định" dài 3 dòng. Ô chọn phông của HST rộng khoảng 150–190 px, Word là 125 px.
- **Word Insert 1366** (`cmp-word-02-insert-vs-writer-w1366.png`). Word chuyển sang cột 3 hàng có chữ (Cover Page, Blank Page, Page Break; Header, Footer, Page Number). HST giữ nút lớn nhưng **bỏ hết chữ**: Trang, Liên kết, Đầu trang và chân trang là biểu tượng trần. Bên trái banner vẫn còn khoảng 20 px trống. Nhóm Văn bản của HST có 7 biểu tượng không chữ ngay cả ở 1920 px.
- **Word Review 1366** (`cmp-word-08-review-vs-writer-w1366.png`). Word dùng nhãn 2 dòng ("Spelling & Grammar", "Track Changes ▾", "New Comment"). HST: Soát lỗi, Chú thích, Thay đổi (8 biểu tượng), So sánh và Bảo vệ đều không chữ, nhưng "Hiện thay đổi được theo dõi" vẫn giữ nhãn một dòng dài khoảng 170 px.
- **Word Layout 1366**. HST trên Windows hiện đơn vị inch (0.00") ở Thụt lề và Giãn cách, Word hiện cm. Cần xem lại cài đặt đơn vị hoặc vùng của HST5.
- **Excel Home 1366** (`cmp-excel-01-home-vs-calc-w1366.png`). Excel giữ cả 8 nhóm (Cells thành 3 hàng có chữ: Insert, Delete, Format). HST thu Kiểu ▾, Ô ▾, Chỉnh sửa ▾. Ở 1920 px, các nút lớn của HST (Chèn, Xóa, Định dạng, Tự tính tổng) có ▾ tách rời bên phải, ở giữa chiều cao nút.
- **Excel Insert 1485** (`cmp-excel-02-insert-vs-calc-w1485.png`). Đây là thẻ duy nhất Excel cũng thu nhóm. HST: nút lớn "Bảng" **không có biểu tượng**.
- **Excel Data 1366** (`cmp-excel-06-data-vs-calc-w1366.png`). Excel vẫn giữ chữ cho From Text/CSV, Refresh All, Sort, Filter, Text to Columns, Group. HST có Công cụ dữ liệu (6 biểu tượng), Nhóm và tổng phụ, Phân tích (10 biểu tượng) đều không chữ.
- **PowerPoint Home 1366** (`cmp-powerpoint-01-home-vs-impress-w1366.png`). PowerPoint: Slides có New Slide lớn và Layout, Reset, Section có chữ; Drawing còn 271 px. HST: Trang chiếu là 2 biểu tượng không chữ; "Bản vẽ ▾" bị thu.
- **PowerPoint Design và Transitions**. Đã gần Office: thư viện chủ đề hiện 7 ô ở 1366 px; Chuyển tiếp có Thời gian. Còn lệch: ở 1920 px, thư viện Chuyển tiếp chỉ có 8 ô nhưng khung rộng khoảng 1100 px, **nửa phải để trống**. PowerPoint hiện 16 ô.
- **Slides trên Windows, build 4b8c211.** Trang đầu, Chèn và Xem lại có thân ribbon cao khoảng 250 px, nội dung căn giữa theo chiều dọc (`windows/win-impress-w1920-07-xem-lai.png`). Các thẻ chụp lại trên cf5e423 thì chiều cao đã bình thường (124 px). Cần chụp lại Trang đầu và Xem lại trên build mới để chắc lỗi đã hết.
- **Thẻ ngữ cảnh.** Cả hai bên tô màu tên thẻ và đặt ở cuối hàng. Khi chọn bằng automation, cả hai bên vẫn ở thẻ hiện tại. Khi chèn ảnh bằng giao diện, Office tự mở Picture Format; HST thì không (do thiết kế trong `hst-ribbon-contextual.patch`). HST thiếu thư viện Picture Styles và Table Styles. Trên Linux, ô số có nút −/+ kiểu GTK rộng khoảng 120 px (Slides "Định dạng ảnh"); Office dùng mũi tên lên/xuống 14 px.

### 4.3 Thành phần chung

| Thành phần | Office 2021 | HST hiện tại |
|---|---|---|
| QAT | Nằm trên thanh tiêu đề (AutoSave, Save; Undo đã chuyển xuống nhóm đầu của Home). Có menu "Customize QAT" với ô chọn, cho đặt dưới ribbon. | Nằm trong hàng thẻ: Mới, Mở ▾, Lưu ▾, Hoàn tác ▾, Làm lại ▾, In. KeyTip 1–5. Chưa thấy menu tùy biến. |
| Tích hợp thanh tiêu đề | Thanh tiêu đề tự vẽ, cao 48 px: QAT, tên tệp, Search (Alt+Q), Sign in, nút cửa sổ. | Thanh tiêu đề của hệ điều hành cộng một hàng gộp 35 px (QAT, Tệp tin, thẻ, Tìm tính năng, ≡). Hàng gộp này gọn hơn hai hàng của Office. |
| Trang Tập tin | Phủ toàn cửa sổ (ribbon ẩn). Mục: Home, New, Open, Info, Save, Save As, History, Print (xem trước ngay trong trang), Share, Export, Close, Account, Feedback, Options. Nút ← để quay lại. | Có Trang Tập tin: Trang chủ, Mới, Mở, Thông tin, Lưu, Lưu thành, In, Xuất PDF, Ký số, Đóng, Giới thiệu, Tùy chọn; Alt+F; Esc để thoát. In thì mở hộp thoại. Theo ảnh 13/11, trang chưa phủ hết cửa sổ (cần chụp lại). |
| Thu gọn / mở lại | Ctrl+F1, bấm đúp vào thẻ, nút ˅ ở góc phải dưới thân ribbon, Ribbon Display Options (toàn màn hình / chỉ thẻ / luôn hiện). Khi đang thu, bấm thẻ thì ribbon nổi đè lên tài liệu và tự đóng. | Chưa có (dự kiến cho 1.0.3). |
| KeyTips | Mọi điều khiển đều có, kể cả nút mở hộp thoại, thư viện, nhóm đã thu (Z + chữ), QAT (Z…). | Có Alt, chữ, Esc với chữ của Office. Còn lệch: Trợ giúp = Y2 (Office là Y), Sheets có chữ tự sinh Y1–Y9 (audit 13/11). |
| Tooltip | Tên in đậm, phím tắt, 1–2 câu mô tả; hiện dưới ribbon. | Một dòng "Căn đều (Ctrl+J)" nền đen, đè lên hàng tên nhóm (`ribbon-ux-audit-261113/shots/writer-tooltip-2.png`). |
| Nút mở hộp thoại | 16×16, góc phải hàng tên nhóm. | Tương đương (↘ ở góc nhóm). |
| Split button | Nút lớn có 2 vùng bấm (biểu tượng ở trên; nhãn và ▾ ở dưới). Nút nhỏ là 24 + 15 px. | Nút lớn có ▾ tách rời bên phải, ở giữa chiều cao, tốn thêm khoảng 14 px và trông như một nút khác. |
| Thư viện | Cuộn lên/xuống và nút "More" (3 nút 16 px xếp dọc); ô kiểu một dòng, cỡ cố định. | Mũi tên ◂ ▸ ▾; ô Kiểu chữ 3 dòng. |

## 5. Danh sách khoảng cách

Ký hiệu: Tác động **cao/vừa/thấp**; công sức **S** (dưới 2 ngày), **M** (3–7 ngày), **L** (trên 1 tuần). Mọi đề xuất đều giữ banner ở bên phải, cao ít nhất 75 px, rộng 260–360 px, không ẩn, không đổi kiểu. Không đề xuất chép biểu tượng, hình hay phong cách thương hiệu của Microsoft.

| # | Khoảng cách | Office làm gì | HST làm gì (ảnh) | Tác động | Công sức | Đề xuất của HST |
|---|---|---|---|---|---|---|
| G01 | Thứ tự bậc co giãn | Lớn → cột 3 hàng có chữ → bỏ chữ → thu nhóm. Bỏ chữ là bậc gần cuối. | Lớn có chữ → lớn không chữ → thu nhóm. Mất chữ ngay ở 1366 px (`cmp-word-02-insert…-w1366`, `cmp-word-08-review…-w1366`, `cmp-excel-06-data…-w1366`). | cao | M | Bậc của mỗi nhóm: **L** (biểu tượng 32 + nhãn 2 dòng) → **M** (biểu tượng 16 + nhãn bên phải, 3 hàng 24 px) → **S** (chỉ biểu tượng, 3 hàng) → **C** (nút nhóm). Chỉ những nhóm có biểu tượng định dạng phổ biến mới được về S sớm. Ghi vào `scaling-ladders.json` hoặc `scaling-priorities.json` và thêm trạng thái M cho các nhóm đang thiếu. |
| G02 | Nhãn nút lớn 2 dòng, ▾ nằm dưới nhãn | Nhãn gói 2 dòng, nút rộng 40–60 px; ▾ ở dòng 2. | Nhãn một dòng dài ("Hiện thay đổi được theo dõi" khoảng 170 px; "Bắt đầu từ trang chiếu đầu"); ▾ tách rời bên phải. | cao | M | Gói nhãn tối đa 2 dòng, rộng tối đa 72 px (nhãn tiếng Việt dài hơn tiếng Anh). Ngắt dòng ở dấu cách gần giữa; ▾ là ký tự cuối dòng 2. Áp dụng cho mọi nút lớn có menu. |
| G03 | Lưới nút nhỏ 3 hàng | 3 hàng × 24 px, cách nhau 2 px; 2 hàng chỉ dành cho ô chọn. | Nút nhỏ luôn 2 hàng (quy tắc "small items keep to the two rows"), nên cột rộng hơn và nhóm bị thu sớm hơn. | cao | M | Cho phép cột 3 hàng đều nhau (không so le) cho nút nhỏ có chữ ở trạng thái M và S; giữ 2 hàng cho ô chọn và ô số. Thân 104–117 px vẫn đủ 3 × 24 + 2 × 2 + hàng tên nhóm. **Cần chủ dự án đồng ý nới quy tắc 2 hàng.** |
| G04 | Bề ngang ít hơn vì banner nên phải xếp gọn hơn | Bề ngang 1306 px ở 1366 px; đệm nhóm khoảng 8 px; ô phông 125 px, ô cỡ 43 px. | Khoảng 1075 px; ô phông 150–190 px, ô cỡ 60–100 px (Linux); một số nhóm có khoảng trống trong. | cao | S | Đặt độ rộng ô chọn giống Office (phông 120–130 px, cỡ 44–48 px). Đệm nhóm 4–6 px, vạch ngăn 1 px. Banner giữ ở 260 px tới khoảng 1440 px rồi giãn tuyến tính tới 360 px ở 1920 px. Mục tiêu: dùng ít nhất 95 % chỗ ở bên trái banner. |
| G05 | Thư viện Kiểu (Writer) | 8 → 6 → 4 ô một dòng, không thu ở 1366 px. | Thu thành "Kiểu ▾" ở 1366 px (Windows); 1 ô 3 dòng ở 1485 px (Linux). | cao | S–M | Ô một dòng rộng khoảng 96 px, dùng tên ngắn ("Thường", "Tiêu đề 1"…). Giữ ít nhất 3 ô trước khi thu. Mũi tên ▴ ▾ và nút "Thêm" xếp dọc, rộng 16 px. |
| G06 | Chiều cao cố định và gọn | Thân luôn 100 px; tổng 178 px; tên nhóm cùng một đường. | Thân Writer/Sheets 117 px, Slides 124 px; build cũ khoảng 250 px trên Windows. Thanh thẻ tài liệu 39 px. Tổng khoảng 220 px. | cao | M | Một chiều cao thân cho mọi ứng dụng và mọi thẻ (đề xuất 104–108 px; banner 75 px vẫn vừa). Đặt cố định đường tên nhóm. Thêm kiểm tra chiều cao vào `check-ribbon-layout.py --shots`. Phương án: tự ẩn thanh thẻ tài liệu khi chỉ mở một tài liệu (cần hỏi chủ dự án). |
| G07 | Thu gọn ribbon (Ctrl+F1) | Còn 78 px; bấm thẻ thì ribbon nổi đè; ˅ ở góc ribbon; bấm đúp vào thẻ; 3 chế độ hiển thị. | Chưa có. | cao | L | **"Chế độ gọn" giữ banner:** dải cao 80 px gồm hàng thẻ 35 px ở trên và một hàng lệnh nhanh 45 px ở dưới (6–10 lệnh hay dùng nhất của thẻ đang chọn, có biểu tượng và chữ). Banner 75 px nằm bên phải, đứng ngang cả hai hàng. Bấm một thẻ thì ribbon đầy đủ nổi đè lên tài liệu, chỉ ở bên trái banner, không đẩy tài liệu xuống; Esc, bấm ra ngoài hoặc chạy lệnh thì đóng. Mở lại bằng Ctrl+F1, bấm đúp vào thẻ, mục trong ≡ hoặc nút ˄/˅ nhỏ ở mép phải dưới, ngay bên trái banner. Nhớ trạng thái cho từng ứng dụng. Alt khi đang gọn thì mở ribbon nổi kèm KeyTips. |
| G08 | Co giãn mượt khi kéo cỡ cửa sổ | Đổi theo bậc, đồng bộ, không nhấp nháy, không chuyển động. Mỗi bậc chỉ đổi một nhóm. | Theo bậc; banner đổi bề ngang theo từng thẻ (audit 13/11). | cao | M | Giữ cách đổi theo bậc nhưng thêm **trễ 12 px** để không nhảy qua lại ở ngưỡng. Tính lại tối đa một lần mỗi khung hình (16 ms). Có thể thêm hiệu ứng mờ dần 120 ms khi một nhóm đổi bậc (tắt khi bật giảm chuyển động). Bề ngang banner tính theo bề rộng cửa sổ, dùng chung cho mọi thẻ. Lưới đều, không so le. |
| G09 | Nút mở menu (split button) | Nút lớn có 2 vùng bấm; nút nhỏ 24 + 15 px; hai vùng sáng riêng khi rê chuột. | ▾ tách rời bên phải nút lớn (Bảng, Hình dạng, Trang chiếu mới, Chèn, Xóa của Sheets). | vừa | M | Vẽ nút lớn có menu theo chiều dọc: vùng trên chạy lệnh mặc định, vùng dưới (nhãn và ▾) mở menu. Dùng màu sáng và viền của HST. |
| G10 | Biểu tượng không chữ ở 1920 px | Ở 1920 px gần như mọi lệnh có chữ. Chỉ nút định dạng phổ biến (B, I, U, căn lề, danh sách) là biểu tượng trần. | Văn bản (Writer, 7 biểu tượng), Phân tích (Sheets, 10), Sắp xếp (Writer Bố cục), Bố trí bảng (hơn 10). | cao | S–M | Quy tắc: chỉ nhóm định dạng được dùng biểu tượng trần ở trạng thái L. Các lệnh khác phải có chữ từ 1485 px trở lên. Thêm kiểm tra vào `ribbon_layout_rules.py`. |
| G11 | Tooltip đầy đủ | Tên đậm, phím tắt, 1–2 câu mô tả; hiện dưới ribbon. | Một dòng nền đen, đè lên hàng tên nhóm. | vừa | M | Tooltip HST: tên đậm, phím tắt, một câu tiếng Việt; nền sáng theo theme; đặt dưới mép ribbon. Viết trước cho khoảng 40 lệnh mỗi ứng dụng. Có thể dùng TSV để biết lệnh nào cần, nhưng viết lời riêng, không chép lời của Microsoft. |
| G12 | KeyTips phủ đủ và thống nhất | 100 % điều khiển; nhóm đã thu có Z + chữ; QAT có chữ. | Đã có; còn Y2 và Y1–Y9 tự sinh. | vừa | S | Lấy `ms-ribbon-controls-keytips-tooltips-1920.tsv` làm bảng tham chiếu cho `office-parity.json`. Kiểm tra: không trùng chữ trong một thẻ, mọi nút nhóm đã thu và nút mở hộp thoại đều có chữ. |
| G13 | Trang Tập tin | Phủ toàn cửa sổ; có trang In với xem trước và cài đặt ngay trong trang. | Có, nhưng In mở hộp thoại; ảnh 13/11 cho thấy trang chưa phủ hết. | vừa | M (phủ) / L (trang In) | Trang phủ toàn bộ vùng dưới hàng thẻ nhưng **giữ banner ở góc trên phải** (cần chủ dự án xác nhận). 1.0.3: chụp lại và sửa phần phủ; trang In có xem trước để 1.1. |
| G14 | Thẻ ngữ cảnh tự mở | Chèn ảnh, bảng, biểu đồ bằng giao diện hoặc bấm đúp thì mở thẻ ngữ cảnh. | Vẫn ở thẻ hiện tại (do thiết kế). | vừa | S | Tự mở thẻ ngữ cảnh khi vừa chèn từ ribbon và khi bấm đúp vào đối tượng. Chọn thường thì giữ thẻ hiện tại như bây giờ. |
| G15 | QAT tùy biến được | Có menu ▾ với ô chọn (New, Open, Save, Print, Undo, Redo…); cho đặt dưới ribbon. | Bộ lệnh cố định (chưa thấy chỗ tùy biến). | vừa | M | Thêm ▾ cuối QAT: ô chọn các lệnh hay dùng, "Thêm lệnh khác…". Lưu riêng cho từng ứng dụng. |
| G16 | Thư viện chưa dùng hết khung | Ô giãn đầy khung (Transitions 16 ô ở 1920 px). | Chuyển tiếp ở 1920 px: 8 ô, nửa phải khung trống. | vừa | S | Khung thư viện bằng đúng số ô có thật, hoặc thêm ô (hiệu ứng có sẵn) cho tới khi đầy. |
| G17 | Ô số kiểu GTK quá rộng (Linux) | Mũi tên lên/xuống 14 px. | Nút −/+ rộng, ô khoảng 120 px (Slides Định dạng ảnh). | thấp | S | CSS hoặc theme của ribbon: ô số gọn trong notebookbar. |
| G18 | Thiếu biểu tượng, sai đơn vị | — | Sheets Chèn "Bảng" không có biểu tượng (1485 px, Linux); Writer Bố cục hiện inch trên HST5. | thấp | S | Thêm biểu tượng; kiểm tra đơn vị mặc định (cm) cho vi-VN trên Windows. |
| G19 | Tích hợp thanh tiêu đề | Thanh tiêu đề tự vẽ, 48 px. | Thanh tiêu đề của hệ điều hành cộng hàng gộp 35 px. | thấp | L | **Không làm ở 1.0.3** (rủi ro trên Windows và macOS, lợi ít). Lấy lại chiều cao bằng G06. |
| G20 | Thư viện ảnh và bảng trong thẻ ngữ cảnh | Picture Styles, Table Styles hiện ngay trên ribbon. | Không có. | vừa | L | Để 1.1: thư viện 6–8 kiểu do HST tự thiết kế. |

## 6. Top 15 cho 1.0.3 (xếp theo tác động / công sức)

1. **G01** Thứ tự bậc co giãn kiểu "giữ chữ" (cao, M)
2. **G07** Chế độ gọn bằng Ctrl+F1 giữ banner, ribbon nổi khi bấm thẻ (cao, L; đã có trong kế hoạch)
3. **G08** Co giãn theo bậc có trễ 12 px, banner dùng chung cho mọi thẻ (cao, M; đã có trong kế hoạch)
4. **G04** Xếp gọn hơn: ô chọn, khoảng đệm, mục tiêu dùng 95 % chỗ (cao, S)
5. **G02** Nhãn nút lớn 2 dòng, ▾ ở dòng 2 (cao, M)
6. **G05** Thư viện Kiểu một dòng, tối thiểu 3 ô (cao, S–M)
7. **G10** Không còn cụm biểu tượng không chữ ở 1920 và 1485 px (cao, S–M)
8. **G06** Một chiều cao thân ribbon và đường tên nhóm cố định; chụp lại Slides trên Windows (cao, M)
9. **G03** Cột 3 hàng cho nút nhỏ (cao, M; cần chủ dự án duyệt)
10. **G14** Tự mở thẻ ngữ cảnh khi chèn hoặc bấm đúp (vừa, S)
11. **G12** KeyTips phủ đủ theo bảng tham chiếu (vừa, S)
12. **G16** Thư viện Chuyển tiếp và Hoạt hình đầy khung (vừa, S)
13. **G09** Nút lớn có menu chia hai vùng (vừa, M)
14. **G11** Tooltip có tên, phím tắt và mô tả cho 40 lệnh mỗi ứng dụng (vừa, M)
15. **G13** Trang Tập tin phủ đúng và giữ banner (vừa, M)

Để sau 1.0.3: G15 (QAT tùy biến), G17, G18 (sửa nhanh, có thể làm kèm), G19, G20, trang In trong Trang Tập tin.

### Bảng HTML

```html
<table class="hst-gap-top15">
  <thead><tr><th>#</th><th>Mã</th><th>Khoảng cách</th><th>Tác động</th><th>Công sức</th><th>Đề xuất HST (giữ banner)</th></tr></thead>
  <tbody>
    <tr><td>1</td><td>G01</td><td>Thứ tự bậc co giãn</td><td>cao</td><td>M</td><td>L → M (3 hàng có chữ) → S → nút nhóm; bỏ chữ là bậc cuối</td></tr>
    <tr><td>2</td><td>G07</td><td>Thu gọn Ctrl+F1</td><td>cao</td><td>L</td><td>Dải 80 px: hàng thẻ + hàng lệnh nhanh; banner 75 px đứng ngang hai hàng; ribbon nổi bên trái banner</td></tr>
    <tr><td>3</td><td>G08</td><td>Co giãn mượt</td><td>cao</td><td>M</td><td>Theo bậc, trễ 12 px, tính lại mỗi khung hình, banner 260→360 px dùng chung cho mọi thẻ</td></tr>
    <tr><td>4</td><td>G04</td><td>Xếp gọn hơn vì có banner</td><td>cao</td><td>S</td><td>Ô phông 120–130 px, ô cỡ 44–48 px, đệm 4–6 px, dùng ≥ 95 % chỗ</td></tr>
    <tr><td>5</td><td>G02</td><td>Nhãn 2 dòng, ▾ dưới nhãn</td><td>cao</td><td>M</td><td>Gói nhãn ≤ 2 dòng, ≤ 72 px</td></tr>
    <tr><td>6</td><td>G05</td><td>Thư viện Kiểu</td><td>cao</td><td>S–M</td><td>Ô một dòng 96 px, tên ngắn, tối thiểu 3 ô</td></tr>
    <tr><td>7</td><td>G10</td><td>Biểu tượng không chữ</td><td>cao</td><td>S–M</td><td>Chỉ nhóm định dạng được dùng biểu tượng trần ở trạng thái L</td></tr>
    <tr><td>8</td><td>G06</td><td>Chiều cao cố định</td><td>cao</td><td>M</td><td>Thân 104–108 px cho mọi ứng dụng, đường tên nhóm cố định</td></tr>
    <tr><td>9</td><td>G03</td><td>Lưới 3 hàng</td><td>cao</td><td>M</td><td>3 × 24 px, cách 2 px, đều, không so le (cần duyệt)</td></tr>
    <tr><td>10</td><td>G14</td><td>Thẻ ngữ cảnh tự mở</td><td>vừa</td><td>S</td><td>Mở khi chèn từ ribbon hoặc bấm đúp</td></tr>
    <tr><td>11</td><td>G12</td><td>KeyTips phủ đủ</td><td>vừa</td><td>S</td><td>Bảng tham chiếu TSV, kiểm tra không trùng, có chữ cho nhóm đã thu</td></tr>
    <tr><td>12</td><td>G16</td><td>Thư viện đầy khung</td><td>vừa</td><td>S</td><td>Khung bằng số ô hoặc thêm ô</td></tr>
    <tr><td>13</td><td>G09</td><td>Nút có menu chia hai vùng</td><td>vừa</td><td>M</td><td>Vùng trên chạy lệnh, vùng dưới mở menu</td></tr>
    <tr><td>14</td><td>G11</td><td>Tooltip đầy đủ</td><td>vừa</td><td>M</td><td>Tên đậm, phím tắt, một câu mô tả, hiện dưới ribbon</td></tr>
    <tr><td>15</td><td>G13</td><td>Trang Tập tin</td><td>vừa</td><td>M</td><td>Phủ vùng dưới hàng thẻ, giữ banner; trang In để 1.1</td></tr>
  </tbody>
</table>
```

## 7. Chỗ HST đã hơn Office (nên giữ)

- Một hàng gộp QAT, Tệp tin, thẻ và ô Tìm tính năng tiết kiệm khoảng 13 px so với hai hàng của Office (48 + 30). Ô tìm gõ không dấu được và có KeyTip Q.
- Nút "Tệp tin" có dạng nút nhấn, dễ thấy hơn chữ "File".
- Thẻ tài liệu (nhiều tài liệu trong một cửa sổ); Office không có.
- Nhóm "Tiện ích Việt"; mẫu "Họp cơ quan", "Báo cáo đơn vị" và các mục Xuất PDF, Ký số ngay trong Trang Tập tin.
- Thứ tự thẻ và nhóm, thẻ ngữ cảnh, nút mở hộp thoại và chữ KeyTips đã theo Office: người quen Office tìm đúng chỗ.
- Slides Chuyển tiếp đã có Thời lượng, Tự chuyển sau, Áp dụng cho tất cả, vị trí giống PowerPoint.

## 8. Tệp

- Báo cáo: `/home/office/plans/reports/ui-ux-designer-261114-0900-ribbon-vs-msoffice-gap-list.md`
- Ảnh và dữ liệu: `/home/office/plans/reports/ribbon-vs-msoffice-shots/` (`index.txt`, 134 ảnh `ms-*`, 81 ảnh `side-by-side/`, `raw/` có UIA JSON, `ms-ribbon-controls-keytips-tooltips-1920.tsv`, `ms-group-scaling-*.txt`)

## Câu hỏi chưa giải quyết

1. G03: chủ dự án có đồng ý nới quy tắc "nút nhỏ chỉ 2 hàng" thành lưới đều 3 hàng không?
2. G07: chế độ gọn dùng "hàng lệnh nhanh" (đề xuất) hay chỉ hiện hàng thẻ với dải trống bên trái banner?
3. G13: Trang Tập tin có phải giữ banner không? Office che toàn bộ ribbon ở trang này.
4. G06: có được tự ẩn thanh thẻ tài liệu khi chỉ mở một tài liệu không?
5. Cần chụp lại trên build mới (cf5e423 trở lên) cho Windows: Slides Trang đầu, Chèn, Xem lại (chiều cao); Trang Tập tin; đơn vị inch ở Writer Bố cục.
6. Repo chưa có `docs/design-guidelines.md`. Có nên tạo (với các số đo lưới và chiều cao ở trên) sau khi chủ dự án duyệt top 15 không?
