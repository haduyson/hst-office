# Điều tra: "mở file Excel hơn 6 MB đen thui" (HST Sheets 1.0.4)

Ngày 04/12/2026, tác tử debugger. Chỉ điều tra và tái hiện, không sửa code, không merge, không nâng VERSION.
Bản đo: rc `rc/1.0.5-test` (queue `q261204-030542-a33c` .deb, `q261204-030725-06c2` .msi, 1.0.5-beta.1).
Bộ công cụ, tệp mẫu và kết quả: `/data/hst-agents/debugger-calc-black/` (Linux `runs/`, Windows `win/`).

## Tóm tắt

- **Đã tái hiện được "đen thui" trên Windows (HST5) và có nguyên nhân rõ.** Mở một .xlsx khoảng 6 MB nhiều công
  thức **không có kết quả lưu sẵn** thì HST tính lại toàn bộ ngay trong lúc nạp và không phản hồi suốt thời gian đó.
  Với giao diện tối (chế độ tối của HST, cũng là chế độ mặc định khi Windows để tối), cả cửa sổ đen gần như hoàn
  toàn, chỉ còn thanh "Nạp tài liệu". Với giao diện sáng thì cửa sổ xám nhạt. Cỡ tệp không phải nguyên nhân.
- Khi một .xlsx chứa nhiều công thức mà không có giá trị kết quả trong tệp (hoặc mọi kết quả đều 0), bộ nhập
  `WorkbookFragment::recalcFormulaCells` (`sc/source/filter/oox/workbookfragment.cxx:700-709`) gọi
  `ScDocShell::DoHardRecalc()` **ngay trong lúc nạp**. Luồng chính chờ trong `comphelper::ThreadPool::waitUntilDone`
  (ngăn xếp gdb ở mục 3), không bơm thông điệp, không vẽ lại. Windows đánh dấu cửa sổ "Not responding"
  (`IsHungAppWindow = 1`) suốt quá trình tính.
- Đo trên tệp 5,7 MB (75 000 dòng, SUMIF/COUNTIFS cả cột, INDEX/MATCH, VLOOKUP sang trang khác, SUMPRODUCT mảng),
  không có kết quả lưu sẵn:
  - HST5, cả 28 luồng: không phản hồi từ giây 12 đến giây 113, mở xong ở giây 119.
  - HST5, giới hạn 4 lõi (giống PC văn phòng): CPU bận từ giây 5 đến giây **638 (khoảng 10,6 phút)**, khoảng 2 500
    giây CPU. Suốt thời gian đó cửa sổ trống.
  - Cùng công thức đó, **có** kết quả lưu sẵn (tệp do Excel lưu): mở trong 10 giây trên HST5, 7 giây trên Linux.
- **Không riêng HST.** LibreOffice gốc 26.8.3 (tải từ documentfoundation.org) trên cùng máy Linux: 72 giây, cùng
  dạng CPU (HST: 85 giây, mỗi bên đo một lần nên chênh lệch chưa có ý nghĩa).
- **Giả thuyết "lỗi vẽ Skia/GPU": chưa thấy bằng chứng.** Ở 26.8, Skia trên Windows mặc định là raster
  (`ForceSkiaGPU = false`, `vcl/skia/SkiaHelper.cxx:269-277`); `skia.log` của HST5 ghi `RenderMethod: raster`.
  Với `SAL_SKIA=vulkan`, GT 730 vẫn rơi về raster, nên chưa kiểm được đường vẽ GPU.
- Khả năng cao nhất: tệp của người dùng do phần mềm khác xuất ra, không có kết quả công thức, và máy dùng giao diện
  tối. Phần mềm "Artcraft" mở được có lẽ vì nó dùng kết quả lưu sẵn hoặc chỉ tính phần đang hiển thị. Cần tệp hoặc
  câu trả lời ở mục 6 để xác nhận và để loại trừ lỗi vẽ GPU.

## 1. Đối chiếu với các chẩn đoán đã có

- `debugger-261202-1125-hang-104-python.md`: cụm treo Writer 1.0.4. #53 cũng có mô tả "đứng máy, đen thui", nhưng
  đó là Writer, nên không trùng nguyên nhân với ca này. Kết luận "chưa có ngăn xếp lúc treo" ở báo cáo đó vẫn đúng.
  Bản 1.0.5 đã có ghi chẩn đoán lúc treo: `session.json` → `unresponsive.captures`. Ca này đã kích hoạt cơ chế đó
  trên Linux: "main thread has not answered for 15 s … answered again after 71 s".
- `debugger-261115-0035-large-office-open.md` và `debugger-261113-1625-large-file-open-ship.md`: đã sửa phần
  shared formula bị tính lại (`hst-calc-xlsx-shared-formula-results.patch`) và lỗi abort sau 10 phút
  (`hst-threadpool-no-timeout-abort.patch`). Trường hợp **thiếu hẳn kết quả** vẫn tính toàn bộ, đúng như mô tả của
  patch: "A document whose formula results are all 0 or missing is still recalculated in full". Ca hiện tại chính
  là trường hợp còn lại này.
- Các báo cáo liên quan Skia: `vcl-windows-skia-transparent-rect` (thanh màu tối do `DrawTransparent`) không áp
  dụng cho toàn bộ cửa sổ đen.
- CSDL báo lỗi: chưa đọc được. Lệnh SSH chỉ đọc tới máy chủ `system.hasontech.vn` bị bộ phân loại auto-mode từ chối;
  trên máy này không có bản sao dữ liệu. Vì vậy chưa kiểm được có báo lỗi treo nào khi mở xlsx lớn.

## 2. Tái hiện

### 2.1 Tệp mẫu (tự sinh, không dùng tệp người dùng)

| Tệp | Cỡ | Nội dung |
|---|---|---|
| calc-values.xlsx | 6,1 MB | 90 000 dòng số/chữ/ngày, ít kiểu ô |
| calc-styles.xlsx | 7,3 MB | khoảng 4 000 định dạng ô, định dạng điều kiện cả cột, xác thực dữ liệu |
| calc-formulas.xlsx | 11,1 MB | công thức có kết quả lưu sẵn (shared formula) |
| calc-formulas-noresults.xlsx | 8,1 MB | như trên nhưng không có kết quả lưu sẵn |
| real-socai.xlsx | 9,0 MB | sổ bán hàng 55 000 dòng, viền/tô màu từng ô, ô gộp, cố định ô, lọc tự động, bảng, 4 loại định dạng điều kiện, 3 ảnh, VLOOKUP/SUM (openpyxl, không có kết quả lưu sẵn) |
| fheavy-excel.xlsx | 6,3 MB | 60 000 dòng × (SUMIF cả cột, COUNTIFS cả cột, INDEX/MATCH và VLOOKUP sang trang DanhMuc, SUMPRODUCT mảng 3 000 dòng, IF), **có** kết quả, generator "Microsoft Excel" |
| fheavy-othergen.xlsx | 6,3 MB | như trên, generator lạ |
| fheavy-nocache.xlsx | 5,7 MB | 75 000 dòng, cùng công thức, **không** kết quả |

Bộ sinh tệp: `scripts/perf/large_file_fixtures.py` của repo, cùng `scripts/make_realistic_xlsx.py` và
`scripts/make_formula_heavy_xlsx.py` trong thư mục làm việc. Chưa có tệp dùng DOCTIEN/VND: tệp từ Excel không chứa
các hàm này (add-in VND của Excel được `excel_addin_calls_job` đổi khi mở, phần này đã đo ở mục 3).

### 2.2 Linux (.deb, Xvfb 1600×1000, VCL gen, 32 luồng)

"Mở xong" là lúc tiêu đề cửa sổ có tên tệp; khi mở xong vùng ô đã vẽ đầy đủ.

| Tệp | Mở xong | Ghi chú |
|---|---|---|
| calc-values | 5 s | |
| calc-styles | 20 s | |
| real-socai | 17 s | vẽ đúng, có định dạng điều kiện |
| calc-formulas-noresults | 37 s | khoảng 680 giây CPU |
| fheavy-excel | 7 s | |
| fheavy-othergen | 19 s | đơn luồng: chỉ tính lại công thức trả về chữ |
| fheavy-nocache | 85 s (lần 2: 86 s) | khoảng 28 lõi bận 55 giây, rồi đơn luồng 15 giây, rồi 28 lõi thêm 5 giây |
| fheavy-nocache, LibreOffice gốc 26.8.3 | 72 s | cùng dạng CPU |
| fheavy-excel, LibreOffice gốc 26.8.3 | 6 s | |

Trong lúc nạp, cửa sổ xám, thanh "Nạp tài liệu" đầy, không có ruy-băng hay lưới ô (`runs/gen-fheavy-nocache/shot-*.png`).

### 2.3 Windows HST5 (Win 11 26200, GT 730, 1920×1080, 100 %), khóa console `debugger-calc-black`

MSI được bung bằng `msiexec /a` vào `D:\hst-test\calc-black\inst`, không cài vào máy. Mỗi lần chạy dùng một profile
riêng, đã bỏ qua màn hình Chào mừng. Mỗi giây ghi lại: cửa sổ, `IsHungAppWindow`, CPU; cứ 2 giây chụp màn hình một lần.

| Chạy | Mở xong | Không phản hồi | Vùng cửa sổ trong lúc nạp |
|---|---|---|---|
| small (đối chứng) | 5 s | không | – |
| fheavy-excel | 10 s | không | xám nhạt, thanh tiến trình |
| fheavy-othergen | 19 s | 1 mẫu (12,9 s) | xám nhạt |
| real-socai | 13 s | không | xám nhạt; sau khi mở vẽ đúng (ảnh có định dạng điều kiện, ảnh nhiễu) |
| calc-styles | 17 s | không | xám nhạt |
| fheavy-nocache, 28 luồng | 119 s | **12 → 113 s** | xám nhạt, thanh "Nạp tài liệu" đầy |
| fheavy-nocache, 28 luồng, thu nhỏ/khôi phục/bấm chuột ở 28 s | khoảng 120 s (theo ảnh) | – (*) | vẫn xám nhạt, không đen |
| fheavy-nocache, **4 lõi**, thu nhỏ/khôi phục/bấm chuột ở 38 s | CPU dừng ở **638 s** | – (*) | xám nhạt suốt khoảng 10 phút |
| fheavy-nocache, **giao diện tối** (ApplicationAppearance = 2), 28 luồng | khoảng 125 s (CPU) | – (*) | **đen gần như hoàn toàn** (độ sáng trung bình 25/255), chỉ có thanh "Nạp tài liệu" ở đáy |
| fheavy-nocache, SAL_SKIA=vulkan | khoảng 120 s | – (*) | trắng; `skia.log` vẫn ghi `raster` (GT 730 không dùng Vulkan) |

(*) Profile mới làm soffice.bin khởi động lại lần đầu; sau đó script không liệt kê được cửa sổ. Kết quả lấy từ ảnh
chụp và thời gian CPU.

### 2.4 Giao diện tối và Vulkan

- **Giao diện tối tái hiện đúng "đen thui".** Trong cả khoảng tính lại, khung cửa sổ được tô bằng màu nền tối
  (#191919) và không có gì khác. Ảnh: `win/dark-c0-p30-fheavy-nocache/shot-009..039.jpg`, giống nhau từng điểm ảnh từ
  giây 13 tới giây 43. Trên máy 4 lõi, màn hình này sẽ kéo dài khoảng 10 phút. Mặc định HST theo chế độ sáng/tối
  của Windows (ApplicationAppearance = 0), nên người dùng bật Windows tối sẽ thấy đúng cảnh này. Chưa thử đổi chủ đề
  Windows trên HST5 vì máy dùng chung; thay vào đó đặt trực tiếp chế độ tối của HST trong profile.
- Vulkan: `SAL_SKIA=vulkan` trên GT 730 vẫn chạy raster, nên **chưa kiểm được đường vẽ GPU**.
- Phụ: hai lần chạy cuối dùng profile chép từ một phiên đã bị kill, nên sau khi mở xong hiện hộp "Lần trước HST
  Office bị đóng đột ngột…". Đây là do cách thử, không phải lỗi. Có điều đáng chú ý: người dùng kill HST giữa lúc
  "treo" 10 phút thì lần mở sau cũng gặp hộp này.

## 3. Nguyên nhân gốc (đã chứng minh cho trường hợp "mở lâu, trống, không phản hồi")

Ngăn xếp luồng chính (gdb, Linux, giây 15 và 35, giống nhau):

```
comphelper::ThreadPool::waitUntilDone
ScFormulaCell::Interpret
ScTable::CalcAll / ScDocument::CalcAll
ScDocShell::DoHardRecalc
libscfiltlo (WorkbookFragment::finalizeImport -> recalcFormulaCells)
oox::core::FastParser::parseStream ... SfxObjectShell::DoLoad / SfxBaseModel::load
```

- `workbookfragment.cxx:700-709`: nếu generator không thuộc nhóm "biết chắc" (Microsoft/LibreOffice/HSTOffice) và
  không có kết quả khác 0, thì `bHardRecalc = true`. Điều kiện này cũng đúng khi tệp không lưu kết quả nào. Khi đó
  `DoHardRecalc` chạy ngay trong `load()`.
- `OOXMLRecalcMode` mặc định là 1 ("không bao giờ"; `main.xcd` của bản build), nên không hỏi người dùng và cũng
  không phải nguyên nhân. Trường hợp thiếu kết quả bị tính lại bất kể thiết lập này.
- Tính theo nhóm công thức chạy đa luồng. Luồng chính đứng chờ cả nhóm (SUMIF cả cột 75 000 ô tốn O(n²) phép so
  sánh), không gọi Reschedule hay tiến trình. Thanh "Nạp tài liệu" đứng ở mức đầy, cửa sổ không vẽ lại được.
- Khoảng cuối cùng có nhiều luồng chạy lại (Linux 73-80 s, Windows 108-113 s) cũng có ở LibreOffice gốc, nên không
  do HST. Lúc đó job `ExcelAddinCallsJob` (OnLoadFinished) chạy `findAll` trên trang 75 000 dòng, đo được 3,4 s
  (bản cài có ghi thời gian, đã trả lại như cũ sau khi đo). Chưa chứng minh `findAll` là nguồn của đợt tính đó.
- Loại công thức nào gây chậm: SUMIF/COUNTIFS trên **cả cột**, và SUMPRODUCT mảng trên vùng lớn, được viết lại cho
  từng dòng. Thời gian tăng theo bình phương số dòng, không theo số MB.

**Các patch HST liên quan đến tính công thức, nhóm công thức, string pool và bộ nhập xlsx đã được kiểm.** Không
patch nào gây ra việc tính lại toàn bộ. LibreOffice gốc cũng tính lại, và HST mở tệp có kết quả trong 7-10 s.
- `hst-calc-xlsx-shared-formula-results`: giữ kết quả của shared formula, không đánh dấu bẩn; làm nhanh hơn.
- `hst-calc-xlsx-shared-formula-join-on-import`: gộp nhóm ngay lúc nhập, giữ nguyên `RecalcMode`/trạng thái bẩn khi
  so sánh.
- `hst-sheets-xlsx-hst-generator-known`: thêm "HSTOffice/" vào danh sách generator tin cậy.
- `hst-threadpool-no-timeout-abort`: thay việc abort sau 10 phút bằng chờ tiếp. Chính patch này khiến máy chậm
  **chờ tiếp** thay vì sập.
- `hst-calc-threaded-calc-default-cell-format`: sửa tranh chấp dữ liệu, không ảnh hưởng thời gian.
- `hst-svl-string-pool-open-addressing`: chỉ đổi bảng băm của string pool.
- `hst-sheets-dynamic-array-hooks`: chỉ thêm lời gọi khi nhập/sửa công thức mảng.
- Bộ tối ưu định dạng điều kiện/chiều cao dòng (`hst-calc-condformat-*`, `hst-calc-optimal-row-height-pass`).
Chênh lệch 85 s (HST) và 72 s (gốc) chưa đủ dữ liệu để kết luận có hồi quy.

Tệp nào không có kết quả lưu sẵn: tệp do phần mềm kế toán/ERP, trang web, thư viện (openpyxl, PhpSpreadsheet ở chế
độ không tính trước) xuất ra, hoặc do một phần mềm bảng tính khác lưu mà không tính. Nếu chính tệp đó mở bằng Excel
rồi lưu lại, nó sẽ có kết quả và HST mở trong vài giây.

## 4. Phân loại theo yêu cầu

| Giả thuyết | Kết luận | Bằng chứng |
|---|---|---|
| (a) Đang nạp, cửa sổ chưa vẽ | **Đúng, là nguyên nhân đã tái hiện**: tính lại toàn bộ công thức trong lúc nạp, 2 tới hơn 10 phút; giao diện tối thì cửa sổ đen | mục 2-3 |
| (b) Treo thật (không bao giờ xong) | Loại trừ với tệp mẫu: mọi lần chạy đều xong, kể cả với 4 lõi | mục 2.3 |
| (c) Lỗi vẽ Skia/GPU | Chưa có bằng chứng; mặc định 26.8 là raster; chưa thử được Vulkan | mục 2.4, `skia.log` |
| (d) Lỗi bộ nhập với một cấu trúc cụ thể | Chưa loại được nếu không có tệp | – |

## 5. Đề xuất (chưa làm)

1. **Phản hồi khi tính lại lúc mở** (ưu tiên cao, HST tự làm được):
   - Khi `recalcFormulaCells` quyết định tính lại toàn bộ mà tệp lớn (ví dụ trên 50 000 công thức), hiện thanh
     tiến trình "Đang tính lại công thức…" (`ScProgress`, interpret progress) và cho luồng chính bơm thông điệp giữa
     các nhóm công thức.
   - Hoặc **hoãn** việc tính: mở tệp với kết quả rỗng/bẩn và để view tính phần đang nhìn thấy. Upstream đã làm vậy
     ở nhánh `broadcastRecalcAfterImport` cho tệp có kết quả. Rủi ro: hàm SUM ở đầu trang vẫn kéo theo toàn bộ cột.
2. **Hiển thị thông tin**: một thanh thông tin sau khi mở, kiểu "Tệp không có kết quả công thức lưu sẵn; HST đã
   tính lại X công thức trong Y giây", để người dùng hiểu vì sao chậm.
3. **Đo thêm**: SUMIF/COUNTIFS trên cả cột là O(n²). LibreOffice có bộ nhớ đệm `ScSortedRangeCache` cho
   COUNTIF/SUMIF. Nên kiểm xem cache này có được dùng khi tính nhóm đa luồng trong lúc nạp hay không, bằng profiler
   trên Linux (cần một nhiệm vụ riêng).
4. **Chẩn đoán**: `session.json` → `unresponsive.captures` của 1.0.5 nên ghi thêm "đang nạp tệp X, giai đoạn
   recalc", để lần sau phân biệt được treo lúc nạp với treo thật.
5. Hướng dẫn cho người dùng ngay bây giờ: chờ cho tới khi mở xong (có thể hơn 10 phút trên máy 4 lõi); hoặc mở tệp
   bằng Excel rồi lưu lại một lần, sau đó HST sẽ mở nhanh.

## 6. Thông tin cần xin người dùng

1. **Tệp mẫu**: tệp gốc, hoặc bản đã xóa dữ liệu nhưng giữ nguyên công thức. Nếu không gửi được, cần biết tệp do
   phần mềm nào tạo ra (phần mềm kế toán? xuất từ web?) và có nhiều SUMIF/VLOOKUP/SUMPRODUCT không.
2. "Đen thui" là **cả cửa sổ** đen (kể cả thanh tiêu đề/ruy-băng) hay chỉ **vùng ô**? Có ảnh chụp màn hình không?
   Tiêu đề cửa sổ có chữ "(Không phản hồi)" không?
3. **Đã chờ bao lâu?** Chờ 15-20 phút thì tệp có mở ra không?
4. Phiên bản Windows (Win+R → `winver`), CPU (số lõi), RAM, **card đồ họa**, tỉ lệ màn hình (100/125/150 %).
5. Có bật **giao diện tối** (Windows hoặc HST) không? Có bật "Dùng tăng tốc phần cứng" trong HST Tùy chọn → Xem không?
6. "Artcraft" là phần mềm nào: tên đầy đủ hoặc ảnh logo. Nếu là phần mềm bảng tính khác thì không cần tính lại
   khi mở (có thể nó dùng kết quả lưu sẵn hoặc tính lười).
7. Nếu được: gửi báo lỗi từ HST 1.0.5 sau lần treo (có `unresponsive.captures` và dòng Skia RenderMethod).

## Câu hỏi chưa giải quyết

- Màu đen mới tái hiện được với chế độ tối của HST. Chưa kiểm khi chỉ đổi chủ đề Windows sang tối (HST theo hệ
  thống) và chưa kiểm Windows 10. Cần người dùng xác nhận đang dùng giao diện tối (mục 6).
- Chưa kiểm được đường vẽ Vulkan/GPU (GT 730 rơi về raster).
- Chưa đọc được CSDL báo lỗi (SSH bị từ chối), nên chưa biết có ca tương tự từ các máy khác hay không.
- Chưa biết đợt tính lại thứ hai sau `DoHardRecalc` từ đâu ra; nó có ở cả LibreOffice gốc.
- Chênh lệch HST 85 s và LibreOffice gốc 72 s mới đo một lần mỗi bên, chưa đủ để kết luận có hồi quy.

Status: DONE_WITH_CONCERNS
