---
title: "Publish checklist: HST Office 1.0.1 (planned Thu 12/11/2026, ~01:00–02:00)"
status: done (12/11/2026 06:14)
scope: stateful record for one release; route = docs/RELEASE_CHECKLIST.md ("Đưa bản phát hành lên office.hasontech.vn")
prepared_on: release/1.0.1-final 62304ee (from main 9da89af; earlier draft release/1.0.1-prep from f7bc59c)
---

# Phát hành HST Office 1.0.1: danh sách kiểm tra

Mọi bước công khai cần anh duyệt. Không đưa link github.com cho người dùng. Phiên này không deploy website; deploy do phiên quản lý website làm sau khi anh duyệt. Hosting (`tai/`) do phiên **remote-5f** làm.

**Quyết định của anh (11/11/2026, 20:0x):** phát hành 1.0.1 là bản chính thức tối nay nếu mọi cổng kiểm tra đạt; riêng cổng ký số bằng USB Token chuyển sang 1.0.2 (ghi chú phát hành ghi rõ là hạn chế đã biết).

**Bản cuối cùng chuẩn bị trên nhánh `release/1.0.1-final` (62304ee, từ `main` 9da89af, đã push, chưa merge):**
- `docs/releases/v1.0.1.md` đối chiếu với `git log v1.0.0-beta.5..9da89af`: thêm giao diện tiếng Việt mặc định, lối tắt HST Writer/Sheets/Slides và ẩn HST Base, phiên bản HST ở mọi chỗ, khởi động nhanh hơn và thanh tiến trình splash, sửa tự đóng khi đóng tài liệu, sửa treo khi mở từ chuột phải ▸ Mở, vùng chọn trong suốt trên Windows (Skia), thanh công cụ PDF ở chế độ tối, chẩn đoán cục bộ trong báo lỗi, câu hỏi ứng dụng mặc định theo từng phiên bản, macOS chuyển vào Ứng dụng/mở lại/lối tắt không để lại biểu tượng Dock thứ hai, hạn chế ký bằng USB Token. Bộ sưu tập hiệu ứng hoạt hình **có** trong `main` (87267eb + bản vá `hst-slides-animation-gallery*.patch`, `series` dòng 230–232; nhánh `codex/c15-slides-animations` chỉ có bản viết lại 9ca8ba3 chưa merge) nên giữ lại, sửa tên thẻ thành **Hoạt hình**.
- Website: thẻ `/diem-moi/#v1.0.1` viết lại theo ghi chú cuối; ngày 12/11/2026 ở mọi chỗ (mục 0); README website (lệnh nguồn cập nhật `--date 2026-11-12`); `huong-dan/` đồng bộ từ ed3f800 (phiên bản 1.0.1).
- Hướng dẫn: sửa nguồn `extensions/hst-vietnamese-tools/help/bat-dau.html` (giao diện tiếng Việt trên mọi máy; mục mới "Mở thẳng HST Writer, HST Sheets, HST Slides" kèm HST Base ẩn; câu hỏi mở tài liệu tính theo từng phiên bản) và `giao-dien.html` (thẻ Hoạt hình có bộ sưu tập hiệu ứng). **Các sửa này không có trong bản build 9da89af** (trợ giúp F1 trong ứng dụng 1.0.1 vẫn là bản cũ ở hai trang này); website đã có bản sửa.
- Kiểm tra trên nhánh: `python3 -m unittest discover -s tests/unit` OK (1177 test, 10 skip); `scripts/check-workflows.py` OK (20 workflow); `scripts/check-doc-links.py` OK; kiểm tra liên kết nội bộ và neo của website (2107 liên kết, 0 lỗi); chạy thử `generate-update-manifest.py` trên tệp giả đúng tên: khớp bản nháp `update/1.0.1-draft/` (chỉ khác `sha256`/`size`).

Bản nháp trước đó trên nhánh `release/1.0.1-prep` (đã vào `main`):
- ghi chú phát hành `docs/releases/v1.0.1.md` (release.yml bắt buộc có tệp này ở ref chạy workflow);
- website: thẻ 1.0.1 ở `/diem-moi/`, nhãn phiên bản và lệnh cài Linux ở trang chủ, `.htaccess` chuyển `/tai/<nền tảng>` sang `tai/1.0.1/`, `config.js?v=8`, bỏ lưu ý "gỡ bản cũ trước" của Windows;
- hướng dẫn: nguồn `extensions/hst-vietnamese-tools/help/` và bản đồng bộ `huong-dan/` (phiên bản 1.0.1);
- nguồn cập nhật nháp `website/office.hasontech.vn/update/1.0.1-draft/` (lệnh tạo lại, ký, đối chiếu: [README website](../../website/office.hasontech.vn/README.md#bản-nháp-nguồn-cập-nhật-101-xóa-sau-khi-phát-hành) trên nhánh).

## 0. Điều kiện trước khi phát hành (S0)

- [x] Nhánh `release/1.0.1-prep` đã vào `s0/integration` và `main` **trước khi build RC** (merge 00b4222): nguồn hướng dẫn nằm trong extension nên phải có trong bản build; `docs/releases/v1.0.1.md` phải có trên `main`.
- [x] S0 đã đổi `VERSION` và `data/hst/release.json` thành `1.0.1` (9da89af: `VERSION`=1.0.1, `release`=1.0.1). Tên tệp đã thấy trong log build: `HSTOffice_1.0.1_Linux_x86-64.deb` (run 42981172695), `HSTOffice_1.0.1_macOS_arm64.dmg`, `HSTOffice_1.0.1_macOS_x86_64.dmg` (run 42981303627, job sign); MSI theo mẫu `HSTOffice_${release}_Win_x86-64_*.msi` của `desktop-windows.yml` (thư mục `en-US_vi`), chưa tải về để xem tên thật. Hộp Giới thiệu: chờ R1.
- [x] **Đã quyết (anh, 20:47 ngày 11/11): phương án A**, dựng lại Linux 43029969555 và macOS 43029975117 ở 9da89af (đang chạy); không nới cổng phát hành. Phát hành khoảng 01:00–02:00 ngày 12/11. Ghi chép ban đầu:
- [x] ~~**CHẶN `release.yml`: các run cuối không cùng commit.**~~ Windows 43000471110 = `9da89af` (xong, success, 13:16 UTC); Linux 42981172695 và macOS 42981303627 = `54b53ec`; Windows ở `54b53ec` (42981163516) hỏng vì flex. `collect-release-assets.sh` bắt Linux đúng bằng `commit` và chỉ cho macOS lấy từ commit **sau** `commit`, nên không tổ hợp `commit`/`macos_commit` nào nhận được ba run này. 54b53ec..9da89af chỉ đổi: ghim flex trong `build-windows.ps1`, tách `build-extensions.py` (đã kiểm: `.oxt` dựng ở hai commit trùng byte, sha256 d44872d4…), thêm numpy vào `requirements-templates.*` (chỉ build-time), dòng NumPy trong `THIRD_PARTY_NOTICES.md` (không đóng gói), script perf/test/CI. Anh chọn một:
  - **A (không sửa công cụ):** dựng lại Linux và macOS ở 9da89af rồi phát hành với ba run cùng commit. Ước tính: macOS ~1 giờ 16 phút (cả ký/notarize), Linux 3–4,5 giờ (hai run gần nhất: 3 giờ 12 phút và 4 giờ 22 phút), tức là xong khoảng 01:00–02:00 ngày 12/11 nếu bắt đầu lúc 20:30.
    ```bash
    gh workflow run desktop-linux.yml --repo haduyson/hst-office --ref main -f mode=full
    gh workflow run desktop-macos.yml --repo haduyson/hst-office --ref main -f mode=full
    ```
  - **B (sửa công cụ phát hành):** cho phép Linux (và macOS) lấy từ commit **trước** commit phát hành khi phần khác nhau không ảnh hưởng bộ cài của nền tảng đó. Thay đổi cổng an toàn của quy trình phát hành, cần anh duyệt và review; phiên này **không** làm.
  - **C:** phát hành tag ở 54b53ec cần một bản Windows ở 54b53ec, không có (flex 2.6.5 làm hỏng build); loại.
- [ ] **RC cuối = 15b5bea** (9da89af + UseOpenCL=false, S0 chọn hướng B lúc 23:4x 11/11 khi anh chưa trả lời, vì Linux phải dựng lại nên không tốn thêm thời gian): Windows 43060593422 xanh, macOS 43060602039 xanh, Linux 43060587987 đang chạy lại (lỗi DNS máy dựng). Kiểm thử ở 15b5bea: windows-smoke 43090497289, r1-auto-windows 43090502418 (16/16), r1-auto-macos 43090507716, probe 43090513585 đều xanh. (Cũ:) Desktop Windows / Linux / macOS của commit RC 9da89af xanh: Windows 43000471110 success; Linux 43029969555 và macOS 43029975117 đang chạy (bắt đầu ~20:47). Kiểm tra: `gh run view <id> --repo haduyson/hst-office --json headSha,conclusion` phải cho `9da89af…` và `success`; windows-smoke của MSI RC: `upgrade-from-beta4`, `upgrade-from-beta5`, `uninstall-beta4-then-install`, `hst-first`, `libreoffice-first` xanh, `commands` xanh 2–3 lần (lỗi đua của hộp kiểu chỉ có bản vá, chưa có bằng chứng sau build đầy đủ).
- [ ] Anh ký các vòng thử máy thật (R1…) và duyệt phát hành.
- [x] Rà lại ghi chú phát hành theo phạm vi thật của RC (9da89af): `release/1.0.1-final` ed3f800. Bộ sưu tập hiệu ứng hoạt hình có trong `main` (87267eb, 79fd170) nên giữ.
- [ ] `docs/RELEASE_CHECKLIST.md` mục A–E có bằng chứng.
- [x] Ngày phát hành **12/11/2026** (đổi từ 11/11 sau khi chọn phương án A; `release/1.0.1-final`): `--date 2026-11-12` trong README website, `date` của `update/1.0.1-draft/latest*.json`, `<time datetime="2026-11-12">12/11/2026</time>` ở thẻ `/diem-moi/`, `dateModified` của `index.html` và `diem-moi/index.html`, `lastmod` của `/` và `/diem-moi/` trong `sitemap.xml`. Các trang `huong-dan/` giữ ngày đồng bộ 2026-11-11 (ngày nội dung đổi, do `sync-help.py`). Ghi chú phát hành không ghi ngày.

## 1. Bản phát hành nháp trên GitHub

- [ ] Ghi chú phát hành cuối nằm trên `release/1.0.1-final`, chưa có trên `main`; `release.yml` đọc `docs/releases/v1.0.1.md` ở ref chạy workflow. Hoặc merge `release/1.0.1-final` vào `main` trước, hoặc chạy với `--ref release/1.0.1-final` như dưới (tag vẫn đặt ở `commit`).
- [ ] Chạy `release.yml` với run id đã kiểm thử, **`prerelease=false`** (mặc định là `true`), `draft=true`, khi cả ba run trên đã `success`:
  ```bash
  gh workflow run release.yml --repo haduyson/hst-office --ref release/1.0.1-final \
    -f tag=v1.0.1 -f platforms="windows linux macos" \
    -f commit=15b5bea145f22c5d8737720a5787394990585930 \
    -f windows_run_id=43060593422 -f linux_run_id=43060587987 -f macos_run_id=43060602039 \
    -f prerelease=false -f draft=true -f append=false
  ```
- [ ] Bản nháp có đúng 5 tệp: `HSTOffice_1.0.1_Win_x86-64_en-US_vi.msi`, `HSTOffice_1.0.1_Linux_x86-64.deb`, `HSTOffice_1.0.1_macOS_arm64.dmg`, `HSTOffice_1.0.1_macOS_x86_64.dmg`, `SHA256SUMS`.

## 2. Tải và kiểm tra tệp

- [ ] `gh release download v1.0.1 --repo haduyson/hst-office -D <thư-mục-tải>`
- [ ] `(cd <thư-mục-tải> && sha256sum -c SHA256SUMS)`: 4 dòng OK.
- [ ] Đối chiếu từng mã với `SHA256SUMS` trong artifact của run đã kiểm thử.

## 3. Đưa tệp lên hosting (phiên remote-5f)

- [ ] Dung lượng: phase 07 ghi 1,7/3 GB đã dùng, một bản phát hành thêm khoảng 1 GB; xác nhận lại trước khi tải lên. Chỉ giữ bản hiện hành: `tai/1.0.0-beta.5/` bị xóa ở bước 9, sau khi kiểm tra cập nhật đạt. Nếu không đủ chỗ cho cả hai bản, hỏi anh trước khi xóa beta 5 sớm (trong lúc đó `/tai/*` và nguồn cập nhật đang chạy vẫn trỏ beta 5).
- [ ] Gửi remote-5f: tag, tên tệp, kích thước, `SHA256SUMS`. remote-5f tải tệp vào `tai/1.0.1/`, chạy `sha256sum -c` trên hosting, sao lưu website trước khi deploy.
- [ ] HEAD (không GET) từng tệp: `curl -sI https://office.hasontech.vn/tai/1.0.1/<tệp>` trả 200, `Content-Length` đúng kích thước, `Content-Disposition: attachment`.

## 4. Nguồn cập nhật: tạo lại, ký, đối chiếu

- [ ] Tạo lại từ đúng các tệp ở bước 2 (ghi đè `update/latest*.json` đang chạy; kênh beta giữ mục beta 5), ký cả hai tệp, đối chiếu với bản nháp và xóa thư mục nháp: các lệnh trong README website (mục "Bản nháp nguồn cập nhật 1.0.1"). Khóa ký theo [docs/UPDATE_CHECK.md](../../docs/UPDATE_CHECK.md); không in khóa. Lệnh đầy đủ, chạy ở gốc worktree của nhánh website (ví dụ `/home/wt-rel101`), `D=<thư-mục-tải>` là thư mục của bước 2:
  ```bash
  D=<thư-mục-tải>; U=website/office.hasontech.vn/update
  (cd "$D" && sha256sum -c SHA256SUMS)
  python3 scripts/release/generate-update-manifest.py --tag v1.0.1 --date 2026-11-12 \
    --notes "https://office.hasontech.vn/diem-moi/#v1.0.1" \
    --assets-dir "$D" --sums "$D/SHA256SUMS"
  for f in latest-2.json latest.json; do
    diff <(sed -E 's/"sha256": "[^"]*"/"sha256": "-"/; s/"size": [0-9]+/"size": 0/' "$U/1.0.1-draft/$f") \
         <(sed -E 's/"sha256": "[^"]*"/"sha256": "-"/; s/"size": [0-9]+/"size": 0/' "$U/$f") && echo "$f khớp bản nháp"; done
  # chỉ khi cả hai dòng "khớp bản nháp": ký (khóa theo docs/UPDATE_CHECK.md, không in khóa)
  python3 scripts/release/sign-update-manifest.py "$U/latest-2.json"
  python3 scripts/release/sign-update-manifest.py "$U/latest.json"
  python3 scripts/release/sign-update-manifest.py --verify "$U/latest-2.json"
  python3 scripts/release/sign-update-manifest.py --verify "$U/latest.json"
  cp "$D/SHA256SUMS" website/office.hasontech.vn/tai/SHA256SUMS
  git rm -r -q "$U/1.0.1-draft"
  ```
  Chạy thử (11/11, 20:2x) trên bốn tệp giả đúng tên trong thư mục tạm với `--site-dir` riêng: cả `latest-2.json` và `latest.json` khớp bản nháp; chưa ký gì.
- [ ] Đối chiếu chỉ được khác ở `sha256`/`size`. `installers.windows` có mặt vì `upgrade-from-beta4`/`upgrade-from-beta5` đạt; nếu bước 0 không đạt thì bỏ tệp `.msi` khỏi `--assets-dir` và dòng của nó khỏi bản sao `SHA256SUMS` khi tạo.
- [ ] `python3 scripts/release/sign-update-manifest.py --verify <tệp>` PASS cho `latest.json` và `latest-2.json` (stable=1.0.1).
- [ ] Chép `SHA256SUMS` của bản phát hành vào `website/office.hasontech.vn/tai/SHA256SUMS`.
- [ ] Xóa mục "Bản nháp nguồn cập nhật 1.0.1" khỏi README website.
- [x] Hướng dẫn đã đồng bộ: `python3 scripts/sync-help.py --ref ed3f800 --version 1.0.1` (trong `website/office.hasontech.vn`, commit e2e845e). **Không** chạy lại với `--ref v1.0.1`/9da89af: làm vậy xóa các sửa ở `bat-dau` và `giao-dien` (xem đầu tệp).
- [ ] Commit các thay đổi trên nhánh website sẽ deploy (`release/1.0.1-final`; phần ngày, thẻ, hướng dẫn đã commit ở e2e845e, 62304ee).

## 5. Deploy website (phiên quản lý website, khi anh duyệt)

- [ ] Thứ tự: `.htaccess`, `config.js`, `index.html`, `diem-moi/`, `huong-dan/`, `sitemap.xml`, `tai/SHA256SUMS` trước; `update/latest.json(.sig)` và `update/latest-2.json(.sig)` **sau cùng**, chỉ khi bước 3 đã đạt.
- [ ] Không deploy `update/1.0.1-draft/` (đã xóa ở bước 4; `.htaccess` cũng chặn).

## 6. Kiểm tra sau deploy

- [ ] HEAD `/tai/windows`, `/tai/macos-arm`, `/tai/macos-intel`, `/tai/linux` trả 302 tới `/tai/1.0.1/HSTOffice_1.0.1_*`; HEAD đích trả 200.
- [ ] `/tai/sha256` trả `SHA256SUMS` của 1.0.1.
- [ ] Tải `update/latest.json`, `update/latest-2.json` và `.sig` từ site về thư mục tạm, chạy `sign-update-manifest.py --verify` trên bản tải về: PASS, stable=1.0.1.
- [ ] Trang chủ hiện "Bản chính thức · v1.0.1", không còn lưu ý gỡ bản cũ; `/diem-moi/#v1.0.1` là bản hiện hành, có nút tải; `/huong-dan/` ghi phiên bản 1.0.1.

## 7. Thử cập nhật sau khi phát hành

- [ ] macOS: bản beta 5 trong /Applications → **Cập nhật ngay** → 1.0.1 (hộp Giới thiệu).
- [ ] Windows: bản beta 5 → **Cập nhật ngay** → 1.0.1. Đây là lần đầu nguồn cập nhật có `installers.windows`.
- [ ] Linux: bản beta 5 (.deb) → 1.0.1.
- [ ] Bản thử 1.0.0 (kênh stable) được báo có 1.0.1.

## 8. Nếu có sự cố

- Cập nhật Windows hỏng: tạo lại nguồn cập nhật không có `.msi` (như bước 4), ký, deploy lại; người dùng Windows chỉ được báo có bản mới.
- Hỏng rộng hơn: deploy lại cặp nguồn cập nhật đã ký trước đó (`git show <commit trước>:website/office.hasontech.vn/update/latest.json` và `.sig`, tương tự `latest-2.json`). Bộ cài giữ nguyên. Website khôi phục từ bản sao lưu của remote-5f. Sửa tiếp bằng 1.0.2.

## 9. Dọn dẹp

- [ ] Khi bước 7 đạt: remote-5f xóa `tai/1.0.0-beta.5/` trên hosting (hoặc chuyển vào kho lưu trữ VPS 239 như phase 07); HEAD một tệp beta 5 trả 404.
- [ ] Merge các commit phát hành (`release/1.0.1-final`) vào `main`; các sửa trợ giúp F1 (bat-dau, giao-dien) vào bản build 1.0.2.
- [ ] Bản phát hành GitHub: anh quyết định giữ nháp hay công khai; dù thế nào cũng không đưa link GitHub cho người dùng.
- [ ] Cập nhật mục Status của `plan.md`.

## Kết quả (12/11/2026)

- 05:59 Linux 43060587987 xanh ở 15b5bea. 06:00 `release.yml` run 43116349243 xanh: bản nháp v1.0.1 (prerelease=false) có đủ 5 tệp; tải về `sha256sum -c` 4 OK.
- 06:07 remote-5f: sao lưu, đưa 5 tệp vào `tai/1.0.1/`, `sha256sum -c` trên hosting OK, HEAD 200 đúng kích thước.
- Nguồn cập nhật tạo lại, khớp bản nháp, ký, `--verify` PASS; commit 24bcb52 trên `release/1.0.1-final`.
- 06:10 remote-5f deploy website (sao lưu trước), feed đưa lên sau cùng. Kiểm của S0: 4 link `/tai/*` 302 → 1.0.1; `/tai/sha256` khớp; feed tải từ site PASS (stable=1.0.1); trang chủ, `/huong-dan/` ghi 1.0.1.
- Bước 7 (thay cho bấm tay trên từng hệ): logic cập nhật của ứng dụng trên feed thật báo beta.4/beta.5/1.0.0 → 1.0.1, 1.0.1 không báo; `update_download.download` tải cả 4 bộ cài từ site, kiểm sha256/size đạt. MSI đã qua upgrade-from-beta4/beta5 (windows-smoke 43090497289) và nâng cấp thật 1.0.0 → 1.0.1 trên HST4. Chưa bấm "Cập nhật ngay" thật trên macOS/Linux.
- 06:13 remote-5f lưu trữ beta.5 vào /root/hst-office-archive/1.0.0-beta.5/ (sha256 khớp), xóa khỏi hosting (HEAD 404). Quota ~1,6/4 GB.
- `release/1.0.1-final` merge vào `main` (7055a21); unit OK, check-workflows, check-doc-links OK.
- Còn lại: anh quyết định công khai bản phát hành GitHub (đang nháp, chưa có tag `v1.0.1`).
