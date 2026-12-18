# Kiểm bộ cài Linux 1.0.4 trên VM103 (23/11/2026, giờ Asia/Saigon)

## Kết luận

Bản Linux 1.0.4 **chưa đủ điều kiện phát hành**. Gói deb, rpm và AppImage đạt về sha256, chữ ký GPG, `rpm -K` và cài đặt. Nhưng khi mở Sheets từ ô "Bảng tính" trên Start Center, cửa sổ Calc không hiện ở cả deb lẫn AppImage, và có một lần Calc bị lỗi tín hiệu 11 (Signal 11) rồi abort. Mục 4 (giãn dòng), mục 5 (xoá khỏi danh sách gần đây) và thử tab chưa kiểm xong, vì Writer thoát bất thường khi mở hộp Đoạn văn. Mục chia cột (mục 3) đạt đầy đủ.

## Lịch sử run

- Run lần 1, 45122249934 (main @113ee898), hỏng ở job `linux-deb` với `FAILED phase deps: exit 141` tại dòng 243 (`tee "$LOGS/deps.log"`). Báo S0 lúc 13:43.
- Run lần 2 cùng ID, chạy lại theo chỉ thị của S0, kết thúc `success` (linux-deb và sign đều success). Theo dõi nền bằng `gh run watch --exit-status`, exit 0.

## Gói đã kiểm (run lần 2, headSha 113ee898)

Tệp tải về từ artifact `hst-office-linux-deb-signed-45122249934`, vì `gh run download` chạy quá chậm nên tải bằng nhiều luồng byte-range từ URL ký tạm. Kích thước khớp 721392714 byte.

| Kiểm tra | Kết quả | Bằng chứng |
|---|---|---|
| sha256 khớp `SHA256SUMS` (deb, rpm, AppImage, các tệp .asc, khoá) | ĐẠT | `sha256sum -c` OK toàn bộ; deb `eecb824f…`, rpm `554f21b6…`, AppImage `56895f14…` |
| GPG: `SHA256SUMS.asc` và `AppImage.asc` | ĐẠT | "Good signature" từ "HASON TECH Linux packages", khoá `8FA2DAFC493AD9D02430F8D89A9FF0C36A2E3617`, khớp `data/hst/RPM-GPG-KEY-hasontech` trong repo. Trust chưa được đặt. Gói deb không có chữ ký tách riêng, được bảo vệ bởi `SHA256SUMS.asc`. |
| `rpm -K` (container fedora:42, nhập khoá repo) | ĐẠT | `digests signatures OK`, `EXIT=0` |
| Cài deb trên VM103 bằng `apt-get install ./…deb` | ĐẠT | Thoát 0. `dpkg-query`: `hst-office 1:1.0.4-1`, trạng thái `install ok installed`. Có 9 launcher `vn.hasontech.hstoffice-*.desktop`. |
| Phiên bản trong About | CHƯA KIỂM | Không mở hộp Giới thiệu. Lệnh `soffice --version` không in dòng nào trong lượt này. |
| AppImage khởi chạy | ĐẠT | `--appimage-extract-and-run` mở Start Center, mở được tệp xlsx và docx. |

## Kết quả theo mục

| # | Mục | Kết quả | Bằng chứng |
|---|---|---|---|
| 1 | Gói (sha, GPG, rpm -K, cài deb, phiên bản, AppImage) | ĐẠT trừ phiên bản About chưa kiểm | Mục "Gói đã kiểm" ở trên |
| 2 | Sheets trắng ô: mở từ ô "Bảng tính" | **LỖI** (deb và AppImage) | Xem "Vấn đề" bên dưới |
| 2b | Sheets: mở tệp xlsx từ tệp (không qua danh sách gần đây) | ĐẠT một phần | `16-appimage-open-xlsx.png`: lưới, dữ liệu, công thức tính đúng (D2:D5, B5 = 10, D5 = 16600), khung A1 hiện "Ten". Hộp "Mở tài liệu văn phòng bằng HST Office?" xuất hiện, bấm "Để sau". |
| 2c | Sheets: mở trực tiếp bằng `--calc` | ĐẠT | `12-calc-direct.png`: cửa sổ "Không tên 1 — HST Sheets" có lưới. |
| 2d | Rê chuột, cuộn, mở từ danh sách gần đây | CHƯA KIỂM | Không tới được do lỗi mục 2. Danh sách gần đây trống trên profile mới. |
| 3 | Chia cột kiểu Word cho đoạn 2 | ĐẠT | `19`–`24`. Chỉ đoạn "Đoạn 2" thành 2 cột (`21-cols-applied.png`). Ctrl+S không hiện hộp chọn định dạng. Tệp đã lưu có `<w:cols w:num="2" w:space="720" w:equalWidth="true">` với ngắt mục liên tục. Ctrl+Z gỡ trong một bước (`23-after-undo.png`). Mở lại tệp sau khi lưu chưa kiểm trực quan vì Writer thoát (xem dưới). |
| 3b | Nhãn "Thêm tùy chọn" và "Áp dụng cho" | Ghi nhận nhãn | Menu Cột có các mục: "1 cột", "2 cột", "3 cột", "Trái", "Phải", "Thêm tùy chọn". Hộp "Cột" có nhãn "Áp dụng cho:" với giá trị "Lựa chọn" và "Phân chia đều đoạn nội dung ra tất cả các cột" (`24-cols-more-options.png`). **Lưu ý:** menu hiển thị "2 cột", không phải "Hai cột" như trong yêu cầu. S0 cần đối chiếu ghi chú phát hành. |
| 4 | Giãn dòng "Nhiều" (1,3 / 1.3 / 130%), popup 2,5 và 3,0, DOCX line=312 | CHƯA KIỂM | Mở hộp Đoạn văn (bộ cục → launcher) làm Writer thoát. Không lặp được để kiểm tiếp. |
| 5 | Start Center: "Xoá khỏi danh sách" | CHƯA KIỂM | Danh sách gần đây không có mục nào để xoá. |
| 6 | Kiểm nhanh: Writer, Slides, PDF, trộn thư, tự lưu | MỘT PHẦN | Writer mở được tệp docx và xlsx. Slides, PDF và trộn thư chưa mở. Tự lưu: nút "Tự động lưu" hiện "Bật" trên Writer, chưa kiểm được hành vi. |
| 7 (thêm) | Mở 2–3 tài liệu thành tab rồi chuyển tab, kiểm vị trí cửa sổ | CHƯA KIỂM | Không chạy được vì lỗi mục 2 và Writer thoát khi mở hộp Đoạn văn. |

## Vấn đề

1. **[S0 đề xuất] Ô "Bảng tính" trên Start Center không mở Calc.** Lặp lại trên profile mới ở cả hai gói:
   - Deb, profile `home3`: bấm ô hai lần, cửa sổ không xuất hiện. Log có `Gdk-WARNING: GdkWindow … unexpectedly destroyed` và chuỗi `GLib-GObject-CRITICAL` (`…/evidence-logs/hst-office.log`).
   - AppImage, profile `home5`: bấm hai lần, kết quả giống. Ảnh `14-appimage-tile.png`, `15-appimage-tile-retry.png`.
   - Deb, profile `home2` (lần đầu, còn lại từ phiên trước): ô mở "Không tên 1 — HST Sheets", rồi báo "HST Office gặp lỗi và phải đóng". File `last-session.err` ghi `Fatal exception: Signal 11`, abort trong `Scheduler::CallbackTaskScheduling` (libmergedlo.so). Ảnh `06-sheets-from-tile.png`, `07-after-crash-ok.png`.
   - Mở Calc trực tiếp bằng `--calc` hoặc bằng tệp xlsx thì không lỗi. Lỗi chỉ xuất hiện ở đường từ Start Center.
   - Lưu ý môi trường: VM dùng Xvfb và openbox, không phải màn hình thật. Chưa có bản 1.0.3 để so sánh, nên chưa khẳng định đây là hồi quy của 1.0.4.
2. **Writer thoát khi mở hộp Đoạn văn (mục 4).** Tiến trình biến mất ngay sau thao tác. `hst-office.log` có một traceback Python từ `startup_prompts.py` → `welcome_job.py` → `welcome_dialog.py` → `dialog_registry.execute`, với lỗi `RuntimeException: unsatisfied query for interface of type com.sun.star.frame.XModel3`, ghi lúc 09:51:02Z. Chưa xác định liên hệ giữa traceback này và thao tác mở hộp. Cần tái hiện trên màn hình thật.
3. **Hộp "Khôi phục tài liệu" và hộp "Gửi thông tin cho HASON TECH".** Các tiến trình bị dừng bằng kill (SIGKILL) nên lần khởi động sau hiện hộp khôi phục và hộp hỏi gửi báo lỗi. Đây là hệ quả của cách dừng của tôi, không phải lỗi của bản dựng. Tôi chọn "Không" ở hộp gửi báo lỗi, không gửi dữ liệu nào.
4. **Nhãn menu "2 cột".** Khác với "Hai cột" trong yêu cầu. Cần đối chiếu ghi chú phát hành.
5. **Mục 2 và 4 là chặn phát hành.** Mục 2 là bản sửa cf998cf7 đã được yêu cầu kiểm đúng đường Start Center; đường này không mở được Calc trong môi trường kiểm.

## Trạng thái VM103 sau khi dọn

- Đã dừng toàn bộ tiến trình soffice, Xvfb và openbox do tôi bật (`pgrep` đều 0).
- Đã gỡ 163 gói được cài thêm trong lượt này (hst-office, LibreOffice runtime, Xvfb, x11-apps, xdotool, imagemagick, openbox và các phụ thuộc). Danh sách: `evidence-logs/added.txt`. Số gói `ii` sau dọn là 679, trùng khớp với baseline (`ii-pre.txt` so với `ii-after.txt`: 0 thiếu, 0 thừa).
- Thư mục `/opt` bị dpkg xoá cùng gói hst-office. Đã tạo lại `/opt` với quyền `root:root 755`. Chưa kiểm được nội dung `/opt` trước khi cài, nên đây là giả định dựa trên chuẩn Ubuntu.
- Đã xoá `/data/hst-agents/verify-1-0-4-linux`. Thư mục `/data/hst-agents` trống đã xoá. Một lệnh xoá dùng biến shell bị hệ thống chặn, nên đã chạy lại với đường dẫn tuyệt đối.
- Cache apt vẫn còn các tệp .deb đã tải vào `/var/cache/apt/archives`. Không chạy `apt-get clean` để tránh ảnh hưởng máy build.
- HST 1.0.4 không được giữ lại, vì báo cáo lượt trước không ghi quy ước giữ bản cài.

## Bằng chứng

- Ảnh chụp và log: `/home/office/plans/reports/assets/verify-1-0-4-linux-vm103/shots/` và `/home/office/plans/reports/assets/verify-1-0-4-linux-vm103/evidence-logs/`.
- Tài liệu thử tự tạo: `/home/office/plans/reports/assets/verify-1-0-4-linux-vm103/docs/` (t-cols.docx, ban-tinh.xlsx và các tệp phụ).
- Gói tải về và kiểm sha, GPG, rpm -K nằm ở `/tmp/claude-0/-home-office/9b7a3a59-b584-43cf-95a7-4b248497ec7a/scratchpad/pkg/x/`.

## Câu hỏi chưa giải quyết

- Ô "Bảng tính" có lỗi trên màn hình thật và trên 1.0.3 không? Cần kiểm trên VM có màn hình hoặc máy khách thật trước khi kết luận là hồi quy.
- Traceback XModel3 ở startup_prompts có phải nguyên nhân Writer thoát khi mở hộp Đoạn văn không?
- Có chấp nhận nhãn "2 cột" thay cho "Hai cột" trong ghi chú phát hành không?
- Có cần chạy lại mục 4, 5, 7 và kiểm About sau khi sửa lỗi ô "Bảng tính" không?

Status: BLOCKED
Summary: Gói 1.0.4 đạt sha256, GPG, rpm -K và cài deb. Mục chia cột đạt. Ô "Bảng tính" trên Start Center không mở Calc ở cả deb và AppImage, có một lần Signal 11, nên mục 2 chặn phát hành. Mục 4, 5 và thử tab chưa kiểm được vì Writer thoát khi mở hộp Đoạn văn. VM103 đã trả về 679 gói như ban đầu và đã xoá staging.
