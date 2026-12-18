# Kiểm cuối bằng giao diện thật, rc lần bốn 1.0.5 (bd992f26), Windows HST4

Status: DONE_WITH_CONCERNS

**Có chặn phát hành: CÓ.** Cả MSI và .deb của bd992f26 vẫn đóng gói 33 mẫu BHXH cũ, tức bản sửa de0e7fe0 (tiếng Việt, TK1-TS không trang trắng) không vào gói. Nguyên nhân là lỗi phụ thuộc trong build, không phải lỗi mã của mẫu. Mọi mục còn lại đều ĐẠT.

| Mục | Kết quả (Windows HST4) | Ghi chú ngắn |
|---|---|---|
| F. Mẫu DOTX ▸ Duyệt ▸ "Mau f1" | ĐẠT | Ra `Mau f1.dotx`. Có ở trang Mới (nhóm "Mẫu của tôi"), Trình quản lý mẫu và Start Center ▸ Từ mẫu…. Mở thành "Không tên 1" có chữ "Noi dung mau F1 DOTX". |
| F. Mẫu văn bản ODF (.ott) | ĐẠT | `Mau f1 odf.ott` |
| F. Bấm đúp định dạng DOTX | ĐẠT | `Mau f1 dup.dotx` |
| F. Tệp ▸ Mẫu ▸ Lưu dạng mẫu | ĐẠT | `Mau f3.ott`, "Mẫu của tôi" được chọn sẵn |
| F. Sheets .xltx / .ots | ĐẠT / ĐẠT | `Mau f4 xltx.xltx`, `Mau f4 ots.ots` |
| F. Slides .potx / .otp | ĐẠT / ĐẠT | `Mau f5 potx.potx`, `Mau f5 otp.otp` |
| F. .doc / .xls / .ppt qua Duyệt | ĐẠT | `Thu doc.doc`, `Thu xls.xls`, `Thu ppt.ppt` (không ra .wps/.et/.dps) |
| G. Ảnh Writer (Enter, End, Ctrl+End, gõ thẳng, ảnh 2, bấm dưới ảnh rộng) | ĐẠT | Xem chi tiết |
| M. Xuất PDF thẳng, trang tính 2 | ĐẠT | 1 trang, không có tên trang tính |
| M. Chọn cả hai (Shift+bấm) ▸ Xuất PDF | ĐẠT | 2 trang |
| M. Tùy chọn xuất PDF ▸ Trang tính đang chọn | ĐẠT | 1 trang |
| M. Ô "In số trang" | ĐẠT | Mặc định tắt. Bật thì có "Trang 1"/"Trang 2". Mở lại hộp thì ô lại tắt. |
| M. Nút Số trang (Bố trí trang) | ĐẠT | Nút sáng khi bật. "Đầu trang và chân trang" hết mờ và mở được hộp "Chân trang (phải)". |
| H. Tự sửa | ĐẠT | Mặc định tắt. Bật thì ra danh sách, có nút nổi; Ctrl+Z đúng. Alt+Shift+F10 mở menu và **chụp được**; Enter hoàn tác. Cho ra a)…d) và c) d) e). |
| B. "BHXH" trong Trình quản lý mẫu: 33 mẫu | ĐẠT | Đếm qua UITest: 33 |
| B. TK1-TS: 4 trang, vi-VN | **KHÔNG ĐẠT** | 5 trang, trang 2 trắng. Ngôn ngữ "Bồ Đào Nha (Bra-xin)". Do đóng gói mẫu cũ. |
| B. D02-LT + trang tính mới ▸ PDF | ĐẠT (PDF) / **KHÔNG ĐẠT (ngôn ngữ)** | PDF không có tên trang tính. Ô vẫn en-US, cũng do mẫu cũ. |
| D. Draw ▸ Chèn trang từ tệp .odg/.pdf/.fodg | ĐẠT | Hộp "Chèn trang" nhận cú bấm OK. Số trang 1 → 3 → 5 → 7. PDF có hỏi co giãn, đã chọn "Không". |
| X. Xlsx nhiều công thức | ĐẠT | Có "Đang tính lại công thức…". IsHungAppWindow = 0 ở mọi lần lấy mẫu. Tiêu đề hiện sau 17,7 s, nội dung vẽ xong trước 19 s (1.0.4: 119,9 s). Infobar ghi "453,000 công thức, 8 giây". |
| S. Start Center, Sheets/Slides/Draw, About, thoát | ĐẠT | About ghi "1.0.5-beta.1 (X86_64)". Hộp "Lựa chọn mẫu" của Slides đóng được bằng nút Đóng. Thoát êm; khởi động lại chỉ ra Start Center, không có hộp "đóng đột ngột". |

## Lỗi chặn: gói rc4 chứa 33 mẫu BHXH cũ

Bằng chứng:
- `bhxh-tk1-ts.ott` trong ảnh quản trị MSI có SHA-256 `ce9825ea…`, đúng bằng bản ở 6dd865ed (trước khi sửa). Bản ở bd992f26 là `2d0732d5…`.
- Trong .deb `q261204-234233-1b87`, cả 33/33 mẫu BHXH trùng từng byte với 6dd865ed, không mẫu nào (0/33) trùng bd992f26.
- `scripts/generate-templates.py` chạy từ cây bd992f26 sinh ra đúng `2d0732d5…`. Vậy nguồn đúng, chỉ gói bị cũ.
- Trên máy (`win-22-tk1-open.png`, `win-tk1-ts.pdf`):
  - TK1-TS: "Trang 1 trên 5", trang 2 PDF không có chữ.
  - Ngôn ngữ trong mẫu là hỗn hợp: af-ZA, en-US, nl-NL, da-DK, en-GB, pt-BR; vi-VN chỉ có 171 ký tự. Kiểu Standard là en-US.
  - D02-LT: kiểu ô Default là en-US, 56/56 ô en-US.

Nguyên nhân: trong `patches/libreoffice/hst-version.patch`, quy tắc tạo `hst-vietnamese-tools.oxt` chỉ phụ thuộc vào:
- `extensions/hst-vietnamese-tools/`
- `data/vietnamese`
- `data/hst`
- `scripts/build-extensions.py`
- `LICENSE`

Nó không phụ thuộc vào `templates/`, `scripts/templates/`, `scripts/generate-templates.py` hay `scripts/extension_package_files.py`. Cả hai lượt build đều không sạch (`clean: false`) và .oxt đã có sẵn, nên make không đóng lại .oxt. Lỗi này không nằm trong patch nào của de0e7fe0.

Cách sửa gợi ý (tôi không sửa mã):
1. Thêm các đường dẫn trên vào phụ thuộc của `$(hst_ext_OXT)`.
2. Xóa `workdir/CustomTarget/dictionaries/hst-vietnamese-tools.oxt` (hoặc build sạch), rồi build lại cả ba hệ điều hành.
3. Kiểm lại B (TK1-TS 4 trang, vi-VN; D02-LT vi-VN). Có thể kiểm nhanh bằng băm 33 tệp `hst-bhxh-*` trong gói, so với `templates/bhxh/`.

Những bản rc trước cũng có thể đã bị ảnh hưởng như vậy với mọi thay đổi chỉ nằm trong `templates/`.

## Chi tiết khác

- **F**: tên tệp thật được đọc qua UNO (`doc.getURL()` và nội dung thư mục `user/template`). Hộp lưu Windows hiện kiểu "Mẫu Word 2007" và tự thêm đuôi (`win-05-dotx-name-typed.png`). Trình quản lý mẫu với lọc "Mẫu của tôi" + "Tất cả ứng dụng" có đủ 8 mẫu.
- **G**: cấu trúc đoạn được đọc qua UNO sau mỗi bước:
  - [ảnh] / "abc" (`win-37`);
  - End, Ctrl+End hay gõ thẳng đều ra [ảnh, chữ] trong cùng đoạn (`win-38`…`win-40`);
  - ảnh 1 / ảnh 2 / chữ (`win-41`);
  - với ảnh rộng 2400×600, bấm dưới ảnh không chọn lại ảnh, chữ Z nằm sau ảnh (`win-43`).
- **M**: các PDF `win-m-*.pdf` (đọc bằng pdftotext).
  - Lần đầu xuất qua Tùy chọn ra 2 trang, vì bấm vào thẻ Trang tính2 đang hoạt động không bỏ chọn được Trang tính1 (hành vi chuẩn của LibreOffice).
  - Chọn lại chỉ một trang tính thì ra 1 trang. Không phải lỗi.
- **H**: `win-49-h-alt-shift-f10.png` chụp được menu gồm "Hoàn tác đánh số tự động / Ngừng tự động tạo danh sách / Điều khiển tùy chọn tự sửa".
- **D**: lần này không tái hiện được lỗi "hộp không nhận đầu vào" của rc2 (`win-73`…`win-78`). PDF được chèn sau trang đang chọn.
- **X**: ảnh `win-79-x-003/008/019.png`. Số trong infobar vẫn dùng dấu phẩy ("453,000") trên Windows với khu vực en-US. Đây là ghi nhận phụ, không chặn.

## Môi trường và dọn dẹp

- MSI `q261204-234220-aa33`: SHA-256 `0da315da…f37f1` khớp. Ảnh quản trị là `D:\hst-test\inst-bd992f26` (soffice.bin 1.0.5-beta.1). Hồ sơ gieo sẵn: tắt chào đón, Mẹo, kiểm cập nhật, phục hồi.
- Đầu vào: SendInput (chữ dùng KEYEVENTF_UNICODE), chỉ gửi vào cửa sổ soffice.bin. UNO chỉ dùng để đọc trạng thái, tạo tệp Draw mẫu và đóng tài liệu.
- Ảnh: PrintWindow, chỉ lấy cửa sổ soffice, thu nhỏ 75 %. Không bấm "Gửi" báo lỗi lần nào. Không đụng HST1, HST3, HST5 hay `D:\hst-build`.
- Khóa HST4:
  - Lúc bắt đầu: FREE, không có tác vụ UI, không có soffice.
  - Giữ khóa `tester-rc4-261205` từ 00:51:34 đến lúc nhả (RELEASED, khoảng 03:05).
- **Xung đột khóa:**
  - Hai tác vụ của phiên khác chạy trên console khi tôi đang giữ khóa: `hst-test-ui-ece3a284` (02:23–02:45) và `hst-test-ui-a6e9457c` (từ 02:47). Cả hai đều mở WINWORD ("Document1 - Word").
  - Tôi dừng và chờ cho đến khi chúng xong. Driver đã từ chối mọi cú bấm rơi vào cửa sổ Word. Tôi không đụng vào tác vụ đó.
- Đã xóa: `D:\hst-test\rc4-261205`, `C:\hst-test\rc4`, `D:\hst-test\inst-6dd865ed`, `D:\hst-test\inst-ff83b766` và các .ps1 tạm của tôi trong `C:\hst-test\ps`.
- Giữ lại `D:\hst-test\inst-bd992f26`. Không còn soffice.
- `D:\hst-test\rc2-261204` không phải do tôi tạo nên tôi không xóa.
- Ảnh và PDF: `/home/office/plans/reports/assets/rc4-test-261205/`.

## Câu hỏi còn mở

1. Sau khi sửa phụ thuộc .oxt và build lại, có cần kiểm lại cả F–S hay chỉ B? Tôi đề nghị chỉ B, cộng với kiểm băm 33 mẫu trong cả ba gói. Lý do: các patch C++ đã được xác nhận là có trong gói (F, M đều đạt).
2. Agent hay người nào đang chạy tác vụ Word trên HST4 mà không xem khóa console? Cần thống nhất để khóa thật sự có hiệu lực.
3. `D:\hst-test\inst-bd992f26` và `D:\hst-test\rc2-261204` có xóa không?
