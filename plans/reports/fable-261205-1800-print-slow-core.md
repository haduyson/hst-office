# In chậm trên Windows: nguyên nhân gốc trong lõi LibreOffice (Fable 5.2, 05/12/2026)

Cập nhật 05/12/2026 18:50 (Asia/Saigon). Chưa sửa gì vào nhánh phát hành. Máy thử: HST3. Không dùng HST1/HST5.

## 1. Kết luận

**Nguyên nhân gốc (độ chắc chắn: cao, đã chứng minh bằng đo và bằng can thiệp).** Với giấy A4, mỗi trang in
LibreOffice (và HST Office) thương lượng lại toàn bộ cấu hình máy in với driver **3 lần**, rồi đặt lại ngữ cảnh in
(`ResetDC`), dù không có gì thay đổi giữa các trang. Phần vẽ nội dung trang chỉ chiếm khoảng 0,3 giây trong 2 giây.

- Chỗ sai: `Printer::SetPaperSizeUser` (`vcl/source/gdi/print.cxx`, dòng 1305–1314 của 26.8.3.1). Hàm so khổ giấy
  đang đặt (đơn vị 1/100 mm, do driver báo: A4 = 21000 × 29700) với khổ được yêu cầu **sau khi đổi sang điểm ảnh
  máy in rồi đổi ngược lại**. A4 ở 600 dpi thành 4961 điểm ảnh, đổi ngược ra 21002 × 29701. Hai số không bao giờ
  bằng nhau nên hàm luôn kết luận "giấy đã đổi".
- `PrinterController` gọi hàm này 3 lần cho mỗi trang (`modifyJobSetup`, `getFilteredPageFile`, `printFilteredPage`
  trong `vcl/source/gdi/print3.cxx`). Mỗi lần trên Windows là: `OpenPrinter`, 4 `DocumentProperties`,
  5 `DeviceCapabilities`, `CreateIC` (`WinSalInfoPrinter::SetData`, `vcl/win/gdi/salprn.cxx`), rồi dựng lại danh
  sách phông của máy in (`ImplUpdateFontList` → `EnumFontFamiliesEx`). Cờ `mbNewJobSetup` bật lên nên
  `WinSalPrinter::StartPage` gọi thêm `ResetDCW` cho từng trang.
- Khổ A3, A5 cũng dính; Letter và Legal thì không (đổi qua lại không lệch). Trang ngang luôn dính vì cấu hình in giữ
  số đo chiều dọc của giấy. Người dùng Việt Nam in A4 nên gặp ở mọi tài liệu, mọi máy in.
- Đây là lỗi của LibreOffice gốc, không phải của HST: LibreOffice 26.2.6.3 trên cùng máy có đúng chuỗi lời gọi đó.
  Không liên quan Skia, bitmap hoá, ClearType hay DPI: trang vẫn được gửi dạng lệnh GDI (khoảng 1.100
  `ExtTextOutW` mỗi trang), chỉ 8 `StretchDIBits` cho 5 trang có ảnh.

**Số đo chính (HST Office 1.0.5-beta.1, HST3, in không giao diện `--pt`, tài liệu Writer 30 trang):**

| Trường hợp | Hàng đợi (driver) | Thời gian cả tiến trình | Mỗi trang (trong lệnh in) |
|---|---|---|---|
| A4, hiện trạng | Microsoft Print To PDF (v4) | 64,9 / 63,4 / 63,1 giây | khoảng 1,9 giây |
| Cùng nội dung, khổ Letter | như trên | 12,8 / 12,3 giây | 0,27 giây |
| A4, **mô phỏng bản sửa** | như trên | 15,7 giây | 0,32 giây |
| A4, hiện trạng | Brother DCP-B7640DW (v3, cổng tệp) | 53,7 giây | khoảng 2,2 giây |
| A4, mô phỏng bản sửa | như trên | 9,5 giây | 0,09 giây |
| A4, hiện trạng | Brother Laser Type1 Class Driver (v4) | 62,9 giây | khoảng 2,4 giây |
| A4, mô phỏng bản sửa | như trên | 16,0 giây | 0,32 giây |
| Word 16 in cùng tệp .docx | Microsoft Print To PDF | 3,6–4,0 giây (gửi xong) | 0,13 giây |

"Cả tiến trình" gồm khoảng 4,5 giây khởi động và mở tệp. "Mô phỏng bản sửa" là chạy bản đã cài dưới công cụ ghi
vết, cho lời gọi `SetPaperSizeUser` đầu tiên trong lệnh in chạy thật rồi bắt các lời gọi sau trả về ngay (đúng hành
vi của bản sửa với tài liệu một khổ giấy). Tệp in ra giống hệt hiện trạng: chỉ lệch 6–8 byte dấu thời gian, bằng
mức lệch giữa hai lần in hiện trạng.

## 2. Bằng chứng

### 2.1 Thời gian từng lời gọi trong một trang

Ghi vết bằng Win32 debug API (điểm dừng ở đầu và cuối từng hàm của gdi32 / winspool), Writer 30 trang A4, Print To
PDF. Trung bình mỗi trang trong lệnh in (có ghi vết: 2,53 giây/trang; không ghi vết: khoảng 1,9 giây/trang):

| Việc | Số lần mỗi trang | Thời gian mỗi trang |
|---|---|---|
| Dựng lại danh sách phông máy in sau mỗi `CreateIC` | 3 | khoảng 1.080 ms (3 × 360 ms) |
| `ResetDCW` | 1 | 282 ms |
| `CreateICW` | 3 | 259 ms |
| `DeviceCapabilitiesW` | 15 | 238 ms |
| `DocumentPropertiesW` | 12 | 180 ms |
| `EndPage` (driver nhận trang) | 1 | 246 ms |
| Vẽ nội dung (từ `StartPage` tới `EndPage`) | – | khoảng 50 ms |

- Cả 3 lần `CreateICW` và `ResetDCW` của mọi trang nhận cùng một DEVMODE (cùng mã băm `3899c6bb`, A4 dọc): không
  có gì thay đổi giữa các trang.
- Khoảng 360 ms sau mỗi `CreateICW` là `EnumFontFamiliesExW` (đã ghi vết riêng: 3 lần mỗi trang). LibreOffice gốc
  đã có báo lỗi 133685 nhắc `EnumFontFamiliesExW` khi in trên Windows, chưa sửa.
- soffice.bin tốn 13,5 giây CPU cho 30 trang A4 và 8,8 giây cho Letter: phần lớn thời gian thừa là chờ driver và
  spooler, khớp với báo cáo 20/11.

### 2.2 Các giả thuyết và cách loại

| Giả thuyết | Dự đoán | Kết quả |
|---|---|---|
| A. So khổ giấy lệch do làm tròn điểm ảnh | A4, A4 ngang chậm; Letter, Legal nhanh, bất kể khổ mặc định của hàng đợi | Đúng cả 5 phép thử |
| B. Chậm vì khổ tài liệu khác khổ mặc định của hàng đợi | Legal trên hàng đợi Letter chậm; A4 trên hàng đợi A4 nhanh | Sai: Legal 14,0 giây (nhanh); A4 trên hàng đợi A4 vẫn 63,1 giây |
| C. Driver v4 xử lý nội dung trang chậm (EndPage, từng ký tự) | Letter cũng chậm như A4 | Sai: Letter 0,27 giây/trang, `EndPage` như nhau (225–246 ms) |
| D. Bitmap hoá / Skia / độ phân giải | Nhiều `StretchDIBits`, ít `ExtTextOutW` | Sai: 8 `StretchDIBits` và 5.538 `ExtTextOutW` cho 5 trang |
| E. Mã của HST gây ra | LibreOffice gốc không có chuỗi lời gọi này | Sai: 26.2.6.3 có đúng 15 `CreateICW`, 5 `ResetDCW`, 60 `DocumentProperties` cho 5 trang |

Số đo cho A và B: A4 63,4 giây; Letter 12,3 giây; Legal 14,0 giây; A4 ngang 65,3 giây; hàng đợi đặt mặc định A4:
A4 63,1 giây, Letter 14,2 giây. Bản ghi vết Letter: trong cả lệnh in 30 trang có 0 `CreateICW`, 0
`DocumentProperties`, 1 `ResetDCW`.

### 2.3 Can thiệp: mô phỏng bản sửa trên bản đã cài (thời gian trong lệnh in, có ghi vết)

| Tài liệu | Hàng đợi | Hiện trạng | Mô phỏng bản sửa | `CreateIC` / `ResetDC` |
|---|---|---|---|---|
| Writer 30 trang A4 | Print To PDF | 76,0 giây | 9,6 giây | 90 / 30 → 1 / 1 |
| Writer 30 trang A4 ngang | Print To PDF | 76,7 giây | 9,3 giây | 90 / 30 → 1 / 1 |
| Sheets 20 trang | Print To PDF | 50,8 giây | 6,1 giây | 60 / 20 → 1 / 1 |
| Slides 20 trang | Print To PDF | 36,1 giây | 3,0 giây | 41 / 20 → 1 / 1 |
| PDF 30 trang A4 | Print To PDF | 66,1 giây (cả tiến trình) | 10,5 giây (17,7 cả tiến trình) | → 1 / 1 |
| Writer A4 | Brother v3 | 2,19 giây/trang | 0,09 giây/trang | → 1 / 1 |
| Writer A4 | Brother class v4 | 2,41 giây/trang | 0,32 giây/trang | → 1 / 1 |

Số trang và kích thước tệp in ra không đổi ở mọi dòng.

### 2.4 So với ứng dụng GDI thường (cùng hàng đợi Print To PDF)

- Chương trình GDI thuần (ctypes, 45 dòng chữ mỗi trang): 22 ms/trang (30 trang trong 0,96 giây).
- Cùng chương trình, thêm trước mỗi trang **một** vòng `DocumentProperties` + `CreateIC` + `ResetDC` với DEVMODE
  không đổi: 237 ms/trang (`ResetDCW` 133 ms, `CreateICW` 65 ms). LibreOffice làm 3 vòng, nhiều lời gọi hơn, cộng
  dựng lại danh sách phông.
- Trang là một bitmap A4 200 dpi (kiểu trình xem PDF): 63 ms/trang.
- Word 16.0 in cùng tệp writer-30p.docx: gửi xong sau 3,6–4,0 giây, tệp ra đủ sau 8,4–9,2 giây.

Sau bản sửa, HST còn khoảng 0,3 giây/trang trên driver v4, chủ yếu là `EndPage` (225–250 ms: driver chuyển trang
có khoảng 1.100 lệnh chữ). Đó là lớp chậm thứ hai, nhỏ hơn nhiều, chưa cần xử lý ở 1.0.x.

## 3. "In từ PDF ra máy in cũng chậm"

- In PDF bằng HST Office dính cùng nguyên nhân. Đường in không giao diện (`--pt` với tệp .pdf) đi qua nhập PDF vào
  Draw (chữ vẫn là lệnh chữ): 30 trang A4 mất 66,1 giây, cùng tệp khổ Letter 15,1 giây, mô phỏng bản sửa 17,7 giây.
- Trình xem **HST PDF** (đường mở PDF mặc định trong giao diện) in mỗi trang thành một bitmap 200 dpi
  (`PdfPrinterController::printPage`, `patches/libreoffice/hst-pdf-viewer.patch`) nhưng vẫn qua cùng
  `PrinterController`, nên cũng thương lượng lại 3 lần mỗi trang A4. **Chưa đo trực tiếp**: đường này cần hộp thoại
  in, mà máy in mặc định của HST3 là máy Brother thật. Suy ra từ mã nguồn và từ phép đo bitmap 63 ms/trang: chờ đợi
  chủ yếu vẫn là phần thương lượng. Cần đo lại trên bản build có sửa.
- Nếu người dùng in PDF bằng Edge hay Acrobat mà cũng chậm thì là chuyện của driver, mạng hoặc máy in, không liên
  quan lỗi này: cần hỏi (mục 5).

## 4. Đề xuất sửa cho 1.0.x

**Bản sửa chính (khớp nguyên nhân):** trong `Printer::SetPaperSizeUser`, so khổ đang đặt với khổ yêu cầu **bằng
điểm ảnh máy in** và theo hướng giấy của cấu hình hiện tại; hai phép kiểm tra phía sau (loại giấy, hướng giấy) giữ
nguyên. Sửa 1 tệp `vcl/source/gdi/print.cxx`, khoảng 12 dòng thêm, 3 dòng bỏ.

- Đã viết thành patch nối cuối series: `patches/libreoffice/hst-print-same-paper-no-job-setup-per-page.patch`, trên
  nhánh **cục bộ** `perf/print-speed-investigation` (commit 86a42b11, tách từ origin/main 8a23b05a, **chưa đẩy,
  chưa build**). Worktree đã gỡ. Công cụ đo nằm cùng commit ở `scripts/perf/print-speed/`.
- Phần trang ngang trong patch (so theo hướng giấy, cho phép khớp loại giấy đã xoay) mới chỉ được kiểm bằng mô
  phỏng, chưa bằng mã thật. Nếu phần này không đạt khi build, có thể tách ra: riêng phần so bằng điểm ảnh đã đủ cho
  A4 dọc.
- Không cần sửa `WinSalPrinter::StartPage`: khi cờ `mbNewJobSetup` không còn bị bật oan, `ResetDCW` chỉ chạy ở
  trang đầu (bản ghi vết Letter và mô phỏng đều cho 1 lần).

**Công sức:** khoảng 0,5–1 ngày công, chủ yếu là chờ build và kiểm tra. Mã thuộc phần LibreOffice (MPL), thay đổi
kiểu "móc" vài dòng, không có mã HST mới.

**Kiểm tra cần có trước khi gộp:**
1. Build Windows + Linux (mã dùng chung cho cả macOS và Linux).
2. Chạy lại `gdi-call-tracer.py` trên bản build: tài liệu A4 dọc, A4 ngang, Sheets, Slides, PDF (cả HST PDF qua
   giao diện) phải còn 1 `CreateICW` và 1 `ResetDCW` cho cả lệnh in; tệp in ra không đổi.
3. Tài liệu trộn khổ và hướng (A4 dọc + A4 ngang + A3 trong một tệp), khay giấy theo kiểu trang, in nhiều trang
   trên một tờ, in sách nhỏ, tuỳ chọn "chỉ dùng khổ giấy theo thiết lập máy in": mỗi trang phải ra đúng khổ và
   hướng như trước. Đây là chỗ rủi ro thật.
4. In ra máy thật 2–3 trang A4 trên một máy in mạng (cần chủ dự án cho phép).

**Rủi ro: thấp đến trung bình.** Hàm quyết định khổ giấy cho mọi nền tảng. Rủi ro là bỏ sót một lần đổi giấy thật
(tài liệu trộn khổ); hai phép kiểm tra loại giấy và hướng giấy sẵn có vẫn chạy nên khả năng thấp, nhưng phải thử
mục 3. Hai khổ lệch nhau dưới 1 điểm ảnh máy in (dưới 0,09 mm ở 300 dpi) sẽ được coi là một: không đáng kể.

**Việc nên làm thêm, không gấp:** báo lỗi kèm bản sửa lên LibreOffice gốc (liên quan báo lỗi 133685); lớp chậm
thứ hai (`EndPage` 0,25 giây/trang trên driver v4, 490 `CreateFontIndirectW` và 930 `GetFontData` mỗi trang) để
sau 1.0.x.

## 5. Câu hỏi cho người dùng (để trolyhds hỏi)

1. Tên máy in và tên driver đang dùng (Cài đặt → Máy in → Thuộc tính máy in → thẻ Nâng cao → Driver)?
2. Máy in nối kiểu gì: USB, mạng LAN (địa chỉ IP), Wi-Fi/WSD, hay chia sẻ qua máy khác?
3. Tài liệu chậm là loại gì (Writer, Sheets, Slides, PDF), bao nhiêu trang, khổ giấy và hướng giấy?
4. Chậm ở đoạn nào: từ lúc bấm In tới lúc tờ đầu ra, hay giữa các tờ? In 1 trang có chậm không, hay chỉ chậm khi
   in nhiều trang một lần?
5. "In từ PDF cũng chậm" là mở PDF bằng HST Office (HST PDF) hay bằng Edge / Acrobat / phần mềm khác? Nếu bằng
   phần mềm khác cũng chậm thì cùng tệp đó in từ Word có nhanh không?
6. Cùng tài liệu in từ Word hoặc WPS trên cùng máy in mất bao lâu?
7. Bản HST Office đang dùng (1.0.4 hay 1.0.5), Windows 10 hay 11?

Nếu câu 4 trả lời "chậm đều theo số trang, khoảng 2 giây mỗi trang" thì trùng lỗi này. Nếu chỉ tờ đầu chậm rồi
nhanh thì còn nguyên nhân khác (máy in khởi động, hàng đợi đặt "in sau khi nhận hết trang").

## 6. Việc đã làm trên máy thử và trạng thái hiện tại (HST3)

- Không cài công cụ nào. Công cụ ghi vết chạy bằng `python.exe` có sẵn của HST Office. Không dùng WPR/xperf.
- Tạo rồi **đã gỡ** 3 hàng đợi cổng tệp và 3 cổng: "HST Slow PDF" (Microsoft Print To PDF), "HST Slow Bro3"
  (Brother DCP-B7640DW, v3), "HST Slow Bro4" (Brother Laser Type1 Class Driver, v4). Không cài driver mới. Không
  có trang nào gửi tới máy in thật.
- Máy in mặc định của kiemtra bị đổi 2 lần ngoài ý muốn (Windows tự đổi khi thêm hàng đợi; Word tự đổi khi in) và
  đã trả về đúng giá trị ban đầu `Brother DCP-B7640DW Printer,winspool,Ne01:` (kiểm lại sau khi gỡ).
- Khổ mặc định của hàng đợi thử có đổi sang A4 cho một phép đo, đã trả về Letter trước khi gỡ.
- Word chạy ẩn qua COM trong phiên console (không gửi phím, chuột). Word không tự thoát sau `Quit`, lệnh đóng
  thường bị từ chối nên tôi buộc dừng đúng tiến trình mình tạo (PID 8564, tệp mở chỉ đọc, đã đóng).
- Mọi lần chạy soffice đều không giao diện, tự thoát mã 0. Không có ảnh chụp màn hình. Khoá console
  `C:\hst-test\console-lock.txt` giữ theo lượt dưới 20 phút, đã nhả (FREE).
- Còn lại trên HST3: `D:\hst-test\print-slow\{docs,tools,traces,runs.csv,gdi-probe.log,word-fable.log}` (vài MB).
- Lưu ý bảo mật: lệnh khảo sát tiến trình của tôi liệt kê dòng lệnh, và UltraViewer trên HST4 để mật khẩu phiên
  ngay trong dòng lệnh. Giá trị đó chỉ hiện trong phiên làm việc của tôi, không ghi vào tệp nào.
- HST4 không dùng: lúc khảo sát có Word tự động hoá của tác tử khác đang chạy, và phép đo cần thêm hàng đợi trên
  máy của chủ dự án. Bản 1.0.5 chính thức vì vậy chưa được đo; mã vùng này không có patch HST nào chạm tới.

## 7. Giới hạn của kết quả

- Bản sửa thật chưa build. Số "sau" là mô phỏng trên bản đã cài, chỉ đúng cho tài liệu một khổ giấy.
- Đo bằng in không giao diện. Số khớp với đường giao diện trong báo cáo 20/11 (30 trang: 61 giây), nhưng đường
  giao diện và HST PDF chưa được đo lại lần này.
- Ghi vết làm chậm: số "có ghi vết" cao hơn thực khoảng 30 %. Các tỉ lệ và số lần gọi không bị ảnh hưởng. Bản ghi
  vết có `EnumFontFamiliesExW` bị phóng đại nhiều (lời gọi lồng nhau), nên con số 360 ms lấy từ khoảng trống trong
  bản ghi vết không bật hàm đó.
- LibreOffice 26.2.6.3 chịu phạt A4 nhẹ hơn (30 trang: 26,6 giây so với Letter 10,8 giây) dù cùng số lời gọi.
  Chưa tìm vì sao 26.8.3 dựng lại danh sách phông đắt hơn; không ảnh hưởng bản sửa.

## Phụ lục: lệnh đo và dữ liệu thô

- Công cụ: `/data/hst-agents/print-slow-core/tools/` (`gdi_call_tracer.py`, `gdi_print_pattern_probe.py`,
  `summarize_trace.py`, `seq.sh`, `lock.sh`); kịch bản PowerShell: `/data/hst-agents/print-slow-core/ps/`.
  Bản sao trong nhánh: `scripts/perf/print-speed/`.
- Dữ liệu: `/data/hst-agents/print-slow-core/evidence/` (`runs.csv` 47 lần chạy, `traces/*.csv`, `out/` tệp in ra,
  `round*.txt`, `gdi-probe.log`, `word-fable.log`). Tài liệu thử: `/data/hst-agents/print-slow-core/docs/`.
- Một lần in: `soffice.bin --headless --norestore --nologo -env:UserInstallation=<hồ sơ riêng> --pt "HST Slow PDF"
  <tệp>`.
- Ghi vết: `python.exe gdi_call_tracer.py --out t.csv --set coarse -- <lệnh in>`; đếm lệnh vẽ: `--set fine`;
  mô phỏng bản sửa: thêm `--skip-export "<program>\mergedlo.dll!?SetPaperSizeUser@Printer@@QEAA_NAEBVSize@@@Z:1"`.
- Tóm tắt: `python3 summarize_trace.py <t.csv> -t`.
- GDI thuần: `python.exe gdi_print_pattern_probe.py --printer "HST Slow PDF" --pages 30 --variant plain|all
  [--bitmap-dpi 200]`.
- Báo cáo trước: `/home/office/plans/261117-2258-hst-office-1-0-3/reports/print-speed.md`. Thư mục
  `/data/hst-agents/print-speed-103/` nêu trong đề bài không còn; công cụ cũ lấy lại từ
  `D:\hst-test\printspeed\tools` trên HST3 (bản sao: `/data/hst-agents/print-slow-core/prev/`).

## Câu hỏi còn mở

- Chủ dự án có cho build thử nhánh `perf/print-speed-investigation` không? Slot build Windows hiện là HST5, mà đề
  bài cấm dùng HST5, nên tôi chưa gửi build.
- Người dùng báo chậm với máy in và driver nào (mục 5)?
- HST PDF qua giao diện: đo trên máy nào, khi máy in mặc định của HST3 là máy thật?

Status: DONE_WITH_CONCERNS
Summary: In chậm do `Printer::SetPaperSizeUser` so khổ A4 lệch vì làm tròn điểm ảnh, khiến mỗi trang thương lượng lại cấu hình với driver 3 lần và `ResetDC`; mô phỏng bản sửa đưa 30 trang A4 từ 76 xuống 9,6 giây trong lệnh in, tệp ra không đổi.
Concerns/Blockers: bản sửa thật chưa build (slot Windows là HST5, bị cấm dùng); HST PDF qua giao diện và bản 1.0.5 trên HST4 chưa đo; tài liệu trộn khổ giấy chưa thử.

## Bản sửa và kết quả thử (bổ sung 05/12/2026 20:45)

Bản sửa đã build và thử trên HST3. Chi tiết ở `plans/reports/fullstack-261205-1930-print-slow-fix.md`. Tóm tắt:

- Writer 30 trang A4 in ra Print to PDF: từ 67,4 xuống 18–20 giây. Trong lệnh in còn 1 lần `CreateIC` và 1 lần `ResetDC`.
- Tài liệu trộn khổ và hướng giấy ra đúng khổ từng trang, và chỉ cấu hình lại máy in ở 7 chỗ đổi khổ thật.
- Tệp in ra giống trước, chỉ khác dấu thời gian.
- Khổ trang trong tài liệu không bị lệch (đo bằng UNO).
- Commit `c064eae5` trên nhánh `perf/print-speed-investigation`, đã đẩy lên origin. MSI thử có SHA-256 `f40829a9…422e`.
