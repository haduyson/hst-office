# Kiểm thử E2E cập nhật HST Office 1.0.2 → 1.0.3

Ngày: 21/11/2026, cập nhật 16:35 (Asia/Saigon). Trạng thái: **BLOCKED**. Chưa có bước nào trong kịch bản chính đạt hay trượt trên máy thật, vì hai điểm chặn bên dưới cần S0 quyết định.

## Kết luận

- Gói ứng viên đã đọc được và khớp checksum (MSI và Linux). Điều này chưa chứng minh gì về luồng cập nhật.
- Chưa chạy bước nào của kịch bản trên HST3 hay HST1. Không có ảnh, không có log cài đặt.
- **Chặn 1 (HST1):** máy có hồ sơ người dùng đang dùng thật (xem bảng máy). Theo quy tắc S0, không gỡ, không ghi đè. Dừng.
- **Chặn 2 (feed thử):** gói phát hành không đọc được biến `HST_UPDATE_TEST_URL`. Cấu hình feed trong bản phát hành cố định ở `office.hasontech.vn`. Không có khóa cấu hình nào trỏ feed đi nơi khác. Muốn trỏ tới feed cục bộ cần gói thử có dấu test (`build-extensions.py --update-test-mode`), không phải gói ứng viên.

## Cập nhật sau chỉ đạo S0 (17:25)

S0 đã trả lời: dùng gói thử test-mode (admin image từ MSI batch-06 `19e7`, feed thử cục bộ); HST1 dừng; trên HST3 dùng tài khoản `kiemtra`, sao lưu hồ sơ vào `C:\hst-test\update-e2e\profile-backup`, không sửa hosts, không đụng hồ sơ `Admin`. Ảnh gửi `main` khi có.

Đã làm:
- **Unit (đạt):** `test_update_prepare`, `test_update_installer`, `test_update_helper`: 51 test OK, chạy trên worktree `/home/wt-103-updater` (nhánh `fix/updater-1.0.3`, `a5f0011b`), không ghi bytecode. Gồm sai hash, sai kích thước, tải ít hơn khai báo, chữ ký manifest sai, file thiếu (đây là lỗi 404, không phải đứt mạng giữa chừng), hủy xóa file dở.
- **Tìm MSI 1.0.2:** không có trên máy chủ tester. HST5 có `D:\hst-test\updater-103\msi\HSTOffice_1.0.2_Win_x86-64_en-US_vi.msi` (250 863 616 byte). HST3 có `D:\hst-test\equation\pkg\...` (252 313 600 byte, không rõ có phải bản phát hành). Chưa kiểm SHA256.

Chưa làm, vì cần công việc lớn hơn:
- Chưa dựng baseline 1.0.2 test-mode trên HST3. Bản 1.0.2 phát hành đang cài trên HST3 không đọc được feed thử, nên không dùng làm baseline. Cần gỡ và cài lại bằng admin image test-mode từ MSI 1.0.2 đã xác minh, rồi trả lại bản phát hành khi xong.
- Chưa chạy luồng "Cập nhật ngay" trên Windows. Harness popup hiện có chỉ kiểm thông báo, không kiểm tải, cài và mở lại. Các bước này cần viết mới.
- Chưa có ảnh.
- Chưa tự kiểm tra đổi 1 byte trên feed thử và dừng feed giữa lúc tải.

## Bảng đạt/trượt

Chưa có bước nào chạy. Kết quả đều là "chưa chạy".

| Bước | HST3 | HST1 | Ghi chú |
|---|---|---|---|
| Thông báo có 1.0.3 | chưa chạy | chặn | Cần feed thử (chặn 2) |
| Bấm "Cập nhật ngay", tải, kiểm SHA256 | chưa chạy | chặn | Cần feed thử |
| Cài, mở lại đúng 1.0.3 | chưa chạy | chặn | Cần feed thử và quyết định về HST1 |
| Giữ hồ sơ (tuỳ chọn, gần đây, ribbon) | chưa chạy | chặn | |
| Mất mạng giữa lúc tải | chưa chạy | chặn | |
| Sai checksum: từ chối, không cài | chưa chạy | chặn | Có thể kiểm bằng unit test, chưa chạy |
| Bấm "Để sau" | chưa chạy | chặn | |
| Không có quyền quản trị (UAC) | chưa chạy | chặn | |

## Máy và trạng thái

**HST3 (U2U-SEO3, 192.168.1.123), Windows 11 Pro N 22631**
- Đang cài HST Office 1.0.2.10000 tại `C:\Program Files\HSTOffice\`. Đây là baseline cần thiết, không cần gỡ.
- Phiên console `kiemtra` đang Active. Không có tiến trình soffice.
- Hồ sơ `Admin` có 857 tệp HSTOffice, 255 mục gần đây, Desktop đổi ngày 20/11. Hồ sơ `kiemtra` có 992 tệp. Trông như đã dùng, chưa rõ có phải dữ liệu người dùng thật không.
- Hosts chỉ chặn `system.hasontech.vn`, không chặn `office.hasontech.vn`. **Không bấm "Kiểm tra cập nhật" trên HST3** khi chưa có feed thử: máy sẽ gọi feed thật.

**HST1 (U2U-SEO1, 192.168.1.121), Windows 11 Pro 22631**
- Đang cài HST Office 1.0.3.10000 (bản rc), không đổi.
- Hồ sơ `Admin` đang dùng thật hôm nay: Documents đổi 15:37, Downloads 272 tệp đổi 15:39, 166 mục gần đây, HSTOffice 895 tệp.
- Theo quy tắc: không gỡ hay ghi đè. Không tạo tài khoản Windows mới, vì việc đó nằm ngoài phạm vi cho phép (chỉ HST Office và `C:\hst-test`).
- Token USB VNPT-CA, máy in, driver: không chạm.

Mỗi máy đã có thư mục `C:\hst-test\update-e2e` do script đọc tạo ra. Lock `C:\hst-test\console-lock.txt` đã được tạo rồi xóa sau mỗi lượt đọc trên cả hai máy. Không có tiến trình nào được khởi động. Không có Xvfb.

## Kiểm tra gói ứng viên

- MSI batch-06 `q261121-141747-19e7`: SHA256 `abc83cc557c6e38f3189081d56730b1e8dcb2c3a8a5083d87ad4458e495ce689`, khớp `SHA256SUMS`.
- Linux `q261121-141750-8c58`: `.deb`, `.rpm`, `.AppImage` đều OK theo `sha256sum -c`.
- Gói phát hành cuối (đợt gom 7, khoảng 19:30): chưa có. Phải chạy lại kiểm checksum khi S0 gửi đường dẫn.

## Nguyên nhân và đường sửa

1. **HST1 có hồ sơ người dùng thật.** Không phải lỗi sản phẩm. Quyết định: S0 chọn một trong các cách sau.
   - Dừng HST1, không dùng cho kịch bản cài đặt.
   - Cho phép HST1 chạy trên một tài khoản Windows riêng. Việc này phải được S0 đồng ý vì nó tạo thay đổi ngoài HST Office và `C:\hst-test`.
   - Chỉ dùng HST1 cho kiểm chỉ đọc, như đã làm hôm nay.
2. **Feed thử không có trong bản phát hành.** Nguồn: `extensions/hst-vietnamese-tools/python/hst_office/update_fetch.py` dòng 12–14 (biến chỉ có tác dụng với gói test); `scripts/build-extensions.py` dòng 5, 11, 97 (cờ `--update-test-mode`); `docs/UPDATE_CHECK.md` mục "Kiểm thử". Các đợt trước (`popup/win7`, `tests/runtime/update-popup-drive-windows.py` dòng 8–9, 107) dùng admin image `msiexec /a` với gói `.oxt` thử. Cần làm lại cùng cách cho 1.0.2 và 1.0.3, tức là gói thử tách khỏi gói ứng viên. Sự khác biệt là dấu test và URL; đây là khác biệt cần S0 chấp nhận.

## Câu hỏi cần S0 trả lời

1. Có chấp nhận dùng gói thử (cùng mã, khác dấu test và URL) làm đại diện cho gói ứng viên? Nếu không, phải có bản build test-mode từ build queue.
2. HST1: chọn dừng, hay tài khoản Windows riêng (cần đồng ý vì nằm ngoài phạm vi ban đầu)?
3. HST3: hồ sơ `Admin` và `kiemtra` có phải dữ liệu thật cần giữ không? Nếu có, dùng hồ sơ mới cho kịch bản.
4. Khi nào có đường dẫn gói phát hành cuối (đợt 7)?

## Dọn dẹp

- Lock đã được trả lại trên cả HST1 và HST3.
- Không có tiến trình, cài đặt hay thay đổi cấu hình nào được thực hiện.
- Bằng chứng nằm ở `/data/hst-agents/update-e2e-103/`: `recon-output-2026-11-21-1633.txt`, `recon.ps1`, `profiles.ps1`.
- Chưa có ảnh vì chưa chạy bước giao diện nào.
