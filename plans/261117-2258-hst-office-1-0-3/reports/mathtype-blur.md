# Công thức MathType bị mờ khi mở (mathblur-103, cập nhật 19/11/2026 19:25)

Báo cáo người dùng: "file Word toán gõ công thức bằng MathType, mở ra thành ảnh và bị mờ". Chưa có tệp/OS/phiên bản
của người dùng; tái hiện bằng corpus `/data/hst-agents/equation-103/corpus/` (bản sao riêng).
Thư mục tạm: `/data/hst-agents/mathblur-103/` (repo, cây vá cục bộ, ảnh Word), scratch `.../scratchpad/mb/`.

## Kết luận
- "Thành ảnh": đúng thiết kế (máy không có MathType thì hiện ảnh thay thế; chuyển bằng "Chuyển công thức").
- **"Mờ": lỗi của HST, đã tìm ra gốc và sửa.** Trên màn hình, Writer vẽ ảnh thay thế của đối tượng OLE bằng
  `Graphic::Draw` (`sw/source/core/doc/notxtfrm.cxx`, `ImplPaintPictureBitmap`). Ảnh MathType là WMF, HST giữ dạng
  `VectorGraphicData` (kiểu `GraphicType::Bitmap`), nên `ImpGraphic::draw` gọi `updateBitmapFromVectorGraphic`:
  raster WMF thành bitmap (drawinglayer `convertToBitmap`, dựng lại kênh alpha) rồi dán bitmap, không vẽ vector.
  Nét chữ xám, mảnh, nhòe. In/PDF đã là vector từ trước (`hst-sw-ole-vector-preview-pdf.patch` chỉ áp cho máy in/PDF).
- Word vẽ WMF bằng vector nên nét đậm, sắc.

## Bằng chứng
Cùng một WMF, cùng cỡ, cùng dòng: chèn ảnh thay thế của chính đối tượng thành ảnh Writer (ảnh vẽ bằng primitive) ngay
cạnh đối tượng OLE (khoảng lề trái đánh dấu bản ảnh). Chỉ số: tỉ lệ điểm ảnh nửa tông trong số điểm mực (thấp = sắc;
chữ thường cùng phông ≈ 0,31). s002.docx, "Câu 6", `y = −x³ + 3x² + 1`:

| Máy | Zoom | Ảnh (primitive) | OLE (Graphic::Draw) |
|---|---|---|---|
| HST5 Windows 11, 96 DPI, 1.0.2 và 1.0.3 (004) giống hệt | 100 / 150 / 200 % | 0,562 / 0,451 / 0,404 | 0,638 / 0,531 / 0,599 |
| Linux Xvfb, gtk3, 1.0.3 (004) | 100 / 150 / 200 % | 0,771 / 0,578 / 0,414 | 0,722 / 0,618 / 0,559 |

- **Word 2021** (HST4, 96 DPI, cùng đoạn, zoom 200 %): 0,442, tức ngang đường primitive (0,404), khác xa OLE raster
  (0,599). Ảnh so sánh phóng 3×: `/data/hst-agents/mathblur-103/evidence/s002-cau6-200pct-word-vs-hst-x3.png`
  (Word | HST 1.0.3 OLE | cùng WMF vẽ bằng primitive). Ảnh gốc của Word: `/data/hst-agents/mathblur-103/word-ref/out/`.
- Linux plugin `gen`: đường raster làm mất hẳn chữ (chỉ còn gạch phân số, căn), PDF vẫn đủ.
- 1.0.2 = 1.0.3 (cùng đường vẽ). PDF xuất: công thức là chữ vector (s002: 21 ảnh cho 146 công thức = ảnh thật).

## Đã loại trừ (task 2)
- Dữ liệu thay thế: 13 tệp .docx, mọi đối tượng `Equation.DSMT4` có ảnh WMF (≈2305 đơn vị/inch, vector), không có
  PNG dự phòng, không có `\2OlePres` trong `.bin`. Vài WMF 96 đơn vị/inch (1–2/tệp) không phải công thức MathType.
- Tỉ lệ/cắt: cỡ hiển thị / cỡ gốc WMF trung vị 1,00 (s037: 0,94–1,06), 0 đối tượng bị cắt.
- Hi-DPI Windows: HST5 cố định 96 DPI (không đổi cài đặt máy). Zoom 200 % có cùng mật độ điểm với màn hình 200 %;
  ở đó chênh lệch lớn nhất (0,599 so với 0,404). Bitmap dựng theo `LogicToPixel` của thiết bị nên màn hình scale
  không làm tệ hơn bản chất, nhưng lỗi nhòe nhìn rõ nhất ở mật độ cao.
- Slides/Sheets/Draw: không bị. Đối tượng OLE vẽ qua `SdrOleContentPrimitive2D` → `GraphicPrimitive2D` (vector).
  Kiểm tra Slides bằng `sd/qa/unit/data/pptx/tdf169088.pptx` (MathType + WMF): OLE và ảnh cạnh nhau đều sắc.

## Sửa (task 3)
Nhánh `fix/mathtype-blur-1.0.3` (đầu 5dcc06e2) từ `origin/feat/lo-26.8.3.1@5c696fa9`; đỏ ở nhánh riêng
`fix/mathtype-blur-1.0.3-red` (447106b0 = cùng test, không có bản sửa).
- Bản vá mới `hst-sw-ole-vector-preview-screen.patch`, ngay sau `hst-sw-ole-vector-preview-pdf.patch` trong series.
- Móc trong tệp LibreOffice: `notxtfrm.cxx` +4 dòng (3 dòng móc + 1 include), bỏ 15 dòng khối inline cũ chỉ-in/PDF;
  `Library_sw.mk` +1; `CppunitTest_sw_core_view.mk` +1. Tổng móc: 6 dòng thêm.
- Tệp HST mới (`LicenseRef-HST-Proprietary`), 149 dòng: `sw/source/core/hst/olereplacementpaint.cxx` (37),
  `sw/source/core/inc/hstolereplacementpaint.hxx` (33): ảnh thay thế dạng vector vẽ bằng primitive cho màn hình,
  in, PDF; test `sw/qa/core/hst/olepreviewpaint.cxx` (79), dùng fixture của LibreOffice
  `sw/qa/core/data/ooxml/pass/fdo78906.docx` (MathType + WMF, không chép dữ liệu người dùng).
- `apply-patches` fuzz 0 trên base và chồng lên series `feat/hst-equation-1.0.3@73b738e7` (đã báo equation-103,
  không trùng tệp).

## Build
- Linux q261119-121741-a6bd (9102c8a5): sw biên dịch được (móc + tệp HST), `ooxmlexport12` và `ww8export` **đạt**.
  `sw_core_view` lỗi biên dịch ở chính test mới (thiếu `#include <cntfrm.hxx>`). Đã sửa c3c45c23.
- c3c45c23, q261119-132920-2e58: test **sai do harness**. `SwViewShell::Paint` chỉ vẽ khi
  `GetWin()->IsVisible()`; cửa sổ CppUnit không hiện nên không vẽ gì (0 điểm mực), bản sửa không liên quan. Graphic
  đã được nạp trước khi vẽ (test gọi `GetGraphic()` và kiểm `getVectorGraphicData()`).
- Test mới vẽ qua `SfxObjectShell::GetPreviewBitmap()` → `SwViewShell::PrtOle2` lên VirtualDevice thường (không
  metafile, không máy in), chạy được khi không có cửa sổ. Kiểm: trang (fixture chỉ có công thức) có > 50 điểm mực, và
  `GetBitmapRef()` của graphic giữ nguyên cỡ (đường cũ để lại bitmap raster cỡ vùng vẽ).
- **Xanh: 5dcc06e2** (`fix/mathtype-blur-1.0.3`), q261119-141022-6afa: `sw_core_view` **ĐẠT** (1 pass, 0 fail, 15:01).
  Nhánh đã merge `feat/lo-26.8.3.1` (e35b1353, không force-push), đầu 88e7e4f9, đã `train add --platform both
  --test CppunitTest_sw_core_view`. Đã báo integrator a8e7cd8a.
- **Đỏ: 447106b0** (`fix/mathtype-blur-1.0.3-red` = cùng test, không có bản sửa), q261119-141024-9d86, ưu tiên 0
  (theo S0). **Điều kiện của S0: đỏ phải chạy và FAIL trước khi ký RC tối nay; nếu đỏ PASS thì test không chứng minh
  gì và phải làm lại.**
- Windows MSI q261119-121802-a354 (9102c8a5, mã sản phẩm giống c3c45c23): có, đã giải nén trên HST5.
- Linux overlay a6bd áp lên 1.0.3: ở 200 % bản OLE giờ bằng bản ảnh (0,425 so với 0,414; trước 0,559).

## Xác minh trên máy thật (HST5, Windows 11, 96 DPI, 13:52–13:58)
MSI bản sửa (giải nén admin, hồ sơ riêng) so với 1.0.3 train 004, s002 "Câu 6", chỉ số nửa tông của OLE:

| Zoom | 1.0.3 | Bản sửa | Ảnh cùng WMF | Word 2021 |
|---|---|---|---|---|
| 100 % | 0,638 | **0,484** | 0,562 | |
| 150 % | 0,531 | **0,427** | 0,451 | |
| 200 % | 0,599 | **0,404** | 0,404 | 0,442 |

- Số trang không đổi (s002: 11, s035.doc: 19); PDF giống nhau (s002 15 ảnh, s035 2 ảnh; công thức là vector).
- Ảnh: `/data/hst-agents/mathblur-103/evidence/s002-cau6-200pct-word-103-fix-x3.png` (Word | 1.0.3 | bản sửa),
  ảnh cửa sổ `win-103-z200-window.png`, `win-fix-z200-window.png`.

## Đường đã chuyển (task 4)
Đo lại 15:10–15:18 trên overlay equation q261119-125930-109b (3b69d975) áp lên bản sao 1.0.3, Python `hst_office`
lấy cùng commit; Linux gtk3, lệnh `org.hst.office.vi:ConvertFormulas`. Lần đo đầu (bản `ref103new` cũ) ở dưới.

| Tệp | Trang trước → sau | Đối tượng | Chiều cao Math so với ảnh MathType (tổng / trung vị mm100) | Rộng | Thời gian |
|---|---|---|---|---|---|
| s002.docx | 11 → 11 | 146 → Math | −12 % / 617 → 522 | −9 % | < 30 s |
| s035.doc | 19 → **18** | 79 → Math, 1 OLE khác giữ | −19 % / 594 → 510 | −8 % | 16 s |
| s037.docx | 48 → **46** | 1032 → Math | −9 % / 503 → 471 | −1 % | < 6 phút |

- Lỗi công thức nhỏ xíu đã hết: công thức nhỏ nhất sau khi chuyển cao 4,1–4,7 mm, không cái nào dưới 3 mm. Công thức là
  Math (vector), sắc.
- **Cổng S0 "đã chuyển = cùng số trang": s035 và s037 vẫn KHÔNG đạt.** Gốc: hộp Math thấp hơn hộp ảnh MathType cùng
  cỡ chữ (khoảng trống trên/dưới của MathType). `formula_size.py` ghi rõ điều này là cố ý (khớp cỡ chữ, không khớp
  hộp). Dòng có công thức thấp đi nên ngắt trang dời sớm hơn (s035 từ trang 11, s037 từ trang 3). Đây không phải lỗi
  tỉ lệ; equation-103 xác nhận là hành vi đã quyết ("baseline của Math, không w:position"), chờ S0 quyết cổng có
  áp cho tài liệu đã chuyển không. Đã báo equation-103 (a11409712758479e3), là chủ bộ chuyển, kèm dữ liệu từng đối tượng:
  `/data/hst-agents/mathblur-103/evidence/geom/` (driver `convert-geom.py`).
- Lần đầu (`ref103new`, trước các bản sửa cỡ): 11→11, 19→18, 48→46, nhiều công thức ngắn nội dòng nhỏ xíu. Gốc:
  emfio đặt WMF dưới 1 inch thành 1 inch. equation-103 đã sửa (01dbf9e1, 78e3bd3b, 4566f62d). Ảnh/PDF: `.../converted/`.

## Hiệu năng (yêu cầu S0)
s037.docx (48 trang, 1032 công thức), Linux gtk3 Xvfb. Bản 1.0.3 (train 004) so với cùng bản cộng overlay sw của bản
sửa (q261119-121741-a6bd, 9102c8a5). Mỗi bên 3 lần chạy xen kẽ, lấy min từng trang. Máy dùng chung nên số đo dao động
tới 2,5×; min theo trang là chỉ số ổn định nhất.

| Zoom | Vẽ lại cả trang (trung vị) | Tổng 48 trang | Cuộn hết tài liệu (lần đầu / lần hai) |
|---|---|---|---|
| 100 % | 28,7 → 32,1 ms (+14 %, ≈ 3 ms/trang) | 1374 → 1568 ms | 4,58 → 5,11 s / 2,92 → 2,92 s |
| 200 % | 27,8 → 26,9 ms (−5 %) | 1331 → 1261 ms | 3,10 → 2,55 s / 2,84 → 2,68 s |

- Dưới ngưỡng 20 % nên không thêm cache. Phần tốn thêm ở 100 % là vẽ glyph thật thay vì dán bitmap đã cache. Dãy
  primitive của WMF đã được `VectorGraphicData` giữ sẵn, nên cache "dãy primitive mỗi đối tượng" không giảm được
  phần này. Cache bitmap thì chính là nguyên nhân mờ.
- Lưu ý: overlay dựng trên base 5c696fa9, còn train 004 có thể khác vài thay đổi sw khác (không liên quan vẽ OLE).
- Proxy trước đó (đổi OLE thành ảnh cùng WMF, 5+5 lần): +20 % ở 100 %, −4 % ở 200 %.

## Thanh gợi ý MathType (task 5 → chủ dự án quyết 15:22, đã làm)
`feat/mathtype-hintbar-1.0.3` @9b678ff1, xanh q261119-183341-14da (`sw_uibase_uiview`), integrator đưa vào vòng ~20:00.
- "Tài liệu có N công thức MathType. Chuyển sang công thức HST để sửa được?" [Chuyển công thức] [Đóng] (có chuỗi en).
  Nút gọi `org.hst.office.vi:ConvertFormulas` (của equation-103). Không bao giờ tự chuyển. Móc: `view.cxx` +4 dòng.
- Nhận diện: CLSID gốc 0002CE03 của luồng OLE, đọc bằng `cloneStreamElement` (đối tượng giữ luồng mở nên
  `openStreamElement` ném lỗi; `getClassID()` trên Linux toàn 0). Đếm trên Idle, 32 đối tượng mỗi lượt.
- Bỏ qua: tải ẩn (--convert-to/--print-to, trộn thư, script/API), chỉ đọc, xem trước, nhúng, LOK; mỗi tài liệu 1 lần.
- s037 (1032 công thức): đếm liền một khối 554 ms (gdb) → tách Idle, ≈17 ms/lượt; RSS đỉnh +≈2 MB (485→486–488).
- Chạy thật Linux, s002: thanh báo 146; bấm chuyển → 147 Math sau 5,2 s. Ảnh: `evidence/hintbar-s002-linux-*.png`.

## Cảnh báo tệp rất lớn (S0, ngoài phạm vi ban đầu)
`feat/large-doc-warning-1.0.3` @23eb29af từ `rc/1.0.3`, xanh q261119-190331-7424 (`sw_uibase_docvw`); vòng Start Center.
- .docx/.doc/.odt > 100 MB, cùng luật bỏ qua; hiện khi mở xong (không trước khi tải). Test hạ ngưỡng bằng biến môi
  trường `HST_LARGE_DOCUMENT_BYTES`. Chạy thật 200 MB: `evidence/large-doc-warning-200mb-linux.png` ("191 MB").

## Còn mở
- Đỏ (ưu tiên 34, phải FAIL): mờ q261119-182247-44a9, thanh gợi ý q261119-182232-d8cb, tệp lớn q261119-183715-6ead.
- Cổng số trang cho tài liệu đã chuyển (s035 −1, s037 −2): chờ S0 quyết.
- Hi-DPI thật chưa thử (HST5 96 DPI; zoom 200 % thay thế). Không có PDF Word (ExportAsFixedFormat treo trên HST4).
- Chưa có tệp/OS của người dùng. Vẽ chậm +14 % ở zoom 100 % (dưới ngưỡng 20 %).

Status: DONE_WITH_CONCERNS (3 nhánh xanh; còn 3 job đỏ và cổng số trang ở trên).
