# Đợt web 2 (cuối) của HST Office 1.0.5, cho remote-f2

Chủ dự án đã duyệt (05/12): "xong toàn bộ các hệ điều hành mới đổi trạng thái 1.0.5 ở Điểm mới" và "cứ mở cập nhật tự động". macOS Intel đã build, ký, notarize xong và đính kèm vào release v1.0.5. Cả ba hệ điều hành đã đủ.

Nguồn: nhánh `website/release-1.0.5` @ `4b2216a9` (từ main `a915fa84` = tag v1.0.5).
Danh sách tệp, kích thước, SHA-256, thứ tự: `/home/office/plans/reports/docs-261205-1340-web-wave2-deploy-list.md`.

Thứ tự (sao lưu trước, kiểm sau mỗi bước):
1. Chép dmg Intel `/data/hst-release/1.0.5/mac/HSTOffice_1.0.5_macOS_x86_64.dmg` (329446834 byte, SHA-256 `814f70ab695f016574db6e2dc289e1ea1b33067098054ec100a18e8e74a13332`) vào `public_html/tai/1.0.5/`; kiểm `sha256sum`.
2. `.htaccess` + `tai/SHA256SUMS` (10 dòng, trùng release) + `config.js` từ nhánh. So `.htaccess` đang chạy với bản nhánh trước khi ghi đè: chỉ nên khác dòng macos-intel.
3. `index.html`, `diem-moi/index.html`, `cai-dat/index.html`, `cai-dat/go-loi/index.html`.
4. `huong-dan/*` và `sitemap.xml`.
5. CUỐI CÙNG manifest: 24 tệp đã ký trong `/data/hst-release/1.0.5/upd2/out/` (`latest{,-2,-3}{,.win,.mac,.linux}.json` và `.sig`; stable=1.0.5; đủ installer 6 nền tảng). Kiểm chữ ký bằng `HST_UPDATE_KEY_1_0` trước khi chép. Chép cả tệp thường `latest*.json` và `.mac`.

Kiểm sau cùng: HEAD 6 link `/tai/*` (đều 1.0.5), curl theo UA Windows/Linux/macOS (stable=1.0.5, chữ ký OK), `/diem-moi/` (thẻ Bản hiện hành, ngày 05/12/2026), `/cai-dat/` (bộ cài 1.0.5, `#edge-giu-tep` còn), `/tai/sha256`.
Báo lại: tệp đã chép, SHA-256, kết quả kiểm, đường dẫn sao lưu, cách gỡ lui.
