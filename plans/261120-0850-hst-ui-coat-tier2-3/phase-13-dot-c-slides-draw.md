# Phase 13 — Đợt C: Slides/Draw và hộp thoại hình vẽ

Executor: **Codex Sol** — đợt nhỏ, `.ui` của sd/cui (hình vẽ), tách tệp với các đợt Claude; Sol dùng cho phần cần suy luận hơn (vị trí/kích thước có ô số liên kết). Rà chéo: Claude worker.
Phụ thuộc: 10 đã gộp; danh sách đợt C được duyệt. Ước lượng: 2 ngày (~10–14 hộp thoại).

## Quy trình
Như "Quy trình chung cho mọi đợt 11–14" trong [phase 11](phase-11-dot-a-writer.md).

## Phạm vi (sơ bộ)
Vị trí và kích thước (Vị trí, Xoay, Nghiêng), Đường, Chèn trang chiếu từ tệp, Thiết lập trình chiếu, Lưới bắt/Đường gióng, Fontwork, Thuộc tính trang chiếu (đã có hst-dlg-slide-properties; trang `page` là của cui), Đầu/chân trang chiếu, Bố cục ảnh (Photo Album) nếu đủ điểm. Panel Chuyển cảnh/Hoạt hình chỉ khi chủ dự án cho tính panel (D10).

## Tệp sở hữu
- `.ui` (24 tệp; danh sách chính xác của phase 09 cho các hộp thoại đợt C trong [dialog-list.md](dialog-list.md), sinh từ `reports/dialog-inventory.json` — đổi danh sách thì sinh lại; trang dùng chung chỉ đợt sở hữu sửa, đợt khác chụp và báo):
  - `cui/uiconfig/ui/{areadialog,bulletandposition,formatcellsdialog,linedialog,lineendstabpage,linestyletabpage,linetabpage,newtabledialog,positionsizedialog,possizetabpage,rotationtabpage,shadowtabpage,slantcornertabpage,swpossizepage}.ui`
  - `sd/uiconfig/sdraw/ui/{bulletsandnumbering,copydlg,drawchardialog,drawpagedialog,drawparadialog,paranumberingtab}.ui`
  - `sd/uiconfig/simpress/ui/{interactiondialog,interactionpage,presentationdialog}.ui`
  - `svx/uiconfig/ui/fontworkgallerydialog.ui`
- `.cxx` chỉ khi cần (`cui/source/tabpages/transfrm.cxx`), liệt kê trong báo cáo.
- `tests/runtime/data/dialog-layout-c.json`
- Patch: `patches/libreoffice/hst-ui-coat-dialogs-c.patch`
- Không sửa `borderpage.ui`/`areatabpage.ui`/`paraindentspacing.ui` (đợt A) dù Slides dùng.

## Kiểm tra
- Đỏ/xanh `hst_dialog_layout_check.py`; gla11y; launcher Slides/Draw (Bản vẽ, Đối tượng vẽ, Xoay và lật) mở đúng thẻ (`check-ribbon-launchers.py`); UITest sd liên quan đạt.

## Rủi ro
| Rủi ro | K × T | Giảm thiểu |
|---|---|---|
| Ô số vị trí/kích thước liên kết (giữ tỉ lệ) bị đổi thứ tự Tab | Thấp × Trung bình | Kiểm thứ tự Tab bằng a11y trước/sau |
| Panel trong phạm vi làm phình đợt | Trung bình × Thấp | D10 mặc định: không |

## Hoàn tác
Revert `hst-ui-coat-dialogs-c.patch`.

## Ghi chú từ phase 10 (S0, 20/11 12:15)
- Sau khi nới khoảng cách, trên Linux gtk3 @100 % Đoạn văn Slides (700 px) và Thiết lập trình chiếu (presentationdialog.ui, 691 px) vượt 1366×768 Đợt này PHẢI đưa về vừa 1366×768 trước phase 15 (D2 là cổng cứng; phase 10 tạm chấp nhận vượt vì chưa phát hành).
