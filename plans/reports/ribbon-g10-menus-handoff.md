# Bàn giao G10 (2): tách nhóm quá lớn thành nút "Nhãn ▾"

Người viết: fullstack-developer (feat/ribbon-adaptive), 15/11/2026. Đây là bản ghi bàn giao, không phải tài liệu sản phẩm.

Quyết định của chủ dự án (15/11/2026): đưa cả ba mục G10 vào 1.0.2. Mục (2) giao cho một tác tử riêng, làm trên một nhánh mới tách từ rc/1.0.2-batch5 sau khi feat/ribbon-adaptive đã được gộp vào.

## Ranh giới tệp

Tác tử (2) sở hữu:
- các menu .ui mới trong notebookbar.ui (khối GtkMenu và nút ManagedMenuButton);
- các mục KeyTip mới trong data/ribbon/keytips-office-parity.json;
- l10n/vi-overrides.jsonl;
- mô tả tooltip của các lệnh mới.

feat/ribbon-adaptive giữ:
- vcl/inc/HstRibbonRegrow.hxx;
- data/ribbon/adaptive-ladders.json;
- scripts/patches/generate-ribbon-adaptive-ladders.py;
- hst-ribbon-adaptive-ladders.patch.

Thang gắn với nhóm theo **id GtkGrid** (gd...). PriorityMergedHBox chỉ dùng một thang khi danh sách nhóm trong thang khớp đúng với các nhóm con lúc chạy. Vì vậy:
- Nếu chỉ thay các nút bên trong một nhóm và giữ nguyên id gd..., thì không phải sửa thang.
- Nếu thêm, xoá hoặc đổi tên một nhóm gd..., hãy báo feat/ribbon-adaptive để cập nhật adaptive-ladders.json. Nếu không, thang của thẻ đó sẽ lặng lẽ không còn được áp dụng.

## Các nhóm cần tách

Nhóm được tách phải đạt hai điều:
- ở 1920 px nhóm hiện đủ nhãn cùng lúc với các nhóm khác của thẻ;
- ở 1485 px chỉ còn "nhóm nhỏ nhất đủ để vừa" mất nhãn.

Các lỗi hiện tại lấy từ check-ribbon-labels trên train 019.

| Ứng dụng ▸ Thẻ ▸ Nhóm | Hộp thẻ / id nhóm (thang) | Đề xuất tách (theo bộ tham chiếu) |
|---|---|---|
| Writer ▸ Bố cục ▸ Sắp xếp (18 lệnh) | pmhbLayout / gdLayoutObjects | Vị trí ▾, Bao quanh văn bản ▾ (Không, Song song, Tối ưu, Trước, Sau, Xuyên qua, Sửa đường viền), Tiến lên ▾ (Tiến một, Nâng lên trên), Lùi xuống ▾ (Lùi một, Hạ xuống dưới), Căn chỉnh ▾, Nhóm ▾, Xoay ▾; giữ "Chọn" và "Vị trí và kích cỡ" là nút có nhãn |
| Sheets ▸ Dữ liệu ▸ Phân tích (10 phép kiểm định) | pmhbData / gdFunctionsStatistics | Một nút lớn "Phân tích dữ liệu ▾" chứa 10 lệnh |
| Sheets ▸ Bố trí trang ▸ Sắp xếp (tuỳ chọn, chủ dự án muốn làm) | pmhbLayout / gdLayoutObjects (calc) | Tiến lên ▾, Lùi xuống ▾, Căn chỉnh ▾, Nhóm ▾, Xoay ▾; "Chọn" và "Ngăn dẫn hướng" có nhãn |
| Vẽ ▸ Sắp xếp ▸ Sắp xếp (tuỳ chọn) | pmhbArrange / gdArrangePositioning | Tiến lên ▾ (Tiến một, Nâng lên trên), Lùi xuống ▾ (Lùi một, Hạ xuống dưới) |
| Vẽ ▸ Sắp xếp ▸ Xoay và lật (tuỳ chọn) | pmhbArrange / gdArrange | Xoay ▾ (Xoay, Lật dọc, Lật ngang) cạnh nút "Biến đổi ▾" đã có |
| Writer ▸ Xem lại ▸ Thay đổi (tuỳ chọn) | pmhbReview / gdReviewResolveChanges | Chấp nhận ▾ (Chấp nhận, …và chuyển đến kế tiếp, …tất cả), Từ chối ▾ (tương tự); giữ Trước và Tiếp là nút có nhãn |

Giá trị fold hiện tại (nhóm cuối cùng thu sau cùng), để đối chiếu:
- writer pmhbLayout: gdLayoutObjects, gdLayoutParagraphLayout, gdLayoutPageLayout
- calc pmhbData: gdFunctionsStatistics, gdDataSubtotal, gdFunctionsGoalSeeker, gdDataExamination, gdDataSort, gdDataSources
- draw pmhbArrange: gdArrangeCombination, gdArrange, gdArrangeGrouping, gdArrangePositioning
- writer pmhbReview: gdReviewProtect, gdReviewCompare, gdReviewResolveChanges, gdReviewTrackChanges, …

Cụm Phóng to/thu nhỏ (G10 mục 3) và quy tắc "giữ nhãn khi còn chỗ" (mục 1) do feat/ribbon-adaptive làm. Không tách hai phần này.

## Cách khai báo một nút ▾ trong notebookbar.ui

Mẫu đã chạy được: btnHstArrangeTransform trong sd/uiconfig/sdraw/ui/notebookbar.ui, do hst-ribbon-ux-impress-draw.patch thêm vào.

1. Đặt một khối menu ở mức trên cùng của tệp, cạnh các `GtkMenu id="Menu ..."` khác:
   ```xml
   <object class="GtkMenu" id="Menu HstTransform">
     <property name="visible">True</property>
     <property name="can-focus">False</property>
     <child>
       <object class="GtkMenuItem" id="MenuHstTransform-Shear">
         <property name="visible">True</property>
         <property name="can-focus">False</property>
         <property name="action-name">.uno:Shear</property>
       </object>
     </child>
   </object>
   ```
   Mục menu lấy nhãn và biểu tượng từ lệnh UNO, nên không cần chuỗi mới.
2. Đặt nút trong GtkGrid của nhóm. Id có dạng `"<id nút>:<id menu>"`:
   ```xml
   <object class="svtlo-ManagedMenuButton" id="btnHstArrangeTransform:Menu HstTransform">
     <property name="label" translatable="yes" context="TabbedImpress|hstUXtransformMenuButton">Transform</property>
     <property name="visible">True</property>
     <property name="can-focus">True</property>
     <property name="focus-on-click">False</property>
     <property name="receives-default">False</property>
     <property name="valign">center</property>
     <property name="vexpand">True</property>
     <property name="relief">none</property>
   </object>
   ```
   Chuỗi nguồn viết tiếng Anh. Bản tiếng Việt đầy đủ dấu đi qua l10n/vi-overrides.jsonl.
3. Tooltip: thêm `<property name="hst-ribbon-description" translatable="yes" context="Tabbed...|hstUxTip">…</property>` (ví dụ btnHomeBackColor trong Writer). Bản dịch cũng đi qua vi-overrides.
4. KeyTip: thêm mục vào `commands` trong data/ribbon/keytips-office-parity.json, dạng module → id thẻ → id nút hoặc lệnh → [chữ cái, điều khiển tương ứng của bộ tham chiếu]. Lấy chữ cái từ data/ribbon/office-keytips-reference.json. Tệp này được sinh bởi scripts/ribbon/build-keytips-parity.py và là nguồn của HstKeyTipOffice.hxx.

Quy tắc của dự án:
- series chỉ được thêm vào cuối;
- hunk .ui/.po chỉ viết dựa trên tarball gốc;
- chạy scripts/patches/gla11y-fresh-tree.sh mỗi khi chạm .ui;
- fresh-apply2.sh phải kết thúc bằng 0 và luôn dùng thư mục ra riêng;
- tệp tự viết không quá 199 dòng.

## Kiểm tra xác nhận

- `tests/runtime/check-ribbon-labels.py` ở 1920 và 1485 px, 4 ứng dụng. Mục tiêu: 0 lỗi ngoài allow-list. Bài này chỉ xét nút nhỏ, cao dưới 45 px và rộng không quá 40 px. Nút ▾ có nhãn sẽ tự đạt.
- `check-ribbon-home-fit.py` 88/88; `check-ribbon-tabs.py` 41/41; `check-ribbon-chevron.py` 7/7. Chạy chung qua bộ ribbon, như layout-checks của feat/ribbon-adaptive.
- KeyTips:
  - `tests/runtime/check-ribbon-keytips.py` và `check-keytips-office-parity.py` (Linux);
  - `check-windows-keytips-office-parity.py` (Windows);
  - `scripts/check-keytips-parity.py` và kiểm thử đơn vị `tests/unit/test_keytips_office_parity.py`.
- Tooltip: phép kiểm tra rê chuột của feat/ribbon-tooltips. Hỏi tác tử tooltips tên bài kiểm tra.
- gla11y không vi phạm quy tắc ribbon nào; fresh apply ra 0.

## Danh sách lỗi cơ sở (train 019, trước mục 1 và 3)

Danh sách đầy đủ đã gửi điều phối lúc khoảng 08:15. Kết quả máy đọc: /data/hst-agents/radapt/layout019/check-ribbon-labels/results.json. Sau khi mục (1) vào train, danh sách sẽ ngắn lại; hãy đo lại trên train đó trước khi chọn nhóm cần tách.
