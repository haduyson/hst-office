# Trang chủ (Start Center) co giãn theo cửa sổ — báo cáo

Nhánh: `fix/start-center-fit-1.0.4` (đã push, chưa gộp), HEAD `3571a11c`. Worktree `/home/wt/start-center-fit` đã xoá.

## Nguyên nhân
Mã vẽ nằm trong `patches/libreoffice/hst-start-center-redesign.patch` (canvas VCL tự vẽ, `sfx2/source/startcenter/*`). Không có .ui hay CSS nào tham gia, ngoại trừ ô tìm kiếm.
- Bố cục (`hststartcenterlayout.cxx`) dùng kích thước cố định của thiết kế, nhân với tỉ lệ DPI. Khi cửa sổ nhỏ hơn:
  - cột trái chỉ siết hàng menu xuống 24 px, sau đó **cuộn**;
  - cột giữa giữ cỡ chữ cố định, nên tiêu đề và nhãn ô bị cắt bằng `GetEllipsisString` ("Chào mừng bạn qu...", "V...");
  - bảng Gần đây có thể tràn khỏi đáy;
  - dưới 860 px logic thì vào chế độ thu gọn, mất khối HASON TECH và chữ của menu.
- **Logo bị cắt ở đầu:** cột trái đang bị cuộn. Giá trị `mnLeftScroll` vẫn giữ sau khi đổi cỡ cửa sổ, và chỉ bị kẹp vào khoảng cuộn còn lại. Khi cột tràn (luôn xảy ra trên máy Mac của chủ dự án), logo vẫn bị đẩy lên trên. Không phải do lề âm: logo (170 px, tỉ lệ 1072:281) nằm trọn trong ô của nó.
  - Đã tái hiện trên Linux ở 1024×600 với bản 1.0.3: logo mất nửa trên và có thanh cuộn (ảnh bên dưới).
- **Trên macOS, chữ to hơn so với khung:**
  - LibreOffice trên macOS tính DPI vật lý của màn hình (khoảng 110–128 trên Retina), nên `UiScale` lớn hơn 1 ngay ở kích thước mặc định.
  - Trong ảnh của chủ dự án, chữ to gấp khoảng 1,5 lần so với cột (chữ "Trang chủ" chiếm 39 % chiều rộng cột, trên Windows là 25 %). Vì vậy "Cập nhật HST Off…" và "Zalo Mini …" bị cắt cả khi toàn màn hình.
  - Chưa giải thích hết vì sao tỉ lệ đúng là 1,5 (theo mã thì DPI không gây ra điều này). Cách sửa đo theo chữ thực tế nên không phụ thuộc vào con số đó.

## Cách sửa
- `HstStartCenterCanvas::Relayout`:
  - đầu tiên dựng bố cục ở 100 %. Nếu mọi phần vừa thì giữ nguyên, nên kích thước mặc định không đổi;
  - nếu không vừa, tìm nhị phân (7 bước) tỉ lệ lớn nhất trong khoảng [0,6; 1] mà mọi phần đều vừa. Số đo, icon, logo, khoảng cách và chữ cùng co theo tỉ lệ đó;
  - "vừa" nghĩa là: cột trái không phải cuộn; cột giữa đủ chỗ tới hai hàng của bảng Gần đây; tiêu đề, hai tiêu đề mục và nhãn ba ô không cần dấu "…"; bảng nằm trong cửa sổ; không ở chế độ thu gọn.
- Có thêm một hệ số chỉ áp cho chữ (`LeftTextRoom`). Khi chữ của nền tảng rộng hơn thiết kế làm nhãn menu hoặc tên thẻ giải pháp bị cắt, chỉ chữ co lại cho tới khi vừa. Trường hợp này là macOS.
- Thẻ "Được ghim" vẫn ẩn hay hiện theo tỉ lệ gốc của cửa sổ (`fModeScale`), nên việc co không làm nó hiện ra.
- Ô tìm kiếm co chữ theo cùng tỉ lệ. Ở 100 % nó không bị động tới.
- Bảng Gần đây và thẻ Được ghim chỉ vẽ hàng trọn vẹn. Hàng bị đáy thẻ cắt sẽ hiện khi cuộn tới.
- Chỉ khi cửa sổ nhỏ tới mức 60 % vẫn không vừa thì mới quay lại cách cũ: cuộn cột trái.
- Cách tính vị trí chữ và icon của menu và ô được đưa vào `Layout::NavText/NavGlyph/TileIcon/TileChevron/TileText`. Phần vẽ và phần kiểm tra vừa khung dùng chung, phép tính không đổi.

## Tệp đã sửa
- `patches/libreoffice/hst-start-center-redesign.patch`:
  - `hststartcenterlayout.{hxx,cxx}`, `hststartcentercanvas.{hxx,cxx}`, `hststartcentercanvaspaint.cxx`;
  - `hststartcenterwindow.cxx`, `sfx2/inc/startcenter/hststartcenterwindow.hxx`;
  - test `sfx2/qa/cppunit/hststartcenter.cxx` (mới: `testSmallWindowShrinksToFit` ở 1000×560 và 760×480, sau đó về lại 1366×741 thì pill 40 px);
  - mô tả ở đầu patch.
- Công cụ kiểm thử macOS: `.github/workflows/macos-start-center-probe.yml`, `scripts/macos/start-center-probe.{sh,py}`, `scripts/check-workflows.py` (cho quyền `actions: read`), `docs/CI.md`.

## Bằng chứng
- Linux CppunitTest_sfx2_hst_startcenter **PASS** tại `3571a11c`, job `q261122-134205-7fd0`.
- Unit test Python: `test_start_center_redesign` (15 test), `test_check_workflows` và `check-workflows.py` đều đạt.
- Ảnh Linux, dùng gói Linux `q261122-134340-3865` (bản sửa) so với gói 1.0.3, Xvfb, 5 tài liệu gần đây. Thư mục `/data/hst-agents/start-center-fit/`:
  - `linux-{base,new}/{1366x768-100,1366x768-125,1024x600-100,800x500-100}/start-center-light-*.png`;
  - 1366×768 ở 100 % và 125 %: ảnh trước và sau giống từng điểm ảnh, trừ cột giờ "Hôm nay hh:mm" (giờ chụp khác nhau). Kích thước mặc định không đổi;
  - `linux-1024x600-before-after.png`: trước là logo bị cắt, có thanh cuộn, thẻ dưới cùng sát đáy. Sau là đủ phần, không cuộn;
  - `linux-800x500-before-after.png`: trước là chế độ thu gọn, mất menu chữ và khối HASON TECH. Sau là đủ mọi phần, co lại, không chữ nào bị cắt.
- Ảnh macOS của bản 1.0.3 (runner GitHub, màn hình 1024×768, DPI 72): `base-103b/macos-start-center-probe-44994575105/start-center-{740x480,860x560,maximized}.png`. Tái hiện đúng lỗi của chủ dự án: "Vă…", "Bả…", "Trì…", thu gọn ở 740 px. Đây là ảnh **trước khi sửa**.

## Chưa kiểm được
- **macOS sau khi sửa:** không có ảnh. Build `desktop-macos` full đã chạy (run 44994977031) nhưng tôi huỷ theo quyết định S0 lúc 14:24 (không tự build gói từng nền tảng). Sau khi có dmg rc/1.0.4, chạy probe:
  - `gh workflow run macos-start-center-probe.yml -f run_id=<run>` sau khi workflow lên main;
  - hoặc dispatch tạm như tôi đã làm: chép workflow probe đè lên `macos-ribbon-probe.yml` trên một nhánh tạm (đã xoá nhánh `probe/start-center-fit`).
  - Runner chỉ có DPI 72 nên không tái hiện được Retina. Cần ảnh trên máy Mac của chủ dự án.
- **Windows:** chưa build MSI và chưa chụp. Đã huỷ job `q261122-134208-3093` theo S0. Kịch bản sẵn sàng cho HST3 (đã kiểm: không bị khoá, console đang hoạt động): `/data/hst-agents/start-center-fit/win/run-collect.py`. Nó giữ `C:\hst-test\console-lock.txt` dưới 20 phút, chạy `collect-windows-start-center.py` ở 100 % (native, 1366×768, 1024×768) và 125 % (native, 1366×768), sáng và tối. Cần MSI của rc/1.0.4.
- Chưa đo thời gian khởi động. Ở kích thước mặc định chỉ thêm khoảng 20 lần đo chữ. Khi cửa sổ nhỏ, mỗi lần dựng lại bố cục tốn thêm 8 lần đo bố cục.

## Thay đổi hành vi cần S0 hoặc chủ dự án biết
- Windows 125 % trên màn 1366×768 (logic 1093×539) trước đây cuộn cột trái, nay sẽ co khoảng 85 % để vừa. Linux 125 % trên 1366×768 không đổi.
- Cửa sổ từ 720 tới 860 px logic trước đây vào chế độ thu gọn, nay hiện đủ phần ở cỡ nhỏ hơn. Chế độ thu gọn chỉ còn khi cửa sổ quá nhỏ ngay cả ở 60 %.
- Trên macOS, chữ của Trang chủ sẽ nhỏ đi ngay ở kích thước mặc định nếu trước đó nhãn bị cắt. Đó chính là lỗi đang sửa.

## Câu hỏi còn mở
- Vì sao chữ trên Mac của chủ dự án to gấp khoảng 1,5 lần so với cột (có thể do cài đặt cỡ chữ hệ thống)? Cách sửa không phụ thuộc điều này, nhưng cần ảnh sau khi sửa để xác nhận.
- Ngưỡng co tối thiểu 60 % có được chấp nhận không (chữ thân khoảng 7 px ở cửa sổ rất nhỏ)?
