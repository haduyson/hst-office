# Ảnh chia sẻ riêng cho từng trang office.hasontech.vn

Nhánh `website/og-thumbnails`, đã rebase lên origin/main 50aac0f4. Có 2 commit: `6dbd4c88` (bản chính, trước rebase là b1bf1eac) và `3c4ea86e` (phần coordinator yêu cầu thêm), đã push (force-with-lease vì đã rebase). Chưa deploy, chưa đụng main.
Lưới duyệt 30 ảnh: `/home/office/plans/reports/fullstack-developer-261115-2205-og-thumbnails-grid.jpg`.

## Kết quả

- 30 trang công khai, mỗi trang một ảnh riêng `assets/img/og/<slug>.jpg`, 1200×630, 76–110 KB (giới hạn 300 KB).
- Thẻ mới hoặc sửa trên từng trang: `og:image` (kèm `?v=<sha256[:8]>`), `og:image:type`, `og:image:width` 1200, `og:image:height` 630 (trước đây ghi 628), `og:image:alt` riêng, `twitter:card` summary_large_image, `twitter:image` và `twitter:image:alt` (trước chỉ trang chủ có).
- `og:url`, `og:title`, `og:description` đã đúng riêng từng trang từ trước, không phải sửa. Script vẫn kiểm tra `og:url` khớp manifest.
- Giao diện hiển thị không đổi: diff HTML chỉ nằm trong các thẻ `<meta>` ở `<head>`.

## Thiết kế (Codex `gpt-6-astra`, 2 vòng)

- Vòng 1: Codex dựng mẫu `scripts/og/template.html` theo brief. Cột trái gồm logo HST OFFICE, nhãn mục dạng pill, tiêu đề Be Vietnam Pro 800 (tự co từ 68 xuống 50 px, tối đa 2 dòng), mô tả phụ, chân trang “office.hasontech.vn · Sản phẩm của HASON TECH”. Cột phải là khung cửa sổ có ảnh chụp giao diện thật, hoặc biểu tượng SVG chủ đề vẽ tay. Màu nhấn theo ứng dụng: Văn bản xanh dương, Bảng tính xanh lá, Trình chiếu cam, còn lại xanh thương hiệu. Trang chủ có pill “MIỄN PHÍ VĨNH VIỄN”.
- Vòng 2: tôi render thật và gửi lưới cho Codex. Codex thêm `focus [x, y, zoom]` để ảnh chụp phóng vào vùng có chữ thay vì bị co thành mảng xám, cho phép xuống dòng chủ động bằng `\n`, tăng cỡ mô tả lên 26 px, thêm biểu tượng `code` và `csv`.
- Mẫu tự kiểm tra bằng `ogCheck()`: mọi chữ và logo phải nằm trong vùng an toàn x 64–1136, y 48–582; tiêu đề và mô tả không tràn dòng. Script dừng nếu có trang vi phạm. Ở lần chạy cuối cả 30 trang đều đạt.

## Tái tạo

- `website/office.hasontech.vn/scripts/render-og-images.py`: render bằng Playwright + Chromium, mã hoá JPEG 4:4:4, gắn thẻ meta, kiểm tra. Các tuỳ chọn: `--only`, `--check`, `--sheet`, `--chromium`.
- `scripts/og/pages.json` chứa nội dung từng ảnh, `scripts/og/template.html` là mẫu nguồn, `scripts/og_meta.py` là hàm `apply_og` dùng chung.
- `sync-help.py` và `build-install-guide.py` cũng gọi `apply_og`, nên khi dựng lại các trang hướng dẫn thì ảnh riêng không mất.
- Đã chạy thử cả hai generator. `build-install-guide.py` cho ra tệp giống hệt. Với `sync-help.py`, các thẻ ảnh khớp 100%; sau đó tôi khôi phục `huong-dan/` như cũ.
- Trên máy này, Playwright 1.62 trong venv tìm headless shell bản 1234 nhưng máy không có bản đó, nên phải chạy kèm `--chromium /root/.cache/ms-playwright/chromium_headless_shell-1248/chrome-headless-shell-linux64/chrome-headless-shell`.
- README của website đã ghi cách dùng.

## Kiểm tra

- `render-og-images.py --check` báo “Kiểm tra 30 trang: đạt”. Nội dung kiểm tra: ảnh tồn tại, đúng 1200×630, dưới 300 KB, `twitter:image` trùng `og:image`, có alt, width/height đúng, `og:url` khớp, và không có hai trang dùng chung ảnh.
- Tôi đã xem bằng mắt cả 30 ảnh. Chữ tiếng Việt đúng dấu và đọc rõ ở cỡ 600×315.
- Tên sản phẩm Microsoft: ảnh chụp trình soạn macro có dòng chú thích “viết như trong Microsoft Excel”, và ảnh `office-writer` có “Microsoft Office” trong thân văn bản. Vì vậy trang macro dùng biểu tượng `code` thay cho ảnh chụp, trang chủ dùng ảnh `office-tabs`. Không ảnh nào có tên hay logo của hãng khác.
- Tiêu đề trên ảnh của trang macro là “Viết và chạy macro”, không có chữ “VBA”. Trang cài đặt không ghi tên hệ điều hành trên ảnh.
- Không còn Chromium hay Codex nào do tôi mở đang chạy. Không build.

## Lưu ý

- `404.html` không có thẻ og: đây là trang lỗi `noindex`, không có URL riêng để chia sẻ. Tôi để nguyên và loại nó khỏi danh sách kiểm tra.
- `assets/img/og-hst-office.jpg` được giữ lại vì JSON-LD (`image`) của trang chủ vẫn dùng.
- `sync-help.py` (257 dòng) và `build-install-guide.py` (280 dòng) đã vượt 199 dòng từ trước. Mỗi tệp tôi chỉ sửa khoảng 2–3 dòng. Hai tệp mới đều dưới 200 dòng.
- Nguồn trợ giúp trên main đã có thêm trang `trich-dan` và `tron-thu`. Khi chạy `sync-help.py` lần tới, hai trang này sẽ tạm dùng ảnh `huong-dan.jpg` (có cảnh báo) cho tới khi được thêm vào `pages.json`.
- Có thư mục `scripts/__pycache__/` sinh ra trong worktree, đã bị gitignore nên không vào commit. Nếu deploy bằng rsync từ worktree thì cần loại thư mục này.


## Bổ sung theo quyết định của coordinator (commit 3c4ea86e)

- Rebase lên 50aac0f4 không có xung đột. remote-5f chỉ đổi chữ trong `<body>` của diem-moi, giao-dien, lien-he, macro-vba, nd30; phần thẻ meta giữ nguyên. Lệnh `--check` sau rebase báo đạt.
- Khi rà lại nguồn trợ giúp trên main, tôi thấy có 7 trang sắp lên, không chỉ 2 như báo cáo trước: trich-dan, tron-thu, bang-tinh-in, bang-tinh-so-dang-van-ban, khoi-phuc-tai-lieu, lenh-quen-thuoc, nha-phat-trien. Ở lần chạy thử trước, tôi chỉ xem 3 dòng cuối nên sót 5 trang. Tôi đã thêm cả 7 vào `pages.json` kèm ảnh riêng.
- Codex làm thêm 2 vòng để vẽ 6 biểu tượng mới: `quote`, `mail-merge`, `printer`, `number-text`, `restore`, `compass`. Trang nha-phat-trien dùng lại biểu tượng `code`, nhưng ảnh vẫn khác vì tiêu đề khác.
- Chạy thử `sync-help.py --ref origin/main`: cả 32 trang hướng dẫn có ảnh riêng, không còn cảnh báo. Sau đó tôi khôi phục `huong-dan/` như cũ.
- Hiện có 37 ảnh. 30 ảnh cũ render lại giống từng byte, nên `?v=` không đổi. 7 ảnh mới chưa có trang nào dùng cho tới lần sync-help tới.
- `image` trong JSON-LD của trang chủ nay trỏ `assets/img/og/trang-chu.jpg`. `og-hst-office.jpg` không còn trang nào dùng; tệp được giữ lại cho các lượt chia sẻ cũ, README đã ghi rõ.
- Lưới duyệt đã cập nhật đủ 37 ảnh, cùng đường dẫn như trên.

## Câu hỏi mở

1. Câu 1 và 2 của báo cáo trước đã được coordinator quyết định và đã làm xong.
2. Có xoá hẳn `og-hst-office.jpg` không? Ảnh này ghi tên sản phẩm Microsoft, nhưng xoá thì các bài đã chia sẻ trước đây sẽ mất ảnh.
3. Sau khi deploy, nên chạy Facebook Sharing Debugger (Scrape Again) cho các URL chính để Facebook làm mới bộ nhớ đệm.

Status: DONE
Summary: 30 trang có ảnh chia sẻ riêng; 7 trang hướng dẫn sắp lên có sẵn ảnh; JSON-LD trang chủ trỏ ảnh mới; nhánh website/og-thumbnails đã rebase lên 50aac0f4, commit 6dbd4c88 và 3c4ea86e đã push.
