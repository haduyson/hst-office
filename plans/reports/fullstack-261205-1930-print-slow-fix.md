# Sửa lỗi in chậm trên Windows: bản sửa và kết quả thử (Opus 5.5, 05/12/2026)

Cập nhật 05/12/2026 20:45 (Asia/Saigon). Đầu vào: báo cáo điều tra `fable-261205-1800-print-slow-core.md`.

## Kết quả trước

- **Đã sửa và đã thử trên HST3 với bản MSI build thật.** Writer 30 trang A4 in ra Microsoft Print to PDF: từ
  **67,4 giây xuống 18,2–20,4 giây** (cả tiến trình, tính tới khi tệp in ra ghi xong). Trong lệnh in: `CreateIC` 90 → 1,
  `ResetDC` 30 → 1, `DocumentProperties` 360 → 4, `DeviceCapabilities` 452 → 7.
- **Tệp in ra không đổi**: 21 cặp tệp trước/sau cùng kích thước, cùng số trang, cùng khổ giấy từng trang; chỉ lệch
  7–26 byte (dấu thời gian, tên job). Riêng một tệp Sheets lệch nhiều byte hơn do driver nhúng lại phông, nhưng ảnh trang
  ở 120 dpi trùng khớp từng trang.
- **Tài liệu trộn khổ và hướng** (A4 dọc, A4 ngang, Letter, A3, Legal) ra đúng khổ từng trang như trước. Máy in giờ
  chỉ được cấu hình lại ở **7 chỗ đổi khổ thật** (trước đó là 12 lần `ResetDC` và 32 lần `CreateIC`).
- **Phép đo khổ trang qua UNO** (theo yêu cầu bổ sung): khổ trang trong tài liệu **không lệch**. Trước và sau khi chọn máy
  in rồi in, khổ vẫn là 21001 × 29700 và số trang không đổi, ở cả bản cũ lẫn bản sửa, trên cả hai hàng đợi. Con số
  21002 × 29701 chỉ xuất hiện trong phép so sánh giấy của máy in, không lọt vào phần dàn trang.
- MSI: `/data/hst-build-queue/out/q261205-192144-f89d/HSTOffice_1.0.5_Win_x86-64_en-US_vi.msi`, SHA-256
  `f40829a9c80c8b60819b8b0206085b3c1fd7fac1c18762c6fdb0d68632fb422e`. Đây là bản thử: VERSION vẫn là 1.0.5, không phát hành.
- Commit `c064eae5` trên nhánh `perf/print-speed-investigation`, đã đẩy lên origin. Nhánh chưa gộp vào main.
- Status: **DONE_WITH_CONCERNS**. Chưa chạy được CppUnit trên Linux vì máy vm103 không truy cập được; chưa thử đường in
  của HST PDF qua giao diện; chưa thử in nhiều trang trên một tờ qua hộp thoại in (chỉ thử kiểu in sách nhỏ của Writer).

## Bản sửa

Bản sửa là patch `patches/libreoffice/hst-print-same-paper-no-job-setup-per-page.patch`, nằm cuối series. Patch giữ tên
cũ nhưng thay toàn bộ nội dung, sửa trên nền 26.8.3.1:

- `Printer::SetPaperSizeUser` (`vcl/source/gdi/print.cxx`) là nơi duy nhất quyết định trang mới có cần đổi giấy hay không.
  Writer, Sheets, Slides, Draw và in PDF qua Draw đều đi qua `PrinterController`, và lớp này gọi hàm ấy 3 lần cho mỗi
  trang. Hàm đã được sửa như sau:
  - Khổ trang yêu cầu được đổi thẳng sang 1/100 mm, không còn đi vòng qua điểm ảnh máy in.
  - Khổ đó được gán vào khổ giấy chuẩn của Word nếu lệch dưới 1,25 pt.
  - Sau đó so với giấy của cấu hình in hiện tại, theo đúng hướng giấy của cấu hình. Trùng khi là cùng một khổ Word,
    hoặc với khổ tự do thì lệch không quá 0,1 mm (đơn vị của DEVMODE).
  - Phép kiểm hướng giấy mà thiết bị báo về được giữ nguyên.
  - Bỏ phép so tên loại giấy (#i122984#). Lý do: khi số đo đã trùng thì driver trả về đúng tờ giấy ấy, còn tên loại
    giấy có thể vênh cho cùng một tờ (Ledger là Tabloid xoay ngang; Envelope #14 của LibreOffice rộng 5,5 in, của
    Windows 5 in). Giữ phép so này chỉ khiến máy in bị cấu hình lại ở mọi trang.
  - Khi thật sự đổi giấy, kích thước gửi cho driver là kích thước chuẩn của Word. Ví dụ trang A4 của .docx là
    21001 × 29700 thì driver nhận 21000 × 29700.
- `vcl/inc/hst/printpaper.hxx` (mã mới của HST, chỉ gồm header) là bảng khổ giấy theo Word, lấy từ bảng `DMPAPER_*` của
  Windows (danh sách "Size" của Word cũng lấy từ đây), gồm 64 khổ. Một số khổ chính:
  - A3 297 × 420, A4 210 × 297, A5 148 × 210, A2, A6;
  - B4 (JIS) 257 × 364, B5 (JIS) 182 × 257, B6 (JIS); B4 (ISO) 250 × 353, B5 (ISO) 176 × 250, B6 (ISO);
  - Letter 215,9 × 279,4, Legal 215,9 × 355,6, Executive, Tabloid/Ledger/11×17, Statement, Folio, Quarto 215 × 275,
    10×14, 9×11, 10×11, 15×11, 12×11;
  - các khổ Extra/Plus, các khổ PRC 16K/32K;
  - phong bì #9–#14, DL, C3–C6, C65, Monarch, 6 3/4, Italy, Invite, PRC.

  Các khổ trùng kích thước chỉ ghi một lần: Note là Letter, Ledger là Tabloid, German Legal Fanfold là Folio.
- Không sửa bảng `PaperInfo` của i18nutil, nên khổ trang lưu trong tài liệu cũ không đổi. Bảng Word chỉ dùng để quyết
  định có đổi giấy hay không và để giao khổ giấy cho driver. Khác biệt với i18nutil (ghi trong đầu patch):
  - Quarto: Word 215 × 275 mm, i18nutil 610 × 780 pt. Hai số nằm trong dung sai nên được coi là một khổ.
  - Envelope #14: Word rộng 5 in, i18nutil 5,5 in.
  - German Std Fanfold: Word 8,5 × 12 in, i18nutil 8,5 × 13.
  - Một số khổ Windows có mà i18nutil không có.

  Không có khác biệt nào làm thay đổi tài liệu cũ, nên không cần chủ dự án quyết định.
- Kiểm thử:
  - `CppunitTest_vcl_hst_print_paper`: 7 phép thử cho bảng khổ giấy, vòng đổi qua điểm ảnh ở 300 và 600 dpi, đơn vị
    twip, giấy ngang, tài liệu trộn khổ và khổ tự do.
  - `tests/unit/test_print_same_paper_patch.py`: 6 phép thử, tính lại bảng khổ giấy bằng Python và kiểm hunk của
    `print.cxx`.
  - Công cụ ghi vết `scripts/perf/print-speed/gdi-call-tracer.py` được tách thành 3 tệp để dưới giới hạn 199 dòng; đã
    chạy được trên HST3.
- Không cần sửa `WinSalPrinter::StartPage`: khi cờ `mbNewJobSetup` không còn bị bật oan, `ResetDC` chỉ chạy ở những
  trang đổi khổ thật.

## Kết quả thử trên HST3

Cách đo:
- "Trước" là HST Office 1.0.5 (1.0.5.100) đang cài trên HST3. "Sau" là bản MSI trên, giải nén kiểu admin
  (`msiexec /a`) vào một thư mục riêng, không cài đè.
- Hai hàng đợi tạm in ra cổng tệp, không gửi trang nào tới máy in thật: "HST Fix PDF" (Microsoft Print To PDF) và
  "HST Fix Bro3" (driver Brother DCP-B7640DW).
- Số đo là giây cả tiến trình tính tới khi tệp in ra ghi xong (gồm khoảng 4–5 giây khởi động). In không giao diện
  bằng `--pt`, riêng các dòng ghi "UNO" in qua `XPrintable.print`.

| Tài liệu | Hàng đợi | Trước | Sau | Tệp in ra |
|---|---|---|---|---|
| Writer 30 trang A4 (.docx) | PDF | 68,7 / 67,3 / 67,4 | 20,4 / 18,2 | giống, 30 trang A4 |
| Writer 30 trang A4 (.docx) | Brother | 54,1 / 53,8 | 19,5 (soffice xong ở 8,0) | giống |
| PDF 30 trang A4 (qua Draw) | PDF | 69,4 | 20,3 | giống |
| Writer trộn khổ, 14 trang (.fodt) | PDF | 28,2 | 14,6 | giống: 3 A4 dọc, 2 A4 ngang, 2 Letter, 2 A3, 2 Legal, 1 A4 ngang, 2 A4 dọc |
| Writer trộn khổ (.docx) | PDF | 28,4 | 14,5 | giống, đúng khổ từng trang |
| Writer trộn khổ (.fodt) | Brother | 22,6 / 23,0 | 11,8 | giống |
| Sheets 5 trang tính khác khổ, in mọi trang tính (UNO) | PDF | 19,9 | 12,4 | 10 trang đúng khổ; ảnh trang trùng |
| Sheets trộn khổ (.xlsx, UNO) | Brother | 18,4 | 10,4 | giống |
| Sheets 20 trang | PDF | 45,8 | 12,5 | giống |
| Slides 20 trang | PDF | 32,7 | 9,7 | giống |
| PDF trộn khổ (qua Draw) | PDF | 33,1 | 11,2 | giống (xem rủi ro 3) |
| Writer trộn khổ, 2 bản sao (UNO) | PDF | 50,0 | 22,7 | giống, 28 trang |
| Writer trộn khổ, 2 bản sao (UNO) | Brother | 27,1 | 14,7 | giống |
| Writer 30 trang, in sách nhỏ, 2 trang/tờ (UNO) | PDF | 34,7 | 15,8 | giống, 16 tờ ngang |
| Writer trộn khổ, in hai mặt (UNO, `DuplexMode`) | Brother | 23,0 | 12,2 | giống, PCL `&l1S` (hai mặt) |

Ghi vết lời gọi Windows trong lệnh in (Print to PDF):

| Tài liệu | `CreateIC` | `ResetDC` | `DocumentProperties` | `DeviceCapabilities` |
|---|---|---|---|---|
| Writer 30 trang A4, trước → sau | 90 → 1 | 30 → 1 | 360 → 4 | 452 → 7 |
| Writer trộn khổ 14 trang, trước → sau | 32 → 7 | 12 → 7 | 128 → 28 | 171 → 39 |

Với tài liệu trộn khổ, 7 lần `ResetDC` ứng đúng 7 đoạn khổ giấy. DEVMODE của từng lần đúng giấy và hướng:
A4 dọc, A4 ngang, Letter, A3, Legal, A4 ngang, A4 dọc.

Sau bản sửa vẫn còn khoảng 0,23 giây mỗi trang ở `EndPage`: driver v4 xử lý nội dung trang. Đây là lớp chậm thứ hai
đã nêu trong báo cáo điều tra, ngoài phạm vi lần sửa này.

### Khổ trang trong tài liệu có bị lệch không (đo bằng UNO, theo yêu cầu bổ sung)

Cách đo: mở tài liệu ẩn, đọc `PageStyle.Width/Height` (1/100 mm) và số trang ba lần: lúc mới mở, sau `setPrinter`
(chọn hàng đợi) và sau khi in xong.

| Bản | Tài liệu | Hàng đợi | Mới mở | Sau khi chọn máy in | Sau khi in |
|---|---|---|---|---|---|
| 1.0.5 đang cài | writer-30p.docx | PDF, Brother | 30 trang, 21001 × 29700 | như cũ | như cũ |
| 1.0.5 đang cài | writer-mixed.fodt | PDF | 14 trang; A4 dọc 21001 × 29700, A4 ngang 29700 × 21001, Letter 21590 × 27940, A3 29700 × 42000, Legal 21590 × 35560 | như cũ | như cũ |
| Bản sửa | hai tài liệu trên | PDF, Brother | giống hệt bản 1.0.5 | như cũ | như cũ |

Kết luận: **không lệch**. Khổ 21002 × 29701 không xuất hiện trong khổ trang của tài liệu, và số trang không đổi. Giá trị
lệch do đổi qua điểm ảnh chỉ nằm trong phép so sánh giấy của máy in (nguồn gốc của lỗi chậm). Còn 21001 thay cho 21000
là do khổ trang được lưu bằng twip (11906 twip), có sẵn từ trước, không do in gây ra.

Giới hạn: không thể mở hộp thoại in khi chạy không giao diện. Phép đo vì vậy dùng `setPrinter` cộng với lệnh in thật,
vốn đi đúng qua `PrinterController` như khi bấm In.

### Trạng thái HST3 sau khi thử

- Đã gỡ hai hàng đợi tạm và các cổng tệp, xóa bản giải nén, MSI, hồ sơ người dùng tạm và thư mục
  `D:\hst-test\print-slow-opus`. Không còn job in nào trong hàng đợi, không còn tiến trình soffice hay python.
- Máy in mặc định vẫn là `Brother DCP-B7640DW Printer,winspool,Ne01:`, đã kiểm lại sau khi gỡ.
- Khóa console đã giữ từ 19:25 đến 20:38 và đã nhả.
- Không dùng HST1 và HST4. HST5 chỉ dùng để build. Không liệt kê dòng lệnh của tiến trình nào.
- Build: hst4 đang bị giữ lại (lỗi mt.exe), hst1 bị cấm dùng, hst3 là máy thử nên không build ở đó. Bộ điều phối giao
  job cho `hst5:D:\hst-build`; lúc đó hàng đợi build trống và console của HST5 rảnh. Đã build 1 bản Windows, mất
  52 phút.

## Rủi ro còn lại

1. Chưa chạy được CppUnit trên Linux: vm103 báo "No route to host", job `q261205-192151-93c2` (Library_merged +
   `CppunitTest_vcl_hst_print_paper`) vẫn đang chờ trong hàng đợi. Đã có hai bằng chứng thay thế:
   - Bản build Windows đã biên dịch `print.cxx` mới.
   - Tệp test CppUnit đã chạy độc lập với cppunit của hệ thống và header thay thế: 7/7 đạt.

   macOS chưa build. Mã sửa dùng chung cho mọi nền tảng.
2. Chưa thử in nhiều trang trên một tờ qua hộp thoại in, vì API in không nhận `NUpRows/NUpColumns`. Đường mã đó gọi
   cùng hàm `SetPaperSizeUser` với khổ tờ in. Đã thử thay bằng kiểu in sách nhỏ của Writer (2 trang/tờ): kết quả đúng.
3. Có hai hiện tượng có sẵn từ trước, trước và sau bản sửa giống hệt nhau nên không do bản sửa gây ra:
   - PDF trộn khổ in qua Draw cho mọi trang ra A4 dọc, vì Draw nhập PDF với một khổ trang chung.
   - Driver Brother DCP-B7640DW in trang A3 và Legal trên giấy dự phòng của nó (mã PCL Letter).
4. Đường in của HST PDF qua giao diện (hộp thoại in, ảnh bitmap từng trang) chưa đo trực tiếp. Đường này đi qua cùng
   `PrinterController`, nên được hưởng cùng bản sửa.
5. Khổ tự do trong tài liệu nằm ngoài bảng Word và khác khổ trong driver quá 0,1 mm vẫn sẽ khiến máy in được cấu hình
   lại ở mỗi trang. Ví dụ: Envelope #14 theo kích thước của LibreOffice in trên driver Windows. Trường hợp này rất hiếm.
6. Bỏ phép so tên loại giấy (#i122984#) là thay đổi hành vi so với bản gốc. Các phép thử trộn khổ, nhiều bản sao, hai
   mặt và in sách nhỏ đều cho tệp in ra giống trước.

## Dữ liệu và công cụ

- Kết quả: `/data/hst-agents/print-slow-opus/results/`:
  - `runs.csv`, `seq.log`: mọi lần chạy;
  - `compare.txt`: so tệp in ra;
  - `msi.sha256`.
- Tệp in ra: `keep-pull/keep/`. Bản ghi vết: `traces-pull/traces/`.
- Công cụ: `/data/hst-agents/print-slow-opus/tools/`:
  - `uno_print_probe.py`: đo khổ trang, in nhiều bản sao, sách nhỏ, mọi trang tính, hai mặt;
  - `compare_outputs.py`: so tệp in ra;
  - `make_mixed_docs.py`: tạo tài liệu trộn khổ;
  - `seq.sh`.
- Kịch bản PowerShell: `ps/`. Tài liệu thử: `docs/`.
- Cây kiểm tra patch: `/data/hst-agents/print-slow-opus/tree/`. Cây này gồm các tệp series chạm tới, lấy từ tarball
  26.8.3.1. Áp cả 630 patch với `--fuzz=0` đều sạch, và `apply-patches.sh --check` báo đủ 630 patch "already applied".
- Kiểm thử Python đã chạy và đạt:
  - `test_print_same_paper_patch`: 6 phép thử;
  - nhóm in (`test_backstage_print*`, `test_print_printer_status`, `test_sheets_print_scaling_patch`): 48 phép thử;
  - `test_patch_series_complete`, `test_apply_patches_check`, `test_build_queue_patch_lint`: 13 phép thử;
  - `check-authored-lines.py`: không lỗi.

## Câu hỏi còn mở

- Có gộp nhánh `perf/print-speed-investigation` vào bản 1.0.x kế tiếp không? Tôi chưa gộp main, chưa đổi VERSION.
- Có cần gửi bản sửa lên LibreOffice gốc không (liên quan báo lỗi 133685)?
- Khi vm103 hoạt động lại, ai theo dõi kết quả CppUnit Linux của job `q261205-192151-93c2`?

Status: DONE_WITH_CONCERNS
