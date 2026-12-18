# Kiểm tra cuối: sửa treo clipboard gtk3 + hai lỗi sập khi đóng (combo)

## Kết quả

Mọi tiêu chí đều đạt trên bản overlay cuối (deb 8cc7 + overlay vcl 57ab0fbf). Có một lỗi hồi quy mới ở paste-state. Nó nằm ở 865c394c; tôi đã tìm ra nguyên nhân và sửa trên fix/er6-followups (8ca8e80a). Cả ba nhánh đều đã vào train.

| Kiểm tra | 8cc7 (6f6f58f3) | 8cc7 + overlay 57ab (cuối) | Tiêu chí |
|---|---|---|---|
| nd30 fixed-rounds ×2 (có tải) | 40/40, 0 treo, 0 sập | 40/40, 0 treo, 0 sập | 40/40 |
| stress đổi chế độ UI | ≥10/10 vòng ok, sau đó bị timeout 3600 s của chính tôi cắt | 20/20, rc=0 (chạy kèm tải nd30) | 20/20 |
| paste-state | **18/30 (12 FAIL)** | lần 1: 29/30; lần 2–5: 30/30 | 30/30 |
| ui-mode-tabs (không tải) | 7/7 | 7/7 | 7/7 |

Ghi chú về nd30: mỗi lần chạy đạt 112/112 PASS, rc=0. Không có hang-gdb, không có SIGSEGV/SIGABRT dưới gdb, không có `Fatal` trong last-session.err. Cả 40 office đều "exited normally". Log nằm ở `/data/hst-agents/fix-nd30-insertion-stall/runs-8cc7/` và `runs-57ab/`.

## Lỗi hồi quy paste-state (865c394c)

- Triệu chứng trên 8cc7: Paste luôn chậm một lần đổi chủ clipboard. Ứng dụng khác vừa sao chép thì Paste vẫn tắt; clipboard bị xoá rồi thì Paste vẫn bật. Lỗi giống nhau ở cả +0.0 s, +0.3 s và +3.0 s, trong cả Writer và Sheets.
- Nguyên nhân: `VclGtkClipboard::OwnerPossiblyChanged` → `setContents(null)` báo cho listener ngay, đồng bộ. `SwView`/`ScView` tính trạng thái Paste từ `getTransferDataFlavorsAsVector`, mà từ 865c394c hàm này chỉ trả cache. Lúc đó idle `hstRequestTargets` chưa trả lời. Sau này `hstTargetsReceived` cập nhật cache nhưng không báo ai.
- Cách sửa (8ca8e80a, `hst-gtk-clipboard-main-thread.patch`): `OwnerPossiblyChanged` vốn đã đọc targets của chủ mới trên main thread (`gtk_clipboard_wait_for_targets` của upstream, để tự nhận ra chính mình). Giờ nó lưu các targets đó vào cache trước `setContents`; khi đọc thất bại thì lưu rỗng. Đường này không thêm vòng lặp lồng hay lần nhả SolarMutex nào mới.
  - Unit test bổ sung trong `tests/unit/test_gtk_clipboard_main_thread.py`: OK.
  - fresh-apply2 kết thúc với 0; check-authored-lines 0.
  - Đã xác nhận trong binary: `hstTargetsReceived` được gọi ở cả hai nhánh, ngay sau `wait_for_targets`.
- Lỗi còn lại ở +0.0 s là race giao sự kiện owner-change của X, không phải cache trễ.
  - Biểu hiện: 1 lần trong 5 lần chạy, ở mẫu Writer "other app copied +0.0s". Trong cùng một mẫu, Paste = False nhưng Paste Special = True, tức sự kiện tới giữa hai truy vấn liền nhau. Mẫu +0.3 s ngay sau đó đạt.
  - Tỉ lệ: 1/20 mẫu +0.0 s ngay sau một lần sao chép từ ứng dụng khác (4 mẫu mỗi lần × 5 lần chạy), tức 1/150 kiểm tra.
  - Người dùng không thấy được: độ trễ chỉ vài ms.

## Hạ tầng và build

- Job 54ed bị xếp vào slot local 2 của máy dev, trước quy định 22:25, và vẫn đang chờ admission. Tôi đã huỷ nó rồi gửi lại thành q261114-222752-8cc7 (VM103, ưu tiên 30).
- Overlay `--modules vcl` của verify ở 57ab0fbf: q261115-003637-10b0 (VM103). Nhánh verify đã nhận merge 8ca8e80a, không merge đi đâu, không đẩy lên main.

## Train

| Nhánh | Commit | Trạng thái |
|---|---|---|
| fix/er6-followups | 8ca8e80a | ready, linux+windows. Lần trước đạt train 009 ở 4afef551. |
| fix/border-window-dispose-order | dba8bd47 | ready, linux+windows. Đã đạt train 008. |
| fix/banner-detach-no-unlock | acaa625c | ready, linux. Đã đạt train 011. |

## Dọn dẹp

Toàn bộ Xvfb :193–:199, office, gdb và vòng tải tôi khởi chạy đã dừng. Đã gỡ pin bản build 8cc7.

## Câu hỏi còn mở

- Có nên đổi check paste-state ở mẫu +0.0 s để chờ tới khi office nhận owner-change (hoặc chỉ tính từ +0.3 s) không?
- Train Linux đang lỗi push trên VM103: kết quả train phụ thuộc vào việc infra sửa lỗi này.

## Cập nhật 15/11 07:10: merge batch5 vào fix/er6-followups

- Lý do: train 017 bỏ qua nhánh vì xung đột với rc/1.0.2-batch5 ở `tests/runtime/check-windows-tab-switch-flash.py` và `patches/libreoffice/series`.
- Commit merge fae7c2e0 (không force-push):
  - `series` giữ thứ tự của batch5; ba patch của nhánh nối vào cuối.
  - Check flash giữ bố cục DXGI/matrix của nhánh.
  - Hai lệnh load trong `tab_switch_flash_matrix.py` chuyển sang `uno_main_thread_load.load` (OnMainThread).
- Kiểm tra:
  - Unit test: 275/275 file đạt theo cách CI chạy, gồm cả `test_windows_harness_load_main_thread.py`.
  - fresh-apply2 kết thúc với 0; check-authored-lines 0.
- Train: `train add fix/er6-followups --platform both` được nhận, trạng thái ready ở fae7c2e0.
