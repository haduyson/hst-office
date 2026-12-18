# Quy trình phát hành HST Office 1.0.5 (runbook)

Soạn 05/12/2026 khoảng 01:00 (Asia/Saigon), chỉ đọc. Dựa trên cách 1.0.3 và 1.0.4 đã phát hành: plan `plans/261121-0550-hst-office-1-0-4/plan.md` dòng 148–162, các commit `30a991b6`, `a5e28a9c`, `2e3b2990`, `16ec56ab`, `ae26381c`, `cba3a8c1`, `18f54b5f`, cùng `docs/RELEASE_CHECKLIST.md`, `docs/UPDATE_CHECK.md` và các workflow.

**Kết luận:** quy trình chạy được ngay khi chủ dự án cho phép. Phiên office có đủ công cụ và quyền cho mọi bước kỹ thuật: tài khoản GitHub `haduyson` quyền ADMIN, khóa ký manifest có trên máy này, CI đã có secret ký. Còn ba chỗ chặn:
1. **Chưa có xác nhận trên máy Windows thật cho rc cuối `bd992f26`**: lỗi f, lưu mẫu .dotx/.xltx/.potx.
2. **Ghi chú phát hành cuối chưa vào main.** `release.yml` đọc `docs/releases/v1.0.5.md` từ main, nên phải gộp nhánh notes trước khi tạo release.
3. **Công khai release, tạo tag và đăng manifest phải do chủ dự án quyết.** Memory ghi: "do not start a GitHub release build or signing without the owner". Câu "xong hết là phát hành" có tính là lệnh cho phép hay không thì phiên điều phối phải tự quyết; xem câu hỏi 1.

---

## 1. Điều kiện đầu (đo lúc 01:00 ngày 05/12, sau `git fetch`)

| Mục | Trạng thái | Nguồn |
|---|---|---|
| rc SHA cuối | `origin/rc/1.0.5-test` = **`bd992f26d19c6403990711d2610b3159f217e3e7`** (04/12 23:19) | `git log -1 origin/rc/1.0.5-test` |
| rc đi trước main | **295 commit** (`git log origin/main..origin/rc/1.0.5-test --oneline \| wc -l`) | |
| main đi trước rc | 6 commit: ghi chú 1.0.5 bản đầu, thẻ "Sắp phát hành", ví dụ chữ "chẵn" (`7cc9ce7e`…`332596c2`) | `git log origin/rc/1.0.5-test..origin/main` |
| Xung đột rc ↔ main | **Không**. `git merge-tree --write-tree --name-only origin/main origin/rc/1.0.5-test` chỉ in ra tree | |
| Xung đột rc ↔ nhánh notes cuối | **Không**: merge-tree sạch. 12 tệp hai bên cùng sửa (ảnh Edge, `cai-dat`, PRIVACY…) nhưng nội dung trùng | |
| Kiểm ở rc cuối | Unit test 3603, 0 FAIL. 629 patch áp với fuzz 0. MSI, deb và macOS (run 47378987422) đều build được. Có 2 test Linux trượt, cả hai đã biết từ trước (`testExportFitToPage_Tdf103516`, `testSavedTemplateIsListed`) | `plans/reports/fullstack-261205-0000-rc-final4-merge.md` |
| Kiểm máy thật | rc3: Linux đạt hết. Windows HST4: G, M, N đạt; **F chưa đạt** ở mẫu OOXML. rc4 (`bd992f26`) có bản sửa F (`fix/template-save-ooxml-ext-1.0.5`) và nút Xuất PDF thẳng, **nhưng chưa chạy trên máy thật** | `tester-261204-2000-rc3-f-g-m.md`, báo cáo rc4 mục Cảnh báo |
| VERSION trên rc | `1.0.5`. `release.json` = **`1.0.5-beta.1`** (commit `74dc38ef`). README dòng 35 vẫn ghi `1.0.4` | `git show origin/rc/1.0.5-test:…` |
| Linux/Windows CI trên rc | **Chưa chạy lần nào**: các bản thử 1.0.5 build ở máy nội bộ. Run CI gần nhất là của 1.0.4 (`af721b12`, 23/11). Chỉ macOS đã chạy CI trên rc | `gh run list --workflow desktop-{linux,windows}.yml` |

**Các nhánh chưa vào rc hoặc main:**

| Nhánh | Chưa có trong main | Chưa có trong rc | Ghi chú |
|---|---|---|---|
| `docs/release-notes-final-1.0.5` @ `1e1ea7c6` | **6** | 12 | Ghi chú cuối, Quyền riêng tư, hướng dẫn Edge, sitemap, `docs/PERFORMANCE_LARGE_FILES.md`. **Web đang chạy trùng byte với nhánh này** ở `quyen-rieng-tu/`, `cai-dat/` và `sitemap.xml` (remote-f2 triển khai 04/12 16:12). Riêng `diem-moi/` trên web vẫn trùng `origin/main`, tức là giữ lại chưa đăng. Web và main đang lệch nhau, nên **phải gộp nhánh này vào main**. |
| `docs/release-notes-1.0.5`, `docs/chan-example-notes-1.0.5`, `website/release-notes-1.0.5` | 0 | 1–5 | Đã gộp main |
| `docs/chan-example-help-1.0.5` | 209 | 0 | Đã nằm trong rc; vào main cùng rc |
| `fix/xlsx-open-recalc-progress-1.0.5` | — | 1 (`6e2f0091`) | Báo cáo `fullstack-261204-1300-rc-final2-merge.md` dòng 21 ghi nội dung của nhánh đã vào rc qua nhánh 7. Commit lẻ còn lại có vẻ đã bị thay thế; cần xác nhận (câu hỏi 4). |
| `fix/*-1.0.5-red` (3 nhánh) | — | 4 mỗi nhánh | Nhánh test "đỏ", cố ý không gộp |
| `ci/macos-intel-probe-1.0.5` | — | 1 | Theo quyết định của chủ dự án: gộp **sau khi** phát hành |

**Working tree `/home/office`** (nêu để biết, không thao tác):
- Đang ở `main` local `18f54b5f`, chậm 14 commit so với `origin/main`.
- `docs/BACKLOG.md` có thay đổi chưa commit, mà rc cũng sửa tệp này.
- Có 371 tệp untracked, trong đó **34 tệp trùng đường dẫn với tệp rc/notes/main thêm mới** (`plans/reports/assets/hst-pdf-images-pages/*`, `plans/reports/fullstack-261202-1315-hst-pdf-images-pages*.md`).
- Gộp ngay trong `/home/office` sẽ báo lỗi "untracked … would be overwritten" và xung đột BACKLOG. **Vì vậy phải gộp trong worktree riêng `/home/wt/release-105`.**

## 2. Các bước và lệnh

Đặt biến dùng chung:

```bash
RC=bd992f26d19c6403990711d2610b3159f217e3e7
W=/home/wt/release-105
D=/data/hst-release/1.0.5      # /data còn ~25 GiB; bộ tệp cài ~1,6 GiB
```

### B0. Cổng vào (chưa đạt thì dừng)

1. Tester kiểm F trên MSI rc4 `q261204-234220-aa33` (`/data/hst-build-queue/out/q261204-234220-aa33/HSTOffice_1.0.5-beta.1_Win_x86-64_en-US_vi.msi`, SHA `0da315da…f1`), chạy trên **HST5 hoặc HST3**: Lưu thành .dotx/.xltx/.potx, mẫu hiện trong "Mẫu của tôi", Xuất PDF thẳng chỉ xuất trang tính đang chọn. Có thể kiểm tiếp trên MSI của CI ở B4.
2. `git fetch origin && git rev-parse origin/rc/1.0.5-test` phải ra `$RC`. Nếu khác, nghĩa là có phiên đã gộp thêm: đọc báo cáo gộp mới rồi đặt lại `RC`.
3. Chủ dự án đồng ý gộp vào main. Đây là bước đầu tiên không thể rút lại.

### B1. Gộp vào main trong worktree sạch (~10 phút)

Theo kiểu 1.0.4 (`af721b12`, `70907cea`): merge commit `--no-ff`, không squash, không rebase.

```bash
git -C /home/office fetch origin
git -C /home/office worktree add --detach $W origin/main
cd $W
git merge --no-ff $RC -m "Merge rc/1.0.5-test ($(git rev-parse --short $RC)) into main: HST Office 1.0.5"
git merge --no-ff origin/docs/release-notes-final-1.0.5 \
  -m "Merge docs/release-notes-final-1.0.5 into main: final 1.0.5 notes, hang diagnostics on the privacy page, Edge keep-file steps in the install guide"
git status --short          # phải rỗng, không có xung đột
cat VERSION                 # 1.0.5
grep '"release"' data/hst/release.json   # "1.0.5-beta.1", sẽ sửa ở B2
```

Nếu lần gộp thứ hai xung đột, chỉ có thể ở 12 tệp web/docs nêu trên. Khi đó lấy bản của nhánh notes, vì đó là bản đang chạy trên web, rồi kiểm `sha256sum` khớp bảng trong `plans/reports/docs-261204-1330-web-deploy-list.md`.

### B2. Nâng phiên bản (~10 phút; theo mẫu `a5e28a9c` / `30a991b6`)

`VERSION` đã là 1.0.5 nhờ rc. Commit này sửa `release.json` và README dòng 35.

```bash
sed -i 's/"release": "1.0.5-beta.1"/"release": "1.0.5"/' data/hst/release.json
sed -i '35s/hiện `1\.0\.4`/hiện `1.0.5`/g' README.md
git diff --stat             # 2 tệp, mỗi tệp 1 dòng
python3 -m unittest tests.unit.test_hst_version tests.unit.test_hst_version_cmdline tests.unit.test_hst_version_everywhere -v 2>&1 | tail -3
# chạy từ $W; nếu tên module khác thì dùng: python3 -m unittest discover -s tests/unit -p 'test_hst_version*.py'
git commit -am "build(release): 1.0.5 product version (VERSION, release.json)" -m "Packages, installers, the About box, the generated version header and the extension stamp read 1.0.5. The MSI keeps HST's permanent UpgradeCode with ProductVersion 1.0.5.10000, so 1.0.4 is upgraded in place. The published update manifests keep 1.0.4 until the release."
git merge-base --is-ancestor origin/main HEAD && git push origin HEAD:main    # fast-forward, không force
SHA=$(git rev-parse HEAD); echo $SHA
```

README dòng 9 vẫn ghi "Bản chính thức: HST Office 1.0.3". Lần 1.0.4 không sửa dòng này. Có sửa lần này hay không xem câu hỏi 5.

### B3. Chạy ba build phát hành trên main (đồng thời)

```bash
gh workflow run desktop-linux.yml   --ref main -f mode=full
gh workflow run desktop-windows.yml --ref main -f mode=full    # mặc định là preflight, phải ghi rõ full
gh workflow run desktop-macos.yml   --ref main -f mode=full    # mặc định là preflight
sleep 20
for w in linux windows macos; do gh run list --workflow desktop-$w.yml --branch main -L 1 \
  --json databaseId,headSha,status --jq '.[]|"\(.databaseId) \(.headSha) \(.status)"'; done
# headSha phải bằng $SHA. Ghi lại LIN, WIN, MAC
gh run watch $WIN --exit-status   # chạy nền cho từng run
```

- **Ký:** Linux chạy job `sign` trong environment `linux-signing`, gồm secret `HST_LINUX_GPG_PRIVATE_KEY`, `HST_LINUX_GPG_PASSPHRASE` và biến `HST_LINUX_GPG_FINGERPRINT`, không có reviewer. macOS chạy job `sign` trong `macos-signing`, gồm `MACOS_DEVELOPER_ID_P12_BASE64/_PASSWORD`, `MACOS_SIGNING_IDENTITY`, `APPLE_TEAM_ID`, `APPLE_API_KEY_P8_BASE64/_ID/_ISSUER_ID`. Environment này chỉ chấp nhận nhánh `main`, không có reviewer, và sẽ notarize rồi staple. **Windows MSI không ký Authenticode**: workflow không có secret ký, giống 1.0.4.
- **Thời gian thực đo ở 1.0.4 (run 23/11):** macOS khoảng 1 giờ 28 phút (arm64 44 phút, x86_64 75 phút, ký 13 phút). Linux khoảng 2 giờ 33 phút (ký 2 phút). Windows khoảng **3 giờ 21 phút**. Cả lượt mất khoảng 3,5 giờ.
- Gửi số run macOS `$MAC` cho phiên Mac ngay khi có (memory `project-release-build-locations`).

### B4. Kiểm artifact (~30 phút, chủ yếu là thời gian tải)

```bash
mkdir -p $D/ci && cd $D/ci
gh run download $WIN -n hst-office-windows-msi-$WIN          -D win
gh run download $LIN -n hst-office-linux-deb-signed-$LIN     -D linux
gh run download $MAC -n hst-office-macos-arm64-dmg-signed-$MAC  -D mac-arm64
gh run download $MAC -n hst-office-macos-x86_64-dmg-signed-$MAC -D mac-x86_64
for d in win linux mac-arm64 mac-x86_64; do (cd $d && sha256sum -c SHA256SUMS) || echo "FAIL $d"; done
ls -l */HSTOffice_1.0.5_*      # phải có: _Win_x86-64_en-US_vi.msi, _Linux_x86-64.{deb,rpm,AppImage,AppImage.asc,SHA256SUMS,SHA256SUMS.asc}, _macOS_arm64.dmg, _macOS_x86_64.dmg
ls */ | grep -E 'beta|1\.0\.4' && echo "SAI NHÃN"   # không được có dòng nào
cd $W
python3 scripts/check-msi-upgrade.py --msi $D/ci/win/HSTOffice_1.0.5_Win_x86-64_en-US_vi.msi
python3 scripts/check-msi-no-cli.py  --msi $D/ci/win/HSTOffice_1.0.5_Win_x86-64_en-US_vi.msi
msiinfo export $D/ci/win/HSTOffice_1.0.5_Win_x86-64_en-US_vi.msi Property | grep -E 'ProductVersion|UpgradeCode'   # 1.0.5.10000
bash scripts/release/check-linux-signed-set.sh $D/ci/linux    # rpm -K "digests signatures OK", .asc, khóa công khai đúng
```

So với 1.0.4, release 1.0.4 có 11 tệp: msi, deb, rpm, AppImage, AppImage.asc, Linux SHA256SUMS và .asc, 2 dmg, `RPM-GPG-KEY-hasontech`, SHA256SUMS.

Smoke trên gói cuối, chạy song song:
- Windows trên **HST5/HST3**: cài đè 1.0.4, About ghi 1.0.5, mục F, Start Center → Bảng tính, rê chuột, cuộn. Bài học từ 1.0.4 dòng 151: khởi động như người dùng, không dùng `--nodefault`.
- Linux trên VM103: cài `.deb`, About, Start Center → Calc.
- macOS: phiên Mac tải dmg đã ký, chạy `xcrun stapler validate <dmg>`, `spctl -a -vvv -t open --context context:primary-signature <dmg>`, rồi mở app (Gatekeeper không chặn). Chủ dự án tự thử danh sách lỗi Mac.

### B5. Tạo release nháp (~5 phút)

Mẫu là run `45245967745` của 1.0.4: nháp, chưa có tag.

```bash
gh workflow run release.yml --ref main -f tag=v1.0.5 -f platforms="windows linux macos" -f commit=$SHA \
  -f windows_run_id=$WIN -f linux_run_id=$LIN -f macos_run_id=$MAC \
  -f prerelease=false -f draft=true -f append=false
gh run list --workflow release.yml -L 1      # chờ success, khoảng 2 phút
mkdir -p $D/rel && gh release download v1.0.5 -D $D/rel
(cd $D/rel && sha256sum -c SHA256SUMS)
cat $D/ci/*/SHA256SUMS | sort -k2 | diff - <(sort -k2 $D/rel/SHA256SUMS)   # chỉ chấp nhận khác ở các dòng tệp phụ, không khác mã
gh release view v1.0.5 --json isDraft,assets --jq '.isDraft, (.assets[]|"\(.name) \(.size)")'
```

Workflow kiểm `docs/releases/v1.0.5.md` trên main. Nếu chưa gộp nhánh notes thì bước này fail, đúng như lỗi đã gặp với run `45129266466` của 1.0.4.

### B6. Công khai release và tạo tag v1.0.5 (cần chủ dự án duyệt)

```bash
gh release edit v1.0.5 --draft=false --latest     # tag v1.0.5 được tạo tại $SHA ở bước này
git -C $W fetch --tags origin && git -C $W rev-parse 'v1.0.5^{commit}'   # phải bằng $SHA
```

Không chạy `git tag` riêng, vì 1.0.4 cũng để GitHub tạo tag lúc công khai. Không đưa link github.com cho người dùng.

### B7. Website, do remote-f2 làm (theo 4 commit của 1.0.4, ~30–60 phút)

Phiên office gửi tin ở mục 5. remote-f2 làm trên nhánh `website/release-1.0.5` tách từ main, theo đúng thứ tự sau:
1. Tải tệp về `public_html/tai/1.0.5/` (từ release đã công khai, hoặc `gh release download v1.0.5`), chạy `sha256sum -c`, cập nhật `tai/SHA256SUMS`.
2. Sửa `.htaccess` 6 dòng RewriteRule (`windows`, `macos-arm`, `macos-intel`, `linux`, `linux-rpm`, `linux-appimage`) và `config.js` (`version: "1.0.5"`, `tag: "v1.0.5"`, `linuxArchive`). Commit mẫu: `2e3b2990`.
3. Kiểm bằng HEAD, không dùng GET:
   ```bash
   for p in windows macos-arm macos-intel linux linux-rpm linux-appimage sha256; do
     echo "$p: $(curl -sI https://office.hasontech.vn/tai/$p | grep -iE '^(HTTP|location)' | tr -d '\r' | tr '\n' ' ')"; done
   curl -sI https://office.hasontech.vn/tai/1.0.5/HSTOffice_1.0.5_Win_x86-64_en-US_vi.msi | grep -iE '^(HTTP|content-length)'   # 200, size khớp
   ```
4. Trang (commit mẫu `ae26381c`):
   - `diem-moi/index.html`: thẻ `#v1.0.5` đổi `is-upcoming` thành `is-current`, `badge-soon` "Sắp phát hành" thành `badge-current` "Bản hiện hành" kèm `Phát hành <time datetime="2026-12-0X">0X/12/2026</time>`, thêm khối `release-downloads` 6 nút `/tai/*`, sửa dòng "Từ 1.0.4…". Thẻ `#v1.0.4` chuyển sang `is-past` dạng `<details>`.
   - `index.html`: dòng hero `#hero-release-note` đổi `href="/diem-moi/#v1.0.5"`, cùng `data-release-tag` và `.release-highlight`.
   - `cd website/office.hasontech.vn && python3 scripts/build-install-guide.py`: dựng lại `cai-dat/` và `cai-dat/go-loi/` với tên bộ cài 1.0.5 lấy từ `config.js` (cần Pillow).
   - `sitemap.xml`: cập nhật lastmod của `/`, `/diem-moi/`, `/cai-dat/`.
5. Hướng dẫn sử dụng (commit mẫu `cba3a8c1`): `python3 scripts/sync-help.py --ref v1.0.5`, cần tag đã có từ B6.
6. **Manifest, làm cuối cùng và đăng một lần:**
   ```bash
   python3 scripts/release/generate-update-manifest.py --tag v1.0.5 --sums $D/rel/SHA256SUMS --assets-dir $D/rel \
     --date 2026-12-0X --channel stable --notes https://office.hasontech.vn/diem-moi/#v1.0.5
   for f in latest latest-2 latest-3; do python3 scripts/release/sign-update-manifest.py website/office.hasontech.vn/update/$f.json; done
   for f in latest latest-2 latest-3; do python3 scripts/release/sign-update-manifest.py --verify website/office.hasontech.vn/update/$f.json; done
   ```
   - Nếu không truyền `--notes`, mặc định là `/#tai-ve`. Manifest 1.0.4 dùng `/diem-moi/#v1.0.4`, nên truyền như trên.
   - `latest-2.json` không có installer Windows (`LEGACY_NO_INSTALL`).
   - Khóa ký: `/root/.config/hst-office/update-signing-ed25519.key`, **có trên máy này**, quyền 600. Script tự kiểm bằng khóa công khai `sha256:2c4e3541…`.
   - **Chưa rõ remote-f2 có khóa này không.** Năm 1.0.4 ghi "remote-f2 … ký manifest per-OS", nhưng không ghi khóa nằm ở đâu. Đề xuất: phiên office sinh và ký trong `$W`, commit 6 tệp `update/*`, gửi cho remote-f2 chỉ để tải lên `public_html/update/` (cả `.json` lẫn `.sig` cùng lượt).
7. Kiểm manifest trên web:
   ```bash
   mkdir -p $D/live && cd $D/live
   for f in latest latest-2 latest-3; do curl -s -o $f.json https://office.hasontech.vn/update/$f.json; curl -s -o $f.json.sig https://office.hasontech.vn/update/$f.json.sig;
     cmp $f.json $W/website/office.hasontech.vn/update/$f.json && cmp $f.json.sig $W/website/office.hasontech.vn/update/$f.json.sig && echo "$f OK"; done
   python3 -c "import json;d=json.load(open('latest-3.json'));s=d['channels']['stable'];print(s['version'],s['date'])"   # 1.0.5
   ```
8. Gộp `website/release-1.0.5` vào main bằng `--no-ff` (mẫu `18f54b5f`).

### B8. Sau phát hành

- Gộp `ci/macos-intel-probe-1.0.5` vào main (đã được chủ dự án đồng ý).
- Có thể chạy thêm `windows-smoke.yml -f release_tag=v1.0.5`.
- Dọn dẹp: `git -C /home/office worktree remove $W`, giữ `$D` tới khi chủ dự án cho xóa.
- Cập nhật plan 1.0.5 và memory.

## 3. Quyền và nhân sự (kiểm chỉ đọc lúc 01:00 ngày 05/12)

| Cần gì | Kết quả kiểm | Lệnh |
|---|---|---|
| Tài khoản GitHub chủ dự án | `gh` đăng nhập `haduyson` (tài khoản chủ dự án), scopes `repo, workflow, read:org, gist`, **viewerPermission ADMIN** | `gh auth status \| grep -i scopes`, `gh repo view --json viewerPermission` |
| Environment ký | `linux-signing`: không có protection rule. `macos-signing`: chỉ có `branch_policy` = `main`, **không có reviewer**, nên dispatch trên main sẽ tự ký | `gh api repos/haduyson/hst-office/environments` |
| Secret ký (chỉ xem tên) | Đủ các secret và biến nêu ở B3 | `gh api …/environments/<env>/secrets --jq '.secrets[].name'` |
| Workflow | Release, Desktop Linux, Desktop macOS, Desktop Windows trial đều active | `gh workflow list` |
| Release gần nhất | 3 run release.yml ngày 23/11 (2 success, 1 fail vì thiếu notes). v1.0.4 Latest, tạo nháp 15:44Z, công khai 23:43Z | `gh run list --workflow release.yml -L 3`, `gh release list` |
| Khóa ký manifest | Có, `/root/.config/hst-office/update-signing-ed25519.key` (600) | `stat -c %a` (không đọc nội dung) |
| Khóa GPG Linux cục bộ | Có, `/root/.config/hst-office/linux-signing-gnupg` (700). Bản phát hành dùng secret CI, không dùng khóa này | |
| Triển khai web office.hasontech.vn | **Phiên office không có đường vào**: `~/.ssh/config` không có alias cho máy chủ của office.hasontech.vn (`/domains/office.hasontech.vn/public_html`, user `hasontech`). **Chỉ remote-f2 làm được** | |
| Ký Authenticode Windows | Không có trong CI. Theo SIGN-01 trong `docs/CI.md:76`, việc này thuộc chủ dự án | |

Những bước phụ thuộc người:
- Chủ dự án duyệt **B0.3** (gộp main), **B6** (công khai) và **B7.6** (đăng manifest).
- Phiên Mac kiểm notarization trên máy thật.
- Tester kiểm Windows trên HST5/HST3.
- remote-f2 triển khai web và manifest.

## 4. Rủi ro, điểm dừng, gỡ lui

| Bước | Thu hồi được không | Cách gỡ lui |
|---|---|---|
| B1–B2 đẩy main | **Không xóa được lịch sử** (không force-push). Chưa ảnh hưởng người dùng | `git revert -m 1 <merge>` và revert commit bump. Làm được bất cứ lúc nào trước B6 |
| B3–B5 build, release nháp | Được | Hủy run (`gh run cancel`). Xóa nháp: `gh release delete v1.0.5 --yes`; nháp chưa có tag nên không cần xóa tag |
| **B6 công khai và tag** | **Không** về mặt thực tế: tag và tệp đã công khai, có thể đã có người tải | Chỉ trước B7: `gh release edit v1.0.5 --draft=true`. Không xóa tag. Nếu có lỗi thì làm 1.0.6 |
| B7.1–7.3 `/tai/*` | Được trong vài phút | Khôi phục `.htaccess`/`config.js` từ backup của remote-f2 hoặc từ `18f54b5f`. Tệp `tai/1.0.5/` để nguyên |
| B7.4–7.5 trang | Được | Khôi phục bản sao lưu |
| **B7.6 manifest** | **Không thu hồi được với máy đã kiểm tra.** Máy 1.0.0 trở lên sẽ thấy 1.0.5 trong khoảng 5 phút (cache max-age=300, ứng dụng kiểm mỗi 24 giờ) và có thể bấm "Cập nhật ngay" | Đăng lại 6 tệp `update/*` của `18f54b5f` (đã ký, báo 1.0.4) để chặn các máy kiểm sau đó. Máy đã cài 1.0.5 thì giữ nguyên |

**Dừng và hỏi chủ dự án khi gặp một trong các trường hợp sau:**
- Test cuối F/G/M hoặc smoke trên HST5/HST3/VM103 FAIL.
- Build fail không do hạ tầng.
- Job `sign` macOS hoặc Linux skipped/failed, gồm cả notarize bị từ chối hay `stapler validate` lỗi.
- `sha256sum -c` lỗi, hoặc mã trong release khác mã artifact.
- Tên tệp còn `beta` hoặc `1.0.4`.
- `check-msi-upgrade.py` / `check-msi-no-cli.py` / `check-linux-signed-set.sh` báo lỗi.
- `ProductVersion` khác 1.0.5.10000.
- `sign-update-manifest.py --verify` FAIL.
- Có xung đột ngoài 12 tệp đã nêu ở B1.
- rc có commit mới sau `bd992f26`.
- Gặp lỗi hạ tầng hai lần liên tiếp (ví dụ đĩa `/data` dưới 17 GiB).

## 5. Các phiên cần phối hợp và nội dung tin nhắn

- **remote-f2 (web):** gửi sau B6. Tin gồm:
  - "Phát hành HST Office 1.0.5: tag v1.0.5, commit `<SHA>`, release <URL>".
  - Bảng 11 tệp kèm kích thước và SHA256, lấy từ `gh release view v1.0.5 --json assets` và `SHA256SUMS`.
  - Ngày phát hành.
  - Các bước B7.1–7.5 và 7.7–7.8, kèm "sao lưu trước khi chép".
  - Ghi rõ: **chưa đăng manifest** tới khi phiên office gửi 6 tệp `update/*` đã ký kèm SHA, và chỉ đăng sau khi `/tai/*` đã kiểm bằng HEAD đạt.
  - Hỏi thêm: bộ đếm trên máy chủ web (.239) hiện có `HOLD_VERSIONS` lọc `1.0.5*` không. Nếu có thì đặt `None` vào ngày phát hành, như đã làm cho 1.0.3 (memory dòng 430).
- **Phiên Mac:** gửi ngay sau B3. Tin gồm số run macOS `<MAC>`, tên artifact `hst-office-macos-arm64-dmg-signed-<MAC>` (và x86_64), và yêu cầu kiểm `stapler validate`, `spctl`, mở app, rồi báo PASS/FAIL. Chủ dự án tự thử danh sách lỗi Mac.
- **hst-office-ba:** tin báo "main đóng băng từ <giờ> tới khi phát hành 1.0.5 xong, không đẩy main. HST3/HST5 dành cho kiểm phát hành". hst-office-ba từng được dùng HST3 qua đêm (memory dòng 451).
- **Tester (Windows HST5/HST3, Linux VM103):** giao ở B0.1 và B4.
- **Chủ dự án (Telegram):** xin duyệt tại B0.3, B6 và B7.6, kèm bằng chứng của từng cổng.

## 6. Ước lượng thời gian

| Bước | Thời gian |
|---|---|
| B0 kiểm F trên máy thật | 45–60 phút (có thể làm song song B3 trên MSI của CI) |
| B1 + B2 | 20 phút |
| B3 build CI | ~3,5 giờ, Windows là đường găng. macOS xong sau ~1,5 giờ |
| B4 kiểm artifact + smoke | 30 phút tải và kiểm, 45–60 phút smoke (Windows ~1 giờ) |
| B5 nháp | 10 phút |
| B6 | Chờ chủ dự án; thao tác 2 phút |
| B7 web + manifest | 30–60 phút (1.0.4: từ lúc giao đến lúc xong khoảng 5–30 phút) |
| **Tổng (không tính thời gian chờ duyệt)** | **~5–6 giờ** từ lúc được phép gộp main |

---

Status: DONE_WITH_CONCERNS
Tóm tắt: Runbook gồm đủ lệnh cho từng bước, dựa trên cách 1.0.4 đã phát hành. Phiên office có quyền GitHub (ADMIN), khóa ký manifest và secret ký CI. Web chỉ remote-f2 triển khai được. Còn chặn: F chưa kiểm trên Windows thật ở rc `bd992f26`, nhánh notes cuối chưa vào main, chủ dự án chưa duyệt công khai và đăng manifest.

## Câu hỏi còn mở

1. "Xong hết là phát hành" có tính là chủ dự án duyệt B6 (công khai và tag) và B7.6 (manifest đưa bản cập nhật tới máy 1.0.4) không? Hay vẫn phải xin duyệt từng bước như 1.0.4 (24/11 06:5x: "Phát hành ngay cả 3")? Hỏi chủ dự án.
2. remote-f2 có khóa ký manifest không, hay phiên office ký rồi gửi? Hỏi remote-f2.
3. Bộ đếm trên .239 có đang lọc `1.0.5*` (HOLD_VERSIONS) không? Hỏi remote-f2.
4. Commit `6e2f0091` của `fix/xlsx-open-recalc-progress-1.0.5` không có trong rc. Đây là cố ý vì đã bị thay thế? Hỏi phiên đã gộp rc lần 2, hoặc đọc `fullstack-261204-1130-xlsx-recalc-match.md`.
5. Có sửa README dòng 9 (đang ghi "Bản chính thức: HST Office 1.0.3") khi bump không? Lần 1.0.4 không sửa dòng này.
6. Windows và Linux chưa từng build CI trên mã 1.0.5. Nếu CI fail vì lý do chỉ có trên runner, chủ dự án có chấp nhận lùi phát hành không, hay muốn dùng bản build nội bộ? Memory cho thấy chỉ chấp nhận bản build CI có ký.
