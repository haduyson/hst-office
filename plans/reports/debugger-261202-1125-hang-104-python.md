# Điều tra: lỗi Python formula_click, cụm treo Writer 1.0.4 (Windows), #66, #101, #62

Ngày 02/12/2026, tác tử debugger. Nhánh `fix/formula-click-getshapetype-1.0.5` (đã push, chưa merge, không nâng
VERSION). Dữ liệu báo lỗi lấy bằng truy vấn chỉ đọc (`BEGIN TRANSACTION READ ONLY … ROLLBACK`, không đọc `contact_email`).

## Tóm tắt

- **formula_click: đã tìm ra nguyên nhân và đã sửa.** Khi nhấp đúp vào chữ trong Writer, hoặc vào vùng ô đã lọc
  trong Sheets, vùng chọn là một tập chỉ có một phần tử và phần tử đó không phải là hình. Mã 1.0.3/1.0.4 gọi
  `getShapeType()` trên phần tử ấy nên ghi lỗi. Lúc đo trên Windows còn lộ thêm một lỗi nặng hơn: 1.0.4 lưu cả đối
  tượng nhúng của chính bộ phần mềm mỗi lần người dùng nhấp đúp lên nó. Khi đối tượng đó là bảng tính nhúng đang
  sửa tại chỗ trong Writer, lần nhấp đúp thứ hai làm **ứng dụng sập** (7/7 lần với 1.0.4 trên HST5; 0/6 lần với bản sửa).
- **Cụm treo Writer 1.0.4: chưa tìm được nguyên nhân gốc.** Đã loại trừ, có bằng chứng, hai giả thuyết: lỗi
  formula_click và hộp thoại HST bị ẩn. Trên HST5 với 1.0.4, các thao tác Lưu, nhấp đúp, mở Tùy chọn trên tài liệu
  358 trang và trên tài liệu có 108 đối tượng (107 công thức MathType, có cài MathType) không treo lần nào. Trong
  chín phiên treo có ba phiên đóng băng trước nhịp tim đầu tiên (10 giây sau khi mở), và hai phiên được Windows xếp
  loại "Cross-process". Muốn đi tiếp cần ghi dữ liệu chẩn đoán ngay lúc treo (mục 5).
- **#66: đã tìm ra nguyên nhân và đã sửa bằng bản vá lõi; test CppUnit đỏ trước khi sửa, xanh sau khi sửa.** Lỗi là đệ quy vô
  hạn khi xuất tên định nghĩa (defined name) sang .xlsx/.xls. Đã tái hiện trên Linux bằng bản .deb 1.0.4.
- **#101 ToggleDuplex: không phải lỗi bộ cài.** MSI 1.0.4 có tệp `locales\vi.json`. Lỗi xảy ra vì người dùng mở lại
  bản 1.0.3 trong lúc trình cài 1.0.4 đang thay tệp. Từ 1.0.4 đã có chốt chặn trường hợp này (`update_guard`).
- **#62 và các phiên "không đóng": mới chỉ đề xuất dữ liệu cần ghi** (mục 5), chưa đoán nguyên nhân.

## 1. formula_click `AttributeError: getShapeType`

**Bằng chứng.** Có 15 báo lỗi chứa traceback này (#51, #52, #60, #67, #79, #80, #86–#89, #91, #92, #95, #98, #101),
đến từ 9 máy cài, gồm 1.0.3 và 1.0.4. Traceback dừng ở dòng 26 (`selected_embedded`) của 1.0.3 và ở dòng 44
(`selected_class_id`) của 1.0.4. Theo mã nguồn upstream, `SwView::getSelection` trả `SwXTextRanges` khi vùng chọn là
chữ, còn `ScTabViewObj::getSelection` trả `ScCellRangesObj` với vùng ô đã lọc. Cả hai đều có `getCount() == 1`, và
phần tử của chúng (`SwXTextRange`, `ScCellRangeObj`) không có `XShapeDescriptor`.

**Sửa (commit 1015d0e2, 94970925).** Sửa ba chỗ trong `formula_click.py` và `formula_ole.py`:
- `selected_object()` chỉ nhận phần tử khi nó tự khai `supportsService("com.sun.star.drawing.OLE2Shape")`.
  Theo `svx/source/unodraw/unoshape.cxx`, mọi `SdrObjKind::OLE2` đều khai dịch vụ này.
- Mỗi lần nhấp đúp chỉ đọc vùng chọn một lần. Trước đây có hai lượt gọi `getSelection`.
- Không lưu (storeToEntry) đối tượng của chính bộ phần mềm (Writer, Sheets, Slides, Draw, biểu đồ, Math; danh sách
  CLSID lấy từ `classids.hxx` `*_CLASSID_60`) để dò xem nó có phải MathType hay không.
- Test: `tests/unit/test_formula_tools.py`, lớp `MathTypeDoubleClickTest`, có 4 test mới. Hai test về chữ và ô bị đỏ
  trước khi sửa (AttributeError, ghi `diag_log.exception`) và xanh sau khi sửa. Bộ `tests/unit` chạy đủ: 3389 test,
  có 2 lỗi đã có sẵn trên main và không liên quan đến thay đổi này (thiếu bộ biểu tượng pristine; `test_pdf_open` lỗi
  khi chạy chung với test khác nhưng đạt khi chạy riêng).

**Số lượt gọi UNO mỗi lần nhấp đúp.** Đo trên tài liệu Writer 361 trang có 21 đối tượng, qua cầu nối socket, với bản
.deb 1.0.4 chạy headless. Script đo: `/data/hst-agents/debugger-hang105/measure_click.py`.

| Nhấp đúp vào | 1.0.4: số lượt gọi | 1.0.4: thời gian | Bản sửa: số lượt gọi | Bản sửa: thời gian |
|---|---|---|---|---|
| Chữ | 4, rồi lỗi | 0,02–0,04 s, cộng thời gian ghi traceback vào log | 5 | 0,01–0,02 s |
| Công thức Math | 8, gồm 1 lần storeToEntry | 0,05–0,13 s | 2 | 0,004 s |
| Bảng tính nhúng (2000×10 ô) | 8, gồm 1 lần storeToEntry | 0,19–0,40 s | 2 | 0,004 s |

Số lượt gọi không tăng theo độ dài tài liệu. Phần tốn thời gian là lệnh lưu toàn bộ đối tượng, và bản sửa đã bỏ lệnh
này cho đối tượng của chính bộ phần mềm. Với đối tượng của chương trình khác (MathType, Equation 3.0, đối tượng OLE
lạ) thì vẫn phải đọc dữ liệu OLE như trước.

**Sập khi sửa bảng tính nhúng tại chỗ (phát hiện lúc chạy ma trận).** Cách tái hiện: mở `calc-object.docx` (tạo bằng
script, có một bảng tính nhúng), nhấp đúp vào bảng tính. Lúc này đối tượng ở trạng thái `UI_ACTIVE = 4`. Sau đó nhấp
đúp thêm một lần vào bên trong bảng tính.
- Với 1.0.4: ứng dụng sập ở cả 7 lần chạy trên HST5 (exit 255). Tệp `last-fault.txt` ghi
  `0xC0000005 mergedlo.dll +0x2284ECD`, có chuỗi khung `sclo.dll +0x8D132D` và `vclplug_winlo` (đang xử lý sự kiện
  chuột). Trên HST3, trong một lần chạy, ứng dụng cũng chết ngay sau lần nhấp đúp thứ hai, nhưng lần đó chưa đọc
  tệp fault.
- Với bản sửa, chỉ chép đè hai tệp .py vào một bản 1.0.4 bung từ MSI bằng `msiexec /a`: 0/6 lần sập, đối tượng vẫn
  ở trạng thái 4.
- Kết luận: lần nhấp đúp thứ hai vẫn đi vào trình xử lý chuột của Writer trong khi đối tượng đang được chọn, và 1.0.4
  lưu đối tượng ngay giữa lúc người dùng đang sửa nó. CSDL chưa có báo lỗi nào mang chữ ký này.
- Điều chưa chứng minh: chưa đặt tên được hàm tại `mergedlo +0x2284ECD`.

**Hai chỗ tương tự đã kiểm tra.** `formula_convert.py:108-110` và `formula_save_check.py:22` duyệt các phần tử của
trang vẽ (`XDrawPage` hoặc nhóm hình). Các phần tử này luôn là `XShape`, mà `XShape` kế thừa `XShapeDescriptor`,
nên luôn có `getShapeType`. Hai chỗ này không cần sửa và không có báo lỗi nào từ chúng.

## 2. Cụm treo Writer 1.0.4 (#53, #55, #56, #65, #92, #94, #101)

**Dữ liệu, gồm cả các phiên treo trước đó của cùng máy.**

| # | Windows, tỉ lệ màn hình | Loại treo | Nhịp tim cuối (sau khi mở) | Không phản hồi | Tài liệu mở / đã sửa | Mô tả của người dùng |
|---|---|---|---|---|---|---|
| 53 | 10 19045, 100 % | Unknown | 630 s | ≥132 s | 2 / 0 | "đứng máy, đen thui" |
| 55 | 10 19045, 100 % | Unknown | không có, 2 phiên liên tiếp (<70 s và <32 s) | ? | ? | – |
| 56 | 11 26300, 125 % | Unknown | 80 s | ≥238 s | 2 / 2 | "mở văn bản là treo" |
| 65 | 11 28000, 125 % | Unknown | 10 s | ≥70 s | 1 / 0 | "đang tuỳ chọn thì đứng" |
| 92 | 10 19045, 100 % | Unknown | 5535 s | ≥176 s | 2 / 1 | "bấm lưu lại là treo" |
| 94 | 11 26200, 100 % | **Cross-process** | không có, 2 phiên liên tiếp | ? | ? | – |
| 101 | 11 26300, 125 % | **Cross-process** | 10 s, 3 phiên liên tiếp | ≥225 s | 1 / 0 | – |

Điểm chung: tất cả đều là Windows bản 1.0.4, đa số là Writer, mỗi lần có một hoặc hai tài liệu. Không có điểm chung
nào về phiên bản Windows, tỉ lệ màn hình hay ngôn ngữ (vi-VN và en-US đều có). Máy #55, #94 và #101 treo nhiều lần
liên tiếp, nên có khả năng cùng một tài liệu hoặc cùng một môi trường gây treo. Nhịp tim chỉ ghi khi trạng thái thay
đổi hoặc 30 giây một lần, nên thời điểm treo thật có thể muộn hơn nhịp tim cuối tối đa khoảng 30 giây.

**Các giả thuyết đã kiểm.**
1. *Lỗi formula_click ở mỗi lần nhấp đúp gây treo:* **đã loại trừ.**
   - Trong 11 phiên treo của 7 báo lỗi, chỉ phiên cuối của #101 có lỗi formula_click (02:49:24). Ngay cả ở phiên
     này, luồng chính vẫn còn chạy lúc 02:49:24 để ghi lỗi đó.
   - Máy 9cb7… có 61 lỗi formula_click qua 5 báo lỗi nhưng không treo lần nào.
   - Đường lỗi nằm trên vùng chọn là chữ, nên ném ngoại lệ ngay, trước mọi lời gọi có thể chặn.
   - Trên HST5 và HST3, 16 lần nhấp đúp vào chữ với 1.0.4 không treo lần nào.
   - Riêng đường nhấp đúp vào đối tượng của chính bộ phần mềm gây **sập** chứ không gây treo (mục 1).
2. *Hộp thoại modal HST bị ẩn sau cửa sổ chính:* **đã loại trừ với hộp thoại HST.**
   - Mọi hộp thoại `dialogs.Dialog` đều ghi dòng `dialog: modal …` vào log ngay trước khi vào vòng modal, và log
     được ghi xuống đĩa từng dòng (`diag_log`).
   - Không phiên treo nào có dòng này.
   - Chưa loại trừ được hộp thoại của lõi (Lưu thành, In, Tùy chọn) hay hộp thoại của Windows, vì chúng không được
     ghi log.
3. *Chuỗi Lưu/In:* **chưa tái hiện được.**
   - Ctrl+S trên tài liệu 358 trang và trên s011 (108 đối tượng, có cài MathType) không treo.
   - Mở và đóng Tùy chọn cũng không treo.
   - Riêng việc ba trong chín phiên treo trước nhịp tim đầu tiên đã cho thấy ít nhất các phiên đó không bắt đầu từ
     thao tác Lưu hay nhấp đúp.
4. *Chương trình giữ clipboard bị treo (bổ sung, vì có loại Cross-process):* **chưa tái hiện được.**
   - Cách thử: một tiến trình STA đặt đối tượng dữ liệu OLE lên clipboard rồi ngừng bơm thông điệp
     (`hang105-clipboard-holder.ps1`).
   - Kết quả: mở tài liệu, nhấp đúp, Ctrl+S và Tùy chọn vẫn không treo. Chưa thử Ctrl+V.
5. *Giả thuyết khác đã đọc mã để loại:*
   - Luồng nền Python (nhịp tim, timer hộp thoại, version_capture) đều chuyển việc về luồng chính bằng
     AsyncCallback, không gọi tài liệu từ luồng phụ.
   - Bản vá trạng thái máy in (`hst-print-printer-status.patch`) chạy trên luồng tách rời và đã có từ 1.0.3.
   - Bản vá mở DOCX không còn gọi máy in mặc định (`hst-docx-import-no-printer.patch`) đã có trong 1.0.4.

**Ma trận đã chạy** (máy HST5 và HST3; giữ khóa console HST5 từ 12:16).

| Bộ cài | Tài liệu | Thao tác | Kết quả |
|---|---|---|---|
| 1.0.4 cài sẵn, 1.0.4 bung từ MSI, 1.0.4 chép đè bản sửa | big-text-300p.docx (358 trang) | 4 lần nhấp đúp vào chữ, Ctrl+S, mở rồi đóng Tùy chọn | Không treo |
| như trên | s011 (34 trang, 108 đối tượng, có cài MathType 7.12) | như trên, thêm nhấp đúp vào giữa trang | Không treo |
| như trên | s002 (11 trang, 147 đối tượng) | 4 lần nhấp đúp vào chữ | Không treo |
| như trên | calc-object.docx, 3 lần | thêm nhấp đúp vào bảng tính nhúng | 1.0.4 sập; bản sửa không sập |
| 1.0.4 bung từ MSI, có chương trình giữ clipboard bị treo | big-text, s011 | như trên | Không treo |

Script và kết quả: `/data/hst-agents/debugger-hang105/probe/`, `/data/hst-agents/debugger-hang105/ab/`; trên HST5
nằm ở `C:\hst-test\hang105\out-*`. Ma trận chưa phủ ba trường hợp: tỉ lệ màn hình 125 %, máy in mặc định ngoại tuyến,
và tài liệu thật của người dùng.

**Kết luận cho mục 2.** Chưa chứng minh được nguyên nhân. Những gì đã chứng minh được là: không do formula_click,
không do hộp thoại HST bị ẩn, và không tái hiện được bằng Lưu, nhấp đúp hay Tùy chọn trên HST5. Bước tiếp theo nên
làm là ghi dữ liệu ngay lúc treo (mục 5, phần A), vì báo lỗi hiện nay không có ngăn xếp nào.

## 3. #66: stack overflow khi Ctrl+S trong Sheets

**Ký hiệu hóa.** Không có tệp PDB, nên các hàm được đặt tên dựa trên MSI 1.0.4: dùng `.pdata` để tìm ranh giới hàm,
rồi xem các lời gọi import của từng hàm.
- `scfiltlo +0xaceb1` gọi `ScRangeName::findByIndex`, `FormulaTokenArray::FirstToken` và
  `ScRefTokenHelper::getSingleRef`, nên đây là `XclExpNameManagerImpl::InsertName`.
- `+0xab300` tạo `XclExpName` (`SimpleReferenceObject::operator new`) và gọi `ScRangeData::GetUnoType`, nên đây là
  `XclExpNameManagerImpl::CreateName`. Hàm này có khung lớn, nên chính `__chkstk` (`+0x2e0b50`) là nơi tràn ngăn xếp.
- Vòng lặp 16 khung trong chữ ký: `InsertName → CreateName → CreateFormula`, qua các tầng phân tích đệ quy
  (`0x8cb90…0x946d5`), tới `ProcessDefinedName → InsertName`.

**Nguyên nhân.** Nằm ở `sc/source/filter/excel/xename.cxx`.
- Một tên toàn cục có tham chiếu đầu tiên không ghi trang (tức tương đối theo trang dùng nó) sẽ được xuất thành mỗi
  trang một bản cục bộ (`CreateUserNames`). Vì vậy `InsertName` tìm nó theo khóa `(trang hiện tại, tên)`.
- Nhưng nếu một tên khác, đứng trước nó theo thứ tự chữ cái, đã dùng nó, thì `CreateName(SCTAB_GLOBAL, …)` đã tạo nó
  thành bản ghi toàn cục với khóa `(toàn cục, tên)`. Khi đó `CreateUserNames` bỏ qua tên này.
- Từ đó, mọi lần một trang dùng tên này đều không tìm thấy nó, và lại tạo thêm một bản ghi toàn cục nữa.
- Nếu định nghĩa của tên dùng lại chính nó (trực tiếp hoặc qua một tên cùng loại), việc tạo bản ghi không bao giờ
  dừng, cho tới khi tràn ngăn xếp.

**Tái hiện (đã chứng minh).** Dùng bản .deb 1.0.4 trên Linux, headless, với tệp ODS có:
- tên `A0 = CC*1`,
- tên `CC = [.$B$1]+CC`,
- một ô `=CC`.

Lưu thành "Calc MS Excel 2007 XML" thì ứng dụng chết bằng SIGSEGV (exit 139). gdb cho thấy các khung trong
`libscfiltlo.so` lặp lại. Đổi điều kiện thì không sập: khi tên có ghi trang, khi tên không tự tham chiếu, hoặc khi
không có tên nào đứng trước dùng nó. Chưa biết bảng tính của người dùng #66 chứa tên nào. Chữ ký trùng khớp, và mã
nguồn chỉ có đúng một đường làm phép tìm thất bại, nhưng mới là suy luận chứ chưa kiểm được trên tệp thật.

**Sửa (commit f0713ed4 thêm test, 70963ac0 thêm bản sửa).** Bản vá
`patches/libreoffice/hst-calc-xlsx-export-relative-name-recursion.patch` được thêm vào cuối `series`. Khi tìm theo
trang không thấy, `InsertName` tìm tiếp bản ghi toàn cục trước khi tạo bản mới. Bản ghi toàn cục này vốn đã được tạo
với trang cố định là trang gốc của tên, đúng như 1.0.4 đang ghi ra, nên ý nghĩa của tệp không đổi. Bản sửa chỉ bỏ
các bản ghi trùng và vòng đệ quy.

Test mới: `CppunitTest_sc_subsequent_export_test5 testXlsxSelfReferencingSheetRelativeName`. Test dựng đúng cấu hình
lỗi trong C++, lưu ra XLSX và kiểm có đúng một `definedName` tên CC. Kết quả trên hàng đợi:
- Job đỏ `q261202-120128-673b` (commit f0713ed4, chỉ có test): **Segmentation fault** ngay trong test này.
- Job xanh `q261202-120135-c0d8` (commit 70963ac0, có bản sửa): test này **đạt** (1670 ms). Cả bộ test5 có 57 test,
  trong đó 1 test hỏng là `testTdf165733_leap_day_BCE`. Test đó hỏng ở dòng 1423, khi nhập ngày `-0001-03-02` bằng
  `SetString` (được −693901, mong đợi −693900), tức là trước lúc lưu. Phần này không đi qua mã xuất tên, nên không
  liên quan đến bản vá. Chưa chạy lại bộ test5 trên main để đối chiếu.

## 4. #101: `ToggleDuplex` FileNotFoundError cho `locales\vi.json`

- MSI 1.0.4 có `share/extensions/hst-vietnamese-tools/locales/vi.json`. Đã kiểm bằng `msiextract` trên Linux và
  bằng `msiexec /a` trên HST3 và HST5. Mã đọc tệp là `data_files.load_locale`, đường dẫn đúng.
- Trình tự trong log của #101 ngày 30/11:
  - 00:53:59: hộp thoại "Downloading the HST Office update".
  - 00:54:01: hộp thoại "Update HST Office".
  - 00:54:04: phiên 1.0.3 thoát.
  - 00:54:08: người dùng mở lại **1.0.3**.
  - 00:55:05: `vi.json` không còn (trình cài đang gỡ bản cũ).
  - 00:55:51: phiên trước được ghi là "crash"; phiên đầu tiên của 1.0.4 bắt đầu.
- Như vậy lỗi đến từ việc bản cũ chạy trong lúc đang cài, không phải từ bộ cài. `update_guard.py` (có từ 1.0.4, chưa
  có trong tag v1.0.3) chặn đúng trường hợp này cho các lần cập nhật đi từ 1.0.4 trở đi. Không cần sửa thêm.

## 5. Dữ liệu chẩn đoán nên ghi thêm (đề xuất, chưa làm)

**A. Khi treo (cụm mục 2).** Luồng nhịp tim đã biết khi luồng chính không còn chạy callback. Khi luồng chính không
trả lời quá 20 giây, nên ghi một lần cho mỗi lần treo, vào session marker, để lần mở sau đưa vào báo lỗi:
1. Ngăn xếp Python của mọi luồng (`sys._current_frames()`). Dữ liệu này cho biết ngay luồng chính có đang đứng trong
   mã HST hay không.
2. Chuỗi chờ của luồng chính (`OpenThreadWaitChainSession`/`GetThreadWaitChain`): loại đối tượng đang chờ, và tên
   tiến trình ở cuối chuỗi. Đây chính là thông tin quyết định khi treo loại "Cross-process", ví dụ chuỗi kết thúc ở
   spoolsv.exe, explorer.exe, MathType.exe hay chương trình đang giữ clipboard.
3. Ngăn xếp luồng chính dưới dạng `module +offset`: tạm dừng luồng, đọc ngữ cảnh, rồi dùng `RtlVirtualUnwind`. Có dạng
   này thì ký hiệu hóa bằng MSI được như đã làm với #66.
4. Khoảng 10 lệnh `.uno:` gần nhất, chỉ tên lệnh, kèm tên hộp thoại của lõi đang mở nếu có.

Cần chủ dự án duyệt trước khi làm, vì báo lỗi sẽ có thêm tên tiến trình của chương trình khác. Người dùng vẫn xem
trước được toàn bộ nội dung khi gửi.

**B. Phiên "không đóng" không có chữ ký (#51, #60, #67, #96–#99).** Lúc mở lần sau, nên đọc nhật ký Windows trong
khoảng từ nhịp tim cuối đến lần mở mới:
- System: 41 (Kernel-Power, có BugcheckCode), 6008, 1074 (tiến trình nào yêu cầu tắt máy), 1001 (BugCheck), 42/107
  (ngủ, thức dậy), 7002 (đăng xuất).
- Application: 1000, 1002, WER 1001 cho soffice; RestartManager 10001/10002/10010 (trình cài yêu cầu đóng ứng dụng);
  MsiInstaller 1033/11707.
- Ghi thêm thời điểm người dùng thao tác lần cuối (`GetLastInputInfo`) ở mỗi nhịp tim, để phân biệt "máy bị tắt khi
  đang làm" với "đóng bằng Task Manager".
- Hiện #51 và #67 đã cho thấy máy khởi động lại sau nhịp tim cuối. #96 và #97 thì không có lần khởi động lại nào.

**C. Màn hình xanh (#62).** Báo lỗi #62 không có session marker và không có nhịp tim. Nên ghi:
- mã bugcheck và 4 tham số (System 1001 hoặc 41);
- tên và thời gian của tệp minidump trong `C:\Windows\Minidump`, không đọc nội dung;
- tên card màn hình và phiên bản driver (`Win32_VideoController`);
- tên phần mềm diệt virus (`SecurityCenter2`);
- kích thước và loại tệp đang mở.

Một ứng dụng chạy ở chế độ người dùng chỉ gây màn hình xanh qua driver, nên các dữ liệu trên là đủ để biết thủ phạm.

## Cách kiểm

- Python: `cd tests/unit && python3 -m unittest test_formula_tools test_formula_convert`.
- Đo số lượt gọi: `measure_click.py` (cách dùng ghi ở đầu tệp) với bản .deb 1.0.4 bung trong
  `/data/hst-agents/debugger-hang105/deb104`.
- Sập khi sửa tại chỗ: chạy `C:\hst-test\hang105\run-hang105-inplace.cmd inst104` (sập) và `… instfix` (không
  sập) bằng `tests/realwin/remote.py hst5 ui`. Hai thư mục cài `D:\hst-test\hang105\inst104` và `instfix` đã xóa để
  trả chỗ trống trên ổ D:. Muốn chạy lại thì dựng lại: `msiexec /a <MSI 1.0.4> /qn TARGETDIR=…`, rồi chép
  `formula_click.py` và `formula_ole.py` của nhánh vào `instfix\share\extensions\hst-vietnamese-tools\python\hst_office`.
- #66: `bash /home/wt-build-infra/scripts/build-queue.sh status q261202-120135-c0d8` (và job đỏ `…673b`). Tái hiện Linux:
  `/data/hst-agents/debugger-hang105/rt/run_load.sh …/rt/cyc3.ods …/rt/out.xlsx`.

## Câu hỏi còn mở

1. Cụm treo: chủ dự án có duyệt ghi chuỗi chờ, ngăn xếp luồng chính và ngăn xếp Python lúc treo (mục 5A) cho 1.0.5
   không? Đây là cách duy nhất tôi thấy để biết nguyên nhân mà không có tài liệu của người dùng.
2. Có xin được tài liệu của người dùng #101 hoặc #94 không? Hai máy này treo lặp lại, và thuộc loại Cross-process.
3. #66: bảng tính của người dùng có tên định nghĩa không ghi trang và tự tham chiếu không? Hỏi được thì sẽ xác nhận
   được nguyên nhân trên tệp thật.
4. Sập khi sửa tại chỗ: chưa đặt tên được hàm tại `mergedlo +0x2284ECD`. Có cần tách thành báo lỗi riêng không?
   Bản sửa Python đã chặn được đường gây sập.
5. `testTdf165733_leap_day_BCE` hỏng trên nhánh (do nhập ngày trước năm 1, không liên quan đến bản vá). Test này có
   hỏng sẵn trên main không? Cần một job `--test CppunitTest_sc_subsequent_export_test5` trên main để đối chiếu.
