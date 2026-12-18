# Batch 5 integration: rc/1.0.2-batch5

Ngày 14/11/2026 (giờ Asia/Saigon). Worktree `/home/wt-batch5`. Base `origin/rc/1.0.2-batch4` (d071caa). Nhánh đã đẩy lên origin.

## Tóm tắt (tiếng Việt)

- **Đã gộp:**
  - Đủ 19 nhánh được giao.
  - Các nhánh điều phối viên cho phép sau đó: update-report-5, windows-token-certs (cherry-pick 2 commit), privacy-links, website/privacy-page, error-report-install-id, vi-animation-hieu-ung, error-report-11, banner-always-visible, banner-illustrations, harness-no-blind-keys, page-setup-dialog (5aafbe1) và pdf-open-under-load (chỉ có test).
  - ER-6 đã gộp lại tới 12cccf1.
  - Đầu nhánh hiện tại: **4846cf9**, đã đẩy lên origin.
- **Không gộp:**
  - windows-authenticode-sign (chưa có chứng thư ký mã).
  - Các nhánh probe/s*/test.
  - welcome-deferred-modal (chờ chủ dự án duyệt) và custom-titlebar (không bao giờ gộp).
  - Các nhánh sản phẩm còn lại (set-as-default, er6-followups, ...) chờ train đạt và báo cáo của agent phụ trách.
- **Danh sách patch (series) chỉ nối thêm:** không xóa, không đảo dòng nào của batch4. Chỉ bỏ `hst-sheets-print-scaling-ribbon.patch` theo yêu cầu.
- **Đã làm lại 9 patch** cho khớp thứ tự series mới; chi tiết ở bảng dưới.
- **Kiểm tra tĩnh đều đạt ở 4846cf9:**
  - fresh-apply, gla11y, bố cục ribbon (kiểm ở c286420).
  - Unit test 2110 OK, authored-lines 0, check-workflows ok, ui-po-runs 0, access keys --strict 0.
- **Build:**
  - Linux và Windows build từ cùng một commit ở mỗi vòng: 0545f0f, 9a2e846, ad72544.
  - check-mo-fresh luôn 0 tệp cũ.
  - Các bản build đã được ghim.
- **Kiểm thử chạy thật trên ad72544:**
  - HST4 đạt hết.
  - Linux đạt hầu hết, trừ hai lỗi đã có từ trước:
    - **ui-mode-tabs treo:** deadlock clipboard của gtk3 khi mở tài liệu qua UNO. Bản sửa nằm ở er6-followups; chạy lại sau khi gộp nhánh đó.
    - **nd30-insertion dừng sau 39 PASS:** đã giao cho một debugger.
  - banner-everywhere đạt 50/50, sau khi sửa harness dùng bus AT-SPI riêng cho mỗi lần chạy.
  - HST5 chưa chạy được vì khóa console bị nhánh khác giữ.
- **Đính chính:** lỗi window-modes trên Linux trước đây **không phải** lỗi sản phẩm. Driver chạy song song của tôi đặt PORT sai chỗ, nên các lần chạy dùng chung một cổng. Đã sửa bằng `--port`.
- **macOS:**
  - Build arm64 và x86_64 đạt.
  - Môi trường ký chỉ cho phép main, và chủ dự án quyết định chỉ ký trên main. Workflow đã được sửa để bản rc bỏ qua bước ký kèm thông báo.
  - Probe save-replace phát hiện **office crash khi đóng tài liệu cuối cùng**. Lỗi này có từ bản 1.0.1, đã giao cho debugger.
  - Sẽ chạy một lượt macOS chung với bản sửa crash.
  - Workflow probe save-replace đã được đưa lên main (đúng 1 tệp, chủ dự án duyệt).
- **CppunitTest_sc_uicalc2 crash ở testTdf124818:** đã có từ batch4. Đang chạy build gốc upstream (series rỗng) để so sánh.
- **Bảo mật/phát hành:**
  - Đã commit khóa công khai ký gói Linux.
  - Cổng ký báo lỗi nếu có khóa mà thiếu secret.
  - Bản phát hành từ chối gói Linux chưa ký.
- **Quyền riêng tư:**
  - PRIVACY đã được chủ dự án duyệt.
  - Trang quyen-rieng-tu trong batch5 có thêm câu về mã máy ẩn danh. **Không đăng trang này trước khi phát hành 1.0.2.**
  - Khi gộp main vào batch5 lúc phát hành, nhớ chạy lại build-install-guide.py.

## Merged (first-parent order)

| Commit | Merge / change |
|---|---|
| 022d6c8 | fix/error-report-6 @4d529f9 |
| 5f7dffc | feat/window-mode-option @270310f (series union) |
| c39e59f | fix/error-report-7 @9b11226 |
| e72b1fd | fix/error-report-9 @02ac37f |
| 9603c6f | fix/error-report-10 @5e54fc7 (series) |
| ec33419 | fix/hide-engine-version @d505b54 (code conflict, below) |
| a3f6bc4 | fix/large-file-open @e081032 |
| afb4fb0 | fix/recovery-durability @64574e4 (README, overrides, series) |
| 71a1a79 | fix/docx-import-perf @fde3f73 |
| d96ec5a | fix/linux-xlsx-open-close-lag @2a97c2e |
| 444949a | fix/pdf-signature-appearance @ae4c472 |
| 8283a04 | fix/sheets-excel-formula-conventions @a7c4d00 (manifest, overrides) |
| 8750c46 | feat/sheets-print-fit-columns @d72771a |
| 0c9bedc | feat/ribbon-ux-rework @cf5e423 (FeatureSearch.xcu, dispatch.py) |
| 189fb2d | drop hst-sheets-print-scaling-ribbon.patch; its test points at hst-ribbon-ux-calc.patch |
| 821290e | feat/citations @39ef7db (includes the PRIVACY text commit, approved by the owner on 14/11) |
| 3dd8627 | feat/mail-merge-ux @ca8ba63 (25 help pages) |
| a0ea007 | feat/sheets-convert-to-number @a799b07 (README, FeatureSearch, help page chain) |
| 11ac430 | feat/linux-rpm-appimage @1129379 |
| e6b34e4 | feat/build-infra-parallel @4e8d662 (ci-build.sh, workflow_build_rules) |
| b2ab2d9 | ci: macOS save-replace probe passes check-workflows (actions: read, if-no-files-found error) |
| 4c7d6bc, 0d449e8 | fix/windows-token-certs 33554d7, 286b68e cherry-picked with authorship; series lines appended at the end |
| dbe4da3 | regenerated patches (below) |
| 883486f | tests/help integration fixes (shared UNO stub, recovery series test, help sidebars) |
| dc4ff4d | fix/update-report-5 @8d2cf47 |
| 2486bac | vi-overrides: 63 superseded batch-4 rows dropped (no branch row lost) |
| 5996143 | help Lệnh quen thuộc: Fit to Page is now Thu phóng |
| 8bf7714 | mail-merge generator: few-command Mailings groups are large buttons (ribbon rule of 13/11) |
| 0dc7f02 | FeatureSearch duplicate node "percent" renamed (both commands searchable) |
| 8721f4a | fix/pdf-signature-appearance @ba21632 (check split) |
| 0f8a26c, 904b11b | feat/build-infra-parallel @a8a517e, @41d8bef (queue split, import os) |
| 0545f0f | hst-hide-engine-version.patch: ReadMe version via $(file <) (Windows make cannot run awk); also on fix/hide-engine-version as 67b9cd5 |
| 914fd2f | Linux packaging public key data/hst/RPM-GPG-KEY-hasontech (fpr 8FA2DAFC493AD9D02430F8D89A9FF0C36A2E3617); also on feat/linux-rpm-appimage as fbe5001 |
| bc4e970 | signing hardening: gate fails when HST_LINUX_GPG_FINGERPRINT is set without the secret; collect-release-assets requires the complete signed Linux set while the key is committed (check-linux-signed-set.sh); new workflow rule and 8 tests |
| e078234 | PRIVACY: pending-approval note removed (approved) |
| cef04b6, 55ccf90 | website/privacy-page @129879a, @498784d |
| 603708a | feat/privacy-links @b015060 (+hst-about-privacy-link.patch) |
| 21f32e0, 14d9f3d, 62c3f0f | fix/error-report-6 @8ef4810, @d4283dc, @12cccf1 (test-only) |
| 9a2e846 | feat/error-report-install-id @cef024e (PRIVACY, Update.xdl, quyen-rieng-tu) |
| 8e463c8 | fix/vi-animation-hieu-ung @e425bde |
| 906e3b3 | access-key snapshot regenerated |
| 5b2bfd0 | fix/error-report-11 @e4d6c95 (+hst-no-startup-opencl-test.patch) |
| 53dcaa9, 9333088 | vi label "Thẻ hay cửa sổ riêng" without ellipsis (override, snapshot, help) |
| c286420 | feat/banner-always-visible @72982e2 (history kept) |
| ad72544 | windows smoke: welcome sweeper in the tab section; script split under 199 lines |
| ae6b228 | feat/banner-illustrations @871e8cf (owner-approved; banner unit tests OK, render check 46 outputs OK) |
| 2c7ac80, 4b269da | fix/harness-no-blind-keys @a2a99d9, @bcebaeb |
| be1a55f | windows smoke close_dialog: WM_CLOSE / endExecute via windows_gui_dialogs, no keystrokes |
| b1f1e1a, a371961 | fix/page-setup-dialog @6989282, @5aafbe1 (+hst-sheets-sheet-options-launcher.patch) |
| 186973d | check-ui-po-runs: the neighbour's `#: X.xcu` reference line counts as its source (false positives gone) |
| 0057f42, d20dcc2 | help and website diem-moi: icon style is under HST Office > Diện mạo (website deploys with 1.0.2) |
| d6b77d9 | fix/pdf-open-under-load @29c1af1 (tests only: hst_gui refuses a foreign office; window-modes --port) |
| b259d52, 8cb1da9 | macOS signing only on main (owner decision): sign job skipped off main with a "Signing skipped" notice; r1 old-profile upload only when its check ran; new rule and tests |
| 5bb95ab | app-launchers probe opens a committed .odb (tests/fixtures/base/probe.odb); database creation is removed from the product |
| 4846cf9 | banner-everywhere: each run uses its own AT-SPI bus (AT_SPI_BUS_ADDRESS from its private session) |
| 4d89d89 | fix/welcome-deferred-modal @c1eba26 (train 002 passed; Python only) |
| 5bf0f98 | feat/set-as-default @1b7a2d9 (train 002 at dcc18c5, later commits tests-only; HST4 23/23; +hst-set-as-default.patch) |
| 6f8fe6b | fix/nd30-insertion-stall @a3cfa54 (tests only: hang watchdog hst_gui_hang.py + unit test) |
| cf9b7fc | fix/pptx-slideshow-compat @6a95084 (train 004; HST5 verified; +4 patches) |
| 0f379ac | fix/backstage-blank-pages @34a91b5 (train 004; +hst-backstage-page-allocation.patch) |
| df452b0 | fix/icon-stroke-weight @bc94fb8 (train 004; vcl_app_test passed; +hst-icon-theme-fractional-scale.patch) |
| 1e5afec | fix/macos-close-last-doc-crash @f2b16b9 (+hst-macos-main-menu-lifetime.patch; macOS run 43577101637 both arches; save-replace 11/11, close-last-doc 5/5; launchers green; r1 failed only on the unsigned-dmg signature step) |
| 8201672 | close-last-doc probe: explicit pgrep/pkill instead of a masked failure (check-workflows) |
| 34114af | fix/close-autosave-crash @fb9eec4 (train 008; +hst-crash-handler-bounded-flush.patch; 1.0.1 hung 8/22, fix 0/6) |
| 40a6fa3 | fix/error-report-12 @a5e5ffe (train 008; crash_signature matches the event to the marker pid) |

Not merged: feat/windows-authenticode-sign (no code-signing cert), probe/*, s*/*, test/*.

## Conflicts and resolutions

- **patches/libreoffice/series:** union in merge order at every merge. `git diff batch4 -- series` removes 0 lines. The only line removed from a branch is hst-sheets-print-scaling-ribbon.patch, as instructed.
- **l10n/vi-overrides.jsonl, META-INF/manifest.xml:** union. A union pass kept 64 duplicate keys (batch-4 row next to the branch-edited row). The 63 batch-4 copies were dropped and no branch-specific row was lost (checked per branch). The one remaining duplicate is pre-existing in batch4 with identical text.
- **error_report_crash.py:** imports session_facts/heartbeat plus app_name. **test_error_report_send:** recovery-list wording with "HST Sheets".
- **README.md:** tab bullet from window-mode, recovery bullet from recovery-durability, citations bullet, tools bullet from convert-to-number.
- **dispatch.py:** recovery-durability's ON_USE table (adds UnsavedDocuments) folded into ribbon-ux's NO_DOCUMENT/_run_safely, plus the citation imports. **actions.py:** import union.
- **FeatureSearch.xcu:** both node sets kept (print scaling, window modes, text-to-number, ribbon-ux sets).
- **Help pages (25):**
  - Sidebar/TOC `<li>` union per section.
  - Page chain csv → bang-tinh-in → bang-tinh-so-dang-van-ban → trinh-chieu.
  - All sidebars rebuilt from the union, so every page lists Lệnh quen thuộc, Trộn thư, In vừa trang, Số dạng văn bản and Trích dẫn.
- **ci-build.sh and workflow_build_rules.py:** stages deps/extract/patch/configure/fetch/build/check-translations/package/rpm-appimage.
- **install-id branch:**
  - PRIVACY.md: install-id wording plus the public-page paragraph.
  - Update.xdl: install-id note plus the privacy link and layout.
  - quyen-rieng-tu/index.html: exactly 498784d plus the three install-ID sentences. **Do not deploy before 1.0.2.**

## Regenerated patches

Each was rebuilt on the series applied up to it. Added/removed lines are the same unless noted.

| Patch | Why | Change |
|---|---|---|
| hst-recovery-durability | window-modes appended applyWindowModes in documenttabs.hxx | freezeLayout placed after it; offsets only |
| hst-sheets-qa-expectations | large-file-open already adds the "Vietnamese" testFunctionLists row | duplicate row dropped |
| hst-tipoftheday-hst-tips | app-names-en-us renamed upstream tips (Sheets/Slides) | removed lines follow the renames; HST tips identical |
| hst-pdf-viewer-toolbar-ux | signature-image changed the button list | one merged connect_clicked list |
| hst-backstage-ux | unsaved-documents added m_xInfoUnsaved | merged button list |
| hst-ribbon-mail-merge | generator rerun on the reworked Mailings tab; then large buttons in Tạo / Bắt đầu trộn thư (ribbon rule) | generator changed (8bf7714) |
| hst-sheets-text-to-number | scalc.suppr tail moved | suppr line after the ribbon lines |
| hst-pdf-sign-failure-detail | made on s0/integration; fuzz 1 on the new series | context only |
| hst-hide-engine-version | Windows build: `$(shell awk)` fails under the native make (CreateProcess cannot run cygwin's symlinked awk) | `$(file <)` + make text functions, tested on make 4.2.1 (HST4) and Linux |

Token-certs: hst-windows-csp-token-keys.patch is appended at the end (no other patch touches its files). It includes the UnpackedTarball_xmlsec.mk registration of the nested hst-mscng-capi-token-keys.patch.1, which dry-runs clean on xmlsec1-1.3.12.

## Static checks (latest: c286420 / ad72544)

- fresh-apply2.sh: last line 0.
- gla11y-fresh-tree.sh: 0 fatals in every module; check-ribbon-layout --tree: 0 broken rules.
- tests/unit: OK (2061+, 11 skipped; system python3, since the venv lacks numpy).
- At a371961: 2106 run, 1 error, a temp-directory cleanup race in test_update_helper_linux_packages under load ~26. It passes 5/5 alone, so it is a flake.
- At 4846cf9: 2110 OK (11 skipped). check-workflows ok (21), authored-lines 0, check-ui-po-runs 0.
- check-authored-lines: 0. The build-queue and pdf-signature-box splits came from their owners; the smoke split is mine.
- check-workflows: ok (21). check-doc-links: ok. check-access-keys --strict: 0.

## Builds

| Commit | Linux (.deb .rpm .AppImage) | Windows MSI | check-mo-fresh |
|---|---|---|---|
| 904b11b | cancelled (rebuilt together with the Windows fix) | q261114-064222-4fca failed: readlicense_oo `$(shell awk)` | - |
| 0545f0f | q261114-070751-2091 | q261114-070752-34a5 | 34 checked, 0 stale |
| 9a2e846 | q261114-093804-d51a | q261114-093805-30a2 | 34 checked, 0 stale |
| ad72544 | q261114-114012-1288 | q261114-114012-ca75 | 34 checked, 0 stale |

Pinned (reason: batch5 smoke evidence): d51a, 30a2, 1288, ca75. Commits after ad72544 are not rebuilt yet: tests, help, website and workflows, plus the page-setup patch, which waits for the final train.

## Smoke results

### 0545f0f (round 1)
- **Linux (Xvfb, extracted .deb):**
  - roundtrip docx/xlsx/pptx with Vietnamese text 9/9; ui-mode-tabs 7/7; nd30-insertion 112/112; sheets-formula 208/208; print-scaling 30/30; pdf-signature-box 7/7; docx-word-interop 21/21; first-calc-under-dialog PASS.
  - AppImage --version OK; SHA256SUMS OK.
  - window-modes: flaky under load (see "Flakiness").
- **HST4 (kiemtra own session):** windows-smoke 34/34, ui-mode-tabs 7/7, print-scaling 30/30, pdf-signature-box 7/7.
- **HST5 (console lock):** window-modes 13/13.

### 9a2e846 (serial, after the builds)
- **Linux:** roundtrip 9/9, ui-mode-tabs 7/7, window-modes 15/15, sheets-formula 208/208, print-scaling 30/30, pdf-signature-box 7/7, docx-interop 21/21, first-calc PASS.
- **Linux nd30-insertion:** 39 PASS, 0 FAIL, then a stall killed at 40 min (load average ~23 from other builds); same as the ER-7 report.
- **HST4:** ui-mode-tabs 7/7, print-scaling 30/30, pdf-signature-box 7/7. **windows-smoke 33/34 raw**: "tabs: closing a tab shows the neighbour" failed 2 of 3 runs.
- **HST5:** window-modes 13/13.

### ad72544
- **HST4:** windows-smoke 34/34, ui-mode-tabs 7/7, print-scaling 30/30, pdf-signature-box 7/7, first-start-no-opencl PASS. The welcome sweeper fired once (at 108 s). That raw late-welcome failure is still counted (Flakiness 2).
- **HST5:** window-modes was not run. The console lock was held by er6f-followups the whole time.
- **Linux (serial, 13:41 to 14:55):**
  - roundtrip PASS, window-modes PASS, sheets-formula 0 failed, print-scaling PASS, pdf-signature-box PASS, docx-word-interop 21/21, first-calc-under-dialog PASS.
  - **ui-mode-tabs: FAIL (hang, known gtk3 clipboard deadlock).** Desktop.loadComponentFromURL over UNO builds the Writer ribbon on a cppu thread: attachFrame, SfxNotebookBar::StateMethod, SetNotebookBar, ToolboxController::bindListener, SwBaseShell::StateClpbrd, then gtk_clipboard_wait_for_targets. That call runs a nested GLib loop off the main thread while the main thread waits for the GLib context. The result was a blank document with no ribbon, hung for 20 min. Evidence: /data/hst-agents/batch5/hang-evidence. The fix is hst-gtk-clipboard-main-thread.patch on fix/er6-followups, and this stack was sent to that agent as a regression case. Rerun after er6-followups merges.
  - **nd30-insertion:** 39 PASS (the end of scenario 6), then the 2400 s timeout, the same as 9a2e846. **Root cause (debugger a34bd697, reproduced 2/2 under CPU load):** the same gtk3 clipboard deadlock as ui-mode-tabs. loadComponentFromURL(private:factory/swriter) builds the ribbon on a cppu thread, which reaches StateClpbrd and then gtk_clipboard_wait_for_targets. It is fixed by hst-gtk-clipboard-main-thread.patch on fix/er6-followups. Logs: /data/hst-agents/batch5/nd30-stall/.
  - **banner-everywhere:**
    - First run rc=133. The harness's GLib aborted: "AT-SPI: Couldn't connect to accessibility bus", for a bus under /root on the reused display.
    - Rerun on a fresh display: 50/50 PASS.
    - Fixed in 4846cf9: each run uses its own AT-SPI bus. Reproduced with a root launcher on the display: old harness 0/7, fixed 7/7.
- **macOS (run 43559065576 at ae6b228, workflow_dispatch, nothing published):**
  - Builds: arm64 success, x86_64 success.
  - **Sign jobs:** rejected by the macos-signing environment, which admits only main. The owner decided that signing and notarization stay main-only and run at the 1.0.2 release on main, as with 1.0.1. Since b259d52, rc runs skip the sign job and leave a notice.
  - **save-replace (43571032961): office crash, Signal 11** in AquaSalMenu::setDefaultMenu, called from AquaSalYieldMutex::doAcquire and DoYield. It happens when the last document created over UNO is closed (doc.close(True) raises DisposedException).
    - **Not new:** the same crash occurs on main's 1.0.1 build 43060602039 (baseline run 43574225817).
    - A debugger is assigned.
    - The workflow was added to main as 738685f8 (owner-approved, that one file only) so it can be dispatched.
  - **r1-auto-macos (43570528278):** did not run its checks. Its gate needs a successful build run, and the run counted as failed because of the sign rejection. Fixed by b259d52; needs a new rc run.
  - **app-launchers (43570530991):** every launcher check passed. One FAIL was in the probe's own setup step ("probe database stored"). On Linux the store works but close(True) raises CloseVetoException ("job still in progress"). Fixed by 5bb95ab: the probe uses a committed fixture. The close veto is moot because the product no longer creates databases (coordinator).

## Flakiness diagnosed (not integration regressions)

1. **Linux check-document-window-modes.**
   - Fails only under load. Run side by side under the same load, batch5 got 15/15 and the window-mode branch's own build got 4/7 FAIL.
   - The "Session terminated" lines are the harness's own SIGTERM (`hst_gui.stop` → `terminate`, then `kill`). bpftrace shows python3 → runuser; there was no OOM, no scope kill and no other agent's pkill.
   - Replacing the fixed sleeps with waits did not remove it. The failing runs show three extra untitled Writer documents created during the "PDF from outside" step, and the Start Center frame recycled.
   - **Correction:** this was not a product race.
     - My parallel driver (wm_driver.py) set PORT after runpy.run_path, and that never took effect.
     - So the parallel runs all used port 21994 and drove each other's office, which produced the blank Writer documents.
     - The driver now passes --port. fix/pdf-open-under-load (d6b77d9) makes hst_gui refuse a foreign office.
     - Run alone on its own port it passes: HST5 13/13, 9a2e846 15/15, ad72544 PASS.
2. **HST4 windows-smoke tab check.**
   - The deferred first-start welcome (welcome_job waits until no document loads) opened over the tab section, blocked CloseWin and kept the office from quitting.
   - Raw counts: 0545f0f MSI 1 of 2 runs, 9a2e846 MSI 2 of 3 runs (HST4 was compiling another agent's build at the time).
   - The harness now closes that dialog during the tab section (ad72544). A product look is assigned: a deferred welcome modal must never block close or quit.
3. **Linux nd30-insertion stall under heavy build load** (ER-7 report noted the same). It passes when load allows.

## Process and resource hygiene

- **HST4:** the print-fit agent's orphaned office (session 2) was stopped with the coordinator's approval: taskkill, then /F because session 0 cannot close windows. Session 1 (Admin) was never touched.
- **HST5:** the console lock was taken and released for each window-modes run.
- **My leftovers:** every office left by a failed smoke run was stopped (path D:\hst-test\batch5, session 2).
- **Linux:** each Xvfb (:151–:166) and bpftrace I started was stopped. Scratch is /data/hst-agents/batch5 (≤1 GB) and D:\hst-test\batch5 on HST4/HST5.

## Open items
- **CppunitTest_sc_uicalc2 crashes in testTdf124818, and it is not new in batch5.** It also crashes on rc/1.0.2-batch4 d071caa (q261114-010442-dc9a), fix/sheets-excel-formula-conventions and feat/set-as-default; no core file was captured. An upstream baseline is queued: probe/uicalc2-upstream-baseline (1646bd6), batch4 with an empty series, job q261114-142737-22ac. When it finishes, compare it with dc9a. If the baseline passes, bisect over the series. Candidates: hst-ribbon-ux-calc-commands, hst-ribbon-contextual-double-click, hst-sheets-text-to-number, hst-msoffice-shortcuts.
- **Release merge of origin/main into batch5.** Trial merges with 859ce1b and 5d88667 are clean: style.css v=32 everywhere, and the Windows installer hint line is removed. Also take 2c52f8d (/cai-dat/ pages, site_chrome menu split, style.css v=33, main.js v=9) and 8485f5e. At the release, rerun scripts/build-install-guide.py (installer names come from config.js).
- **Branches held** until a passed train and the owner agent's report: feat/set-as-default (after page-setup), fix/er6-followups (then rerun ui-mode-tabs), fix/pdf-toolbar-balance, fix/icon-stroke-weight, fix/keytips-office-parity, fix/close-autosave-crash, and feat/ribbon-adaptive (when the ribbon agent reports ready).
- **r1-auto-macos on rc runs (decision pending):** r1 needs a Developer ID-signed dmg (signature step; M1 Gatekeeper launch), and signing is main-only. Options: (a) record without failing when unsigned and mark Gatekeeper items as needing a signed build; (b) run r1 only on main at release.
- **Train 005 (18:14):** its Windows leg failed on D: space. My manual leg restart (q261114-182953-4889) also failed on space, before infra-1dcf9b1e made that an infra error. The infra agent reconciled it: nothing blamed, nothing counted twice, members carried to the next train. I no longer edit train state by hand.
- **Merge note:** feat/ribbon-adaptive 5fe2673f renames the Draw tab "Xuất/PDF" to "PDF" (intended; hst-ribbon-ux-impress-draw.patch). Branches whose ribbon checks still expect "Xuất/PDF" (check-ribbon-tabs, check-draw-pdf-edit; e.g. fix/icon-stroke-weight) carry stale test data. Resolve to "PDF" at merge.
- **fix/macos-close-last-doc-crash @f2b16b9 merge rule:** run 43577101637 builds both arches; check-close-last-doc passes; save-replace, r1 and app-launchers on ci/macos-b5-f2b16b9 are green (or any failure is shown to be pre-existing); the debugger confirms. Then merge with append-only series order, and delete the ci branch.
- **Held, to merge together with er6-followups after the combined run (verify/clipboard-close-combo, 20 nd30 load runs, 0 hangs and 0 crashes) and trains:** fix/border-window-dispose-order dba8bd4, fix/banner-detach-no-unlock.
- **Held:** fix/ribbon-launchers (4 Writer launchers disabled on Windows; needs a fix, a new train and the full Windows matrix). fix/pptx-slideshow-compat merges when train 004 passes at 6a95084 (HST5 verified; export items moved to 1.0.3).
- **fix/er6-followups is held.** Its clipboard patch removes the hang but crashed 3 of 12 nd30 load runs: SIGSEGV in ImplBorderWindow::Resize while closing a stored document over UNO. Merge only when a fixed commit shows 0 hangs and 0 crashes in at least 20 nd30 load runs, plus a passed train.
- **Backstage/ribbon merge order (all need a passed train):** 1) fix/backstage-blank-pages 34a91b58 (hst-backstage-page-allocation.patch), 2) feat/ribbon-adaptive, after its owner refreshes hst-ribbon-adaptive-compact.patch (it does not apply to batch5 now), 3) feat/backstage-print (hst-backstage-print.patch). The series is append-only in merge order. If the fix lands before ribbon-adaptive, only its series line sits earlier; confirm by fresh-apply.
- **Merge order (easy first, owner):** /home/office/plans/261114-1634-thu-tu-xu-ly-1-0-2/plan.md. Merge each branch as soon as its train passes. Tier 1: pdf-toolbar-balance (in the train again, its patch changed after train 001), backstage-blank-pages, icon-stroke-weight, ribbon-launchers, welcome-deferred-modal (now in the plan), set-as-default, macOS close fix, toolbar-two-rows, pptx-slideshow-compat. Then tier 2, then tier 3. er6-followups stays on hold.
- **Not to merge:** feat/custom-titlebar (never).
- **macOS:** one coordinated rc run proves both b259d52/5bb95ab and the setDefaultMenu crash fix (debugger a359197219441c735). It runs on a throwaway ci/ branch, batch5 plus their fix, or on batch5 once the fix merges; then r1, launchers and save-replace probes. Signing and notarization happen on main at the release.
- Run the 20-round UI-mode stress once on the final Windows MSI (not in the regular smoke).
- The quyen-rieng-tu page in the repo must not be deployed before 1.0.2 ships.
- The access-key snapshot must be regenerated from a patched tree **with the vi overlay** (merge-vi + apply-overrides). Otherwise it reports about 86 bogus problems.

## Status (15:30, 14/11)

Status: DONE_WITH_CONCERNS
Summary: rc/1.0.2-batch5 is at 4846cf9 and pushed. Every merge the coordinator approved is in, the series is append-only and the static checks are green. ad72544 is built and smoke-tested on Linux, Windows and macOS. Remaining failures are known, predate batch5 and have owners. The final train, rebuild, 20-round stress and the joint macOS run are waiting on held branches.
Concerns:
- ui-mode-tabs hang (gtk3 clipboard deadlock): fixed in er6-followups, which is not merged yet.
- nd30 stall: root cause is the same gtk3 clipboard deadlock; fixed in er6-followups (not merged yet).
- macOS close crash (present since 1.0.1): debugger assigned.
- sc_uicalc2 crash (present since batch4): upstream baseline job still queued.
- HST5 window-modes not run on ad72544 (console lock held by another agent).
- Scratch is kept for the next round: /data/hst-agents/batch5, D:\hst-test\batch5 on HST4/HST5, and the session scratchpad.
