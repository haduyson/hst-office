# "Tập tin" → "Tệp tin" (2026-11-06, Asia/Saigon)

Owner decision 2026-11-06 11:51: "chỗ nào có Tập tin thì đổi thành Tệp tin hết".
Commit `ccbc1bf` on main (`feat(l10n): File is "Tệp tin" in every Vietnamese string`), 64 files.

## How it goes through the pipeline

- Real UI strings live mostly in the core `.po` (translations tarball): 1256 lines with "tập tin". They were not turned into 1256 override rows.
  Instead there is a new **glossary-wide replacement** step, built like the oa/oe/uy tone step:
  - `data/l10n/vi-glossary.json` gets `"replacements": {"tập tin": "tệp tin"}` (+ `replacements_note`); the `terms` values were renamed too.
  - `scripts/l10n/vi_terms.py` (new): case-preserving (Tập tin / tập tin / TẬP TIN / Tập Tin), keeps `_`/`~` access-key markers inside the word (`Tậ_p tin` → `Tệ_p tin`), whole words only, `\n` escapes OK, only msgstr lines, no header.
  - `scripts/l10n/apply-overrides.py` runs it after overrides and before tones. Lines that an HST patch adds or keeps as context are **skipped with a warning**, so `apply-patches.sh` reverse checks stay valid.
  - Build log: `terms: 1238 lines in 63 files replaced, 0 left to patches, 0 errors`. Rerun is idempotent (0 lines).
- The source layers were renamed mechanically with the same function: `l10n/vi/*.jsonl` (23 files), `l10n/vi-overrides.jsonl` (msgstr and reasons). `check-translations.py --strict`: 0 errors.
- Patch-owned string: "Trang Tập tin" (File view command label, added by `hst-file-backstage.patch` and moved by `hst-ui-po-generic-run.patch`). The committed patches were not edited. A new **`hst-file-view-tep-tin-vi.patch`** is appended to `series`.
- Access keys: the letters do not change (T, p, n). The snapshot was regenerated with `check-access-keys.py --write-snapshot`, which changed 20 lines, all of them the rename. `--strict` = 0, both with the tree and offline.
- Tip-of-the-day image `toolbarmode.{svg,png}`: regenerated with `build-tip-images.py` from pristine tarball sources (only those two files differ).
- Extension: `locales/vi.json` and `en.json` (the en file carries the same Vietnamese text), and `python/hst_office/vba_save_check.py`. `Addons.xcu` had no hits.
- Help `extensions/hst-vietnamese-tools/help/*.html` (9 files; the anchor id `trang-tap-tin` is kept). Docs: README, BACKLOG, SHORTCUTS-MSOFFICE, TEMPLATES, user-guide/*, and release notes beta.5, which also gets one sentence on the rename. Glossary row 31 was rewritten and open question 6 closed.
- Runtime tests that click or assert labels: check-ribbon-tabs, check-ribbon-hst-commands, check-backstage(-flows), check-feature-search. `term-report.py` WRONG entry renamed. New unit test `tests/unit/test_vi_terms.py`.
- Website: no hand-written page had the term. `/huong-dan/` is left for `sync-help.py` at release time.

## Gates

- `apply-patches.sh --check` against the shared tree after my build: 0 (my patch "already applied").
- Fresh tree: the Windows preflight simulation (extract the tarball, then options, patch and branding) passed with the new series.
- `check-access-keys.py --strict` = 0; `check-ui-po-runs.py` 0 problems; quality suite: 81 commands. The first run failed on two items, both fixed:
  - `check-authored-lines`: `apply-overrides.py` went over 199 lines, so the term code moved into `vi_terms.py`. My edit to the 500-line `check-digital-signature.py` was reverted, since only its docstrings had the term.
  - macOS preflight `apply-patches --check` "inconsistent tree: hst-ribbon-hst-commands": **not mine**. The File view agent edited `sfx2/source/backstage/*` and `hstbackstage.ui` in the shared tree at 12:07–12:09, after my build, so `hst-ribbon-hst-commands.patch` hunk 3 in `hstbackstagewindow.cxx` no longer reverse-applies. CI uses a fresh tree and is unaffected.
- Build: `build-linux.sh --build` as hstbuild under `lo-make.lock`. Finding: **gbuild `.mo` targets do not depend on the `.po` files**, so `make build` did not refresh the vi `.mo` files. I deleted `workdir/MoTarget/*vi.mo` and the instdir vi `.mo` files, then ran `make build-l10n-only` with the HST_VERSION env. After that no `.mo` or `registry_vi.xcd` in instdir contains "Tập tin".
- GitHub Quality CI on `ccbc1bf`: **success** (run 42168964351).

## Running app (Xvfb :95, now stopped)

Screenshots in `/tmp/claude-0/-home-office/9b7a3a59-b584-43cf-95a7-4b248497ec7a/scratchpad/teptin/`:
`{writer,sheets,slides}-ribbon-file-tab.png` (first tab "Tệp tin"), `-file-view.png`, `-open-dialog.png`, `-save-as-dialog.png`.
They were taken with the HST (non-system) file dialog: "Tên tệp tin:", "Kiểu tệp tin:", "Tự động đặt phần mở rộng tên tệp tin".
The "/home/hstbuild không tồn tại" box in the dialog shots comes from the test profile (the build user has no home directory), not from the product.

## Intentional exceptions (git grep outside plans/ and /huong-dan/)

- `data/l10n/vi-glossary.json` replacement key `"tập tin"`, `docs/L10N_GLOSSARY.md` row 31 (it names the old term), `tests/unit/test_vi_terms.py` (inputs).
- `patches/libreoffice/hst-file-backstage.patch`, `hst-ui-po-generic-run.patch` (committed patches stay byte-identical) and the `-` line of `hst-file-view-tep-tin-vi.patch`.
- `docs/design/ribbon-look/runtime-measurements.json`: an AT-SPI measurement record of an older build. Changing measured data by hand would falsify it.
- `tests/runtime/check-digital-signature.py`: two docstrings only. The file is over the 199-line authored limit, so touching it fails CI.

## Later work must use "Tệp tin"

- **New File view (hst-file-backstage replacement):** every Vietnamese string you add in a patch to `translations/source/vi/*.po` must be written "Tệp tin" / "tệp tin". `apply-overrides.py` does not rewrite patch lines; it only warns `lines come from an HST patch`. The command label is now "Trang Tệp tin". `hst-file-view-tep-tin-vi.patch` depends on the `uno:HSTBackstage` entry that `hst-ui-po-generic-run.patch` places in `UI.po`: if you drop or move that entry, drop or regenerate this patch (or put "Trang Tệp tin" in your own patch). The help/test anchor `trang-tap-tin` was kept.
- **Extensions tab / Vietnamese utilities / Addons.xcu / help / locales:** labels and help text say "Tệp tin ▸ …" (e.g. "Tệp tin ▸ Chữ ký số…", "Tệp tin ▸ Thông tin"). The ribbon tab is "Tệp tin". Runtime tests look for the tab by the name "Tệp tin".
- **Release agent:** the website `/huong-dan/` still says "Tập tin" until `sync-help.py --ref <release>` is run. FAQ/landing text must use "Tệp tin". Help screenshots (`extensions/.../help/images`, `docs/user-guide/screenshots.md`) still show the old tab label and should be retaken.
- Rebasing agents whose series lacks `hst-file-view-tep-tin-vi.patch` will see `apply-patches --check` report the shared tree as inconsistent (UI.po line changed) until they rebase onto `ccbc1bf`.

## Unresolved questions

- Should screenshots in the help be retaken now or at release?
- Should a build step (or `build-linux.sh`) delete the vi `.mo` files whenever apply-overrides changes a `.po`? Today stale `.mo` files survive an incremental build for every override, not only for this change.

Status: DONE_WITH_CONCERNS
Summary: "Tệp tin" applied everywhere via a glossary-wide build step plus one appended patch, verified in Writer/Sheets/Slides, pushed as ccbc1bf. Concerns: the shared tree is currently inconsistent because of the File view agent's in-tree edits, and gbuild does not rebuild `.mo` files on `.po` changes.
