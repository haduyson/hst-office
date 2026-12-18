# Kiểm lại bản cài thử 1.0.6 lượt 3 trên HST3 (q261206-000941-0810)

Status: **DONE**

Cả 7 mục đều ĐẠT. Ba lỗi HỎNG của lượt 2 (hộp Đầu/chân trang, số trang trong Xem trước ngắt trang, B01-TS 52 trang) đã hết. Mục số trong thông báo xlsx, lượt trước chưa kiểm được, nay đã kiểm và ĐẠT. Nhóm Ký hiệu của Writer chỉ hiện biểu tượng giống hệt bản 1.0.5 phát hành, nên không phải hồi quy.

- MSI: SHA-256 `3ae97990…4db6`, khớp với build-info (ref `97b27956`, `clean: false`, số 1.0.5.10000).
- Bản đối chứng là MSI 1.0.5 phát hành, SHA-256 `3576b3d1…4d41`.
- Bằng chứng nằm trong `plans/reports/assets/106-hst3-recheck/`.

## Bảng kết quả

| # | Mục | Kết quả | Bằng chứng |
|---|---|---|---|
| 1 | Hộp "Đầu trang và chân trang" (Sheets, bảng tính mới; trạng thái đọc qua UNO sau khi bấm nút) | **ĐẠT** | Xem bảng con dưới đây. PDF: `a-doc*.pdf`. Ảnh: `a-header-only.png`, `a-footer-only.png`, `a-cancel-after-edit.png` |
| 2 | Xem trước ngắt trang đánh số khớp Xem trước khi in và số trang PDF | **ĐẠT** | Xem bảng con dưới đây. Ảnh `b-*-pbv.png`, `crop-b-prev-status.png`, PDF `b-*.pdf` |
| 3 | B01-TS 42 trang, băm mẫu trong gói | **ĐẠT** | Xem chi tiết dưới đây. `c-b01-all.pdf` (42 trang), `bhxh-pkg-hashes.txt` |
| 4 | Số trong thông báo xlsx theo kiểu vi | **ĐẠT** | Xem chi tiết dưới đây. `crop-d-infobar.png`, `d-ui-done.png` |
| 5 | Nhãn mới | **ĐẠT** | Xem chi tiết dưới đây. `crop-e-sheets-review.png`, `e-xem-pop-all-1.png`, `e-altq-*.png` |
| 6 | Writer ▸ Chèn ▸ nhóm Ký hiệu chỉ có biểu tượng | **ĐẠT (không hồi quy)** | Xem chi tiết dưới đây. `crop-f-trial-vs-rel.png` (trên: bản thử, dưới: bản 1.0.5 phát hành) |
| 7 | Hồi quy nhanh Sheets: mở, lưu, xuất PDF | **ĐẠT** | Xem chi tiết dưới đây. `g-regress.pdf` |

### Mục 1: hộp "Đầu trang và chân trang"

| Thao tác | Đầu trang bật | Chân trang bật | Tài liệu bị đánh dấu đã sửa |
|---|---|---|---|
| OK, không sửa gì | Không | Không | Không |
| Chỉ sửa đầu trang | Có | Không | Có |
| Chỉ sửa chân trang | Không | Có | Có |
| Sửa rồi bấm Hủy | Không | Không | Không |

PDF xác nhận nội dung: bản chỉ sửa đầu trang có đầu trang và không có "Trang 1". Bản chỉ sửa chân trang chỉ có chân trang.

### Mục 2: Xem trước ngắt trang

| Tệp | Xem trước ngắt trang | Xem trước khi in | PDF |
|---|---|---|---|
| col-break-hidden-col-text-in-middle | Trang 1 ở A, B không có số, Trang 2 ở D | Trang 1 / 2 | 2 trang |
| col-break-hidden-col-text-in-middle, đã bỏ ẩn cột | Trang 1, 2, 3 | Trang 1 / 3 | 3 trang |
| row-break-then-hidden-row-text | Chỉ có Trang 1, hàng 2 không có số | Trang 1 / 1 | 1 trang |
| row-break-then-hidden-row-text, đã bỏ ẩn hàng | Trang 1, Trang 2 | Trang 1 / 2 | 2 trang |

### Mục 3: B01-TS và các mẫu BHXH trong gói

- Mở B01-TS dưới dạng mẫu rồi xuất PDF cả sổ (3 trang tính) thì ra **42 trang**.
- Trong ảnh quản trị, `share\extensions\hst-vietnamese-tools\template\hst-bhxh-bang-tinh-noi-bo\bhxh-b01-ts.ots` có SHA-256 `78738a10052f35e5…`, đúng tiền tố yêu cầu.
- B02-TS (`bc31b448…`) và B09-TS (`29efab06…`) khớp với repo ở `97b27956`.
- Tôi băm thêm cả 33 tệp `bhxh-*` trong gói: cả 33 khớp `templates/bhxh/` ở `97b27956`.

### Mục 4: số trong thông báo xlsx

Mở `fheavy-nocache.xlsx` qua Ctrl+O. Ngôn ngữ giao diện là vi, còn ngôn ngữ tài liệu là Anh (Mỹ). Thanh thông báo ghi: "Tệp không có kết quả công thức lưu sẵn nên đã được tính lại (**453.000** công thức, 61 giây). Lưu lại tệp để lần sau mở nhanh hơn."

Điều kiện cần để thông báo hiện:
- Với đủ 28 luồng thì tệp mở trong khoảng 15 giây và không hiện thông báo, vì tính lại xong dưới 3 giây. Tôi phải khởi động lại office với `MAX_CONCURRENCY=1` thì thông báo mới hiện.
- Phải mở qua giao diện. Khi mở qua dispatch UNO, lệnh chạy trên luồng của cầu UNO nên đi đường tính thường, đúng như thiết kế: không có thanh tiến trình và không có thông báo.
- hst-office.log ghi một lần "hang… 52 s", đúng lúc mở qua UNO. Lần mở qua Ctrl+O không ghi treo, và cửa sổ không bị Windows đánh dấu "Not responding".

### Mục 5: nhãn mới

- Sheets ▸ Xem lại: nút "Ghi lại thay đổi". Không còn nút nào tên "Theo dõi thay đổi"; tên nhóm vẫn giữ là "Theo dõi thay đổi".
- Writer: bật Thanh trình đơn, mở Xem thì thấy mục "Hiện thay đổi".
- Alt+Q trong Writer, mỗi lần gõ chỉ ra một mục:
  - "hiện thay đổi" ra một mục "Xem lại ▸ Hiện thay đổi";
  - "ghi lại thay đổi" ra một mục "Xem lại ▸ Ghi lại thay đổi";
  - "thay đổi" ra 7 mục, không có hai mục nào cùng tên.

### Mục 6: nhóm Ký hiệu của Writer

So ở cửa sổ phóng to 1920 px, với hồ sơ mới, cho cả hai bản:
- Bản thử và bản 1.0.5 phát hành (giải nén quản trị riêng) đều hiện nhóm Ký hiệu thu nhỏ thành 4 biểu tượng π và một nút Ký hiệu ▾.
- Vị trí và kích thước các nút như nhau: nút đầu ở (1180,67), cỡ 24×24 px.
- So từng điểm ảnh vùng ribbon thì nhóm Ký hiệu giống hệt nhau. Phần khác nhau duy nhất nằm ở x 134–391, là vùng di chuột của nhóm Bảng/Minh họa.
- Bản thử đã đặt tên "Phương trình" cho nút đầu, còn bản 1.0.5 phát hành thì chưa có tên này.

### Mục 7: hồi quy nhanh Sheets

- Tạo bảng tính mới, gõ dữ liệu có dấu và một công thức.
- Ctrl+S, gõ tên `.xlsx` thì tệp lưu bằng bộ lọc "Calc MS Excel 2007 XML", sau khi lưu không còn bị đánh dấu đã sửa.
- Đóng rồi mở lại qua Ctrl+O: dữ liệu còn đủ, ô B3 vẫn là công thức `=B2*2`, kết quả 2469.
- Xuất PDF ra 1 trang có đúng chữ "Hà Nội", "Đà Nẵng".
- Lưu ra .ods rồi mở lại: dữ liệu khớp.

## Ghi nhận phụ (không chấm)

1. Thẻ In của Xem trước khi in (Sheets) có hai nút cùng tên "Lề" cạnh nhau (`b-col-break-hidden-col-t-orig-prev.png`). Tôi chưa so với 1.0.5 nên chưa biết đây có phải lỗi mới không.
2. UICommandDescription trả nhãn `.uno:ShowTrackedChanges` (Writer) là "Hiện", còn chú giải là "Hiện thay đổi". Ribbon và Alt+Q vẫn hiện đúng "Hiện thay đổi". Tôi chỉ ghi lại để đối chiếu với `test_vi_feature_search_labels.py`, vì tệp này mong nhãn là "Hiện thay đổi".

## Môi trường và dọn dẹp

- Khóa console `tester-106b-hst3`: lấy lúc 00:49 khi trạng thái FREE.
  - Lúc đó console không ai dùng, idle 3227 s; không có soffice hay tác vụ `hst-test-ui*`.
  - Nhả lúc 01:18; sau đó trạng thái FREE.
- Cài đặt và hồ sơ:
  - Giải nén quản trị bằng `msiexec /a` vào `D:\hst-test\t106b-hst3\inst` (bản thử) và `\rel` (bản 1.0.5 phát hành), dùng hồ sơ riêng `prof` và `profrel`.
  - Không cài đè HST Office 1.0.5 của máy, không gửi job build, không sửa mã.
- Script trong `C:\hst-test\ps`:
  - Mọi script mang tiền tố `t106b-`. Trước khi đẩy lên tôi đã kiểm tra là chưa có tệp nào trùng tên.
  - Đã xóa hết sau khi xong.
  - Script điều khiển `t106b-interactive-task.ps1` (bản sao của tools) tự ghi lại tệp dùng chung `idle-seconds.txt`. Đó là hành vi sẵn có của công cụ.
- Ảnh chỉ chụp cửa sổ và menu của soffice.bin do tôi khởi động, bằng PrintWindow.
- Không in ra giấy. Máy in mặc định của phiên console vẫn là Brother DCP-B7640DW, đã đọc lại bằng GetDefaultPrinterW. Truy vấn từ phiên SSH thì không thấy máy nào là mặc định, nhưng đó là góc nhìn của phiên SSH.
- Đã đóng êm cả hai office bằng `Desktop.terminate`, không còn tiến trình nào. Đã xóa `D:\hst-test\t106b-hst3`.

## Câu hỏi còn mở

1. Hai nút "Lề" ở thẻ In của Xem trước khi in: có cần so với 1.0.5 và xử lý trong 1.0.6 không?
2. Nhãn UNO của `.uno:ShowTrackedChanges` là "Hiện" chứ không phải "Hiện thay đổi": có đúng như mong muốn không, hay bản ghi đè đã bị một nhãn ngắn của ribbon thay thế?
