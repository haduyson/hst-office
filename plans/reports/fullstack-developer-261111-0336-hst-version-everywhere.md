# HST version everywhere (no "26.8", no "Calc") — report

Branch `fix/hst-version-everywhere` in `/home/wt-brand-version` (off origin/main 7dc1340), commit `b0e5e79`, not pushed.

## Answer to the owner's two questions
1. "26.8" in beta.5: the About face already showed `1.0.0-beta.5`. The engine version leaked through: "Sao chép thông tin phiên bản" (`Engine: 26.8.1.1`), the read-only summary of Trợ giúp ▸ Báo lỗi (`lõi 26.8.1.1`), every saved document's generator (`HST_Office/26.8.1.1$Linux_X86_64 LibreOffice_project/680$Build-1`, visible in other suites' file properties), PDF Producer (`HST Office 26.8.1.1`), EPS `%%Creator: HST Office 26.8`, the HTML generator (`HST Office 1.0.1.1`: HST "1.0" plus the engine's ".1.1"), Insert ▸ Object names and some message titles ("HST Office 26.8").
2. "Calc: threaded" is the About ▸ Khác line (cui `AboutDialog::GetMiscString`, not vcl). It now reads **"Sheets: tính đa luồng"** (Vietnamese like the rest of the About intro; "Sheets: threaded" in the English clipboard text). Further "Calc"/"Impress" leftovers were found and fixed: PDF Creator ("Calc"/"Impress"), Windows launcher FileDescription ("HST Office Calc/Impress/Writer"), and 62 Vietnamese UI strings (Options colours "Lưới Calc", "Màu thanh sổ tay Impress", "Calc A1" syntax name, "Điều khiển Impress", the ".uno:Remote" menu label, tips of the day, extended tooltips, Windows Start-menu tooltips).

## Table
| Place | beta.5 shows (verified on the downloaded deb/msi) | Fix shows | Verified how |
|---|---|---|---|
| About ▸ version label | `1.0.0-beta.5 (X86_64)` | unchanged (HST release) | UITest on beta.5 and patched build |
| About ▸ Khác (Misc) | `Calc: threaded` | `Sheets: tính đa luồng` | UITest, patched build |
| About ▸ Locale / UI render / env | `vi-VN (vi_VN.UTF-8); UI: vi-VN`, `Kết xuất UI: Mặc định; VCL: gtk3`, `Luồng CPU…; HĐH…` | unchanged (no engine/LO) | UITest |
| About ▸ Copy version info | `Version: 1.0.0-beta.5 (X86_64)` / `Engine: 26.8.1.1` / … / `Calc: threaded` | no Engine line; `Sheets: threaded` | UITest clipboard, patched build |
| `soffice --version` | `HST Office 1.0.0-beta.5 680(Build:1)` | unchanged | runtime check |
| ODF meta:generator | `HST_Office/26.8.1.1$Linux_X86_64 LibreOffice_project/680$Build-1` | `HSTOffice/<release>$Linux_X86_64` (e.g. `HSTOffice/1.0.1$Linux_X86_64`) | odt/ods/odp saved via UNO, patched build |
| OOXML app.xml Application | same as above | `HSTOffice/<release>$Linux_X86_64` | docx/xlsx/pptx, patched build |
| OOXML AppVersion | `15.0000` | `15.0000` (kept, interop) | runtime check asserts the XX.YYYY form |
| Re-import of own ODF | classified as engine 26.8 (LO_268) | still 26.8: xmloff maps `HSTOffice/1.0.x` → `;26.8` | Writer model `BuildId` = `;26.8` after reload, patched build |
| PDF Producer | `HST Office 26.8.1.1 (X86_64)` | `HST Office <release> (X86_64)` | Info dict of 3 PDFs |
| PDF Creator (reader's "Application") | `Writer` / `Calc` / `Impress` | `HST Writer` / `HST Sheets` / `HST Slides` (`HST Draw`, `HST Math`) | Info dict |
| HTML generator | `HST Office 1.0.1.1 (Linux)` | `HST Office <release> (Linux)` | html export |
| EPS %%Creator | `HST Office 26.8` | `HST Office <release>` | Draw eps export |
| Insert ▸ Object list, Writer AutoCaption list, uui message-box titles | `HST Office 26.8 …` | `HST Office 1.0 …` (string hook, same as all UI texts) | source + unit test (not clicked) |
| Báo lỗi dialog summary | `Phiên bản: HST Office … (bản dựng …, lõi 26.8.1.1)` | `Phiên bản: HST Office … (bản dựng …)` | unit test |
| Báo lỗi payload / e-mail | systemInfo `Engine: 26.8.1.1`; mail text in summary | systemInfo `Engine:` kept; mail adds `Phiên bản lõi xử lý (thông tin kỹ thuật): …` | unit test |
| Update-check / banner / report User-Agent | `HSTOffice/<release> (Linux)` | unchanged | source |
| Extension manager | own extension `1.0.0.500.N`; dictionaries their own versions | unchanged | source (see exceptions) |
| Windows soffice.exe/.bin version resource | FileVersion `1.0.0.500`, ProductVersion `1.0.0-beta.5`, CompanyName `HASON TECH`, FileDescription `HST Office` | unchanged (already HST) | PE parse of beta.5 MSI files; unit test on default.rc |
| Windows scalc/simpress/swriter/sweb.exe FileDescription | `HST Office Calc` / `…Impress` / `…Writer` | `HST Sheets` / `HST Slides` / `HST Writer` / `HST Writer (Web)` | beta.5 PE parse; patch applies; not built (no Windows build) |
| Windows MSI / Apps & features | ProductName `HST Office 1.0.0`, ProductVersion/DisplayVersion `1.0.0.500` | 1.0.1 final: `1.0.1.10000` (unchanged scheme) | msiinfo on beta.5 MSI |
| macOS Info.plist | (not downloaded; set by `scripts/macos/trial-build.sh`) | ShortVersion `1.0.1`, CFBundleVersion build no., GetInfoString `HST Office <release>` | existing do_verify + new `check-branding.py --release` |
| Linux deb Version | `1:1.0.0~beta.5-1` | `1:1.0.1-1` for final (existing scheme) | control file of beta.5 |
| Linux .desktop / metainfo | Names HST Sheets etc.; `Version=1.0` is the spec version; `<release version="1.0.0-beta.5">` | unchanged | `check_version_fields` on the beta.5 tree: 0 problems |
| Window titles / Start Center | `HST Office`, `… — HST Writer` (no version) | unchanged | existing check-window-title.py (not rerun) |
| vi UI catalogues | 63 strings name Calc/Impress | 0 (legacy format names kept) | runtime .mo scan, patched catalogues |

## Interop exceptions (deliberate)
- **LibreOffice reading HST documents**: stock LibreOffice only recognises its own family through `LibreOffice_project/` in the generator. Documents written by HST ≥ 1.0.1 are classified there as from an unknown producer (beta.5 did the same with any `HSTOffice` doc newer than itself). Effect in the code I read: version checks treat unknown as newest (same as before); the only difference is the chart-axis default `TryStaggeringFirst` when a chart doesn't store it. HST itself maps its generator back to 26.8. Keeping `LibreOffice_project` would contradict the "no LibreOffice in generator" rule.
- **OOXML AppVersion** stays `15.0000`. Other office suites parse it as their own compatibility version.
- **VBA `Application.Version`** returns "11.0", the Office value that macros expect. This is upstream and unchanged.
- **Extension dependency messages** ("Extension requires at least HST Office version %VERSION", "You have HST Office %VERSION" in the extension update dialog) still use the engine number. Extensions declare `LibreOffice-minimal-version` against the engine. These messages appear only for an incompatible third-party extension or for the online extension update.
- **Engine HTTP User-Agent** `LibreOffice 26.8.1.1 denylistedbackend/…` (include/systools/curlinit.hxx) is sent by WebDAV/CMIS/LanguageTool/TSA requests. It is never shown, and changing that header rebuilds most modules, so I did not change it.
- **Legal notices** (Windows LegalCopyright, macOS NSHumanReadableCopyright) name LibreOffice for attribution, as decided in hst-copyright.patch. They are not version fields.
- **Internal numbers**: profile folder `~/.config/hstoffice/4` (`4` is the profile layout, not the engine), `ooSetupVersion` in the registry, help paths, `versionrc` `UpdateID=HST_Office_26_en-US`. Users don't see them. The MSI DisplayVersion carries a 4th build field (`1.0.1.10000`), because Windows Installer shows ProductVersion.
- Legacy clipboard/format names ("Đối tượng Calc của OpenOffice.org 1.0", "TSV-Calc", "(Impress 6)") are kept because they name old file formats.

## Changes
- `patches/libreoffice/hst-version-everywhere.patch` (new, last in series, against pristine 26.8.1.1 with 8 lines of context). It touches unotools docinfohelper, xmloff xmlmetai and uxmloff test rows, filter pdfexport, vcl eps, cui about, svtools insdlg, sw optload, uui iahndl, the desktop app.cxx string hook (`%PRODUCTVERSION%PRODUCTEXTENSION` → HST release) and desktop/Executable_{scalc,simpress,swriter,sweb}.mk.
- `l10n/vi-overrides.jsonl`: 62 new rows and 4 updated rows (Calc→Sheets, Impress→Slides, but not `%PRODUCTNAME Calc|Impress`, which the hook renames). The existing mechanism is used, not a .po patch.
- Error report: `error_report_mail.py` (summary without the engine; mail adds a labelled engine line).
- Brand audit: `scripts/brand/audit.py` `check_version_fields`, `scripts/check-branding.py --release`.
- Tests: `tests/unit/test_hst_version_everywhere.py` (12, from the patch series), `tests/unit/test_error_report_payload.py` (+1), `tests/brand/test-check-branding.py` (+4), runtime `tests/runtime/check-hst-version-everywhere.py` (42 checks).
- Docs: README version paragraph, LICENSE_AUDIT About row.

## Verification
- `fresh-apply2.sh` on the worktree: apply exit 0, `--check` 0 not-applied.
- Shared tree slot (flock; api targets; modules + Library_merged; sw.build; reverse; restore build rc=0; all 14 touched files byte-identical afterwards). The first two attempts stopped before compiling: ccache had the wrong HOME, and `HST_VERSION_*` was not set for Library_merged. The second of them recompiled cui/xmloff objects and then restored them. A third run added `make CppunitTest_xmloff_uxmloff`, but this tree has no such target, so the uxmloff rows were **not run**. That run was restored too (rc=0).
- Runtime check on the patched private instdir (shared header is still beta.5): **42/42 PASS**. On the beta.5 deb: 27 FAIL, which is the "beta.5 shows" column.
- `python3 -m unittest discover -s tests/unit`: 1057 tests OK (6 skipped). `tests/brand/test-check-branding.py`: 17 OK.
- Cleanup: the beta.5 deb/msi extracts, the private instdir, the scratch trees and my Xvfb :131 are removed. Disk is at 16 GB free.

## Unresolved / notes for orchestrator
- `l10n/vi-overrides.jsonl` (and `vi-glossary.json`) have uncommitted edits by another session in `/home/office`. Appending to the end of the file may conflict textually on merge, but the conflict is trivial (keep both).
- Windows FileDescription and default.rc are not built here (no Windows build). Confirm them on the next Windows CI run.
- The CppunitTest rows in the patch (HST generators → LO_268) are unexecuted. The same mapping is proven at runtime through `BuildId`.
- English UI strings (en-US) that mention Calc/Impress are unchanged. The scope was the default Vietnamese UI.
- `versionrc` `ExtensionUpdateURL` points at updateexte.libreoffice.org (README says there is no online extension update check). Not user-visible, but worth a look.

Status: DONE_WITH_CONCERNS
Summary: The engine version and Calc/Impress no longer show anywhere users look. That covers About and its clipboard text, document generators, PDF/EPS/HTML, OLE names, the Báo lỗi summary, Windows launcher descriptions and 62 vi strings. The patch applies to fresh sources, the patched Linux build passes 42/42 runtime checks (beta.5 fails 27), and the unit suite is green.
Concerns/Blockers: LibreOffice proper now sees HST documents as from an unknown producer (minor chart-axis default only); Windows parts are not built; the uxmloff rows were not run; vi-overrides.jsonl may need a trivial merge with the other l10n session.
