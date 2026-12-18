# Ghi chú phát hành HST Office 1.0.5 — báo cáo

Ngày 03/12/2026 (Asia/Saigon). Nguồn sự thật: `origin/rc/1.0.5-test` @ `035bc7cb`, plan `261202-1125-hst-office-1-0-5`, các báo cáo fullstack/debugger/tester ngày 02–03/12. Không đưa code rc vào hai nhánh dưới.

## Nhánh (tách từ origin/main 82c66718, đã push, CHƯA merge main)

| Nhánh | Commit | Tệp |
|---|---|---|
| `docs/release-notes-1.0.5` | `254d454e` | `docs/releases/v1.0.5.md` (mới) |
| `website/release-notes-1.0.5` | `332596c2` | `website/office.hasontech.vn/diem-moi/index.html`: thẻ `#v1.0.5` "Sắp phát hành" trên 1.0.4, thêm 1.0.5 vào thanh chọn phiên bản, `dateModified` 2026-12-03 |

Worktree `/home/wt/rn-105/{docs,web}` đã gỡ.

## Theo tiền lệ 1.0.4
- Tên tệp `docs/releases/v1.0.5.md` đúng yêu cầu bước "Validate tag and release notes" của `release.yml` (tag `v1.0.5`). Không H1, không ngày, không trạng thái trong tệp md (workflow dùng nguyên tệp làm thân bản phát hành).
- Thẻ website giống commit ada72110: lớp `is-upcoming`, nhãn `badge-soon` "Sắp phát hành", **không ngày**, không nút tải; dòng cuối "Bản 1.0.5 chưa có để tải… Bản 1.0.4 hiện tại vẫn tải ở trang Tải về". 1.0.4 vẫn là "Bản hiện hành".
- Không có bản tiếng Anh: trang `/diem-moi/` và ghi chú 1.0.4 chỉ có tiếng Việt.
- Không động: trang tải, `/tai/*`, `.htaccess`, `config.js`, `update/latest*.json(.sig)`, `VERSION`, trang chủ, hướng dẫn `/huong-dan/`. Không có dòng "mã phiên bản 1.0.5" (main vẫn VERSION 1.0.4, như 1.0.4 làm lúc đầu).

## Đối chiếu từng mục

| Mục trong ghi chú | Bằng chứng |
|---|---|
| Giao diện sáng mặc định, đặt lại Sáng một lần | 09b2c7b4, d30ead81; tester-261202-1446-light-default-hst3 (HST3 đạt) |
| Trang bắt đầu: menu ẩn, Alt/F10/Esc; thanh tiêu đề Windows; ô tìm tự vẽ (Telex, chép/dán, hoàn tác, MSAA) | 61cca4fa, 366c1d21; `assets/start-center-chrome-search-261203/run-p{100,125,150}.log` (31/31, 31/31, 30/31; lỗi duy nhất Win+Left ở 150 % nên không nhắc chuyện dính cạnh) |
| Trang bắt đầu "mượt hơn", chỉ vẽ lại phần thay đổi | a9b3dfb9, b54fb5f0, baa483f1, 6b939e74 (mô tả thiết kế trong commit) |
| Chữ ô tìm nằm giữa | fullstack-261202-1706-text-vertical-centering (đo trước/sau) |
| Thanh công cụ giữ thẻ khi chuyển tab, "+", kéo tab; Windows "+" phóng to; trình đọc màn hình; AutoSave tài liệu tạo sau cùng | fullstack-261202-1430-ribbon-stable-tab-switch (Linux 64/64, Windows ảnh 16/16; "+" PASS 100/125 %; khôi phục 15/15 so với 12/15 ở 1.0.4) |
| DOCTIEN/VND, bỏ "chẵn"/"xu", add-in VnTools/AccHelper tính lại | fullstack-261202-1131-sheets-parity (bổ sung 15:14); tester rc mục j Đạt (HST5, HST3) |
| DDD/DDDD/MMM/MMMM; trộn thư | tester mục k Đạt; mục n Đạt 3/3 (HST5, repo) |
| Bố trí trang bước đầu, nút Thường/Bố trí trang/Xem ngắt trang, vùng in, thẻ Nhà phát triển, Ghi macro bật sẵn | rc `plans/reports/fullstack-261202-1131-sheets-developer-views.md` (Windows 18/18 và 19/19 ở 100/125 %; chủ dự án yêu cầu ghi rõ "bước đầu"). Nhãn lấy từ patch `hst-sheets-developer-views.patch` |
| Nhấp đúp nút điền | `CppunitTest_sc_hst_fill_double_click` PASS 6 ca |
| Xuất PDF theo trang tính đang chọn, nút "Xuất PDF", xuất ảnh trang đang mở | `CppunitTest_filter_pdf` PASS; tester mục m Đạt một phần (số trang đúng) |
| Lưu .xlsx tên tự tham chiếu không sập | tester mục d Đạt (tệp tái hiện tự tạo, UNO) |
| Writer: ảnh trên dòng chữ, Enter sau ảnh | `CppunitTest_sw_hst_inline_picture_enter` xanh cho neo và Enter |
| Dán giữ định dạng nguồn | tester mục h Đạt |
| Bảng tính nhúng bấm đúp không sập | debugger-261202-1125 (7/7 sập ở 1.0.4, 0/6 bản sửa), 94970925 |
| Lưu thành mẫu (định dạng mẫu, mở sẵn thư mục mẫu) | CppUnit phần định dạng xanh; tester f: .dotx lưu đúng thư mục mẫu. Nhãn theo `hst-backstage-save-as-template.patch` |
| NĐ 30: số trang ghi nhớ, mm/cm 5 mm–6 cm, Enter, Nhập mới, Kính gửi/Thẩm quyền | fullstack-261202-1131-vbhc-options (HST3 thật) |
| HST PDF: sửa trang, Lưu PDF, Lưu bản sao, hỏi khi trích tệp bảo vệ, PDF từ ảnh, mật khẩu ngắn | fullstack-261202-1315-hst-pdf-images-pages (HST5 19/19 ở 100/125 %, Linux 6/6) |
| Trang In không bị che, trang Tệp tin cuộn | fullstack-261202-1613-backstage-print-clipped (HST3 4.139 phép kiểm) |
| Chẩn đoán treo, không gửi tự động | fullstack-261202-1309-hang-diagnostics mục 3; tester mục e Đạt |
| Hộp "Lỗi khởi động" song ngữ | fullstack-261202-2100-bootstrap-error-dialog (Windows và Linux 8/8) |
| Hạn chế đã biết | giữ danh sách 1.0.4; thêm Bố trí trang; mục macOS toàn màn hình + "+" đổi "sẽ sửa ở 1.0.5" thành "chưa sửa trong bản này" (không có commit sửa trong rc) |

## Kiểm
- `scripts/check-doc-links.py`: ok ở cả hai nhánh (131/130 tệp).
- `tests/unit` (chạy trong thư mục tests/unit): test_fill_update_manifest_hashes, test_update_installer, test_license_policy, test_privacy_links OK; `tests/brand/test-readme-version.py` OK.
- `diem-moi/index.html`: cân thẻ bằng html.parser (0 lỗi), không trùng id, mọi `href="#…"` có neo, chữ NFC, không có dấu tổ hợp rời. Công thức trong `<code>` giữ ngoặc kép thẳng.
- Chạy cục bộ `python3 -m http.server` 127.0.0.1:18105 (đã dừng): `/diem-moi/` 200, mọi `href`/`src` nội bộ 200 trừ `/tai/*` (rewrite `.htaccess`, máy chủ tĩnh không xử lý; không đổi).
- Trang thật https://office.hasontech.vn/diem-moi/ hiện trùng byte với `origin/main` (chưa có 1.0.5).

## Triển khai: DỪNG ở nhánh
Website không có lệnh hay CI triển khai: theo `plans/261107-1049-hst-office-1-0-0/plan.md` (11/11) trang được đưa lên bằng tay `tar | ssh` vào `public_html` trên VPS, cần thông tin truy cập máy chủ; `docs/CI.md` cũng ghi "tải … lên `public_html/update/`". Vì vậy chưa merge main, chưa triển khai. Các bước khi chủ dự án đồng ý:

1. `git checkout main && git merge --no-ff origin/website/release-notes-1.0.5` (diff chỉ 1 tệp `diem-moi/index.html`); muốn đưa luôn ghi chú md thì merge thêm `origin/docs/release-notes-1.0.5` (chỉ `docs/releases/v1.0.5.md`). Push main.
2. Người có quyền vào máy chủ chép **đúng một tệp**: `website/office.hasontech.vn/diem-moi/index.html` → `<public_html của office.hasontech.vn>/diem-moi/index.html` (theo cách `tar | ssh` hiện có; không đẩy cả thư mục site, để không ghi đè `update/`, `stats/`, `thong-ke.json`).
3. Kiểm: `curl -sI https://office.hasontech.vn/diem-moi/` trả 200; `curl -s https://office.hasontech.vn/diem-moi/ | grep -c 'id="v1.0.5"'` ra 1; mở `/diem-moi/#v1.0.5` xem thẻ "Sắp phát hành", chữ có dấu đúng; `/tai/windows` vẫn trỏ 1.0.4.

## Mục đã bỏ hoặc nói nhẹ đi vì chưa chắc
- **"Trang bắt đầu nhanh hơn"**: không có số đo sau khi sửa trong các báo cáo (chỉ có số đo trước, ngưỡng nghiệm thu và việc đổi cỡ còn ~27 ms). Ghi "mượt hơn, chỉ vẽ lại phần thay đổi", không ghi "nhanh hơn" hay số.
- **Trang bắt đầu trên macOS**: rc chỉ vừa sửa lỗi build macOS (15fe95ed, 44929c21), không có báo cáo chạy thử trên Mac. Không viết riêng gì cho macOS ngoài "menu vẫn ở thanh menu hệ thống". Thanh tiêu đề tràn nội dung macOS: không ghi.
- **Mẫu vừa lưu hiện ngay ở trang Mới/Trang bắt đầu** (cb27ed71): CppUnit không đo được, tester f cần người xem. Bỏ.
- **Chèn ảnh thứ hai không thay ảnh đầu**: CppUnit vẫn trượt bước này, tester g "chưa kết luận". Bỏ.
- **MathType Ctrl+Alt+Q đặt đúng dòng chữ** (48672c7f): GIỮ vì đề bài bắt buộc, nhưng chỉ có unit test; chạy thật trên HST5 chưa chứng minh được (MathType dùng thử, công thức rỗng). Nếu chủ dự án không chấp nhận, bỏ dòng này ở cả hai tệp. MathType tự thoát sau 10–15 s: không tái hiện, không sửa, không ghi.
- **Ảnh trong Writer, Enter sau ảnh**: GIỮ theo CppUnit xanh; tester g trên Windows chưa xác nhận Enter bằng phím thật.
- **Hộp "Xem nội dung sẽ gửi"** của báo lỗi treo chưa được người mở xem (tester e). Câu "không có tên hay nội dung tài liệu" dựa vào báo cáo hang-diagnostics và bản xem trước sinh bằng cùng hàm.
- Không ghi: biểu tượng ribbon lớn hơn (#87), dịch hộp thoại "Confirm Save As", `#CALC!`, hướng dẫn Edge "Giữ tệp", cuộn lag #52, cụm treo Writer, #62 (chưa có trong rc hoặc chưa xong). #101 không phải lỗi bộ cài (debugger), không ghi. Lỗi nhật ký `getShapeType` là lỗi nội bộ, không ghi. Không làm danh sách "đang làm" vì không chắc mục nào vào bản nào; chỉ nói "các bản sau" cho Bố trí trang (chủ dự án đã duyệt bước 2–4 cho 1.0.6).

## Câu hỏi mở
1. Ba bản nháp trong rc (`docs/releases/v1.0.5-appearance-notes-draft.md`, `-hst-pdf-draft.md`, `-sheets-parity-notes-draft.md`) đã gộp vào `v1.0.5.md`; nên xoá khi rc vào main?
2. Trang Quyền riêng tư (`/quyen-rieng-tu/`) chưa nói về dữ liệu chẩn đoán khi treo (đề xuất trong báo cáo hang-diagnostics mục 3); ngoài phạm vi trang ghi chú nên chưa sửa. Ai làm, cùng đợt phát hành?
3. Hướng dẫn trên website (`tien-ich-tieng-viet`, `tron-thu`, `nd30`, `lam-viec-voi-pdf`) còn nội dung cũ ("chẵn", nhãn NĐ 30 cũ); đồng bộ bằng `sync-help.py --ref v1.0.5` lúc phát hành như quy trình. Ghi chú không đặt liên kết tới các neo chưa có trên trang thật.
4. Khi phát hành: đổi thẻ 1.0.5 thành "Bản hiện hành" + ngày + nút tải, chuyển 1.0.4 thành thẻ cũ (`is-past`, `details`); thay câu cuối thẻ; nâng VERSION; nếu cập nhật từ 1.0.4 có lưu ý riêng theo hệ điều hành thì thêm vào mục "Lưu ý khi cập nhật".
5. Nếu rc nhận thêm nhánh (ví dụ #52, dịch hộp thoại) trước phát hành, cần bổ sung cả hai tệp.

Status: DONE_WITH_CONCERNS
Summary: Đã soạn `docs/releases/v1.0.5.md` và thẻ 1.0.5 "Sắp phát hành" (không ngày) trên `/diem-moi/`, hai nhánh đã push, kiểm liên kết, HTML, chữ có dấu và chạy thử cục bộ đạt. Chưa merge main và chưa triển khai vì website chỉ đưa lên bằng tay qua SSH cần thông tin máy chủ; các bước chính xác ở mục Triển khai.
Concerns: MathType Ctrl+Alt+Q và Enter sau ảnh chỉ có kiểm tự động; không có số đo "nhanh hơn" cho Trang bắt đầu; chưa có thử nghiệm rc trên macOS.
