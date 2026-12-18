# Báo lỗi HSTO-000013: "không lưu file" (Windows 11 22631, 100 %, bản 1.0.1)

Ngày 14/11/2026, giờ Việt Nam. Không có nhánh sửa mới: đây là lỗi trùng với một lỗi đã biết (xem Kết luận).

## Kết luận

- **Lỗi người dùng gặp, nhiều khả năng nhất:** trên Windows, trang **Tệp tin ▸ Lưu thành** của bản 1.0.1 **trống
  trơn**. Không có danh sách định dạng, không có nút "Duyệt", nên người dùng dùng chuột không lưu được. Em đã tái hiện
  trên HST4 với bản MSI 1.0.1 phát hành chính thức (sha256 khớp với feed) và với batch5. Mọi trang trừ Trang chủ đều
  trống. Lỗi này **đã biết**: `fix/backstage-blank-pages` (34a91b58, `hst-backstage-page-allocation.patch`). Nhánh đó
  đã qua train `1.0.2-004`, nhưng **chưa được gộp vào `rc/1.0.2-batch5`**. Em đã kiểm tra MSI của train 004 trên HST4:
  trang Lưu thành hiện đủ danh sách định dạng và nút Duyệt. Bản sửa này xử lý được lỗi.
- **Những đường lưu khác của 1.0.1 vẫn chạy được:** nút Lưu trong bảng Tệp tin, Ctrl+S, nút "Lưu" trong hộp "Lưu thay
  đổi…?" khi đóng cửa sổ, Ctrl+Shift+S, và cả phím Phải+Enter trên danh sách bị ẩn. Cả năm đường đều mở hộp Save As, và
  office vẫn phản hồi. Vì vậy chỉ còn đường "Lưu thành" bằng chuột là hỏng. Người quen dùng Word thường lưu theo đường này.
- **Phiên kết thúc bất thường:** không giải thích được bằng trang trống. Bản ghi cho thấy office bị **đóng cưỡng bức**,
  giống hệt HSTO-000012. Có ba khả năng, và dữ liệu của 1.0.1 không đủ để phân biệt:
  1. người dùng End task trong Task Manager;
  2. người dùng tắt hoặc khởi động lại máy khi tài liệu chưa lưu ("Shut down anyway");
  3. office treo trong trình xử lý sập (`fix/close-autosave-crash`), rồi bị đóng cưỡng bức.
- **Chưa chứng minh được** rằng người dùng đã bấm đúng "Lưu thành". Báo cáo không ghi đường lưu, loại tệp hay định
  dạng. Dưới đây là các bằng chứng gián tiếp, đều đã đo.

## Báo cáo #13 (chỉ đọc, không có dữ liệu cá nhân)

| Trường | Giá trị |
|---|---|
| Nhận lúc | 14/11 18:06:39 (client 11:06:38Z), id 13, `report_id` 6edc3414-…, trạng thái `new` |
| Loại / ứng dụng | crash / `unknown`; mô tả "không lưu file" |
| Phiên bản | 1.0.1 build 10000, engine 26.8.1.1, Build ID 680 |
| Hệ điều hành | Windows 11 10.0.22631 x86_64 (cùng bản với HST4), vi-VN, 100 % (96 DPI), UseSkia=true, Python 3.13.15 |
| Thông tin sự cố | emergency save no; documents 0; recovery offered no; marker "not closed (1.0.1)"; signature none |
| Loại tệp/định dạng | không ghi (1.0.1 không gửi thông tin này); không có install id |

Truy cập: `psql` chỉ đọc qua đường SSH deploy (`docker compose exec db psql`, `PGOPTIONS` read-only), trong
`BEGIN TRANSACTION READ ONLY … ROLLBACK`. Em chỉ chọn các cột không có dữ liệu cá nhân. Em không chọn `contact_email`,
không đổi trạng thái báo cáo, và không in thông tin đăng nhập.

## Dòng thời gian (giờ Việt Nam, lấy từ log trong báo cáo)

| Lúc | Sự kiện |
|---|---|
| 17:55:42 | `start`, rồi `exit` trong cùng một giây: dòng đầu tiên của log, nghĩa là **hồ sơ mới tinh** (cài mới) |
| 17:55:43 | `start`, phiên làm việc thật. Phiên này không bao giờ đóng: không có `exit` |
| 18:06:15 | "previous session ended: not closed", rồi `start` (phiên trước kéo dài tối đa 10 phút 32 giây) |
| 18:06:38 | gửi báo cáo từ câu hỏi sau sự cố, 23 giây sau khi mở lại |

Trên HST4, hồ sơ mới của bản 1.0.1 cũng ghi đúng mẫu `start`/`exit`/`start` trong 1–2 giây. Các báo cáo #5 và #4 có
cùng mẫu này ngay sau khi cài.

## Giả thuyết và kiểm chứng

| Giả thuyết | Kết quả | Bằng chứng |
|---|---|---|
| Trang Lưu thành trống (Windows) | **Tái hiện được, là nguyên nhân hợp lý nhất cho "không lưu file"** | Ảnh chụp 1.0.1 và batch5 trống; ảnh train 004 có nội dung |
| Lưu/Ctrl+S/Ctrl+Shift+S/đóng cửa sổ bị treo khi lưu | Loại | 1.0.1: cả 5 đường mở hộp Save As, cửa sổ chính phản hồi (`SendMessageTimeout`) |
| Đóng cửa sổ khi bảng Tệp tin đang mở thì sập | Loại | Bảng tự đóng; hộp "Lưu thay đổi…" hiện bình thường và phản hồi |
| OpenCL tự khởi động lại lần đầu (HSTO-10/11) | Loại | Lần khởi động lại đó xảy ra ngay, trong khoảng 40 giây; ở đây phiên kéo dài 10 phút |
| Office tự xử lý sập (hộp khôi phục rồi thoát) | Loại | Trên HST4 22631, đường này luôn ghi sự kiện 1000, và bộ đọc của 1.0.1 biến nó thành chữ ký (#12). #13 không có chữ ký |
| Đóng cưỡng bức (Task Manager, tắt máy, hoặc treo trong trình xử lý sập rồi bị đóng) | **Khớp với bản ghi; không phân biệt được** | Không có `exit`, tệp đánh dấu còn, không có sự kiện, emergency save no |
| Loại tài liệu đang mở khi office chết | **Chỉ có tài liệu chưa đặt tên** | Đo trên 1.0.1, xem bảng dưới |

Ma trận đóng cưỡng bức trên 1.0.1 (HST4, office chạy **không có** `--norestore`, chờ 60 giây rồi `taskkill /F`):

| Trường hợp | Mục trong RecoveryList | Hiển thị trong báo cáo |
|---|---|---|
| Mở .docx, không sửa | 1 | Documents open at exit: 1 |
| Mở .docx, có sửa | 1 | 1 |
| Tài liệu mới chưa lưu, có sửa (trước lần tự lưu 10 phút) | 0 | **0, giống #13** |

Báo cáo #13 có "Documents 0". Vậy khi office chết, không có tệp nào đã lưu trên đĩa đang mở. Chỉ có tài liệu chưa đặt
tên (hoặc không có tài liệu nào). Điều này khớp với một người dùng mới đang cố lưu tài liệu đầu tiên của mình.

Lưu ý về công cụ: các office do harness khởi động (`hst_gui_windows`, `WinOffice`) đều dùng `--norestore`. Cờ này tắt
AutoRecovery, nên RecoveryList luôn rỗng. Lần đo đầu của em bị sai vì vậy, em đã đo lại không dùng cờ này.

## Bằng chứng

- Ảnh chụp (PrintWindow, phiên riêng của kiemtra trên HST4, chỉ dùng tài liệu tổng hợp), trong `/data/hst-agents/fix-error-report-13/shots/`:
  - `rel101-home.png`: Trang chủ của 1.0.1, bình thường;
  - `rel101-luu-thanh.png`: Lưu thành của 1.0.1, **trống**;
  - `batch5-luu-thanh.png`: Lưu thành của batch5, **trống**;
  - `t004-luu-thanh.png`: Lưu thành của train 004 (có bản sửa): danh sách định dạng (DOCX mặc định, ODT, DOC, RTF, TXT) và nút Duyệt;
  - `rel101f-luu-0.png`: hộp Save As mở từ nút "Lưu";
  - `rel101x5-0.png`: hộp "Lưu thay đổi…" hiện khi đóng cửa sổ lúc bảng Tệp tin đang mở.
- Script probe: `/data/hst-agents/fix-error-report-13/er13_probe.py`, với các chế độ panel, flows, kill, fresh và xclose. Script mở bảng
  bằng `.uno:HSTBackstage` và **post** phím vào đúng HWND của office do chính nó khởi động. Không có phím nào gửi vào
  cửa sổ đang ở foreground.
- Bản cài: 1.0.1 phát hành (`D:\hst-test\er13\rel101`, MSI sha256 a522669c…, khớp `latest-2.json`). batch5:
  `D:\hst-test\batch5\inst`. Train 004: `D:\hst-test\er13\t004\inst` (q261114-171515-0e86, sha256 5d1c17d4…).
- Mọi tiến trình em khởi động đã dừng. Trên HST4 còn hai task `hst-test-own-session-*`, không phải của em, nên em không động vào.

## Việc cần làm

1. **Gộp `fix/backstage-blank-pages` vào batch5** (mức 1, đã qua train 004). Đây chính là bản sửa cho #13. Hiện batch5
   vẫn còn lỗi trang trống.
2. Không cần nhánh `fix/error-report-13`: em không tìm thấy lỗi mới. Em đã xóa worktree và nhánh rỗng mà em tạo.
3. Phần đóng cưỡng bức trùng với các lỗi đang được xử lý: `fix/close-autosave-crash` (treo trong trình xử lý sập), và
   ma trận khôi phục/kết thúc phiên của agent khác (trường hợp tắt máy khi tài liệu chưa lưu). Em không làm lại các phần đó.
4. Giám sát (đề xuất, chưa làm): báo cáo lỗi chưa ghi người dùng lưu theo đường nào (Lưu, Lưu thành, Ctrl+S, định dạng)
   và cũng không ghi lần lưu cuối có lỗi hay không. Nên thêm một dòng log `save:` (bộ lọc, kết quả, không có tên tệp)
   vào 1.0.2 để các báo cáo "không lưu được" lần sau có dữ liệu.

## Cách tạm cho người dùng (gửi kèm)

> Trong HST Office 1.0.1 trên Windows, mục **Tệp tin ▸ Lưu thành** đang hiện trang trống. Đây là lỗi giao diện và sẽ
> được sửa trong bản 1.0.2. Để lưu tài liệu, anh/chị dùng một trong các cách sau:
> - Nhấn **Ctrl+S**, hoặc vào **Tệp tin ▸ Lưu**. Với tài liệu mới, hộp chọn thư mục và tên tệp sẽ hiện ra.
> - Muốn lưu thành tệp khác hoặc đổi định dạng: nhấn **Ctrl+Shift+S**, rồi chọn định dạng ở ô kiểu tệp phía dưới tên tệp trong hộp lưu.
>
> Nếu HST Office bị đơ, anh/chị đợi khoảng 1 phút trước khi đóng bằng Task Manager. Khi mở lại, chọn khôi phục tài liệu
> nếu được hỏi. Khi có bản 1.0.2, anh/chị cập nhật giúp.

## Câu hỏi chưa giải quyết

- Người dùng đã thật sự bấm "Lưu thành" hay gặp vấn đề khác? Báo cáo của 1.0.1 không ghi. Nếu chủ dự án liên hệ được
  người dùng, nên hỏi: (a) lưu bằng cách nào, (b) tệp Word, Excel hay loại khác, (c) vì sao office đã đóng (đơ rồi tắt
  bằng Task Manager, tắt máy, hay tự biến mất).
- Kiểm tra trên HST5 (độ phân giải màn hình khác) chưa làm, vì cần được cho phép dùng console. Người dùng chạy ở 100 %
  giống HST4, nên em thấy chưa cần.

Status: DONE_WITH_CONCERNS
Summary: Phần "không lưu file" của HSTO-000013 trùng với lỗi Windows đã biết: trang Tệp tin ▸ Lưu thành bị trống. Lỗi
tái hiện được trên bản 1.0.1 phát hành và trên batch5. Bản sửa `fix/backstage-blank-pages` (đã qua train 004) xử lý
được lỗi này trên HST4, nhưng chưa được gộp vào batch5. Còn việc phiên kết thúc bất thường thì khớp với một lần đóng
cưỡng bức khi đang có tài liệu chưa đặt tên, và dữ liệu của 1.0.1 không đủ để biết chính xác cách nó bị đóng.
