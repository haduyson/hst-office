# Kiểm bản Linux HST Office 1.0.4 (23/11/2026, giờ Asia/Saigon)

## Kết luận

Bản Linux **chưa đủ điều kiện phát hành**, vì phần kiểm trên VM103 của bản 1.0.4 chưa làm được.

**Đính chính:** bản nháp trước ghi mục 4 không đạt ở 7 pt. Kết luận đó sai, vì ảnh khi đó chụp bằng `show_finish.py` của bản chẩn đoán. Script này gọi `createPeer` và `fit_edits` trực tiếp, bỏ qua `Dialog.execute`, nên không chạy `dialog_native_sizes.fit_all`. Chạy lại qua đường thật `FinishDialog.run` → `Dialog.execute` cho kết quả đạt ở cả hai cấu hình. Gói có sẵn fix. Chi tiết ở mục "Đính chính mục 4" bên dưới.

1. Phần kiểm trên VM103 của bản 1.0.4 (cài deb, rpm, AppImage; GPG, rpm -K, sha, số tệp, phiên bản, tự lưu) **chưa làm được**. Run 45084881054 (bản đã nâng VERSION lên 1.0.4) còn đang chạy lúc 07:09, nên chưa có gói để cài.

Các mục chức năng 2, 4, 5, 6 và 7 đạt trên gói 45028133616. Mục 1 đạt về nội dung hộp Giới thiệu, nhưng gói deb thiếu thư mục `LICENSES/historical`. Mục 3 đạt ở mức mô hình tài liệu, phần nút trên thẻ Xem chưa chụp.

## Gói đã kiểm

- **Gói chức năng:** CI run 45028133616, main @05741462. Gói mang nhãn 1.0.3 vì VERSION trên main lúc đó chưa nâng, theo thông báo của S0. Mã chức năng giống 1.0.4. Các mục 1 đến 7 được kiểm trên gói này. Hộp Giới thiệu hiển thị "Version: 1.0.3 (X86_64)", đây là hệ quả của nhãn cũ.
- **Gói cần kiểm lại:** CI run 45084881054, main @a5e28a9c (VERSION 1.0.4). Đang chạy (job `linux-deb`, in_progress lúc 07:09). Cần kiểm lại trên gói này: sha, GPG, rpm -K, cài đặt, số tệp, phiên bản 1.0.4 và tự lưu trên VM103. Kiểm chức năng nên chạy lại trên gói này nếu còn thời gian, vì các script đã lưu.

## Kết quả theo mục

| # | Mục | Kết quả | Gói | Bằng chứng |
|---|---|---|---|---|
| 1 | About ghi điều khoản mới, không AGPL; gói có LICENSE và LICENSES/historical | **Không đạt** (một phần) | 45028133616 | `about.png`; `LICENSE` có Điều khoản HST Office song ngữ, nêu các bản 1.0.0 đến 1.0.3 vẫn theo AGPL. Hộp Giới thiệu ghi "Phần mềm độc quyền của HASON TECH, có sử dụng phần mềm nguồn mở — xem Trợ giúp → Thông tin giấy phép", không còn AGPL. Gói deb không có thư mục `LICENSES/historical`. Chưa kiểm nội dung rpm và AppImage. |
| 2 | Start Center co theo 1024x600 | **Đạt** | 45028133616 | `startcenter-1024x600-screen.png`: logo đủ, menu đủ, khối HASON TECH, bảng Gần đây hiện đủ, không có thanh cuộn hay chữ bị cắt. |
| 3 | Nút "Chỉ đọc" và chuyển sang sửa | **Đạt** (mức mô hình); nút trên thẻ Xem **không kiểm được** | 45028133616 | UNO: mở tệp với ReadOnly có tiêu đề "(chỉ đọc)" và `isReadonly = True`. Sau `.uno:EditDoc` tài liệu được nạp lại, tiêu đề không còn "(chỉ đọc)", `isReadonly = False` (`ro-open.png`, `ro-after-edit.png`). Chưa chụp nút "Chỉ đọc" trên thẻ Xem. |
| 4 | Hộp trộn thư không đè hàng: theme mặc định và cỡ chữ 7 pt | **Đạt** (đường thật, cả hai cấu hình) | 45028133616 | `mailmerge-real-path-default.png`: sạch. `mailmerge-real-path-font7.png`: radio đủ hình tròn, số trong ô spin hiện, ô spin rộng, không đè hàng. Còn một điểm nhỏ: dòng "Example" chạm sát mép dưới ô tên tệp (khoảng 1 đến 2 px). Ảnh cũ `mailmerge-font7*.png` chụp bằng script chẩn đoán bỏ qua `fit_all`, không dùng làm kết luận. |
| 5 | Thẻ "Định dạng ảnh" khi chọn ảnh trong de5.docx | **Đạt** | 45028133616 | `de5-picture-selected.png`: tab "Định dạng ảnh" hiện trên dải lệnh khi chọn ảnh. Ảnh được chọn bằng API (UNO), không bằng chuột. |
| 6 | Toạ độ a11y gtk3 đúng | **Đạt** (8/8) | 45028133616 | `check-gtk3-a11y-offset.py` từ origin/main, log `a11y-gtk3-offset-run.log`: offset_y = 0 ở Start Center và Writer (bật và tắt thanh menu). |
| 7 | RAM khi mở bảng tính lớn | **Đạt** | 45028133616 | `xlsx-ketoan-50mb.xlsx`, quy trình `measure.sh` của báo cáo core-ram-a11y. VmRSS: 701224 kB và 702592 kB, trung bình khoảng 685,5 MiB (RssAnon khoảng 521 MiB). Mốc 1.0.3 trong báo cáo: 745,3 MiB; bản có sửa F3: 688,2 MiB. Chỉ chạy 2 lượt, báo cáo gốc chạy 3 lượt. |
| — | Cài deb, rpm, AppImage trên VM103; GPG; rpm -K; sha; số tệp; phiên bản; tự lưu | **Chưa kiểm** | — | Chờ run 45084881054. |

## Kiểm tra gói (CI 45028133616, nhãn 1.0.3)

- **Sha256** khớp `SHA256SUMS` đính kèm cho cả deb, rpm, AppImage và file `.asc`:
  - deb `9a53f0ad…`;
  - rpm `dac46e3c…`;
  - AppImage `87187ccc…`.
- **GPG:** cả deb, rpm, AppImage và `SHA256SUMS` đều có "Good signature" từ "HASON TECH Linux packages", fingerprint `8FA2DAFC493AD9D02430F8D89A9FF0C36A2E3617`, khớp `data/hst/RPM-GPG-KEY-hasontech` trong repo. Trust chưa được đặt, nên không khẳng định gói là đáng tin ở mức trust cao hơn.
- **Không kiểm trong vòng này:** rpm -K (không cài rpm trên dev), số tệp và tên gói trong deb đã cài, cài đặt trên VM103.
- Bản chất gói: sha của deb (`9a53f0ad…`) khác sha deb của bản 1.0.3 đã phát hành (`f5a942d8…` theo báo cáo phát hành). Đây là build khác, đúng như nhãn và thời điểm build.

## VM103 (chưa kiểm, trạng thái đã khôi phục)

- Trạng thái ban đầu đã ghi: 679 gói ở trạng thái `ii`; không có gói HST hay LibreOffice; không có rpm, Xvfb, soffice.
- Trong vòng này tôi chỉ đọc trạng thái, tạo thư mục staging `/data/hst-agents/verify-1-0-4-linux` rồi xoá lại ngay sau khi kiểm tra. Hiện trạng: 679 gói `ii`, không gói HST, không rpm, không Xvfb. Không cài gì trên VM103.
- Lần kiểm sau cần ghi lại trạng thái trước khi cài, gỡ các gói đã cài bằng purge rồi so `dpkg -l` với trạng thái ban đầu.

## Phạm vi và cách làm

- Mọi tiến trình Xvfb và soffice do tôi bật đều đã dừng. Profile tạm đã xoá.
- Ảnh chụp và log được lưu tại `/home/office/plans/reports/assets/verify-1-0-4-linux/`, có kèm `README-scope.txt`.
- Thư mục staging `/data/hst-agents/verify-1-0-4-linux` trên máy dev đã xoá. Các script tái sử dụng được giữ ở scratchpad `/tmp/claude-0/-home-office/9b7a3a59-b584-43cf-95a7-4b248497ec7a/scratchpad/verify-scripts/`.
- Gói tải về bằng tải song song theo khoảng byte từ URL ký tạm của GitHub. Kích thước khớp 721420378 byte.

## Đính chính mục 4 và trả lời S0

**Gói có fix không?** Có. Trong deb (run 45028133616, nhãn 1.0.3) của `hst-office1.0/share/extensions/hst-vietnamese-tools/python/hst_office/`:

- `dialog_native_sizes.py` có, giống hệt `origin/main`.
- `dialogs.py` giống hệt `origin/main` và có dòng 162 gọi `dialog_native_sizes.fit_all(self)` trong `Dialog.execute`.
- Script đóng gói `scripts/build-extensions.py` duyệt cả cây thư mục bằng `os.walk`, không dùng danh sách tệp cố định, nên module mới không bị bỏ sót.

**Đường mở hộp.** Lệnh Finish & Merge đi qua `mail_merge_finish_commands.py:43` → `FinishDialog(...).run(peer)` → `Dialog.execute`, nơi có `fit_all`. Script `show_dialogs.py` (lấy từ nhánh fix) gọi đúng `FinishDialog.run` qua `Dialog.execute` và chỉ ghi lại instance. Đây không phải thao tác bấm menu bằng chuột, nên chưa xác nhận từng mục menu "Gửi thư ▸ … ▸ Hoàn tất và trộn" ánh xạ đúng lệnh này.

**Cấu hình 7 pt.** Đặt `gtk-font-name=Sans 7` trong `settings.ini` của profile tạm, không đặt `GDK_SCALE` hay `GDK_DPI_SCALE`, theme mặc định. Cấu hình này giống `run_case.sh` và `run_dialogs.sh` ở chỗ dùng GTKFONT. Khác biệt chính là đường mở hộp: `show_finish.py` bỏ qua `fit_all`.

**Kết luận cho S0:** fix có trong gói. Nguyên nhân ảnh cũ lỗi là do script chẩn đoán bỏ qua `Dialog.execute`, không phải do gói thiếu fix.

**LICENSES/historical.** Trên `origin/main`, không script đóng gói nào (`scripts/linux/single_deb_texts.py`, `scripts/linux/rpm_spec.py`, `scripts/extension_package_files.py`, `scripts/build-extensions.py`) đưa thư mục `LICENSES/` vào gói. Deb chỉ có `/opt/hst-office1.0/LICENSE` và `LICENSE.html`. Báo cáo `fullstack-261122-1330-relicense-proprietary.md` (mục 3) liệt kê `LICENSES/historical/AGPL-3.0.txt` trong bảng "Nơi hiển thị hoặc đóng gói giấy phép đã cập nhật", nhưng không có bước đóng gói nào tương ứng, và báo cáo không ghi quyết định bỏ qua. Vì vậy đây là khoảng trống giữa báo cáo và mã, không phải quyết định đã ghi lại. S0 cần quyết: đưa thư mục vào deb hoặc sửa báo cáo và yêu cầu.

**Lưu ý phương pháp.** Bản nháp trước đọc `scripts/` từ cây làm việc `/home/office` ở commit cũ `9aa9a2fd`. Các kết luận về packaging trong báo cáo này dựa trên `origin/main`.

## Vấn đề cần chú ý

1. **Thiếu `LICENSES/historical` trong deb** (mục 1): khoảng trống giữa báo cáo relicense và mã đóng gói, xem trên. Chưa kiểm rpm và AppImage.
2. **Gói chức năng khác gói phát hành:** kết quả mục 2 đến 7 đo trên gói nhãn 1.0.3 (45028133616). S0 xác nhận mã giống nhau, nhưng nên chạy lại trên run 45084881054 để có bằng chứng đúng gói.

## Câu hỏi chưa giải quyết

- Thư mục `LICENSES/historical` có cần đưa vào deb không? Nếu cần thì đây là lỗi đóng gói, nếu không thì báo cáo relicense cần sửa.
- Mục 4 cần chạy thêm một lượt bấm menu bằng chuột để xác nhận ánh xạ menu, hay chấp nhận đường `FinishDialog.run` làm bằng chứng?
- Nút "Chỉ đọc" trên thẻ Xem có hiển thị đúng trạng thái khi tài liệu chỉ đọc hay không? Cần chụp sau khi chuyển thẻ.
- Khi run 45084881054 xong, có cần kiểm tự lưu GUI trên VM103 không? Báo cáo 1.0.3 ghi là chưa kiểm trên Linux.

Status: DONE_WITH_CONCERNS
Summary: Bản Linux chưa đủ điều kiện phát hành, vì phần cài đặt, sha, GPG, rpm -K và phiên bản 1.0.4 trên VM103 chưa kiểm được khi run 45084881054 còn chạy. Trên gói 45028133616, các mục 2, 4, 5, 6, 7 đạt; mục 3 đạt ở mức mô hình. Mục 1 không đạt một phần do deb thiếu LICENSES/historical, là khoảng trống giữa báo cáo relicense và mã đóng gói. Kết luận đỏ về mục 4 ở bản nháp là do script chẩn đoán bỏ qua fit_all, đã đính chính.
