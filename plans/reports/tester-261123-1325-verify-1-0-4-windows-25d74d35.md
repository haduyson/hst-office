# Kiểm HST Office 1.0.4 Windows, main 25d74d35, trên HST5

Ngày 23/11/2026, giờ Asia/Saigon. Gói kiểm: artifact `hst-office-windows-msi-45105329149` của run 45105329149 (main 25d74d35, Desktop Windows trial, success). File `HSTOffice_1.0.4_Win_x86-64_en-US_vi.msi`, SHA-256 `f5e1390b9a14d196fa991301197b2e205e95c60d2a466169832802d74be8235f`, khớp SHA256SUMS. Ảnh và kết quả JSON: `/home/office/plans/reports/assets/verify-1-0-4-windows-25d74d35/`.

## Kết luận

Bản 1.0.4 đạt 6 trên 8 mục. Hai mục cần chủ dự án quyết định trước khi phát hành:

- Mục 8: bấm đúp công thức MathType không mở MathType trên HST5. Lỗi tái hiện trên 1.0.4 (cả profile đang dùng lẫn profile mới) và trên 1.0.3 cùng máy.
- Mục 5: ghi đè tệp chỉ đọc không treo ứng dụng, nhưng hộp xác nhận và hộp lỗi hiện bằng tiếng Anh. Hành vi giống hệt 1.0.3.

## Kết quả theo mục

| # | Mục | Kết quả | Bằng chứng |
|---|---|---|---|
| 1 | Cài đè MSI lên 1.0.3; About | ĐẠT | `01-about-104.png` |
| 2 | Start Center → Bảng tính: lưới, A1, cuộn, rê chuột | ĐẠT | `03-sheets-a1-104.png`, `04-sheets-scroll-104.png` |
| 3 | Hộp "Lỗi" khi mở Start Center | KHÔNG TÁI HIỆN | `02-start-center-104.png` |
| 4 | Xóa khỏi danh sách; xóa cả danh sách; không crash | ĐẠT | `05-…`, `05b-…`, `06-…`, `06b-…`, `06d-…` |
| 5 | Lưu thành ghi đè tệp chỉ đọc | LỖI về giao diện, không treo | `07-…` đến `07e-…` |
| 6 | Hộp đóng có nút Lưu; hộp Mở/Lưu; trộn thư | ĐẠT, kèm lưu ý tiếng Anh | `08-…`, `08b-…`, `08c-…` |
| 7 | Khởi động không crash | ĐẠT | `results-*.json`, event log |
| 8 | Bấm đúp MathType mở MathType | LỖI | `09-…`, `09b-…`, `09c-…` |

### Mục 1: cài đè và About

Cài đè chạy bằng `msiexec /qn` với mã thoát 0 và gỡ 1.0.3 trong cùng giao dịch. Đăng ký còn lại đúng một bản: HST Office 1.0.4.10000, mã `{F5EDDE72-111A-4C78-83CB-7929757FA5E1}`, cài tại `C:\Program Files\HSTOffice\`. Hộp Giới thiệu hiện "Phiên bản: 1.0.4 (X86_64)". Dòng bản quyền đọc "Phần mềm độc quyền của HASON TECH, có sử dụng phần mềm nguồn mở — xem Trợ giúp → Thông tin giấy phép". Không còn chữ AGPL.

### Mục 2: Sheets từ Start Center

Lần khởi động đầu tiên sau khi cài đè: bấm ô "Bảng tính" trên Start Center, hộp Calc mở. Lưới, các đường kẻ, khung A1 và số liệu đều hiện đúng. A1 = 12345 và C3 = 24690 (công thức `=A1*2`). Rê chuột qua ô và cuộn 5 nấc không làm đổi dữ liệu.

Lưu ý: lượt 1.0.3 đối chứng không phải lần đầu sau cập nhật nên không tái hiện được lưới trắng. Vì vậy kết quả này không chứng minh bản sửa cf998cf7 đã có hiệu lực so với 1.0.3, chỉ xác nhận 1.0.4 hiển thị đúng ở lần đầu sau cập nhật.

### Mục 3: hộp "Lỗi"

Không thấy hộp nào trong lần khởi động đầu tiên của 1.0.4. Các lượt sau cũng không có hộp lỗi nào trong ảnh. Nội dung hộp "Lỗi" của lượt trước không được ghi lại và không tái hiện được, nên không rút ra nguyên nhân.

### Mục 4: xóa khỏi danh sách

- Chuột phải "Thử chỉ đọc 1.0.4.docx" trên Start Center mở menu Mở / Mở vị trí tệp / Ghim / "Xóa khỏi danh sách". Bấm mục này, tệp biến khỏi danh sách và danh sách còn 4 mục. Office vẫn chạy.
- Xóa cả danh sách nằm ở Tệp tin → Tài liệu vừa mở → "Xóa danh sách", không nằm trên trang Start Center. Bấm mục này hiện hộp "Xóa tài liệu gần đây" với dòng "Không thể hoàn tác thao tác này. Bạn có muốn xóa tất cả tài liệu gần đây không?" và nút Không/Yes. Bấm Yes thì danh sách trống, hiện "Chưa có tài liệu gần đây". Office vẫn chạy, không crash.

Chữ trên nút là "Xóa", không phải "Xoá" như trong đề bài.

### Mục 5: ghi đè tệp chỉ đọc

Chuỗi thao tác: mở tệp có thuộc tính Read-only → Tệp → Lưu thành → bấm Lưu → hộp xác nhận → Yes → hộp lỗi → OK.

- Hộp xác nhận là "Confirm Save As", tiếng Anh: "Thử chỉ đọc 1.0.4.docx already exists. Do you want to replace it?" với nút Yes và No.
- Hộp lỗi có tiêu đề "Lưu thành", tiếng Anh: "This file is set to read-only. Try again with a different file name." Hộp này nằm giữa màn hình, không bị khuất. Lượt trước không chụp được vì ảnh chỉ lấy khung cửa sổ.
- Bấm OK, hộp Lưu thành vẫn mở. Trong 60 giây Windows không báo "Not Responding" (IsHungAppWindow = false).

Kết luận: không treo tiến trình. Hộp chờ người dùng bấm, nên lượt trước có thể thấy như treo khi hộp không hiện trong ảnh. Hành vi này có từ 1.0.3 y hệt. Lỗi là chuỗi tiếng Anh trong giao diện tiếng Việt, và người dùng phải tự đóng hộp Lưu thành.

### Mục 6: hộp đóng, Mở/Lưu, trộn thư

- Đóng tài liệu đã sửa: hiện "Lưu tài liệu?" với "Lưu thay đổi vào tài liệu … trước khi đóng?" và các nút Lưu / Không lưu / Hủy, tiếng Việt. Nút Lưu có mặt.
- Mở: hộp Windows tiếng Việt, tiêu đề "Mở", ô "Tên tệp tin", "Mọi tệp tin", nút Mở và Hủy.
- Trộn thư: "Trợ lý trộn thư" mở đúng.

Lưu thành (hộp Save As) tiếng Việt, nhưng hai hộp xác nhận và lỗi ở mục 5 là tiếng Anh.

### Mục 7: khởi động

Hơn 10 lần khởi động trên 1.0.4, không lần nào crash hoặc có hộp lỗi. Application log từ 14:20 không có sự kiện lỗi nào của soffice. Bản cài 1.0.4 không gặp lỗi COM khi khởi động. Không tái hiện được HSTO-000048 nên không xác nhận được bản sửa; chỉ xác nhận không có lỗi trong các lần thử.

### Mục 8: bấm đúp MathType

Tệp thử là bản sao của `s011-p-001-9047b836.docx` (fixture MathType có sẵn trên HST5, không phải tài liệu người dùng và không tự tạo trong lượt này). Có 107 đối tượng CLSID `0002CE03` và 1 đối tượng khác.

Bấm đúp công thức (đã chọn bằng API để cuộn tới) hiện hộp "Thông tin": "Không mở được đối tượng nhúng này để chỉnh sửa: máy tính chưa cài chương trình đã tạo ra nó (ví dụ MathType với công thức MathType), hoặc hệ điều hành không chạy được đối tượng OLE của Windows. Đối tượng vẫn hiển thị và in như cũ." MathType không mở.

Đã thử:
- 1.0.4, profile đang dùng của tài khoản kiemtra: lỗi.
- 1.0.4, profile mới: lỗi.
- 1.0.3 trên cùng máy: lỗi.

Đăng ký trên HST5: MathType 7.12.3 (DSMT7) là bản 32-bit, `C:\Program Files (x86)\MathType\MathType.exe`. Khoá `{0002CE03-0000-0000-C000-000000000046}` chỉ có trong `HKCR\WOW6432Node\CLSID`. `HKCR\CLSID` 64-bit không có khoá này, nhưng ProgID `Equation.DSMT4` trỏ tới CLSID đó. Tiến trình HST 64-bit do đó không nạp được. Đây có khả năng là nguyên nhân, chưa được xác nhận bằng mã nguồn.

Lưu ý quan trọng: báo cáo lượt trước (`tester-261123-0640-verify-1-0-4-windows.md`) ghi mục này là Đạt trên gói nhãn 1.0.3, với cùng tệp và cùng máy. Lượt này không tái hiện được kết quả đó, và tôi chưa giải thích được chênh lệch.

Chưa kiểm trong lượt này: Ctrl+Alt+Q, lỗi "Too many windows", Ctrl+Z và việc mở lại công thức đã lưu.

## Phương pháp và trạng thái máy

- Thu nhỏ (không đóng) cửa sổ Windows Terminal đang che màn hình ở đầu mỗi lượt và khôi phục khi kết thúc. Không đổi tỉ lệ hiển thị.
- Mỗi lượt khóa console không quá 15 phút, trong giới hạn 20 phút.
- Không chạm HST4, HST1 và USB token.
- Tài liệu thử nằm trong `C:\hst-test\v104\docs`: "Thử 1.0.4 — Văn bản.docx", "Thử 1.0.4 — Bảng tính.xlsx", "Thử chỉ đọc 1.0.4.docx" (còn thuộc tính Chỉ đọc), "Thử MathType 1.0.4.docx".
- Profile của tài khoản kiemtra (`%APPDATA%\HSTOffice\4`) được dùng, nên danh sách Gần đây đã bị xóa trắng ở mục 4. Đây là dữ liệu của tài khoản thử trên máy test.
- Để đối chiếu mục 8, HST5 đã được gỡ 1.0.4, cài 1.0.3 (`HSTOffice_1.0.3_Win_x86-64_en-US_vi.msi`, SHA-256 314f105a…), rồi gỡ 1.0.3 và cài lại 1.0.4. Một lần hạ cấp trực tiếp bằng msiexec bị lỗi 1603 (log `C:\hst-test\v104\install-103-rollback.log`), nên phải gỡ trước.
- Hiện không có tiến trình soffice nào đang chạy trên HST5. HST5 đang có HST Office 1.0.4.10000.
- Tải artifact bằng `gh run download` mất khoảng một giờ vì mạng chậm, không bị đứt.

## Việc còn mở

1. Mục 8: chủ dự án cần quyết định có chặn phát hành không. Cần xác định vì sao 1.0.3 đạt trong lượt 06:40 nhưng lỗi hôm nay, và HST 1.0.4 có đọc đăng ký COM 32-bit của MathType hay không (liên quan A8 trong plan).
2. Mục 5 và chuỗi tiếng Anh trong hộp xác nhận "Confirm Save As" và hộp lỗi read-only: chủ dự án có muốn Việt hoá trước khi phát hành không.
3. Mục 3: nội dung hộp "Lỗi" của lượt trước chưa rõ. Nếu cần, phải kiểm lại trên profile mới đúng như lượt trước.
4. Gói cuối main 113ee898 (run 45122253494) chưa được kiểm. Lượt này chỉ kiểm 25d74d35 theo yêu cầu.

Status: DONE_WITH_CONCERNS
Summary: Bản 1.0.4 (25d74d35) cài đè được và đạt các mục 1, 2, 4, 6, 7. Mục 3 không tái hiện. Mục 5 không treo nhưng hộp xác nhận và hộp lỗi bằng tiếng Anh, giống 1.0.3. Mục 8 bấm đúp MathType không mở được, lỗi tái hiện trên 1.0.4 và 1.0.3 trên cùng máy, mâu thuẫn với kết quả đạt của lượt 06:40.
