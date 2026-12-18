# Ẩn phiên bản lõi + tên ứng dụng HST trong báo cáo lỗi

Nhánh `fix/hide-engine-version` @ `d505b54`, đã push, không CI, không đụng main. Gồm 3 commit trên `origin/rc/1.0.2-batch4` (d071caa):
- `d80b54f`: ẩn phiên bản lõi;
- `a315ebb`: tên ứng dụng trong giao diện tiếng Anh;
- `d505b54`: dựng lại ReadMe khi build tăng dần.

## Tóm tắt (VI)

Người dùng giờ chỉ thấy và chỉ gửi phiên bản HST Office. "Engine: 26.8.1.1" / "lõi 26.8.1.1" trong báo cáo lỗi #5 đến từ 3 chỗ trong extension, nay đã bỏ cả 3:
- trường `product.engine` trong JSON;
- dòng `Engine:` trong systemInfo;
- dòng "Phiên bản lõi xử lý" trong thư.

Ngoài ra:
- Dòng nhật ký phiên cũ (bản 1.0.1) bị cắt trường engine trước khi gửi kèm.
- Màn quản trị system.hasontech.vn hiện "lõi …" chỉ khi có trường này, nên báo cáo mới sẽ không còn dòng đó.
- Patch mới `hst-hide-engine-version.patch` xử lý 3 chỗ: ReadMe ("HST Office 26.8 ReadMe"), hai hook chuỗi giao diện, và thông báo phụ thuộc extension.
- Bảng HST → lõi nằm trong `docs/BUILD_MATRIX.md#phiên-bản-lõi-theo-bản-phát-hành` (1.0.x = 26.8.1.1).

Phần bổ sung về tên ứng dụng: báo cáo lỗi giờ ghi HST Writer/Sheets/Slides/Draw/Math/Base/PDF và "Trang bắt đầu" ở dòng "App:", phần sự cố, thư và trường mới `appName`. Trường `app` vẫn giữ khóa cũ vì máy chủ trả 400 với giá trị khác.

Đã chạy app thật (deb d071caa, Xvfb :176, đã tắt): check-hst-version-everywhere 42/42, check-error-report 39/39. Các body máy chủ giả nhận được không có 26.8/engine/lõi và có `appName`.

## Surfaces (before → after)

| Surface | Before | After | Evidence |
|---|---|---|---|
| Help ▸ About version, Copy version info | 1.0.1 (X86_64), no Engine line (already) | unchanged | runtime check 42/42 |
| `soffice --version` | HST Office 1.0.1 (already) | unchanged | runtime |
| Error report `product` JSON (preview + sent) | `{"version","build","engine":"26.8.1.1"}` | `{"version","build"}` | unit + runtime bodies |
| Error report systemInfo | `Engine: 26.8.1.1` | removed | unit + runtime |
| Mail fallback body | "Phiên bản lõi xử lý (thông tin kỹ thuật): 26.8.1.1" | removed | unit |
| Local log `hst-office.log` session line (attached to reports) | `start 1.0.1 build 680 engine 26.8.1.1; …` | `start 1.0.2 build 10000; …`; old lines lose the field when attached | unit + runtime (seeded 1.0.1 line) |
| ReadMe `readmes/README_<lang>` (all OS) | "HST Office 26.8 ReadMe", "office26.8-…-26.8.0.1" | HST major.minor from `include/hst_version.h` | new patch; `check-branding --release` now flags it (old build: 3 hits) |
| UI string hook `%ABOUTBOXPRODUCTVERSION` / `%PRODUCTEXTENSION` / suffix (office) | engine 26.8.1.1 / .1.1 | HST_RELEASE / "" / "" (no upstream string uses them today; future-proof) | patch + unit |
| Standalone Extension Manager (`unopkg gui`) hook `%PRODUCTVERSION` etc. | 26.8 / 26.8.1.1 | HST 1.0 / HST_RELEASE | patch + unit |
| Extension dependency errors (LO min/max version) | "…HST Office version 27.2" (vi: "phiên bản engine tối thiểu %VERSION") | "requires a newer version of %PRODUCTNAME" / vi "cần phiên bản %PRODUCTNAME mới hơn" (+ max variant) | patch + vi-overrides `msgid_new` + unit |
| Document metadata meta:generator, docProps Application | HSTOffice/1.0.1$Linux_X86_64 (already) | unchanged | runtime |
| docProps/app.xml AppVersion | 15.0000 | **kept**: other suites parse it as their own XX.YYYY compatibility number | runtime |
| PDF Producer/Creator, HTML generator, EPS Creator | HST (already) | unchanged | runtime |
| .deb control Version/Description | 1:1.0.1-1, no engine | unchanged | extracted control |
| .desktop, AppStream, macOS Info.plist | HST (already) | unchanged | `check-branding --release` version fields ok (Linux); plist covered by unit |
| MSI ProductVersion, Windows file/product version of exe/dll | HST via default.rc (already) | unchanged | test_hst_version_everywhere |
| Window titles | no 26.8 (already) | unchanged | check-window-title (not rerun) |
| Update-check / banner / error-report User-Agent | `HSTOffice/<release> (OS)` (already) | unchanged | code |
| Help (F1) | single offline page, no version in URL (already) | unchanged | hst-offline-help.patch |
| vi UI catalogues | no 26.8 (already) | unchanged | runtime |
| CREDITS.fodt meta:generator `LibreOffice/26.8.0.3…` | — | **kept**: upstream attribution file, generator never shown in UI | |
| NOTICE/THIRD_PARTY/licence texts | attribution "dựa trên LibreOffice" | **kept** | |

### Kept internal on purpose (engine version, not shown in UI)

| Item | Why |
|---|---|
| `ooSetupVersion` 26.8, `ooSetupVersionAboutBox` 26.8.1.1, `ooSetupExtension` (main.xcd), `getProductVersion()`/`getAboutBoxProductVersion()` | extension dependency checks (`LibreOffice-minimal-version`), help-path probing, first-start detection, macro API |
| `LIBO_VERSION` env var (vcl svapp.cxx) | themes/extensions read it |
| ScriptForge `SF_Version` "26.8", `scriptforge.py Version` | macro library API; shown only by a developer-only POT export |
| HTTP UA "LibreOffice 26.8.1.1 denylistedbackend/curl…" (WebDAV, CMIS, LanguageTool) | not UI; servers may special-case it; changing it risks WebDAV interop |
| Impress Remote `LO_SERVER_INFO 26.8.1.1` | remote-control protocol |
| Windows IAccessible2 toolkit version | screen readers key on it |
| gtk3 `libo-version` window data, OpenCL device cache key | internal |
| `versionrc` UpdateID / ExtensionUpdateURL | online update disabled (`--disable-online-update`), extension update check removed |
| Online-update Options page, breakpad crash dialog, extension Update dialog | not built or not reachable (`--disable-online-update`, `--disable-breakpad`, `checkForUpdates` no-op) |

## App names (scope addition)

| Surface | Before | After / kept |
|---|---|---|
| systemInfo "App:" | `App: calc` | `App: HST Sheets` (writer/calc/impress/draw/math/base/pdf/start → HST Writer/Sheets/Slides/Draw/Math/Base/PDF/"Trang bắt đầu", glossary term) |
| Payload | `"app":"calc"` | `"app":"calc"` **kept** (server `_choice` → 400 on other values) + new `"appName":"HST Sheets"`; HST PDF (controller service `org.hasontech.hstoffice.PdfViewer`) → `app:"unknown"`, `appName:"HST PDF"` |
| Crash text | `Documents open at exit: 2 (calc, writer)` | `(HST Sheets, HST Writer)`; web/global documents → HST Writer |
| Mail / dialog summary | "Vẽ", "Công thức", "Cơ sở dữ liệu", "Trung tâm khởi động" | HST Draw/Math/Base, "Trang bắt đầu" |
| Update/banner/impressions requests | no module name | unchanged |
| .desktop launchers | HST Writer/Sheets/Slides/Draw/Math/Base/PDF (already) | unchanged |
| vi UI catalogues | 0 Calc/Impress leftovers (already) | unchanged (runtime check) |
| About Misc / Copy version info, titles, Start Center | "Sheets: tính đa luồng" / "Sheets: threaded" | **kept**: owner decision 13/11 15:47, short in-app names stay |
| en-US UI | 65 shipped source strings said Calc/Impress (31 tips of the day, extended tips, "Calc Grid"/"Calc Text", "Calc A1", "Data source registered in Calc", "Impress Remote" dialog + command, Windows shortcut tooltips, fpicker export hint) | `hst-app-names-en-us.patch` (commit a315ebb): Sheets/Slides (owner decision: short in-app names); each vi row gets `msgid_new`, vi text unchanged; remote-control tooltip no longer names the upstream app. Kept: Bluetooth service record name (protocol), filter/format names, NLPSolver (not shipped) |
| Kept identifiers | UNO services and module ids, `.uno:` commands, config paths, `scalc.exe`/`--calc`, Windows ProgIDs `HASONTECH.HSTOffice.Calc`, filter names ("Calc MS Excel 2007 XML"), payload `app` key | machine identifiers; changing them breaks file associations, macros or server compatibility |

## en-US batch details

- Inventory: msgids of the vi `.po` files (help excluded, not shipped) that match `(?<![%\w])(?<!%PRODUCTNAME )(Calc|Impress)\b`, minus legacy format contexts and strings already renamed. That gives 67 candidates; 65 are present in the built tree (2 belong to NLPSolver, which is not shipped).
- l10n check: on a scratch copy of the vi translations, merge-vi + apply-overrides resolve all 65 renamed keys. apply-overrides reports 245 errors both before and after the change; these are rows for strings that HST patches add, absent from a pristine tree.
- Test `tests/unit/test_app_names_en_us.py`:
  - the patch removes the old names and adds none;
  - every renamed string has its vi row with `msgid_new`;
  - no `msgid_new` in the overrides names Calc/Impress.
- `scripts/ci-quality.sh`: 191 commands, 1 failure. It is `check-ui-po-runs.py` on `hst-module-window-groups.patch` and fails identically on `origin/rc/1.0.2-batch4`.
- Strings that already named other suites' products (Excel, PowerPoint) only had Calc/Impress replaced; I added no new product names.

## Website session notes (system.hasontech.vn, nothing deployed)

- `product.engine` is now absent. The intake already handles that (`_text(product.get("engine"))`, nullable column). The report dialog drops "lõi …" when it is empty. Optionally show the engine from the BUILD_MATRIX mapping.
- Store and show `appName`, or map `app` in the list, filters and dialog (`error-reports-page.tsx`, `report-dialog.tsx` show the raw key). Telegram `APP_LABELS` say "Writer"/"Sheets"; update them to HST Writer/HST Sheets/… Keep `APPS` as is so older reports and clients keep working. Consider a `pdf` key later; today HST PDF arrives as `unknown`.
- The contract is updated in `plans/261106-0144-error-report/api-contract.md`.

## Files (branch)

- New: `patches/libreoffice/hst-hide-engine-version.patch` (last in series), `extensions/.../hst_office/error_report_apps.py`, `tests/unit/test_error_report_no_engine.py`, `tests/unit/test_error_report_app_names.py`, `tests/brand/test-readme-version.py`.
- Changed:
  - extension: `error_report_info.py`, `error_report_mail.py`, `error_report_payload.py`, `error_report_crash.py`, `diag_crash.py`;
  - `scripts/brand/audit.py`, `l10n/vi-overrides.jsonl`;
  - tests: `test_hst_version_everywhere.py`, `test_error_report_payload.py`, `test_error_report_send.py`, `test_diag_log_crash.py` (also trimmed to 198 lines; it already failed the 199 rule on the base), `error_report_fake_server.py`;
  - docs: `README.md`, `docs/BUILD_MATRIX.md`, `docs/RELEASE_CHECKLIST.md`, the API contract.

## Verification

- Fresh apply with `fresh-apply2.sh`: exit 0, 0 patches not applied.
- `tests/unit` + `tests/brand`: 0 failures.
- `check-authored-lines.py`: 99 files, 0 failures.
- `check-doc-links.py`: ok.
- Runtime on the built deb with the extension rebuilt from the branch: check-hst-version-everywhere 42/42, check-error-report 39/39.

## Builds (queue in /home/wt-build-infra)

| Job | SHA | Result |
|---|---|---|
| q261113-154045-2465 | d80b54f | Done. The C++ and vi parts are correct: `libmergedlo` has "Extension requires a newer version of %PRODUCTNAME", and `dkt.mo` has both vi strings. The ReadMe was **still "HST Office 26.8"**: in an incremental slot build only the recipe had changed, none of the rule's prerequisites. Fixed in d505b54 by making the makefile a prerequisite. |
| q261113-160508-89e7 | a315ebb | Done. None of the 65 old en-US strings ships, except "Impress Remote" in the Bluetooth service record, which is kept as a protocol name. All 65 new strings are present; all 62 `.mo` strings have their vi text; the vi menu label is "Điều khiển từ ~xa Slides". A rescan finds 0 shipped Calc/Impress strings. |
| q261113-164315-d3d3 | d505b54 | Done. `README_vi` reads "Tài liệu Đọc Đi HST Office 1.0", and neither ReadMe contains "26.8". `check-branding --release`: version fields ok. Runtime check-hst-version-everywhere: 42/42. |

Not verifiable on Linux: the MSI shortcut tooltips (scp2). They are covered by the l10n scratch run, which resolves both vi keys.
I tried to cancel the superseded d80b54f job to free memory; auto mode denied it, so both jobs ran to completion.

Status: DONE
Summary: Engine version removed from every user-visible and user-sent surface found (error report, logs, ReadMe, string hooks, extension dependency errors), error reports name apps as HST products via appName, and the 65 en-US Calc/Impress strings now say Sheets/Slides; verified on the final build d505b54 (ReadMe, check-branding --release, runtime 42/42) and on a315ebb (en-US/vi strings).
Concerns/Blockers: none blocking. The pre-existing CI failure (check-ui-po-runs on hst-module-window-groups.patch) is identical on the base branch. The website session must still show `appName`.
