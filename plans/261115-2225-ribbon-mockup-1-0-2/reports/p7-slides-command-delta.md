# P7 Slides: lệnh thêm, bỏ, chuyển chỗ (Impress, `sd/uiconfig/simpress/ui/notebookbar.ui`)

Nhánh `rm102/p7-slides`, patch `hst-ribbon-mockup-impress.patch`. Danh sách này dành cho Lead khi sinh lại KeyTip ở P9.

## Thêm

| Thẻ ▸ nhóm | Lệnh / widget | Ghi chú |
|---|---|---|
| Trang đầu ▸ Trang chiếu | `.uno:DuplicatePage` (`btnHstHomeDuplicatePage`), nhãn "Nhân đôi" | không có KeyTip tham chiếu |
| Trang đầu ▸ Trang chiếu | `.uno:DeletePage` (`btnHstHomeDeletePage`), nhãn "Xóa" | không có KeyTip tham chiếu |
| Trang đầu ▸ Bố cục (nhóm mới `gdHomeHstLayouts`) | `.uno:AssignLayout` (chuyển từ nhóm Trang chiếu) | KeyTip L giữ nguyên |
| Trang đầu ▸ Bản vẽ | menu `btnHstHomeArrangeMenu` "Sắp xếp ▾": BringToFront, ObjectForwardOne, ObjectBackOne, SendToBack, ObjectAlignLeft, AlignCenter, ObjectAlignRight, AlignUp, AlignMiddle, AlignDown, FormatGroup, FormatUngroup | **cần MENU_KEYS: G** |
| Trang đầu ▸ Đoạn văn | menu `btnHstHomeAlignTextMenu` "Căn chữ ▾": CellVertTop, CellVertCenter, CellVertBottom | **cần MENU_KEYS: AT** |
| Trang đầu ▸ Phông chữ | `.uno:Shadowed` hiện ra (trước đây có nhưng ẩn) | KeyTip 5 giữ |

## Bỏ khỏi thẻ

| Thẻ ▸ nhóm | Lệnh | Còn ở |
|---|---|---|
| Trang đầu ▸ Bảng tạm | `.uno:PasteSpecial` (nút riêng) | menu Dán ▾, Ctrl+Alt+V |
| Trang đầu ▸ Đoạn văn | `.uno:HangingIndent`, `.uno:ParaLeftToRight`, `.uno:ParaRightToLeft`, `.uno:ParaspaceIncrease`, `.uno:ParaspaceDecrease` | menu Định dạng, thanh bên, hộp thoại Đoạn văn |
| Trang đầu ▸ Bản vẽ | `.uno:ObjectPosition`, `.uno:ObjectAlign` (nút riêng) | các mục trong menu Sắp xếp ▾ |
| Trang đầu ▸ Đoạn văn | 3 nút CellVert* riêng | menu Căn chữ ▾ |
| Trang đầu ▸ Đoạn văn | `.uno:TextdirectionTopToBottom` (Hướng chữ; KeyTip AX) | thanh Vẽ/Định dạng khi bật hỗ trợ ngôn ngữ Á Đông; lệnh bị tắt nếu chưa bật |
| Chèn ▸ Văn bản | `.uno:VerticalText`, `.uno:FontworkShapeType`, `.uno:FontworkSameLetterHeights`, `.uno:FontworkAlignmentFloater`, `.uno:FontworkCharacterSpacingFloater` | thanh Fontwork khi chọn chữ nghệ thuật; chữ dọc ở thanh Vẽ (khi bật tiếng Á Đông) |

## Chuyển chỗ

- Sao chép định dạng: từ Phông chữ sang Bảng tạm (KeyTip FP giữ nguyên).
- Đổi chữ hoa/thường và Xóa định dạng: lên hàng 1 của Phông chữ (KeyTip 7 và E giữ nguyên).
- Chèn ▸ Ký hiệu: Đối tượng công thức đứng trước Ký hiệu.
- Chèn ▸ Văn bản: thứ tự Hộp văn bản, Đầu trang và chân trang, Chữ nghệ thuật, Ngày giờ, Số trang chiếu, Đối tượng khác; tất cả là nút lớn.

## KeyTip cần sinh lại

`scripts/ribbon/build-keytips-parity.py`, thêm vào `MENU_KEYS`:

```python
"simpress": {"HomeLabel": {"btnHstHomeArrangeMenu": ["G", "Arrange"], "btnHstHomeAlignTextMenu": ["AT", "Align Text"]}},
```

Bảng sinh lại cũng không còn `TextdirectionTopToBottom` (AX). Khi chưa sinh lại, `check-keytips-parity.py --tree` báo đúng 3 lỗi: ObjectPosition (G), CellVertTop (AT) và TextdirectionTopToBottom (AX) không còn nút đích.
