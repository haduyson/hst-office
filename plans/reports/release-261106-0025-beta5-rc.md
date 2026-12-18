# HST Office 1.0.0-beta.5 — release candidate (not published)

**Status:** ready to publish, pending owner approval. The final RC build and all three platform builds succeeded. No tag, no GitHub release, no website deploy, no release.yml run.

- Worktree `/home/wt-rc5` (detached, origin/main).
- Release commit for installers: **97a0a2c**. Main head is 3e22a02.
- After 97a0a2c, main only changed tests/runtime, the windows-smoke workflow and the notes.
- My pushes: df11f8b, 838b380, a8fd7ec, 1217271, da95e6d, a05d2c7, 6199dee, 97a0a2c, cc4296c, 422b982, 94d3958, 83246b4, 68bdb2e, a8a8d46, 7885f14, 3e22a02.

## Final build (shared tree, under lo-make.lock)

- Applied hst-ribbon-banner-msvc-long, hst-error-report-menu, hst-ribbon-chevron and hst-ribbon-hst-commands. `apply-patches --check`: all applied, 0 pending.
- Removed hand-replaced outputs so make regenerated them from source:
  - libmergedlo.so;
  - sw/sc/sd/sfx ui;
  - sw/sc/sd/sfx/vcl/svx/cui vi .mo;
  - the bundled extension.
- Then `build-linux.sh --build` and `--package`.
- The installed ≡ menus of Writer, Sheets and Slides hold "Báo lỗi cho HASON TECH…" and are byte-identical to source.

## Tests on the final build

| Check | Result |
|---|---|
| ci-quality (incl. fresh-tarball apply of the whole series) | 80 commands, 0 failures; GitHub Quality green on 97a0a2c |
| check-access-keys --strict | 0 |
| render-banners.py --check | ok (25 outputs) |
| help/guide (test_user_guide, in quality) | pass |
| sw tests (uiwriter7, core_layout; full suites) | OK 62 / OK 117 |
| check-defaults | 41 PASS |
| check-nd30-entry | 15/15 after fix (a) |
| check-extensions (user mode) | 113/113 ×3 after fix (b); before: Calc failure ×3 |
| check-ribbon-contextual | 72/72 ×3 after fix (c), no hang; before: Calc AT-SPI error, then a hang |
| check-ribbon-chevron | 7/7 |
| check-ribbon-hst-commands | 44/44 |
| check-error-report (local fake server only) | 39/39 |
| Update now E2E, real beta.5 .deb served (final local build) | 17/17 |
| Update now E2E, earlier CI .deb (release config) | 17/17 |
| check-update-outcome | 13/13 |
| check-deb-install on CI .deb of 6199dee-era run 42078805162 (ubuntu 24.04) | apt 35 PASS / 0 FAIL; upgrade from published beta.4 39 PASS / 0 FAIL |
| check-templates | 32 PASS / 53 FAIL: harness predates the 29-type templates (see Open) |

Final Writer Home screenshots (light/dark, 100%): `/tmp/claude-0/-home-office/9b7a3a59-b584-43cf-95a7-4b248497ec7a/scratchpad/approve/rc5/final-writer-home-{light,dark}-100.png`. Earlier icon shots and paintbrush zooms are in the same folder.

## Verdicts

- **(a) check-nd30-entry "Macro VBA not Vietnamese": test defect, not new.**
  - The test's rule `[À-ỹ]|HST|CSV|HASON|NĐ` flags "Macro VBA" at d1faa02, 16bc40f (before 29f74bb) and 97a0a2c alike. It does not flag it at d1faa02~1, where the entry did not exist yet.
  - The Addons.xcu title is unchanged, and the vi title is "Macro VBA".
  - Fix (cc4296c): every menu item must equal a Vietnamese title declared in Addons.xcu (`xml:lang="vi"`), except the English update check in the en UI. This is stricter: a wrong label fails even with diacritics.
- **(b) check-extensions Calc "office stopped responding": harness, not an app blocker.**
  - Root cause: the client imported `/usr/lib/python3/dist-packages/uno.py`, the distro LibreOffice 24.2.7 pyuno, to drive the 26.8 office.
  - With a minimal client: distro pyuno makes `Sheets.getByIndex(0)` dispose the bridge every time; HST's instdir pyuno passes.
  - The office keeps its PID and answers a fresh connection afterwards, listing its open Calc document.
  - The same failure is in the 2026-10-30 results.
  - Fix (422b982): use the tested office's own pyuno (hst_gui.setup_uno). 113/113 three times.
- **(c) check-ribbon-contextual hang: harness, not an app blocker.**
  - py-spy put the hang in `Office.stop()` → `Desktop.terminate()`, waiting on the normal "Lưu tài liệu?" prompt.
  - An earlier step had raised `AttributeError: 'NoneType' object has no attribute 'getRoleName'`: `office_app()` returned None while the office briefly left the AT-SPI registry after the chart dialog. That skipped `setModified(False)`.
  - Answering "Không lưu" let the office close normally.
  - Fix (94d3958): wait up to 10 s for the AT-SPI app; walk(None) yields nothing; clear the modified flag in `finally`. 72/72 three times, no hang.
  - Seen in Calc here; others saw it in Slides. Same code path.

## Fixed earlier in this RC

- Quality had been red since 1645256: `update_texts.py` imported uno at module level. Fixed with a lazy import (df11f8b).
- Windows MSVC C2397 in HstRibbonBanner.cxx: new patch hst-ribbon-banner-msvc-long.patch (6199dee).
- Stale ND30 fixture hash and the HST menu count expectation (1217271).
- sw tests now expect HST values: hst-sw-qa-hst-defaults.patch (838b380).
  - The font default comes from hst-defaults.patch (Writer.xcs Times New Roman), not hst-msoffice-defaults.
  - The margin does come from hst-msoffice-defaults.
  - Each cause was confirmed by experiment.
- README version section set to beta.5 / build 500; release.json was already 1.0.0-beta.5.

## Artifacts

- Local .deb (shared VPS tree, `--enable-python=system` dev config, **not the release package**): `/home/wt-rc5/dist/linux/HSTOffice_1.0.0-beta.5_Linux_x86-64.deb`, 207269692 B, sha256 `94b8a7ee69a6fe8f1193d730bc2e41bd90c32cce87ae43510f046d6b72e9d287`, Version `1:1.0.0~beta.5-1`.
- The release packages are the GitHub artifacts above (bundled Python).

## Final release installers (GitHub artifacts of the final runs; all built from 97a0a2c, SHA256 checked locally)

| File | Bytes | SHA256 |
|---|---:|---|
| HSTOffice_1.0.0-beta.5_Win_x86-64_en-US_vi.msi | 228462592 | 99f55f584ee21187c2698821d78ba684e014b351ae66d37f5fde82556de2f861 |
| HSTOffice_1.0.0-beta.5_Linux_x86-64.deb | 199382260 | 2bc32ab0d68ffb8b6e14ecc40b439405f5d5524017f541b04fbde0bdd63ea4e5 |
| HSTOffice_1.0.0-beta.5_macOS_arm64.dmg (signed, notarized: Accepted, 0 issues) | 287973940 | 30b1493910246b7633b7945f63593d1d17b771e14450e0255ca25ceb65ca60bd |
| HSTOffice_1.0.0-beta.5_macOS_x86_64.dmg (signed, notarized: Accepted, 0 issues) | 296231956 | 5de15acc1ce2c36208593530df5acccc7bda59db1048bcc76f3d863d57a16d40 |

Local copies: `/tmp/claude-0/-home-office/9b7a3a59-b584-43cf-95a7-4b248497ec7a/scratchpad/final-artifacts/{windows,linux,macos-arm64,macos-x86_64}/`.

Tests on these files:
- CI .deb, `check-deb-install.sh` (ubuntu 24.04):
  - apt install: 35 PASS / 0 FAIL;
  - upgrade from the published beta.4 .deb: 39 PASS / 0 FAIL.
- Update now E2E serving this exact .deb: 17/17.
- windows-smoke on the final MSI, https://github.com/haduyson/hst-office/actions/runs/42143818476: success. Silent install, the guide's update-lock .reg templates, every HST command, and the Update now msiexec dry run including the failed-install record.
- Getting it green took three CI fixes in windows-smoke.yml:
  - the installer name is now taken from the download (68bdb2e);
  - binary-mode SHA256SUMS lines are read (a8a8d46);
  - SIGPIPE from `find | head` under pipefail is gone (7885f14).

## Workflow runs (build-only: artifact upload, macOS sign + notarize; nothing published)

Final run results: Windows **success**, macOS **success** (both archs signed and notarized), Linux **success**. Quality is green on main head 3e22a02.

- Final, 97a0a2c:
  - Windows https://github.com/haduyson/hst-office/actions/runs/42116320574
  - macOS https://github.com/haduyson/hst-office/actions/runs/42116326237
  - Linux https://github.com/haduyson/hst-office/actions/runs/42116331796
- Dry runs:
  - a8fd7ec: Linux 42078805162 success; macOS 42078799430 success (both archs signed and notarized); Windows 42078793656 failure (MSVC, fixed).
  - Windows 42098546034 cancelled, superseded by the final run.
- Not run: release.yml (it publishes).
- windows-smoke 42143818476: success. It installs the MSI on a GitHub runner, not a real machine.
- No real Windows or macOS machine was available.

## Publishing (another session, after owner approval)

Follow docs/RELEASE_CHECKLIST.md "Đưa bản phát hành lên office.hasontech.vn":
1. Tag `v1.0.0-beta.5` and run `release.yml`, with `commit` 97a0a2c or the pinned run ids (Windows 42116320574, Linux 42116331796, macOS 42116326237).
2. Hand off the files, sizes and SHA256 to the website session.
3. Generate and sign `update/latest.json` and `latest-2.json`.
4. **Run `website/office.hasontech.vn/scripts/sync-help.py --ref v1.0.0-beta.5`.** The live /huong-dan/ is still the 11-05 sync and lacks the beta.5 F1 changes: error reporting and the HST command locations. This step is in the checklist; it was not run here.
5. "Điểm mới" and the website hand-off must follow the owner's rule: no ads, banners, solution descriptions or other promo surfaces.

## Open / before publishing

- check-templates harness vs the new template kinds:
  - "Độc lập" required in every DOCX: Party documents, copies and appendices lack it.
  - `fixture_copy` needs a "Body" paragraph with "[" (registers, Quyết định, Quy chế).
  - The templates owner should decide the per-kind expectations.
- Checklist items not run here: context-menu latency, network namespace / no telemetry, branding `--install-root`, LEG-03/06/07 sign-off, Windows signing.
- The `/go/` HEAD redirects carry no UTM parameters, while docs/BANNERS.md says the server adds three. Is this HEAD-only server behaviour?
- Should the VPS tree be reconfigured with internal Python, to match the repo conf since 37f6f3e? That means a long rebuild of a shared tree.

## Update 2026-11-06 (afternoon): colours, FAQ, Extensions labels, templates, checklist items. Nothing published.

**Publishing was not run.** A relayed approval was followed within minutes by the coordinator's hold ("DO NOT publish … on hold until I send a new go"). The release builds dispatched from 4a00f6b were cancelled: 42163331804, 42163335430, 42163338746.

**Commits on main**
- c3b97a9: new appended patch `hst-document-tab-colors.patch`. Writer/Base #0072BB, Sheets #3A6B12, Slides #C25E00; Draw and the grey fallback unchanged.
  - The repo scan for the Microsoft hexes (#2B579A #185ABD #217346 #107C41 #C43E1C #D35230 #B7472A, plus decimal rgb) found only the 3 values in `lcl_moduleColor`.
  - Gates: `apply-patches --check` 0, fresh-tarball apply ok, `check-access-keys --strict` 0.
- 4a00f6b: website FAQ (JSON-LD and details) now reads "HST Office mở và lưu được tệp Word, Excel, PowerPoint không?", with the factual answer. JSON-LD parses.
  - No other comparative or absolute claims ("dùng thay", "thay thế", "100%", "giống hệt") in website/, help, notes or data. No trademark line, per the owner.
- c348ed4: Extensions-tab (OfficeNotebookBar) labels lose "…"/"...": "Chuyển TCVN3/VNI sang Unicode", "Nhập CSV (UTF-8)", "Giải pháp HASON TECH". The HST menu keeps them.
  - A unit test holds both rules. check-ribbon-hst-commands labels and the giao-dien.html help text are updated. Quality 80/0.
- 315e7f8 (delegated work): the template check is driven by `tests/fixtures/templates/requirements.json` (21 kinds, 84 entries). **All 84 templates pass**; no template needed a fix. Quality 82/0 when run as on CI (without the shared tree).

**Verification on the local build**
- The tab underline pixels are exact in light and dark: Writer #0072BB, Sheets #3A6B12, Slides #C25E00, Start Center #808080.
- Screenshots: `/tmp/claude-0/-home-office/9b7a3a59-b584-43cf-95a7-4b248497ec7a/scratchpad/approve/rc5-tabs-extensions-v2/` (light-/dark-writer-extensions-tab.png show the tab bar and the Writer Extensions tab). The earlier `.../approve/rc5-tabs-extensions/` holds the Slides Extensions tab.
- Runtime checks:
  - check-document-tabs: pass.
  - check-ribbon-hst-commands: Slides pass. Writer and Sheets miss the convert and format tools, which another agent moved (Vietnamese utilities, 64ddc17).
  - check-feature-search: one failure, "Tập tin" vs the new "Tệp tin" (rename ccbc1bf).
  - check-ribbon-tabs: ran against a shared instdir that other agents relinked mid-run (libmergedlo at 12:13).
  - Rerun these in the RC run.
- The access-key snapshot is stale against the current shared tree (Extensions tab). Regenerate it in the RC run, once the tree matches main; regenerating now would freeze other agents' in-flight work into it.

**Checklist items (B)**
- **Branding** (CI .deb extracted, plus `check-no-libreoffice-ui.py`):
  - No visible LibreOffice/TDF in the UI: 0 unexpected mentions in 34 vi `.mo` files. The About link is overridden at runtime; the licence text keeps the legal attribution (allowed). `.desktop` Name/Comment fields are clean.
  - Remaining non-UI hits: `.desktop` search Keywords ("OpenOffice Writer/Calc/Impress"), `StartupWMClass=libreoffice-*`, the Windows policy registry key `Policies\LibreOffice`, compatibility option names ("OpenOffice.org 1.1"), and XML namespaces and comments.
  - **4 "github" references** fail the check's (d) rule, all in the HST extension and none in the UI: the BeVietnamPro OFL.txt licence, the pkcs11-modules.json `source`, an update_download.py comment, and `_GITHUB_PATH` in update_installer.py. **Owner decision:** allowlist or remove.
- **Network**
  - Local build, with network, 4-minute GUI session under strace: only system.hasontech.vn:443 (banner feed, 23 connects) and office.hasontech.vn:443 (update check, 2).
  - CI .deb in a clean ubuntu:24.04 container: only office.hasontech.vn:443, plus DNS.
  - Network blocked (local and container): only failed DNS lookups for those two hosts. The office stays up and shows the bundled banner.
  - The error report was not triggered; it is user-initiated. No telemetry.
  - The apparent offline "hang" was Impress's first-start template dialog (modal). Not network-related.
- **Right-click latency** (CI .deb build, linux-parity, default VCL, Xvfb):
  - Warm p95: Writer 330 ms, Sheets 199 ms, Slides 177 ms, against the target of 150 ms. Medians 63–124 ms. Outliers up to 2.2 s.
  - Shared server: load average about 8 of 32, two unrelated node services at 100% CPU.
  - Cold: the harness never found the HST window (5/5 timeouts per app), and `--vcl gen` detects no menu, so those are not measurable here.
  - **Open:** the warm values exceed the target, but only a quiet machine or real hardware can confirm a regression against the 24.2 reference (warm p95 about 35 ms with `gen`).
- The Windows SmartScreen note stays in the notes; the website already has it.

## Update 2026-11-06 (13:30–14:00): owner branding decisions. Nothing published.

**Commits on main** (pushed 7a45889..b02f716)
- 579931a `test(branding)`: `tests/runtime/check-no-libreoffice-ui.py` now scans line by line and reports every github line, not just the first one in each file. The `ALLOWED_GITHUB` entries give the exact file, the line regex and a reason:
  - OFL.txt copyright line.
  - pkcs11-modules.json `"source"` lines (PeculiarVentures / OpenSC).
  - The update_download.py docstring line.
  - update_installer.py: `_GITHUB_PATH`, `_REDIRECT_HOSTS` (2 lines), the host check and 2 docstrings. That file has 6 github lines; the old check only showed the first.
  - Against the shared instdir: PASS. Negative test: a new github comment in update_installer.py fails.
- b02f716 `fix(linux)`: new appended patch `hst-desktop-keywords.patch`.
  - It removes "OpenOffice Writer/Calc/Impress" from Keywords in writer/calc/impress.desktop. Keywords= is not translated (one line per launcher), so this covers all locales.
  - Draw, Base, Math and PDF had no such names.
  - Guard: new `scripts/linux/check-desktop-entries.py <deb>` runs after make-single-deb in both `ci-build.sh` and `build-linux.sh`. It fails on OpenOffice, LibreOffice or Document Foundation in Name, GenericName, Comment, Keywords or X-GNOME-FullName, in any locale. Unit test: `tests/unit/test_check_desktop_entries.py`.
  - On the earlier RC .deb it reports exactly the 3 old Keywords lines; on the patched sources it reports none.
  - Gates:
    - fresh-tarball apply ok (whole series including the new patch);
    - `check-access-keys --strict` 0 (CI mode, no tree);
    - CI-equivalent Quality on a clean clone: 83/0;
    - authored lines ok.
  - The shared tree still reports "inconsistent tree" (other agents' WIP); it was not touched, and the new patch is not yet applied there.
- Not changed: the legacy MIME type names "OpenOffice.org 1.0 …" (old sxw/sxc file types in openoffice.org.xml). They are not launcher keywords; the owner can decide later.

**Right-click latency re-measure:** `scratchpad/bin/quiet-latency.sh` runs in the background.
- It waits until both the 1-minute and 5-minute load are under 3, or until 23:00 Asia/Saigon.
- It holds `flock -s` on lo-make.lock for the whole run and samples the load every 5 s.
- It measures warm linux-parity on the dev instdir, on the earlier CI .deb and on distro 24.2 as reference.
- Output: `scratchpad/perf-quiet/`. The results will be added here.

## Final RC (2026-11-07): beta.5 = 5e49d28 on all platforms. Publishing handed to the main session.

**Assets**, all from 5e49d28. Verified copies in `scratchpad/beta5-release/` (`sha256sum -c` OK):

| File | sha256 | Bytes | Run |
|---|---|---|---|
| HSTOffice_1.0.0-beta.5_Linux_x86-64.deb | 9e0ac5aa5bcb9dfbfcf5d668d30b5b1ec721fa12ee2dce65b5cc5e94679caa33 | 199633464 | 42264930297 |
| HSTOffice_1.0.0-beta.5_Win_x86-64_en-US_vi.msi | 645f605aafc6999e4c29ca5c3f64cf44ffddfd11a06e74b4e0540cf3c1fdf219 | 228683776 | 42264925378 |
| HSTOffice_1.0.0-beta.5_macOS_arm64.dmg | 0959c057f27abc8838425c5ecdea9b15ce446da7779d34c452ec3127f20db4b2 | 288020145 | 42264935810 (signed) |
| HSTOffice_1.0.0-beta.5_macOS_x86_64.dmg | c1e798d8446a3894e897baebc04ad4d184627c5672cd7b8efec6aa29a60fdada | 296577659 | 42264935810 (signed) |

**Verification**
- Linux: clean Ubuntu 24.04 apt lifecycle 35/0, upgrade from the published beta.4 39/0; check-desktop-entries finds no hits in 9 launchers.
- macOS: build and sign succeeded for arm64 and x86_64.
- Windows smoke:
  - 42291906771: hst-first and libreoffice-first pass. upgrade-from-beta4 fails (soffice.com missing); that led to the owner's uninstall-first decision. commands failed on an MSYS path harness bug, fixed later.
  - 42311795292 (MSI agent): uninstall-beta4-then-install 5299/5299 files; recovery (msiexec /x, then reinstall) passes; the over-install is informational and loses 168 files.
- Invalid or cancelled runs, none of them assets:
  - 6406b09: Linux 42239403106 cancelled; macOS 42239412591 superseded.
  - dbb19c1: 42255021273, 42255029858 and 42255035883 cancelled.
  - 423412b: 42299181044 and 42299189742 were preflight only; 42302085004, 42302091113 and 42299185393 were cancelled.
- Shared tree at 5e49d28, 173 patches, check = 0. vi .mo has no "Tập tin" (NFC/NFD). Start/splash subset: no-libreoffice-ui, defaults and ribbon-tabs 41/0 all pass.
- Runtime suite (on a copy of 6406b09/744d843, plus reruns on 5e49d28 at 2400x1200):
  - Pass: ribbon-tabs/contextual/chevron/hst-commands/keytips/home-fit, backstage 117/0, backstage-flows, document-tabs, vietnamese-utilities 44/0, language-selection 55/55, shortcuts 58/58, msoffice-shortcuts and save-format, modifier-keys, dialogs-sheets/slides, writer-rulers, error-report 39/0, update-notify/outcome/policy, VBA editor/forms/events/save-format, pdf-viewer, usb-token-setup, template-lists/manager, style-gallery, nd30-search, start-center-banner, vi-spelling, window-title.
  - Stale tests, product correct:
    - feature-search and nd30-entry: they expect the old folded Home block.
    - vi-intro: old Start Center tagline.
    - extensions: expects 1 submenu; the Tiện ích tiếng Việt submenu is new.
    - templates: the 5 register books have no Print_Area on purpose since a28a0fd.
    - ribbon-banner fallback: expects catalogue[0].
  - Cosmetic: banner slot 360x125 in Writer/Calc.
  - Harness or timing: ribbon-panel Writer paint timing.
  - Open for the template owner:
    - template-layout: body top 20.61 mm, công văn bottom 282.7 mm since the contact footer.
    - templates-multipage: danh-muc-ho-so ODT copy moves 1.3 mm.
    - sheets-page-tab: the dialog is 963 px wide, wider than 1366x768 allows.
    - VBA writer 25/28.
  - Not rerun after the 1600-px display issue: update-lock, update-install, digital-signature, banner-service, dialogs-writer (timeout).
- Access keys: Text Import fixed (8200c11); Fill Series N accepted as an exception.

**Known issues for beta.5**
- Windows: installing over beta.1–4 breaks the install (168 files missing). Uninstall first; the notes, download page and diem-moi say so; 1.0.0 fixes it.
- Right-click latency: not re-measured on a quiet machine (load stayed 5–12 all night).
- check-branding --install-root: about 2,974 raw-text matches in licence texts, headers and DTDs (allowlist globs). The UI check passes.

**Audit table** (A own / B changed / C kept): see `fullstack-developer-261106-2400-windows-coexist-remaining.md` §"(A) already HST's own · (B) changed now · (C) kept on purpose".

**Real-PC test (Windows)**: Settings → Apps → HST Office → Uninstall (beta.4) → run the beta.5 .msi → open Writer/Sheets/Slides → re-pin the taskbar. Beta.4's "Cập nhật ngay" will not appear on Windows: the feed has no installers.windows.

**main**: d420547 (RELEASE_CHECKLIST "draft → gh release download → hosting only") and 3c5c03b (website: beta 5 on all platforms, served from the site). Quality 97/0 locally.
