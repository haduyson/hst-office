# Phát hiện từ fix/ribbon-home-alignment (giao cho P2 và P3)

Người ghi: Lead (fullstack-developer). Ngày 15/11/2026, 23:20 (Asia/Saigon). Nhánh `fix/ribbon-home-alignment` dừng tại đây; P2 tiếp quản commit `fce43525`
(`hst-ribbon-large-menu-labels.patch`). Ảnh nằm trong `/data/hst-agents/home-align/`: `before/` là gói rc 3f3a7555, `after/` là gói đó cộng overlay vcl của fce43525.

## 1. Nút menu lớn: ▾ nằm cạnh icon, nhãn cao hơn các nút lớn khác (P2)

Hiện tượng (ảnh chủ sở hữu `/home/img/sole1.jpg`, Writer ▸ Trang đầu ▸ Chỉnh sửa): "Chọn" có ▾ nằm bên phải icon, nhãn cao hơn "Kiểu ▾".

Nguyên nhân:
- `svtlo-ManagedMenuButton` là một `MenuButton` của VCL. Với `mnDDStyle == PushButtonDropdownStyle::MenuButton`, `PushButton::ImplDrawPushButtonContent`
  (upstream `vcl/source/control/button.cxx`, khoảng dòng 854–886) dành một cột bên phải rộng 2 × (cao chữ/2 + 1) cho ▾. Nó căn ▾ giữa theo chiều dọc
  của cả nút, rồi vẽ icon và nhãn trong phần còn lại.
- `.ui` đặt `valign=center` và `vexpand=True`, nên cả khối icon + nhãn được căn giữa trong 2 hàng. Các nút lớn của toolbox thì xếp từ trên xuống.
- Một số nút menu lớn dùng icon `sc_` 16 px thay vì `lc_` 24 px: Writer `imgHomeHstSelect` (`sc_selectall`), Sheets `imgHomeHstCellsInsert`
  (`sc_insertcell`) và `imgHomeHstCellsDelete` (`sc_deletecell`). Các nút lớn khác dùng `lc_` hoặc `cmd/32`.

Danh sách nút menu lớn có `image-position=top`, đều bị lỗi như trên:
- Writer: Select, Shapes, Breaks, UILanguage, Table Delete/Select, Image/Draw Wrap.
- Sheets: Cells Insert/Delete/Format, Sort & Filter, Find & Select, Shapes, Margins, Orientation, Size, Print Area, Breaks, Other Sources, Data Analysis, UILanguage.
- Slides: Shapes ×2, UILanguage.
- Vẽ: Shapes, Forward, Backward, Rotate, Transform, UILanguage, Snap.

Cách sửa đã thử trong fce43525:
- `applyToMenuButton` trong `HstRibbonLadder.cxx`: nút menu có ảnh ở trên nhận nhãn dạng hình mẫu (tối đa 2 dòng, ngắt ở dấu cách cân nhất, ▾ cuối dòng 2;
  nhãn một từ thì ▾ đứng riêng dòng 2). Nút đặt `WB_WORDBREAK`, `SetDropDown(PushButtonDropdownStyle::NONE)`. Tên truy cập vẫn là nhãn gốc.
  Ở bậc S nút chỉ còn icon và ▾ của VCL như cũ.
- Đổi ba icon `sc_` ở trên sang `lc_` trong `.ui`.

Kết quả đo trên overlay (`after/edit-before-after.png`): "Chọn" có ▾ ở dòng 2, icon lớn.

Còn lại cho P2:
- Nút vẫn căn giữa theo chiều dọc. Hình mẫu đặt icon ở đỉnh, ô 32 px, đệm trên 5 px, nhãn cao dòng 15 px. Dòng 1 của "Chọn" vẫn cao hơn dòng nhãn của "Dán" và của "Kiểu ▾" chừng 8–10 px.
- Hình mẫu chia nút có menu thành 2 vùng bấm. fce43525 chưa làm phần này.
- Không sửa `button.cxx`: mọi thay đổi nằm ở tầng ribbon.

## 2. "Kiểu ▾" (nhóm thu C) có nhãn thấp hơn (P1/P2)

"Kiểu ▾" là nút của nhóm Kiểu đã thu (`DropdownBox`, `hst-ribbon-tools-bare.patch`). Nút có `valign=Fill` và `vexpand`, nên icon + nhãn nằm giữa cả chiều cao thân, nhãn thấp hơn
nhãn "Dán" khoảng 9 px.

Hình mẫu: nút C cao 98 px, tên nhóm nằm đúng đường tên nhóm (plan 4.1).

Ở 1920 px nhóm Kiểu bị thu là do dự trữ 3 × 106 px của `hexpand` (plan, kết luận 2). Phần này thuộc P1.

## 3. Tìm và Thay thế (P2/P7, chủ yếu do icon)

Đã đo trên ảnh phóng 4 lần (`before/edit-zoom.png`): mép trái icon và mép trái chữ của hai nút trùng nhau ±1 px. Hai toolbox xếp đúng một cột.

Cảm giác lệch đến từ nét vẽ:
- `cmd/sc_recsearch.png` (Tìm) là kính lúp nét mảnh, vòng tròn lệch về bên phải ô 16 px;
- icon của `.uno:SearchDialog` (Thay thế) là kính lúp có chữ "a", đậm và lấp đầy ô.

Đề xuất cho P7 (nội dung `.ui`) hoặc nhánh icon: dùng hai icon cùng họ nét. Hình mẫu dùng icon Colibre `sc_recsearch` / `sc_searchdialog`; nên so lại với icon của bộ
`hst_classic`. Không phải lỗi bố trí.

## 4. Thư viện Kiểu trống ở 2400 px (P3)

**Đính chính (16/11, theo P3):** nguyên nhân thật trên gtk3 là `set_size_request(n*106, -1)` trong `hst-ribbon-styles-gallery-states.patch`; lệnh này xóa height-request 60 nên thanh cuộn chỉ còn 2 px. Kết luận "chỉ do Xvfb" ở dưới là **sai**; P3 sửa trong patch của mình.

- Linux Xvfb (gói rc 3f3a7555, cả train 013/019/035 cũ): dải thư viện rỗng, không ô nào, kéo giãn hết chỗ trống.
- Windows HST5, MSI 1.0.2 (`/data/hst-agents/release-1.0.2-prep/artifacts`), có tài liệu mở, 1920 / 2400 (cửa sổ tối đa 1940) / 1485:
  thư viện **có ô** ("Kiểu dáng đoạn văn mặc định", "Văn bản nội dung", "Tiêu đề 1"), ảnh `win/win-gal2.png`.

Kết luận:
- Ô trống chỉ xảy ra dưới Xvfb, không có trên bản 1.0.2 Windows. Dưới Xvfb ô phông còn báo "Times New Roman ⚠" (thiếu phông trên máy dev). Nghi ô xem trước vẽ bằng phông của kiểu và
  không vẽ được khi thiếu phông. Chưa kiểm trên một máy Linux có giao diện thật.
- Trên Windows có lỗi thật khác:
  - thư viện chỉ hiện 2–3 ô kèm thanh cuộn dọc nằm giữa;
  - tên ô hai dòng ("Kiểu dáng đoạn văn mặc định"), trong khi hình mẫu dùng ô 1 dòng tên ngắn (D6);
  - ở 2400 px dải thư viện giãn ra nhưng chỉ có 3 ô.

  Đây đúng là phạm vi P3 (ô 96 px, 6/4/3 ô, không giãn).
- Gợi ý cho P3: dựng Xvfb có Times New Roman (hoặc phông thay thế) để kiểm ô xem trước dưới Linux. Kiểm thêm khi tài liệu chưa có kiểu nào được dùng.
