# Chữ không canh giữa theo chiều dọc trong ô nhập: kiểm kê, nguyên nhân gốc, bản sửa

Ngày: 02/12/2026 (Asia/Saigon). Nhánh `fix/text-vertical-centering-1.0.5` (chưa merge).
Patch mới: `patches/libreoffice/hst-ui-text-vertical-centering.patch` (cuối series).
Ảnh: `plans/reports/assets/text-vcenter-261202/`.

## Kết luận ngắn

- **Nguyên nhân gốc (đã chứng minh): bộ dựng giao diện "interim" của VCL không kéo nội dung dựng ra cho đầy cửa sổ chứa.**
  - Mỗi `InterimItemWindow` (và mọi cửa sổ nhúng một tệp `.ui` vào `vcl::Window`) đặt nội dung vào một `VclVBox` dọc.
  - Phần tử gốc được dựng ra không có cờ giãn. Khi cửa sổ chứa cao hơn nội dung, nội dung giữ chiều cao tự nhiên và dính sát mép trên.
  - Ô nhập canh chữ giữa theo chiều cao *của chính nó*, nên chữ nằm cao hơn tâm của khung ô vẽ bao quanh.
- **Phạm vi:** GTK không bị, vì `GtkInstance::CreateInterimBuilder` đã gọi `set_expand(true)` cho cửa sổ nhúng. Windows, macOS và Linux `gen` đi qua `SalInstance::CreateInterimBuilder`, nơi thiếu lời gọi đó.
- **Sửa tập trung một chỗ:** trong `SalInstance::CreateInterimBuilder` (`vcl/source/app/salinst.cxx`), các cửa sổ vừa được dựng vào cửa sổ chứa được đặt `set_expand(true)`, đúng như GTK. Không vá từng ô.
- **Kết quả đo** (dải chữ hoa so với tâm khung ô; dương là lệch lên):

  | Nơi đo | Trước | Sau |
  |---|---|---|
  | Ô tìm kiếm Start Center, Windows 100 % | **+4 px** | −1 px |
  | Ô tìm kiếm Start Center, Linux gen 100 % | **+5 px** | 0 |
  | Ô tìm kiếm Start Center, Linux gen 150 % | lệch lên rõ | trong ±1 px |
  | Ô tìm kiếm Start Center, Linux gen 125 % | lệch lên rõ | +1,5 px (làm tròn, xem mục 4) |

- **Không đổi chỗ đang đúng:**
  - Windows: ảnh khung Writer, Tìm và thay thế, Tùy chọn, Phông chữ, Tệp (backstage), Alt+Q trước và sau **giống hệt từng điểm ảnh**.
  - Linux gen: Tìm và thay thế, Tùy chọn, Phông chữ, backstage, HST PDF không đổi. Chỗ khác duy nhất là con trỏ nhấp nháy, và thư viện kiểu trên ribbon tải xong ở thời điểm khác nhau.
- **Ô nhập thông thường trong hộp thoại và trên ribbon đã được canh giữa đúng, trước cả khi sửa.**
  - Áp cho `Edit`/`ComboBox`/`SpinField` của VCL, trên Windows và Linux.
  - Dải chữ hoa nằm thấp hơn tâm 0 đến 0,5 px, không bao giờ cao hơn.
  - Số ô đo: 107 trên Windows (sáng/tối, Việt/Anh, bật/tắt lớp áo HST) và 18 trên Linux gen.
  - Vì vậy "nhiều nơi bị lệch" tôi tái hiện được là các cửa sổ dựng qua bộ dựng interim vào một khe cao hơn nội dung. Trong số đo của tôi, đó là ô tìm kiếm Start Center.

## 1. Cách đo

- **Công cụ** (đã commit):
  - `tests/runtime/text_vcenter_shots.py`: mở cửa sổ hoặc hộp thoại, lấy hộp từng điều khiển qua UNO accessibility.
  - Mỗi ô nhập một dòng được điền `H ẾỞỮ gyp`: chữ H đứng riêng cho dải chữ hoa, Ế/Ở/Ữ cho dấu chồng, g/y/p cho phần đuôi.
  - Chụp ảnh: PrintWindow trên Windows, `import` trên Xvfb.
  - `check-text-vertical-centering.py` cùng `text_vcenter_measure.py` đo hàng mực chữ so với khung ô (viền tìm trong phạm vi 20 px quanh hộp điều khiển).
- **Ngưỡng:** lệch hơn 1 px là lỗi.
  - Chỉ chấm các ô nhập sửa được đang hiện đủ chuỗi thử.
  - Ô hẹp dưới 100 px bị bỏ qua, vì chữ cuộn và ký tự đầu không còn là H.
- **Máy Windows: HST3.**
  - Chụp PrintWindow trong phiên kiemtra (phiên đang ngắt kết nối), 100 %.
  - Đo trên bản 1.0.4 đã cài, ảnh cài quản trị của main + bản sửa gtk bootstrap (trước), và ảnh cài quản trị của nhánh này (sau).
- **Máy Linux:**
  - Xvfb `:472`, plugin `gen` (widget VCL giống Windows); so thêm với `gtk3`.
  - Đo ở 100 %, và 125 %/150 % bằng `SAL_FORCEDPI` 120/144.
- **Không dùng HST5:** khóa console do tác tử khác giữ suốt thời gian làm việc.

## 2. Bảng kiểm kê

Độ lệch = dải chữ hoa so với tâm khung ô (px; dương = lệch lên). "Mực" = toàn bộ chữ, kể cả dấu và đuôi.

| Vị trí | Nền tảng / thiết lập | Trước | Sau | Nguyên nhân |
|---|---|---|---|---|
| Start Center, ô tìm kiếm ("Tìm kiếm tài liệu gần đây") | Windows (1.0.4 và main), 100 %, sáng | hoa **+4**, mực +3 | hoa −1, mực −2 | bộ dựng interim: ô 12–16 px dính mép trên khe 22–28 px, trong khung 40 px |
| Start Center, ô tìm kiếm | Linux gen 100 % | hoa **+5**, mực +5 | 0 / 0 | như trên |
| Start Center, ô tìm kiếm | Linux gen 125 % / 150 % | lệch lên rõ (ảnh) | +1,5 / trong ±1 | như trên; 1,5 px còn lại là làm tròn (mục 4) |
| Start Center, ô tìm kiếm | macOS 1.0.4 (ảnh 22/11) | lệch lên thấy rõ | chưa đo | cùng đường mã `SalInstance` |
| Tìm và thay thế: "Tìm gì", "Thay thế bằng" | Windows 100 %: sáng/tối, Việt/Anh, bật/tắt lớp áo | −0,5 | −0,5 (y hệt) | không lỗi |
| Tùy chọn, trang Thông tin người dùng (14 ô) | Windows, bốn kiểu trên | −0,5 | −0,5 | không lỗi |
| Phông chữ (tên, kiểu, cỡ) | Windows | −0,5 | −0,5 | không lỗi |
| Siêu liên kết, Văn bản hành chính (5 ô), Mẫu (ô tìm) | Windows | −0,5 | (không chạy lại) | không lỗi |
| Tìm tính năng Alt+Q (ô trong popup) | Windows | −0,5 | −0,5 | không lỗi |
| Ribbon: tên phông, cỡ, định dạng số; ô tên ô và thanh công thức của Sheets | Windows 1.0.4 (ảnh 23/11) | −0,5…0 | – | không lỗi |
| Ô "Tìm tính năng… (Alt+Q)" trên hàng thẻ (tự vẽ, `VCenter`) | Windows 1.0.4 | 0 | – | không lỗi |
| Nút hộp thoại chào mừng ("Đóng") | Windows 1.0.4 | −0,5 | – | không lỗi |
| Thanh trạng thái ("Trang 1 trên 1") | Linux gtk3 | −0,5 | – | không lỗi |
| Ribbon: ô tên phông, ô cỡ (ô GTK) | Linux gtk3 | −0,5 / −1 | – | không lỗi |
| Tệp (backstage), HST PDF | Linux gen; Windows (backstage) | – | không đổi điểm ảnh nào | không bị (cửa sổ chứa bằng nội dung) |

Ảnh:
- Windows:
  - `windows-start-center-search-before-after.png`
  - `windows-start-center-before.png`, `windows-start-center-after.png`
  - `windows-1.0.4-start-center-search-zoom.png`
  - `windows-1.0.4-find-replace-probe-zoom.png`
- Linux gen:
  - `linux-gen-start-center-search-before-after.png`
  - `linux-gen-125-start-center-search-before-after.png`
  - `linux-gen-150-start-center-search-before-after.png`
  - `linux-gen-start-center-before.png`, `linux-gen-start-center-after.png`
  - `linux-gen-writer-ribbon-before-after.png`
- Linux gtk3: `linux-gtk3-ribbon-font-boxes-zoom.png`

## 3. Các nghi vấn đã loại trừ (có bằng chứng)

- **Số đo font** (Segoe UI, Noto Sans, DejaVu; dấu tiếng Việt chồng):
  - VCL canh giữa hộp dòng (ascent + descent).
  - Với các font này, dải chữ hoa vì thế nằm thấp hơn tâm 0–0,8 px, không cao hơn. Khớp với −0,5 đo được.
- **Canh giữa của `Edit` và viền gốc Win32:**
  - Đã xét `ImplGetTextYPosition`, ô con trong `ComboBox`/`SpinField`, `brdwin.cxx` và `salnativewidgets-luna.cxx`.
  - Đều đối xứng; trên Windows đo được canh giữa.
- **Các patch lớp áo HST** (`hst-ui-coat*`, `hst-ui-skin*`):
  - Không đổi kích thước hay khoảng đệm.
  - Với `HST_UI_COAT=0`, số đo trên Windows giữ nguyên −0,5.
- **Đổi font hoặc cỡ chữ giao diện:** không patch HST nào đổi font giao diện Windows (Segoe UI lấy từ `lfMessageFont`).
- **Đường cơ sở khi vẽ chữ qua Skia:** dải chữ hoa trên Windows/Skia nằm đúng chỗ số đo font dự đoán.

## 4. Bản sửa và giới hạn

- **Cách sửa:** `SalInstance::CreateInterimBuilder` ghi lại các cửa sổ con có sẵn của cửa sổ chứa, dựng `.ui`, rồi `set_expand(true)` cho các con mới.
  - Trong cửa sổ chứa kiểu `VclBox`, phần tử gốc của `.ui` nhận cả chiều cao.
  - Bên trong, các phần tử con theo cách đóng gói và `valign` của chính chúng, giống GTK.
- **Chỉ đổi khi cửa sổ chứa cao hơn nội dung.**
  - Trong các màn hình đã đo, chỉ có ô tìm kiếm Start Center.
  - Mục ribbon và thanh công cụ có cửa sổ chứa bằng kích thước tự nhiên của nội dung.
  - Backstage và trình xem PDF đã lấp đầy cửa sổ từ trước.
- **Giới hạn: ô đã lấp đầy khe thì canh giữa *hộp dòng*, không canh giữa dải chữ hoa.**
  - Ở 125 % trên Linux, ô Start Center còn lệch +1,5 px: khoảng 1 px do hai lần chia đôi làm tròn, phần còn lại do font.
  - Tôi không đổi quy tắc của `Edit`: đổi sẽ dịch mọi ô nhập trong sản phẩm, trong khi các ô hộp thoại đang đo đúng.
- **Tệp trong cây LibreOffice:**
  - sửa `vcl/source/app/salinst.cxx` và `vcl/Module_vcl.mk`;
  - thêm `vcl/CppunitTest_vcl_hst_interim_builder_fill.mk`, `vcl/qa/cppunit/hst/interim-builder-fill-test.cxx`, `vcl/qa/cppunit/data/hst-interim-entry.ui`.
- **Không đụng tệp của tác tử khác:**
  - không đụng `vcl/source/hst/scene/**`, tệp Start Center, patch ribbon tab-switch hay backstage-print;
  - `vcl/Module_vcl.mk` cũng do nhiều patch trước sửa, nhưng hunk của tôi chỉ thêm một dòng sau `CppunitTest_vcl_hst_coat_controls2` và áp sạch trên series.

## 5. Kiểm thử

- **`CppunitTest_vcl_hst_interim_builder_fill`:** một ô nhập trong hộp dọc, dựng qua bộ dựng interim vào `VclVBox` cao hơn ô 24 px, phải bắt đầu ở mép trên cửa sổ chứa và cao bằng nó.
  - Đỏ (patch không kèm bản sửa, commit tạm @b89aeef127, nhánh tạm đã xoá, job q261202-213435-761b): **hỏng** như mong đợi — ô cao 13 px thay vì 37 px của cửa sổ chứa.
  - Xanh (@3057b1a1ef, chạy kèm `CppunitTest_vcl_treeview` và `CppunitTest_vcl_lifecycle`, job q261202-213438-1c4f): **cả 3 đạt**.
- **Kiểm điểm ảnh lúc chạy** (`check-text-vertical-centering.py`, Linux gen; Start Center, Tìm và thay thế, Tùy chọn, Phông chữ):
  - 100 %: trước thoát 1 (Start Center +5,0 px); sau thoát 0 (18 ô, đều trong ±1 px).
  - 150 %: sau thoát 0.
  - 125 %: sau còn +1,5 px (mục 4).
  - Ở 125/150 % bản "trước", công cụ tìm nhầm mép ô nhập làm khung, nên không bắt được lỗi; nhìn ảnh thì thấy rõ. Đây là hạn chế của công cụ.
- **Windows** (MSI của nhánh, ảnh cài quản trị trên HST3):
  - Chỉ Start Center thay đổi.
  - Writer, Tìm và thay thế, Tùy chọn, Phông chữ, backstage, Alt+Q cho ảnh PNG giống hệt trước và sau.

## 6. Ghi chú quy trình

- **Chạy giao diện không có khóa hợp lệ trên HST3.**
  - Lúc 20:55 tôi lấy khóa console HST3 sau một lệnh kiểm tra viết sai, báo "không có khóa". Việc này ghi đè khóa của tác tử ribbon.
  - Các lượt chạy giao diện của tôi trên HST3 vì vậy không có khóa hợp lệ, từ 20:56 tới khoảng 21:40.
  - Khi điều phối báo, tôi dừng tác vụ và tiến trình của mình, rồi xoá khóa.
  - Lượt Windows trước/sau (22:30–22:40) chạy dưới khóa chỉ lấy khi tệp khóa vắng mặt, và đã trả khóa sau đó.
- **Xoá tệp trong `C:\hst-test\ps` trên HST3 lúc dọn dẹp.**
  - Tôi đã xoá `lock-take.ps1` và `lock-free.ps1`. Nếu tác tử khác từng để tệp cùng tên ở đó thì cũng đã bị xoá.
  - `remote.py ps` chép lại script trước mỗi lần chạy, nên không ảnh hưởng tới các lượt chạy sau.
- **Dọn dẹp:**
  - Đã xoá `C:\hst-test\tvc` và `D:\hst-test\tvc` trên HST3, `C:\hst-test\tvc` trên HST5, và `/data/hst-agents/text-vcenter`.
  - Đã dừng Xvfb `:472` và gỡ worktree `/home/wt/text-vcenter`.
- **Ghi đè tệp trong thư mục nháp dùng chung.** Lúc 17:34 tôi ghi đè `run.cmd` và `set_scale.py` trong thư mục `win/` của phiên (do tác tử khác để lại lúc 16:40), trước khi chuyển tệp của mình sang `tvc/`.

## Câu hỏi còn mở

1. Windows ở 125 %/150 % chưa đo: HST5 bị khóa suốt thời gian làm việc, còn đổi tỉ lệ từ phiên ngắt kết nối của HST3 sẽ đổi luôn màn hình admin. Có chạy trên HST5 khi console rảnh không?
2. Có nên đổi `Edit` sang canh giữa dải chữ hoa thay vì hộp dòng? Việc này bỏ được ±1 px còn lại (như Start Center ở 125 %), nhưng dịch mọi ô nhập trong sản phẩm.
3. Tác tử Start Center (`feat/start-center-1.0.5-layout`) đang làm lại ô tìm kiếm:
   - Nếu vẫn dùng ô nhập trong `InterimItemWindow`, bản sửa này cũng phủ ô đó.
   - Nếu họ tự vẽ ô, bản sửa vẫn phủ mọi cửa sổ interim khác.
4. Chủ dự án nói "rất nhiều nơi". Ngoài Start Center, tôi chưa tìm thấy ô nào lệch trong các màn hình đã đo. Nếu có chỗ cụ thể khác (ví dụ trên macOS), cần ảnh chụp chỗ đó để đo.

## Đo 125/150 % trên HST5

Ngày: 03/12/2026. Máy: HST5 (console `kiemtra`, dùng chung với hst-office-ba). Bản đo: MSI `HSTOffice_1.0.4_Win_x86-64_en-US_vi.msi` của nhánh `feat/start-center-1.0.5-stack-vcenter` @ 7629ab90 (SHA256 5914e5ed…), đã có `16af8344` (bản sửa text-centering) nên đây là trạng thái "sau". Không dựng MSI mới.

- **Cài thử:** `msiexec /a` (quản trị, `/qn`) vào `D:\hst-test\vcenter\admin`. Không đụng bản đã cài. Đã xoá thư mục thử sau khi đo.
- **Khóa:** `console_lock.py run hst5 tester-vcenter 0` (nhánh `chore/test-console-lock` @ 0190abce). Khóa console và khóa desktop của hst-office-ba đều được giữ và trả lại.
- **Giờ giữ khóa:**
  - Lượt đo chính: 10:16:22 → 10:24:43 (khoảng 8 phút 20 giây). Gồm ba mức 100, 125, 150 % với 10 hộp thoại/ô tìm.
  - Lượt trả tỉ lệ về 100 %: 10:25:16 → khoảng 10:26:50 (khoảng 1,5 phút).
  - Tổng khoảng 10 phút giữ khóa.
- **Ca:** `start-center`, `find-replace`, `options`, `character`, `paragraph`, `insert-table`, `format-cells`, `hyperlink`, `page-style`, `feature-search`. Đo bằng `check-text-vertical-centering.py` (cùng bộ đo đã commit). Chưa có ca thanh bên (sidebar) vì `text_vcenter_shots.py` không có ca đó.

**Kết quả** (lệch của dải chữ hoa theo `offset_cap`, dương là lệch lên; mực theo `offset_ink`):

| Ô | 100 % | 125 % | 150 % |
|---|---|---|---|
| Start Center, ô tìm kiếm (được đánh giá) | cap +0,5 / mực +0,5 | cap +0,5 / mực +1,0 | cap **+1,0** / mực **+1,5** |
| Tên viết tắt (Tùy chọn, ô hẹp 57–82 px, KHÔNG được đánh giá) | cap −0,5 (không đáng tin) | cap +1,5 (không đáng tin) | cap +1,5 (không đáng tin) |
| Các ô đánh giá khác (Tìm và thay thế, Tùy chọn, Phông chữ, Đoạn văn, Chèn bảng, Siêu liên kết, Alt+Q…; tổng số ô đánh giá kể cả Start Center) | 0 lỗi (25 ô) | 0 lỗi (26 ô) | 0 lỗi (26 ô) |

- Checker báo 0 ô lệch quá 1 px ở cả ba mức. Điều này đúng theo ngưỡng của công cụ, nhưng ô Start Center ở 150 % có mực lệch +1,5 px, vượt 1 px. Theo cap nó đúng ngưỡng 1,0.
- Ô "Miền địa phương" (ô tổ hợp hiển thị "Mặc định - Anh (Mỹ)") không phải chuỗi thử nên không được đánh giá. Chữ của nó không đổi theo tỉ lệ: cap 0,0 và mực −1,5 ở cả 100, 125, 150 %.

**Ảnh** (trong `plans/reports/assets/text-vcenter-261202/`):
- `hst5-p100-start-center-probe.png`, `hst5-p125-...`, `hst5-p150-...`: toàn cửa sổ Start Center, chụp PrintWindow.
- `hst5-p{100,125,150}-start-center-field-zoom.png`: phóng 4× ô tìm, có hai đường đỏ tại mép khung.
- `hst5-p{100,125,150}-options-probe.png` và `hst5-p{100,125,150}-options-field-zoom.png`: cửa sổ Tùy chọn và ô Tên viết tắt. Ô này bị cắt chữ H ở mép trái ở 125 %, nên số đo không tin được.

**Kết luận của đợt này:**
- Ở 125 % và 150 %, bản sửa vẫn giữ các ô đánh giá được trong ±1 px cap. Start Center là chỗ còn lệch nhất: +0,5 → +0,5 → +1,0 cap, và mực +0,5 → +1,0 → +1,5.
- Chỗ còn lệch >1 px: ô tìm kiếm Start Center ở 150 % (mực +1,5). Ô Tên viết tắt có số đo cap +1,5 nhưng không đáng tin do bị cắt chữ.
- Không đổi `Edit` sang căn theo cap-height, đúng quyết định của chủ dự án.

**Sự cố trong đợt đo (đã xử lý):**
- Trình điều khiển `vcenter-scale-run.py` (bản thử, không commit) gọi `Stop-Process` cho mọi tiến trình có đường dẫn dưới `D:\hst-test\vcenter\*`. Điều đó cũng giết chính tiến trình python của nó, nên bước khôi phục 100 % không chạy. Màn hình HST5 bị để ở 150 % khoảng 1,5 phút.
- Đã khôi phục bằng lượt khóa thứ hai (`vcenter-restore-scale.py`): trước 150 %, sau 100 %. Khóa đã trả, console và desktop đều FREE.
- Khi viết công cụ đo lại sau này, phải loại trừ pid của chính trình điều khiển, hoặc chỉ dừng tiến trình soffice từ thư mục thử.

**Câu hỏi còn mở:**
1. Ở 100 %, HST5 cho Start Center cap +0,5, còn số trong mục 2 của báo cáo (HST3, sau bản sửa) là −1. Hai máy khác nhau (cài quản trị so với bản đã cài, font/DPI). Chưa rõ chênh 1,5 px này đến từ đâu. Cần xác nhận trước khi chốt con số tuyệt đối.
2. Ô hẹp (dưới 100 px, như Tên viết tắt) không được đo. Muốn đo cần ca thử có độ rộng đủ hoặc bỏ qua chuỗi thử H.
3. Thanh bên (sidebar) chưa được đo trên Windows ở 125/150 %. Cần thêm ca vào `text_vcenter_shots.py` nếu chủ dự án muốn phủ phần này.

## Đo thanh bên và ô hẹp

Ngày: 03/12/2026 (Asia/Saigon). Nhánh `test/text-vcenter-sidebar-narrow-1.0.5` (đã đẩy lên origin, chưa merge vào main, VERSION không đổi, không sửa mã sản phẩm). Máy: HST5 (console `kiemtra`, dùng chung với hst-office-ba). Bản đo: MSI 1.0.4 của `feat/start-center-1.0.5-stack-vcenter` @ 7629ab90 (SHA256 5914e5ed…).

Đợt này là vòng hai theo yêu cầu của chủ dự án: đổi ngưỡng ô hẹp theo DPI, đổ probe vào các ô spin và phủ phần thanh bên bị ẩn.

### Kết luận

- Không ô nào lệch quá 1 px ở 100, 125 và 150 %, kể cả thanh bên và ô hẹp. Số ô được chấm: 46 ở 100 %, 46 ở 125 %, 42 ở 150 %.
- Lệch theo cap nằm trong −0,5…0,0 px; lệch theo mực nằm trong −0,5…+0,5 px. Không có lỗi sản phẩm ở vị trí chữ, nên không đề xuất sửa mã. Không đổi Edit sang cap-height, đúng quyết định của chủ dự án.
- Chữ H bị cắt ở 125 % trong "Tên viết tắt" của đợt trước là tạo tác của probe (chuỗi PROBE dài bị cuộn trong ô hẹp), không phải lỗi sản phẩm. Số +1,5 px cap cũ của ô này là hệ quả của tạo tác, số đúng là −0,5.
- Ngưỡng ô hẹp nay theo tỉ lệ: 100 px logic nhân tỉ lệ (100 px ở 100 %, 125 px ở 125 %, 150 px ở 150 %). Ô spin 112 px ở 150 % (`Trong suốt`, hộp Character) trước đây bị cuộn và không chấm, nay nhận chữ H và được chấm, lệch −0,5 px cap.
- Phần thanh bên không bị ẩn: các ô của Thuộc tính được chấm giống hệt nhau ở cả ba mức (Writer 8 ô, Calc 6 ô). Phần chênh 10/8 và 9/7 của vòng trước là các ô ribbon ở đầu cửa sổ (Tên phông, cỡ chữ, một ô tổ hợp), không phải thanh bên. Vòng trước thiếu các ô spin của thanh bên vì cửa sổ 768 px cắt chúng; cửa sổ 1080 px đã hiện đủ.

### Thay đổi của bộ đo (vòng này)

- `probe_for(width, scale)`: ngưỡng ô hẹp nhân tỉ lệ. Tỉ lệ được ghi vào JSON của mỗi ảnh (`scale`), và checker đọc lại từ đó. Driver truyền `--scale` cho bộ chụp.
- Ô spin: mọi ô spin đang bật trong vùng chụp được đổ probe và chấm. Ô spin không hiện probe sau khi chụp (kiểm trên chính JSON của ảnh) được liệt kê là lỗi. Nhờ kiểm trên JSON, không có ô spin đang bật nào bị bỏ sót.
- Checker: loại các dòng trùng (cùng ca, cùng hộp) để một ô không được đếm hai lần. Có test riêng cho ngưỡng theo tỉ lệ và cho việc khử trùng.
- Kiểm tra gõ phím (SendInput Unicode, xác minh bằng accessibility) đã được thử và gỡ bỏ: hai ô spin ban đầu bị từ chối không phải vì không nhập được mà vì bị vô hiệu hóa (`enabled False`), và không thể nhập vào ô bị vô hiệu hóa. Ba ô vô hiệu hóa là `Theo` và `Giá trị giãn cách` (Đoạn văn, khi giãn dòng là đơn) và `Thụt lề:` (Calc, thanh bên). Chúng được ghi nhận, không được chấm.
- Lỗi phát sinh khi sửa: một lần thay khối đã xóa nhầm lớp `Platform` của module. Lỗi này không lộ ra khi kiểm tra cú pháp và unit test, chỉ lộ khi chạy. Module được dựng lại từ commit đã đẩy và áp lại các thay đổi có chủ đích, rồi kiểm import và khởi tạo Platform trên máy trước khi chạy đo.
- Unit test: 13 test, đạt (`python3 -m unittest tests/unit/test_text_vcenter_check.py`).

### Số đo (ngưỡng ±1 px theo cap; mực để tham khảo)

| Ca | 100 % | 125 % | 150 % |
|---|---|---|---|
| Thanh bên Writer | 10 ô (8 của thanh bên, 2 ribbon); cap −0,5; mực −0,5 | 10 ô (8 + 2); cap −0,5; mực −0,5…0,0 | 8 ô; cap −0,5; mực −0,5 |
| Thanh bên Calc | 9 ô (6 + 3); cap −0,5; mực −0,5…0,0 | 9 ô (6 + 3); cap −0,5; mực −0,5…0,0 | 7 ô (6 + 1); cap −0,5; mực −0,5 |
| Tùy chọn (15 ô, gồm Tên viết tắt) | 15 ô; cap −0,5; mực −0,5…0,0 | 15 ô; cap −0,5; mực −0,5…0,0 | 15 ô; cap −0,5; mực −0,5…0,0 |
| Hộp thoại Phông | 5 ô; cap −0,5; mực −0,5 | 5 ô; cap −0,5…0,0; mực 0,0…+0,5 | 5 ô; cap −0,5…0,0; mực −0,5…0,0 |
| Định dạng ô (Calc) | 3 ô; cap −0,5; mực −0,5 | 3 ô; cap −0,5; mực −0,5…0,0 | 3 ô; cap −0,5; mực −0,5 |
| Đoạn văn | 4 ô; cap −0,5; mực −0,5 | 4 ô; cap −0,5; mực 0,0 | 4 ô; cap −0,5; mực −0,5 |
| Tổng | 46 ô, 0 lệch quá 1 px | 46 ô, 0 lệch quá 1 px | 42 ô, 0 lệch quá 1 px |

Ô hẹp dưới ngưỡng theo tỉ lệ, chữ H đơn, không cuộn:
- 100 %: 9 ô (Tên viết tắt 57 px; hộp Phông 98 px và 76 px; hai ô định dạng 62 px; cỡ chữ thanh bên Writer và Calc 27 px và 42 px). Cap −0,5 ở tất cả.
- 125 %: 10 ô (Tên viết tắt 69 px; hộp Phông 93 px; hai ô định dạng 75 px; cỡ chữ thanh bên 23 px và 54 px; hai ô ribbon Tên phông 105 px). Cap từ −0,5 đến 0,0.
- 150 %: 6 ô (Tên viết tắt 82 px; hộp Phông 112 px, nay được chấm; hai ô định dạng 90 px; cỡ chữ thanh bên 66 px). Cap −0,5 đến 0,0.

Không chấm được (vô hiệu hóa, không thể nhập probe): `Theo` và `Giá trị giãn cách` (Đoạn văn), `Thụt lề:` (thanh bên Calc).

Ảnh trong `plans/reports/assets/text-vcenter-261202/`:
- `sidebar-p100-writer-panel.png`, `sidebar-p125-writer-panel.png`, `sidebar-p150-writer-panel.png`: khung Thuộc tính của Writer với các ô đã đổ probe, phóng 1×.
- `narrow-p{100,125,150}-options-tenviettat-field.png`: ô Tên viết tắt, phóng 4×.
- `narrow-p{100,125,150}-sidebar-font-size-field.png`: ô cỡ chữ thanh bên Writer, phóng 4×.
- `narrow-p150-character-spin-112px-field.png`: ô spin 112 px ở 150 % (`Trong suốt`) nay hiện chữ H đơn, phóng 4×.
- Đối chiếu cắt chữ cũ: `hst5-p125-options-field-zoom.png` (probe đầy đủ, H bị cuộn khuất) với `narrow-p125-options-tenviettat-field.png` (H đơn, đủ hình).
- Ảnh thô (PNG và JSON, không đưa vào repo): `/tmp/claude-0/-home-office/0cc921e8-9cf4-4aee-9b85-cac626fcb52b/scratchpad/shots12/out12/`. CSV của checker: `/tmp/claude-0/-home-office/0cc921e8-9cf4-4aee-9b85-cac626fcb52b/scratchpad/shots12/p100.csv`, `p125.csv`, `p150.csv`.

### Giờ giữ khóa HST5 (giờ Asia/Saigon)

Mọi lượt UI dùng `console_lock.py run hst5 tester-vcenter-sb 0` (không chờ, không phá khóa). Khóa console và desktop hst-office-ba được trả sau mỗi lượt. Không lượt nào lấy được khóa khi đang có người giữ, và không khóa nào của người khác bị động vào. HST3 đã được cài bản thử nhưng không chạy UI: khóa `tester-rc105-en` giữ từ 11:37:30.

Vòng này có 9 lượt, tổng khoảng 38 phút:
- 11:39:29–11:47:31 (8 phút 2 giây): ô spin vẫn không hiện probe, số liệu không dùng.
- 11:48:18–11:56:09 (7 phút 51 giây): như trên, không dùng.
- 11:56:53–11:59:07, 11:59:42–12:01:56, 12:02:25–12:05:00, 12:16:18–12:18:54, khoảng 2 phút 15 đến 2 phút 40 giây mỗi lượt: chẩn đoán một ca hoặc hai ca, không dùng trong bảng.
- 12:13:18–12:15:55 (2 phút 37 giây): chẩn đoán, không dùng trong bảng.
- 12:19:39–12:21:30 (1 phút 51 giây): lượt lỗi do file bị cắt nhầm lớp `Platform`, không dùng.
- 12:23:08–12:31:04 (7 phút 56 giây): lượt cuối, toàn bộ số liệu trên.

Sau lượt cuối, tỉ lệ màn hình HST5 đọc lại là 100 %, khóa console và desktop đều FREE.

### Câu hỏi còn mở

1. Ba ô vô hiệu hóa (`Theo`, `Giá trị giãn cách`, `Thụt lề:`) chỉ được đo khi bật lên. Muốn phủ, cần đặt giãn dòng sang loại bật ô hoặc chọn mục khác trong thanh bên. Chưa làm, vì thay đổi trạng thái giao diện có thể làm lệch các ô khác.
2. Ngưỡng 100 logic px là quy ước đo. Nếu chủ dự án muốn ngưỡng khác (ví dụ theo cỡ chữ của ô), cần quyết định.
3. Ca Start Center không chạy lại trong đợt này. Số +1,0 px cap của ô tìm kiếm ở 150 % trong đợt trước vẫn là số cũ.
4. Kiểm sát mép là heuristic hai cột, không thay được việc xem ảnh. Chữ bị cắt xa mép không bị bắt.
5. Lượt đo trên HST5 là một mốc, chưa lặp lại. HST3 chưa chạy UI, vì khóa của `tester-rc105-en` đang giữ.
6. macOS chưa đo thanh bên.

## Ô tìm kiếm Start Center ở 100/125/150 % (sửa trong phần tự vẽ)

Ngày: 03/12/2026 (Asia/Saigon). Commit trên `feat/start-center-1.0.5` (merge `9cd171f7`, qua `feat/start-center-1.0.5-layout` → `feat/start-center-1.0.5-stack-vcenter`). Tôi không merge vào main và không đổi VERSION. Chỉ sửa trong `sfx2/source/startcenter/hststartcenterwindow.cxx`, tức phần Start Center tự đặt ô nhập; không đụng VCL chung. Edit vẫn căn theo dòng, không đổi sang cap-height.

### Kết quả

Đo trên HST5, cùng phiên, cùng công cụ (`text_vcenter_shots.py`, ca `start-center`, chuỗi thử `H ẾỞỮ gyp`, nền sáng). Bản trước là `4b15bde2`, cùng mã đặt chữ với MSI `7629ab90` mà tester đã đo. Bản sau là `e25c1147`. Màn hình đã trả về 100 % ngay sau lượt đo; driver đọc lại được 100 %.

| Tỉ lệ | Trước: cap / mực | Sau: cap / mực |
|---|---|---|
| 100 % | +0,5 / +0,5 | −0,5 / −0,5 |
| 125 % | +0,5 / +1,0 | −0,5 / 0,0 |
| 150 % | +1,0 / **+1,5** | 0,0 / +0,5 |

- Số "trước" khớp đúng số tester đã báo.
- Sau bản sửa, cả ba tỉ lệ đều trong ±0,5 px, theo cả cap lẫn mực.

Đối chiếu thêm:
- HST3, 100 %: trước +0,5 / +0,5, sau −0,5 / −0,5. Kết quả giống HST5.
- Linux gen, bản `c3a805df` (đã có bản sửa), 96/120/144 dpi: cap 0,0 / 0,0 / 0,0, mực +0,5 ở cả ba. Không đổi so với trước.

### Nguyên nhân của chênh 1,5 px giữa HST3 (−1) và HST5 (+0,5)

Đây là **hai bản build khác nhau**, không phải do máy, DPI hay font.
- Số −1 của HST3 (mục 2) đo trên nhánh `text-vertical-centering`. Nhánh này chỉ cho ô nhập lấp đầy khung (`set_expand`) và chưa có bước dịch ô theo chữ hoa của Start Center.
- Số +0,5 của HST5 đo trên MSI của nhánh stack, có bước dịch đó.
- Cùng một MSI cho cùng một số trên cả hai máy: trước là +0,5 trên cả HST3 lẫn HST5, sau là −0,5 trên cả hai.

### Nguyên nhân lệch lên ở 125/150 %

Start Center dịch ô nhập sao cho điểm giữa dải chữ hoa trùng điểm giữa khung. Trước đây, điểm giữa này lấy từ `GetTextBoundRect("H")`, tức khung đường viền glyph.

Trên Windows, khung đường viền lớn hơn phần mực thực sự vẽ ra. Vết ghi (bản chẩn đoán `diag/start-center-search-ink`, không merge) cho thấy:

| Tỉ lệ | Khung viền (hàng) | Mực đã vẽ (hàng) | Khung viền thừa |
|---|---|---|---|
| 100 % | 4..13 | 4..12 | 1 hàng ở đáy (hàng của đường cơ sở) |
| 125 % | 4..14 | 5..13 | 1 hàng ở đỉnh, 1 hàng ở đáy |
| 150 % | 5..15 | 5..14 | 1 hàng ở đáy |

Vì vậy điểm giữa ước tính thấp hơn thực tế nửa pixel. Phép làm tròn sau đó đẩy chữ lên +0,5 đến +1 px, và lệch lớn dần theo cỡ chữ. Trên Linux, khung viền trùng với mực, nên lệch là 0,0.

DPI không phải nguyên nhân. VirtualDevice dùng để đo có cùng DPI với cửa sổ (96/120/144, đọc từ vết ghi).

### Bản sửa

- Đo mực bằng cách vẽ thật chữ "H" lên một VirtualDevice: dùng font của ô ở cỡ pixel, màu nền khung và màu chữ của ô. Sau đó lấy các hàng có độ chênh sáng từ 1/3 độ tương phản trở lên. Cách này đo đúng như cách ô nhập vẽ, kể cả hinting.
- Khi chữ cách giữa đúng nửa pixel, chữ được đặt thấp xuống (`floor(x + 0,5)` thay cho `lround`). Lý do: dấu tiếng Việt phía trên chữ hoa làm chữ trông cao. Quy tắc này chỉ có tác dụng ở 125 % trên HST5, khi lệch đúng −0,5: mực từ +1,0 về 0,0.
- Test đơn vị: `CppunitTest_sfx2_hst_startcenter` đạt, 23/23 (Linux, job `q261203-131608-7b2d`). Chưa có test đơn vị cho độ lệch theo pixel, vì Linux headless không vẽ được ô nhập con. Việc kiểm tra được làm bằng bộ đo trên máy thật như ở trên.

### Ảnh

`plans/reports/assets/text-vcenter-261202/hst5-p{100,125,150}-start-center-search-before-after.png`: ô tìm kiếm phóng 3×. Hàng trên là trước, hàng dưới là sau.

### Khóa và tỉ lệ màn hình

- Mọi lượt đi qua `console_lock.py run <máy> fullstack-start-center-scene`. Không phá khóa của ai.
- HST5:
  - 12:47–13:00: bản chẩn đoán, có 3 tỉ lệ.
  - 13:44–13:57: bản sau, có 3 tỉ lệ.
  - 14:01–14:04: bản trước, có 3 tỉ lệ. Lần chạy đầu bản trước lỗi khởi động, vì driver truyền biến môi trường Python của bản sau cho bản trước. Lỗi đã được sửa trong driver.
  - Mỗi lượt đổi tỉ lệ đều trả về 100 % trong khối `finally`. Driver không dùng `Stop-Process` theo đường dẫn; công cụ chụp chỉ dừng office do chính nó mở.
- HST3: chỉ đo 100 %, trong phiên `kiemtra` (khoảng 13:47–13:51 và 13:54). Không đổi tỉ lệ, vì làm vậy sẽ đổi luôn màn hình của admin.
