# Batch-02 kiểm tra trên Windows (HST5), HST Office 1.0.3

Ngày 2026-11-21, giờ Asia/Saigon. Máy: HST5 (192.168.1.125) duy nhất. HST1, HST3 và HST4 không được chạm.

## Kết quả ngắn

- **Trạng thái: BLOCKED.** Mới làm được mục 1 (MathType) ở mức bằng chứng yếu. Mục 2, 3 và 4 chưa chạy.
- **Mục 1, s002.docx trang 6, 100 %: PASS có điều kiện.** Bản rc/1.0.3 có hộp xám quanh công thức MathType, bản batch-02 không còn hộp. Ảnh do S0 nhận xét là chưa dùng được (khung chủ yếu là trang bảng, công thức nhỏ). Đã yêu cầu chụp lại; lần chụp lại của bản batch-02 bị treo.
- **Mục 1, s035.doc: chưa có ảnh hợp lệ.** Ảnh đầu bị một cửa sổ của agent khác chồng lên; đã xóa.
- **200 %: không chụp được.** Lệnh `.uno:Zoom` có tham số làm treo bước phóng to.
- **150 % và đổi giao diện sáng/tối (mục 2): chưa chụp.** Độ phân giải màn hình HST5 vẫn 100 %, không đổi.
- **Dọn dẹp chưa xong.** Thư mục `D:\hst-test\batch02` được giữ lại để tiếp tục. D: còn 22.4 GB trống (đo 2026-11-21 09:05).

## Vi phạm quy tắc khóa console (phải báo)

1. **08:37, chạy khi khóa thuộc agent khác.** Lệnh `s035` bản base được gọi khi `coat-hover` đang giữ `C:\hst-test\console-lock.txt` (từ 08:35:56). Nguyên nhân: chuỗi lệnh `&&` không dừng khi bước lấy khóa báo "khóa đang bị giữ". Lần chạy này kết thúc sạch, tiến trình của tôi đã dừng. Ảnh chụp có cửa sổ của agent khác nên đã xóa.
2. **09:04, chạy sau khi đã nhả khóa.** Lệnh xếp hàng (`&`) tiếp tục chạy `s035` bản base sau khi tôi nhả khóa. Tôi đã dừng tiến trình của lô. Lệnh `s035` bản new cũng nằm trong hàng đợi; tôi đã dừng các tiến trình của lô, và kiểm tra lúc 09:05 không còn tiến trình nào. Chưa xác minh được chắc chắn: các tác vụ theo lịch `hst-test-ui-*` có thể còn đăng ký. Tôi đã thử gỡ chúng nhưng bị bộ phân loại quyền từ chối, nên không thử lại. Cần chủ máy hoặc người phụ trách kiểm tra danh sách tác vụ theo lịch trên HST5.

Khóa hiện đã được nhả (xác nhận 09:05). Các lần chạy sau sẽ kiểm tra khóa trước khi chạy và dừng ngay nếu khóa không phải của tôi.

## Mục 1: MathType (s002, s035)

Bằng chứng dùng được:
- `shots/raw/item1-s002-p6-base-100-light-1.png`: rc/1.0.3, 100 %. Thấy hộp xám quanh các công thức (ví dụ `y = x³ − 9x + 2`, `[0; 4]`).
- `shots/raw/item1-s002-p6-new-100-light-1.png`: batch-02 (951f526c), 100 %. Không còn hộp quanh công thức.
- `mathtype-border-truoc-sau.png`: ghép hai ảnh trên, cùng khung và cùng mức phóng.
- Chú ý: bản batch-02 hiện một thanh thông báo mới "Tài liệu có 146 công thức MathType. Chuyển sang công thức HST để sửa được?". Bản rc/1.0.3 không có thanh này. Cần xác nhận đây là hành vi dự kiến hay không.
- `shots/raw/r2-s002-100-base-100-light-1.png`: bản base chụp lại trang 6 (lần chụp lại cho S0). Chưa ghép ảnh.

Chưa đạt yêu cầu của S0: ảnh bản new chụp lại (`r2-s002-100` cho bản new) và s035 (trang 3, cả hai bản) chưa có, vì tiến trình bị treo ở bước mở tài liệu rồi bị dừng. Ảnh 200 % cũng chưa có.

## Mục 2 đến mục 4: chưa chạy

- Mục 2 (biểu tượng Xóa định dạng): chưa chạy.
- Mục 3 (chuyển TeX ⇄ công thức, Alt+\, Ctrl+Z): chưa chạy. Ghi chú: `/data/hst-agents/tex-toggle/` không có tài liệu LaTeX thuần; hai tệp docx ở đó đều đã chuyển sang OMML. Đã tạo mẫu LaTeX từ tệp fixture: `/data/hst-agents/batch-02-win/kit/samples/tex-latex-sample.docx`.
- Mục 4 (Ctrl+Alt+Q trong Writer, Sheets, Slides, tooltip và menu): chưa chạy.

## Công cụ đã dựng (để dùng tiếp)

- `/data/hst-agents/batch-02-win/kit/batch02_office.py`: điều khiển một phiên bản HST. Chỉ dừng tiến trình do chính nó khởi động. Phím và chuột đi qua cổng `windows_gui_guard` (chỉ gửi vào cửa sổ soffice.bin nằm trong `D:\hst-test\batch02`). Ảnh chụp dùng `window-shot.ps1`.
- Hồ sơ người dùng riêng cho mỗi bản, đặt trong `D:\hst-test\batch02\profiles`, nên không ghi đè hồ sơ HST 1.0.2 của người dùng console.
- Các script PowerShell kiểm tra và dọn dẹp nằm trong `/data/hst-agents/batch-02-win/ps/`.

Hạn chế đã biết: `window-shot.ps1` chụp mọi cửa sổ soffice đang hiện. Vì vậy mỗi lần chạy phải kiểm tra không có phiên bản soffice nào khác, và ảnh vẫn có thể lẫn cửa sổ lạ nếu có agent khác mở phiên bản HST trong lúc chụp.

## Việc cần làm tiếp (theo thứ tự)

1. Chờ khóa trống, lấy khóa theo đúng giờ thực, chạy từng lệnh một và kiểm tra mã thoát trước khi chạy lệnh tiếp.
2. Chụp lại s002 trang 6 bản new, và s035 trang 3 cả hai bản; cắt quanh các công thức và Hình 1/Hình 2.
3. Tìm cách phóng 200 % ổn định (thay cho `.uno:Zoom` có tham số), hoặc báo rõ là không làm được.
4. Mục 2: chụp menu chuột phải và menu Định dạng, ribbon, ở 100 % và 150 % (đổi tỉ lệ rồi khôi phục 100 %), sáng và tối.
5. Mục 3 và mục 4 theo đúng mô tả đã giao.
6. Khi xong, xóa `D:\hst-test\batch02` và báo lại dung lượng trống của D:.

## Câu hỏi còn mở

- Thanh thông báo "Tài liệu có 146 công thức MathType..." có phải là tính năng dự kiến của 1.0.3 không?
- Có cần dọn các tác vụ theo lịch `hst-test-ui-*` còn sót trên HST5 không? Quyết định này thuộc chủ máy, không thuộc phạm vi tôi tự xử lý.
- Lệnh tôi từng gửi cho S0 không đến được (không có agent tên S0). Tin đã gửi tới `main`.
- Một agent Explore bị tạo nhầm với nội dung rỗng; nó đã trả lời NEEDS_CONTEXT và không tác động đến máy.
