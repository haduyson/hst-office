# Sửa lỗi: trên Windows, lưu mẫu DOTX, XLTX, POTX ra đuôi .dotm, .xltm, .potm (chặn phát hành 1.0.5)

Status: DONE

Nhánh `fix/template-save-ooxml-ext-1.0.5`, tách từ `origin/rc/1.0.5-test` @ de0e7fe0. Đã đẩy lên origin, chưa gộp vào rc, không đổi VERSION.

## Nguyên nhân gốc

- Ở panel Tệp tin ▸ Lưu thành, nút Duyệt và thao tác bấm đúp vào định dạng đều đi qua `SaveAsFormatHdl` (trong `hstbackstagewindow.cxx`).
- Hàm này đưa vào hộp lưu **toàn bộ** wildcard của bộ lọc: `aDialog.AddFilter(UIName, pFilter->GetWildcard().getGlob())`.
  - Ba bộ lọc mẫu OOXML đều có hai đuôi:
    - "MS Word 2007 XML Template" là `*.dotx;*.dotm`.
    - "Calc MS Excel 2007 XML Template" là `*.xltx;*.xltm`.
    - "Impress MS PowerPoint 2007 XML Template" là `*.potx;*.potm`.
  - Nguồn: `filter/source/config/fragments/types/*Template*.xcu`.
- Hộp lưu Windows (`fpicker/source/win32/VistaFilePickerImpl.cxx`, `impl_sta_setFiltersOnDialog`) bật chế độ tự thêm đuôi.
  - Nó lấy đuôi mặc định bằng `wcsrchr(pszSpec, '.')`, tức đuôi sau dấu chấm **cuối cùng** của mẫu lọc. Kết quả là `dotm`, `xltm`, `potm`.
  - Tên người dùng gõ không có đuôi nên bị thêm đuôi đó.
  - Nội dung tệp vẫn là DOTX/XLTX/POTX, vì `FilterName` vẫn là bộ lọc mẫu thường.
  - Tệp .dotm không hiện ở trang Mới, Trình quản lý mẫu và Start Center ▸ Từ mẫu…. Tệp .xltm và .potm thì vẫn hiện, nhưng sai đuôi.
- Đối chứng:
  - F12 (hộp Lưu thành chung) đúng, vì khi đổi kiểu tệp, `impl_SetDefaultExtension` lấy đuôi **đầu tiên**.
  - GTK và hộp lưu nội bộ của LibreOffice lấy đuôi đầu tiên, nên Linux không lỗi.
- Cùng cơ chế này cũng làm sai cả .doc (`doc;wps`, ra .wps), .xls (`…;et`, ra .et) và .ppt (`ppt;dps`, ra .dps) khi đi qua đường Duyệt/bấm đúp trên Windows. Tôi không kiểm các định dạng này trên máy. Bản sửa chữa luôn chúng vì dùng chung một chỗ.

## Kết quả trên Windows HST4, trước và sau

Cách kiểm: script `tests/runtime/check-windows-template-save-ext.py` chạy trong phiên console qua `remote.py ui`. Hồ sơ mới được gieo sẵn (tắt chào đón, Mẹo, kiểm cập nhật, phục hồi).
- Panel được điều khiển bằng UITest.
- Hộp lưu Windows: gõ tên bằng WM_CHAR vào chính ô "Tên tệp" (id 1001) của hộp, rồi gửi IDOK (tương đương Enter).
  - Lý do: cổng SendInput chặn cửa sổ lớp `#32770`.
  - Tin nhắn chỉ gửi tới HWND đã kiểm là của soffice.bin mà script tự khởi động.
- Ảnh chụp bằng PrintWindow, chỉ cửa sổ soffice.
- Không bấm Gửi báo lỗi.

| Ca | **Trước**: rc3 `D:\hst-test\inst-6dd865ed` | **Sau**: MSI của nhánh |
|---|---|---|
| Writer ▸ Mẫu DOTX ▸ Duyệt | `Mau win dotx.dotm`; không có ở trang Mới và Trình quản lý mẫu | `Mau win dotx.dotx`; có ở trang Mới và Trình quản lý mẫu |
| Writer ▸ Mẫu DOTX ▸ bấm đúp (Enter trên dòng) | `….dotm`; không hiện | `….dotx`; hiện |
| Sheets ▸ Mẫu XLTX ▸ Duyệt / bấm đúp | `….xltm` (hiện, nhưng sai đuôi) | `….xltx`; hiện |
| Slides ▸ Mẫu POTX ▸ Duyệt | `….potm` | `….potx`; hiện |
| Writer ▸ Mẫu DOTX, gõ tên có ".dotm" | `Mau win go dotm.dotm`; không hiện | `Mau win go dotm.dotx`; hiện |
| Trình quản lý mẫu ▸ "Mẫu của tôi" (cũng là hộp mà Start Center ▸ Từ mẫu… mở, đều `.uno:NewDoc`) | Chỉ có 3 tệp .xltm/.potm; thiếu cả 3 tệp .dotm | Đủ 6 mẫu, tất cả đuôi chuẩn |
| Tổng | 30 đạt, 18 hỏng (đúng lỗi tester báo) | **48/48 đạt** |

Ở cả hai bản, hộp lưu chỉ có một kiểu tệp ("Mẫu Word 2007", "Mẫu Excel 2007", "Mẫu PowerPoint 2007–365").

- Bằng chứng: `/home/office/plans/reports/assets/template-save-ooxml-ext-105/`
  - `win-before/` và `win-after/`: `results.json`, `check.log`, ảnh `NN-*.png`.
  - Ví dụ: `win-after/03-writer-browse-after-save.png` có tiêu đề "Mau win dotx.dotx — HST Writer"; `win-after/25-templates-dialog.png` là Trình quản lý mẫu.
- **MSI** (job `q261204-223019-292b`, hst5, nhánh @ d091979e):
  - Đường dẫn: `/data/hst-build-queue/out/q261204-223019-292b/HSTOffice_1.0.5-beta.1_Win_x86-64_en-US_vi.msi`
  - SHA-256: `e3f25db29cb0e1782a0f3251cc37e390d2b6702a1ca040eb053a4c5720f297a1`. Tôi đã kiểm lại trên HST4 trước khi tạo ảnh quản trị (`msiexec /a`).

## Bản sửa

Commit `d091979e` **sửa trực tiếp `patches/libreoffice/hst-template-save-visible.patch`** (patch chưa phát hành, vị trí 627 trong series). Không có patch mới và không đổi patch nào khác. Patch áp với fuzz 0 lên trạng thái series 1..626.

- `hstbackstagedata.cxx/.hxx` có thêm hai hàm:
  - `GetSaveDialogPattern(wildcard)` trả về mẫu lọc đầu tiên (đuôi chuẩn), ví dụ `*.dotx` từ `*.dotx;*.dotm`.
  - `GetCanonicalSaveURL(url, wildcard)` đổi URL có đuôi "anh em" của cùng bộ lọc (không phân biệt hoa thường) sang đuôi chuẩn. Các URL khác giữ nguyên.
- `hstbackstagewindow.cxx`, hàm `SaveAsFormatHdl`, là đường chung của Duyệt và bấm đúp:
  - Hộp lưu chỉ nhận **một** mẫu lọc, là đuôi chuẩn, nên Windows đặt đuôi mặc định là .dotx/.xltx/.potx.
  - Với định dạng mẫu (`IsOwnTemplateFormat`), URL trả về được đưa qua `GetCanonicalSaveURL`. Vì vậy tên gõ kèm .dotm/.xltm/.potm vẫn ra đuôi chuẩn.
  - Định dạng tài liệu thường giữ đúng tên người dùng gõ.
- "Lưu dạng mẫu" (`.uno:SaveAsTemplate`) không đi qua hộp lưu nên không đổi. Kiểm tự động trên Linux vẫn đạt ca này.
- Phần mô tả đầu patch đã ghi thêm nguyên nhân và hai hàm mới.

## Kiểm thử

- **CppUnit** `CppunitTest_sfx2_hst_backstage_templates` (job Linux `q261204-222112-bc3f`, `--modules Library_merged`):
  - Test mới `testSaveDialogOffersCanonicalExtension` **đạt**. Test này dùng bộ lọc thật DOTX/XLTX/POTX/OTT/DOCX/DOC/XLS/PPT và kiểm:
    - mẫu lọc là đuôi đầu tiên;
    - `.dotm`/`.DOTM`/`.wps`/`.et`/`.dps` đổi sang đuôi chuẩn;
    - không đuôi, `.pdf`, wildcard rỗng hay `*.*` và URL hỏng giữ nguyên.
  - Kết quả chạy: 5 test, 1 hỏng. Test hỏng là `testSavedTemplateIsListed` (`regions: 0`), đã hỏng sẵn từ trước (giống baseline `q261204-160906-c9cf`), không liên quan.
- **Runtime Linux** `tests/runtime/check-template-save-visible.py`, mở rộng trong commit `ba610443`:
  - Thêm ca .potx, ca bấm đúp (Enter trên dòng định dạng) và ca gõ tên kèm .dotm/.potm.
  - Kiểm **tên tệp thực trên đĩa** và URL của tài liệu.
  - Chạy trên Xvfb :174 với .deb rc3 (`q261204-182820-aa19`) cộng overlay của nhánh: **98/98 đạt**.
  - Đối chứng trên .deb rc3 không có overlay: 6 hỏng. Lý do: ở rc3, tên gõ kèm .dotm/.potm được lưu thành .dotm/.potm, và mẫu .dotm không hiện.
  - Log: `assets/template-save-ooxml-ext-105/linux-after/check.log` và `linux-before/check.log`.
- **Runtime Windows**: script mới `tests/runtime/check-windows-template-save-ext.py` (commit `ba610443`, sửa thêm ở `d3419340`); kết quả ở bảng trên.

## Ghi chú hành vi

- Trên hộp lưu nội bộ của HST (Linux), gõ "X.dotm" thì được `X.dotm.dotx`: hộp nối đuôi .dotx vì .dotm không còn trong mẫu lọc. Hộp lưu Windows cho ra `X.dotx`. Cả hai đều là DOTX hợp lệ, không bao giờ ra .dotm.
- `GetCanonicalSaveURL` đổi đuôi mà không hỏi lại. Nếu người dùng gõ "X.dotm" trong khi đã có "X.dotx", tệp "X.dotx" bị ghi đè mà không có câu hỏi ghi đè, vì hộp lưu chỉ hỏi cho "X.dotm". Trường hợp này rất hiếm, tôi chấp nhận và ghi lại ở đây.

## Tài nguyên đã dùng và dọn dẹp

- Build: 1 lượt Linux (`--modules Library_merged` + CppUnit) và 1 lượt Windows MSI (slot hst5). Không build thêm.
- HST4:
  - Trước khi chạy: phiên console kiemtra, không có khóa, không có soffice.
  - Giữ khóa `C:\hst-test\console-lock.txt` (`fullstack-tpl-ext-105`) từ 22:25 tới khi nhả (RELEASED).
  - Có hai lượt chạy bị treo do lỗi của script. Tôi chỉ dừng đúng các tiến trình có dòng lệnh chứa `tplext`.
  - Đã xóa `D:\hst-test\tplext` (MSI, ảnh quản trị `inst-d091979e`, hồ sơ) và `C:\hst-test\tplext`. Không còn soffice. Giữ nguyên `D:\hst-test\inst-6dd865ed`.
- Không đụng HST1, HST3, HST5 (HST5 chỉ chạy build qua hàng đợi).
- Linux: đã dừng Xvfb :174 và xóa `/data/hst-agents/tplext105` cùng cây nhỏ trong scratchpad. Worktree `/home/wt/tpl-ext-105` được gỡ sau khi đẩy nhánh.

## Commit trên nhánh

- `d091979e` fix(templates): sửa `patches/libreoffice/hst-template-save-visible.patch`, thêm ca kiểm Linux.
- `ba610443` test(templates): kiểm Linux (tên tệp trên đĩa) và script kiểm Windows mới.
- `d3419340` test(templates): sửa script Windows cho hộp lưu Vista (ô tên id 1001, chạy thao tác panel trong luồng riêng).

## Câu hỏi còn mở

1. Có cần kiểm thêm trên Windows các định dạng .doc/.xls/.ppt qua đường Duyệt không? Theo mã nguồn, trước bản sửa chúng ra .wps/.et/.dps; bản sửa này chữa luôn nhưng tôi chưa chạy thử.
2. Ca gõ "X.dotm" ghi đè "X.dotx" có sẵn mà không hỏi: có cần thêm câu hỏi ghi đè không, hay chấp nhận như hiện nay?
3. MSI này là bản thử của nhánh. Bản giao QA vẫn phải build lại từ rc sau khi gộp.
