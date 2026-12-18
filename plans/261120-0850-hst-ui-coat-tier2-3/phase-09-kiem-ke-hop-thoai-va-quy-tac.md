# Phase 09 — Kiểm kê hộp thoại, sổ quy tắc bố cục, công cụ kiểm bố cục

Executor: **Claude worker** (lập danh sách, viết công cụ kiểm); **Codex Sol** rà chéo độc lập danh sách xếp hạng và sổ quy tắc (không xem kết luận của Claude trước khi tự xếp hạng 30 mục đầu, rồi so).
Phụ thuộc: chỉ token `layout::*` của 01 (có thể bắt đầu song song với 01, dùng giá trị đề xuất). Ước lượng: 2 ngày. Không cần build ngoài một lượt chạy công cụ trên gói tầng 1 đã ghim.

## Bối cảnh
- 1.255 tệp `.ui` trong pristine (597 có `GtkDialog/GtkMessageDialog/GtkAssistant`). Không có telemetry.
- Khoảng cách hàng chật trong pristine: `row-spacing` = 3 ở **360 chỗ / 74 tệp** (cui 17, svx 15, sc 14, sw 8, chart2 8, sd 5, sfx2 3, starmath 2, vcl 1, filter 1); = 0–2 ở 18 chỗ / 11 tệp (một số là cố ý: lưới ảnh, ô màu). Ví dụ đã biết: `cui/uiconfig/ui/pageformatpage.ui:35,320,542` và `cui/uiconfig/ui/paraindentspacing.ui:112,264` (ô số xếp chồng cách 3 px).
- 24 patch `hst-dlg-*.patch` đã sửa nhiều hộp thoại theo Word/Excel/PowerPoint (Phông chữ, Đoạn văn, Trang, Viền, Bảng, Hình, Tìm và thay, Ký tự đặc biệt, Định dạng ô, Sắp xếp, Định dạng có điều kiện…) — patch tầng 3 phải đặt sau chúng.
- Công cụ đo khoảng hở của skin-104: `/data/hst-agents/skin-104/control-gaps.py`; ảnh tầng 1: `tests/runtime/coat_dialog_cases.py`.

## Yêu cầu
1. **Danh sách xếp hạng 60–100 hộp thoại** (`reports/dialog-inventory.md` + `reports/dialog-inventory.json`) với mỗi mục: hạng, tên VI/EN, lệnh `.uno:`, các tệp `.ui` (kể cả trang con), tệp `.cxx` điều khiển, điểm và bằng chứng. Điểm = tổng có trọng số:
   - Word/Excel/PowerPoint parity — hộp thoại tương đương trong bộ tham chiếu và mức phổ biến (3);
   - Điểm vào ribbon HST: số lần lệnh xuất hiện trong `notebookbar.ui` sau patch + nút mở rộng nhóm (`hst-ribbon-launcher-targets.patch`) (3);
   - Độ nổi bật trong menu (`menubar.xml` cấp 1–2) và menu chuột phải (`popupmenu/*.xml`) (2);
   - Phím tắt mặc định (`docs/SHORTCUTS-MSOFFICE.md`, Accelerators.xcu) (1);
   - Phản hồi người dùng: `docs/feedback/`, `docs/BACKLOG.md`, báo cáo UX `plans/reports/codex-ux-audit-*` (2);
   - Mức hỏng bố cục đo được (công cụ mục 3: khoảng hở < 4 px, chữ bị cắt, không vừa màn hình) (2).
2. **Sổ quy tắc bố cục** (`reports/layout-rulebook.md`), giá trị lấy từ token `hst::design::layout`/`space`:
   - Lề hộp thoại 12 (`DialogMargin`, = `space::M`); giữa các nhóm 12 (`GroupGap`); thụt nhóm con 12.
   - Giữa các hàng điều khiển trong nhóm **6** (`RowGap`, mặc định D3); giữa nhãn và điều khiển 6 (`LabelGap`); giữa nút cạnh nhau 6; **không bao giờ < 4 px** (`MinGap`) giữa hai điều khiển có viền, ở mọi mức tỉ lệ.
   - Nhãn: căn trái, nằm bên trái điều khiển (cột nhãn chung `GtkSizeGroup`/cùng cột lưới), căn giữa theo dòng chữ của điều khiển; nhãn nhóm `type::Strong`; đơn vị (cm, pt) bên phải ô số.
   - Ô số và ô nhập cùng cột cùng độ rộng (theo nội dung dài nhất ở 125 %), không kéo giãn hết chiều ngang.
   - Chữ tiếng Việt: không cắt, không "…" trên nhãn; chiều cao dòng đủ cho dấu xếp chồng (ví dụ "Ẩ", "Ỗ", "ậ"): không đặt `height-request` cố định cho nhãn/nút; chuỗi mẫu kiểm "Ẩn Ỗ Ữ Ặ ậ ỷ" phải hiển thị trọn ở 100/125 %.
   - Vừa màn hình: cứng ở **1366×768 @100 %** (vùng làm việc ~1366×728) và **1920×1080 @125 %**; 1366×768 @125 % chỉ báo cáo (D2). Hộp thoại cao hơn thì trang con cuộn hoặc chia thẻ, không cắt nút OK/Hủy.
   - Không đổi id widget, thứ tự Tab, mnemonic, tên accessible; gla11y sạch, không thêm suppression.
3. **Công cụ kiểm bố cục** (đỏ/xanh cho tầng 3):
   - Tĩnh: `tests/unit/test_ui_layout_rulebook.py` — đọc `.ui` (sau khi áp series), báo `row-spacing`/`column-spacing`/`spacing` < 4 giữa các widget nhập liệu, `height-request` cố định trên nhãn, `ellipsize` trên nhãn; có danh sách ngoại lệ có lý do (lưới ô màu, bảng ký tự) trong `tests/unit/data/ui-layout-exceptions.json`.
   - Chạy thật: `tests/runtime/hst_dialog_layout_check.py` — mở từng hộp thoại trong danh sách qua UITest, lấy khung bao a11y của mọi điều khiển: khoảng hở tối thiểu giữa điều khiển có viền ≥ 4 px; chữ không bị cắt (so bề rộng/chiều cao chữ đo được với khung nhãn); hộp thoại vừa màn hình mục tiêu; ghi JSON và ảnh. Chạy Linux (Xvfb, ngôn ngữ vi_VN.UTF-8 và en_US) và Windows.
4. **Phân đợt**: gán mỗi `.ui`/`.cxx` vào đúng một đợt 11–14; trang dùng chung (ví dụ `cui/.../borderpage.ui` dùng bởi Writer, Sheets, Slides) chỉ thuộc một đợt.

## Danh sách ứng viên sơ bộ (để phase này chấm điểm và cắt còn 60–100; tệp đã kiểm có trong pristine)
- **Đợt A — Writer + trang chữ/đoạn/trang dùng chung (cui):** Ký tự (`sw/.../characterproperties.ui`, `cui/.../charnamepage.ui`, `effectspage.ui`, `positionpage.ui`, `twolinespage.ui`, `asiantypography.ui`); Đoạn văn (`paraindentspacing.ui`, `textflowpage.ui`, `paratabspage.ui`); Trang/Kiểu trang (`pageformatpage.ui`, `svx/.../headfootformatpage.ui`, `sw/.../columnpage.ui`, `sw/.../templatedialog2.ui`); Viền và tô (`borderpage.ui`, `areatabpage.ui`, `borderareatransparencydialog.ui`); Dấu đầu dòng và đánh số (`bulletandposition.ui`, `numberingoptionspage.ui`, `picknumberingpage.ui`); Chèn bảng (`inserttable.ui`), Thuộc tính bảng (`tableproperties.ui`, `tablecolumnpage.ui`, `tabletextflowpage.ui`); Hình/khung (`picturedialog.ui`, `frmtypepage.ui`, `frmaddpage.ui`, `wrappage.ui`); Ngắt (`insertbreak.ui`), Số trang (`pagenumberdlg.ui`), Chú thích ảnh (`insertcaption.ui`), Cước chú (`insertfootnote.ui`, `footnotesendnotestabpage.ui`), Đếm từ (`wordcount.ui`), Mục lục (`tocindexpage.ui`), Đánh dấu (`insertbookmark.ui`), Trường (`fielddialog.ui`), Đánh số dòng (`linenumbering.ui`), Phong bì/Nhãn (`envdialog.ui`, `labeldialog.ui`), Trộn thư bố cục (`mmlayoutpage.ui`), Thư mục tham khảo (`bibliographyentry.ui`).
- **Đợt B — Sheets + biểu đồ:** Định dạng ô (`cui/.../formatcellsdialog.ui`, `numberingformatpage.ui`, `cellalignment.ui`, `sc/.../cellprotectionpage.ui`); Sắp xếp (`sortcriteriapage.ui`, `sortoptionspage.ui`); Lọc chuẩn (`standardfilterdialog.ui`); Chèn/Xoá ô (`insertcells.ui`, `deletecells.ui`); Quản lý tên/Định nghĩa tên/Chèn tên (`managenamesdialog.ui`, `definename.ui`, `insertname.ui`); Kiểm tra dữ liệu (`validationcriteriapage.ui`); Định dạng có điều kiện (`conditionalformatdialog.ui`, `conditionalentry.ui`, `condformatmanager.ui`); Trang tính in (`sheetprintpage.ui`, `headerfooterdialog.ui`); Chèn trang tính (`insertsheet.ui`); Cao hàng/Rộng cột (`rowheightdialog.ui`, `colwidthdialog.ui`); Nhập CSV (`textimportcsv.ui`); Tìm giá trị đích (`goalseekdlg.ui`); Bảng tổng hợp (`pivottablelayoutdialog.ui`, `datafielddialog.ui`); Chia sẻ (`sharedocumentdlg.ui`); Đoạn văn trong Sheets (`sc/.../paradialog.ui`); Biểu đồ (`chart2/.../tp_ChartType.ui`, `chartdatadialog.ui`).
- **Đợt C — Slides/Draw + hình vẽ (svx/cui):** Vị trí và kích thước/Xoay (`cui/.../rotationtabpage.ui` và trang vị trí — tên tệp do phase này tra), Đường (`linetabpage.ui`), Chèn trang chiếu (`insertslides.ui`), Trình chiếu (`presentationdialog.ui`), Lưới bắt (`dlgsnap.ui`), Chuyển cảnh (`slidetransitionspanel.ui`, panel — chỉ nếu D10 cho phép), Fontwork (`fontworkgallerydialog.ui`), Thuộc tính trang chiếu (`cui/.../page` — đã có hst-dlg-slide-properties).
- **Đợt D — chung toàn ứng dụng:** Tìm và thay (`svx/.../findreplacedialog.ui`), Kiểm chính tả (`spellingdialog.ui`), Từ điển đồng nghĩa (`thesaurus.ui`), Siêu liên kết (`hyperlinkdlg.ui`), Ký tự đặc biệt (`specialcharacters.ui`), Dán đặc biệt (`pastespecial.ui`), Tự sửa (`autocorrectdialog.ui`), Tùy chọn (`optionsdialog.ui`, `optgeneralpage.ui`, `optlanguagespage.ui`, `optsavepage.ui`), Bảo mật (`securityoptionsdialog.ui`), Chữ ký số (`xmlsecurity/.../digitalsignaturesdialog.ui`), Thuộc tính tài liệu (`documentpropertiesdialog.ui`, `descriptioninfopage.ui`), Mẫu (`templatedlg.ui`), Kiểu mới (`newstyle.ui`), Macro (`macroselectordialog.ui`), Tùy biến (`customizedialog.ui`), Thu phóng (`zoomdialog.ui`), Đi tới trang (`gotopagedialog.ui`), Xuất PDF (`filter/.../pdfgeneralpage.ui`), Mật khẩu (`password.ui`), Lưu thay đổi? (`querysavedialog.ui`), Sửa từ điển (`editdictionarydialog.ui`), Chèn đối tượng OLE (`insertoleobject.ui`), Định dạng số (`formatnumberdialog.ui`), In cổ điển (`vcl/.../printdialog.ui`).

## Tệp sở hữu
- `plans/261120-0850-hst-ui-coat-tier2-3/reports/dialog-inventory.{md,json}`, `reports/layout-rulebook.md` (trong thư mục kế hoạch)
- `tests/unit/test_ui_layout_rulebook.py`, `tests/unit/data/ui-layout-exceptions.json`, `tests/runtime/hst_dialog_layout_check.py`, `tests/runtime/hst_dialog_layout_cases.py`
- Không sửa tệp `.ui`/`.cxx` nào.

## Các bước
1. Sinh điểm tự động (script đọc notebookbar/menubar/popupmenu/Accelerators sau khi áp series) + chấm tay mục parity/phản hồi.
2. Chạy công cụ kiểm trên gói tầng 1 đã ghim (Linux q261120-070716-f9c5 hoặc mới hơn) cho ~120 ứng viên → số đo hỏng bố cục.
3. Xếp hạng, cắt 60–100 (đề xuất 80), phân đợt, ghi ngoại lệ.
4. Codex Sol rà chéo; giải quyết khác biệt; S0 gửi chủ dự án duyệt (D2, D3, danh sách).

## Kiểm tra
- `test_ui_layout_rulebook.py` **đỏ** trên pristine + series hiện tại (bắt được 74 tệp row-spacing 3, gồm pageformatpage và paraindentspacing); có test tự kiểm của công cụ (một .ui mẫu tốt và xấu).
- `hst_dialog_layout_check.py` đỏ trên Trang và Đoạn văn (3 px), có test tự kiểm trên cửa sổ dựng sẵn.
- Danh sách: mỗi mục có ≥ 2 nguồn bằng chứng; mọi `.ui` gán đúng một đợt (script kiểm không trùng).

## Rủi ro
| Rủi ro | K × T | Giảm thiểu |
|---|---|---|
| Xếp hạng chủ quan khi không có telemetry | Cao × Trung bình | Công thức điểm công khai + rà chéo Codex + chủ dự án duyệt |
| Đo cắt chữ qua a11y sai trên gtk3 (lệch 27 px đã biết khi có thanh menu) | Trung bình × Thấp | Hộp thoại không có thanh menu; dùng toạ độ tương đối trong hộp thoại |
| Trang dùng chung kéo nhiều hộp thoại vào một đợt | Chắc chắn × Thấp | Chấp nhận; cân lại số lượng giữa các đợt |

## Hoàn tác
Chỉ thêm công cụ và báo cáo; xoá là xong.
