# HST Office and LibreOffice side by side on macOS and Linux

Date: 2026-11-06 21:33 (Asia/Saigon). Owner request 15:08: "kiểm tra lại xem liệu MacOS và Linux có bị xung đột không để sửa". Windows was not touched; the Windows MSI agent owns that.

## Outcome

Fixed and proven by tests on both platforms: CI Linux run 42194794215 (19/19 checks) and macOS arm64 run 42216994678 (0 failures). One macOS behaviour is left for the owner to decide (see Open questions): OOXML files and the ms-* schemes, which both suites claim at the same "Alternate" rank, go to whichever suite LaunchServices picks; in the probe that was HST.

## Clashes found

| # | Platform | Clash | Severity | Evidence (beta.5 RC) | Fix |
|---|---|---|---|---|---|
| 1 | Linux | HST launchers set `StartupWMClass=libreoffice-*`, and the Wayland app_id and window icon were `libreoffice-*`. The X11 class was `hst office-writer` (with a space), which matched no launcher. Result: the taskbar grouped LibreOffice windows under HST's launcher, and HST windows under LibreOffice's or under none. | High (visible) | `check-desktop-entries.py` and the container test on the RC | `hst-linux-desktop-ids.patch`: launcher, icon, WM_CLASS and app_id are all `vn.hasontech.hstoffice-<module>` (`include/hst_desktop_id.h`, `DESKTOPID.hst_office`) |
| 2 | Linux | Installing HST took over the default application for odt/ods/odp/docx/xlsx/pptx (both xdg-mime and gio). Cause: `update-desktop-database` sorts handlers by desktop id (`g_list_sort`, verified in the desktop-file-utils 0.27 source), and `hst-office1.0-*` sorts before `libreoffice-*`. | High | Container test on the RC: all 6 types moved to `hst-office1.0-*.desktop` | Same patch: the new id sorts after every LibreOffice id. KDE `InitialPreference` lowered from 5 to 4. |
| 3 | Linux | The start center claimed LibreOffice's own URL schemes (`vnd.libreoffice.cmis/command`, `vnd.sun.star.webdav/webdavs`). | Low | RC `startcenter.desktop` | Those schemes dropped; `ms-*` and `.oxt` kept |
| 4 | All | On its first GUI start HST migrated an old `~/.config/libreoffice/3` profile and wrote `MIGRATED4` into LibreOffice's profile directory. | Medium (writes to LibreOffice's data) | strace of the RC first start: open/create of `~/.config/libreoffice/3/MIGRATED4` | `hst-no-other-suite-profile-migration.patch`: empty `VersionIdentifiers` in Setup.xcu. This is cross-platform config, so it also applies on Windows (no Windows packaging file changed). |
| 5 | macOS | HST exported LibreOffice's UTIs (ODF, OpenOffice.org, `.oxt`), so two exports of the same type conflicted. | Medium | `check-coexist-plists.py` on the RC template: FAIL | `hst-macos-coexist.patch`: these types moved to `UTImportedTypeDeclarations` |
| 6 | macOS | `LSHandlerRank Owner` on 25 ODF/StarOffice/extension types, which competes with LibreOffice's Owner claim. | Medium | Same | First changed to `Default`. Then restored to `Owner` by owner decision (21:39) via the appended `hst-macos-odf-owner-rank.patch`: a Mac with only HST opens `.odt` with HST, and with both suites installed LaunchServices picks one (the probe warns and does not fail). |
| 7 | macOS | HST registered LibreOffice's URL schemes (`vnd.libreoffice.*`, `vnd.sun.star.webdav*`). | Low | Same | Dropped; `ms-*` kept |
| 8 | macOS | The Spotlight importer reused LibreOffice's bundle id (`org.libreoffice.mdimporter`) and CFPlugIn factory UUID. | Medium | Same | Now `vn.hasontech.hstoffice.mdimporter` with a new UUID (main.m + plist) |
| 9 | macOS | `CFBundleSignature LibO`. | Low | Same | Changed to `????` |

Checked and already fine, no change needed:
- Linux: no file shared with LibreOffice (dpkg, 5765 files, and nothing under /usr outside the hst names). The MIME XML only re-declares the standard types and has no icon overrides. The pipe name is derived from the user-profile path, so the two suites use different pipes. The D-Bus single-instance name is used only for Flatpak, and CPDB is off. Profiles are separate (`~/.config/hstoffice/4`). HST does not ship the Qt/KF5 VCL backends.
- macOS: distinct bundle id and name, distinct profile (`~/Library/Application Support/HSTOffice/4`), Quick Look extension ids derived from the bundle id, separate pipes. The Preferences domain follows the bundle id.

## Tests and evidence

- Linux, `scripts/linux/check-coexistence.sh <deb>`: runs in a disposable `ubuntu:24.04` container with the distro's `libreoffice-writer/calc/impress` (gtk3) under Xvfb.
  - Checks: no dpkg file conflicts; launcher names and StartupWMClass; xdg-mime and gio defaults unchanged after install, after running and after removal; strace shows the first start never touches another suite's profile; both suites run at once with separate processes and windows; `--calc` goes to the right running instance; the WM_CLASS of every window; removing either suite leaves the other runnable.
  - RC: 21 FAIL. CI deb: 19/19 PASS in CI (run 42194794215, step "Check coexistence…") and again locally.
  - The step is added to `desktop-linux.yml` after `--package`. `check-desktop-entries.py` now requires StartupWMClass to equal the launcher id (unit-tested).
- macOS, `scripts/macos/coexist-probe.sh`: runs on the arm64 build runner inside `desktop-macos.yml`, after the dmg upload. It installs the official LibreOffice 26.8.2 dmg (download.documentfoundation.org, SHA-256 `9f24fe83…9b55`) and HST into /Applications.
  - Checks: `check-coexist-plists.py --lo`; duti and LaunchServices defaults; lsappinfo pids and windows; `open -a` routing (proved through the lock file's profile URL); separate profiles; removal of either suite.
  - Run 42216994678: 0 FAIL, plus WARN for xlsx/pptx/ms-* (see Open questions). Earlier runs 42194798303 and 42204294038 failed or passed wrongly because of probe bugs (a stray build-tree app registered on the runner; labels compared instead of records). Both bugs are fixed and the fixes were checked locally on the recorded data.
  - The verify stage of every macOS build now runs `check-coexist-plists.py --hst`; it passes on both archs.
- Gates:
  - `apply-patches --check` = 0 on a pristine tarball tree (161 patches).
  - `check-access-keys --strict` = 0.
  - `ci-quality.sh` 90/90.
  - GitHub Quality green: runs 42194778114, 42216973082 and 42234599372, the last on main 3be5454, which includes every commit.
- `make-single-deb.py` was split into `single_deb_control.py` and `single_deb_texts.py` because of the 199-line rule. It is a pure move: a synthetic split set builds byte-identical package trees before and after.

## Commits (main)

- 93fea87 fix(packaging): HST Office installs and runs beside LibreOffice on Linux and macOS
- 806f49b test(ci): check coexistence with LibreOffice after the Linux and macOS builds
- f363295 test(linux): stop both suites after the side-by-side run even when it ends early
- 8382a52 test(macos): coexistence probe ignores stray app copies and settles LaunchServices before comparing
- dabcce2 test(macos): coexistence probe compares the recorded defaults, not the step labels
- ead9179 docs(releases): beta.5 also installs and runs beside LibreOffice on macOS and Linux (placed after the Windows line)

## Workflow runs

- Linux full: https://github.com/haduyson/hst-office/actions/runs/42194794215 (success; artifacts `hst-office-linux-deb-42194794215`, `linux-evidence-42194794215/coexistence/`)
- macOS full: https://github.com/haduyson/hst-office/actions/runs/42194798303 (arm64 failed on probe bug 1; x86_64 ok)
- macOS full: https://github.com/haduyson/hst-office/actions/runs/42204294038 (all green, signed; probe bug 2 masked the WARNs)
- macOS full: https://github.com/haduyson/hst-office/actions/runs/42216994678 (arm64 green with the final probe. x86_64 failed at `hdiutil create` while upstream packaged the dmg, inside "Build within time budget". That is a runner flake, unrelated: the same patches built x86_64 green in the two runs above. Intel was not re-dispatched.)
- Quality: https://github.com/haduyson/hst-office/actions/runs/42234599372 (success)

Nothing was tagged, released or deployed. No signing keys were touched (the existing gated sign job ran by itself in 42204294038). No containers or processes are left running. The worktree /home/wt-coexist is left in place.

## Open questions (owner)

1. macOS OOXML and ms-* schemes: LibreOffice and HST both claim xlsx/pptx/ms-word/ms-excel/ms-powerpoint at Alternate rank, and with both installed LaunchServices chose HST. HST cannot rank lower and still appear in "Open With" (the only lower rank, None, also removes the default for HST-only users). The options are to keep this as is, or to drop `ms-*`/Alternate claims (which would cost HST-only users). On Linux these types stay with LibreOffice.
2. macOS HST-only machines: with rank Default, `.odt` opens in TextEdit when HST is the only office suite (ods/odp/xlsx/pptx open in HST; `.docx` goes to TextEdit in every case). Going back to Owner would let HST win `.odt` again but would compete with LibreOffice.
3. The Linux launcher ids changed to `vn.hasontech.hstoffice-*`. Beta testers' pinned launchers, and any defaults they set for `hst-office1.0-*.desktop`, need setting again once.
4. Profile migration is now off on Windows as well, because Setup.xcu is shared. The Windows agent should be aware of this.

## Follow-up 21:39: macOS ODF rank (owner decision)

- Commit 6406b09 fix(macos): HST stays the Owner of the ODF types so a Mac with only HST opens .odt with it.
  - The new appended `hst-macos-odf-owner-rank.patch` restores Owner for the 25 types. The types stay imported, not exported; the other coexistence fixes are unchanged, and `hst-macos-coexist.patch` is unchanged.
  - The new patch also amends the import comment that the earlier patch added. Without that hunk, its reverse would apply to a pristine tree and `apply-patches.sh` would report an "inconsistent tree".
- `check-coexist-plists.py`: the Owner rule is removed (tests updated). `coexist-probe.sh`: a changed default of a document type or an `ms-*` scheme is now a WARN ("either is acceptable"); only LibreOffice's own scheme `vnd.libreoffice.command` still fails.
- The release line now claims unchanged default applications for Linux only. docs/CI.md is updated.
- Gates:
  - `apply-patches --check` = 0 on a pristine tarball tree (163 patches).
  - `check-access-keys --strict` = 0.
  - `ci-quality.sh` 91/91.
  - GitHub Quality: https://github.com/haduyson/hst-office/actions/runs/42237253179 (success).
- Not dispatched for macOS, as instructed; the RC run will build it.

## Research: can doc/docx/xls/xlsx/ppt/pptx open with HST by default?

Based on reading the tree on main (pristine 26.8.1.1 plus HST patches); nothing was run on Windows.

### Windows MSI: what happens today
- **Typical install (default path)**: the custom action `LookForRegisteredExtensions` (setup_native/.../reg4allmsdoc/reg4allmsi.cxx) sets `SELECT_WORD`, `SELECT_EXCEL`, `SELECT_POWERPOINT` and `SELECT_VISIO` for every installed module whose extensions have no default ProgID in `HKCR\.<ext>`.
  - It also overrides when the default value is WordPad or starts with `LibreOffice.`.
  - When Microsoft Office (or any other app) owns the default, those formats are left alone (fdo#39791).
  - `REGISTER_ALL_MSO_TYPES=1` / `REGISTER_NO_MSO_TYPES=1` on the msiexec command line force all or none.
  - Selected formats get `HKCR\.docx` default = `LibreOffice.Docx` and so on: doc, docx, docm, dot(x), xls(x/m/b), xlt(x), ppt(x), pps(x), pot(x), plus vsd for Visio.
  - Every format always gets OpenWithProgids and `HKLM\Software\HASON TECH\HST Office\<ver>\Capabilities\FileAssociations`, and `RegisteredApplications` gets "HST Office <ver>".
- **Result**: on a PC without Office, HST opens these formats by default, unless the user already has a Windows UserChoice for them, which always wins. On a PC with Office, HST is only listed under Open with and in Default apps.
- **Installer UI**: the `FileTypeDialog` with four checkboxes appears only in Custom setup (CustomSetup → FileTypeDialog). Typical setup skips it.
- **In the app**:
  - Tools ▸ Options ▸ General has the upstream Windows-only "Windows Default apps" button and the "Perform check for default file associations on start-up" checkbox. `PerformFileExtCheck` defaults to true on Windows and no HST patch hides them.
  - That start-up check (`vcl/win/app/fileregistration.cxx`; its dialog text is forced to Vietnamese by `hst-windows-fileassoc-vi.patch`) only looks at .odt/.ods/.odp against `LibreOffice.*Document.1`. It runs only when `HKLM\Software\LibreOffice\UNO\InstallPath` points at the running program.
  - It opens the generic Settings ▸ Default apps page.
- **Windows 10/11**: the UserChoice hash stops anyone setting a default silently. The best allowed path is to open Default apps for the app: `ms-settings:defaultapps?registeredAppMachine=HST%20Office%201.0` (the RegisteredApplications name), and fall back to the generic page (what upstream does today).
- **Windows clashes found while reading** (for the Windows MSI agent/coordinator, not changed by me):
  1. The ProgIDs are `LibreOffice.Docx`, `LibreOffice.WriterDocument.1` and so on, the same names LibreOffice uses. Installing one suite overwrites the other's open commands, and uninstalling one deletes the ProgIDs the other relies on.
  2. HST writes `HKLM\Software\LibreOffice\UNO\InstallPath`, which belongs to LibreOffice. That overwrites LibreOffice's value and breaks LibreOffice's own start-up check.
  3. The MSI custom action treats a `LibreOffice.*` default as its own and takes the MS formats over from an installed LibreOffice.

  Fix: own ProgIDs (`HSTOffice.*`), an own UNO InstallPath key, and stop treating `LibreOffice.*` as ours. This is a coexistence bug in beta.5; I recommend fixing it before the release.

### macOS today
- The Info.plist "3rd party formats" entry claims doc/docx/xls(x)/ppt(x) and the other OOXML types as Alternate. The rank is the same in LibreOffice.
- With Microsoft Office installed, Office (Owner) opens them.
- With HST only (probe run 42216994678): xlsx/pptx open with HST, but docx (and per the same claims also doc) goes to TextEdit, which ranks above Alternate.
- With both HST and LibreOffice installed, LaunchServices picks one (HST in the probe).
- A "make HST default" action is possible: `NSWorkspace.setDefaultApplication(at:toOpen:completionHandler:)` (macOS 12+). macOS shows its own confirmation, so the user decides. This needs about 40 lines of Objective-C in vcl/osx or sfx2 (the bundled Python has no PyObjC). On macOS 11 the deprecated `LSSetDefaultRoleHandlerForContentType` would be the fallback.

### Linux today
- The .deb postinst only refreshes the MIME, desktop and icon caches; it sets no default (verified in the deb's postinst and by the container test).
- Since `hst-linux-desktop-ids.patch`, HST is the default only where no other suite handles a type.
- An in-app action can run `xdg-mime default vn.hasontech.hstoffice-{writer,calc,impress}.desktop <types>`, which writes the user's `~/.config/mimeapps.list`. That is the normal way and it applies immediately.

### Decision (owner, 21:4x) and 1.0.0 work items
- **Approved design**:
  - A first-start prompt "Mở tài liệu văn phòng bằng HST Office?" with the buttons Đồng ý / Để sau.
  - The same action under Tùy chọn.
  - A Windows installer checkbox, for example "Dùng HST Office để mở tài liệu văn phòng".
  - Wording rule: never name Microsoft products.
- **beta.5**: nothing new. The existing behaviour is the most that can ship: Windows Typical install registers the formats when no other app owns them; the existing start-up check and Options button cover ODF only.
  - Turning on `REGISTER_ALL_MSO_TYPES` by default is NOT recommended: it would overwrite Office's and LibreOffice's HKCR defaults.
  - The only beta.5 item I recommend is the Windows ProgID/InstallPath clash fix above, which is a bug fix and not part of this new feature.
- **1.0.0 work items** (estimated agent wall-clock, including CI):
  1. Windows: own ProgIDs plus own InstallPath key, if not already done for beta.5 (0.5 day, with an MSI build and the windows-smoke install next to LibreOffice).
  2. Windows installer: the checkbox on the Typical path, which sets `SELECT_WORD`/`SELECT_EXCEL`/`SELECT_POWERPOINT` when ticked. Default: ticked only when no other app owns the format (today's rule); never override another app's HKCR default (0.5 day).
  3. A shared first-start prompt "Mở tài liệu văn phòng bằng HST Office?" (Đồng ý / Để sau). Shown once after install or upgrade, remembered in the profile, never repeated after Để sau unless the user picks the option (0.5 day, in the HST extension).
  4. Platform actions (1.5 days):
     - Windows: extend `fileregistration.cxx` to doc/docx/xls/xlsx/ppt/pptx with the HST ProgIDs, and open `ms-settings:defaultapps?registeredAppMachine=…` with the generic page as fallback.
     - macOS: Objective-C `NSWorkspace.setDefaultApplication` for the OOXML/legacy UTIs, with the system confirmation.
     - Linux: `xdg-mime default`.
  5. Tùy chọn ▸ HST Office ▸ Chung: a "Mở tài liệu văn phòng bằng HST Office" button that runs the same action on all OSes (0.5 day).
  6. Tests:
     - Windows smoke: the checkbox and the registry result.
     - macOS probe: a duti check after the action.
     - Linux container: mimeapps.list written only after the action, and the default unchanged after install (0.5 day).

  Total about 3.5 to 4 days of agent wall-clock.

Status: DONE_WITH_CONCERNS
Summary: Linux and macOS no longer clash with LibreOffice (window classes, default apps, UTIs, URL schemes, Spotlight importer, profile migration); both CI coexistence checks pass on fresh builds. On macOS the Alternate-rank OOXML/ms-* tie goes to HST, which needs an owner decision.
