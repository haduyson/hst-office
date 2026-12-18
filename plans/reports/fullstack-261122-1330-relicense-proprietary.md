# Báo cáo: chuyển mã HST từ AGPL-3.0 sang giấy phép độc quyền

- Ngày: 22/11/2026 (Asia/Saigon). Quyết định chủ dự án lúc 13:30.
- Nhánh: `chore/relicense-hst-proprietary` (từ `origin/main` 069e9191), đã push, **chưa merge** (S0 duyệt rồi gộp).
- Commit: `3cd440cb` (đổi header SPDX), `fb89ac3a` (Điều khoản sử dụng, nơi hiển thị giấy phép, test).
- Worktree `/home/wt/relicense-proprietary` đã xoá sau khi push.

## 1. Số tệp đã đổi theo loại

Có 1.719 tệp nhắc "AGPL-3.0", trong đó 1.691 tệp mang header `SPDX-License-Identifier: AGPL-3.0-only`. Cả 1.691 tệp đều do HST tự viết: không tệp nào chép hay dẫn xuất từ mã LibreOffice. Các tệp có nhắc MPL (generator trong `scripts/patches/`, `single_deb_texts.py`, test) chỉ *sinh ra* header MPL cho tệp LO hoặc kiểm tra header đó; bản thân chúng là mã HST.

| Loại | Số tệp | Thay đổi |
|---|---:|---|
| Kiểm thử (`tests/`) | 958 | SPDX → `LicenseRef-HST-Proprietary` + `Copyright (C) 2026 HASON TECH` |
| Script build/đóng gói/generator (`scripts/`) | 351 | như trên |
| Extension `hst-vietnamese-tools` (đóng gói vào sản phẩm) | 343 | như trên |
| Workflow CI (`.github/`) | 23 | như trên |
| Generator icon (`icon-themes-src/`) | 12 | như trên |
| Cấu hình: `config/hst-template-paths.xcu`, `build-config/macos-*.conf` (2), `docs/user-guide/facts.html` | 4 | như trên |
| **Tổng tệp HST đổi header** | **1.691** | 1.691 dòng bản quyền được thêm (chưa tệp nào có sẵn) |
| Tệp mới HST tự viết trong `patches/libreoffice/` | 324 | Đã mang `LicenseRef-HST-Proprietary` từ trước, không cần đổi |
| Tài liệu và tệp hiển thị giấy phép (mục 3) | 73 tệp ở commit thứ hai | Viết lại nội dung |

Bốn module extension (`error_report_payload.py`, `mathml_to_tex.py`, `update_install.py`, `update_logic.py`) bỏ dòng trống giữa hai nhóm import để không vượt giới hạn 199 dòng của `check-extensions.py`.

## 2. Tệp giữ MPL/GPL/LGPL hoặc giấy phép khác, kèm lý do

| Nhóm | Số lượng | Lý do |
|---|---:|---|
| Tệp LibreOffice gốc HST sửa (hunk `--- a/<tệp gốc>` trong 575 patch) | 1.411 tệp: sw 279, sc 277, cui 101, vcl 82, sfx2 58, sd 52, include 46, svx 41, oovbaapi 37, scp2 34, các module khác ít hơn | Ràng buộc 1: giữ giấy phép của tệp (MPL-2.0 hoặc kép MPL/LGPL theo header). Không đổi header. Test mới kiểm không patch nào xoá dòng giấy phép hay gắn `LicenseRef-HST-Proprietary` vào tệp gốc |
| Tệp mới trong patch có header MPL | 310 tệp (danh sách ở phụ lục A) | Ràng buộc 1: tệp mới HST tạo nhưng sao chép hay dẫn xuất từ mã LO giữ MPL. Các tệp này đã công bố theo MPL; không đổi |
| Tệp mới trong patch không có header (dữ liệu test `.b64/.fods/.fodt/.pdf/.rtf`, `.ui`, `.html`, `.md`, một `.cxx`, một `.hrc`, bản vá xmlsec) | 73 tệp (phụ lục B) | Không mang AGPL nên ngoài phạm vi; không thêm header để không đoán nguồn gốc |
| Từ điển chính tả `vi` | `LICENSES/upstream/libreoffice-dictionary-vi/` | Ràng buộc 2: GPLv2, giữ nghĩa vụ cung cấp nguồn |
| Văn bản giấy phép upstream | `LICENSES/upstream/*` (LibreOffice MPL/LGPL/GPL, ONLYOFFICE AGPL lịch sử) | Văn bản nguyên văn của bên thứ ba |
| `upstream/onlyoffice-lock.json`, `docs/ADR/0001…`, `docs/PLUGIN_CONTRACT.md`, `docs/HST_OFFICE_IMPLEMENTATION_BRIEF.md` §10 | 4 tệp | Hồ sơ lịch sử về engine ONLYOFFICE (AGPL của ONLYOFFICE, không phải mã HST) |
| Ghi chú phát hành `docs/releases/v1.0.0-beta.1…5`, `v1.0.1`, `v1.0.2`, `v1.0.3` | 8 tệp | Theo yêu cầu: không sửa ghi chú của bản đã phát hành ("mã HST theo AGPL-3.0" đúng với các bản đó) |
| `plans/` | — | Hồ sơ có ngày, không phải tài liệu hiện hành |
| Mẫu văn bản, artwork icon HST | `templates/`, `icon-themes-src/hst*/` | Giữ CC BY 4.0 (không thuộc quyết định); chỉ đổi phần script/generator |
| `docs/design/hst-office-intro-placement.html` | 1 | Bản thiết kế lịch sử, "ghi nhận nguồn mở" vẫn đúng với LibreOffice |

## 3. Nơi hiển thị hoặc đóng gói giấy phép đã cập nhật

| Nơi | Thay đổi |
|---|---|
| `LICENSE` | Điều khoản sử dụng phần mềm HST Office, tiếng Việt và tiếng Anh: bản quyền HASON TECH, miễn phí sử dụng (kể cả cơ quan, doanh nghiệp; sao chép bộ cài nguyên vẹn trong nội bộ), không dịch ngược/sửa/phân phối lại khi chưa được phép, không bảo hành, giới hạn trách nhiệm, chấm dứt, luật Việt Nam, bản tiếng Việt ưu tiên. Điều 5 nêu thành phần bên thứ ba theo giấy phép riêng (MPL-2.0, LGPL, GPL…) có danh sách trong `THIRD_PARTY_NOTICES.md` và thông báo nguồn MPL §3.2 qua lienhe@hasontech.vn. Điều 9 nói các bản 1.0.0–1.0.3 vẫn theo AGPL-3.0. Không có dấu "bản nháp" |
| `LICENSES/historical/AGPL-3.0.txt` + `README.md` | Văn bản AGPL cũ (git mv, nguyên văn), ghi chú VI/EN: áp dụng cho 1.0.0–1.0.3, quyền đã cấp không đổi |
| Trợ giúp ▸ Thông tin giấy phép (`hst-debrand.patch`: `appserv.cxx` hộp thoại, `license.xml` → `LICENSE.html`/`LICENSE` ở thư mục cài) | Mục "HST Office" song ngữ: phần mềm độc quyền của HASON TECH, dùng miễn phí theo Điều khoản (toàn văn VI+EN ngay sau, sinh từ `LICENSE`); có thành phần nguồn mở giữ giấy phép riêng; nguồn tương ứng **của thành phần MPL/LGPL/GPL**: lienhe@hasontech.vn (giữ nguyên địa chỉ, không áp dụng cho mã HST). Không URL |
| Tóm tắt dưới thông báo (`hst-ux-fixes.patch`) | "Các thành phần LibreOffice trong HST Office được cung cấp theo … MPL 2.0" (trước: "HST Office được cung cấp theo MPL") |
| Hộp thoại About (`hst-about.patch`) | "Phần mềm độc quyền của HASON TECH, có sử dụng phần mềm nguồn mở — xem Trợ giúp → Thông tin giấy phép."; mô tả "bộ ứng dụng văn phòng miễn phí" (trước: "nguồn mở") |
| `l10n/vi-overrides.jsonl` | 4 chuỗi About không dùng nữa không còn gọi HST Office là "phần mềm nguồn mở" |
| Extension `hst-vietnamese-tools` | `license/LICENSE.txt` chép từ `LICENSE` mới (tự động); `license/NOTICES.txt` (`scripts/extension_package_files.py`): "proprietary; HST Office Software Terms of Use". `description.xml` không có thẻ license nên không đổi |
| Gói icon (`scripts/brand/hst_icon_pack.py`, COPYING.txt trong `images_hst*.zip`) | Generator: "proprietary to HASON TECH, not under CC BY" |
| `.deb` (`scripts/linux/single_deb_texts.py`) | `copyright` DEP-5: `Files: *` = `MPL-2.0 and LicenseRef-HST-Proprietary`, extension HST = `LicenseRef-HST-Proprietary`, đoạn license riêng tóm tắt Điều khoản; `Source:` đổi từ URL GitHub sang office.hasontech.vn + yêu cầu nguồn MPL/LGPL/GPL qua email. AppStream `project_license` = `MPL-2.0 AND LicenseRef-proprietary` (định danh AppStream để trung tâm phần mềm hiện "độc quyền") |
| `.rpm` (`scripts/linux/rpm_spec.py`) | `License: MPL-2.0 AND LicenseRef-HST-Proprietary` |
| MSI, `.dmg` | Không có văn bản giấy phép trong bộ cài: MSI đặt `HIDELICENSEDIALOG 1` (không có trang EULA), `.dmg` không có SLA (`scripts/macos/dmg-settings.py`). Điều khoản nằm ở `LICENSE`/`LICENSE.html` trong thư mục cài và Trợ giúp ▸ Thông tin giấy phép. Có thêm trang EULA hay không: chờ chủ dự án (mục 5) |
| `NOTICE.md`, `README.md`, `THIRD_PARTY_NOTICES.md` | Phân chia giấy phép mới; bỏ URL GitHub khỏi mục nguồn; thông báo nguồn chỉ cho phần MPL/LGPL/GPL |
| `docs/LICENSE_AUDIT.md` | §2 dòng mã HST, mới §2.1 (quyết định, bảng phân loại, "**BẢN NHÁP – cần luật sư duyệt**", việc cần quyết), §3.1/§3.2 câu About mới |
| Docs khác | `ARCHITECTURE`, `BACKLOG`, `BLOCKERS` (LEG-06 viết lại cho 1.0.4), `BRAND`, `EXTENSION_CONTRACT`, `LINUX_PACKAGES`, `TEMPLATES`, `ADR/0002` (ghi chú cập nhật, giữ nguyên quyết định cũ), `data/citation/README.md`, `icon-themes-src/hst/{LICENSE,README}.md`, `docs/website/office-landing-page-brief.md`, `branding/credits.html` |
| Website office.hasontech.vn | Chân trang (`scripts/site_chrome.py` + 40 trang đã dựng): "HST Office là phần mềm độc quyền của HASON TECH, sử dụng miễn phí; các thành phần LibreOffice theo giấy phép MPL‑2.0." (trước: "Phát hành theo giấy phép MPL‑2.0"). Câu "dựa trên mã nguồn mở LibreOffice" ở FAQ, chân trang, trang nhà phát triển giữ nguyên vì đúng. Trang quyền riêng tư, điểm mới không nhắc AGPL |
| Test runtime | `tests/runtime/check-no-libreoffice-ui.py`, `tests/runtime/check-vi-intro.py` tìm văn bản mới (đọc cả tài liệu giấy phép thay vì 6.000 ký tự đầu, vì Điều khoản dài) |

## 4. Kết quả kiểm thử

| Kiểm tra | Kết quả |
|---|---|
| `pytest tests/unit tests/brand` (venv skills) | Nhánh: 3.130 passed, 26 skipped, 2 failed, 2 errors. `origin/main`: 3.120 passed, cùng 2 failed + 2 errors (`test_pdf_open::test_the_hold_refuses_termination`, `test_usb_token_nss_real::…permission…` chạy bằng root, `test_banner_test_mode` không chạy được venv python: lỗi môi trường, có sẵn trước) |
| `tests/unit/test_license_policy.py` (mới, 10 test, unittest và pytest) | Pass. Kiểm: không còn định danh AGPL; mọi header SPDX của tệp HST là `LicenseRef-HST-Proprietary` + dòng bản quyền (artwork CC-BY-4.0); 1.411 tệp LO sửa giữ mọi dòng giấy phép và không bị gắn định danh HST; tệp mới trong patch là MPL hoặc HST, không có cả hai; tài liệu giấy phép trong app; `LICENSE`; AGPL lịch sử; metadata rpm/deb/AppStream; notices extension |
| Áp toàn bộ series (575 patch) lên tệp gốc trích từ tarball 26.8.3.1, `--fuzz=0` | Sạch |
| `xmllint` + `xsltproc` (`license_html.xsl`, `license_plain_text.xsl` của upstream) trên `license.xml` sau patch | Hợp lệ; mô phỏng `check_licence` và `check_about` của `check-no-libreoffice-ui.py` trên kết quả: 0 lỗi |
| `scripts/patches/gla11y-fresh-tree.sh` | 8 module rc=0 fatal=0; ribbon 0 lỗi |
| `build-extensions.py` + `check-extensions.py` | Danh sách lỗi giống hệt `origin/main` (các module >199 dòng có sẵn); không thêm lỗi |
| `check-doc-links.py`, `check-workflows.py`, `generate-brand-assets.py --check`, `l10n/check-access-keys.py --strict`, `l10n/check-ui-po-runs.py`, `{windows,macos,linux}/preflight-local.sh` | Đạt (preflight cùng mã thoát với `origin/main`) |
| `shellcheck` trên 63 script shell đã đổi | 0 lỗi mức error; 88 cảnh báo, bằng đúng `origin/main` |
| Build qua hàng đợi Linux | Bản build đầy đủ có đóng gói `q261122-141435-62a4` đã **huỷ** theo chỉ đạo S0 lúc 14:24 (không build gói). Build biên dịch module `q261122-142710-1e23` (`--no-package --modules sfx2,cui,readlicense_oo`): xong, 0 lỗi, 389 s. Trên overlay: `LICENSE`/`LICENSE.html` qua `check_licence`, About (`libcuilo.so`) qua `check_about` và có chuỗi "Phần mềm độc quyền của HASON TECH". Chuỗi của hộp thoại giấy phép (sfx2) nằm trong `libmergedlo.so`, mà overlay không kèm (`libsfxlo.so` chỉ là bản giữ chỗ "invalid - merged lib"): đã biên dịch được nhưng chưa kiểm chuỗi trong tệp nhị phân. Cần chạy `tests/runtime/check-vi-intro.py` và `check-no-libreoffice-ui.py` trên bản build chung rc/1.0.4 |

## 5. Việc cần luật sư hoặc chủ dự án quyết

1. **Điều khoản sử dụng là bản nháp kỹ thuật** (đánh dấu ở `docs/LICENSE_AUDIT.md` §2.1): cần luật sư duyệt phạm vi quyền dùng miễn phí (thương mại, sao chép bộ cài trong nội bộ tổ chức — điều 3b do kỹ thuật thêm cho thực tế triển khai), điều cấm dịch ngược so với ngoại lệ pháp luật, không bảo hành và giới hạn trách nhiệm theo luật Việt Nam, bản tiếng Việt ưu tiên, tên tiếng Anh của công ty ("Ha Son Technology Co., Ltd" lấy từ `branding/credits.html`).
2. **Kết hợp mã độc quyền với MPL/LGPL/GPL** (LEG-06): mã HST (gồm 324 tệp mới trong patch biên dịch vào thư viện LibreOffice) phân phối cùng tệp MPL-2.0 trong một bản cài (MPL-2.0 §3.3 "Larger Work"); cần xác nhận không có thành phần GPL nào liên kết với mã độc quyền và LGPL chỉ liên kết động.
3. **310 tệp mới trong patch đang mang MPL** (phụ lục A), nhiều tệp có tên HST (ví dụ `HstBanner*`, `hstbackstageprint*`). Theo ràng buộc, giữ MPL. Nếu chủ dự án xác nhận tệp nào hoàn toàn do HST viết (không chép từ LO) thì có thể đổi sang `LicenseRef-HST-Proprietary` cho bản sau; các bản đã công bố theo MPL vẫn theo MPL.
4. **EULA trong bộ cài**: MSI hiện không có trang giấy phép, `.dmg` không có SLA. Có muốn người dùng phải đồng ý Điều khoản khi cài không (điều 1.2 hiện coi việc cài/dùng là đồng ý)?
5. **Kho GitHub công khai**: lịch sử git trên GitHub vẫn chứa mã HST theo AGPL cũ và không thu hồi được; nhánh này cũng đã được push lên kho công khai theo yêu cầu. **Muốn không công khai mã mới thì phải chuyển kho `haduyson/hst-office` sang riêng tư trước khi đẩy mã 1.0.4** (kể cả lần merge nhánh này vào main). Khi chuyển, cần xem lại các chỗ phụ thuộc kho công khai: updater chấp nhận tải bộ cài từ `/haduyson/hst-office/releases/download/` (`update_installer.py`, `update_download.py`), `.htaccess`/`config.js` của website nhắc release GitHub, `COPYING.txt` của gói icon CC BY trỏ `github.com/haduyson/hst-office/tree/main/icon-themes-src/hst`. Bộ cài và manifest cập nhật phải được phục vụ từ office.hasontech.vn trước khi kho thành riêng tư, nếu không bản đã cài sẽ không tải được bản cập nhật.
6. **Thông báo nguồn MPL §3.2** giữ nguyên địa chỉ lienhe@hasontech.vn; cần quy trình thực tế để gửi mã nguồn tương ứng (tarball LO + patch series MPL + từ điển) khi có yêu cầu, sau khi kho thành riêng tư. Lưu ý patch series hiện trộn tệp MPL và tệp HST độc quyền: khi gửi nguồn MPL cần tách 324 tệp mới mang `LicenseRef-HST-Proprietary` ra hoặc quyết định gửi kèm.
7. `scripts/check-authored-lines.py` (giới hạn 199 dòng cho Python *đổi trên nhánh*, không chạy trong CI) sẽ báo mọi tệp Python >199 dòng đã có sẵn vì nhánh này chạm 1.552 tệp Python; 21 tệp ngoài extension từ 199 lên 200 dòng do thêm dòng bản quyền. Lần sửa sau ở các tệp này sẽ cần tách module nếu áp dụng giới hạn.

## Phụ lục A — 310 tệp mới trong patch giữ MPL (theo patch)

- `hst-backstage-panel-beside-banner.patch` (1): `sfx2/source/backstage/hstbackstageplacement.hxx`
- `hst-backstage-print.patch` (8): `include/vcl/hstprintjobpanel.hxx`, `sfx2/source/backstage/hstbackstageprint.cxx`, `sfx2/source/backstage/hstbackstageprint.hxx`, `sfx2/source/backstage/hstbackstageprintmargins.cxx`, `sfx2/source/backstage/hstbackstageprintmargins.hxx`, `vcl/CppunitTest_vcl_hst_print_panel.mk`, `vcl/qa/cppunit/hstprintjobpanel.cxx`, `vcl/source/window/hstprintjobpanel.cxx`
- `hst-banner-always-visible.patch` (6): `include/vcl/HstBanner.hxx`, `include/vcl/HstBannerGeometry.hxx`, `vcl/source/control/HstBanner.cxx`, `vcl/source/control/HstBannerCore.cxx`, `vcl/source/control/HstBannerCore.hxx`, `vcl/source/control/HstBannerWidget.cxx`
- `hst-banner-detach-no-unlock.patch` (1): `vcl/inc/HstBannerWorkers.hxx`
- `hst-calc-table-auto-expand.patch` (9): `sc/CppunitTest_sc_hst_table_input.mk`, `sc/inc/hsttablecolumns.hxx`, `sc/qa/unit/uicalc/hsttableinput.cxx`, `sc/source/core/tool/hsttablecolumns.cxx`, `sc/source/ui/inc/hsttableinput.hxx`, `sc/source/ui/inc/undohsttable.hxx`, `sc/source/ui/undo/undohsttable.cxx`, `sc/source/ui/view/hsttableinput.cxx`, `sc/source/ui/view/hsttablesettings.cxx`
- `hst-dlg-find-replace.patch` (3): `svx/inc/hstfindtabs.hxx`, `svx/source/dialog/hstfindgoto.cxx`, `svx/source/dialog/hstfindtabs.cxx`
- `hst-dlg-insert-table.patch` (3): `sw/source/uibase/inc/hstinstableautofit.hxx`, `sw/source/uibase/inc/hsttableautofit.hxx`, `sw/source/uibase/wrtsh/hsttableautofit.cxx`
- `hst-dlg-table-properties.patch` (5): `sw/source/ui/table/hsttablealtpage.cxx`, `sw/source/ui/table/hsttablecellpage.cxx`, `sw/source/ui/table/hsttablerownav.cxx`, `sw/source/ui/table/hsttablerowpage.cxx`, `sw/source/uibase/inc/hsttablepages.hxx`
- `hst-document-tab-modal-guard.patch` (3): `framework/CppunitTest_framework_hstdocumenttabmodal.mk`, `framework/inc/documenttabmodal.hxx`, `framework/qa/cppunit/hstdocumenttabmodal.cxx`
- `hst-document-tabs.patch` (5): `include/framework/documenttabs.hxx`, `framework/inc/documenttabgroup.hxx`, `framework/inc/uielement/documenttabbar.hxx`, `framework/source/services/documenttabgroup.cxx`, `framework/source/uielement/documenttabbar.cxx`
- `hst-durable-file-helpers.patch` (2): `comphelper/source/misc/hstdurablefile.cxx`, `include/comphelper/hstdurablefile.hxx`
- `hst-emfio-emf-euclid-fonts.patch` (1): `emfio/source/reader/hstfonttext.hxx`
- `hst-emfio-legacy-vn-fonts.patch` (1): `emfio/source/reader/hstlegacyvn.hxx`
- `hst-extension-settings-core.patch` (13): `officecfg/registry/schema/org/hasontech/hstoffice/AI.xcs`, `officecfg/registry/schema/org/hasontech/hstoffice/Banners.xcs`, `officecfg/registry/schema/org/hasontech/hstoffice/Citations.xcs`, `officecfg/registry/schema/org/hasontech/hstoffice/DefaultApps.xcs`, `officecfg/registry/schema/org/hasontech/hstoffice/ErrorReport.xcs`, `officecfg/registry/schema/org/hasontech/hstoffice/FeatureSearch.xcs`, `officecfg/registry/schema/org/hasontech/hstoffice/Formula.xcs`, `officecfg/registry/schema/org/hasontech/hstoffice/Nd30.xcs`, `officecfg/registry/schema/org/hasontech/hstoffice/NumberWords.xcs`, `officecfg/registry/schema/org/hasontech/hstoffice/PreviousVersions.xcs`, `officecfg/registry/schema/org/hasontech/hstoffice/SaveFormatCheck.xcs`, `officecfg/registry/schema/org/hasontech/hstoffice/UpdateCheck.xcs`, `officecfg/registry/schema/org/hasontech/hstoffice/Welcome.xcs`
- `hst-file-backstage.patch` (7): `sfx2/inc/backstage/hstbackstage.hrc`, `sfx2/inc/backstage/hstbackstage.hxx`, `sfx2/source/backstage/hstbackstage.cxx`, `sfx2/source/backstage/hstbackstagedata.cxx`, `sfx2/source/backstage/hstbackstagedata.hxx`, `sfx2/source/backstage/hstbackstagewindow.cxx`, `sfx2/source/backstage/hstbackstagewindow.hxx`
- `hst-icon-theme-hidpi-and-cache.patch` (2): `vcl/inc/HstIconTheme.hxx`, `vcl/qa/cppunit/app/test_HstIconTheme.cxx`
- `hst-linux-desktop-ids.patch` (1): `include/hst_desktop_id.h`
- `hst-page-border-art.patch` (4): `sw/inc/hstpageart.hxx`, `sw/source/core/layout/hstpageart.cxx`, `sw/source/core/layout/hstpageartsets.cxx`, `sw/source/core/layout/hstpageartsets.hxx`
- `hst-pdf-sign-encrypted.patch` (2): `vcl/inc/pdf/pdfstandardsecurity.hxx`, `vcl/source/filter/ipdf/pdfstandardsecurity.cxx`
- `hst-pdf-viewer.patch` (14): `xmlsecurity/source/hstpdf/pdfpageview.cxx`, `xmlsecurity/source/hstpdf/pdfpageview.hxx`, `xmlsecurity/source/hstpdf/pdfviewercontroller.cxx`, `xmlsecurity/source/hstpdf/pdfviewerdocument.cxx`, `xmlsecurity/source/hstpdf/pdfviewerdocument.hxx`, `xmlsecurity/source/hstpdf/pdfviewerprint.cxx`, `xmlsecurity/source/hstpdf/pdfviewerprint.hxx`, `xmlsecurity/source/hstpdf/pdfviewersigning.cxx`, `xmlsecurity/source/hstpdf/pdfviewersigning.hxx`, `xmlsecurity/source/hstpdf/pdfviewerwindow.cxx`, `xmlsecurity/source/hstpdf/pdfviewerwindow.hxx`, `officecfg/registry/schema/org/openoffice/Office/HSTPdfViewer.xcs`, `filter/source/config/fragments/frameloaders/org_hasontech_comp_PdfViewerFrameLoader.xcu`, `sysui/desktop/menus/pdf.desktop`
- `hst-picture-table-style-galleries.patch` (17): `include/svx/HstStyleGalleryData.hxx`, `svx/inc/hststylegallery.hrc`, `svx/source/inc/HstSlidesTableStyle.hxx`, `svx/source/table/HstSlidesTableStyle.cxx`, `svx/source/tbxctrls/HstPictureStyleApply.cxx`, `svx/source/tbxctrls/HstStyleApply.hxx`, `svx/source/tbxctrls/HstStyleDispatcher.cxx`, `svx/source/tbxctrls/HstStyleGalleryControl.cxx`, `svx/source/tbxctrls/HstStyleGalleryData.cxx`, `svx/source/tbxctrls/HstStyleGalleryPreview.cxx`, `svx/source/tbxctrls/HstStyleGalleryPreview.hxx`, `svx/source/tbxctrls/HstStyleGalleryWindow.cxx`, `svx/source/tbxctrls/HstStyleGalleryWindow.hxx`, `svx/source/tbxctrls/HstTableStyleApply.cxx`, `svx/source/tbxctrls/HstTableStyleCells.cxx`, `sc/inc/HstTableStyles.hxx`, `sc/source/core/data/HstTableStyles.cxx`
- `hst-recovery-durability.patch` (5): `framework/inc/hstrecoverystore.hxx`, `framework/source/services/hstrecoverylist.cxx`, `framework/source/services/hstrecoverymerge.cxx`, `framework/source/services/hstrecoverystore.cxx`, `framework/source/services/hstunsavedstore.cxx`
- `hst-ribbon-adaptive-compact.patch` (5): `sfx2/source/notebookbar/HstRibbonCompact.cxx`, `sfx2/source/notebookbar/HstRibbonCompact.hxx`, `sfx2/source/notebookbar/HstRibbonCompactWidgets.cxx`, `sfx2/source/notebookbar/HstRibbonQuickRows.hxx`, `vcl/source/control/HstRibbonDrop.cxx`
- `hst-ribbon-adaptive-grid.patch` (1): `vcl/inc/HstRibbonGrid.hxx`
- `hst-ribbon-adaptive-qat.patch` (3): `sfx2/source/notebookbar/HstQuickAccess.cxx`, `sfx2/source/notebookbar/HstQuickAccess.hxx`, `sfx2/source/notebookbar/HstQuickAccessStore.cxx`
- `hst-ribbon-banner-narrow.patch` (1): `include/vcl/HstRibbonWidth.hxx`
- `hst-ribbon-banner.patch` (3): `sfx2/source/notebookbar/HstBannerGeometry.hxx`, `sfx2/source/notebookbar/HstRibbonBanner.hxx`, `sfx2/source/notebookbar/HstRibbonBanner.cxx`
- `hst-ribbon-collapse-ladder.patch` (2): `vcl/inc/HstRibbonLadder.hxx`, `vcl/source/control/HstRibbonLadder.cxx`
- `hst-ribbon-contextual-keep-tab.patch` (1): `vcl/inc/HstContextualKeepTab.hxx`
- `hst-ribbon-contextual.patch` (2): `sfx2/source/notebookbar/HstChartCommands.cxx`, `sfx2/source/notebookbar/HstChartCommands.hxx`
- `hst-ribbon-extensions-tab.patch` (1): `sc/uiconfig/scalc/popupmenu/hstformatdate.xml`
- `hst-ribbon-feature-search.patch` (1): `sfx2/inc/notebookbar/HstFeatureSearch.hxx`
- `hst-ribbon-header-footer-context.patch` (1): `include/vcl/HstRibbonContext.hxx`
- `hst-ribbon-item-window-fits-toolbox.patch` (1): `vcl/inc/HstRibbonItemFit.hxx`
- `hst-ribbon-keytips-office.patch` (1): `sfx2/source/notebookbar/HstKeyTipOffice.hxx`
- `hst-ribbon-keytips.patch` (3): `sfx2/source/notebookbar/HstRibbonKeyTips.cxx`, `sfx2/source/notebookbar/HstRibbonKeyTips.hxx`, `sfx2/source/notebookbar/HstKeyTipTable.hxx`
- `hst-ribbon-launcher-targets.patch` (1): `include/sfx2/hstdialogpage.hxx`
- `hst-ribbon-mockup-chain.patch` (1): `vcl/inc/HstRibbonFixedChain.hxx`
- `hst-ribbon-mockup-gallery-combos.patch` (2): `svx/source/inc/HstRibbonCombos.hxx`, `svx/inc/hststylesshortnames.hrc`
- `hst-ribbon-mockup-geometry.patch` (1): `vcl/inc/HstRibbonGeometry.hxx`
- `hst-ribbon-paint.patch` (2): `include/vcl/HstRibbonPaint.hxx`, `vcl/source/control/HstRibbonPaint.cxx`
- `hst-ribbon-rich-tooltips.patch` (2): `sfx2/source/notebookbar/HstRibbonTooltip.hxx`, `sfx2/source/notebookbar/HstRibbonTooltip.cxx`
- `hst-ribbon-scale-ladders.patch` (1): `vcl/inc/HstRibbonLadders.hxx`
- `hst-ribbon-scaling-helper.patch` (1): `vcl/inc/HstRibbonScaling.hxx`
- `hst-ribbon-switches.patch` (1): `officecfg/registry/schema/org/openoffice/Office/HSTRibbon.xcs`
- `hst-ribbon-tools-bare-ladders.patch` (1): `vcl/inc/HstRibbonBlocks.hxx`
- `hst-ribbon-ux-calc-commands.patch` (2): `sc/uiconfig/scalc/popupmenu/hstautosum.xml`, `sc/uiconfig/scalc/popupmenu/hstmergecells.xml`
- `hst-ribbon-ux-engine.patch` (1): `vcl/inc/HstRibbonRegrow.hxx`
- `hst-ribbon-ux-impress-draw-commands.patch` (5): `sd/source/ui/inc/HstSlideEffectCommands.hxx`, `sd/source/ui/animations/HstSlideEffectCommands.cxx`, `sd/source/ui/controller/HstTransitionTimingControls.cxx`, `sd/source/ui/inc/HstRotatePage.hxx`, `sd/source/ui/func/HstRotatePage.cxx`
- `hst-ribbon-ux-writer-commands.patch` (1): `sw/uiconfig/swriter/popupmenu/hstcitationinsert.xml`
- `hst-save-atomic-replace.patch` (3): `sfx2/source/doc/hstsavefile.cxx`, `sfx2/source/doc/hstsavefile.hxx`, `sfx2/source/doc/hstsavetemps.cxx`
- `hst-save-hst-functions-as-values.patch` (1): `include/sfx2/hstsavevalues.hxx`
- `hst-session-end-store.patch` (2): `desktop/source/app/hstsessionend.hxx`, `desktop/source/app/hstsessionend.cxx`
- `hst-set-as-default.patch` (7): `include/sfx2/hstdefaults.hxx`, `sc/CppunitTest_sc_hst_set_as_default.mk`, `sc/source/ui/docshell/hstsetasdefault.cxx`, `sc/source/ui/inc/hstsetasdefault.hxx`, `sfx2/source/dialog/hstdefaults.cxx`, `sw/source/uibase/app/hstsetasdefault.cxx`, `sw/source/uibase/inc/hstsetasdefault.hxx`
- `hst-sheets-dynamic-array-acceptance-tests.patch` (1): `sc/CppunitTest_sc_hst_dynamic_array_acceptance.mk`
- `hst-sheets-excel-functions.patch` (6): `sc/CppunitTest_sc_excelcompat_functions_test.mk`, `sc/qa/unit/functions_excelcompat.cxx`, `sc/source/core/inc/ansicodepage.hxx`, `sc/source/core/tool/ansicodepage.cxx`, `sc/source/core/tool/interpr_excelcompat.cxx`, `sc/source/core/tool/interpr_excelregex.cxx`
- `hst-sheets-excel-parity.patch` (1): `sc/CppunitTest_sc_hst_excel_parity.mk`
- `hst-sheets-flash-fill.patch` (1): `sc/CppunitTest_sc_hst_flash_fill.mk`
- `hst-sheets-groupby-pivotby.patch` (3): `sc/source/core/inc/groupbyaxis.hxx`, `sc/source/core/tool/interpr_groupby.cxx`, `sc/source/core/tool/interpr_pivotby.cxx`
- `hst-sheets-lambda-functions.patch` (6): `formula/source/core/api/callable.cxx`, `include/formula/callable.hxx`, `sc/CppunitTest_sc_lambda_functions_test.mk`, `sc/inc/callable.hxx`, `sc/qa/unit/functions_lambda.cxx`, `sc/source/core/tool/callable.cxx`
- `hst-sheets-print-scaling.patch` (3): `sc/source/ui/inc/printscale.hxx`, `sc/source/ui/docshell/printscale.cxx`, `sc/uiconfig/scalc/popupmenu/printscale.xml`
- `hst-sheets-scale-on-page-tab.patch` (2): `sc/source/ui/inc/tppagescale.hxx`, `sc/source/ui/pagedlg/tppagescale.cxx`
- `hst-sheets-text-to-number.patch` (10): `sc/inc/hsttextnumberparse.hxx`, `sc/inc/hsttextnumber.hxx`, `sc/source/core/tool/hsttextnumber.cxx`, `sc/source/core/tool/hstignoredtextnumbers.cxx`, `sc/source/ui/view/hsttextnumbermarks.cxx`, `sc/source/ui/inc/hsttextnumberbutton.hxx`, `sc/source/ui/view/hsttextnumberbutton.cxx`, `sc/source/ui/view/hsttextnumbergridwin.cxx`, `sc/source/ui/inc/hsttextnumberconvert.hxx`, `sc/source/ui/view/hsttextnumberconvert.cxx`
- `hst-slides-animation-gallery.patch` (3): `sd/source/ui/animations/HstAnimationApply.cxx`, `sd/source/ui/controller/HstAnimationGallery.cxx`, `sd/source/ui/inc/HstAnimationApply.hxx`
- `hst-slides-copy-paste-format.patch` (2): `sd/source/ui/func/HstFormatCopyPaste.cxx`, `sd/source/ui/inc/HstFormatCopyPaste.hxx`
- `hst-slides-transition-gallery.patch` (3): `sd/source/ui/inc/HstTransitionApply.hxx`, `sd/source/ui/animations/HstTransitionApply.cxx`, `sd/source/ui/controller/HstTransitionGallery.cxx`
- `hst-sw-large-text-pagination.patch` (1): `sw/qa/core/layout/laycache.cxx`
- `hst-toolbar-two-rows.patch` (1): `vcl/inc/HstToolbarRows.hxx`
- `hst-ui-coat-backstage.patch` (5): `sfx2/CppunitTest_sfx2_hst_backstagecoat.mk`, `sfx2/qa/cppunit/hstbackstagecoat.cxx`, `sfx2/source/backstage/hstbackstagecoat.cxx`, `sfx2/source/backstage/hstbackstagecoat.hxx`, `sfx2/source/backstage/hstbackstagelegacycolors.hxx`
- `hst-ui-coat-icons.patch` (3): `framework/CppunitTest_framework_menuimages.mk`, `framework/inc/uielement/menuimage.hxx`, `framework/qa/cppunit/menuimages.cxx`
- `hst-update-config.patch` (1): `officecfg/registry/schema/org/openoffice/Office/HSTUpdate.xcs`
- `hst-vba-dictionary.patch` (1): `basic/source/classes/sbxdictionary.cxx`
- `hst-vba-excel-objects-2.patch` (1): `oovbaapi/ooo/vba/excel/XFileDialogFilter.idl`
- `hst-vba-excel-objects.patch` (13): `oovbaapi/ooo/vba/excel/XFileDialogFilters.idl`, `oovbaapi/ooo/vba/excel/XSort.idl`, `oovbaapi/ooo/vba/excel/XSortField.idl`, `oovbaapi/ooo/vba/excel/XSortFields.idl`, `oovbaapi/ooo/vba/excel/XTab.idl`, `sc/source/ui/vba/vbaapplicationsettings.cxx`, `sc/source/ui/vba/vbaevaluate.cxx`, `sc/source/ui/vba/vbaevaluate.hxx`, `sc/source/ui/vba/vbafiledialogfilters.cxx`, `sc/source/ui/vba/vbarangemore.cxx`, `sc/source/ui/vba/vbasheetparts.cxx`, `sc/source/ui/vba/vbasheetsort.cxx`, `sc/source/ui/vba/vbasheetsort.hxx`
- `hst-vba-excel-shapes.patch` (4): `vbahelper/source/vbahelper/vbashapeextra.cxx`, `sc/source/ui/vba/vbaseries.hxx`, `sc/source/ui/vba/vbaseries.cxx`, `sc/source/ui/vba/vbaseriesitem.cxx`
- `hst-vba-excel-workbook.patch` (6): `sc/source/ui/vba/vbaworkbookproperties.cxx`, `include/vbahelper/vbafiledialog.hxx`, `include/vbahelper/vbafiledialogitems.hxx`, `vbahelper/source/vbahelper/vbafiledialog.cxx`, `vbahelper/source/vbahelper/vbafiledialogfilters.cxx`, `vbahelper/source/vbahelper/vbafiledialogitems.cxx`
- `hst-vba-forms-members.patch` (1): `vbahelper/source/msforms/vbacontrolmembers.cxx`
- `hst-vba-language-2.patch` (1): `include/vbahelper/vbapath.hxx`
- `hst-vba-language.patch` (4): `basic/source/comp/conditional.cxx`, `basic/source/inc/conditional.hxx`, `basic/source/classes/sbxvbasettings.cxx`, `basic/source/classes/sbxscriptingobject.cxx`
- `hst-vba-list-objects.patch` (10): `oovbaapi/ooo/vba/excel/XListColumn.idl`, `oovbaapi/ooo/vba/excel/XListColumns.idl`, `oovbaapi/ooo/vba/excel/XListObject.idl`, `oovbaapi/ooo/vba/excel/XListObjects.idl`, `oovbaapi/ooo/vba/excel/XListRow.idl`, `oovbaapi/ooo/vba/excel/XListRows.idl`, `sc/source/ui/vba/vbalistobject.hxx`, `sc/source/ui/vba/vbalistobject.cxx`, `sc/source/ui/vba/vbalisttable.cxx`, `sc/source/ui/vba/vbalistcolumnsrows.cxx`
- `hst-vba-scripting-objects.patch` (5): `basic/source/inc/sbxscripting.hxx`, `basic/source/classes/sbxregexp.cxx`, `basic/source/classes/sbxtextstream.cxx`, `basic/source/classes/sbxfso.cxx`, `basic/source/classes/sbxfsitems.cxx`
- `hst-vba-theme-color.patch` (1): `sc/source/ui/vba/vbathemecolor.hxx`
- `hst-vba-userform-export.patch` (2): `oox/source/ole/vbaformexport.cxx`, `oox/source/ole/vbaformexport.hxx`
- `hst-vba-word-members.patch` (5): `sw/source/ui/vba/vbarangeunits.cxx`, `sw/source/ui/vba/vbarangeobjects.cxx`, `sw/source/ui/vba/vbarangeclipboard.cxx`, `sw/source/ui/vba/vbarangetext.cxx`, `sw/source/ui/vba/vbaselectionmore.cxx`
- `hst-vba-word-objects.patch` (8): `oovbaapi/ooo/vba/word/XComment.idl`, `oovbaapi/ooo/vba/word/XComments.idl`, `oovbaapi/ooo/vba/word/XInlineShape.idl`, `oovbaapi/ooo/vba/word/XInlineShapes.idl`, `sw/source/ui/vba/vbacomments.cxx`, `sw/source/ui/vba/vbacomments.hxx`, `sw/source/ui/vba/vbainlineshapes.cxx`, `sw/source/ui/vba/vbainlineshapes.hxx`
- `hst-vba-word-range.patch` (1): `oovbaapi/ooo/vba/word/XTextUnits.idl`
- `hst-vba-word-tables-document.patch` (17): `oovbaapi/ooo/vba/word/XShading.idl`, `oovbaapi/ooo/vba/word/XNote.idl`, `oovbaapi/ooo/vba/word/XNotes.idl`, `oovbaapi/ooo/vba/word/XHyperlink.idl`, `oovbaapi/ooo/vba/word/XHyperlinks.idl`, `sw/source/ui/vba/vbashading.hxx`, `sw/source/ui/vba/vbashading.cxx`, `sw/source/ui/vba/vbatablerange.hxx`, `sw/source/ui/vba/vbatablerange.cxx`, `sw/source/ui/vba/vbatablemore.cxx`, `sw/source/ui/vba/vbarowcolumncell.cxx`, `sw/source/ui/vba/vbanotes.hxx`, `sw/source/ui/vba/vbanotes.cxx`, `sw/source/ui/vba/vbahyperlinks.hxx`, `sw/source/ui/vba/vbahyperlinks.cxx`, `sw/source/ui/vba/vbadocumentmore.cxx`, `sw/source/ui/vba/vbaparagraphmore.cxx`
- `hst-vba-word.patch` (2): `sw/source/ui/vba/vbatextunits.cxx`, `sw/source/ui/vba/vbatextunits.hxx`
- `hst-version.patch` (1): `dictionaries/ExtensionPackage_hst-vietnamese-tools.mk`
- `hst-writer-autostyle-hashed-lookup.patch` (1): `svl/qa/unit/items/test_grabbagitem.cxx`

## Phụ lục B — 73 tệp mới trong patch không có header

`sw/qa/core/hst/data/hst-mathtype-object-boundary.rtf`, `xmlsecurity/uiconfig/ui/hstpdfviewer.ui`, `sfx2/uiconfig/ui/hstbackstage.ui`, `sw/uiconfig/swriter/ui/hsttablealtpage.ui`, `sw/uiconfig/swriter/ui/hsttablecellpage.ui`, `sw/uiconfig/swriter/ui/hsttablerowpage.ui`, `sc/uiconfig/scalc/ui/pagescalepage.ui`, `sw/uiconfig/swriter/ui/hstframesizepage.ui`, `sw/uiconfig/swriter/ui/hstbordersdialog.ui`, `sw/uiconfig/swriter/ui/hstpageborderpage.ui`, `instsetoo_native/inc_openoffice/windows/msi_templates/codes_hst.txt`, `sdext/qa/unit/data/hst-highlight-mid-line.pdf`, `sdext/qa/unit/data/hst-watermark-group-opacity.pdf`, `sdext/qa/unit/data/hst-watermark-text-opacity-order.pdf`, `sw/qa/core/theme/data/theme_named_libreoffice.fodt`, `xmlsecurity/qa/unit/pdfsigning/data/hst-encrypted-aes128-objstm.pdf.b64`, `xmlsecurity/qa/unit/pdfsigning/data/hst-encrypted-aes256.pdf.b64`, `xmlsecurity/qa/unit/pdfsigning/data/hst-encrypted-locked-aes256.pdf.b64`, `xmlsecurity/qa/unit/pdfsigning/data/hst-encrypted-locked-rc4-128.pdf.b64`, `xmlsecurity/qa/unit/pdfsigning/data/hst-encrypted-locked-rc4-40.pdf.b64`, `xmlsecurity/qa/unit/pdfsigning/data/hst-encrypted-perm-4-6.pdf.b64`, `xmlsecurity/qa/unit/pdfsigning/data/hst-encrypted-perm-4.pdf.b64`, `xmlsecurity/qa/unit/pdfsigning/data/hst-encrypted-perm-6.pdf.b64`, `xmlsecurity/qa/unit/pdfsigning/data/hst-encrypted-perm-9.pdf.b64`, `xmlsecurity/qa/unit/pdfsigning/data/hst-encrypted-perm-none.pdf.b64`, `xmlsecurity/qa/unit/pdfsigning/data/hst-encrypted-rc4-128.pdf.b64`, `xmlsecurity/qa/unit/pdfsigning/data/hst-encrypted-rc4-40.pdf.b64`, `xmlsecurity/qa/unit/pdfsigning/data/hst-encrypted-user-password.pdf.b64`, `sd/uiconfig/simpress/ui/hsttransitiongallery.ui`, `sd/uiconfig/simpress/ui/hstanimationgallery.ui`, `sd/uiconfig/simpress/ui/hsttransitionadvance.ui`, `sd/uiconfig/simpress/ui/hsttransitionduration.ui`, `sc/uiconfig/scalc/ui/hsttextnumberbutton.ui`, `external/xmlsec/hst-mscng-capi-token-keys.patch.1`, `sc/qa/unit/uicalc/hstsetasdefault.cxx`, `sfx2/uiconfig/ui/hstdefaultscopedialog.ui`, `sd/qa/unit/data/pptx/hst-pptx-2024-slideshow.pptx.b64`, `svx/uiconfig/ui/hststylegallery.ui`, `formula/README.Callable.md`, `sc/README.Lambda.md`, `sc/qa/unit/data/functions/lambda/fods/bycol.fods`, `sc/qa/unit/data/functions/lambda/fods/byrow.fods`, `sc/qa/unit/data/functions/lambda/fods/isomitted.fods`, `sc/qa/unit/data/functions/lambda/fods/lambda.fods`, `sc/qa/unit/data/functions/lambda/fods/makearray.fods`, `sc/qa/unit/data/functions/lambda/fods/map.fods`, `sc/qa/unit/data/functions/lambda/fods/reduce.fods`, `sc/qa/unit/data/functions/lambda/fods/scan.fods`, `vcl/qa/cppunit/data/hstprintpanelhost.ui`, `vcl/uiconfig/ui/hstprintpanel.ui`, `sfx2/source/notebookbar/HstRibbonTooltipTable.hrc`, `svx/uiconfig/ui/fontnameboxribbon.ui`, `svx/uiconfig/ui/fontsizeboxribbon.ui`, `sw/qa/extras/rtfimport/data/hst-run-position-objects.rtf`, `sw/qa/extras/rtfimport/data/hst-object-scale.rtf`, `sw/qa/core/text/data/hst-wide-object-beside-float.docx.b64`, `sw/qa/core/text/data/hst-wide-object-beside-float-word2013.docx.b64`, `sw/qa/core/text/data/hst-indent-beside-float.docx.b64`, `sw/qa/core/text/data/hst-indent-beside-float-word2013.docx.b64`, `sw/qa/extras/ww8import/data/hst-toggle-bold-char-style.doc.b64`, `sw/qa/writerfilter/dmapper/data/hst-table-equal-cells.rtf`, `sw/qa/uibase/hst/data/hst-nested-tables.fodt`, `sw/qa/uibase/hst/data/hst-table-at-end.fodt`, `sw/qa/uibase/hst/data/hst-table-at-start.fodt`, `sw/qa/uibase/hst/data/hst-table-between-paragraphs.fodt`, `sw/qa/uibase/hst/data/hst-table-only.fodt`, `sw/qa/extras/hst/data/hst-web-paste-colors-on-white.html`, `sw/qa/extras/hst/data/hst-web-paste-dark-comment.html`, `sw/qa/extras/hst/data/hst-web-paste-dark-generic.html`, `sw/qa/extras/hst/data/hst-web-paste-dark-partial.html`, `sw/qa/extras/hst/data/hst-web-paste-dark-post.html`, `sw/qa/extras/hst/data/hst-web-paste-light-comment.html`, `sw/qa/extras/hst/data/hst-web-paste-absolute-post.html`

Status: DONE_WITH_CONCERNS
Summary: 1.691 tệp HST đã chuyển từ AGPL-3.0-only sang LicenseRef-HST-Proprietary, có thêm dòng bản quyền. LICENSE là Điều khoản sử dụng VI/EN; bản AGPL được lưu làm giấy phép lịch sử cho 1.0.0–1.0.3. Tài liệu giấy phép trong app, About, gói deb/rpm/AppStream, notices của extension, docs và chân trang website đã cập nhật. Tệp LO và 310 tệp mới mang MPL giữ nguyên. Test và build biên dịch module đạt. Nhánh đã push, chưa merge. Điều khoản vẫn là bản nháp, cần luật sư duyệt; kho GitHub phải chuyển sang riêng tư trước khi đẩy mã 1.0.4.
