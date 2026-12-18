# Sửa test chập chờn test_update_helper_linux_packages

Nhánh `fix/flaky-update-helper-test` (từ 4fe37a3a), chỉ đổi `tests/unit/update_helper_harness.py` (+19/-3). Không đụng mã sản phẩm.

## Nguyên nhân thật
Thư mục tạm đã riêng cho mỗi test (`tempfile`, tên ngẫu nhiên), nên không phải đụng tên giữa các test song song. Nguyên nhân: helper cập nhật chạy lại ứng dụng bằng `setsid nohup "$SOFFICE" &` (đúng thiết kế, tách rời). Bản stub soffice ghi tệp `relaunch` (hoặc `relaunch-env`) vào thư mục tạm sau khi helper đã thoát. Các test không gọi `wait_for_file` (ví dụ test chữ ký rpm, test AppImage thay tại chỗ) dọn thư mục trong lúc stub còn đang ghi, nên `rmdir` báo "Directory not empty". Đây là tiến trình con của stub trong test, không phải helper bỏ rơi tiến trình thật, nên không cần báo coordinator.

## Cách sửa
`ShellHarness` dùng `tempfile.mkdtemp` và dọn bằng `remove_root`: thử `shutil.rmtree` lại (50 ms một lần, tối đa 10 giây) cho tới khi stub ghi xong. Quá hạn vẫn ném lỗi, không nuốt lỗi, không dùng `ignore_cleanup_errors`. Các khẳng định của test giữ nguyên.

## Kiểm chứng
- Trước: chạy 4 bản song song cùng 8 vòng tải nền (nice 19), 32 lượt trượt 1 lần (đúng lỗi "Directory not empty: /tmp/hst-helper's ...").
- Sau: cùng điều kiện, 4 x 30 = 120 lượt, 0 lần trượt.
- Toàn bộ `tests/unit`: 2345 test, OK (skipped=11), 363 giây.
- Tiến trình tải nền đã dừng (trap-kill). Không build, không `train add`.
