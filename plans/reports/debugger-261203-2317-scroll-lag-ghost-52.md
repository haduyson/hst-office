# #52: cuộn trang bị lag, chữ để lại tàn ảnh (HST Writer 1.0.4)

Ngày 03/12/2026. Nhánh `fix/scroll-ghost-52-1.0.5`, tách từ `origin/rc/1.0.5-test` (ef13c6a6), đã push. Các commit: 3b7f1594, c8424b5d, 69be2f1e. Không merge main và không đổi VERSION.

## Kết luận

- **Vệt chữ (tàn ảnh) đã tìm ra nguyên nhân, đã sửa và có số đo trước/sau.**
  - Writer cuộn bằng cách chép pixel đang có trên màn hình (`Window::Scroll`), rồi chỉ vẽ dải mới lộ ra.
  - Khi độ dời không phải số nguyên pixel, một số dòng chép sang bị lệch 1 px so với phần vẽ mới. Lệch xảy ra nhiều nhất ở các dòng có công thức (ảnh xem trước WMF của MathType/OLE). Phần lệch còn nguyên cho đến khi có gì đó vẽ lại.
  - Độ dời không nguyên pixel khi zoom khác 100 % (110 %, "vừa trang"…) hoặc khi tỉ lệ màn hình là 175 %.
  - Tài liệu Word hay tự mang zoom: tệp thử s037.docx có `w:zoom 110`.
  - Lỗi có từ 1.0.2. Nó nằm ở đường cuộn của Writer, không do patch nào của 1.0.3/1.0.4.
- **"Lag" chưa tái hiện được thành lỗi riêng trên HST5.**
  - Mỗi nấc cuộn mất 55–65 ms với văn bản thường và 71–79 ms với tài liệu có 1032 công thức.
  - 1.0.2, 1.0.4, rc và bản sửa đều như nhau.
  - Khi quay bánh xe liên tục, màn hình vẫn cập nhật, khoảng trống lớn nhất ≤ ~100 ms.
  - Cần thông tin máy của người dùng (xem phần câu hỏi cuối).

## 1. Báo lỗi gốc

Lấy từ CSDL system.hasontech.vn, chỉ đọc, chỉ các cột kỹ thuật.

- **Bản/hệ thống:** #52, Writer 1.0.4 build 10000, Windows 11 10.0.26200, vi-VN.
- **Hiển thị:** **UI scale 150 % (144 DPI)**, Skia: UseSkia=true, ForceSkia=false, ForceSkiaGPU=false; in use: **raster**. Theo `SkiaHelper.cxx` của 26.8, raster là mặc định trên Windows khi không bật ForceSkiaGPU.
- **Thiếu:** GPU/driver, CPU, zoom, tài liệu, ảnh chụp.
- **Mô tả:** "Khi cuộn trang, xảy ra tình trạng lag. Chữ bị kéo thành tàn ảnh ở 1 số dòng."
- **Log:**
  - Lên 1.0.4 lúc 11:23Z, sau khi phiên 1.0.3 kết thúc bất thường.
  - 12:52–12:53Z mở hộp "Định dạng công thức hoá học" 3 lần; báo lỗi lúc 13:26Z. Người dùng soạn công thức hoá học.
  - Không có dòng nào về cuộn hay vẽ.

## 2. Cách đo (HST5, Windows 11 26200, GT 730, 1920×1080)

**Công cụ.** Harness `scroll-probe.py`, lưu ở `/data/hst-agents/scroll-52/`. Mỗi lượt:
- dựng ảnh cài quản trị và hồ sơ mới;
- đặt tỉ lệ màn hình thật bằng DisplayConfig, rồi trả về 100 %: cả 53 lượt kết thúc ở 100 %;
- cuộn bằng `SendInput` WHEEL;
- lấy từng khung hình bằng DXGI Desktop Duplication.

**Cách phát hiện vệt.** So khung hình sau khi cuộn đã lặng với khung hình sau khi buộc vẽ lại toàn bộ (`RedrawWindow` → WM_PAINT → `ImplInvalidateOverlapFrameRegion`). Nếu cuộn đúng thì hai khung trùng khớp từng pixel. Chỉ so vùng tài liệu, bỏ ribbon/banner.

**Các bước cuộn.**
- **Nấc đơn:** một nấc, chờ lặng.
- **Vuốt nhanh:** 6 nấc cách 25 ms.
- **Cuộn dài:** 30 nấc cách 70 ms.
- **Chuỗi:** 12 nấc cách 25 ms hoặc 70 ms, lấy khung hình xen giữa các nấc.
- **Delta 30:** 40 sự kiện cách 10 ms, giống touchpad hoặc bánh xe độ phân giải cao.

**Bản thử.** Đều chạy từ MSI qua `msiexec /a`:
- 1.0.2 phát hành;
- 1.0.4 phát hành (sha256 c04fc8f0…, đúng bản trên website);
- rc/1.0.5-test, MSI q261203-154819-ba74 (44929c21);
- fix = ảnh rc + overlay `sw` q261203-201546-bd11 (3b7f1594).

**Tài liệu thử.**
- 57 trang chữ Times 14;
- cùng tài liệu đó có thêm 30 ảnh, đầu/chân trang và bảng;
- 180 đoạn có công thức hoá học định dạng chỉ số dưới/trên 58 %, giống lệnh ChemFormula;
- s037.docx, đề thi thật có 1032 công thức MathType OLE, `w:zoom 110`;
- s011.docx.

## 3. Giả thuyết và kết quả

| Giả thuyết | Kiểm tra | Kết quả |
|---|---|---|
| H1. Chép pixel khi cuộn lệch làm tròn ở độ dời không nguyên pixel | Mã: `ImplScroll` chép `llround(Δ·s)`, còn vẽ mới đặt điểm ở `llround((y+origin)·s)` (`vcl/source/outdev/map.cxx`). Hai cách chỉ khớp khi `Δ·s` là số nguyên. `SwView::SetVisArea` căn theo 8 px nên điều này đúng ở zoom 100 % (96 DPI: 15 twip/px; 144 DPI: 10), sai ở 110 % (0,11 px/twip). Đo: bảng dưới | **Xác nhận** |
| H2. Khác biệt do backend Skia raster / Vulkan / GDI | Kiểm `skia.log`: mọi lượt đều là `RenderMethod: raster` (26.8 trên Windows luôn dùng Skia; biến SAL_* không tới được soffice.bin qua launcher). Thời gian và vệt không đổi theo cấu hình | Loại: không phải biến số |
| H3. Patch 1.0.3 vẽ ảnh vector của OLE bằng primitive gây vệt/lag | 1.0.2 (chưa có patch) cũng có vệt (2/40). Thời gian mỗi nấc 1.0.2 64–74 ms, 1.0.4 71–79 ms | Loại cho vệt. Không thấy hồi quy lag |
| H4. Màn hình đứng khi quay bánh xe liên tục (idle flush bị đói) | Chuỗi 12 nấc cách 25 ms: 4–9 lần cập nhật trong lúc gửi, khoảng trống lớn nhất 36–104 ms, xong ≤ 110 ms sau nấc cuối | Loại trên HST5 |
| H5. Chỉ số dưới/trên (ChemFormula) ở zoom 100 % | Tài liệu hoá học, 150 %, zoom 100 %, delta 120 và 30: 0 vệt | Loại (ở zoom 100 %) |

**Vệt theo cấu hình.** Mỗi lần thử là một nấc, một lần vuốt, một lần cuộn dài hoặc một chuỗi.

| Cấu hình (150 %, raster) | Bản | Lần có vệt / số lần thử |
|---|---|---|
| Văn bản + ảnh, zoom 100 % | 1.0.4 | 0 / >100 (cả 100 % và 175 % tỉ lệ màn hình, "vừa trang" 144 %) |
| Văn bản + ảnh, zoom 110 % | rc | **5 / 72** (dải 35–70 hàng pixel, lệch đúng 1 px) |
| Văn bản + ảnh, zoom 110 % | fix | **0 / 72** |
| s037.docx (zoom 110 % theo tệp) | 1.0.4 | **14 / 140** |
| s037.docx | 1.0.2 | 2 / 40 |
| s037.docx | rc | 2 / 22 |
| s037.docx | fix | **0 / 62** |

**Bằng chứng vệt.**
- `flick2` của d104-g150-z110: sai khác nhỏ nhất ở dy = +1 (5124) so với dy = 0 (64942). Cả dòng chữ lệch 1 px.
- Ảnh s037, đặt cạnh nhau: bản cuộn, bản vẽ lại, mặt nạ khác biệt. Khác biệt nằm trên các công thức. Xem `/home/office/plans/reports/assets/scroll-52/s037-1.0.4-cuon-vs-ve-lai-vs-khac-biet.png` và `van-ban-zoom110-cuon-vs-ve-lai.png`.

**Thời gian mỗi nấc (trung vị).** Bản sửa không làm chậm hơn.

| Tài liệu | rc/1.0.4 | fix |
|---|---|---|
| Văn bản, zoom 110 % | 54 / 65 / 71 ms | 62 / 65 / 58 ms |
| s037 | 58–79 ms | 73–77 ms |

## 4. Bản sửa

**Patch** `patches/libreoffice/hst-sw-scroll-whole-pixels.patch`, đặt cuối `series`.
- `SwViewShell::SmoothScroll`, đoạn cuộn thường: vẫn gọi `Window::Scroll`, nên cửa sổ con vẫn dời như cũ. Khi `sw::hst::IsWholePixelShift` báo độ dời không nguyên pixel thì vẽ lại vùng đã cuộn (`Invalidate(*pRect)`). Ở zoom 100 % không có gì thay đổi.
- `sw/source/core/inc/hstscrollpixels.hxx`: hàm quyết định dùng thang `GetViewTransformation()`, tức đúng hệ số DPI × map scale mà VCL dùng để làm tròn.

**Test** `CppunitTest_sw_core_view`, lớp `HstScrollWholePixelsTest`, gồm hai test:
- Test đơn vị của hàm quyết định.
- Test trên cửa sổ soạn thảo thật: zoom 100 % thì nguyên pixel, 110 % thì không.
- **PASS:** job q261203-213914-d98f (Linux).
- **Giới hạn:** chưa có test đỏ→xanh ở mức pixel. Trong CppUnit cửa sổ soạn thảo bị ẩn, nên không chép/vẽ thật. Bằng chứng hành vi là phép đo trên HST5 ở mục 3.

**Kiểm tra repo:** `test_patch_series_complete`, `test_apply_patches_check`, `test_hst_own_policy_paths`, `test_license_policy` đều OK. Patch áp sạch trên cây đã có các patch trước nó trong series.

**MSI** của đầu nhánh 69be2f1e: `/data/hst-build-queue/out/q261203-213929-2c47/HSTOffice_1.0.5-beta.1_Win_x86-64_en-US_vi.msi` (sha256 ded81a2b1a670054…). Job c8424b5d (q261203-211509-25c7) hỏng trên HST4; nó đã được thay bằng job này.

## 5. Phòng tái diễn

- Các đường cuộn khác cũng dùng `Window::Scroll` với map mode thực: Calc, Impress, khung xem trước. Nên rà theo cùng tiêu chí "độ dời nguyên pixel".
- Có thể thêm harness DXGI "cuộn rồi so với vẽ lại" vào kiểm tra realwin trước phát hành, ở 150 % với zoom 110 %. Mỗi lượt khoảng 30 giây.

## 6. Dọn dẹp và lưu ý môi trường

- **HST5 đã trả về nguyên trạng:** đã xoá `C:\hst-test\scroll52`, tỉ lệ màn hình 100 %, đã trả thời gian nhấp nháy con trỏ, đã nhả khoá console và desktop.
- **Tiến trình:** dừng tiến trình 1.0.2 thử nghiệm theo PID. Không dùng Stop-Process theo đường dẫn.
- **Worktree:** đã xoá `/home/wt/scroll-52`. Nhánh còn trên origin.
- **Cửa sổ của người khác trên HST5:** có Terminal "nasm", UltraViewer và Settings mở. Lượt chạy đầu nhấp nhầm vào Terminal (không gõ phím nào). Sau đó harness luôn kích hoạt cửa sổ Writer của mình trước khi cuộn.
- **Bẫy của harness:**
  - LO tạo tệp `.~lock.*#` ẩn; cần `del /a`, nếu không thì lượt sau hiện hộp "Tài liệu đang được dùng".
  - 1.0.2 hiện hộp "Chào mừng" ở hồ sơ mới.
  - Biến SAL_SKIA/SAL_DISABLESKIA không đổi được backend.
- **Linux:** chưa đo. Đường mã nằm trong `sw` và `vcl`, không phụ thuộc nền tảng, nên dự kiến Linux cũng bị ở zoom ≠ 100 %.

Status: DONE_WITH_CONCERNS
Summary: Vệt chữ khi cuộn do Writer chép pixel theo độ dời không nguyên pixel (zoom ≠ 100 %, tài liệu Word thường mang zoom riêng). Đã sửa và đo trên HST5: trước 5/72 và 14/140 lần có vệt, sau 0/72 và 0/62, không chậm thêm. "Lag" chưa tái hiện thành lỗi riêng trên HST5.
Concerns: lệch 1 px khá nhỏ; chưa chắc người dùng thấy đúng hiện tượng này nếu họ dùng zoom 100 %. Chưa đo Linux. Chưa có test pixel đỏ→xanh trong CppUnit.

## Câu hỏi mở (cho người báo lỗi, qua điều phối)

1. Zoom đang dùng là bao nhiêu (số % ở góc phải thanh trạng thái)? Tệp có mở từ Word (.docx) không?
2. Vệt xuất hiện ở dòng có công thức (MathType, công thức hoá học) hay ở mọi dòng? Có thể gửi tệp mẫu hoặc quay màn hình lúc cuộn không?
3. Máy dùng CPU và card đồ hoạ gì, màn hình độ phân giải bao nhiêu? Lag xảy ra với mọi tệp hay chỉ tệp nhiều công thức/ảnh?
4. Cuộn bằng chuột, touchpad hay kéo thanh cuộn?
