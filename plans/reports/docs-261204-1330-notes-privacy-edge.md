# Ghi chú 1.0.5, trang Quyền riêng tư, hướng dẫn Edge: kết quả

**Đã xong, chưa triển khai.** Nhánh `docs/release-notes-final-1.0.5` @ `1e1ea7c6` (tách từ origin/main `7cc9ce7e`) đã đẩy lên. Không gộp main, không đổi VERSION. Worktree `/home/wt/notes-final-105` đã xóa. Danh sách tệp, SHA-256 và các bước cho remote-f2: [docs-261204-1330-web-deploy-list.md](docs-261204-1330-web-deploy-list.md) (10 tệp).

## Commit trên nhánh

| Commit | Nội dung |
|---|---|
| `c8c03ecf` | cherry-pick `789634e9` (feat/small-items): hướng dẫn Edge "Keep / Keep anyway", ảnh, nguồn `scripts/install-guide/` |
| `bcaaf4d7` | cherry-pick `b78c7b91` (rc): `docs/PRIVACY.md` mục chẩn đoán treo |
| `7e15295f` | `docs/releases/v1.0.5.md` + thẻ `#v1.0.5` trong `diem-moi/index.html` |
| `ef424831` | `quyen-rieng-tu/index.html` + `en/privacy/index.html` |
| `3601acd8` | `docs/PERFORMANCE_LARGE_FILES.md`: bảng số đo `.docx` rất dài (1.0.4) |
| `1e1ea7c6` | `sitemap.xml`: lastmod 2026-12-04 cho 5 trang đổi |

## (A) Ghi chú 1.0.5 (md và HTML cùng nội dung)

Thẻ vẫn "Sắp phát hành", không ngày, không nút tải. Đoạn dẫn thêm Tự sửa, BHXH, mở bảng tính nhanh hơn. Mục mới hoặc thêm, kèm nguồn:

| Mục | Nguồn kiểm |
|---|---|
| Tự sửa kiểu Word (mục riêng): công tắc Xem lại ▸ Soát lỗi ▸ Tự sửa, mặc định TẮT, Ctrl+Z, nút nổi, Alt+Shift+F10, danh sách chữ cái, c/d/l/m/v/x, i/I La Mã | báo cáo autocorrect-options, -keyboard, -letter-paren, -single-letters, -po-fix; nhãn vi lấy từ patch; cả 5 nhánh có trong `rc/1.0.5-test` |
| Tìm tính năng: từ khóa Việt/Anh, xếp hạng | feature-search-keywords; HST5 kiểm "tự sửa", "autocorrect", "danh sách" |
| Vệt chữ khi cuộn (#52), thu phóng khác 100 %; không nói "lag" | debugger scroll-ghost-52 |
| Windows: hộp Xác nhận Lưu thành và hộp tệp chỉ đọc tiếng Việt | small-items mục 1 (HST3) |
| `#CALC!` thêm trường hợp | small-items mục 2 + bản nháp sheets-parity trong rc |
| Mở `.xlsx` không lưu sẵn kết quả: tính lại nhanh hơn rõ rệt, "Đang tính lại công thức…", cửa sổ vẫn vẽ, thanh thông báo sau khi mở | xlsx-recalc-progress/-speed/-match; chuỗi vi trong patch. Không ghi số đo (chỉ đo trên Linux). Không có "6 MB", "đen", hay phản hồi người dùng |
| 33 biểu mẫu BHXH (9 Văn bản + 24 Bảng tính), QĐ 366/QĐ-BHXH 29/4/2026, gõ "BHXH" | bhxh-templates (phần sau chỉ đạo), `docs/TEMPLATES.md` trên rc |
| Draw: Chèn từ tệp nhận PDF và .fodg; nút "Trang mới" | draw-insert-page-from-file (Linux 22/22), draw-new-page-label |
| Cài đặt Windows: một câu về Edge kèm liên kết `/cai-dat/#edge-giu-tep` | nhóm C |
| Chẩn đoán treo: thêm liên kết `/quyen-rieng-tu/#chan-doan-treo` | nhóm B |
| Hạn chế đã biết, `.docx` rất dài: ~20 000 trang chữ thuần mở ~12 s, dàn trang ~2,7 phút; ~69 000 trang dàn trang ~10 phút, 1,5–1,7 GB; có bảng/ảnh thì chậm hơn nhiều, không hứa số trang | tester docx-max-pages (đo trên 1.0.4). Bảng đầy đủ để ở `PERFORMANCE_LARGE_FILES.md` |

Các mục đã có giữ nguyên: HST PDF, xuất PDF theo trang tính đang chọn, ảnh Writer + Enter, "chẵn".

## (B) Quyền riêng tư

- VI `quyen-rieng-tu/`: tiểu mục `#chan-doan-treo` trong mục 4 (không đánh số lại các mục khác); thêm một dòng ở mục 9; ngày cập nhật 04/12/2026 (cả `dateModified`). EN `en/privacy/`: cùng nội dung ở `#hang-diagnostics`.
- Đã đọc mã trên `rc/1.0.5-test` trước khi viết: ngưỡng 15 s / 60 s (`hang_watch.py`), tối đa 6 KB / 4 KB (`hang_capture.py`), chỉ tên tệp chương trình khác (`hang_wait_chain.safe_name`), chỉ lấy lớp cửa sổ (`GetClassNameW`, không đọc tiêu đề), ngăn xếp Python gồm tên tệp, dòng, hàm, 12 thao tác gần nhất (`hang_activity.KEEP`), bộ lọc `scrub`, các module `hang_*` không có mã mạng; hỏi sau sự cố có Gửi / Không / Không hỏi lại, chọn Gửi chỉ mở hộp báo lỗi (`error_report_crash.py`); ô "Gửi kèm thông tin chẩn đoán" chọn sẵn (`state=True`); gửi tới `https://system.hasontech.vn/hst-office/api/error-reports` (`error_report_payload.ENDPOINT`), hoặc thư tới lienhe@hasontech.vn nếu lỗi; mã máy chỉ khi ô bật.
- Thời hạn lưu: chỉ viết "lưu và xóa như báo cáo bạn tự gửi" (đoạn có sẵn trên trang ghi 180 ngày sau khi xử lý xong). Không viết thời hạn mới.

## (C) Hướng dẫn Edge

- Các tệp web: `cai-dat/index.html`, `cai-dat/go-loi/index.html`, 4 ảnh `cai-dat/images/win-00a-edge-keep.{png,webp}`, `win-00b-edge-keep-anyway.{png,webp}`. Nguồn nằm trong `scripts/install-guide/`, không đưa lên web.
- Chạy lại `scripts/build-install-guide.py`: kết quả trùng byte với bản đã commit. Tên bộ cài trong trang là 1.0.4, theo `config.js`.
- Nội dung đúng như yêu cầu: khung Downloads, nút **…** ▸ **Keep**, mũi tên cạnh **Delete** ▸ **Keep anyway**, có ghi "Tên nút hiện theo ngôn ngữ của Edge". Ảnh chụp từ Edge tiếng Anh trên HST3. Chưa có ảnh Edge tiếng Việt (chủ dự án chưa yêu cầu).

## Kiểm

- `scripts/check-doc-links.py`: ok (131 tệp).
- `tests/unit`: test_fill_update_manifest_hashes, test_privacy_links, test_update_installer đạt (44 test); `tests/brand/test-readme-version.py` OK.
- 5 trang HTML: thẻ cân, không trùng id, mọi `#neo` có đích, chữ ở dạng NFC.
- Máy chủ cục bộ 127.0.0.1:18105 (đã dừng): 67 liên kết và ảnh nội bộ trả 200, neo giữa các trang có đủ (bỏ qua `/tai/*` vì cần rewrite).
- Trang thật hiện trùng byte với origin/main ở cả 5 trang và sitemap. Ảnh Edge đang trả 404.

## Câu hỏi còn mở

1. Mục 4 trang Quyền riêng tư (có từ trước) ghi rằng trên máy tính có nút "Luôn gửi" và ô "Tệp ▸ Tùy chọn ▸ Quyền riêng tư ▸ Tự động gửi báo cáo sự cố". Mã máy tính trên rc không có hai thứ này: hộp hỏi chỉ có Gửi / Không / Không hỏi lại, lưu ở `AskAfterCrash`. Tiểu mục mới ghi đúng theo mã, nên đoạn cũ đang mâu thuẫn với nó. Có sửa đoạn cũ thành chỉ áp dụng cho di động không? Tôi chưa sửa vì nằm ngoài phạm vi và chưa kiểm phần di động.
2. "Mẫu tự tạo hiện ngay trong trang Mới" vẫn chưa có bằng chứng chạy thật (CppUnit không đo được, tester mục f cần người xem), nên chưa ghi. Có cần ai kiểm trên HST5 hoặc HST3 không?
3. Alt+Shift+F10 mới kiểm trên Linux. Báo cáo không cho thấy đã kiểm trên MSI Windows sau lần gộp rc thứ hai. Chữ "a) abc" chưa so với Word thật.
4. Mở `.xlsx` nhanh hơn: chưa có số đo trên Windows. Nhịp 500 ms chưa đo được sạch. Ghi chú chỉ viết "nhanh hơn rõ rệt", không có số.
5. Phần chữ tiếng Việt trong ngoặc của hướng dẫn Edge ("Giữ lại", "Vẫn giữ lại") là bản dịch nghĩa, chưa đối chiếu với nhãn thật của Edge tiếng Việt.
6. `docs/PRIVACY.md` và `PERFORMANCE_LARGE_FILES.md` trên nhánh này mô tả mã chỉ có trên rc. `PRIVACY.md` là cherry-pick y hệt nên sẽ gộp sạch. Mục `.docx` thêm vào cuối tệp, có thể xung đột nhẹ với mục xlsx của rc khi rc vào main.
7. Khi phát hành: dựng lại `cai-dat/` với `config.js` 1.0.5, đổi thẻ 1.0.5 sang bản hiện hành (ngày, nút tải), rồi đưa lên lại.

Status: DONE_WITH_CONCERNS
