# App shortcuts (HST Writer, HST Sheets, HST Slides) and hiding HST Base

Branch `feat/app-shortcuts`, worktree `/home/wt-app-shortcuts`, base origin/main 7dc1340. One commit, c457e99. It is
committed locally and has not been pushed. Two new patches are appended to the end of `patches/libreoffice/series`:
`hst-msi-app-desktop-shortcuts.patch` and then `hst-hide-base-launchers.patch`. Both are made against the pristine
26.8.1.1 tarball plus the series, with 8 context lines. `fresh-apply2.sh` applies the whole series with exit 0, and the
touched files come out byte-identical to the intended edits. No build has been run: neither the MSI nor the dmg could be
built here.

## Inventory before the change

| OS | What existed |
|---|---|
| Windows MSI | The Start menu already had HST Writer, HST Sheets and HST Slides (`hst-packaging-scp2.patch`), plus HST Draw, Math and Base, HST Office and Safe Mode. They sit directly in Programs (`gid_Folder_Staroffice51` = "."), point to `swriter.exe`, `scalc.exe` and `simpress.exe` with their own icons, and carry HST AppUserModelIDs. There was **one** desktop shortcut, "HST Office <ver>" (the Start Center), controlled by the `CREATEDESKTOPLINK` box on the *Ready to Install* page, ticked by default. |
| macOS | Only `HST Office.app`. There was no per-app entry point. |
| Linux deb | The launchers `vn.hasontech.hstoffice-{writer,calc,impress}.desktop` were already named HST Writer, HST Sheets and HST Slides, with `Icon=vn.hasontech.hstoffice-<module>` (the HST icons) and `Categories=Office;WordProcessor|Spreadsheet|Presentation`. I checked this in the built `instdir/share/xdg`. |

## Windows: `hst-msi-app-desktop-shortcuts.patch`
- **scp2:** Each of `folderitem_writer/calc/impress.scp` now has a desktop FolderItem (`PREDEFINED_DESKTOP`). It has the same name, target exe, icon and AppUserModelID as the app's Start menu entry.
- **Per-app component:** Each shortcut's component is its own helper file, `program/desktophelper_<module>.txt`. That file is in the app's brand module (`module_*.scp`, `#ifdef WNT`) and has `ComponentCondition CREATEDESKTOPLINK=1`. As a result:
  - a shortcut is installed only together with its app, and only when the box is ticked;
  - uninstall removes it together with the component;
  - a major upgrade (RemoveExistingProducts) removes the old product's shortcuts first, so they are never duplicated.
- **Helper files:** `setup_native/Package_misc.mk` packages the three helper files, which are copies of `desktophelper.txt`.
- **Dialog:**
  - **Where the box is:** The *Setup Type* page now has the box `DesktopLink` → `CREATEDESKTOPLINK`, labelled "Tạo lối tắt trên màn hình nền" (en-US "Create desktop shortcuts"). It sits below the default-apps box and shows for both Typical and Custom. To make room, the default-apps box moved from y 208 to 196 and the radio group was shortened from 120 to 115.
  - **Default and tab order:** It is ticked by default (`property.pm` sets `CREATEDESKTOPLINK=1`). Tab order: RadioGroup → DefaultApps → DesktopLink → Back.
  - **Old box removed:** The Ready to Install box for the same property is removed, so the user is asked only once. The `Cancel` tab link and the ControlC row were fixed accordingly.
- **Existing shortcut kept:** The existing "HST Office" desktop shortcut is kept. With `CREATEDESKTOPLINK=0`, no desktop shortcut is created at all.

## macOS
- **Mechanism:** The launchers live *inside* the app, at `HST Office.app/Contents/Helpers/HST {Writer,Sheets,Slides}.app`. I chose this because the dmg, notarization, translocation, the first-run move to /Applications and the in-place updater all carry the launchers along with no extra step. A Dock tile names the launcher by path, so it keeps working after an update.
  - Copying the launchers to `/Applications` would need admin rights there, the copies would go stale after updates, and they would be left behind on uninstall.
- **Stub (`scripts/macos/hst-app-launcher.m`):** A native Objective-C program with no shell and no AppleScript. It reads `HSTOfficeModule` and `HSTOfficeHostIdentifier` from its Info.plist. The host app is three levels up, and its bundle id is verified.
  - **Office not running:** it calls `NSWorkspace openApplicationAtURL` with `--writer`, `--calc` or `--impress`. HST Office then stays its own responsible process for privacy prompts.
  - **Office running:** it runs the host's `soffice --<module>` once. That process hands the request over the single-instance pipe and exits. The launcher then yields activation to the office and activates it (macOS 14 cooperative activation).
  - **Missing host:** it shows a Vietnamese alert.
  - **Info.plist:** `LSUIElement` is set, so the launcher has no menu bar or Dock icon of its own.
- **Build (`scripts/macos/make-app-launchers.py`):** Compiles the stub with clang for the build's arch and the host's `LSMinimumSystemVersion`. It builds the icns from `assets/brand/icons/hst-{writer,sheets,slides}-*.png` and writes an XML Info.plist with ids `vn.hasontech.hstoffice.launcher.{writer,sheets,slides}`.
  - It is called from `trial-build.sh --collect` before precompile and ad-hoc signing.
  - `--verify` checks each launcher: module, display name, arch, icon and signature.
- **Signing (`sign-notarize.sh`):** Upstream's `macosx-codesign-app-bundle` signs every nested `.app` with a *parent-process launch constraint*, which would stop a launcher started from the Dock. A new step 2b therefore re-signs the launchers without the constraint (Developer ID, hardened runtime, timestamp, no entitlements). It then re-seals the app with exactly the same command upstream uses as its last step. The usual gates, notarization and stapling run after that.
- **"Thêm vào Dock":**
  - **Where:** Tùy chọn ▸ HST Office ▸ Mở tài liệu, in a new section "Lối tắt ứng dụng". It is in the options page rather than the HST menu because `Addons.xcu` cannot be made OS-specific.
  - **Behaviour:** It always asks first, and "Để sau" changes nothing.
  - **Mechanism:** It reads the Dock with `defaults export com.apple.dock -` and adds only the missing tiles with `defaults write … persistent-apps -array-add`. It checks that the Dock kept them, and only then runs `killall Dock`.
  - **Refusals:** It will not run from a dmg, Downloads or a translocated copy.
  - The code is in `hst_office/app_shortcuts.py` (logic, no uno) and `hst_office/app_shortcuts_ui.py` (dialogs).

## Linux
- **Launchers:** They were already correct; nothing changed in the product.
- **Regression check:** `check-desktop-entries.py` (run by the Linux CI build) now fails when a launcher of the three apps loses its name, its HST icon, the Office category, or menu visibility.
- **Optional command:** Same options section, button "Tạo lối tắt trên màn hình nền":
  - it asks first, then copies the installed launchers to the XDG desktop folder (localised names are supported);
  - each copy keeps its desktop id, so running the command again replaces the shortcuts and never doubles them;
  - each copy is made executable (0755) and marked trusted with `gio set … metadata::trusted true` when gio exists.
- **Windows:** The section is hidden, because the installer creates the shortcuts there.

## HST Base hidden (owner decision 04:17): `hst-hide-base-launchers.patch`
- **Windows:** The "HST Base" Start menu entry and its AppUserModelID property are removed from `folderitem_base.scp`.
  - A major upgrade removes the old product's entry.
  - The `.odb` association is unchanged (`HSTOffice.DatabaseDocument.1` → `program\sbase.exe -o`).
  - No Base desktop shortcut is created.
- **File ▸ New:** `Common.xcu` Menus/New `m5` (`private:factory/sdatabase`) is removed. This also removes Base from the macOS Dock menu and the Windows tray menu, which only list File ▸ New apps. The Start Center already hid the Base button (`hst-start-center-banner.patch`).
- **Linux:** `base.desktop` gets `NoDisplay=true`, and `MimeType` is kept so `.odb` files still open. `startcenter.desktop` loses its Base action.
- **macOS:** No Base launcher is built.
- **Module:** It stays installed.
- **Checks:**
  - `tests/unit/test_hide_base_launchers.py`;
  - `check-desktop-entries.py`: the Base launcher must be hidden but still handle `.odb`, and the HST Office launcher must have no Base action;
  - `check-app-shortcuts.ps1`:
    - no "HST Base" `.lnk` after install, upgrade from beta.4 or beta.5, or uninstall;
    - `.odb` maps to an HSTOffice.* type that opens with the installed `sbase.exe`;
  - macOS probe: no Base launcher; File ▸ New has no database; a new `.odb` opens in HST Office from a cold start.

## Verification
- **Unit tests:** `python3 -m unittest` passes for the new and touched tests: `test_msi_app_desktop_shortcuts`, `test_hide_base_launchers`, `test_app_shortcuts`, `test_app_shortcuts_options`, `test_macos_app_launchers` and `test_check_desktop_entries`. The patched-tree checks in the MSI and Base tests also pass when `HST_LO_SRC` points to the fresh-applied tree (SetupType tab cycle, layout bounds, one `CREATEDESKTOPLINK` box, no Base entry points).
- **Quality suite:** `scripts/ci-quality.sh` ran 151 commands with **1 failure**: `check-authored-lines` flags `scripts/check-workflows.py`. That file was already 273 lines on main; my only change is one line that adds the new probe to the list of workflows allowed `actions: read`, which `gh run download` needs.
- **Workflow check:** `scripts/check-workflows.py` passes (19 workflows).
- **Static checks:** shellcheck is clean on `sign-notarize.sh`, `trial-build.sh` and `app-launchers-probe.sh`; the scp files were checked by preprocessing them with cpp (`-DWNT` and without).
- **Not checked locally:**
  - The PowerShell scripts could not be parsed here because pwsh is not installed. windows-smoke parses them first (`check-ps-syntax.ps1`).
  - The Objective-C stub has not been compiled. The first macOS build compiles it.

## CI (needs builds; nothing dispatched)
- **Windows:**
  - **commands:** checks the three app shortcuts on the desktop and in the Start menu (target exe, no arguments, AppUserModelID, exactly one of each), no Base, and `.odb` opens. A final step uninstalls and checks that nothing is left.
  - **ui-parity-unticked:** installs with `CREATEDESKTOPLINK=0` and checks that only the Start menu entries exist.
  - **upgrade-from-beta4 / upgrade-from-beta5:** checks exactly one of each shortcut after the upgrade (no duplicates, no Base). beta.4 also checks that nothing is left after uninstall.
  - **Needs a full desktop-windows build** of this branch. Running it against 42883707817 or 42786113915 would only show that the old MSI lacks the new shortcuts, so I did not dispatch it.
- **macOS:** The new workflow `macos-app-launchers-probe.yml` (input `run_id`) installs the arm64 dmg into /Applications and checks:
  - each launcher bundle: module, name, icon, signature, and Gatekeeper when signed;
  - by opening the launchers through Launch Services and inspecting the open documents over UNO:
    - cold start: Writer, Sheets and Slides each open their own document;
    - warm start: Sheets and Slides open into a running Writer;
    - exactly one office process, and no launcher left running;
  - "Thêm vào Dock";
  - the Base checks.
  - **Needs a full desktop-macos build of this branch**, ideally with signing, so that the constraint-free re-sign and notarization are exercised. Then dispatch the probe with that run id.
- **Linux:** The Base and launcher checks run inside the regular `desktop-linux` build (`ci-build.sh` → `check-desktop-entries.py`).

Status: DONE_WITH_CONCERNS
Summary: Per-app launchers are in place on all three OSes:
- Windows installer desktop shortcuts with a setup-type box ticked by default;
- macOS launcher apps inside the bundle, plus "Thêm vào Dock";
- a Linux "Tạo lối tắt trên màn hình nền" button (the Linux launchers were already correct).

HST Base is hidden everywhere while `.odb` files still open. Unit and static checks pass, and both new patches apply cleanly to the pristine tree.
Concerns/Blockers:
- **Nothing is build-verified yet.** The MSI, the Objective-C stub, the signed launchers and notarization all need full desktop-windows and desktop-macos builds of `feat/app-shortcuts`, followed by windows-smoke and macos-app-launchers-probe. The branch is committed locally (c457e99) and has not been pushed.
- **Silent installs and the updater bring the desktop shortcuts back.** They do not pass `CREATEDESKTOPLINK`, so its default of 1 recreates the desktop shortcuts on every update, even if the user deleted them. Upstream behaves the same way for its HST Office shortcut. Remembering the choice across upgrades (a registry value plus AppSearch) would be a follow-up if the owner wants it.
- **The quality job still fails `check-authored-lines`** on the oversize `scripts/check-workflows.py` (pre-existing). The main quality job is already red for other reasons.
- **Windows ".odb still opens" is a proxy check:** it checks the registry and `sbase.exe`. A real open of an `.odb` is checked only by the macOS probe.

Unresolved questions:
- Should the existing "HST Office" Start Center desktop shortcut stay next to the three new ones? It is kept for now; removing it is a one-line condition change.
- The macOS launchers can only be pinned from Tùy chọn ▸ HST Office, or found inside the app bundle. They do not appear in /Applications, Launchpad or Spotlight. Is that enough, or should they also be copied to /Applications?
