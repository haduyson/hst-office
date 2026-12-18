# P4: khung ribbon (thân 106, banner, Tệp tin, thanh thẻ tài liệu)

Ngày 16/11/2026 (Asia/Saigon). Nhánh `rm102/p4-frame` (worktree `/home/wt-rm102-p4`, từ `origin/rc/1.0.2-batch5` @ 080291a8), đã push.
Commit: `bb8d5461` (khung), `8b9eb971` (dải tiêu đề trang Tệp tin), `e4dea809` (sửa lỗi biên dịch). Một patch mới:
`patches/libreoffice/hst-ribbon-mockup-frame.patch`, nằm ở dòng cuối `series` (Lead chốt vị trí khi gộp).

## Kết quả

Mọi bảng số dưới đây là bản dựng `--modules sfx2,Library_merged` (q261116-001415-9621) phủ lên gói batch5 3f3a7555, gtk3, Xvfb, 100 %,
`vi_VN`, đo qua AT-SPI (script `scratchpad/rm102-p4-frame/measure_frame.py`, kết quả `/data/hst-agents/rm102/p4/meas-p4*/frame.json`).

| Hạng mục | batch5 (trước) | P4 (sau) | Hình mẫu |
|---|---|---|---|
| Tab control (hàng thẻ + 3 + thân + 3) | 165 ở 1366; **198** ở 1920 | **147** ở mọi thẻ, 4 ứng dụng, 1366/1485/1920 | 147 |
| Thân (trang của thẻ hiện tại) | 124 ở 1366; 157 ở 1920 | **106** ở mọi thẻ (9–10 thẻ mỗi ứng dụng) | 106 |
| Banner 1366 | 260 × 75 | 260 × 75, căn giữa thân | 260 × 75 |
| Banner 1485 | (chưa đo) | 269 × 78 | 269 × 77–78 |
| Banner 1920 | **357 × 103** | **360 × 104**, cách đỉnh và đáy thân 1 px | 360 × 104 |
| Banner chế độ gọn | 263 × 75 (stripSlot) | 260 × 75, y = 2 trong dải 80 | 260 × 75, y 2–3 |
| Dải chế độ gọn | 80 | 80, trở lại 147 khi bỏ gọn | 80 |
| Thanh thẻ tài liệu | 32 | 32 (không sửa) | 32 |
| Trang Tệp tin | thân ribbon vẫn hiện phía trên | dải tiêu đề phủ thân bên trái banner, banner giữ nguyên ở cả 4 ứng dụng × 3 bề rộng | như ảnh `mockup-writer-backstage-1366.png` |

## Thay đổi

- `include/vcl/HstBannerGeometry.hxx`: thêm `RIBBON_BODY_HEIGHT = 106` và `RIGHT_GAP = 8`. `slotFor()` bỏ lề dọc cố định 2 px, nên ở 1920 banner không còn bị co thành 353 × 102.
  Hàm nhận thêm tham số mép phải, và chiều cao được làm tròn tới pixel gần nhất (390 × 113 ở 150 %). Thêm `compactSlot()` cho banner 260 × 75 của chế độ gọn.
  `stripSlot` và `minStripHeight` giữ nguyên.
- `NotebookbarTabControl.cxx/.hxx`:
  - Với ribbon có banner, chiều cao luôn là `HstHeaderHeight() + 6 + lround(106 × dpi)`: thân làm tròn một lần và không bao giờ cao lên theo nội dung. Notebookbar khác giữ mức tối thiểu 165.
  - Bề rộng banner tính từ cửa sổ frame chứ không từ `SystemWindow`; batch5 lấy SystemWindow nên được khoảng 1908 px và ra 357 × 103.
  - `HstBannerRight()` đặt mép phải banner cách mép phải cửa sổ 8 px, không vượt quá control.
  - `HstCompactReserve()` bằng khoảng từ (banner.x − 8) tới hết control, tức 276 khi control chạm mép cửa sổ. Đã thống nhất với P5.
  - macOS: ⌘⌥R thu gọn và mở lại ribbon như Ctrl+F1 (D10); Ctrl+F1 vẫn chạy trên macOS.
- `sfx2/source/backstage/hstbackstagewindow.cxx/.hxx` (điều phối giao thêm cho P4): thêm `FileTitleBand`, một control con của tab control ribbon, nằm trên trang.
  - Chỉ hiện khi panel Tệp tin mở. Nó phủ thân (cả hai dải 3 px) bên trái banner, chừa khe 8 px.
  - Nội dung: nút tròn ← (đóng panel như Esc), lời chào, và dòng "Tệp tin · <tiêu đề tài liệu>" ghép từ nhãn thẻ Tệp tin và `XTitle` nên không thêm chuỗi mới.
  - Panel vẫn bắt đầu dưới thanh thẻ tài liệu (quyết định 14/11) và không lặp lại lời chào.
  - Dải tự hủy khi tab control bị hủy (`ObjectDying`), nên không bao giờ thành con còn sống của tab control.
  - Ở chế độ gọn hoặc khi không có ribbon thì không có dải, và lời chào ở lại trong panel.
- Không sửa `tabctrl.cxx`, `tabctrl.hxx`, `documenttabbar.cxx`: hàng thẻ đo được 35 (đáy thẻ y = 35 trong control) và thanh thẻ tài liệu 32 đều đúng.

## Kiểm

- Unit test:
  - `test_ribbon_banner_geometry.py` biên dịch header sau patch và quét 1100…1920 bước 10 ở DPI 1,0 / 1,25 / 1,5, cộng bảng hình mẫu.
  - `test_ribbon_equal_height.py` kiểm thân cố định, frame, chế độ gọn, macOS và series.
  - `test_ribbon_backstage_cover.py` kiểm dải tiêu đề.
  - Toàn bộ `tests/unit` (2364 test) đạt; `check-authored-lines.py` 0 lỗi.
- fresh-apply2 (`/data/hst-agents/rm102/p4/fresh`) = 0 cho patch cuối. Đã xóa cây fresh sau khi kiểm.
- Dựng: q261115-232157-b028 (khung) đạt. q261116-000135-46b0 hỏng ở biểu thức ba ngôi `OUStringConcat`; đã sửa trong e4dea809, và q261116-001415-9621 đạt.

## Lệch, rủi ro, việc cho phase khác

1. **Lề 6 px của `notebookbar.ui` (P7).** Mọi `notebookbar.ui` có `GtkBox "box"` với margin 6 ở cả bốn phía.
   - Hệ quả: đỉnh cửa sổ tới thanh thẻ tài liệu là 6 + 147 + 6 = 159, và banner cách mép phải cửa sổ 14 px thay vì 8.
   - Mã P4 tự tính theo mép cửa sổ, nên khi P7 đổi lề (Lead: margin-start 4) banner tự về đúng 8 px mà không cần sửa P4.
   - Để đạt đúng 147 từ đỉnh cửa sổ, P7 phải bỏ margin-top và margin-bottom.
2. **Nội dung cao hơn 106 bị cắt.** Ở 1920, trang của batch5 xin 157 px. Thân giờ cố định nên phần thừa bị cắt; P2/P7 phải sửa `.ui` và hình học nhóm, và P8 đã có kiểm "page body is 106 px".
3. **Dải tiêu đề chưa có tên trên AT-SPI.** Ảnh chụp xác nhận dải hiện đúng, nhưng phép đo không tìm thấy nó qua tên trên AT-SPI. Cần xem lại trong lượt a11y của P9.
4. **Script đo chế độ gọn chưa ổn định.** Bật/tắt bằng xdotool lệch trạng thái giữa các bề rộng. Số đo chế độ gọn lấy từ các lượt riêng (`meas-compact`, `meas-compact2`).
5. Chưa đo Windows và 150 % (thuộc ma trận P9). macOS ⌘⌥R chưa chạy thật vì không có máy Mac, chỉ có CI probe.

Các thư mục `/data/hst-agents/rm102/p4/{base,inst}` (gói batch5 và bản phủ P4, dùng hardlink) được giữ để đối chiếu; có thể xóa khi P9 xong.

## Bổ sung 16/11 (06:00): hàng thẻ, tên trợ năng dải Tệp tin, nội dung bị cắt

### Commit `46206d13` trên `rm102/p4-frame`, phương án (b) của Lead
- `vcl/source/control/tabctrl.cxx`: nút thẻ của notebookbar bắt đầu ở đỉnh hàng thẻ (y = 0, trước là y = 2) và cao 36 px. Đáy vẫn ở y = 35 (tối thiểu 35 px logic), nên thân vẫn ở y = 38 và ribbon vẫn 147 px; đo từ nút thẻ cũng ra 147. Phần nút Tệp tin cao 24 là của P2 (`e5ea77fa`).
- Dải tiêu đề Tệp tin trên công cụ trợ năng:
  - Là nút bấm (push button), id `hst-file-title`, tên "<lời chào> — Tệp tin · <tài liệu>", có một action "bấm" để đóng panel.
  - Trước đây dải không hiện trên AT-SPI/MSAA, vì accessible của tab control chỉ liệt kê link và ô tìm kiếm.
  - Sửa `vcl/source/accessibility/vclxaccessibletabcontrol.cxx` (một điều kiện, Lead đồng ý) để liệt kê thêm `hst-file-title`. P8 đã loại tên này khỏi bộ đo banner (`55840f9b`).
- Unit test đạt; `check-authored-lines` 0 lỗi.
- fresh-apply = 0 cả trên nhánh và trên tip tích hợp 2935ae3f (có patch compact của P5 cũng sửa `tabctrl.cxx`) với patch mới thay vào.
- Không xếp job dựng (theo Lead). Commit này chưa có trong train 045 (95bfbf9b), nên tên trợ năng của dải và nút thẻ ở y = 0 sẽ kiểm ở train kế tiếp.

### Nội dung bị cắt trong thân 106 px
Kiểm mọi thẻ của 4 ứng dụng ở 1366 và 1920, 100 %:
- Linux: AT-SPI trên train 044 và 045.
- Windows: MSAA trên MSI 044 và 045, đọc ảnh MSI giải nén trên HST4, trong phiên riêng của `kiemtra`, không gửi phím hay chuột, không cần khóa console. Đã dọn `D:\hst-test\rm102-p4`.

Kết quả 045:
- 58/58 thẻ có thân đúng 106 px trên cả Linux và Windows.
- Không nút, nhãn hay tên nhóm nào vượt đáy hoặc mép phải.
- Thứ duy nhất vượt là hộp 24 × 24 của nút mở hộp thoại nhóm (↘) ở hàng tên nhóm:
  - **1–2 px:** ký hiệu ↘ vẫn hiện đủ, chỉ phần trống của hộp vượt đáy. Gồm Writer Trang đầu (Phông chữ, Đoạn văn, Kiểu), Writer Bố cục (Đoạn văn), Writer Tham khảo, Sheets Trang đầu (Phông chữ, Căn chỉnh, Số), Sheets Bố trí trang (Lề, Tùy chọn trang tính), Slides Trang đầu (Phông chữ, Đoạn văn).
  - **5 px:** nét dưới của ↘ bị cắt, và ↘ nằm thấp hơn dòng tên nhóm 3 px (ảnh phóng `/data/hst-agents/rm102/p4/zoom-launchers.png`). Gồm Writer Bố cục "Thiết lập trang" và Slides Trang đầu "Bản vẽ". Việc này thuộc vị trí nút ↘ trong `.ui` hoặc hình học nhóm (P7/P2), không thuộc khung.
- Draw đã sạch ở 045 (ở 044 còn ↘ tràn 2 px).

Dữ liệu:
- Linux: `/data/hst-agents/rm102/p4/clip-t045/clip.json`
- Windows: `/data/hst-agents/rm102/p4/win045/out/*.tsv`, lọc lại bằng `windows_clip_reanalyze.py` (bỏ nút có cờ MSAA invisible/offscreen và mục của danh sách thả xuống)
