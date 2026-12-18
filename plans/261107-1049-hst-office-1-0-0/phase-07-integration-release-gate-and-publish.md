# Phase 07: integration, the RC builds, the owner's real-machine checks and publishing

**Stream:** S0 (release captain), the only writer of the shared release files. **Depends on:** all phases for RC1.
**Agent wall-clock:** 8–12 h, spread over the week. **Builds:** RC1, and RC2 if needed (one full 3-platform cycle each),
plus the windows-smoke scenarios.

## Files owned by S0
- `patches/libreoffice/series` (**sole writer**: streams hand over their patch file and the line to append), `VERSION`,
  `data/hst/release.json`.
- `docs/RELEASE_CHECKLIST.md`, `docs/BUILD_MATRIX.md` (S2 supplies the Windows text), `docs/CI.md`,
  `docs/releases/v1.0.0.md`, `README.md` (the status line still says no release exists), `scripts/ci-quality.sh`, and
  `.github/workflows/{desktop-linux,desktop-windows,desktop-macos,release,quality}.yml`.
- The build-slot calendar of the shared tree `/home/office/upstream/libreoffice` (hstbuild, flock), the CI dispatches, and the
  handoff to remote-5f.

## Build discipline (applies to every stream)
- One local build at a time in the shared tree, as hstbuild under the lock. S0 hands out slots (plan.md, schedule). A stream
  merges to `main` only after its local build and its focused tests are green.
- Work from a worktree of `origin/main`. The main checkout is dirty, and `git pull --rebase --autostash` is forbidden
  (memory, 2026-11-04).
- **Disk, D0/D1 first task:** `/` has 8.1 GB free (96 % used). `measure-job.py` stops a job below 12 GiB, so no full local
  build can run today. Find about 25 GB to free; `/tmp/claude-0` holds 35 GB of session scratch. Send the deletion list to the
  owner, and delete only what this project's sessions created.
- CI cycles run all three desktop workflows on the same commit, then windows-smoke. Realistic durations: Windows 2.4–3.3 h,
  Linux 2.6–4.4 h, macOS about 1.5 h, smoke 30–60 min, so one cycle is about 4–5.5 h.

## RC versioning (saves one build cycle)
The RC builds carry the final version strings: `release.json` = `1.0.0`, Debian `1:1.0.0-1`, MSI `1.0.0.10000` (build number
10000, `scripts/write-hst-version.py:27`), and macOS `CFBundleVersion` 10000. The tag `v1.0.0` goes on the approved RC commit,
so its tested artifacts are the release assets, as with beta.5. There is no public RC. No betas remain (owner, 2026-11-07 10:30).

## Release gate (all must hold, with evidence)
1. Every T1 item verified, plus every T2 and T3 item the owner kept (plan.md acceptance criteria).
2. windows-smoke on the RC MSI: `hst-first`, `libreoffice-first`, `commands`, `uninstall-beta4-then-install`, and the new
   **`upgrade-from-beta4` as required (0 missing files)** and **`upgrade-from-beta5`**. The automation-name check comes from phase 02.
3. Linux: the clean Ubuntu 24.04 apt lifecycle, the upgrade from the published beta.5 `.deb`, and `check-coexistence.sh`.
4. The full runtime suite, with the beta.5 "stale" and "not rerun" tests fixed (phase 04). Quality suite and
   `apply-patches --check` = 0. `check-branding` UI check passes. No new "LibreOffice" or Microsoft names in the UI (scan).
5. The owner's real-machine acceptance R2 is signed (checklist below).
6. Release notes follow the owner rule: no mention of ads, banner, promotional content or the HASON TECH solutions dialog.

## The owner's real-machine checklist (Vietnamese steps are sent with each round)
**Machines needed by D2 08:00** (round R1, about 90 min) **and again on D6 08:00** (round R2, 2–3 h). There is an extra 30–45 min
look check on D4 10:00 if T3 painting is kept.
- **Windows PC** (10 or 11), with snapshots or a clean reinstall between legs:
  1. Install beta.4, then the 1.0.0 MSI over it. The Vietnamese notice appears, the install works, and Writer, Sheets and Slides open.
  2. Install beta.5, then 1.0.0 over it. Same checks, and a single Programs and Features entry.
  3. Automation: run the provided PowerShell sample, which creates `HSTOffice.ServiceManager` and `HSTOffice.Writer.Application`.
  4. The default-apps prompt opens Settings at HST and does not appear twice.
  5. HST PDF: the red stamp is red, and `filekyso.pdf` shows the reason text.
  6. Ribbon look and collapse at 1366 and 1920 px, only if T3 is kept.
- **Mac (M2)**:
  1. Start from the mounted .dmg; the move prompt moves and relaunches the app.
  2. Start from ~/Downloads; same.
  3. Default-apps prompt, then .docx opens in HST.
  4. Red stamp and reason text.
  5. Ribbon look, if T3 is kept.
  6. After publishing: beta.5 in /Applications updates to 1.0.0 through "Cập nhật ngay".

## Publishing (owner approval required; the route is docs/RELEASE_CHECKLIST.md)
1. The owner approves (D7 09:00).
2. Run `release.yml` with `draft=true` and the pinned RC run ids (commit = the tag commit). Then `gh release download v1.0.0`
   and `sha256sum -c SHA256SUMS` against the tested artifacts.
3. Hosting: `/tai/1.0.0/` via remote-5f. Only the current release stays, so beta.5's files move to the VPS 239 archive
   (quota 1.7 of 3 GB; 1.0.0 adds about 1 GB). Then switch the `/tai/<platform>` links and check them with HEAD only.
4. Feed: `generate-update-manifest.py` and `sign-update-manifest.py` (key under `/root/.config/hst-office/`, never printed)
   sign `latest.json` and `latest-2.json`. 1.0.0 is the **stable** channel; beta installs are offered stable
   (`update_logic.py:9`). Windows `installers.windows` is included **only if** `upgrade-from-beta4` and `upgrade-from-beta5`
   passed; otherwise only the download notice, as for beta.5.
5. Website: version labels, `/diem-moi/`, the help sync `--ref v1.0.0`, the uninstall-first note removed if the over-install works,
   and a macOS line ("chạy từ .dmg thì kéo vào Ứng dụng một lần"). Send remote-5f the tag, the files, sizes, SHA256SUMS
   and the signed manifests, together with the release-notes rule.
6. The owner's post-publish check: the Mac beta.5 → 1.0.0 in-app update and the Windows beta.5 → 1.0.0 in-app update.
   - **Rollback of the feed:** re-deploy the previous signed manifests. The installers can stay.

## Rollback
- Before the tag: drop a stream's commits, or append reverse patches, or turn off T3 switches, then rebuild the RC.
- After publishing: revert the feed (above). The website is restored from the remote-5f backup taken before the deploy.
  A broken 1.0.0 is fixed forward as 1.0.1, because there is no hotfix beta.
