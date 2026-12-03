# HST PDF 1.0.5: xóa/xoay/sắp lại trang, lưu thành PDF, tạo PDF từ ảnh (báo cáo)

Ngày 02/12/2026. Nhánh `feat/hst-pdf-images-pages-1.0.5` (chưa merge, chưa đẩy lên main, không đổi VERSION). Thiết kế: [fullstack-261202-1315-hst-pdf-images-pages-design.md](fullstack-261202-1315-hst-pdf-images-pages-design.md).

## Kết quả

Cả hai việc đã làm xong và chạy được trên bản build thật (Linux). HST PDF giờ xóa, xoay, sắp lại trang, chèn trang trống, chèn ảnh thành trang, trích trang, hoàn tác/làm lại, và lưu lại thành PDF (ghi đè có hỏi, hoặc lưu bản sao). Có thêm "Tạo PDF từ ảnh" (chọn nhiều ảnh hoặc cả thư mục) cả trong HST PDF lẫn ở hộp thoại mở của HST PDF.

- **Cách làm:** một patch mới cuối series, `patches/libreoffice/hst-pdf-pages-images.patch`. Sửa trang dùng API của PDFium đã có trong bộ cài (cùng thư viện đang vẽ trang). Ảnh thành trang dùng bộ ghi PDF nhỏ tự viết: JPEG được nhúng nguyên byte, ảnh khác nén Flate không mất dữ liệu. Không thêm thư viện mới, nên giấy phép và `THIRD_PARTY_NOTICES.md` không đổi. PDFium được build thêm `fpdf_ppo` (vài chục KB) để có `FPDF_ImportPagesByIndex`.
- **Lưu:** Ctrl+S hoặc nút **Lưu** ghi `.pdf`, không bao giờ qua ODF. Lần đầu hỏi Ghi đè tệp / Lưu bản sao / Hủy. Tệp được ghi ra tệp tạm cùng thư mục, đọc lại, mở thử bằng PDFium (đúng số trang) rồi mới thay tệp cũ. Tệp chỉ đọc thì báo và gợi ý lưu bản sao. Đóng cửa sổ hoặc "Sửa tệp PDF" khi còn thay đổi thì hỏi Lưu / Không lưu / Hủy.
- **Tệp đã ký:** cảnh báo trước thao tác đầu tiên. Thay đổi được ghi gia tăng nên byte đã ký giữ nguyên, và chữ ký báo "đã bị thay đổi sau khi ký".
- **Tệp có mật khẩu:** giữ nguyên mã hóa, mật khẩu và quyền. Tệp cấm sửa trang thì hỏi mật khẩu quyền (3 lần).
- **Ảnh:** JPEG, PNG, BMP, TIFF, WebP, GIF. Xoay theo EXIF bằng ma trận vẽ, không đụng điểm ảnh. Nền trong suốt được giữ bằng SMask. Khổ trang: theo ảnh, A4 dọc, A4 ngang, A4 theo chiều ảnh, hoặc như trang đang chọn. Có lề và 4 mức chất lượng. Ảnh trên 100 megapixel hoặc tệp không đọc được bị bỏ qua và liệt kê lại cho người dùng. Ảnh được xử lý từng tấm một.
- **Trợ giúp F1:** `lam-viec-voi-pdf.html` có thêm mục 4 (sửa trang và lưu) và mục 5 (PDF từ ảnh). Mục HST Draw thành mục 6. Bản nháp ghi chú phát hành: `docs/releases/v1.0.5-hst-pdf-draft.md`.

## Kiểm thử

| Mức | Kết quả |
|---|---|
| CppUnit `CppunitTest_xmlsecurity_pdfsigning` (thêm `hstpdfedit.cxx`, 13 ca), build queue Linux `q261203-091725-b21e` | Đạt (cả 44 ca của target). Ghép 10 và 100 ảnh. JPEG nằm nguyên byte trong PDF. EXIF 1/3/6/8 được PDFium vẽ đúng góc, cả khi giữ nguyên lẫn khi nén lại. PNG có alpha. Xóa, di chuyển, xoay, chèn trang trống, chèn trang từ PDF khác, trích trang. 8 loại tệp mã hóa vẫn còn `/Encrypt` sau khi lưu, còn mật khẩu người dùng thì vẫn phải nhập. Bit quyền. Tệp đã ký: byte cũ là tiền tố, chữ ký thành "một phần tài liệu". Lịch sử 20 bước. Ghi an toàn: kiểm tra hỏng thì tệp gốc không đổi, tệp chỉ đọc bị từ chối. |
| Đỏ rồi xanh | Lần chạy `q261202-145818-a102` đỏ đúng một ca: tệp RC4-40 bit (R2) không có quyền sửa vẫn mở được để sửa, vì R2 luôn bật bit 9–12. Đã sửa cách đọc quyền theo revision, lần sau xanh. Các test patch Python (`test_pdf_pages_images_patch.py`, `test_pdf_open.py`) đều đỏ trên bản cũ rồi xanh. |
| Runtime Linux `tests/runtime/check-pdf-page-edit.py` (deb tham chiếu cộng overlay build) | Đạt 6/6. Tạo PDF từ 10 và 100 ảnh. Ảnh điện thoại EXIF 6 ra trang dọc, dấu ở góc phải trên. Xóa, di chuyển, xoay, chèn trống, chèn ảnh "như trang đang chọn", thay trang, hoàn tác/làm lại rồi Lưu ghi đè, ra 7 trang, trang 2 `rot 90`, không có tệp tạm sót lại. Trích 2 trang. Tệp AES-256 có mật khẩu người dùng sau khi lưu vẫn cần "mo". |
| Mở bằng trình đọc khác | `pdfinfo` và `pdftoppm` (poppler) cùng `pypdf` ở chế độ strict đọc đúng mọi tệp kết quả (số trang, `/Rotate`, mã hóa). Máy không có `qpdf`, nên script tự chạy `qpdf --check` khi nào có. |
| `gla11y` (xmlsec, cùng tham số với build) | 0 lỗi nặng. |
| Bộ unit Python đầy đủ (3399 ca) | 3 ca hỏng, không ca nào do nhánh này. Một ca thiếu icon theme ở đường dẫn pristine. Một ca đo thời gian (`test_citation_engine` 1,008 s so với ngưỡng 1 s). Một ca `test_pdf_open.test_the_hold_refuses_termination` hỏng khi chạy chung vì module khác thay stub `uno`, chạy riêng thì đạt (ca này đã có từ trước). |

## Ảnh nghiệm thu

Linux (Xvfb, giao diện sáng, plugin gen; 125 % bằng `SAL_FORCEDPI=120`) trong `plans/reports/assets/hst-pdf-images-pages/`:
`linux-100-1-trang-da-chon.png`, `linux-100-2-menu-trang.png`, `linux-100-3-tao-pdf-tu-anh.png`, `linux-100-4-hoi-luu.png` và bộ `linux-125-*` tương ứng. Các ảnh này cho thấy: chọn 2 trang, trang 2 đã xoay, nút Lưu sáng và thanh trạng thái ghi "Có thay đổi trang chưa lưu"; menu chuột phải trên ảnh thu nhỏ; hộp thoại "Tạo PDF từ ảnh"; câu hỏi "Lưu các thay đổi trang vào …" với Ghi đè tệp / Lưu bản sao / Hủy.

Windows trên **HST3** (MSI đầy đủ build queue `q261202-154221-228b`, commit `d10f9b06`; cài kiểu quản trị `msiexec /a` vào `D:\hst-test` để không đụng bản HST Office đã cài; giữ khóa `console-lock.txt` suốt lúc chạy). Script `tests/runtime/check-windows-pdf-page-edit.py` đạt 14/14 kiểm tra ở cả 100 % và 125 %. Tỉ lệ 125 % là tỉ lệ màn hình thật, đặt bằng `tests/runtime/r1auto/scaling.py` rồi trả về 100 % ngay sau khi chạy (tệp `dpi.txt` ghi `125 -> 1.25`, `100 -> 1.0`). Ảnh: `win-hst3-100-*.png`, `win-hst3-125-*.png`, kết quả `win-hst3-results-{100,125}.json`. Các ảnh cho thấy cùng bốn cảnh như trên Linux: menu trang mở bằng phím menu ngữ cảnh (Shift+F10) sau khi bấm vào ảnh thu nhỏ, hộp thoại "Tạo PDF từ ảnh" được mở qua dịch vụ `PdfFromImages` (chính đường `pdf_open.py` dùng), và câu hỏi Ghi đè tệp / Lưu bản sao / Hủy. Sau đó script lưu đè, xóa một trang, lưu lại rồi mở lại tệp, thấy còn 5 trang.

Lượt HST3 dùng MSI build trước hai bản sửa cuối (phím tắt trùng và chặn trích khi cấm sao chép). Ngày 03/12 tôi chụp lại trên **HST5**:

- **Bản build:** MSI mới từ đầu nhánh, build queue `q261203-091743-d623`, commit `042935ad`. Bản này có cả hai bản sửa và hộp xác nhận D1.
- **Khóa máy:** giữ bằng `tests/realwin/console_lock.py run`, mỗi tỉ lệ một đợt ngắn (khoảng 3 phút). HST3 đang bị `tester-rc105` giữ khóa, nên tôi chạy trên HST5.
- **Kết quả:** `check-windows-pdf-page-edit.py` đạt 19/19 kiểm tra ở 100 % và 19/19 ở 125 %. Tỉ lệ 125 % là tỉ lệ màn hình thật, đã trả về 100 % ngay sau khi chạy.
- **Ảnh và kết quả:** `win-hst5-100-*.png`, `win-hst5-125-*.png`, `win-hst5-results-{100,125}.json`. Thêm hai cảnh mới:
  - `5-hoi-trich`: tệp có bảo vệ nhưng cho sao chép, hộp "Cảnh báo" với Trích không mật khẩu / Lưu bản sao / Hủy (Hủy là mặc định). Bấm Hủy thì không ghi gì; khi đã xác nhận thì trích được 2 trang.
  - `6-cam-trich`: tệp cấm sao chép, HST PDF từ chối và không ghi tệp nào.
- **Phím tắt đã sửa:** menu trang ở ảnh `2-menu-trang` có mỗi mục một phím tắt riêng.

Thư mục thử trên HST3 và HST5 đã xóa, khóa đã trả.

## Việc chưa xong / lưu ý

- Bản Linux dùng để chạy runtime là deb `feat_light-default-1.0.5` cộng overlay `pdfium,xmlsecurity` của nhánh này. Overlay không có `services.rdb`, nên dịch vụ `PdfFromImages` (đường đi từ hộp thoại mở của HST PDF khi chọn ảnh) chưa chạy được trên Linux. Phần Python của đường này có unit test, còn phần C++ đã chạy được trên Windows với MSI đầy đủ (xem mục ảnh nghiệm thu).
- Trên Xvfb không có trình quản lý cửa sổ, cú nhấp chuột phải đầu tiên vào cửa sổ chưa được kích hoạt không mở menu. Sau một cú nhấp trái thì mở bình thường, và Shift+F10 cũng mở được. Đây là đặc điểm của Xvfb, không phải lỗi của tính năng.
- Trang trích ra là một tài liệu PDF mới nên không có mật khẩu. Tệp không cho phép sao chép nội dung (bit quyền 5) thì HST PDF từ chối trích và gợi ý "Lưu bản sao", vì bản sao vẫn giữ bảo vệ. Mở bằng mật khẩu chủ thì vẫn trích được. Tệp có bảo vệ mà cho phép sao chép thì HST PDF hỏi trước khi ghi: **Trích không mật khẩu** / **Lưu bản sao** / **Hủy** (mặc định Hủy). Bản thiết kế và trợ giúp F1 đều đã ghi rõ.
- Sửa thêm một lỗi có từ trước: hộp nhập mật khẩu của HST PDF (khi mở tệp, khi nhập mật khẩu quyền lúc ký) đòi tối thiểu 5 ký tự, nên tệp PDF có mật khẩu ngắn không mở được. Nay nhận từ 1 ký tự. Trình xem cũng nhận mật khẩu truyền kèm lúc mở (`Password` trong MediaDescriptor).

## Quyết định của chủ dự án (03/12/2026)

- **D1, làm trong 1.0.5:** trước khi trích trang từ tệp có bảo vệ (mật khẩu hoặc quyền) mà vẫn cho phép sao chép, HST PDF hiện hộp xác nhận (Việt/Anh) nói rõ tệp mới không có mật khẩu, kèm gợi ý "Lưu bản sao" để giữ bảo vệ. Hộp xác nhận hiện trước hộp chọn nơi lưu, và chưa có gì được ghi. Lệnh dispatch `HSTPdfExtractPages` nhận `Unprotected=true` cho trường hợp script đã tự xác nhận. Bài kiểm:
  - CppUnit `testExtractionNeedsCopyPermission`, dùng mẫu mới `hst-encrypted-no-copy` (AES-128, cho sửa trang nhưng cấm sao chép, mật khẩu chủ "chu");
  - `isEncrypted()` được kiểm trên 8 loại tệp mã hóa và trên tệp thường;
  - test Python `test_extraction_guards_the_protection` kiểm thứ tự: chặn, rồi hỏi, rồi mới chọn tệp và ghi. Test này đỏ trên patch cũ, xanh trên patch mới;
  - cảnh 5 và 6 của `check-windows-pdf-page-edit.py`.
- **D2:** giữ nút **Lưu** luôn hiện, mờ khi chưa có thay đổi (như hiện tại, không đổi mã).
- **D3:** gộp/tách PDF dời sang 1.0.6.

## Kế hoạch 1.0.6 (HST PDF)

- **Gộp:** lệnh "Chèn tệp PDF" (trước/sau trang chọn, đầu/cuối) trên nút công cụ và menu trang, dùng `PdfPageEditor::insertPagesFrom` đã có. Tệp nguồn có mật khẩu thì hỏi mật khẩu. Tệp nguồn cấm sao chép thì từ chối, giống luật trích trang.
- **Tách:** "Tách tệp" theo mỗi N trang, theo khoảng trang, hoặc mỗi trang một tệp. Tên tệp theo mẫu "<tên> - trang a-b". Tệp có bảo vệ dùng cùng hộp xác nhận D1.
- **Kiểm thử:** CppUnit cho gộp tệp mã hóa, tệp đã ký (ghi gia tăng) và tách 100 trang; ảnh nghiệm thu Windows ở 100 % và 125 %; cập nhật trợ giúp F1.

## Câu hỏi còn mở

Không còn câu hỏi nào: cả ba câu đã được chủ dự án trả lời (xem mục Quyết định).
