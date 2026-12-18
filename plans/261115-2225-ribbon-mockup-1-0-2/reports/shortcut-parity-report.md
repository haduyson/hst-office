# Báo cáo: phím tắt giống 100 % bộ tham chiếu (HST Office 1.0.2)

Nhánh: `fix/shortcut-parity` (tách từ `origin/rc/1.0.2-batch5` 080291a8). Worktree: `/home/wt-shortcut-parity`.
Người làm: fullstack-developer. Ngày 15–16/11/2026.

## Kết quả chính

- Phân loại xong 56 dòng mà cổng P8 báo lệch. Có 30 dòng thật ra đã khớp từ trước: `hst-msoffice-shortcuts-parity.patch` đã gắn đúng, nhưng dữ liệu để trạng thái `changed` nên cổng P8 tính là FAIL.
- Đã sửa tất cả các mục chủ sở hữu duyệt (nhóm a, nhóm d, các mục 1 đến 6 của quyết định 15/11 và phần macOS). Mục 2 và 4 do agent VBA làm trên `fix/shortcut-parity-vba` (tip fa68e352); nhánh này đã fast-forward vào `fix/shortcut-parity`. Theo quyết định cuối của chủ sở hữu, Slides và Draw chỉ mở trình soạn VBA và hộp Macro bằng phím Alt+F11 / Alt+F8, menu HST ở đó không có mục Macro VBA.
- Tip cuối của nhánh: **6ea6679a**.
- Cổng P8 (`check-ribbon-parity-data.py`) chạy trên dữ liệu của nhánh: trước 155/211, sau 206/215. 9 dòng còn lại đều có lý do: Ctrl+F1 x4 và Cmd+Option+R x4 chờ P5; Ctrl+E (Flash Fill) là ngoại lệ chủ sở hữu đã duyệt.
- `scripts/check-keytips-parity.py --tree` chạy trên cây fresh-apply của cả series: 0 lỗi. Lần kiểm này đối chiếu cả 215 dòng trên Windows/Linux và trên macOS.

## Commit

| Commit | Nội dung |
|---|---|
| 8161893a | Patch mới `hst-msoffice-shortcuts-parity-legacy-keys.patch` gắn 7 phím nhóm (a). 44 dòng dữ liệu chuyển sang match, mỗi dòng có `via`/`was`/`reason`. Thêm 4 dòng Cmd+Option+R ở trạng thái planned. Bộ kiểm hiểu `via`, `planned`, `handler: vcl` và dòng macOS. |
| 0d9524e0 | Ctrl+Alt+Shift+V chạy Văn bản tự động. Ghi ngoại lệ Ctrl+E. Sửa docs và trang trợ giúp `phim-tat.html`. |
| 3abc6f61 | Phím macOS theo bản Mac của bộ tham chiếu (trường `mac`, `mac_exception`); bộ kiểm đối chiếu cả macOS. |
| 74943632 | Writer Ctrl+Shift+A bật/tắt Viết hoa toàn bộ (`hst-writer-all-caps-toggle.patch`, `.uno:HstAllCaps`). |
| e6686603 | Slides Ctrl+Shift+C / Ctrl+Shift+V chép và dán định dạng (`hst-slides-copy-paste-format.patch`). |
| 5b4c9063 | Kiểm runtime `tests/runtime/check-shortcut-parity-runtime.py`. Cập nhật các kiểm phím Writer cũ theo phím mới từ 14/11. |
| c6c2df14, fa68e352 | Nhánh VBA (fast-forward): Alt+F11 = EditVba trong Slides và Draw, Alt+F8 = hộp Macro trong Draw, không có mục menu. |
| 16538a79, 6ea6679a | 3 dòng VBA chuyển sang match. Trang trợ giúp phim-tat, macro-vba, nha-phat-trien và docs ghi Slides/PDF chỉ dùng phím, macro giữ trong .odp/.odg. |

Patch mới nằm cuối `patches/libreoffice/series`, theo thứ tự `hst-msoffice-shortcuts-parity-legacy-keys.patch`,
`hst-writer-all-caps-toggle.patch`, `hst-slides-copy-paste-format.patch`. Fresh-apply (`fresh-apply2.sh`) kết thúc bằng 0.
Nhánh không sửa tệp `.ui` nào và không sửa `HstRibbon*.cxx`.

## Phân loại 56 dòng

Bằng chứng gồm ba nguồn: lệnh mà `Accelerators.xcu` thực sự gắn sau khi áp cả series (`check-keytips-parity.py --tree`), mã nguồn trong cây đã áp patch, và trang phím tắt công khai của bộ tham chiếu.

### (a) Sửa bằng cấu hình: 37 dòng

| Dòng | Bằng chứng | Việc đã làm |
|---|---|---|
| 30 dòng `changed`: Writer Ctrl+F2, Shift+F7, Ctrl+Shift+C, Ctrl+Shift+V, Ctrl+Shift+E, Ctrl+Shift+8, Ctrl+Alt+F, Ctrl+Alt+D, Ctrl+Alt+V; Sheets Ctrl+F2, Shift+F7, Shift+F9, Shift+F3, Ctrl+Shift+F3, Shift+F2, Ctrl+9, Ctrl+0, Ctrl+5, Alt+Shift+→, Alt+Shift+←; Slides Shift+F7, Alt+F8, Ctrl+Shift+>, Ctrl+Shift+<, Shift+F9, Alt+Shift+F9, Ctrl+T, Ctrl+Alt+V; Draw F12, Shift+F7 | Trên cây batch5, mỗi phím đã chạy đúng lệnh của bộ tham chiếu (bộ kiểm `--tree` báo 0 lỗi). Chỉ có trạng thái `changed` khiến cổng P8 tính là FAIL. | Đổi sang `match`, giữ `was`, thêm `via` và `reason` |
| Writer Shift+F12, Ctrl+F12, Ctrl+Shift+F12 | Đây là phím cũ của bộ tham chiếu cho Lưu, Mở, In. HST đang gắn Dấu đầu dòng, Chèn bảng, Tắt đánh số. | Gắn `.uno:Save`, `.uno:Open`, `.uno:Print` |
| Sheets Ctrl+Shift+F | Bộ tham chiếu mở Định dạng ô ở thẻ Phông. `FID_CELL_FORMAT` của HST nhận `Page:string=font` (cellsh3.cxx). | Gắn `.uno:FormatCellDialog?Page:string=font` |
| Sheets Ctrl+Alt+L | Bộ tham chiếu áp dụng lại bộ lọc. `SID_REFRESH_DBAREA` gọi `RepeatDB`, chạy lại lọc, sắp xếp và tổng phụ của vùng (cellsh2.cxx). | Gắn `.uno:DataAreaRefresh` |
| Slides Ctrl+F2, Draw Ctrl+F2 | Ctrl+F2 của bộ tham chiếu mở trang In có xem trước, giống Ctrl+P. HST đã có trang In này (`hst-backstage-print.patch`). | Gắn `.uno:Print` |

### (b) Cần thêm lệnh: 9 dòng

| Dòng | Tình trạng |
|---|---|
| Ctrl+F1 x4 | P5 (chế độ thu gọn) làm trong 1.0.2; dữ liệu để `planned` |
| Writer Ctrl+Shift+A | Đã làm theo quyết định chủ sở hữu (mục 1) |
| Sheets Ctrl+E (Flash Fill) | Chủ sở hữu duyệt ngoại lệ cho 1.0.2, chuyển sang 1.0.3 (mục 6) |
| Slides Alt+F11 | Agent VBA làm (mục 2) |
| Slides Ctrl+Shift+C, Ctrl+Shift+V | Đã làm (mục 3) |

### (c) Không làm giống được nếu không có quyết định: 3 dòng

| Dòng | Tình trạng |
|---|---|
| Draw Alt+F8, Alt+F11 | Chủ sở hữu đảo quyết định "HST PDF không có giao diện macro"; agent VBA làm (mục 4) |
| Writer Ctrl+Alt+Shift+V | Đụng quyết định ngày 14/11 (phím này dán văn bản không định dạng). Chủ sở hữu đã đổi sang Văn bản tự động như bộ tham chiếu (mục 5) |

### (d) Dữ liệu ghi sai: 7 dòng

| Dòng | Bằng chứng | Đã sửa |
|---|---|---|
| F1 x4 | F1 do hệ thống cửa sổ xử lý và mở hướng dẫn ngoại tuyến (`hst-offline-help.patch`), không qua `Accelerators.xcu`; như vậy là khớp. | `match`, `handler: vcl`; bộ kiểm yêu cầu không phím tắt nào được chiếm F1 |
| Writer Ctrl+Q | `HstResetParagraph` (`hst-msoffice-format-keys.patch`) bỏ định dạng đoạn trực tiếp, đúng việc Ctrl+Q của bộ tham chiếu làm. | Thêm lệnh vào `uno`, đổi sang `match` |
| Writer Alt+Shift+D, Alt+Shift+T | `InsertDateFieldVar` / `InsertTimeFieldVar` chèn trường ngày giờ tự cập nhật, giống trường DATE/TIME của bộ tham chiếu. | Thêm lệnh vào `uno`, đổi sang `match` |

## macOS

Tham chiếu dùng trang phím tắt bản Mac của bộ tham chiếu (Word, Excel, PowerPoint; đọc 15/11). Có 37 dòng mà phím Mac không chỉ là Cmd thay Ctrl; các dòng này ghi phím Mac trong trường `mac` (ví dụ Control+H, Cmd+Shift+T, Control+Shift+%).

- 14 phím mới chỉ gắn trên macOS:
  - Writer: Control+H; Cmd+Option+F chú thích cuối trang (trước là Tìm và thay thế); Cmd+Option+E chú thích cuối văn bản (trước là Quản lý phần mở rộng).
  - Sheets: Control+H; F7; Cmd+Shift+F bật/tắt lọc; Cmd+Shift+K / Cmd+Shift+J nhóm / bỏ nhóm.
  - Slides: Cmd+Shift+H; F7; Cmd+T hộp Phông chữ (trước là Kiểu dáng); Cmd+Control+V Dán đặc biệt.
  - Draw: Cmd+Shift+H; F7.
- 3 ngoại lệ (`mac_exception`):
  - Writer Ctrl+Q: Cmd+Q là Thoát trên macOS, và bản Mac không có phím cho lệnh này.
  - Writer Ctrl+Space: Cmd+Space mở Spotlight.
  - Sheets Ctrl+Shift+F: bản Mac dùng Cmd+Shift+F cho bật/tắt lọc.
- Ước tính "12 phím bị hệ điều hành giữ" mà tôi gửi lúc đầu là sai. Với phần lớn các lệnh đó, bản Mac của bộ tham chiếu dùng phím Control hoặc một phím khác, và HST đã gắn sẵn các phím này.
- Chưa chạy thử trên máy Mac. Chủ sở hữu sẽ kiểm trên máy M2.

## Kiểm tra

| Kiểm tra | Kết quả |
|---|---|
| Cổng P8 `check-ribbon-parity-data.py` trên dữ liệu nhánh | 206/215 khớp; 9 dòng còn lại đã nêu ở trên |
| `scripts/check-keytips-parity.py` (offline và `--tree` trên fresh-apply) | 0 lỗi, kiểm cả Windows/Linux và macOS |
| Fresh-apply cả series (`fresh-apply2.sh`) | kết thúc bằng 0 |
| Unit test (`python3 -m unittest discover tests/unit`) | 2359 test, OK (12 skipped) |
| Dựng Linux `--modules officecfg,sw,sd` (q261116-000530-edd1) | đạt: C++ của sw và sd biên dịch được |
| Dựng `--modules officecfg,postprocess` (q261116-003617-e898) | lỗi hạ tầng (`fcfg_langpack_vi.xcd`: thiếu tệp Filter.xcu tiếng Việt trong lượt dựng theo module), không liên quan đến mã của nhánh; đã thay bằng train |
| Train `train/1.0.2-038` (nhánh ở 5b4c9063, Linux) | đạt; có `.deb`, `.rpm`, AppImage |
| Kiểm runtime Linux (Xvfb :87, vi_VN, gói `.deb` của train 038), `check-shortcut-parity-runtime.py` | 210/213. Rà cấu hình: 200 dòng khớp trong ứng dụng đang chạy. Phím thật đạt cả 10: Ctrl+Shift+A bật rồi tắt Viết hoa toàn bộ, chữ đã gõ không đổi; Shift+F12 mở hộp "Lưu"; Ctrl+F12 mở hộp "Mở"; F1 mở hướng dẫn ngoại tuyến; Sheets Ctrl+Shift+F mở hộp "Định dạng ô"; Ctrl+Alt+L áp dụng lại lọc; Slides Ctrl+Shift+C/V chép màu tô sang hình khác. 3 dòng chưa đạt là Slides Alt+F11, Draw Alt+F8 và Draw Alt+F11, vì train 038 dựng trước khi có commit VBA. Agent VBA đã kiểm các phím này trên gói của họ (check-vba 17/17, check-vba-editor 28/28). |
| Train tip 6ea6679a (Linux và Windows) | đã thêm vào hàng train, đang chờ |
| Windows trên HST5 | chưa chạy (cần khóa console); gói `.msi` sẽ có từ train tip |

## Ghi chú cho người khác

- Cổng P8 không có danh sách ngoại lệ, nên Ctrl+E (đã duyệt, có trường `approved`) vẫn bị tính là FAIL. Đề nghị P8 coi dòng có `approved` là đạt, hoặc điều phối ghi nhận ngoại lệ này.
- Ghi chú cho mục hạn chế đã biết trong ghi chú phát hành (Lead sở hữu `docs/releases/v1.0.2.md`): "HST Sheets chưa có Tự điền theo mẫu (Ctrl+E); tính năng này dự kiến có trong 1.0.3. Trong 1.0.2, Ctrl+E vẫn là Căn giữa."
- `fix/shortcut-parity-vba` đã gỡ khỏi hàng train vì nằm trọn trong `fix/shortcut-parity`. Integrator chỉ gộp `fix/shortcut-parity` sau khi train của tip 6ea6679a đạt.
- Câu hỏi còn mở: có kiểm phím trên Windows (HST5) trước khi gộp không? Hiện chưa có lượt nào.
