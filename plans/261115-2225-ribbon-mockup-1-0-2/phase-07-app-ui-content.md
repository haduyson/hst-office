# Phase 7: nội dung .ui theo ứng dụng (4 agent song song: W, S, I, D)

Ước lượng: Writer 5 giờ, Sheets 4, Slides 4, Draw 3 (mỗi agent 1–2 lần dựng `--modules sw|sc|sd`). Phụ thuộc: P0 (số đo), P2 bước 1 (luật 3 hàng, khoảng 1 giờ sau
khi P2 bắt đầu), P3 (bề rộng ô phông/cỡ, Kiểu). Số `PriorityMergedHBox` hiện có: Writer 23, Sheets 21, Slides 24, Draw 22 (gồm thẻ ngữ cảnh).

## Quy tắc chung cho cả 4 agent

- Mỗi agent **chỉ sửa một tệp `.ui`** qua một patch mới đứng cuối series; không sinh lại `hst-ribbon-ux-uniform-layout.patch` hay bộ sinh `generate-ribbon-ux-*.py`
  (tệp chung). `.ui` phải qua `gla11y-fresh-tree.sh` và `check-ribbon-layout.py --tree` (luật mới của P2) với 0 lỗi.
- Bố cục theo hình mẫu: nhóm 1–3 lệnh là nút lớn; nhiều lệnh nhỏ thì cột 3 hàng có nhãn; nhóm có ô chọn dùng 2 hàng định dạng; đệm nhóm 4 px; spacing của box khớp vạch 1 px.
  Nội dung mỗi trang **không vượt 106 px** (kiểm của P8).
- Thay đổi thang của thẻ: gửi P1 (chủ `adaptive-ladders.json`). Nhãn mới: gửi P6 (chủ `vi-overrides.jsonl`). Lệnh bỏ/thêm trên thẻ: ghi vào
  `reports/p7-<app>-command-delta.md` để Lead sinh lại KeyTip ở P9.
- Ứng dụng giữ lệnh riêng (chỉ đổi hình thức), trừ D5 cho Writer.

## P7W — Writer (`sw/uiconfig/swriter/ui/notebookbar.ui` → `hst-ribbon-mockup-writer.patch`)

Đích: `reference/mockup-writer-home-*.png`, `mockup-writer-insert-*.png`; nội dung lệnh theo spec dòng 418–463.

| Nhóm | L (hình mẫu) | Hiện tại (F, đã liệt kê) | Việc |
|---|---|---|---|
| Bảng tạm | Dán lớn ▾ + cột 3 hàng có nhãn: Cắt, Sao chép, Sao chép định dạng | Sao chép định dạng là nút lớn | đưa vào cột 3 hàng |
| Phông chữ | hàng 1: ô phông, ô cỡ, Tăng, Giảm, Đổi hoa/thường, Xóa định dạng; hàng 2: Đậm, Nghiêng, Gạch chân ▾, Gạch ngang ∣ Chỉ số dưới, trên ∣ Giãn ký tự ▾, Tô sáng ▾, Màu chữ ▾ | thêm Đổ bóng (Shadowed) | bỏ Đổ bóng (D5) |
| Đoạn văn | hàng 1: Gạch đầu dòng ▾, Đánh số ▾, Nhiều cấp ▾ ∣ Tăng, Giảm thụt, Thụt treo ∣ Sắp xếp, Hiện ký tự; hàng 2: 4 căn lề ∣ Giãn dòng ▾ ∣ Màu nền ▾, Viền ▾. S: 3 hàng × 4 (Thụt treo, Sắp xếp, Viền ẩn) | thêm LTR, RTL, Tăng/Giảm khoảng đoạn | bỏ 4 lệnh (D5); bố cục S riêng 3 hàng |
| Kiểu | thư viện (P3) + ↘ | như vậy | bỏ `hexpand` của `gdHomeStyle` |
| Chỉnh sửa | cột 3 hàng có nhãn: Tìm, Thay thế, Chọn ▾ | Tìm/Thay thế xếp đôi, Chọn lớn | cột 3 hàng |
| Tiện ích Việt | 3 nút lớn; M: cột 3 hàng có nhãn | đúng | kiểm số đo |
| Chèn ▸ Trang, Bảng, Liên kết, Chú thích, Đầu/chân trang, Ký hiệu | nút lớn, nhãn 2 dòng ("Trang bìa", "Ngắt trang", "Công thức toán") | đúng nhóm | kiểm nhãn 2 dòng |
| Chèn ▸ Minh họa | Ảnh, Hình dạng ▾, Biểu đồ lớn + cột: Bộ sưu tập, Âm thanh và video | đúng lệnh | bố cục |
| Chèn ▸ Văn bản | Hộp văn bản, Chữ nghệ thuật lớn + 6 nút nhỏ có nhãn (Trường ▾, Dòng chữ ký, Ngày, Chữ hoa đầu đoạn, Văn bản tự động, Đối tượng ▾) | 8 lệnh, đúng | bố cục; thang L,S,C (P1) |

Các thẻ khác của Writer (Thiết kế, Bố cục, Tham khảo, Gửi thư, Xem lại, Xem, Phần mở rộng, thẻ ngữ cảnh): chỉ sửa chỗ vi phạm luật mới hoặc vượt 106 px.

## P7S — Sheets (`sc/uiconfig/scalc/ui/notebookbar.ui` → `hst-ribbon-mockup-calc.patch`)

Trang đầu: Bảng tạm, Phông chữ, Căn chỉnh, Số, Kiểu, Ô, Chỉnh sửa. Áp: Bảng tạm như Writer; ô phông/cỡ 128/46; Ô (Chèn ▾, Xóa ▾, Định dạng ▾) thành cột 3 hàng
có nhãn (như bộ tham chiếu ở 1366); Chỉnh sửa (Tự tính tổng ▾, Điền ▾, Xóa ▾, Sắp xếp và lọc ▾, Tìm và chọn ▾) dạng nút lớn + cột 3 hàng. Mục tiêu D4: 0 nhóm C ở 1366.
Chèn: Bảng tổng hợp, Hình dạng, Biểu đồ, Liên kết, Chú thích, Văn bản, Ký hiệu: nút "Bảng" phải có icon (G18). Các thẻ khác: luật + 106 px.

## P7I — Slides (`sd/uiconfig/simpress/ui/notebookbar.ui` → `hst-ribbon-mockup-impress.patch`)

Trang đầu: Bảng tạm, Trang chiếu (Trang chiếu mới ▾ lớn + cột Bố cục ▾, Đặt lại, Phần ▾ có nhãn), Phông chữ, Đoạn văn, Bản vẽ, Chỉnh sửa. Chèn: 9 nhóm, Đa phương tiện cuối.
Kiểm thẻ Thiết kế/Chuyển tiếp/Hiệu ứng (thư viện 6/4/3, không làm thân cao hơn 106).

## P7D — Draw (`sd/uiconfig/sdraw/ui/notebookbar.ui` → `hst-ribbon-mockup-draw.patch`)

Trang đầu: Sửa PDF, Bảng tạm, Phông chữ, Đoạn văn, Bản vẽ, Chỉnh sửa; Chèn: 10 nhóm. Áp luật; Bảng tạm và Chỉnh sửa như Writer.

## Kiểm (mỗi agent)

fresh-apply riêng 0; gla11y 0; `check-ribbon-layout.py --tree` 0; dựng `--modules`, phủ, chạy `check-ribbon-mockup.py --app <app>` (P8) ở 1366/1485/1920:
hình học 4.1 đạt; Writer đúng vectơ 4.2 (khi đã có P1–P4); Sheets/Slides/Draw đạt bất biến 4.3. Ghi `reports/p7-<app>.md` kèm ảnh trước/sau.

## Rủi ro

- `sd/uiconfig/simpress` và `sdraw` cùng mô-đun `sd`: hai agent dựng `--modules sd` riêng, không đụng tệp nhau; nếu một bản dựng cần cả hai, Lead gộp.
- Bỏ lệnh khỏi Trang đầu Writer làm `check-keytips-parity --tree` báo lệch: Lead sinh lại ở P9 (nhánh keytips sở hữu tệp, cần điều phối đồng ý).
- `.ui`/`.po`: hunk tạo trên cây pristine theo quy tắc chung; nhãn qua `vi-overrides.jsonl` (P6).

## Rollback

Gỡ dòng patch của ứng dụng tương ứng khỏi `series`; các ứng dụng khác không bị ảnh hưởng.
