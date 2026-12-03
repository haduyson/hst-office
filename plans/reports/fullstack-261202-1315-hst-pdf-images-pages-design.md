# HST PDF 1.0.5: tạo PDF từ ảnh, chèn ảnh, xoá/xoay/sắp lại trang và lưu PDF (thiết kế)

Ngày 02/12/2026. Phạm vi do chủ dự án duyệt (plan 261202-1125, Nhóm 5). Làm theo thứ tự: thao tác trang + lưu PDF trước, ảnh sau.

## HST PDF 1.0.x được dựng bằng gì

- Trình xem riêng trong tiến trình HST Office (không phải Draw): `xmlsecurity/source/hstpdf/` (frame loader UNO, cửa sổ `InterimItemWindow` từ `hstpdfviewer.ui`), vẽ trang bằng **PDFium** đi kèm LibreOffice (`external/pdfium`, thư viện chia sẻ `pdfium`, BSD-3/Apache-2.0, đã ghi trong giấy phép của bộ cài). Ký số bằng `vcl::filter::PDFDocument` + NSS/CryptoAPI. Mở tệp: `pdf_open.py` (Windows/Linux), launcher riêng trên macOS.
- Trong bộ cài **không có** poppler (chỉ `xpdfimport` cho Draw khi bật poppler), pikepdf, qpdf hay lopdf. PDFium có sẵn đủ API sửa trang: `FPDFPage_Delete`, `FPDF_MovePages`, `FPDFPage_SetRotation`, `FPDFPage_New`, `FPDF_ImportPagesByIndex`, `FPDF_SaveAsCopy` (đầy đủ hoặc gia tăng, giữ bộ mã hoá gốc).
- Không thêm thư viện mới: không có thay đổi giấy phép, không đổi kích thước bộ cài đáng kể; `THIRD_PARTY_NOTICES.md` không cần mục mới (PDFium, zlib, libjpeg-turbo, libpng, libtiff, libwebp đều đã có).

## Đối chiếu với HST PDF bản Rust (1.1.x, chỉ đọc UX)

- Có thao tác trang: Xoay trái/phải, Xoá trang, Chèn trang trống, Chèn từ tệp, Trích trang (Gộp/Tách dời sang 1.0.6); Hoàn tác Ctrl+Z, Làm lại Ctrl+Y/Ctrl+Shift+Z (tối đa 20 bước, 512 MiB); tệp đã ký: hỏi xác nhận, ghi gia tăng nên chữ ký báo "có thay đổi sau khi ký"; tệp bị cấm sửa thì từ chối kèm lý do.
- Chưa có "tạo PDF từ ảnh" (chỉ có kế hoạch). Chèn ảnh ở bản Rust là đặt ảnh lên trang, khác với yêu cầu ở đây (ảnh thành trang mới).
- 1.0.5 dùng cùng nhãn và cùng quy tắc (tên lệnh, 20 bước/512 MiB, cảnh báo chữ ký, ghi gia tăng cho tệp đã ký) để hai bản không lệch nhau. Không chép mã.

## Mô-đun (một patch mới cuối series: `hst-pdf-pages-images.patch`)

| Tệp | Việc |
|---|---|
| `hstpdf/pdfpageedit.{hxx,cxx}` | Lõi sửa trang trên byte PDF bằng API C của PDFium: mở (có mật khẩu), quyền sửa, xoá/xoay/di chuyển/chèn trang trống/nhập trang từ PDF khác, trích trang ra tệp mới, lưu đầy đủ hoặc gia tăng. Không có giao diện. |
| `hstpdf/pdfimagepages.{hxx,cxx}` | Ảnh → PDF: đọc đầu JPEG (kích thước, số kênh, EXIF Orientation 1–8, DPI, Adobe CMYK), nhúng JPEG nguyên byte (DCTDecode, không nén lại); ảnh khác giải mã bằng `GraphicFilter` (PNG, BMP, TIFF, WebP, GIF) rồi nén Flate không mất (ảnh xám → DeviceGray, kênh alpha → SMask); chế độ nén: hạ độ phân giải theo khổ đặt trên trang và nén JPEG. Xoay EXIF bằng ma trận vẽ, không xoay điểm ảnh. Bộ ghi PDF tối giản ghi thẳng ra luồng, mỗi lúc chỉ giữ một ảnh. |
| `hstpdf/pdfsafesave.{hxx,cxx}` | Ghi an toàn: ghi ra tệp tạm cùng thư mục, `sync`, đọc lại và mở bằng PDFium (đúng số trang), rồi thay tệp bằng `osl::File::replace`; nếu tệp bị khoá không đổi tên được: sao lưu bản cũ, ghi đè, kiểm tra, lỗi thì chép lại bản cũ. Không bao giờ để tệp gốc dở dang. |
| `hstpdf/pdfedithistory.hxx` | Hoàn tác/làm lại bằng ảnh chụp byte: 20 bước, tổng 512 MiB (giữ ít nhất 1 bước), vị trí "đã lưu" để biết tài liệu có thay đổi chưa. |
| `hstpdf/pdfimagesdialog.{hxx,cxx}` + `hstpdfimages.ui` | Hộp thoại "Tạo PDF từ ảnh" / "Chèn ảnh": danh sách (thêm ảnh, thêm thư mục, lên/xuống, kéo thả, bỏ khỏi danh sách, sắp theo tên tự nhiên), khổ trang (Theo ảnh, A4 dọc, A4 ngang, A4 tự xoay theo ảnh, khi chèn có thêm "Như trang đang chọn"), lề (mm), chất lượng; khi chèn: vị trí (trước/sau trang đang chọn, đầu, cuối, thay trang đang chọn). |
| `pdfpageview.*` | Dải thu nhỏ: chọn nhiều trang (Ctrl/Shift, Ctrl+A), kéo thả sắp lại (vạch chèn, tự cuộn), menu chuột phải, phím Delete. |
| `pdfviewerwindow.*`, `hstpdfviewer.ui`, `hstpdfpagemenu.ui` | Thanh công cụ nhỏ trên dải thu nhỏ (Xoay trái, Xoay phải, Xoá, Thêm ▾), nút **Lưu**, lệnh `.uno:HSTPdf…` cho mọi thao tác (dùng cho nút, phím và kiểm thử), hỏi lưu khi đóng, cảnh báo chữ ký, quyền tệp mã hoá. |
| `pdfviewercontroller.cxx` | `suspend()` hỏi lưu thay đổi; dịch vụ `org.hasontech.comp.PdfFromImages` (cho `pdf_open.py` khi người dùng chọn ảnh lúc mở HST PDF). |
| `pdf_open.py` | Hộp thoại mở nhận cả ảnh: chọn ảnh → hộp thoại "Tạo PDF từ ảnh". |

## Lưu

- **Lưu** (Ctrl+S, nút Lưu): lần đầu trong phiên hỏi "Ghi đè tệp gốc" / "Lưu bản sao…" / "Huỷ". Ghi ra `.pdf`, không bao giờ chuyển sang ODF.
- **Lưu bản sao…** (Ctrl+Shift+S, như trước): ghi nội dung hiện tại (kể cả thay đổi chưa lưu) sang tệp khác; cửa sổ vẫn ở tệp đang sửa (giống "Lưu bản sao" của Microsoft 365).
- Đóng cửa sổ, "Sửa tệp PDF" (HST Draw) khi còn thay đổi: hỏi Lưu / Không lưu / Huỷ.
- Tệp có chữ ký số: trước thao tác đầu tiên cảnh báo rõ: lưu sẽ thêm bản sửa sau bản đã ký, chữ ký sẽ được báo là "tài liệu đã bị thay đổi sau khi ký" (các trang bị xoá vẫn nằm trong bản đã ký). Ghi **gia tăng** (byte gốc giữ nguyên ở đầu tệp).
- Tệp mã hoá: lưu giữ nguyên bộ mã hoá, mật khẩu và quyền (PDFium ghi lại bằng bộ xử lý bảo mật gốc). Tệp cấm sắp xếp/sửa: báo lý do, cho nhập mật khẩu quyền (3 lần) như khi ký.
- Trích trang: tệp mới không mã hoá (PDFium không tạo được bộ mã hoá cho tài liệu mới), nên tệp cấm sao chép nội dung (bit quyền 5, trừ khi mở bằng mật khẩu chủ) thì từ chối trích và gợi ý "Lưu bản sao" (giữ bảo vệ); ghi rõ trong trợ giúp.

## Giới hạn bộ nhớ

- Lịch sử hoàn tác: 20 bước, 512 MiB.
- Ảnh: giải mã từng ảnh một; ảnh lớn hơn 100 megapixel không giải mã (JPEG vẫn nhúng nguyên byte; định dạng khác bị bỏ qua kèm danh sách lỗi); tạo PDF ghi thẳng ra tệp tạm.
- Trang khổ "theo ảnh" tối đa 200 inch một cạnh (giới hạn của PDF).

## Kiểm thử

- CppUnit (`CppunitTest_xmlsecurity_pdfsigning`, tệp mới `hstpdfedit.cxx`): ghép 10 và 100 ảnh (đếm trang, JPEG nhúng nguyên byte), EXIF 6/8/3 (vẽ lại bằng PDFium, góc màu đúng chỗ, trang dọc/ngang đúng), PNG có alpha, xoá/sắp lại/xoay/chèn trống/chèn ảnh/thay trang, tệp mã hoá RC4/AES-128/AES-256/mật khẩu người dùng (lưu rồi mở lại vẫn cần mật khẩu), tệp đã ký (ghi gia tăng, byte gốc giữ nguyên, chữ ký báo một phần), lịch sử 20 bước, ghi an toàn (tệp gốc không đổi khi tệp tạm hỏng).
- Runtime (`tests/runtime/check-pdf-page-edit.py`): lệnh `.uno:HSTPdf…` trên bản build thật, kết quả kiểm bằng `pdfinfo`/`pdftoppm` (poppler) và `qpdf --check` nếu có.
- Ảnh nghiệm thu: HST5/HST3, sáng, 100 % và 125 %.

## Patch lõi

Chỉ một patch mới `hst-pdf-pages-images.patch` cuối `series`: `xmlsecurity` (mã, `.ui`, chuỗi, test, makefile: thêm `pdfium` vào externals của thư viện `xmlsecurity`), `external/pdfium/Library_pdfium.mk` (build thêm `fpdfsdk/fpdf_ppo` cho `FPDF_ImportPagesByIndex`; bản LibreOffice gốc không build tệp này dù đã build các lớp xuất trang nó dùng), `translations/source/vi/xmlsecurity/messages.po`, `xmlsecurity/util/xmlsecurity.component`. Không sửa vcl, sfx2, sd.

## Rủi ro

- Ghi gia tăng của PDFium chép lại mọi đối tượng đã nạp (tệp đã ký lớn thêm). Chấp nhận: đúng chuẩn và giữ chữ ký.
- JPEG CMYK của Photoshop (Adobe APP14) đảo màu: nhận diện và đặt `/Decode`.
- Thêm nút "Lưu" làm thanh công cụ rộng hơn: nút nằm trong nhóm thu gọn thành biểu tượng khi cửa sổ hẹp.
