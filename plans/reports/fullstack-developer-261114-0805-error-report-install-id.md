# Báo lỗi kèm mã máy ẩn danh + đếm lượt hiển thị banner luôn bật

Nhánh `feat/error-report-install-id` (từ `origin/rc/1.0.2-batch5`), commit `cef024e`, đã push. Worktree `/home/wt-report-install-id`.

## Kết quả

Đã xong cả hai quyết định của chủ dự án (08:05 và 08:1x ngày 14/11) và đã kiểm trên gói Linux build từ hàng đợi.

- **Báo lỗi (hộp thoại, lời hỏi sau sự cố, thư điện tử dự phòng):** có thêm trường JSON cấp cao nhất `installId`. Trường này chỉ có khi ô "Gửi mã máy ẩn danh" đang bật **và** hồ sơ đã có mã hợp lệ. Báo cáo chỉ đọc mã, không bao giờ tạo mã. Bộ lọc vẫn thay mọi UUID trong mô tả và nhật ký bằng `<ID>`, nên mã chỉ nằm ở trường riêng của nó.
- **Hộp thoại:** nhãn mới "Thông tin luôn gửi kèm, cùng mã máy ẩn danh (nếu bật):". "Xem nội dung sẽ gửi" hiện trường `installId`. Thư dự phòng có dòng "Mã máy ẩn danh: …".
- **Máy chủ:** api-contract.md ghi "Unknown fields are ignored", nên không phải dừng. Đã ghi `installId` vào hợp đồng là trường tùy chọn (từ 1.0.2) và đã nhắn phần việc phía máy chủ cho điều phối.
- **Banner:** việc đếm và báo cáo lượt hiển thị không còn phụ thuộc `SendInstallId` và không tắt được. Báo cáo vẫn chỉ gồm con số tổng theo ngày và theo banner, không có mã máy.
- **Tùy chọn ▸ HST Office ▸ Cập nhật:** nhãn ô thành "Gửi mã máy ẩn danh khi kiểm tra cập nhật và báo lỗi (giúp HASON TECH biết số máy đang dùng)". Ghi chú bên dưới nói mã được gửi cùng kiểm tra cập nhật và báo cáo lỗi; trang này không nhắc tới banner.
- **Tài liệu:**
  - `docs/PRIVACY.md`: mục mã máy (gửi khi nào, dùng để thống kê ẩn danh và gom báo cáo cùng máy, bỏ chọn thì dừng cả hai), mục báo cáo lỗi, và mục banner (luôn bật).
  - `docs/BANNERS.md`, `docs/UPDATE_ADMIN.md`, `docs/UPDATE_CHECK.md`.
  - Trợ giúp `lien-he.html` và trang web `huong-dan/lien-he`.
  - Trang web `quyen-rieng-tu`: bỏ hẳn mục Banner, đánh số lại các mục, và sửa câu "mã chỉ đi kèm kiểm tra cập nhật".

## Kiểm tra

| Kiểm tra | Kết quả |
|---|---|
| `tests/unit` (toàn bộ) | 2053 OK, 11 skipped |
| Test mới `tests/unit/test_error_report_install_id.py` | 16 OK: bật / tắt / chưa có mã / mã sai, không tạo mã, xem trước của hộp thoại (user và crash), thư dự phòng, máy chủ giả theo hợp đồng |
| `scripts/check-authored-lines.py` | 0 lỗi |
| `fresh-apply2.sh` | dòng cuối `0` |
| gla11y | không áp dụng (không sửa `.ui`; chỉ sửa `Update.xdl`) |
| Build | `q261114-083350-76fd`, linux, xong (.deb/.rpm/.AppImage) |
| Chạy thật trên .deb dưới Xvfb, trong network namespace riêng (chỉ có loopback; system.hasontech.vn bị chặn) | 35/35 PASS |

Chi tiết lần chạy thật:
- Bật + có mã: thân POST có `installId`, xem trước có `installId`, mailto (sau khi máy chủ giả trả 503) có "Mã máy ẩn danh: …".
- Tắt + có mã, và bật + chưa có mã: thân POST và mailto không có mã, không có UUID nào ngoài `reportId`, và hồ sơ không bị tạo mã.
- Banner: lượt hiển thị được đếm ở cả ba trường hợp, kể cả khi `SendInstallId=false`.
- Ảnh trang Tùy chọn: nhãn mới xuống đúng 2 dòng, không bị cắt.

Gói phát hành bỏ qua `HST_ERROR_REPORT_TEST_URL`. Vì vậy chỉ thay `data/release.json` bằng dấu bản thử (`update_test_mode`); mã Python trong gói giống hệt nhánh (đã so `diff`).

Bằng chứng (thân POST, mailto, ảnh chụp, kết quả, script) ở `/data/hst-agents/scratch-keep/error-report-install-id-261114/`. Đã dừng Xvfb :158 và mọi soffice của lần chạy, đã gỡ ACL tạm và xóa gói đã giải nén.

## Phía máy chủ (đã nhắn điều phối)

- Trường `installId`: chuỗi UUID v4 viết thường, tùy chọn; `null` coi như không có.
- Nếu giá trị sai, máy chủ nên bỏ trường đó thay vì trả 400.
- Lưu trường này có chỉ mục.
- Trang quản trị "Báo cáo lỗi": popup hiện "Mã máy ẩn danh" (chữ đơn cách, có nút sao chép), kèm cách lọc hoặc liên kết tới các báo cáo cùng mã.

## Lưu ý

- **Chuỗi tiếng Anh:** hộp thoại báo lỗi chỉ có tiếng Việt (`error_report_texts.py`: "HST commands are Vietnamese in every UI language"). Không có bản tiếng Anh nào để sửa, nên tiếng Anh chỉ có trong `api-contract.md`, `BANNERS.md` và docstring. Nếu muốn có giao diện tiếng Anh thì đó là việc riêng.
- **Trang web:** `website/office.hasontech.vn` (`quyen-rieng-tu`, `huong-dan/lien-he`) đã sửa trong nhánh này nhưng chưa deploy. Trang web đang chạy vẫn nói mã chỉ đi kèm kiểm tra cập nhật và còn mục Banner cho tới khi deploy.
- **Test chập chờn:** chạy toàn bộ `tests/unit` lần đầu có 1 lỗi dọn thư mục tạm ở `update_helper_harness.py` (`Directory not empty: /tmp/hst-helper's …`). Hai lần chạy lại đều OK. Lỗi này không liên quan tới thay đổi.
- **Dữ liệu cũ:** từ bản này, máy đã bỏ chọn ô vẫn gửi số lượt hiển thị đã lưu từ trước (tối đa 7 ngày) ở lần làm mới banner kế tiếp. Đây là hệ quả tất yếu của việc "luôn bật".

Status: DONE_WITH_CONCERNS
Summary: Báo lỗi gửi kèm `installId` chỉ khi ô bật và đã có mã (hộp thoại, sau sự cố, thư dự phòng, xem trước). Đếm lượt hiển thị banner luôn bật, tách khỏi `SendInstallId`. Tài liệu, trang Tùy chọn và trang web đã cập nhật. Unit test, kiểm số dòng, fresh-apply, build và 35 kiểm tra trên gói đều đạt; nhánh đã push.
Concerns: hộp thoại không có chuỗi tiếng Anh để sửa (chỉ có tiếng Việt); trang web cần deploy; máy chủ cần lưu và hiện `installId`; một test dọn thư mục tạm chập chờn, không liên quan.
