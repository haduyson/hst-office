# Ghi chú hình mẫu thanh công cụ HST Draw

Tệp: `hinh-mau-draw.html` (1,4 MB, tự chứa, `<title>Thanh công cụ HST Draw</title>`). Cập nhật 16/11/2026.
Dựng lại bằng: `python3 -I src-draw/build_draw.py && python3 -I src-draw/build_draw_page.py` (các script đọc dữ liệu đã trích ra thư mục scratchpad của phiên; xem đầu mỗi script). Kiểm: `render.py <thư mục ảnh>` với Python có playwright.

## Bản 16/11/2026: áp quyết định của chủ sở hữu

Trang có khung "Thay đổi so với bản trước" ngay dưới tiêu đề, liệt kê từng thay đổi kèm lý do.

1. **Nhãn theo bề rộng theo bảng đo bộ trình chiếu** (Draw không có bộ tham chiếu riêng), áp cho nhóm tương ứng: Bảng tạm (có nhãn ở 1920, chỉ biểu tượng ở 1485/1366), Phông chữ (chỉ biểu tượng), Đoạn văn (chỉ biểu tượng; Hướng văn bản ▾, Căn chữ ▾ có nhãn ở 1920), Hình / Sắp xếp / Kiểu hình (như nhóm Bản vẽ: có nhãn ở mọi bề rộng), Chỉnh sửa (có nhãn), Chèn (Biểu đồ nhỏ có nhãn ở 1485/1366; các nút phụ của Văn bản và Trường chỉ biểu tượng ở 1485/1366; Ký hiệu thu thành nút có nhãn ở 1366). Các thẻ còn lại có nhãn ở cả ba bề rộng. Kỹ thuật: `tiers` trong mỗi thẻ, engine bắt đầu từ mức của mốc; thư viện Kiểu hình là nhóm duy nhất co theo chỗ. Bảng "Mọi thẻ" trên trang tự kiểm quy tắc này (hiện: đạt).
2. "Sửa PDF" ở đầu thẻ PDF (quyết định 3, đã có từ bản trước).
3. Không có nút Macro VBA (đã kiểm cả trang).
4. Chữ người dùng thấy không nêu tên sản phẩm tham chiếu, không có chữ "ribbon" (đã bỏ các đường dẫn tệp chứa chữ này ở phần nguồn).
5. **KeyTip giống bộ tham chiếu:** chữ của nút tương ứng ở bộ trình chiếu (`office-keytips-reference.json`, `apps.powerpoint`), bảng `REF` trong `build_draw.py`; thẻ Sắp xếp dùng chữ của nhóm Sắp xếp ở thẻ định dạng hình (AF, AE, AA, AG, AY). Nhóm khi thu: ZL, ZF, ZP, ZD (Kiểu hình), ZN; Chèn ZB, ZI, ZL, Z2, ZT, ZS. Nút ↘: FN, PG, O. Script dừng nếu tên nút không có trong dữ liệu.
6. **Phím tắt giống bộ tham chiếu:** dòng của bộ trình chiếu và của Draw trong `shortcuts-office-parity.json`, mọi trạng thái (StartPara/EndPara tra như LeftPara/RightPara).

## Kết quả đo (Chromium headless, không lỗi JS, không tràn ngang ở 1366 và 375)
| Thẻ | 1366 | 1485 | 1920 |
|---|---|---|---|
| Trang đầu | Bảng tạm S, Đoạn văn S, Kiểu hình C, còn lại L; 96,2 % | như 1366; 87,2 % | mọi nhóm L, Kiểu hình C; 81,2 % |
| Chèn | Minh họa M, Văn bản S, Trường S, Ký hiệu C; 64 % | Minh họa M, Văn bản S, Trường S; 60,5 % | tất cả L; 66,5 % |
Các thẻ còn lại ở mức L ở cả ba bề rộng (44–83 %). Banner 260×75 (1366), 269×78 (1485), 360×104 (1920); chế độ thu gọn: dải 35+45 px, banner 260×75.

## Thay đổi cấu trúc để đủ chỗ cho nhãn
- Đoạn văn: Tăng / Giảm khoảng cách đoạn vào menu Giãn dòng ▾; ba nút căn chữ theo chiều dọc gộp vào Căn chữ ▾.
- Hình: Đường, Đường nối, Khung thoại là cột biểu tượng (như các ô hình trong thư viện Hình dạng).
- Sắp xếp (Trang đầu): còn Sắp xếp ▾ và Căn chỉnh ▾; Gộp nhóm, Hủy nhóm, Xoay vào menu Sắp xếp ▾ (vẫn đủ ở thẻ Sắp xếp).

## Chỗ đã sắp xếp lại từ bản trước (vẫn giữ, lý do ghi trên trang)
1. Trang đầu: nhóm "Bản vẽ" tách thành Hình, Kiểu hình, Sắp xếp.
2. "Sửa PDF" sang đầu thẻ PDF.
3. Đoạn văn: bỏ Trái qua phải / Phải qua trái khỏi thanh.
4. Chèn: gộp Hình ảnh + Minh họa + Đa phương tiện thành Minh họa; 4 công cụ chữ nghệ thuật chuyển sang thẻ ngữ cảnh.
5. Thẻ Sắp xếp: Phân phối về nhóm Sắp xếp; Lật dọc, Lật ngang hiện thẳng; Gộp hình chỉ còn phép trên hình.
6. Thẻ Trang: giữ tên "Xoay trang".

## Câu hỏi cho chủ sở hữu
1. Ở cả ba bề rộng thư viện Kiểu hình đều thu thành nút "Kiểu hình ▾" (ở 1920 thiếu khoảng 30 px cho 3 ô), vì các nhóm khác nay giữ nhãn. Có muốn bỏ Bóng khỏi cột Tô màu/Viền để thư viện hiện 3 ô ở 1920 không?
2. Gộp nhóm, Hủy nhóm, Xoay rời Trang đầu vào menu Sắp xếp ▾ để 1366 đủ chỗ. Đồng ý không?
3. Thẻ Sắp xếp, Trang, PDF không có ở bộ tham chiếu nên chưa có chữ KeyTip của thẻ; lệnh của thẻ Trang, PDF, Phần mở rộng cũng chưa có KeyTip. Có cần đặt chữ riêng không?
4. Một số phím của bộ tham chiếu sản phẩm đang gán khác (Ctrl+Shift+C/V, F1, Alt+F8) hoặc chưa gán cho Draw (Ctrl+L/E/R/J, Ctrl+Shift+&gt;/&lt;, Ctrl+M, Ctrl+D…): cần bản vá phím tắt của Draw để khớp hình mẫu.
5. Bản dịch sản phẩm có lỗi: `STR_POOLSHEET_FILLED_BLUE` = "Lấp đầu Xanh dương" (đúng: "Lấp đầy").
6. Nhiều nhãn lệnh của Draw trong UI.po còn tiếng Anh hoặc là tên hộp thoại; tên ngắn trên hình mẫu cần được duyệt rồi đưa vào vi-overrides.
