---
title: "Phiên bản trước + tự lưu khôi phục 3 phút (1.0.2)"
status: in-progress
owner_decision: "12/11/2026 11:59 — đồng ý cả 4 điểm; làm Phiên bản trước trong 1.0.2"
---

# Phiên bản trước và tự lưu khôi phục

## Outcome
1. Mặc định tự lưu thông tin khôi phục 3 phút (thay 10). Không bật tự lưu thẳng vào tệp.
2. Lệnh **Tệp ▸ Phiên bản trước…** (Writer, Sheets, Slides): xem/khôi phục các bản đã bị lưu đè.
3. Trang hướng dẫn: khôi phục khi máy tắt đột ngột + Phiên bản trước.

## Quyết định của chủ dự án
- Giữ tối đa **10 bản hoặc 30 ngày** mỗi tệp; toàn kho tối đa **2 GB** (xóa bản cũ nhất khi vượt).
- Có ô **tắt** trong Tùy chọn ▸ HST Office, nút **Xóa toàn bộ phiên bản đã lưu**, khóa được cho cả máy (cấu hình quản trị như các cài đặt cập nhật).

## Acceptance criteria
- Mỗi lần lưu một tệp đã tồn tại trên đĩa (mọi định dạng), bản trên đĩa ngay trước khi ghi đè được chép vào kho trong hồ sơ người dùng, ngoài luồng giao diện; không chép khi nội dung giống hệt bản mới nhất trong kho (so sha256), khi tệp > 100 MB, khi tính năng tắt.
- Kho tách theo đường dẫn đầy đủ của tệp (hai tệp trùng tên khác thư mục không lẫn nhau); có metadata (đường dẫn gốc, thời điểm, kích thước, sha256).
- Hộp thoại liệt kê bản theo giờ lưu (giờ máy, tiếng Việt), nút **Mở xem** (chỉ đọc, bản sao tạm) và **Khôi phục** (cất bản hiện tại thành một phiên bản trước rồi thay; tài liệu đang mở được tải lại). Thông báo rõ khi chưa có phiên bản nào.
- Lưu trên ổ mạng/USB chậm không làm treo giao diện; lỗi chép không bao giờ chặn việc lưu, chỉ ghi nhật ký.
- Dọn kho đúng giới hạn 10 bản / 30 ngày / 2 GB.
- Unit test cho kho (chép, trùng, giới hạn, dọn, khôi phục, đường dẫn Unicode tiếng Việt, tên trùng khác thư mục); kiểm tra GUI trên Windows thật (HST4/HST5) trước khi phát hành.

## Phases
- Phase 1 (fullstack-developer, worktree `/home/wt-prev-versions`, nhánh `feat/previous-versions`): toàn bộ.
- S0: review, merge vào main (1.0.2), thử GUI 3 hệ.
