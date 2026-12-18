# Nội dung trong khung bo tròn của .docx bị che (trang "KIẾN THỨC TRỌNG TÂM")

Ngày: 14–15/11/2026 · Nhánh: `fix/docx-shape-content-hidden` (từ `origin/rc/1.0.2-batch5`) · Commit: `07bc71fd`

## Kết luận

Đây là lỗi của bộ nhập .docx, không phụ thuộc Windows, Skia hay phông chữ. Lỗi có trên Linux, Windows (1.0.1 và
batch5) và LibreOffice từ 26.8 trở đi. LibreOffice 24.2 hiển thị đúng.

Khi xếp lớp hình theo `relativeHeight`, `GraphicZOrderHelper::findZOrder()` đọc thuộc tính "ZOrder" của hình đứng
dưới rồi cộng 1 làm vị trí cho hình mới. Hàm đọc của SwXShape trả về số thứ tự "logic", tức là bỏ qua khung chữ của
các hộp văn bản (`SwTextBoxHelper::getOrdNum`). Hàm ghi lại hiểu con số đó là vị trí thật trên trang vẽ. Hai cách
đếm này lệch nhau từ khi upstream sửa cờ `mbIsTextBox` (commit 9e0d4c693c, có trong 26.8). Cứ mỗi hộp văn bản nằm
trước trong tài liệu, hình sau bị đặt thấp hơn một bậc. Vì vậy hộp nội dung "Text Box 83" (relativeHeight 251694080,
nền hồng) nằm dưới hình bo tròn "Rounded Rectangle 80" (251692032, nền hồng đặc), và toàn bộ chữ, bảng, hình bên
trong bị che. Biểu ngữ lục giác vẫn hiện vì khung chữ của nó nằm trên.

Bằng chứng trực tiếp: trace gdb trên bản train 008 cho thấy hình bo tròn ở vị trí thật 2, rồi hộp nội dung được ghi
`ZOrder=2`, tức là bị chèn xuống dưới hình bo tròn.

Ghi chú về ảnh: macOS.jpg chụp trang 1 ("CHỦ ĐỀ 1 – KIẾN THỨC CẦN NHỚ"). Trang này đúng trên mọi nền tảng, kể cả
Windows và Linux. Trang lỗi là trang 30 ("CHỦ ĐỀ 5 – KIẾN THỨC TRỌNG TÂM", windows.jpg). Nhiều khả năng hai ảnh so
sánh hai trang khác nhau, không phải macOS hiển thị đúng trang 30.

## Diễn biến điều tra

| Bước | Kết quả |
|---|---|
| Linux, bản train 008, xuất PDF headless | Trang 30 chỉ có biểu ngữ và nền hồng. `pdftotext` vẫn lấy được chữ, nghĩa là nội dung vẫn ở đúng trang nhưng bị vẽ đè. |
| LibreOffice 24.2 trên máy dev | Trang 30 đúng. Đây là lỗi hồi quy. |
| Dump z-order qua UNO | HST: Text Box 83 Z=44 (khung chữ 55), Rounded Rectangle 80 Z=66. LO 24.2: 41 < 42. |
| Cắt nhỏ tài liệu (chỉ chạy trên máy dev) | Hai đoạn là đủ để tái hiện: một đoạn chứa hộp văn bản trước đó (Text Box 49), một đoạn chứa hình bo tròn và hộp nội dung. |
| Tệp tổng hợp 1,5 KB | Hộp văn bản A, rồi hình bo tròn B, rồi hộp văn bản C (relativeHeight tăng dần). Kết quả: C nằm dưới B. |
| gdb (`SvxShape::_setPropertyValue` "ZOrder", `SdrObjList::*`) | Đúng một bước sai: C nhận `ZOrder=2` trong khi B đang ở vị trí thật 2. |
| Upstream | master có d615c8f532, chỉ bỏ "+1" khi hình bên dưới có hộp văn bản. Bản vá đó không cứu được trường hợp này, vì các hộp văn bản nằm *dưới* hình B. |

Các giả thuyết đã loại:
- Skia/GDI: chạy ma trận trên HST4 (phiên kiemtra, chụp bằng PrintWindow) với 1.0.1 và train 008, mỗi bản 4 chế độ:
  mặc định, `SAL_DISABLESKIA=1`, `SAL_SKIA=raster`, `SAL_SKIA=vulkan`. Cả 8 lần đều lỗi giống nhau, và z-order qua
  UNO giống hệt Linux. Theo quy tắc chung, máy test chỉ nhận tài liệu tổng hợp, nên ma trận Windows chạy với
  `hst-zorder-demo.docx` (cùng bố cục: hộp văn bản trước, nền bo tròn, hộp nội dung có bảng, biểu ngữ), không dùng
  chuong3.docx. Tài liệu thật chỉ được kiểm trên máy dev.
- Phông chữ hoặc nội dung trôi sang trang khác: chữ vẫn ở trang 30 (đã kiểm bằng `pdftotext`), và lỗi vẫn xảy ra với
  tệp tổng hợp dùng phông mặc định.
- Chuỗi liên kết hộp văn bản hoặc neo trong nhóm: không có chuỗi nào. Tệp tổng hợp không có nhóm mà vẫn lỗi.
- behindDoc: mọi hình liên quan đều có `behindDoc="0"`.

## Bản sửa

Patch `patches/libreoffice/hst-docx-shape-zorder-after-textbox.patch` (được nối vào cuối `series`; fresh-apply trả
về 0):
- `sw/source/writerfilter/dmapper/GraphicHelpers.cxx`: `findZOrder()` đọc vị trí thật trên trang vẽ
  (`SdrObject::GetOrdNum()` qua `getSdrObjectFromXShape`). Với khung chữ và ảnh (SwXFrame), vốn đã báo vị trí thật,
  vẫn đọc "ZOrder" như cũ. Phần "+1" cho khung chữ của hình có hộp văn bản được giữ nguyên, vì nó cũng tính theo vị
  trí thật.
- Test `CppunitTest_sw_ooxmlimport2::testShapeOverShapeAfterTextBox`: .docx tổng hợp được nhúng dạng base64 (series
  chỉ chứa văn bản). Test kiểm tra hình bo tròn nằm dưới hộp nội dung và dưới khung chữ của hộp đó.

Kiểm tra:
- VM103 q261114-233845-7146 (`--modules Library_sw_writerfilter`, mức ưu tiên 35): build OK,
  `CppunitTest_sw_ooxmlimport2` PASS.
- VM103 q261115-002500-4c6b: 37 bộ test (`sw_ooxmlimport*`, toàn bộ `sw_ooxmlexport*`, `sw_rtfimport*`,
  `sw_layoutwriter5`, `sw_core_doc`), 32 PASS và 5 FAIL. Cả 5 lỗi đều có sẵn trước bản sửa:
  - `ooxmlexport4` (testEmbeddedXlsx), `ooxmlexport5` (testContentTypeOLE, segfault), `ooxmlexport12`
    (testTdf122563): xuất .docx có đối tượng OLE nhúng làm bản train 008 *chưa sửa* abort (exit 134) với chính các tệp
    dữ liệu này. Bản có bản sửa abort y hệt. Mở tệp và xuất PDF vẫn bình thường. Đây là một lỗi riêng, nghiêm trọng (mất
    dữ liệu khi lưu .docx có bảng tính nhúng), cần mở phiếu riêng. Do suite dừng khi gặp crash, các test sau điểm crash
    trong 3 suite này chưa chạy.
  - `ooxmlexport10` (testDMLGroupShapeRunFonts) và `ooxmlexport14` (testTdf130814): sai phông Đông Á (MS Mincho → Arial,
    Arial Unicode MS → Candara). Tệp xuất của bản chưa sửa và bản đã sửa giống hệt từng byte (đều ghi
    `eastAsia="Candara"`), khớp với patch `hst-docx-east-asian-font-without-cjk-text`.
- Đè riêng `libsw_writerfilterlo.so` của bản dựng lên một bản giải nén riêng của deb train 008 (không có ký hiệu nào
  chưa phân giải):
  - Trang 30 của tài liệu thật hiển thị đủ chữ, bảng và hình (chỉ chạy trên máy dev).
  - Thứ tự toàn bộ hình trong tài liệu thật khớp LO 24.2. Chỉ còn tên ảnh bản địa hóa khác và một hình ở đầu tài liệu.
    Trước khi sửa, kết quả so sánh khác 92 dòng.
  - Tài liệu không có hộp văn bản (6 hình xếp `relativeHeight` lộn xộn, có và không có `behindDoc`): z-order trước và
    sau sửa giống hệt nhau.
  - Lưu .docx rồi mở lại, hai vòng: thứ tự được giữ, và relativeHeight xuất ra tăng dần đúng thứ tự.
  - Tệp đã được bản cũ (1.0.1/1.0.2) lưu lại vẫn giữ thứ tự sai, vì bản cũ đã ghi z-order sai vào relativeHeight. Bản
    sửa không tự chữa được những tệp này; người dùng cần làm cách khắc phục dưới đây một lần rồi lưu lại.

Ảnh trước/sau (trong `/data/hst-agents/fix-docx-shape-content-hidden/evidence/`):
- `linux-demo-before-after.png`: Linux, train 008 so với bản đã sửa (render qua PDF).
- `windows-demo-before-train008-rel101.png`: Windows HST4, PrintWindow, cả hai bản đều lỗi.
- `windows-render-modes-before.png`: 6 chế độ vẽ trên Windows, tất cả đều lỗi.
- Ảnh "sau" trên Windows cần MSI có bản sửa. Lệnh `build-queue.sh train add fix/docx-shape-content-hidden --platform
  both` bị hệ thống quyền của phiên chặn. Điều phối viên cần chạy lệnh này (nhánh đã push ở `07bc71fd` và đã qua test).

## Cách khắc phục gửi người dùng

> Trang "KIẾN THỨC TRỌNG TÂM" bị khung nền hồng che mất nội dung. Đây là lỗi của HST Office khi đọc tệp .docx có
> nhiều hộp văn bản; nội dung vẫn còn nguyên. Cách xử lý tạm thời:
> 1. Bấm chuột phải vào vùng nền hồng (khung bo tròn) để chọn nó.
> 2. Chọn **Sắp đặt → Hạ xuống dưới**.
> 3. Nội dung (chữ, bảng, hình nguyên tử) hiện lại. Bấm **Lưu** để giữ thứ tự mới; lần sau mở tệp sẽ hiển thị đúng.
>
> Bản cập nhật HST Office 1.0.2 sẽ sửa lỗi này.

(Đã kiểm chứng trên tài liệu thật bằng `.uno:SendToBack` với bản train 008: trang 30 hiển thị đủ nội dung.)

## Phòng ngừa

- Test mới chặn hồi quy. Nên gửi bản sửa lên upstream: lỗi vẫn còn trên master sau d615c8f532.
- Lỗ hổng hiện tại: không có kiểm tra hiển thị nào cho .docx nhiều hộp văn bản. Có thể thêm `hst-zorder-demo.docx`
  (tổng hợp) vào bộ kiểm tra runtime.

## Dọn dẹp

- HST4: chỉ dùng `D:\hst-test\docx-shape\` (có `.hst-owner`; một image `img-train008`). Image 1.0.1 dùng chỉ để đọc
  từ `D:\hst-test\er13\rel101`. Đã gỡ scheduled task còn sót và tiến trình cmd của tôi. Thư mục đã xóa sau khi kéo kết
  quả về (D: còn 28 GB trống). Không còn soffice nào của tôi.
- Máy dev: các soffice headless đều đã dừng. Tài liệu thật chỉ nằm trong `/data/hst-agents/chuong3-render/`, không
  tải lên đâu và không commit.

## Câu hỏi còn mở

1. Ảnh macOS là trang 1, không phải trang 30. Cần chủ sở hữu xác nhận trang 30 trên macOS (dự đoán là cũng lỗi).
2. Người dùng có lưu tệp bằng HST Office trước khi báo lỗi không? Nếu đã lưu, sau khi cập nhật vẫn phải làm bước khắc
   phục một lần.
3. Ảnh "sau" trên Windows còn chờ MSI của train (cần điều phối viên chạy `train add`).
4. Lỗi abort khi xuất .docx có OLE nhúng (có sẵn trong train 008): ai nhận?
