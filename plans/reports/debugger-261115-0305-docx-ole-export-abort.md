# Lỗi abort khi lưu .docx có bảng tính nhúng (OLE): nguyên nhân và bản sửa

Ngày 15/11/2026 (giờ Asia/Saigon). Nhánh `fix/docx-ole-export-abort` (từ `rc/1.0.2-batch5` 189e2235), đã push, chưa merge.
Commit: `2905a713` (bản sửa), `bc269edc` (chỉnh kỳ vọng test). Nhánh đã vào build train (`train add`, Linux).

## Kết luận

Nguyên nhân là `hst-format-names.patch` (series #24). Ngoài tên hiển thị, patch này còn đổi `ClipboardFormat` của 4 loại tệp
`calc8`, `calc8_template`, `impress8`, `impress8_template` ("Calc 8" thành "Sheets 8", "Impress 8" thành "Slides 8").
`ClipboardFormat` là khóa nội bộ: sfx2 so nó với tên định dạng viết cứng trong sot (`sot/source/base/exchange.cxx`:
"Calc 8", "Impress 8") để tìm bộ lọc của một storage theo MediaType (`SfxFilter::GetTypeFromStorage`).

Chuỗi sự kiện:

1. Khi mở .docx, Writer chèn đối tượng OLE Calc rồi lưu nó vào storage của tài liệu (`EmbeddedObjectContainer::StoreEmbeddedObject`).
2. Hàm `SfxBaseModel::storeToStorage` tạo một `SfxMedium` trên storage con. Vì không có loại tệp nào mang ClipboardFormat "Calc 8",
   medium này không có bộ lọc, nên `DoSaveObjectAs` không được gọi và hàm ném `ErrorCodeIOException 0x20d`.
3. `InsertEmbeddedObject` trả về false, nên `SwOLEObj::SetNode` bỏ qua `AssignToContainer`: đối tượng không có container.
4. Khi lưu .docx, `DocxAttributeOutput::WriteOLE` gọi `aContainer->GetEmbeddedObjectName()` trên container null
   (gdb: `rsi=0` tại `GetEmbeddedObjectName+18`). Kết quả là SIGSEGV; bộ xử lý tín hiệu của LO báo "Signal 6" và tiến trình thoát với exit 134.

Mức ảnh hưởng thực tế rộng hơn .docx, và người dùng mất dữ liệu mà không được báo:

- Lưu .docx có bảng tính nhúng thì ứng dụng tắt và tệp không được lưu.
- Lưu .odt có bảng tính hoặc trình chiếu nhúng thì **không báo lỗi nhưng mất nội dung đối tượng** (mở lại thì đối tượng rỗng).
- Không ảnh hưởng: biểu đồ, Math, Draw, Writer. Kiểm tra máy móc cho thấy mọi `ClipboardFormat` khác (writer8, draw8, math8 và các mẫu)
  đều khớp sot và không bị patch nào đổi. Mục `math_MathType_3x`/"DS Equation" là giá trị gốc của upstream.

## Bằng chứng (loại trừ giả thuyết)

| Kiểm tra | Kết quả |
|---|---|
| Upstream LibreOffice 26.8.1.1 (deb chính thức), chuyển 3 tệp test sang .docx | Bình thường, có `oleObject*.xlsx` |
| HST 1.0.1 (bản phát hành), cùng 3 tệp, cả locale vi và C | Abort, exit 134, crash ở `GetEmbeddedObjectName` |
| Giả thuyết container bị hủy (use-after-free) | Loại: gdb cho thấy `this == nullptr`, `AssignToContainer` không bao giờ được gọi |
| Giả thuyết storage tài liệu sai định dạng | Loại: storage của HST và upstream giống nhau (PACKAGE, MediaType odt) |
| Giả thuyết bộ lọc sai (`FilterName`) | Loại: storeToStorage nhận `calc8` đúng; `SfxMedium::GetFilter()` rỗng vì tra theo ClipboardFormat |
| So cấu hình bộ lọc qua UNO | HST `calc8.ClipboardFormat = "Sheets 8"`, upstream `"Calc 8"` |
| Chứng minh nhân quả: sửa đúng 4 giá trị trong calc.xcd/impress.xcd của bản 1.0.1 giải nén riêng | Hết crash; .docx có 2 `oleObject*.xlsx` và 2 `w:object` như upstream |

Không cần bisect toàn series, vì phép chứng minh nhân quả bằng cách sửa registry đã đủ và nhanh hơn.

## Bản sửa

- `patches/libreoffice/hst-filter-clipboard-format-ids.patch` (thêm vào cuối series): trả 4 giá trị `ClipboardFormat` về khóa upstream.
  `UIName` vẫn giữ là "Sheets 8" / "Slides 8", nên giao diện không đổi. Không đụng tệp .ui/.po.
  Patch kèm test CppUnit mới `CppunitTest_sfx2_misc::testOdfStorageTypeDetection`: test này đặt MediaType của 7 loại ODF lên một storage tạm
  và kiểm tra `SfxFilter::GetTypeFromStorage` trả đúng loại tệp. Nếu sau này có patch đổi lại các khóa này, test sẽ báo ngay.
- `patches/libreoffice/hst-sw-qa-ole-sheets-row-height.patch`: trước đây `testTdf99631` không chạy tới vì suite đã dừng ở crash.
  Nay test chạy và cho `dyaOrig` 553/829 thay vì 513/769. Tôi đã đo nguyên nhân qua UNO: bảng tính nhúng trong HST có style Default
  11 pt (theo `hst-sheets-default-font-size`, quyết định của chủ dự án), dòng cao 4,87 mm, trong khi upstream là 10 pt và 4,50 mm.
  Mỗi dòng chênh 20 twip; kích thước hiển thị (`v:shape style`) giống upstream. Patch chỉnh kỳ vọng theo đúng mẫu của `hst-sw-qa-hst-defaults.patch`.
- fresh-apply (`/data/hst-agents/docx-ole-export/fresh`) kết thúc với 0; `tests.unit.test_patch_series_complete` và
  `test_apply_patches_check` đều OK.

## Kiểm chứng

Build theo module trên VM103 (`officecfg,connectivity,filter,postprocess`):

| Job | Commit | Kết quả |
|---|---|---|
| q261115-054802-b5f4 | 2905a713 | `sw_ooxmlexport4` PASS, `sw_ooxmlexport5` PASS. `sw_ooxmlexport12` chạy hết 47 test, không crash, 1 lỗi `testTdf99631` (đã xử lý ở trên). `sfx2_misc`: test mới PASS; `testtestOverwriteReadOnly` FAIL do môi trường (xem dưới) |
| q261115-061659-00f7 | bc269edc | `sw_ooxmlexport12` PASS (47/47) |

Trước bản sửa (q261115-002500-4c6b): 3 suite này đều dừng giữa chừng vì crash ở testEmbeddedXlsx, testContentTypeOLE, testTdf122563.

Kiểm tra lưu rồi mở lại bằng tài liệu tự tạo (headless, qua UNO; nice 19; chỉ dùng dữ liệu tổng hợp). Văn bản có 1 OLE Calc (ô A1 = "HST-OLE-CALC-42"), 1 biểu đồ và 1 công thức Math:

| Bản | Lưu .odt rồi mở lại | Lưu .docx rồi mở lại |
|---|---|---|
| 1.0.1 gốc | Mất bảng tính (đối tượng None) | Abort (exit 134, Signal 6) |
| 1.0.1 + 4 khóa đã sửa | Đủ Calc, biểu đồ, Math | Calc "HST-OLE-CALC-42" và Math `a^2+b^2=c^2` còn nguyên |
| Upstream 26.8.1.1 | Giống bản đã sửa | Giống bản đã sửa |

OLE trình chiếu chèn vào văn bản, lưu .odt: 1.0.1 gốc mất đối tượng, bản sửa giữ được.
Biểu đồ trống (chèn mới, chưa có dữ liệu) không còn sau khi xuất .docx ở cả upstream lẫn bản sửa. Đây là hành vi upstream, không thuộc lỗi này.

Ghi chú về các lỗi không do bản sửa này gây ra:

- `sfx2_misc::testtestOverwriteReadOnly` FAIL vì test trên VM103 chạy bằng root (`remote_host.py`: user mặc định `root`), mà root
  bỏ qua quyền chỉ-đọc. Tôi đã kiểm chứng: upstream 26.8.1.1 chạy dưới root cũng ghi đè được tệp 0400.
- Job module đầu tiên (q261115-054155-b607) hỏng ở `registry_vi.xcd`, vì runner xóa xcu bản dịch vi khi slot đổi nhánh
  (`translations changed for vi: dropping ...`), mà build chỉ có `filter,postprocess` thì không tạo lại xcu của connectivity.
  Thêm `officecfg,connectivity` thì build qua.

## Phòng tái phát

- Test CppUnit mới chặn mọi thay đổi khóa ClipboardFormat của các loại ODF.
- Phần mô tả của `hst-format-names.patch` ghi "Only the UIName / DisplayName texts change", nhưng điều này sai với 4 dòng ClipboardFormat.
  Tôi không sửa patch cũ vì series chỉ được thêm vào cuối; patch mới đã ghi rõ.
- Đề xuất: đưa `CppunitTest_sfx2_misc` cùng `sw_ooxmlexport4/5/12` vào bộ test của train, và chạy CppUnit trên VM103 bằng user thường thay vì root.

## Dọn dẹp

Không còn soffice/gdb nào của tôi đang chạy. Đã xóa bản giải nén 1.0.1, upstream và các profile tạm. Bằng chứng (log gdb, script)
nằm trong `/data/hst-agents/docx-ole-export/{out,scripts}` (khoảng 2 MB).

## Câu hỏi chưa giải quyết

1. Có nên phát hành bản vá nóng 1.0.1.x không? 1.0.1 làm mất bảng tính và trình chiếu nhúng khi lưu .odt mà không báo lỗi.
2. Người dùng đã lưu tệp bằng 1.0.1 thì đối tượng đã mất, bản sửa không khôi phục được. Có cần thông báo cho người dùng không?
3. Bản sửa chưa được chạy trên Windows/macOS. Thay đổi chỉ là cấu hình chung nên dự kiến giống Linux; train Windows sẽ xác nhận.
4. Chạy test trên VM103 bằng user thường thay vì root: cần người phụ trách hạ tầng build quyết định.
