---
title: "Banner impressions (lượt hiển thị banner)"
status: server live 12/11 11:5x; client in main for 1.0.2
owner_decision: "12/11/2026 10:42 — chủ dự án: có theo dõi lượt hiển thị banner"
target: client in 1.0.2; server live before 1.0.2 ships
---

# Lượt hiển thị banner

## Outcome
Trang Banner trên system.hasontech.vn hiện, theo ngày và theo từng banner: lượt hiển thị, lượt bấm (đã có), tỉ lệ bấm (CTR), số máy gửi báo cáo.

## Contract v1 (client → server)
- `POST https://system.hasontech.vn/hst-office/impressions`, `Content-Type: application/json`, `User-Agent: HSTOffice/<release>`, tối đa 8 KiB.
- Body: `{"schemaVersion":1,"release":"1.0.2","days":[{"day":"2026-11-12","counts":{"aios":34,"hst-post":12}}]}`
  - `day`: ngày giờ máy (YYYY-MM-DD), tối đa 7 ngày, không có ngày tương lai quá 1 ngày so với giờ server (UTC+7).
  - `counts`: id banner `[a-z0-9][a-z0-9-]{0,63}`, số nguyên 1…5000 mỗi id mỗi ngày, tối đa 24 id/ngày.
- Không mã máy, không IP lưu, không tên tài liệu/hệ điều hành ngoài User-Agent.
- Server trả `204` khi nhận (kể cả id lạ: bỏ qua id lạ), `400` khi sai schema, `413` khi quá lớn, `429` khi giới hạn tần suất. Client xóa dữ liệu đã gửi khi nhận 2xx hoặc 400; giữ lại khi lỗi mạng/5xx/429.

## Định nghĩa một lượt hiển thị
Một thẻ banner được vẽ trong một cửa sổ đang hiện (không thu nhỏ, dải lệnh đang hiện thẻ) và đứng yên ít nhất 1 giây. Mỗi lần xoay sang thẻ khác là một lượt mới; một cửa sổ đứng yên một thẻ chỉ tính 1 lượt cho tới khi đổi thẻ. Đếm theo id và theo ngày, lưu trong hồ sơ người dùng.

## Gửi
Cùng nhịp làm mới feed banner (tối đa 1 lần/86 400 giây, chung khóa với feed), ngoài luồng giao diện, deadline 5 giây. Không gửi nếu người dùng tắt `SendInstallId` (người đã tắt đếm máy thì không đếm gì thêm) hoặc khi chưa có khóa công khai banner (đường chỉ-dùng-nội-dung-cài-sẵn).

## Phases
- Client (hst-office, nhánh `feat/banner-impressions`, worktree `/home/wt-banner-imp`): fullstack-developer.
- Server (system.hasontech.vn, nhánh `feat/banner-impressions`, worktree `/home/wt-sys-banner-imp`): fullstack-developer.
- S0: review, merge client vào 1.0.2; deploy server qua phiên hstsystem/remote khi anh/chị duyệt.

## Kết quả
- 12/11 11:47–11:55: system.hasontech.vn deploy 2ca7ac9 (banner impressions + Lượt cập nhật). Backup DB /root/backup-hst-system/hst-system-20261112-1147-before-update-stats.sql.gz, nginx bak-20261112 trên .158. Migration 0011. Kiểm: GET 405, POST id lạ 204, sai schema 400; 6 site cùng máy giữ mã HTTP; bảng cập nhật đã có số từ nguồn.
- Client: main 1d61cde (+series `hst-ribbon-banner-impressions.patch`), Linux full build đang chạy để biên dịch widget. Còn: thử GUI 3 hệ (1 giây, thu nhỏ; Wayland).
