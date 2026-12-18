# Chuẩn bị phát hành HST Office 1.0.2

Người viết: fullstack-developer. Ngày 15/11/2026, giờ Asia/Saigon. Nhánh `release/1.0.2-prep` (tách từ `origin/rc/1.0.2-batch5` 0fbbc299), worktree `/home/wt-release-102`. Nhánh đã được push. Tôi không build, không tag, không push main và không deploy gì.

## Kết quả

Nhánh có bốn commit, merge sạch với `origin/feat/ribbon-g10-menus` (`git merge-tree`; hai bên không có tệp nào chung):

| Commit | Nội dung |
|---|---|
| 88c4bb6f | Đổi phiên bản sang 1.0.2 |
| 27720ccc | Banner tích hợp thuộc cùng thế hệ với feed trực tuyến, kèm test |
| e4001f06 | Bản nháp feed cập nhật 1.0.2 và script điền hash |
| e3b672cb | Ghi chú phát hành và checklist dựng bản |

## 1. Phiên bản (mục 2)

Phiên bản chỉ có hai nguồn. Mọi chỗ còn lại suy ra khi build.

- Đã sửa tay:
  - `VERSION`: 1.0.1 thành 1.0.2.
  - `data/hst/release.json`: `"release": "1.0.2"`.
  - `README.md` dòng 35 (mục build): "hiện `1.0.2`", tên tệp `HSTOffice_1.0.2_*`, ví dụ bản sau là `1.0.3`.
- Giá trị suy ra, đã kiểm bằng script:
  - `write-hst-version.py --env`: `HST_VERSION=1.0.2`, `HST_RELEASE=1.0.2`, `HST_VERSION_BUILD=10000`.
  - Phiên bản tệp và MSI của Windows là `1.0.2.10000` (`trial-build.sh` đặt `PACKAGEVERSION`).
  - deb là `1:1.0.2-1` (`make-single-deb.deb_version`). rpm là `1.0.2-1` (`rpm_spec.rpm_version`).
  - Tên AppImage lấy từ tên deb: `HSTOffice_1.0.2_Linux_x86-64.AppImage`.
  - macOS: `CFBundleShortVersionString` 1.0.2, `CFBundleVersion` 10000.
  - About và `soffice --version` hiện 1.0.2 (macro `HST_RELEASE`). Extension nhận `data/release.json` 1.0.2.
- Không đổi:
  - Lõi LibreOffice vẫn là 26.8.1.1.
  - Tên gói và thư mục cài vẫn là `hst-office1.0` / `/opt/hst-office1.0`, vì chúng chỉ phụ thuộc MAJOR.MINOR.
- Để tới lúc phát hành (đã ghi trong checklist):
  - `README.md` dòng 9 ("Bản chính thức: HST Office 1.0.1") chỉ đổi khi đã phát hành thật.
  - Các chỗ nhắc 1.0.1 trong tests, patches, workflow `windows-smoke.yml` (kịch bản `upgrade-from-1.0.1`) và `probe-upgrade-no-gac.ps1` đều nói về bản cũ, nên phải giữ nguyên.

## 2. Banner mặc định (mục 3)

Feed trực tuyến `https://system.hasontech.vn/hst-office/banners.json` có `generatedAt` 2026-11-14T09:13:27Z. Chữ ký `.sig` kiểm hợp lệ bằng khóa sản xuất trong `banner_verify.PUBLIC_KEY`.

- Trước khi sửa:
  - Cả 42 ảnh (7 banner, mỗi banner có 2 khổ × 3 tỉ lệ) tải về đều trùng sha256 và kích thước với PNG tích hợp và với manifest tích hợp.
  - name, tagline, url, order và rotateSeconds giống hệt nhau.
  - Chỉ khác `generatedAt`: bản tích hợp ghi 04:37:58Z.
  - URL ảnh trực tuyến có dạng `<id>-<sha12>@<s>x.png`, còn bản tích hợp dùng đường dẫn tương đối. Đây là khác biệt theo thiết kế.
- Đã sửa: đặt `GENERATED_AT` = 2026-11-14T09:13:27Z trong `scripts/brand/render-banners.py`, `data/hst/banners.json` và `assets/banners/banners-online.example.json`. Client không dùng `generatedAt` của bản tích hợp để so thế hệ (`banner_store` chỉ so giữa các bản cache), nên thay đổi này không đổi hành vi.
- Test mới `tests/unit/test_banner_bundled_matches_live.py` dùng bản chụp feed đã ký `tests/fixtures/banners/banners-live-2026-11-14T091327Z.json(.sig)`. Test kiểm:
  - chữ ký của bản chụp;
  - thế hệ và danh sách id;
  - nội dung từng banner;
  - đủ 42 ảnh, mỗi ảnh khớp sha256 và kích thước, khớp cả tệp PNG trên đĩa.
- Đặt `HST_LIVE_BANNERS=1` thì test so thêm với feed đang chạy. Đã chạy và đạt.
- Với `generatedAt` cũ, test thế hệ trượt (04:37:58Z ≠ 09:13:27Z).
- `docs/BANNERS.md` có thêm 4 dòng về cách đặt tên ảnh trực tuyến và về test này.

## 3. Ghi chú phát hành (mục 4)

Tệp `docs/releases/v1.0.2.md`, viết bằng tiếng Việt, không nêu tên sản phẩm Microsoft (đã quét; SmartScreen và Smart App Control cũng đã bỏ).

- Đoạn đầu nói riêng về lỗi của 1.0.1, theo `debugger-261115-0305-docx-ole-export-abort.md`, bản sửa 2905a713, đã merge 750ad3d1:
  - lưu `.odt` làm mất nội dung bảng tính hoặc trình chiếu nhúng;
  - lưu `.docx` có đối tượng nhúng làm ứng dụng tự đóng.
- Các mục chính:
  - dải lệnh, thanh truy cập nhanh và mẹo phím;
  - trang In;
  - 19 hàm mới, trong đó có LAMBDA;
  - mở tệp lớn nhanh hơn, có số đo;
  - khôi phục khi tắt máy hoặc mất điện, Tài liệu chưa lưu, Phiên bản trước;
  - gói rpm và AppImage, lỗi 1304 của bộ cài Windows;
  - quyền riêng tư;
  - các lỗi khác đã sửa.
- Giới hạn đã biết: mảng động tự tràn để tới 1.0.3. Trong 1.0.2 các hàm MAP, BYROW và tương tự phải nhập bằng Ctrl+Shift+Enter.
- Theo ghi chú nội bộ của `plans/261112-1815-release-1-0-2/plan.md`, tôi không nêu CLI-UNO / cli_*.dll.

## 4. Feed cập nhật (mục 5)

- Bản nháp `docs/releases/v1.0.2-update-draft/latest-3.json`, `latest-2.json`, `latest.json`:
  - Do `generate-update-manifest.py` sinh trên nền feed 1.0.1 đang chạy. Bản trong repo, bản trên main và bản live giống hệt nhau.
  - Kênh stable là 1.0.2, ngày 2026-11-15, notes `/diem-moi/#v1.0.2`.
  - `latest-3.json` có đủ 6 nền tảng, kể cả linux-rpm và linux-appimage. Kênh beta giữ mục beta 5.
  - Ở mỗi installer, `sha256` = `CHUA-DUNG` và `size` = 0. Client từ chối các giá trị này, nên lỡ ký và đăng bản nháp cũng không gây hại (có test).
- Script `scripts/release/fill-update-manifest-hashes.py --draft … --assets-dir … --out …`:
  - Đòi đủ tệp cài cho mọi nền tảng trong bản nháp.
  - Ghi `SHA256SUMS`. Nếu thư mục build đã có SHA256SUMS thì đối chiếu với nó.
  - Chạy generator trên bản sao feed đang đăng.
  - Từ chối kết quả nếu nó khác bản nháp ở bất cứ chỗ nào ngoài sha256 và size.
  - Không sửa gì trong `website/`.
- Test `tests/unit/test_fill_update_manifest_hashes.py` có 8 ca, đều đạt. Chạy thử CLI với tệp giả cũng đạt.

## 5. Website: những chỗ phải đổi khi phát hành (mục 6, chỉ soạn)

Tôi đối chiếu với `origin/main` 56ab673d, bản mà trang live đang chạy (đã tải trang live kiểm lại). Website do remote-5f deploy. Bản website trong batch5 cũ hơn main, nên phải sửa trên nhánh website của remote-5f.

- Chỗ ghi "1.0.2 sắp phát hành": đổi thành "từ bản 1.0.2 …" hoặc "Cập nhật lên 1.0.2".
  - `website/office.hasontech.vn/cai-dat/go-loi/index.html` dòng 168, 190, 216.
  - `website/office.hasontech.vn/scripts/install-guide/go-loi.html` dòng 37, 59, 85. Đây là nguồn sinh trang trên, nên sửa cả hai.
- Nhãn hướng dẫn PDF:
  - `website/office.hasontech.vn/huong-dan/lam-viec-voi-pdf/index.html` dòng 187: `<span class="menu">Sửa trong HST Draw</span>` đổi thành `Sửa tệp PDF`. Nên thêm "(chú giải: Sửa trong HST Draw)".
  - Nguồn trợ giúp trong extension (`extensions/hst-vietnamese-tools/help/lam-viec-voi-pdf.html` dòng 76) đã là "Sửa tệp PDF". Nếu đồng bộ bằng `sync-help.py --ref v1.0.2`, dòng này sẽ tự đúng.
  - Nhãn của sản phẩm lấy theo `patches/libreoffice/hst-pdf-edit-label.patch`.
- Phiên bản và tải về:
  - `config.js`: dòng 6 `version`, dòng 8 `tag`, dòng 16 `linuxArchive` đổi sang 1.0.2. Thêm mục linux-rpm và linux-appimage với `available: true`. Batch5 đã có sẵn chú thích này ở dòng 14.
  - `.htaccess`: dòng 17–22 đổi `tai/1.0.1/…` thành `tai/1.0.2/…`. Thêm hai rule `/tai/linux-rpm` và `/tai/linux-appimage`; batch5 có sẵn ở dòng 23–25.
  - `index.html`: dòng 122 `softwareVersion`, dòng 287–288 nhãn hero và link `/diem-moi/#v1.0.1`.
  - `huong-dan/index.html`: dòng 68 `version`, dòng 117 dòng phiên bản của hướng dẫn.
  - `diem-moi/index.html`: thêm thẻ `v1.0.2` mang `is-current`, bỏ `is-current` của 1.0.1 (dòng 134–159), nav dòng 134.
  - `tai/SHA256SUMS`.
  - `update/latest*.json(.sig)` đăng sau cùng, lấy từ mục 4.
  - Áp `plans/261112-1815-release-1-0-2/website-doctien-help.patch` (DOCTIEN mặc định chỉ đọc tới "đồng").
- `quyen-rieng-tu/index.html` dòng 122 ("Áp dụng cho HST Office 1.0.2 trở lên") giữ nguyên.

## 6. Kiểm tra (mục 7)

- `fresh-apply2.sh /home/wt-release-102 /data/hst-agents/release-1.0.2-prep/fresh` kết thúc với 0.
- `check-workflows.py`: 21 workflow đạt. `check-authored-lines.py`: 0 lỗi. `check-doc-links.py`: đạt.
- Unit test (toàn bộ `tests/unit` và `tests/brand`): xem dòng kết quả bên dưới.
- `tests/brand/test-hst-icon-snap.py` trượt (84 ≠ 78 họ biểu tượng 16 px). Lỗi này có sẵn ở batch5: nhánh của tôi không đụng tệp icon nào (`git diff` với batch5 trên icon-themes-src và tests/brand đều rỗng). Có lẽ test chưa cập nhật số lượng sau fix/icon-stroke-weight.
- Không build: các commit chỉ đổi phiên bản, dữ liệu, script và docs.

Kết quả unit test: chạy 311 tệp test, 310 tệp đạt, 1 tệp trượt (`test-hst-icon-snap.py`, lỗi có sẵn như đã nói ở trên). Các test mới và các test liên quan tới banner, phiên bản và cập nhật đều đạt.

## 7. Checklist dựng bản phát hành (mục 8)

Tệp trong nhánh: `plans/261115-1841-release-1-0-2-build/checklist.md`. Các bước:

0. Chốt commit R. Thứ tự: g10-menus vào batch5, rồi tới release prep. Sau đó chạy fresh-apply, ci-quality và `--require-banner-key`.
1. Build Linux trên VM103 và build Windows qua `build-queue.sh submit --integrator`, rồi `wait` và `pin`. Kiểm `check-msi-upgrade`, `check-msi-no-cli`, phiên bản deb/rpm và branding.
2. macOS: đưa R lên main, chạy `desktop-macos.yml mode=full` trên main, rồi ký, notarize và staple. Theo r1, main phải có dmg đã ký.
3. Smoke test trên HST5, HST3 và HST1 (giữ khóa console). Trên VM103 hoặc container: cài deb, chạy `check-rpm-install.sh` và `check-appimage.sh`.
4. Chủ sở hữu tự thử: macOS M2, ký PDF bằng token USB thật, rồi duyệt.
5. Chạy fill-update-manifest-hashes, ký và verify feed, gửi remote-5f, HEAD các link sau khi deploy, tag v1.0.2, đổi README dòng 9.

## Câu hỏi mở

1. Ghi chú phát hành có nhắc các nút ▾ của `feat/ribbon-g10-menus`. Nếu nhánh này không vào bản tối nay thì phải bỏ một dòng ở mục Dải lệnh.
2. Ngày trong bản nháp feed là 2026-11-15. Nếu phát hành sau nửa đêm thì cần sửa `date` trong ba tệp nháp trước khi chạy script điền hash.
3. Mã sửa lỗi 1304 không được nêu chi tiết, theo ghi chú nội bộ. Xin xác nhận được phép ghi "không còn lỗi 1304/1935/1937".
4. Báo cáo nhánh ghi rằng `feat/linux-rpm-appimage` (fbe50018) và `fix/hide-engine-version` (67b9cd53) còn một commit chưa vào batch5. Integrator cần xem có cần đưa vào trước khi chốt R không.
5. Ngoài macOS và token, các mục sau mới kiểm trên Linux, chưa kiểm trên Windows thật: hộp Lề trang, đối tượng nhúng (OLE), hạ cấp MSI.

---

# Phần 2 (tối 15/11): bản dựng ứng viên 1.0.2 và smoke test

Quyết định của chủ dự án (khoảng 23:30): lùi 1.0.2 sang khoảng 19–20/11 để làm ribbon theo đúng mockup. Các artifact dưới đây sẽ không phát hành. Tôi không điền hash vào feed.

## Bản dựng tại rc/1.0.2-batch5 3f3a7555

| Nền tảng | Job | Tệp | sha256 (đầu) |
|---|---|---|---|
| Linux (VM103) | q261115-214048-09db (đã ghim) | deb 218778280 B, rpm 219501009 B, AppImage 270465528 B | 9b247b47, 3a393e86, b913ebc3 |
| Windows (hst4) | q261115-214050-71b7 (đã ghim) | msi 250818560 B | 0b701953 |
| macOS | run 43727023784 trên main 6e9b4cbb | xem mục macOS | |

Kiểm tĩnh: deb là `1:1.0.2-1`; MSI ProductVersion là `1.0.2.10000`; `check-msi-no-cli` và `check-msi-upgrade` đều 0 lỗi.

## Lỗi tìm được

1. Tài nguyên phiên bản Windows vẫn là 1.0.1. Đây là lỗi build và phải sửa trước khi dựng lại.
   - Tôi tách MSI bằng msiextract. Cả 167 exe/dll của HST, gồm soffice.exe và mergedlo.dll, có FileVersion 1.0.1.10000 và ProductVersion "1.0.1". Tester trên HST1, HST3 và HST5 cũng thấy đúng như vậy sau khi cài.
   - Mã đã biên dịch thì đúng: mergedlo.dll chứa "1.0.2", "%PRODUCTNAME 1.0.2" và "HSTOffice/1.0.2$". Generator của tệp .odt/.docx lưu trên HST3 là `HSTOffice/1.0.2$Windows_X86_64`, và `soffice.com --version` in ra 1.0.2.
   - Nguyên nhân, theo suy luận từ mã: `include/default.rc` include `hst_version.h` (hst-copyright.patch), nhưng WinResTarget của gbuild không theo dõi các tệp mà .rc include. Slot Windows dựng tăng dần, nên các .res không được biên dịch lại khi `trial-build.sh` sinh lại header.
   - Cách sửa đề xuất: trong `scripts/windows/trial-build.sh`, khi nội dung `hst_version.h` thay đổi thì touch `include/default.rc` hoặc xoá `workdir/WinResTarget`. Hoặc dựng sạch bản Windows cho phát hành. Sau khi dựng, kiểm lại bằng msiextract và đọc VS_FIXEDFILEINFO.
   - Ảnh hưởng: thuộc tính tệp trong Explorer hiện 1.0.1. Nâng cấp và hạ cấp không bị ảnh hưởng (đã thử).
2. DisposedException khi mở Calc trong `check-windows-smoke.py` là lỗi harness, không phải lỗi sản phẩm.
   - Tái hiện trên HST5, HST1 (2 lần) và HST3 (2 lần).
   - office-lifecycle.txt của HST1: Calc báo OnNew lúc 54.35 s, rồi OnPrepareViewClosing lúc 61.27 s. Trong lúc tải, harness ghi nhận một cửa sổ mới " 1920x1009": đó chính là khung tài liệu Calc, tiêu đề rỗng.
   - `windows_smoke_ui.pump()` gửi WM_CLOSE tới mọi cửa sổ top-level mới. Điều này có từ be1a55ff ("the smoke run closes dialogs without keystrokes"); trước đó harness dùng phím Escape, không đóng được khung tài liệu.
   - Với Writer, hộp chào mừng là modal nên lệnh đóng khung tài liệu bị bỏ qua. Với Calc không có hộp modal nào, nên tài liệu bị đóng.
   - Cách sửa: pump chỉ đóng cửa sổ hộp thoại và bỏ qua khung tài liệu. Do lỗi này, bước F1 (bước 5 của smoke) chưa được kiểm trên Windows.
3. Tệp .docx có Calc nhúng treo khi mở lại qua UNO trên HST3. Chưa xác nhận, cần tái hiện.
   - Trên HST3, `loadComponentFromURL` tệp .docx do script tạo treo quá 60 s, cả với Hidden=True và Hidden=False. Tệp .odt, và tệp .docx không có đối tượng nhúng, đều mở bình thường.
   - Cùng loại tệp đó ĐẠT trên HST1 và VM103: đọc lại đúng giá trị ô và công thức.
   - Nghi vấn: tester trên HST3 tải tài liệu từ một luồng UNO từ xa, không phải luồng chính. OLE trên Windows cần luồng chính; repo có `uno_main_thread_load` vì lý do này (fad3f6fb). Chưa chứng minh.
   - Việc cần làm trên bản dựng lại: mở tệp bằng nhấp đúp trên HST3, chạy lại bằng `uno_main_thread_load`, và đối chứng với 1.0.1.
4. Lỗi của 1.0.1 đã được sửa (đã xác nhận).
   - Đối chứng 1.0.1 trên VM103: mở lại .odt thì đối tượng nhúng mất component; lưu .docx thì soffice abort (Signal 6).
   - Bản 1.0.2 giữ nguyên dữ liệu và không tự đóng: trên VM103 và HST1 với cả .odt lẫn .docx, trên HST3 với .odt.
5. Ghi nhận nhỏ:
   - `probe-upgrade-no-gac.ps1`: `-Include` không lọc khi đường dẫn không có wildcard, nên báo sai rằng còn 5617 tệp CLI-UNO. Các bước msiexec và kiểm GAC vẫn đúng.
   - Gói rpm chưa được ký (`Signature: none`).
   - `soffice.exe --version` không thoát, còn `soffice.com --version` thoát bình thường. Đây là hành vi đã biết của bản GUI.
   - Chuỗi "680(Build:1)" xuất hiện trong `--version`. Nên cân nhắc ẩn đi.
   - libmergedlo.so có chuỗi "LibreOffice 26.8.1.1 denylistedbackend" (danh sách chặn OpenCL). Chưa thấy chuỗi này hiện cho người dùng.

## Kết quả smoke test theo máy

| Mục | HST5 (nâng cấp) | HST3 (cài mới) | HST1 (nâng cấp) | VM103 (deb) |
|---|---|---|---|---|
| 1 Cài mới | — | ĐẠT | — | ĐẠT |
| 2 Nâng cấp / chặn hạ cấp | ĐẠT / ĐẠT (1603) | — / ĐẠT (1603) | ĐẠT / ĐẠT (1603), 5617 tệp không đổi | ĐẠT / apt từ chối khi thiếu --allow-downgrades |
| 3 Calc nhúng, .odt / .docx | chưa chạy | ĐẠT / TRƯỢT (treo, lỗi 3) | ĐẠT / ĐẠT | ĐẠT / ĐẠT |
| 4 Lề trang | chưa chạy | bỏ qua | chưa chạy | bỏ qua (chỉ kiểm tĩnh) |
| 5 Mẫu .dotx (AsTemplate) | chưa chạy | ĐẠT | chưa chạy | ĐẠT |
| 6 Menu ▾, KeyTips | chạy lại trên bản dựng lại | chạy lại (BlockedInput vì cửa sổ trước là CoreWindow của tài khoản) | chạy lại | tĩnh: có các Menu Hst* |
| 7 F1 | chạy lại | chạy lại | chạy lại | tĩnh: 94 trang (1.0.1 có 65) |
| 8 Banner | chưa chạy | Trang bắt đầu có đủ 7 | chưa chạy | dữ liệu đủ 7 id |
| 9 Phiên bản | FileVersion 1.0.1 (lỗi 1) | generator 1.0.2; FileVersion 1.0.1 | `--version` 1.0.2 | `--version` 1.0.2 |
| AppImage / rpm | | | | ĐẠT / ĐẠT (Fedora 42 trong docker, check-rpm-install.sh) |

Chi tiết: `tester-261115-2215-smoke-102-{hst5,hst3,hst1,linux}.md`.

Lỗ hổng trong phạm vi test:
- Chưa có bản Windows cho các kiểm lề trang, Trình quản lý mẫu và banner trên dải lệnh; các script hiện có chỉ chạy với gtk3.
- Hộp Giới thiệu và Impress nhúng chưa được kiểm trên giao diện.

## Trạng thái máy

- Đã nhả khóa console trên HST5, HST3 và HST1. Cả ba máy vẫn để HST Office 1.0.2 đã cài, theo brief.
- HST5 còn tiến trình soffice PID 13684 do smoke để lại. Lệnh dừng bị hệ thống quyền chặn. Coordinator sẽ hỏi chủ dự án; tôi không tự dừng.
- VM103: đã gỡ HST Office và 109 gói đã thêm; `dpkg -l` khớp trạng thái ban đầu. Còn /data/hst-test/smoke-102 (228 KB log).
- /data/hst-agents/release-1.0.2-prep giữ artifacts, old101 và rpm-check làm bằng chứng. Hai job đang ghim với lý do release-1.0.2.

## macOS (run 43727023784 trên main 6e9b4cbb)

- Lượt đầu:
  - arm64 build ĐẠT.
  - x86_64 bị "cancelled" sau 1 giờ 33 ở bước "Build within time budget". Không phải timeout (giới hạn job là 355 phút); có lẽ runner bị thu hồi.
  - Job sign bị bỏ qua vì có `needs: build`.
- Theo lệnh của coordinator, tôi chạy `gh run rerun --failed`. Sau đó chủ dự án quyết định tạm dừng, và coordinator đã huỷ run.
- Kết luận: chưa có lượt chạy thử ký hay notarize nào. Không có thông tin về chứng thư hay notary.
- Đề xuất: job sign nên ký riêng từng kiến trúc đã dựng xong, hoặc cho phép chạy lại riêng x86_64 trước khi phát hành. Hiện một runner Intel bị huỷ là cả bước ký bị bỏ qua.

## Ai sửa lỗi nào

| Lỗi | Đề xuất người sửa |
|---|---|
| 1. Tài nguyên phiên bản Windows chưa được biên dịch lại | Người phụ trách build Windows (build-infra, `scripts/windows/trial-build.sh`) hoặc integrator |
| 2. `pump()` đóng cả khung tài liệu (be1a55ff) | Nhánh `fix/harness-no-blind-keys` (báo cáo `fullstack-developer-261114-1230-harness-no-blind-keys.md`), người phụ trách `tests/runtime/check-windows-smoke.py` / `windows_smoke_ui.py` |
| 3. .docx có Calc nhúng treo trên HST3 | Nhánh `fix/docx-ole-export-abort` tái hiện bằng `uno_main_thread_load` và nhấp đúp, đối chứng 1.0.1 |
| Kiểm lề trang, mẫu và banner chưa có bản Windows | Người phụ trách `backstage-print`, `page-setup-dialog` và banner, nếu chủ dự án muốn kiểm trên Windows |
| `probe-upgrade-no-gac.ps1` dùng `-Include` không có wildcard | Nhánh `feat/windows-no-cli-uno` |
| Bước sign macOS phụ thuộc cả ma trận | Người phụ trách `desktop-macos.yml` |
| rpm chưa ký | `feat/linux-rpm-appimage` (còn commit fbe50018 chưa vào batch5) |

## Trạng thái cuối (sau lệnh tạm dừng)

- Không còn lệnh chờ nền nào.
- Không còn khóa console nào của nhóm tôi trên HST1, HST3 và HST5.
- Khóa hiện có trên HST5 là của "rm102-p8-tester" (từ 23:39). Các tiến trình python/soffice lúc 23:45 thuộc phiên đó; tôi không đụng vào.
- PID 13684 không còn trong danh sách.
- VM103: không còn hst-office hay xvfb, không còn tiến trình của tôi.
