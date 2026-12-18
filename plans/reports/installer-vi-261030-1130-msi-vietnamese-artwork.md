# Windows installer: Vietnamese on every Windows, HST artwork, HST icons

Date: 2026-10-30. Commits on `main`: `3307a33` (Vietnamese installer text + wizard art), `b045dd3` (app/window icon overrides), `8fa85a2` (Vietnamese Linux package descriptions).
CI: run 41004373668 was cancelled by the controller because it carried the old icons. Per the controller's instruction, no further Windows run was started. **The MSI has not been verified on CI yet.** See the checklist in §7.

## 1. Mechanism: Vietnamese written into the base (en-US) installer strings

Source facts (pinned 26.8.1.1):
- `instsetoo_native/CustomTarget_install.mk`: on WNT the installer languages are `en-US` first, then the `--with-lang` languages. The MSI is built as `en-US_vi`.
- `solenv/bin/modules/installer/windows/msiglobal.pm` `create_transforms`: en-US is the base database. vi is embedded as a language transform (`1066` substorage), and the summary Template is `Intel;1033,1066`. Windows Installer applies that transform only when the display language is Vietnamese. That is why English Windows showed English.
- All MSI UI tables are imported as codepage **65001** (UTF-8). See the `65001` header line in `msi_templates/Control.idt`, `Dialog`, `RadioBut`, `UIText`, `Error`, `ActionTe`, `Property`, and the `Feature` header in `idtglobal.pm`. Vietnamese therefore needs no 1258 conversion and is not mojibake. This is the same path the existing vi transform has always used.

Options evaluated:
1. **Make vi the base language** (ProductLanguage 1066). Rejected. en-US-first is hard-coded in the makefile and in installer modules. An en-US transform would still switch English Windows back to English. And `sellang.cxx` adds `ProductLanguage` to the UI languages it installs, so the set of langpacks installed would change.
2. **Codepage 1258.** Not needed. The tables are already Unicode (65001), and cp1258 cannot hold precomposed Vietnamese anyway.
3. **Chosen: rewrite the en-US slots of the installer string sources at patch time.** The text comes from the vi `.po` after `merge-vi.py` and `apply-overrides.py`. The new `scripts/windows/msi-vietnamese-base.py --tree SRC` matches entries by msgctxt, because HST overrides keep the upstream msgid as key. It is idempotent, and it fails when a string has no vi text or is fuzzy. It also fails when an HST patch changed an en-US string whose vi text has no override review. It runs in `trial-build.sh --patch` right after the l10n overlay.
   - Rewritten: all `msi_languages/*.ulf` (dialogs, buttons, setup types, progress, ActionText, Error, LaunchCondition, CustomAction messages) plus `OOO_STR_INSTALLATION_WIZARD` (the dialog title suffix). Also the `scp2/source/*/module_*.ulf` Feature titles and descriptions shown on the Custom page.
   - **Deliberately not rewritten:** the Explorer verbs `~New`/`~Edit` and the `Microsoft … Document/Template` file-type names in Property.ulf. These are OS menus and Explorer type names, so they follow the OS language, as the owner ruled. The ARP values (HASON TECH, hasontech.vn URLs) are not touched either. Start-menu and registry strings stay as they are.
   - Result in the simulated tree: 771 strings handled, 741 changed, 0 errors. `--check` afterwards reports 0 left to change.

App UI language is unchanged:
- `--with-lang=vi`, the langpack features (`gm_Langpack_r_en_US`, `gm_Langpack_r_vi`), the `.mo`/resource packaging and the `sellang` logic are untouched. Base ProductLanguage stays 1033, so the langpacks installed per OS are the same as before.
- The script only edits installer ulf files. Verified with grep and diff on the simulated tree: no `translations/` or `*/messages.po` file is written by it.
- The final MSI check is in §7, items 9–10.

## 2. Translation review

- The upstream vi installer strings were dated and inconsistent: "Trợ thủ/Trợ lý", "nhắp", "Thôi" for Cancel, "Lùi" for Back, "tập tin", a mismatched quote in "Thử lại'", "dùngthử". Several dictionary rows also named the wrong language (Afrikaans → Croatian, Bosnian → Galician, Spanish → Danish).
- 549 reviewed rows were added to `l10n/vi-overrides.jsonl`: 209 for dialogs, radio buttons, UIText, launch and custom actions; 196 for ActionText and Error; 144 for Feature names and descriptions.
- Glossary: Windows-style terms (Trình cài đặt, Tiếp theo >, < Quay lại, Hủy, Hoàn tất, Thay đổi..., Gỡ bỏ, bấm, tệp, ổ đĩa, sổ đăng ký). Placeholders were validated, all text is NFC, and none of it says "LibreOffice".
- Feature names: HST Writer / HST Sheets / HST Slides. Draw, Base and Math keep `%PRODUCTNAME` (HST Office Draw/Base/Math).
- Strings left as they are on purpose: `OK`, `&OK`, `KB`/`MB`/`GB`, `byte`, `ProgID: [1]`, `LibID: [1]`, pure placeholders/layout (`[1]`, `{\DialogDefault}{80}`, `{120}{70}…`), `HASON TECH`, the hasontech.vn URLs, the MS file-type names and verbs (see above), and the feature name "LibreLogo" (an upstream feature name; its description is Vietnamese).
- Outside our tables: Windows Installer's own built-in messages (e.g. "Preparing to install…", or errors without an Error-table row) come from msi.dll in the OS language. They cannot be changed from the package.

## 3. Artwork (designed with Codex CLI, gpt-6-astra)

- Upstream sizes:
  - `Image.bmp`: 162×312, 8-bit; used for the Welcome, Completed, Maintenance and Resume pages (122×234 DLU).
  - `Banner.bmp`: 632×57, 8-bit BITMAPV4; used for the inner pages (474×44 DLU).
  - `Image_2.bmp`: a JPEG named .bmp, not referenced in Binary.idt.
- Codex ran `codex exec -m gpt-6-astra -s workspace-write` with the brief in `work/msi-vi/codex/BRIEF.md`. The brief gave exact sizes, the colours #0072BB/#322E2E and the module accents, a rule to paste the real mark and never redraw it, no third-party marks, and a white left 430 px on the banner. Exact image prompts: `branding/windows/installer/source/prompts.json`.
- Codex produced two text-free backgrounds with its image tool and wrote the composition script. One iteration on my side: Codex delivered 8-bit BMPs, but zooming in showed dither noise on the gradients (and faux-text speckle on the slide card). I switched to **24-bit uncompressed BMP** at the same pixel sizes. Windows Installer Bitmap controls take 24-bit (that is the WiX default). It is deterministic: two runs gave byte-identical files.
- Files:
  - `branding/windows/installer/{Image.bmp,Banner.bmp}`: sha256 `8356f45f…`, `bce3284b…`.
  - PNG masters: `hst-installer-side.png`, `hst-installer-banner.png`.
  - `source/` with the backgrounds and prompts; `README.md` explains how the art was produced.
  - Generator: `scripts/brand/msi_installer_art.py` (`--preview DIR` writes dialog mock-ups).
- Viewed: `work/msi-vi/preview/preview-welcome.png`, `work/msi-vi/codex/out/preview-inner-3x.png`, plus zoom crops. These show a blue panel, the HST mark on a white rounded tile, "HST Office", "Văn phòng cho người Việt", and subtle document/sheet/slide shapes. The banner is white with a pale blue wave and the HST mark on the right. Vietnamese title text does not overlap the art.
- Build: `trial-build.sh --patch` copies both BMPs into `instsetoo_native/inc_common/windows/msi_templates/Binary/` and deletes `Image_2.bmp`.

## 4. Icons (controller items 1 and 2)

Item 3 moved to the icon design agent. A Codex doc-icon run I had started was stopped and nothing from it was committed.

- `scripts/brand/windows_icons.py`, called from `scripts/generate-brand-assets.py`, produces the icons below. They are interim icons, the current HST mark plus a module badge; `app_icons.py` gained draw, math and base glyphs.
- **Paths the override script reads** (stable; the design agent's generator should write to these):
  - `branding/windows/app-icons/{soffice,writer_app,calc_app,impress_app,draw_app,math_app,base_app}.ico`: multi-size 16, 20, 24, 32, 40, 48, 64, 128, 256, each size rendered natively. They go to `sysui/desktop/icons/<same name>`.
  - `branding/icon-themes/mainapp-{16,24,32,48}.{png,svg}`. They go to every `icon-themes/*/res/mainapp_<n>[_8].{png,svg}`, at the nearest size; 77 targets across all 20 themes, including the dark and svg themes. The svg files wrap our raster.
  - `branding/icon-themes/upstream-sha256.json`: 59 sha256 values of the upstream targets, used by the leftover check.
  - Optional hook for doc icons: `branding/doc-icons/overrides.json` with `{"files": {"<tree-relative glob>": "<repo-relative source>"}}`.
- `scripts/brand/apply-icon-overrides.py --tree SRC [--check]` is idempotent. It exits 1 if a target or source is missing, or if any target still carries upstream bytes. It was tested on a pristine copy: `--check` before → 77 upstream left, rc 1; apply → 77 updated, rc 0; second run → 0 updated, rc 0.
- It is wired into the Windows `--patch` phase and the Windows preflight. **One-line call for the Linux/macOS/UI agents**, after `apply-patches.sh`:
  `python3 -B scripts/brand/apply-icon-overrides.py --tree "$SRC"`

## 5. Linux packages (owner clarification)

- `dpkg-deb -I dist/linux/*.deb` (38 packages): every Description was English ("Writer brand module for HST Office 1.0.0"). One said "Libreofficekit data files …". All long descriptions contain "Copyright: 2026 The Document Foundation".
- No AppStream metainfo is shipped in the debs. `sysui/desktop/appstream-appdata/libreoffice-*.appdata.xml` exist in the source but are not packaged.
- `.desktop` files were left unchanged, as asked.
- New patch `patches/libreoffice/hst-packaging-vi-descriptions.patch` (last in the series; `apply-patches.sh --check` → applies cleanly). It rewrites all 112 `description` fields in `setup_native/source/packinfo/packinfo_*.txt` and the debian-menus `Description` in `sysui/desktop/debian/control` to Vietnamese with HST names. Examples:
  - "Mô-đun HST Writer cho HST Office 1.0"
  - "Từ điển tiếng Việt cho HST Office 1.0"
  - "Mô-đun ngôn ngữ (vi) cho HST Office 1.0"
  - "Tệp dữ liệu bộ nhúng tài liệu cho …"
  - The SDK line no longer says LibreOffice.
- Not built locally: `make` in `upstream/libreoffice` is owned by the other agent. The patch is **not applied** to the shared local tree. Verify on the next Linux CI artifact with `for f in *.deb; do dpkg-deb -f "$f" Package Description; done`. Expect Vietnamese, no English module wording, and "LibreOffice" only as an absent string.

## 6. Other platforms' artwork (report only)

- macOS dmg: the upstream background `setup_native/source/packinfo/osxdndinstall.png` is LibreOffice artwork. The macOS agent has `branding/macos/dmg-background*.png` and `scripts/macos/make-dmg-background.py` in progress (uncommitted in the working tree).
- Linux: the package metadata carries no images. hicolor app icons are already HST. The mimetype/document icons (`hicolor/*/mimetypes/hst-office1.0-oasis-*.png`) and the theme `res/od?_*`/`ot?_*` icons still use the upstream design; that work is with the icon design agent.

## 7. Checklist for the final MSI (controller)

`M=HSTOffice_*.msi`; install `msitools`.

1. `msiinfo suminfo $M`: Template `Intel;1033,1066`; Title, Subject and Author show HST Office / HASON TECH.
2. `msiinfo export $M _ForceCodepage`: `65001`. Also `msiinfo export $M Control | sed -n 3p` starts with `65001`.
3. `msiinfo export $M Property | grep -E '^(ProductLanguage|STR_INSTALLATION_WIZARD|ARPCONTACT|ARPHELPLINK|Manufacturer|ProductName)\b'`: ProductLanguage `1033` (deliberate, see §1); `STR_INSTALLATION_WIZARD` = `Trình cài đặt`; ARPCONTACT `HASON TECH`; ARP links point to hasontech.vn.
4. English left in the UI tables:
   `for t in Control RadioButton UIText ActionText Error LaunchCondition Dialog; do msiinfo export $M $t; done > ui.txt`
   - `grep -nE '\b(Welcome|Wizard|Cancel|Next|Back|Finish|Install(ing)?|Remove|Please|Click|Setup Type|Typical|Custom)\b' ui.txt` should print nothing, except Dialog-table titles made of properties `[ProductName] - [STR_INSTALLATION_WIZARD]` and control/property identifiers (column 2 names such as `Next`, `Cancel`, `Back`). For a precise check, inspect the Text column only: `msiinfo export $M Control | awk -F'\t' 'NR>3{print $10}' | grep -P '^[\x00-\x7F]+$' | sort -u`. Expected only: `BannerBmp`, `ImageBmp`, `*Ico`, `OK`, `&OK`, `{\DialogDefault}{80}`, `{\DialogDefault}{50}`, `{120}{70}{70}{70}{70}`, `[INSTALLDIR]`, `[ProductName]`, `[DEFINEDPRODUCT]…`.
   - Spot check: `grep -c 'Chào mừng bạn đến với Trình cài đặt' ui.txt` ≥ 3; `grep -c 'Tiếp theo >' ui.txt` ≥ 10.
5. `msiinfo export $M Feature | cut -f1,3,4`: Vietnamese titles and descriptions, e.g. `gm_p_Wrt HST Writer`, `gm_p_Calc HST Sheets`, `gm_Langpack_r_vi Tiếng Việt`, `gm_r_ex_Dictionary_vi Tiếng Việt`. `grep -i libreoffice` → nothing (except the `LibreLogo` title).
6. No LibreOffice anywhere in the UI tables: `grep -inE 'libreoffice|documentfoundation' ui.txt` → nothing. Property: only identifiers (e.g. `UpgradeCode`) and no visible text.
7. Artwork:
   - `msiinfo extract $M Binary.ImageBmp > Image.bmp && cmp Image.bmp branding/windows/installer/Image.bmp` → identical.
   - Same for `Binary.BannerBmp`.
   - `file Image.bmp` → `162 x 312 x 24`; Banner → `632 x 57 x 24`.
   - View both images. `msiinfo export $M Binary | cut -f1` should not list `Image_2`.
8. Icons:
   - `msiinfo export $M Icon` and `msiinfo export $M Property | grep ARPPRODUCTICON`.
   - Extract that icon (`msiinfo extract $M Icon.<name>`) and compare/view it against `branding/windows/app-icons/soffice.ico`.
   - `msiextract -C x $M`, then `wrestool -x -t14 x/…/program/soffice.exe` (icoutils): the largest image must be the HST icon. Repeat for `swriter.exe`, `scalc.exe`, `simpress.exe`, `sdraw.exe`, `smath.exe`, `sbase.exe`.
   - `unzip -p x/…/share/config/images_colibre.zip res/mainapp_32_8.png | sha256sum` = sha256 of `branding/icon-themes/mainapp-32.png`.
9. vi transform still embedded: `msiinfo streams $M` (or 7z l) lists the `1066` storage. Feature table has both `gm_Langpack_r_en_US` and `gm_Langpack_r_vi`.
10. App UI resources: the extracted tree has `program/resource/vi/LC_MESSAGES/*.mo` and the en-US registry/resource files (`share/registry/res/registry_vi.xcd` present). This shows the UI language still comes from the OS through sellang and the UI-language config, unchanged.
11. Optional on Windows: run the MSI on English Windows and on Vietnamese Windows. Both should show the same Vietnamese wizard with the new art.

## 8. Local evidence

- `bash scripts/windows/preflight-local.sh`: `windows preflight: ok`. It now also checks the Vietnamese base strings (`--check`), that no English buttons are left, the icon overrides (`--check`), that the BMPs are byte-identical to ours, and that `Image_2.bmp` is gone.
- `bash scripts/ci-quality.sh`: 20 commands, 0 failures.
- `generate-brand-assets.py`: deterministic, and existing assets are unchanged.
- `apply-overrides.py` on the simulated tree: 570 rows, 0 errors.

## Unresolved questions

1. Should the Linux package long description keep "Copyright: 2026 The Document Foundation" (EPM `copyright` field, a legal line)? It is visible in apt and App Center. I left it unchanged. Changing a copyright attribution needs owner and legal sign-off.
2. ProductLanguage stays 1033 in the base, so the Programs and Features "Language" column says English. Setting 1066 would make `sellang` also install the vi langpack on English Windows. The UI language would still follow the OS, but the installed components would change. Should we do it?
3. The upstream installer art was 8-bit. Ours is 24-bit. This is expected to work, since it is the WiX default and Windows Installer loads both, but it has not yet been seen on a real Windows dialog.
4. The interim Draw/Math/Base badge colours and glyphs (#C99700, #6A1B9A, #C2185B) should be replaced by the design agent's set when it lands, through the same paths.
