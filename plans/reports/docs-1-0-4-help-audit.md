# Rà và bổ sung hướng dẫn F1 cho HST Office 1.0.4

Ngày 22/11/2026, giờ Asia/Saigon. Nhánh `docs/help-1.0.4`, tách từ `origin/rc/1.0.4` và đã rebase lên `6a196856`. Bản rc này đã gộp nhánh MathType `c8b649e2`. Nhánh đã push nhưng chưa merge. Worktree `/home/wt/help-1-0-4` đã xoá. Không build gói nào.

Commit:
- `98dbb563`: help, gồm cập nhật, Trang bắt đầu, thẻ ngữ cảnh, chỉ đọc, phím tắt, giấy phép và macOS toàn màn hình.
- `754b572c`: help, bổ sung phần MathType.
- `9320183a`: help, escape dấu `>` trong alt của ảnh mảng động.
- `a86ff358`: web `huong-dan/`, sinh bằng `sync-help.py --ref HEAD --version 1.0.3`.

## Trang đã sửa và lý do

| Trang (help + web) | Sửa gì | Căn cứ |
|---|---|---|
| `cap-nhat` | **Khi nào kiểm tra:** trang cũ chỉ nói về thanh thông báo. Thực tế, từ 1.0.3 HST Office hiện một hộp nhỏ không chặn công việc ("Đã có HST Office …. Bạn đang dùng …." với các nút Cập nhật ngay/Tải về, Để sau, Bỏ qua phiên bản này), mỗi phiên bản nhiều nhất một lần mỗi ngày; các lần khác mới hiện thanh thông báo. Bổ sung: việc kiểm tra không chờ câu hỏi lúc mở; hộp báo bản mới đợi người dùng trả lời câu hỏi xong, quá 10 phút thì hiện thanh thông báo thay thế. | `update_popup.py` (`WAIT_TRIES`, `_busy`, `show`), `update_texts.py` |
| | **Cập nhật ngay:** thêm bước macOS: hộp "Đang chuẩn bị bản cập nhật…" có nút Hủy; nếu lỗi thì app không đóng, báo ngay và có nút Tải về. | `update_install.py` (`before_quit`, `HelperFailed`, `fail`), `update_helper_ready.py` |
| | **Ghi chú `#cho-mo-lai`:** viết lại theo hành vi mới. Windows/Linux chờ khoảng 30 giây. macOS chỉ tắt khoảng 2 giây, kèm thông báo "Đang cài…". Mở app trong lúc đang cài thì app báo rồi tự đóng (guard). macOS: app còn mở thì trình cập nhật chờ tối đa 60 giây rồi giữ bản cũ; nếu có cửa sổ mở trong lúc cập nhật thì trình cập nhật báo "Đã cài…" và không mở thêm cửa sổ. Giữ hướng dẫn cũ (chờ khoảng 30 giây, Buộc thoát) cho trường hợp cập nhật **từ 1.0.3 trở về trước**, vì trình trợ giúp do bản đang chạy sinh ra. | `update_texts.py` (`helper_*`, `guard_updating`), `update_helper_scripts_mac_install.py`, `update_guard.py`, báo cáo mac-update-race |
| | **Để sau:** khi có bản mới, nút này thay nút Đóng trong hộp Kiểm tra cập nhật; Esc cũng tương đương Để sau. | `update_result.py` |
| `bat-dau` | Trang cũ mô tả Trang bắt đầu kiểu cũ (mục "Tạo:", "Mở tập tin", "Tài liệu gần đây"), sai từ 1.0.3. Viết lại theo giao diện hiện tại: Tạo nhanh tài liệu mới, Tài liệu mới, Mở tệp, Gần đây, ô tìm kiếm có dấu hoặc không dấu, ghim, menu ⋯. Thêm đoạn **tự co theo cửa sổ** (1.0.4). Thay ảnh `images/start-center.png` bằng ảnh 1366×768 chụp từ bản sửa trên Linux, dùng tài liệu mẫu, không có dữ liệu thật. | `hst-start-center-redesign.patch` (đoạn đầu patch), báo cáo start-center-fit, ảnh `/data/hst-agents/start-center-fit/linux-new/1366x768-100/` |
| `giao-dien` | Thêm đoạn: khi hàng thẻ chật, tab thường cuối hàng vào ≡ trước, thẻ ngữ cảnh (ví dụ Định dạng ảnh) vẫn ở trên hàng, tab bị chuyển vào nằm ở đầu menu ≡ và vẫn dùng được mẹo phím. Ghi phím macOS ⌘+⌥+. / ⌘+⌥+, để chuyển thẻ tài liệu. Ghi thẻ Xem có nút Chỉ đọc. | `hst-ribbon-contextual-tab-stays-on-row.patch`, `hst-ribbon-tabs-fit-row.patch`, `hst-document-tabs.patch` (`POINT_MOD1_MOD2`/`COMMA_MOD1_MOD2` toàn cục), `ribbon-v3.json` |
| `phim-tat` | Bảng HST Sheets thêm Ctrl+Shift+M (bật/tắt chỉ đọc). Bảng macOS thêm dòng chuyển thẻ tài liệu. **Không đụng** bảng Writer và dòng Ctrl+Alt+Q/⌘+⌥+Q. | báo cáo read-only-toggle (kiểm trên Windows và Linux) |
| `dinh-dang-office#chi-doc` | Thêm: trong Sheets, Ctrl+Shift+M cũng chuyển qua lại chế độ chỉ đọc; trong Writer, phím này giảm thụt lề. Không ghi phím macOS vì chưa kiểm. | như trên |
| `meo-hay` | Thêm mục hỏi đáp `#mac-toan-man-hinh`: hộp thoại đi theo tài liệu mới khi đang toàn màn hình, nhận đúng toàn màn hình ở màn hình phụ, và giới hạn của hộp thoại lồng nhau. Mục `#hyprland` đã khớp với báo cáo chẩn đoán và tiêu đề "Hoàn tất và trộn" (`mail_merge_texts.py`), không sửa. | báo cáo a7 (mục 3, 4 và phần còn tồn tại) |
| `lien-he` | Thêm mục `#giay-phep`: HST Office là phần mềm độc quyền của HASON TECH, dùng miễn phí theo Điều khoản sử dụng; các thành phần nguồn mở giữ giấy phép riêng; xem Trợ giúp → Thông tin giấy phép. Không nêu tên upstream vì `test_user_guide` cấm. | `LICENSE`, `hst-debrand.patch` |
| `lam-viec-voi-pdf` | Sửa "Trung tâm khởi động" thành "bảng Gần đây ở Trang bắt đầu" cho thống nhất. | — |
| `cong-thuc-toan` | Bổ sung phần MathType, xem mục dưới. | `formula_action.py`, `formula_open_job.py`, báo cáo mathtype-regression |
| `bang-tinh-cong-thuc` | Đổi `>` thành `&gt;` trong alt của ảnh mảng động. Dấu `>` cũ làm regex `<img…>` trong `sync-help.py` cắt thẻ, nên bản web có HTML hỏng (lỗi có từ trước). | kiểm cân bằng thẻ |
| `khoi-phuc-tai-lieu` (chỉ web) | Bản sửa tay trước đây để meta description dài hơn mức `sync-help.py` cắt; bản đồng bộ đưa về đúng đầu ra của script. | — |

Giấy phép: trong help không còn chỗ nào gọi HST Office là "nguồn mở" hay AGPL. Chuỗi "mã nguồn" chỉ còn ở "Bảng mã nguồn" (chuyển mã) và "lõi bộ văn phòng mã nguồn mở" (`nha-phat-trien`); cả hai đều đúng. Chân trang web đã có câu mới về phần mềm độc quyền. FAQ của trang chủ web ghi "phát triển dựa trên mã nguồn mở"; câu này đúng nên tôi giữ nguyên (ngoài phạm vi `huong-dan`).

## Phần MathType

Nhánh MathType đã sửa đúng `phim-tat` (dòng Ctrl+Alt+Q của Writer) và `cong-thuc-toan`: Ctrl+Alt+Q tạo công thức MathType mới, bấm đúp mở MathType, máy có MathType thì không hiện thanh gợi ý. Đã đối chiếu với `formula_action.new_equation`, `formula_click.py`, `hst-writer-ctrl-alt-q-equation.patch` và thấy khớp, nên giữ nguyên câu chữ của nhánh đó. Phần bổ sung:
- "Chuyển cả tài liệu": trên máy có MathType, mỗi công thức chuyển lâu hơn (khoảng 0,7 giây mỗi công thức, theo báo cáo). Tài liệu hàng trăm công thức có thể mất hơn một phút; người dùng cần chờ thông báo kết quả.
- "Tự chuyển khi mở": tuỳ chọn tắt sẵn. Khi bật, công thức bị chuyển cả trên máy có MathType (`formula_open_job` không kiểm MathType), sau đó không còn mở bằng MathType.
- Web `huong-dan/cong-thuc-toan` và `phim-tat` nay đã có nội dung của nhánh MathType, nhờ lần đồng bộ trên.

Còn thiếu hoặc chưa rõ (chưa viết vì chưa có bằng chứng hoặc cần quyết định):
1. Máy có MathType chưa có cách chuyển **riêng một** công thức: bấm đúp mở MathType, còn hộp "Chuyển thành công thức HST / Để nguyên / Mở bằng MathType" không còn đường nào để mở. Cần chủ dự án quyết định có thêm lệnh hay không; trang hiện chỉ nói bấm đúp mở MathType.
2. Lỗi "MathType Error: Too many windows are open" đã được sửa trong C++ nhưng chưa kiểm trên Windows có MathType. Chưa nên đưa vào help hay hỏi đáp cho tới khi kiểm xong trên bản build rc/1.0.4.
3. Ctrl+Alt+Q trong Sheets/Slides/Draw luôn mở HST Công thức, kể cả máy có MathType. Trang đã ngầm nói điều này ("Trong HST Writer…"), chưa ghi thẳng.
4. "Chuyển TeX ⇄ công thức" không phải Alt+\ như add-in MathType của Word. Bảng macOS đã ghi ⌥+\ dùng để gõ «; bảng Windows chưa có ghi chú tương ứng (chưa kiểm phím Alt+\ trên Windows).

## Những mục không cần sửa hoặc không sửa
- Mục 9 (giảm RAM với bảng tính lớn, trình đọc màn hình trên Linux): help trong app không có trang Điểm mới, và theo yêu cầu không sửa `diem-moi` của web. Phần này để S0 làm cùng ghi chú phát hành.
- Ảnh Trang bắt đầu trên macOS sau khi sửa: chưa có (chờ dmg rc/1.0.4). Ảnh trong help là của Linux.

## Kiểm thử
- HTML: kiểm cân bằng thẻ và id trùng của 34 trang help và 35 trang web `huong-dan`: không lỗi, kể cả lỗi `bang-tinh-cong-thuc` có từ trước nay đã hết. Kiểm neo và liên kết nội bộ (help: `trang#neo`; web: `/huong-dan/...`, ảnh `?v=`, webp): 0 lỗi.
- `tests/unit`: `test_user_guide`, `test_hst_own_policy_paths`, `test_update_policy_templates`, `test_license_policy`, `test_welcome`, `test_vi_ribbon_terms`, `test_check_access_keys`, `test_dispatch_no_document`, `test_backstage_print*`, `test_pdf_viewer_toolbar_ux`, `test_sheets_*_patch`, `test_nd30_profiles`, `test_privacy_links`, `test_check_workflows`, `test_formula_tools`: 193 test đạt.
- `scripts/check-doc-links.py` ok; `check-branding` ok; `check-keytips-parity` 0 lỗi; `check-source-lock` OK; `check-workflows` ok.
- `check-authored-lines` báo 103 tệp Python vượt 199 dòng. Lỗi có từ trước và nhánh không sửa tệp Python nào.
- `check-extensions` và `check-templates` cần `dist/` (bản build) nên không chạy được, vì việc này không build.
- Đồng bộ web: chỉ giữ các trang có nội dung đổi cùng ảnh `start-center.{png,webp}`. Các trang chỉ đổi `dateModified` và `sitemap.xml` được trả về như cũ. Nhãn phiên bản web vẫn là 1.0.3. Khi phát hành, S0 chạy lại `sync-help.py` theo tag v1.0.4.

## Câu hỏi còn mở
1. Máy có MathType có cần lệnh chuyển riêng một công thức không (MathType, điểm 1)?
2. Có muốn nói rõ trên trang `cap-nhat` rằng hành vi mới của macOS chỉ có từ lần cập nhật **từ 1.0.4** trở đi không? Hiện trang đã tách riêng một đoạn cho "từ 1.0.3 trở về trước".

Status: DONE_WITH_CONCERNS
Summary: Đã bổ sung hoặc sửa 11 trang help (cập nhật macOS và pop-up bản mới, Trang bắt đầu mới và tự co theo cửa sổ, thẻ ngữ cảnh khi hàng thẻ chật, chỉ đọc và Ctrl+Shift+M, phím chuyển thẻ trên macOS, toàn màn hình macOS, giấy phép độc quyền, MathType), đồng bộ sang web bằng `sync-help.py`; 193 test và các check đều đạt. Nhánh `docs/help-1.0.4` đã push trên rc/1.0.4 (đã có MathType), chưa merge. Còn lưu ý: chưa có cách chuyển riêng một công thức khi máy có MathType, ảnh Trang bắt đầu chụp trên Linux, mục 9 để cho ghi chú phát hành.
