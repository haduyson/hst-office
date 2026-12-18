# P7 Writer: lệnh bỏ, thêm, dời trên thanh công cụ Writer

Người ghi: P7 Writer (fullstack-developer). Ngày 16/11/2026 (Asia/Saigon). Nhánh `rm102/p7-writer`, patch `hst-ribbon-mockup-writer.patch`.
Tệp này để Lead sinh lại KeyTip ở P9.

## Trang đầu ▸ Phông chữ

| Thay đổi | Lệnh / id | KeyTip tham chiếu | Việc cho Lead |
|---|---|---|---|
| Bỏ nút trơn Đổ bóng | `.uno:Shadowed` (`btnHomeShadowed`) | FT ("Text Effects and Typography") | không còn là nút trên thẻ |
| Thêm nút menu nhỏ "Hiệu ứng chữ ▾" (quyết định chủ sở hữu 15/11) | `btnHstHomeTextEffectsMenu:Menu HstHomeTextEffects`; menu: `.uno:Shadowed`, `.uno:OutlineFont`, `.uno:SmallCaps` | FT | thêm `"btnHstHomeTextEffectsMenu": ["FT", "Text Effects and Typography"]` vào `MENUS["swriter"]["HomeLabel"]` của `scripts/ribbon/build-keytips-parity.py`, bỏ khóa `Shadowed` của swriter/HomeLabel, sinh lại `keytips-office-parity.json` và `HstKeyTipOffice.hxx`. Chữ cái FT giữ nguyên. |

Chữ nổi / Chữ chìm không có trong menu: Writer không có lệnh UNO riêng (chỉ thuộc tính `CharacterRelief` trong hộp thoại Phông chữ).

`check-keytips-parity.py --tree` trên cây có patch báo 0 lỗi, nhưng bộ kiểm không bắt việc FT mất đích. Cho tới khi Lead sinh lại, Alt,H,F,T không có nút để nhảy tới.

## Trang đầu ▸ Đoạn văn (D5)

| Bỏ khỏi thẻ | Lệnh | KeyTip tham chiếu | Còn ở đâu |
|---|---|---|---|
| Trái sang phải | `.uno:ParaLeftToRight` | không có | hộp thoại Đoạn văn ↘, Alt+Q |
| Phải sang trái | `.uno:ParaRightToLeft` | không có | hộp thoại Đoạn văn ↘, Alt+Q |
| Tăng khoảng cách đoạn | `.uno:ParaspaceIncrease` | không có | menu Giãn dòng ▾, hộp thoại, Alt+Q |
| Giảm khoảng cách đoạn | `.uno:ParaspaceDecrease` | không có | menu Giãn dòng ▾, hộp thoại, Alt+Q |

Không mất KeyTip nào: bốn lệnh này không có trong `keytips-office-parity.json`.

Toolbox đổi id (lệnh và id nút giữ nguyên, KeyTip theo lệnh nên không đổi): `bxHomeAlignment` thành `bxHomeAlign`, `bxHomeIndentation` thành `bxHomeIndent`
cộng `bxHomeHanging`, `bxHomeSpacing` thành `bxHomeLineSpacing`, `bxHomeColorAndCode` tách thành `bxHomeShading`, `bxHstBorders`, `bxHstSort`, `bxHomeMarks`;
`bxHomeOrientation` bỏ.

## Dời chỗ, không đổi lệnh

- Bảng tạm: Sao chép định dạng thành nút nhỏ có nhãn (cột Cắt, Sao chép).
- Chỉnh sửa: Chọn thành nút menu nhỏ có nhãn ở hàng 3.
- Chèn ▸ Văn bản: Chữ nghệ thuật thành nút lớn; Đối tượng thành nút nhỏ có nhãn.

Các thẻ khác của Writer không đổi lệnh.
