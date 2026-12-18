# P7 Draw: lệnh thêm, bỏ, chuyển chỗ

Nhánh `rm102/p7-draw`, patch `hst-ribbon-mockup-draw.patch`. Mọi lệnh đều là lệnh UNO có sẵn của Draw.

## Trang đầu

| Lệnh | Trước | Sau |
|---|---|---|
| Sửa PDF (Hộp văn bản, Ảnh, Che thông tin) | nhóm đầu Trang đầu | nhóm đầu thẻ PDF (`gdExportHstPdfEdit`). Nút Xuất PDF của nhóm này bỏ, vì nhóm PDF ngay cạnh đã có. |
| Dán đặc biệt | nút lớn riêng | chỉ còn trong menu Dán ▾ |
| Sao chép định dạng, Xóa định dạng | nhóm Phông chữ | Sao chép định dạng sang Bảng tạm; Xóa định dạng sang hàng 1 Phông chữ |
| Gạch chân, Gạch đầu dòng, Đánh số | nút thường | nút có ▾ (controller có sẵn) |
| Thụt lề treo, Trái sang phải, Phải sang trái | Đoạn văn | bỏ khỏi thanh (vẫn có trong hộp thoại Đoạn văn ↘) |
| Tăng/Giảm khoảng cách đoạn | nút riêng | trong menu Giãn dòng ▾ (`btnHstHomeLineSpacingMenu`: Giãn 1, 1,5, 2, Tăng, Giảm khoảng cách đoạn) |
| Giãn dòng (`.uno:LineSpacing`) | nút ▾ | thay bằng menu Giãn dòng ▾ ở trên |
| Hướng văn bản | nút thường | menu Hướng văn bản ▾ (`btnHstHomeTextDirectionMenu`: Trái sang phải, Trên xuống dưới) |
| Căn chữ lên trên / giữa / xuống dưới | 3 nút | menu Căn chữ ▾ (`btnHstHomeAlignTextMenu`) |
| Sắp xếp (`.uno:ObjectPosition`) | nút nhỏ | menu lớn Sắp xếp ▾ (`btnHstHomeArrangeMenu`: Lên trên cùng, Tiến lên, Lùi xuống, Xuống dưới cùng, Gộp nhóm, Hủy nhóm, Xoay) |
| Căn chỉnh | nút nhỏ | nút lớn có ▾ |
| Hình dạng ▾, Hộp văn bản, Đường, Đường nối ▾, Khung thoại | không có ở Trang đầu | nhóm mới Hình (`gdHomeHstShapes`) |
| Kiểu (`.uno:DesignerDialog`), Bóng (`.uno:FillShadow`) | không có | nhóm Kiểu hình (`gdHomeDrawing`): nút lớn Kiểu hình + Tô màu ▾, Viền ▾, Bóng |

## Chèn

| Lệnh | Trước | Sau |
|---|---|---|
| Ảnh, Bộ sưu tập (nhóm Hình ảnh), Âm thanh và video (nhóm Đa phương tiện) | 3 nhóm | gộp vào Minh họa (`gdInsertDrawingObjects`); bỏ `gdInsertGraphic`, `gdInsertMedia` |
| Chữ nghệ thuật | nhóm riêng | nút lớn trong nhóm Văn bản; bỏ `gdInsertFontwork` |
| Dạng chữ nghệ thuật, Cùng độ cao, Canh lề, Giãn cách ký tự (chữ nghệ thuật) | thẻ Chèn | thẻ ngữ cảnh Định dạng hình dạng, nhóm mới `gdDrawHstFontwork` |
| Bảng | nút thường | nút có ▾ (lưới chọn bảng) |
| Công thức, Ký hiệu | Ký hiệu trước | Công thức trước như hình mẫu |

## Sắp xếp, Trang, Xem lại, Xem, Trợ giúp, Phần mở rộng

- Sắp xếp: Phân phối ▾ chuyển từ Gộp hình sang nhóm Sắp xếp; Lật dọc, Lật ngang thành nút riêng trong Xoay và lật (vẫn có trong menu Xoay ▾).
- Trang: thứ tự nhóm Thứ tự là Lên trang, Xuống trang, Đổi tên trang.
- Các thẻ khác: không thêm, không bỏ lệnh; chỉ đổi cách xếp (nút lớn + cột nút nhỏ có nhãn).

## KeyTip bị ảnh hưởng (Lead sinh lại ở P9)

`sdraw/HomeLabel`: LineSpacing K → `btnHstHomeLineSpacingMenu`, ObjectPosition G → `btnHstHomeArrangeMenu`,
TextdirectionTopToBottom AX → `btnHstHomeTextDirectionMenu`, CellVertTop AT → `btnHstHomeAlignTextMenu`.
Đề xuất chữ mới: xem `p7-draw-report.md`.
