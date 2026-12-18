# Draw/Impress "Chèn trang từ tệp": sửa lỗi "Không thể nạp tệp tin này" (1.0.5)

**Kết quả:** đã sửa và kiểm trên bản build Linux thật. Nhánh `fix/draw-insert-page-from-file-1.0.5` (tách từ
`origin/rc/1.0.5-test` a36fab3f, commit dce6f9d4 + e519cf49, đã đẩy, chưa gộp rc). Bản build Linux đã sửa
(q261204-084655-c095) qua đủ 22/22 kiểm tra: Draw và Impress chèn đủ 3 trang từ .odg, .odp, .pptx, .pdf, .fodg, và lệnh
macro có tham số FileName cũng chạy. Trên bản build gốc, cùng bài kiểm đó hỏng PDF và .fodg ở cả hai mô-đun, và lệnh
macro làm sập HST Office.

**Không có MSI của nhánh này:** lượt build Windows (q261204-084700-2a25, HST5) đã bị hủy giữa chừng theo yêu cầu của
điều phối viên (mỗi lần chỉ chạy một lượt build nặng; MSI sẽ build chung sau khi gộp rc lần hai). Không có đường dẫn
MSI hay SHA-256 để báo. Bản .deb đã sửa:
`/data/hst-build-queue/out/q261204-084655-c095/HSTOffice_1.0.5-beta.1_Linux_x86-64.deb`, SHA-256
`55ed1d49e28f4e424a4ec319091383b17fbce1a250061a4e8e9fe7dc4d81d591`.

## Tái hiện trước khi sửa (bản build rc a36fab3f)

| Môi trường | .odg | .odp | .pptx | .pdf | .fodg | Macro FileName |
|---|---|---|---|---|---|---|
| Linux .deb q261204-030542-a33c, gen/Xvfb, bấm nút trên ribbon | được | được | được | hiện thông báo | — | sập (SIGABRT) |
| Linux .deb, kiểm tự động (svp + UITest) | được | được | được | hiện thông báo | hiện thông báo | sập |
| Windows HST3, 1.0.5 đã cài (hộp thoại chọn tệp của HST qua UITest) | được | được | được | hiện thông báo | — | — |

- Thông báo là "Cảnh báo: Không thể nạp tệp tin này.", bằng tiếng Việt trên cả Linux và Windows. Chuỗi gốc
  `STR_READ_DATA_ERROR` ("The file could not be loaded!") của LibreOffice đã có bản dịch tiếng Việt từ upstream, nên
  không cần sửa gì về dịch thuật. Thông báo chỉ ra tiếng Anh khi giao diện đặt tiếng Anh.
- Lần chạy đầu trên HST3 bằng SendKeys vào hộp thoại chọn tệp của Windows không gõ được chữ nào, nên không dùng để kết
  luận. Lần chạy sau đi qua UITest với hộp thoại chọn tệp của HST và cho kết quả như bảng trên.

## Nguyên nhân gốc

`sd/source/ui/func/fuinsfil.cxx`, hàm `FuInsertFile::DoExecute`, dòng 263 của 26.8.3.1:

```cpp
if( xMedium->IsStorage() || ( xMedium->GetInStream() && SotStorage::IsStorageFile( xMedium->GetInStream() ) ) )
{   if ( service == PresentationDocument || service == DrawingDocument ) -> InsSDDinDrMode/InsSDDinOlMode
```

- Tệp chỉ được đưa sang hộp chọn trang khi là gói zip hoặc OLE (.odg, .odp, .pptx, .ppt).
- PDF (bộ lọc `draw_pdf_import`, dịch vụ DrawingDocument) và .fodg/.fodp là tệp thường, nên rơi vào nhánh text/RTF/HTML.
  Tên bộ lọc không khớp nhánh đó, `bInserted` vẫn là false, và hiện thông báo lỗi ở dòng 308.
- Phần nạp tài liệu nguồn phía sau (`SdDrawDocument::OpenBookmarkDoc`, `drawdoc3.cxx:204`) vốn nhận được mọi bộ lọc
  Draw/Impress, PDF cũng được. Chỉ có điều kiện kiểm tra ở trên chặn lại.
- Lỗi thứ hai, ở dòng 241–243: khi macro gọi `.uno:ImportFromFile` kèm `FileName`, tham số đó nằm ở `ID_VAL_DUMMY1`
  (theo `sdraw.sdi:1540`). Code lại đọc `ID_VAL_DUMMY0`, chỗ mà thao tác kéo thả trong `sdview4.cxx:497` dùng. Kết quả là
  con trỏ null bị dùng và HST Office sập.

Không có patch HST nào đụng tới `fuinsfil.cxx`, `drawdoc3.cxx`, `sdtreelb.cxx` hay `inspagob.cxx`; danh sách bộ lọc và
khâu nhận dạng loại tệp vẫn đúng (PDF được nhận là `draw_pdf_import`). Vì vậy đây là lỗi của chính LibreOffice 26.8.3.1:
mã nguồn của tệp này giống hệt bản tarball gốc, nên LibreOffice gốc cũng báo lỗi như vậy. Tôi chỉ so mã nguồn, không chạy
thử bản LibreOffice gốc. Trường hợp chủ dự án gặp gần như chắc chắn là chèn trang từ một tệp PDF, cách dùng phổ biến
nhất của HST Draw. Riêng .odg, .odp và .pptx thì vẫn chạy được trên cả hai hệ điều hành.

## Cách sửa

Patch mới `patches/libreoffice/hst-draw-insert-page-from-file-fix.patch`, nối vào cuối `series`; không sửa patch cũ.

- Mọi tệp có bộ lọc mở ra bản vẽ hoặc bản trình chiếu (PDF, .fodg, .fodp, các định dạng nhập khác của Draw) đều được
  đưa sang hộp chọn trang. Nếu tệp vẫn không đọc được, `OpenBookmarkDoc` báo lỗi như trước.
- Nhánh text/RTF/HTML vẫn giữ điều kiện "không phải gói", để .docx, .odt, .xlsx vẫn hiện thông báo thay vì bị đọc như
  văn bản thô.
- Phần đọc tham số nhận cả hai kiểu: `ID_VAL_DUMMY0/1` khi kéo thả tệp, `ID_VAL_DUMMY1/2` khi macro truyền
  FileName/FilterName. Nếu không có tên tệp thì hộp thoại chọn tệp hiện lên, không còn sập.
- Không đổi chuỗi giao diện và không đụng tệp .ui, nên không cần gla11y hay sửa l10n.

## Kiểm thử

- Thêm bài kiểm mới `tests/runtime/check-draw-insert-page-from-file.py` (160 dòng). Bài này chạy plugin svp với dịch vụ
  UITest và hộp thoại thật. HST Office tự tạo tệp nguồn 3 trang, rồi bài kiểm gửi lệnh giống nút trên ribbon, gõ tên tệp,
  bấm OK ở hộp chọn trang (nếu hỏi co giãn thì trả lời "Không"), và kiểm số trang bằng 1 + 3. Có thêm một ca macro dùng
  FileName.
  - Bản gốc: 5 lỗi (PDF và .fodg ở cả hai mô-đun, macro sập).
  - Bản đã sửa: tất cả đều đạt.
- Unit test chạy bằng `python3 -m unittest`: `test_patch_series_complete`, `test_license_policy`,
  `test_apply_patches_check`, `test_build_queue_patch_lint` đều đạt. `check-authored-lines` đạt. Patch áp vào cây
  26.8.3.1 gốc với `--fuzz=0`.
- Bản build có áp patch (log q261204-084655-c095 có dòng của patch này).
- Windows: chỉ tái hiện lỗi trên HST3 với bản gốc, có giữ khóa console qua `console_lock.py`. Chưa kiểm được trên
  Windows sau khi sửa vì không có MSI. Đoạn mã đã sửa dùng chung cho mọi hệ điều hành và không phụ thuộc hộp thoại
  chọn tệp của Windows.

## Dọn dẹp

Đã xóa worktree `/home/wt/draw-insert-page-105`. Trên HST3, đã xóa `C:\hst-test\dip105` và tắt soffice của phiên thử;
khóa console đã nhả (FREE). Đã tắt Xvfb :97 và soffice trên cổng 2097 mà tôi khởi động. Không đụng main hay VERSION,
không gộp rc, không đụng nhánh diag/*.

## Câu hỏi còn mở

1. Cần kiểm lại trên Windows (HST3, chèn từ PDF và .fodg) khi có MSI build chung sau lần gộp rc thứ hai. Chạy
   `tests/runtime/check-draw-insert-page-from-file.py` hoặc thao tác tay đều được.
2. Ngoài lề: tab Trang của ribbon Draw ghi nút đầu là "Trang chiếu mới", nhưng trong Draw nên là "Trang mới". Tôi chưa
   sửa vì nằm ngoài phạm vi. Có muốn làm một mục riêng không?
