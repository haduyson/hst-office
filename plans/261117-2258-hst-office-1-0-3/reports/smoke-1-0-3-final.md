# Smoke test HST Office 1.0.3 (phát hành tối 21/11/2026)

Thời gian lập báo cáo: 21/11/2026, khoảng 18:58 giờ Asia/Saigon.
Trạng thái: **chưa hoàn tất**. Đã kiểm gói, cài đè MSI trên HST3, một phần Tự động lưu trên Linux. Chưa kiểm xong phần lớn checklist (xem mục "Chưa kiểm").

## Kết quả tổng quát

- Gói: cả hai job đều `done`, SHA256SUMS khớp toàn bộ tệp.
- MSI 1.0.3 cài đè lên 1.0.2 trên HST3 (tài khoản kiemtra): thành công, không lỗi trong log. Hồ sơ giữ nguyên.
- Tự động lưu trên Linux: nút hiện đúng vị trí và trạng thái Bật. Tệp .docx tự lưu sau khoảng 3,5 phút. Ctrl+Z vẫn hoàn tác. Tệp .doc và tệp chỉ đọc không đổi.
- Một điểm bất thường cần xem lại: tệp .docx trong thư mục chỉ đọc (chmod 555) vẫn được ghi đè, không có "Tạm dừng". Xem mục "Vấn đề".
- Chưa kiểm được: tắt/bật, mở lại, toàn bộ bài Tự động lưu trên Windows HST5, ảnh giao diện tối và 125 %, tương phản cao, hộp Giới thiệu, và phần còn lại của checklist.
- HST3 đã được trả về 1.0.2 như cũ.

## 1. Checksum gói

- Job MSI `q261121-174033-3b16`: tệp `HSTOffice_1.0.3_Win_x86-64_en-US_vi.msi`, SHA256 `c2fec31009567ee1c4d2654bcc91ab03f3497ae5ea522c5c157a634a0b02af72`, khớp SHA256SUMS. Build từ commit `864eb92001f1fca040982b963fba1608f03d2b8f`.
- Job Linux `q261121-174039-4ce4`: `.deb`, `.rpm`, `.AppImage` đều `OK` theo SHA256SUMS.
- Script `check-msi-upgrade.py --msi`: 4 dòng Upgrade, 0 lỗi.
- Script `check-msi-no-cli.py --msi`: 0 lỗi.
- Phiên bản đóng gói `.deb` là `1:1.0.3-1`, cùng dạng epoch với gói 1.0.2 (`1:1.0.2-1`).

## 2. Cài đè trên HST3 (Windows, tài khoản kiemtra)

- Trước khi cài: HST Office 1.0.2 (ProductVersion 1.0.2.10000), 5667 tệp trong `C:\Program Files\HSTOffice\`, hồ sơ `C:\Users\kiemtra\AppData\Roaming\HSTOffice` có 992 tệp, 63 mục gần đây.
- Sao lưu trước khi cài: hồ sơ roaming (992 tệp) và bản MSI 1.0.2 đã cài (lấy từ `C:\Windows\Installer`, ProductVersion 1.0.2.10000).
- Cài: `msiexec /i ... /qn`, exit 0, log `install-103.log` không có lỗi 1603 hay mã trả về 3.
- Sau cài: đăng ký `HST Office 1.0.3` (1.0.3.10000), `soffice.exe` ProductVersion 1.0.3, 5739 tệp trong thư mục cài. Hồ sơ vẫn 992 tệp, 63 mục gần đây không đổi.
- Hộp Giới thiệu: **chưa xem bằng mắt**. Có bằng chứng gián tiếp là phiên bản file và đăng ký hệ thống.
- Ảnh cửa sổ Writer sau cài (tệp Bao-cao.docx): `/data/hst-agents/smoke-103/win-hst3/hst3-writer-light-top-crop.png`. Nút "Tự động lưu" ở đầu hàng thẻ, trạng thái Bật.
- Khôi phục 1.0.2: gỡ 1.0.3 (exit 0), cài lại MSI 1.0.2 đã sao lưu (exit 0, phiên bản 1.0.2.10000), khôi phục hồ sơ (992 tệp). So sánh SHA256 của tệp cài với mốc 1.0.2: 0 khác biệt.
- Log: `/data/hst-agents/smoke-103/win-hst3/logs/` (install-103.log, uninstall-103.log, install-102-restore.log).

## 3. Tự động lưu

### Linux (.deb đã giải nén tại `/data/hst-agents/smoke-103/linux/deb-extract/opt/hst-office1.0`)

- Ảnh nút: `/data/hst-agents/smoke-103/linux/shots-direct/writer-docx-saved-top.png` và `writer-docx-saved-full.png`. Nút "Tự động lưu" Bật ở đầu hàng thẻ.
- Harness gốc `autosave_linux.py` không chạy được: không đọc được nút qua cây truy cập UNO (XAccessible trả về None trên cửa sổ, kể cả khi thử AT-SPI). Đã sao chép và vá cục bộ ở `/data/hst-agents/smoke-103/autosave-harness/`, nhưng vẫn không đọc được nút. Các chế độ `shots` và `checks` gốc chưa hoàn tất.
- Kịch bản hành vi `behaviour_linux.py` (chạy 18:49–18:54):
  - `a-docx.docx`: SHA đổi sau cửa sổ 3,5 phút (kích thước 4989 → 5461 byte). Tự lưu đã chạy.
  - Ctrl+Z trên `a-docx.docx`: hoàn tác được, văn bản trở về "Nội dung ban đầu.".
  - `b-doc.doc`: SHA không đổi.
  - `c-readonly.docx` (chmod 444, mở chỉ đọc): SHA không đổi.
  - `d-blocked.docx` (thư mục chmod 555): SHA đổi, tức là vẫn được ghi. Xem "Vấn đề".
- Không kiểm được: trạng thái nút qua status listener (không có dispatch cho `.uno:HstAutoSave`, `dispatch_found` là false cho mọi tài liệu), tắt/bật, đóng mở lại (bước này bị lỗi `NoneType` khi tắt), tệp chưa lưu với chú thích "Hãy lưu tệp trước", đếm phiên bản trước.

### Windows HST3

- Chỉ có ảnh nút Bật trên Writer sau cài đè. Không chạy bài hành vi nào trên HST3 (không đủ thời gian và không có harness Windows cho nút).

### Windows HST5

- Chưa làm. Khóa console HST5 đang FREE, chưa lấy.

## 4. Các mục còn lại trong checklist

Chưa kiểm: Linux `.rpm` và `.AppImage`, cài và mở trên Linux, toàn bộ 3a (lớp áo sáng/tối, 100/125 %, tương phản cao, tab "Không tên 1 ●", menu chuột phải), Alt+\, Ctrl+Alt+Q, bố cục Vietnamese, OMML, bỏ viền, Ctrl+E ảnh, xóa định dạng, dán web tối, Sheets (Tự điền nhanh, SEQUENCE, VBA, VND), PDF, Writer ảnh giữ chỉnh sửa, và Giới thiệu bằng mắt. Các mục này thuộc nhóm thử nghiệm giao diện và cần cả máy HST5 lẫn Linux GUI.

## Vấn đề

1. **Thư mục chỉ đọc không chặn lưu.** Thư mục chmod 555 (do root tạo, tệp thuộc hstbuild) không làm autosave dừng. LibreOffice ghi đè tệp tại chỗ. Spec yêu cầu "Tạm dừng" và không có hộp thoại. Chưa rõ đây là lỗi sản phẩm hay do cách tạo thử nghiệm (ví dụ thư mục cần chặn cả việc tạo tệp tạm, hoặc tệp cần chmod 444). Cần kiểm lại với đúng điều kiện: chặn ghi cả thư mục lẫn tệp.
2. **Harness gốc không dùng được ở môi trường này.** `autosave_linux.py` không đọc được nút. Cần người giữ harness xem lại.
3. **Lệnh `.uno:HstAutoSave` không truy cập được qua UNO** trên tài liệu của kịch bản. Không kiểm được trạng thái bật/tắt bằng API.
4. **Hộp Giới thiệu chưa được chụp.** Phiên bản file và đăng ký hệ thống đều cho 1.0.3, nhưng chưa có ảnh.
5. **Xvfb `:483` vẫn đang chạy** (PID 1968986). Lệnh dừng bị bộ phân loại quyền từ chối, nên chưa dừng được. Cần người có quyền dừng tiến trình này, hoặc cho phép tôi dừng.
6. Watcher build `/data/hst-agents/smoke-103/watch-builds.sh` không ghi log sau 17:43 dù cả hai job đã `done`. Không ảnh hưởng kết quả vì đã kiểm trực tiếp trạng thái job.

## Trạng thái máy sau phiên

- HST3: 1.0.2, hồ sơ khôi phục, khóa console đã trả (FREE), D:\hst-test\smoke-103 đã xóa. Writer đã được đóng.
- HST5: không đụng tới, khóa FREE.
- Linux: Xvfb `:483` vẫn chạy (xem mục 5). Không còn tiến trình office của kịch bản.
- Thư mục smoke: `/data/hst-agents/smoke-103/` (ảnh, log, harness vá, script PowerShell).

## Câu hỏi chưa giải quyết

- Thư mục chỉ đọc có đúng là điều kiện "Tạm dừng" theo spec không, hay cần kiểm với cách chặn khác?
- Ai dừng Xvfb `:483`?
- Có cho phép tiếp tục HST5 (lấy khóa console, bài Tự động lưu, ảnh tối/125 %/tương phản cao) trong phiên này không?
