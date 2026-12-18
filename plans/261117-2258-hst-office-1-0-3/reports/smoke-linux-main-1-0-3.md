# Kiểm nhanh gói Linux HST Office 1.0.3 build từ main

Thời gian: 22/11/2026, khoảng 05:21 đến 05:47 giờ Asia/Saigon (ngân sách 45 phút).
Run: GitHub Actions 44930112416, commit 3690dce0 (fix dialogs, đang ở origin/main), conclusion success (job linux-deb và sign đều xanh).
Artifact: `hst-office-linux-deb-signed-44930112416` (721 334 454 byte, id 14727111013).
Thư mục: `/data/hst-release/1.0.3/linux-main/`. Zip giữ tại `/data/hst-release/1.0.3/linux-main-zip/artifact.zip`. Không ghi đè `linux-ci/`.

## Kết luận: ĐẠT CÁC KIỂM TRA BẮT BUỘC (có ghi chú)

Đủ 8 tệp, checksum khớp, chữ ký GPG hợp lệ với khoá đã commit ở 3690dce0, `rpm -K` đạt, phiên bản 1.0.3 trong .deb và .rpm, `--version` và chuyển đổi docx sang PDF chạy được headless từ gói đã giải nén. Danh sách đường dẫn khác bản CI 864eb920 ở 11 tệp trợ giúp (không phải 4 tệp Python như dự kiến; xem mục 4). Chưa làm kiểm Tự động lưu bằng GUI (mục 5), lý do ở mục 5.

## Ghi chú về quá trình tải

- Lần đầu gọi `gh api .../zip` (không giữ redirect) tải cả tệp với tốc độ chậm và bị bỏ sau khoảng 2 phút. Tiến trình đó đã dừng. Tôi không còn tiến trình `gh` nào của phiên này.
- Lấy URL blob có chữ ký từ header `Location` của API (gọi `curl -D` không theo redirect, token chỉ đưa vào header, không in ra). Tải 8 đoạn byte song song bằng `curl -r`, khoảng 11 phút, tốc độ tăng từ khoảng 0,1 MB/s lên 2 MB/s. Script nằm trong thư mục scratchpad của phiên.
- `unzip -t` không lỗi. Kích thước khớp đúng `Content-Length`.

## 1. Danh sách tệp

Đủ 8 tệp, đúng tên `HSTOffice_1.0.3_Linux_x86-64.*`, cùng bộ với bản CI 864eb920:

| Tệp | Kích thước (byte) |
|---|---|
| HSTOffice_1.0.3_Linux_x86-64.AppImage | 273 885 688 |
| HSTOffice_1.0.3_Linux_x86-64.AppImage.asc | 833 |
| HSTOffice_1.0.3_Linux_x86-64.SHA256SUMS | 498 |
| HSTOffice_1.0.3_Linux_x86-64.SHA256SUMS.asc | 833 |
| HSTOffice_1.0.3_Linux_x86-64.deb | 223 240 228 |
| HSTOffice_1.0.3_Linux_x86-64.rpm | 224 202 753 |
| RPM-GPG-KEY-hasontech | 1 639 |
| SHA256SUMS | 714 |

## 2. Checksum và chữ ký

- `sha256sum -c SHA256SUMS`: 7/7 OK. `sha256sum -c HSTOffice_1.0.3_Linux_x86-64.SHA256SUMS`: 3/3 OK (AppImage, deb, rpm), các tệp .asc và khoá cũng khớp.
- Khoá: `data/hst/RPM-GPG-KEY-hasontech` tại commit 3690dce0 giống hệt khoá trong artifact (`cmp` không khác byte nào). Vân tay `8FA2 DAFC 493A D9D0 2430 F8D8 9A9F F0C3 6A2E 3617`.
- `gpg --verify` với GNUPGHOME tạm:
  - `.AppImage.asc`: Good signature từ "HASON TECH Linux packages", khoá vân tay trên.
  - `.SHA256SUMS.asc`: Good signature, cùng khoá.
  - Cảnh báo "not certified" là bình thường với keyring tạm.
- `rpm -K` với rpmdb tạm, nạp khoá từ repo: `digests signatures OK`.
- `.deb` không có chữ ký riêng, tính toàn vẹn dựa vào SHA256SUMS đã ký (cùng cách với bản 1.0.2).
- Ký lúc 04:54 đến 04:55 giờ Asia/Saigon ngày 22/11, khớp với thời điểm job sign chạy.
- Ghi chú về tag: `v1.0.3` hiện trỏ tới 864eb920, không phải 3690dce0. Gói này là build của commit mới hơn trên main, chưa gắn tag. Việc phát hành hay đổi tag thuộc quyết định của chủ dự án, phiên này không làm gì với tag.

## 3. Phiên bản và chạy thật (không cài)

- `dpkg-deb -I`: Package hst-office, Version 1:1.0.3-1, amd64.
- `rpm -qip`: Name hst-office, Version 1.0.3, Release 1, x86_64.
- `dpkg-deb -x` vào `scratchpad/linux-main-run/deb-root`. `soffice --version`: "HST Office 1.0.3", rc 0.
- Hồ sơ riêng `-env:UserInstallation=file://.../profile`, `--headless --norestore --convert-to pdf`: `sample.docx` (tạo bằng `zipfile` của Python `-I`, có tiếng Việt) thành `sample.pdf` 13 387 byte, bắt đầu bằng `%PDF-`.
- Không còn tiến trình soffice nào do phiên này khởi động.

## 4. So danh sách đường dẫn với bản CI 864eb920

- Số đường dẫn: CI 6 615, main 6 626. Không có đường dẫn nào bị mất. Có 11 đường dẫn mới, toàn bộ trong `hst-vietnamese-tools/help/`:
  - `help/cong-thuc-toan.html`, `help/tro-ly-ai.html`
  - 9 tệp trong `help/images/`: `ai-cai-dat.png`, `ai-viet-cong-thuc.png`, `calc-bang-tu-gian.png`, `calc-mang-dong.png`, `calc-tu-dien-nhanh.png`, `pdf-dang-sach.png`, `ribbon-su-dung-gan-day.png`, `ribbon-tuy-chinh.png`, `van-ban-tex-cong-thuc.png`.
- Các tệp này có trong `git diff 864eb920 3690dce0`. Đây là phần trợ giúp mới, không phải tệp Python như dự kiến.
- Bốn tệp Python trong `python/hst_office/` có cùng tên ở cả hai bản và chỉ khác nội dung đúng như dự kiến: `dialog_on_screen.py`, `dialogs.py`, `wizard_nd30.py`, `wizard_scroll_band.py`. Các tệp Python khác (338 tệp) giống hệt.
- Chênh lệch danh sách tệp không ảnh hưởng đến kết luận, nhưng cần ghi nhận trong ghi chú phát hành rằng trợ giúp có thêm chủ đề "Trợ lý AI" và "công thức toán".

## 5. Kiểm Tự động lưu bằng Xvfb: CHƯA LÀM ĐƯỢC

- Đã dựng Xvfb `:97` riêng, lấy `tests/runtime/hst_gui.py` từ `git archive 3690dce0` (chỉ đọc). Dừng Xvfb sau khi thử.
- Lần chạy thử thất bại trước khi mở tài liệu, ở bước khởi tạo của helper:
  1. `hst_gui_profile.py` có `BUILD_USER` mặc định `hstbuild`. Helper chạy soffice dưới user này. Thư mục làm việc của phiên nằm dưới `/tmp/claude-0` (quyền `drwx------`, root), nên user này không truy cập được và `runuser` báo "Permission denied".
  2. `seed_profile()` yêu cầu một profile đã tồn tại (`registrymodifications.xcu`). Cần một lần khởi động đầu tiên để tạo profile trước khi chạy kiểm.
- Không chạy GUI bằng root, vì helper cấm và chủ đề này không phải việc của phiên kiểm nhanh.
- Để làm được, cần: đặt cả cây cài đặt và thư mục làm việc dưới `/data/hst-release/1.0.3/` (quyền đọc cho `hstbuild`), tạo profile bằng một lần chạy đầu tiên, rồi chạy `hst_gui.py` theo kịch bản: mở .docx đã lưu, sửa, chờ khoảng 40 giây, không dùng `--norestore`, kiểm tệp gốc có nội dung mới và mtime đổi.
- Ước tính thêm 15 đến 20 phút. Chưa đủ ngân sách còn lại nên không làm trong lần này.

## 6. SHA256 của tệp phát hành (artifact 44930112416, đã kiểm)

| Tệp | SHA-256 |
|---|---|
| HSTOffice_1.0.3_Linux_x86-64.AppImage | 0eab1c4b44bed914bd6d1464907f9921b480fb58db0e60b01a809504ee56c362 |
| HSTOffice_1.0.3_Linux_x86-64.AppImage.asc | b59c16d1bb7416d34237b9bf580576d2a93ffee81040f5043187c53c85cf91ab |
| HSTOffice_1.0.3_Linux_x86-64.SHA256SUMS | 465a6bbb78a8fc9ecffd2c34f5dbe0ec3d4345f67b852b17031a73025a272e4c |
| HSTOffice_1.0.3_Linux_x86-64.SHA256SUMS.asc | 95cc74a1e8bfa1042df0a9ca91bd3dc0ac345e2392eb2d126c15c83b1781c913 |
| HSTOffice_1.0.3_Linux_x86-64.deb | f5a942d8d5498345cec03c66a7a5a099975e37fdf49efbca0be6d927cbdd4f2a |
| HSTOffice_1.0.3_Linux_x86-64.rpm | 5fdbb1317b42078aa67d2522f0a336e268e363eb9af64243b9414cf83aabd90a |
| RPM-GPG-KEY-hasontech | 72827029fb2f561430870b9c6608114aa512d5898a95cec9fd5c3cd51bbb46df |
| SHA256SUMS | dc9bbdda019224d9025981c1f1f5dc10eb905a18d2725472173ea0a6cc773f8b |

So với bản CI 864eb920, mọi tệp nhị phân đều khác hash, đúng kỳ vọng vì là build khác commit. `SHA256SUMS` của main có 6 dòng khớp với tệp đã ký.

## Không làm

- Không cài gói, không build trên máy dev, không sửa mã ngoài `plans/` và `/data/hst-release/1.0.3/`.
- Không phát hành, không push git, không đổi tag.
- Không đụng máy Windows/HST nào.
- Không in mật khẩu, khoá hay token. Token GitHub chỉ đưa vào header của một lệnh curl.

## Sự cố cần biết

- Trong lúc dừng tải lần đầu, tôi dùng `pkill -f` với mẫu `artifacts/14727111013` và gửi SIGTERM cho các PID khớp. Mẫu này quá rộng: nó khớp cả shell của chính lệnh đó (shell snapshot chứa nội dung lệnh). Lệnh trả về exit 144. Tôi không xác minh được đầy đủ tiến trình nào khác có thể bị ảnh hưởng. Tiến trình `gh run watch 44956207481` (không phải của phiên này) vẫn chạy bình thường và không bị đụng đến.
- Local `main` đang ở 9aa9a2fd, không chứa 3690dce0 (origin/main đang ở 3690dce0). Build này lấy từ origin/main nên không ảnh hưởng kết quả, nhưng local `main` cần được pull trước khi làm việc tiếp.

## Câu hỏi chưa giải quyết

- Có cần kiểm Tự động lưu bằng GUI trên gói này trước khi quyết định phát hành không? Nếu cần, cần cho phép tôi chuyển cây cài đặt và thư mục làm việc sang `/data/hst-release/1.0.3/` để user `hstbuild` đọc được.
- Build này gắn với commit 3690dce0 chưa có tag. Có dời `v1.0.3` sang commit này không, hay vẫn phát hành từ 864eb920? Tôi không tự quyết định.
- Vẫn chưa có chữ ký riêng cho `.deb` (`.deb.asc`), như bản 1.0.2. Ghi nhận, không xử lý.
- Trợ giúp có thêm 11 tệp mới so với 864eb920. Có cần đưa vào ghi chú phát hành không?
