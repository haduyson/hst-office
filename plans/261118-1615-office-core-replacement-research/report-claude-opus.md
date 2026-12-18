# Báo cáo nghiên cứu: xây lõi office riêng cho HST Office (thay LibreOffice)

Người viết: researcher (Claude Opus). Ngày: 2026-11-18 (Asia/Saigon). Mọi số liệu lấy ngày 2026-11-18 trừ khi ghi khác.
Quy ước: **[Đoán]** là suy luận của người viết, không có nguồn trực tiếp.

## 0. Kết luận trước

1. **Không nên viết lại toàn bộ ngay.** Nên chạy hai luồng song song. HST Office trên LibreOffice tiếp tục là sản phẩm chính. Song song, xây một lõi mới bằng Rust, biên dịch được cả native lẫn WASM, theo thứ tự PDF → Bảng tính → Trình chiếu → Văn bản. Writer làm sau cùng vì bố cục tương thích Word là phần khó nhất.
2. **Mục tiêu "tự do giấy phép" phần lớn đã đạt được ngay trên LibreOffice.** LibreOffice dùng MPL-2.0 ([libreoffice.org](https://www.libreoffice.org/about-us/licenses/)). MPL chỉ ràng buộc theo từng tệp: tệp mới không chứa mã MPL thì không phải công bố mã ([MPL FAQ Q11](https://www.mozilla.org/en-US/MPL/2.0/FAQ/)). Nếu viết lại chỉ vì giấy phép thì chi phí rất lớn mà lợi ích thực tế nhỏ. Lý do chính đáng để viết lại là làm chủ mã, giảm kích thước và tăng hiệu năng.
3. **CHITUP Office là sản phẩm thật**, bản 0.7.3, độc quyền, bản cá nhân miễn phí. Bộ cài Windows nặng 27.458.878 byte (khoảng 26,2 MiB), nhưng khi cài lên chiếm khoảng 160 MB. Tôi không tìm thấy mã nguồn, danh sách thư viện bên thứ ba, hay đánh giá độc lập nào. Kích thước và tỉ lệ dung lượng giữa các nền tảng khớp với một ứng dụng biên dịch native, nhiều khả năng là Rust hoặc C++ **[Đoán]**. Chúng không khớp với một bản đổi tên của WPS hay ONLYOFFICE.
4. **Có một nguồn mới cần xét ngay:** bộ "Crafting Apps" của ArtCraft, gồm WordCraft, GridCraft, DeckCraft và PdfCraft. Bộ này viết thuần Rust, giấy phép MIT/Apache-2.0, tuyên bố làm clean-room, nhưng mới ở mức alpha, khoảng 50–63 % "sẵn sàng" theo chính họ đánh giá, và được viết phần lớn bằng AI. Dùng làm nguồn tham khảo và kho linh kiện được, nhưng chưa thể dựa vào làm nền chính.

## 1. Bức tranh 2024–2026: các bộ office và engine được xây thế nào

### 1.1 Bộ office lớn

| Sản phẩm | Ngôn ngữ / lõi | Hiển thị | Engine định dạng | Giấy phép | Nguồn |
|---|---|---|---|---|---|
| LibreOffice (bao gồm HST Office) | C++, khoảng 8,5 triệu dòng | VCL native (Skia/Cairo) | Bộ lọc riêng trong lõi | MPL-2.0 (đóng góp mới cấp kép MPL/LGPLv3+) | [libreoffice.org/licenses](https://www.libreoffice.org/about-us/licenses/) |
| LibreOffice WASM (ZetaOffice) | Lõi LibreOffice biên dịch bằng Emscripten | Chạy trong trình duyệt, không cần máy chủ | Lõi LibreOffice | MPL; zetajs MIT | [allotropia 11/2024](https://blog.allotropia.de/2024/11/08/announcing-zetaoffice-a-new-libreoffice-technology-product-for-web-mobile-desktop/), [The Register 02/2025](https://www.theregister.com/2025/02/13/libreoffice_wasm_zetaoffice/) |
| Collabora Online / Collabora Office desktop | Lõi LibreOffice, giao diện JS | Giao diện web; bản desktop đóng gói giao diện Online (11/2025) | Lõi LibreOffice | MPL | [Collabora blog](https://www.collaboraonline.com/blog/collabora-online-now-available-on-desktop/), [linuxiac](https://linuxiac.com/collabora-office-brings-its-online-ui-to-the-desktop-on-linux-windows-and-macos/) |
| ONLYOFFICE | Trình soạn thảo JS (sdkjs); lõi chuyển đổi C++ (core/x2t) | HTML5 Canvas; bản desktop dùng CEF | x2t viết riêng, có bản WASM | AGPL-3.0 kèm điều khoản §7 (yêu cầu giữ logo) | [GitHub sdkjs](https://github.com/ONLYOFFICE/sdkjs), [blog ONLYOFFICE 02/2026](https://onlyoffice.com/blog/2026/02/what-is-true-wysiwyg-editing) |
| Euro-Office (fork ONLYOFFICE, 03/2026) | Như ONLYOFFICE | Như ONLYOFFICE | Như ONLYOFFICE | AGPL-3.0; đang tranh chấp về §7 | [alternativeto 04/2026](https://alternativeto.net/news/2026/4/onlyoffice-ends-its-partnership-with-nextcloud-over-new-unauthorized-euro-office-fork/), [FSF qua linuxiac](https://linuxiac.com/fsf-says-onlyoffice-cannot-use-agpl-to-restrict-forks/) |
| WPS Office | C++; bản Linux dùng Qt đã tuỳ biến sâu | Native | Riêng | Độc quyền (EULA) | [Arch Wiki](https://wiki.archlinux.org/title/WPS), [Wikipedia](https://en.wikipedia.org/wiki/WPS_Office) |
| SoftMaker / FreeOffice | C/C++, bộ công cụ giao diện riêng, phát triển từ 1987 | Native | Riêng; DOCX/XLSX/PPTX là định dạng gốc | Độc quyền | [freeoffice.com/about-us](https://www.freeoffice.com/en/about-us), [diễn đàn SoftMaker](https://bali.softmaker.com/viewtopic.php?p=9938) |
| Google Docs | JS | Chuyển sang canvas từ 05/2021 | Riêng, chạy ở máy chủ | Độc quyền | [Workspace Updates](https://workspaceupdates.googleblog.com/2021/05/Google-Docs-Canvas-Based-Rendering-Update.html) |
| Microsoft 365 web / Loop | TS; Fluid Framework cho cộng tác | Web | Riêng | Fluid: MIT; Office: độc quyền | [Fluid Framework (Wikipedia)](https://en.wikipedia.org/wiki/Fluid_Framework), [GitHub](https://github.com/microsoft/FluidFramework) |
| Zoho Writer/Sheet | Web | Web | Riêng | Độc quyền | Không tìm thấy tài liệu kiến trúc công khai |
| Calligra 4.0 (08/2024) | C++/Qt6 | Native | Riêng, ODF là chính | GPL/LGPL | [calligra.org](https://calligra.org/news/2024-08-calligra-4.0) |
| AbiWord / Gnumeric | C/C++ (GTK) | Native | Riêng | GPL | [GitHub AbiWord (mirror)](https://github.com/AbiWord/abiword), [GitHub Gnumeric](https://github.com/GNOME/gnumeric) |

### 1.2 Engine và thư viện mới (Rust/Go/TS)

Cột "Hoạt động" ghi số sao GitHub, ngày đẩy mã gần nhất và bản phát hành gần nhất. Số liệu lấy qua `gh api` ngày 2026-11-18.

| Dự án | Loại | Ngôn ngữ | Giấy phép | Hoạt động | Ghi chú |
|---|---|---|---|---|---|
| [IronCalc](https://github.com/ironcalc/IronCalc) | Engine bảng tính + XLSX | Rust → WASM, Python | MIT/Apache-2.0 | 4,3k sao; v0.9.1 (21/10/2026) | Tự nhận là giai đoạn sớm. Công thức mảng nằm trong lộ trình 1.0 ([roadmap](https://cdn.jsdelivr.net/gh/ironcalc/ironcalc@main/README.md)). Được NLnet tài trợ từ 2026-03 ([nlnet](https://nlnet.nl/project/IronCalc-conditional/)) |
| [Univer](https://github.com/dream-num/univer) | SDK Sheets/Docs/Slides | TS, Canvas2D | Lõi Apache-2.0; plugin thương mại và Server SDK cấp phép riêng | 29,7k sao; v1.5.2 (16/11/2026) | Trang so sánh không đánh dấu nhập/xuất XLSX/DOCX là mã mở ([compare](https://univer.ai/compare/)) |
| [docx-rs](https://github.com/bokuweb/docx-rs) | Đọc/ghi DOCX | Rust/WASM | MIT | 0.4.21 (07/2026) | Chỉ có mô hình dữ liệu, không có layout |
| [umya-spreadsheet](https://github.com/MathNya/umya-spreadsheet) | Đọc/ghi XLSX | Rust | MIT | crate 4.0.0-beta.1 (10/2026) | Không có engine tính toán đầy đủ |
| [calamine](https://github.com/tafia/calamine) | Đọc xls/xlsx/xlsb/ods | Rust | MIT | 2,5k sao | Chỉ đọc |
| [rust_xlsxwriter](https://github.com/jmcnamara/rust_xlsxwriter) | Ghi XLSX | Rust | MIT/Apache | hoạt động | Chỉ ghi |
| [excelize](https://github.com/qax-os/excelize) | Đọc/ghi XLSX, có tính công thức | Go | BSD-3 | 21k sao | Go khó nhúng vào giao diện desktop |
| [HyperFormula](https://hyperformula.handsontable.com/docs/guide/licensing.html) | Engine công thức | TS | GPLv3 hoặc thương mại | hoạt động | Không dùng được trong mã đóng nếu không mua giấy phép |
| [typst](https://github.com/typst/typst) | Engine dàn trang | Rust | Apache-2.0 | 57k sao | Dàn trang theo ngữ nghĩa riêng của Typst, không theo Word |
| [cosmic-text](https://github.com/pop-os/cosmic-text), [parley](https://github.com/linebender/parley) | Shaping và bố cục đoạn văn | Rust | MIT/Apache | hoạt động | Chỉ ở cấp đoạn văn, không phân trang |
| [harfrust](https://docs.rs/crate/harfrust/0.4.0/source/README.md) | Bản port HarfBuzz | Rust | MIT | 0.13.x | README 0.4.0 ghi "chậm hơn HarfBuzz dưới 25 %" và vẫn còn lỗi đã biết |
| [vello](https://github.com/linebender/vello), [krilla](https://github.com/LaurenzV/krilla), [hayro](https://github.com/LaurenzV/hayro), [lopdf](https://github.com/J-F-Liu/lopdf) | Vẽ GPU/CPU; ghi PDF; render PDF; sửa PDF | Rust | MIT/Apache | hoạt động | krilla hỗ trợ PDF/A và PDF/UA, nhưng **không** hỗ trợ chữ ký số ([README krilla](https://github.com/LaurenzV/krilla)) |
| [egui](https://github.com/emilk/egui) + [AccessKit](https://github.com/AccessKit/accesskit) | Giao diện + hỗ trợ tiếp cận | Rust | MIT/Apache | hoạt động | Là nền giao diện của các ứng dụng ArtCraft |
| **ArtCraft Crafting Apps**: [WordCraft](https://github.com/storytold/wordcraft), [GridCraft](https://github.com/storytold/gridcraft), [DeckCraft](https://github.com/storytold/deckcraft), [PdfCraft](https://github.com/storytold/pdfcraft) | Bộ office hoàn chỉnh | Rust thuần, egui, vello_cpu, Krilla | MIT/Apache-2.0 | Repo tạo 30/9–07/10/2026; WordCraft 3.476 commit, GridCraft 3.249 commit | Xem phần dưới bảng |

Chi tiết về ArtCraft:
- Họ tuyên bố làm clean-room "từ đặc tả công khai và quan sát", và phát triển chủ yếu bằng Claude ([The Register 08/10/2026](https://www.theregister.com/software/2026/10/08/rust-upstart-reveals-reimplementation-of-microsoft-office-with-claude-on-coding-duty/5301952)).
- WordCraft tự đánh giá "khoảng 60 % sẵn sàng cho công việc thật". Họ cũng ghi rằng DOCX ngoài đời thực chưa được kiểm thử, và biểu đồ, SmartArt chưa giữ được qua một lần mở rồi lưu (round-trip) ([README](https://github.com/storytold/wordcraft)).
- GridCraft tự đánh giá khoảng 50 % sẵn sàng. Họ ghi có mảng động, LAMBDA và 514 hàm, nhưng nói rõ con số đó là "bảng kiểm kê tính năng, không phải số hàm đã chạy đúng" ([README](https://github.com/storytold/gridcraft)).

**Đánh giá độ tin cậy của nguồn.** IronCalc, typst, vello và egui có lịch sử nhiều năm. ArtCraft rất mới, gần như chỉ dựa vào AI, và do một công ty duy nhất dẫn dắt. Rủi ro dự án bị bỏ dở hoặc thay đổi lớn là cao.

### 1.3 Kích thước bộ cài thực đo (HEAD request, 2026-11-18, không tải về)

| Sản phẩm | Windows | macOS | Linux | Nguồn |
|---|---|---|---|---|
| LibreOffice 26.8.3 | MSI 376.311.808 B (khoảng 359 MiB) | dmg aarch64 khoảng 286 MiB | deb.tar.gz khoảng 211 MiB | [download.documentfoundation.org](https://download.documentfoundation.org/libreoffice/stable/26.8.3/) |
| ONLYOFFICE Desktop 10.0.0 | exe 285,9 MiB | dmg 336,5 MiB | AppImage 406 MiB | [GitHub releases](https://github.com/ONLYOFFICE/DesktopEditors/releases) |
| ArtCraft WordCraft 0.18.1 | msi 90,6 MiB | dmg universal 126 MiB | AppImage 106,8 MiB | [releases](https://github.com/storytold/wordcraft/releases) |
| ArtCraft GridCraft 0.19.1 | msi 39,9 MiB | dmg universal 82,6 MiB | AppImage 47,9 MiB | [releases](https://github.com/storytold/gridcraft/releases) |
| **CHITUP Office 0.7.3** (cả 4 phân hệ) | exe 27.458.878 B (26,2 MiB) | dmg universal 72.523.140 B (69,2 MiB) | AppImage 35.314.168 B (33,7 MiB) | [chitup.com/download](https://chitup.com/download/), HEAD tới office-s1.chitup.com |

## 2. CHITUP Office: những gì có nguồn xác nhận

**Đã xác nhận (nguồn chính thức của nhà phát triển):**
- **Phiên bản và phát hành.** Bản 0.7.3 phát hành ngày 17/11/2026. Máy chủ ghi `last-modified` là 16/11/2026 21:30 GMT, CDN Cloudflare ([download](https://chitup.com/download/)).
- **Yêu cầu hệ thống.** Windows 10/11 64-bit; macOS 12 trở lên (chung một dmg cho Intel và Apple Silicon); Linux x86-64 với glibc 2.31 trở lên. Cài xong chiếm khoảng 160 MB. Không cần GPU, không cần quyền quản trị, không cần .NET hay Java. Bộ cài có kèm "cầu MCP" cho trợ lý AI, mặc định tắt ([download](https://chitup.com/download/)).
- **Tuyên bố về công nghệ.** Trang chủ ghi "không chạy trên nền trình duyệt" ([download](https://chitup.com/download/)) và "chạy native" ([pricing](https://chitup.com/pricing/)). Về bảng tính: "CHITUP không bọc lại thư viện có sẵn – hệ thống tính toán được viết mới hoàn toàn", hơn 500 hàm, có công thức mảng, và định dạng riêng `.cpss` ([features](https://chitup.com/features/)).
- **Định dạng tệp theo trang tính năng** ([features](https://chitup.com/features/)):
  - Văn bản: mở/lưu .docx; xuất PDF, TXT, HTML, RTF.
  - Bảng tính: .xlsx, .cpss, CSV. VBA và ActiveX "giữ nguyên từng byte", tức là không chạy được.
  - Trình chiếu: .pptx.
  - Trang chủ có ghi "DOC" nhưng danh sách chức năng của phân hệ Văn bản thì không. Không thấy nhắc tới .xls, .ppt hay ODF.
- **Tính năng riêng cho Việt Nam.** Mẫu thể thức Nghị định 30, chuyển mã VNI/TCVN3 sang Unicode, soạn LaTeX hai chiều, ký số PDF (kho chứng thư Windows, USB token, .pfx), ký gia tăng (incremental), mã QR và mã vạch, trộn thư ([features](https://chitup.com/features/)).
- **Giấy phép.** Phần mềm độc quyền, cấp phép theo máy. Bản cá nhân miễn phí. Giá gói doanh nghiệp chưa công bố, trang chỉ ghi "giá dự kiến" và "---đ" ([pricing](https://chitup.com/pricing/)). Khi chưa kích hoạt, phần mềm vẫn đủ tính năng.
- **Nguồn gốc.** Là bài dự thi mã số N2010 trên istar.doimoisangtao.vn, đăng 15/10/2026, tác giả ký tên Nguyễn Hữu Vinh ([istar](http://istar.doimoisangtao.vn/ma-so-n2010-chitup-office-khat-vong-lam-chu-cong-nghe-van-phong-kien-tao-giai-phap-so-viet-nam-cho)). Bài nêu các con số "mở tài liệu 6000 trang trong 2,5 giây, bảng tính 250 MB trong khoảng 45 giây, nhanh gấp 8–15 lần", không kèm phương pháp đo. Chân trang website ghi "© 2025–2026… Website đang trong quá trình thử nghiệm".
- **Mâu thuẫn nhỏ.** Trang enterprise ghi bộ cài "21.59 MB" ([enterprise](https://chitup.com/enterprise/)), còn trang download ghi 26,19 MB. Nhiều khả năng con số 21,59 MB là của bản cũ hơn **[Đoán]**.

**Không tìm thấy:**
- Repo GitHub công khai, thông báo về thư viện bên thứ ba, hay tên pháp nhân.
- Bản lưu trên Wayback Machine (dịch vụ đang tạm ngừng khi tôi kiểm tra).
- Đánh giá độc lập. Có một bài trên voz.vn được trích qua đoạn trích của công cụ tìm kiếm, nói "file 150 MB mở được". Tôi không mở được trang gốc (Cloudflare chặn, HTTP 403), nên coi như chưa kiểm chứng.

**Suy luận về cách đạt kích thước dưới 30 MB [Đoán, cần kiểm chứng bằng cách mở bộ cài trong máy ảo]:**
- **Tỉ lệ nén.** Bộ cài 26 MB, cài xong khoảng 160 MB, tức tỉ lệ khoảng 6:1. Mức này điển hình cho mã native và font khi nén bằng LZMA. Bộ cài một ứng dụng Electron thường đã gần 100 MB, nên kích thước này không khớp với Electron.
- **Tỉ lệ giữa các nền tảng.** dmg universal (69 MB) lớn gần 2,6 lần exe (26 MB). Bản universal chứa mã máy cho hai kiến trúc, nên nếu phần lớn dung lượng là mã máy thì sẽ có chênh lệch như vậy. Nếu phần lớn là tài nguyên web dùng chung (kiểu Tauri), tỉ lệ sẽ gần 1:1. Như vậy dữ liệu nghiêng về ứng dụng native.
- **So với ArtCraft.** GridCraft (chỉ có bảng tính, Rust, egui) có bộ cài 40 MB. CHITUP gom 4 phân hệ vào 26 MB, nên nhiều khả năng họ đóng gói ít font hơn và dùng bộ cài nén mạnh.
- **Có phải đổi tên từ sản phẩm khác không.** Gần như chắc chắn không phải đổi tên từ WPS hay ONLYOFFICE Desktop: hai sản phẩm đó có bộ cài từ 286 MB trở lên. Nếu dùng mã ONLYOFFICE thì phải công bố mã theo AGPL, mà tôi không thấy có. Khả năng CHITUP dựa trên mã ArtCraft là thấp, vì bài istar mô tả tính năng chỉ khoảng một tuần sau khi các repo ArtCraft ra đời, nhưng không loại trừ được.
- **Đánh giá chung về độ tin cậy.** Các tuyên bố về độ tương thích ("trọn vẹn", "đúng từng khung hình") chưa có bằng chứng độc lập. Với một sản phẩm ở phiên bản 0.7, nên hoài nghi.

## 3. Các phương án kiến trúc

| Phương án | Ưu | Nhược | Kích thước bộ cài ước tính | Công sức [Đoán] | Rủi ro |
|---|---|---|---|---|---|
| (a) Lõi Rust native, tự làm layout và render (giống ArtCraft) | Toàn quyền sở hữu; nhẹ (GridCraft 40 MB); nhanh; một codebase cho cả CLI, MCP và web | Phải tự xây layout kiểu Word, IME, in ấn, hỗ trợ tiếp cận; đội HST mạnh C++ chứ chưa mạnh Rust | 25–60 MB cho 4 phân hệ | Rất cao: 60–150 người-tháng để có MVP 4 phân hệ | Cao về độ tương thích tệp |
| (b) Engine TS/WASM trong Tauri hoặc Electron (giống ONLYOFFICE, Univer) | Làm giao diện nhanh; lấy được phần lõi Apache của Univer; dễ ra bản web | Electron nặng hơn 100 MB; Tauri phụ thuộc WebView của hệ điều hành (WebKitGTK trên Linux, thường gặp lỗi); layout Word bằng JS khó tối ưu; XLSX import của Univer không mở mã | Tauri 15–40 MB; Electron 100–200 MB | Cao | Trung bình–cao; IME trong canvas khó |
| (c) Lõi Rust biên dịch sang WASM + giao diện web | Lõi dùng chung cho desktop, web và máy chủ; giao diện viết nhanh | Hai ngôn ngữ, ranh giới giữa JS và WASM tốn chi phí; vẫn cần WebView | 20–50 MB | Cao | Trung bình |
| (d1) Dựa trên engine giấy phép mở dễ dãi (IronCalc, GridCraft, WordCraft, typst/parley/krilla) | Tiết kiệm có thể 30–50 % công sức **[Đoán]**; được đóng mã; Apache có điều khoản cấp bằng sáng chế | Các engine còn non; ArtCraft quá mới và mã do AI viết với chất lượng chưa được kiểm chứng; phải fork và tự bảo trì | Như (a) | Trung bình–cao | Trung bình; phụ thuộc vào thượng nguồn |
| (d2) Dựa trên engine copyleft (ONLYOFFICE AGPL, LibreOffice MPL) | Độ tương thích cao nhất ngay từ đầu | AGPL buộc công bố mã, và điều khoản logo §7 đang bị tranh chấp ([FSF](https://linuxiac.com/fsf-says-onlyoffice-cannot-use-agpl-to-restrict-forks/)), nên không đạt mục tiêu sở hữu; MPL thì chính là tình trạng hiện tại | 280–400 MB | Thấp | Pháp lý (AGPL) |
| (e) Giữ LibreOffice, thay dần từng module | Không làm gián đoạn khách hàng; tận dụng 438 bản vá và đội hiện có; tệp mới viết hoàn toàn có thể giữ đóng mã theo MPL | Không giảm được kích thước; vẫn phụ thuộc lõi 8,5 triệu dòng; lõi C++ khó thay "từng phần" vì gắn chặt với UNO/VCL | 300–400 MB | Thấp–trung bình | Thấp |

**Xếp hạng cho HST:**
1. **(e) cho sản phẩm hiện tại, cộng (a)+(c) cho lõi mới.** Lõi mới là Rust, có giao diện native riêng, và bảo đảm biên dịch được sang WASM ngay từ đầu.
2. **(d1) làm kho linh kiện.** Dùng typst, parley, harfrust, krilla, vello, AccessKit. Với IronCalc và GridCraft, chỉ fork sau khi đã đo độ đúng trên bộ tệp mẫu của HST.
3. **(b) chỉ khi ưu tiên số một là bản web.**
4. **(d2-AGPL) loại.**

## 4. Những phần khó, kèm thành phần mã nguồn mở có sẵn

| Phần khó | Vì sao khó | Thành phần có sẵn (giấy phép) | Còn thiếu |
|---|---|---|---|
| Layout tương thích Word | Word không công bố thuật toán dàn trang; đặc tả ECMA-376 dài hàng nghìn trang ([ECMA-376](https://ecma-international.org/publications-and-standards/standards/ecma-376/)); các ghi chú riêng của Word nằm trong [MS-OI29500](https://learn.microsoft.com/en-us/openspecs/office_standards/ms-oi29500/1fd4a662-8623-49c0-82f0-18fa91b413b8). Danh sách thiếu sót của WordCraft vẫn còn mở các mục về phân trang, bảng nổi, lưới bảng ([gaps.md](https://github.com/storytold/wordcraft/blob/main/docs/gaps.md)) | harfrust/rustybuzz (MIT) cho shaping; parley, cosmic-text (MIT/Apache); wordcraft-layout (Apache) | Phân trang, đối tượng nổi, chú thích cuối trang, bảng chia qua nhiều trang theo đúng cách Word làm |
| Dấu tiếng Việt | Dấu kết hợp, dấu chồng (ví dụ "ệ", "ở"), NFC/NFD, font cũ | Shaping GPOS/mark của harfrust **[Đoán: đủ dùng]** | Kiểm thử bằng bộ font VN thực tế; phải test các bộ gõ (xem dòng IME) |
| Nhập/xuất DOCX/XLSX/PPTX | Đặc tả lớn; muốn round-trip thì phải giữ được cả những phần chưa hiểu | docx-rs, umya-spreadsheet, calamine, rust_xlsxwriter (MIT/Apache); excelize (BSD) | PPTX trên Rust còn yếu; DeckCraft (Apache) mới alpha |
| Engine công thức | Khoảng 500 hàm, mảng động, xử lý lỗi, ngày tháng 1900, độ chính xác số thực | IronCalc (MIT/Apache, mảng mới nằm trong lộ trình); GridCraft calc (Apache, có mảng động) | Kiểm thử so sánh trên tệp thật; HST đã có module mảng động trên LibreOffice, có thể dùng làm oracle để so kết quả |
| Biểu đồ | Mô hình biểu đồ của OOXML (c:chart) rất rộng | gridcraft `chart` (Apache) | Độ trung thực của biểu đồ; nhiều loại biểu đồ |
| Công thức toán (OMML, MathType) | Hiện chưa có engine OMML Rust trưởng thành | MathML/LaTeX: typst math (Apache); MTEF có đặc tả công khai ([Wiris MTEF v5](https://docs.wiris.com/en_US/mathtype-mtef-v5-mathtype-40-and-later)); HST đã có bộ đọc MathType riêng | Bộ dàn trang OMML phải tự viết |
| Xuất và ký PDF | Ký PAdES, ký gia tăng, token USB | krilla (xuất PDF, PDF/A, PDF/UA; **không ký**); lopdf (sửa cấu trúc); hayro (render) | Ký số: phải tự viết trên các crate mật mã + PKCS#11/CNG **[Đoán]** |
| In ấn | Mỗi hệ điều hành một API in | [winprint.rs](https://github.com/storytold/winprint.rs); WordCraft có craft-print | Hộp thoại in, xếp n trang trên một tờ, in hai mặt |
| Hỗ trợ tiếp cận | Giao diện vẽ trên canvas không có cây truy cập sẵn; Google Docs phải duy trì một "DOM phụ" ([The New Stack](https://thenewstack.io/google-docs-switches-to-canvas-rendering-sidelining-the-dom/)) | AccessKit (MIT/Apache) | Phải tự ánh xạ mô hình tài liệu sang cây truy cập |
| Bộ gõ tiếng Việt | Unikey, EVKey, OpenKey xoá-rồi-gõ-lại bằng backspace, nên nhiều trình soạn tự vẽ bị mất hoặc nhân đôi ký tự ([ví dụ 1](https://claudeissues.com/issue/33891-bug-vietnamese-ime-input-doubles-characters-on-windows-x08-bs-not-handled-only-x), [ví dụ 2](https://forum.nocobase.com/t/possible-ime-bug-vietnamese-typing-issue-with-unikey-in-nocobase-v2-0-8-form-inputs-worked-correctly-in-v1/12578)) | winit/egui có hỗ trợ IME preedit | Cần ma trận test: Unikey/EVKey/OpenKey × Telex/VNI × Windows/macOS/ibus-bamboo. Đây là cổng chặn bắt buộc |
| Định dạng cũ (.doc/.xls/.ppt, TCVN3/VNI) | Định dạng nhị phân phức tạp | Đặc tả MS-DOC/XLS/PPT được cấp theo Open Specification Promise ([Microsoft](https://learn.microsoft.com/en-us/archive/blogs/walzenbach/microsoft-office-binary-doc-xls-ppt-file-formats-available-for-everybody)); calamine đọc .xls; WordCraft mở được .doc | .ppt; bảng chuyển mã TCVN3/VNI dễ tự viết lại (HST đã có) |

**Ước lượng kích thước mã [Đoán].** GitHub đo WordCraft có 15,2 MB mã Rust và GridCraft 11,5 MB. Quy ra khoảng 300–400 nghìn dòng mỗi ứng dụng, tức khoảng 1/20 lõi LibreOffice.

## 5. Lộ trình cho đội 3–8 dev cộng AI agent

Toàn bộ thời gian và chi phí trong mục này là **[Đoán]**. Cách tính dựa trên tốc độ quan sát được ở ArtCraft: lên alpha khoảng 50–60 % trong khoảng 6 tuần, với hàng nghìn commit chủ yếu do AI viết. Tôi nhân thêm hệ số cho một đội nhỏ cần chất lượng sản xuất.

| Giai đoạn | Phạm vi | Thời gian | Nhân lực | Go/No-go cuối giai đoạn |
|---|---|---|---|---|
| G0 – Nền móng (0–3 tháng) | Bộ tệp mẫu VN (công văn NĐ30, sổ kế toán, đề thi có MathType, bài giảng PPTX); khung so sánh tự động với LibreOffice và Word (render ra PDF rồi diff ảnh); chọn stack; thử nghiệm IME tiếng Việt trên egui/winit; quy trình clean-room | 3 tháng | 3–4 dev | IME Unikey/EVKey không mất ký tự trên cả 3 hệ điều hành; nền giao diện đã chọn render được tiếng Việt đúng |
| G1 – HST PDF (3–9 tháng) | Xem, gộp/tách, ký số với token VN, chữ ký tay, mật khẩu | 6 tháng | 2–3 dev | Chữ ký được Adobe và công cụ kiểm tra chữ ký của VN xác nhận hợp lệ; mở được 1000 trang trong 2 giây |
| G2 – HST Sheets MVP (3–15 tháng, chạy song song) | XLSX round-trip; khoảng 300 hàm phổ biến; mảng động; định dạng, lọc, sắp xếp, biểu đồ cơ bản; in | 12 tháng | 3–4 dev | Từ 98 % trở lên số ô khớp giá trị với Excel trên bộ mẫu; ít nhất 95 % tệp mở rồi lưu không mất dữ liệu |
| G3 – HST Slides (12–24 tháng) | PPTX: xem, trình chiếu, sửa cơ bản | 12 tháng | 2–3 dev | Từ 90 % trở lên số slide trong bộ mẫu khác ảnh dưới ngưỡng đặt trước |
| G4 – HST Writer (12–36 tháng) | DOCX: đoạn, kiểu, bảng, đầu/chân trang, chú thích, mục lục, NĐ30, OMML/MathType, theo dõi thay đổi | 24 tháng trở lên | 4–5 dev | Số trang khớp Word trên ít nhất 95 % công văn mẫu; round-trip DOCX không làm hỏng tệp |
| Chạy song song | Bộ cài HST Office (LibreOffice) vẫn phát hành; ứng dụng mới cài cạnh, người dùng tự chọn ứng dụng mặc định cho từng loại tệp; có đo đạc từ xa nếu người dùng đồng ý | Suốt quá trình | — | Chỉ đổi ứng dụng mặc định sang lõi mới khi tỉ lệ báo lỗi tệp không cao hơn LibreOffice |

- **MVP "đủ cho cơ quan và trường học VN".** Gồm: công văn NĐ30, chuyển mã TCVN3/VNI, bảng lương và sổ sách XLSX, giáo án PPTX, công thức toán, ký số PDF, xuất PDF/A. Không gồm: macro VBA, cộng tác thời gian thực, cơ sở dữ liệu kiểu Base, ODF đầy đủ.
- **Chi phí [Đoán].** Khoảng 120–250 người-tháng tới khi có đủ 4 ứng dụng ở mức MVP. Nếu chi phí đầy đủ cho một dev ở VN là 35–70 triệu đồng mỗi tháng, tổng vào khoảng **4–18 tỉ đồng**, chưa tính chi phí AI agent (khoảng vài chục tới vài trăm triệu đồng mỗi năm).

## 6. Giấy phép và sở hữu trí tuệ

- **Dùng được trong mã đóng.**
  - Được: MIT, Apache-2.0, BSD. Gồm IronCalc, Univer core, typst, parley, harfrust, krilla, vello, egui, AccessKit, docx-rs, calamine, excelize và bộ ArtCraft. Cần kèm thông báo giấy phép. Nên dùng scancode-toolkit để kiểm kê ([scancode](https://github.com/aboutcode-org/scancode-toolkit)).
  - Được, với điều kiện: MPL-2.0 (LibreOffice). Phần đã sửa trong tệp MPL phải công bố mã; tệp mới hoàn toàn thì không bắt buộc ([MPL FAQ](https://www.mozilla.org/en-US/MPL/2.0/FAQ/)).
  - Không được: AGPL (ONLYOFFICE, Euro-Office); GPL (Calligra, AbiWord, Gnumeric); HyperFormula, trừ khi mua bản thương mại.
- **Clean-room.** Đội HST đã đọc mã LibreOffice. Vì LibreOffice là MPL chứ không phải GPL, việc đọc mã không bị cấm. Rủi ro nằm ở chỗ chép nguyên văn hoặc chép gần nguyên văn mã MPL vào tệp đóng. Đề xuất:
  1. Không cho AI agent dùng mã LibreOffice làm ngữ cảnh khi viết lõi mới.
  2. Chỉ dùng đặc tả công khai (ECMA-376, MS-OI29500, MS-DOC/XLS/PPT theo OSP, MTEF) và hành vi quan sát được.
  3. Ghi lại nguồn gốc của từng module và quét trùng mã trước mỗi bản phát hành.
  4. Tách riêng người viết đặc tả và người cài đặt cho các bộ lọc nhạy cảm, theo mô hình clean-room kinh điển ([Wikipedia](https://en.wikipedia.org/wiki/Clean-room_design)).
- **Mã do AI viết.** Theo Cục Bản quyền Hoa Kỳ (01/2025), phần do AI tự sinh mà không có đóng góp sáng tạo đủ của con người thì không được bảo hộ bản quyền ([USCO Part 2](https://www.copyright.gov/ai/Copyright-and-Artificial-Intelligence-Part-2-Copyrightability-Report.pdf)). Hệ quả là lợi thế "sở hữu mã" sẽ yếu đi nếu gần như toàn bộ mã do AI viết. Tôi chưa tìm thấy hướng dẫn tương ứng theo luật Việt Nam; đây là câu hỏi mở.
- **Nhãn hiệu.**
  - Khi còn dùng lõi LibreOffice, chỉ được nói là "dựa trên LibreOffice", không dùng logo hay tên LibreOffice làm tên sản phẩm ([chính sách TDF, bản lưu 2021](https://webcf.waybackmachine.org/web/20211020003559/https://wiki.documentfoundation.org/TradeMark_Policy)).
  - Khi chuyển sang lõi mới thì không còn ràng buộc này.
  - Với giao diện ribbon: bằng sáng chế Backstage US 8,201,103 còn hiệu lực tới khoảng 06/2029, chỉ tại Hoa Kỳ ([Google Patents](https://patents.google.com/patent/US8201103B2/en)). Không ảnh hưởng nếu chỉ bán ở VN, nhưng cần lưu ý nếu xuất khẩu.

## 7. Khuyến nghị cuối

1. **Quý tới.** Giữ HST Office (LibreOffice) làm sản phẩm. Dồn mọi mã HST mới vào tệp mới (Python extension, module MathType, mảng động, ribbon) để những phần đó đóng mã được. Lập bộ tệp mẫu VN cùng khung so sánh tự động, vì đây là tài sản quyết định cho mọi phương án.
2. **Lõi mới.** Rust, giao diện native (egui hoặc tương đương), bảo đảm biên dịch được sang WASM. Bắt đầu bằng **HST PDF**, sau đó tới **HST Sheets**. Dùng IronCalc và GridCraft làm điểm so sánh và nguồn fork tuỳ chọn, chỉ fork sau khi đã đo trên bộ mẫu.
3. **Không dùng ONLYOFFICE hay Euro-Office.** Lý do: AGPL và tranh chấp điều khoản §7.
4. **Tải CHITUP vào máy ảo cô lập để phân tích tĩnh**, khi được chủ dự án cho phép. Cần xem: danh sách DLL, chuỗi panic của Rust, tệp giấy phép bên thứ ba, và chạy thử trên bộ tệp mẫu. Đây là cách duy nhất để biết họ thực sự dùng gì.

## 8. Câu hỏi mở cần kiểm chứng tiếp (ưu tiên giảm dần)

1. CHITUP thực sự dựng bằng gì (Rust hay C++? có dùng thư viện mã mở nào? có thành phần GPL hay AGPL không?), và độ tương thích thật trên bộ mẫu VN. Cần phân tích tĩnh trong máy ảo.
2. Nền giao diện Rust (egui/winit) có chạy đúng với Unikey, EVKey, OpenKey (Telex/VNI) trên Windows qua TSF hay không. Đây là điều kiện tiên quyết; nếu không đạt thì phải đổi nền giao diện.
3. Chất lượng thật của mã ArtCraft (do AI viết, mới khoảng 6 tuần tuổi), cũng như khả năng họ đổi giấy phép hoặc bỏ dự án. Có nên fork GridCraft hay WordCraft không?
4. Vị thế pháp lý của mã do AI sinh theo luật Việt Nam (Luật SHTT sửa đổi 131/2025/QH15), và hệ quả đối với mục tiêu "sở hữu mã 100 %".
5. Tỉ lệ thực tế người dùng HST cần .doc, .xls, .ppt, ODF và macro. Con số này quyết định phạm vi MVP và thời điểm có thể thay LibreOffice.

## Giới hạn của nghiên cứu này

- Tôi không tải về và không chạy bất kỳ bộ cài nào. Kích thước lấy từ HEAD request và trang chính thức.
- voz.vn chặn truy cập tự động, và Wayback Machine đang tạm ngừng, nên không có đánh giá độc lập về CHITUP.
- Zoho và Microsoft 365 web không công bố kiến trúc render.
- Các ước lượng công sức và chi phí chưa được kiểm chứng bằng dữ liệu dự án thực của HST.
