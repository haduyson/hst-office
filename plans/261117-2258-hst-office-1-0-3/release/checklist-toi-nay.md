# Ngày phát hành HST Office 1.0.3: việc cần làm theo thứ tự (21/11/2026, giờ Asia/Saigon)

Soạn lúc 16:25–17:10 ngày 21/11. Đây chỉ là bản chuẩn bị: chưa làm bước nào dưới đây.
Đối chiếu: `docs/RELEASE_CHECKLIST.md` (mục A–E và mục "Đưa bản phát hành lên office.hasontech.vn"), `plan.md` (các dòng về
.239, HOLD_VERSIONS và purge), `reports/internal-traffic-filter.md`, `reports/telemetry-test-leak*.md`.

Ký hiệu người làm:
- **[CDA]**: chủ dự án tự làm.
- **[CDA duyệt]**: S0 chuẩn bị, chủ dự án duyệt rồi mới làm.
- **[S0]**: S0 làm.
- **[Web]**: phiên quản lý website (remote-f2/remote-5f) làm, có máy vào .239.
- **[Test]**: tác tử kiểm thử trên HST3/HST4/HST5 và Linux, giữ khóa console. Không dùng HST1 trước 18:00.

Khung giờ: phát hành 23:30–00:30. **Mốc 23:00**: nếu lúc đó chưa có dmg macOS đã ký, notarize và qua smoke thì đi theo
**nhánh phát hành tách** (mục 9). Quyết định của chủ dự án lúc 16:30.

---

## 0. Cổng vào (trước 21:30)

| # | Việc | Ai | Xong khi |
|---|---|---|---|
| 0.1 | Đợt 6 (ảnh giữ chỉnh sửa, dán web giao diện tối) và đợt 7 (Tự động lưu) đã gộp vào `rc/1.0.3` và push. Hiện tại `origin/rc/1.0.3` = 4efb9498; worktree `/home/wt/rc-merge` đã gộp tại máy image-edits và web-paste (b784955a) nhưng **chưa push**. | S0 | `git log origin/rc/1.0.3 --first-parent` có đủ các merge |
| 0.2 | Một gói cuối cho mỗi nền tảng, build từ đúng một commit của rc: MSI và Linux qua `build-queue.sh`, macOS qua `desktop-macos.yml` mode=full. Theo quyết định 14:27, lượt thử Tự động lưu, ảnh và HST5 làm trên gói cuối này. | S0 | 3 job xanh, cùng SHA |
| 0.3 | Unit, fuzz 0, gla11y như nền. Đã biết và được chấp nhận: `test_pdf_open` hold, `test_mail_merge_design` (XCallback), `shells/uiwriter2/uiwriter11`, `sd_import_tests-smartart` (14:27). | S0 | không có lỗi mới |
| 0.4 | Xử lý hết các dấu `[CHỜ ĐỢT 6]`, `[CHỜ ĐỢT 7]` và `[CHỜ SMOKE]` trong `release/v1.0.3.md`. Mục nào chưa gộp thì xoá khỏi ghi chú, không để lại. | S0 | grep `\[CHỜ` trả 0 dòng |
| 0.5 | Chốt việc ghi "lõi LibreOffice 26.8.3.1" trong ghi chú (xem comment trong v1.0.3.md: xung đột với ràng buộc không lộ phiên bản lõi). | **CDA** | có câu trả lời |

## 1. Phiên bản và tên gói (kiểm chỉ đọc trên commit sẽ phát hành, ký hiệu `$R`)

```bash
git show $R:VERSION                                # phải là 1.0.3
git show $R:data/hst/release.json                  # "release": "1.0.3", không có hậu tố -beta/-rc
git show $R:docs/BUILD_MATRIX.md | grep -n '1.0.3'  # dòng "| `1.0.3` | `26.8.3.1` |"
scripts/check-branding.py --release --install-root <instdir của gói cuối>
```
- Tên tệp gói phải đúng: `HSTOffice_1.0.3_Win_x86-64_en-US_vi.msi`, `HSTOffice_1.0.3_Linux_x86-64.deb`,
  `HSTOffice_1.0.3_Linux_x86-64.rpm`, `HSTOffice_1.0.3_Linux_x86-64.AppImage`, `HSTOffice_1.0.3_macOS_arm64.dmg`,
  `HSTOffice_1.0.3_macOS_x86_64.dmg`.
- About và `soffice --version` hiện `1.0.3`, không có số lõi. Gói deb là `hst-office1.0*`, cài vào `/opt/hst-office1.0`. MSI có ProductVersion 1.0.3.10000.
- Ai: S0. Đã kiểm sẵn lúc 17:00 trên `/home/wt/rc-merge` (b784955a, con của 4efb9498): VERSION = `1.0.3`, release.json = `1.0.3`, BUILD_MATRIX có dòng 1.0.3 → 26.8.3.1. Phải kiểm lại trên `$R`.

## 2. Windows: cài đè và an toàn MSI (trên MSI cuối)

```bash
python3 scripts/check-msi-upgrade.py --msi HSTOffice_1.0.3_Win_x86-64_en-US_vi.msi   # UpgradeCode, không phiên bản tệp khóa nào giảm
python3 scripts/check-msi-no-cli.py --msi HSTOffice_1.0.3_Win_x86-64_en-US_vi.msi   # không cli_*, không MsiAssembly
```
- Smoke `upgrade-from-1.0.2` trên HST5: cài 1.0.2, cài đè 1.0.3, tài liệu và tùy chỉnh còn nguyên, macro VBA vẫn chạy.
  Nếu không cài đè được thì ghi chú phát hành phải yêu cầu gỡ bản cũ, và nguồn cập nhật bỏ `installers.windows` (RELEASE_CHECKLIST, dòng cuối).
- Ai: Test chạy, S0 xem kết quả.

## 3. Smoke test 3 hệ điều hành (trên gói cuối)

Mỗi máy chạy với hồ sơ mới, qua `tests/runtime/no-hst-telemetry.sh` (Linux) hoặc trên máy đã chặn system.hasontech.vn.
Windows: HST5 và HST4 (HST3 được dùng theo 09:12). macOS: runner CI và probe. Có ảnh cho mỗi dòng.

### 3a. Chung (Windows, Linux, macOS)
- Cài đặt (Linux: `.deb`, `.rpm` qua `tests/runtime/check-rpm-install.sh`, AppImage qua `tests/runtime/check-appimage.sh`). Mở Writer, Sheets, Slides, Draw, PDF.
- Tạo, lưu, mở lại `.docx`/`.xlsx`/`.pptx` và `.odt`/`.ods`/`.odp`; xuất PDF.
- About hiện 1.0.3; giao diện tiếng Việt; A4, Times New Roman, đơn vị đo cm.
- Lớp áo: ribbon, thanh bên, thanh trạng thái, thẻ tài liệu, trang Tệp tin, menu chuột phải, ở sáng/tối và 100/125 %. Tab đã sửa hiện "Không tên 1 ●" đủ tên. Bật tương phản cao thì lớp áo nhường màu hệ thống.
- Ribbon 125 %: Sheets và Draw, thẻ ngữ cảnh ảnh/hình/bảng: ô Kiểu tô, ô Graf, ô phông đủ 4 cạnh khung.
- Kiểm tra cập nhật chạy được, nhưng chỉ dùng server thử. **Không** để máy thử gọi feed thật.

### 3b. Writer
- **Alt+\\ (Windows, Linux)**: mở tệp mẫu `/data/hst-agents/batch-02-win/kit/samples/tex-latex-sample.docx`, nhấn Alt+\\: LaTeX thành công thức, thông báo hiện trên **thanh trạng thái** rồi tự ẩn, không có hộp thoại. Ctrl+Z một lần trả lại toàn bộ. Chọn một công thức, nhấn Alt+\\: công thức về LaTeX. macOS: dùng nút "Chuyển TeX ⇄ công thức" ở Chèn ▸ Công thức.
- **Ctrl+Alt+Q** (macOS: Cmd+Option+Q) trong Writer, Sheets, Slides, Draw: có công thức rỗng, trình soạn mở, không gõ ra "q". Rê chuột lên nút Chèn ▸ "Công thức mới": tooltip có "(Ctrl+Alt+Q)", trên macOS là ⌥⌘Q.
- **Bàn phím Vietnamese (Windows, bố cục 0000042A)**: bật bố cục trong phiên thử. Ctrl+Alt+Q ra công thức; Ctrl+Alt+M ra ghi chú; Ctrl+Alt+1 vẫn gõ "1". Đối chứng bố cục Đức: AltGr+Q vẫn ra "@". Trả lại bố cục US khi xong.
- **OMML**: lưu `.docx` có sin/cos/lim, `\xrightarrow`, hệ `cases`, `aligned`; mở bằng Word 2021 trên HST4 (COM, chỉ đọc): tên hàm đứng, mũi tên đúng dòng, cột căn đúng.
- **Bỏ viền**: mở `s002.docx` và `s035.doc` (100 % và 125 %): không có hộp xám quanh công thức và ảnh; khung văn bản vẫn có ranh giới; viền thật đặt cho ảnh vẫn còn; PDF xuất ra không đổi.
- **Ctrl+E ảnh và hình**: chọn ảnh trên dòng rồi Ctrl+E: đoạn căn giữa, ảnh vẫn được chọn. Chọn ảnh nổi rồi Ctrl+E: ảnh vào giữa vùng chữ. Chọn hình vẽ hoặc nhóm hình rồi Ctrl+E. Mỗi lần Ctrl+Z một bước.
- **Lề trái**: bấm một lần chọn dòng; bấm đúp chọn đoạn; bấm ba lần (và Ctrl+bấm) chọn cả văn bản; con trỏ chuột thành mũi tên chỉ sang phải.
- **Backspace bảng**: chọn cả bảng rồi Backspace: bảng mất, con trỏ ở đoạn sau, Ctrl+Z trả lại. Delete chỉ xoá nội dung. Chọn một phần bảng rồi Backspace: không xoá bảng.
- **Xóa định dạng**: menu chuột phải và ribbon Trang đầu, ở kiểu biểu tượng Cổ điển (mặc định), sáng và tối, 100 % và 150 %: cục tẩy trắng, không còn đỏ.
- **[ĐỢT 6] Ảnh**: chèn ảnh, xoay 90°, lật dọc, chỉnh sáng/tương phản, độ trong suốt, kiểu ảnh có bóng. Lưu `.docx` và `.doc`, đóng, mở lại: các chỉnh sửa còn, kích thước không đổi. Lặp lại với ảnh liên kết: vẫn là liên kết.
- **[ĐỢT 6] Dán web**: trên Windows, Chrome, Facebook chế độ tối, chép một bình luận, Ctrl+V vào Writer: chữ đọc được trên nền trắng, không còn dải nền tối, liên kết còn. Lặp lại với chế độ sáng: không đổi so với 1.0.2. Mở một tệp `.html`: không đổi.
- **[ĐỢT 7] Tự động lưu**: lưu tài liệu mới thành `.docx`, nút "Tự động lưu" ở đầu hàng thẻ chuyển sang Bật. Sửa, ngừng gõ hơn 10 giây, chờ hết chu kỳ 3 phút: tệp trên đĩa đổi, Ctrl+Z vẫn được. Gạt Tắt rồi đóng và mở lại: lại Bật. Tệp `.doc`, `.txt`, `.csv`, `.rtf`: nút mờ, SHA-256 của tệp không đổi sau 2 chu kỳ. Tài liệu chưa lưu và tệp chỉ đọc: nút mờ. Rút USB khi đang mở tệp trên USB: nút "Tạm dừng", không có hộp thoại. Phiên bản trước không quá 1 bản mỗi 30 phút. Làm đủ trên Windows, Linux và macOS.

### 3c. Sheets
- Ctrl+E Tự điền nhanh; `=SEQUENCE(5)` tự tràn; chặn một ô thì ra `#SPILL!`; lưu `.xlsx` mở bằng Excel 2021, lưu `.ods` rồi mở lại vẫn co giãn.
- VBA: `.xlsm` làm bằng Excel, bấm "Bật macro", đủ 7 cách gọi; `.ods` có VBA (lưu từ `.xlsm`) chạy đủ. Ghi nhận, không chặn phát hành: hộp cảnh báo chọn sẵn "Tắt macro"; `.xls` mất macro gán nút và hình.
- `=VND(1500000)` ra chữ.

### 3d. macOS riêng
- Từ thẻ Sheets, chọn HST ▸ Văn bản hành chính, rồi mở thêm một thẻ ("+", hoặc mở tệp từ Finder): trình hướng dẫn vẫn trên màn hình, ứng dụng không đơ. Probe: `macos-tab-probe.yml --ref probe/macos-modal-hang -f run_id=<run> -f overlay=false`, kỳ vọng `wizard-on-screen-after-new-tab=true`.
- dmg đã ký Developer ID và notarize (`spctl -a -vv`, `xcrun stapler validate`); 5 launcher có mặt trong /Applications ở lần mở đầu.
- Nâng cấp từ 1.0.2 đã ký (`macos-update-e2e-probe.yml`): đóng hộp thoại, cài, mở lại office và tài liệu.

Ai: Test chạy; S0 gom kết quả; **CDA duyệt ảnh** (ribbon, lớp áo, biểu tượng, nút Tự động lưu) trước bước 5.

## 4. Gộp vào main và tag

| # | Việc | Ai |
|---|---|---|
| 4.1 | Gộp `rc/1.0.3` vào `main` (`--no-ff`, không force-push). `release.yml` chỉ phát hành **một commit trên main**. | **CDA duyệt**, S0 làm |
| 4.2 | Gói phát hành phải là gói của đúng commit đã kiểm. Nếu merge commit trên main khác rc về cây thì build lại và smoke rút gọn. | S0 |
| 4.3 | Tag `v1.0.3` trên commit đó. Source công bố là tag cùng tarball upstream và `patches/` (mục A). | **CDA duyệt** |

## 5. Phát hành nháp trên GitHub, kiểm checksum

1. Chạy `release.yml` với `tag=v1.0.3`, `platforms="windows linux macos"` (phát hành tách: `"windows linux"`), `commit=<SHA>`, `windows_run_id`, `linux_run_id`, `macos_run_id` đúng các run đã kiểm, **`prerelease=false`** (mặc định là true), **`draft=true`**, `append=false`. Ai: **CDA** (tạo release bằng tài khoản chủ dự án).
2. Tải và kiểm checksum (S0):
   ```bash
   gh release download v1.0.3 -D /data/hst-release/1.0.3
   cd /data/hst-release/1.0.3 && sha256sum -c SHA256SUMS
   ```
   Đối chiếu từng mã với SHA256SUMS của artifact build đã kiểm.
3. Chữ ký: Windows chưa ký số (ghi trong ghi chú). macOS ký Developer ID và notarize trên CI (kiểm ở 3d). Không ghi "signed/verified" cho gì chưa có bằng chứng (đầu RELEASE_CHECKLIST).

## 6. Dọn số liệu và bộ đếm (TRƯỚC khi công bố link)

| # | Việc | Ai |
|---|---|---|
| 6.1 | Tắt mọi harness đang chạy ngoài `no-hst-telemetry.sh` (coat-p04/p05/p11, print-speed và các harness khác) để không gửi thêm lượt hiển thị 1.0.3. | S0 |
| 6.2 | **Kiểm bộ lọc IP nội bộ trên .239.** Chỉ ghi bước, không làm từ máy này (máy này không có đường SSH tới .239). Remote-f2 xác nhận: (a) `/etc/hst/internal-ips.conf` có trên .239 (root 600), cùng dòng `HST_INTERNAL_IPS=` với .158; (b) `/usr/local/lib/hst/hst_internal_ips.py` có mặt, và `hst-office-downloads.py` gọi `is_internal(ip, INTERNAL)` trong vòng đọc log, cho mọi loại lượt (tải, update check, active30d, cửa sổ ip/install/noid, cập nhật thành công), cùng `visits.json`/`thong-ke.json` nếu là script riêng; (c) chạy thử không ghi: số hôm nay giảm đúng phần của IP nội bộ, ngày khác giữ nguyên; tải một tệp từ máy dev thì nhận 200 nhưng `downloads.json` không tăng. Bộ vá và các bước: `reports/internal-traffic-filter-239/`, mục 2b của `reports/internal-traffic-filter.md`. **Chưa có đủ (a), (b), (c) thì không làm 6.3.** | Web làm, **CDA duyệt** |
| 6.3 | Trên .239, đặt `HOLD_VERSIONS = None` trong `/usr/local/lib/hst/hst-office-downloads.py` (đang là `^1\.0\.3`; bản sao lưu `/root/backup-hst-office-stats-20261120-164907/`). Làm sau 6.2, ngay trước khi công bố link (bước 7). | Web làm, **CDA duyệt** |
| 6.4 | **Purge lượt hiển thị banner 1.0.3** trên system.hasontech.vn (.158), sau 6.1, ngay trước khi công bố. Sao lưu trước: tạo `/root/backup-hst-system/telemetry-103-release-<yymmdd-hhmm>/` (mode 700), chạy `pg_dump --data-only --column-inserts -t banner_impression_daily`, rồi `\copy` các dòng `release like '1.0.3%'` ra CSV. Chạy psql bằng biến môi trường của container (`docker compose exec db psql`), không in mật khẩu. Sau đó: `BEGIN; DELETE FROM banner_impression_daily WHERE release LIKE '1.0.3%'; SELECT count(*) … -- phải 0; SELECT release, count(*), sum(impressions) … GROUP BY 1; -- 1.0.1 và 1.0.2 không đổi; COMMIT;`. Không đụng bảng click hay các bảng sao từ .239. SQL đầy đủ ở mục 4 của `reports/telemetry-test-leak-2.md`. | S0 làm, **CDA duyệt** |
| 6.5 | Sau 15 phút (một lượt kéo `downloads.json`): bảng sao trên .158 không có dòng 1.0.3 của máy nội bộ. | S0 |

## 7. Đưa lên office.hasontech.vn

1. Gửi phiên website cho từng nền tảng: tag, tên tệp, kích thước, SHA256. Website tải vào `tai/1.0.3/`, chạy `sha256sum -c`, chuyển `/tai/windows`, `/tai/linux`, `/tai/linux-rpm`, `/tai/linux-appimage`, `/tai/macos-arm`, `/tai/macos-intel`, cập nhật `tai/SHA256SUMS` và `/tai/sha256`. Kiểm từng link bằng **HEAD** (không GET). Ai: S0 gửi, Web làm.
2. Trang tải về, `/diem-moi/#v1.0.3` (từ `docs/releases/v1.0.3.md`), dòng hỗ trợ, nhãn phiên bản. Đồng bộ hướng dẫn: `website/office.hasontech.vn/scripts/sync-help.py --ref v1.0.3`. Mọi link chỉ trỏ tới `https://office.hasontech.vn/tai/...`, không bao giờ tới github.com. Ai: Web làm, **CDA duyệt nội dung `/diem-moi/`**.
3. Trang trợ giúp: hiện **chưa có trang Tự động lưu** trong rc (0 lần xuất hiện "Tự động lưu" trong `help/`). Nhánh autosave (`/home/wt/autosave-toggle`) đã sửa `help/khoi-phuc-tai-lieu.html` (7 chỗ). Nếu đợt 7 vào thì kiểm trang đó có trong tag trước khi chạy sync-help. `docs/PREVIOUS_VERSIONS.md` của rc vẫn ghi "tự lưu đè" theo hành vi cũ, phải sửa cùng nhánh đó. Ai: S0.

## 8. Feed cập nhật (khi đủ cả ba hệ điều hành)

```bash
python3 scripts/release/generate-update-manifest.py --tag v1.0.3 \
    --sums /data/hst-release/1.0.3/SHA256SUMS --assets-dir /data/hst-release/1.0.3 \
    --notes https://office.hasontech.vn/diem-moi/#v1.0.3 --site-dir <bản sao thư mục update/ của site>
python3 scripts/release/sign-update-manifest.py <dir>/latest-3.json
python3 scripts/release/sign-update-manifest.py <dir>/latest-2.json
python3 scripts/release/sign-update-manifest.py <dir>/latest.json
python3 scripts/release/sign-update-manifest.py --verify <dir>/latest-3.json   # tương tự cho 2 tệp kia
```
- Khóa ký nằm trên máy ký (đường dẫn mặc định trong `sign-update-manifest.py`, mode 600), không bao giờ vào repo hay báo cáo. Ai: **CDA hoặc S0 trên máy có khóa**, CDA duyệt.
- `latest-2.json` không có bộ cài Windows (theo thiết kế). Lưu bản nháp vào `docs/releases/v1.0.3-update-draft/` như 1.0.2.
- Đăng manifest **sau** khi tệp cài đã công bố (mục C). Web đăng một lần. Kiểm lại: 4 link `/tai/*` trả đúng tệp, manifest báo `1.0.3`.

## 9. Nhánh phát hành tách (macOS chưa xong lúc 23:00)

Quyết định của chủ dự án lúc 16:30: Windows và Linux phát hành trước, macOS theo sau. macOS ở lại 1.0.2 và **không có thông báo cập nhật**.

**Giới hạn kỹ thuật đã kiểm trong mã:**
- Manifest chỉ có một `version` cho mỗi kênh, dùng chung cho mọi hệ điều hành. `select_update` (`update_logic.py`) không xét nền tảng.
- `generate-update-manifest.py` luôn ghi `downloads` cho cả 6 nền tảng.
- Mọi máy dùng chung một URL feed (`/update/latest-3.json`).

Vì vậy, nếu đăng manifest `stable = 1.0.3` thì máy macOS 1.0.2 **vẫn nhận thông báo**, và bấm "Tải về" sẽ ra dmg 1.0.2. Bỏ `installers.macos-*` chỉ ngăn tự cài, không ngăn thông báo.

**Cách làm (đề xuất, không cần đổi mã hay máy chủ):**
- **Feed cập nhật**: tối nay **không đăng manifest mới**, giữ nguyên `latest*.json` và `.sig` của 1.0.2. Hệ quả là Windows và Linux 1.0.2 cũng chưa nhận thông báo; người dùng tự tải 1.0.3 từ trang tải về. Manifest 1.0.3 đăng một lần khi đủ macOS (mục 8), đúng quy định "khi đủ cả ba hệ điều hành" của RELEASE_CHECKLIST.
- Phương án khác, chỉ làm khi **CDA duyệt**: phiên website cấu hình nginx trên .239 trả các tệp manifest 1.0.2 đã ký cũ (không ký lại) cho User-Agent chứa `(macOS)`, và trả manifest 1.0.3 cho các máy khác. User-Agent của 1.0.2 là `HSTOffice/<bản> (<OS>)` (`update_logic.user_agent`). Chưa kiểm User-Agent của 1.0.0/1.0.1 và của luồng fallback `latest-2.json`, nên phải thử bằng curl giả User-Agent trước khi dùng. Rủi ro: cấu hình sai sẽ làm máy macOS cài nhầm bộ cài không có, hoặc làm máy Windows mất thông báo.
- **GitHub**: chạy `release.yml` với `platforms="windows linux"`, `draft=true`, `prerelease=false`.
- **Trang tải về**: chuyển `/tai/windows` và `/tai/linux*` sang 1.0.3. Giữ `/tai/macos-arm` và `/tai/macos-intel` ở **1.0.2** (`tai/1.0.2/`), nút macOS ghi "1.0.2, bản 1.0.3 cho macOS sẽ có sau". `tai/SHA256SUMS` và `/tai/sha256` phải khớp đúng các tệp mà link đang trả: dòng 1.0.3 cho Windows và Linux, dòng 1.0.2 cho macOS. Phiên website chốt định dạng.
- **Ghi chú phát hành**: dùng khối `[NẾU PHÁT HÀNH TÁCH]` trong `v1.0.3.md`. Xoá hai dòng dmg khỏi bảng và thêm câu "bản macOS sẽ có sau; người dùng macOS tiếp tục dùng 1.0.2". Bỏ `[CHỜ SMOKE]` của macOS. `/diem-moi/` ghi giống vậy.
- **HOLD_VERSIONS và purge**: làm như mục 6, không phụ thuộc macOS.

**Thêm macOS sau đó:**
1. Có dmg arm64 và x86_64 build từ **đúng commit của tag `v1.0.3`**, qua 3a và 3d. Nếu cần sửa riêng cho macOS: `release.yml` cho phép `macos_commit` là commit sau, nhưng chỉ được khác ở phần đóng gói, CI hoặc tài liệu macOS. Sửa mã sản phẩm thì phải ra phiên bản mới (CDA quyết).
2. Chạy `release.yml` với `tag=v1.0.3`, `platforms="macos"`, `macos_run_id=<run>`, **`append=true`**. Kiểm `gh release download` và `sha256sum -c`. Ai: **CDA**.
3. Website tải dmg vào `tai/1.0.3/`, cập nhật `tai/1.0.3/SHA256SUMS`, `tai/SHA256SUMS` và `/tai/sha256`, chuyển `/tai/macos-arm` và `/tai/macos-intel`, rồi kiểm bằng HEAD.
4. Ghi chú phát hành và `/diem-moi/`: khôi phục hai dòng dmg, bỏ câu "macOS sẽ có sau".
5. Lúc này mới làm mục 8: sinh, ký và đăng manifest `stable = 1.0.3` cho mọi nền tảng. Nếu đã dùng phương án nginx theo User-Agent thì gỡ quy tắc đó cùng lúc.
6. Smoke sau khi đăng: một máy macOS 1.0.2 nhận thông báo 1.0.3 và cập nhật xong; Windows và Linux 1.0.2 cũng nhận thông báo.

## 10. Dọn dẹp sau phát hành (sau khi link và manifest đã kiểm)

| # | Việc | Lệnh | Ai |
|---|---|---|---|
| 10.1 | Xoá các nhánh `build/*` đã dùng xong. Hiện có 61 nhánh trên origin: `build/batch-01…06(-red)`, `build/macos-01`, `build/rc-1.0.3-*`, `build/hst-ui-coat-*`, `build/writer-table-backspace-{red,green}`, `build/templates-dialog-red`, `build/ctrl-alt-q-equation-red`, `build/win-altgr-same-char-red`, `build/coat-list-hover-cost*`… Trước tiên gỡ worktree đang giữ chúng (`/home/wt/batch-06`, kiểm `git worktree list`), và kiểm không còn job hàng đợi nào trỏ vào. | `git ls-remote origin 'refs/heads/build/*'` rồi `git push origin --delete build/<tên>` cho từng nhánh (không dùng `--force`) | S0, **CDA duyệt** danh sách |
| 10.2 | Gỡ worktree `/home/wt-103-vi-inserttable` (nhánh đã gộp ở batch-01). Kiểm không còn tiến trình nào chạy trong đó. | `lsof +D /home/wt-103-vi-inserttable` (hoặc `ps`), `git -C /home/office worktree remove /home/wt-103-vi-inserttable` (không `--force`; còn thay đổi thì báo lại) | S0 |
| 10.3 | Bỏ giữ gói cũ trong hàng đợi build: rc d154ae2a (`q261121-100559-d0e5`, `q261121-100601-2a96`), batch-05 (`q261121-115935-005d`, `q261121-115946-66a9`), batch-01 MSI (`q261121-064500-6e28`), các gói lớp áo `q261121-123900-32e5`/`q261121-123903-e0ce`, và gói của các đợt 6/7. **Giữ** gói của đúng bản đã phát hành tới khi website đã kiểm. | `bash /home/wt-build-infra/scripts/build-queue.sh unpin <id>` | S0 |
| 10.4 | Dọn còn treo trên HST5: `D:\hst-test\batch02` (batch-02-windows-checks) và tác vụ theo lịch `hst-test-ui-*` có thể còn sót. Chỉ xoá khi khóa console trống, không có tiến trình. | qua `remote.py hst5 ps` | Test, **CDA duyệt** việc gỡ tác vụ theo lịch |
| 10.5 | Cập nhật `README.md` (dòng 9 vẫn ghi "Bản chính thức: HST Office 1.0.1") và `plan.md` pha 5. | | S0 |

---

## Thiếu hoặc lệch phát hiện khi kiểm chỉ đọc (17:00)

- **Số phiên bản**: đúng (VERSION và release.json đều 1.0.3; BUILD_MATRIX có 1.0.3 → 26.8.3.1). Kiểm trên worktree `/home/wt/rc-merge`, không chạy được `git show origin/rc/1.0.3:` vì phiên này không có shell. Phải kiểm lại trên commit phát hành (mục 1).
- **Mô tả gói**: tên tệp và tên gói lấy từ `VERSION` (README, BUILD_MATRIX). Trong `scripts/`, `branding/`, `data/` và workflows không có chỗ nào ghi cứng `1.0.2` cho gói. Chưa đọc metadata Description của deb/rpm/MSI trong gói thật: cần xem trên gói cuối (`dpkg-deb -I`, `rpm -qip`, bảng Property của MSI).
- **Trang trợ giúp Tự động lưu**: chưa có trong rc. Nhánh autosave có sửa `khoi-phuc-tai-lieu.html` (xem 7.3). `docs/PREVIOUS_VERSIONS.md` cần sửa theo hành vi mới.
- **README dòng 9** còn ghi 1.0.1 là bản chính thức (lỗi có sẵn từ 1.0.2).
- **`/home/wt/rc-merge`** có hai merge chưa push (image-edits a45600f6, web-paste c4ce9eae) trên 4efb9498.
