# Batch 2 screenshots (rc/1.0.2-batch2 @ cac9177, local Linux build)

Build: `/data/hst-office-build/out/rc_1.0.2-batch2-cac9177cb5/HSTOffice_1.0.1_Linux_x86-64.deb` (SHA256 OK).
Setup: Xvfb, gtk3, vi_VN, fresh profile per app, window 1485×900 unless the name says otherwise, 13/11/2026.
Not fixed here: everything under "Looks wrong" is noted for review only.

## HST Draw (new: ribbon by default)

| File | What it shows |
|---|---|
| draw-before-main-1485.png | Before: main build, classic menus and toolbars, no ribbon |
| draw-01-trang-dau.png … draw-09-phan-mo-rong.png | Every tab: Trang đầu, Chèn, Sắp xếp, Trang, Xuất/PDF, Xem lại, Xem, Trợ giúp, Phần mở rộng |
| draw-keytips-alt.png | Alt key tips on every tab (F H N A P B R W Y2 X) and Q for search |
| draw-search-alt-q.png | Alt+Q "xoay" finds "Hình ▸ Xoay" and the text rotation command |
| draw-1100-banner-compact.png | 1100 px: banner compact (160 px), Bản vẽ becomes its button, search box shrinks |
| draw-existing-profile-start.png | A profile created by the main build (classic Draw) opens in the ribbon, menu bar hidden |
| draw-1485-view-menu-open.png | Menu bar shown with the toggle; View menu has "Thanh trình đơn" after "Giao diện người dùng" |

Facts (`draw-facts-*.json`):
- fresh and existing profile both: menu bar hidden;
- tabs in order: Tệp tin, Trang đầu, Chèn, Sắp xếp, Trang, Xuất/PDF, Xem lại, Xem, Trợ giúp, Phần mở rộng;
- banner 260×75 at 1485, 160 px wide at 1100.

## Writer, Sheets, Slides (shared items of the batch)

| File | What it shows |
|---|---|
| writer/calc/impress-1485-home.png | Tab rows in sentence case ("Bố trí trang", …), Home tab, banner |
| writer/calc/impress-1100-home.png | 1100 px: compact banner, search box as a magnifier |
| writer/calc/impress-1485-help-tab.png | Help tab shows its whole group; no lone "Trợ giúp ▾" |
| writer/calc/impress-1485-hamburger-menu.png | "≡": "Thanh trình đơn" first (checkbox); no Mới / Gần đây / Đóng / UI chooser / toolbars |
| writer/calc/impress-1485-view-menu-open.png | Menu bar shown with the toggle; View menu has "Thanh trình đơn", checked |
| writer-1485-insert.png, writer-1366-insert.png | Writer Insert at 1485 and 1366 px |

## Looks wrong (noted, not fixed)

1. **Help tab, all apps:** "Báo lỗi" and "Kiểm tra cập nhật" have no icon; "Kiểm tra trợ năng" (Xem lại) neither.
2. **Writer Insert:**
   - A "Phần mở rộng" group (extension manager) sits in Chèn.
   - A stray small "▾" is at the right end at 1485 px.
   - "Minh họa" is already collapsed at 1485 px.
3. **Media button reads "Nhạc"** (Writer and Draw Chèn ▸ Đa phương tiện). It inserts audio and video, so "Âm thanh và video" would fit; this is a shared command label.
4. **Menu casing leftovers:**
   - "Thanh Trạng thái" in every View menu.
   - "Lưới và Đường trợ giúp" in Sheets, Slides and Draw; Writer has "Lưới và đường gióng".
5. **Draw labels (shared strings):**
   - The master view button reads "Chủ" (Xem tab and View menu); "Dời" in Draw's View menu is unclear.
   - Draw Phần mở rộng shows "Văn bản hành chính" (creates a Writer document), as Slides does.
6. **Draw Chèn at 1485 px:**
   - Văn bản, Trường, Chữ nghệ thuật and Ký hiệu collapse to "▾" buttons.
   - There is empty space before the one-button "Đa phương tiện" group: its caption is wider than its button.
7. **Sheets Home at 1100 px** shows the "»" overflow (Chỉnh sửa folded).
8. **Writer Home:**
   - The style gallery item "Kiểu dáng đoạn văn mặc định" wraps onto 3 lines.
   - Times New Roman shows the missing-font warning (this Xvfb host has no TNR; not a product issue).
9. **F10 / Alt keys:** with the menu bar shown, F10 sent with xdotool did not open the first menu in this headless run. The View menus above were opened by clicking. Worth a manual check of the Alt/F10 change on a real desktop.
