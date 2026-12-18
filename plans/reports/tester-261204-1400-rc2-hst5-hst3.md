# Kiểm thử MSI rc lần hai 1.0.5-beta.1 trên HST5 và HST3

Status: BLOCKED. Cài đặt và kiểm tra cấu hình thành công, nhưng phần lớn danh sách kiểm (mục 2-13) chưa chạy được do hộp thoại khởi động lần đầu và hộp thoại báo lỗi chắn giao diện, và công cụ tự động hóa chưa đóng được chúng. Không có mục nào được đánh dấu PASS đầy đủ.

Bản kiểm: job q261204-125125-fd77, rc ff83b766, SHA256 của MSI khớp manifest (2cbd62b0...2844). Khóa console đã giữ từ 13:50 đến 14:36 (Asia/Saigon), đã nhả, cả hai máy trả về FREE.

## Bảng kết quả

| # | Mục | Máy | Kết quả | Ghi chú ngắn |
|---|-----|-----|---------|--------------|
| 0 | Cài MSI (msiexec /i) | HST5 | PASS | Exit 0, log 16 MB, không lỗi. Xem mục "Phiên bản" bên dưới. |
| 1 | Khởi động, Writer mở, menu Tự sửa, mặc định | HST5 | KHÔNG KẾT LUẬN | Writer mở, giao diện tiếng Việt. Menu Tự sửa có đủ mục. Công tắc "Tự định dạng khi nhập" đang có dấu tích trong hồ sơ thử, trái với yêu cầu mặc định tắt. Hồ sơ mới chưa đo được vì bị hộp thoại chắn. |
| 2 | Bật công tắc, Ctrl+Z, Alt+Shift+F10, a) c) i) A. | HST5 | CHƯA CHẠY | Không bật được công tắc do hộp thoại báo lỗi chắn. |
| 3 | Nhãn "Danh sách tự động" và tìm tính năng | HST5 | CHƯA CHẠY | Nhãn trong menu là "Danh sách dấu đầu dòng và đánh số tự động", khác với nhãn trong danh sách kiểm. Xem câu hỏi mở. |
| 4 | Cuộn ở 110%/150% không vệt chữ | HST5 | CHƯA CHẠY | |
| 5 | Mẫu BHXH (33 mẫu, tạo, lưu, liên kết) | HST5 | CHƯA CHẠY | |
| 6 | Mẫu tự tạo "Mẫu thử" | HST5 | CHƯA CHẠY | |
| 7 | Chèn ảnh, Enter sau ảnh, lưu và mở lại .docx | HST5 | CHƯA CHẠY | |
| 8 | Báo lỗi, xem nội dung (không gửi) | HST5 | CHƯA CHẠY | Không gửi báo lỗi nào. |
| 9 | MathType, căn công thức | HST5 | CHƯA CHẠY | Có MathType 7 (7.12.3) trên HST5. Chưa kiểm vị trí công thức. |
| 10 | Draw: chèn trang từ .odg, .odp, .pptx, .pdf, .fodg | HST3 | CHẶN | Không mở được Draw sạch: hộp thoại chào mừng và hộp thoại báo lỗi chắn, không đóng được bằng tự động hóa. |
| 11 | Sheets: xuất PDF một trang tính | HST3 | CHƯA CHẠY | Tệp đầu vào two-sheets.xlsx đã chuẩn bị, đã xóa cùng các tệp thử. |
| 12 | Xlsx tính lại công thức (đo thời gian, băm CSV) | HST3 | CHƯA CHẠY | Chưa đến bước này. |
| 13 | Start Center, Sheets/Present/Draw, tìm "bhxh", "chèn hàng phía trên" | cả hai | CHƯA CHẠY | |

Ngôn ngữ giao diện: Writer hiển thị tiếng Việt ("Tệp tin", "Trang đầu", "Tiện ích Việt"). Hồ sơ HST5 có UILocale rỗng (theo hệ thống), nên không đặt lại gì.

## Phiên bản

- HST5, trước khi cài: HST Office 1.0.5, ProductVersion 1.0.5.100 (MSI cũ).
- HST5, sau khi cài: cùng mã sản phẩm {17697613-9B28-496C-9BC9-50E0EAA11957}, ProductVersion của MSI vẫn là 1.0.5.100. Tệp soffice.exe mang ProductVersion 1.0.5-beta.1, dùng làm dấu nhận diện bản rc.
- Vì MSI không đổi ProductVersion so với bản trước, Windows không hiển thị phân biệt rc với bản cũ. Không ghi được chỉ số bản cũ, nên chưa chứng minh được tệp cũ đã bị thay thế hoàn toàn (ngoài soffice.exe).
- HST3: bản cài sẵn không bị đụng (vẫn 1 sản phẩm). Ảnh quản trị tạo tại D:\hst-test\inst-ff83b766 có soffice.exe 1.0.5-beta.1, đã xóa khi dọn dẹp.
- MathType trên HST5: MathType 7, 7.12.3 (WIRIS).

## Chi tiết

### HST5

- Smoke, Writer mở: `hst5/smoke-writer-open-1.png`. Writer mở bằng hồ sơ mặc định của kiemtra (hồ sơ thử đã có từ trước), không phải hồ sơ sạch.
- Tab Xem lại và menu Tự sửa: `hst5/p01-review-tab-1.png`, `hst5/a01-tu-sua-menu-1.png`. Menu có: "Tùy chọn tự sửa", "Tự định dạng khi nhập" (đang có dấu tích), "Danh sách dấu đầu dòng và đánh số tự động" (không tích).
- Hồ sơ mới (prof-fresh1): gõ "1. abc" rồi Enter, không tạo danh sách. Ảnh `hst5/d01-fresh-typed-1-abc-1.png`. Đây là bằng chứng duy nhất cho mặc định tắt của danh sách tự động, và chỉ thu được trong lần chạy này.
- Các lần chụp hồ sơ mới khác (d01-blocked-welcome, d02-blocked-crash-prompt) bị chắn bởi hộp thoại, không dùng làm bằng chứng cho thao tác.

Lưu ý về tiến trình: lần chạy d02 trên HST5 bị chắn bởi hộp thoại báo lỗi "Lần trước HST Office bị đóng đột ngột" (do tôi dừng cưỡng bức ở lần trước). Các thao tác menu và gõ phím trong lần đó không có tác dụng đo được. Hộp thoại này vẫn còn trên HST5 trước khi dọn. Tiến trình soffice của lần chạy đó đã được dừng và các tệp thử đã xóa. Lúc dọn dẹp, HST5 chỉ còn bản cài HST Office 1.0.5 (1.0.5.100) như trước.

### HST3

- Ảnh quản trị tạo lúc 14:12 (msiexec /a, exit 0). Chạy Draw bằng hồ sơ D:\hst-test\rc2-261204\prof-hst3.
- Hộp thoại báo lỗi: `hst3/h10-blocked-crash-prompt-1.png`. Đây là hậu quả của việc dừng cưỡng bức lần đầu. Các nút "Không hỏi lại", "Gửi", "Không" nằm cách nhau khoảng 100 px. Không bấm "Gửi". Tôi có gửi ENTER và một lần click theo tọa độ, cả hai không đóng được hộp thoại.
- Lần click theo tọa độ (494,128) đã trượt vì không lấy được khung cửa sổ, nên click rơi vào vùng màn hình ngoài hộp thoại (màn hình HST3, khoảng trên bên trái). Không biết click đó trúng cửa sổ nào. Ảnh cửa sổ soffice sau đó không thay đổi. Đây là sai sót của tôi, cần người dùng biết.
- Hộp thoại chào mừng hồ sơ mới: `hst3/h10-blocked-welcome-1.png`. Hộp thoại này vẫn còn sau khi thử ESC, ENTER, và click vào nút "Đóng" tại (607,745). Nguyên nhân chưa rõ: API tìm cửa sổ không thấy hộp thoại, trong khi ảnh chụp thì thấy. Giả thuyết: hộp thoại thuộc tiến trình khởi động `soffice` (launcher), không phải `soffice.bin`, và cách tìm cửa sổ của tôi chưa bao phủ đúng; giả thuyết này chưa được xác nhận.

### Công cụ và tiến trình

- Các tiến trình soffice do tôi khởi động đã dừng, sau khi kiểm tra đường dẫn và thời điểm khởi động (sau 13:50). Không dừng tiến trình nào khác.
- Lần dừng bằng Stop-Process -Force đã gây ra hộp thoại báo lỗi ở cả hai máy. Đã đổi sang đóng nhẹ (CloseMainWindow) trước khi dừng.
- Cả hai máy: thư mục thử C:\hst-test\rc2-261204 đã xóa; trên HST3 đã xóa thêm D:\hst-test\rc2-261204 và D:\hst-test\inst-ff83b766. Thư mục C:\hst-test\ps chung của remote.py được giữ nguyên.
- Trên HST5 không đổi độ phân giải hay tỷ lệ hiển thị. Cửa sổ thử được đặt cố định 1426x746, không phóng to.
- Hồ sơ mặc định kiemtra trên HST5 đã bị mở bởi các lần chạy smoke, p01, a01. Có thể đã ghi lại trạng thái cửa sổ và tệp gần đây.

### Công cụ phụ trợ bên ngoài

- LibreOffice cài trên máy Linux này không mở được cả tệp xlsx và pdf ("source file could not be loaded"). Tệp .odg và .fodg được tạo tay theo ODF tối thiểu, không đại diện đầy đủ cho tệp thật. Tệp .odp lấy từ tests/output/vba-save-format, tệp .pptx và .pdf lấy từ tests/output.

## Critical issues

1. Chưa có kết quả PASS nào cho mục 2-13. Đây là phần lớn danh sách.
2. Hộp thoại khởi động lần đầu và hộp thoại báo lỗi chắn Writer/Draw. Chúng xuất hiện ở mọi hồ sơ mới hoặc sau dừng cưỡng bức. Công cụ hiện không đóng được chúng đáng tin cậy. Nếu hộp thoại báo lỗi bị bấm "Gửi" ngoài ý muốn, sẽ có báo lỗi gửi đi; trong lần này không xảy ra.
3. Công tắc "Tự định dạng khi nhập" đang bật trong hồ sơ thử của HST5, trái với yêu cầu mặc định tắt. Cần đo trên hồ sơ mới sạch.
4. Lệnh tự động sửa trong menu có nhãn "Danh sách dấu đầu dòng và đánh số tự động", khác nhãn "Danh sách tự động" trong danh sách kiểm.

## Khuyến nghị

1. Tạo hồ sơ mẫu đã qua hộp thoại khởi động (một lần, trên máy thử, có xác nhận của chủ dự án) rồi copy làm hồ sơ mặc định của kịch bản; cách này tránh hộp thoại lần đầu cho các ca sau.
2. Điều tra cách đóng hộp thoại thuộc tiến trình launcher (`soffice`), hoặc dùng UI Automation thay vì tọa độ. Chỉ thêm cơ chế đóng hộp thoại khi đã xác minh được tiêu đề và nút đích, và không bao giờ bấm "Gửi".
3. Chạy lại toàn bộ danh sách với hồ sơ sạch sau khi sửa công cụ. Chạy mục 10 trước vì HST3 đang chặn các mục 11-12.
4. Ghi chú bản ProductVersion của MSI không đổi giữa các bản rc, để phát hành có thể nhận diện bản.

## Câu hỏi còn mở

1. "Tự định dạng khi nhập" có được phép bật mặc định không? Yêu cầu nói tắt, quan sát hiện bật trong hồ sơ thử (có thể do hồ sơ cũ).
2. Nhãn chính thức của lệnh danh sách tự động là gì: "Danh sách tự động" hay "Danh sách dấu đầu dòng và đánh số tự động"?
3. Có muốn chủ dự án đóng thủ công hộp thoại chào mừng/báo lỗi trên HST3 một lần để tiếp tục mục 10-12, hay cần công cụ tự động hóa tốt hơn trước?
4. Có cần phục hồi ảnh quản trị D:\hst-test\inst-ff83b766 trên HST3 không? Đã xóa theo yêu cầu "xóa tệp thử".
5. Cú click lạc tọa độ (494,128) trên HST3 lúc 14:23 có gây tác dụng không? Cần kiểm tra trực tiếp trên máy hoặc xác nhận với chủ dự án.

## Tệp bằng chứng

- Ảnh và log: /home/office/plans/reports/assets/rc2-test-261204/
- Log hai máy: /home/office/plans/reports/assets/rc2-test-261204/hst5-shots-log.txt và /home/office/plans/reports/assets/rc2-test-261204/hst3-shots-log.txt

## Cập nhật 15:11: lượt thứ hai theo chỉ thị của coordinator (kết quả mới)

Kết luận ngắn: vẫn không có mục nào PASS mới ngoài mục đã ghi. Lượt này dừng sớm vì điều kiện console không an toàn cho thao tác giao diện, không phải vì hết thời gian. Chi tiết dưới đây.

### Bảng mới

| # | Mục | Máy | Kết quả | Ghi chú |
|---|-----|-----|---------|---------|
| 0 | Cài lại MSI ff83b766 | HST5 | PASS | msiexec /i exit 0. soffice.exe sha256 7ee47e2b... khớp ảnh quản trị HST3 (cùng MSI). Lý do cài lại: máy có thể đã đổi bản trong lúc khác. |
| 1 | Mặc định danh sách tự động TẮT (ApplyNumbering) | HST5 | PASS (lượt trước, hồ sơ mới) | d01-fresh-typed-1-abc-1.png: "1. abc" + Enter không tạo danh sách. |
| 2 | Bật công tắc, Ctrl+Z, Alt+Shift+F10, a) c) i) A., "- abc" | HST5 | CHƯA KẾT LUẬN | Lượt này 3 lần chạy không đo được: lần 14:42 và 14:51 chụp được Writer nhưng ô soạn thảo trống hoặc có chữ "{ENTER}" gõ nguyên văn (lỗi kịch bản, đã sửa); lần 15:00 bị Edge chiếm tiêu điểm nên phím bị chặn. |
| 3 | Nhãn lệnh, tìm tính năng | HST5 | CHƯA KẾT LUẬN | Lần 15:06 bị chặn vì tiêu điểm ở Edge. Ảnh chụp không dùng được. |
| 4-9 | Cuộn zoom, BHXH, Mẫu thử, ảnh + Enter, Báo lỗi, MathType | HST5 | CHƯA CHẠY | Không đủ điều kiện an toàn để tiếp tục (xem bên dưới). |
| 10-13 | Draw, Sheets PDF, xlsx tính lại, mục khác | HST3 | CHƯA CHẠY | Không khởi động thêm ca nào trên HST3 sau khi phát hiện phiên điều khiển từ xa. |

### Tình trạng console (đọc, không gửi input)

- HST5, 15:00: một cửa sổ Edge (msedge, "Lệnh quen thuộc ở đâu? · Hướng dẫn HST Office", Profile 1) phủ toàn màn hình (-8,-8 1928x1040) và giữ tiêu điểm. UltraViewer cũng đang chạy. Cửa sổ Edge không phải của tôi. Hộp báo lỗi HST Office cũ vẫn nằm dưới Edge.
- HST3, 15:08: tiêu điểm ở "Brother Status Monitor", UltraViewer đang chạy, không có cửa sổ soffice.
- Cả hai máy: không còn cửa sổ soffice nào của lượt này.

### Việc tôi đã làm sai, cần chủ dự án biết

1. Trong các lượt 15:00-15:05 trên HST5, các cú click theo tọa độ (945,49), (252,112), (300,188), (700,400) đã rơi vào cửa sổ Edge toàn màn hình, không phải Writer. Tôi không biết các click đó đã làm gì trong Edge. Cần kiểm tra cửa sổ Edge đó.
2. Lượt 14:23 trên HST3: click lạc tọa độ (494,128) trên màn hình. Lượt kiểm tra 15:08 không thấy dấu hiệu bất thường của soffice, nhưng không xác định được tác động của click đó lên ứng dụng khác.
3. Kịch bản gõ phím (lượt 14:42-14:51) gõ "{ENTER}" nguyên văn vào tài liệu do lỗi kịch bản. Các tài liệu thử này đã đóng cùng tiến trình.
4. Lượt 14:36 tôi đã dừng cưỡng bức soffice của mình, nên hộp "Lần trước HST Office bị đóng đột ngột" hiện lại trong các lần sau. Đã thêm bước xóa chỉ mục phục hồi trong bản sao hồ sơ thử, nhưng hộp này vẫn hiện do tiến trình trước chưa đóng sạch (tài liệu chưa lưu chặn WM_CLOSE, nên kịch bản chuyển sang kill). Đây là lỗi của kịch bản dọn, không phải của bản rc.

### Trạng thái cuối

- Khóa console HST3 và HST5 đã nhả (FREE). Lần này không giữ khóa khi chờ.
- HST5: bản rc 1.0.5-beta.1 (ff83b766) vẫn cài, soffice.exe 1.0.5-beta.1. Đã dừng đúng tiến trình soffice của lượt này (kiểm đường dẫn và giờ khởi động). Đã xóa C:\hst-test\rc2-261204 và C:\hst-test\rc2prof (bản sao hồ sơ kiemtra, không phải hồ sơ gốc). Hồ sơ gốc kiemtra không bị sửa nội dung bởi lượt này (chỉ đọc và sao chép).
- HST3: đã xóa D:\hst-test\rc2-261204, C:\hst-test\rc2-261204, D:\hst-test\inst-ff83b766. Bản cài sẵn HST3 không đụng (1 sản phẩm). Ảnh quản trị phải tạo lại nếu cần; MSI nằm trong /data/hst-build-queue/out/q261204-125125-fd77.
- Ảnh và log lượt này: /home/office/plans/reports/assets/rc2-test-261204/hst5-r2/ (hầu hết là ảnh lỗi, không dùng làm bằng chứng PASS; s3b-*.png và b-*.png cần xem lại trong điều kiện console sạch).

### Câu hỏi mở (cập nhật)

1. Cửa sổ Edge toàn màn hình và UltraViewer trên HST5/HST3 là của ai? Có đang có người điều khiển từ xa không? Tôi chỉ tiếp tục khi console không có phiên người khác.
2. Chủ dự án có chấp nhận rủi ro tiếp tục khi có UltraViewer không? Nếu có, nên chạy khi máy không có phiên điều khiển.
3. Click lạc trên Edge (HST5, 15:00-15:05) và click lạc trên HST3 (14:23): cần kiểm tra thủ công. Tôi không xác định được tác động.
4. "Tự định dạng khi nhập" là mặc định bật của LibreOffice (theo chỉ thị coordinator). Tôi chưa xác minh điều đó trong mã nguồn; lượt đo hồ sơ mới của tôi chỉ đo được danh sách tự động.
5. Cần ảnh quản trị HST3 để chạy mục 10-12: tạo lại từ MSI q261204 khi được phép.

## Cập nhật 15:55: chuyển sang HST1 và HST4 (headless, không UI)

Theo chỉ thị coordinator: ngừng hoàn toàn thao tác UI trên HST5 và HST3 (chỉ đọc), chạy phần không cần giao diện trên HST1 và HST4. Không đụng D:\hst-build trên HST4. Không bấm "Gửi" ở bất kỳ bước nào.

### Điều kiện trước khi chạy (chỉ đọc)
- HST1: console có phiên kiemtra, rảnh 1671 s khi đo; có Chrome, Edge và UltraViewer chạy nền. Đã chạy.
- HST4: console kiemtra rảnh 188543 s; có UltraViewer nền. Đã chạy.
- Đo rảnh bằng lệnh ui chỉ đọc GetLastInputInfo, không gửi phím/chuột.

### Ảnh quản trị
- HST1 và HST4: msiexec /a MSI q261204-125125-fd77 (sha256 2cbd62b0...2844) vào D:\hst-test\inst-ff83b766. soffice.exe sha256 7ee47e2b... trùng với HST5 và HST3.

### Kết quả

| # | Mục | Máy | Kết quả | Bằng chứng / ghi chú |
|---|-----|-----|---------|-----------------------|
| 12 | Xlsx tính lại (fheavy-nocache.xlsx, 915 015 ô) | HST1 | PASS (thời gian và giá trị); IsHungAppWindow không đo | Nạp qua UNO headless, hồ sơ làm nóng trước. Mặc định: 14.52 s. HST_LOAD_RECALC_TICK_MS=off: 14.35 s. Đối chứng 1.0.4: 119.94 s. CSV giá trị băm sha256 7b0b63f0...01 giống nhau ở cả ba. Ảnh cửa sổ/IsHungAppWindow và thanh tiến trình chưa đo vì cần phiên giao diện. |
| 11 | Xuất PDF một trang tính | HST4 | PASS (số trang); nội dung chữ chưa kiểm | Sổ hai trang tính đều có dữ liệu: toàn bộ sổ 2 trang; chọn trang tính 2 (Selection) 1 trang. Đếm /Count trong PDF. Lần đầu sheet trống nên cả hai đều 1 trang; đã điền dữ liệu rồi chạy lại. |
| 5 | Mẫu BHXH | HST4 | PASS một phần | 33 tệp mẫu trong 4 thư mục: 9 văn bản (6 đơn vị, 3 nội bộ), 24 bảng tính (5 đơn vị, 19 nội bộ). Không mẫu nào chứa "thuvienphapluat" (quét 33 mẫu). Tạo tài liệu qua UNO từ TK1-TS, 01-ĐĐ, TK3-TS (mở được, 5072 ký tự) và D02-LT (xlsx): tệp lưu không chứa "thuvienphapluat". Chưa kiểm: nhóm "Biểu mẫu BHXH — …" và tìm "BHXH" trong Trình quản lý mẫu (cần giao diện), điền thử chi tiết. |
| 10 | Draw: chèn trang từ .odg, .odp, .pptx, .pdf, .fodg | HST4 | KHÔNG KẾT LUẬN (phương pháp) | Dispatch .uno:ImportFromFile (Insert Page from File) không thêm trang nào trong cả 5 tệp (1 → 1). Có thể lệnh cần hộp chọn trang, không chạy được headless. Chưa phải bằng chứng sản phẩm lỗi. Hai tệp .odg và .fodg do tôi viết tay theo ODF tối thiểu, không đại diện đầy đủ. |
| 9 | MathType | — | CHƯA CHẠY | Cần giao diện; chủ dự án tự thử theo chỉ thị. |
| 2, 3, 4, 6, 7, 8 | Tự sửa, nhãn, cuộn zoom, mẫu thử, ảnh, Báo lỗi | — | CHƯA CHẠY | Thuộc nhóm cần mắt/UI, chủ dự án tự thử trên HST5 theo chỉ thị. |

Đối chiếu CSV: các số đo trên dùng cùng tệp đầu vào và cùng quy trình xuất CSV (mọi ô của mọi trang tính, getDataArray, repr cho số).

### Click lạc và tác động chưa xác định (báo cáo đầy đủ)
1. HST5, 15:00-15:05: các cú click theo tọa độ (945,49), (252,112), (300,188), (700,400) rơi vào cửa sổ Edge toàn màn hình ("Lệnh quen thuộc ở đâu? · Hướng dẫn HST Office", Profile 1), không phải Writer. Không biết click đã làm gì trong Edge. Không tìm cách sửa gì trong Edge.
2. HST3, 14:23: click theo tọa độ (494,128) trên màn hình, do không lấy được khung hộp thoại. Lượt kiểm tra ngày 15:08 chỉ thấy Brother Status Monitor đang có tiêu điểm và UltraViewer; không có cửa sổ soffice nào. Tác động của click không xác định.
3. Các lượt UI trước đó trên HST5 đã tạo nhiều tài liệu Writer chưa lưu và dừng bằng cách buộc đóng; đã dừng các tiến trình của chính mình. Hộp "Lần trước HST Office bị đóng đột ngột" có thể còn trong hồ sơ thử đã xóa (hồ sơ sao chép, không phải hồ sơ gốc kiemtra).

### Dọn dẹp
- HST5, HST3: đã dừng tiến trình soffice của mình và xóa thư mục thử; khóa console đã nhả. Không đụng thêm lần này.
- HST1, HST4: CHƯA dọn. Lệnh xóa D:\hst-test\rc2-261204 (MSI và tệp thử, cả hai máy), và xóa D:\hst-test\inst-1.0.4 trên HST1 (ảnh đối chứng 1.0.4) bị bộ phân loại an toàn từ chối. Không lách qua. Người dùng quyết định khi nào xóa. Ảnh quản trị 1.0.5 (D:\hst-test\inst-ff83b766) được giữ lại. Không có tiến trình soffice nào còn chạy từ lượt này.
- Bằng chứng nhỏ (số đo, PDF, docx/xlsx đầu ra, log) đã lưu tại /home/office/plans/reports/assets/rc2-test-261204/hst1-hst4-headless/.

### Câu hỏi mở (cập nhật)
1. Có cho phép xóa D:\hst-test\rc2-261204 trên HST1 và HST4, và D:\hst-test\inst-1.0.4 trên HST1 không?
2. Mục 10 (Draw chèn trang từ tệp): cần kiểm trên giao diện trên HST4 (khi console rảnh) hay chủ dự án tự thử? Dispatch headless không cho kết luận.
3. IsHungAppWindow và thanh tiến trình "Đang tính lại công thức…" của mục 12 cần phiên giao diện; có muốn làm trên HST4 khi không có phiên người dùng không?
4. Edge trên HST5 và click lạc: chủ dự án kiểm tra thủ công được không?
5. Tự định dạng khi nhập mặc định bật: vẫn chưa xác minh trong mã nguồn.

## Cập nhật 16:00: IsHungAppWindow và thanh tiến trình khi mở fheavy-nocache.xlsx (HST4 rc, HST1 1.0.4)

Phương pháp: probe điều chỉnh từ rcp-probe.ps1 (bản gốc kết thúc bằng Stop-Process -Force và chụp toàn màn hình nên không dùng). Bản này: hồ sơ mới gieo sẵn welcome_shown=true (không có hộp chào mừng hay phục hồi), mở bằng dòng lệnh, lấy mẫu IsHungAppWindow mỗi giây trên các cửa sổ soffice.bin, chụp hình chữ nhật cửa sổ chính ở 5, 15, 25 s, đóng bằng CloseMainWindow, không kill. Chạy trong phiên console (ui). Tệp đầu vào fheavy-nocache.xlsx (5.7 MB), tick mặc định (không đặt HST_LOAD_RECALC_TICK_MS).

Điều kiện: HST4 console kiemtra rảnh 190590 s, không có ai gõ phím; có UltraViewer nền. HST1 console rảnh 689 s khi chạy (bản 1.0.4).

### Kết quả

| Bản | Mốc tiêu đề tài liệu hiện | CPU bận | IsHungAppWindow | Ghi chú |
|---|---|---|---|---|
| 1.0.5 rc ff83b766 (HST4) | 19.6 s | 7 s đến 15 s, rồi thấp đến 19.6 s | 0 ở mọi mẫu có cửa sổ (19.6 s đến 29.8 s) | Từ 1.1 s đến 19.6 s không có cửa sổ soffice hiển thị nên không lấy được cờ hung cho khoảng này. Cửa sổ con "Mẹo của ngày: 1/20" xuất hiện khoảng 22 s, hung=0. Đóng êm: còn 0 tiến trình. |
| 1.0.4 (HST1) | 129.5 s | 8 s đến 126 s | 0 ở mọi mẫu có cửa sổ (129.5 s đến 139.7 s) | Cùng mẫu thời gian: không có cửa sổ hiển thị trong khoảng 1 đến 129 s. Cửa sổ "Mẹo của ngày: 1/20" xuất hiện khoảng 134 s. Đóng êm KHÔNG thành công: còn 2 tiến trình soffice 1.0.4 (do lượt này mở), cửa sổ Mẹo chặn. Không kill. |

Thời gian từ khởi động đến tiêu đề tài liệu (wall clock, GUI): 19.6 s (1.0.5) so với 129.5 s (1.0.4). Đối chiếu với headless UNO trước đó: 14.5 s so với 119.9 s. Thứ tự và tỉ lệ nhất quán.

Thanh tiến trình "Đang tính lại công thức…": KHÔNG chụp được. Thanh tiến trình (nếu có) nằm trong khoảng 1 đến 19.6 s khi chưa có cửa sổ hiển thị. Thanh thông báo của tài liệu sau khi mở (lưu ý như sau) đọc được trên màn hình 1.0.5 lúc 25 s: "Tệp không có kết quả công thức lưu sẵn nên đã được tính lại (453,000 công thức, 7 giây)". Ảnh chụp t25 có cửa sổ UltraViewer của người khác hiện ID và mật khẩu truy cập từ xa, nên tôi đã xóa cả ảnh t05, t15, t25 khỏi báo cáo và không ghi mật khẩu vào đây. Chỉ còn timeline.txt của lượt đo.

### Ghi nhận bất thường cần chủ dự án biết
1. HST1: sau lượt 1.0.4, hai tiến trình soffice 1.0.4 do tôi mở vẫn chạy. Hộp "Mẹo của ngày: 1/20" của 1.0.4 chặn lệnh đóng. Không kill theo chỉ thị. Đường dẫn: D:\hst-test\inst-1.0.4 và D:\hst-test\rc2-261204. Cần người quyết định đóng bằng tay trên máy.
2. HST1 có phiên console khác đang mở: Excel (ext-web), Word, PowerPoint, Chrome (một tab có tiêu đề liên quan đến crack phần mềm), vidIQ, và PowerShell "Administrator" (kích hoạt Office). Không phải tôi. Tôi không tương tác với các cửa sổ này.
3. Cửa sổ "Mẹo của ngày" xuất hiện cả ở bản rc: hồ sơ gieo sẵn welcome_shown không tắt mẹo. Đây là mặc định hồ sơ; không phải lỗi hồi quy đã xác định.
4. Đã xóa khỏi báo cáo ba ảnh (t05, t15, t25) vì chụp phải cửa sổ UltraViewer có thông tin truy cập từ xa; đây là sai sót của bước chụp, đã sửa để chỉ chụp hình chữ nhật cửa sổ soffice trong các lần sau (vẫn không che được cửa sổ đè lên nếu có).

### Trạng thái cuối
- HST4: không còn tiến trình soffice của lượt này. Thư mục D:\hst-test\rc2-261204 và D:\hst-test\inst-1.0.4 (nếu có trên HST4) giữ nguyên chờ chủ dự án, theo chỉ thị.
- HST1: thư mục D:\hst-test\rc2-261204 và D:\hst-test\inst-1.0.4 giữ nguyên. Hai tiến trình soffice 1.0.4 còn chạy (xem mục 1 ở trên).
- Bằng chứng: /home/office/plans/reports/assets/rc2-test-261204/hst4-probe-rc/rc2/timeline.txt và /home/office/plans/reports/assets/rc2-test-261204/hst1-probe-104/timeline.txt
- Mục 10 (Draw) bỏ theo chỉ thị coordinator.
