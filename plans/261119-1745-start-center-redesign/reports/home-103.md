# home-103: Trang chủ (Start Center) mới cho HST Office 1.0.3

Cập nhật: 19/11/2026 22:50 (Asia/Saigon).
- Nhánh `feat/start-center-1.0.3`, tách từ `origin/rc/1.0.3` b1b273d7.
- Worktree `/home/wt-103-start-center`.
- Patch duy nhất: `patches/libreoffice/hst-start-center-redesign.patch`, ở cuối series, áp với `--fuzz=0` sạch.

## Thiết kế (S0 duyệt 19:20)
- Cửa sổ mới `HstStartCenterWindow` (InterimItemWindow) với `sfx2/uiconfig/ui/hststartcenter.ui`. Logic nằm trong tệp HST mới, giấy phép LicenseRef-HST-Proprietary, không chép mã LO:
  - `sfx2/source/startcenter/hststartcenterwindow.cxx`: bố cục co giãn, màu sáng/tối, menu, ô tạo nhanh, HASON TECH, phím tắt, F6.
  - `hststartcenterfiles.cxx`: bảng Gần đây, Được ghim (vẽ 2 dòng), tìm kiếm, ghim, menu ⋯.
  - `hststartcenterpaint.cxx`: bảng màu và glyph tự vẽ (sạch bản quyền).
  - `hststartcenterrecent.cxx`: đọc lịch sử. Biểu tượng chọn theo phần mở rộng (không đọc đĩa); giờ của tệp đọc trên luồng phụ.
  - `hststartcentersearch.cxx`: tìm có/không dấu (ICU NFD, bỏ dấu, đ→d, chữ thường).
- **Móc mỏng:** `sfx2/source/dialog/backingcomp.cxx` đổi 4 dòng (`BackingWindow` → `HstStartCenterWindow`).
- `BackingWindow`, `startcenter.ui`, `hst-start-center-banner.patch` và `hst-unsaved-documents-entry.patch` giữ nguyên, không sửa tệp của ribbon.
- **Số dòng, móc so với HST:**
  - Tệp LO: 4+/4- (`backingcomp.cxx`), 7 dòng makefile (Library_sfx, UIConfig_sfx, Module_sfx2), 240 dòng dịch vi trong `messages.po`.
  - Tệp HST mới: 3543 dòng, gồm .ui 883, mã 2268, test 336 + .mk 56.

## Chức năng
- **Cột trái:**
  - Logo HST OFFICE.
  - Menu gồm Trang chủ, Tài liệu mới, Mở tệp, **Tài liệu chưa lưu** (thêm theo quyết định 19:20; `org.hst.office.vi:UnsavedDocuments`), Gần đây, Đã ghim, Cập nhật HST Office (`org.hst.office.update:Check`).
  - Không có "Được chia sẻ" hay tài khoản.
  - Dưới đường kẻ là khối "Các giải pháp chuyển đổi số của HASON TECH": banner `HstBannerWidget` dùng nguyên (feed ký số, tải nền), 6 giải pháp (UTM medium=start-center) và "Xem thêm…".
  - Nền xanh nhạt khi sáng.
- **Giữa:**
  - "Chào mừng bạn quay lại".
  - Ô tìm kiếm có kính lúp bên trong, lọc có/không dấu.
  - 3 ô Văn bản / Bảng tính / Trình chiếu, giữ id `writer_all`/`calc_all`/`impress_all`; `draw_all`/`math_all`/`database_all` được giữ nhưng ẩn.
  - Bảng Gần đây: biểu tượng loại tệp, Tên, Đã mở, biểu tượng thư mục và Vị trí, ghim, menu ⋯ (Mở / Mở vị trí tệp / Ghim–Bỏ ghim / Xóa khỏi danh sách). Hàng cao gấp khoảng 1,4 lần.
- **Phải:** thẻ "Được ghim" có viền. Mỗi mục có biểu tượng và tên, dòng 2 là thư mục. Ghim dùng cờ `Pinned` của lịch sử LO nên còn sau khi khởi động lại.
- **Co giãn:** dưới 1180 px logic thì cột ghim gập; dưới 860 px thì menu chỉ còn glyph. Không có cuộn ngang; cột trái cuộn dọc khi thiếu chỗ.
- **Bàn phím:** F6/Shift+F6 chuyển vùng. Enter trong ô tìm đi tới tệp đầu tiên. Space ghim. Phím menu mở menu ngữ cảnh. Ctrl+N/O/Q vẫn chạy. Tên trợ năng có cho mọi nút.

## Lỗi gặp và cách sửa
1. **Test không biên dịch hay link được** (q…8f76, q…765b): `.mk` thiếu `libxml2`, rồi thiếu `subsequenttest` (UnoApiTest). Đã bổ sung.
2. **Segfault trong constructor trên VCL** (q…cc08):
   - Nguyên nhân: VclBuilder gộp GtkScrolledWindow bọc GtkTreeView vào list, nên `weld_widget("recentscroll")` trả về null. GTK vẫn chạy, nên Windows cũng sẽ lỗi.
   - Tái hiện bằng overlay + svp + gdb.
   - Sửa: khi không có scrolled window thì dùng chính list (815d44bc).
3. **Hai test đỏ còn lại** (q…f090):
   - (a) Trên VCL, `Text` của một hàng là các cột nối bằng tab, nên test đọc cột tên.
   - (b) `PostKeyEvent` gửi phím "external", không qua key listener của `connect_key_press` trên VCL. Phím gõ thật thì vẫn đi qua listener.
   - Sửa: `PreNotify` cũng xử lý Space khi list có focus. Không bị xử lý hai lần, vì phím đã được nhận thì dừng sớm.
4. **Ảnh chụp lần 1** cho thấy ô tạo lặp lại hình nền (vẽ hẹp hơn ô lưới) và viền đen quanh cột trái.
   - Sửa: vẽ theo kích thước thực của ô lưới; padding thành margin do cột tự tô. Ở 125 % viền đen vẫn còn khi cột cuộn; đã sửa ở 234264d4, cùng với glyph trên nền field khi tối.
5. **Biểu tượng tệp không hiện:** `insert()` trên GTK ghi biểu tượng vào cột ảnh độc lập, tức cột ghim, rồi glyph ghim đè lên. Sửa bằng `set_image(row, id, -1)`.

## Kiểm thử
- **`CppunitTest_sfx2_hst_startcenter`** (`sfx2/qa/cppunit/hststartcenter.cxx`), thao tác qua UIObject trên widget thật:
  - `testFoldForSearch`.
  - `testMenuItems`: 7 mục, tên trợ năng, hiển thị; không có share/account/avatar/"Được chia sẻ"; Cập nhật → `org.hst.office.update:Check`; Tài liệu chưa lưu → `org.hst.office.vi:UnsavedDocuments`.
  - `testSearchFiltersRecent`: "bao cao", "Báo cáo", "ngan sach" cho 1 dòng; tìm không khớp thì hiện nhãn trống.
  - `testPinPersists`: Enter rồi Space → `isPinned` trong hồ sơ; mở Start Center mới vẫn đọc lại 1 mục ghim.
  - `testTilesCreateDocuments`: tạo đúng Text / Spreadsheet / Presentation.
- **Đỏ:** f2c56c41, chưa có móc, job q261119-195255-4521, Run 5, 1 failure, 2 errors. testMenuItems, testSearchFiltersRecent và testPinPersists đỏ vì Start Center cũ không có widget mới. testFoldForSearch và testTiles qua, vì id ô tạo được giữ.
- **Xanh:**
  - be881554, q261119-212958-b4f1: pass.
  - d7ababf9, q261119-214420-450a: pass.
  - 234264d4, q261119-220253-494e: pass. Đã vào rc/1.0.3 (integrator push e03e0ba4 lúc 22:36).
  - Tip cuối ac441f66, q261119-222027-5afc: pass. Ô tạo vẽ lại khi độ rộng đổi dù chỉ 1 px, nên hết dải lặp 2–3 px ở 125 %. Chưa vào rc vì job còn chạy lúc push; chỉ vào nếu S0 mở thêm vòng rc (merge sạch lên e03e0ba4).
- **Unit:** `tests/unit/test_start_center_redesign.py`, 8 test xanh (menu, không chia sẻ/tài khoản, giải pháp khớp `data/hst/solutions.json`, đủ bản dịch vi, móc ≤ 8 dòng, SPDX). gla11y 0 lỗi nghiêm trọng.

## Kiểm tra trên máy thật (Linux gtk3, Xvfb :396 riêng, 1366×768)
- **Cài đặt thử:** deb RC 1.0.3 (q261119-181920-85f9), chép overlay sfx2+Library_merged của job xanh q…5afc (ac441f66) vào, cộng `hststartcenter.ui`. `sfx.mo` vi được tạo bằng msgfmt từ `messages.po` của patch, vì overlay không mang .mo.
- **Ảnh chụp:** `/data/hst-agents/start-center-103/shots-new/start-center-{light,dark}-{100,125}.png`. Cả 4 đều PASS: là BackingComp, cửa sổ không vượt 1366×768 (script kiểm cả chiều cao), khối HASON TECH hiển thị.
  - Ở 100 % thấy toàn bộ cột trái.
  - Ở 125 % cột trái cuộn (thanh cuộn overlay của GTK).
- **Khởi động** (soffice.bin → cửa sổ hiện, trung vị 9 lần, `/data/hst-agents/start-center-103/time-start.sh`): cũ 1600 ms, mới 1427 ms. Không chậm hơn, trong ngân sách 50 ms.
- **Windows (HST5):** chưa kiểm. Cần MSI từ d7ababf9 trở về sau; S0 sắp xếp slot.

## So với mockup (yêu cầu của S0 lúc 21:35)
- **Đã làm:**
  - biểu tượng loại tệp ở Gần đây và Được ghim;
  - biểu tượng thư mục ở cột Vị trí; mục ghim có dòng 2 là thư mục;
  - thẻ ghim và bảng có viền; hàng cao khoảng 1,4 lần;
  - kính lúp trong ô tìm (scrolled window không thanh cuộn có viền, image với role static, entry `has-frame=False`; chạy giống nhau trên GTK và VCL);
  - cột trái hiện đủ ở 100 %;
  - nền xanh nhạt cho cột trái khi sáng.
- **Giới hạn, S0 đã chấp nhận:**
  - Góc bo tròn và gradient: weld chỉ cho màu nền phẳng.
  - Dải trống khoảng 35 px dưới thanh menu: nằm ngoài Start Center. Hàng menubar của khung gtk3 chiếm 61 px; bản cũ cũng vậy (component window 707/768).

Status: DONE_WITH_CONCERNS
Summary: Start Center mới đủ chức năng theo yêu cầu và quyết định 19:20. Đỏ: q…4521. Xanh: q…5afc (tip ac441f66); rc/1.0.3 = e03e0ba4 chứa 234264d4 (q…494e); dải lặp ở ô tạo khi 125 % còn trong rc cho đến khi ac441f66 được merge. Bốn ảnh sáng/tối × 100/125 % đều PASS. Khởi động không chậm hơn.
Concerns:
- Các kiểm tra runtime cũ cho Start Center cũ (`tests/runtime/check-start-center-banner.py`, `check-unsaved-documents.py`) cần viết lại cho cửa sổ mới.
- Cần kiểm trên Windows: độ rộng cột TreeView, hàng ghim vẽ tay, ô tìm kiếm.
- `BackingWindow` cũ vẫn được biên dịch nhưng không dùng.
- Ảnh dùng `sfx.mo` tự tạo bằng msgfmt (overlay không mang .mo); bản build đầy đủ sẽ tạo .mo từ cùng `messages.po`.
