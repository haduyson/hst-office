# Debug: HST Sheets trên Linux "trắng tinh các ô" (23/11/2026)

## Tóm tắt

- **Đã tái hiện được 100% trên AppImage 1.0.3**, và đã tìm ra nguyên nhân gốc. Lỗi không riêng Linux và không phụ thuộc
  distro, theme, Skia hay độ phóng.
- **Điều kiện tái hiện:** mở Start Center, rồi đưa một bảng tính vào chính cửa sổ đó, bằng ô "Bảng tính" hoặc bằng một tệp
  trong mục "Gần đây". Khi đó vùng lưới chỉ còn nền: không đường lưới, không con trỏ ô, gõ chữ cũng không hiện. Tiêu đề hàng
  và cột vẫn vẽ đúng, khớp ảnh của người dùng. Lối tắt trong menu của AppImage mở thẳng vào Start Center, nên người dùng
  AppImage gặp lỗi ngay ở lần đầu.
- **Nguyên nhân:** `HstStartCenterCanvas` gọi `RequestDoubleBuffering(true)`. Trong VCL, bộ đệm này thuộc cả frame
  (`ImplFrameData::mpBuffer`) và không có chỗ nào trả lại. `ScGridWindow::Paint` vẽ thẳng lên cửa sổ, không qua render
  context, nên sau mỗi lần vẽ, bộ đệm chỉ chứa nền bị chép đè lên vùng lưới.
- **Bản 1.0.4 vẫn còn lỗi.** origin/main (a5e28a9c) và rc/1.0.4 còn nguyên dòng code này. Overlay dựng từ code main chưa
  sửa cũng tái hiện lỗi. Kết quả kiểm trên gói CI main 05741462 ghi ở mục Kiểm 1.0.4.
- **Bản sửa** nằm trên nhánh `fix/sheets-blank-cells-linux-1.0.4`, commit cf998cf7. Khi canvas bị dispose, nó trả bộ đệm của
  frame lại rồi cho frame vẽ lại. Có test đỏ/xanh, và ảnh overlay trước và sau. Bản sửa tự có hiệu lực khi người dùng cài
  hoặc cập nhật bản mới, không cần chỉnh gì.

## Dòng thời gian

| Giờ | Sự kiện |
|---|---|
| 07:16 | Người dùng chụp ảnh `Sheetloi.JPG`: "Không tên 1", vùng lưới trắng, không đường lưới và không con trỏ ô. |
| 07:30–07:50 | Ma trận dùng `--calc` (mở thẳng) trên Xvfb, với cây AppImage 1.0.3: không tái hiện (xem bảng). |
| 07:52 | Container Deepin 25 (gtk 3.24.41-1deepin9, theme deepin): không tái hiện với `--calc`. |
| 07:55 | Đi qua Start Center rồi bấm "Bảng tính": **tái hiện**. Lặp lại ở lần chạy sau, với gen, với tệp gần đây: đều bị. |
| 07:58 | Tìm ra dòng `RequestDoubleBuffering(true)` trong canvas. Bằng chứng: `VCL_DOUBLEBUFFERING_FORCE_ENABLE=1` cộng `--calc` cho ra đúng lỗi này. |
| 08:01 / 08:05 | Gửi job hàng đợi cho commit đỏ (33749040) và commit xanh (cf998cf7). |
| 08:16 / 08:19 | Kết quả: đỏ FAIL đúng assertion mới, xanh PASS 12/12. |
| 08:21–08:27 | Overlay áp lên cây AppImage 1.0.3: trước (code main) vẫn trắng, sau (bản sửa) đã vẽ lưới. Kiểm cả gtk3, gen và tệp gần đây. |

## Bằng chứng

- **AppImage giống deb.** AppImage 1.0.3 đã khớp sha. Cây `opt/hst-office1.0` của nó giống hệt cây trong deb (`diff -rq`
  không ra khác biệt). AppRun chỉ chạy `program/soffice`, không đặt SAL_*, LD_LIBRARY_PATH hay Skia, và không kèm thư viện
  riêng. Vì vậy AppImage không phải nguyên nhân.
- **Code gây lỗi:** `patches/libreoffice/hst-start-center-redesign.patch`, tệp `sfx2/source/startcenter/hststartcentercanvas.cxx`
  (dòng 73 sau khi áp patch, dòng 2386 trong patch trên main): `RequestDoubleBuffering(true);` nằm trong hàm dựng. Hàm
  `dispose()` không trả lại bộ đệm.
- **Code VCL upstream (26.8.3.1):**
  - `vcl/source/window/window.cxx:3765-3775`: bộ đệm được gắn vào `mpFrameData`, tức cả frame.
  - `window.cxx:3760`: `SupportsDoubleBuffering()` trả về `mpFrameData->mpBuffer`.
  - `vcl/source/window/paint.cxx:287-296` và `:139`: mọi cửa sổ con được vẽ vào bộ đệm, rồi bộ đệm được chép ra màn hình.
- **Phía sc:** `sc/source/ui/view/gridwin4.cxx:367` khai báo `ScGridWindow::Paint(vcl::RenderContext& /*rRenderContext*/, ...)`.
  Lưới bỏ qua render context và vẽ trực tiếp, nên nét vẽ của nó bị bộ đệm chép đè. sw là ví dụ dùng đúng: upstream bật bộ
  đệm theo cặp, `sw/source/uibase/uiview/view.cxx:822` bật và `:1229` tắt.
- **Thí nghiệm có đối chứng:** chạy `--calc` (vốn vẽ đúng) với `VCL_DOUBLEBUFFERING_FORCE_ENABLE=1` cho ra đúng hình trắng
  (`assets/.../f-g3-dbforce-click.jpg`).
- **Phạm vi lỗi:**
  - Có lỗi: ô "Bảng tính" mở bảng tính mới; tệp xlsx mở từ "Gần đây".
  - Không lỗi: Writer, Impress (chúng vẽ qua render context); Ctrl+N; `--calc`; mở tệp từ dòng lệnh. Các đường này tạo frame mới.
- **Ảnh:** thư mục `plans/reports/assets/sheets-blank-linux-261123/`.
  - Ảnh người dùng: `user-photo-Sheetloi.jpg`.
  - Ảnh tái hiện: `sc-live-2.jpg` (gtk3), `sc-gen-2.jpg` (gen), `sc-recent-2.jpg` (tệp gần đây).
  - Trước khi sửa: `ov-red-2.jpg`.
  - Sau khi sửa: `ov-green-2.jpg`, `ov-green-recent-2.jpg`, `ov-green-gen-2.jpg`.

## Các giả thuyết đã loại

| Giả thuyết | Kết quả |
|---|---|
| Theme hoặc chế độ tối (Adwaita, Adwaita:dark, HighContrast, không theme, HST tối/sáng qua `ApplicationAppearance`) | Với `--calc`, cả 15 tổ hợp đều vẽ đúng. |
| Skia (bật, `SAL_DISABLESKIA=1`, `SAL_SKIA=raster`) | Vẽ đúng. Bản gtk3 không dùng Skia. |
| GDK_SCALE 1 và 2 | Vẽ đúng. |
| Môi trường Deepin (container Deepin 25, gtk deepin, theme deepin) | Vẽ đúng với `--calc`. |
| Locale vi_VN | Vẽ đúng với `--calc`. |
| Patch sc đụng lưới (nút số dạng văn bản, cỡ chữ mặc định) | Không liên quan. Lỗi xảy ra với bảng tính trống, và chỉ khi đi qua Start Center. |
| Ô chữ "Times New Roman 12" trong ảnh của người dùng | Là giá trị ribbon còn lại từ Writer, không dẫn đến lỗi. |

## Bản sửa và test

- **Nhánh `fix/sheets-blank-cells-linux-1.0.4`**, tách từ origin/main a5e28a9c, đã push, chưa merge.
  - `33749040 test(start-center): ...`: thêm `testDocumentFromTilePaintsUnbuffered` vào `CppunitTest_sfx2_hst_startcenter`. Test
    mở Start Center, bấm lần lượt 3 ô tạo tài liệu, rồi kiểm cửa sổ tài liệu không còn `SupportsDoubleBuffering()`.
  - `cf998cf7 fix(start-center): ...`: trong `HstStartCenterCanvas::dispose()`, nếu frame đang có bộ đệm thì gọi
    `RequestDoubleBuffering(false)`, rồi gọi `Invalidate(InvalidateFlags::Children)` cho cửa sổ frame. Việc vẽ lại phòng
    trường hợp tài liệu đã vẽ trước khi Start Center bị dispose.
  - Start Center vẫn giữ bộ đệm suốt lúc nó hiện, nên không thêm nhấp nháy khi rê chuột.
- **Kết quả hàng đợi** (`--no-package --modules Library_merged --test CppunitTest_sfx2_hst_startcenter`):
  - Đỏ: q261123-080150-07bc, FAIL tại `hststartcenter.cxx:475`, `!pDocument->SupportsDoubleBuffering()`, ngay ở ô Writer (i=0).
  - Xanh: q261123-080519-1dab, PASS, 12/12 test trong bộ.
- **Overlay** (chỉ để thử) áp lên bản sao cây AppImage 1.0.3:
  - Overlay đỏ (code main): vẫn trắng.
  - Overlay xanh: lưới, con trỏ ô và dữ liệu xlsx gần đây đều hiện; gtk3 và gen đều đúng.

## Kiểm 1.0.4

- **Gói CI main 05741462** (run 45028133616, artifact hst-office-linux-deb-signed). Tệp trong gói vẫn mang tên 1.0.3, vì
  commit đổi số phiên bản (a5e28a9c) vào sau. Đã kiểm sha của AppImage và chạy bằng `--appimage-extract`.
  - Đi Start Center rồi bấm "Bảng tính": **vẫn trắng** với cả gtk3 lẫn gen (`main-sc-2.jpg`, `main-sc-gen-2.jpg`).
  - Áp overlay xanh lên chính AppImage này thì lưới và con trỏ ô hiện đúng (`main-green-2.jpg`). Đây là cặp ảnh trước/sau
    sạch nhất, vì overlay dựng từ cùng code main.
- **Run 45084881054 (1.0.4, a5e28a9c)** đến lúc báo cáo vẫn đang chạy. Patch Start Center ở a5e28a9c giống hệt 05741462 tại
  dòng gây lỗi, nên gói 1.0.4 sẽ còn lỗi nếu chưa gộp bản sửa.
- **Kết luận:** lỗi đã có từ 1.0.3, không phải lỗi mới của 1.0.4; các patch mới của 1.0.4 không liên quan. Nó **chặn phát hành
  Linux 1.0.4**, và có lẽ cả Windows và macOS, vì code dùng chung. Cần gộp cf998cf7 (kèm test 33749040) vào rc/1.0.4 rồi
  dựng gói đủ.

## Ngăn tái diễn

- Ma trận kiểm GUI phải có bước "Start Center → ô/tệp gần đây". Mọi lần kiểm cũ đều mở bằng `--calc` nên bỏ sót đường này.
  Đây cũng là đường mà lối tắt AppImage đưa người dùng vào.
- Không gọi `RequestDoubleBuffering` trong một cửa sổ con mà không trả lại: tác dụng của nó là trên cả frame. Nên grep các
  patch HST khi review.
- Có thể thêm kiểm runtime: tạo bảng tính từ Start Center, chụp vùng lưới, rồi kiểm có pixel đường lưới.

## Câu hỏi còn mở

- Lỗi xảy ra trên Windows và macOS theo cùng đường, vì code là chung. Các tác tử của hai OS đó cần xác nhận bằng bước
  "Start Center → Bảng tính".
- Gói 1.0.4 chính thức (run 45084881054) chưa xong nên chưa chạy thử được. Overlay chỉ để thử; trước khi phát hành phải kiểm
  lại trên gói đủ có bản sửa.

## Bổ sung: lỗi trên Mac khi rê chuột và khi cuộn (23/11, sau 08:40)

Chủ dự án báo hai lỗi trên Mac 1.0.3. (a) Rê chuột vào ô nào thì ô đó trắng. (b) Cuộn thì giật và mất lưới. Theo chủ dự án,
cả hai xảy ra cả khi mở thẳng HST Sheets.

- **Lý thuyết mã.** Bộ đệm của frame nằm ở tầng VCL chung cho mọi OS (`paint.cxx:287-296`, `:139`). Trên macOS,
  `salframeview.mm:1218` (drawRect) chỉ chép lớp nền lên màn hình, còn việc vẽ vẫn qua bộ lập lịch của VCL. Vì vậy trong
  frame của Start Center, Mac cũng mất phần vẽ như Linux. Phía sc, `ScGridWindow::MouseMove` của upstream không Invalidate
  ô nào khi chỉ rê chuột. Trong 1.0.3 không có patch HST mới nào sửa `vcl/osx`, `vcl/quartz`, `vcl/skia`, `sc/source/ui/view/gridwin*`
  hay overlay. Hover của bộ coat (`coat-list-hover.cxx`) chỉ áp cho SvTreeListBox, không áp cho lưới.
- **Probe trên runner macOS**, run 45098416128 (nhánh `probe/mac-sheets-hover`, dmg 1.0.3 bản phát hành, sự kiện chuột và
  cuộn thật qua CGEvent):
  - Đường mở thẳng (`--nodefault`, `_blank`) với Skia mặc định (Metal) và với `SAL_SKIA=raster`: rê qua 6 ô không làm ô nào
    trắng. Chụp liên tiếp 6 ảnh trong lúc cuộn 25 nấc, ảnh nào cũng còn lưới và dữ liệu. Ảnh:
    `assets/sheets-blank-linux-261123/mac-1.0.3-direct-hover-scroll.jpg`.
  - Đường Start Center: office không khởi động được trên runner ("no UNO connection", không có tiến trình), giống lần probe
    trước của tác tử macOS. Theo chỉ đạo của S0 tôi dừng ở đây.
  - So với 1.0.2: không chạy được, vì job không tìm thấy release `v1.0.2` để tải dmg.
- **Linux:** chuyển `--calc` cho một office đang chạy và đang mở Start Center thì bảng tính mở ở frame mới và vẽ đúng (ảnh
  `linux-forward-calc-to-start-center.png`). Vậy đường "launcher chuyển lệnh cho office đang chạy" không dính lỗi bộ đệm.
- **Kết luận:** chưa tái hiện được (a) và (b) trên đường mở thẳng. Nếu Mac của chủ dự án thực sự không đi qua frame Start
  Center, thì (a) và (b) có nguyên nhân khác, và tôi chưa chứng minh được nguyên nhân đó. cf998cf7 chỉ chắc chắn sửa trường
  hợp mở từ Start Center. Không sửa thêm gì, vì không có lỗi tái hiện được.
- **Thông tin cần hỏi chủ dự án:**
  - Phiên bản macOS và chip (Apple Silicon hay Intel).
  - Màn hình Retina hay màn hình ngoài, và độ phân giải hoặc scale đang dùng.
  - Dùng trackpad hay chuột (cuộn mượt có quán tính hay theo nấc).
  - Cách mở chính xác: biểu tượng HST Sheets trên Dock khi office đang chạy hay đã tắt hẳn; có cửa sổ Start Center nào đang
    mở trước đó không; hay mở tệp từ Finder.
  - Một video quay màn hình lúc rê chuột và lúc cuộn.
  - Trạng thái Skia trong Công cụ ▸ Tùy chọn ▸ Xem.

## Bổ sung 2: Mac tái hiện được khi khởi động qua Launch Services (23/11, khoảng 09:40)

- **Mã:** upstream có đoạn riêng cho macOS (tdf#41775) ở `desktop/source/app/app.cxx:2233-2248` (EnsureStartCenterFallbackMenubar)
  và `:2304-2312`. Mỗi lần office khởi động kèm tài liệu hoặc tham số module (mở từ Finder, `--calc`, launcher), đoạn này
  tạo Start Center trước. `hst-module-window-groups.patch` đánh dấu Start Center đó (`DocumentTabs::markLaunchStartCenter`),
  và tài liệu đầu tiên được nạp vào chính frame này, nơi canvas đã bật bộ đệm. Vì vậy ⌘Q rồi mở HST Sheets vẫn đi qua frame
  Start Center. Probe trước dùng `--nodefault`, nên bỏ qua đúng bước này.
- **Probe macOS, run 45100667762** (nhánh `probe/mac-sheets-hover`, dmg 1.0.3 bản phát hành, cài vào /Applications):
  - `open -a "HST Office.app" --args --calc`: vùng lưới trắng, không đường lưới. Sau khi rê chuột và cuộn vẫn trắng; tiêu đề
    hàng và cột vẫn cập nhật (`mac-1.0.3-open-args-calc.jpg`).
  - `open -a ... sample.xlsx`: thanh công thức hiện "Ho ten", nhưng vùng lưới trắng, không hiện dữ liệu, kể cả khi cuộn
    (`mac-1.0.3-open-xlsx.jpg`).
  - Launcher `HST Sheets.app`: hộp thoại "Biểu tượng ứng dụng" che mất, chưa kết luận được. Theo mã, launcher cũng đi qua
    đúng đoạn này.
  - Trên máy của chủ dự án lưới hiện lúc đầu rồi trắng dần ở ô được rê và ở dải đang cuộn. Trên runner, probe đổi cỡ cửa sổ
    nên cả vùng lưới được vẽ lại qua bộ đệm và trắng toàn bộ. Cùng một cơ chế.
- **Kết luận:** (a) và (b) trên Mac là cùng lỗi bộ đệm của Start Center. cf998cf7 sửa được về lý thuyết, vì canvas bị dispose
  khi tài liệu thay Start Center. Chưa chạy được trên một build macOS có bản sửa: cần một run desktop-macos có cf998cf7, rồi
  chạy lại workflow `macos-start-center-probe.yml` trên nhánh `probe/mac-sheets-hover`.

## Bổ sung 3: kiểm bản sửa trên macOS (run 45116675932, dmg của run 45105332888, main 25d74d35 có cf998cf7)

Probe dùng cùng kịch bản với run 45100667762: rê chuột qua 6 ô, cuộn 25 nấc, chụp ảnh liên tục.

- **`open -a "HST Office.app" --args --calc`: đã hết lỗi.** Lưới hiện đầy đủ, khung con trỏ A1 hiện. Sau khi rê chuột và cả trong
  lúc cuộn, lưới vẫn còn (`mac-fix-open-args-calc.jpg`). Với 1.0.3 thì cùng kịch bản cho vùng lưới trắng.
- **`open` sample.xlsx: đã hết lỗi.** Dữ liệu ("Dong n", số, "Dat") và lưới hiện, cả khi rê chuột lẫn khi cuộn
  (`mac-fix-open-xlsx.jpg`). Hộp "Biểu tượng ứng dụng" vẫn nằm phía trên nhưng không che vùng lưới. Với 1.0.3, tệp này mất dữ liệu.
- **Launcher HST Sheets.app và Start Center → Bảng tính: chưa kết luận.** Probe dừng office bằng kill nên lần mở sau hiện hộp
  "Khôi phục tài liệu" chặn màn hình. Ngoài ra script tìm ô "Bảng tính" chạy bằng python hệ thống, thiếu module uno nên không
  chạy được. Cả hai đường này đi qua cùng frame Start Center và cùng chỗ đã sửa.
- **Kết luận:** cf998cf7 sửa được (a) và (b) trên macOS ở hai đường mở thường gặp nhất. Đã xoá nhánh `probe/mac-sheets-hover`.
