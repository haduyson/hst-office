# Báo cáo home-103 — Start Center v2 (HST Office 1.0.3)

Ngày: 20/11/2026 (Asia/Saigon). Người thực hiện: home-103. Điều phối: S0.

## Kết quả chính

- Start Center v2 vẽ trên một canvas VCL (giống nhau trên Windows, Linux, macOS); chỉ ô tìm kiếm là widget.
- Bỏ banner HASON TECH khỏi Start Center theo quyết định của chủ dự án (47b1e57b, bản mới nhất của nhánh v2). Banner trên ribbon và trong bảng File vẫn giữ.
- Nhánh `feat/start-center-v2-1.0.3` (đã push):
  - ada1773f: thẻ giải pháp kiểu A (logo, ↗, tên, tagline ngắn), tiêu đề một dòng, cột trái vừa 1366×768;
  - 5a90cfc2: tiêu đề tiếng Anh "HASON TECH - Digital solutions".
  - các commit sau: tagline ngắn tiếng Anh, `MakePixelFont`, nền sáng cho logo ở giao diện tối (25f0921a), test bàn phím (7aa20550), tối ưu khởi động (5618e13e), sửa lỗi trên Windows (56e878f7, bản mới nhất).
- Nhánh `feat/hst-design-tokens-skin` (đã push, 038783c1): token cho skin-103, gồm cả các giá trị viền đạt tương phản 3:1, và đã gộp các sửa mới nhất của Start Center.
- Dải trắng dưới thanh menu: đã tìm ra nguyên nhân gốc và sửa bằng một patch riêng (7bdcb6e4, chi tiết bên dưới).
- Viền 1 px bị nhòe nửa điểm ảnh: đã sửa trong `DrawRoundRect` (19102324), có test điểm ảnh.

## Những gì đã làm theo yêu cầu của chủ dự án

### Thẻ giải pháp (phương án A)

- Bố cục: 2 cột × 3 hàng. Mỗi thẻ có:
  - logo thật 24 px ở góc trên trái và dấu ↗ ở góc trên phải;
  - tên in đậm vừa (semibold);
  - tagline ngắn tối đa 2 dòng, không bao giờ cắt bằng "…".
- Trạng thái thẻ:
  - thường: bo góc 10, viền 1 px, bóng nhẹ;
  - di chuột: nền và viền chuyển màu nhấn, bóng đậm hơn, thẻ nâng lên 1 px, dấu ↗ đổi màu nhấn;
  - nhấn: nền đậm hơn (`aPressed`);
  - bàn phím: vòng focus 2 px cách thẻ 2 px.
  - Màu sáng và tối đều lấy từ `hst::design`.
- Logo:
  - Ảnh PNG dựng sẵn 24 px và 48 px (1x/2x), tạo từ `extensions/hst-vietnamese-tools/banners/logos/`. Zalo Mini App dùng `espace.png`, HST Post dùng `hst-post-icon-512.png`, AI Dễ Lắm dùng `ai-de-lam-mark.png`.
  - Ảnh nằm ở `assets/start-center/solutions/` và được nhúng nguyên byte vào `hststartcenterlogos.cxx`; unit test so khớp từng byte với tệp.
  - Ở 125 % dùng ảnh 48 px thu nhỏ, không phóng to ảnh lớn lúc chạy.
- `data/hst/solutions.json`: thêm trường tùy chọn `icon` cho 6 giải pháp. Định dạng feed vẫn tương thích ngược.
- Tagline ngắn (chủ dự án duyệt chốt lúc 01:28): tooltip và mô tả trợ năng là tagline đầy đủ.

| Giải pháp | Tiếng Việt | English |
|---|---|---|
| AIOS | Trợ lý AI cá nhân thực thụ | Your personal AI assistant |
| eChatbot | Chatbot AI cho cơ quan, doanh nghiệp | AI chatbot for agencies and businesses |
| Zalo Mini App | Mini App trên Zalo cho chính quyền số | Zalo Mini Apps for digital government |
| HST SEO | SEO tự động hóa bằng AI | AI-powered automated SEO |
| HST Post | Đăng bài AI lên nhiều mạng xã hội | AI posting across social networks |
| AI Dễ Lắm | Công cụ giúp dùng AI thành thạo | Tools to master AI with ease |

### Tiêu đề khối giải pháp

- Tiếng Việt: "HASON TECH - Giải pháp chuyển đổi số", khoảng 248 px trong cột 260 px, nên nằm trên một dòng.
- Tiếng Anh: "HASON TECH - Digital transformation solutions" dài khoảng 300 px nên không vừa (đã báo S0, không thu nhỏ chữ). S0 chọn tạm "HASON TECH - Digital solutions" (khoảng 201 px), chờ chủ dự án duyệt câu chữ. Câu này là một chuỗi duy nhất nên đổi rất dễ.
- 125 %: trên Windows ở 125 %, LibreOffice giữ hệ số giao diện bằng 1 nhưng chữ (tính theo point) to thêm 25 %. Bố cục nay co giãn theo max(hệ số giao diện, DPI/96), nên cột rộng ra cùng chữ (S0 đã duyệt).
- CppunitTest kiểm tra:
  - tiêu đề hiển thị đúng một dòng khi chữ vừa cột;
  - bề rộng tiêu đề tiếng Việt nhỏ hơn cột.

### Vừa màn hình 1366×768, không cuộn

- Vùng nội dung thật là 741 px (768 trừ thanh menu 27 px). Con số 707 trước đây là do dải trắng 34 px.
- Đã giảm các khoảng cách: menu, logo, đường kẻ, banner, đệm thẻ.
- Test giả lập vùng nội dung 1366×741 và kiểm tra liên kết "Xem thêm các giải pháp khác →" hiển thị trọn.

### Bảng Gần đây và thẻ Được ghim

- Cột Tên rộng thêm khoảng 56 px (các cột ghim, "⋯", vị trí, "Đã mở" hẹp lại vừa nội dung).
- Thẻ Được ghim: lề hẹp hơn, nên tên như "Kế hoạch ngân sách 2027.xlsx" hiện đủ.
- Cột "Đã mở" trống (S0 mục 3) **không phải lỗi mã**: tôi chạy kịch bản chụp với `--lang vi` thay vì `vi_VN.UTF-8`.
  - Office chạy ở locale C, nên osl không đổi được đường dẫn tiếng Việt và không đọc được thời gian tệp.
  - Qua AT-SPI với locale UTF-8, các dòng đều có "Hôm nay 01:16".

## Bỏ banner khỏi Start Center (47b1e57b)

- Gỡ hẳn: không còn file `hststartcenterbanner.ui`, không còn mã banner, không tải feed banner. Thứ tự Tab, phần trợ năng và bố cục không còn nhắc tới banner.
- Phần chiều cao dư ra dùng để giãn menu theo mockup: mỗi mục cao 40 px, cách nhau 44 px.
- Thẻ giải pháp gọn hơn: logo 20 px, lề 9 px; tagline vẫn tối đa 2 dòng.
- Vẫn vừa màn hình mà không cuộn:
  - Linux 1366×741: liên kết "Xem thêm" kết thúc ở khoảng y=701;
  - Windows 1366×768 ở 100 % (vùng khách cao 674 px): menu vẫn cách nhau 44 px, nên phương án thu thấp menu không kích hoạt.
- Phương án thu thấp menu (tối thiểu 24 px) vẫn giữ, nhưng chỉ dùng cho cửa sổ thấp hơn hoặc font của nền tảng cao hơn dự kiến.
- Bản dựng: Linux q261120-064451-f38b (CppunitTest_sfx2_hst_startcenter đạt); Windows q261120-064454-648f (MSI).
- Ảnh chụp:
  - Linux: `/data/hst-agents/start-center-103/shots-v2/start-center-{light,dark}-100.png`;
  - Windows HST5: `/data/hst-agents/start-center-103/win-648f/out-v4/{100,125}/shots/`.
  - Kết quả ảnh Windows: 0 lỗi; tiêu đề một dòng trên cả 8 ảnh; 125 % trên 1366×768 chỉ ghi nhận (INFO).
- Kiểm tra runtime: nhánh `test/start-center-checks-1.0.3` (795f18e1) đã viết lại `check-start-center-banner.py` cho v2. Kiểm tra mới:
  - có 6 thẻ và tiêu đề "HASON TECH - Giải pháp chuyển đổi số";
  - .ui duy nhất của Start Center là `hststartcentersearch.ui`;
  - không có banner.
  - Kết quả: đạt 73/0 trên 47b1e57b; báo lỗi 9 mục trên thiết kế cũ (rc 0bfc).

## Lệch 27 px của trợ năng trên Linux gtk3 (đã kiểm tra: lỗi gốc của LibreOffice)

- Hiện tượng: khi cửa sổ có thanh menu GTK gốc, vị trí trên màn hình mà AT-SPI báo cho mọi widget VCL cao hơn thực tế 27 px, đúng bằng chiều cao thanh menu.
- Đã đo trên bốn bản:
  - LibreOffice 26.8.3.1 gốc (bản deb chính thức): lệch 27 px ở cả Start Center và Writer;
  - HST 1.0.2: chỉ lệch ở Start Center, vì ribbon ẩn thanh menu;
  - rc 582a7e91 (trước patch 7bdcb6e4): như HST 1.0.2;
  - 47b1e57b: như HST 1.0.2.
- Kết luận: lỗi có sẵn trong LibreOffice, không do patch HST gây ra. Không sửa trong 1.0.3.
- Kiểm tra Start Center chỉ bù độ lệch này khi bấm chuột.
- Dữ liệu đo: `/data/hst-agents/start-center-103/a11y-offset/offsets.jsonl`.

## Dải trắng dưới thanh menu: nguyên nhân gốc và cách sửa

- **Hiện tượng:** một dải trắng 34 px giữa thanh menu và Start Center, trắng cả ở giao diện tối.
- **Không phải do kịch bản chụp, cũng không phải thanh tab tài liệu:**
  - khởi động thường chỉ có 1 khung;
  - `DocumentTabs=false` vẫn còn dải.
- **Nguyên nhân:** `hst-gtk-menubar-lazy-build.patch` dựng menu GTK gốc trong một idle.
  - `MenuBar::ImplCreate` chỉ đặt chiều cao cửa sổ menu VCL về 0 khi menu gốc đã hiện. Trong lúc chờ dựng thì chưa hiện, nên cửa sổ menu VCL giữ 34 px.
  - `ImplBorderWindow::GetBorder` vì thế chừa 34 px ở đỉnh vùng client. Bên dưới menu gốc, cửa sổ VCL không vẽ gì, nên ra dải trắng.
  - Lỗi xảy ra với mọi cửa sổ hiện menu ngay từ đầu, rõ nhất là Start Center.
- **Bằng chứng (không cần build):**
  - Qua UNO: `TopInset` = 34, Start Center cao 657 px trong cửa sổ 691 px.
  - Sau `hideElement` rồi `showElement` thanh menu (chạy `MenuBar::LayoutChanged`): `TopInset` = 0 và Start Center cao 691 px.
- **rc 0bfc (Start Center v1):** cũng có 34 px. Ở bản đó dải bị che vì BackingWindow cũ tô cùng màu nền, nên đây không phải lỗi do v2 gây ra.
- **Sửa:** patch riêng `hst-gtk-menubar-lazy-build-inset.patch`, đặt ngay sau `hst-gtk-menubar-lazy-build.patch` trong series.
  - `GtkSalMenu::BuildPendingMenuBar` gọi `pMenuBar->LayoutChanged()` sau `CreateMenuBarWidget()` (có kiểm tra `isDisposed`).
  - Không đụng tới idle (giữ nguyên lợi ích tốc độ), thanh tab tài liệu hay dải notebookbar.
- **Kiểm tra đỏ/xanh:** `tests/runtime/check-start-center-top-border.py` (gtk3).
  - Start Center đứng một mình phải có `TopInset` = 0 và lấp đầy cửa sổ.
  - Chống hồi quy: với 2 tài liệu, thanh tab tài liệu vẫn chiếm hàng của nó.
  - Đỏ trên bản hiện tại: 34 px, tab 32 px.

## Viền 1 px sắc nét (yêu cầu của skin-103)

- **Nguyên nhân:** `DrawRoundRect` đặt cả nền lẫn viền lệch +0,5 px. VCL/Cairo tự cộng 0,5 cho nét vẽ, nên viền thành hai cột 50/50.
- **Sửa:**
  - nền theo mép điểm ảnh;
  - viền đặt vào trong w/2 − 0,5;
  - khi có viền, nền thu vào 0,5 px vì Skia cũng dịch nửa điểm ảnh khi tô hình bo góc;
  - vòng focus giữ khoảng cách 2 px.
- **Test:** `testCrispBorders` gồm viền 1 px, nền không viền và viền 2 px.

## Token tương phản 3:1 (WCAG 1.4.11) cho skin-103

- Sáng: viền control/ô nhập `#6E7A8B`; thanh cuộn `#7D8898`, `#6E7A8B` (di chuột), `#5F6B7C` (nhấn).
- Tối: `#8691A5`; thanh cuộn `#7F8BA0`, `#939EB0`, `#A7B1C1`.
- Đã tự tính lại theo công thức WCAG: 3,21 / 4,36 / 3,19 / 3,44 / 3,86 / 4,64.

## Kiểm tra sự cố PickList (S0 yêu cầu)

- Không phải lỗi sản phẩm. Kịch bản thăm dò của tôi đã import `uno` trước `hst_gui.setup_uno()`, nên cầu nối URP bị hủy.
- Đã thử khi Start Center đang hiện, office đều chạy bình thường:
  - ghi lịch sử qua cấu hình;
  - mở tệp ở cửa sổ khác rồi đóng;
  - xóa danh sách (`vnd.org.libreoffice.recentdocs:ClearRecentFileList`).
- Ghim/bỏ ghim đã có `testPinPersists`.

## Hai lỗi chỉ có trên Windows (tìm ra khi chụp trên HST5)

- **Banner đè lên tiêu đề, thừa dòng chữ "Tìm kiếm tài liệu gần đây" phía trên banner.**
  - Nguyên nhân: VclBuilder (Windows, macOS; GTK thì không) dựng *mọi* đối tượng gốc của một tệp .ui vào cửa sổ yêu cầu. Vùng chứa banner vì thế có thêm một ô tìm kiếm thứ hai, đẩy banner xuống che tiêu đề.
  - Sửa: tách thành `hststartcentersearch.ui` và `hststartcenterbanner.ui`, mỗi tệp một đối tượng gốc. gla11y và xmllint đều sạch; unit test kiểm tra mỗi tệp chỉ có một đối tượng gốc.
- **Màn hình 1366×768 bị mất liên kết "Xem thêm các giải pháp khác →".**
  - Nguyên nhân: cửa sổ phóng to trên Windows chỉ còn 674 px nội dung (thanh tiêu đề, thanh menu, taskbar), không phải 741 px như trên GNOME.
  - Sửa: khi cột trái sắp phải cuộn, các dòng menu thu thấp lại trước (tối thiểu 24 px, và luôn cao hơn chữ ít nhất 4 px). CppunitTest mới `testFitsWindowsClientArea` kiểm tra ở 1366×674.

## Thời gian khởi động

- **Đo đồng hồ trên máy chủ build không đủ độ phân giải để kết luận về ngưỡng 50 ms.**
  - Đo xen kẽ rc 0bfc với v2 (thư viện overlay đã strip): 65 cặp, độ dao động ±300 ms.
  - Trung vị chênh −8, +178 và +74 ms; giá trị nhỏ nhất chênh −25, −25 và −31 ms.
  - Nhiễu chủ yếu đến từ libpython lúc khởi động.
- **Hồ sơ perf (1999 Hz) chỉ ra phần việc của v2 trên luồng chính:**
  - bản trước: vẽ lần đầu khoảng 97 ms và hàm dựng cửa sổ khoảng 59 ms;
  - nguyên nhân: gradient có `SetSteps()` nên Cairo/Skia không vẽ trực tiếp (31 ms); dựng cả hai logo SVG (41 ms); icon ứng dụng dựng từ SVG có bóng mờ (25 ms).
- **Đã sửa:**
  - gradient vẽ trực tiếp;
  - chỉ dựng logo của giao diện đang hiện;
  - icon lấy từ PNG của bộ nhận diện (`assets/brand/icons`), có unit test so từng byte.
- **Đo lại hồ sơ:** phần việc của Start Center giảm từ khoảng 156 ms xuống khoảng 81 ms CPU. Cụ thể: nền 31 → 1 ms, icon 25 → 2 ms, hàm dựng cửa sổ 59 → 18 ms; logo vẫn khoảng 21 ms nhưng nay nằm trong lần vẽ đầu.
- **Đo trên Windows chưa làm:** lúc tới lượt, HST5 đang chạy một bản build. Đã có cặp gói để so: rc 582a7e917e (q261120-045141-c7a1) và v2 56e878f7 (q261120-051922-58d8). Chờ đo trên HST1 theo sắp xếp của S0. Kịch bản đo đã sẵn (đo xen kẽ, đến lúc cửa sổ "HST Office" hiện).

## Bản dựng và kiểm thử

- unittest: test_start_center_redesign (14), test_patch_series_complete, test_apply_patches_check, test_gtk_menubar_lazy_build, test_banner_contract, test_welcome đều OK.
- Lần CppunitTest trước (f498) lỗi vì test đo khung trước khi được bố trí (0×0, cửa sổ thành 2732×1395). Đã sửa: test chờ khung bố trí xong.
- Bản dựng:
  - Linux q261120-051645-3f2e (56e878f7): CppunitTest_sfx2_hst_startcenter đạt (gồm testFitsWindowsClientArea, testKeyboard, testDarkLogoTiles, testCrispBorders);
  - Windows q261120-051922-58d8: đã tạo MSI.
- Ảnh so sánh:
  - Linux: `/data/hst-agents/start-center-103/shots-v2/side-by-side-{light,dark}-100.png`.
  - Windows HST5 (MSI 58d8, chụp có nhận biết DPI): `/data/hst-agents/start-center-103/win-58d8/out-v3/{100,125}/shots/start-center-{light,dark}-{100,125}-{1920x1080,1366x768}.png`.
  - Kiểm tra trên các ảnh Windows: đủ 6 thẻ và liên kết, không cuộn, không có thanh cuộn, tiêu đề nằm trên một dòng ở cả 100 % và 125 % (`collect-windows-start-center.py --judge`).
  - Ngoại lệ: 1366×768 ở 125 % chỉ còn 1093×543 px logic nên cột trái cuộn. Điều này là dự kiến, kịch bản chỉ ghi nhận.
  - Tỉ lệ màn hình HST5 đã trả về 100 %, khóa đã nhả.

## Việc còn lại

- Đo thời gian khởi động trên Windows (chưa làm) (HST1, hoặc HST5 khi không có bản build nào chạy), với cặp MSI c7a1 (rc) và 58d8 (v2), ngưỡng ≤ 50 ms.

## Câu hỏi chưa giải quyết

- Chủ dự án duyệt câu chữ tiêu đề tiếng Anh "HASON TECH - Digital solutions" và tagline eChatbot "AI chatbot for agencies & firms".
- skin-103 cần biết thay đổi gradient trong drawhelpers dùng chung (tin nhắn gửi trực tiếp không tới được, đã nhờ S0 chuyển).
