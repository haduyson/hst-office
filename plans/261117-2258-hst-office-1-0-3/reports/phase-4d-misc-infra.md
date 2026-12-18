# Pha 4d: việc nhỏ + hạ tầng (HST Office 1.0.3)

Nhánh `feat/misc-1.0.3` (worktree `/home/wt-103-misc`, gốc `feat/lo-26.8.3.1`), hạ tầng `feat/build-infra-parallel`.
Cập nhật: 18/11/2026 (Asia/Saigon). Đang chạy, xem mục "Đang chờ".

## 1. Không hiện hộp chào khi phần mềm khác điều khiển
- Nguyên nhân: job `StartupPromptsJob` (onFirstVisibleTask) chạy chuỗi câu hỏi giống nhau cho mọi lần khởi động. Một
  client UNO (`--accept`), `--headless`/`--invisible`, chuyển đổi, in, máy chủ COM (`--nodefault --nologo`) làm hiện
  cửa sổ đầu tiên là job chạy, hộp chào (modal) chặn lời gọi API. Chỉ bỏ hộp chào thì câu hỏi "mở tài liệu bằng HST
  Office?" sẽ hiện thay, nên bỏ cả hai.
- Sửa (eedc377d): `hst_office/automation_start.py` (mới) đọc dòng lệnh office đã phân tích qua `osl_getCommandArg`
  (ctypes vào sal đã nạp sẵn); `startup_prompts.py` chỉ đổi `execute()` + 2 hàm mới, không đụng `run()` (nhánh updater
  sửa `run()`), không đụng `welcome_dialog.py`/`dialogs.py`. Hộp chào và câu hỏi giữ trạng thái, hiện ở lần khởi
  động kế tiếp do người mở. `--norestore` đứng một mình không tính là tự động. Biến `HST_OFFICE_INTERACTIVE_START=1`
  cho bộ kiểm runtime (hst_gui, windows_gui_office, lo_session đã đặt sẵn). Lõi #12 (core-bugs) không có code để gộp.
- Test: `tests/unit/test_automation_start.py` (8 ca, gồm đọc osl thật bằng libuno_sal của LibreOffice hệ thống);
  toàn bộ tests/unit: 2472 OK. Runtime Linux: `tests/runtime/check-startup-prompts.py` thêm ca "automated" — chạy
  trên bản 1.0.2 (AppImage) chép đè 2 tệp Python: PASS toàn bộ (lần --accept không hộp chào/câu hỏi; lần sau của
  người: hộp chào hiện). Chứng minh luôn đường `ctypes.CDLL(None)` → osl trong soffice.bin Linux.
- HST5 (MSI q261118-121342-b049, ảnh quản trị `msiexec /a`, phiên riêng kiemtra, giữ khóa console 13:18–13:35):
  hồ sơ mới + `--accept` → chỉ cửa sổ "HST Office", không hộp chào, không câu hỏi; hồ sơ mới, khởi động thường →
  "HST Office chào đón bạn" hiện. PASS. macOS dùng đường dự phòng nạp `libuno_sal.dylib.3` cạnh pyuno nếu
  `CDLL(None)` không thấy symbol; chưa kiểm trên máy thật.

## 2. Slides ▸ thư viện Chủ đề trên Windows
- Nguyên nhân (đã chứng minh bằng mã nguồn): `hst-ribbon-ux-gallery-fit.patch` co thư viện theo bậc ribbon (6/4/3
  chủ đề) bằng cách đặt cỡ cho `GtkScrolledWindow "hstthemescroll"`. Bộ dựng VCL (Windows, macOS, Qt, headless) xóa
  cửa sổ cuộn có con tự cuộn (`VclBuilder::cleanupWidgetOwnScrolling`), nên `weld_scrolled_window()` trả null →
  `HstApplyColumns()` không làm gì → luôn rộng 680 px (~6 chủ đề) ở mọi bậc. Linux GTK không bị.
- Sửa (d33bca34): `hst-slides-theme-gallery-columns-vcl.patch` (ngay sau gallery-fit, không phải tệp ribbon):
  khi không có cửa sổ cuộn thì đặt cỡ IconView = số cột × item width thật + khung. Test mới
  `svx/qa/unit/HstThemeGalleryColumnsTest.cxx` trong CppunitTest_svx_unit (headless = bộ dựng VCL, giống Windows).
- HST5 (cùng MSI): Slides ▸ Thiết kế, PrintWindow ở cửa sổ 1920/1366/1100 px: 6 / 6 / 4 chủ đề một hàng (thư viện
  nay co theo bậc ribbon; trước đây VCL luôn ~6). Ở 1366 ribbon Windows còn ở bậc lớn nên vẫn 6 (khác Linux do độ
  rộng các nhóm khác); bậc 3 chủ đề chưa gặp ở ≥1100 px. Ảnh: `/data/hst-agents/misc-103/tp/design-*-top.png`.
- Thin-hook: 17 dòng trong tệp LO (`ThemeColorsToolBoxControl.cxx`, sửa hàm HST đã có) + 1 dòng `.mk`; 41 dòng HST
  (tệp test mới, `LicenseRef-HST-Proprietary`).

## 3. Mở tệp ~50 MB nhanh hơn
- "Nhanh hơn nữa" = tiếp `debugger-261115-0035-large-office-open.md`: xlsx-formats 50 MB mở 263–305 s (Linux),
  235 s (HST4) sau row cache + F1.
- Đo lại 1.0.2 (AppImage, Linux Xvfb, `scripts/perf/large-file-open.py --mode gui`, tệp tổng hợp
  `xlsx-formats-50mb.xlsx` 48,4 MB do `large_file_fixtures_sized.py` sinh, không dùng tệp người dùng): mở 295,1 s,
  RAM đỉnh 1,39 GB. perf: ~85 s đầu ở luồng nhập sheet, ~190 s còn lại ở tính chiều cao dòng (rải rác, font/định
  dạng điều kiện, các bản vá trước đã xử lý phần lớn).
- Nguyên nhân chứng minh (perf DWARF trên build có symbol): trong luồng nhập, `ScRangeList` copy-ctor + memmove/malloc
  ≈ 22 % tổng mẫu (≈ 40 % của luồng nhập), gọi từ `SheetDataBuffer::addColXfStyles` → `addIfNotInMyMap`: lambda của `find_if` nhận
  `const std::pair<FormatKeyPair, ScRangeList>&`, còn value_type của map có khóa const → mỗi phần tử được duyệt bị
  chuyển thành pair tạm, chép cả danh sách vùng, cho mỗi khóa tìm.
- Sửa (c6221321): `hst-calc-xlsx-style-ranges-no-copy.patch`, lambda nhận đúng value_type. Không đổi kết quả (cùng
  phần tử, cùng thứ tự so sánh). Thin-hook: 3 dòng trong tệp LO, 0 dòng HST (sửa kiểu, không có logic mới).
- Trước (gói VM103 q261118-080145-4b77 = feat/lo-26.8.3.1@0d192ed4): mở 274,2 / 265,6 s (+288,8 s ở lần chạy có
  perf). Sau (gói GitHub run 44251416542, @f160da47, cùng bộ đo, cùng tệp, Xvfb, gui, 2 lần): 268,0 / 274,8 s,
  RAM đỉnh 1,37 GB. **Không có cải thiện đo được** (trong nhiễu ±10 s).
- Vì sao: profile gói nền 26.8.3.1 cho thấy chép ScRangeList chỉ còn ~2,9 % mẫu (trên 1.0.2/26.8.1.1 là 15,8 %), nên
  phần sửa chỉ tiết kiệm vài giây ở luồng nhập. Profile gói sau xác nhận chép ScRangeList đã biến mất. Bản vá đúng
  và vô hại, tôi giữ lại; nhưng mục "mở 50 MB nhanh hơn" chưa đạt.
- Điểm nóng còn lại (26.8.3.1): ~9–10 % mẫu là memmove trong luồng chính, đường `ScDocShell::UpdateAllRowHeights`
  → hàm ẩn trong libsclo (gói đã strip nên chưa gọi tên được); còn `SfxItemSet::Get` 3–7 %. Cần một build Linux
  26.8.3.1 có symbol để chỉ đúng hàm trước khi sửa tiếp (có thể là chép vector trong bộ đệm chiều cao dòng).
- GitHub run 44283159169 (nền cùng nơi dựng) đã hủy theo coordinator: profile đã giải thích kết quả.
- Kết luận: bản vá giữ (đúng, vô hại); "mở xlsx 50 MB nhanh hơn" CHƯA đạt trên 26.8.3.1 (~270 s, Linux Xvfb). Đã thêm
  dòng #21 vào backlog 1.0.3: "Mở xlsx 50 MB chậm (~270 s), điểm nóng tính chiều cao hàng".
- Cần để làm tiếp (coordinator quyết định, tôi không sửa infra): hàng đợi không có cờ symbol; configure Linux không
  có `--enable-symbols`, nên instdir của slot VM103 nhiều khả năng còn bảng symbol (instdir cũ trên máy chủ: "not
  stripped", 42 730 symbol cục bộ trong libsclo.so). Xin: (a) xem chỉ-đọc `file`/`nm -C` của
  `instdir/program/libsclo.so` trên slot VM103 sau một build feat/lo-26.8.3.1; nếu có symbol thì chạy
  `scripts/perf/large-file-open.py` + `perf record --call-graph dwarf` trên instdir đó với xlsx-formats-50mb; (b) nếu
  không có: một build slot `--enable-symbols=sc` của feat/lo-26.8.3.1 rồi cùng phép đo perf.
## 4. Hạ tầng
- (a) `test_error_report_install_id` (b31316df, nhánh sản phẩm vì test nằm trong `tests/unit` của sản phẩm): nguyên
  nhân `createdAt` lấy `utc_now()` ở hai lần dựng payload (xem trước và so sánh); qua mốc giây là khác. Chứng minh:
  ép `time.gmtime` tăng 1 s mỗi lần gọi → bản cũ 1 FAIL, bản mới 0. Sửa: cố định `utc_now` trong ca xem trước.
- (b) "prio 0" với `--integrator` (infra e8bde2da): hiển thị đúng, ưu tiên sai. `--integrator` hứa "priority above
  50" nhưng giữ mặc định 0. Nay không truyền `--priority` thì integrator nhận `integrator_priority` = 60 (trên trần
  agent 50, dưới train 70); giá trị tường minh giữ nguyên. Test: `test_an_integrator_submit_without_priority_goes_before_agents`;
  100 test hàng đợi OK. e8bde2da đã được coordinator deploy (infra-current = infra-e8bde2da86ca).
- (c) desktop-macos.yml (274fd499): job `sign` chạy khi `!cancelled()`; mỗi chân tải dmg của kiến trúc mình bằng
  `pattern:` (không có artifact thì không lỗi), bước "Check this architecture was built" đặt `built=true` hoặc ghi
  cảnh báo "Signing skipped"; các bước ký/công chứng/tải lên theo `built`. `scripts/check-workflows.py` cập nhật điều
  kiện job; 22 workflow hợp lệ, test_check_workflows OK. Chỉ chạy trên main nên chưa chạy thật.

## Build
- Linux gói: GitHub run 44251416542 (@f160da47; run 44248756886 và 44249872171 lỗi SSL ở bước tải tarball, coordinator đã sửa fetch-sources; job VM103 q261118-121315-7882 đã hủy); Linux test (svx_unit, sc_subsequent_filters_test2): q261118-121316-ef61;
  Windows: q261118-121342-b049. Baseline đo: q261118-080145-4b77 (feat/lo-26.8.3.1@0d192ed4).
- Series: 440 bản vá áp sạch (`apply-patches.sh --check` trên các tệp gốc giải nén từ tarball 26.8.3.1).

## Việc mở (chuyển tiếp)
- Mục 3: backlog #21, cần build có symbol (xem trên).
- macOS: hộp chào/automation và thư viện Chủ đề chưa kiểm trên máy thật (đường VCL giống Windows).
- sc_subsequent_filters_test2 3/82 FAIL (cú pháp công thức Excel A1): so với nền ở q261118-140703-1a63, do worker pha 1
  xử lý.

## Dọn dẹp
- HST5: đã xóa ảnh cài `D:\hst-test\misc-103\img`, hồ sơ, MSI; còn ~5 MB script/log (có `.hst-owner`). Khóa console
  đã nhả 13:35. Không đụng USB token. Xvfb :173 của tôi đã dừng; không còn soffice của tôi.
- Máy chủ: `/data/hst-agents/misc-103` còn tệp mẫu 50/10 MB (~115 MB), AppImage 1.0.2 giải nén, các gói đo; xóa được
  khi không cần đo lại.

## Ghi chú
- `/data/hst-upstream/libreoffice-26.8.3.1` KHÔNG phải bản gốc: đã có bản vá HST (vd. `m_xHstScroll`, chuỗi "HST
  Office" trong sw). Tôi dùng tarball `/data/hst-upstream/dl-26.8.3.1/` để có tệp gốc.
- Ứng viên tách logic (thin-hook) sau này: `hst-ribbon-ux-gallery-fit.patch` (~60 dòng logic thư viện trong svx/sd),
  `hst-calc-condformat-row-results-cache.patch` (bộ đệm theo dòng, ~150 dòng), `hst-calc-pattern-registry-hash-index.patch`.

Status: DONE_WITH_CONCERNS
Summary: Hộp chào khi bị điều khiển, cột thư viện Chủ đề (Windows) và 3 mục hạ tầng xong, đã kiểm (HST5, test đơn vị,
svx_unit). Mục mở xlsx 50 MB: bản vá bỏ chép ScRangeList giữ lại nhưng không nhanh hơn đo được (~270 s); chuyển thành
backlog #21 với điểm nóng `ScDocShell::UpdateAllRowHeights` (~9–10 % memmove).
Concerns/Blockers: (1) #21 cần build 26.8.3.1 có symbol — coordinator quyết định; (2) chưa kiểm macOS thật; (3) 3 lỗi
sc_subsequent_filters_test2 chờ so với nền (pha 1).
