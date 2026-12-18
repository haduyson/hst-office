# 1.0.6: nhãn, dữ liệu, ảnh chia sẻ (việc 2, 5, 6, 18)

Status: DONE_WITH_CONCERNS

| Mục | Kết quả | Ghi chú |
|---|---|---|
| 2. Số trong thông báo xlsx | Đã sửa mã, **chưa build, chờ rc** | Patch mới `hst-calc-recalc-note-ui-numbers.patch`, nối cuối `series` |
| 5a. Glossary "Insert Rows/Columns" | Xong | "Chèn hàng" / "Chèn cột" |
| 5b. Bốn câu nhãn | Xong (dữ liệu + test), chưa thấy trên bản dựng | Override, từ khóa Tìm tính năng, hướng dẫn trong ứng dụng |
| 6. Ảnh chia sẻ hai trang hướng dẫn | Xong, đã sinh ảnh, chưa triển khai web | `huong-dan-cong-thuc-toan.jpg`, `huong-dan-tro-ly-ai.jpg` |
| 18. Hộp "Lựa chọn mẫu"/"Chèn trang", lưu .otp | **Bỏ, không kiểm** | HST4 bận ở hai lần kiểm (20:39 và 20:42) |

Nhánh `feat/106-labels-data` (từ `origin/main` 8a23b05a), đã đẩy, HEAD `bb9398f7`, chưa gộp. Không đổi VERSION, không tag, không phát hành. Worktree đã xóa.

Commit: `60965dc1` (việc 6), `3ae2bb50` (5a), `ccd4e153` (2), `bb9398f7` (5b).

## Kiểm tra

- Series 629 patch gốc áp fuzz 0 trên cây dựng từ tarball 26.8.3.1 trong thư mục tạm; patch mới áp tiếp fuzz 0. Cây tạm đã xóa.
- Unit test Python, chạy từng tệp: 441 tệp, 3605 test, 2 tệp báo lỗi:
  - `test_mail_merge_design` (ImportError `XCallback`): lỗi y hệt trên `origin/main`, có sẵn.
  - `test_version_capture` (`Directory not empty`): chỉ lỗi khi chạy song song, chạy lại riêng đạt 12/12.
- `check-access-keys.py --strict` (snapshot): 0 lỗi strict. `check-authored-lines.py`, `check-doc-links.py`: đạt.
- `apply-overrides.py` trên cây đã vá: 4328 dòng, 0 lỗi; đọc lại `.po` thấy đúng nhãn mới.
- Không gửi job build nào. VM103 đã xóa; theo chỉ đạo, không build trên DevServer và không gửi job Windows.

## 2. Số trong thông báo xlsx

Nguyên nhân: `hst-calc-xlsx-recalc-progress.patch` định dạng số theo `ScGlobal::getLocaleData()` (ngôn ngữ định dạng của máy, en-US trên HST4), không theo giao diện. Patch mới dùng `Application::GetSettings().GetUILocaleDataWrapper()` cho cả số công thức và số giây: giao diện vi ra "453.000", en ra "453,000". Số trong ô không đổi.

**Phần C++ chưa build, chờ rc.** Cách gọi giống `sw/source/uibase/app/hstsetasdefault.cxx` đã có trong series. Khi kiểm rc: mở tệp xlsx lớn không lưu kết quả công thức, giao diện tiếng Việt, vùng en-US.

## 5b. Nhãn

| Lệnh / nút | Cũ | Mới |
|---|---|---|
| AutoSum (lệnh và hai nút ribbon Sheets) | Tự tính tổng | Tự động tính tổng |
| HandleDuplicateRecords (lệnh và nút) | Xóa trùng lặp | Loại bỏ trùng lặp |
| InsertObjectStarMath, InsertMath, nút ribbon Writer | Công thức mới | Phương trình (giữ phím H) |
| `.uno:TrackChanges` của Writer | Bản ghi | Ghi lại thay đổi |
| `.uno:ShowTrackedChanges` | Hiện thay đổi được theo dõi | Hiện thay đổi |

- Tên cũ là từ khóa Tìm tính năng. Thêm mục `.uno:InsertMath` vì Slides/Draw trước đó không có từ khóa cho lệnh này.
- Cập nhật `data/ribbon/ribbon-v3.json` (chữ trong thiết kế, không đổi patch cũ), `docs/L10N_GLOSSARY.md`, ba trang hướng dẫn trong extension (`cong-thuc-toan`, `phim-tat`, `lenh-quen-thuoc`).
- Trang hướng dẫn trên web vẫn ghi tên cũ cho tới lượt `sync-help.py` theo tag phát hành.
- Nhãn "Trang chiếu mới" của Draw: không đụng.
- Chưa kiểm bề rộng ribbon trên bản dựng; "Tự động tính tổng" và "Loại bỏ trùng lặp" dài hơn tên cũ. Test mô phỏng xếp ribbon (`test_ribbon_v3_pack`) đạt.

## 6. Ảnh chia sẻ

Thêm hai mục vào `scripts/og/pages.json`, sinh ảnh bằng `render-og-images.py --only` (thêm `--chromium` vì bản Chromium cài sẵn lệch phiên bản Playwright), thẻ meta của hai trang đã trỏ ảnh riêng. Phụ đề không nhắc tên hãng khác theo quy ước trong `pages.json`. Test mới `tests/unit/test_website_og_pages.py`.

`render-og-images.py --check` còn 3 lỗi có sẵn, đều do `en/privacy/index.html` chưa có trong `pages.json`; ngoài phạm vi, chưa sửa.

## 18. Windows HST4: không kiểm

- 20:36 khóa console trống, không có soffice. Tôi chuẩn bị thư mục thử.
- 20:39 và 20:42: tác vụ `hst-test-ui-f0fe264b` đang chạy (bắt đầu 20:37:37) và `desktop-lock.ps1` được ghi lại, tức phiên khác đang dùng console dù không có `console-lock.txt`. Theo quy tắc, tôi bỏ mục này.
- Không lấy khóa, không mở soffice, không gửi phím/chuột, không chụp màn hình. Đã xóa `D:\hst-test\f106ui` và các script tạm của tôi; `C:\hst-test\ps\hst-console-lock.ps1` (bản chuẩn từ nhánh `chore/test-console-lock`) để lại.
- Việc lưu .otp qua giao diện: lượt này không kiểm. Báo cáo rc4 (`tester-261205-0100-rc4-final.md`) đã ghi ĐẠT với `Mau f5 otp.otp`.

**Giả thuyết, chưa kiểm chứng:** nhiều khả năng do công cụ. Ảnh `win-d03-dialog-stuck-system-menu.png` cho thấy menu hệ thống (Restore/Move/Size) mở khi bấm Enter, dấu hiệu hộp thoại đang ở chế độ menu sau một lần nhấn-thả Alt (nhiều công cụ nhấn Alt để giành foreground). Trong chế độ này cú bấm và phím bị menu nuốt. `ImplHandleSysCommand` (`vcl/win/window/salframe.cxx`) chuyển `SC_KEYMENU` thành `KEY_MENU`, không ai xử lý thì Windows vào menu hệ thống. Tôi không có script của lượt rc2 nên không biết nó có gửi Alt hay không. Hộp "Lựa chọn mẫu" kẹt sau khi mở thêm Draw có thể là nguyên nhân khác, chưa loại được lỗi thật.

Cách kiểm khi HST4 rảnh: bấm OK bằng chuột không gửi Alt; sau đó nhấn-thả Alt rồi bấm, đọc `GetGUIThreadInfo().flags` (0x8 là chế độ menu hệ thống); riêng "Lựa chọn mẫu" thì mở thêm Draw khi hộp còn mở và xem `IsWindowEnabled`.

## Ghi nhận thêm

- `l10n/access-keys-snapshot.json` đã cũ so với cây vá hiện tại (cả trước thay đổi của tôi); tôi không sinh lại. Chạy kiểm phím tắt trên cây với snapshot tạm cho kết quả trước và sau y hệt, nên thay đổi này không thêm lỗi trùng phím; các lỗi strict trên cây là có sẵn.
- `console_lock.py` chưa nhận HST4 và HST4 đang có hai kiểu khóa, nên `status` báo FREE khi console thực ra đang bận.

## Câu hỏi

1. Writer ▸ Xem lại: nút ghi thay đổi nay là "Ghi lại thay đổi", nút tương ứng của Sheets vẫn "Theo dõi thay đổi" (tên nhóm cũng vậy). Có đổi Sheets cho khớp không?
2. Trình đơn Xem của Writer (`.uno:ViewTrackChanges`) vẫn "Hiện thay đổi được theo dõi". Có đổi thành "Hiện thay đổi" luôn không?
3. Lối tắt Linux của HST Công thức vẫn ghi "Công thức mới" (tạo tệp công thức mới). Tôi giữ, vì đó không phải lệnh chèn Phương trình. Đúng ý không?
4. Việc 18 giao lại khi nào HST4 rảnh?
