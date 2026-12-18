# Sẵn sàng phát hành HST Office 1.0.2 (phần không thuộc thanh công cụ)

Người viết: fullstack-developer. Ngày 16/11/2026, giờ Asia/Saigon. Tip đối chiếu: `rc/1.0.2-batch5` @ eec5f8cc (01:53).
Tôi không merge, không build, không tạo tag hay release. Chỉ push một nhánh sửa nhỏ: `fix/ci-quality-102` (mục 6). Không đụng token USB. Không in bí mật nào.

## Kết luận nhanh

- Phần không thuộc thanh công cụ gần như đã sẵn sàng. Còn năm việc phải làm khi chốt commit R:
  - merge `fix/ci-quality-102` (584d627b), nhánh sửa hai lỗi ci-quality có từ trước; ở commit này ci-quality đạt 0 lỗi;
  - đưa `fix/version-string` vào batch5;
  - quyết định về 1187 chuỗi thương hiệu kỹ thuật;
  - có bằng chứng `rpm -K` từ build của integrator;
  - ký macOS trên main.
- Ký macOS: lần ký thành công gần nhất là 11/11 (run 43060602039, đủ 7 secret). Hôm nay đã thử ký lại bằng probe trên main (run 43754305603, dmg beta.4 đã công bố) và ĐẠT: chứng thư Developer ID dùng được, notary trả Accepted, staple xong.
- Đề xuất ghi chú phát hành đã gửi Lead (mục 3).
- Lịch: nếu train cuối đạt lúc T0, phát hành được sau khoảng 5 giờ; trường hợp xấu là 6,5 giờ (mục 5).

## 1. Danh sách kiểm phát hành (docs/RELEASE_CHECKLIST.md) đối chiếu với eec5f8cc

Từ 3f3a7555 (bản ứng viên tối 15/11) đến eec5f8cc, batch5 chỉ thêm năm merge:

- ghi chú 50 MB (080291a8);
- `fix/rpm-sign` (c2f62f78);
- `fix/smoke-pump-dialogs-only`;
- `fix/runtime-harness-modal-safe` (fe769829);
- `docs/help-thanh-cong-cu`.

Vì vậy bằng chứng trên gói của 3f3a7555 vẫn áp dụng cho phần sản phẩm, trừ trợ giúp và rpm.

Ký hiệu: ĐẠT = có bằng chứng; CHƯA = còn thiếu; ĐẠT* = đạt trên bản trước, phải chạy lại ở R.

| Mục | Trạng thái | Bằng chứng / còn thiếu |
|---|---|---|
| A1 Phiên bản | ĐẠT*, còn 1 nhánh | `VERSION` 1.0.2 và `release.json` 1.0.2 tại eec5f8cc. Windows .res: build-infra bc4b0ada/5581cbad, job train-041 `q261116-021523-280f` ghi log "175 HST exe/dll … FileVersion 1.0.2.10000, ProductVersion 1.0.2". **`--version` bỏ 680(Build:1): e9f1a65c (`fix/version-string`) CHƯA có trong batch5 và cũng chưa có trong `feat/ribbon-mockup-102`**; nhánh này đang ở train/1.0.2-041. Phải vào batch5 trước R. |
| A2 Lock upstream | ĐẠT | sha256 của 3 tarball trong `/home/office/upstream/cache/libreoffice` khớp `upstream/libreoffice-lock.json`. `gpg --verify` trả "Good signature" cho cả 3 tệp, khóa C2839ECA…AEA3 (keyring tạm, đã xoá). |
| A3 Áp patch sạch | ĐẠT | `fresh-apply2.sh /home/wt-batch5 /data/hst-agents/release-1.0.2-readiness/fresh` cho "apply exit 0" với 419 patch trong series, exit 0. Log: `/data/hst-agents/release-1.0.2-readiness/fresh-apply.log`. |
| A4 Nguồn công bố (tag + tarball + patches) | CHƯA | Làm khi tag `v1.0.2` ở R. |
| A5 license/NOTICE trong gói | ĐẠT* | deb 3f3a7555 giải nén có `/opt/hst-office1.0/{LICENSE,LICENSE.html,NOTICE}` (NOTICE 43 dòng). `THIRD_PARTY_NOTICES.md` không đóng gói, giống 1.0.1. |
| A6 LEG-03/06/07 | ĐẠT (chủ sở hữu chấp nhận như 1.0.1, 03:20 16/11) | docs/BLOCKERS.md vẫn mở. 1.0.1 phát hành mà không đóng các mục này. Cần chủ sở hữu xác nhận áp dụng như 1.0.1. |
| B1 check-branding | ĐẠT (chủ sở hữu chấp nhận 1187 chuỗi kỹ thuật như 1.0.1, 03:20 16/11) | `check-branding.py --install-root <deb 3f3a7555> --release 1.0.2`: assets ok, version fields ok, nhưng "2264 files, 1187 non-allowlisted hits", exit 1. Các chuỗi nằm ở `share/basic/ScriptForge/po`, `share/extensions/dict-*`, `share/glade`, MIME `vnd.openofficeorg.extension`, đều là tệp kỹ thuật. Bản 1.0.1 cũng có 1740 hits (c3.log, 07/11). Cần quyết định chấp nhận như 1.0.1 hay mở rộng allowlist. Log: `/data/hst-agents/release-1.0.2-readiness/check-branding.log`. |
| B2 Ảnh chụp splash/Start Center/About/icon | ĐẠT* một phần | Start Center và banner chụp trên HST3. About chưa chụp trên giao diện (báo cáo prep, phần 2). Đưa vào smoke cuối. |
| C1 Tạo/mở/lưu DOCX…ODP, PDF | ĐẠT* | Smoke Linux và HST1/HST3/HST5 ngày 15/11. Đối tượng nhúng: debugger-261116-0000 kết luận "treo" là lỗi harness; `uno_main_thread_load` đạt trên HST3 và HST5. |
| C2 check-defaults, C3 check-extensions, C4 check-templates | ĐẠT khi merge `fix/ci-quality-102` | `ci-quality.sh` tại eec5f8cc (worktree riêng) chạy 330 lệnh, có 2 lỗi; toàn bộ unit/brand test đạt, kể cả icon-snap đã trượt hôm 15/11; `check-templates` PASS 84 mẫu. Hai lỗi đều đã có ở 3f3a7555, không phải hồi quy: (a) `check-extensions.py`: "network/process module imported" trong `screen_work_area.py`, `system_boot.py`, `update_linux_install.py`, `windows_fault_note.py` của hst-vietnamese-tools; (b) shellcheck SC2094 (mức info) ở `scripts/linux/sign-linux-packages.sh` dòng 83–84. Checklist build bước 0 đòi ci-quality 0 lỗi, Đã sửa trên `fix/ci-quality-102` (584d627b), xem mục 6: ở commit này chạy 330 lệnh, 0 lỗi (log `/data/hst-agents/release-1.0.2-readiness/ci-quality-2.log`). Log lần đầu: `/data/hst-agents/release-1.0.2-readiness/ci-quality.log`. Các check runtime (Xvfb) chạy lại trên gói R ở VM103. |
| C5 Không kết nối mạng ngoài cập nhật | Đã kiểm kê tĩnh; CHƯA chạy thật | Danh sách đầy đủ ở mục 7, đã gửi coordinator để chủ sở hữu xác nhận. Tự động có 3 loại: kiểm tra cập nhật (office.hasontech.vn), danh sách banner và lượt hiển thị banner (system.hasontech.vn). Lượt hiển thị không tắt được. Lõi: online-update và breakpad đều tắt. Bằng chứng chạy thật: bước Linux 5 của mục 4, trên gói R. |
| C6 release.json + feed | ĐẠT (nháp) | Bản nháp `docs/releases/v1.0.2-update-draft/` và `fill-update-manifest-hashes.py` (8 test). `date` 2026-11-15 phải đổi thành ngày phát hành. |
| C7 Độ trễ chuột phải Linux | CHƯA | Chưa đo cho 1.0.2. Đã đưa vào bước Linux 6 của mục 4: `scripts/perf/run-context-menu.py --preset linux-parity` trên gói R. Mục tiêu: warm p95 ≤ 150 ms, cold p95 ≤ 400 ms. |
| D1 deb trên Ubuntu 24.04 sạch, gỡ/purge giữ tài liệu | ĐẠT* | Smoke Linux 15/11: cài mới, nâng cấp từ 1.0.1, purge sạch. Chạy lại `check-deb-install.sh` trên deb R. |
| D2 SHA-256, changelog, danh sách OS | CHƯA | Làm khi có 6 tệp. Ghi chú phát hành đã có bảng OS. |
| rpm đã ký | ĐẠT phần mã, CHƯA bằng chứng | c2f62f78 có trong batch5; build-infra `queue_sign.py` mặc định `linux_signing` = true cho job integrator. Chưa có job integrator nào sau sửa đổi trong queue: rpm của train-038 là `(none)`, đúng vì train không ký. Bằng chứng `rpm -K … digests signatures OK` sẽ có ở job integrator R. |
| E1 Windows .msi | ĐẠT* | MSI 3f3a7555: `check-msi-upgrade`, `check-msi-no-cli` 0 lỗi; nâng cấp và chặn hạ cấp đạt trên HST1/HST3/HST5. Bộ cài chưa ký số, đã ghi trong ghi chú phát hành. |
| E2 macOS dmg + notarization | CHƯA | Chỉ ký được trên main (mục 2). Số đo chuột phải trên Mac thật: chủ sở hữu (M2). |
| Website (tag, /tai/*, feed, /diem-moi/) | CHƯA | main 23151817 còn `config.js` version 1.0.1. Danh sách sửa nằm trong báo cáo prep, mục 5, gửi remote-5f khi có tệp. |

## 2. Kiểm thử ký macOS

- Không ký được trên tip batch5. Job `sign` của `desktop-macos.yml` có `if: github.ref == 'refs/heads/main'`, và environment `macos-signing` chỉ có branch policy `main`. Coordinator chọn cách (A) và không duyệt việc đổi policy hay workflow.
- Secret: environment `macos-signing` có đủ 7 tên (chỉ đọc tên): APPLE_API_ISSUER_ID, APPLE_API_KEY_ID, APPLE_API_KEY_P8_BASE64, APPLE_TEAM_ID, MACOS_DEVELOPER_ID_P12_BASE64, MACOS_DEVELOPER_ID_P12_PASSWORD, MACOS_SIGNING_IDENTITY.
- Trước khi dispatch, tôi đã kiểm `macos-signature-probe.yml` trên main: `permissions: contents: read`, chỉ `gh release download` và upload artifact. Các script `sign-notarize.sh`, `prepare-signing-probe.sh`, `signature-probe.sh` không gọi `gh`/`git`. Release và tag không bị sửa.
- Run 43754132976 (main, tag v1.0.1, arm64, sign=true): TRƯỢT sau 11 giây ở bước tải dmg ("release not found"), vì v1.0.1 là Draft nên GITHUB_TOKEN không thấy. Gate báo enabled=true, tức environment nhận main và đủ secret. Bước nhập chứng thư và notary chưa chạy.
- Run 43754305603 (main, tag v1.0.0-beta.4 đã công bố, arm64, sign=true): ĐẠT, chạy 19:46–20:00 UTC. Các bước "Import Developer ID certificate and check notary credentials" và "Sign, notarize, staple and verify" đều thành công. Notary trả `status: Accepted - Ready for distribution`. "The staple and validate action worked!". spctl: `accepted`, `source=Notarized Developer ID`. Log không in ngày hết hạn của chứng thư; bước import đã đạt, nên chứng thư còn hạn vào ngày 16/11. Đây là bằng chứng chứng thư, keychain và notary hoạt động. Việc ký chính nội dung 1.0.2 vẫn chỉ làm được trên main sau khi R lên main.
- Lần ký thành công gần nhất trước hôm nay: run 43060602039 (main 15b5bea1, 11/11). sign arm64 mất 12 phút, x86_64 mất 12 phút; cả bước "Import Developer ID certificate and check notary credentials" và "Sign, notarize, staple and verify" đều thành công.

## 3. Ghi chú phát hành: đề xuất đã gửi Lead (a4ad9ba32f2ab0b1f)

Toàn văn: `/tmp/claude-0/-home-office/9b7a3a59-b584-43cf-95a7-4b248497ec7a/scratchpad/release-1.0.2-readiness/release-notes-proposal.md`. Tôi không sửa `docs/releases/v1.0.2.md`.

- Mục "Dải lệnh, thanh truy cập nhanh và phím tắt" đổi thành "**Thanh công cụ mới**, thanh truy cập nhanh và phím tắt", cùng từ với trợ giúp (98a5c7b5). Nội dung theo mockup:
  - thẻ được sắp xếp lại, có nút lớn và thứ tự thu gọn;
  - Ctrl+F1 thu gọn thanh công cụ;
  - thanh truy cập nhanh 6 nút;
  - bộ Kiểu và Kiểu ô có xem trước, nút ▾ cho biểu đồ;
  - chú giải ngắn.
- Phím tắt: "Phím tắt giống các bộ văn phòng phổ biến" và "Mẹo phím … cũng giống …". Mọi ví dụ đều đã đối chiếu là `match` ở 98709c25: Ctrl+B, Ctrl+1, Ctrl+Shift+L, F2, F4, F7, F12, Alt+F8, Alt+F11 (Văn bản, Bảng tính) và Alt,H. Ctrl+F1 có trạng thái `handler`.
- Hạn chế đã biết:
  - Ctrl+E (Tự điền theo mẫu) để sang 1.0.3, đã có trên nhánh thanh công cụ;
  - tệp 50 MB mở được nhưng còn chậm, cải thiện ở 1.0.3, đã có;
  - thêm dòng VBA: "Trình chiếu và Vẽ chưa có trình sửa VBA và chưa có nút macro trên thanh công cụ. Ở Trình chiếu, Alt+F11 và Alt+F8 mở hộp Macro; ở Vẽ, Alt+F11 mở hộp Macro."
- Lưu ý dữ liệu: Alt+F8 trong Vẽ là deviation với `hst: null`, nghĩa là phím không làm gì. Muốn viết "Alt+F11/Alt+F8" cho cả Vẽ thì phải sửa phím này trước.
- **Lead đã áp (trả lời 16/11)** vào `docs/releases/v1.0.2.md` trên `feat/ribbon-mockup-102`, có chỉnh:
  - mục thanh công cụ áp cho cả 4 ứng dụng;
  - thanh truy cập nhanh ghi đủ 6 nút: Mới, Mở, Lưu, Hoàn tác, Làm lại, In; ví dụ đúng là "Alt, 4 chạy Hoàn tác" (dòng cũ ghi Alt, 2 là sai);
  - tên thẻ là "Trang đầu";
  - Alt+F11 không kèm chữ "VBA";
  - đã chỉnh chữ dòng Ctrl+E và dòng 50 MB.
- Lead **không thêm dòng VBA**. Lý do: `fix/shortcut-parity` (tip 6ea6679a, fa68e352) cho Alt+F11 trong Trình chiếu và Vẽ mở trình soạn VBA, và Alt+F8 trong Vẽ mở hộp Macro. Dữ liệu @98709c25 tôi đọc là bản trước khi nhánh đó vào. Coordinator yêu cầu kiểm Alt+F11/Alt+F8 trong Vẽ trên R (bước Windows 6 của mục 4).
- Không có tên sản phẩm của bộ tham chiếu (đã quét bản trên nhánh thanh công cụ và bản đề xuất).

## 4. Kịch bản smoke cuối (trên gói của R)

Quy tắc chung: theo common-rules và smoke-brief.

- Khóa console: chỉ lấy khi tệp khóa vắng; nhả bằng cách xoá tệp của mình.
- Chỉ đóng cửa sổ HST đã xác minh (wg safe-input), không gửi phím mù.
- Mỗi thư mục tạo trên máy test có `.hst-owner`.
- Không chạm token, không đụng phiên Admin.
- Tệp nhúng: tải bằng `uno_main_thread_load` (OnMainThread=True), profile gieo QUIET qua `windows_modal_safe.quiet_profile`, tên tệp mới cho mỗi lần mở. Hết thời hạn thì ghi tên hộp thoại modal (`windows_modal_safe.bounded`) trước khi kết luận "treo".
- Script nằm trong `/home/wt-release-102` sau khi worktree này chuyển sang R (chỉ đọc), hoặc trong worktree riêng ở R.

**Windows HST5 (nâng cấp 1.0.1 → R) và HST3 (cài mới), khoảng 60–75 phút mỗi máy, chạy song song**

1. Đẩy MSI R và MSI 1.0.1: `remote.py hst5|hst3 push <msi> D:\hst-test\rel102-final\`, kèm `.hst-owner`. Kiểm sha256 với SHA256SUMS của job.
2. HST5: `probe-upgrade-no-gac.ps1` (Phase upgrade rồi maintain) cho 1.0.1 → R. Yêu cầu: exit 0, log msiexec không có 1304/1935/1937, chỉ một sản phẩm, profile còn. Cài lại 1.0.1 phải bị từ chối (1603). HST3: `msiexec /i … /qn`, exit 0, một mục "HST Office 1.0.2". Lưu ý đã biết: `-Include` báo sai số tệp CLI; chỉ đọc phần msiexec và GAC.
3. Phiên bản: `soffice.com --version` phải là đúng "HST Office 1.0.2", không có "680(Build:1)" (cần e9f1a65c). FileVersion của soffice.exe và mergedlo.dll phải là 1.0.2.10000. Chạy `check-hst-version-everywhere.py` (bản Windows nếu có) hoặc đọc VS_FIXEDFILEINFO.
4. `"<inst>\program\python.exe" tests/runtime/check-windows-smoke.py --install <inst> --out D:\hst-test\rel102-final\smoke --screenshots …`, gồm cả bước (5) F1. Pump chỉ đóng hộp thoại (89e67828, 1573d315).
5. `"<inst>\program\python.exe" tests/runtime/check-windows-embedded-calc-roundtrip.py --instdir <inst> --out …\embed --timeout 60`: .odt và .docx giữ dữ liệu ô, không tự đóng.
6. Chỉ khi giữ khóa console: `check-windows-keytips-office-parity.py --install <inst> --out …\keytips`. Thêm một kiểm tay: trong Trình chiếu và Vẽ (HWND đã xác minh, `wg.chord(target=hwnd)`), Alt+F11 phải mở trình soạn VBA và Alt+F8 phải mở hộp Macro; đóng bằng `wg.close_dialog`; ghi tiêu đề cửa sổ làm bằng chứng. Phần kiểm thanh công cụ và mockup do Lead bổ sung.
7. HST5 ở 150% (`set_scale(150)`, chờ 5 giây; khi xong `set_scale(100)` trước khi nhả khóa): chụp PrintWindow Start Center (7 banner), hộp Giới thiệu (1.0.2, không có 26.8) và Writer/Sheets/Slides.
8. Dọn: giữ R đã cài, xoá ảnh và thư mục tạm của mình, nhả khóa, kiểm không còn soffice do mình khởi chạy.

**Linux VM103 (192.168.1.166), khoảng 75 phút (thêm C5 và C7); container dùng ảnh sạch, tự xoá**

1. `IMAGE=ubuntu:24.04 tests/runtime/check-deb-install.sh <deb R> <out>`, rồi `INSTALL_MODE=upgrade OLD_DEB=<1.0.1 deb>`. Thêm `IMAGE=debian:13`.
2. `RPM_KEY=data/hst/RPM-GPG-KEY-hasontech IMAGE=fedora:42 tests/runtime/check-rpm-install.sh <rpm R> <out>`: chữ ký OK, không dùng `--allow-unsigned-rpm`. Thêm `IMAGE=opensuse/leap:15.6`.
3. `tests/runtime/check-appimage.sh <AppImage R> <out>` (ubuntu:24.04 và 22.04).
4. Dưới Xvfb ở nice 19: `check-hst-version-everywhere.py --instdir <inst> --release 1.0.2`, `check-defaults.py`, `check-extensions.py`, `check-templates.py`, `check-banner-everywhere.py`, `check-backstage-print-margins.py`, `check-template-manager.py`.
5. **C5, kết nối mạng (chạy thật).** Dùng container ubuntu:24.04 có mạng, cài deb R, thêm `xvfb strace tcpdump`.
   - Chạy song song `tcpdump -i any -n -l 'udp port 53 or tcp[tcpflags] & tcp-syn != 0'`, ghi ra `net.pcap.txt`.
   - Chạy `strace -f -e trace=connect -o connect.txt` bọc `soffice --writer` trên Xvfb, với profile mới (`-env:UserInstallation=file:///tmp/p`).
   - Chờ 3 phút để có lượt kiểm cập nhật đầu và lượt tải banner. Mở thêm Bảng tính và Trình chiếu, đóng bằng UNO (`terminate`).
   - Yêu cầu: tên miền hỏi DNS chỉ gồm `office.hasontech.vn` và `system.hasontech.vn`. Mọi SYN đi tới IP của hai tên đó, cổng 443. Có đúng: GET `/update/latest-3.json?i=…` cùng `.sig`, GET `/hst-office/banners.json`, và POST `/hst-office/impressions` (POST chỉ có khi đã có lượt hiển thị; nếu cần thì chạy lại lần hai với cùng profile).
   - Lần chạy kiểm chứng: lặp lại với `AutoCheck=false` (Trình soạn cấu hình chuyên gia hoặc `-env`). Lúc đó không còn yêu cầu nào tới office.hasontech.vn. Không có kết nối nào khác khi người dùng không bấm gì.
   - Nếu VM103 không cho chạy tcpdump trong container: dùng `unshare -n` để chứng minh sản phẩm vẫn khởi động bình thường khi không có mạng (không treo, không có hộp lỗi), và chỉ dùng log strace cho danh sách đích.
6. **C7, độ trễ chuột phải:** `python3 scripts/perf/run-context-menu.py --platform linux --app /opt/hst-office1.0/program/soffice --preset linux-parity --start-xvfb --display :98 --output <out>/perf-102`, rồi `analyze-context-menu.py --candidate <out>/perf-102 --summary-only`. Đạt khi warm p95 ≤ 150 ms, cold p95 ≤ 400 ms, không có lần quá hạn 5 giây. Ghi số vào mục "Kết quả đã chạy" của CONTEXT_MENU_PERFORMANCE.md (cần chủ tệp đồng ý).
7. `scripts/check-branding.py --install-root <inst> --release 1.0.2`, so số hits với 1187 (không được tăng).
8. Dọn container và gói như smoke 15/11 (`dpkg -l` khớp trạng thái ban đầu).

**macOS qua CI (sau khi R lên main, chủ sở hữu duyệt)**

1. `gh workflow run desktop-macos.yml --ref main -f mode=full`: build arm64 và x86_64, verify dmg, coexist với LibreOffice gốc, rồi `sign` (Developer ID, notarize, staple, verify).
2. `gh workflow run r1-auto-macos.yml --ref main -f run_id=<run trên>` (để trống `items` để chạy tất cả): smoke tự động trên dmg arm64, gồm Gatekeeper vì dmg đã ký.
3. Tải dmg đã ký. Kiểm `CFBundleShortVersionString` 1.0.2, `CFBundleVersion` 10000, `xcrun stapler validate` (log CI), sha256.
4. Chủ sở hữu trên M2: cài từ `/Applications`, mở lần đầu, Cập nhật ngay từ 1.0.1, thanh công cụ và phím Cmd.

## 5. Lịch theo giờ từ train cuối đến phát hành

Số đo thật (`/data/hst-build-queue/jobs`, các job đầy đủ có gói, 15–16/11):

- Linux VM103: 19–49 phút, thường khoảng 24 phút.
- Windows: hst4 22–37 phút (thường 23–29); hst5 34–63 phút.
- Train chạy 20 phút một lần, hoặc ngay khi có 4 nhánh sẵn sàng.

macOS (GitHub):

- arm64 mất 40–44 phút khi có cache (11/11), 90–105 phút khi cache nguội (14–15/11).
- x86_64 mất 56–84 phút. Riêng ngày 14/11, job x86_64 bắt đầu sau arm64 2,4 giờ (chờ runner Intel).
- Bước sign mỗi kiến trúc khoảng 12 phút; r1-auto-macos khoảng 8 phút.

T0 = train cuối có `feat/ribbon-mockup-102` và `fix/version-string` đạt cả Linux lẫn Windows.

| Mốc | Thường | Xấu | Việc |
|---|---|---|---|
| T0+0:15 | 0:15 | 0:30 | Integrator merge vào batch5, chốt R, chạy fresh-apply và ci-quality |
| T0+0:20 | 0:20 | 0:40 | Integrator submit `--integrator` Linux và Windows (hst4). Chủ sở hữu duyệt đưa R lên main, dispatch `desktop-macos mode=full` ngay, vì macOS là đường găng |
| T0+0:50 | 0:50 | 1:30 | Linux xong, đã ký, có `rpm -K` |
| T0+1:00 | 1:00 | 1:45 | Windows xong (hst4; nếu rơi vào hst5 thì đến khoảng 1:25) |
| T0+1:00→2:15 | | →3:00 | Smoke song song: VM103, HST5, HST3 |
| T0+1:45 | 1:45 | 2:30 | macOS arm64 build xong |
| T0+2:00 | 2:00 | 4:30 | macOS x86_64 build xong (xấu: chờ runner Intel) |
| T0+2:15 | 2:15 | 4:45 | sign, notarize và staple xong |
| T0+2:30 | 2:30 | 5:00 | r1-auto-macos xong |
| T0+3:00 | 3:00 | 5:30 | Chủ sở hữu thử trên M2 và duyệt ghi chú phát hành |
| T0+4:00 | 4:00 | 6:00 | SHA256SUMS, fill-update-manifest-hashes (đổi `date`), ký và verify feed, gửi remote-5f |
| T0+5:00 | 5:00 | 6:30 | Website deploy, HEAD `/tai/*`, feed đăng sau cùng, tag `v1.0.2`, README dòng "Bản chính thức" |

- Muốn phát hành trong ngày 19/11 (trước 22:00) thì T0 phải đến trước 15:30 ngày 19/11 (chịu được trường hợp xấu), hoặc chậm nhất 17:00 nếu macOS chạy đúng thời gian thường.
- T0 sau 17:00 ngày 19/11 thì chuyển sang ngày dự phòng 20/11, sáng.
- Giảm rủi ro:
  - Ngay khi chủ sở hữu duyệt, chạy trước một lần `desktop-macos mode=preflight` trên main để làm ấm runner. Lần này không ký, rẻ.
  - Không để Windows của R rơi vào slot hst5-s2 (63 phút).

## Trạng thái tài nguyên

- Không còn tiến trình nền của tôi. Các lệnh `gh run watch` và hai lượt ci-quality đã kết thúc.
- Đã xoá `deb-x/` và `fresh/` theo lệnh của coordinator.
- Thư mục riêng `/data/hst-agents/release-1.0.2-readiness/` còn:
  - `wt/`: worktree của nhánh `fix/ci-quality-102`;
  - `linux-signing-check/` đã xoá theo lệnh coordinator;
  - các log.
- Không dùng máy test Windows, không lấy khóa console, không gửi job build.

## 6. Nhánh `fix/ci-quality-102` (584d627b, tách từ eec5f8cc, đã push, đã báo integrator)

- **SC2094 ở `scripts/linux/sign-linux-packages.sh`**: sửa thật trong mã, không tắt cảnh báo.
  - Trước đây vòng `for` trên glob đẩy qua pipe vào `xargs sha256sum > "$linux"`, nên cùng một pipeline vừa đọc vừa ghi tệp đó. Lệnh `case` có loại tệp này ra nên kết quả vẫn đúng, nhưng thứ tự glob và lúc mở tệp phụ thuộc vào cách hai tiến trình chạy.
  - Nay danh sách được lập xong thành mảng rồi mới gọi `sha256sum -- "${files[@]}" > "$linux"`. Tập tệp giữ nguyên: đã kiểm riêng khối này trên thư mục giả có SHA256SUMS cũ và tệp .asc.
  - shellcheck báo 0. `test_linux_signing_release_gate.py` OK.
- **check-extensions**: đọc từng module. Cả bốn chỉ dùng hệ điều hành cục bộ, không có mạng:
  - `screen_work_area`: ctypes gọi user32 `SystemParametersInfoW(SPI_GETWORKAREA)`;
  - `system_boot`: ctypes `GetTickCount64` (Windows), đọc `/proc/stat` (Linux), `sysctl -n kern.boottime` (macOS);
  - `update_linux_install`: `dpkg-query -S` hoặc `rpm -qf` trên chính soffice của nó;
  - `windows_fault_note`: ctypes `SetEnvironmentVariableW`.
  - Đưa cả bốn vào allowlist `LOCAL_SYSTEM` trong `scripts/extension_content.py`, mỗi tệp một dòng lý do. Allowlist dùng luật `LOCAL_TOOL_IMPORT`: subprocess và ctypes được phép, module mạng vẫn bị cấm.
  - Thêm ca self-test "network in local system tool" vào `scripts/check-extensions.py`; `--self-test` ĐẠT.
- Kết quả: `ci-quality.sh` tại 584d627b chạy 330 lệnh, 0 lỗi; `check-authored-lines` 0 lỗi.
- Không đổi sản phẩm, gói hay .oxt. Nhưng như integrator chỉ ra, `sign-linux-packages.sh` nằm trên đường ký phát hành. Train không chạy bước ký, nên thay đổi này chỉ được kiểm thật ở job integrator Linux của R: phải có "linux signing: OK", `rpm -K` báo OK, `sha256sum -c` đạt. Merge có cần train không: chờ coordinator.
- **Commit 007cd975 trên cùng nhánh:**
  - `tests/runtime/check-linux-signing.sh` (hỏng từ bc4e9705) đã sửa:
    - test kiểm chính script trong repo từ chối khóa dùng một lần ("is not the key", không ký gì);
    - sau đó ký bằng bản sao nguyên vẹn của script trong cây tạm có `data/hst/RPM-GPG-KEY-hasontech` là khóa công khai dùng một lần;
    - thêm ca khóa bí mật không khớp fingerprint;
    - kiểm tra trong sản phẩm giữ nguyên, script không có công tắc test.
  - Chạy trên gói train-038: 11 PASS, 0 FAIL. Gồm rpm -K OK, các tệp .asc verify được, SHA256SUMS theo cách lập mới đạt. Log: `/data/hst-agents/release-1.0.2-readiness/linux-signing-check.log`.
  - `docs/PRIVACY.md`: theo quyết định của chủ sở hữu (03:4x), ghi rõ lượt hiển thị banner ẩn danh, theo ngày, không mã máy, không tắt được. Câu tương ứng cho ghi chú phát hành đã gửi Lead.
  - Trang công khai `quyen-rieng-tu/index.html` (batch5 và main) chưa nhắc tới lượt hiển thị: remote-5f cần thêm khi deploy (đã báo coordinator).

## 7. C5: kiểm kê các kết nối ra ngoài của 1.0.2 (đọc mã, đối chiếu docs/PRIVACY.md)

| # | Khi nào | Host | Yêu cầu | Tắt được? |
|---|---|---|---|---|
| 1 | Tự động, tối đa 1 lần/24 giờ khi khởi động | office.hasontech.vn | GET `/update/latest-3.json?i=<UUID ẩn danh>` + `.sig`; dự phòng `latest-2.json`, `latest.json` | Có: `HSTUpdate/AutoCheck`; riêng mã máy: `SendInstallId` |
| 2 | Tự động, tối đa 1 lần/24 giờ | system.hasontech.vn | GET `/hst-office/banners.json` (có chữ ký) và ảnh banner trên cùng host | Không: docs/BANNERS.md dòng 6 ghi không có tùy chọn ẩn hay khóa tắt cho quản trị |
| 3 | Cùng lúc với 2 | system.hasontech.vn | POST `/hst-office/impressions`: phiên bản, ngày, số lượt theo banner; không có mã máy | Không, PRIVACY.md ghi "Luôn bật" |
| 4 | Người dùng bấm banner | system.hasontech.vn | HEAD `banners.json` để kiểm máy chủ còn trả lời; trình duyệt mở `/hst-office/go/<id>`, máy chủ không trả lời thì mở hasontech.vn | — |
| 5 | Người dùng bấm Cập nhật ngay | office.hasontech.vn | Tải lại feed, tải bộ cài `/tai/<bản>/…`; chỉ cho chuyển hướng tới github.com/haduyson/hst-office/releases/download và *.githubusercontent.com | — |
| 6 | Người dùng bấm Gửi báo lỗi | system.hasontech.vn | POST `/hst-office/api/error-reports` | — |
| 7 | Người dùng bấm Tra cứu trích dẫn (Writer) | doi.org, api/data.crossref.org, api/data.datacite.org, eutils.ncbi.nlm.nih.gov, export.arxiv.org, openlibrary.org | GET | Quản trị: `Citations/OnlineLookup` |

- Lõi LibreOffice: `--enable-online-update` và `--enable-breakpad` đều tắt theo mặc định của configure (configure.ac dòng 14682 và 11745), và không script build nào bật lại. Vì vậy lõi không tự kiểm cập nhật và không tự gửi báo lỗi.
- Liên kết trợ giúp và quyền riêng tư do trình duyệt mở, không phải sản phẩm gửi.
- Chưa kiểm: kiểm thu hồi chứng thư hoặc lấy dấu thời gian lúc người dùng ký số, và ảnh liên kết từ xa trong tài liệu. Cả hai đều do người dùng hoặc tài liệu gây ra.
- Đã gửi coordinator để chủ sở hữu xác nhận. Bằng chứng chạy thật: bước Linux 5 của mục 4.

## Status

Status: DONE_WITH_CONCERNS
Summary: Đã đối chiếu checklist tại eec5f8cc, chạy probe ký macOS trên main và đạt, Lead đã áp đề xuất ghi chú phát hành, đã có kịch bản smoke cho 3 nền tảng (gồm C5 và C7) và lịch theo giờ. Hai lỗi ci-quality đã sửa trên `fix/ci-quality-102` và chờ integrator merge. Còn mở: `fix/version-string`, check-branding, bằng chứng `rpm -K`, và bằng chứng chạy thật cho C5/C7 trên R.

Concerns:
0. `fix/ci-quality-102` (584d627b, 007cd975) phải vào batch5 trước R; nếu không, bước 0 của checklist build (ci-quality 0 lỗi) trượt. Chờ coordinator quyết định có cần train hay không.
1. `fix/version-string` (e9f1a65c) chưa có trong batch5 và cũng chưa có trong nhánh thanh công cụ. Nếu R thiếu nhánh này, `--version` vẫn còn "680(Build:1)".
2. check-branding báo 1187 chuỗi kỹ thuật. Chưa ai quyết định chấp nhận như 1.0.1 hay mở rộng allowlist; mục B1 vẫn mở.
3. Chưa có bằng chứng `rpm -K` từ job integrator sau c2f62f78; chỉ có mã và cấu hình.
4. C5 mới có kiểm kê tĩnh; C7 chưa đo. Cả hai cần chạy thật trên gói R (bước Linux 5 và 6). Lượt hiển thị banner gửi tự động và không tắt được: cần chủ sở hữu xác nhận.
5. GitHub release v1.0.1 vẫn là Draft. Các công cụ dùng `gh release download` bằng GITHUB_TOKEN (như probe ký) không thấy release này.

Câu hỏi còn mở:
1. Chủ sở hữu có chấp nhận LEG-03/06/07 và check-branding (1187 hits, toàn tệp kỹ thuật) như ở 1.0.1 không?
2. Đã trả lời: fix/shortcut-parity làm Alt+F8 trong Vẽ hoạt động, sẽ kiểm trên R. Lead không thêm dòng VBA.
3. Đã trả lời: các phím lệch đều theo quyết định của chủ sở hữu ngày 15/11; không đưa vào ghi chú phát hành.
4. Đã trả lời: integrator đưa R lên main sau khi chủ sở hữu duyệt; coordinator xin duyệt khi R xanh.
5. Đã làm: `fix/ci-quality-102`.
6. Đã trả lời: chủ sở hữu giữ việc gửi lượt hiển thị và yêu cầu nói rõ; đã sửa PRIVACY.md và gửi câu cho Lead. Còn lại: remote-5f bổ sung trang quyền riêng tư công khai.
7. Đã làm: `check-linux-signing.sh` sửa ở 007cd975.

## Cập nhật cuối (coordinator, 16/11)

- `fix/ci-quality-102` được merge không qua train, theo luật script/CI. Integrator kiểm ở job R.
- Coordinator đã gửi remote-5f đoạn văn về lượt hiển thị banner cho trang quyền riêng tư công khai.
- Chủ sở hữu chấp nhận LEG-03/06/07 và 1187 chuỗi thương hiệu kỹ thuật như ở 1.0.1 (03:20).
- Việc còn lại của tôi: chạy C5 và C7 (mục 4, các bước Linux 5 và 6) trên gói R, khi Lead hoặc integrator báo R đã dựng xong.

## Kết quả smoke trên bản R thử (rc/1.0.2-batch5 @a868be9b, có ribbon-mockup-102 @15ef58b6)

Gói: Linux job `q261116-101021-4150`; Windows job `q261116-101023-a7b6`, MSI sha256 2ebea0d3…, khớp SHA256SUMS. Đây là bản dựng thử; bản R cuối thêm bản sửa công thức DOCX, nên trên R cuối chỉ cần kiểm lại phần chênh đó.

### Windows: ĐẠT

**HST4, nâng cấp từ 1.0.1:**
- msiexec exit 0, không có 1304/1935/1937.
- Chỉ còn một sản phẩm: HST Office 1.0.2 1.0.2.10000.
- Cài lại 1.0.1 lên trên bị từ chối (1603); bản 1.0.2 vẫn nguyên.
- `soffice.com --version` in ra "HST Office 1.0.2", không còn 680(Build:1).
- soffice.exe, soffice.bin, mergedlo.dll và swlo.dll đều mang FileVersion 1.0.2.10000.
- `check-windows-smoke.py` đạt 34/34, kể cả F1 (thư mục gốc trợ giúp có mặt).
- `check-windows-embedded-calc-roundtrip.py` đạt 11/11: .odt và .docx, mở ẩn lẫn mở hiện, đều giữ nguyên dữ liệu ô.

**HST5, cài mới sau khi gỡ bản dev 1.0.2:**
- msiexec exit 0, không có lỗi. Hash xcu trong profile kiemtra không đổi.

**Kiểm trong console (giữ khóa; phím gửi tới HWND đã xác minh) bằng script `check-r-vba-keys.py`:**
- Trình chiếu: Alt+F11 mở Basic IDE ("Không tên 1.VBAProject - HST Office Basic") và tạo VBAProject/Module1.
- Vẽ: Alt+F11 cho kết quả giống Trình chiếu. Alt+F8 mở hộp Macro, tiêu đề hộp là "BASIC Macro" (chữ tiếng Anh).
- Ở 150%, Writer, Sheets và Slides đều mở. Ảnh chụp Writer cho thấy thanh công cụ và banner hiện đúng. Đã đặt lại 100% (exit 0).
- Tổng 9/9 đạt.

**Dọn dẹp:**
- Đã nhả khóa HST5. Không dùng HST3, vì admin đang ở console và đang mở HST Office.
- Đã xoá `D:\hst-test\rel102-r` trên HST4 và HST5. Bản R vẫn để cài trên máy.
- Bằng chứng: `/data/hst-agents/release-1.0.2-readiness/hst4-evidence`, `hst5-evidence`.

### C5, kết nối mạng trên Linux

Chạy trong container ubuntu:24.04 trên dev server ở nice 19, ghi tcpdump (DNS và SYN) cùng strace `connect`. Có ba lượt cho bản R (profile mặc định, `AutoCheck=false`, profile đã trả lời sẵn các câu hỏi lúc khởi động) và một lượt đối chứng cho 1.0.1.

- **Mọi lượt đều chỉ có một tên miền được hỏi DNS là `system.hasontech.vn`.** Có 44 kết nối tới 103.122.221.158:443, dồn trong khoảng 20 giây đầu, sau đó không còn gì. Đây là lần đầu tải danh sách banner và 42 ảnh. Ngoài ra chỉ có DNS (8.8.8.8:53) và CUPS cục bộ (127.0.0.1:631).
- **Không có kết nối lạ nào.**
- **Không quan sát được kiểm tra cập nhật (office.hasontech.vn), kể cả khi chờ 5,5 phút.** Bản 1.0.1 trong cùng điều kiện cũng vậy, nên đây không phải hồi quy của 1.0.2. Nhiều khả năng do môi trường: Xvfb không có trình quản lý cửa sổ, và chuỗi câu hỏi khởi động được hoãn lại. Đường kiểm tra cập nhật gọi bằng tay đã chạy được trên Windows (smoke dispatch `update:Check` mở hộp "Kiểm tra cập nhật").
- **Cũng không quan sát được POST `/impressions`.** Lần tải đầu xảy ra trước khi có lượt hiển thị nào để gửi.
- Bằng chứng: `r-linux-c5c7/`, `c7-r2/`, `c5-r3/`, `c5-101/`.

### C7, độ trễ menu chuột phải trên Linux: TRƯỢT so với 1.0.1 trong cùng điều kiện

Đo bằng preset `linux-parity` trong container, ở nice 19, `--cpus 4`. Bản R chạy hai lượt, 1.0.1 chạy một lượt đối chứng ngay trước lượt R thứ hai.

| Ô (warm) | 1.0.1 median / p95 | R lượt 1 median / p95 | R lượt 2 median / p95 |
|---|---|---|---|
| Writer | 61,6 / 148,8 ms | 144,4 / 170,0 | 126,5 / 183,3 |
| Sheets | 68,1 / 133,3 | 117,4 / 142,0 | 109,6 / 143,8 |
| Slides | 124,9 / 204,2 | 134,2 / 282,6 | 133,8 / 372,1 |

- `analyze-context-menu.py --baseline` báo hồi quy (vượt cả 10% lẫn 20 ms) ở Writer warm và Slides warm, ở cả hai lượt R.
- Median warm của Writer gần gấp đôi; Sheets tăng khoảng 45 ms.
- Phép đo cold không ổn định: R có 4–5 lần quá hạn trên 5, còn 1.0.1 có 1–2 lần. Lượt R thứ hai dừng giữa chừng và thiếu hai ô cold.
- Ngay cả 1.0.1 cũng không đạt ngưỡng tạm (cold ≤ 400 ms; Slides warm ≤ 150 ms) trong môi trường này, nên chỉ phép so tương đối là có ý nghĩa.
- Nghi vấn: thanh công cụ mới (ribbon-mockup) cập nhật trạng thái mỗi lần bấm chuột phải. Cần người phụ trách thanh công cụ hoặc hiệu năng đo lại trên máy thật (VM103 không tải, hoặc Windows) trước khi kết luận.
- Bằng chứng: `r-linux-c5c7/perf-102`, `c7-r2/perf-baseline` (R), `c7-101/perf-baseline` (1.0.1).

### C7 trên Windows HST5 (máy thật, console, cùng máy và cùng script cho cả hai bản)

Repo chưa có công cụ đo menu ngữ cảnh cho Windows, nên tôi viết `measure-context-menu.py` trong scratchpad.

- **Cách đo:** bấm chuột phải bằng SendInput vào giữa vùng tài liệu, sau khi lớp input an toàn đã xác nhận cửa sổ dưới con trỏ là của HST. Thời gian tính tới lúc tiến trình office có thêm một cửa sổ top-level hiện lên, tức là menu. Đóng menu bằng Escape gửi tới cửa sổ HST đã xác minh.
- **Mẫu:** bỏ một lượt khởi động rồi lấy 10 mẫu warm cho mỗi ứng dụng, profile mới. Với 10 mẫu, p95 chính là giá trị lớn nhất.

| Ứng dụng | R (a868be9b), median / p95 | 1.0.1, median / p95 | Chênh median |
|---|---|---|---|
| Writer | 40,9 / 61,4 ms | 56,0 / 65,3 ms | R nhanh hơn 15 ms |
| Sheets | 46,8 / 60,7 ms | 49,3 / 53,0 ms | R nhanh hơn 2,5 ms |
| Slides | 36,8 / 53,4 ms | 56,3 / 72,9 ms | R nhanh hơn 19,5 ms |

- **Kết luận:** hồi quy của Writer KHÔNG xuất hiện trên Windows. Ngưỡng hồi quy là median chậm hơn quá 50 ms hoặc p95 trên 250 ms; ở đây R còn nhanh hơn hoặc ngang 1.0.1 ở cả ba ứng dụng, và cả ba đều nằm dưới mục tiêu warm p95 ≤ 150 ms.
- Phần chậm đo được trên Linux trong container: chưa biết do môi trường container (nice 19, Xvfb không có trình quản lý cửa sổ) hay do backend gtk3/X11, vì tôi chưa đo Linux trên máy thật.
- Sau khi đo, HST5 đã được cài lại R ({D70D39E4…}), khóa đã nhả, `D:\hst-test\rel102-cm` đã xoá.
- Log: `/data/hst-agents/release-1.0.2-readiness/hst5-context-menu/cm-r.log` và `cm-101.log`.
