# Báo cáo: hướng dẫn nhập mẫu, cài phần mở rộng, công cụ nhà phát triển (HST Office 1.0.2)

Ngày 15/11/2026 (Asia/Saigon). Người làm: fullstack-developer.

## Kết quả chính

Tính năng nhập mẫu văn bản của người dùng đã có sẵn và chạy được. Không cần sửa mã. Đã viết ba trang hướng dẫn trong sản phẩm (F1) và ba trang tương ứng trên website, kèm ảnh chụp từ tài liệu tổng hợp.

| Nhánh | Commit | Nội dung |
|---|---|---|
| `docs/user-guide-templates-extensions` (từ `rc/1.0.2-batch5`) | `ad4f636e` | `help/nhap-mau.html` (mới), `help/nha-phat-trien.html` (mới), `help/phan-mo-rong.html` (viết lại), mục lục và liên kết trước/sau trên mọi trang, 15 ảnh, `style.css` (khối mã cuộn ngang). Đã đưa vào train `--platform both`, trạng thái "ready". |
| `website/huong-dan-nhap-mau` (từ `origin/main` 56ab673d) | `969f3bbb` | `/huong-dan/nhap-mau/`, cùng thanh bên, mục lục và sitemap. Đã gửi coordinator để remote-5f deploy. |
| cùng nhánh website | `2d2e0f68` | `/huong-dan/nha-phat-trien/` (mới) và `/huong-dan/phan-mo-rong/` (viết lại theo hộp thoại thật). |

## Bước 1: người dùng thấy bao nhiêu mẫu, ở đâu

Kiểm trên .deb của train/1.0.2-033 (`q261115-172458-abce`), Xvfb, qua `tests/runtime/check-template-lists.py` và thao tác giao diện.

- Extension `hst-vietnamese-tools` cài 84 tệp mẫu vào `template/<nhóm>/`. `Paths.xcu` thêm thư mục này vào Template_internal.
- Hộp thoại **Mẫu** (Tệp tin ▸ Mới ▸ Quản lý mẫu) liệt kê 6 nhóm HST: hành chính 37, QPPL 2, Đảng 22, văn thư 12, bảng tính 6, trình chiếu 5. Ngoài ra có "Kiểu" (3 mẫu), "Trình chiếu" (23 nền có sẵn) và "Mẫu của tôi" (0). Khi lọc "Tất cả" thì có 110 mẫu.
- **"73" chính là tổng 4 nhóm văn bản: 37 + 22 + 12 + 2.** Trong đó có 68 tệp .ott và 5 sổ .ots thuộc nhóm văn thư. 11 mẫu còn lại là 6 bảng tính và 5 trình chiếu.
- Trang Tệp tin ▸ Mới của Writer liệt kê 71 mẫu (68 mẫu HST + 3 Kiểu). Trang chủ chỉ hiện 3 ô mẫu và liên kết "Thêm mẫu →".
- HST không có hộp thoại mẫu riêng. Trang Mới (TemplateDefaultView) và hộp Mẫu dùng chung kho mẫu, nên không cần làm cầu nối.

## Bước 2: kiểm trên giao diện thật (Linux)

**a) Nhập mẫu.** Quản lý ▸ Nhập, chọn phân loại, rồi chọn tệp.
- Cả 9 định dạng .ott/.ots/.otp/.dotx/.xltx/.potx/.dot/.xlt/.pot đều nhập được.
- Nháy đúp vào mẫu thì mở tài liệu "Không tên N" đúng nội dung. Mẫu .dotx giữ được content control dạng chữ và trường ngày.
- Danh mục mới, Xóa mẫu, Xóa danh mục (xóa luôn các mẫu bên trong) đều chạy được. Danh mục và mẫu vẫn còn sau khi khởi động lại.
- Có thể nhập vào một nhóm HST. Tệp được lưu trong hồ sơ người dùng, mẫu gốc không đổi. Mẫu HST bị khoá các lệnh Chỉnh sửa, Đổi tên, Xóa.
- Đặt làm mặc định với .ott chạy được và còn hiệu lực sau khi tắt mở bình thường. "Đặt lại tài liệu văn bản mặc định" cũng chạy được.
- Giới hạn 1: Đặt làm mặc định không có tác dụng với .dotx/.dot/.xltx/.potx…, vì `lcl_getServiceName` trong `templatedlg.cxx` chỉ đọc được storage ODF. Đây là hành vi của lõi gốc, tôi đã ghi vào hướng dẫn.
- Giới hạn 2: nhập cùng lúc hai tệp trùng tên, khác đuôi vào một danh mục thì tệp thứ hai báo lỗi. Đổi tên tệp là nhập được. Tên hiển thị của mẫu là tên tệp (mẫu ODF không kèm đuôi).

**b) Phần mở rộng.** Đã thử với `.oxt` tổng hợp chứa một thư viện Basic.
- Đường đi: thẻ Phần mở rộng ▸ nút Phần mở rộng ▸ hộp "Tiện ích mở rộng" ▸ Thêm ▸ "cho ai" (Chỉ cho tôi) ▸ cảnh báo trách nhiệm của HST (Tiếp tục). Sau đó macro của extension chạy được.
- Tắt: sau khi khởi động lại thì macro không còn. Xóa: khi đóng hộp thoại có câu hỏi khởi động lại. Extension đi kèm bị khoá, không Xóa được.
- Trang help cũ ghi "Công cụ → Phần mở rộng" và nút "Gỡ bỏ", không khớp giao diện thật. Đã sửa.

**c) Nhà phát triển.**
- Không có thẻ "Nhà phát triển" riêng. Đó là nhóm "Nhà phát triển" trong thẻ **Phần mở rộng**, có ở Writer, Slides và Sheets (ở Sheets hiện thành nút thả xuống).
- Đã chạy được macro Basic và macro Python (`user/Scripts/python`, chọn từ Chạy macro ▸ Macro của tôi).
- Trình soạn Basic có mục "UNO APIs" để tra cứu API.
- Ghi macro mặc định tắt. Bật ở Tùy chọn ▸ HST Office ▸ Nâng cao ▸ "Bật ghi macro (có thể bị giới hạn)", khi đó nút Ghi macro xuất hiện. Ghi, Dừng thu và Lưu đã chạy được.
- Bảo mật Macro ở Tùy chọn ▸ HST Office ▸ Bảo mật, mặc định là "Vừa".
- `soffice --headless --convert-to pdf|odt` chạy được khi dùng hồ sơ riêng. Trên Linux có lệnh `hst-office`.
- `--accept=socket…` cộng với `program/python` đi kèm: script UNO đã tạo được PDF.

**Windows:** chưa kiểm. Theo quy tắc, dùng console HST1/HST3 phải qua coordinator; tôi chưa xin lượt vì ưu tiên đẩy trang web. Các bước nhập mẫu là tính năng của lõi gốc, không có mã riêng cho Windows; chỉ hộp chọn tệp trên Windows là của hệ điều hành.

## Kiểm thử

- `tests/unit/test_user_guide.py`: 5/5 OK.
- `build-extensions.py` cộng `check-extensions.py`: phần help không có lỗi. Có 4 lỗi "network/process module imported" ở `screen_work_area.py`, `system_boot.py`, `update_linux_install.py`, `windows_fault_note.py`. Lỗi này có sẵn từ trước, lặp lại y hệt trên bản gốc; không do nhánh này gây ra.
- `check-authored-lines.py`: 0 lỗi.
- Đã dựng thử 3 trang help (file://) và 3 trang web (http.server cục bộ) bằng Chromium headless ở 375px và 1280px: không tràn ngang, không lỗi 4xx, mọi ảnh đều tải được.

## Phát hiện cần chuyển nhánh khác (không sửa ở đây)

1. Nút ribbon "Bảo mật macro" gọi `.uno:OptionsSecurityDialog`, nên mở "Tùy chọn bảo mật và cảnh báo" thay vì hộp mức bảo mật macro, dù tooltip ghi "Choose which macros are allowed to run". Nguồn: `hst-ribbon-ux-writer.patch` và `hst-ribbon-adaptive-compact.patch`. Hướng dẫn đang chỉ đường qua Tùy chọn ▸ Bảo mật ▸ Bảo mật Macro.
2. Trong Writer, Ctrl+Shift+N được gán cho áp dụng kiểu đoạn Standard, không mở hộp Mẫu. Vì vậy hướng dẫn không nhắc phím này.
3. Nhãn chưa đồng nhất: Writer ghi "Chỉnh sửa macro", Slides ghi "Sửa macro". Cùng trong hộp Mẫu, menu Quản lý dùng chữ "danh mục" còn hộp chọn dùng "phân loại".

## Dọn dẹp

Đã dừng soffice (hồ sơ `/data/hst-agents/guide-templates/run`), Xvfb :163 và http.server :8763 do tôi bật. Bằng chứng và ảnh để ở `/data/hst-agents/guide-templates/` (shots/, help-img/, web-img/); thư mục này còn giữ bản .deb đã giải nén (`img/`, khoảng 700 MB), có thể xoá khi train xong. Worktree: `/home/wt-guide-templates`, `/home/wt-guide-web`.

## Câu hỏi mở

1. Trang help không được nêu tên upstream hay đặt link ngoài hasontech.vn (test chặn). Vì vậy mục "Tài liệu API" chỉ ghi "API UNO của lõi phiên bản 26.8" và trỏ tới mục UNO APIs trong trình soạn Basic, không có link api.libreoffice.org. Có cần trang trên hasontech.vn chứa link đó không?
2. Trang web đang ghi "Hướng dẫn cho HST Office phiên bản 1.0.1", nhưng tôi kiểm trên bản rc 1.0.2. Nên deploy `nha-phat-trien` và `phan-mo-rong` ngay, hay chờ bản 1.0.2?
3. Có cần kiểm Windows (HST1/HST3 console) trước khi phát hành không? Nếu cần, xin coordinator xếp lượt.
4. Có nên sửa lệnh của nút "Bảo mật macro" (phát hiện 1) trong đợt 1.0.2 không, và giao cho nhánh nào?

## Bổ sung: đổi "ribbon"/"dải lệnh" thành "thanh công cụ" (quyết định chủ sở hữu)

- Help: nhánh `docs/help-thanh-cong-cu`, commit `98a5c7b5` (từ rc 080291a8). Sửa 8 trang; câu chữ trùng bản sửa tay trên website (commit 9f3dbed2). `test_user_guide` đạt. `check-extensions` không có lỗi ở phần help (4 lỗi python có sẵn từ trước). Đã train add both. `train add` không nhận `--priority`, nên chưa đặt được mức 95.
- Website: nhánh `website/help-thanh-cong-cu`, commit `4373a5c1` (từ main 50aac0f4), tạo bằng `sync-help.py --ref origin/docs/help-thanh-cong-cu --version 1.0.1`. Các bản sửa tay của remote-5f vẫn giữ nguyên. Lần sync này cũng đưa thêm 7 trang mới của 1.0.2 lên website.
- Câu hỏi mở: website ghi 1.0.1 hay 1.0.2? Ai đặt mức ưu tiên 95 cho train?
- Coordinator quyết định (15/11): KHÔNG bàn giao hay deploy `website/help-thanh-cong-cu` (4373a5c1), vì nhánh này đăng sớm các trang chỉ có ở 1.0.2. Website đang chạy đã có bản sửa tay của remote-5f. Khi phát hành sẽ chạy lại `sync-help.py --version 1.0.2` từ rc cuối. Coordinator sẽ tự hỏi integrator về mức ưu tiên.
