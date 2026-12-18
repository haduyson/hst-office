# HST Office: the last LibreOffice-named registrations removed, plus a cross-platform audit

Date: 2026-11-06 23:58 to 2026-11-07 01:00 (Asia/Saigon). Worktree `/home/wt-wincoexist`, branch `fix/coexist-remaining`
(it was first named fix/windows-coexist-remaining and renamed when the scope grew). Draft PR #1 is open.

## Outcome

- `main` was fast-forwarded from dbb19c1 to **5e49d285c41321579ab42e316f50d4bd55e0f3e3**.
  - Quality on main succeeded: https://github.com/haduyson/hst-office/actions/runs/42264570357
  - Quality on the PR succeeded for each pushed head: 42261298670, 42262701714 and 42264233465.
- The series gained seven new patches and now has 173. No committed patch was changed.
- I did not dispatch any desktop or smoke workflow. Nothing in the shared tree was written; I only read and grepped it.
- Local gates, all run on the final tree:
  - `apply-patches --check` = 0 on a freshly extracted 26.8.1.1 tarball tree (core, translations, dictionaries): 173 "applies cleanly". On the fully patched tree, all 173 report "already applied".
  - `check-access-keys --strict` = 0.
  - `scripts/ci-quality.sh`: 97 commands, 0 failures.

## What changes (new patches, in series order)

| Patch | Change | Notes |
|---|---|---|
| `hst-windows-own-legacy-progids.patch` | `soffice.Star*` becomes `HSTOffice.Star*` everywhere in scp2: keys, CurVer, the `.sxw`/`.stc`/`.bau` defaults, the OLE class ProgID/VersionIndependentProgID values and the Capabilities entries. That is 268 occurrences across 6 scp files, plus the shlxthdl self-registration table. | embedserv `guid.cxx` (storage type names written into documents) is unchanged. |
| `hst-windows-no-app-paths.patch` | The 16 App Paths items are removed: soffice, swriter, scalc, simpress, sdraw, smath, sbase and unopkg, each with a default value and a Path value. | No HST code, script or updater uses a bare program name (checked with grep). Effect: Win+R `soffice` does not start HST. |
| `hst-windows-no-libreoffice-uri-scheme.patch` | The `vnd.libreoffice.command` protocol key and its URLAssociations entry are removed. The new ProgID `HSTOffice.OfficeURI` (open command, icon, `UseOriginalUrlEncoding`, no `URL Protocol` value) is the handler of the ms-word/ms-excel/ms-powerpoint/ms-visio URLAssociations. | In-app parsing of the scheme (cmdlineargs) is unchanged. No help page, start center, extension or link needs the OS handler (grep of the repo and the tree). The conditional `ms-*` protocol keys are unchanged. |
| `hst-windows-own-shell-extension-clsids.patch` | Seven new CLSIDs in the code (`shlxthdl.hxx`, `propertyhdl.hxx`, `ooofilt.hxx`) and in scp2 (see the mapping in the patch header and below). The 43 infotip and thumbnail slots move from `.odt`/`.ods`/... `\shellex` to `HSTOffice.*\shellex`. | The OLE embedding CLSIDs are unchanged: documents store them, so changing them would break embedded objects in existing documents and in documents from other apps. Microsoft IIDs are unchanged. |
| `hst-windows-own-registry-keys.patch` | 8 keys move from `Software\LibreOffice\...` (Layers\URE\1, Layers\Basis, Layers\HST Office, `HST Office\1.0` Path, `HKCR\Software\LibreOffice\HST Office`) to `Software\%MANUFACTURER\...`. The legacy uninstall scp items name HASON TECH and the hasontech.vn link. | `MigrateInstallPath` is unchanged. It reads `Software\HASON TECH\HST Office\1.0\{UpgradeCode}` first and still reads the old Layers key, so beta 1-4 keep their folder. The old dist MSI shows the legacy uninstall key is not emitted at all, so that part is cosmetic. |
| `hst-windows-own-extension-progid.patch` | The `.oxt` ProgID `office.Extension.1` becomes `HSTOffice.Extension.1` (9 lines). | |
| `hst-no-libreoffice-runtime-names.patch` | `version.ini`/`versionrc` `ExtensionUpdateURL` is now empty; it used to point to updateexte.libreoffice.org. The Linux X11 splash window title is "HST Office" instead of "LibreOffice". | Nothing reads the URL: `hst-extensions.patch` made `checkForUpdates` a no-op. |

The new CLSIDs (old one first):

| Handler | Old (LibreOffice) | New (HST) |
|---|---|---|
| infotip | 087B3AE3-E237-4467-B8DB-5A38AB959AC9 | 2A30C089-4A9F-4456-9E48-AEB9FF0012A3 |
| column | C52AF81D-F7A0-4AAB-8E87-F80A60CCD396 | 0643B6EE-B40D-4AA5-AC91-6849F83692BD |
| property sheet | 63542C48-9552-494A-84F7-73AA6A7C99C1 | 9A9E8777-D20C-40AD-826C-085F05B40FA6 |
| thumbnail | 3B092F0C-7696-40E3-A80F-68D74DA84210 | BC84498F-C467-4BD6-9876-D44924DA54D0 |
| property handler | AE424E85-F6DF-4910-A6A9-438797986431 | A5B95EEC-7757-43B4-A663-634CF2E9A67A |
| IFilter | 7BC0E710-5703-45BE-A29D-5D46D8B39262 | A0914CEA-1A1D-4B82-A200-FE2818319A03 |
| persistent handler | 7BC0E713-5703-45BE-A29D-5D46D8B39262 | 11AF517D-5B69-4366-92C2-C1C3B7493418 |

Other files changed:
- Tests: `tests/unit/test_windows_coexist_registry.py` (11 tests; with `HST_LO_SRC` set it also scans scp2 and the shell/setup sources of a patched tree, and fails on an unpatched tree) and `tests/unit/test_check_msi_coexist.py` (4 tests). `test_windows_app_user_model_ids.py` now accepts a patch that is in the series but no longer last.
- `scripts/check-msi-coexist.py`: run with `--msi`, it reads the Registry table; with no argument, it checks the scp2 lines the series adds. On the old dist MSI (Oct 30) it reports 1389 failures, so it does detect the shared names.
- `scripts/windows/smoke-coexist-registry.ps1` (new, dot-sourced) and `smoke-install-paths.ps1`.
- `.github/workflows/windows-smoke.yml`: one line in the step "Check the MSI upgrade rules".
- Docs: `docs/BUILD_MATRIX.md`, `docs/CI.md`, and `docs/releases/v1.0.0-beta.5.md`. The release notes gain two sentences that name no other product and say "ứng dụng office khác": thumbnails, Explorer info, search and quick launch are no longer overwritten; the Win+R names `soffice`/`swriter` are no longer registered; and the beta 1-4 repair note also covers thumbnails and quick launch.

## Risks

1. **No Windows build or run yet.** scp2 is only checked with gcc's cpp: the error sets of every changed file are identical before and after the patches, and the remaining errors are upstream's MSVC-only token pasting. The C++ change is constants only. The first Windows build is the real syntax check of scp2.
2. **Thumbnails and infotips now come from the ProgID.** If a user's `.odt` default is a third app, HST shows no thumbnail. With HST alone, or HST as the default, it works as before. Explorer's association array reading `ProgID\shellex` is documented Windows behaviour, but nobody has tested it on a real PC.
3. **Some slots stay "last installer wins".** The search PersistentHandler and the PropertySystem PropertyHandlers are read per extension only. If HST is installed after LibreOffice, uninstalling HST clears LibreOffice's Details-pane and search for ODF until LibreOffice is repaired. This is the same situation as the `.odt` default; the smoke records it but does not assert it.
4. **Win+R `soffice`/`swriter` no longer opens HST.** This is in the release notes.
5. **Beta 1-4 upgrades still delete the LibreOffice-named keys those betas wrote:** legacy ProgIDs, App Paths, the vnd scheme, CLSIDs and `.oxt`. This is already covered by the "Repair" note, now extended.
6. **The ms-* URLAssociations point to a ProgID without a `URL Protocol` value.** That is valid for Default Apps (Edge's MSEdgeHTM is used the same way), but nobody has tested it on a PC.

## What windows-smoke will verify (on an MSI built from 5e49d28)

- **Step "Check the MSI upgrade rules"** also runs `check-msi-coexist.py --msi`. It fails on any App Paths entry, `vnd.libreoffice.*`/`vnd.sun.star.*` key, `LibreOffice.*`/`soffice.Star*`/`office.Extension*` name, old shell CLSID, `Software\LibreOffice` key or TDF/libreoffice.org value.
- **hst-first, after HST alone:**
  - None of these exist: the 8 App Paths, `vnd.libreoffice.command`, `soffice.StarWriterDocument.6`, `office.Extension.1`, the 6 LibreOffice CLSIDs, `HKLM\SOFTWARE\LibreOffice` and `HKCR\Software\LibreOffice`.
  - The HST CLSIDs, `HSTOffice.StarWriterDocument.6`, `HSTOffice.OfficeURI` and `HSTOffice.Extension.1` point into HST's program folder.
  - `HSTOffice.WriterDocument.1\shellex\{BB2E617C...}` holds HST's thumbnail CLSID.
- **After both are installed:**
  - LibreOffice's `soffice.exe` App Path and `vnd.libreoffice.command` point into LibreOffice's folder.
  - HST's keys point into HST's folder.
  - The first suite's entries are unchanged.
- **After uninstalling the second suite:**
  - libreoffice-first: every LibreOffice entry (App Paths, scheme, CLSIDs, legacy ProgID, `.oxt`, Layers\URE, key presence) is identical to before HST was installed, and every HST entry is gone.
  - hst-first: every HST entry is unchanged.
- **upgrade-from-beta4:** after the new MSI, no LibreOffice-named value is left (empty leftover keys are allowed), and the HST keys are present.
- The full values are written to `state-*.json` under `coexist`.

## Steps to ship

1. Already done: 5e49d28 is on main and Quality is green.
2. Release agent: dispatch Desktop Windows (full), Desktop Linux deb and Desktop macOS from 5e49d28. All three need to rebuild: the Windows changes are the patches, and Linux/macOS pick up `versionrc` and the splash change.
3. Run windows-smoke with that Windows `run_id` (scenarios commands, libreoffice-first, hst-first, upgrade-from-beta4) and check the new "ok:" lines and `msi-coexist-rules.txt`.
4. Optional on a real PC: an ODF thumbnail shows in Explorer with HST alone, and after installing and uninstalling HST next to LibreOffice, LibreOffice's thumbnails remain.

## Audit: every place HST Office writes or reads something named after LibreOffice, TDF, OpenOffice or StarOffice

(A) already HST's own · (B) changed now (5e49d28) · (C) kept on purpose · (1.0.0) deferred.

Evidence comes from patched sources, the old local dist MSI and debs (`/home/office/dist`), and the shared instdir. Downloading the latest Actions artifacts was too slow (about 100 KB/s) and was finally reset by the peer; the dist packages have the same table layout.

### Windows registry

| Item | Class | Notes / B risk / verified by |
|---|---|---|
| UpgradeCode, component GUIDs | A | earlier patches |
| File-type ProgIDs `HSTOffice.*`, Capabilities, OpenWithProgids, RegisteredApplications name `HST Office 1.0` | A | earlier |
| UNO InstallPath, policy key, SendAsEMailClient, AppUserModelIDs | A | earlier |
| Legacy `soffice.Star*` ProgIDs | B | risk 5 · smoke and MSI check |
| App Paths for the 8 program names | B | risk 4 · smoke and MSI check |
| `vnd.libreoffice.command` protocol and URLAssociations | B | risk 6 · smoke and MSI check |
| Explorer extension, property handler and IFilter CLSIDs; shellex slots | B | risks 2 and 3 · smoke and MSI check |
| `Software\LibreOffice\Layers\*`, `Layers\URE\1`, `HST Office\1.0` Path, `HKCR\Software\LibreOffice\HST Office` | B | low (no reader except MigrateInstallPath, which still reads the old key) · smoke key presence and MSI check |
| Legacy uninstall scp items (Publisher TDF, libreoffice.org links) | B | none (not emitted into the MSI) · unit test |
| `.oxt` ProgID `office.Extension.1` | B | low · smoke and MSI check |
| ARP: DisplayName, Publisher, Contact, URLs | A | `hst-msi-arp.patch`, HASON TECH and hasontech.vn |
| ShellNew entries (`.odt\HSTOffice.WriterDocument.1\ShellNew`) | A | keyed by HST ProgID |
| `.odt`/`.ods`/... defaults, `.oxt` default, PersistentHandler, PropertyHandlers per extension | C | Windows has a single slot per extension, so the last installer wins; documented |
| OLE embedding CLSIDs, their `CLSID\{..}` keys and display names ("OpenOffice.org 1.1 Text Document"), embedserv storage type names | C | stored in documents |
| Automation names `com.sun.star.ServiceManager` (CLSID 82154420...), `Writer.Application`, `Calc.Application`, `AppID\soffice.exe` | C | public automation API that external scripts call (`CreateObject`); the last installer serves them. Owner decision if they should be dropped. |
| `ms-word`/`ms-excel`/... protocols | C | Microsoft's names, only written where no app owns the format (LookForRegisteredExtensions) |
| SharePoint support (spsupp): `LOSPSupport.OpenDocuments` ProgID, coclass and typelib GUIDs (reg_dlls custom action) | 1.0.0 | Shared with LibreOffice; HST's uninstall unregisters LibreOffice's. The interface IIDs probably have to stay for client compatibility. New LIBID/CLSID/ProgID in `spsupp.idl` and `spsuppServ.cxx`: about 1.5 h plus a Windows run. |
| Restart Manager / WER keys, services, scheduled tasks | A (n/a) | none written; the online-update service is disabled (`--disable-online-update`) |

### Windows files

| Item | Class | Notes |
|---|---|---|
| Install dir `C:\Program Files\HSTOffice`, Start menu "HST Office" | A | |
| Profile `%APPDATA%\HST Office\4` (including crash dir and Python/Basic user dirs) | A | |
| Program names `soffice.exe`/`swriter.exe`... | C | renaming executables is out of scope |
| `%TEMP%\lu<pid>...` temp dirs, IPC pipe `OSL_PIPE_<uid>_SingleOfficeIPC_<hash of profile>` | C | internal; unique per process or profile, so no collision |
| System fonts and the VC runtime merge module | C | not LibreOffice-named; shared by design |

### macOS

| Item | Class | Notes |
|---|---|---|
| Bundle id `vn.hasontech.hstoffice`, Preferences, Caches, Saved Application State, managed prefs | A | |
| `~/Library/Application Support/HST Office/4` | A | |
| UTIs: everything is imported (including `org.openoffice.*` and `org.libreoffice.*-document`), rank Default, no vnd schemes, CFBundleSignature `????` | A / C | `hst-macos-coexist`; the type ids themselves must stay |
| Spotlight `vn.hasontech.hstoffice.mdimporter`; Quick Look derived from the bundle id | A | |
| Crash logs named `soffice_*` (process name), `$TMPDIR/lu*` | C | executable name and internal temp name |

### Linux

| Item | Class | Notes |
|---|---|---|
| `/opt/hst-office1.0`, `/usr/bin/hst-office*`, package names `hst-office1.0-*` | A | |
| Launchers and icons `vn.hasontech.hstoffice-*`, WM_CLASS / app_id | A | `hst-linux-desktop-ids` (the dist debs predate it) |
| `/usr/share/mime/packages/hst-office1.0.xml` file name | A | |
| MIME type names `application/vnd.sun.xml.*`, `vnd.openofficeorg.extension`, `vnd.oasis.*` | C | format identifiers |
| `~/.config/hst office/4` | A | |
| dconf `/org/libreoffice` | A (n/a) | `--disable-dconf` |
| D-Bus IPC name `org.libreoffice.LibreOfficeIpc0` | C (n/a) | only under `LIBO_FLATPAK`; HST ships no flatpak |
| X11 splash window title | B | trivial · visible on Linux start-up |
| Internal files under `/opt`: `share/palette/libreoffice.soc`, `share/themes/Libreoffice.theme`, `liblibreofficekitgtk.so`, `libreoffice.jar` reference | C / 1.0.0 | inside HST's own install dir, so no collision. The palette shows up in the colour UI as "libreoffice"; renaming the UI palette is a 1.0.0 debrand item, about 1 h. |

### Cross-platform

| Item | Class | Notes |
|---|---|---|
| `bootstraprc` UserInstallation, ProductKey `HST Office 26.8`, `versionrc` Vendor HASON TECH | A | |
| `versionrc` ExtensionUpdateURL | B | none (dead setting) |
| UpdateURL | A | empty (online update disabled); the HST updater is its own |
| Crash reporter | A (n/a) | `--disable-breakpad`; the crash dir is under the HST profile |
| Extension dirs, bundled/shared extensions, autocorrect, dictionaries | A | under the install dir or HST profile |
| Migration from another suite's profile | A | `hst-no-other-suite-profile-migration` |
| UNO service/interface names, `vnd.sun.star.*` in-app URLs, extension description namespace, `LibreOffice-minimal-version` | C | API and extension compatibility |
| Licence notices and attributions | C | |

User profile and data paths are unchanged in this work, so there is no migration impact on HST beta profiles.

## Process and cleanup

- Background downloads I started were stopped (by PID) and their scratch files deleted. No other processes are left running.
- Worktree `/home/wt-wincoexist` is left in place on branch fix/coexist-remaining. It has a local, untracked `node_modules` symlink, which was never committed.

## Unresolved questions

1. Automation names (`com.sun.star.ServiceManager`, `Writer.Application`, `Calc.Application`, `AppID\soffice.exe`) are still shared, and the last installer serves them. Keep them for script compatibility, or stop registering them? This is the owner's call.
2. spsupp (SharePoint `LOSPSupport.OpenDocuments`) is shared and was left for 1.0.0, since it needs Windows verification (about 1.5 h).
3. Should the PR #1 draft be closed now that main contains it? I left it open.

Status: DONE_WITH_CONCERNS
Summary: The four Windows points and four further audit items are fixed as seven appended patches. main is at 5e49d28 with Quality green. The smoke and a new MSI registry checker will verify that each suite keeps the other's App Paths, URI scheme, CLSIDs and keys.
Concerns: Nothing has been built or run on Windows yet; scp2 was only checked with cpp. The thumbnail move to ProgID keys is untested on a real PC. Per-extension search/property handler slots remain last-installer-wins. spsupp and the automation names are still shared.
