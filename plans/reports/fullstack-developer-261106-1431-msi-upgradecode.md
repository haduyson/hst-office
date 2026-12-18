# HST Office Windows MSI: own UpgradeCode, beta 1-4 migration, side by side with LibreOffice

Date: 2026-11-06 (Asia/Saigon). Worktree: /home/wt-upgradecode (off GitHub main). Pushed to main.

## Outcome

HST Office's Windows MSI now has its own permanent UpgradeCode. It removes only the beta 1-4 installs made under LibreOffice's code. It also has new component GUIDs, which fix a beta 1-4 to beta.5 upgrade that left about 170 program files missing, and its own ProgIDs and UNO install-path key. Everything is on main (up to 744d843, Quality green) and is included in the final RC build H dbb19c1 (series lines 156, 162 and 164).

Verified on GitHub Windows runners with the first build (run 42186970225):
- New Upgrade table.
- Installs next to LibreOffice 26.8.2.2; both start.
- Replaces beta.4 in the same folder with a single Programs and Features entry.

Not yet verified on a runner: the component-GUID and ProgID patches in a built MSI. My builds of them were cancelled (one by me, one by the coordinator to free the queue for H). Final verification is the release agent's windows-smoke on Desktop Windows run 42255021273, with the scenarios commands, libreoffice-first, hst-first and upgrade-from-beta4.

## New UpgradeCode (permanent, never change)

`{A1751BCB-2603-4428-A5DE-419B438ECFBC}`. It is recorded in docs/BUILD_MATRIX.md ("Mã MSI trên Windows (UpgradeCode)"), in `codes_hst.txt`, in scripts/check-msi-upgrade.py and in scripts/windows/smoke-install-paths.ps1.

## Upgrade table

Before (beta.5 RC, run 42116320574; beta 1-4 had the same rows with 1.0.0.1):

| UpgradeCode | VersionMin | VersionMax | Attr | ActionProperty |
|---|---|---|---|---|
| {4B17E523-5D91-4E69-BD96-7FD81CFA81BB} (LibreOffice) | | 1.0.0.500 | 513 | OLDPRODUCTS |
| {4B17E523-5D91-4E69-BD96-7FD81CFA81BB} (LibreOffice) | 1.0.0.500 | | 2 | NEWPRODUCTS |

After (built MSI, run 42186970225, read with msiinfo):

| UpgradeCode | VersionMin | VersionMax | Attr | ActionProperty |
|---|---|---|---|---|
| {A1751BCB-2603-4428-A5DE-419B438ECFBC} (HST) | | 1.0.0.500 | 513 | OLDPRODUCTS |
| {A1751BCB-2603-4428-A5DE-419B438ECFBC} (HST) | 1.0.0.500 | | 2 | NEWPRODUCTS |
| {4B17E523-5D91-4E69-BD96-7FD81CFA81BB} (LibreOffice) | 1.0.0.0 | 1.0.1.0 | 257 | OLDPRODUCTS |

- The beta 1-4 MSIs, downloaded from the v1.0.0-beta.1..4 releases (SHA256SUMS checked), all have ProductVersion **1.0.0.1** under LibreOffice's code.
- Windows Installer compares only the first three version fields. So the suggested "up to beta.5 exclusive" bound (1.0.0.500 exclusive) would have matched nothing: 1.0.0.1 counts as equal to 1.0.0.500.
- The row therefore covers all of 1.0.0.x: 1.0.0.0 inclusive up to 1.0.1.0 exclusive. Attribute 257 is MigrateFeatures plus VersionMinInclusive, never OnlyDetect.
- LibreOffice for Windows starts at 3.3, so the row cannot match a LibreOffice version. NEWPRODUCTS is only on HST's code.
- The row reuses OLDPRODUCTS, which is already in SecureCustomProperties. RemoveExistingProducts and the MigrateInstallPath custom action therefore treat the old beta like an earlier release; the smoke test confirms the install folder is kept.
- The ProductCode is still a fresh uuidgen GUID per build (msiglobal.pm, not prepare_winpatch). Every release is a major upgrade, as upstream does it.

## Changes (all on main)

| Commit | What |
|---|---|
| 4de2a9c | `hst-msi-upgradecode.patch`: codes_hst.txt plus CODEFILENAME, and the LEGACYUPGRADECODE/VERSIONMIN/VERSIONMAX rows (upgrade.pm validates the GUID format, that the code differs from the own code, and the version format). Also scripts/check-msi-upgrade.py, tests/unit/test_msi_upgrade.py, BUILD_MATRIX, the release-notes line and the website FAQ entry (index.html #windows-libreoffice). |
| f356e36 | windows-smoke matrix `scenario` (input `install_paths`, default on). Also scripts/windows/download-smoke-msi.sh (shared download and SHA check), scripts/windows/smoke-install-paths.ps1 and docs/CI.md. |
| 5fe6e58 | `hst-msi-component-guids.patch`: COMPONENTGUIDSEED (see "Upgrade bug found" below). The check script now also flags components that still carry a beta 1-4 GUID. Also a RELEASE_CHECKLIST rule. |
| ecdf34d | The smoke script waits for msiexec itself, with a timeout. `Start-Process -Wait` also waited for Explorer after the Restart Manager restarted it, which hung a run for 40 minutes. |
| 2ff9d08 | `hst-windows-own-progids.patch`: HSTOffice.* ProgIDs, an HST-owned UNO InstallPath key, and LookForRegisteredExtensions leaving LibreOffice's formats alone. Also tests/unit/test_windows_progids.py and the docs and release-notes repair note. |
| 744d843 | Smoke scenarios hst-first and libreoffice-first, each with an uninstall of the second suite and registry checks. |

All new patches are appended to the series. No committed patch was changed.

## Upgrade bug found (affects any beta 1-4 to beta.5 upgrade, including the RC)

- In the smoke run, upgrade-from-beta4 showed beta.4 removed and one Programs and Features entry, but `soffice.com` was missing.
- The verbose log showed 168 components with "Installed: Absent; Request: Local; Action: Null", followed by FileRemove from beta.4's removal: soffice.bin, soffice.com, sc, sw and others.
- The cause: component GUIDs are MD5(name + "_" + PRODUCTVERSION "1.0"), so they were shared with beta.4. beta.4's HST-built files are version 26.8.1.1, higher than beta.5's 1.0.0.500. Windows Installer keeps the "newer" installed component, and then RemoveExistingProducts deletes it.
- This was also the in-app updater path from beta.4. It was not caused by the UpgradeCode change: the RC had it too.
- I tried REINSTALLMODE=dmus on a throwaway branch (run 42208594147; branch deleted). It fixed the files, but it is package-wide, and the MSI also merges the VC143 CRT into System32 and 27 fonts. kongming confirmed it could downgrade a newer system VC runtime, so I rejected it.
- The fix: a COMPONENTGUIDSEED variable ("1.0-hst2") in the GUID source. HST components get new GUIDs, while the merge-module GUIDs stay unchanged. beta.5 to beta.6 keeps the same seed, and file versions rise.
- Local perl harness: the old seed reproduces beta.4's soffice.com GUID {B79CFE98-...}; the new seed gives {4405A3C3-...}.

## Coexistence findings (requirement 1) and what was fixed

| Shared with LibreOffice | Effect | Status |
|---|---|---|
| UpgradeCode | Install refused when any LibreOffice is present; LibreOffice removes HST | fixed |
| PATCHCODEFILE ooo_patchcodes.txt | variable is never read by solenv (no consumer); file exists only for help packs | no effect |
| language/help-pack codes | not built (`--without-helppack-integration`, no langpacks) | no effect |
| component GUIDs | seeded with "26.8" for LibreOffice, "1.0-hst2" for HST | disjoint |
| install dir | `C:\Program Files\HSTOffice\` vs `...\LibreOffice\` | separate |
| profile | product-specific; migration from other suites is disabled by hst-no-other-suite-profile-migration.patch (in my builds; the smoke uses its own profiles and does not assert migration) | separate |
| ProgIDs `LibreOffice.*`, Capabilities, OpenWithProgids | the last installer owned the open commands; an uninstall deleted the other's | fixed: `HSTOffice.*` |
| HKLM\Software\LibreOffice\UNO\InstallPath | overwritten, then deleted on uninstall; LibreOffice's start-up default-app check broke | fixed: HKLM\Software\HASON TECH\HST Office\UNO\InstallPath. Readers changed: cppuhelper findsofficepath, cli_ure native bootstrap, vcl fileregistration. ODK loaders are disabled in our build and left alone. Updater, Python and VBA do not read it. |
| LookForRegisteredExtensions | took Office formats from LibreOffice (`LibreOffice.*` counted as its own) | fixed: only formats owned by nobody, WordPad or `HSTOffice.*`; `lostub.` dropped; own backup value `HSTBackupAssociation` |
| .odt/.ods/.odp default (HKCR\.odt) | both MSIs set it unconditionally; the last install wins, and uninstalling that suite clears the value (the other suite's ProgID and open command remain) | not fixable by renaming; recorded by the smoke, documented in BUILD_MATRIX |
| App Paths soffice.exe/swriter.exe..., Software\LibreOffice\Layers\URE\1, vnd.libreoffice.command protocol, shell-extension and OLE CLSIDs, AppUserModelIDs `TheDocumentFoundation.LibreOffice.*` | last install wins; uninstall removes the value; taskbar grouping is shared | not changed (no install or start breakage; the OLE CLSIDs and type names are in documents and must stay). Candidates for 1.0.0. |
| OLE storage type names in documents (embedserv, msoleexp, oox) | document format | intentionally unchanged |

Legacy effect: beta 1-4 wrote LibreOffice's ProgIDs and InstallPath. Removing a beta, whether by uninstall or by the beta.5 upgrade, deletes those keys, so a LibreOffice on the same PC loses its open commands until LibreOffice is repaired. The new MSI cannot safely re-create LibreOffice's keys. This is documented in the release notes ("Settings → Apps → LibreOffice → Modify → Repair") and in BUILD_MATRIX.

## In-app updater (beta.5 to beta.6)

- update_helper_cmd.py runs `msiexec /i <msi> /passive /norestart`. That depends only on the Upgrade table: OLDPRODUCTS on HST's code with VersionMax = the new version, inclusive (three-field compare), removes beta.5.
- MigrateInstallPath finds `Software\HASON TECH\HST Office\1.0\{A1751BCB-...}` INSTALLLOCATION, so the folder and the relaunch path stay the same.
- From beta.4, the legacy row and the new component GUIDs apply. The smoke upgrade-from-beta4 scenario covers the msiexec path with /qn.
- Risk, not changed: the helper uses `Start-Process msiexec -Verb RunAs -Wait`. If the Restart Manager restarts Explorer (a loaded shell extension is replaced; the smoke log shows exit 3010 and "applications have been restarted"), `-Wait` may wait for Explorer. That hung the smoke for 40 minutes. Windows PowerShell 5.1's -Wait semantics with RunAs were not verified on a real PC. Recommend: wait on the process handle instead, or test "Cập nhật ngay" from beta.5 to beta.6 on a real PC.

## Gates

- `scripts/apply-patches.sh --check` on a fresh tree extracted from the 26.8.1.1 tarballs: exit 0 after every change; the final run was after the rebase onto 810a03d. Apply followed by `--check` reports "already applied" (idempotent).
- `check-access-keys --strict`: 0.
- `scripts/ci-quality.sh`: 92 commands, 0 failures.
- GitHub Quality CI green: 42186946769 (f356e36), 42216618865 (ecdf34d), 42242482708 (744d843).
- check-msi-upgrade.py `--msi`: the RC fails with 8 rules (Windows msilib run 42187032635 and local msiinfo). Build 42186970225 passes the Upgrade rules but fails "798 components keep their beta 1-4 GUID", which is the bug found above.

## Workflow runs (build/test only; no tag, release or deploy)

| Run | Result |
|---|---|
| Desktop Windows full 42186970225 (f356e36) | success; new UpgradeCode MSI |
| windows-smoke 42187032635 on RC 42116320574 | install-path legs fail at the rule check as designed (RC uses LibreOffice's code); commands leg: first attempt hit an office crash on first document load (unrelated flake), rerun success |
| windows-smoke 42207712582 on 42186970225 | commands success; libreoffice-first **success** (LibreOffice 26.8.2.2 then HST: both registered, one entry each, both start); upgrade-from-beta4 failure: beta.4 removed and the folder kept, but soffice.com missing, which led to the component-GUID fix |
| windows-smoke 42208594147 (throwaway branch, REINSTALLMODE experiment) | files restored; the leg hung on Start-Process -Wait (Restart Manager), which led to ecdf34d |
| windows-smoke 42210615125 | cancelled (accidental duplicate dispatch) |
| Desktop Windows full 42216623224 (ecdf34d) | cancelled by me to rebuild with the ProgID patch |
| Desktop Windows full 42242636381 (744d843, all fixes) | cancelled by the coordinator during Build: it blocked the RC build |
| Desktop Windows full 42255021273 (H dbb19c1, all my patches plus the policy-key and taskbar-id patches) | in progress, release agent |
| windows-smoke on 42255021273 (dispatched by the release agent) | pending: this is the final verification of the component GUIDs, the ProgIDs and InstallPath, hst-first and the uninstall checks |

LibreOffice MSI used by the smoke: https://download.documentfoundation.org/libreoffice/stable/26.8.2/win/x86_64/LibreOffice_26.8.2_Win_x86-64.msi, SHA256 ff4b911403b67ee9e6249f820f9782c44bb32c94fdaa45b0da53a8e419e5307a. The archive URL for 26.8.2.2 is the fallback. The GPG signature from the LibreOffice build key C2839ECA… was verified locally. Its own Upgrade table has OLDPRODUCTS with no minimum on LibreOffice's code, which is how LibreOffice used to remove HST betas.

## Unresolved questions

0. The new smoke code paths (hst-first, uninstall, registry checks, Get-RegDefault/Assert-Owns) have not run on Windows yet. The first run is H's smoke. If a leg fails, check the script before the MSI (the evidence artifact windows-install-paths-<scenario>-<run> has the state-*.json files and verbose logs).

1. Downgrades within 1.0.0.x are not blocked: NEWPRODUCTS compares three fields, so an older 1.0.0.x beta silently replaces a newer one. This is upstream behaviour and unchanged.
2. The App Paths, Layers\URE, the vnd.libreoffice.command protocol, the shell-extension CLSIDs and the AUMIDs are still shared with LibreOffice. Should they go into 1.0.0?
3. Updater `Start-Process -Wait` with the Restart Manager restarting Explorer (see above): verify on a real PC.
4. The beta.5 RC MSI (run 42116320574) was never released. Any tester PC that has it installed is covered by the legacy row (1.0.0.500 is inside 1.0.0.x).

Status: DONE_WITH_CONCERNS
Summary: The MSI has its own UpgradeCode, removes beta 1-4 within 1.0.0.x only, uses new component GUIDs so the beta.4 upgrade keeps all files, and uses its own HSTOffice ProgIDs and UNO key. All of it is on main and in RC build H. The GUID and ProgID patches and the hst-first and uninstall scenarios are verified only by tests and local harnesses until the release agent's windows-smoke on run 42255021273 passes.
