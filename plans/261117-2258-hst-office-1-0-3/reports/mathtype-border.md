# Công thức MathType bị viền (mathtype-border, 21/11/2026)

Báo cáo của chủ dự án (21/11): "Công thức MathType trong văn bản hiện có viền bao quanh; bỏ viền." Ảnh của chủ
dự án: `/home/img/hinh1.png` (chỉ đọc tại chỗ, không sao chép).
Thư mục làm việc: `/data/hst-agents/mathtype-border/`. Nhánh `fix/mathtype-border-1.0.3`, worktree đã gỡ.

## Kết luận
- **Viền không nằm trong tài liệu.** Đó là đường "ranh giới" (Xem › Ranh giới văn bản, `.uno:ShowBoundaries`) mà
  Writer vẽ quanh **mọi** khung fly trên màn hình: ảnh, đối tượng OLE (MathType, Equation 3.0, công thức HST), trừ
  biểu đồ. Mã: `SwLayoutFrame::PaintSubsidiaryLines` trong `sw/source/core/layout/paintfrm.cxx`. Màu là
  `SectionBoundColor` (xám nhạt 192,192,192), dày 1 điểm ảnh. Bật khi `ShowBoundaries` và `SectionBoundaries`
  cùng bật; cả hai mặc định đều bật.
- Đây là hành vi gốc của LibreOffice, **không phải lỗi mới của 1.0.3** và không nằm trong bản vá nào của equation-103.
  HST 1.0.2 và LibreOffice 24.2 thường đều hiện viền này. Word không vẽ viền quanh ảnh hay công thức.
- Khung hình "Hình 1 / Hình 2" (câu 21b) **cùng nguyên nhân**, không phải một phần của ảnh.

## Bằng chứng
1. Ảnh của chủ dự án: viền quanh công thức (ví dụ AF) và viền quanh khung hình đều đúng 1 điểm ảnh, RGB(192,192,192).
2. rc/1.0.3 b1b94421 (.deb q261120-093423-73bd), Linux gtk3, s002.docx, 100 %: mọi công thức MathType và hình đồ thị
   đều có hộp xám cùng màu 192. Ảnh: `shots/before-rc-linux-s002-100.png`.
3. Tắt `.uno:ShowBoundaries` thì mọi hộp biến mất, cả quanh ảnh: `shots/proof-rc-linux-s002-100-noboundaries.png`.
4. Xuất PDF không có hộp nào, nên đường này chỉ vẽ trên màn hình, không in, không xuất.
5. HST 1.0.2 (`shots/compare-102-linux-s002-100.png`) và LibreOffice 24.2.7
   (`shots/compare-lo242-linux-s002-100.png`) đều có cùng hộp.
6. Không đặt mã nào của HST ghi đè cấu hình ranh giới (đã tìm `SectionBoundaries`, `ShowBoundaries` trong repo).

Các giả thuyết đã loại trừ:
- Viền khung/kiểu OLE, hoặc nét `v:shape` (stroke) nhập từ Word: tệp docx không có nét viền; PDF không có viền.
- Khung ảnh thay thế, hoặc khung "chỗ giữ đối tượng" khi thiếu ảnh xem trước: ảnh xem trước có đủ (WMF). Hộp vẫn
  hiện quanh ảnh thường (không phải OLE), và tắt ranh giới thì hộp mất.
- Khung chọn/khung sửa: hộp hiện cả khi không chọn đối tượng nào.
- Ranh giới văn bản / cài đặt hiển thị: đúng là nguyên nhân (mục 3 ở trên).

## Sửa
Bản vá mới `patches/libreoffice/hst-writer-mathtype-no-border.patch`, đặt ngay sau
`hst-sw-ole-vector-preview-screen.patch` trong `series`. Phạm vi rộng đã được S0 duyệt (21/11): khung fly chứa ảnh
hoặc đối tượng nhúng (mọi OLE) không còn đường ranh giới. Như vậy là mở rộng ngoại lệ biểu đồ có sẵn của gốc
(#i102950#). Giữ nguyên: ranh giới của khung văn bản, vùng (section) và bảng; viền đặt thật trong tài liệu;
tay nắm khi chọn đối tượng; ảnh/công thức khi in và khi xuất PDF.
- Móc vào tệp LibreOffice (6 dòng):
  - `sw/source/core/layout/paintfrm.cxx`: +1 include, +3 dòng (gọi hàm và trả về sớm trong
    `SwLayoutFrame::PaintSubsidiaryLines`; một chỗ này phủ cả hai đường vẽ: khung tự vẽ và trang làm mới);
  - `sw/Library_sw.mk`: +1;
  - `sw/CppunitTest_sw_core_view.mk`: +2 (tệp test, `comphelper`).
- Tệp HST mới (`LicenseRef-HST-Proprietary`):
  - `sw/source/core/hst/objectboundary.cxx` (22 dòng);
  - `sw/source/core/inc/hstobjectboundary.hxx` (22 dòng);
  - test `sw/qa/core/hst/objectboundarypaint.cxx` (khoảng 370 dòng; makefile test thêm `comphelper`);
  - dữ liệu test `sw/qa/core/hst/data/hst-mathtype-object-boundary.rtf`.
- Patch fuzz 0: `partial-tree` (`--fuzz=0`) chạy cả series trên mọi tệp bản vá đụng tới, gồm `paintfrm.cxx`
  (`hst-page-border-art`), `Library_sw.mk` (16 bản vá) và makefile test: tất cả áp sạch.
  - `apply-patches.sh --check` trên cây "pristine" dừng ở `hst-start-center-banner.patch`, vì cây đó thiếu
    `translations/`. Series rc nguyên bản cũng dừng đúng chỗ đó, nên không liên quan bản vá này.
- Không đụng tệp phím tắt (accelerator) và không đụng bản vá equation-103.

## Test (đỏ/xanh)
`CppunitTest_sw_core_view`, `HstObjectBoundaryPaintTest` (3 ca). Cách test:
- tô từng trang qua `SwXTextDocument::paintTile` lên VirtualDevice ở 100 %, LOK chỉ bật trong lúc tô (không bật thì
  `DLPrePaint2` chuyển nét vẽ sang bộ đệm của cửa sổ soạn ẩn);
- gom mọi khung fly: của trang, và của từng khung bên dưới (công thức nằm trong dòng, ảnh trong khung văn bản);
- đo tỉ lệ điểm ảnh màu ranh giới dọc viền vùng in của từng khung, sai số ±1 điểm ảnh.
- Dữ liệu:
  - tệp RTF HST: đề kiểm tra tiếng Việt, 5 công thức Equation.DSMT4 (4 trong dòng, 1 đổi sang neo theo đoạn), một
    hình, một khung văn bản chứa ảnh; tải trọng OLE lấy từ fixture gốc `fdo78906.docx`, không có dữ liệu người dùng;
  - `fdo78906.docx` (MathType, DOCX), `tdf79553_lineNumbers.doc` (Equation 3.0, DOC).
- Kiểm tra:
  - mỗi trang có chữ (đã thật sự tô);
  - khung văn bản **vẫn** có ranh giới (đối chứng dương);
  - không công thức hay ảnh nào có ranh giới; tối thiểu 5, 1 và 1 công thức được đo;
  - viền thật của hình (đen, 1 pt, đặt qua API) vẫn được vẽ.
- Lịch sử job, mọi lần hỏng đều do **test**, không do bản sửa:
  - 20f8/5946: lỗi biên dịch test;
  - b8c7/f8ab: phần tô đi vào cửa sổ ẩn, đối chứng = 0 (đối chứng đã bắt được lỗi bộ kiểm);
  - 04e3 (d776ba5e, xanh duy nhất S0 cho phép): phần tô đã đúng; đối chứng khung văn bản ĐẠT, mọi khung đo được
    không có ranh giới; còn hỏng vì đếm thiếu công thức (khung dạng ký tự không nằm trong `GetSortedObjs` của trang).
    Đã sửa ở c1df772a, rồi siết dung sai ở 480ce3cd. **Chưa build lại** (luật gom build 21/11 06:45): chờ đợt của S0.
- `sw_core_layout` **ĐẠT** (20f8, b8c7).
- Đợt batch-02 (q261121-071648-5edb, 480ce3cd): đỏ hỏng đúng kiểu ("boundary line around"). Xanh chỉ còn hỏng
  `figure border, share 0.5`. **Do dung sai test, không phải mất viền.** Đã chụp tệp test kèm viền 1 pt đặt bằng API,
  giống trong test, trên gói rc (73bd) và gói batch-02 (2780):
  - bản sửa: viền đủ 4 cạnh; mỗi cạnh khử răng cưa qua 2 điểm ảnh, điểm tối nhất có độ sáng 45/60/34/51;
  - cạnh phải và cạnh dưới nằm lệch vào trong tới 2 điểm ảnh so với mép vùng khung, nên dải ±1 chỉ bắt được 2/4 cạnh;
  - **ở bản gốc, đường ranh giới xám (192) đè lên điểm ảnh trong của chính viền người dùng** ở cạnh trên, dưới và
    trái. Bản sửa còn trả lại viền đó nguyên vẹn.
  - Ảnh: `shots/border-base.png`, `shots/border-fix.png`.
  - Sửa test (5cc3819c): kiểm viền thật dùng dải ±3 điểm ảnh (hình có lề trắng), ranh giới vẫn ±1.
  - Kiểm nhanh (S0 cho phép một job, build đầy đủ `--no-package`): q261121-091347-81d5 (5cc3819c): `CppunitTest_sw_core_view` **ĐẠT** (5 test, gồm 3 test mới).

- `sw_tiledrendering`: 4 lỗi có sẵn, không do bản sửa. Nền afce (commit đỏ = rc + test, không có bản sửa) hỏng đúng 4
  test đó, cùng loại assertion: testPilcrowRedlining, testPrintDarkModeChart, testSwitchingChartToDarkMode,
  testTdf43244_SpacesOnMargin.

## Ảnh (100 %, Linux gtk3 Xvfb; rc .deb so với cùng .deb cộng overlay sw của bản sửa q261121-054441-20f8)
Thư mục `/data/hst-agents/mathtype-border/shots/`:
- **Ảnh đặt cạnh nhau:** `sbs-s002-before-after-100.png` (đề thật s002.docx, chạy chữ có MathType và hình).
- `sbs-fixture-docx-before-after-100.png` (tệp test docx: công thức trong dòng, công thức neo, hình, hình có viền
  thật (giữ), khung văn bản (giữ ranh giới) chứa ảnh (hết hộp)).
- `sbs-s035doc-before-after-100.png` (.doc thật s035).
- `after-fix-linux-s002-selected-100.png`: tay nắm khi chọn công thức vẫn còn.
- Impress (`tdf169088.pptx`, MathType có viền đỏ riêng): `before-rc-linux-impress.png` và
  `after-fix-linux-impress.png` giống nhau; viền đỏ của chính tệp vẫn còn. Bản sửa chỉ nằm trong `libswlo`;
  Calc/Impress vẽ OLE qua svx, không đi qua đoạn mã này.
- PDF: s002 (11 trang), s035.doc (19 trang) và tệp test xuất bằng rc và bằng bản sửa **giống nhau từng điểm ảnh**.
- Windows (HST3/HST5): chưa chụp. Đường mã giống hệt mọi nền tảng, và ảnh của chủ dự án (Windows) có cùng
  màu và độ dày. Chờ gói MSI của đợt gom build (luật 21/11 06:45).

## Nhánh và commit
- `fix/mathtype-border-1.0.3` @**5cc3819c** (bản sửa 36704fc7 cộng các lần sửa test). Đã push.
- Đỏ: `fix/mathtype-border-1.0.3-red` @**d66638b9** (cùng test, bỏ 3 dòng móc trong `paintfrm.cxx`). Đã push.
- Gốc từ rc/1.0.3 b1b94421. Không đụng rc/1.0.3 hay main.

## Câu hỏi còn mở
- Người dùng muốn thấy lại phạm vi ảnh/công thức thì vẫn có tay nắm khi chọn. Không còn cách nào bật lại đường
  ranh giới riêng cho ảnh/OLE; đây là quyết định phạm vi đã được S0 duyệt.

Status: DONE_WITH_CONCERNS (READY FOR BATCH, batch-05)
Summary: Viền xám là đường "ranh giới văn bản" Writer chỉ vẽ trên màn hình quanh khung ảnh và OLE (có sẵn từ
LibreOffice gốc, có cả ở 1.0.2), không phải viền trong tài liệu; khung "Hình 1/Hình 2" cùng nguyên nhân.
hst-writer-mathtype-no-border.patch bỏ đường này cho khung ảnh và đối tượng; khung văn bản, vùng, bảng, viền thật,
tay nắm chọn, in và PDF giữ nguyên. Xanh 5cc3819c ĐẠT (81d5); đỏ hỏng đúng kiểu ở batch-02. Lỗi "figure border" của
batch-02 là do dung sai test (đã chứng minh bằng điểm ảnh): bản sửa vẽ đủ viền, còn bản gốc thì để đường ranh giới đè
lên viền.
Concerns/Blockers: (1) Đỏ d66638b9 chỉ khác test, cần chạy lại trong batch-05, phải hỏng với "boundary line around".
(2) Chưa chụp Windows: chờ MSI của đợt. (3) sw_tiledrendering có 4 lỗi sẵn có trên nền, ngoài phạm vi.
