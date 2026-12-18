# Kiểm MSI Windows phát hành 1.0.6 (run 47554638176, main @75d08e61)

Status: **DONE_WITH_CONCERNS**. Ngày 06/12/2026, 04:59–05:35 (Asia/Saigon).

Mục 1, 2 và 4 ĐẠT, không có lỗi HỎNG nào. Mục 3 CHƯA KIỂM: bản 1.0.5 không chạy `windows-smoke.yml`, nên theo điều kiện của nhiệm vụ tôi không dispatch. Vì vậy đường cài đè từ 1.0.5/1.0.1 trên máy thật chưa được thử trong lượt này, chỉ mới kiểm qua bảng MSI.

- Run `47554638176` "Desktop Windows trial": success, headSha `75d08e61942365c8ef9dff00fa1bf390525478e0`. Đây là build đầy đủ trên runner sạch (build 10758 s).
- MSI tải về `/data/hst-release/1.0.6/check-windows/msi/HSTOffice_1.0.6_Win_x86-64_en-US_vi.msi`, 256 622 592 byte, SHA-256 `45b19039382dedb860556e6bc53606280942d0e8ad557a10ce3983b9a92aa6f5`. `sha256sum -c SHA256SUMS` của artifact: OK.
- Bản đối chứng là MSI 1.0.5 phát hành `/data/hst-release/1.0.5/rel/`, SHA-256 `3576b3d1…4d41`, khớp SHA256SUMS của release.
- Bằng chứng nằm trong `plans/reports/assets/106-windows-release/`.

## Bảng kết quả

| # | Mục | Kết quả | Bằng chứng |
|---|---|---|---|
| 1a | `check-msi-upgrade.py --msi` | **ĐẠT** | 4 dòng Upgrade, 0 lỗi; UpgradeCode `{A1751BCB-…ECFBC}` |
| 1b | `check-msi-no-cli.py --msi` | **ĐẠT** | 0 lỗi (không `cli_*`, không MsiAssembly) |
| 1c | `check-msi-pdf-preview.py --msi` | **ĐẠT** | 0 lỗi |
| 1d | ProductVersion | **ĐẠT** | `1.0.6.10000`, ProductName "HST Office 1.0.6", ProductCode mới `{ADB39431-…D4D3}` |
| 1e | Phiên bản tệp khóa không giảm so với 1.0.5 | **ĐẠT** | `msi-keyfile-versions-105-vs-106.txt` |
| 2 | 33 mẫu BHXH khớp `templates/bhxh` @75d08e61 | **ĐẠT** | `check-bhxh-templates.sh`: "khớp 33/33, lỗi 0"; ảnh quản trị trên HST3 cũng 33/33 (`bhxh-hst3-admin-image-sha256.txt`) |
| 3 | Windows smoke (cài sạch, nâng cấp từ 1.0.5/1.0.1) | **CHƯA KIỂM** | 1.0.5 không chạy smoke nên không dispatch, xem chi tiết dưới |
| 4a | `msiexec /a`, mở 4 ứng dụng | **ĐẠT** | rc=0, 24 s; Writer, Sheets, Slides, Draw mở được (`b-*-reopen.png`) |
| 4b | About / `--version` = 1.0.6 | **ĐẠT** | About ghi "Phiên bản: 1.0.6 (X86_64)" (`a-about.png`); `soffice.com --version` in ra "HST Office 1.0.6" |
| 4c | Lưu/mở lại docx/xlsx/pptx (và odg), xuất PDF | **ĐẠT** | `b-*.pdf`, xem chi tiết |
| 4d | In Writer 30 trang A4 vào Microsoft Print to PDF | **ĐẠT**: 16,2 s và 15,7 s | `p-writer-30p-run1.pdf`, `p-writer-30p-run2.pdf` |
| 4e | Hộp "Đầu/Chân trang" (Sheets) | **ĐẠT** | `a-header-only.png`, `a-footer-only.png`, `a-cancel-after-edit.png`, `hf-doc*.pdf` |
| 4f | B01-TS 42 trang | **ĐẠT** | `c-b01-all.pdf`: 42 trang A4, Producer "HST Office 1.0.6 (X86_64)" |

## Chi tiết

### Mục 1: bảng MSI

- Đã chạy các script ở đúng `75d08e61` (lấy bằng `git archive` ra scratchpad), không dùng bản ở HEAD. Ở HEAD, `check-msi-pdf-preview.py` đã khác.
- So tệp khóa của component theo tên component: cả hai MSI có 720 component dùng tệp làm khóa, trùng tên hoàn toàn.
  - Trong số tệp khóa có phiên bản, 171 tệp tăng, 71 tệp giữ nguyên, **0 tệp giảm**. 478 tệp khóa không có phiên bản ở cả hai bản.
  - Với các tệp không phải khóa (so theo File id), không tệp nào giảm phiên bản.
  - Ví dụ: `soffice.bin`, `swlo.dll`, `hstpdfpreview.dll` lên từ 1.0.5.10000 thành 1.0.6.10000.
- Theo `docs/BUILD_MATRIX.md`, vì không có phiên bản nào giảm nên không cần đổi `COMPONENTGUIDSEED`.

### Mục 2: mẫu BHXH

Tôi giải nén MSI bằng `msiextract` vào thư mục mới, chạy `check-bhxh-templates.sh /home/office 75d08e61 <dir>`, rồi xóa thư mục giải nén (718 MB). `bhxh-b01-ts.ots` có SHA-256 `78738a10052f35e5…`.

### Mục 3: Windows smoke

- `windows-smoke.yml` không có run nào sau 12/11/2026. Các run cuối, ngày 12/11, đều failure hoặc cancelled.
- Từ 03/12 đến 06/12 không có run smoke nào. Runbook 1.0.5 chỉ ghi smoke là việc tùy chọn sau phát hành (B8: "Có thể chạy thêm"). Phần smoke của 1.0.5 được làm tay trên HST5/HST3 (cài đè 1.0.4).
- Vì vậy tôi không dispatch. Workflow cũng chưa có kịch bản `upgrade-from-1.0.5`, mới chỉ có `upgrade-from-1.0.1` và các kịch bản beta.

### Mục 4: HST3

Môi trường:
- Giải nén quản trị vào `D:\hst-test\t106r-hst3\inst`, dùng hồ sơ riêng `prof` (ooSetupSystemLocale vi-VN).
- Không đụng tới HST Office 1.0.5 đang cài trên máy.

Lưu, mở lại và xuất PDF:
- Mỗi ứng dụng tạo tài liệu mới có chữ "T106R Kiểm tra phát hành 1.0.6: Hà Nội, Đà Nẵng, Thành phố Hồ Chí Minh", lưu bằng `storeAsURL` (OOXML; Draw lưu .odg), xuất PDF, đóng, rồi mở lại.
- Cả 4 ứng dụng đều đọc lại đủ chữ, và tài liệu không bị đánh dấu đã sửa sau khi lưu.
- Với Sheets, ô B3 vẫn là `=B2*2` với kết quả 2469.
- `pdftotext` đọc đúng chữ có dấu trong cả 4 tệp PDF. Producer ghi "HST Office 1.0.6 (X86_64)". Writer, Sheets và Draw ra khổ A4, Slides ra 16:9.

In:
- In `writer-30p.docx` (bản dùng khi đo lỗi in chậm, SHA-256 `4034b753…`) qua UNO: `setPrinter(Name="Microsoft Print to PDF")`, rồi `print(FileName=…, Wait=True)`.
- Thời gian tính từ lúc gọi `print()` tới khi tệp kết thúc bằng `%%EOF`: **16,2 s và 15,7 s**. Kết quả là 30 trang A4 (595,32 × 841,92 pt), Producer "Microsoft: Print To PDF".
- Office đã chạy sẵn và tài liệu đã mở trước khi đo, nên số này không gồm thời gian khởi động. Các báo cáo trước đo cả tiến trình `--pt`: 1.0.5 mất khoảng 67 s, bản sửa mất 18,2–20,4 s (gồm 4–5 s khởi động). Vì vậy kết quả này phù hợp với bản sửa in chậm đã vào 1.0.6.

Hộp "Đầu/Chân trang": lặp lại kịch bản của lượt kiểm 00:50, kết quả trùng.

| Thao tác | Đầu trang bật | Chân trang bật | Tài liệu bị đánh dấu đã sửa |
|---|---|---|---|
| OK, không sửa gì | Không | Không | Không |
| Chỉ sửa đầu trang | Có | Không | Có |
| Chỉ sửa chân trang | Không | Có | Có |
| Sửa rồi bấm Hủy | Không | Không | Không |

PDF của bản chỉ sửa đầu trang chỉ có "T106R header-only". Bản chỉ sửa chân trang có "Trang 1T106R footer-only": chữ gõ vào được nối sau mẫu sẵn "Trang 1".

## Kiểm bổ sung (05:44–05:59): Tự sửa danh sách i) / i. trên máy thật, khi CI đỏ

Trên CI đang đỏ hai test `testHstAutoRomanListKeepsLowerCaseLabel` và `testHstOneLetterLabelReplacedWhileListsAreNotMade`. Tôi kiểm lại hành vi này trên bản phát hành, cài trên máy thật.

Kết luận:
- **Bản 1.0.6 phát hành: ĐẠT** cả (a), (b) và (c).
- **Bản 1.0.5 phát hành** ra danh sách chữ hoa I), II) và I., II. ở mục (a). Đây đúng là lỗi mà bản vá sửa, nên 1.0.6 đã sửa được lỗi này.
- Hành vi ở mục (b) và (c) giống hệt nhau giữa 1.0.5 và 1.0.6.

Cách làm:
- Giải nén quản trị cả hai MSI phát hành vào `D:\hst-test\t106r-hst3\{inst,rel}` (SHA-256 `45b19039…` và `3576b3d1…`). Mỗi lượt dùng một hồ sơ riêng mới; không cài đè.
- Bật hay tắt tạo danh sách bằng cách gieo `Writer/AutoFunction/Format/ByInput/ApplyNumbering/Enable` vào hồ sơ. Lúc chạy, `ByInput/Enable` (Tự sửa khi gõ) vẫn bật.
- Ngôn ngữ văn bản đặt bằng `Linguistic/General/DefaultLocale=en-US`. Tôi đã đọc lại: tài liệu mới có CharLocale en-US, thanh trạng thái hiện "Anh (Mỹ)".
- Gõ bằng SendInput vào Writer mới: chữ là phím Unicode, còn dấu cách và Enter là phím ảo thật. Không chèn chữ qua UNO; UNO chỉ dùng để đọc lại đoạn văn và `ListLabelString`.
- Ở mục (a)(b), các chuỗi được gõ theo đúng thứ tự của test CI.

| Kịch bản (English USA) | 1.0.6 phát hành | 1.0.5 phát hành | Kết quả 1.0.6 |
|---|---|---|---|
| (a) Bật danh sách: "i) abc"↵"def"↵ | i) abc, ii) def | **I) abc, II) def** | **ĐẠT** |
| (a) Bật danh sách: "i. abc"↵"def"↵ | i. abc, ii. def | **I. abc, II. def** | **ĐẠT** |
| (b) "so i do"↵ (đoạn đầu tài liệu) | "So I do" | "So I do" | **ĐẠT** |
| (b) "we saw i. it"↵ | "we saw I. It" | "we saw I. It" | **ĐẠT** (có "saw I.") |
| (c) Tắt danh sách: "i) abc"↵ | "I) abc", không có danh sách | "I) abc" | **ĐẠT** |
| (c) Tắt danh sách: "i. abc"↵ | "I. abc", không có danh sách | "I. abc" | **ĐẠT** |

Ghi nhận thêm:
- Trong lượt tắt danh sách, "so i do" được gõ sau đoạn "I. abc", nên ra "so I do": chữ "s" không viết hoa. Cả 1.0.5 và 1.0.6 đều vậy, nên không phải hồi quy. Lý do là đoạn trước không kết thúc bằng dấu câu.
- Với ngôn ngữ văn bản mặc định của hồ sơ vi (tài liệu là vi-VN), 1.0.6 ra như sau:
  - Bật danh sách: "So i do"; i), ii) và i., ii.; "we saw i. It".
  - Tắt danh sách: "i) abc", "i. abc", "so i do".
  - Bảng thay thế tiếng Việt không đổi "i" thành "I". 1.0.5 ra y hệt ở lượt bật danh sách.
  - Lượt vi của 1.0.5 chạy ngay sau một lần trộn tiến trình (xem bên dưới) và tôi không in đường dẫn cài, nên chỉ ghi nhận.
- Bằng chứng: `k-106-en-lists.png`, `k-106-en-nolists.png`, `k-106-vi-*.png`, `k-105-en-lists.png`, `k-105-en-nolists.png`, `k-105-vi-lists.png`.
- Sự cố trong lúc chạy: ở lượt 1.0.5 đầu tiên, office 1.0.6 (hồ sơ pVN) chưa được tắt, vẫn giữ cổng 2746, nên lệnh kiểm nối nhầm vào nó. Tôi bỏ toàn bộ kết quả tiếng Anh của lượt đó và chạy lại 1.0.5 với hồ sơ mới. Lần chạy lại có in `BRAND_BASE_DIR = …/t106r-hst3/rel`. Bảng trên dùng kết quả của lần chạy lại.

Câu hỏi còn mở: hai test CI đỏ, trong khi hành vi trên bản build Windows phát hành lại đúng như các test đó kỳ vọng. Có thể nguyên nhân nằm ở môi trường test CI (ngôn ngữ hay bảng thay thế của test, hoặc cách gõ trong `lcl_typeIntoEditWin`), không phải ở sản phẩm. Kết luận này chưa được kiểm trên Linux hay macOS.

## Dọn dẹp và quy tắc HST3

- Khóa console `tester-106r-hst3`:
  - Lấy lúc 05:18 khi trạng thái FREE. Lúc đó console idle 4920 s, không có soffice và không có tác vụ `hst-test-ui*`.
  - Nhả lúc 05:33; sau đó trạng thái FREE.
  - Lần kiểm bổ sung lấy lại khóa lúc 05:44 (idle 872 s) và nhả lúc 05:59. Đã dọn sạch `t106r*`, không còn soffice hay python nào của tôi.
- Script mang tiền tố `t106r-`. Trước khi đẩy lên tôi đã kiểm là chưa có tệp nào trùng tên.
  - Bản sao `interactive-task` dùng tệp phụ riêng (`t106r-run-hidden.vbs`, `t106r-idle-*`), nên không ghi đè tệp dùng chung.
  - Đã xóa hết. Không còn `C:\hst-test\ps\t106r*` và không còn `D:\hst-test\t106r-hst3`.
- Office dừng bằng `Desktop.terminate`. Sau đó không còn soffice.bin nào, và server lệnh đã tự thoát.
- Không in ra giấy.
  - Sau lần in đầu, Windows tự đổi máy in mặc định sang Microsoft Print to PDF.
  - Tôi đã đặt lại "Brother DCP-B7640DW Printer" bằng `SetDefaultPrinterW` trong phiên console, rồi đọc lại bằng `GetDefaultPrinterW` để xác nhận.
- Không dùng HST1, HST4, HST5. Không dump dòng lệnh tiến trình. Không đăng, không tạo release hay tag, không sửa mã, không build.
- Ảnh chỉ chụp cửa sổ soffice.bin do tôi khởi động, bằng PrintWindow.

## Câu hỏi còn mở

1. Smoke Windows chưa chạy cho cả 1.0.5 lẫn 1.0.6, và đường cài đè 1.0.5 → 1.0.6 trên máy thật chưa thử. Có cần dispatch `windows-smoke.yml -f run_id=47554638176` trước khi công khai không? Khoảng 1 giờ; workflow chưa có kịch bản `upgrade-from-1.0.5`, và các run gần nhất ngày 12/11 đều failure. Hay cài đè 1.0.5 trên HST3/HST5? Việc này sẽ đổi bản đang cài trên máy, cần chủ dự án duyệt.
2. Thời gian in đo trong office đã chạy sẵn. Có cần đo thêm cả tiến trình `--pt` để so trực tiếp với con số 67 s của 1.0.5 không?
