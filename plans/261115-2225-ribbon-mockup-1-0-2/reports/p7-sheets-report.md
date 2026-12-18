# P7 Sheets: thanh công cụ HST Sheets theo hình mẫu 1.0.2 (báo cáo)

Ngày 16/11/2026 (Asia/Saigon). Nhánh `rm102/p7-sheets` từ `origin/rc/1.0.2-batch5` (080291a8), các commit **e13aad0c**, **ae39cb77**, **e7e56d4f** (menu biểu đồ), **8d705a32** (Công cụ dữ liệu), **fd69742a** (nút Kiểu ô ở M/S), **9a4cfca7** (Xem lại/Xem), **8a75add1** (ChartType trong tabvwsh.sdi), **6092ca33** (bỏ margin 2 px của hộp nhóm), đã push, chưa merge.
Worktree `/home/wt-rm102-p7-sheets`. Patch mới `patches/libreoffice/hst-ribbon-mockup-calc.patch` (chỉ `sc/uiconfig/scalc/ui/notebookbar.ui`, hunk tính trên cây fresh-apply tới dòng 419), nối cuối `series` (Lead chốt vị trí 429).

## Đã làm

**Trang đầu**
- Bảng tạm: Dán lớn (cao 3 hàng) + cột 3 hàng có nhãn Cắt, Sao chép, Sao chép định dạng (chuyển từ Phông chữ). Bỏ nút Dán đặc biệt riêng, vì menu Dán ▾ đã có mục này (`svx/source/mnuctrls/clipboardctl.cxx:79`).
- Phông chữ: 2 hàng. Hàng 1 gồm ô phông, ô cỡ, Tăng/Giảm cỡ, Xóa định dạng. Hàng 2 gồm Đậm, Nghiêng, Gạch chân, Gạch ngang, chỉ số dưới/trên, Viền, Màu tô, Màu chữ.
- Căn chỉnh: bỏ hai nút Phải sang trái và Trái sang phải (theo quyết định chủ sở hữu; hai nút này vốn đã ẩn). Giảm thụt lề đứng trước Tăng thụt lề. Bố cục L 2 hàng như hình mẫu. Bố cục S 3 hàng đã gửi P2, P2 đã thêm vào `alternativeLayouts()`. Số làm tương tự.
- Kiểu: Định dạng có điều kiện ▾, Định dạng bảng và **thư viện Kiểu ô** (`.uno:StylesPreview`, hợp đồng với P3 @ d190e661: 6/4/3 ô 96 px, qua `hst-gallery-state`). Thư viện thay cho nút menu "Kiểu ô ▾"; đã xóa cả GtkMenu `Menu HstCellStyles`. Kiểu ô không tách khỏi nhóm Kiểu.
- Ô và Chỉnh sửa: dùng lưới 3 hàng. Chỉnh sửa gồm Tự tính tổng ▾, cột Điền ▾/Xóa ▾, Sắp xếp và lọc ▾, Tìm và chọn ▾.

**Chèn**
- Biểu đồ (ae39cb77, sửa lỗi chủ sở hữu báo: Cột/Đường/Tròn cùng icon): Biểu đồ lớn (trình hướng dẫn), rồi 6 nút thả xuống chỉ có icon như bộ tham chiếu. Theo đo Excel (`word-ribbon-audit-excel.md`): chỉ giữ loại có trong trình hướng dẫn, bỏ Hierarchy, Statistic, Waterfall/Funnel/Surface, Maps, PivotChart (danh sách ở command-delta). Sáu nhóm loại là Cột hoặc thanh, Đường hoặc vùng, Tròn hoặc vành khuyên, Phân tán hoặc bong bóng, Chứng khoán hoặc mạng nhện, Kết hợp. Icon lấy từ loại biểu đồ của colibre. Mỗi mục mở trình hướng dẫn ở đúng loại: `fuins2.cxx` nhận 30 tên template chart2 thay vì 3. Biểu đồ thu nhỏ lớn ở cuối. Chuỗi mới: 36 msgid trong `translations/source/vi/sc/messages.po` (msgstr rỗng), bản dịch ở `vi-overrides.jsonl`.
- Văn bản: Hộp văn bản và Đầu trang và chân trang lớn, cạnh 2 cột 3 hàng (Chữ nghệ thuật, Dòng chữ ký, Đối tượng / Chữ dọc, Ngày, Giờ). Chữ dọc đã tách thành toolbox riêng.

**Phần mở rộng** (gom lệnh HST như hình mẫu)
- Văn bản: Văn bản hành chính, cột Bỏ dấu, Tách họ tên, Sắp xếp theo tên.
- Định dạng Việt Nam: VND, ngày, phần trăm.
- Dữ liệu: Nhập CSV, Xóa dòng trống.
- Tiện ích tiếng Việt: Đọc số thành chữ, Chuyển mã.
- HASON TECH: Giải pháp, **Thiết lập USB Token** (mới, icon `cmd/32/signature.png` như hình mẫu).
- Phần mở rộng, Nhà phát triển: chỉ đổi sang lưới 3 hàng.

**Các thẻ khác** (Bố trí trang, Công thức, Dữ liệu, Xem lại, Xem, Trợ giúp)
- Nút lớn cao 3 hàng. Nút nhỏ một lệnh xếp cột 3 hàng đều (`grid()` của hình mẫu) và có nhãn.
- Tên nhóm ở hàng 3, vạch cao 4 hàng. Nhóm định dạng 2 hàng giữ tên nhóm ở hàng 2 (P2 xác nhận đường tên nhóm vẫn thẳng).
- Thẻ ngữ cảnh không đổi.

**Chung**
- GtkBox gốc: margin-end, margin-top, margin-bottom đặt về 0. Ở Calc, id của hộp này là `box1`, không phải `box`.
- Mọi id nhóm `gd…` giữ nguyên.
- Tên kiểu ô: thêm 2 dòng cuối `l10n/vi-overrides.jsonl`: `STR_STYLENAME_NEUTRAL` → "Trung tính", `STR_STYLENAME_BAD` → "Xấu". "Tốt" giữ nguyên, tên lưu trong tài liệu không đổi.
- Thứ tự thu gọn: đã gửi Lead/P1, đã vào `rm102/p0-engine` @ eb3e8b35.

## Kiểm

| Kiểm | Kết quả |
|---|---|
| fresh-apply2 (outdir riêng `/data/hst-agents/rm102-p7-sheets/fresh`) | apply exit 0, `--check` 0 |
| `check-ribbon-layout.py --tree` với luật P2 (c7fb4b1e) | 0 lỗi, cả 4 ribbon |
| cùng kiểm với luật cũ của batch5 | Sheets báo "few" (nhóm ít lệnh 3 hàng): P7 phải gộp sau P2 |
| `gla11y-fresh-tree.sh` | 0 lỗi nghiêm trọng, mọi mô-đun |
| `check-keytips-parity.py --tree` | 0 lỗi (424 chữ lệnh, 39 chữ thẻ, 211 phím tắt) |
| unit `test_*ribbon*`, `*keytip*`, `*override*`, `*series*` | đạt |
| dựng `--modules sc` q261116-001311-8ce3 | rc 0 |
| Chạy thật (gói batch5 + .ui mới, Xvfb gtk3) | Calc mở bình thường, mọi thẻ hiện. Ảnh trong `reports/p7-sheets/` |
| như trên + overlay svx của P3 + 3 tệp .ui svx | chạy bình thường. Ô phông/cỡ hẹp lại |

Ảnh chụp dùng **bộ máy batch5** (chưa có P1/P2/P4), nên mức thu gọn và chiều cao thân chưa phải kết quả cuối. Ví dụ "Kiểu ▾" còn thu ở 1920 do bộ máy cũ (bước M cũ, mục 1.2 của plan). Vectơ và số đo 106 px phải kiểm lại trên train tích hợp (P9). Chưa chạy `check-ribbon-mockup.py`, vì công cụ của P8 chỉ có Writer.

Ảnh: `reports/p7-sheets/calc-w{1366,1485,1920}-{home,insert,data,view,ext}.png`, `calc-w1920-home-with-p3.png`.

Lệnh thêm/bỏ/chuyển chỗ: [p7-sheets-command-delta.md](p7-sheets-command-delta.md).

## Lưu ý cho Lead và main

1. **KeyTip:** `HstKeyTipTable.hxx` gán J cho widget `btnHomeHstCellStyles`. Widget này không còn (đã thay bằng thư viện). `keytips-office-parity.json` (scalc) không có mục Kiểu ô nên kiểm parity vẫn 0 lỗi. Khi sinh lại ở P9, cần gán J cho `StylesPreview` của Sheets. Dán đặc biệt mất KeyTip PS riêng của HST; bộ tham chiếu dùng V rồi S trong menu Dán ▾, mà menu này vẫn còn. Không lệnh nào khác mất KeyTip.
2. **Phụ thuộc:** patch cần P3 (`hst-ribbon-mockup-gallery-combos.patch`) và P2 (luật 3 hàng, `alternativeLayouts`) đứng trước.
3. **Không bỏ lệnh nào ngoài quyết định chủ sở hữu**, kể cả lệnh hình mẫu không vẽ: định dạng Thập phân (Số), sáu menu danh mục hàm và Hộp hàm (Thư viện hàm), Thanh menu (Xem), Macro (Nhà phát triển).

## Dọn dẹp

Đã dừng mọi tiến trình tôi chạy (Xvfb :287/:288/:289, soffice). Còn lại `/data/hst-agents/rm102-p7-sheets` (cây fresh, gói hardlink): giữ lại để kiểm lại khi có train.

## Bổ sung 16/11 (sau báo cáo đầu)

- Biểu đồ: các mục ▾ trước đây mở trình hướng dẫn nhưng không đặt sẵn loại (lỗi có từ batch5). Nguyên nhân: `sc/sdi/tabvwsh.sdi` định nghĩa lại slot InsertObjectChart mà thiếu `ChartType FN_PARAM_6`, nên dispatcher bỏ đối số. Đã sửa ở 8a75add1. Đã kiểm qua UNO: đối số tới được, và template đổi được qua API. Kiểm Tròn/Thanh chồng trên gói train kế tiếp (Lead yêu cầu không dựng --modules nữa).
- Kiểu (chủ sở hữu chọn b): ở L là thư viện, ở M/S là nút lớn "Kiểu ô ▾" có icon `cmd/lc_designerdialog.png`. Theme HST thiếu icon này nên đang lấy icon colibre dự phòng; cần việc icon.
- Xem lại ▸ Chú thích: Xóa thành nút lớn. Xem ▸ Cửa sổ: Cửa sổ mới thành nút lớn. Mọi nút của hai thẻ đều có nhãn.
- Vạch nhóm của Sheets thấp hơn 2 px so với các app khác: đã bỏ margin-top/bottom 2 của 19 hộp PriorityMergedHBox.
- Bộ máy (P2, bảng id): keepsLarge, Ô xếp cột ở M, Kiểu L/M,S. Căn chỉnh S đã bật. Số S tạm tắt vì ô "Chung" của gtk3 cao 34 px.
