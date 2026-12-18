# P7 Draw: thanh công cụ HST Draw theo hình mẫu đã duyệt (báo cáo)

Ngày 16/11/2026 (Asia/Saigon). Nhánh `rm102/p7-draw` tách từ `feat/ribbon-mockup-102` @870738b6, commit **107c9eb5**, đã push, chưa merge.
Worktree `/home/wt-rm102-p7-draw`. Patch mới `patches/libreoffice/hst-ribbon-mockup-draw.patch`, nối cuối `series` (Lead chốt vị trí 431).
Hình mẫu dùng: `mockup-sheets-slides-draw/hinh-mau-draw.html` bản 02:15–02:17, chụp lại bằng `src-draw/render.py`
(ảnh ở `scratchpad/rm102-p7-draw/mock/`; ảnh trong `src-draw/shots/` là bản 23:46 cũ).

## Kết quả

Phần `.ui` của Draw đã làm theo hình mẫu trên mọi thẻ và đã kiểm tĩnh. Bản dựng `--modules sd`: xem mục Kiểm.

Patch sửa 3 tệp, mọi hunk tính trên cây đã áp series tới `hst-ribbon-mockup-root-margins.patch`:
- `sd/uiconfig/sdraw/ui/notebookbar.ui` (chỉ tệp của Draw; không đụng `simpress`);
- `solenv/sanitizers/ui/modules/sdraw.suppr`: 29 mục menu mới lấy nhãn từ lệnh (như các menu HST sẵn có), 16 nút đổi lớp hoặc nút mới;
- `translations/source/vi/sd/messages.po`: 10 msgid mới, msgstr rỗng, chèn sau mục `TabbedDraw|labelPageOrder` (giữa tệp, để không đụng hunk cuối tệp của Slides).
Bản dịch: 10 dòng cuối `l10n/vi-overrides.jsonl`.

## Đã làm (theo yêu cầu đã duyệt)

| Yêu cầu | Cách làm |
|---|---|
| Hộp gốc start 4, còn lại 0 | đã có trong `hst-ribbon-mockup-root-margins.patch` của Lead (`box1` 4/0/0/0), không sửa thêm; kiểm trên cây fresh |
| "Sửa PDF" đứng đầu thẻ PDF | nhóm `gdExportHstPdfEdit` (Hộp văn bản, Ảnh, Che thông tin lớn) đứng đầu `pmhbExport`; rời Trang đầu |
| Gộp nhóm, Hủy nhóm, Xoay trong Sắp xếp ▾ | menu lớn `btnHstHomeArrangeMenu` (Lên trên cùng, Tiến lên, Lùi xuống, Xuống dưới cùng │ Gộp nhóm, Hủy nhóm │ Xoay) cạnh Căn chỉnh ▾ lớn |
| Tăng/Giảm khoảng cách đoạn trong Giãn dòng ▾ | menu chỉ icon `btnHstHomeLineSpacingMenu` (Giãn 1, 1,5, 2 │ Tăng, Giảm khoảng cách đoạn) |
| Đường, Đường nối, Khung thoại là cột chỉ icon | nhóm Hình `gdHomeHstShapes`: Hình dạng ▾, Hộp văn bản lớn; cột icon `.uno:Line`, `.uno:ConnectorToolbox` ▾, `.uno:DrawCaption` |
| Kiểu hình thu thành nút | không có thư viện kiểu hình thật trong Draw, nên ô thư viện là nút lớn Kiểu hình (`.uno:DesignerDialog`, mở bảng Kiểu); cột Tô màu ▾, Viền ▾, Bóng có nhãn; ↘ mở hộp thoại Vùng |
| Phông chữ và Đoạn văn chỉ icon | hai nhóm 2 hàng, toolbox `icons` |
| Đoạn văn 2 hàng, cột Hướng chữ ▾ / Căn chữ ▾ đúng 2 hàng | hàng 0: Gạch đầu dòng ▾, Đánh số ▾, Giảm/Tăng thụt, Giãn dòng ▾; hàng 1: 4 căn lề; cột 3 hàng 0–1: `btnHstHomeTextDirectionMenu`, `btnHstHomeAlignTextMenu` |
| Icon nút có nhãn và nút chỉ icon cùng chỗ, ▾ không đẩy icon | nút menu nhỏ dùng `image-position left`, `halign start`; P2 xác nhận bộ máy đặt icon ở (4,4) như toolbox, ▾ ở cột riêng |
| Không SmartArt, không Macro VBA | đã kiểm: không có trong tệp |
| Chỉ lệnh thật | mọi `action-name` là lệnh có sẵn; nút ▾ chỉ dùng cho lệnh có controller sẵn (Gạch chân, Gạch đầu dòng, Đánh số, Bảng, Tô màu, Viền, Căn chỉnh, Phân phối, Đường nối) hoặc là `ManagedMenuButton` |

Các thẻ khác theo hình mẫu: Chèn gộp Ảnh + Minh họa + Đa phương tiện thành Minh họa, Chữ nghệ thuật vào Văn bản, 4 công cụ chữ nghệ thuật sang thẻ ngữ cảnh (`gdDrawHstFontwork`); Sắp xếp, Trang, Xem lại, Xem, Trợ giúp, Phần mở rộng thành nút lớn + cột nút nhỏ có nhãn. Chi tiết lệnh: [p7-draw-command-delta.md](p7-draw-command-delta.md).

Id nhóm mới (đã báo Lead): `gdHomeHstShapes`, `gdHomeHstArrange`, `gdExportHstPdfEdit` (thay `gdHomeHstPdfEdit`), `gdDrawHstFontwork`. Bỏ: `gdInsertGraphic`, `gdInsertFontwork`, `gdInsertMedia`. `gdHomeDrawing` giữ id, nay là Kiểu hình.

## Kiểm

| Kiểm | Kết quả |
|---|---|
| fresh-apply2 (`/data/hst-agents/rm102-p7-draw/fresh`) | apply exit 0, `--check` 0; 3 tệp sau khi áp giống từng byte bản tác giả |
| `gla11y-fresh-tree.sh` | 0 lỗi nghiêm trọng, mọi mô-đun |
| `check-ribbon-layout.py --tree` | 0 lỗi, 4 ribbon |
| `check-keytips-parity.py --tree` | 4 lỗi đã thỏa thuận với Lead (bên dưới) |
| Mô phỏng KeyTip với 4 khóa mới của Lead | 0 lỗi: mọi chữ của bảng thắng trên thẻ |
| unit test ribbon/keytip/series/po (50 tệp, `python3 -m unittest`) | đạt, trừ `test_ribbon_layout_shots` lỗi sẵn ở nền (ảnh Writer, cùng lỗi khi stash thay đổi) |
| `check-authored-lines.py` | 0 lỗi |
| dựng `--modules sd` | `q261116-025646-abbc` (VM103): đạt, ra `/data/hst-build-queue/out/q261116-025646-abbc/HSTOffice-overlay-rm102_p7-draw-107c9eb535-sd.tar.gz` |

Chưa chụp ảnh chạy thật: bộ máy trong gói rc còn cũ (chưa có P1/P2/P4), ảnh sẽ không phải số đo cuối; kiểm ảnh ở train tích hợp (P9).

## KeyTip

**4 lỗi chấp nhận (Lead sửa khi gộp):** `sdraw/HomeLabel` đổi khóa LineSpacing K → `btnHstHomeLineSpacingMenu`, ObjectPosition G → `btnHstHomeArrangeMenu`,
TextdirectionTopToBottom AX → `btnHstHomeTextDirectionMenu`, CellVertTop AT → `btnHstHomeAlignTextMenu`. Popup sẵn có của `.uno:LineSpacing`/`.uno:ObjectPosition` không thêm mục được từ `.ui`, nên phải dùng nút menu.

**Đề xuất chữ (đã mô phỏng: không trùng tiền tố trong thẻ, không lấn chữ của bộ tham chiếu, mọi chữ thắng):**
- Chữ thẻ: Sắp xếp **O**, Trang **P** (như thẻ Bố trí trang của bộ tham chiếu), PDF **D**. Không trùng H, N, R, W, Y, F, X và chữ thẻ của bộ tham chiếu (G, P chỉ dùng ở thẻ bố trí trang, S, M, A, K, C, JI).
- Trang đầu (lệnh riêng HST): Đường DL, Đường nối DC, Khung thoại DA.
- Chèn: Bộ sưu tập G, Văn bản dọc O, Số trang SN (bộ tham chiếu: Slide Number), Đếm trang SC, Giờ M, Tác giả A.
- Sắp xếp (giữ AF, AE, AY của bảng): Căn chỉnh AA, Gộp nhóm AG (bộ tham chiếu), Hủy nhóm AU, Phân phối AD, Vào nhóm AN, Thoát nhóm AX, Lật dọc AV, Lật ngang AH, Biến đổi T, Vị trí và kích cỡ SZ (bộ tham chiếu), Kết hợp MC, Hợp nhất MU, Trừ MS, Giao nhau MI, Xẻ MD.
- Trang: Trang mới I (New Slide), Nhân đôi U, Xóa trang D, Chèn trang từ tệp R, Thiết lập trang S (Slide Size), Đặt ảnh nền F (Format Background), Lưu ảnh nền B, Xoay trái OL, Xoay phải OR, Lên trang MU, Xuống trang MD, Đổi tên N.
- PDF: Hộp văn bản X, Ảnh P (như thẻ Chèn), Che thông tin RD, Xuất PDF E, Tùy chọn xuất PDF O, Xuất ảnh I, Ký tệp PDF S, Chữ ký số G, Mở trong HST PDF H.
- Phần mở rộng: Văn bản hành chính mới VB, Giải pháp HASON TECH HS.
Script mô phỏng: `scratchpad/rm102-p7-draw/bin/ktprop.py`.

## Thứ tự thu gọn (gửi Lead/P1)

Theo `steps` của hình mẫu, đổi sang id nhóm thật; tệp: `/data/hst-agents/rm102-p7-draw/work/ladders-draw.json` (9 thẻ, mỗi dòng một mục `adaptive-ladders.json`).
Trang đầu: Kiểu hình M, S, C → Bảng tạm S → Đoạn văn S → Sắp xếp M, S → Hình S → Chỉnh sửa S, C → Hình C → Sắp xếp C → Bảng tạm C → Đoạn văn C → Phông chữ C.
Chèn: Minh họa M → Văn bản S → Trường S → Ký hiệu C → Minh họa S → Trường C → Văn bản C → Liên kết C → Chú thích C → Minh họa C → Bảng C.

## Yêu cầu bộ máy (đã gửi P2)

1. Kiểu hình ở S giữ nhãn Tô màu, Viền, Bóng: P2 đã làm (`keepsLabels()`, `rm102/p2-geometry` a7863a0e) theo id `bxHstUXHomeDrawing3`, `bxHstUXHomeDrawing4`, `bxHstHomeFillShadow`, chỉ khi cùng nhóm có `bxHstHomeShapeStyles`.
2. Dán giữ lớn ở S: P2 xác nhận đã có (`holdsPaste`).
3. Luật "few": P2 nới cho nhóm 3 hàng ở `rm102/p2-geometry` d1c1c63d. Khi luật này vào `feat/ribbon-mockup-102`, tôi làm vòng 2 để `gdPageSetup`, `gdPageOrder`, `gdExportPdf`, `gdReviewSpelling` thành nút lớn + cột nút nhỏ có nhãn như hình mẫu (hiện là toàn nút lớn).

## Mối lo

1. Kiểu hình là nút mở bảng Kiểu, không phải thư viện 6/4/3 ô như hình mẫu vẽ (Draw không có điều khiển thư viện kiểu hình). Hình mẫu cũng cho nhóm này thu thành "Kiểu hình ▾" ở cả 3 bề rộng.
2. Hướng văn bản Trên xuống dưới chỉ bật khi bật hỗ trợ chữ Á Đông (hành vi gốc của lệnh).
3. Vẫn còn mục bỏ qua cũ trong `sdraw.suppr` cho nút đã bỏ (Dán đặc biệt riêng, Thụt treo…): vô hại, gla11y không báo.

## Dọn dẹp

Không chạy Xvfb hay soffice. Còn lại `/data/hst-agents/rm102-p7-draw` (base, fresh, work, icons): giữ để làm vòng 2.

## Vòng 2: Thiết lập trang, Thứ tự, PDF, Soát lỗi theo hình mẫu (16/11, 03:30)

Commit **f1d276cb**, sau đó merge tip tích hợp 22a10e7a thành **HEAD của `rm102/p7-draw`**, đã push. Luật "few" mới của P2 (d1c1c63d) cho phép nhóm 3 hàng ít lệnh. Patch được dựng lại trên series tích hợp, đứng sau `hst-ribbon-mockup-impress.patch`. Các mục .po vẫn chèn sau `TabbedDraw|labelPageOrder`.
- Thiết lập trang (`gdPageSetup`): Thiết lập trang lớn h3, cột Đặt ảnh nền, Lưu ảnh nền có nhãn.
- Thứ tự (`gdPageOrder`): một cột 3 nút nhỏ có nhãn: Lên trang, Xuống trang, Đổi tên trang.
- PDF (`gdExportPdf`): Xuất PDF lớn h3, cột Tùy chọn xuất PDF, Xuất ảnh.
- Soát lỗi (`gdReviewSpelling`): Chính tả lớn h3, cột Từ đồng nghĩa (toolbox mới `bxReviewThesaurusDialog`), Kiểm tra chính tả tự động.
Không đổi id nhóm, không thêm hay bỏ lệnh.

Kiểm vòng 2:
- fresh-apply2: 0. Tệp `.ui`, `.suppr` và `.po` sau khi áp giống từng byte bản tác giả.
- gla11y: 0 lỗi nghiêm trọng.
- `check-ribbon-layout --tree`: 0 lỗi.
- `check-keytips-parity --tree`: còn 4 lỗi cũ. Lý do: tip 22a10e7a chưa có bảng KeyTip Lead đã sửa. Mô phỏng với bảng đã sửa cho 0 lỗi.
- 50 tệp unit test: đạt hết.
- `check-authored-lines`: 0 lỗi.
- Dựng `--modules sd` `q261116-032606-6fb5`: đạt. Job này được gửi trước khi Lead báo không cần job `--modules`.

## Vòng 3: bỏ nút Hướng chữ (quyết định chủ sở hữu 16/11, 06:50)

Commit **76561775** trên `rm102/p7-draw`, gộp từ tip tích hợp 7e2569a6, đã push. Đoạn văn của Draw không còn `btnHstHomeTextDirectionMenu`: đã bỏ menu, ảnh, 2 mục .po, 2 dòng `sdraw.suppr` và 2 dòng vi-overrides của nút này. Căn chữ ▾ chuyển xuống c2 r1, ngay dưới Giãn dòng ▾. Bốn nút căn lề nằm ở c0 r1, rộng 2 cột. Tên nhóm rộng 3 cột, vạch ngăn ở c3. Lưới 2 hàng không còn ô trống. KeyTip Alt,H,A,X là ngoại lệ chủ sở hữu đã duyệt, Lead đã bỏ khỏi bảng (031eec9f). Patch Draw đứng trước `hst-ribbon-large-icons-24.patch`.
Kiểm trên cả series:
- fresh-apply2: 0.
- gla11y: 0 lỗi nghiêm trọng.
- `check-ribbon-layout --tree`: 0 lỗi.
- `check-keytips-parity --tree`: **0 lỗi**.
- 50 tệp unit test: đạt.
- `check-authored-lines`: 0 lỗi.
Không xếp job dựng nào, theo yêu cầu của Lead.
