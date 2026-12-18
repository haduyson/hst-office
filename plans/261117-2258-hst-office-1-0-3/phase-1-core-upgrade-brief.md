# Phase 1 brief: upgrade the LibreOffice core 26.8.1.1 → 26.8.3.1

You are the phase-1 worker for HST Office 1.0.3, a LibreOffice-based office suite. Work autonomously until done or truly blocked. Timezone Asia/Saigon. Write reports in Vietnamese with full diacritics; keep code, commits and comments in English.

## Goal
HST Office runs on LibreOffice 26.8.3.1 with every HST behaviour intact. HST behaviour is the 440 patches in `patches/libreoffice/series`, plus overlays, l10n, branding and extensions. No HST feature may regress. 26.8.2 fixed 19 CVEs, so this upgrade is a security priority.

## Where
- Worktree: `/home/wt-103-core`, branch `feat/lo-26.8.3.1` (from origin/main 288b581b). Commit and push this branch as you go; use conventional commits with no AI references. NEVER push to main, NEVER force-push, NEVER touch `/home/office` (except writing reports).
- New tarballs are already downloaded, with `.asc`: `/data/hst-upstream/dl-26.8.3.1/` (core, dictionaries, translations, help).
- Old extracted tree: `/data/hst-upstream/libreoffice` (26.8.1.1, read-only).
- 1.0.2 patched tree for reference: `/data/hst-agents/integrator-102/fresh` (read-only).
- Earlier research: `/data/hst-agents/ribbon-103-redesign/lo-release/bao-cao.md`.

## Rules (mandatory)
- Never build on this server. Build only via `bash /home/wt-build-infra/scripts/build-queue.sh submit|wait|status|compare` (see `--help`). The SHA is pinned at submit, so push first. Unit tests: `submit --test '<targets>'`, then `compare <baseline-id> <branch-id>`. The baseline is the 1.0.2 release build of 25a1c42b; find its ids with `build-queue.sh list`.
- Run `scripts/patches/gla11y-fresh-tree.sh` before submitting any build whose patches touch `.ui` files.
- Never copy whole build trees around. One extracted 26.8.3.1 tree is fine: put it at `/data/hst-upstream/libreoffice-26.8.3.1`. Keep disk use under 25 GB total and delete scratch when done.
- Find out how the build slots (VM103 Linux, HST4 Windows) and CI (macOS, `.github/workflows/desktop-macos.yml`) obtain the upstream source: the lock file and/or tarball URLs. Make them use 26.8.3.1.
- No secrets in logs or reports.

## Steps
1. Verify each tarball's sha256 and GPG signature, if a key is available; note in the report if it isn't. Update `upstream/libreoffice-lock.json` with:
   - version and git tag;
   - the commit, from `git ls-remote --tags https://git.libreoffice.org/core libreoffice-26.8.3.1`;
   - the tarballs and their sha256;
   - `verifiedAt` 2026-11-17.
   Update any other place that pins 26.8.1.1: grep the scripts, CI workflows, build_infra, docs and tests. `scripts/check-source-lock.py` must pass.
2. Extract core and translations into the new tree.
3. Conflict map. From the two upstream trees, list the files that changed between 26.8.1.1 and 26.8.3.1, intersected with the files the series touches. Write that list to the report.
4. Run `HST_LO_SRC=/data/hst-upstream/libreoffice-26.8.3.1 scripts/apply-patches.sh --check`, then apply. For every patch that fails or needs fuzz:
   - regenerate it against 26.8.3.1, keeping the same intent and the same file name and series position;
   - if upstream already contains the fix, drop the patch and record why.
   Also check the overlays (`scripts/overlay`, l10n `.po` overlays) and anything else applied at build time.
5. Re-run the repo's own checks that apply here, e.g. `scripts/ci-quality.sh` and `tests/unit`, as far as they run without a build.
6. Push, then submit Linux + Windows builds and the CppunitTests the 1.0.2 baseline ran. Fix every failure caused by the upgrade, and compare against the baseline: no new test failures. Trigger the macOS CI build for the branch, both arm64 and x86_64. If you cannot trigger it, say so with the exact `gh` command needed.
7. Smoke test on HST5 via the build output, using the existing probe/smoke tools in `scripts/` and `tests/runtime`:
   - start Writer, Sheets, Slides and Draw;
   - open and save docx/xlsx/pptx;
   - check the ribbon renders the same as 1.0.2;
   - check PDF export works;
   - check About shows no engine version.
   HST5 console rule: hold `C:\hst-test\console-lock.txt` (agent name + start time; wait if it is present and < 2 h old; delete it when done).
8. Run `scripts/check-branding.py --release`. Update `docs/BUILD_MATRIX.md` (the core version per release table: 1.0.3 → 26.8.3.1) and the README line that says 26.8.1.1.

## Report
Write `/home/office/plans/261117-2258-hst-office-1-0-3/reports/phase-1-core-upgrade.md` (Vietnamese, ≤ 150 lines) covering:
- the conflict map;
- every regenerated or dropped patch, with the reason;
- the build ids and test-compare results;
- the smoke results;
- open issues.

Update it as you go, so a restart can resume from it. End the report with:
```
Status: DONE | DONE_WITH_CONCERNS | BLOCKED
Summary: …
Concerns/Blockers: …
```
If you are blocked on something only the owner can decide, stop and write it under Blockers. Do not guess.
