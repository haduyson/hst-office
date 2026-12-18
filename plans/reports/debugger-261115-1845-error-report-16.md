# Báo lỗi HSTO-000016: lần mở đầu của hồ sơ mới kết thúc bất thường (Windows 11 26200, 150 %)

Ngày 15/11/2026, giờ Việt Nam. **Trùng lỗi đã biết, đã sửa trong `rc/1.0.2-batch5` (tip `0fbbc299`).** Không có nhánh mới.

## Kết luận

- **#16 trùng lớp lỗi HSTO-000010/11/15:** bài tự kiểm OpenCL của 1.0.1 chạy trên luồng chính ở lần mở đầu tiên của
  hồ sơ mới.
  - Có hai cách kết thúc:
    - driver sập trong bài kiểm, office tự kết thúc với mã 81 rồi được mở lại (`vcl/source/app/svmain.cxx:151-157`);
    - bài kiểm làm cửa sổ "Không phản hồi" lâu, và người dùng đóng cưỡng bức.
  - Cả hai đều để lại đúng bản ghi của #16: không `exit`, còn dấu phiên, không có sự kiện hệ thống, không lưu khẩn cấp,
    0 tài liệu, ứng dụng `unknown`.
  - **Bằng chứng trùng khớp:**
    - Log chỉ có 3 dòng, hồ sơ mới tinh, đúng mẫu `start` / `not closed` / `start` của #11.
    - Cùng bản Windows 26200 với #11 và #15.
    - Phiên đầu tiên kéo dài tối đa 131 s, cùng cỡ với #15 (125 s). #10 là 31 s, #11 là 41 s.
    - Người dùng gửi báo cáo 5 giây sau lần mở thứ hai, không viết mô tả, giống #11.
- **Đã sửa trong batch5 `0fbbc299`**, đã kiểm bằng `git merge-base --is-ancestor`:
  - `15b5bea1`: tắt OpenCL mặc định;
  - `fix/error-report-11` `e4d6c952`: `hst-no-startup-opencl-test.patch`, dòng 351 của `series`, bỏ hẳn lời gọi
    `CheckOpenCLCompute` lúc khởi động.
  - #11 đã xác minh trên HST5 (26200): bản có sửa không nạp `OpenCL.dll` và không chạy `opencltest.exe`, kể cả khi hồ
    sơ đặt `UseOpenCL=true`.
- **Chưa chứng minh được** hai điều: driver sập hay chỉ chạy chậm, và màn hình 150 % có góp phần không. 1.0.1 không ghi
  GPU, driver hay heartbeat. Cả hai đường đều đã bị bản sửa trên loại bỏ.

## Báo cáo #16 (chỉ đọc, không có dữ liệu cá nhân)

| Trường | Giá trị |
|---|---|
| Nhận lúc | 15/11 13:21:51 (client 06:21:53Z, lệch khoảng 1 s), id 16, `report_id` a2e318f9-…, `new` |
| Loại / ứng dụng | crash / `unknown`; không có mô tả |
| Phiên bản | 1.0.1 build 10000, engine 26.8.1.1, Build ID 680 |
| Hệ điều hành | Windows 11 10.0.26200 x86_64, vi-VN, **150 % (144 DPI)**, UseSkia=true, Python 3.13.15 |
| Sự cố | emergency save no; documents 0; recovery offered no; marker "not closed (1.0.1)"; signature none |
| Install id | không có (1.0.1 không gửi) |

Truy cập giống các báo cáo trước: SSH theo `scripts/deploy.sh`, rồi `docker compose exec db psql` với
`PGOPTIONS` read-only, trong `BEGIN TRANSACTION READ ONLY … ROLLBACK`. Em không chọn `contact_email`, không đổi trạng
thái báo cáo, và không in thông tin đăng nhập. Không có báo lỗi nào khác mới hơn #16.

## Dòng thời gian (giờ Việt Nam)

| Lúc | Sự kiện |
|---|---|
| 13:19:37 | `start`, dòng đầu tiên của log, tức hồ sơ mới tinh. Bài kiểm OpenCL chạy ngay sau OnStartApp (`Desktop::Main`, #11) |
| ≤ 13:21:48 | phiên kết thúc bất thường, tối đa 131 s sau khi bắt đầu |
| 13:21:48 | "previous session ended: not closed", `start` |
| 13:21:53 | gửi báo cáo từ câu hỏi sau sự cố |

Khác với #15, máy này không có lần kết thúc bất thường thứ hai. Điều này hợp với đường mã 81, vì `hardDisable()` đã ghi
và flush `UseOpenCL=false` trước khi thoát, hoặc hợp với một lần kill mà lần mở sau đi qua bài kiểm đủ nhanh. Đồng hồ
máy lệch khoảng 1 s, trong khi máy #15 lệch khoảng +2 phút và chạy 100 %. Vậy đây là một máy khác, không phải người
dùng #15.

## Đối chiếu với các lỗi đã biết

| Lỗi đã biết | Khớp? | Lý do |
|---|---|---|
| #10/#11/#15 OpenCL lúc khởi động | **Có** | Lần mở đầu của hồ sơ mới; mẫu 3 dòng; 26200; 0 tài liệu; không có sự kiện |
| #12 treo khi đóng (`fix/close-autosave-crash`) | Không | Không có thao tác đóng tài liệu, chỉ có phiên đầu |
| #13 trang Lưu thành trống | Không | Không lưu; 0 tài liệu |
| #14 ngủ/khởi động lại (`fix/recovery-session-end`, `fix/error-report-14`) | Không | Phiên dài 2 phút, ngay sau khi cài |
| Tệp lớn, OLE khi lưu docx, z-order hình docx | Không | Không có tài liệu nào mở |
| Race heap của phần mở rộng | Không khớp bản ghi | Khi office tự xử lý sập, bộ đọc 1.0.1 lấy được chữ ký từ sự kiện 1000 (#12); #16 không có chữ ký |

Em không tái hiện lại. Cơ chế đã được tái hiện trong #11 trên HST5 với cùng bản 26200 (tiêm lỗi: mã 0x51, 0 sự kiện,
log y hệt), và bản sửa đã được kiểm trên máy. Muốn thử ở 150 % thì cần khóa console HST5 và sự đồng ý của coordinator.
Thử như vậy cũng không làm hiện ra driver của người dùng.

## Câu trả lời soạn sẵn (chưa gửi)

> Chào anh/chị,
>
> Cảm ơn anh/chị đã gửi báo lỗi HSTO-000016. Ở lần mở đầu tiên sau khi cài, HST Office 1.0.1 chạy một bài tự kiểm
> tra card đồ họa. Trên một số máy, bài kiểm này làm cửa sổ "không phản hồi" một lúc, hoặc làm ứng dụng tự đóng rồi mở
> lại. Đó là điều anh/chị vừa gặp. Dữ liệu của anh/chị không bị ảnh hưởng, và thường lỗi chỉ xảy ra ở lần mở đầu tiên.
>
> Nếu lần sau ứng dụng vẫn mở chậm, anh/chị chờ khoảng 2 phút, không đóng ứng dụng, cho tới khi trang khởi động phản
> hồi. Bản 1.0.2 sắp phát hành đã bỏ hẳn bài kiểm này. Nếu ứng dụng còn tự đóng trong lúc dùng, mong anh/chị gửi lại báo
> lỗi kèm vài dòng mô tả việc đang làm.
>
> Trân trọng, HASON TECH

## Câu hỏi còn mở

1. Màn hình 150 % có làm lần mở đầu chậm hơn không? Chưa thử trên HST5, vì cần khóa console. Em thấy không cần thiết, vì
   bản sửa đã bỏ bài kiểm.
2. Có nên đưa tên GPU/driver vào báo cáo 1.0.2 không? Câu hỏi này đã nêu từ #11, và nó là cách duy nhất để biết driver
   sập hay chỉ chạy chậm.
