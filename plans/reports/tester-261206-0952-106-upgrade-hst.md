# Nâng cấp 1.0.5 → 1.0.6 trên máy thật HST3 và kiểm lại các lỗi đã sửa

Status: **DONE_WITH_CONCERNS**. Ngày 06/12/2026, 09:53–10:53 (Asia/Saigon), máy HST3 (Windows 11, tài khoản `kiemtra`).

Nâng cấp thật **ĐẠT**: dữ liệu, tùy chỉnh và mẫu được giữ; Apps chỉ còn một mục "HST Office 1.0.6". In 30 trang A4 giảm từ **66,1 s** (1.0.5) xuống **13,3 s** (1.0.6), đo cùng một cách. Không có mục nào HỎNG, nên tôi không báo "main" khẩn.

Hai điểm cần lưu ý:
- **"Cập nhật ngay" không hoàn tất được từ xa.** Hộp UAC hiện trên secure desktop, công cụ tự động không bấm được. Sau khoảng 2 phút không ai trả lời, HST Office báo đúng như thiết kế. Tôi cài nốt bằng `msiexec /i` với tệp tải từ `/tai/windows`. Bước "đồng ý UAC → trợ giúp cài → tự mở lại" vì vậy chưa được thử trên máy thật.
- **5 mục CHƯA KIỂM trên bản cài.** Các mục này đều đã ĐẠT trên giao diện ở bản thử ngày 05/12 (xem bảng B).

Bằng chứng nằm trong `plans/reports/assets/106-upgrade-hst3/`.

## Chọn máy và môi trường

- Chọn **HST3**: khóa console FREE, hàng build không có job chạy trên HST3, console idle 14 502 s (không ai ngồi máy).
  - Khóa `tester-106u-hst3` lấy lúc 09:55, nhả lúc 10:52; sau đó trạng thái FREE.
  - Không dùng HST1, HST4, HST5.
- Trước khi kiểm, máy cài "HST Office 1.0.5", DisplayVersion `1.0.5.100`, ProductCode `{FA5A5843…}`. Đây **không** phải MSI phát hành (bản phát hành có ProductCode `{3436378D…}`), mà là một bản rc/thử cài ngày 03/12.
- Hồ sơ người dùng `C:\Users\kiemtra\AppData\Roaming\HSTOffice\4` (4,1 MB, 992 tệp) đã được sao lưu trước khi làm gì khác.

## A. Nâng cấp theo đường người dùng thật

| # | Bước | Kết quả | Bằng chứng |
|---|---|---|---|
| A1 | Cài MSI 1.0.5 phát hành (tải từ `/tai/1.0.5/…`, SHA-256 `3576b3d1…4d41`, khớp SHA256SUMS) | **ĐẠT**: rc=0, 100 s. Bản rc bị thay, Apps còn đúng một mục `{3436378D…}` 1.0.5.10000 | `msi-105-install.utf8.log.gz` |
| A1 | Tạo tùy chỉnh, tài liệu, mẫu trong 1.0.5 | Xem chi tiết dưới bảng | |
| A2 | 1.0.5 tự báo bản mới khi khởi động | **ĐẠT**: hộp "Cập nhật HST Office": "Đã có HST Office 1.0.6. Bạn đang dùng 1.0.5." [Cập nhật ngay] [Để sau] [Bỏ qua phiên bản này] | `a03-105-update-popup.png` |
| A2 | Lệnh Kiểm tra cập nhật | **ĐẠT**: "Đã có HST Office 1.0.6 — bản mới. Bạn đang dùng 1.0.5." cùng 5 nút | `a05-105-check-dialog.png` |
| A2 | "Cập nhật ngay": tải và kiểm | **ĐẠT** | Xem chi tiết dưới bảng; `a06-105-flow-01..04.png` |
| A2 | "Cập nhật ngay" lần 2: cài | **Bị UAC chặn** (đúng thiết kế khi không ai trả lời hộp quyền) | Xem chi tiết dưới bảng; `a07-105-after-uac.png` |
| A2 | Hoàn tất bằng `msiexec /i` | **ĐẠT** | Xem chi tiết dưới bảng; `msi-106-upgrade.utf8.log.gz` |
| A3 | Hộp Giới thiệu | **ĐẠT**: "Phiên bản: 1.0.6 (X86_64)" | `b02-106-about.png` |
| A3 | Apps chỉ một mục | **ĐẠT**: chỉ `{ADB39431…}` "HST Office 1.0.6" 1.0.6.10000 (kiểm cả HKLM, WOW6432Node, HKCU) | |
| A3 | Tùy chỉnh còn | **ĐẠT** | Xem chi tiết dưới bảng |
| A3 | Tài liệu còn | **ĐẠT**: docx đọc đúng câu có dấu; xlsx còn B3 `=B2*2` = 2469; danh sách Gần đây còn đủ (cả mục cũ từ 22/11) | `b03-106-startcenter.png` |
| A3 | Mẫu riêng còn | **ĐẠT**: hộp Mẫu hiện "T106U Mẫu riêng", không kèm đuôi `.dotx` | `b05-106-template-manager.png` |
| A3 | Liên kết tệp | **ĐẠT** | Xem chi tiết dưới bảng; `b08-106-openwith-*.png` |
| A3 | Mở 4 ứng dụng | **ĐẠT**: Writer, Sheets, Slides, Draw mở bình thường, không cửa sổ nào treo, không có hộp báo lỗi khởi động | `b07-106-*.png` |
| A3 | Không còn báo cập nhật | **ĐẠT**: lần khởi động sau nâng cấp không có thông báo; lệnh kiểm tra báo "Bạn đang dùng phiên bản mới nhất (1.0.6)." | `b06-106-check-latest.png` |

### Chi tiết phần A

Tùy chỉnh, tài liệu và mẫu tạo trong 1.0.5:
- Tên người dùng "T106U Kiểm thử nâng cấp".
- Lưu tự động mỗi 7 phút.
- Từ điển riêng `t106u.dic` có từ "hsttuchinh106u".
- Hai tài liệu `Documents\t106u\T106U văn bản.docx` và `T106U bảng tính.xlsx`.
- Mẫu `user\template\T106U Mẫu riêng.dotx`.

Bấm "Cập nhật ngay" lần 1 (tải và kiểm):
- Trong 1,2 s hộp hiện "Đang kiểm tra bản cập nhật…", sau đó "Đang tải… 44% / 100% (244.7 MB)".
- Tệp tải về được đặt tên `.part`, chỉ đổi tên khi đã đủ dung lượng.
- Sau 5,5 s hiện câu hỏi "Đã tải xong HST Office 1.0.6. Đóng HST Office để cập nhật?".
- Tệp trong `%LOCALAPPDATA%\HSTOffice\update` có SHA-256 `45b19039…a6f5`, khớp manifest `latest-3.json` và `/tai/sha256`.

Bấm "Cập nhật ngay" lần 2 (cài):
- HST Office ghi `hst-update.ps1` rồi gọi nâng quyền. HST3 cài UAC ở mức `ConsentPromptBehaviorAdmin=5` và `PromptOnSecureDesktop=1`, nên hộp hỏi quyền hiện trên secure desktop và công cụ tự động không bấm được.
- Trong khoảng 2 phút đó luồng chính của office bị chặn: các lệnh UNO đứng chờ.
- Khi hết thời gian chờ, HST Office báo: "Chưa cập nhật: cài bản mới cần quyền quản trị, nhưng yêu cầu cấp quyền chưa được đồng ý. Hãy thử lại, hoặc bấm Tải về để cài thủ công." kèm nút [Tải về] [Đóng]. Office vẫn mở, không mất gì. Đây đúng là hành vi tài liệu `UPDATE_INSTALL.md` mô tả.

Hoàn tất bằng `msiexec /i`:
- Đóng office bằng Desktop.terminate, rồi chạy `msiexec /i HSTOffice_1.0.6_…msi /qn /norestart /l*v`. Tệp này tải từ `https://office.hasontech.vn/tai/windows` (302 → `/tai/1.0.6/…`), SHA-256 `45b19039…`, khớp dòng Win trong `/tai/sha256`.
- Kết quả rc=0, 94 s. FindRelatedProducts tìm thấy `{3436378D…}` và RemoveExistingProducts gỡ nó; không có tệp bị khóa, không cần khởi động lại.

Tùy chỉnh sau nâng cấp:
- Tên, lưu tự động 7 phút và tệp từ điển cùng từ đã thêm vẫn còn.
- Từ điển ở trạng thái "không bật". Nguyên nhân là cách tạo của tôi qua API: tệp `registrymodifications.xcu` do 1.0.5 ghi khi thoát đã không có mục ActiveDictionaries. Vì vậy đây không phải lỗi nâng cấp.

Liên kết tệp:
- Trước và sau nâng cấp `.docx`/`.xlsx` đều mặc định Word/Excel (máy có Microsoft Office; người dùng chưa chọn HST).
- `HSTOffice.Docx` và `HSTOffice.Xlsx` vẫn trong OpenWithProgids và trỏ tới `C:\Program Files\HSTOffice\program\swriter.exe`/`scalc.exe` 1.0.6.10000.
- Chạy đúng lệnh mở của ProgID với hai tệp T106U thì cả hai mở vào phiên đang chạy sau 1,6–2,5 s.
- 8 lối tắt Start menu trỏ tới tệp còn tồn tại.

Ghi nhận phụ:
- Câu hỏi "Mở tài liệu văn phòng bằng HST Office?" hiện ở lần khởi động đầu của cả 1.0.5 và 1.0.6, vì tôi chọn "Để sau". Không phải hồi quy.
- Vì trợ giúp cập nhật không chạy, bộ cài 256 MB và `hst-update.ps1` vẫn nằm trong cache người dùng sau khi cài thủ công. 1.0.6 không tự dọn hai tệp này khi khởi động. Tôi đã xóa chúng.

## B. Các lỗi đã sửa, kiểm trên bản 1.0.6 đã cài

Cách làm:
- Phần in đo trên hồ sơ thật của người dùng.
- Các mục còn lại dùng hồ sơ riêng mới `profB` (vi-VN) với chính `C:\Program Files\HSTOffice` 1.0.6, để không làm bẩn hồ sơ thật.
- Riêng nhóm Writer dùng hồ sơ `pW`: bật tự tạo danh sách, ngôn ngữ văn bản en-US.

| Nhóm | Mục | Kết quả | Bằng chứng |
|---|---|---|---|
| In | 30 trang A4 vào Microsoft Print to PDF | **ĐẠT** | Xem chi tiết dưới bảng; `p-105-*.pdf`, `p-106-*.pdf` |
| Sheets | "Xuất PDF dạng sách" chỉ xuất trang tính đang chọn | **ĐẠT** (qua UNO) | Xem chi tiết dưới bảng; `s1-booklet-chi.pdf` |
| Sheets | PDF không có dấu trang theo tên trang tính | **ĐẠT** (qua UNO) | Mặc định: không có `/Outlines`; `ExportBookmarks=True`: có. `s2-*.pdf` |
| Sheets | "Xuất PDF" nhớ ô "In số trang" | **CHƯA KIỂM** trên bản cài | Bản thử 05/12 ĐẠT (`h-direct-3.pdf`) |
| Sheets | Trang chỉ có nội dung ở hàng/cột ẩn không in; Xem ngắt trang khớp | **ĐẠT** | Xem chi tiết dưới bảng; `b-*-pbv.png`, `b-*.pdf` |
| Sheets | Khoảng cách chân trang 0,25 cm | **ĐẠT** | Thiết lập trang ▸ Chân trang (chân trang đang tắt) hiện "Giãn cách: 0,25 cm"; kiểu trang FooterBodyDistance=250. `s5-footer-tab-after.png` |
| Sheets | Nút "Đầu trang và chân trang", 4 ca | **ĐẠT** | Xem chi tiết dưới bảng; `hf-*.pdf`, `a-header-only.png`, `a-footer-only.png` |
| Sheets | Nút "Số trang" sau "Đầu trang và chân trang"; có ở thẻ In của Xem trước khi in | **ĐẠT** | Xem chi tiết dưới bảng; `s7-layout-tab.png`, `s7c-preview-print-tab-106.png` |
| Sheets | Số trong thông báo xlsx theo kiểu vi | **ĐẠT** | Xem chi tiết dưới bảng; `s8-xlsx-infobar.png` |
| Sheets | Ô hai dòng xuất PDF | **ĐẠT** | Xem chi tiết dưới bảng; `m-*.pdf` |
| Writer | Tự tạo danh sách giữ số La Mã thường | **ĐẠT** | Xem chi tiết dưới bảng; `k-106-*.png`, `k-105-roman-paren.png` |
| Writer | Enter ở dòng trống không tạo lại danh sách | **ĐẠT** | Xem chi tiết dưới bảng; `k-106-enter-after-undo.png` |
| Tên lệnh | Tên mới trên ribbon | **ĐẠT** | Xem chi tiết dưới bảng; `l-sheets-home.png` |
| Tên lệnh | Alt+Q tìm bằng tên cũ | **ĐẠT** | Gõ "Tự tính tổng" ra "Trang đầu ▸ Tự động tính tổng". `l-altq-old-autosum.png` |
| Draw | "Trang mới" | **ĐẠT** (ribbon và nhãn lệnh) | Xem chi tiết dưới bảng; `l-draw-trang-tab.png` |
| Mẫu | Nút "Lưu thành mẫu" cạnh "Duyệt" | **ĐẠT** | `t-backstage-saveas.png`; nút mở hộp "Lưu thành mẫu" có "Mẫu của tôi" chọn sẵn (`t-savetpl-dialog.png`) |
| Mẫu | Hộp Lưu thành đổi thư mục theo kiểu mẫu | **CHƯA KIỂM** trên bản cài | Bản thử 05/12 ĐẠT |
| Mẫu | Mẫu `.dotx` hiện không kèm đuôi | **ĐẠT** | `b05-106-template-manager.png` |
| Mẫu | Hỏi trước khi ghi đè X.dotm/X.dotx | **CHƯA KIỂM** trên bản cài | Bản thử 05/12 ĐẠT |
| Mẫu | Gợi ý "Mẫu của tôi" trống không bị cắt | **ĐẠT** | Đủ dòng "Chưa có mẫu: Lưu thành ▸ Lưu thành mẫu". `t-backstage-new.png` |
| BHXH | B09-TS / B02-TS / B01-TS | **ĐẠT** | Xem chi tiết dưới bảng; `c-bhxh-*.pdf` |
| — | macOS (toàn màn hình, thanh tiêu đề, fn+Option+Shift+F10) | Không áp dụng | Máy Windows |

### Chi tiết phần B

In 30 trang A4:
- Tệp `writer-30p.docx` (SHA-256 `4034b753…`) mở sẵn rồi in bằng `setPrinter(Microsoft Print to PDF)` + `print(FileName, Wait=True)`. Thời gian tính từ lúc gọi `print()` tới khi tệp kết thúc bằng `%%EOF`.
- Cùng máy, cùng hồ sơ, cùng cách đo, 3 lần mỗi bản:
  - 1.0.5 phát hành (đã cài): **66,2 / 66,1 / 66,1 s**.
  - 1.0.6 (đã cài): **13,2 / 13,3 / 13,4 s**, nhanh gấp khoảng 5 lần.
- Cả hai bản ra 30 trang A4 (595,32×841,92 pt), dung lượng như nhau và chữ trích ra trùng nhau.

"Xuất PDF dạng sách":
- Sổ có 3 trang tính, chọn trang "Chi", xuất `SelectionOnly` với `Booklet=True`.
- PDF chỉ có "CHI dòng 1–3".
- Tôi không bấm nút ribbon mà gọi qua UNO.

Hàng/cột ẩn:
- Tệp cột ẩn: PDF 2 trang; bỏ ẩn thì 3 trang.
- Tệp hàng ẩn: PDF 1 trang; bỏ ẩn thì 2 trang.
- Xem ngắt trang ghi "Trang 1"/"Trang 2" ở đúng cột A/D. Cột B ẩn và hàng 2 không mang số trang.

Hộp "Đầu trang và chân trang", 4 ca:

| Thao tác | Đầu trang bật | Chân trang bật | Tài liệu bị đánh dấu đã sửa |
|---|---|---|---|
| OK, không sửa gì | Không | Không | Không |
| Chỉ sửa đầu trang | Có | Không | Có |
| Chỉ sửa chân trang | Không | Có | Có |
| Sửa rồi bấm Hủy | Không | Không | Không |

PDF của ca chỉ sửa đầu trang chỉ có "T106U header-only". Ca chỉ sửa chân trang có "Trang 1T106U footer-only". Kết quả giống lượt kiểm 00:50 và 05:00.

Nút "Số trang":
- Thẻ Bố trí trang: "Số trang" đứng đầu cột ngay sau cột có "Đầu trang và chân trang".
- Thẻ In của Xem trước khi in có "Số trang". Bản 1.0.5 không có nút này.
- Thẻ In vẫn có hai nút "Lề", **giống 1.0.5**, nên không phải hồi quy. Đây là câu trả lời cho câu hỏi mở ở lượt 00:50.

Thông báo xlsx:
- Mở `fheavy-nocache.xlsx` qua Ctrl+O, với `MAX_CONCURRENCY=1`.
- Thông báo ghi: "…được tính lại (**453.000** công thức, 63 giây)…".

Ô hai dòng xuất PDF:
- Ba ca: `=5&CHAR(10)&6` đã đổi thành giá trị, giữ nguyên công thức, và chuỗi "5\n6" có ngắt dòng.
- PDF trực tiếp và PDF sau khi lưu .xlsx rồi mở lại đều có "5" và "6" ở hai dòng riêng, không dính thành "56".

Tự tạo danh sách:
- Gõ "i) abc↵def↵" ra i), ii), iii); gõ "i. abc↵def↵" ra i., ii.
- "we saw i. it" ra "We saw I. It".
- Đối chứng: bản 1.0.5 (ảnh giải nén) ra **I), II)**.
- Chữ "abc" thành "Abc" ở cả hai bản (Tự sửa viết hoa đầu câu), nên không phải hồi quy.

Enter sau Ctrl+Z: gõ "1. abc"↵ thì tạo danh sách; Ctrl+Z trả lại chữ "1. abc"; Enter hai lần không có nhãn nào.

Tên mới trên ribbon:
- Sheets: "Tự động tính tổng" (thẻ Trang đầu và Công thức), "Loại bỏ trùng lặp" (Dữ liệu), "Phương trình" (Chèn), "Ghi lại thay đổi" (Xem lại).
- Writer: "Ghi lại thay đổi", "Hiện thay đổi" (Xem lại), "Phương trình" (Chèn).
- Không còn tên cũ nào trên các thẻ đã duyệt.

Draw "Trang mới":
- Thẻ Trang của Draw có "Trang mới"; nhãn `.uno:InsertPage` của Draw là "Trang mới".
- Slides vẫn ghi "Trang chiếu mới" trên thẻ Trang đầu và Chèn.
- Tôi chưa mở menu chuột phải trong lượt này; bản thử 05/12 đã ĐẠT.

Mẫu BHXH:
- Mở dưới dạng mẫu rồi xuất PDF cả sổ: B09-TS **2** trang, B02-TS **12** trang, B01-TS **42** trang.
- SHA-256 của 3 tệp `.ots` đã cài (`29efab06…`, `bc31b448…`, `78738a10…`) khớp `templates/bhxh` ở origin/main.

## Dọn dẹp và quy tắc

- **Bản cài để lại:** HST Office 1.0.6 (`{ADB39431…}`). Bản 1.0.5 rc cũ đã được thay qua 1.0.5 phát hành rồi lên 1.0.6; đây là chính đường nâng cấp được giao.
- **Hồ sơ người dùng:** đã khôi phục y nguyên bản sao lưu bằng robocopy /MIR. Tên, lưu tự động, từ điển, mẫu, danh sách Gần đây, LastCheck đều về như trước khi kiểm.
- **Tệp đã xóa:**
  - `Documents\t106u`;
  - bộ cài và `hst-update.ps1` trong cache cập nhật (thư mục `hst-slides` có sẵn từ trước, giữ nguyên);
  - `D:\hst-test\t106u-hst3`, gồm bản sao lưu, MSI tải về, ảnh giải nén 1.0.5 và các hồ sơ thử;
  - `C:\hst-test\ps\t106u-*`.
- Không còn soffice hay python nào chạy, không còn tác vụ `hst-test-ui*`.
- **Máy in:** không in ra giấy. Mỗi lần in vào Microsoft Print to PDF, Windows tự đổi máy mặc định; tôi đã đặt lại "Brother DCP-B7640DW Printer" bằng `SetDefaultPrinterW` và đọc lại bằng `GetDefaultPrinterW` trong phiên console.
- **Script:** tiền tố `t106u-`. Bản sao interactive-task dùng tệp phụ riêng (`t106u-run-hidden.vbs`, `t106u-idle-*`). Tôi đã kiểm là không có tệp trùng tên trước khi đẩy lên.
- **Ảnh:** chỉ chụp cửa sổ và hộp thoại của soffice do tôi khởi động, bằng PrintWindow. Không chụp toàn màn hình, không dump dòng lệnh tiến trình, không in bí mật. InstallId không được đọc ra.
- **Phạm vi:** không sửa mã, không build, không đụng web hay release.
- **Sự cố công cụ (không phải sản phẩm):**
  - `python.exe` điều khiển (pyuno của ảnh 1.0.5) văng 0xc0000005 một lần, khi tôi lỡ thêm từ vào từ điển `en-GB.dic` của thư mục cài rồi gọi `store()`. Tệp trong Program Files không bị đổi (vẫn ngày 09/11), và MSI 1.0.6 đã thay thư mục này.
  - Tên lệnh `prn` trùng tên thiết bị dành riêng của Windows nên lệnh đứng chờ. Đã đổi tên.

## Câu hỏi còn mở

1. Bước cuối của "Cập nhật ngay" (đồng ý UAC → trợ giúp cài `/passive` → tự mở lại bản mới) chưa được thử trên máy thật, vì UAC secure desktop không điều khiển được từ xa. Có cần một người ngồi HST3/HST5 bấm "Có" một lần (khoảng 3 phút) để đóng hẳn mục này không?
2. Trong lúc hộp UAC chờ (khoảng 2 phút), luồng chính của HST Office bị chặn. Nếu người dùng để hộp đó lâu, cửa sổ HST có thể bị Windows đánh dấu "Not responding". Tôi chưa chụp được trạng thái này. Có cần xử lý không, hay chấp nhận vì hộp UAC luôn nằm trên cùng?
3. Sau khi cài thủ công, bộ cài 256 MB vẫn nằm trong cache người dùng cho tới lần "Cập nhật ngay" sau. Có nên để 1.0.6 tự dọn bộ cài cũ hơn hoặc bằng bản đang chạy khi khởi động không?
4. HST3 trước đó cài bản 1.0.5 rc (`1.0.5.100`), không phải bản phát hành. Có máy thử nào khác còn bản rc không? Nếu có, kết quả đối chứng "1.0.5 phát hành" của các lượt trước trên máy đó cần xem lại.
