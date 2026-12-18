# Cập nhật ngay (v1.0.0-beta.4) - report

Commit 9bd8205 on main (pushed). Status: DONE_WITH_CONCERNS.

## Built
- Manifest schema 2: `installers{platform:{url,sha256,size}}`. Client accepts schema 1 and 2. New clients read `update/latest-2.json` and fall back to `latest.json` on a fetch error only.
  - `latest.json` stays schema 1 because beta.2 and beta.3 accept only `schema == 1`. A plain bump to 2 would silence them.
  - The generator writes both files.
- Flow:
  - Worker thread re-fetches the manifest and re-checks its signature on click.
  - Download to the per-user cache as a unique `.part` file, with a progress dialog and Cancel.
  - Size and SHA256 are checked, then the file is renamed.
  - Failure shows a message with "Tải về".
  - Question "Đã tải xong HST Office X. Đóng HST Office để cập nhật?" with [Cập nhật ngay] [Để sau].
  - "Để sau" keeps the file. A later click re-verifies and reuses it (no second download).
  - Confirm starts the detached helper, then `Desktop.terminate()`. Cancel in a save prompt kills the helper.
- Helpers:
  - Windows: PowerShell runs `msiexec /i /passive /norestart` with `-Verb RunAs`.
  - Linux: `pkexec apt-get install -y <deb>`, or `pkcon install-local`. A missing tool is reported before the office closes.
  - macOS: hdiutil, codesign `--deep --strict`, spctl, Team ID 74AT34P945. Staged copy beside the old app, re-verified, mv old to `.hst-old`, mv new into place, then delete the old one. osascript admin rights when needed; relaunch with `open`.
  - All three re-check the SHA256 right before installing, log to `update.log` in the cache, and relaunch the old office on failure.
- Policy: `AllowInstall` is read through `update_config.settings()`. It hides the button in the infobar and the result dialog and blocks the Install command. It is re-read before the helper starts.
  - `build-update-policy-oxt.py --no-install [--keep-autocheck]` is still supported.
  - `update.xcs` has the legacy `AllowInstall` key.
- Tooling: `scripts/release/generate-update-manifest.py` fills sha256, size and URL from SHA256SUMS (`--assets-dir` or `--gh-tag`). Signing usage is unchanged. `sign-update-manifest.py` got `--allow-test-urls` for the runtime test.
- check-extensions: `update_download.py` may use the network, `update_launch.py` may use subprocess. Self-test cases added.
- The result dialog moved to `update_result.py` (now 300 wide, 5 buttons).
- Docs: `docs/UPDATE_INSTALL.md` (new), pointers in UPDATE_CHECK, PRIVACY, BACKLOG.

## Tests
- Unit: 122 update tests pass (installer, helper, prepare, check, job). The helper shell scripts are really executed with stub tools (Linux, and macOS on Linux). Windows is string assertions only.
- `check-update-install.py` (Xvfb :87, user hstbuild): 17/17 PASS.
  - Result-dialog click, download, verify, question, "Để sau" keeps the file.
  - Second click reuses the file (1 download total).
  - Confirm closes the office, and the helper logs the dry-run install command and relaunch.
  - Bad SHA256 shows the error and keeps nothing in the cache.
  - Policy `--no-install` hides the button; Install downloads nothing.
  - Screenshots are in `tests/output/screenshots-update-install/`.
- `check-update-notify.py` 11/11 PASS (close-button click coordinates adjusted for the wider dialog).
- `check-update-install-smoke.py` (cross-OS, plus a windows-smoke.yml step): passes on Linux. Windows not run.
- `ci-quality.sh`: 33 commands, 1 failure. `apply-patches --check` reports "hst-document-tabs.patch is not applied but a later patch is" (the other agent's tabs patch). Not from this change; everything else passes, including check-extensions.

## Codex use
- Codex wrote the schema-2 parsing, generator, helper scripts and their tests, and the SHA256 re-check in the helpers.
- A Codex review found 3 P1 issues, all fixed: macOS bundle path, helper killed when `terminate()` raises, SHA256 in the helper.
- It also found P2 (AllowInstall re-read, unique `.part`) and P3 (error mapping), also fixed. Not fixed: the redirect-body read is unbounded for an allowed host (low).

## Concerns
- Windows and macOS helpers were never run natively. Linux `.deb` and `pkcon` were not run for real (dry-run only).
- A Linux installer must be a single `.deb`. The beta.2 asset is a `.deb.tar.gz`, so it only gets "Tải về".
- Nothing publishes `latest-2.json` yet. Run the generator and sign both files at the beta.4 release, then upload both pairs. Until then new clients fall back to `latest.json` (manual download only). I did not touch the key.
- `.htaccess` redirects and release.yml are unchanged.
- The notify runtime needed a fresh instdir copy: a stale hard-linked one aborted at start-up.

Status: DONE_WITH_CONCERNS
