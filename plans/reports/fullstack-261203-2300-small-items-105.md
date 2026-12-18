# Ba việc nhỏ 1.0.5: Việt hoá hộp Lưu thành, #CALC!, hướng dẫn "Giữ tệp" trên Edge

Nhánh `feat/small-items-1.0.5`, tách từ `origin/rc/1.0.5-test` (ef13c6a6). Đã push lên origin, chưa merge,
không đổi VERSION, không deploy website. Kế hoạch: `plans/261202-1125-hst-office-1-0-5/plan.md` dòng 49–52.

| Commit | Nội dung |
|---|---|
| 921b584a | Bản đầu của việc 1 (hỏi trong `OnFileOk`); được thay ở 14c671b0 |
| 789634e9 | Website: hướng dẫn giữ tệp khi Edge chặn |
| 14c671b0 | Việc 1: hỏi trong `OnOverwrite`, Việt hoá được cả hộp báo tệp chỉ đọc |
| 35bd3fb3 | Việc 2: thêm các trường hợp `#CALC!` còn thiếu |
| 47dd2138 | Ghi chú phát hành nháp (HST Sheets) có thêm mục `#CALC!` |

## 1. Hộp "Confirm Save As" và hộp báo tệp chỉ đọc

**Nguyên nhân.** Hai hộp này không nằm trong catalog dịch của HST. Hộp Lưu thành của Windows (Common Item
Dialog) tự vẽ chúng theo ngôn ngữ của Windows. HST3 và HST5 dùng Windows en-US nên hai hộp hiện tiếng Anh. Vì vậy
sửa `refactor/hst-l10n-catalog` hay các tệp `.po` có sẵn không giải quyết được.

**Thử trên HST3 bằng chính hộp thoại của Windows.** Em viết một chương trình C# nhỏ, gọi `IFileSaveDialog` với
các cờ đặt tay:
- Bỏ `FOS_NOREADONLYRETURN`, kể cả khi thêm `FOS_NOVALIDATE`: Windows vẫn báo "This file is set to read-only"
  bằng tiếng Anh. Nghĩa là không tắt được hộp này bằng cờ.
- `IFileDialogEvents::OnOverwrite` được gọi **trước** cả câu hỏi ghi đè lẫn bước kiểm tra tệp chỉ đọc. Trả
  `FDEOR_REFUSE` thì Windows không hiện hộp nào. Trả `FDEOR_ACCEPT` thì Windows mới báo tệp chỉ đọc.

**Cách sửa.** Thêm bản vá `patches/libreoffice/hst-file-dialog-save-prompts-vi.patch`, đặt cuối `series`. Bản vá
cài `VistaFilePickerEventHandler::OnOverwrite` và giữ nguyên các cờ của hộp thoại:
- Hộp hỏi "Xác nhận Lưu thành" dùng câu có sẵn trong catalog của lõi (`STR_SVT_ALREADYEXISTOVERWRITE`): "Một tệp
  tin có tên "X" đã tồn tại. Bạn có muốn thay thế nó?". Hai nút là **Có / Không**, mặc định **Không** như Windows.
  `MessageBoxW` vẽ nút theo ngôn ngữ Windows, nên tên nút được đổi bằng một CBT hook chỉ chạy trên luồng của hộp
  thoại.
- Bấm **Có** mà tệp có thuộc tính chỉ đọc: hiện "Tệp tin này đang đặt ở chế độ chỉ đọc. Hãy thử lại với tên tệp
  tin khác.", tiêu đề lấy theo hộp thoại ("Lưu thành", "Xuất"…).
- Bấm **Không**, hoặc gặp tệp chỉ đọc: hộp Lưu thành vẫn mở (`FDEOR_REFUSE`), giống Windows. Bấm **Có** với tệp ghi
  được thì ghi đè (`FDEOR_ACCEPT`).
- Mục không có đường dẫn tệp thì để Windows tự xử lý (`FDEOR_DEFAULT`). Lưu với tên mới, hộp Mở và hộp chọn thư mục
  không đổi.
- Chuỗi mới nằm trong `include/fpicker/strings.hrc`, bản dịch trong `translations/source/vi/fpicker/messages.po`.
  Bản vá không đụng tệp `.ui` nên không cần chạy gla11y.

**Kiểm thử.**
- `tests/unit/test_file_dialog_save_prompts_patch.py` (4 test): đạt.
- Toàn bộ `tests/unit`: các lỗi còn lại đều có sẵn trên rc (`test_pdf_pages_images_patch` và
  `test_light_appearance_default` đòi bản vá của chúng phải đứng cuối `series`; thêm vài test phụ thuộc môi
  trường). Nhánh không thêm lỗi nào. Hai test "cuối series" sẽ phải sửa lại khi gộp.
- MSI q261203-201839-7259 (bản đầu, 789634e9) được bung bằng `msiexec /a` vào `D:\hst-test\small-items\inst` trên
  HST3. Em không cài đè lên bản 1.0.5.100 có sẵn trên máy. Chạy bằng profile riêng, script UI
  `saveas-test.ps1` cho kết quả:
  - Hộp hỏi đúng tiếng Việt: tiêu đề "Xác nhận Lưu thành", nội dung "Một tệp tin có tên "co-san.docx" đã tồn tại.
    Bạn có muốn thay thế nó?", nút Có / Không.
  - Bấm Không: hộp Lưu thành vẫn mở, tệp không đổi. Bấm Có: tệp được ghi đè, hộp đóng. Tên mới: lưu luôn, không
    hỏi.
  - Tệp chỉ đọc: bản đầu (hỏi trong `OnFileOk`) **vẫn** để lộ hộp tiếng Anh của Windows. Đó là lý do em làm lại ở
    14c671b0.
- Kiểm lại 14c671b0 trên HST3, MSI q261203-225016-aa8e (build trên HST5), bung bằng `msiexec /a`, đạt đủ:
  - Câu hỏi ghi đè tiếng Việt. Bấm Không: hộp vẫn mở, tệp không đổi. Bấm Có: tệp được ghi đè, hộp đóng.
  - Tệp chỉ đọc: hỏi "Xác nhận Lưu thành" → bấm Có → hộp "Lưu thành": "chi-doc.docx / Tệp tin này đang đặt ở
    chế độ chỉ đọc. / Hãy thử lại với tên tệp tin khác." với nút OK. Không còn hộp tiếng Anh nào. Bấm OK: hộp Lưu
    thành vẫn mở, tệp chỉ đọc không đổi.
  - Lưu với tên mới: không hỏi.
  - Ảnh (chỉ cắt vùng cửa sổ HST): `plans/reports/assets/small-items-105/saveas-01-replace-question.png`,
    `saveas-02-read-only.png`.

## 2. Mã lỗi `#CALC!`

**Bằng chứng phần có từ 1.0.3 vẫn đúng trên rc 1.0.5.**
- Bản vá `hst-sheets-excel-parity.patch` (51f956f2) vẫn nằm trong `series` của rc.
- `CppunitTest_sc_hst_excel_parity` đạt trên nhánh (job Linux q261203-194624-608b). Test `testCalcError` ở đó
  kiểm: FILTER rỗng, SEQUENCE(0), GROUPBY không có dòng, `ERROR.TYPE` = 14, `ISERROR`, khứ hồi .ods, và khi lưu
  .xlsx thì giá trị lưu là `#VALUE!` rồi tính lại ra `#CALC!`.
- Chạy thử trên Windows (bản bung từ MSI, Python UNO): FILTER rỗng, `SEQUENCE(0)`, `SEQUENCE(2;0)`, GROUPBY rỗng
  đều cho `#CALC!`. `ERROR.TYPE(#CALC!)` = 14. `IFERROR` bắt được lỗi này.
- Thanh trạng thái có thông báo tiếng Việt "Lỗi: kết quả rỗng" (`STR_HST_LONG_ERR_CALC`). Tên lỗi giữ `#CALC!`
  như Excel tiếng Việt (Excel không dịch mã lỗi).

**Còn thiếu so với Excel, theo trang "How to correct a #CALC! error" của Microsoft.**

| Công thức | rc 1.0.5 | Excel | Sau 35bd3fb3 |
|---|---|---|---|
| `DROP(A1:A5;5)` | `#VALUE!` | `#CALC!` | `#CALC!` |
| `TAKE(A1:A5;0)` | `#N/A` | `#CALC!` | `#CALC!` |
| `TOCOL(B1:B2;2)`, ô nào cũng lỗi | `#N/A` | `#CALC!` | `#CALC!` |
| `UNIQUE(C1:C2;;TRUE())`, hai giá trị trùng | `#N/A` | `#CALC!` | `#CALC!` |
| `BYROW`/`BYCOL`/`MAP`/`MAKEARRAY`/`SCAN` có LAMBDA trả mảng | mảng `#VALUE!` | một `#CALC!` | một `#CALC!` |
| `=LAMBDA(x;x+1)` không gọi | `λ` | `#CALC!` | **chưa sửa**, xem câu hỏi mở |

**Cách sửa.** Thêm bản vá `hst-sheets-calc-error-empty-nested-arrays.patch`, đặt cuối `series`. Bản vá dùng lại
`sc::hst::EmptyResultError` / `ExcelResults` của bản vá 1.0.3, nên phạm vi giống hệt: bảng tính mới, tệp
.xlsx/.xls, tệp .ods do HST lưu. Tệp .ods cũ (LibreOffice, HST ≤ 1.0.2) giữ nguyên lỗi như trước.
- Thêm test `testCalcErrorEmptyAndNestedArrays` vào `CppunitTest_sc_hst_excel_parity`. Test kiểm 9 trường hợp,
  các công thức vẫn có kết quả bình thường, `ERROR.TYPE` = 14, và chế độ .ods cũ.
- Job Linux q261203-220619-5036 (35bd3fb3): đạt cả 4 bộ `sc_hst_excel_parity`, `sc_lambda_functions_test`,
  `sc_array_functions_test`, `sc_ucalc_formula`.
- `tests/unit/test_sheets_calc_error_patch.py`: đạt.
- Đã thêm mục này vào `docs/releases/v1.0.5-sheets-parity-notes-draft.md` vì kết quả hàm thay đổi.

## 3. Trang tải: "Giữ tệp" khi Edge chặn

**Tái hiện thật trên HST3** (Edge InPrivate, profile tạm, mở `office.hasontech.vn/tai/windows`):
1. Edge không lưu tệp. Khung Downloads báo "HSTOffice_1.0.4_Win_x86-64_en-US_vi.msi isn't commonly downloaded.
   Make sure you trust … before you open it."
2. Bấm nút **…** (More actions), chọn **Keep**.
3. Hộp "Make sure you trust … before you open it" hiện ra (Publisher: Unknown). Bấm mũi tên cạnh nút **Delete**,
   chọn **Keep anyway**.
4. Tệp được tải xong (243 MB).

Giao diện Edge mới không còn nút "Show more" như các hướng dẫn cũ trên mạng.

**Nội dung đã thêm** (làm theo cấu trúc hiện có, sinh bằng `scripts/build-install-guide.py`; không sửa trang chủ
`index.html`):
- `/cai-dat/#edge-giu-tep`, ở Bước 1 của phần Windows: hai bước làm và hai ảnh thật, cắt từ màn hình HST3, chỉ lấy
  khung Downloads, không lộ thông tin máy: `win-00a-edge-keep`, `win-00b-edge-keep-anyway`.
- `/cai-dat/go-loi/#edge-giu-tep`: mục mới ở đầu nhóm Windows (Dấu hiệu / Nguyên nhân / Cách xử lý), có từ khoá cho
  ô tìm lỗi.
- Tên nút ghi theo Edge tiếng Anh, kèm nghĩa tiếng Việt trong ngoặc ("Keep (Giữ lại)", "Keep anyway (Vẫn giữ
  lại)"), và ghi chú "Tên nút hiện theo ngôn ngữ của Edge", giống cách mục SmartScreen đang viết.
- Đã xem trang dựng sẵn bằng Chromium headless trên máy dev: bố cục đúng.
- **Không đọc được nội dung báo lỗi #85, #95.** Lệnh truy vấn chỉ đọc vào CSDL của system.hasontech.vn bị chặn
  quyền. Nội dung làm theo mô tả trong plan ("Edge chặn tệp tải") và tái hiện thật ở trên.

## Máy thử, dọn dẹp

- Chỉ dùng HST3, giữ `console_lock` (tác tử `fullstack-small-items`). Không dùng HST1, HST4, HST5 để thử UI.
- **Sự cố em gây ra rồi đã dọn:** trong một lượt thử lỗi, phím Enter rơi vào hộp Lưu thành với tên mặc định, tạo
  tệp `C:\Users\Admin\Documents\Không tên 1.docx` lúc 21:30:32. Em đã xoá đúng tệp đó (kiểm theo thời điểm tạo).
- Ở hai lượt đầu, cửa sổ Writer không lấy được tiêu điểm, nên các phím "abc", Ctrl+Shift+S, Esc có thể đã rơi vào
  cửa sổ Excel "Book1" (chưa lưu) đang mở sẵn trên HST3. Ảnh chụp sau đó không thấy Excel thay đổi gì. Sau lần
  đó, script kiểm tra tiêu điểm trước mỗi lần gửi phím.
- Đã dọn trên HST3: Edge tạm (profile, tệp MSI tải về), ảnh chụp, profile thử, `D:\hst-test\small-items\` (bản
  bung MSI) và `C:\hst-test\small-items\`. Clipboard được trả lại sau khi thử. Đã nhả `console_lock`. Bản HST
  Office 1.0.5.100 đã cài trên máy không bị đụng tới.
- Hạ tầng build: slot `hst4:D:\hst-build` hỏng lặp lại ở bước `mt.exe c101008d` khi ghi manifest vào
  `xmlsecurity.dll`. Lỗi xảy ra với 2 job của em và job q261203-211509-25c7 của nhánh khác. Em khoá slot vài phút
  để job của em chạy sang HST5, rồi mở khoá lại. **Cần người phụ trách hạ tầng xem slot này.**

Status: DONE_WITH_CONCERNS
Summary: Đã làm đủ 3 việc trên nhánh feat/small-items-1.0.5 (HEAD 47dd2138, đã push). Việt hoá hai hộp Lưu thành bằng `OnOverwrite`.
`#CALC!` của 1.0.3 vẫn đúng, và đã thêm 9 trường hợp Excel còn thiếu, có test. Hướng dẫn "Giữ tệp" trên Edge có
ảnh thật chụp trên HST3.
Concerns: (1) LAMBDA không gọi vẫn hiện `λ` (chờ chủ dự án quyết); (2) slot HST4 hỏng, cần người phụ trách hạ
tầng; (3) chưa đọc được báo lỗi #85/#95; (4) chỉ thử hộp Lưu thành trên Windows 11 en-US, chưa thử trên Windows
tiếng Việt (ở đó hộp của Windows vốn đã là tiếng Việt, nay HST tự hỏi bằng câu của mình).

## Câu hỏi mở

1. `=LAMBDA(x;x+1)` không gọi: Excel cho `#CALC!`. HST đang giữ thiết kế của LibreOffice: ô hiện `λ` và ô khác gọi
   được nó (`=F54(5)`), có test upstream đi kèm. Có đổi sang `#CALC!` cho bảng tính kiểu Excel không? Đổi thì mất
   tính năng gọi hàm từ ô khác.
2. Ảnh hướng dẫn Edge chụp trên Edge tiếng Anh. Có cần chụp thêm trên Edge tiếng Việt để ghi đúng tên nút tiếng
   Việt không? Cần một máy có Edge tiếng Việt.
3. Khi gộp: hai test `test_pdf_pages_images_patch` và `test_light_appearance_default` đòi bản vá của chúng phải đứng
   cuối `series`. Chúng đã đỏ trên rc từ trước; thứ tự cuối cùng cần chốt lúc gộp.
