# Audit UX/UI ribbon HST Office (Writer, Sheets, Slides, Draw, HST PDF)

**Kết luận.** Khung ribbon của HST đã đúng với thói quen người dùng: tên thẻ, thứ tự thẻ và chữ phím Alt của thẻ trùng với bộ ứng dụng văn phòng phổ biến mà người dùng đã quen. Phần gây cảm giác "khó dùng" nằm ở bên trong thẻ: lệnh dùng nhiều bị thu thành nút "Tên nhóm ▾" ngay cả khi cửa sổ rộng 1920 px, lệnh hiếm dùng lại chiếm chỗ lớn, nhiều nút chỉ là biểu tượng không tên, và ô "Tìm tính năng" không hiểu các từ người dùng hay gõ. Tiện ích riêng cho người Việt (văn bản hành chính, tiền đồng, đọc số thành chữ) đang nằm ở thẻ cuối cùng mang tên "Phần mở rộng". Phần lớn việc sửa là đổi nhãn, đổi thứ tự thu gọn và chuyển chỗ lệnh; không cần viết tính năng mới.

Bản kiểm tra: `rc/1.0.2-batch4` (d071caad9a), gói `.deb` Linux dựng tại máy, chạy thật dưới Xvfb, giao diện tiếng Việt, hồ sơ mới, ở 1920, 1485, 1366 và 1100 px. Có 314 ảnh trong `ribbon-ux-audit-261113/shots/`, 26 ảnh ghép theo thẻ trong `ribbon-ux-audit-261113/overview/`, ba bản phác thảo trong `ribbon-ux-audit-261113/mockups/`. Trong báo cáo, mọi đường dẫn ảnh dạng `overview/…`, `shots/…`, `mockups/…` đều tính từ thư mục `ribbon-ux-audit-261113/` nằm cạnh tệp này. Giới hạn của lượt kiểm tra ghi ở mục 13.

Quy ước: **P0** phải sửa trước khi phát hành 1.0.2; **P1** nên có trong 1.0.2 hoặc 1.0.3; **P2** làm sau. Công sức **S** dưới 1 ngày, **M** 2–4 ngày, **L** từ 1 tuần.

## 1. Tóm tắt điều hành

### 10 vấn đề lớn nhất

1. **Nhóm bị thu thành nút dù còn thừa chỗ, kể cả ở 1920 px.** Ví dụ: Writer "Trang đầu" có "Công cụ ▾" (che ba tiện ích tiếng Việt); Writer "Xem lại" có "Theo dõi thay đổi ▾" và "Thay đổi ▾"; Sheets "Dữ liệu" có bốn nhóm cuối đều là nút; Slides "Chèn" có bốn nhóm là nút. Ảnh: `overview/writer-1920-bo-cuc_tham-khao_gui-thu_xem-lai.png`, `overview/sheets-1920-a.png`, `overview/slides-1920-a.png`.
2. **Thứ tự thu gọn không theo mức độ dùng.** Ở 1485 px, Writer "Chèn" thu "Minh họa ▾" (mất nút Ảnh, Biểu đồ) nhưng giữ nút lớn "Phần mở rộng" và "Nhạc". Ở 1100 px, Sheets "Dữ liệu" thu "Sắp xếp & lọc ▾" nhưng giữ "Dự báo". Ở 1366 px, Slides "Chèn" thu "Trang chiếu ▾" (mất "Trang chiếu mới").
3. **"Cố định ngăn" của Sheets lúc có lúc không.** Thẻ "Xem" ở 1920 và 1485 px giấu nó trong "Cửa sổ ▾", ở 1366 px lại hiện. Đây là lệnh dùng hằng ngày.
4. **Tiện ích cho người Việt khó thấy.** Chúng nằm ở thẻ cuối tên "Phần mở rộng" (tên gợi ý tiện ích cài thêm), và ở nút "Công cụ ▾" phải bấm hai lần.
5. **Ô "Tìm tính năng" bỏ sót từ khóa phổ biến.** Gõ không dấu thì tìm được, nhưng "le trang", "gop o", "xoa trung", "trang chieu moi", "pivot", "freeze", "vlookup", "margin", "word count" đều không ra lệnh nào. Kết quả ghi đường dẫn của thanh trình đơn cổ điển (ví dụ "Chèn ▸ Mục lục và chỉ mục ▸ Mục lục") trong khi người dùng đang nhìn ribbon (lệnh ở thẻ "Tham khảo").
6. **Thiếu chỗ quen thuộc cho lệnh dùng nhiều.** Writer và Slides không có nhóm "Chỉnh sửa" (Tìm, Thay thế, Chọn) trên "Trang đầu". Sheets để "Sắp xếp", "Lọc" trong "Công cụ ▾". Sheets "Bố trí trang" không có nút Lề, Hướng giấy, Khổ giấy.
7. **Nhiều cụm biểu tượng không tên.** Sheets "Trang đầu": nhóm "Ô" có 8 biểu tượng giống nhau, "Ngắt dòng" và "Gộp ô" là hai biểu tượng nhỏ. Slides "Trang đầu": "Trang chiếu mới" mất chữ từ 1485 px. Writer "Bố trí bảng": hơn 10 biểu tượng liền nhau.
8. **Thẻ "Chuyển tiếp" và "Hoạt hình" của Slides gần như trống.** Mỗi thẻ có một thư viện hiện 2 ô và 1–2 nút; không có thời lượng, "Áp dụng cho tất cả", xem trước. Thư viện chủ đề ở "Thiết kế" bị cắt mất nửa trên và mang tên tiếng Anh (Rainbow, Ocean, Beach).
9. **Khái niệm riêng của LibreOffice lộ ra ribbon.** "Trình đơn neo", "Đổ bóng trường", "Ranh giới bảng (không dùng nữa)", "Đường trợ giúp khi di chuyển", "Chèn đối tượng OLE", "Basic", "Luồng", "Nhà cung cấp dữ liệu", "Chế độ điền", "Nâng cấp phác thảo", "Cơ sở dữ liệu thư tịch"; trong Sheets, nút lớn đầu tiên của thẻ "Định dạng ảnh" là "Gán vĩ lệnh".
10. **Thuật ngữ chưa thống nhất.** "Trộn thư" và "phối thư" cùng trên một thẻ; "Macro", "Vĩ lệnh" và "Basic"; "Chú thích" và "bình luận"; "trang cái" và "mẫu"; "Hoạt hình" và "Hoạt ảnh"; "Căn" và "Canh"; "Tô & viền" và "Tô đầy và viền"; "Phụ đề" dùng cho chú thích hình.

### 10 việc làm nhanh (mỗi việc dưới 1 ngày, không đụng cấu trúc)

1. Bổ sung từ khóa cho ô Tìm tính năng: tên tiếng Anh quen thuộc, từ đồng nghĩa tiếng Việt và tên hàm (danh sách ở mục 8.5).
2. Đổi khoảng 40 nhãn theo bảng thuật ngữ ở mục 10 (chỉ sửa tệp dịch).
3. Bỏ nhóm "Phần mở rộng" khỏi thẻ "Chèn" của Writer và Sheets; đổi nút "Nhạc" thành "Âm thanh và video".
4. Ẩn "Ranh giới bảng (không dùng nữa)", "Chế độ điền", "Xáo trộn", "Nâng cấp phác thảo", "Đường trợ giúp khi di chuyển" khỏi ribbon (vẫn tìm được bằng Alt+Q).
5. Thêm biểu tượng cho "Báo lỗi", "Kiểm tra cập nhật" (thẻ "Trợ giúp") và "Mở ngăn Kiểm tra trợ năng"; rút nhãn sau thành "Kiểm tra trợ năng".
6. Đặt tên ngắn cho các ô trong thư viện kiểu của Writer ("Thường", "Nội dung", "Tiêu đề 1"…), để ô đầu không xuống 3 dòng.
7. Dịch tên chủ đề của Slides (Rainbow → "Cầu vồng"…) và sửa chiều cao thư viện chủ đề đang bị cắt.
8. Sửa nút "Ký số" của HST PDF bị cắt mép phải ở 1100 px.
9. Đổi chữ phím Alt trong Sheets cho đúng thói quen: Gộp ô = M, Ngắt dòng = W, Phần trăm = P; thay các chữ tự sinh Y1–Y9.
10. Thêm vào hộp chào mừng và "Mẹo trong ngày" một dòng: "Không thấy lệnh? Nhấn Alt+Q rồi gõ tên lệnh, không cần dấu."

## 2. Vấn đề chung của mọi ứng dụng

| Hiện trạng | Người dùng mong đợi | Đề xuất | Ưu tiên | Công sức |
|---|---|---|---|---|
| Nhóm vẫn là nút "Tên nhóm ▾" khi cửa sổ rộng và còn chỗ trống (danh sách ở mục 1, điểm 1 và 3). | Cửa sổ rộng thì thấy đủ lệnh. | Sửa bước "mở lại" của bộ co giãn: khi còn chỗ, mở lại nhóm theo thứ tự ưu tiên cho tới khi hết chỗ. Thêm kiểm thử: ở 1920 px không thẻ nào còn nút nhóm. | P0 | M |
| Thẻ không có kịch bản thu gọn riêng thì thu từ phải sang trái, nên nhóm dùng nhiều bị thu trước nhóm hiếm dùng. | Lệnh dùng nhiều còn lại sau cùng. | Khai báo mức ưu tiên cho từng nhóm của mọi thẻ trong `data/ribbon/scaling-ladders.json` (đề xuất thứ tự cho từng thẻ ở các bảng dưới). | P0 | M |
| Còn khối nút cuối thẻ ở Writer "Tham khảo", "Xem"; Sheets "Bố trí trang"; Slides "Thiết kế", "Trình chiếu", "Xem lại"; các thẻ ngữ cảnh ("Bố trí bảng ▾", "Sửa ▾", "3D ▾"). Nhiều thẻ có thêm một mũi tên "▾" nhỏ không tên ở mép phải. | Không có nút trùng tên thẻ. | Làm tiếp bước 2 đã duyệt: chuyển lệnh "chỉ ở đây" vào nhóm rồi bỏ khối. Mũi tên nhỏ chỉ hiện khi thật sự có lệnh bị tràn. | P1 | M |
| Banner đổi bề ngang theo từng thẻ (260 đến khoảng 340 px), nên nhảy khi chuyển thẻ. | Phần bên phải đứng yên. | Tính bề ngang banner theo thẻ rộng nhất của ứng dụng ở độ rộng cửa sổ hiện tại, dùng chung cho mọi thẻ. Vẫn giữ quy tắc co giãn 260–360 px đã duyệt. | P2 | S |
| Tên nhóm nằm ở độ cao khác nhau giữa các thẻ: ở thẻ "Thiết kế" của Writer tên nhóm cao hơn 16 px so với "Trang đầu"; các thẻ khác lệch nhau 2–9 px. | Hàng tên nhóm thẳng một đường. | Cho mọi thẻ cùng chiều cao thân nhóm. | P2 | S |
| Thẻ ngữ cảnh (bảng, ảnh, biểu đồ) hiện ở cuối hàng, cùng màu với thẻ thường. Khi chọn đối tượng bằng lệnh tự động, thẻ không tự mở (chỉ thẻ đầu trang/chân trang tự mở). | Thẻ ngữ cảnh nổi bật và mở ra khi vừa chèn hoặc bấm đúp đối tượng. | Tô màu nhấn cho tên thẻ ngữ cảnh. Tự mở thẻ khi vừa chèn đối tượng và khi bấm đúp. Cần thử lại bằng chuột thật trước khi sửa. | P1 | M |
| Chú giải nút chỉ có tên và phím tắt ("Sao chép (Ctrl+C)"). | Chú giải có một câu giải thích. | Viết chú giải hai dòng cho khoảng 40 lệnh dùng nhiều nhất của mỗi ứng dụng: tên, phím tắt, một câu công dụng. | P2 | M |
| Tiện ích tiếng Việt nằm ở thẻ cuối "Phần mở rộng", lẫn với macro, điều khiển biểu mẫu, XML. | Có chỗ dễ thấy, tên dễ hiểu. | Đổi tên thẻ thành "Tiện ích", đặt nhóm tiện ích tiếng Việt lên đầu, dồn macro/điều khiển/XML vào một nhóm "Nhà phát triển" ở cuối thẻ. Đồng thời đưa lệnh chủ chốt lên "Trang đầu" (Writer) và nhóm "Số" (Sheets). Xem câu hỏi 1. | P1 | M |
| "Văn bản hành chính" có trên thẻ cuối của Sheets, Slides và Draw; bấm vào sẽ tạo tài liệu Writer. | Lệnh trên thẻ tác động vào tài liệu đang mở. | Giữ theo quyết định đã có, nhưng đổi nhãn ở ba ứng dụng này thành "Văn bản hành chính mới" để người dùng biết nó mở tài liệu khác. | P2 | S |

## 3. HST Writer

Ảnh: `overview/writer-1920-*.png`, `writer-1485-a.png`, `writer-1485-b.png`, `writer-1366-*.png`, `writer-1100.png`; từng thẻ ở `shots/writer-w{độ rộng}-NN-*.png`. Phác thảo: `mockups/01-writer-trang-dau.png`, `mockups/02-writer-chen.png`.

| Thẻ | Hiện trạng | Người dùng mong đợi | Đề xuất | Ưu tiên | Công sức |
|---|---|---|---|---|---|
| Trang đầu | Nhóm: Bảng tạm, Phông chữ, Đoạn văn, Kiểu, rồi nút "Công cụ ▾" (ở mọi độ rộng). "Tìm và thay thế", "Chọn tất cả" là hai biểu tượng nhỏ trong nhóm "Đoạn văn". | Nhóm "Chỉnh sửa" ở cuối thẻ với Tìm, Thay thế, Chọn. | Thêm nhóm "Chỉnh sửa". Bỏ "Công cụ ▾", thay bằng nhóm có tên "Tiện ích Việt": Văn bản hành chính (nút lớn), Chuyển mã Unicode, Đọc số thành chữ. | P0 | M |
| Trang đầu | Thư viện kiểu hiện 4 ô ở 1920 px, 2 ô ở 1485 px, 1 ô ở 1366 px; ô đầu ghi "Kiểu dáng đoạn văn mặc định" trên 3 dòng. | Thấy ngay Thường, Tiêu đề 1, Tiêu đề 2. | Dùng tên hiển thị ngắn trong thư viện; ở 1366 px vẫn giữ tối thiểu 3 ô. | P1 | S |
| Trang đầu | Từ 1485 px, "Cắt", "Sao chép", "Sao chép định dạng" mất chữ. Nút "Dán" có mũi tên rất nhỏ; "Dán đặc biệt" là biểu tượng riêng không tên. | Nút "Dán ▾" mở các kiểu dán. | Gộp "Dán đặc biệt" và "Chỉ dán văn bản" vào mũi tên của nút Dán. Giữ chữ Cắt, Sao chép tới 1366 px. | P1 | S |
| Trang đầu | Ở 1100 px nhóm "Đoạn văn" thu thành nút, mất căn lề và gạch đầu dòng. | Căn lề luôn thấy. | Thu "Kiểu" và "Tiện ích Việt" trước; giữ hàng căn lề của "Đoạn văn". | P1 | S |
| Chèn | 9 nhóm. "Phần mở rộng" (một nút, trùng với thẻ cuối) và "Đa phương tiện" (một nút "Nhạc") chiếm hai ô lớn. "Minh họa" có 13 biểu tượng hình vẽ rời. Ở 1485 px "Minh họa", "Văn bản", "Ký hiệu" thành nút. Ở 1920 px "Văn bản ▾" vẫn là nút. | Ảnh, Hình dạng, Biểu đồ, Hộp văn bản, Số trang luôn thấy. | Theo phác thảo 02: bỏ nhóm "Phần mở rộng"; nhập "Âm thanh, video" vào "Minh họa"; gom hình vẽ vào một nút "Hình dạng ▾"; mở nhóm "Văn bản" với Hộp văn bản, Chữ nghệ thuật, Trường, Dòng chữ ký. | P0 | M |
| Chèn | "Tiêu đề trang", "Cột" trong nhóm "Trang"; "Liên kết lưu", "Siêu liên kết", "Đối tượng công thức". | "Trang bìa", "Thẻ đánh dấu", "Liên kết", "Công thức". | Đổi nhãn theo mục 10. Chuyển "Cột" về thẻ "Bố cục" (đã có "Cột trang" ở đó). | P1 | S |
| Thiết kế | Chỉ 4 nút: Chủ đề, Hình mờ, Kiểu dáng trang, Màu trang. Nhóm thấp hơn các thẻ khác. | Bộ định dạng tài liệu, Hình mờ, Màu trang, Viền trang. | Thêm "Viền trang" (đã có bản vá viền trang nghệ thuật). Đổi "Kiểu dáng trang" thành "Thiết lập trang". Nếu vẫn dưới 6 lệnh thì nhập thẻ này vào "Bố cục" ở 1.0.3 (câu hỏi 4). | P2 | S |
| Bố cục | "Cỡ trang", "Hướng giấy", "Lề trang", "Cột trang", "Ngắt trang", "Ngắt bằng tay", "Gạch nối từ", "Đánh số dòng"; bốn ô thụt lề/giãn cách không có nhãn; "Sắp xếp ▾" từ 1485 px. | Lề, Hướng, Kích cỡ, Cột, Ngắt; ô "Thụt lề: Trái/Phải", "Giãn cách: Trước/Sau" có chữ. | Đổi thứ tự thành Lề, Hướng giấy, Khổ giấy, Cột, Ngắt ▾. Thêm nhãn nhỏ "Thụt lề" và "Giãn cách" trên hai cột ô số. Trong "Lề ▾" thêm sẵn mục "Văn bản hành chính (trái 3 cm, phải 1,5 cm, trên dưới 2 cm)". | P1 | M |
| Tham khảo | "Chèn mục nhập chỉ mục", "Nâng cấp phác thảo" (luôn mờ), "Cơ sở dữ liệu thư tịch", nhóm "Phụ đề", khối cuối "Tham khảo ▾" với "Cập nhật tất cả". | Mục lục, Cập nhật mục lục, Chèn cước chú, Chèn trích dẫn, Chèn chú thích hình, Tham chiếu chéo. | Nhóm "Mục lục": Mục lục ▾, Cập nhật mục lục. Nhóm "Cước chú" giữ. Nhóm "Trích dẫn" theo kế hoạch trích dẫn HST (thay nhóm gốc). Nhóm "Chú thích hình, bảng": Chèn chú thích, Danh mục hình, Tham chiếu chéo. Chuyển "Cập nhật tất cả" vào nhóm "Mục lục", bỏ khối cuối. | P1 | M |
| Gửi thư | Nhóm tên "Bắt đầu phối thư" nhưng nút là "Trợ lý trộn thư", "Trộn thư". "Đổ bóng trường" đang bật sẵn. Ô số bản ghi không có nhãn. | Một tên gọi; các bước theo thứ tự trái sang phải. | Thống nhất "Trộn thư". Đổi "Đổ bóng trường" thành "Tô nền trường". Thêm nhãn "Bản ghi" cho ô số. Phần còn lại chờ thiết kế trộn thư mới; giữ thứ tự nhóm hiện có (Tạo, Bắt đầu, Chèn trường, Xem trước, Hoàn tất) vì đã đúng thói quen. | P1 | S |
| Xem lại | Ở 1920 px: "Theo dõi thay đổi ▾" và "Thay đổi ▾" là nút. Ở 1485 px thêm "Ngôn ngữ ▾", "Chú thích ▾". "Mở ngăn Kiểm tra trợ năng" không biểu tượng, chiếm 170 px. "Trộn" (gộp tài liệu). "Trả lời bình luận" cạnh "Chú thích". | Nút lớn "Theo dõi thay đổi", "Chấp nhận", "Từ chối", "Chú thích mới" luôn thấy; "Đếm từ" dễ thấy. | Ưu tiên giữ: Theo dõi thay đổi, Thay đổi, Chú thích, Soát lỗi. Thu trước: Trợ năng, Ngôn ngữ, So sánh, Bảo vệ. Thêm "Ký số" vào nhóm "Bảo vệ". Đổi nhãn theo mục 10. | P0 | M |
| Xem | "Xem chuẩn", "Khung xem web", "Xem trước bản in"; nhóm "Đối tượng" (Chọn, Đường trợ giúp khi di chuyển, Đính lưới); tên nhóm "Macro" trong khi nút là "Chạy vĩ lệnh"; khối cuối "Xem ▾". Ở 1366 px "Hiện ▾" bị thu trong khi "Đối tượng" và "Macro" còn nguyên. | Bố trí in, Bố trí web; Thước, Đường lưới, Ngăn dẫn hướng; Thu phóng 100%, Một trang, Bề rộng trang; Cửa sổ mới. | Bỏ nhóm "Đối tượng" (chuyển "Đính lưới" vào "Hiện ▾", bỏ hai lệnh kia). Ưu tiên giữ "Hiện" và "Thu phóng". Bỏ khối cuối. | P1 | S |
| Trợ giúp | 5 lệnh; "Báo lỗi", "Kiểm tra cập nhật" không biểu tượng. | Có thêm lối vào hướng dẫn nhanh. | Thêm biểu tượng. Thêm nút "Lệnh quen thuộc ở đâu?" mở trang hướng dẫn chuyển đổi, và nút "Phím tắt". | P1 | S |
| Phần mở rộng | 7 nhóm: Văn bản tiếng Việt, HASON TECH, Vĩ lệnh, Phần mở rộng, Điều khiển, Bảo vệ, Mẫu. Nhóm "Mẫu" chỉ có tên, không thấy nút. Nút "Basic" để tên tiếng Anh. | Tiện ích Việt ở chỗ dễ thấy. | Xem mục 2. Sửa nhóm "Mẫu" (hiện nút hoặc bỏ nhóm). Đổi "Basic" thành "Quản lý macro". Bỏ nhóm "Bảo vệ" trùng với "Xem lại". | P1 | S |
| Thiết kế bảng (ngữ cảnh) | 1 nút "Kiểu dáng bảng" và 4 biểu tượng. | Thư viện kiểu bảng, Tô nền, Viền. | Thêm thư viện kiểu bảng (6–8 mẫu), nút "Tô nền ▾", "Viền ▾" có chữ; các ô chọn "Hàng tiêu đề", "Hàng xen kẽ" nếu kiểu bảng hỗ trợ. | P2 | L |
| Bố trí bảng (ngữ cảnh) | Hơn 10 biểu tượng chèn/xóa/chọn không chữ; "Ranh giới bảng (không dùng nữa)"; "Xẻ bảng"; "Phụ đề"; khối cuối "Bố trí bảng ▾". | Chèn trên/dưới/trái/phải có chữ; Gộp ô, Tách ô, Tách bảng; Chiều cao, Độ rộng. | Bốn nút có chữ "Chèn lên trên", "Chèn xuống dưới", "Chèn bên trái", "Chèn bên phải"; "Xóa ▾"; "Chọn ▾". Ẩn "Ranh giới bảng". Đổi "Xẻ bảng" thành "Tách bảng". | P1 | M |
| Định dạng ảnh, Định dạng hình dạng (ngữ cảnh) | "Trình đơn neo", nhóm "Neo & cuộn", "Xén", "Phụ đề", ô "Vùng" không rõ nghĩa, khối "Sửa ▾", "3D ▾". | Cắt xén, Ngắt dòng văn bản ▾, Vị trí ▾, Đưa lên trước, Gửi ra sau, Xoay. | Gộp "Trình đơn neo" và các kiểu cuộn vào một nút "Ngắt dòng văn bản ▾". Đổi "Xén" thành "Cắt xén", "Vùng" thành "Tô nền". | P1 | M |
| Đầu trang & chân trang (ngữ cảnh) | Đầu trang, Chân trang, Số trang, Ảnh, Ngày, Trường, Văn bản mẫu, "Về đầu trang", "Tới chân trang", Kiểu dáng trang. Không có nút đóng. | Nút "Đóng đầu trang và chân trang"; ô chọn "Trang đầu khác". | Thêm nút lớn "Đóng" ở cuối thẻ (đưa con trỏ về thân văn bản). Thêm "Trang đầu khác", "Trang chẵn lẻ khác" (đã có trong hộp thoại kiểu trang). | P1 | M |

## 4. HST Sheets

Ảnh: `overview/sheets-1920-a.png`, `sheets-1920-b.png`, `sheets-1485.png`, `sheets-1366.png`, `sheets-1100.png`, `sheets-ctx.png`. Phác thảo: `mockups/03-sheets-trang-dau.png`.

| Thẻ | Hiện trạng | Người dùng mong đợi | Đề xuất | Ưu tiên | Công sức |
|---|---|---|---|---|---|
| Trang đầu | Nhóm "Chỉnh sửa" chỉ có Σ và hai biểu tượng. "Sắp xếp", "Lọc tự động" nằm trong "Công cụ ▾". "Tìm và thay thế" là biểu tượng trong nhóm "Căn chỉnh". | "Sắp xếp & lọc ▾" và "Tìm & chọn ▾" ở cuối thẻ. | Theo phác thảo 03: nhóm "Chỉnh sửa" gồm Tự tính tổng ▾, Điền ▾, Xóa ▾, Sắp xếp và lọc ▾, Tìm và chọn ▾. Bỏ "Công cụ ▾". | P0 | M |
| Trang đầu | "Ngắt dòng văn bản" và "Gộp và chỉnh giữa ô" là hai biểu tượng 16 px không chữ. | Hai nút có chữ. | Hiện chữ "Ngắt dòng", "Gộp và căn giữa ▾" từ 1485 px trở lên. | P0 | S |
| Trang đầu | Nhóm "Ô": 8 biểu tượng chèn/xóa hàng, cột, trang tính, không chữ. Từ 1485 px thành "Ô ▾". | Ba nút Chèn ▾, Xóa ▾, Định dạng ▾. | Thay bằng ba nút xổ có chữ. Trong "Định dạng ▾": chiều cao hàng, độ rộng cột, tự khớp, ẩn/hiện, đổi tên trang tính. | P1 | M |
| Trang đầu | Nhóm "Kiểu": "Có điều kiện ▾", "Kiểu ô ▾", "Kiểu dáng bảng" (mờ). Từ 1485 px thành "Kiểu ▾". | "Định dạng có điều kiện" luôn thấy. | Đổi nhãn "Định dạng có điều kiện". Giữ nút này tới 1366 px; thu "Ô" và "Bảng tạm" trước. | P1 | S |
| Trang đầu | Nhóm "Số": Tiền tệ, %, số, hàng nghìn, thêm/bớt số lẻ. Tiền đồng và ngày dd/mm/yyyy ở thẻ cuối. | Định dạng tiền Việt và ngày Việt ngay ở nhóm "Số". | Thêm nút "₫" (Định dạng tiền VND) và mục "Ngày dd/mm/yyyy" vào nhóm "Số". | P1 | S |
| Chèn | "Bảng tổng hợp" kèm "Cập nhật bảng tổng hợp", "Xóa bảng tổng hợp" (luôn mờ khi chưa chọn); nhóm "Phần mở rộng"; 13 biểu tượng hình vẽ; "Văn bản ▾" là nút ở 1920 px. | Bảng tổng hợp, Bảng, Ảnh, Hình dạng, Biểu đồ (cột, đường, tròn), Liên kết, Hộp văn bản, Đầu trang và chân trang. | Chuyển Cập nhật/Xóa bảng tổng hợp sang thẻ ngữ cảnh. Bỏ nhóm "Phần mở rộng". Một nút "Hình dạng ▾". Thêm ba nút loại biểu đồ hay dùng mở thẳng trình tạo biểu đồ với loại đã chọn. | P1 | M |
| Bố trí trang | "Chủ đề bảng tính", "Định dạng trang", "Đầu trang và chân trang", "Vùng in" kèm 3 biểu tượng, "Chèn Ngắt Hàng", "Chèn Ngắt Cột" (viết hoa sai), khối cuối "Bố trí trang ▾". Không có Lề, Hướng giấy, Khổ giấy, Co vừa trang. | Lề ▾, Hướng ▾, Kích cỡ ▾, Vùng in ▾, Ngắt ▾, In tiêu đề, Co vừa 1 trang. | Thêm nút xổ Lề, Hướng giấy, Khổ giấy (ghi vào kiểu trang hiện tại). Thêm "Co vừa một trang ngang". Gom "Vùng in ▾" và "Ngắt trang ▾" thành hai nút xổ. | P1 | L |
| Công thức | "Hàm", "Tổng", "Danh sách hàm"; "Xác định phạm vi", "Chèn phạm vi có tên hoặc biểu thức", "Tạo tên"; nhóm "Kiểm nghiệm công thức" với "Chế độ điền", "Theo vết tiền lệ"…; không có thư viện hàm theo loại. | Chèn hàm, Tự tính tổng, và các nút loại hàm: Tài chính, Logic, Văn bản, Ngày giờ, Tra cứu, Toán học. | Thêm 6 nút loại hàm mở trình chèn hàm đã lọc sẵn loại. Đổi nhãn theo mục 10. Bỏ "Chế độ điền". | P1 | M |
| Dữ liệu | Nhóm "Lấy dữ liệu" (Liên kết ngoài, Luồng, Nguồn XML, Nhà cung cấp dữ liệu…) chiếm 690 px. "Công cụ dữ liệu ▾", "Dự báo ▾", "Đại cương ▾", "Phân tích ▾" là nút ngay ở 1920 px. "Xáo trộn". "Trùng lặp", "Tính hợp lệ", "Kết hợp". | Sắp xếp, Lọc, Tách văn bản thành cột, Xóa trùng lặp, Xác thực dữ liệu, Nhóm, Tổng phụ luôn thấy; Nhập từ văn bản/CSV ở đầu. | "Lấy dữ liệu": một nút lớn "Từ văn bản/CSV" và nút xổ "Nguồn khác ▾". Ưu tiên giữ "Sắp xếp và lọc" và "Công cụ dữ liệu". Đặt "Chuyển thành số" (đang làm) vào "Công cụ dữ liệu" cạnh "Tách văn bản thành cột". Đổi "Dự báo" thành "Phân tích giả định", "Đại cương" thành "Nhóm và tổng phụ". | P0 | M |
| Xem lại | "Gạch nối từ" trong nhóm "Soát lỗi"; "Ghi lại", "Quản lý" cho theo dõi thay đổi; "Bảo vệ ▾" là nút ở 1920 px. | Bảo vệ trang tính, Bảo vệ sổ làm việc luôn thấy. | Mở nhóm "Bảo vệ" (2 nút có chữ). Đổi "Ghi lại" thành "Theo dõi thay đổi", "Quản lý" thành "Chấp nhận/Từ chối". Bỏ "Gạch nối từ" khỏi thẻ. | P1 | S |
| Xem | "Cố định ngăn", "Phân chia cửa sổ", "Ẩn/Hiện trang tính" nằm trong "Cửa sổ ▾" ở 1920 và 1485 px, hiện ra ở 1366 px. Nhóm "Hiện" có 9 nút bật/tắt. | "Cố định ngăn ▾" là nút lớn luôn thấy. | "Cửa sổ" là nhóm ưu tiên cao nhất của thẻ; "Hiện" thu trước. "Cố định ngăn ▾" gồm: tại ô đang chọn, hàng đầu, cột đầu, bỏ cố định. | P0 | S |
| Phần mở rộng | 9 nhóm; tiện ích Việt có biểu tượng lớn, rõ: Định dạng ngày tháng, Tiền VND, Phần trăm, Nhập CSV, Đọc số thành chữ, Bỏ dấu, Tách họ tên, Sắp xếp theo tên, Xóa dòng trống. | Như mục 2. | Giữ bố cục các nhóm Việt; đổi tên thẻ; dồn Vĩ lệnh, Điều khiển, XML vào "Nhà phát triển". | P1 | M |
| Thẻ ngữ cảnh | Thẻ "Định dạng ảnh" và "Định dạng hình dạng" bắt đầu bằng nút lớn "Gán vĩ lệnh". Tên nhóm "Tô đầy và viền" (Writer: "Tô & viền"). Chọn ô trong bảng tổng hợp bằng lệnh tự động không thấy thẻ ngữ cảnh của bảng tổng hợp. | Cắt xén, Xoay, Sắp xếp ở đầu. | Chuyển "Gán vĩ lệnh" xuống cuối. Thống nhất tên nhóm. Thử lại thẻ bảng tổng hợp bằng chuột thật. | P1 | S |

## 5. HST Slides

Ảnh: `overview/slides-1920-a.png`, `slides-1920-b.png`, `slides-1485.png`, `slides-1366.png`, `slides-1100.png`; toàn cửa sổ ở `shots/impress-full-1366.png`.

| Thẻ | Hiện trạng | Người dùng mong đợi | Đề xuất | Ưu tiên | Công sức |
|---|---|---|---|---|---|
| Toàn cửa sổ | Dưới ribbon còn một thanh vẽ (đường, hình, mũi tên) trùng nhóm "Bản vẽ". Thanh bên "Thuộc tính" mở sẵn, chiếm 340 px; ở 1366 px trang chiếu chỉ còn rộng khoảng 740 px. | Vùng soạn rộng; hình vẽ nằm trên ribbon. | Ẩn thanh vẽ mặc định (đã ghi ở G3). Thu thanh bên về dải biểu tượng lúc mở lần đầu; người dùng bấm để mở. | P1 | S |
| Trang đầu | Nhóm "Trang chiếu": "Trang chiếu mới" và 2 biểu tượng không tên; từ 1485 px cả ba chỉ còn biểu tượng. "Bản vẽ" chỉ có "Hình cơ bản ▾", "Hình mũi tên ▾"; từ 1485 px thành "Bản vẽ ▾". "Công cụ ▾" chứa nút trình chiếu. | "Trang chiếu mới ▾", "Bố trí ▾", "Đặt lại"; bảng hình dạng; "Sắp xếp ▾"; nhóm "Chỉnh sửa". | "Trang chiếu mới ▾" luôn là nút lớn có chữ; "Bố trí ▾" có chữ. "Bản vẽ": một nút "Hình dạng ▾" (mọi loại hình), "Sắp xếp ▾", Tô màu, Viền. Thêm nhóm "Chỉnh sửa"; bỏ "Công cụ ▾". | P0 | M |
| Chèn | Nhóm "Trang chiếu" có 6 lệnh (kể cả Chuyển lên/xuống, Đổi tên) chiếm 580 px; "Minh họa ▾", "Văn bản ▾", "Chữ nghệ thuật ▾", "Ký hiệu ▾" là nút ở 1920 px. Ở 1366 px "Trang chiếu ▾" bị thu. | Trang chiếu mới, Bảng, Ảnh, Hình dạng, Biểu đồ, Hộp văn bản, Âm thanh, Video. | "Trang chiếu": chỉ Trang chiếu mới ▾ (trong mũi tên: Nhân đôi, Chèn từ tệp). Chuyển Đổi tên, Chuyển lên/xuống sang trình đơn chuột phải của ngăn trang chiếu. Mở "Văn bản" (Hộp văn bản, Chữ nghệ thuật, Số trang chiếu, Ngày giờ). | P0 | M |
| Thiết kế | Thư viện chủ đề hiện 3 ô, bị cắt nửa trên; tên Rainbow, Ocean, Beach. "Đổi trang chiếu mẫu", "Nền mẫu", "Đối tượng mẫu"; khối cuối "Thiết kế ▾" và "Bố trí trang chiếu ▾" nằm xa bên phải. | Dải chủ đề rộng, tên tiếng Việt; "Kích cỡ trang chiếu ▾", "Định dạng nền". | Sửa chiều cao; cho thư viện giãn theo chỗ trống (6–8 ô ở 1485 px). Dịch tên chủ đề. "Định dạng trang chiếu" đổi thành "Kích cỡ trang chiếu". Chuyển "Bố trí trang chiếu" về "Trang đầu". | P1 | M |
| Chuyển tiếp | Thư viện rộng 400 px chỉ hiện 2 ô ("Không có", "Xóa"), phần còn lại của thẻ trống; một nút "Chuyển tiếp trang chiếu" mở thanh bên. | Dải hiệu ứng rộng; Thời lượng; Âm thanh; Áp dụng cho tất cả; Chuyển khi bấm chuột/Sau … giây; Xem trước. | Bước 1: thư viện giãn hết chỗ trống (10–12 ô ở 1485 px), thêm nút "Áp dụng cho tất cả" và "Xem trước". Bước 2: ô Thời lượng và tùy chọn tự chuyển (cần viết điều khiển). | P1 | S rồi L |
| Hoạt hình | Thư viện 2 ô ("Không có", "Xuất hiện"); nút "Hoạt ảnh" (mở ngăn) và "Tương tác". | Dải hiệu ứng; Ngăn hoạt hình; Bắt đầu, Thời lượng, Trễ; Xem trước. | Như thẻ "Chuyển tiếp". Đổi "Hoạt ảnh" thành "Ngăn hoạt hình". Chuyển "Tương tác" sang "Chèn ▸ Liên kết". | P1 | S rồi L |
| Trình chiếu | "Bắt đầu từ trang chiếu đầu", "Bắt đầu từ trang chiếu hiện tại" (nhãn dài 150–170 px), "Thử thời gian", "Thu gọn bản trình chiếu", khối cuối "Trình chiếu ▾". | "Từ đầu", "Từ trang chiếu hiện tại", "Diễn tập thời gian", "Ẩn trang chiếu". | Rút nhãn: "Từ đầu", "Từ trang hiện tại". "Thử thời gian" thành "Diễn tập thời gian". "Thu gọn bản trình chiếu" thành "Nén bản trình chiếu" và chuyển sang "Tệp tin". | P1 | S |
| Xem lại | Giống Writer; có "Gạch nối từ"; "Che mờ", "Chế độ sửa"; khối cuối "Xem lại ▾". | Chính tả, Chú thích. | Bỏ "Gạch nối từ". "Che mờ" thành "Che thông tin" (không phải làm mờ ảnh). | P2 | S |
| Xem | "Khung xem chuẩn", "Khung xem bộ sắp xếp trang chiếu", "Phác thảo"; nhóm "Dạng xem trang cái" chứa "Trang chiếu mẫu", "Ghi chú mẫu"; "Gam xám"; "Thanh thẻ khung xem". Ở 1366 px "Dạng xem bản trình bày ▾" bị thu trước các nhóm hiếm dùng. | Thường, Sắp xếp trang chiếu, Trang ghi chú, Dàn bài; Trang chiếu cái. | Đổi nhãn theo mục 10; dùng một từ "cái" hoặc "mẫu" (đề xuất "Trang chiếu cái", vì "mẫu" đã dùng cho tệp mẫu). Nhóm dạng xem là ưu tiên cao nhất của thẻ. Ẩn "Thanh thẻ khung xem". | P1 | S |

## 6. HST Draw

Ảnh: `overview/draw-1920-a.png`, `draw-1920-b.png`, `draw-1485.png`, `draw-1366.png`, `draw-1100.png`. Ribbon Draw mới dựng, gọn hơn ba ứng dụng kia. Thẻ ngữ cảnh của Draw chưa chụp được (mục 13).

| Thẻ | Hiện trạng | Người dùng mong đợi | Đề xuất | Ưu tiên | Công sức |
|---|---|---|---|---|---|
| Toàn cửa sổ | Thanh vẽ dọc bên trái vẫn hiện cùng ribbon; thanh bên "Thuộc tính" mở sẵn. | Một nơi cho công cụ vẽ. | Giữ thanh vẽ dọc (người sửa PDF cần chọn công cụ nhanh) nhưng bỏ các hình đã có ở "Trang đầu ▸ Bản vẽ", hoặc ngược lại. Chọn một (câu hỏi 6). | P2 | S |
| Trang đầu | Giống Slides, không có "Công cụ ▾". Người mở PDF để sửa cần "Sửa văn bản", "Thêm văn bản", "Thêm ảnh", "Che thông tin". | Lệnh sửa PDF ở thẻ đầu. | Thêm nhóm "Sửa PDF" ở đầu thẻ: Hộp văn bản, Ảnh, Che thông tin, Xuất PDF. | P1 | S |
| Chèn | "Chèn đối tượng OLE", "Số thứ tự trang", "Ngày (biến đổi)", "Giờ (biến đổi)", "Nhạc". Ở 1366 px "Minh họa ▾" bị thu, "Chữ nghệ thuật" còn nguyên. | Tên dễ hiểu. | "Đối tượng khác", "Số trang", "Ngày", "Giờ", "Âm thanh và video". Ưu tiên giữ "Minh họa". | P1 | S |
| Sắp xếp | Nhóm "Định vị" 10 biểu tượng không chữ; "Méo mó", "Đặt tới tròn (xiên)"; "Gộp" xuất hiện hai lần. | Căn chỉnh ▾, Đưa lên trước, Gửi ra sau, Nhóm, Xoay ▾. | Nút xổ "Căn chỉnh ▾" có chữ; "Đưa lên trước", "Gửi ra sau" có chữ. Dồn "Méo mó", "Đặt tới tròn" vào "Biến đổi ▾". Phân biệt hai lệnh "Gộp" ("Hợp nhất hình", "Kết hợp hình"). | P1 | S |
| Trang | Trang mới, Nhân đôi, Xóa, Chèn trang từ tệp tin, Định dạng trang, Ảnh nền, Đổi tên, Chuyển lên/xuống. | Đủ cho việc ghép, tách trang PDF. | Giữ. Thêm "Xoay trang" nếu Draw hỗ trợ cho trang PDF. | P2 | M |
| Xuất/PDF | Xuất dạng PDF, Xuất trực tiếp sang PDF, Xuất, Ký tệp PDF có sẵn, Chữ ký số, Mở trong HST PDF. | Rõ khác nhau giữa các nút xuất. | Đổi tên thẻ thành "PDF". "Xuất PDF" (nút lớn, một bấm), "Tùy chọn xuất PDF…", "Xuất ảnh…". Nhóm "Ký số": "Ký tệp PDF", "Chữ ký của tài liệu". | P1 | S |
| Xem | "Chuẩn", "Chủ"; "Ô trang"; "Thanh thẻ khung xem"; nhóm "Lưới" 9 biểu tượng bám dính; "Gam xám". | Thường, Trang cái; Ngăn trang. | "Thường", "Trang cái", "Ngăn trang". Gom các kiểu bám dính vào "Bám dính ▾". | P1 | S |
| Phần mở rộng | Có "Văn bản hành chính" (tạo tài liệu Writer). Nút ≡ của Draw thiếu "Báo lỗi" và "Kiểm tra cập nhật". | Giống ba ứng dụng kia. | Thêm hai mục còn thiếu vào ≡ của Draw. | P1 | S |

## 7. HST PDF (trình xem)

Ảnh: `overview/pdf-toolbar-1920-1100.png`, `shots/pdf-viewer-1485.png`.

| Hiện trạng | Người dùng mong đợi | Đề xuất | Ưu tiên | Công sức |
|---|---|---|---|---|
| Một thanh công cụ: Mở, In, thu/phóng, "Vừa trang", ô số trang, ô tìm, "Sửa trong HST Draw", "Ký số". Mọi nút có chú giải tiếng Việt kèm phím tắt. | Đơn giản như vậy là hợp. | Giữ thanh công cụ; không gắn ribbon. | — | — |
| Ở 1100 px nút "Ký số" bị cắt mép phải. | Nút quan trọng nhất phải luôn nguyên vẹn. | Cho ô tìm co lại trước; "Ký số" và "Sửa trong HST Draw" giữ nguyên bề ngang. | P0 | S |
| Không có "Vừa bề rộng", "Xoay", "Lưu bản sao", "Trang trước/sau" bằng nút. | Bốn lệnh xem cơ bản. | Thêm "Vừa bề rộng", hai nút trang trước/sau, "Xoay", "Lưu bản sao". Đặt khung chọn vị trí chữ ký (đang làm) ngay sau khi bấm "Ký số", kèm một dòng hướng dẫn trên thanh. | P1 | M |
| Không có lối vào trợ giúp hay "Tìm tính năng". | Một nút "?" hoặc ≡. | Thêm nút ≡ ở mép phải: Trợ giúp, Báo lỗi, Về HST Office. | P2 | S |

## 8. "Tệp tin", nút ≡, phím Alt, tìm tính năng, hướng dẫn ban đầu

### 8.1 Màn hình "Tệp tin"
Ảnh: `shots/writer-backstage.png`, `shots/calc-backstage.png`. Bảng 800×580 px mở chồng lên tài liệu: Trang chủ, Mới, Mở, Thông tin, Lưu, Lưu thành, In, Xuất PDF, Ký số, Đóng, Giới thiệu HST Office, Tùy chọn; có mẫu sẵn (Văn bản hành chính NĐ 30, Công văn, Báo cáo; Chấm công, Bảng lương, Dự toán) và danh sách Gần đây/Đã ghim. Đây là phần gần thói quen nhất của sản phẩm.

| Hiện trạng | Đề xuất | Ưu tiên | Công sức |
|---|---|---|---|
| Ribbon phía sau vẫn sáng và bấm được; bảng chỉ che một phần cửa sổ. | Làm mờ phần còn lại của cửa sổ khi bảng mở, để người dùng hiểu đây là một màn hình riêng. | P2 | S |
| Không có mục "Xuất" sang định dạng khác, "Phiên bản trước", "In hai mặt". Hai lệnh sau chỉ có trong trình đơn HST (đang ẩn). | Thêm "Phiên bản trước" vào "Thông tin", "In hai mặt" vào "In", và mục "Xuất" (PDF, ảnh, định dạng khác). | P1 | M |
| "Lưu thành". | Giữ; thêm từ khóa tìm "lưu dưới dạng", "save as". | P2 | S |
| Thẻ "Tệp tin" có nền xanh nổi bật. | Giữ. | — | — |

### 8.2 Nút ≡
Gồm: Thanh trình đơn, Tùy chỉnh, Tùy chọn, Trợ giúp HST Office, Báo lỗi cho HASON TECH, Kiểm tra cập nhật HST Office, Về HST Office (Draw thiếu hai mục, xem mục 6). Gọn và đúng quyết định trước. Đề xuất thêm một mục "Tìm tính năng (Alt+Q)" ở đầu, vì ở 1100 px ô tìm chỉ còn là kính lúp (P2, S).

### 8.3 Phím Alt
Ảnh: `shots/writer-keytips-1-tabs.png`, `shots/calc-keytips-2-home.png`. Chữ của thẻ trùng thói quen ở cả ba ứng dụng (bảng ở mục 11). Chữ trong thẻ "Trang đầu" của Writer cũng trùng gần hết (V, X, C, FP, FF, FS, 1–6, FC, AL/AC/AR/AJ, FD, FN, PG, FY).

| Hiện trạng | Đề xuất | Ưu tiên | Công sức |
|---|---|---|---|
| Sheets "Trang đầu": Gộp ô = Q, Ngắt dòng = O, Phần trăm = W, căn phải = M; 9 nút mang chữ tự sinh Y1–Y9. | Gán theo thói quen: Gộp ô M, Ngắt dòng W, Phần trăm P, Tiền tệ AN, căn trái/giữa/phải AL/AC/AR, Định dạng có điều kiện L, Kiểu ô J, Chèn I, Xóa D, Định dạng O, Sắp xếp và lọc S. | P1 | S |
| Một số chữ đè lên nhau hoặc bị ô phông chữ che (FF, FS chỉ lộ nửa dưới). | Đặt chữ của ô nhập ở mép dưới ô; kiểm thử không có chữ nào bị che quá 30%. | P2 | S |
| Nhóm đã thu thành nút thì lệnh bên trong không có chữ ở cấp đầu. | Sau khi sửa việc thu gọn (mục 2) số trường hợp này giảm; phần còn lại: bấm chữ của nút nhóm sẽ mở nhóm và hiện chữ của lệnh bên trong. | P2 | M |
| HST PDF không có mẹo phím Alt. | Chấp nhận; mọi nút đã có phím tắt trong chú giải. | — | — |

### 8.4 Chú giải nút
Ảnh: `shots/writer-tooltip-0.png`. Tiếng Việt, có phím tắt. Đề xuất nâng cấp ở mục 2.

### 8.5 Tìm tính năng (Alt+Q)
Ảnh: `shots/writer-search-muc-luc.png`, `shots/*-search2-*.png`; kết quả dạng chữ trong `shots/facts2-*.json`.

Điểm tốt: gõ không dấu vẫn ra ("muc luc", "dem tu", "co dinh", "doc so", "nghi dinh 30", "unicode", "chu ky"); có dòng "Tìm … trong tài liệu"; lệnh HST có trong kết quả.

| Hiện trạng | Đề xuất | Ưu tiên | Công sức |
|---|---|---|---|
| Không ra kết quả: "le trang", "margin", "word count" (Writer); "gop o", "xoa trung", "pivot", "freeze", "vlookup" (Sheets); "trang chieu moi" (Slides). | Thêm từ khóa cho khoảng 80 lệnh dùng nhiều: tên tiếng Anh quen thuộc, từ đồng nghĩa ("lề", "canh lề", "gộp ô", "trộn ô", "xóa trùng", "cố định dòng", "đóng băng", "bảng xoay"), tên hàm phổ biến mở trình chèn hàm. | P0 | S |
| "tien" trả về "Ngôn ngữ giao diện ▸ Tiếng Việt" và "Cố định … Đầu tiên" trước "Định dạng tiền VND". | Xếp hạng: khớp đầu từ trước, khớp giữa từ sau; lệnh HST và lệnh dùng nhiều được cộng điểm. | P1 | S |
| Kết quả ghi đường dẫn thanh trình đơn ("Công cụ ▸ Đếm từ", "Dữ liệu ▸ Bộ lọc khác ▸ Lọc chuẩn"). | Ghi vị trí trên ribbon khi lệnh có trên ribbon ("Xem lại ▸ Đếm từ"); chỉ dùng đường dẫn trình đơn cho lệnh không có trên ribbon. | P1 | M |
| Ô trống không gợi ý gì. | Khi ô trống, hiện 5 lệnh vừa dùng và 5 gợi ý theo ứng dụng. | P2 | M |

### 8.6 Hướng dẫn ban đầu
Hộp chào mừng giới thiệu ba ứng dụng, tính năng HST và mẹo F1, nhưng không nhắc Alt+Q và không nói lệnh quen thuộc nằm ở đâu.

| Đề xuất | Ưu tiên | Công sức |
|---|---|---|
| Thêm vào hộp chào mừng một dòng về Alt+Q và nút "Xem hướng dẫn chuyển đổi nhanh". | P1 | S |
| Lần đầu mở mỗi ứng dụng: một bong bóng chỉ vào ô tìm ("Không thấy lệnh? Gõ tên lệnh ở đây, không cần dấu"), tự tắt sau lần bấm đầu. | P1 | M |
| Trang trợ giúp "Lệnh quen thuộc ở đâu?": bảng hai cột cho 30 lệnh mỗi ứng dụng, mở từ thẻ "Trợ giúp". Bảng không ghi tên sản phẩm của hãng khác. | P1 | M |
| Thay nội dung "Mẹo trong ngày" bằng 20 mẹo riêng của HST (NĐ 30, tiền đồng, đọc số, Alt+Q, phím Alt). | P2 | S |

## 9. Nhất quán giữa các ứng dụng

| Nội dung | Writer | Sheets | Slides | Draw | Đề xuất |
|---|---|---|---|---|---|
| Tìm và thay thế | biểu tượng trong "Đoạn văn" | biểu tượng trong "Căn chỉnh" | biểu tượng trong "Đoạn văn" | như Slides | Nhóm "Chỉnh sửa" ở cuối "Trang đầu" của cả bốn. |
| Nút cuối "Trang đầu" | "Công cụ ▾" | "Công cụ ▾" | "Công cụ ▾" | không có | Bỏ ở cả ba. |
| Tên thẻ bố cục | "Bố cục" | "Bố trí trang" | (trong "Thiết kế") | "Trang" | Writer đổi thành "Bố trí" (câu hỏi 3). |
| Chú thích | "Chú thích", "Trả lời bình luận", "Hiện chú thích" | "Hiển thị tất cả chú thích" | "Chú thích kế tiếp" | như Slides | Một từ "chú thích"; cùng bộ nút: Mới, Trả lời, Xóa, Trước, Sau, Hiện. |
| Theo dõi thay đổi | "Theo dõi thay đổi", "Thay đổi" | "Ghi lại", "Quản lý" | không có | không có | Sheets dùng nhãn của Writer. |
| Macro | nhóm "Macro" (Xem), nhóm "Vĩ lệnh" (thẻ cuối), nút "Chạy vĩ lệnh", "Macro VBA", "Basic" | như Writer | như Writer | như Writer | Một từ cho mọi nơi (câu hỏi 2). |
| Nhóm định dạng hình | "Tô & viền", "Neo & cuộn", "Định vị" | "Tô đầy và viền", "Định vị" | — | — | "Tô và viền", "Sắp xếp". |
| Dạng xem | "Xem chuẩn", "Khung xem web" | "Xem chuẩn", "Ngắt trang" | "Khung xem chuẩn" | "Chuẩn" | "Thường" ở Sheets, Slides, Draw; "Bố trí in" ở Writer. |
| Trang cái | — | — | nhóm "trang cái", nút "… mẫu" | "Chủ" | "Trang chiếu cái", "Trang cái". |
| Căn lề | "Đầu/Giữa/Cuối" | "Căn trái", "Canh lề trên" | "Đầu/Giữa/Cuối", "Đỉnh/Đáy" | như Slides | "Căn trái/giữa/phải/đều", "Căn trên/giữa/dưới". |
| Dấu "&" | "Đầu trang & chân trang" | "Sắp xếp & lọc" | — | — | Dùng "và" trong tên nhóm tiếng Việt. |
| Đa phương tiện | nút "Nhạc" | — | nút "Nhạc" | nút "Nhạc" | "Âm thanh và video". |
| Nút ≡ | 7 mục | 7 mục | 7 mục | 5 mục | Draw đủ 7 mục. |

## 10. Bảng thuật ngữ

| Hiện tại | Đề xuất | Lý do |
|---|---|---|
| Phần mở rộng (tên thẻ) | Tiện ích | Thẻ chứa tiện ích tiếng Việt; "phần mở rộng" gợi ý thứ cài thêm. |
| Công cụ ▾ | (bỏ) | Nút trùng vai trò với nhóm. |
| Nhạc | Âm thanh và video | Lệnh chèn cả hai loại. |
| Tiêu đề trang | Trang bìa | "Tiêu đề trang" dễ lẫn với đầu trang. |
| Siêu liên kết | Liên kết | Ngắn, quen. |
| Liên kết lưu | Thẻ đánh dấu | "Liên kết lưu" không gợi nghĩa đánh dấu vị trí. |
| Đối tượng công thức | Công thức toán | Phân biệt với công thức bảng tính. |
| Cỡ trang / Lề trang / Cột trang | Khổ giấy / Lề / Cột | Ngắn; "khổ giấy" là từ thông dụng (A4). |
| Ngắt bằng tay | Ngắt ▾ | Nút mở danh sách kiểu ngắt. |
| Chèn mục nhập chỉ mục | Đánh dấu mục chỉ mục | Nói đúng thao tác. |
| Cập nhật chỉ mục | Cập nhật mục lục | Người dùng gọi là mục lục. |
| Cơ sở dữ liệu thư tịch | Quản lý nguồn | Theo nhóm trích dẫn HST sắp có. |
| Phụ đề (tên nhóm và nút) | Chú thích hình, bảng / Chèn chú thích hình | "Phụ đề" là chữ dưới phim. |
| Trợ lý trộn thư, Bắt đầu phối thư | Trộn thư (một từ) | Hai từ cho một việc. |
| Đổ bóng trường | Tô nền trường | "Đổ bóng" là hiệu ứng hình. |
| Mục trộn thư đầu tiên/trước/kế tiếp/cuối cùng | Bản ghi đầu/trước/sau/cuối | Ngắn; đúng nghĩa. |
| Mở ngăn Kiểm tra trợ năng | Kiểm tra trợ năng | Ngắn. |
| Trả lời bình luận | Trả lời chú thích | Thống nhất với "Chú thích". |
| Trộn (Xem lại) | Gộp tài liệu | Tránh lẫn với trộn thư. |
| Bộ điều hướng | Ngăn dẫn hướng | Tên quen. |
| Xem chuẩn / Khung xem web / Xem trước bản in | Bố trí in / Bố trí web / Xem trước khi in | Tên quen. |
| Hiện khoảng trắng | Hiện khoảng cách giữa các trang | Nói rõ khoảng trắng nào. |
| Đính lưới | Bám lưới | "Bám" thông dụng hơn. |
| Kiểu dáng trang | Thiết lập trang | Nút mở hộp thiết lập trang. |
| Xẻ bảng | Tách bảng | Từ thông dụng. |
| Xén | Cắt xén | Từ thông dụng. |
| Trình đơn neo, Neo & cuộn | Ngắt dòng văn bản ▾ | Khái niệm "neo" lạ với người dùng. |
| Vùng (ô chọn kiểu tô) | Tô nền | Rõ nghĩa. |
| Có điều kiện | Định dạng có điều kiện | Tên đầy đủ. |
| Gộp và chỉnh giữa ô | Gộp và căn giữa | Thống nhất "căn". |
| Canh lề trên / Canh lề dưới | Căn trên / Căn dưới | Thống nhất "căn". |
| Bảng tổng hợp | Bảng tổng hợp (Pivot) | Người dùng tìm bằng từ "pivot". |
| Hàm / Tổng | Chèn hàm / Tự tính tổng | Rõ hành động. |
| Xác định phạm vi / Tạo tên / Chèn phạm vi có tên hoặc biểu thức | Đặt tên vùng / Tạo từ vùng chọn / Dùng trong công thức | Rõ nghĩa. |
| Kiểm nghiệm công thức | Kiểm tra công thức | Từ thông dụng. |
| Theo vết tiền lệ / Theo vết phụ thuộc / Bỏ mọi vết | Truy vết ô nguồn / Truy vết ô phụ thuộc / Xóa mũi tên | "Tiền lệ" khó hiểu. |
| Nhãn dữ liệu sai | Khoanh dữ liệu sai | Đúng thao tác. |
| Tự động lọc / Lọc chuẩn / Lọc cấp cao / Đặt lại bộ lọc | Lọc / Lọc tùy chỉnh / Lọc nâng cao / Xóa lọc | Ngắn, quen. |
| Văn bản thành cột | Tách văn bản thành cột | Rõ hành động. |
| Trùng lặp | Xóa trùng lặp | Rõ hành động. |
| Tính hợp lệ | Xác thực dữ liệu | Tên quen. |
| Kết hợp (Dữ liệu) | Hợp nhất dữ liệu | Tránh lẫn với gộp ô. |
| Dự báo (nhóm) | Phân tích giả định | Nhóm chứa Tìm mục tiêu và Bộ giải. |
| Giải phương trình | Bộ giải (Solver) | Người dùng biết tên Solver. |
| Đại cương | Nhóm và tổng phụ | "Đại cương" không gợi nghĩa. |
| Ghi lại / Quản lý (Sheets) | Theo dõi thay đổi / Chấp nhận, từ chối | Giống Writer. |
| Chèn Ngắt Hàng / Chèn Ngắt Cột | Ngắt trang ▾ | Viết hoa sai; gom một nút. |
| Xem đường lưới / Xem tiêu đề | Đường lưới / Tiêu đề hàng, cột | Ngắn. |
| Bắt đầu từ trang chiếu đầu / hiện tại | Từ đầu / Từ trang hiện tại | Nhãn dài 170 px. |
| Thử thời gian | Diễn tập thời gian | Rõ nghĩa. |
| Thu gọn bản trình chiếu | Nén bản trình chiếu | Lệnh giảm dung lượng tệp. |
| Hoạt ảnh | Ngăn hoạt hình | Thống nhất với tên thẻ. |
| Khung xem chuẩn / Khung xem bộ sắp xếp trang chiếu / Phác thảo | Thường / Sắp xếp trang chiếu / Dàn bài | Ngắn, quen. |
| Trang chiếu mẫu / Ghi chú mẫu / Tài liệu phát tay mẫu / Chủ | Trang chiếu cái / Ghi chú cái / Bản phát tay cái / Trang cái | Một từ "cái". |
| Đổi trang chiếu mẫu / Nền mẫu / Đối tượng mẫu | Đổi trang chiếu cái / Nền trang cái / Đối tượng trang cái | Như trên. |
| Gam xám | Thang xám | Thống nhất với tên nhóm. |
| Che mờ | Che thông tin | Lệnh xóa hẳn nội dung, không làm mờ. |
| Chèn đối tượng OLE | Đối tượng khác | Bỏ thuật ngữ kỹ thuật. |
| Ô trang / Thanh thẻ khung xem | Ngăn trang / (ẩn) | Rõ nghĩa. |
| Basic | Quản lý macro | Bỏ tên tiếng Anh. |
| Vĩ lệnh / Macro | một từ (đề xuất "Macro") | Câu hỏi 2. |

Giữ nguyên: "Trang đầu", "Chèn", "Thiết kế", "Tham khảo", "Gửi thư", "Xem lại", "Xem", "Công thức", "Dữ liệu", "Chuyển tiếp", "Hoạt hình", "Trình chiếu", "Cước chú", "Chú thích cuối", "Sao chép định dạng", "Thanh trình đơn", "Đa phương tiện" (tên nhóm). Thêm "tham chiếu", "bút định dạng", "chổi định dạng", "phối thư", "bình luận" làm từ khóa tìm.

## 11. Bảng phím Alt của thẻ

| Thẻ | Writer | Sheets | Slides | Draw | So với thói quen |
|---|---|---|---|---|---|
| Tệp tin | F | F | F | F | Trùng. |
| Trang đầu | H | H | H | H | Trùng. |
| Chèn | N | N | N | N | Trùng. |
| Thiết kế | G | — | G | — | Trùng. |
| Bố cục / Bố trí trang | P | P | — | — | Trùng. |
| Tham khảo | S | — | — | — | Trùng. |
| Gửi thư | M | — | — | — | Trùng. |
| Công thức | — | M | — | — | Trùng. |
| Dữ liệu | — | A | — | — | Trùng. |
| Chuyển tiếp | — | — | K | — | Trùng. |
| Hoạt hình | — | — | A | — | Trùng. |
| Trình chiếu | — | — | S | — | Trùng. |
| Xem lại | R | R | R | R | Trùng. |
| Xem | W | W | W | W | Trùng. |
| Trợ giúp | Y2 | Y2 | Y2 | Y2 | Thói quen là Y; đổi thành Y nếu không còn chữ nào bắt đầu bằng Y ở cấp thẻ. |
| Phần mở rộng | X | X | X | X | Riêng của HST; giữ. |
| Sắp xếp, Trang, Xuất/PDF (Draw) | — | — | — | A, P, B | Riêng của HST; giữ. |
| Tìm tính năng | Q | Q | Q | Q | Trùng. |
| Thanh truy cập nhanh | 1–6 | 1–6 | 1–6 | 1–5 | Trùng. |
| Thẻ ngữ cảnh | JT, JL, JP, JD, JC, JO | như Writer | như Writer | chưa kiểm | Trùng cách đặt (J + chữ). Lấy từ bảng trong mã nguồn, chưa chụp trên bản chạy. |

## 12. Nhu cầu riêng của người dùng Việt: có dễ tìm không?

| Nhu cầu | Đường tới hiện nay | Đánh giá | Đề xuất |
|---|---|---|---|
| Văn bản hành chính NĐ 30 | "Tệp tin" (mẫu sẵn, tốt); "Trang đầu ▸ Công cụ ▾"; thẻ cuối; Alt+Q "nghi dinh 30". | Mẫu ở "Tệp tin" dễ thấy; trên ribbon phải bấm hai lần. | Nút lớn trên "Trang đầu" (phác thảo 01). |
| Lề NĐ 30, khổ A4, Times New Roman | Writer mặc định Times New Roman 12 pt, A4. | Văn bản hành chính dùng cỡ 13–14. | Mục "Lề ▾ ▸ Văn bản hành chính"; cân nhắc cỡ chữ mặc định 14 (câu hỏi 7). |
| Tiền đồng | Sheets: thẻ cuối ▸ "Tiền VND". | Xa nhóm "Số". | Nút "₫" trong nhóm "Số". |
| Ngày dd/mm/yyyy | Sheets: thẻ cuối ▸ "Định dạng ngày tháng ▾". | Xa nhóm "Số". | Mục trong ô định dạng số của nhóm "Số". |
| Đọc số thành chữ | Writer, Sheets: thẻ cuối; Alt+Q "doc so". | Tìm được bằng Alt+Q. | Thêm vào "Công thức ▸ Thư viện hàm" một nút "Đọc số" chèn hàm DOCTIEN. |
| Chuyển thành số (đang làm) | — | — | "Dữ liệu ▸ Công cụ dữ liệu", cạnh "Tách văn bản thành cột". |
| Chuyển mã TCVN3/VNI sang Unicode | Writer: thẻ cuối; Alt+Q "unicode". Sheets không có. | Bảng tính cũ cũng hay dùng mã cũ. | Thêm lệnh cho vùng ô đang chọn trong Sheets. |
| Chữ ký số | "Tệp tin ▸ Ký số"; HST PDF "Ký số"; Draw "Xuất/PDF". "Thiết lập USB Token" chỉ có trong trình đơn HST. | Trên ribbon Writer không có. | "Xem lại ▸ Bảo vệ ▸ Ký số"; đưa "Thiết lập USB Token" vào hộp thoại ký. |
| In hai mặt, Phiên bản trước | Chỉ trong trình đơn HST (ẩn) và Alt+Q. | Khó thấy. | Đưa vào "Tệp tin" (mục 8.1). |
| Bỏ dấu, Tách họ tên, Sắp xếp theo tên | Sheets: thẻ cuối, biểu tượng lớn có chữ. | Tốt. | Giữ. |

## 13. Rủi ro và giới hạn của lượt kiểm tra

- **Rủi ro khi sửa.** Chuyển chỗ lệnh làm người đang dùng 1.0.1 bỡ ngỡ: mỗi lệnh chuyển chỗ phải còn tìm được bằng Alt+Q, và ghi chú phát hành cần một bảng "lệnh chuyển đi đâu". Bộ co giãn đã vá nhiều lần: sửa bước mở lại cần chạy lại toàn bộ kiểm thử ribbon ở bốn độ rộng. Đổi nhãn kéo theo cập nhật bảng chữ gạch chân (`l10n/access-keys-snapshot.json`), hướng dẫn sử dụng, ảnh trên website và từ khóa tìm. Tệp `.ui` mỗi ứng dụng dài 13–20 nghìn dòng với khoảng 70 bản vá ribbon: nên sửa bằng bộ sinh, không sửa tay.
- **Giới hạn.** Chạy trên Linux (gtk3) dưới Xvfb không có trình quản lý cửa sổ; chưa kiểm trên Windows và macOS, nơi phông chữ và bề ngang nút khác. Máy thử không có Times New Roman nên ô phông chữ hiện dấu cảnh báo. Thẻ ngữ cảnh được gọi bằng cách chọn đối tượng qua lệnh tự động, không phải chuột; việc thẻ không tự mở và thẻ bảng tổng hợp không hiện cần thử lại bằng tay. Thẻ ngữ cảnh của Draw chưa chụp được vì bước tạo đối tượng mẫu làm Draw treo (chưa xác định là lỗi của sản phẩm hay của script thử). Công cụ gõ phím tự động không gõ được chữ có dấu, nên ô tìm chỉ được thử với chữ không dấu và tiếng Anh. Không đo thời gian thao tác của người dùng thật.

## 14. Lộ trình

**1.0.2, đi cùng các việc đang làm (cửa sổ theo ứng dụng, trích dẫn, trộn thư, "Chuyển thành số", khung chữ ký PDF).** Khoảng 9–12 ngày công, phần lớn là việc S.
- P0 dùng chung: sửa bước mở lại nhóm; khai báo ưu tiên nhóm cho các thẻ Chèn, Xem lại, Xem (Writer), Dữ liệu, Xem (Sheets), Trang đầu, Chèn (Slides).
- Từ khóa và xếp hạng của ô tìm; đổi nhãn theo mục 10; 10 việc làm nhanh ở mục 1.
- Writer: bỏ nhóm "Phần mở rộng" khỏi "Chèn", nhập "Âm thanh và video" vào "Minh họa"; nhóm "Trích dẫn" mới thay nhóm gốc (theo kế hoạch trích dẫn); thẻ "Gửi thư" chỉ đổi nhãn, chờ thiết kế trộn thư.
- Sheets: chữ cho "Ngắt dòng", "Gộp và căn giữa"; "Cố định ngăn" luôn hiện; "Chuyển thành số" vào "Công cụ dữ liệu"; nút "₫".
- HST PDF: sửa nút "Ký số" bị cắt; đặt khung chữ ký ngay sau khi bấm "Ký số".
- Hộp chào mừng: dòng Alt+Q.

**1.0.3 (giai đoạn G2 đã có trong kế hoạch).** Khoảng 15–20 ngày công.
- Dựng lại "Trang đầu" và "Chèn" của Writer, "Trang đầu" của Sheets và Slides theo ba bản phác thảo; nhóm "Chỉnh sửa" ở cả bốn ứng dụng; bỏ "Công cụ ▾".
- Đổi tên và sắp lại thẻ cuối ("Tiện ích"), nếu được duyệt.
- Sheets "Bố trí trang": Lề, Hướng giấy, Khổ giấy, Co vừa trang; "Công thức": nút loại hàm.
- Bỏ hết khối cuối thẻ và mũi tên lẻ; kịch bản thu gọn cho mọi thẻ; thẻ ngữ cảnh có màu nhấn; "Bố trí bảng" có chữ; nút "Đóng" ở thẻ đầu trang/chân trang.
- Vị trí ribbon trong kết quả tìm; trang "Lệnh quen thuộc ở đâu?"; bong bóng chỉ ô tìm.

**1.1.** Thời lượng, xem trước, áp dụng cho tất cả ở "Chuyển tiếp" và "Hoạt hình"; thư viện kiểu bảng; chú giải hai dòng; thử thân nhóm 3 hàng; gợi ý khi ô tìm trống; kiểm tra với người dùng thật (5–8 người quen bộ office khác, 12 tác vụ mỗi ứng dụng).

## 15. Phụ lục kỹ thuật (English)

- **Build and method.** `/data/hst-office-build/out/rc_1.0.2-batch4-d071caad9a/HSTOffice_1.0.1_Linux_x86-64.deb`, extracted with `dpkg-deb -x` under `/data/hst-agents/ribbon-ux-audit/inst`, run as the build user on private Xvfb displays `:147` and `:148` (1920×1080), gtk3, `vi_VN.UTF-8`, one fresh profile per app, everything under `nice -n 19`. Driver: `tests/runtime/hst_gui.py` and `ribbon_tabs_gui.py` from `/home/wt-batch4` (read-only). Scripts kept in `/data/hst-agents/ribbon-ux-audit/scripts/` (`audit-shots.py`, `audit-followup-shots.py`, `pdf-viewer-shots.py`, `summarise-ribbon-tree.py`, `render-ribbon-mockups.py`, `mockup-specs.py`); AT-SPI dumps of every tab at 1920 and 1366 in `/data/hst-agents/ribbon-ux-audit/run/facts-*.json`.
- **Cleanup.** Both Xvfb servers and all office instances I started are stopped; the extraction, the profiles and the sample PDF copy are deleted. No repository, branch or CI state was changed.
- **Shot naming.** `shots/{writer,calc,impress,draw}-w{1920,1485,1366,1100}-NN-<tab>.png` (top 250 px), `*-ctx-<object>-<width>-<tab>.png`, `*-keytips-*.png`, `*-search*.png`, `*-backstage.png`, `*-hamburger-menu.png`, `*-tooltip-N.png`, `*-full-{1920,1366}.png`, `pdf-viewer-<width>.png`. `overview/` holds per-app montages of the ribbon band.
- **Collapse defect (section 2, row 1).** Groups stay as group buttons with free room at 1920: Writer `Home` (Công cụ), `Insert` (Văn bản), `Review` (Theo dõi thay đổi, Thay đổi); Calc `Home` (Công cụ), `Data` (4 groups), `Review` (Bảo vệ), `View` (Cửa sổ; expanded at 1366 but folded at 1485 and 1920); Impress `Home` (Công cụ), `Insert` (4 groups). Look at the regrow path of the default ladder in `HstRibbonLadder.cxx` / `PriorityMergedHBox.cxx` (`hst-ribbon-ladder-refill.patch`, `hst-ribbon-ladder-best-fit.patch`): the Calc View case suggests best-fit picks a state by total width without preferring more expanded groups. Suggested gate: at 1920, zero group buttons on every non-contextual page; monotonicity check (a group expanded at width W is expanded at every width above W).
- **Priorities.** `data/ribbon/scaling-ladders.json` has authored ladders for the three Home pages only; the proposals need per-page group priorities for all pages (a priority list per page is enough; no per-step authoring).
- **Search.** The index is built from the menu bar and `Addons.xcu` (`hst-feature-search.patch`); keywords live in `FeatureSearch.xcu`. Queries and results are in `shots/facts2-*.json`. Ribbon-location display needs a command → (tab, group) map, which `scripts/ribbon/check-office-parity.py` already derives.
- **Key tips.** Table in `hst-ribbon-keytips.patch` (`HstKeyTipTable.hxx`). Calc Home currently shows J/L/M/N/O/Q on the lower alignment row and T/W/Y1/K/Y2/Y3 on the number row (`shots/calc-keytips-2-home.png`).
- **Leftovers seen.** Trailing blocks: Writer References and View, Calc Page Layout, Impress Design, Slide Show and Review, contextual Table Layout / Shape Format / Picture (`Sửa ▾`, `3D ▾`). Writer Extension tab group "Mẫu" renders a caption without a visible control. Impress theme gallery is clipped vertically. PDF viewer toolbar (`hstpdfviewer.ui`) clips the last button at 1100 px. `ribbon_tabs_gui.ribbon_tabs()` also returns the backstage's "Gần đây"/"Đã ghim" page tabs once the backstage has been opened (test helper issue, not a product issue).
- **Not verified.** Windows and macOS rendering; contextual tabs under mouse selection; Draw contextual tabs; Vietnamese-diacritic search input; dark mode; HiDPI scaling; the "Thông tin" page of the backstage.

## Câu hỏi cần chủ dự án quyết định

1. **Thẻ cuối "Phần mở rộng":** đổi tên thành "Tiện ích" và đưa nhóm tiện ích tiếng Việt lên đầu (tôi khuyến nghị), tách thành hai thẻ ("Tiện ích Việt" và "Phần mở rộng"), hay giữ nguyên và chỉ đưa lệnh chủ chốt lên "Trang đầu"? Kèm theo: thẻ này đứng trước hay sau "Trợ giúp"?
2. **"Macro" hay "Vĩ lệnh":** chọn một từ cho mọi nhãn. Tôi khuyến nghị "Macro" vì người dùng văn phòng quen gọi vậy; "vĩ lệnh" giữ làm từ khóa tìm.
3. **Tên thẻ "Bố cục" của Writer:** đổi thành "Bố trí" cho khớp "Bố trí trang" của Sheets và bản nghiên cứu nhãn ngày 06/11, hay giữ "Bố cục"?
4. **Thẻ "Thiết kế" của Writer** hiện có 4 lệnh: giữ thành thẻ riêng (đúng thói quen, nhưng thưa), hay nhập vào "Bố cục"?
5. **"Trộn thư" hay "Phối thư":** tôi khuyến nghị "Trộn thư" (cách gọi phổ biến), "phối thư" làm từ khóa tìm. Cần chốt trước khi làm lại tính năng trộn thư.
6. **Draw:** giữ thanh vẽ dọc bên trái cùng ribbon, hay bỏ để chỉ còn ribbon như Slides?
7. **Cỡ chữ mặc định của Writer:** giữ 12 pt, hay đặt 14 pt theo thể thức văn bản hành chính?
8. **Mức sắp xếp lại trong 1.0.2:** chỉ làm phần P0 và việc nhanh như lộ trình trên (tôi khuyến nghị), hay kéo cả việc dựng lại "Trang đầu" và "Chèn" từ 1.0.3 về 1.0.2 và chấp nhận lùi ngày phát hành khoảng 2 tuần?
9. **Chữ phím Alt của "Trợ giúp":** đổi Y2 thành Y?
