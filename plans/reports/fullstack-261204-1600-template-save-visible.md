# Lỗi f (chặn 1.0.5): mẫu tự lưu không hiện trong phần Mẫu và không thấy "Mẫu của tôi"

Ngày 04/12/2026. Bản kiểm: rc `ff83b766` (.deb q261204-133110-e1ac), Linux, Xvfb, giao diện thật (plugin `gen`), hồ sơ sạch.
Nhánh `fix/template-save-visible-1.0.5` (293fff19, đã đẩy, chưa gộp vào rc, VERSION giữ nguyên).
Patch mới được nối vào cuối `series`: `hst-template-save-visible.patch`. Không sửa patch cũ nào.

## Nguyên nhân gốc (đã chứng minh bằng giao diện thật)

Có bốn lỗi chồng lên nhau, cộng thêm một chỗ giao diện thiếu. Số dòng tính theo cây slot đã áp `series` của rc.

1. **Nút "Duyệt" bỏ qua định dạng đã chọn.** Đây là nguyên nhân chính.
   - Ở `sfx2/source/backstage/hstbackstagewindow.cxx:1684-1685`, nút `saveasbrowse` chỉ gọi `.uno:SaveAs` trần.
   - Cách chủ dự án làm: bấm chọn "Mẫu DOTX (.dotx)" hoặc "Mẫu văn bản ODF (.ott)", rồi bấm "Duyệt". Hộp lưu mở ra với kiểu "Word 2007 (.docx)" và ở thư mục Tài liệu (Linux là `/root`).
   - Kết quả là tệp được lưu thành .docx ở thư mục tài liệu, không có mẫu nào được tạo.
   - Patch cũ `hst-backstage-save-as-template.patch` chỉ nối định dạng mẫu vào trường hợp **bấm đúp** (`FormatActivatedHdl`). Vì vậy test đơn vị đạt nhưng người dùng vẫn gặp lỗi.
   - Ảnh: `before-manual/10-saveas-ott-selected.png` → `11-saveas-ott-dialog.png`; `21-dotx-selected.png` → `22-dotx-browse-dialog.png`.
2. **Thư mục mẫu người dùng không tồn tại ở hồ sơ mới.**
   - `TemplatePathUser` / `Template_writable` = `$(userurl)/template`, trên Linux là `<hồ sơ>/user/template`. Hồ sơ mới không có thư mục này, kể cả sau khi đã mở Trình quản lý mẫu.
   - `SaveAsFormatHdl` (`hstbackstagewindow.cxx:1834-1836`) gọi `SetDisplayFolder` vào thư mục không tồn tại. Kết quả: kể cả khi bấm đúp, hộp lưu mở ở "/" với tên tệp "root".
   - Ảnh: `before-manual/12-saveas-ott-doubleclick.png`. Tạo tay thư mục rồi thử lại thì hộp mở đúng chỗ (`13-...folder-exists.png`).
3. **Trang "Mới" của backstage chỉ đọc danh sách mẫu một lần cho mỗi cửa sổ.**
   - Cờ `m_bNewPageInitialized` nằm ở `hstbackstagewindow.cxx:765-769`.
   - Mẫu lưu xong không hiện trong cửa sổ đó, kể cả sau khi Trình quản lý mẫu đã thấy nó. Chỉ một cửa sổ mới mới thấy.
   - Ảnh: `15/16/18/19-*` (không có MauODF), `17-tplmgr-after-ott.png` (Trình quản lý mẫu có), `20-new-window-new-page-top.png` (cửa sổ mới có), `25-same-window-new-page-after-dotx.png` (MauDOTX vắng).
4. **Hộp "Lưu thành mẫu…" (`.uno:SaveAsTemplate`) chọn sẵn phân loại "Không".**
   - Với lựa chọn này nút Lưu bị khóa cho tới khi người dùng chọn phân loại. Đây là hành vi gốc của upstream, ở `sfx2/source/doc/saveastemplatedlg.cxx` `SetCategoryLBEntries` → `select(0)`, và `SelectCategoryHdl`.
   - Ảnh: `26/27-*`. Chọn "Mẫu của tôi" thì lưu được (`28-*`).
5. **"Mẫu của tôi" không bị patch HST nào xóa, đổi tên hay ẩn.** Tôi đã kiểm `hst-templates-hst-only.patch` (chỉ bỏ mẫu mẫu tiếng Anh), các patch BHXH và `hst-template-search-group-name.patch`.
   - Trình quản lý mẫu luôn có "Mẫu của tôi" trong ô phân loại (`03-tplmgr-categories-before.png`).
   - Trang "Mới" của backstage là danh sách phẳng, chỉ hiện nhóm khi nhóm có mẫu. Đã thế còn có lỗi 1–3 nên không bao giờ có mẫu nào, và chủ dự án "không thấy Mẫu của tôi ở đâu hết".
   - Start Center ("Tài liệu mới" ▸ "Từ mẫu…") mở Trình quản lý mẫu, nên đường này cũng chịu lỗi 1–2.

## Cách sửa (`hst-template-save-visible.patch`)

- **`hstbackstagewindow.cxx`:**
  - "Duyệt" lưu theo định dạng đang chọn, giống bấm đúp (hàm chung `SaveAsFormat`). Nếu không có định dạng nào được chọn thì vẫn gọi `.uno:SaveAs` như cũ.
  - Trang Mới đọc lại danh sách mỗi lần hiện (`FillNewPage`).
  - Bấm vào dòng gợi ý của nhóm "Mẫu của tôi" khi nhóm rỗng sẽ mở trang Lưu thành.
- **`hstbackstagedata.cxx`:**
  - `GetUserTemplateFolder()` tạo thư mục mẫu nếu chưa có. Nếu không tạo được, hàm trả về rỗng và hộp lưu quay về thư mục tài liệu.
  - `GetTemplateList()` đưa "Mẫu của tôi" lên đầu. Khi nhóm rỗng, dòng đầu là "Chưa có mẫu nào: Lưu thành ▸ chọn một định dạng mẫu để thêm mẫu vào đây" (thêm `GetMyTemplatesGroupName()`).
- **`saveastemplatedlg.cxx`:** chọn sẵn "Mẫu của tôi", nên chỉ cần gõ tên là nút Lưu dùng được.
- **Chuỗi mới:** `STR_HST_BS_MY_TEMPLATES_EMPTY` kèm bản dịch vi trong `translations/source/vi/sfx2/messages.po`.

## Kiểm thử

- **Kiểm thử bằng cửa sổ thật** `tests/runtime/check-template-save-visible.py`: điều khiển qua dịch vụ UITest, plugin gen, có chụp ảnh từng bước. Các bước kiểm:
  - hồ sơ mới: trang Mới của Writer, Sheets và Slides mở đầu bằng "Mẫu của tôi";
  - Lưu thành theo .ott, .dotx, .ots, .xltx bằng cách bấm định dạng rồi bấm Duyệt: hộp lưu đúng thư mục và đúng kiểu, tệp nằm trong `user/template`, trang Mới của cùng cửa sổ liệt kê mẫu, mở mẫu ra thành tài liệu chưa đặt tên;
  - Lưu thành mẫu;
  - Trình quản lý mẫu liệt kê đủ năm mẫu trong "Mẫu của tôi".
- **Kết quả:**

  | Bản | Kết quả | Nhật ký | Ảnh |
  |---|---|---|---|
  | **Trước** (rc ff83b766) | 33 hỏng | `assets/template-save-visible-105/before/check.log` | `before/*.png` |
  | **Sau** (rc + overlay q261204-160906-c9cf, kèm `sfx.mo` vi tôi dịch lại từ .po của patch) | 42/42 đạt | `after/check.log` | `after/*.png` |

  Thư mục ảnh: `/home/office/plans/reports/assets/template-save-visible-105/`. Ảnh chụp tay trước khi sửa nằm ở `before-manual/`.
- **CppUnit** `CppunitTest_sfx2_hst_backstage_templates` (q261204-160906-c9cf): chạy 4, hỏng 1.
  - Ba kiểm thử đạt: `testUserTemplateFolderIsCreated` (mới), `testMyTemplatesIsAlwaysListed` (mới) và `testSaveAsOffersTemplateFormats`.
  - Kiểm thử hỏng là `testSavedTemplateIsListed`, có sẵn từ patch cũ. Nó **chưa bao giờ đạt**: trong môi trường CppUnit dịch vụ mẫu có 0 vùng (log in `regions: 0`), giống báo cáo 02/12. Lỗi nằm ở môi trường kiểm thử, không phải bản sửa.
  - Phần hành vi mà kiểm thử này định đo đã được kiểm thử bằng cửa sổ thật nói trên đo được.
- **Build:** đã dùng 1 lượt build nặng (Linux `--modules Library_merged` + test). Không build MSI.

## Còn hở

- **Windows: chưa kiểm trên HST1/HST4.** Tôi không tìm thấy đường SSH/UNO tới HST4 trong cấu hình hiện có. Về mã nguồn thì đường đi giống Linux: `Template_writable` = `$(userurl)/template` = `%APPDATA%\HST Office\user\template` (theo tên hồ sơ của sản phẩm). Lỗi 1 và 3 không phụ thuộc hệ điều hành. Lỗi 2 xảy ra ở mọi hồ sơ chưa có thư mục mẫu.
- Mẫu OOXML (.dotx/.xltx) hiện tên **kèm đuôi**, ví dụ "Mau DOTX van ban.dotx", trong Trình quản lý mẫu và trang Mới. Đây là hành vi upstream: dịch vụ mẫu lấy tên tệp làm tiêu đề khi tệp không có tiêu đề ODF. Chưa sửa.
- Dòng gợi ý của nhóm rỗng bị cột "Mẫu" cắt bớt ("…chọn một định dạn…"). Muốn rút ngắn chuỗi thì phải build lại.
- Không có nút "Lưu thành mẫu…" trên backstage. Lệnh `.uno:SaveAsTemplate` chỉ gọi được qua dispatch hoặc ô tìm lệnh. Cách giống Word là "Lưu thành ▸ Mẫu DOTX", và cách đó giờ đã chạy đúng.
- Hộp Lưu thành chung (`.uno:SaveAs`): nếu người dùng tự đổi "Kiểu tệp tin" sang kiểu mẫu, tệp vẫn được lưu ở thư mục đang mở. Word thì tự chuyển sang thư mục mẫu. Chưa làm.
- Overlay chỉ dùng để thử. Bản giao cho QA phải là build đủ (build chung sau).

## Dọn dẹp

Xvfb :151, các soffice của tôi, `/data/hst-agents/tpl105` và worktree `/home/wt/tpl-save-real-105` đều được dừng hoặc xóa khi xong.

## Câu hỏi cho chủ dự án

1. Mẫu OOXML có nên hiện tên **không kèm đuôi** (bỏ ".dotx/.xltx") như mẫu ODF không? Muốn vậy cần sửa thêm `doctemplates.cxx` và build lại.
2. Có muốn thêm nút "Lưu thành mẫu…" vào trang Lưu thành của backstage không, hay chỉ giữ cách của Word (chọn định dạng mẫu)?
3. Chuỗi gợi ý khi "Mẫu của tôi" rỗng có nên rút ngắn, ví dụ "Chưa có mẫu — Lưu thành ▸ Mẫu …", để không bị cột cắt?

Status: DONE_WITH_CONCERNS
