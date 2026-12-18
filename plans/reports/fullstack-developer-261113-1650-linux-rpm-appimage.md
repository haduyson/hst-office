# HST Office 1.0.2: Linux .rpm and AppImage (with in-app updates)

Branch `feat/linux-rpm-appimage` (worktree `/home/wt-linux-pkgs`, based on `origin/rc/1.0.2-batch4` d071caa), pushed.
Commits: 9ee92de, 387c53d, 6050e89, 2cce27a, 45fa0ae. No CI was dispatched, nothing was pushed to main, and the
website was not deployed.

## Tóm tắt (tiếng Việt)

- **.rpm và AppImage được tạo từ chính tệp .deb, không build lại.** `ci-build.sh --rpm-appimage` (CI, hàng đợi) và
  `build-linux.sh --rpm-appimage` (máy build) mất khoảng 3 phút cho cả hai. Tên tệp: `HSTOffice_<release>_Linux_x86-64.{rpm,AppImage}`.
  Gói RPM: Name `hst-office`, Version là phiên bản HST (dạng `1.0.2`, hoặc `1.0.2~beta.1` cho bản thử), Release `1`,
  Vendor `HASON TECH`. Không chỗ nào dùng 26.8.1.1.
- **Đã kiểm thử trong container: không có lỗi nào.** RPM chạy trên Fedora 40/41/42 và openSUSE Leap 15.6/Tumbleweed, thêm
  một lần trên Fedora 42 có cài sẵn LibreOffice của Fedora. AppImage chạy trên Ubuntu 22.04/24.04, Debian 12, Fedora 41
  và Arch. Mỗi lần kiểm thử gồm: cài, khởi động, mở và lưu .docx/.xlsx có chữ tiếng Việt, rồi kiểm tra launcher, MIME và
  biểu tượng. Phần cập nhật được kiểm từ đầu đến cuối: dnf5 trên Fedora 42, zypper trên Tumbleweed, và thay tệp AppImage
  trên Ubuntu 24.04.
- **Mức hệ thống tối thiểu là glibc 2.35 (do libm) và libstdc++ của GCC 12, không phải 2.34.** Vì vậy RHEL, Rocky và
  Alma 9 không được hỗ trợ. Trên `rockylinux:9`, dnf từ chối gói và báo rõ lý do; AppImage báo thiếu `GLIBCXX_3.4.30`.
- **Ký số chưa bật.** Chưa tạo hay lưu khóa nào. Cách ký đã được viết thành quy trình, kèm một job CI sau environment
  `linux-signing`; job này tự bỏ qua khi chưa có secret. Bộ cập nhật trong ứng dụng kiểm SHA-256 lấy từ manifest đã ký
  Ed25519.
- **Bản 1.0.0/1.0.1 vẫn nhận cập nhật như cũ.** Các bản này sẽ từ chối cả tệp `latest-2.json` nếu gặp khóa lạ, nên hai
  khóa mới `linux-rpm` và `linux-appimage` chỉ nằm trong tệp mới **`latest-3.json`** (schema 3). Từ 1.0.2, ứng dụng đọc
  `latest-3.json` trước và quay về `latest-2.json` khi lỗi mạng. Khóa `linux` vẫn là `.deb`.
- **Website đã chuẩn bị nhưng chưa đăng.** Đã thêm hai nút tải và hai link chuyển hướng `/tai/linux-rpm`,
  `/tai/linux-appimage`, cùng hướng dẫn cài. Hai nút đang để tắt cho tới khi có tệp 1.0.2 trên site.

## English details

### What was built
- **RPM** (`scripts/linux/make-rpm.py`, `rpm_spec.py`):
  - It extracts the payload of the single `.deb`, drops the Debian-only files and builds with Ubuntu 22.04's `rpmbuild` 4.17.
  - `AutoReqProv: no`. The 139 Requires are computed with `readelf`: every external `DT_NEEDED` soname plus its symbol
    versions, the same output elfdeps would give. Bundled libraries are neither required nor provided.
  - Recommends: `urw-base35-fonts`, `desktop-file-utils`, `shared-mime-info`.
  - No stripping, no build-id links and no brp scripts.
  - `%post`/`%postun` refresh the MIME, desktop and icon caches. A full erase (not an upgrade) removes the leftovers in
    `/opt/hst-office1.0`, which matches the `.deb`'s `postrm`.
  - xz payload, 197 MiB.
- **AppImage** (`scripts/linux/make-appimage.py`, `scripts/linux/appimage/{AppRun,appimage_desktop_integration.py}`):
  - The AppDir is the `.deb` payload.
  - Tools are pinned by SHA-256: **appimagetool 1.9.1** and the static **type-2 runtime 20251108**. The runtime has FUSE 3
    built in, so no libfuse2 is needed. Without FUSE the runtime prints a hint, and `--appimage-extract-and-run` works.
  - zstd compression, 249 MiB.
  - AppRun runs only `program/soffice`, which sets up its own environment.
  - **Desktop integration on first run (no root):** it writes launchers (same `vn.hasontech.hstoffice-*` IDs, `Exec`
    quoted to the spec), icons and the MIME package into `$XDG_DATA_HOME`, then refreshes the caches and shows one
    notification.
  - The integration is rewritten when the AppImage moves.
  - It is skipped when a `.deb`/`.rpm` launcher already exists (`--install-desktop-integration` overrides that).
  - **Removal:** a Start Center launcher action "Gỡ khỏi menu ứng dụng", or `--remove-desktop-integration`. Only recorded
    files inside `$XDG_DATA_HOME` are deleted, and the choice is remembered. `HST_APPIMAGE_NO_INTEGRATION=1` opts out.
- **CI and release** (`desktop-linux.yml`, `release.yml` unchanged):
  - The package step runs `--package` and then `--rpm-appimage` into the same `hst-office-linux-deb-<run>` artifact. The
    artifact name is kept on purpose so the collector still finds it.
  - New `sign` job behind the `linux-signing` environment. Its gate is `sign-linux-packages.sh --enabled`, it uploads
    `hst-office-linux-deb-signed-<run>`, and `collect-release-assets.sh` prefers the signed set and also collects
    `.rpm`, `.AppImage`, `.AppImage.asc` and the key.
  - `check-workflows.py`/`workflow_build_rules.py` were extended for the stage order and the Linux signing job.
  - YAML was validated locally (`check-workflows`: 20 workflows ok; `test_check_workflows` ok).
- **Updater** (extension):
  - `update_linux_install.py` detects the install kind:
    - AppImage: `$APPIMAGE` is set and the program lies inside `$APPDIR`.
    - deb: `dpkg-query -S program/soffice` succeeds.
    - rpm: `rpm -qf` succeeds.
    - Unknown is treated as `.deb`, which is the old behaviour.
  - This selects `linux`, `linux-rpm` or `linux-appimage` for "Cập nhật ngay" and for the "Tải về" link.
  - **rpm:** `pkexec dnf install -y`, then `pkexec zypper --non-interactive install --allow-unsigned-rpm`, then
    `pkexec rpm -U`, then `pkcon install-local`. The UX, logging and error codes (`auth`/`install`/`verify`/`tool`/`wait`,
    pkexec 126 = cancel) are the same as for `.deb`.
  - **AppImage:** the download goes to `.hst-office-update/` beside the AppImage, on the same filesystem. After the office
    exits, the helper re-checks SHA-256, then runs `chmod 755` and `mv -f` over the same path (an atomic rename, no root).
    It then relaunches with `APPDIR`/`APPIMAGE`/`PYTHONHOME`/… removed from the environment.
  - If that directory is not writable, the user gets the new message `err_appimage_dir` (vi/en) plus "Tải về".
- **Manifest:**
  - Schema 3 in `latest-3.json`. It adds `linux-rpm`/`linux-appimage`, skips unknown platform keys (forward compatible)
    and still fully validates the known keys.
  - Schemas 1/2 stay strict.
  - The generator writes `latest-3.json`, and writes `latest-2.json`/`latest.json` with only the four old platforms.
  - The signer refuses a schema that does not match the file name, so a schema-3 file named `latest-2.json` would be
    rejected.
- **Signing** (owner decision): `scripts/linux/sign-linux-packages.sh` does `rpmsign` plus a `rpmkeys --checksig` check,
  a detached `.AppImage.asc`, exports `RPM-GPG-KEY-hasontech` and rewrites `SHA256SUMS`.
  - Secrets: `HST_LINUX_GPG_PRIVATE_KEY`, `HST_LINUX_GPG_PASSPHRASE`, and the variable `HST_LINUX_GPG_FINGERPRINT`.
  - I tested it once with a throwaway key generated inside a disposable container; that key was destroyed with the
    container.
  - Embedded AppImage signatures and zsync are documented as options and are not enabled.
- **Docs:** new `docs/LINUX_PACKAGES.md` (build, baseline, coexistence, FUSE/integration, signing procedure, tests). Also
  updated: `UPDATE_INSTALL.md` (schema 3, rpm/AppImage rows), `UPDATE_CHECK.md`, `PRIVACY.md` (the install-ID request is
  now `latest-3.json?i=`), `BUILD_MATRIX.md`, `RELEASE_CHECKLIST.md`, `README.md`, and the in-app help `cap-nhat.html`.
- **Website** (prepared only):
  - The Linux card now has three buttons: ".deb", "Fedora / openSUSE (.rpm)" and "Mọi bản Linux (AppImage)".
  - Two install-help sections for .rpm and AppImage.
  - `.htaccess`: `/tai/linux-rpm` and `/tai/linux-appimage` point to `tai/1.0.2/…`, with MIME types and download headers.
  - `config.js` entries are set to `available: false`, and the website README says what to flip at 1.0.2.
  - Checked with headless Chromium screenshots at 1280 and 700 px.

### Test matrix
The final rows use the queue build of this branch (q261113-174540-274f), repacked by the real `ci-build.sh --rpm-appimage`
phase in a fresh `ubuntu:22.04` (pinned digest) container. Logs are in `/data/hst-agents/linux-pkgs/qa2/`.

| Distro | Package | Install | Start (GUI, Xvfb) | Open/save docx+xlsx, Vietnamese text | Update |
|---|---|---|---|---|---|
| Fedora 40 (dnf 4.22) | rpm | PASS (unsigned local, no prompt) | PASS | PASS | — |
| Fedora 41 (dnf5 5.2.17) | rpm | PASS | PASS | PASS | — |
| Fedora 42 (dnf5 5.2.18) | rpm | PASS (dnf5: "skipped OpenPGP checks … @commandline") | PASS | PASS | PASS: helper → `pkexec dnf`, 1.0.1 → 1.0.2~beta.99 |
| Fedora 42 + distro LibreOffice 25.2 | rpm | PASS, no shared files | PASS, both run at once | PASS | — |
| openSUSE Leap 15.6 (glibc 2.38) | rpm | PASS with `--allow-unsigned-rpm` (fails without it: "Package header is not signed!") | PASS | PASS | — |
| openSUSE Tumbleweed | rpm | PASS (same zypper behaviour) | PASS | PASS | PASS: helper → `pkexec zypper --allow-unsigned-rpm` |
| Rocky Linux 9 (glibc 2.34) | rpm | Refused as designed: `nothing provides libm.so.6(GLIBC_2.35)` | — | — | — |
| Ubuntu 22.04 | AppImage | PASS (no libfuse2; fuse3 only, and with no FUSE via extract-and-run) | PASS | PASS | — |
| Ubuntu 24.04 | AppImage | PASS | PASS | PASS | PASS: atomic replace in place, relaunched, no root |
| Debian 12 | AppImage | PASS | PASS | PASS | — |
| Fedora 41 | AppImage | PASS | PASS | PASS | — |
| Arch (glibc 2.44) | AppImage | PASS | Skipped: GTK glycin needs bwrap namespaces, which docker blocks; a plain GTK 3 program fails the same way | PASS | — |

Every rpm row also checks that `rpm -V` is clean, Vendor is HASON TECH, the only Provides is `hst-office`, there are no
libreoffice-named system files, the launchers/icons/MIME database are registered, `rpm -U --replacepkgs` works, an erase
leaves nothing behind, and user documents are kept. Every AppImage row also checks the launchers point at the AppImage,
`desktop-file-validate` passes, MIME and icons are registered, the integration follows a move, removal is remembered, and
`--install-desktop-integration` works.

The shipped detection code was run inside the installed packages: rpm (Fedora 42) gives `linux-rpm`, deb (Ubuntu 24.04)
gives `linux`, AppImage gives `linux-appimage`, and preflight returns ok when `pkexec` is present.

Other checks:
- Unit tests: tests/unit all pass, including the new `test_linux_rpm_appimage_packaging`, `test_update_linux_install`,
  `test_update_helper_linux_packages`, `test_update_manifest_linux_packages`, and `test_update_manifest_rules` (split out
  of `test_update_check`).
- `check-authored-lines`: 0 failures, 106 files. Every module is ≤ 198 lines.
- `check-doc-links` ok.
- shellcheck: the new scripts and the generated helper scripts are clean.
- Fresh-apply `fresh-apply2.sh`: apply exit 0, with 0 not-applied. The patch series is untouched.

**Exact system floor:** `GLIBC_2.35` (libm; libc alone needs only 2.34), `GLIBCXX_3.4.30`, `CXXABI_1.3.13`.
`make-rpm.py` prints both values on every build.

### Local build change (please apply in /home/wt-build-infra; I did not touch it)
In `scripts/linux/local-build.sh`, `do_package()`:
```bash
do_package() {
  ci --package
  ci --rpm-appimage
  rm -rf "$DEST"; mkdir -p "$DEST"
  cp -p "$WORK/installer/"*.deb "$WORK/installer/"*.rpm "$WORK/installer/"*.AppImage "$WORK/installer/SHA256SUMS" "$DEST/"
```
Optionally, also install `rpm file` in the base chroot next to `ccache` (line 269: `... --no-install-recommends ccache rpm file`).
Without that, `--rpm-appimage` installs them into each slot's overlay (this needs network), and downloads the pinned
appimagetool and runtime into `$HST_DL/appimage-tools` once per slot. `do_deps` was intentionally left unchanged so the
base chroot is not rebuilt.

### Notes and deviations
- The packages built on this branch are still named `1.0.1`, because `VERSION`/`release.json` have not been bumped on
  the rc branch yet.
- Until `latest-3.json` is published, 1.0.2 clients fall back to `latest-2.json`. On that fallback, .deb, Windows and
  macOS installs update as before. rpm and AppImage installs see no installer and only get "Tải về".
- The install-ID count has to combine `/update/latest-3.json?i=` and `/update/latest-2.json?i=`.
- The RPM is not bit-reproducible: the rpm header holds the build time.
- The AppImage keeps the old file name after an in-place update (for example, `…_1.0.2_…AppImage` would then contain
  1.0.3). This is deliberate so menu launchers and user shortcuts keep working.

## Update 13–14/11/2026: owner decisions applied

**Tóm tắt.**

- Gói Linux 1.0.2 sẽ được ký GPG.
- Script để chủ sản phẩm tự chạy đã sẵn sàng; coordinator đã sửa UID cho không kèm e-mail.
- Trong lúc kiểm thử, toàn bộ quy trình được chạy bằng khóa dùng một lần sinh trong container và đều đạt.
- Keywords trong launcher không còn tên sản phẩm bên thứ ba.
- Tài liệu và website đã ghi rõ mức tối thiểu glibc 2.35 và việc chưa hỗ trợ RHEL 9.
- Đã build lại (q261113-205721-f4f2) và chạy lại toàn bộ ma trận container: không có lỗi nào.

**Commits:** 5701ba4, then the signing test, then 1129379 (all pushed).

1. **Signing (Ed25519 vs RSA checked).**
   - **Algorithm check:** throwaway RSA 4096 and Ed25519 signatures both give `digests signatures OK` on rpm 4.14
     (Leap 15.6), 4.19 (Fedora 40) and 4.20 (Fedora 42, Tumbleweed). RSA 4096 is used.
   - **Owner script** (`scratchpad/linux-signing/setup-linux-signing-key.sh`):
     - GNUPGHOME `/root/.config/hst-office/linux-signing-gnupg` (mode 0700); random passphrase file; revocation
       certificate.
     - Public key exported to `RPM-GPG-KEY-hasontech`.
     - Environment `linux-signing`, with the secrets set through `gh secret set` reading stdin, plus the fingerprint
       variable.
     - Prints only fingerprints and OK/FAIL; re-runnable.
     - Tested in containers: `--no-github`, re-run, path refusal, and the full GitHub path against a stub `gh`.
   - **Documentation:** the location is now documented next to the Ed25519 manifest key (`docs/UPDATE_CHECK.md`
     "Khóa ký").
   - **Pipeline** (`sign-linux-packages.sh`):
     - `rpmsign` plus a `rpmkeys` check;
     - `.AppImage.asc`;
     - a new signed `HSTOffice_<rel>_Linux_x86-64.SHA256SUMS` plus `.asc`, which the release collector publishes;
     - the public key;
     - it refuses a committed `data/hst/RPM-GPG-KEY-hasontech` with a different fingerprint.
   - `tests/runtime/check-linux-signing.sh` proves all of this against a throwaway key generated inside the container.
   - **Updater:** the `.rpm` ships the committed public key (`/opt/hst-office1.0/RPM-GPG-KEY-hasontech`). For a signed
     update, the helper runs `rpm --import <key>` and then dnf, zypper or rpm in one pkexec call.
     `--allow-unsigned-rpm` stays only on the unsigned path.
   - **Signed e2e:** old rpm shipping the key → new signed rpm. PASS on Tumbleweed and Leap 15.6 (zypper) and Fedora 42
     (dnf5): key imported, no `--allow-unsigned-rpm`.
   - **Order for the owner:** run the script, commit `data/hst/RPM-GPG-KEY-hasontech` **before** the 1.0.2 build,
     publish `tai/RPM-GPG-KEY-hasontech`, and back up GNUPGHOME.
2. **Keywords.**
   - `scripts/linux/desktop_keywords.py` runs inside `make-single-deb.py`, so it covers the .deb and therefore the .rpm
     and AppImage. It drops third-party product items and keeps generic words and file extensions.
   - `check-desktop-entries.py` now rejects such names.
   - Verified in the rebuilt .deb, e.g. `Keywords=Text;Letter;Fax;Document;OpenDocument Text;CV;odt;doc;docx;rtf;`, and
     asserted by every container check.
3. **Minimum OS.** glibc 2.35 and GCC 12 libstdc++: Ubuntu 22.04+, Debian 12+, Fedora 36+, openSUSE Leap
   15.6/Tumbleweed. RHEL/Rocky/Alma 9 are not supported in 1.0.2. This is stated in `docs/LINUX_PACKAGES.md` and in the
   website install texts.
4. **AppImage format.** zstd, no zsync, no embedded signature (documented).
5. **Website** (files only):
   - the rpm help imports the key and has no `--allow-unsigned-rpm`;
   - `rpm -K` hint;
   - AppImage `.asc` verification;
   - `.htaccess` serves `tai/RPM-GPG-KEY-hasontech` (text/plain) and `.asc`;
   - the README lists the 1.0.2 publishing steps.

**Matrix rerun.** Build q261113-205721-f4f2. The queue now produces the .rpm and .AppImage itself, so the
`local-build.sh` change is in. The rpm and AppImage were signed with the throwaway key. Logs:
`/data/hst-agents/linux-pkgs/qa3/`.

| Run | Result |
|---|---|
| rpm Fedora 40 / 41 / 42 (key imported, `rpm -K` OK, dnf) | PASS 22/22 each |
| rpm Leap 15.6 / Tumbleweed (key imported, zypper **without** the flag) | PASS 21/21 each |
| rpm Fedora 42 + distro LibreOffice | PASS 26/26 |
| AppImage Ubuntu 22.04 / 24.04 / Debian 12 / Fedora 41 / Arch | PASS (23/23/23/22/22; Arch GUI step skipped, as before) |
| Update e2e: AppImage (Ubuntu 24.04) | PASS |
| Update e2e: signed rpm (zypper on Tumbleweed and Leap 15.6, dnf5 on Fedora 42) | PASS |

Checks: unit tests all pass; `check-authored-lines` reports 0 failures (111 files); workflows and doc links ok;
shellcheck is clean. The throwaway-signed packages were deleted, and the containers and images I pulled were removed.

## Unresolved questions
1. The owner runs the key script, then the public key is committed as `data/hst/RPM-GPG-KEY-hasontech` before the
   1.0.2 build. Without it, the rpm still installs, but the updater keeps zypper's `--allow-unsigned-rpm` path.
2. `latest-3.json` must be published together with 1.0.2. The install-ID count must combine requests to both
   `latest-2.json` and `latest-3.json`.

Status: DONE
Summary: RPM and AppImage are built from the same .deb, with install-kind-aware in-app updates and a schema-3 manifest. Signing is ready end to end: the owner key script is done, and CI, the updater import path and the website were all verified with a throwaway key. Launcher keywords are cleaned and the glibc 2.35 minimum is documented. The full container matrix on the rebuilt packages passes.
Concerns/Blockers: none in code; the owner's key run and the commit of the public key must happen before the 1.0.2 build.
