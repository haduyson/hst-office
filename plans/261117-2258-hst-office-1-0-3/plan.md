# HST Office 1.0.3: kế hoạch thực hiện

Chủ sở hữu giao 17/11/2026 22:58 (`/ak-cook`). Thực hiện tuần tự: nâng lõi → refactor ribbon → toàn bộ việc 1.0.3. Hết quota Claude thì chờ tới 02:00 18/11/2026 rồi làm tiếp đến khi xong.

## Kết quả mong muốn
- HST Office chạy trên lõi LibreOffice 26.8.3.1, giữ nguyên mọi tính năng và hành vi HST (440 bản vá trong `patches/libreoffice/series`).
- Ribbon cả 4 ứng dụng theo bản chốt v3: `/data/hst-agents/ribbon-103-redesign/claude-final/mockup-chot-v3.html` + `de-xuat-chot-v3.md`.
- Toàn bộ mục trong backlog `/home/office/plans/261116-1554-backlog-1-0-3/plan.md` (lỗi 1–16, tính năng, hạ tầng).
- Trợ lý AI đặt trong nhóm **"AI"** của thẻ **Phần mở rộng** (cả 4 ứng dụng); tắt mặc định; người dùng tự nhập khóa API; không chọn nhà cung cấp mặc định.

## Ràng buộc
- Không sửa trực tiếp `/home/office`. Mỗi pha một worktree và nhánh riêng. Commit/push nhánh được phép; **gộp vào main cần chủ sở hữu duyệt**; không force-push.
- Build chỉ qua `bash /home/wt-build-infra/scripts/build-queue.sh` (không build trên máy chủ dev). Không chép cả cây build. Chạy `scripts/patches/gla11y-fresh-tree.sh` trước khi build thay đổi `.ui`.
- HST4/HST5: giữ khóa console `C:\hst-test\console-lock.txt`; không đụng USB token.
- Ribbon: phải đạt các quy tắc của chủ sở hữu: thẳng mép trên + mép dưới, cùng cỡ trong nhóm, không cột lẻ, không 3+1, chỉ Bảng tạm có "1 lớn + 3 nhỏ"; banner ≥ 360 px, không bao giờ ẩn; phím tắt giữ như 1.0.2.
- Không đưa phiên bản lõi ra chỗ người dùng thấy (`hst-version-everywhere`).

## Pha
| Pha | Nội dung | Trạng thái | Nhánh / worktree |
|---|---|---|---|
| 1 | Nâng lõi 26.8.1.1 → 26.8.3.1 | macOS xanh 2 kiến trúc (b2dafdb6); chờ Linux/Windows, so sánh test, smoke | `feat/lo-26.8.3.1` / `/home/wt-103-core` |
| 2 | Refactor ribbon theo bản chốt v3 (gồm lỗi #11; #9 gộp vào theo chủ sở hữu 18/11 07:05, làm tiếp trên cùng nhánh ngay sau Codex) | đang làm (tác tử Opus, từ 18/11 07:20; Codex đã dừng theo chủ sở hữu) | `feat/ribbon-1.0.3` / `/home/wt-103-ribbon` |
| 3A | Cập nhật: #5, #15, #16 + thông báo bản mới | đang làm (tác tử Opus, 18/11 07:10) | `fix/updater-1.0.3` / `/home/wt-103-updater` |
| 3B | Lỗi lõi: #1, #2, #4, #6, #7, #10, #12, #13, #14 | đang làm (tác tử Opus) | `fix/core-bugs-1.0.3` / `/home/wt-103-bugs` |
| 4a | Phần máy tính năng: AI (API, khóa, tắt mặc định), Bảng Sheets, in thành sách, định dạng banner chuẩn | phần máy xong (bcaf27c8); chờ build C++ q261118-075101-86d0. Chủ sở hữu 18/11: sách PDF giữ khổ giấy (A4→A4 ngang 71%), tùy chọn không dùng được thì bỏ qua âm thầm | `feat/features-engine-1.0.3` / `/home/wt-103-features` |
| 4c | HST Công thức (soạn công thức kiểu MathType): nghiên cứu khả thi đo trên bộ tệp STEM, rồi đưa vào 1.0.3 theo phạm vi chốt (chủ sở hữu 18/11 10:40) | đang làm, phạm vi đủ 8 mục + thanh mẫu trực quan, cung tròn/mũi tên co giãn, chuyển trong Sheets/Slides/Draw (chủ sở hữu 18/11 11:34). Khả thi: lõi cũ chuyển 0% MathType 4–7; bộ đọc mới 97% không mất, 3% lỗi nhẹ | `feat/hst-equation-1.0.3` / `/home/wt-103-equation` |
| 4d | Việc nhỏ + hạ tầng: không hiện hộp chào khi bị điều khiển, cột Chủ đề Slides (Windows), mở tệp ~50 MB nhanh hơn, 3 mục hạ tầng | đang làm (tác tử Opus, 18/11 11:30) | `feat/misc-1.0.3` / `/home/wt-103-misc` |
| 4e | Sheets: Flash Fill (Ctrl+E) + mảng động tự tràn — BẮT BUỘC trong 1.0.3 (chủ sở hữu 18/11 11:28) | đang làm (tác tử Opus) | `feat/sheets-1.0.3` / `/home/wt-103-sheets` |
| 4f | Trộn thư tương thích Word (nối lại nguồn Excel, \\# / \\@, trường IF) — BẮT BUỘC trong 1.0.3 | đang làm (tác tử Opus) | `feat/mailmerge-1.0.3` / `/home/wt-103-mailmerge` |
| 4g | Tùy chỉnh ribbon (tab/nhóm "Của tôi" + ẩn/hiện/đổi thứ tự lệnh ở tab gốc, đặt lại mặc định, xuất/nhập cấu hình) + tab "Sử dụng gần đây" ngay sau Trang đầu (lệnh dùng trong 30 ngày, lưu cục bộ, xóa/tắt được). Module HST độc lập, tách khỏi LibreOffice để tái sử dụng (chủ sở hữu 18/11 15:05) | đang làm (tác tử Opus, 18/11 15:10) | `feat/ribbon-custom-1.0.3` / `/home/wt-103-ribbon-custom` |
| 4h | macOS: biểu tượng riêng HST Writer/Sheets/Slides/Draw/PDF hiện trong Applications, Launchpad, Spotlight. Thêm Draw và PDF; tự đặt vào /Applications (hoặc ~/Applications) lần đầu mở, có thông báo, tự làm mới khi cập nhật, gỡ được trong Tùy chọn (chủ sở hữu 18/11 17:35, phương án A) | đang làm (tác tử Opus, 18/11 17:36) | `feat/macos-launchers-1.0.3` / `/home/wt-103-mac-launchers` |
| 4i | Sheets: hàm có sẵn `VND()`/`USD()` tương thích VnTools/AccHelper, tự đổi công thức đang trỏ tới add-in ngoài (`Ufunctions.xlam`, `AccHelper.xll`) sang hàm có sẵn khi mở tệp (chủ sở hữu 18/11 17:35) | đang làm (tác tử Opus, 18/11 17:40) | `feat/vnd-usd-1.0.3` / `/home/wt-103-vnd-usd` |
| 4j | Mở tệp lớn (50–200 MB) nhanh và nhẹ hơn: xlsx trước (tính chiều cao hàng), rồi docx/pptx; tìm và backport bản sửa upstream (chủ sở hữu 18/11 20:33, làm ngay trong 1.0.3; hạn gộp 19/11 18:00) | đang làm (tác tử Opus, 18/11 20:35) | `perf/large-file-1.0.3` / `/home/wt-103-large-file` |
| 4b | Gắn tính năng vào ribbon (nhóm AI ở Phần mở rộng, thẻ ngữ cảnh Bảng, nút in sách, chọn cỡ banner) + HST PDF xem trước | chờ pha 2 | |
| 5 | Chuẩn bị phát hành 1.0.3 (VERSION, train, smoke 3 OS, ảnh duyệt) | chờ pha 3–4 | |

## Pha 1: nâng lõi — tiêu chí xong
1. `upstream/libreoffice-lock.json` trỏ 26.8.3.1 (tag, commit, sha256 đã kiểm, chữ ký). Tarball đã tải: `/data/hst-upstream/dl-26.8.3.1/`.
2. Cả 440 bản vá áp sạch lên 26.8.3.1 (`HST_LO_SRC=<cây mới> scripts/apply-patches.sh --check`), bản vá xung đột được làm lại, giữ nguyên ý nghĩa.
3. Build Linux + Windows qua hàng đợi xanh; macOS qua CI (`desktop-macos.yml`) xanh cả 2 kiến trúc.
4. CppunitTests: `build-queue.sh compare` với baseline 1.0.2 (25a1c42b) không có lỗi mới.
5. Smoke trên HST5 + Linux: mở/lưu docx/xlsx/pptx, ribbon, PDF ký số, cập nhật, About không lộ phiên bản lõi; `scripts/check-branding.py --release` sạch.
6. Cập nhật `docs/BUILD_MATRIX.md` (bảng phiên bản lõi theo bản phát hành) và README.

## Báo cáo
`/home/office/plans/261117-2258-hst-office-1-0-3/reports/`.

## Quyết định 18/11
- "Cước chú" → "Ghi chú" cả tên nhóm lẫn nhãn nút (chủ sở hữu 18/11 ~07:55).
- Hạ tầng: sửa `local-build.sh` (infra 89f932e5) để build Linux không dừng khi chưa có `workdir/MoTarget`.

- App Store macOS: bỏ (chủ sở hữu 18/11 11:28).

- HST Công thức: chuyển theo yêu cầu + tùy chọn tự chuyển khi mở (mặc định tắt); Equation.3 vẫn tự chuyển; cảnh báo khi lưu .doc; nút "Chuyển công thức", "Mẫu công thức" ở Chèn › Công thức (chủ sở hữu 18/11 11:34).

- Mốc phát hành 1.0.3: **20/11/2026** (chủ sở hữu 18/11 20:33). Tối ưu tệp lớn đưa vào 1.0.3 (pha 4j).

## Câu hỏi còn mở
- Không có tại thời điểm lập kế hoạch.

## Quyết định 19/11
- 14:35: đơn vị đo mặc định là **cm** ở cả 4 ứng dụng, bất kể vùng miền; người dùng đã tự chọn đơn vị khác vẫn giữ (nhánh `fix/measure-unit-cm-1.0.3`).
- Hướng dẫn người dùng đổi inch sang cm (đúng cho 1.0.2): Tệp › Tùy chọn (Alt+F12) › HST Office Writer › Chung › Đơn vị đo; hoặc nhấp chuột phải lên thước kẻ; hoặc gõ kèm "cm" trong ô kích thước.
- 14:05: nút nhóm Trợ giúp đổi tên thành "Cập nhật HST Office" ở cả 4 ứng dụng.
- 12:58: tệp xlsx 200 MB lấy mốc RAM 16 GB.
- 08:40: docx chữ thuần 50–200 MB: mở được, không hết RAM (16 GB), nhanh và ít RAM nhất có thể; Sheets serial 0 = cách B; Ctrl+E = Điền nhanh.
- Kế hoạch bản Rust: tạm gác.
- 15:22: "Chuyển công thức" phải giữ nguyên số trang; thêm thanh gợi ý MathType (chỉ gợi ý, không tự chuyển).
- 16:45: chuyển công thức ưu tiên giữ đúng số trang; cho phép thu nhỏ công thức vượt chỗ tới 25 %.
- 16:48: trang In hiện trạng thái kết nối của máy in; máy sẵn sàng in có chấm xanh lá.

## 20/11/2026 16:20 — quyết định của chủ dự án
1.0.3 chờ đủ 3 tầng lớp áo (kế hoạch 261119-2351 và 261120-0850) rồi phát hành chung. rc b1b94421 không phát hành riêng; vẫn là nền đã kiểm. Thêm việc: điều tra in chậm (bấm In xong chờ lâu).

- Ngày phát hành 1.0.3: GỠ bộ lọc 1.0.3* ở bộ đếm 103.122.221.239 (remote-f2) và chạy lại purge impressions 1.0.3 (SQL sẵn trong reports/telemetry-test-leak.md) trước khi phát hành.
- .239 filter done 20/11 16:50 (remote-f2): /usr/local/lib/hst/hst-office-downloads.py HOLD_VERSIONS=^1\.0\.3 ; release day: set HOLD_VERSIONS = None. Backup /root/backup-hst-office-stats-20261120-164907/ on .239.
- Ngày phát hành, TRƯỚC khi đặt HOLD_VERSIONS = None: kiểm bộ lọc IP nội bộ đã áp ở .239 (remote-f2, bộ vá reports/internal-traffic-filter-239/, xem reports/internal-traffic-filter.md); chưa áp thì máy thử nội bộ chạy 1.0.3 sẽ bị đếm ngay khi gỡ HOLD_VERSIONS.

## Hàng chờ gộp cho vòng rc kế tiếp (S0, 20/11 17:55)
- fix/writer-table-backspace-1.0.3 @3c0e9d7a — dòng series cuối: hst-writer-backspace-deletes-selected-table.patch (537 patch fuzz 0); xoá build/writer-table-backspace-{red,green} sau khi gộp.
- fix/ribbon-125-on-rc (ribbon 125 %, đang kiểm 4e0d).
- test/recovery-bigsave-fixture-1.0.3 @ac98ab2b.
- Sửa dịch "Chèn tệp tin" → "Chèn bảng" (cui newtabledialog) — chưa làm.
- Kết quả điều tra in chậm (đang chạy).
- Lớp áo tầng 1 + tầng 2/3 (phase 15 rebase lên rc/1.0.3).

## Ghi chú phát hành 1.0.3 (nháp, S0)
- Sửa lỗi sập Writer khi đóng lúc đang mở trang In (có từ 1.0.2).
- Hộp thoại Tìm và thay thế không còn hiện ký tự "_" (có từ 1.0.2).
- Chuyển công thức giữ nguyên số trang; một số công thức có thể nhỏ đi tới 25 % để vừa chỗ của MathType.
- Writer: chọn cả bảng rồi nhấn Backspace để xoá bảng (như Word).
- Trang chủ mới; banner ribbon vừa khít; lớp áo giao diện mới (3 tầng).
- fix/templates-dialog-1.0.3 @9124fbe5 — vá VCL 2 dòng (ImplHandleClose bỏ qua cửa sổ đã dispose) + test cppunit đỏ/xanh; lỗi gốc upstream, người dùng không gặp; S0 chọn đưa vào 1.0.3 (rủi ro thấp). Cần build gói + Windows trong vòng rc.
- test/backstage-full-width-panel @342474a9 — check-backstage.py cho panel toàn chiều rộng (123/123).
- fix/ribbon-125-on-rc @4dce1afb — xanh 0 lỗi 100/125 % (Windows, Sheets/Draw), job 3ea1; cần kiểm Linux trong vòng rc.
- fix/vi-insert-table-title-1.0.3 @023b1e6f — 3 dòng vi-overrides + patch hst-sheets-headerfooter-labels-translatable.patch (series: ngay sau hst-dlg-sheets-chart.patch) + 4 test.

- (21/11 05:20) Owner đồng ý; đã xóa ~6 GB bản cài giải nén, /data còn 23 GB. Owner giữ fix/templates-dialog-1.0.3 trong 1.0.3.
- (21/11 05:22) Owner yêu cầu thêm phím tắt Ctrl+Alt+Q mở công thức mới (giống MathType trong Word) — nhánh fix/ctrl-alt-q-equation-1.0.3, vào vòng rc tới.
- (21/11 05:30) Owner: công thức MathType trong văn bản bị viền bao quanh → bỏ viền. Nhánh fix/mathtype-border-1.0.3, vào vòng rc tới.
- (21/11 05:45) Owner (ảnh /home/img/hinh1.png): (a) căn giữa ảnh như Word — chọn ảnh rồi Căn giữa, và bấm lề trái chọn dòng → fix/image-align-center-1.0.3; (b) "Chuyển TeX ⇄ công thức" kiểu Toggle TeX của MathType → feat/tex-toggle-1.0.3; (c) tạo mới công thức HST dễ thấy (Chèn › Công thức mới, Ctrl+Alt+Q) → gộp vào fix/ctrl-alt-q-equation-1.0.3. Lưu DOCX = công thức Word (OMML), không ghi đối tượng MathType.
- (21/11 05:50) Owner: kiểm nửa ngày công thức Word (OMML) so với đối tượng MathType (phần mềm trộn đề, bản dùng thử MathType); nếu cần thì làm bộ ghi MathType ngay trong 1.0.3 (chấp nhận lùi phát hành). Báo cáo: reports/omml-vs-mathtype-compat.md.
- (21/11 06:05) Vòng rc: S0 thêm 2 nút ribbon (Chèn › Công thức: "Công thức mới" Ctrl+Alt+Q, "Chuyển TeX ⇄ công thức" Alt+\) vào ribbon-v3.json trong một lần sửa, theo mục ribbon trong báo cáo ctrl-alt-q-equation.md và tex-toggle.md. TeX ETA 10:30.
- (21/11 06:12) Owner chuyển phản hồi: sửa ảnh trong Writer, lưu, mở lại thì ảnh về như lúc mới chèn. Chưa có trong kế hoạch/báo cáo nào → tác tử tái hiện ma trận 1.0.2/rc, docx/odt/doc; nếu chưa sửa thì fix/image-edits-lost-on-save-1.0.3.
- (21/11 06:20) Dọn còn treo: HST5 D:\hst-test\omml-compat (~738 MB, 0 tiến trình) — xóa khi khóa console trống. Kết quả kiểm OMML/MathType: HST giữ OLE MathType 14/14 nguyên byte, OMML 6/6 đúng; chưa có bằng chứng cần bộ ghi MathType (chờ owner chốt).
- 21/11 06:25 owner: KHÔNG làm bộ ghi MathType trong 1.0.3 (OMML cho công thức mới/chuyển; giữ nguyên OLE MathType chưa chuyển).
- (21/11 06:27) Owner duyệt sửa ảnh mất chỉnh sửa khi lưu cho cả .docx và .doc trong 1.0.3 (fix/image-edits-lost-on-save-1.0.3; lỗi gốc LibreOffice, có cả ở 1.0.2).
- (21/11 06:45) Owner: gom 5–6 bản sửa vào một lần build. Quy tắc: /data/hst-agents/batch-build-rule.md — tác tử báo "READY FOR BATCH", S0 ráp build/batch-<n>. Owner duyệt biểu tượng Xóa định dạng (tẩy trắng).
- (21/11 06:50) Owner duyệt bỏ viền công thức/hình (fix/mathtype-border-1.0.3).
- (21/11 06:55) Owner duyệt Chuyển TeX ⇄ công thức (ảnh vòng 2) — feat/tex-toggle-1.0.3.
- 21/11 06:55 S0: nút ribbon "Công thức mới" = đổi nhãn nút có sẵn InsertObjectStarMath/InsertMath (không thêm nút trùng), tooltip nêu Ctrl+Alt+Q; nút "Chuyển TeX ⇄ công thức" thêm khi tex-toggle READY. Thay kế hoạch 06:05 (2 nút mới).
- 21/11 07:02 uno-save-hang: lỗi gốc LibreOffice (tái hiện cả LO 26.2.6.3), chỉ Windows, chỉ khi storeToURL từ luồng URP ngay sau tải tệp MathType OLE; mọi đường lưu của người dùng (Ctrl+S, tự lưu, tiện ích) chạy luồng chính và đạt. Không sửa sản phẩm trong 1.0.3; sửa harness test; soạn sẵn báo lỗi upstream. Chưa thử Ctrl+S bàn phím thật (UltraViewer giữ HST3).
- 21/11 07:17 batch-02 build/batch-02 @951f526c (clear-fmt, ribbon-equation 8eea8b9a, image-edits 87771636, tex 21506c3c, border 480ce3cd, uno-store, ctrl-alt-q 69f7a66f). Lưu ý tích hợp rc: hst-writer-ctrl-alt-q-equation.patch và image-edits cùng thêm dòng CppunitTest trong sw/Module_sw.mk — nhánh batch đã chỉnh ngữ cảnh hunk; khi gộp vào rc phải làm lại hunk đó.
- 21/11 07:20 chủ dự án: (1) không ai dùng UltraViewer trên HST3; (3) CÓ: Ctrl+E căn hình vẽ shape + bấm ba lần/Ctrl+bấm lề chọn cả văn bản → làm trong 1.0.3 (nhánh image-align, batch-03); (4) giữ biểu tượng tẩy trắng như bản đã duyệt (không làm viền đậm, không đổi kiểu Hiện đại); (5) KHÔNG gửi báo lỗi treo lên LibreOffice. (2) ảnh liên kết: chủ dự án hỏi lại, đang giải thích; tạm giữ phương án (a) giữ liên kết.
- 21/11 07:22 chủ dự án: đồng ý tắt UltraViewer trên HST3 (dịch vụ để Manual, không gỡ). Ảnh liên kết: làm giống Word — giữ liên kết, ghi mọi chỉnh sửa Word lưu được dưới dạng thuộc tính; hiệu ứng riêng HST (gamma, kênh màu, đảo màu) không lưu với ảnh liên kết; không tự nhúng. Vào batch-03.
- 21/11 07:27 chủ dự án: UltraViewer HST3 — giữ khóa Run tự chạy (phương án b). Tác tử test bàn phím thật trên HST3 phải kiểm foreground trước, nếu UltraViewer mở lại thì đóng bằng CloseMainWindow trước khi gửi phím.
- 21/11 07:30 chủ dự án đồng ý: mỗi tác tử được 1 lần build kiểm tra nhanh (Linux, --no-package, chỉ module đã sửa, chỉ test của mình) trước READY; tối đa 2. Ghi trong /data/hst-agents/batch-build-rule.md.
- 21/11 07:40 macOS treo: nguyên nhân = trình hướng dẫn NĐ30 (HST ▸ Văn bản hành chính từ thẻ Sheets) bị ẩn theo thẻ cha khi thẻ bị park (orderOut). Sửa Python fix/modal-dialog-visible-parent-1.0.3 @83f5b27f → batch-03. Guard C++ DocumentTabGroup (không park cửa sổ có hộp thoại modal) làm trong 1.0.3, không hoãn. Kiểm Windows.
- 21/11 07:52 chủ dự án đồng ý gộp lớp áo (pha 15) vào rc/1.0.3; tác tử tích hợp đang làm.
- 21/11 07:59 chủ dự án: tối ưu hover dòng danh sách lớp áo tầng 1 (+9 %) về ≤2 % TRƯỚC khi gộp vào rc/1.0.3 (nhánh fix/coat-list-hover-cost-1.0.3). HST1 sắp có người dùng: KHÔNG dùng HST1; đo hiệu năng và kiểm Windows trên HST4/HST5.
- 21/11 08:06 chủ dự án: HST3 cũng sắp có người dùng → không dùng HST3 (drain --hold hst3 trong hàng đợi build). Chỉ dùng HST4/HST5.
- 21/11 08:20 macOS: run 44849216324 (desktop-macos full, arm64+x86_64) trên build/macos-01 @f68a75eb = rc + 16 nhánh batch-01..03; xung đột đã giải: series, vi-overrides.jsonl, dispatch.py import, Module_sw.mk. Dự kiến dmg ~11:50.
- 21/11 08:29 S0 quyết (theo nguyên tắc chủ dự án "làm giống Word"): ảnh neo theo đoạn khi lưu DOCX/DOC giữ neo theo ký tự như Word (Word không có neo đoạn); ghi là giới hạn định dạng, không dùng cờ "khoá neo".
- 21/11 09:09 chủ dự án: HST3 rảnh lại, được dùng (đã drain --cancel hst3).
- 21/11 09:12 chủ dự án: hôm nay HST3/4/5 rảnh hoàn toàn; 21/11 18:00 → 23/11 07:30 HST1/3/4/5 rảnh hoàn toàn. Cấu hình hàng đợi build đã khớp (hst1 mở 18:00–07:30 và cả ngày Chủ nhật). Đo hiệu năng chính thức lớp áo trên HST1 từ 18:00.
- 21/11 09:34 CHỦ DỰ ÁN ĐỒNG Ý gộp ngay các nhánh đã đạt vào rc/1.0.3: batch-01 (templates-dialog, vi-insert-table-title, backstage test, ribbon-125, Backspace, bigsave), batch-02 (clear-fmt, ribbon-equation, tex, uno-store), batch-03 (image-align, win-altgr, ctrl-alt-q, modal-dialog). Chưa gộp: border, image-edits, guard, OMML.
- 21/11 10:05 CHỦ DỰ ÁN: "cho gộp vào rc/1.0.3 mọi nhánh đạt kiểm thử, không cần hỏi từng lần" (đạt = xanh đợt + đỏ lỗi đúng + fuzz 0 + gla11y + unit như nền). HST3 không có người dùng. 10:06 rc/1.0.3 = d154ae2a (13 nhánh + image-align 076326ee).
- 21/11 10:23 CHỦ DỰ ÁN: ngân sách hover 2 % = RIÊNG tô sáng hover (Linux bench µs / nền tắt lớp áo); Windows đo tuyệt đối <1 ms mỗi lần đổi dòng. Ứng viên caps 5b5fac74 đang kiểm.
- 21/11 10:31 CHỦ DỰ ÁN ĐỒNG Ý: bỏ hộp thoại modal sau Alt+\ (TeX), thay bằng dòng thông báo trên thanh trạng thái tự ẩn, không chặn gõ/Ctrl+Z. Nhánh fix/tex-toggle-notice-1.0.3.
- 21/11 10:52 LỖI MỚI (chủ dự án): copy văn bản trên Facebook (Ctrl+C) dán vào HST Office không hiện chữ. Đã giao tác tử dò lỗi (tái hiện HST5, giữ clipboard HTML, chứng minh nguyên nhân trước khi sửa). Phạm vi 1.0.3.
- 21/11 10:58 CHỦ DỰ ÁN: lỗi dán Facebook xảy ra trên Windows. ĐỒNG Ý bản sửa C++ nhỏ bỏ ô thanh tiến trình trống khi thanh trạng thái chỉ hiện chữ (range 0), nhánh fix/statusbar-text-only-1.0.3 dựa trên fix/tex-toggle-notice-1.0.3.
- 21/11 11:45 CHỦ DỰ ÁN: CHẤP NHẬN chi phí hover hiện tại 557f4415 (~3 % riêng tô sáng Linux, <1 ms Windows); bỏ điều kiện chặn gộp. Pha 15 gộp vào rc khi các điều kiện khác đạt.
- 21/11 12:00 CHỦ DỰ ÁN (lỗi dán web): khi dán HTML vào Writer → chữ thường trên nền trắng (bỏ màu chữ tương phản thấp + bỏ dải nền tối của giao diện tối, giữ đậm/nghiêng/liên kết/màu đọc được); SỬA LUÔN khung nổi position:absolute → đưa vào dòng. Chỉ khi dán; mở .html không đổi. Nhánh fix/web-paste-dark-mode-1.0.3.
- 21/11 12:19 CHỦ DỰ ÁN: BẬT mặc định tự lưu thẳng vào tệp gốc; thêm nút gạt BẬT/TẮT "Tự động lưu" ra ngoài cửa sổ như MS Office (clean-room). Đang lập phương án + mockup; giao diện mới cần chủ dự án duyệt trước khi làm.
- 21/11 13:15 CHỦ DỰ ÁN duyệt nút "Tự động lưu": chỗ A (đầu hàng thẻ ribbon, trước thanh truy cập nhanh); theo từng tài liệu, KHÔNG nhớ Tắt (mở lại luôn Bật); tự lưu cả ổ mạng/USB, lỗi thì "Tạm dừng" không hộp thoại; ĐƯA VÀO 1.0.3, LÙI PHÁT HÀNH (dự kiến chiều 22/11). Nhánh feat/autosave-toggle-1.0.3.
- 21/11 14:27 CHỦ DỰ ÁN: bỏ qua sd_import_tests-smartart cho 1.0.3 (khoảng trống đã biết của batch-06); bỏ lượt gói riêng cho Tự động lưu, ảnh và thử HST5 làm trên gói cuối.
- 21/11 16:20 CHỦ DỰ ÁN: VBA Sheets — (a) hộp cảnh báo mặc định "Tắt macro" + thanh vàng không bật lại được; (b) .xls mất macro gán nút Form/hình → cả hai ĐỂ 1.0.4. Không phải hồi quy 1.0.3. Báo cáo reports/vba-sheets-not-running.md.
- 21/11 16:30 CHỦ DỰ ÁN: nếu ~23:00 macOS chưa xong thì phát hành Windows + Linux trước, macOS theo sau.
- 21/11 16:31 CHỦ DỰ ÁN: HST1 rảnh sớm, dùng được ngay (không chờ 18:00).
- 21/11 17:00 CHỦ DỰ ÁN: phát hành tách → manifest theo HĐH qua User-Agent (macOS giữ 1.0.2, Win/Linux 1.0.3); KHÔNG ghi phiên bản lõi trong ghi chú phát hành. Cập nhật E2E: HST1 dừng (hồ sơ người dùng thật), dùng HST3 tài khoản kiemtra + gói repack test-mode.
- 21/11 17:35 CHỦ DỰ ÁN: thử cập nhật thật ngay sau khi đăng 1.0.3 (HST3, bản 1.0.2, tài khoản kiemtra); trượt thì trả manifest 1.0.2. Không ký manifest thử bằng khoá thật. Manifest theo HĐH: quy tắc đã thử cục bộ; phần .239 (P1–P5) giao remote-f2, bật N1 chỉ khi S0 nhắn trong đêm phát hành.
- 21/11 17:45 remote-f2: P1–P5 trên .239 đạt (đường thử đã gỡ, /update/ không đổi; sao lưu /root/backup-hst-update-per-os-20261121-173713; /etc/nginx/hst-update-per-os.conf có sẵn, chưa include). Log 22 ngày: macOS 324 IP, Windows 2399 IP, Linux 85 IP. S0: N1 dùng include tay vào server block 443 (quy tắc chỉ sống vài giờ tới khi có dmg); không dùng cust_nginx |*if SUB| chưa kiểm. N2 so sha, không dựa ETag.
- 21/11 18:35 S0 push rc/1.0.3 = 864eb920 (ỨNG VIÊN PHÁT HÀNH: rc 4efb9498 + batch-06 + autosave + README). batch-07 xanh 7/7, đỏ đúng; d288 48/49, lỗi sc testFunctionsODS có sẵn trên nền (đối chứng e506) → đã biết. Gói phát hành: MSI q261121-174033-3b16, Linux q261121-174039-4ce4; macOS run 44895476520.
- 21/11 20:07 CHỦ DỰ ÁN ĐỒNG Ý gộp rc/1.0.3 vào main và gắn tag v1.0.3 (tại 864eb920 hoặc commit phát hành), làm sau khi kiểm Tự động lưu/Alt+\ trên Windows (HST3) đạt.
- 21/11 20:10 CHỦ DỰ ÁN: HST1/3/4/5 không ai dùng trong 36h tới (đến ~08:00 23/11). Cửa sổ Settings/"nasm" trên HST5 không phải người dùng. Giữ quy tắc: HST4 không bấm giả; HST1 không ghi đè hồ sơ hiện có, không token/máy in. Gộp main + tag ngay khi HST3 đạt.
- 21/11 20:35 S0: HST3 xác nhận Tự động lưu Windows chạy (lỗi HST5 do --norestore của bộ thử), "Mẹo của ngày" không chặn, Alt+\ chạy. ĐÃ gộp main = 980a6862 (merge --no-ff rc 864eb920; khác rc chỉ website/marketing của main) và tag v1.0.3 → 864eb920 (đúng commit build gói).
- 21/11 20:52 S0: release.yml lấy gói từ run CI (Desktop Windows/Linux), không lấy gói build-queue; 1.0.2 có .asc từ CI. Đã chạy CI trên tag v1.0.3 (864eb920): Windows 44909413587, Linux 44909416642 (thường 3,5–5,5 h / 2,5–3,5 h). Chờ chủ dự án chọn: chờ CI (phát hành ~02:00 hoặc sáng 22/11) hay phát hành tối nay bằng gói build-queue (Linux thiếu .asc).
- 21/11 21:00 CHỦ DỰ ÁN: chờ gói GitHub Actions (CI Windows/Linux/macOS trên v1.0.3), chạy thử rút gọn sáng sớm, phát hành cả 3 HĐH sáng 22/11 (~07:00–09:00). Không cần phát hành tách.
- 21/11 21:00 CHỦ DỰ ÁN: thông tin nổi bật 1.0.3 (banner + Điểm mới) dùng Trợ lý AI thay cho nút Tự động lưu. Tự động lưu vẫn ở phần chi tiết.
- 21/11 20:57 CHỦ DỰ ÁN: banner ô 2 = "Trợ lý AI"; Điểm mới = "Trợ lý AI hỗ trợ soạn nội dung và công thức Bảng tính (sử dụng API riêng của người dùng)"; không ghi "tắt mặc định, dùng khóa API của bạn".
- 21/11 21:03 CHỦ DỰ ÁN: DUYỆT banner ĐÃ PHÁT HÀNH (ô 2 "Trợ lý AI"). Điểm mới: câu tóm tắt đổi "mở và lưu tệp lớn nhanh hơn" → "mở được tệp lên đến 150 MB"; ĐỒNG Ý đưa lên website ngay (2 tệp diem-moi/index.html + assets/css/style.css, gồm nút 1.0.3 ở thanh chọn phiên bản). Yêu cầu thêm banner "SẮP PHÁT HÀNH 1.0.3".
- 21/11 21:06 ĐÃ ĐĂNG /diem-moi/ thẻ 1.0.3 "Sắp phát hành" (bb4696f2, 2 tệp; remote-f2; backup .239 /root/backup-diem-moi-103-261121-2105/). Nhánh website/diem-moi-1.0.3 chưa gộp main — cần gộp để repo khớp live.
- 21/11 21:20 ĐÃ gộp website/diem-moi-1.0.3 vào main (fast-forward → bb4696f2, chỉ 2 tệp website, khớp live).
- 21/11 22:00 CHỦ DỰ ÁN: nền tảng nào build CI xong thì phát hành nền tảng đó (phát hành cuốn chiếu, release.yml append=true; manifest theo HĐH qua nginx per-OS).
- 22:05 S0 kế hoạch cuốn chiếu: mỗi HĐH = (a) smoke rút gọn trên gói CI [macOS: probe CI chữ ký/notarize + tab + mở app; Linux: vm103 cài deb/rpm/AppImage, phiên bản, tự lưu; Windows: HST3 cài đè 1.0.2, tự lưu, gỡ về 1.0.2] → (b) release.yml (lần đầu tạo release công khai, sau append=true) + kiểm sha256 → (c) remote-f2 đẩy tai/1.0.3 + đổi /tai/<hđh> → (d) ký manifest, per-OS N1 cho HĐH đó → (e) thử cập nhật thật. Lần đầu thêm: 6.2 kiểm lọc IP, 6.4 purge lượt hiển thị, 6.3 HOLD_VERSIONS=None, đổi thẻ Điểm mới sang "Bản hiện hành". docs/releases/v1.0.3.md đang đưa vào main.
- 22:10 remote-f2: 6.2 lọc IP ĐẠT; per-OS đổi sang dạng .mac/.win/.linux (S0 đồng ý, N0 = bản sao 1.0.2); HOLD None lúc phát hành macOS; SHA256SUMS cuốn chiếu. CHỜ CDA: hạn mức đĩa 4 GB (đang 2,17 GB, +1,5 GB 1.0.3) — nâng 6 GB hay xoá 1.0.2 từng hệ sau khi chuyển.
- 22:21 CHỦ DỰ ÁN: nâng hạn mức đĩa hasontech lên 7 GB (giữ 1.0.2). Yêu cầu xem thật trên máy HST chỗ bật/tắt chế độ chỉ đọc.
- 22:25 remote-f2: hạn mức hasontech = 7168 MB mềm / ~7885 MB cứng (cũ 4096). Backup /root/backup-quota-hasontech-20261121-2221/. Site 200.
- 22:28 CHỦ DỰ ÁN: Điểm mới — nút tải mỗi phiên bản: hàng trên Windows/macOS Apple Silicon/macOS Intel, hàng dưới 3 nút Linux; #tai-ve thẻ Linux chỉ còn dòng ".deb cho Ubuntu, Debian, Linux Mint; AppImage chạy trên mọi bản Linux; .rpm cho Fedora, openSUSE".
- 22:36 CHỦ DỰ ÁN: (1) viết Hướng dẫn sử dụng 1.0.3 trên main (lên website qua sync-help --ref main, duyệt trước); (2) duyệt nút tải Điểm mới; thẻ Linux #tai-ve = 3 dòng (.deb…; AppImage…; .rpm…); (3) trang Quyền riêng tư: bỏ mục banner — S0 hỏi lại vì mục 3 là công bố dữ liệu thật đang gửi.
- 22:40 CHỦ DỰ ÁN (đã được báo trang sẽ không còn liệt kê đủ dữ liệu gửi đi): XOÁ HẲN mục 3 "Số lượt hiển thị banner" trên /quyen-rieng-tu/.
- 22:45 ĐÃ ĐĂNG bố cục nút tải + thẻ Linux 3 dòng (0ec87783, 3 tệp; backup .239 /root/backup-office-0ec8-261121-2239/); main → 0ec87783. Quyền riêng tư 7316adcc chờ CDA xem ảnh.
- 22:41 CHỦ DỰ ÁN: duyệt đẩy /quyen-rieng-tu/ (7316adcc) và bỏ mục banner trong docs/PRIVACY.md; gộp main.
- 22:47 remote-f2 dừng hỏi lại (chính sách thiếu so với 1.0.2/1.0.3 vẫn gửi). S0 trả lời (a) đẩy nguyên — CDA đã quyết 22:40 (biết rõ đánh đổi) + 22:41 duyệt đẩy.
- 22:50 ĐÃ ĐĂNG /quyen-rieng-tu/ (7316adcc; backup .239 /root/backup-office-privacy-261121-2242/).
- 22:55 CHỦ DỰ ÁN duyệt; main → ade0558f (Quyền riêng tư + docs/PRIVACY.md bỏ banner).
- 22:48 CHỦ DỰ ÁN: /cai-dat/ bỏ "64-bit" cho Linux, deploy luôn không cần duyệt.
- 22:53 CHỦ DỰ ÁN: Hướng dẫn sử dụng 1.0.3 đưa thẳng lên website, không cần duyệt.
- 22:58 main → e49bc7fb (/cai-dat/ bỏ 64-bit Linux); remote-f2 đang đẩy 2 tệp.
- 23:00 ĐÃ ĐĂNG /cai-dat/ + /cai-dat/go-loi/ (e49bc7fb; backup /root/backup-office-caidat-261121-2255/).
- 23:02 macOS x86_64 run 44895476520 hết ngân sách giờ (budget-stop 18034 s, ccache đã lưu) → Collect dmg lỗi. Đã rerun --failed (dùng lại ccache; arm64 giữ nguyên).
- 23:00 Linux CI 44909416642 XONG (success). Đang smoke gói CI; chuẩn bị website đợt Linux (htaccess 3 dòng + thẻ Điểm mới "Đang phát hành", trang chủ giữ 1.0.2 tới khi Windows lên). Windows 44909413587 chạy; macOS x86 rerun.
- 23:10 Windows CI 44909413587 XONG (success, 864eb920). macOS run 44895476520 chạy trên build/batch-07 → job sign bị bỏ (chỉ main mới ký) → dmg không ký, KHÔNG phát hành được. Đã huỷ, chạy desktop-macos full trên main @e49bc7fb: 44922609657 (có ký+notarize). release.yml macos_commit cần macos-commit-paths.sh cho phép assets/marketing/ (3 ảnh quảng bá đổi trên main sau tag, không vào build) — hỏi CDA.
- 23:12 Tab probe 44922182163 (arm64 864eb920): cửa sổ thường ĐẠT; TOÀN MÀN HÌNH KHÔNG ĐẠT (hộp Văn bản hành chính bị che khi mở tab mới). Hỏi CDA có chặn macOS không.
- 23:16 CHỦ DỰ ÁN: macOS SỬA lỗi toàn màn hình (hộp NĐ30 bị che khi mở thẻ mới) RỒI mới phát hành macOS. ĐỒNG Ý sửa macos-commit-paths.sh thêm assets/marketing/. Giữ run main 44922609657 chạy để làm ấm ccache trên main.
- 23:14 main → c0a6c864 (macos-commit-paths.sh cho phép assets/marketing/; test đạt).
- 23:22 main → c72c03b9 (Hướng dẫn sử dụng 1.0.3: 2 trang mới Trợ lý AI, Công thức toán + 31 trang sửa); CDA cho đẩy thẳng.
- 23:25 ĐÃ ĐĂNG /huong-dan/ 1.0.3 (53 tệp; backup /root/backup-office-huongdan-103-261121-2320/).
- 23:26 CHỦ DỰ ÁN ỦY QUYỀN QUA ĐÊM (đồng ý cả 5): (1) release.yml bằng tài khoản haduyson, release công khai; (2) ký manifest khóa thật + bật per-OS; (3) HOLD_VERSIONS=None + purge lượt hiển thị 1.0.3 nội bộ (sao lưu trước); (4) chuyển trang chủ 1.0.3 khi Windows lên; (5) cập nhật thật HST3 hỏng → trả manifest về 1.0.2. Lỗi bất thường ngoài phạm vi → dừng chờ CDA. macOS: vẫn 1.0.3, nới kiểm release.yml cho đúng tệp sửa chỉ-darwin, ghi trong ghi chú phát hành; S0 tự phát hành macOS sáng 22/11 khi build ký + smoke đạt.
- 23:31 macOS fullscreen: nguyên nhân ĐÃ CHỨNG MINH (probe 44924218348): tài liệu mới vào Space toàn màn hình riêng; hộp thoại là child của cửa sổ cha ở Space khác; toFront không đổi Space. Overlay lần 1 KHÔNG ĐẠT; đang thử lần 2.
- 23:35 Linux smoke CI ĐẠT (GPG, rpm -K, sha, 6615/6615 tệp). Chạy release.yml platforms=linux (tạo release v1.0.3 công khai).
- 23:45 CHẶN: release.yml (run 44925121829) từ chối Linux run 44909416642 vì "must be a successful build on main" — S0 đã chạy build Win/Linux trên ref tag v1.0.3 (không phải main), và tag v1.0.3 đặt ở 864eb920 (commit rc) thay vì commit trên main như checklist 4.1–4.3. KHÔNG có release nào được tạo. Theo thoả thuận 23:26 (lỗi ngoài phạm vi → dừng chờ CDA): KHÔNG sửa cổng kiểm, KHÔNG dời tag. Chuẩn bị song song: build trên main @c72c03b9 — Linux 44925235670, Windows 44925238771 (sẵn cho phương án A).
  Phương án chờ CDA sáng 22/11: (A) phát hành từ main @c72c03b9 (hoặc commit main có cả bản sửa macOS) — dời tag v1.0.3 sang commit đó (chưa có release nào dùng tag); build main đang chạy. (B) giữ tag 864eb920, nới cổng: chấp nhận run trên ref tag khi head_sha == commit phát hành và commit là tổ tiên của main.
- 23:39 Chỉ đọc (HST5): KHÔNG có nút bật/tắt riêng; cách tắt = nút "Chỉnh sửa tài liệu" trên thanh thông báo; HST5 đã trả 1.0.2, hash khớp; chờ báo cáo read-only-where.md.
- 23:42 Báo cáo chỉ đọc xong: reports/read-only-where.md; ảnh /data/hst-agents/read-only-103/. HST5 về 1.0.2 (5802 tệp, 0 khác). 6 điểm cho 1.0.4 (không có nút bật/tắt; "(chỉ đọc)" còn sau khi sửa; Tự động lưu; hộp Windows tiếng Anh; nút Lưu chọn sẵn ở khôi phục; Bảo vệ trang tính dễ nhầm).
- 23:58 macOS toàn màn hình: overlay ĐẠT lần 2 (probe 44926283071: windowed=true, fullscreen=true, typed-after-close=true; bản gốc cùng run fullscreen=false). Fix 13ff9bdf (chỉ Python: dialog_on_screen.py, dialogs.py, test; chỉ darwin) cherry-pick lên main → f1004c92; unit 16/16 OK (discover). Huỷ build c72c03b9; build lại cả 3 trên f1004c92 để phương án A dùng chung 1 commit: Linux 44927177386, Windows 44927181187, macOS 44927184568 (xếp hàng sau 44922609657, cùng concurrency group, để hưởng ccache).
- 00:05 Windows smoke CI (864eb920) trên HST3 ĐẠT: cài đè 1.0.2, Tự động lưu ~31 s, xlsx/pptx/PDF đúng; HST3 đã về 1.0.2 (5667/5667). Ghi chú: ooSetupVersionAboutBox=26.8.3.1 (kiểm hộp Giới thiệu trên bản main); quyền icacls kiemtra trên C:/D:\hst-test chưa thu hồi. Bản phát hành theo A sẽ là build main f1004c92 → cần smoke nhanh lại MSI mới.
- 00:00 CDA chọn PHƯƠNG ÁN A (phát hành từ main). Dời tag v1.0.3 bị chặn quyền 2 lần (force-push tag) → chờ CDA cho phép. Chưa có release nào.
- 00:28 Fix macOS cần CẢ 2 commit (1f50f47b gắn lại hook NĐ30/scroll band khi chuyển cửa sổ). main → 3690dce0 (cherry-pick). Probe cuối 44928297275 ĐẠT cả 2 chế độ. Unit đầy đủ 3144: chỉ lỗi có sẵn test_pdf_open (thứ tự). LƯU Ý: test_dialog_on_screen chạy RIÊNG thì 2 fail (phụ thuộc thứ tự test) → sửa test sau 1.0.3. Rủi ro đã biết: hộp thoại không có on_moved chạy lại on_ready (citation_entry có thể ghi đè chỉnh sửa, chỉ macOS toàn màn hình); màn hình phụ có thể không nhận toàn màn hình.
  Huỷ build f1004c92; build lại trên 3690dce0: Linux 44930112416, Windows 44930115792, macOS 44930120051 (xếp sau 44922609657). Tag đích cho phương án A: 3690dce0.
- 22/11 02:36 S0: run 44922609657 (e49bc7fb) arm64 xong 02:33, x86_64 còn build (trần 5h ~04:20). Build main 3690dce0: Linux 44930112416, Windows 44930115792 đang chạy; macOS 44930120051 chờ. Tag v1.0.3 vẫn trỏ 864eb920 — chờ chủ dự án cho phép dời sang 3690dce0.
- 22/11 03:47 S0: 44922609657 x86_64 build xong 03:45 (4h23), sign arm64/x86_64 đang chạy. Lượt này trên e49bc7fb, chỉ dùng để kiểm đường ký; bản phát hành macOS lấy từ 44930120051 (3690dce0).
- 22/11 03:50 S0: Windows main 44930115792 THÀNH CÔNG. Giao tester smoke lại MSI trên HST3 (kèm hộp About), báo cáo reports/smoke-windows-main-1-0-3.md.
- 22/11 03:58 S0: 44922609657 (e49bc7fb) hoàn tất: build + sign arm64/x86_64 đều success — đường ký/notarize chạy được. macOS main 44930120051 đã bắt đầu chạy.
- 22/11 04:00 S0: integrator xác nhận 44922609657 arm64/x86_64: codesign hợp lệ, notarize Accepted, staple OK, spctl Notarized Developer ID, version 1.0.3. Không dùng phát hành (thiếu bản sửa toàn màn hình). Giao integrator kiểm tương tự + tab probe cho 44930120051.
- 22/11 04:05 S0: tab probe nhận run_id; lưu ý probe lấy dmg đầu tiên khớp '*macos*arm64*' (có thể là bản chưa ký) — việc sau 1.0.3: probe ưu tiên artifact *-signed-*.
- 22/11 04:33 S0: smoke Windows main 44930115792 ĐẠT (MSI sha256 ee5329bc…, About '1.0.3 (X86_64)'); HST3 về 1.0.2 DIFF=0. Báo cáo reports/smoke-windows-main-1-0-3.md. Việc sau: runner interactive-task.ps1 EXIT=93 giả.
- 22/11 05:21 S0: macOS main 44930120051 THÀNH CÔNG, ký/notarize/staple/spctl đạt cả arm64 (740acb91…) và x86_64 (1389c256…). Tab probe 44956207481 đang chạy.
- 22/11 05:24 S0: Linux main 44930112416 THÀNH CÔNG (04:55). Cả 3 bản build trên 3690dce0 đã xong. Giao tester kiểm gói Linux (reports/smoke-linux-main-1-0-3.md). Phát hành chỉ còn chờ dời tag.
- 22/11 05:35 S0: main 4c248918 — thêm hạn chế macOS toàn màn hình vào docs/releases/v1.0.3.md (dòng bản sửa macOS đã có sẵn ở 'Các lỗi khác đã sửa'). Tag vẫn đích 3690dce0 (mã giống nhau; release.yml lấy notes từ ref workflow).
- 22/11 05:40 S0: smoke Linux main 44930112416 ĐẠT (8 tệp, sha/GPG/rpm -K, 1.0.3, headless docx→pdf). Chênh với 864eb920: 4 tệp Python bản sửa macOS + 11 tệp trợ giúp mới (help 1.0.3) — đúng dự kiến. Autosave GUI Linux chưa kiểm (giống lần 21/11; autosave đã kiểm trên Windows). Sự cố pkill: mẫu 'artifacts/14727111013' chỉ khớp lệnh tải của chính agent, không ảnh hưởng tiến trình khác. Cả 3 OS sẵn sàng; chỉ chờ dời tag.
- 22/11 08:05 S0: chủ dự án tự dời tag v1.0.3 → 3690dce0 (tag obj aca7356b). Linux phát hành: release run 44969524832 success, public.
- 22/11 08:20 S0: Windows (release run 44969595855) và macOS (44969661077) append success. Release v1.0.3 public, 11 asset; SHA256SUMS khớp các gói đã smoke (msi ee5329bc, dmg arm64 740acb91, x86_64 1389c256, deb f5a942d8, rpm 5fdbb131, AppImage 0eab1c4b).
- 22/11 08:25 S0: giao remote-f2 phần máy chủ (tai/1.0.3 + SHA256SUMS, .htaccess cả macOS 1.0.3, ký manifest + per-OS, HOLD_VERSIONS=None + purge .158, trang chủ/diem-moi 1.0.3). Chờ báo bước manifest để thử cập nhật thật HST3.
- 22/11 08:23 S0: remote-f2 bước 1–4 XONG (tai/1.0.3 9 tệp sha OK; /tai/* 6 dòng → 1.0.3; manifest 1.0.3 ký khoá thật, per-OS include bật, kiểm sha PASS; rollback /root/backup-office-release-103-261122/update-1.0.2/; HOLD_VERSIONS=None; .158 xoá 5 dòng 1.0.3 ngày 20/11, backup /root/backup-hst-system/telemetry-103-release-261122-0815/). Bước 5: OK đẩy, đổi hero '150 MB' → 'tự động lưu', sinh lại /cai-dat/ + /go-loi/. Nhánh website/release-1.0.3 chưa gộp main. Giao tester thử cập nhật thật HST3 (reports/update-real-1-0-3.md).
- 22/11 08:35 S0: remote-f2 bước 5 XONG: trang chủ, /diem-moi/ (1.0.3 Bản hiện hành), config.js, /cai-dat/, /go-loi/ lên 1.0.3 từ website/release-1.0.3 @1f99dfde (chưa gộp main). Backup /root/backup-office-release-103-261122/site-before/. downloads.json: 0 dòng 1.0.3 (17 dòng UA 1.0.3 đều nội bộ/GHA, lọc đúng).
- 22/11 08:40 S0: remote-f2 báo chủ dự án yêu cầu trực tiếp ở phiên remote: gộp website/release-1.0.3 vào main (fast-forward 4c248918 → 1f99dfde). Main khớp site.
- 22/11 09:06 S0: cập nhật thật HST3: báo bản mới 1.0.3 ĐẠT; Cập nhật ngay → tải 10 s, sha ee5329bc khớp ĐẠT; cài dừng ở UAC (hộp consent trên secure desktop, không ai bấm, hết 125 s) — ứng dụng báo lỗi rõ ràng, không hỏng, HST3 vẫn 1.0.2 DIFF=0. KHÔNG phải lỗi cập nhật → không trả manifest. Tự kiểm khi khởi động: chạy ~3 phút sau khi đóng hộp khởi động ('Mở tài liệu văn phòng bằng HST Office?'), giới hạn 24 h; dạng infobar — chưa chụp. Chờ chủ dự án quyết UAC.
- 22/11 09:10 CHỦ DỰ ÁN: không ở gần HST3 → bước cài qua UAC hoãn (không hạ UAC); cho phép bấm 'Để sau' ở hộp mở tài liệu văn phòng để quan sát thông báo tự động. Manifest giữ 1.0.3 (luồng cập nhật không hỏng).
- 22/11 12:00 CHỦ DỰ ÁN duyệt sửa câu Tự động lưu ở trang hướng dẫn. main 55be0a23: khoi-phuc-tai-lieu (web 4 chỗ + help trong app 1 chỗ) 'vài phút một lần' → 'khoảng 30 giây sau lần sửa đầu, sau đó 3 phút một lần'. Giao remote-f2 đẩy 1 tệp web. Help trong app vào bản build sau (1.0.4).
- 22/11 12:05 remote-f2: khoi-phuc-tai-lieu (55be0a23) live, 200, sha khớp; backup /root/backup-office-huong-dan-autosave-261122/.
- 22/11 12:20 S0: gửi báo cáo đầy đủ https://claude.ai/artifact/WZnDr2LhDqPyrNj2DbSFwZ; thêm A7 vào kế hoạch 1.0.4. Thông báo tự động ĐẠT (infobar 1–2 s sau khi trả lời hộp khởi động).
- 22/11 13:16 S0: chủ dự án duyệt xoá các bản build cũ hơn 3 ngày trong /data/hst-build-queue/out (66 thư mục, danh sách ở scratchpad out-delete-261122.txt); /data còn 43 GB. Đã đưa ghi chú "chờ app tự mở lại sau Cập nhật ngay" lên /huong-dan/cap-nhat/ (main 069e9191, remote-f2 đẩy .239, sao lưu /root/backup-office-huong-dan-cap-nhat-261122/). Giao 4 việc 1.0.4: Start Center co giãn macOS, de5.docx không chọn được hình, sửa race cập nhật macOS + treo recovery UI, chữ nút Lưu bị trắng.
