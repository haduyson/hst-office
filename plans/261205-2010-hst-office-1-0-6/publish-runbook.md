# Công khai HST Office 1.0.6 một lần, đủ ba hệ điều hành: runbook

Soạn 06/12/2026 (Asia/Saigon). Đây chỉ là bản soạn sẵn: chưa đăng gì, chưa chạy `release.yml`, chưa ký gì.
Quyết định của chủ dự án lúc 02:05 06/12 thay cho cách phát hành theo đợt: **phát hành một lần khi đủ Windows, Linux và macOS (arm64 và Intel)**. "Điểm mới" chuyển thẳng sang Bản hiện hành, và nguồn cập nhật báo 1.0.6 cùng lúc. Không quét VirusTotal. Không thêm ghi chú tạm vào mô tả release.
Quy trình dựa trên `docs/RELEASE_CHECKLIST.md` (mục "Đưa bản phát hành lên office.hasontech.vn"), runbook 1.0.5 (`plans/reports/planner-261205-0100-release-1-0-5-runbook.md`) và tin giao đợt 2 cho remote-c4 của 1.0.5 (`plans/reports/release-261205-wave2-instructions-for-remote-c4.md`).

**Ai làm gì:** phiên office chạy GitHub, tải, kiểm, ký và commit. **Chỉ phiên đăng web (remote-c4)** chép được lên máy chủ web (`/domains/office.hasontech.vn/public_html`, máy .239).
**Cổng vào:** CppUnit run 47553194306 không có lỗi nghiêm trọng; kiểm máy thật không còn mục HỎNG nghiêm trọng; chủ dự án đã thử tay dmg (lỗi toàn màn hình). Chủ dự án duyệt hai bước không thu hồi được: công khai release và tạo tag (bước 5), đăng manifest (bước 9).

## Nhánh web: `website/release-1.0.6` (worktree `/home/wt/106-website`)

**Đầu nhánh `86bda1d8` chính là trạng thái cuối để triển khai một lần.** Chỉ còn hai việc phải commit lên trên lúc chạy: `tai/SHA256SUMS` (bước 6) và, nếu ngày không phải 06/12, sửa ngày (bước 7). Commit để triển khai là đầu nhánh sau hai bước đó (`git -C $W rev-parse HEAD`). Manifest (bước 9) được commit sau cùng và chép riêng.

**Đã kiểm với site đang chạy (06/12, theo remote-c4):** `.htaccess` trên site trùng `website/release-1.0.5` @ `4b2216a9`, còn `diem-moi/` trên site là bản @ `25925aad` (đã bỏ dòng Kaspersky). Cả hai commit này đều là tổ tiên của `website/release-1.0.6` (đã kiểm bằng `git merge-base --is-ancestor`). Trên `origin/main`, `.htaccess` trùng từng byte với `4b2216a9` và `diem-moi/index.html` trùng với `25925aad`. Đầu nhánh không có chữ "Kaspersky" nào (`grep -ci kaspersky` = 0).

| Commit | Nội dung |
|---|---|
| `1f516b8e` | `update/*` = bộ manifest 1.0.5 đã ký đang chạy trên site (trùng từng byte theo mọi UA lúc 02:00 06/12). Đây là gốc để sinh manifest 1.0.6 và là bộ gỡ lui. Không cần chép lên máy chủ. |
| `21a8e5d3`, `3b51fad3` | Các trạng thái trung gian của cách phát hành theo đợt cũ. **Không dùng để triển khai**: commit sau đã thay toàn bộ, nên giữ trong lịch sử cũng không ảnh hưởng gì (vì không force push). |
| `8dc06d3a` | Sáu dòng `/tai/*` trong `.htaccess` trỏ tới `tai/1.0.6/`, chú thích "Bản hiện hành: v1.0.6"; `config.js` lên 1.0.6. Thẻ 1.0.6 trong `diem-moi/` là **Bản hiện hành, Phát hành 06/12/2026**, đủ nội dung (cả macOS) và đủ 6 nút; thẻ 1.0.5 thu gọn. Trang chủ: câu "in nhanh hơn trên Windows, HST Sheets in và xuất PDF như Excel" (đã duyệt). `cai-dat/` và `cai-dat/go-loi/` dựng lại bằng `build-install-guide.py`. Sitemap được cập nhật, README dòng 9 ghi 1.0.6. |
| `86bda1d8` | `sync-help.py --ref 75d08e61 --version 1.0.6`: 34 trang `huong-dan/*` và sitemap. |

## 0. Biến dùng chung

```bash
REL=75d08e61942365c8ef9dff00fa1bf390525478e0     # main, gộp rc/1.0.6
LIN=47554628004 WIN=47554638176 MAC=47554647936
D=/data/hst-release/1.0.6                          # /data còn ~24 GiB; bộ tệp ~2,3 GiB
W=/home/wt/106-website; S=$W/website/office.hasontech.vn
CHK=/home/office/plans/261205-2010-hst-office-1-0-6/check-bhxh-templates.sh
mkdir -p $D/{ci,rel,x}; export LC_ALL=C           # sort/join cùng một thứ tự
git -C $W fetch origin && git -C $W status -sb    # website/release-1.0.6, không lệch origin
```

## 1. Ba build đạt

```bash
for r in $LIN $WIN $MAC; do gh run view $r --json conclusion,headSha --jq '"\(.conclusion) \(.headSha)"'; done   # cả ba: success $REL
gh run view $MAC --json jobs --jq '.jobs[]|"\(.name) \(.conclusion)"'     # build và sign cho cả arm64 lẫn x86_64: success
```
Run macOS phải thành công trọn vẹn và có cả hai dmg đã ký: `release.yml` không nhận macOS nếu thiếu một trong hai.

## 2. Release nháp đủ ba hệ (chưa có tag, không công khai)

```bash
gh workflow run release.yml --ref main -f tag=v1.0.6 -f platforms="windows linux macos" -f commit=$REL \
  -f windows_run_id=$WIN -f linux_run_id=$LIN -f macos_run_id=$MAC -f prerelease=false -f draft=true -f append=false
sleep 15; gh run list --workflow release.yml -L 1      # chờ success (~3 phút)
gh release view v1.0.6 --json isDraft,assets --jq '.isDraft, (.assets[]|"\(.name) \(.size)")'
# true; 11 tệp như 1.0.4/1.0.5: msi, deb, rpm, AppImage, AppImage.asc, Linux SHA256SUMS + .asc, 2 dmg, RPM-GPG-KEY-hasontech, SHA256SUMS
```

## 3. Tải nháp, kiểm SHA256, đối chiếu artifact

```bash
gh release download v1.0.6 -D $D/rel --clobber
(cd $D/rel && sha256sum -c SHA256SUMS) && wc -l $D/rel/SHA256SUMS                  # 10 dòng
gh run download $WIN -n hst-office-windows-msi-$WIN               -D $D/ci/win
gh run download $LIN -n hst-office-linux-deb-signed-$LIN          -D $D/ci/linux
gh run download $MAC -n hst-office-macos-arm64-dmg-signed-$MAC    -D $D/ci/mac-arm64
gh run download $MAC -n hst-office-macos-x86_64-dmg-signed-$MAC   -D $D/ci/mac-x86_64
for d in win linux mac-arm64 mac-x86_64; do (cd $D/ci/$d && sha256sum -c SHA256SUMS) || echo "FAIL $d"; done
cat $D/ci/*/SHA256SUMS | sort -u -k2 | join -1 2 -2 2 - <(sort -k2 $D/rel/SHA256SUMS) | awk '$2!=$3{print "KHÁC",$1}'   # không in dòng nào
ls $D/rel | grep -E 'beta|1\.0\.5' && echo "SAI NHÃN"                                                                  # không in dòng nào
```

## 4. Kiểm gói

4.1. So 33 mẫu BHXH trong gói với `templates/bhxh/` ở `$REL`. Mỗi lệnh phải in "khớp 33/33, lỗi 0":
```bash
rm -rf $D/x/* && mkdir -p $D/x/msi && msiextract -C $D/x/msi $D/rel/HSTOffice_1.0.6_Win_x86-64_en-US_vi.msi >/dev/null && $CHK $W $REL $D/x/msi
dpkg-deb -x $D/rel/HSTOffice_1.0.6_Linux_x86-64.deb $D/x/deb && $CHK $W $REL $D/x/deb
mkdir $D/x/rpm && (cd $D/x/rpm && rpm2cpio $D/rel/HSTOffice_1.0.6_Linux_x86-64.rpm | cpio -idm --quiet) && $CHK $W $REL $D/x/rpm
rm -rf $D/x/*      # AppImage: lệnh unsquashfs ở đầu $CHK
```
Với dmg, phiên Mac mở từng tệp bằng `hdiutil attach -readonly -nobrowse -mountpoint /tmp/hst106 <dmg>` rồi chạy `find /tmp/hst106 -name 'bhxh-*.ot?' -exec shasum -a 256 {} + | sort -k2` và gửi kết quả về. Phiên office so với danh sách mã từ repo:
```bash
for f in $(git -C $W ls-tree --name-only $REL:templates/bhxh/ | grep -E '^bhxh-'); do echo "$(git -C $W show $REL:templates/bhxh/$f | sha256sum | cut -c1-64) $f"; done
```
Kết quả phải đủ 33 dòng, mã trùng nhau, cho cả arm64 lẫn x86_64.

4.2. Các kiểm tra khác:
```bash
cd $W
python3 scripts/check-msi-upgrade.py --msi $D/rel/HSTOffice_1.0.6_Win_x86-64_en-US_vi.msi
python3 scripts/check-msi-no-cli.py  --msi $D/rel/HSTOffice_1.0.6_Win_x86-64_en-US_vi.msi
msiinfo export $D/rel/HSTOffice_1.0.6_Win_x86-64_en-US_vi.msi Property | grep -E 'ProductVersion|UpgradeCode'   # 1.0.6.10000
bash scripts/release/check-linux-signed-set.sh $D/ci/linux
```
Phiên Mac chạy, cho cả hai dmg: `xcrun stapler validate <dmg>`, `spctl -a -vvv -t open --context context:primary-signature <dmg>`, mở app, About phải ghi 1.0.6.

## 5. Công khai release và tạo tag (chủ dự án duyệt; không thu hồi được)

```bash
gh release edit v1.0.6 --draft=false --latest
git -C $W fetch --tags origin && test "$(git -C $W rev-parse 'v1.0.6^{commit}')" = $REL && echo "tag OK"
```
Mô tả release giữ nguyên `docs/releases/v1.0.6.md`, không thêm ghi chú tạm.

## 6. `tai/SHA256SUMS` = SHA256SUMS của release

```bash
cd $W && cp $D/rel/SHA256SUMS $S/tai/SHA256SUMS && ! grep -q '1\.0\.5' $S/tai/SHA256SUMS && wc -l $S/tai/SHA256SUMS   # 10 dòng
git commit -m "feat(website): tai/SHA256SUMS is the HST Office 1.0.6 release checksum list" -- $S/tai/SHA256SUMS
```

## 7. Ngày phát hành và trang hướng dẫn

Nếu ngày phát hành khác 06/12/2026, sửa ngày rồi commit:
```bash
DAY=2026-12-07; DV=07/12/2026      # ví dụ
sed -i "s|<time datetime=\"2026-12-06\">06/12/2026</time>|<time datetime=\"$DAY\">$DV</time>|" $S/diem-moi/index.html
sed -i "s|\"dateModified\": \"2026-12-06\"|\"dateModified\": \"$DAY\"|" $S/index.html $S/diem-moi/index.html
sed -i "s|<lastmod>2026-12-06</lastmod>|<lastmod>$DAY</lastmod>|" $S/sitemap.xml
git -C $W commit -am "feat(website): HST Office 1.0.6 release date is $DV"
```
Kiểm trang hướng dẫn từ tag:
```bash
cd $S && python3 scripts/sync-help.py --ref v1.0.6 && git -C $W diff --stat
```
Chỉ được khác ngày (`dateModified`, `lastmod`). Nếu khác ở nội dung thì tag không nằm ở `$REL`: dừng lại. Nếu chỉ khác ngày thì commit, rồi push:
```bash
git -C $W push origin website/release-1.0.6        # không -f
DEPLOY=$(git -C $W rev-parse HEAD); echo $DEPLOY    # commit để triển khai
```

## 8. Triển khai web (remote-c4, sao lưu trước)

8.1. Chép 9 tệp của `$D/rel` (mọi tệp trừ `SHA256SUMS` và `RPM-GPG-KEY-hasontech`) vào `public_html/tai/1.0.6/`, rồi chạy `sha256sum -c --ignore-missing` bằng `SHA256SUMS` của release. Khóa RPM ở thư mục gốc `tai/`: chỉ thay khi mã khác dòng `RPM-GPG-KEY-hasontech` trong `tai/SHA256SUMS`.

8.2. Kiểm từng bộ cài bằng HEAD **trước** khi đổi `.htaccess`:
```bash
while read -r h f; do case $f in RPM-GPG-KEY*) continue;; esac
  echo "$f $(curl -sI https://office.hasontech.vn/tai/1.0.6/$f | grep -iE '^(HTTP|content-length)' | tr -d '\r' | tr '\n' ' ') local=$(stat -c %s $D/rel/$f)"
done < $D/rel/SHA256SUMS                       # 200 và content-length = local
```

8.3. Chép các tệp của `$DEPLOY` theo thứ tự sau: (1) `.htaccess`, `tai/SHA256SUMS`, `config.js`; (2) `index.html`, `diem-moi/index.html`, `cai-dat/index.html`, `cai-dat/go-loi/index.html`; (3) `huong-dan/index.html`, 33 trang `huong-dan/*/index.html` và `sitemap.xml`. **Không** chép `update/*` ở bước này. Danh sách tệp kèm kích thước và SHA-256 để remote-c4 đối chiếu:
```bash
cd $W && git diff --name-only 75d08e61 $DEPLOY -- website/office.hasontech.vn | grep -v '/update/' | sed 's|website/office.hasontech.vn/||' |
  while read -r f; do echo "$f $(git show $DEPLOY:website/office.hasontech.vn/$f | wc -c) $(git show $DEPLOY:website/office.hasontech.vn/$f | sha256sum | cut -c1-64)"; done
```
Không xóa `tai/1.0.5/`, vì manifest 1.0.5 còn trỏ vào đó cho tới bước 9.

8.4. Kiểm bằng HEAD (không GET bộ cài):
```bash
for p in windows macos-arm macos-intel linux linux-rpm linux-appimage sha256; do
  echo "$p: $(curl -sI https://office.hasontech.vn/tai/$p | grep -iE '^(HTTP|location)' | tr -d '\r' | tr '\n' ' ')"; done
# 6 link -> 302 tới /tai/1.0.6/HSTOffice_1.0.6_..., sha256 -> 200
curl -s https://office.hasontech.vn/tai/sha256 | diff - $S/tai/SHA256SUMS && echo "SHA256SUMS OK"
curl -s https://office.hasontech.vn/config.js | grep -c 'version: "1.0.6"'                     # 1
curl -s https://office.hasontech.vn/diem-moi/ | grep -c 'id="v1.0.6"'                           # 1, thẻ "Bản hiện hành"
curl -s https://office.hasontech.vn/cai-dat/ | grep -c 'HSTOffice_1.0.6_Win_x86-64_en-US_vi.msi' # >= 1; #edge-giu-tep còn
```

## 9. Manifest: làm cuối cùng, chủ dự án duyệt rồi mới ký

Máy 1.0.x thấy 1.0.6 trong khoảng 5 phút sau khi đăng (cache 300 s). Không thu hồi được với máy đã kiểm tra.
```bash
cd $W
python3 scripts/release/generate-update-manifest.py --tag v1.0.6 --sums $D/rel/SHA256SUMS --assets-dir $D/rel \
  --date 2026-12-06 --channel stable --notes https://office.hasontech.vn/diem-moi/#v1.0.6     # đổi --date nếu khác ngày
python3 -c "import json;s=json.load(open('$S/update/latest-3.json'))['channels']['stable'];print(s['version'],s['date'],sorted(s['installers']))"
# 1.0.6, đủ 6 nền tảng; latest-2.json không có installer windows (LEGACY_NO_INSTALL), giống 1.0.5
for f in latest latest-2 latest-3; do python3 scripts/release/sign-update-manifest.py $S/update/$f.json; done           # khóa /root/.config/hst-office/update-signing-ed25519.key
for f in latest latest-2 latest-3; do python3 scripts/release/sign-update-manifest.py --verify $S/update/$f.json; done  # PASS ... stable=1.0.6
git commit -m "feat(website): signed update feed announces HST Office 1.0.6" -- $S/update && git push origin website/release-1.0.6
mkdir -p $D/upd/out && for f in latest latest-2 latest-3; do for os in "" .win .mac .linux; do
  cp $S/update/$f.json $D/upd/out/$f$os.json; cp $S/update/$f.json.sig $D/upd/out/$f$os.json.sig; done; done
ls $D/upd/out | wc -l      # 24 tệp, cùng nội dung, như /data/hst-release/1.0.5/upd2/out/
```
Gửi remote-c4 24 tệp `$D/upd/out/`. Bộ này gồm bản thường và bản theo hệ điều hành, vì nginx trên .239 chọn tệp theo User-Agent (`/etc/nginx/hst-update-per-os.conf`). remote-c4 kiểm chữ ký trước khi chép, và chép `.json` cùng `.sig` trong một lượt. Kiểm trên web:
```bash
for f in latest latest-2 latest-3; do for ua in "HSTOffice/1.0.5 (Windows)" "HSTOffice/1.0.5 (macOS)" "HSTOffice/1.0.5 (Linux)" "curl/8"; do
  curl -s -A "$ua" https://office.hasontech.vn/update/$f.json | cmp - $S/update/$f.json && \
  curl -s -A "$ua" https://office.hasontech.vn/update/$f.json.sig | cmp - $S/update/$f.json.sig && echo "$f [$ua] OK"; done; done
```
Hỏi remote-c4: bộ đếm trên .239 có đang lọc `1.0.6*` (`HOLD_VERSIONS`) không. Nếu có, đặt `None` khi đăng manifest, như đã làm ở 1.0.3.

## 10. Sau khi đăng

Gộp `website/release-1.0.6` vào main bằng `--no-ff` (mẫu `18f54b5f`); cần chủ dự án hoặc phiên điều phối duyệt, vì nhánh có sửa README. `tai/1.0.5/` giữ trên máy chủ tới khi chủ dự án cho lưu trữ hoặc xóa (1.0.2 từng được lưu vào `/root/hst-office-archive/` trên .239). Cập nhật plan 1.0.6, rồi `git -C /home/office worktree remove /home/wt/106-website`.

## Gỡ lui

| Bước | Cách gỡ |
|---|---|
| 2 nháp | `gh release delete v1.0.6 --yes` (nháp chưa có tag) |
| 5 công khai, tag | Không thu hồi được. Trước bước 8 có thể chạy `gh release edit v1.0.6 --draft=true`; không xóa tag. Nếu có lỗi thì làm 1.0.7 |
| 8 web | remote-c4 khôi phục bản sao lưu, hoặc lấy lại các tệp của `origin/main` (bản 1.0.5). `tai/1.0.6/` để nguyên |
| 9 manifest | Không thu hồi được với máy đã kiểm. Để chặn các máy kiểm sau đó, đăng lại 6 tệp `update/*` của commit `1f516b8e` (1.0.5, đã ký) cho bản thường và cả `.win`, `.mac`, `.linux` |

**Dừng và hỏi chủ dự án khi gặp một trong các trường hợp sau:**
- `sha256sum -c` lỗi, hoặc mã trong release khác mã artifact.
- Mẫu BHXH không đủ 33/33 ở bất kỳ gói nào.
- Tên tệp còn `beta` hoặc `1.0.5`.
- `ProductVersion` khác 1.0.6.10000.
- `check-msi-*` hoặc `check-linux-signed-set.sh` lỗi.
- Job `sign` macOS hoặc Linux skipped/failed, notarize bị từ chối, hoặc `stapler validate` lỗi.
- `sign-update-manifest.py --verify` FAIL.
- Tag không nằm ở `$REL`.
- `sync-help --ref v1.0.6` khác nội dung so với bản đã commit.

## Gói giao cho phiên đăng web (remote-c4): đúng định dạng

Phiên office gửi **ba khối** trong một tin, sinh bằng các lệnh dưới đây (chạy sau bước 7 cho khối 1–2, sau bước 9 cho khối 3).

**(1) Bộ cài**: thư mục `/data/hst-release/1.0.6/rel/` (tải từ release v1.0.6). Gồm 11 tệp: msi, 2 dmg, deb, rpm, AppImage, AppImage.asc, Linux SHA256SUMS, Linux SHA256SUMS.asc, RPM-GPG-KEY-hasontech, SHA256SUMS.
```bash
cd $D/rel && printf '| Tệp | Kích thước (byte) | SHA-256 |\n|---|---|---|\n' && for f in \
  HSTOffice_1.0.6_Win_x86-64_en-US_vi.msi HSTOffice_1.0.6_macOS_arm64.dmg HSTOffice_1.0.6_macOS_x86_64.dmg \
  HSTOffice_1.0.6_Linux_x86-64.deb HSTOffice_1.0.6_Linux_x86-64.rpm HSTOffice_1.0.6_Linux_x86-64.AppImage \
  HSTOffice_1.0.6_Linux_x86-64.AppImage.asc HSTOffice_1.0.6_Linux_x86-64.SHA256SUMS HSTOffice_1.0.6_Linux_x86-64.SHA256SUMS.asc \
  RPM-GPG-KEY-hasontech SHA256SUMS; do echo "| \`$f\` | $(stat -c %s $f) | \`$(sha256sum $f | cut -c1-64)\` |"; done
```
Đích: bộ cài vào `tai/1.0.6/`; `SHA256SUMS` thành `tai/SHA256SUMS` (đi theo khối 2); `RPM-GPG-KEY-hasontech` vào thư mục gốc `tai/`, chỉ khi mã khác bản đang có.

**(2) Web**: nhánh `website/release-1.0.6` @ `$DEPLOY` (worktree `/home/wt/106-website`, gốc web `website/office.hasontech.vn/`). Bảng tệp theo thứ tự chép:
```bash
cd $W && printf 'Nhánh website/release-1.0.6 @ %s\n| Tệp | Kích thước (byte) | SHA-256 |\n|---|---|---|\n' $DEPLOY
git diff --name-only 75d08e61 $DEPLOY -- website/office.hasontech.vn | grep -v '/update/' | sed 's|website/office.hasontech.vn/||' |
  awk '{o=/^(\.htaccess|config\.js|tai\/SHA256SUMS)$/?1:/^(index\.html|diem-moi\/|cai-dat\/)/?2:/^huong-dan\//?3:4; print o" "$0}' | sort -k1,1n -k2 | cut -d' ' -f2 |
  while read -r f; do echo "| \`$f\` | $(git show $DEPLOY:website/office.hasontech.vn/$f | wc -c) | \`$(git show $DEPLOY:website/office.hasontech.vn/$f | sha256sum | cut -c1-64)\` |"; done
```
Bảng gồm `.htaccess`, `config.js`, `tai/SHA256SUMS`, `index.html`, `diem-moi/index.html`, `cai-dat/index.html`, `cai-dat/go-loi/index.html`, 34 trang `huong-dan/**/index.html` và `sitemap.xml`. Nhóm 4 (cuối bảng) chỉ có `sitemap.xml`. Không có ảnh hay tệp mẫu mới.

**(3) Manifest**: thư mục `/data/hst-release/1.0.6/upd/out/` gồm 24 tệp `latest{,-2,-3}{,.win,.mac,.linux}.json` và `.sig`, đã ký, stable=1.0.6.
```bash
cd $D/upd/out && ls | wc -l && for f in latest latest-2 latest-3; do python3 $W/scripts/release/sign-update-manifest.py --verify $f.json; done
printf '| Tệp | Kích thước (byte) | SHA-256 |\n|---|---|---|\n'; for f in $(ls | sort); do echo "| \`$f\` | $(stat -c %s $f) | \`$(sha256sum $f | cut -c1-64)\` |"; done
```
Ghi kèm: chỉ đăng khối 3 sau khi khối 1–2 đã kiểm HEAD đạt (bước 8.4) và chủ dự án đã duyệt. Phải chép đủ cả bản thường lẫn `.win`, `.mac`, `.linux`. Bộ gỡ lui là 6 tệp `update/*` của commit `1f516b8e` (1.0.5).

## Mẫu tin giao remote-c4

"Phát hành HST Office 1.0.6, đủ ba hệ điều hành: tag v1.0.6 @ 75d08e61, release <URL>. Nguồn web: nhánh `website/release-1.0.6` @ `<DEPLOY>` (worktree `/home/wt/106-website`). Bộ cài nằm trong `/data/hst-release/1.0.6/rel/`; bảng tên tệp, kích thước, SHA-256 gửi kèm. Thứ tự: sao lưu → chép bộ cài vào `tai/1.0.6/`, kiểm sha256 và HEAD → `.htaccess`, `tai/SHA256SUMS`, `config.js` → trang → `huong-dan/` và sitemap. Chưa đụng `update/*` cho tới khi phiên office gửi 24 tệp đã ký. Không xóa `tai/1.0.5/`. Báo lại: tệp đã chép, SHA-256, kết quả HEAD, đường dẫn sao lưu, và có lọc `HOLD_VERSIONS` hay không."
