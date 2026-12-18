# P3: thư viện Kiểu 96 px, ô phông 128 / ô cỡ 46 (báo cáo, cập nhật 16/11/2026 04:45)

Nhánh `rm102/p3-gallery-combos` (từ `origin/rc/1.0.2-batch5` @ 080291a8), worktree `/home/wt-rm102-p3`.
Một patch: `patches/libreoffice/hst-ribbon-mockup-gallery-combos.patch` (vị trí 424 do Lead chốt; trên nhánh nó là dòng cuối của `series`).
Commit cuối: **c4871093** (bỏ "pt" trong ribbon và sửa thư viện chủ đề Slides). 8f9a6d4f đã được train 047 xác nhận: Writer gdHomeStyle 602/410/314, Calc gdHomeStyles 754/219/96.
Bản dựng `--modules svx,Library_merged`: Linux q261116-015916-ab34 (8ddd6bfa), Windows q261116-013817-3ec9 (589c0b62; 8ddd6bfa chỉ thêm một dòng `#include` mà clang cần).

## 1. Thư viện Kiểu trống ở 2400 px: lỗi thật, không phải do Xvfb

Tái hiện trên gói batch5 3f3a7555 (gtk3, Xvfb). Cây a11y: khung cuộn `stylesscroll` chỉ **784 × 2 px**, trong khi 7 ô kiểu vẫn có trong mô hình.
Nguyên nhân là `StylesPreviewWindow_Impl::HstApplyPreviews()` (hst-ribbon-styles-gallery-states.patch) gọi `set_size_request(n×106, -1)`.
Trên gtk3, -1 xóa `height-request 60` của .ui; thanh cuộn "external" không có chiều cao tối thiểu, nên khung chỉ còn viền 2 px.
Ngoài ra thư viện lấy số ô theo bề rộng view (nên giãn ra 7 ô).

Trên Windows còn một lỗi riêng: VclBuilder gộp GtkScrolledWindow vào IconView, nên `weld_scrolled_window("stylesscroll")` trả về null và bề rộng theo bậc không bao giờ được đặt. Thư viện chỉ còn 1 ô và có thanh cuộn dọc, kể cả ở batch5.

## 2. Đã làm (theo phase-03)

- Thư viện: mỗi ô 96 × 74, khung 1 px, cột ˄ ˅ ▾ rộng 16 px, cao 76. Ở bậc L/M/S giữ 6/4/3 ô, rộng **n×96+2+16 = 594 / 402 / 306** (chưa có đệm nhóm 8). Không còn hexpand, không giãn. Tên một dòng, cắt bằng "…", xem trước bằng phông, cỡ và màu của kiểu; ô đang chọn có khung màu nhấn.
  - Ảnh xem trước 92 × 70 + item-padding 2 (gtk), hoặc 86 × 64 + khoảng 5 px riêng của VCL (Windows).
  - Không có `stylesscroll` (VCL) thì IconView tự nhận kích thước, rộng n×96+4 để chừa viền 3D.
- Tên ngắn (D6), chỉ ở Writer: Thường, Văn bản, Tiêu đề 1, Tiêu đề 2, Tựa đề, Trích dẫn. Sáu kiểu này đứng đầu theo thứ tự đó. Tên kiểu trong tài liệu, tooltip và tên a11y vẫn là tên đầy đủ.
  - Chuỗi nằm trong `svx/inc/hststylesshortnames.hrc` (mới); bản tiếng Việt thêm trong hunk `translations/source/vi/svx/messages.po` của patch.
  - Tooltip ba nút đổi thành Hàng trước / Hàng sau / Xem hết các kiểu.
- Calc (việc thêm, điều phối giao): dùng lại `.uno:StylesPreview` (họ Para của Calc chính là kiểu ô).
  - Thứ tự theo hình mẫu Sheets: Mặc định, Tốt, Trung lập, Tệ, Cảnh báo, Tiêu đề 1, rồi Tiêu đề 2, Ghi chú, Nhấn 1–3, Kết quả. Sửa trong `StylesPreviewToolBoxControl.cxx`, tệp được giao thêm.
  - Ô trông như ô bảng tính: nền của kiểu (không có nền thì trắng), viền #d6d6d6, chữ theo màu và phông của kiểu.
  - Cỡ chữ đọc theo đơn vị của pool: Calc dùng twip, trước đây chữ chỉ còn một phần ba.
  - Bộ nhớ đệm ảnh xem trước tách theo mô-đun. Writer không đổi.
- Ô phông 128 / ô cỡ 46, chỉ khi nằm trong notebookbar (`svx/source/inc/HstRibbonCombos.hxx`; ô cỡ ở `tbunocontroller.cxx`, tệp được giao thêm). Thanh công cụ thường và sidebar không đổi.
  - Lấy phần bề rộng ưu tiên vượt đích trừ vào yêu cầu.
  - Đo lại một lần sau khi ô hiện lần đầu: gtk3 chỉ tính nút ▾ lúc đó, trước đây 128 thành 165.
- Unit test: `tests/unit/test_ribbon_styles_gallery_states.py` (11 test, xanh).

## 3. Kiểm

| Kiểm | Kết quả |
|---|---|
| fresh-apply2 (`/data/hst-agents/rm102-p3/fresh`) | 0 |
| gla11y-fresh-tree | 0 lỗi nghiêm trọng; ribbon layout 0 |
| check-authored-lines | 0 |
| Linux gtk3, Xvfb, 2400 px, 8ddd6bfa | Writer: 6 ô 96 px, khung 578 + 16 = 594, cao 76, tên ngắn. Ô phông **128**, ô cỡ **69**. Calc (.ui thử có `.uno:StylesPreview`): ô kiểu đúng, phông 128, cỡ 69 |
| Linux gtk3, gói train 044 (có 9364c5db), 2400/1920 px | Writer và Calc: ô phông **128**, ô cỡ **46**, viền giữ, "12" đọc được |
| Windows HST5, 589c0b62, 1920/1366 (khóa console lấy rồi trả) | Writer: ô 96 px, không thanh cuộn, tên ngắn tiếng Việt. Calc: ô kiểu có nền. Ô phông ≈128, ô cỡ **46** |

Ảnh: `reports/p3-evidence/`. Gồm `before-writer-2400-blank.png`, `writer-2400-linux.png`, `calc-2400-linux-test-ui.png`, `writer-1920-windows.png`, `calc-1920-windows-test-ui.png`, `d9-font-size-boxes.png`.
Số ô hiện ra ở mỗi bề rộng là do thang của P1/P2 chọn bậc. Ở các ảnh trên Windows 1920 và Calc, thư viện đang ở bậc S nên còn 3 ô.

## 4. Lệch còn lại và điểm cần biết

- **Lỗi chặn mốc, train 045: gdHomeStyle của Writer rộng 602 ở cả L, M và S. Đã sửa ở 8f9a6d4f.**
  - hst-gallery-state vẫn tới thư viện, và phía gtk đã đổi 6/4/3 ô.
  - Nhưng `InterimItemWindow::GetOptimalSize()` trả requisition đã cache của VclVBox nội dung, và đổi kích thước bên trong không xóa cache đó. Vì vậy `SetOptimalSize()` vẫn đặt cửa sổ item theo bậc L, và thang không thấy lợi gì khi thu Kiểu.
  - Sửa: gọi `InvalidateChildSizeCache()` trước khi đo, cho thư viện và hai ô phông/cỡ.
  - Xác minh trên gói batch5 phủ overlay q261116-054619-cad6: ở bậc S cửa sổ item 309 px (trước khi sửa là 594 dù nội dung đã 3 ô).
  - Số đo bằng HST_RIBBON_DUMP_WIDTHS phải đo lại trên train tích hợp; mong đợi L 602, M 410, S 314.

- **D9, đã xử lý theo quyết định của chủ sở hữu (ô cỡ 46 px trên gtk3).** Commit 9364c5db mở rộng cùng patch 424:
  - vcl/unx/gtk3/gtkinst.cxx: GtkInstanceComboBox nào có lớp `hst-ribbon-combo` thì thu đệm trái/phải của ô nhập (4/2 px) và nút ▾ (2 px), viền giữ nguyên.
  - Ô phông và ô cỡ trong ribbon nạp `fontnameboxribbon.ui` / `fontsizeboxribbon.ui` (mới, có trong UIConfig_svx.mk) mang lớp đó. Thanh công cụ thường, sidebar và hộp thoại không đổi.
  - Đo trên gói train 044 (gtk3, Xvfb, 2400 và 1920 px): Writer và Calc đều có ô phông **128**, ô cỡ **46**, viền rõ, đọc được "12".
  - Windows HST5 (overlay 9364c5db): như trước, ô phông khoảng 128, ô cỡ 46; ribbon nạp được hai .ui mới.
  - Ảnh: `p3-evidence/d9-before-after.png` (hình mẫu / gtk3 trước / gtk3 sau / Windows), `writer-2400-linux-train044.png`, `writer-1920-windows-9364c5db.png`.
- **Bỏ "pt" ở ô cỡ trong ribbon (quyết định của chủ sở hữu), c4871093:**
  - svtools có công tắc mới `FontSizeBox::set_show_unit(false)`; chỉ ô cỡ trong ribbon gọi. Cờ nằm chung byte với các trường bit sẵn có nên bố cục lớp không đổi.
  - Gõ "12" hay "12 pt" đều được; cỡ tương đối vẫn giữ đơn vị.
  - Hộp thoại, sidebar và thanh công cụ thường giữ "pt".
  - Đã kiểm: Linux (gói batch5 phủ overlay q261116-072030-3247) và Windows HST5 (q261116-072031-2512) đều hiện "12". Ảnh: `p3-evidence/pt-suffix-before-after.png`.
- **Thư viện chủ đề Slides ▸ Thiết kế (hst-ribbon-ux-gallery-fit.patch, nay của P3):** `ThemeColorsPaneWrapper::set_property` gọi `InvalidateChildSizeCache()` trước `SetOptimalSize`. Ở 1366 px khung 4 cột hiện đủ 4 chủ đề (ảnh `slides-design-themes-linux-c4871093.png`). Có thể còn một rủi ro: trên Windows/VCL, `hstthemescroll` có thể bị VclBuilder gộp vào IconView như `stylesscroll`, khi đó số cột theo bậc không được đặt. Tôi chưa kiểm vì nằm ngoài yêu cầu.
- Overlay `--modules` không mang tệp .ui. Khi thử bằng overlay phải chép `stylespreview.ui`, `fontnameboxribbon.ui` và `fontsizeboxribbon.ui` từ cây đã áp patch; thiếu hai tệp sau thì ribbon abort (P7 đã gặp với d190e661). Gói train có đủ.
  - Overlay Windows dựng tăng dần không mang svx.mo mới, nên tôi chép svx.mo để thử.
- Trên Windows, khung ô đang chọn dày khoảng 5 px (vùng tô sáng của IconView VCL), trên gtk3 là 2 px.
- Kiểu ô của Sheets theo phương án (b): ẩn/hiện theo bậc giao cho P2 (thuộc tính `hst-ribbon-states`), .ui cho P7, KeyTip và tooltip cho Lead (câu đề xuất: "Áp kiểu ô có sẵn (Tốt, Xấu, Tiêu đề…) cho các ô đang chọn."). Phía svx không phải đổi.
- Nhánh gỡ lỗi tạm `rm102/p3-debug-tmp` đã xóa (local và remote). Xvfb :193 đã tắt. Thư mục HST5 `D:\hst-test\rm102-p3` đã xóa ảnh cài đặt và MSI.

## Câu hỏi chưa giải quyết

1. Có cần kiểm và sửa số cột theo bậc của thư viện chủ đề Slides trên Windows (khung `hstthemescroll` có thể không tồn tại dưới VCL) không?
2. Sheets ở 1366/1485: hình mẫu cho thư viện 3 ô ở S, Excel thì dùng nút. Phương án (b) đã chốt; P7 cần cập nhật .ui theo đó.
