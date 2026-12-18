# Liên kết "Chính sách quyền riêng tư" — HST Office 1.0.2

Nhánh `feat/privacy-links` (đã push, worktree `/home/wt-privacy-links`, tách từ `origin/rc/1.0.2-batch5` @ bc4e970). Có 4 commit, đầu nhánh là b015060.

## Kết quả

Đã thêm liên kết ở đủ 4 chỗ. Cả 4 liên kết mở đúng URL khi bấm chuột thật trên gói Linux build từ nhánh này (Xvfb, gtk3), ở cả giao diện tiếng Việt và tiếng Anh: 15/15 PASS mỗi ngôn ngữ. Trước lần bấm đầu tiên, trình duyệt không nhận được URL nào.

URL theo quy ước UTM trong docs/PRIVACY.md, dùng dạng có dấu `/` cuối theo yêu cầu của coordinator:
`https://office.hasontech.vn/quyen-rieng-tu/?utm_source=hst-office&utm_medium=<nơi>&utm_campaign=hst-office-1-0`

| Nơi | utm_medium | Cách làm |
|---|---|---|
| Giới thiệu HST Office (About) | `about` | Patch engine mới `hst-about-privacy-link.patch`, nối vào cuối series. Thêm `btnPrivacy` (GtkLinkButton) cạnh nút "Website"; nhãn dịch được "Privacy policy", có bản dịch vi trong `cui/messages.po`. |
| Tùy chọn ▸ HST Office ▸ Cập nhật | `options` | `Update.xdl` có thêm `dlg:linklabel` (không gắn URL), đặt dưới ô "Gửi mã máy ẩn danh…"; `update_options.py` đặt nhãn theo ngôn ngữ giao diện và gắn sự kiện bấm. |
| Báo lỗi cho HASON TECH | `error-report` | Liên kết nằm ở hàng nút, giữa "Xem nội dung sẽ gửi" và "Gửi". |
| Nguồn tài liệu mới (nút Tra cứu) | `citations` | Dưới ô DOI là dòng "Nút Tra cứu gửi mã DOI/ISBN bạn gõ tới dịch vụ tra cứu ở nước ngoài.", tiếp theo là liên kết. Bản tiếng Anh của dòng này: "The Look Up button sends the DOI/ISBN you type to lookup services abroad." |

- Ba chỗ trong extension dùng chung module mới `privacy_link.py`. Module này dựng URL bằng `welcome_content.build_utm_url` và `solutions.json`, rồi mở trang qua helper sẵn có `update_ui.open_url` (helper này kiểm `is_safe_link` rồi gọi SystemShellExecute). Chỉ khi người dùng bấm thì trình duyệt mới được mở; không có yêu cầu mạng nào trước đó.
- `dialogs.Dialog.link()` là hàm mới: tạo FixedHyperlink có màu link đọc được ở cả nền sáng và nền tối, và đặt là tab stop để dùng được bằng bàn phím.
- `solutions.json`: thêm 3 giá trị medium `options`, `error-report`, `citations`.
- `docs/PRIVACY.md`: thêm 1 dòng ở đầu trỏ tới trang công khai, và bổ sung danh sách giá trị `utm_medium` trong mục "Tham số UTM".

## Kiểm tra

- Unit tests: toàn bộ `tests/unit` đạt, 0 lỗi. Test mới là `tests/unit/test_privacy_links.py` (8 test). Đã cập nhật `test_citation_lookup_ui.py` và `test_update_options.py`.
- Runtime: test mới `tests/runtime/check-privacy-links.py` (helper `privacy_links_gui.py`).
  - Trình duyệt giả ghi lại URL thay vì mở trang. Nó bắt cả hai đường mở link: `xdg-open` trên PATH (SystemShellExecute) và trình xử lý https mặc định của GIO (GtkLinkButton của hộp About).
  - Test tìm liên kết trên màn hình theo màu chữ link rồi bấm chuột thật.
  - Kết quả và log: `/home/office/plans/reports/privacy-links-shots/{vi,en-US}/` (4 ảnh mỗi ngôn ngữ, kèm `runtime-check.log`).
- Build: `q261114-082604-a192` (linux, 2f2c445; mã sản phẩm giống hệt đầu nhánh, 2 commit sau chỉ sửa test) — done. Bản build đầu `q261114-080539-031e` cũng done.
- fresh-apply2: dòng cuối là 0. gla11y-fresh-tree: 0 fatal ở mọi module, ribbon 0 lỗi.
- check-authored-lines: 0 failures. Không có chữ nào nhắc tới sản phẩm Microsoft.
- Đã tắt Xvfb :187 và đóng các soffice của test; đã xóa các cây tạm trong `/data/hst-agents/privacy-links`.

## Lưu ý

- Hộp thoại báo lỗi vốn chỉ có tiếng Việt, nhưng nhãn liên kết vẫn theo ngôn ngữ giao diện (tiếng Anh hiện "Privacy policy") vì task yêu cầu có chuỗi tiếng Anh. Trang Tùy chọn ▸ Cập nhật cũng vậy.
- Ở form nguồn tài liệu, câu cũ liệt kê tên các dịch vụ (doi.org, Crossref, NCBI, arXiv, Open Library) không còn hiện trên form nữa mà chuyển thành tooltip của dòng mới, để dòng mới và liên kết vừa chỗ mà không phải tăng chiều cao hộp thoại.
- Nhánh rc đã đi tiếp sau bc4e970, nên có thể cần rebase trước khi merge. Patch được nối vào cuối series nên ít khả năng xung đột.

Status: DONE
Summary: Đã thêm liên kết Chính sách quyền riêng tư (UTM theo từng nơi) ở About, Tùy chọn ▸ Cập nhật, Báo lỗi và form Tra cứu. Đã kiểm tra bằng unit test, build Linux và lượt bấm thật trên Xvfb (vi + en, 15/15).
Concerns: Câu liệt kê dịch vụ tra cứu chuyển thành tooltip; nhãn link ở các hộp thoại chỉ có tiếng Việt vẫn theo ngôn ngữ giao diện; có thể cần rebase lên rc mới.
