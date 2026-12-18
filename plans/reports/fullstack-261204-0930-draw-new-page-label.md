# HST Draw: nút "Trang mới" trên tab Trang (1.0.5)

Ngày 04/12/2026 (Asia/Saigon). Nhánh `fix/draw-new-page-label-1.0.5`, tạo từ `origin/rc/1.0.5-test` @a36fab3f, đã đẩy
lên origin. Không gộp vào rc, không đổi VERSION, không gửi build-queue, không build MSI.

## Kết quả

- Trong HST Draw, nút đầu tiên của tab Trang (nhóm Trang) giờ ghi **Trang mới**. Tooltip của nút có tiêu đề đậm
  "Trang mới", dòng mô tả bên dưới giữ nguyên "Thêm trang mới sau trang hiện tại.".
- HST Slides không đổi: các nút "Trang chiếu mới" ở tab Trang đầu và tab Chèn đã có nhãn riêng (TabbedImpress), còn
  nhãn lệnh dùng chung `.uno:InsertPage` vẫn là "Trang chiếu mới".
- Sửa thêm một chỗ chắc chắn thuộc Draw: tooltip nút Liên kết (Chèn > Liên kết) của Draw mượn câu của Slides "Liên
  kết tới trang web, tệp hoặc trang chiếu khác." Giờ Draw có câu riêng: "Liên kết tới trang web, tệp hoặc trang
  khác."

## Nguyên nhân

Draw và Slides dùng chung nhãn của lệnh `.uno:InsertPage` (DrawImpressCommands.xcu). Năm 1.0.2,
`l10n/vi-overrides.jsonl` đổi nhãn đó thành "Trang chiếu mới" để khớp thiết kế ribbon Slides; nút của Draw không có
nhãn riêng nên hiện theo. Dữ liệu thiết kế v3 (`data/ribbon/ribbon-v3.json`, app draw) vốn đã ghi "Trang mới", nên
dữ liệu không phải sửa; chỉ bản build chưa khớp.

## Thay đổi

- `patches/libreoffice/hst-draw-new-page-label.patch` (mới, nối cuối `series`). Patch chỉ sửa
  `sd/uiconfig/sdraw/ui/notebookbar.ui` và `translations/source/vi/sd/messages.po`:
  - `btnPageInsertPage` có thêm `hst-ribbon-label` "New Page" (chỉ đổi chữ trên ribbon, giống các nút đã đổi tên
    khác) và `tooltip-text` "New Page" (context `TabbedDraw|hstRibbonLabel`). Draw không gán phím tắt cho
    InsertPage (Ctrl+M chỉ có trong Slides), nên tiêu đề tooltip không mất phần phím tắt nào.
  - `btnInsertHyperlinkDialog` dùng `hst-ribbon-description` mới, context `TabbedDraw|hstRibbonDescription`.
  - Hai mục po để trống msgstr; `l10n/vi-overrides.jsonl` điền khi build, theo cách các patch ribbon trước đã làm.
- `l10n/vi-overrides.jsonl`: thêm 2 dòng ("Trang mới", câu Liên kết của Draw).
- `scripts/patches/check-ribbon-v3-parity.py`: thêm patch mới vào `LATER_PATCHES`. Nếu không thêm, bộ kiểm không
  đảo ngược được `hst-ribbon-v3-ui.patch`, vì patch mới sửa một dòng nằm trong ngữ cảnh của nó. Bản 1.0.5 của
  hst-autocorrect-ribbon-switch.patch đã làm đúng như vậy.
- `tests/unit/test_draw_new_page_label_patch.py` (mới, 7 test): kiểm patch nằm sau hst-ribbon-v3-ui/mockup-draw,
  chỉ sửa tệp của Draw, đặt nhãn và tooltip đúng nút, câu Liên kết, bản dịch trong overrides, nhãn lệnh dùng chung
  và nút Slides vẫn là "Trang chiếu mới", và thiết kế v3 ghi Draw "Trang mới" / Slides "Trang chiếu mới".

Không sửa patch cũ nào. Không đổi `tooltip-descriptions.json` / `app_titles`, vì bảng đó sinh ra
`hst-ribbon-tooltip-descriptions.patch` (patch đã đóng), và test_ribbon_tooltips đòi dữ liệu với patch phải khớp nhau.

## Kiểm tra

- Dựng cây tạm từ tarball gốc 26.8.3.1 (chỉ 4 tệp notebookbar.ui và vi sd/messages.po, áp toàn bộ series): mọi patch
  áp sạch, kể cả patch mới.
- `ribbon_v3_tree_check` trước và sau patch: 0 vấn đề, tổng 83 tab / 338 nhóm / 1.640 lệnh (giữ nguyên).
- `check-ribbon-v3-parity.py --tree`: 0 vấn đề (trước khi thêm vào LATER_PATCHES thì báo không đảo ngược được, đã
  sửa).
- gla11y (đúng tham số của UIConfig.mk, áp sdraw.suppr) cho notebookbar.ui của Draw: 0 lỗi fatal mới, 0 cảnh báo
  mới. Suppression `btnPageInsertPage button-no-label` giờ không còn dùng đến, vì nút đã có tooltip; đây chỉ là
  thông báo, giống 34 suppression không dùng có sẵn.
- XML hợp lệ (lxml).
- `scripts/l10n/check-access-keys.py --strict`: 0 vấn đề. `check-keytips-parity.py`, `check-source-lock.py`,
  `check-branding.py`: OK.
- Toàn bộ `tests/unit`: xem mục "Unit test".

## Rà soát các chỗ "trang chiếu" khác mà người dùng Draw thấy

Cách rà: lấy mọi lệnh của menu Draw (menubar.xml), menu chuột phải (sdraw/popupmenu/*.xml) và ribbon Draw, tra nhãn
tiếng Việt (UI.po sau series, rồi l10n/vi/*.jsonl, rồi vi-overrides), cùng mọi chuỗi dịch của notebookbar.ui Draw
và câu tooltip Draw (`tooltip-descriptions.json`), tìm "trang chiếu" / "trình chiếu" / "slide".

Đã sửa (chắc chắn chỉ thuộc Draw):
1. Nút Trang mới trên tab Trang: nhãn và tiêu đề tooltip.
2. Tooltip nút Liên kết (Chèn): "trang chiếu khác" thành "trang khác".

Chưa sửa, vì đều do nhãn lệnh `.uno:InsertPage` dùng chung với Slides. Muốn sửa phải đổi nhãn lệnh chung, việc đó ảnh
hưởng Slides nên cần chủ dự án quyết:
3. Menu Draw **Trang → "Trang chiếu mới"** (menubar.xml).
4. Menu chuột phải ở ngăn trang và thẻ trang của Draw (page.xml, pagepane.xml, pagepanenosel.xml, pagetab.xml):
   mục "Trang chiếu mới".
5. Tìm tính năng (Alt+Q) trong Draw: gợi ý mặc định của Draw (FeatureSearch.xcu, nút `draw`) và kết quả tìm vẫn hiện
   nhãn lệnh "Trang chiếu mới". Từ khóa ("trang mới thêm trang new page") đã có sẵn và đúng, không cần sửa.
6. Hàng lệnh nhanh của ribbon thu gọn (Ctrl+F1), tab Trang của Draw (`quick-rows.json`, pmhbPage): nút
   InsertPage hiện tooltip theo nhãn lệnh "Trang chiếu mới".

Cách sửa gợi ý cho 3–6: trả nhãn chung `.uno:InsertPage` về "Trang mới" (bản dịch gốc của LibreOffice, nghĩa đúng
với "New Page"). Sau đó giữ Slides bằng cách: thêm `app_titles.impress[".uno:InsertPage"]` = "Trang chiếu mới" cho
tooltip (patch mới sửa bảng HstRibbonTitles), và kiểm hàng lệnh nhanh Home/Insert của Slides (row3, row42) cùng kết
quả Tìm tính năng trong Slides (Slides có `.uno:InsertSlide` "Trang chiếu mới" riêng). Menu của Slides dùng
`.uno:InsertSlide` nên không bị ảnh hưởng.

Không thấy vấn đề ở: thanh bên Draw (panel "Trang", vì LibreOffice tự đổi tiêu đề theo Draw/Impress), các câu tooltip
khác của Draw, và KeyTip (`keytips-office-parity.json` không có chữ KeyTip cố định nào cho InsertPage của Draw, cũng không ghi
nhãn "trang chiếu" cho Draw).

## Unit test

- `tests/unit/test_draw_new_page_label_patch.py`: 7/7 OK.
- Toàn bộ `tests/unit` (3.539 test): 4 failure, 2 error. Cả 6 đều không liên quan đến thay đổi này:
  - 5 cái cũng hỏng y hệt trên `origin/rc/1.0.5-test` khi chưa có commit này (đã chạy so sánh trên worktree tạm, đã
    xóa): test_hst_icon_frame_set (calibration), test_crash_handler_bounded_flush, test_crash_recovery_ui_watchdog,
    test_light_appearance_default, test_pdf_pages_images_patch. Đây là các test "patch phải đứng cuối series /
    patch sau không được sửa lại tệp X", đã sai từ trước vì các patch 1.0.5 khác được nối thêm vào sau.
  - `test_pdf_open.test_the_hold_refuses_termination` chỉ lỗi khi chạy cả bộ (TypeError trong assertRaises do thứ
    tự nạp module); chạy riêng thì 12/12 OK. Commit này không thêm mã Python nào mà test đó dùng.
- Không có test hiện có nào hỏng vì thêm `hst-draw-new-page-label.patch` vào cuối series.

## Dọn dẹp

Đã xóa worktree `/home/wt/draw-new-page-label-105`. Cây tạm nằm trong scratchpad của phiên. Không khởi động tiến trình
nền nào ngoài lượt chạy unit test (đã kết thúc).

## Câu hỏi còn mở

1. Có trả nhãn chung `.uno:InsertPage` về "Trang mới" để sửa các mục 3–6 (menu Trang, menu chuột phải, Tìm tính
   năng, hàng lệnh nhanh của Draw) không? Việc này chạm vào Slides nên cần chủ dự án quyết và cần thử trên bản build.
2. Mới kiểm tĩnh (patch, gla11y, bộ kiểm v3), chưa xem trên bản build thật. Nên xem lại tab Trang của Draw (nhãn và
   tooltip) khi có build chung của rc/1.0.5.

Status: DONE_WITH_CONCERNS
