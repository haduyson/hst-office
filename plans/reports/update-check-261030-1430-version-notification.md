# Update check: version notification (v1.0.0-beta.2)

Status: DONE. Commits `c5e03b4` (feature) and `69c35a2` (website + docs) are pushed to `main`.

## Design as built
- **Manifest:** `https://office.hasontech.vn/update/latest.json` (`schema: 1`, `channels.stable|beta` = null or `{version, date, notes, downloads{windows,macos-arm,macos-intel,linux}, critical}`). The detached signature is in `latest.json.sig`: base64 Ed25519 over the exact bytes. All links must be https on `hasontech.vn`. Stable is `null`; beta is `1.0.0-beta.2`, with notes at `/#tai-ve` and downloads at `/tai/*`.
- **Verify:** pure-Python RFC 8032 reference (`hst_office/ed25519.py`), tested against all 5 RFC §7.1 vectors. A manifest that is unsigned, has a bad signature, or is malformed is rejected silently: it is only logged as `HST update check: …` and no UI appears.
- **Client** (`update_logic.py` pure, `update_fetch.py` network, `update_ui.py` UNO UI and settings, `update_job.py` job and handler):
  - It runs as the `onFirstVisibleTask` job, only when `AutoCheck` is on and 24 h have passed. LastCheck is stored before any network call. The fetch runs on a daemon thread with a 5 s timeout and a 64 KiB cap.
  - HTTPS goes to `office.hasontech.vn` only. Redirects are followed only within the same origin. Only the UA `HSTOffice/<release> (<OS>)` is sent. The proxy comes from the LO Internet settings (none, manual HTTPS, or system).
  - If the default trust store is empty, it falls back to an OS CA file (`/etc/ssl/cert.pem`, which exists on macOS).
- **Versions and channels:** SemVer 2.0 ordering. Beta installs see a newer beta or stable; stable installs see only stable. A `critical` release ignores the skip.
- **Release id:** `data/hst/release.json` (`"release": "1.0.0-beta.2"`) is the single source. `build-extensions.py` stamps it into the package as `data/release.json` and refuses a core that differs from `/VERSION`. `write-hst-version.py` and `/VERSION` are untouched.
  - Linux, Windows and macOS all build the .oxt through the make rule that calls `build-extensions.py`. That rule depends on `data/hst/*`, so changing the file triggers a rebuild.
  - No changes were needed in `build-linux.sh` or the `trial-build.sh` scripts.
- **UI** (all Vietnamese):
  - **Infobar** (`XInfobarProvider`, verified working in 26.8): "Đã có HST Office X — bản mới. Bạn đang dùng …" with buttons [Tải về] [Xem điểm mới] [Bỏ qua phiên bản này]. The buttons dispatch the new protocol `org.hst.office.update:*`.
  - **Start Center:** it has no infobar, so the notice is held and shown on the first document view that opens (`OnViewCreated`).
  - **Menu:** "Kiểm tra cập nhật…" is in the HST menu and the ribbon "Phần mở rộng" tab; "Kiểm tra cập nhật HST Office…" is in the Help menu (OfficeHelp). The menu check runs immediately and shows a dialog: up to date / new version (with the three actions) / could not check.
  - Results reach the UI only through `com.sun.star.awt.AsyncCallback` on the main thread.
- **Test override:** `HST_UPDATE_TEST_URL` (plain HTTP to 127.0.0.1 only) is honoured only when the package was built with `build-extensions.py --update-test-mode`. `check-extensions.py` rejects such packages, so release builds never accept it.
- **Policy check:** `check-extensions.py` now allows urllib/ssl/http only in `update_fetch.py`; socket and subprocess are still banned everywhere. `urllib.parse` is allowed everywhere. Self-test cases were added.

## Files
- Extension:
  - New: `python/hst_office/{ed25519,update_logic,update_fetch,update_ui,update_job}.py`, `update.xcs`.
  - Minimal edits to shared files: `Addons.xcu` (HST m8, notebookbar m8, OfficeHelp), `Jobs.xcu` (+UpdateCheckJob), `ProtocolHandler.xcu` (+`org.hst.office.update:*`), `META-INF/manifest.xml` (+update.xcs), `hst_office_component.py` (+2 implementations). `dispatch.py` and `welcome_job.py` are untouched.
- Build and release scripts: `data/hst/release.json`, `scripts/build-extensions.py`, `scripts/check-extensions.py`, `scripts/release/sign-update-manifest.py`, `scripts/release/build-update-policy-oxt.py`.
- Tests: `tests/unit/test_update_{ed25519,check,job}.py`, `tests/fixtures/update/rfc8032-ed25519.json`, `tests/runtime/check-update-notify.py`.
- Website: `website/office.hasontech.vn/update/latest.json` and `latest.json.sig`; `.htaccess` (cache and MIME); site `README.md`.
- Docs: `docs/UPDATE_CHECK.md` (new), `PRIVACY.md`, `CI.md` (publish section), `EXTENSION_CONTRACT.md`, `RELEASE_CHECKLIST.md`, `releases/v1.0.0-beta.2.md` (one bullet).
- `.gitignore`: `*.key`, `*.seed`, `update-signing-*`.

## Key
- Public key: `d0f221c93fa61b12b57815046e3bce720006fb4b0b2ce57e67bed7c250a6c1e7`
- Fingerprint: `sha256:2c4e3541c65e6990fd8d59dd54c89d8ded7752740c4b4eddbd833f647519fc36`
- Private key: `/root/.config/hst-office/update-signing-ed25519.key` (dir 700, file 600, hex seed). It was never printed or committed. Back it up and add it as a GitHub secret later (documented).

## Setting path
- `/org.hasontech.hstoffice.UpdateCheck/AutoCheck` (bool, default true), `LastCheck` (long), `SkippedVersion` (string).
- **Admin lock:** `scripts/release/build-update-policy-oxt.py`, then `unopkg add --shared hst-update-policy.oxt`. This sets AutoCheck `oor:finalized="true"` in the shared-extension layer.
- A share/registry `.xcd` and the Windows HKLM registry layer **do not work**: they are read before the bundled extension's schema, so the value is ignored. I tested the `.xcd` and it was ignored; this is documented.

## Tests
- `bash scripts/ci-quality.sh`: 24 commands, **0 failures** (the `apply-patches --check` caveat did not show up in this run). `check-extensions.py --self-test` passes all 12 cases.
- I exported the pushed tree with `git archive` and re-ran: the reproducible build, check-extensions, the 3 update test files, and `sign-update-manifest.py --verify` all pass.
- Unit tests:
  - RFC vectors; flipped bits, bad lengths and non-canonical S are rejected.
  - SemVer ordering including pre-release; beta and stable channel logic.
  - Malformed manifests and bad links; tampered, unsigned, wrong-key and non-base64 signatures.
  - Scheme, host, port and userinfo checks; same-origin redirects; the test override is ignored without the test stamp.
  - End-to-end against a local server: signed, tampered, unsigned, oversized, foreign redirect, 500.
  - Skip memory, 24 h throttle (including a clock set back), and the job flow with UNO stubs: AutoCheck off, throttle, skip, silent when offline.
- **Runtime** `tests/runtime/check-update-notify.py`, run as root but with soffice as `hstbuild`. It uses a fresh profile, Xvfb :97 (not started or stopped by the test), a hard-linked instdir copy whose bundled extension is the test package, and manifests signed with the real key served from 127.0.0.1:22092. Result: **11/11 PASS**:
  - The Start Center start holds the notice; the infobar appears on the first Writer document.
  - Menu check: up to date / could not check (HTTP 500) / new version. Each dialog is closed with "Đóng" and the close is verified.
  - Skip removes the infobar.
  - Policy oxt: AutoCheck reads false, the user write is refused ("modification of finalized item"), and no request is sent.
- Screenshots are in `tests/output/screenshots-update/` and I checked each one:
  - `01-start-center.png`, `01b-start-center-hst-menu.png` (shows "Kiểm tra cập nhật…")
  - `02-writer-infobar-new-version.png`
  - `03-menu-up-to-date.png`, `04-menu-could-not-check.png`, `05-menu-new-version.png`
  - `06-writer-after-skip.png`

## Deploy (for the remote session, user `hasontech`)
1. Upload `website/office.hasontech.vn/update/latest.json` and `latest.json.sig` (repo `main` @ `69c35a2`) to `/domains/office.hasontech.vn/public_html/update/`. Upload both files; they are byte-exact, so do not reformat them.
2. Upload the updated `website/office.hasontech.vn/.htaccess`. It adds `AddType application/json .json`, `AddType text/plain .sig`, and `Cache-Control: public, max-age=300` for `latest.json(.sig)`.
3. CORS: none needed, because the client is not a browser.
4. Verify:
   - `curl -sI https://office.hasontech.vn/update/latest.json` shows 200, `application/json` and `max-age=300`.
   - `curl -s https://office.hasontech.vn/update/latest.json.sig` returns one base64 line.
   - Optionally, locally: download both files and run `python3 scripts/release/sign-update-manifest.py --verify <file>`.
5. Publish the manifest only once the beta.2 `/tai/*` redirects are live. Until then beta.2 users simply see "up to date", so there is no harm either way.

## Concerns
- After a fresh start or install, LastCheck is set before the network call, so a failed check (for example, the manifest not uploaded yet) waits 24 h before retrying. The menu check is always immediate.
- TLS on macOS/Windows bundled Python was not runtime-tested; only Linux was. Windows uses the system store via `ssl.create_default_context`. macOS falls back to `/etc/ssl/cert.pem`.
- The admin lock needs the shared policy extension, because the `.xcd` and registry layers load too early. Moving `update.xcs` into the core would allow those, but it needs make/scp2 work owned by the UI agent.
- The other agent's commit `cd894a2` swept my in-progress `check-extensions.py` hunks into `main` about 10 minutes before my feature commit. `main` was inconsistent briefly (a required `data/release.json` that was not yet produced) and is consistent since `c5e03b4`.

## Unresolved questions
- Release notes URL: there is no notes page or anchor yet, so `notes` points to `https://office.hasontech.vn/#tai-ve`. Should there be a dedicated `/phien-ban` page?
- Should the Help-menu label be "Kiểm tra cập nhật HST Office…", or the same as the HST menu entry?
- The en-US menu labels are Vietnamese as instructed. Should they be English in the en-US UI like the other HST menu items?
