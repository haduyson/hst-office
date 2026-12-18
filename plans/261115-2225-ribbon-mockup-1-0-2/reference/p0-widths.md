# P0: bề rộng nhóm đo thật (Linux gtk3, Xvfb, 96 DPI) so với hình mẫu

> **Tóm tắt P0 (Lead, 16/11 00:30).** Đây là số đo **nền batch5**: gói rc 3f3a7555, chưa có P2/P3/P7, đo trên Linux gtk3 dưới Xvfb, 96 DPI.
> Bộ đầy đủ: `p0-widths-baseline-linux.json` (778 hàng; 664 hàng quét 1920→1100 bước 10 cho Trang đầu và Chèn của 4 ứng dụng).
> - Writer Trang đầu ở L rộng 1984 px; hình mẫu 1657 (+327). Phần lệch chính: Phông chữ +137 (ô phông/cỡ, P3), Kiểu 664 px ở mọi bậc (thư viện không co theo bậc, P3), Chỉnh sửa +65 (P2/P7), Đoạn văn +36.
> - Writer Chèn ở L rộng 1660 px; hình mẫu 1335 (+325). Văn bản +127, Trang +53, Đầu/chân trang +56.
> - Bậc M rộng hơn L ở Bảng tạm, Minh họa, Văn bản: nút lớn đứng một mình biến thành nút M một dòng. P2 đã sửa (giữ L tại M).
> - Nút nhóm thu C quá rộng (Đầu/chân trang 180 px): đã sửa bằng patch 423a (FoldedButtonSize của P2).
> - Nhiều nhóm có L = M = S (không co), ví dụ Phông chữ, Đoạn văn, Kiểu. Chuỗi chỉ hiệu quả sau P2/P3/P7.
> - Windows: dời sang P9 (cần MSI có dump-widths). Số đo lại sau P2/P3/P7 sẽ chạy ở P9 bằng cùng công cụ: `/data/hst-agents/rm102/p0/p0-measure.py`, `p0-parse.py`, `p0-report.py`.


Nguồn: `widths-baseline-linux.json` (gói rc 3f3a7555 + overlay `hst-ribbon-dump-widths.patch`). Bề rộng tính bằng px, đã gồm khoảng cách hộp trước mỗi nhóm trừ nhóm đầu. L/M/S/C = lớn / vừa / nhỏ / nút "Tên ▾".
 Thư viện: bề rộng thật, không tính ô dự trữ của batch5.

## Writer ▸ Trang đầu (hộp `pmhbHome`)

| Nhóm | Thật L/M/S/C | Mẫu L/M/S/C | Chênh L | Ghi chú |
|---|---|---|---|---|
| gdHomeClipboard | 211/284/114/93 | 195/–/76/86 | +16 | M rộng hơn L |
| gdHomeFont | 431/431/431/101 | 294/–/–/92 | +137 | L=M=S (không co) |
| gdHomeParagraph | 293/293/293/92 | 257/–/143/85 | +36 | L=M=S (không co) |
| gdHomeStyle | 664/664/664/61 | 602/410/314/56 | +62 | L=M=S (không co) |
| gdHomeHstEditing | 153/153/100/95 | 88/–/69/88 | +65 |  |
| gdHomeHstVietnamese | 232/232/110/106 | 221/152/80/99 | +11 |  |

## Writer ▸ Chèn (hộp `pmhbInsert`)

| Nhóm | Thật L/M/S/C | Mẫu L/M/S/C | Chênh L | Ghi chú |
|---|---|---|---|---|
| gdInsertPage | 147/147/79/70 | 94/100/44/63 | +53 |  |
| gdInsertTables | 61/61/54/66 | 50/–/–/60 | +11 | nút C rộng hơn bậc nhỏ nhất |
| gdInsertGraphic | 326/364/162/92 | 290/292/114/84 | +36 | M rộng hơn L |
| gdInsertReferences | 206/206/115/82 | 186/135/56/75 | +20 |  |
| gdInsertComments | 73/73/63/92 | 66/–/–/85 | +7 | nút C rộng hơn bậc nhỏ nhất |
| gdInsertHeaderFooter | 214/214/152/180 | 158/149/–/104 | +56 | nút C rộng hơn bậc nhỏ nhất |
| gdInsertText | 494/587/169/84 | 367/–/202/77 | +127 | M rộng hơn L |
| gdInsertSymbols | 139/139/90/79 | 122/126/53/72 | +17 |  |

## Mọi thẻ ở 1920 px: tổng L (mọi nhóm lớn) so với chỗ có

| Ứng dụng | Thẻ | Hộp | Chỗ có | Tổng L | Tổng S | Bậc batch5 chọn |
|---|---|---|---|---|---|---|
| writer | Trang đầu | pmhbHome | 1533 | 1984 | 1712 | LLLCLL |
| writer | Chèn | pmhbInsert | 1533 | 1660 | 884 | LLLLLLSL |
| writer | Thiết kế | pmhbDesign Tab | 1533 | 392 | 226 | LL |
| writer | Bố cục | pmhbLayout | 1533 | 1489 | 970 | LLL |
| writer | Tham khảo | pmhbReferences | 1533 | 1042 | 488 | LLLL |
| writer | Gửi thư | pmhbMailings Tab | 1533 | 1051 | 1051 | LLLLL |
| writer | Xem lại | pmhbReview | 1533 | 1603 | 844 | LLSLLLLL |
| writer | Xem | pmhbView | 1533 | 1267 | 535 | LLLLL |
| writer | Phần mở rộng | pmhbExtension | 1533 | 1102 | 615 | LLLLL |
| calc | Trang đầu | pmhbHome | 1533 | 2025 | 1591 | LSSLSSC |
| calc | Chèn | pmhbInsert | 1533 | 1400 | 646 | LLLLLLL |
| calc | Bố trí trang | pmhbLayout | 1533 | 1242 | 841 | LLLL |
| calc | Công thức | pmhbFunctions | 1533 | 1338 | 894 | LLLL |
| calc | Dữ liệu | pmhbData | 1533 | 1423 | 828 | LLLLLL |
| calc | Xem lại | pmhbReview | 1533 | 1480 | 614 | LLLLL |
| calc | Xem | pmhbView | 1533 | 1410 | 589 | LLLL |
| calc | Phần mở rộng | pmhbExtension | 1533 | 1434 | 1434 | LLLLLLLL |
| impress | Trang đầu | pmhbHome | 1533 | 1612 | 1201 | LLLLSL |
| impress | Chèn | pmhbInsert | 1533 | 1439 | 911 | LLLLLLLLL |
| impress | Thiết kế | pmhbDesign | 1533 | 1046 | 848 | LL |
| impress | Chuyển tiếp | pmhbTransitions | 1533 | 898 | 788 | LL |
| impress | Hiệu ứng | pmhbAnimations | 1533 | 549 | 549 | L |
| impress | Trình chiếu | pmhbSlideShow | 1533 | 462 | 185 | LL |
| impress | Xem lại | pmhbReview | 1533 | 1128 | 677 | LLLLL |
| impress | Xem | pmhbView | 1533 | 1682 | 925 | LLLLSLS |
| impress | Phần mở rộng | pmhbExtension | 1533 | 627 | 387 | LLLLL |
| draw | Trang đầu | pmhbHome | 1533 | 1588 | 1088 | LLLLSL |
| draw | Chèn | pmhbInsert | 1533 | 1251 | 860 | LLLLLLLLLL |
| draw | Sắp xếp | pmhbArrange | 1533 | 912 | 574 | LLLL |
| draw | Trang | pmhbPage | 1533 | 836 | 411 | LLLL |
| draw | PDF | pmhbExport | 1533 | 429 | 258 | LLL |
| draw | Xem lại | pmhbReview | 1533 | 1138 | 687 | LLLLL |
| draw | Xem | pmhbView | 1533 | 1195 | 763 | LLLLLL |
| draw | Phần mở rộng | pmhbExtension | 1533 | 627 | 387 | LLLLL |
