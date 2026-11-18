# Báo cáo kiểm thử geometry ribbon v3

## Kết quả

Đã chuyển acceptance geometry sang dữ liệu logical-pixel thực lấy từ AT-SPI/MSAA. Bộ thu không còn suy bề rộng banner từ bề rộng cửa sổ và không dùng mockup manifest làm số đo.

- `test_ribbon_mockup_collection.py`: 11/11 đạt.
- `test_ribbon_mockup_expected.py`: 24/24 đạt.
- `test_ribbon_mockup_geometry.py`: 12/12 đạt, gồm driver C++ thật cho geometry/grid.
- `py_compile` cho các runtime collector, harness và unit test liên quan: đạt.
- `git diff --check` trong phạm vi tệp kiểm thử sở hữu: đạt.

Không chạy coverage; repository không quy định ngưỡng coverage cho nhóm test này. Không chạy full build theo phạm vi được giao.

## Phạm vi được bảo vệ

- Banner 360–960 × 96 logical px dùng phần còn lại thực đo sau nhóm cuối và khoảng cách 8 px.
- Ribbon/container, caption, block, cột, kích thước nút lớn/nút nhỏ có chữ và widget được lấy từ node accessibility đang hiển thị.
- Nhóm thiếu, banner thiếu, container chung thiếu hoặc field không đo được đều được ghi `unsupported` và làm acceptance thất bại.
- Manifest `data/ribbon/ribbon-layout.json` định tuyến 38 thẻ chính của Writer, Sheets, Slides và Draw. Harness Linux/Windows nhận đủ bốn ứng dụng.
- Fixture UNO hiện hữu tạo table, picture, shape, chart, pivot và header. Harness bổ sung đối tượng Calc OLE, `MediaShape`, `ControlShape`, `Shape3DExtrudeObject`, xem trước in, trang cái và chế độ dàn ý. Với Sheets Table Design, harness chọn A1:B3, dispatch `.uno:InsertCalcTable`, chấp nhận hộp thoại thật rồi chọn một ô trong bảng. Tổng cộng 44/44 thẻ ngữ cảnh có tuyến setup deterministic. Mỗi object được chọn hoặc view mode được dispatch trước khi đọc AT-SPI/MSAA; manifest chỉ định tuyến tên tab và nhóm, không tạo geometry.
- Driver C++ kiểm tra lưới cân bằng 4/7/10 mục, các hàng y=6/32/58, large button tối thiểu 52 px, icon/label mới và chiều cao tăng theo native font.

## Giới hạn và vấn đề còn mở

- Lượt kiểm tra hợp đồng generator đầu tiên phát hiện Writer `gdTableAlignment` sinh hai object cùng ID `bxHstCtxRowHeight`, lần lượt bọc `SetRowHeight` và `SetColumnWidth`; header cũng lặp ID. Sau khi generator cấp ID riêng cho sibling controller và sinh lại scratch/header lúc 07:11:12, contract suite đạt 7/7 và static validator manifest-aware đạt 0 lỗi trên bốn ribbon. Suite kiểm tra đủ 329 group/82 tab, breakdown 1604 top-level + 453 menu + 29 launcher = 2086, 4 mục thành hai hàng 2+2, 43 widget width/packing, Change Case sau Shrink, ID/relation, descriptor uniqueness ở cả bốn state, schema `tiles[3]` và cell header khớp UI thật.

- `scalc/TableDesignLabel` không còn unsupported: nguồn `sc/sdi/cellsh.sdi` định tuyến `SID_INSERT_CALCTABLE` đến `ExecuteDB`, và `cellsh2.cxx` mở `ScDbTableDlg`; vì vậy harness dùng chính command `.uno:InsertCalcTable` và hộp thoại thật thay vì giả lập database range.
- Chưa chạy GUI runtime vì không có build/desktop test trong phạm vi. Unit fixture chỉ chứng minh phép biến đổi node-box, không phải bằng chứng giao diện thật.
- Windows harness không thể nạp trên máy Linux hiện tại vì `ctypes.WinDLL` không tồn tại. Parser MSAA đã được unit test, nhưng cần chạy harness trên Windows ở display scaling 100% để có logical-pixel evidence.
- Accessibility không cho biết chắc mọi command đang enabled. Collector chỉ đo control thực sự xuất hiện và không so số command với toàn bộ item trong manifest.
- Workspace không có `upstream/libreoffice/instdir/program/soffice` và không có X display đang chạy, nên không thể chạy Linux GUI tại chỗ. Build queue Linux `q261118-031622-f36c` cho HEAD `b2dafdb6` thất bại trước compile; không tạo artifact. Lỗi thuộc `scripts/linux/local-build.sh`, hàm `invalidate_stale_translations`, được đưa vào bởi commit `35edc55d` (Ha Duy Son): pipeline `find | sort | head | cut` chạy dưới `pipefail`, nên `sort` lỗi broken pipe khi `head` đóng đầu đọc. Nhánh này đã thay riêng `head -1` bằng `sed -n '1p'`, giữ nguyên thứ tự/fallback nhưng đọc hết đầu vào. Probe cùng dữ liệu lớn: bản cũ thoát 2 với `sort: Broken pipe`, bản sửa thoát 0. Regression `InvalidateStaleTranslationsTest` chạy 3/3 đạt, gồm 2.050 catalogue dưới `pipefail`; `bash -n` đạt.
- Job Windows `q261118-031624-91c4` đang chờ nhưng chỉ chứa HEAD `b2dafdb6`, không chứa các thay đổi chưa commit của worktree này. Không thể dùng nó làm evidence cho collector cuối.

## Bước tiếp theo

1. Chạy harness Linux riêng cho `writer`, `calc`, `impress`, `draw` trên build cuối.
2. Chạy cùng harness MSAA trên Windows 100% scaling.
3. Chạy lại job Linux sau khi thay đổi hạ tầng trong nhánh này được đưa vào artifact build.
