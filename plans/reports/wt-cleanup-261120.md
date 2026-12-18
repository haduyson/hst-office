# /home/wt-* worktree cleanup — 20/11/2026 ~18:30 (Asia/Saigon)

Owner-approved. Removed with `git worktree remove` (no --force), then `git worktree prune`. No branches deleted.

## Counts
- Total /home/wt-* dirs: 241 (237 registered worktrees of /home/office + 4 other git repos)
- Removed: 167 (0 refused by git)
- Kept: 74 — referenced by rules/scripts/plans: 35; file modified <48 h: 25; uncommitted changes: 9; HEAD not on origin: 1; not a /home/office worktree: 4
- In use by a running process (all also kept for other reasons): wt-build-infra, wt-coat-icons, wt-coat-p05, wt-realwin-102
- Disk: / before 14.4 GB free (94 %), after 26.4 GB free (88 %) → ~12.1 GB freed (du-based 62 GB estimate overstated; build outputs live outside the worktrees)

## Uncommitted changes (kept; owner decides)
- `/home/wt-codex-c1-stale-tests` [codex/c1-stale-tests] 1 entries: ?? REPORT-c1-stale-tests.md
- `/home/wt-codex-c2-template-mm` [codex/c2-template-mm] 1 entries: ?? REPORT-c2-template-mm.md
- `/home/wt-codex-c3-branding` [codex/c3-branding] 1 entries: ?? REPORT-c3-branding.md
- `/home/wt-docsign` [detached@bf8efca3] 1 entries: M tests/realwin/remote.py
- `/home/wt-og-thumbs` [website/og-thumbnails] 6 entries: M  website/office.hasontech.vn/README.md;A  website/office.hasontech.vn/assets/img/og/trang-chu.jpg;M  website/office.hasontech.vn/index.html;M  website/office.hasontech.vn/scripts/og/pages.json
- `/home/wt-realwin` [test/real-windows] 1 entries: M tests/realwin/remote.py
- `/home/wt-rm102-p3` [rm102/p3-gallery-combos] 2 entries: M patches/libreoffice/hst-ribbon-ux-gallery-fit.patch;M tests/unit/test_ribbon_styles_gallery_states.py
- `/home/wt-rm102-p5` [rm102/p5-compact] 2 entries: M patches/libreoffice/hst-ribbon-mockup-compact.patch;M tests/unit/test_ribbon_mockup_compact.py
- `/home/wt-winsign` [feat/windows-authenticode-sign] 2 entries: ?? scripts/windows/sign-msi-remote.py;?? tests/unit/test_sign_msi_remote.py
- `/home/wt-coat-icons` [feat/hst-ui-coat-icons] 7 entries: M icon-themes-src/hst-modern/glyphs/stage-frame/sidebar-elements.svg;M icon-themes-src/hst-modern/metadata/frame-provenance.json;M scripts/brand/build-hst-icon-theme.py;M scripts/brand/hst_icon_frame_sheet.py
- `/home/wt-l10n-sol` [refactor/hst-l10n-catalog] 42 entries: M docs/L10N_GLOSSARY.md;M extensions/hst-vietnamese-tools/python/hst_office/ai_ribbon_map_uno.py;M l10n/vi-overrides.jsonl;M l10n/vi/sc.jsonl
- `/home/wt-realwin-102` [detached@bf8efca3] 1 entries: M tests/realwin/remote.py
  (wt-coat-icons, wt-l10n-sol, wt-realwin-102 are also kept for ref/recent reasons.)

## HEAD not on any origin ref (kept; work would be lost)
- `/home/wt-win-rc1-probe` [ci/windows-rc1-r1-build] 1b9d4356, clean tree

## Not /home/office worktrees (listed only)
- `/home/wt-sys-banner-imp` [feat/banner-impressions] d1cb445 (separate repo)
- `/home/wt-sys-integ` [s0/stats-integration] 2ca7ac9 (separate repo)
- `/home/wt-sys-linux-stats` [feat/linux-package-stats] 85867a8 (separate repo)
- `/home/wt-sys-update-stats` [feat/update-stats] 65ece6e (separate repo)

## Kept: referenced
/home/wt-103-bugs /home/wt-103-core /home/wt-103-equation /home/wt-103-features /home/wt-103-large-file /home/wt-103-mac-launchers /home/wt-103-mailmerge /home/wt-103-misc /home/wt-103-pdfpreview /home/wt-103-ribbon /home/wt-103-ribbon-custom /home/wt-103-sheets /home/wt-103-updater /home/wt-103-vnd-usd /home/wt-banner-imp /home/wt-batch4 /home/wt-build-infra /home/wt-citations /home/wt-citations-engine /home/wt-coat-icons /home/wt-coat-p05 /home/wt-coat-p09 /home/wt-coat-p10 /home/wt-custom-titlebar /home/wt-mail-merge /home/wt-module-windows /home/wt-pic-table-styles /home/wt-prev-versions /home/wt-r1-auto /home/wt-realwin-102 /home/wt-ribbon-adaptive /home/wt-ribbon-home-align /home/wt-ribbon-ux /home/wt-s0-integ /home/wt-telemetry-103 

## Kept: modified in last 48 h
/home/wt-103-a11ycrash /home/wt-103-banner-fit /home/wt-103-find-advanced /home/wt-103-insert-symbol /home/wt-103-large-docx /home/wt-103-measure-unit /home/wt-103-print /home/wt-103-printfix /home/wt-103-printspeed /home/wt-103-recovery /home/wt-103-ribbon-check /home/wt-103-ribbon-rc /home/wt-103-ribbon-verify /home/wt-103-sc-checks /home/wt-103-sfcrash /home/wt-103-skin /home/wt-103-start-center /home/wt-103-table-backspace /home/wt-103-unrepro /home/wt-103-userreports /home/wt-103-vi-inserttable /home/wt-coat-p03 /home/wt-coat-p04 /home/wt-coat-tokens /home/wt-l10n-sol 

## Removed (167)
wt-103-quality-ci wt-app-shortcuts wt-autofit wt-autosave wt-backstage-blank wt-backstage-print wt-banner-always wt-banner-art wt-banner-detach wt-batch1 wt-batch2 wt-batch3 wt-batch5 wt-border-dispose wt-brand-version wt-bs-info-empty wt-build-infra-dev wt-c1-smoke wt-calc-start-crash wt-close-crash wt-codex-c15 wt-codex-c16 wt-codex-c17 wt-codex-c19 wt-coexist wt-com-auto wt-doctien-dong wt-docx-inline-pos wt-docx-ole-export wt-docx-perf wt-docx-shape-hidden wt-draw-ribbon wt-engine-version wt-er6f wt-exttab wt-file-button wt-fileview wt-fix-rpm-sign wt-fix-smoke-pump-dialogs-only wt-fix-version-string wt-flaky-update-helper wt-guide-templates wt-guide-web wt-harness-keys wt-harness-modal-safe wt-help-tcc wt-hieu-ung wt-hst4-build wt-hsto10 wt-hsto11 wt-hsto12 wt-hsto14 wt-hsto6 wt-hsto7 wt-hsto9 wt-icon-weight wt-iconaudit wt-install-guide wt-install-id wt-keytips wt-large-office-condformat-fill-cache wt-large-office-condformat-row-cache wt-large-office-open wt-large-open wt-large-open-ship wt-large-text wt-linux-gst-dfb-sink wt-linux-margin-crash wt-linux-pkgs wt-linux-slow-xlsx wt-local-linux-build wt-mac-close wt-mac-r1 wt-mac-r1b wt-mac-rc1 wt-mac-reopen wt-main-merge-102 wt-menu-terms wt-nd30-int wt-nd30-lag wt-nd30-popup wt-nd30-stall wt-no-cli wt-no-printer-wait wt-number-words wt-page-setup wt-pdf-balance wt-pdf-load wt-pdf-selection wt-pdf-thumb wt-pdf-toolbar wt-policy wt-pptx-show wt-prev-dedupe wt-print-fit wt-privacy-links wt-privacy-page wt-quality wt-r1-a11y wt-r1-green wt-recovery wt-recovery-session-end wt-rel101 wt-release-101 wt-release-102 wt-relnotes-102 wt-report-install-id wt-rev-int wt-ribbon-g10-menus wt-ribbon-gaps wt-ribbon-launchers wt-ribbon-mockup-102 wt-ribbon-regrow-chain wt-ribbon-tooltips wt-ribbon-zoom-labels wt-rm102-engine wt-rm102-p2 wt-rm102-p4 wt-rm102-p6 wt-rm102-p7-draw wt-rm102-p7-sheets wt-rm102-p7-slides wt-rm102-p7-viet-icons wt-rm102-p7-writer wt-rm102-p8 wt-rm102-p8-044 wt-rm102-p8-045 wt-rm102-p8-046 wt-rm102-p8-049 wt-s1-pdf wt-s2-win wt-s3-macupd wt-s4-review wt-s4-ux wt-s6-engine wt-s7-icons wt-set-default wt-sheets-excel-fn wt-sheets-formula wt-sheets-lambda wt-sheets-numerr wt-sheets-regional wt-sheets-xlsxvalues wt-shortcut-parity wt-shortcut-vba wt-sig-overlap wt-slow-start wt-smoke-help wt-suite-fix wt-teptin wt-text-to-number wt-toolbar-two-rows wt-tplaudit wt-update-fix wt-upgradecode wt-vi-default wt-vnutil wt-web-tcc wt-welcome-modal wt-wheel-scroll wt-win-close-crash wt-win-open-verb wt-win-r1 wt-win-rc1 wt-win-token-certs wt-wincoexist wt-window-mode 

## New convention
- Created empty `/home/wt/`. Rule added to `/data/hst-agents/common-rules-103.md` (section "Worktree location"): new worktrees under `/home/wt/<agent-or-branch-name>`, `git worktree remove` after pushing, never create `/home/wt-*`. Existing kept worktrees not moved.

## Method notes
- Refs: grep of common-rules-103.md, wt-build-infra/scripts, wt-realwin-102/tests, /root/.claude/rules, crontab, systemd units, all plans/**/plan.md + phase*.md (status not filtered: conservative).
- Recent: `find -newermt '48 hours ago'` over whole tree. Processes: /proc/*/cwd + /proc/*/fd, re-checked right before removal. Origin: `git for-each-ref --contains HEAD refs/remotes/origin` after `git fetch --all`.

## Unresolved
- Owner: decide on the 9 dirty + 1 not-on-origin worktrees (commit/push or discard).

## Archive + removal of dirty/unpushed worktrees — 20/11/2026 ~19:00 (owner-approved ~18:40)
Method: re-checked /proc cwd+fd (none) and no file modified <48 h; secret scan of every changed/untracked file (no credentials, keys, tokens, cert material; only LAN test-PC IPs + ssh key *path*, already present in tracked file; test uses a dummy thumbprint and example.vn TSA URL). New branch at HEAD, `git add -A`, commit `wip(archive): keep uncommitted work from <name> before worktree cleanup`, push (no force), verified origin SHA == local and files present via `git cat-file`, then `git worktree remove` (no --force; none refused), `git worktree prune`. No branch deleted.

| Worktree | Archive branch (origin) | Commit | Files |
|---|---|---|---|
| wt-codex-c1-stale-tests | archive/wt-codex-c1-stale-tests-261120 | 3eb774bb | REPORT-c1-stale-tests.md |
| wt-codex-c2-template-mm | archive/wt-codex-c2-template-mm-261120 | e16ebdb2 | REPORT-c2-template-mm.md |
| wt-codex-c3-branding | archive/wt-codex-c3-branding-261120 | f8867d34 | REPORT-c3-branding.md |
| wt-docsign (detached bf8efca3) | archive/wt-docsign-261120 | 14dae3b9 | tests/realwin/remote.py (HOSTS adds hst3/hst1, hst5 IP change) |
| wt-realwin | archive/wt-realwin-261120 | 330ec09c | tests/realwin/remote.py (same diff as wt-docsign) |
| wt-og-thumbs | archive/wt-og-thumbs-261120 | 8cb81b7b | website/office.hasontech.vn: README.md, assets/img/og/trang-chu.jpg, index.html, scripts/og/pages.json, scripts/og_meta.py, scripts/render-og-images.py |
| wt-rm102-p3 | archive/wt-rm102-p3-261120 | 72417c1b | patches/libreoffice/hst-ribbon-ux-gallery-fit.patch, tests/unit/test_ribbon_styles_gallery_states.py |
| wt-rm102-p5 | archive/wt-rm102-p5-261120 | c128afcd | patches/libreoffice/hst-ribbon-mockup-compact.patch, tests/unit/test_ribbon_mockup_compact.py |
| wt-winsign | archive/wt-winsign-261120 | dd58fb1f | scripts/windows/sign-msi-remote.py, tests/unit/test_sign_msi_remote.py |
| wt-win-rc1-probe | archive/wt-win-rc1-probe-261120 | 1b9d4356 | (clean; local-only HEAD pushed as-is) |

All 10 removed. /home/wt-* worktrees registered now: 60.
Untouched (active/infra): wt-coat-icons, wt-l10n-sol, wt-build-infra, wt-realwin-102. wt-realwin-102 `git diff --stat`: `tests/realwin/remote.py | 2 +-` (identical to the archived wt-docsign/wt-realwin diff).
Note: the push of archive/wt-docsign-261120 was rejected once by GitHub ("remote rejected … (failed)"); a plain retry succeeded.
