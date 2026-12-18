# skin-t1b — Lớp áo tầng 1, đợt điều khiển 2 (cây/danh sách, thanh trượt, thanh tiến độ, khung nhóm, menu bật lên, chú giải)

Cập nhật: 21/11/2026 (giờ Sài Gòn).

## Kết quả chính
- Nhánh `feat/hst-ui-skin-tier1-controls2`, dựa trên `feat/hst-ui-coat-tokens` @894407fc (đã push). Commit cuối: `0b421de9`.
- Patch mới duy nhất: `patches/libreoffice/hst-ui-skin-tier1-controls2.patch`. Nó đứng sau `hst-ui-coat-frame-tokens.patch` và áp được với fuzz 0.
  - Không sửa `series`, `.po`, `vi-overrides.jsonl` hay `.suppr` trên nhánh feat.
  - Các nhánh dựng (không merge) là `build/hst-ui-skin-tier1-controls2` và `build/hst-ui-skin-tier1-controls2-red`.
- Số dòng:
  - Móc trong file LO: +49/−4 dòng ở 7 file, thêm +7 dòng ở 2 makefile.
  - Code HST (LicenseRef-HST-Proprietary): khoảng 1100 dòng, cộng 545 dòng test.
- Không có thay đổi `.ui`. Khi High Contrast bật hoặc khi tắt lớp áo (`UiCoat/Enabled`, `HST_UI_COAT=0`), mọi phần trả về VCL hoặc theme như cũ, và test có kiểm tra điều này.

## Thiết kế
- **Vẽ native** (coat.cxx `isCovered` cùng các bộ vẽ mới):
  - ListNode: mũi tên chevron thay cho tam giác.
  - Slider: rãnh 4 px, phần giá trị màu nhấn, núm tròn có vòng viền.
  - Progress: rãnh bo tròn, phần đã chạy màu nhấn.
  - MenuPopup: nền phẳng, dòng đang chọn bo tròn và thụt vào (giữ nguyên chiều cao dòng), dấu kiểm/radio, đường phân cách, mũi tên menu con.
  - Tooltip: nền và viền phẳng.
  - Lớp áo chỉ vẽ khi nền tảng có vẽ native.
  - Móc mới `ClaimsNativeControl` cho phép nhận Tooltip, và SubmenuArrow ở nơi menu đã vẽ native, chỉ khi lớp áo đang vẽ.
- **Phần không native**, gắn bằng móc mỏng:
  - dòng chọn trong ListBox và SvTreeListBox (`DrawListSelection`, bo tròn và giữ tương phản ≥4,5:1);
  - viền khung cuộn/khung nhóm (`DrawScrolledWindowBorder`, bán kính 2);
  - đường kẻ FixedLine (`DrawSeparatorLine`).
  - Các hàm này từ chối vẽ khi đang ghi metafile.
- **Tô sáng dòng khi rê chuột** trong SvTreeListBox (S0 yêu cầu):
  - MouseMove ghi lại mục đang dưới chuột và chỉ invalidate dòng cũ và dòng mới.
  - Không làm gì khi bật hover-selection, khi rời cửa sổ, hoặc khi lớp áo tắt.
  - Dòng được tô sáng là một vệt nhạt bo tròn (aHover).
- **GTK3 (CSS, chỉ màu và bán kính)**: hover/chọn của treeview và list row, expander, scale, progressbar, frame/scrolledwindow, separator, menu (hover, check, radio, arrow, accelerator, disabled), tooltip.
  - Nút suggested-action có chữ màu aOnAccent, sửa lỗi chữ không đọc được.
- **Lỗi nút "In" vô hình trên GTK (S0 chuyển từ phase 03)**:
  - Nguyên nhân: cả cột điều hướng của thẻ Tệp tin trên GTK đều trống, đã có từ trước bản vá này (xem ảnh của coat-p01 và coat-p05).
  - Các mục điều hướng là `set_custom_button`; nội dung của chúng là CSS `background-image` riêng của widget ở mức ưu tiên APPLICATION.
  - CSS màn hình của lớp áo ở mức APPLICATION+1 và có `button { background-image: none }`, nên xóa mất nội dung đó.
  - Cách sửa: CSS nội dung riêng của widget (`set_custom_button`, `set_background`) dùng mức `WIDGET_CONTENT_CSS_PRIORITY` = mức của lớp áo + 1, vẫn dưới gtk.css của người dùng (có static_assert).
  - Hằng số nằm trong `hst-coat-gtk.hxx`; gtkinst.cxx chỉ thêm 3 dòng.
- **Móc cho phase 06**: phần vẽ menu nằm hết trong `vcl/source/hst/coat/coat-menus.cxx`.
  - `paintSurface` (nền menu) là chỗ phase 06 thêm bo góc nội dung.
  - `highlightRect` (dòng thụt XXS/1 px, giữ chiều cao) và `highlightFill` (màu chọn, có kiểm tra tương phản) dùng lại được.
  - Phần đầu file có ghi chú. Đợt này không làm khung hay cấu trúc menu.

## File
- Móc LO:
  - `vcl/source/outdev/nativecontrols.cxx`
  - `vcl/source/window/decoview.cxx`
  - `vcl/source/window/layout.cxx`
  - `vcl/source/control/imp_listbox.cxx`
  - `vcl/source/treelist/treelistbox.cxx`
  - `include/vcl/toolkit/treelistbox.hxx`
  - `vcl/unx/gtk3/gtkinst.cxx`
  - `vcl/Library_vcl.mk`, `vcl/Module_vcl.mk`
- HST, file mới:
  - `vcl/source/hst/coat/coat-lists.cxx`
  - `coat-list-hover.cxx`
  - `coat-ranges.cxx`
  - `coat-menus.cxx`
  - `coat-groups-tooltips.cxx`
  - `coat-gtk-css-lists-menus.cxx`
- HST, file sửa:
  - `coat.cxx`, `coat-paint.hxx`, `coat-shapes.cxx`, `coat-buttons.cxx`, `coat-fields.cxx`, `coat-gtk-css.cxx`
  - `vcl/inc/hst/coat.hxx`
  - `vcl/unx/gtk3/hst-coat-gtk.{hxx,cxx}`
- Test:
  - `vcl/qa/cppunit/hst/coat-controls2-test.cxx` (14 test) và `vcl/CppunitTest_vcl_hst_coat_controls2.mk`
  - `coat-test.cxx`: phần "không phủ" đổi sang Toolbar.
- Kịch bản chụp: `tests/runtime/coat-controls-shots.py`, gồm navigator, styles, styles-hover, progress, tooltip, compress-image, tip-of-the-day.

## Test và bản dựng
- **Đỏ**: q261120-233551-e5d4. 12/14 test hỏng do assertion, không crash. Hai test còn lại vẫn đạt khi bỏ móc.
- **Xanh**: q261120-233553-07d1 (848d0a0a). `CppunitTest_vcl_hst_coat_controls2` và `CppunitTest_vcl_hst_coat` đều đạt.
- Bản sửa GTK (0b421de9) chỉ chạm gtk3. Chỗ cài CSS GTK không chạy được trong test headless (svp), nên ảnh chụp Linux là bằng chứng đỏ/xanh.
- **Gói**:
  - MSI q261120-233555-4d54 (dựng trên hst4, 7dc968e4). Windows không chứa thay đổi GTK nên MSI này vẫn hợp lệ.
  - Linux q261121-003729-7fa3 (7dc968e4).
  - Linux q261121-021945-bc69 (0b421de9, có bản sửa GTK).
- **Miền .ui**: cả MSI và .deb đều có 0 file mang `domain="hst-…"`.
- **Chi phí tô sáng khi rê chuột** (headless, 500 dòng, đo bằng `ListRepaintTimingForTesting`):
  - di chuột: 590,4 µs so với 541,5 µs khi tắt lớp áo, tức **+9 %**;
  - cuộn một dòng: 2126 µs so với 2347 µs (−9 %, nằm trong nhiễu).
  - Phần chênh khi di chuột đến từ việc vẽ lại hai dòng thật sự (dòng cũ và dòng mới), không phải từ việc theo dõi. Khi chuột vẫn ở trên cùng một dòng thì không có invalidate nào.

## Ảnh trước/sau (trước = `HST_UI_COAT=0`, cùng một gói)
- **Windows 11, HST1, MSI2**: `/data/hst-agents/skin-t1b/review/windows-msi2/shots/`.
  - `controls/`: 56 ảnh cộng 32 ảnh cắt, ở 100/125 % sáng/tối.
  - `frame/`: menu chuột phải, cửa sổ, backstage.
  - `dialogs100/`, `dialogs125/`: 9 hộp thoại × 4.
  - Bản MSI1 cũ ở `review/windows-msi1/`.
- **Linux gtk3 (Xvfb, chạy qua no-hst-telemetry.sh), gói bc69**: `/data/hst-agents/skin-t1b/review/linux/`.
  - `controls/`: 88 ảnh.
  - `frame/`: 56 ảnh.
  - `dialogs/`: 80 ảnh (10 hộp thoại × 4 kiểu × 100/125 %). Kiểu after-light-125 bị lỗi một lần (hộp thoại chính tả không đóng) và đã chụp lại.
  - Cột điều hướng thẻ Tệp tin, có mục "In", nay hiện đủ khi bật lớp áo, cả sáng lẫn tối.
  - Ảnh của gói 7fa3, trước khi sửa GTK, nằm ở `review/linux-7fa3/`: cột điều hướng trống.
  - Chú giải "trước" màu đen trên Xvfb là theme mặc định khi không có compositor; nó cũng hiện ở mục kiểu.
- **Tờ so sánh**: `reports/skin-t1b-controls-before-after.png`.
- **Lỗi chụp đã biết, có từ trước**: insert-image (hộp thoại tệp của hệ điều hành) và print (đóng tài liệu báo "bridge disposed").
- **Điều kiện trên máy test**:
  - Khóa console mỗi lượt dưới 20 phút.
  - Tỉ lệ màn hình trả về 100 % và đã kiểm tra lại.
  - Không động vào USB token và không dùng HST4.
  - Ảnh gói đã gỡ khỏi HST1 và HST3.

## Giới hạn đã biết
- macOS: lớp áo chưa được gọi ở đó (giống tầng 1).
- Viền POPUPSELECT không đổi, vì không có nơi nào dùng.
- Chú giải RichTitle của ribbon thuộc phần ribbon.
- Thanh trượt VCL trên GTK vẫn theo theme. Nền menu GTK thuộc phase 06.
- Lệch 1 px khi RTL và các mức tỉ lệ 125 % giữ hành vi tầng 1.
- Đường phân cách dùng aCardBorder nên khá nhạt.
- Trên Windows tối, chú giải dùng bảng màu sáng, vì Windows vẫn để chữ chú giải màu đen.
