# Windows: no CLI-UNO bridge in the MSI, plus a risk review (1.0.2)

Branch `feat/windows-no-cli-uno` (worktree `/home/wt-no-cli`, based on origin/main 64ca41f). Not merged.

## Outcome

- The legacy CLI-UNO (.NET Framework) bridge is removed from the Windows MSI in the clean upstream way. The Windows
  configure options gain `--disable-cli`, and the new patch `hst-windows-no-cli-uno.patch` builds the scp2 ASSEMBLY
  items only when `ENABLE_CLI` is set. Without the patch the installer would stop with "files could not be found".
- No VBA, COM, Python, extension or signing code uses these assemblies. The evidence is below; verdicts are per item.
- The regression guard is `scripts/check-msi-no-cli.py`. It checks the sources in Quality CI and a built MSI with
  `--msi`. It runs in desktop-windows after the build and in windows-smoke.
- The runner probe has two new windows-smoke scenarios, `upgrade-from-1.0.1` and
  `upgrade-from-1.0.1-with-libreoffice`. Each one goes upgrade → GAC → VBA headless → repair → refused downgrade →
  uninstall.


## Changes (branch commits)

| File | Change |
|---|---|
| `build-config/windows-x86_64.conf` | `+--disable-cli` (next to the existing `--without-dotnet`) |
| `patches/libreoffice/hst-windows-no-cli-uno.patch` (new) | `scp2/source/ooo/ure.scp`, `file_library_ooo.scp`: `#if defined _MSC_VER && ! defined _ARM64_ && defined ENABLE_CLI`; `scp2/InstallModule_ure.mk`, `InstallModule_ooo.mk`: `ENABLE_CLI` in `define_if_set` |
| `patches/libreoffice/series` | appended on the branch: `hst-windows-no-cli-uno.patch` (coordinator: same line on main) |
| `scripts/check-msi-no-cli.py` (new, 152 lines) + `tests/unit/test_check_msi_no_cli.py` (9 tests) | static checks and `--msi` checks: no cli_* in File, no MsiAssembly/MsiAssemblyName rows, RemoveExistingProducts before InstallInitialize |
| `.github/workflows/desktop-windows.yml` | step after "Upload installer": `check-msi-no-cli.py --msi` (fails the job, the MSI stays downloadable) |
| `.github/workflows/windows-smoke.yml` | runs check-msi-no-cli in the MSI-rules step; adds the scenarios `upgrade-from-1.0.1` and `upgrade-from-1.0.1-with-libreoffice` (1.0.1 MSI pinned by SHA256 a522669c…) |
| `scripts/windows/probe-upgrade-no-gac.ps1` (phases upgrade and maintain), `probe-vba-headless.py`, `run-vba-probe.sh` (new) | GAC file hashes at each step; upgrade, repair (`/fomus`), downgrade (only when the new version is higher) and uninstall; VBA in Sheets and Writer, run before and after an .xlsm/.docm round trip, with the office's own python.exe, as separate time-limited workflow steps (job limit 70 min) |
| `docs/BUILD_MATRIX.md`, `docs/CI.md`, `docs/RELEASE_CHECKLIST.md` | the decision, the checks, the scenarios |

Why the patch is needed: in the pinned 26.8.1.1 source, the File items in `ure.scp:32-169` and
`file_library_ooo.scp:29-65` are gated only by `_MSC_VER && !_ARM64_`, not by `ENABLE_CLI`. Without the patch,
`--disable-cli` alone fails packaging (`installer/scriptitems.pm` `remove_Files_Without_Sourcedirectory`: a missing
file is an error). The module file lists keep the gids. par2script ignores an undefined gid in a module `Files` list:
upstream already lists the never-defined `gid_File_Dl_Cli_Cppuhelper_Assembly`, and Arm64 builds have none of them.
`--disable-cli` also drops `cli_uno.dll` (Repository.mk:612) and `cli_cppuhelper` (Repository.mk:605).

Gates (branch): unittest discover 1276 OK (10 skipped); check-workflows, check-doc-links, check-extensions (after
build-extensions), check-msi-coexist, check-msi-upgrade, check-authored-lines and windows preflight-local pass. The
fresh-apply check returns 0. The upgrade and coexist checks were not changed: neither reads assembly tables, and
check-msi-no-cli covers sequencing.

## Risk review (the owner's 7 points)

Source evidence: a full scan of every .cxx/.hxx/.h/.c/.py/.java/.xcu/.xcs/.component/.mk/.scp/.inc/.pm/.idt/.ulf/.bas/.xba/.js
in the pinned libreoffice-26.8.1.1 tarball for `cli_(ure|uno|cppuhelper|basetypes|uretypes|oootypes)`,
`net_(uno|bootstrap)`, `mscoree`, `CLRCreateInstance` and `CorBindToRuntime`. It found 58 files, all in `cli_ure/`,
`net_ure/`, `bridges/source/net_uno`, `unoil/` (build), `odk/` (disabled), `testtools/`, Repository*.mk,
`solenv/gbuild` (CliAssembly), `scp2/source/ooo/{ure,file_library_ooo}.scp`, `instsetoo_native/util/openoffice.lst.in`
(version include only) and `solenv/clang-cl/config_global.h`. There are no hits in basic, basctl, vbahelper,
oovbaapi, sc, sw, oox, filter, scripting, extensions (the OLE bridge), embedserv, shell, desktop, sfx2, xmlsecurity,
pyuno, setup_native, cppu, cppuhelper or stoc. The HST tree has no reference either (patches, extensions, scripts,
tools). The one exception is `hst-windows-own-progids.patch`, which edits `cli_ure/source/native/native_bootstrap.cxx`.
The `clr` hit in `hst-vba-kept-project-classes.patch` is `lclRestoreStorageClasses`, a false positive.

1. **VBA macros: no risk.** VBA runs in-process in C++: basic (`Option VBASupport`), vbahelper, the sc/sw
   `vbaobj`/`vbaswobj` object models, oox VBA import and export, and basctl dialogs and UserForms. None of them links to
   or loads a cli target: the only makefiles that name one are odk and testtools. The ~50 hst-vba-* patches touch
   basic, basctl, oovbaapi, oox, sc, sw, sfx2 and filter, never cli_ure. Headless run on the 1.0.1 Linux build (same
   code): Sheets `Range/Worksheets` "42|Data" and Writer `ActiveDocument` "Xin chao|1" passed, both in a new document
   and after an .xlsm/.docm save and reload. On the Windows runner the same probe runs after installing the new MSI
   (see Runner results).
2. **COM/OLE automation: no risk.** The automation server is `extensions/source/ole` (oleautobridge, native
   C++/IDispatch). It has no CLI reference. `smoke-com-automation.ps1` drives it from PowerShell through
   `[System.__ComObject].InvokeMember`, which is .NET's own COM interop and needs no cli_*. The ProgIDs and registry come
   from `hst-windows-own-progids.patch` and `hst-windows-own-automation-names.patch`, which this change does not touch.
   Note that, by an earlier decision, HST registers `HSTOffice.ServiceManager` and not
   `com.sun.star.ServiceManager`. A VBScript `CreateObject("com.sun.star.ServiceManager")` reaches LibreOffice, not HST,
   and that is unrelated to this change. The windows-smoke `commands` scenario on the new MSI covers COM (see Runner
   results).
3. **.NET programs on CLI-UNO: low risk, real for the rare user who has one.** A C# program referencing
   `cli_uretypes`/`cli_ure`/`cli_cppuhelper` (token ce2cb7e279207b9e) and calling `uno.util.Bootstrap.bootstrap()`
   will no longer work against an HST-only PC. On a PC with LibreOffice it never used HST, for three reasons:
   - The identities are identical. 1.0.1 and LibreOffice 26.8.2 MSIs carry the same names and versions: cli_ure
     1.0.23.0, cli_cppuhelper 1.0.23.0 x86, cli_basetypes 1.0.20.0, cli_uretypes and cli_oootypes 1.0.9.0, and the
     same policy.1.0.* assemblies.
   - The first installer's bytes stay in the GAC. The runner showed 0 files changed by 1.0.1 when LibreOffice was
     there first.
   - HST's native bootstrap reads `HKLM\Software\HASON TECH\HST Office\UNO\InstallPath`, while such tools target
     LibreOffice's key.

   Vietnamese accounting and e-invoice tools generally automate MS Office (Interop) or use file libraries, or
   `soffice --convert-to`. CLI-UNO is legacy: upstream calls it "old CLI bindings". Mitigation: such a tool should
   target LibreOffice, which ships these assemblies, or the release notes can say "HST Office 1.0.2 no longer ships
   the .NET CLI-UNO bridge". The new upstream .NET bindings (net_uno/net_bootstrap) are not built because
   `--without-dotnet` was already set: Repository.mk:616 and `bridges/Module_bridges.mk`. The 1.0.1 MSI File table has
   no net_* files, and nothing changes there.
4. **Coexistence with LibreOffice: no risk; the change removes a latent conflict.** The runner run
   `upgrade-from-1.0.1-with-libreoffice` (dry run with the 1.0.1-content main MSI) gave:
   - LibreOffice puts 15 cli_* files in the GAC. 1.0.1 then installs with exit 0 and no 1304, and leaves all 15
     byte-identical (SHA256), with nothing new.
   - The upgrade leaves them byte-identical too.

   GAC references are per product and per component: HST's component GUIDs differ from LibreOffice's (for example
   cli_ure `{4945D026…}` vs `{585DC37A…}`). Removing HST's references does not remove LibreOffice's assemblies. The new
   run checks repair, downgrade and uninstall, and runs LibreOffice's own VBA (its python.exe) after HST is uninstalled.

   On the cause of 1304: coexistence did not reproduce it on the runner, so it is not the cause by itself. On HST5
   the logged cause was Smart App Control blocking the unsigned `policy.1.0.cli_cppuhelper.dll` (Fusion hr
   0x800711C7). Other 1304 reports fit AV or a locked .NET GAC. Removing the GAC step removes that whole class of
   failure.

   Residual edge: if HST 1.0.0/1.0.1 was installed before LibreOffice, the GAC copy holds HST-built bytes, and those
   stay after the upgrade under LibreOffice's reference. They are functionally the same bridge, except that
   `cli_cppuhelper`'s native bootstrap reads HST's key. This only matters to a CLI-UNO .NET program. Mitigation: Repair
   LibreOffice. It existed before this change, so it is low risk.

   SAC note: removing CLI does not make HST installable under Smart App Control. The custom-action DLLs and
   soffice.exe are still unsigned; that is the signing agent's job.
5. **Upgrade, repair, uninstall, downgrade: low risk, plus one real but harmless finding (runner-verified).**
   - **Finding:** after the upgrade from 1.0.1, one file stays in the GAC:
     `GAC_64\cli_cppuhelper\v4.0_1.0.23.0__ce2cb7e279207b9e\cli_cppuhelper.dll` (212 KB). The old product's
     uninstall log shows `AssemblyUnpublish(... cli_cppuhelper ... processorArchitecture="x86")`: upstream scp2
     (`ure.scp`) declares it x86, but the x64 build's assembly is AMD64, so Fusion put it in GAC_64 and cannot find the
     x86 name at removal. LibreOffice 26.8.2 x64 declares the same x86 name (its MsiAssemblyName), so it has the same
     leak. The leftover comes from the **old** product's uninstall, which the new MSI cannot change; a plain
     `msiexec /x` of 1.0.1 leaves it too. Nothing loads it (cli_ure, cli_uno and the policy assemblies are gone), and
     no product references it any more.
   - Options for the owner: (a) accept it and write it down (recommended; done in BUILD_MATRIX); (b) a 1.0.2 custom
     action that uninstalls the AMD64 identity through the Fusion API with the old product's reference. That is
     risky: a LibreOffice x64 on the same PC holds a dangling reference to the same file, and it needs its own test
     cycle. (c) A manual cleanup note for admins.
   - The probe reports the file as `KNOWN` and fails on anything else.
   - Upgrade: RemoveExistingProducts runs at 675, before InstallInitialize at 700, so it uninstalls the old product
     (its MsiUnpublishAssemblies included) before installing the new one. In the dry run the old product went away
     with exit 0 and no 1304.
   - The new MSI has no cli components, MsiAssembly rows or feature references, so repair has nothing to look for.
     The probe runs `msiexec /fa` with exit 0, no 1304, and the GAC unchanged.
   - Downgrade: 1.0.1's own NEWPRODUCTS row (VersionMin 1.0.1.10000) plus the type-19 `NewProductFound` action refuse
     it. The Upgrade table is unchanged by this work (check-msi-upgrade passes on the new MSI). This could not be
     tested on the runner: the branch build is ProductVersion 1.0.1.10000, the same as 1.0.1, because VERSION is
     still 1.0.1 on main. The probe runs the check once the version is higher.
   - Repair uses `/fomus` (what Programs and Features runs). A forced `/fa` rewrites the system C++ runtime, and the
     Restart Manager then killed the runner's agent: two runs were lost that way. This comes from the VC runtime
     merge modules (see check-msi-upgrade's VC_REDIST note) and is unrelated to CLI.
   - Uninstall: the probe asserts no HST product and the GAC as before.
   - check-msi-upgrade and check-msi-coexist are unchanged; they do not read assembly tables. check-msi-no-cli asserts
     the sequencing.
6. **Other loaders: no risk.**
   - Python (pyuno) and Basic have no hit. Java is not built (`--without-java`).
   - Extensions: hst-vietnamese-tools is Python/XCU with no .NET. Third-party .oxt files are UNO components in
     C++/Python/Java/Basic, and an .oxt cannot install GAC assemblies.
   - USB-token signing (xmlsecurity mscrypto/CryptoAPI) has no hit.
   - The update helper uses msiexec, and the crash reporter (breakpad) is disabled.
   - Shell extension, file associations, Start Center and PDF viewer: no hit in shell, desktop, sfx2 or sdext.
   - cppuhelper bootstrap (`cppuhelper/source/findsofficepath.c`) is native and not CLI.
   - `tests/unit/test_windows_progids.py::test_install_path_key_is_hst_owned_everywhere` asserts that the patch hunk
     for `cli_ure/source/native/native_bootstrap.cxx` swaps the registry key. That hunk still applies, since the file
     is in the tarball, so the test still passes. The file is no longer compiled on Windows, so the hunk is now inert.
     The test still guards that every reader of the key is HST-owned, and if someone re-enables CLI the hunk stays
     correct. I left both as they are, because changing an existing patch is your call.
7. **Licence and docs: no licence change.** cli_* are LibreOffice MPL-2.0 code with no third-party notice, and
   `docs/LICENSE_AUDIT.md` lists none of them (checked), so it needs no edit. The docs that changed are BUILD_MATRIX,
   CI and RELEASE_CHECKLIST. Size: 1.0.1 carries 16 cli files (1,947,801 bytes uncompressed) plus cli_uno.dll. The
   1.0.1 MSI is 234,606,592 bytes; the new MSI size is in the results.

## Runner results

- **desktop-windows 43219652211 (commit 6e0e8af): success.** `check-msi-no-cli --msi`: 0 failures. Locally
  with msiinfo on the artifact: MsiAssembly 0 rows, MsiAssemblyName 0 rows, no cli_* file. The only `cli` names left
  are Python's `cli-32/64/arm64.exe` setuptools launchers. RemoveExistingProducts is at 675, InstallInitialize at 700.
  check-msi-upgrade: 0 failures (4 rows). check-msi-coexist: 0 failures (1777 rows). MSI size: 234,188,800 bytes,
  417,792 bytes (0.4 MB) smaller than the 1.0.1 MSI (234,606,592).
- **windows-smoke 43282141207 (full matrix on the new MSI):**
  - commands passed. It includes the COM automation step (HSTOffice.ServiceManager, Writer/Sheets.Application, VBA
    object model over IDispatch from PowerShell), every HST command, AppUserModelIDs and shortcuts.
  - ui-parity, ui-parity-unticked, libreoffice-first, hst-first, uninstall-beta4-then-install and upgrade-from-beta4
    passed.
  - ui-parity-old-profile and upgrade-from-beta5 failed while downloading beta.5:
    `office.hasontech.vn/tai/1.0.0-beta.5/…msi` now returns 404. This is unrelated and was there before; the
    workflow needs a new beta.5 source.
- **windows-smoke 43322936105 (final probe, base be2c549):**
  - `upgrade-from-1.0.1`: **passed**. Before: 0 GAC cli files. 1.0.1 added 15. The upgrade gave exit 0, no 1304, 1
    KNOWN orphan and nothing else, one product with the new ProductCode, and no cli file in the install folder. VBA
    in HST passed 4/4: Sheets "42|Data" new and after .xlsm, Writer "Xin chao|1" new and after .docm. Repair
    `/fomus` gave exit 0 with no 1304 and the GAC unchanged. Downgrade NOT TESTED (same version). Uninstall gave exit
    0, no product, and the GAC unchanged apart from the KNOWN file.
  - `upgrade-from-1.0.1-with-libreoffice`: the HST checks all passed. LibreOffice's 15 GAC files stayed
    byte-identical through 1.0.1, upgrade, repair and HST uninstall, with no orphan in this case. VBA in HST passed
    4/4. LibreOffice VBA, both while HST was installed and after HST was uninstalled, passed Sheets new, Sheets after
    .xlsm and Writer new; it failed only "Writer after .docm" (script not found).
  - That failure is stock LibreOffice behaviour: it writes into .docm only a VBA project read from the file. HST's
    `hst-vba-authoring.patch` (sw docxexport `WriteCurrentVBA`) adds the export of a new one. The result is
    identical with and without HST installed, so it does not come from HST.
  - Fix committed in 577060a: LibreOffice runs pass `--info-only docm`. It was NOT re-run on CI, because the
    coordinator asked for no more dispatches.

## Unresolved / for the owner

1. The orphan `GAC_64\cli_cppuhelper.dll` left by the 1.0.0/1.0.1 uninstall: accept and document (recommended), or
   fund a Fusion-API cleanup custom action (risky, needs its own test cycle)?
2. The downgrade block was not exercised at runtime, because the branch build has the same version as 1.0.1. It will
   run in the smoke once VERSION is 1.0.2.
3. The windows-smoke beta.5 source returns 404 (`tai/1.0.0-beta.5`), which breaks ui-parity-old-profile and
   upgrade-from-beta5. This is unrelated to this branch.
4. The `--info-only docm` change for the LibreOffice VBA steps is unverified on CI (one smoke run, about 25 min,
   `scenarios=["upgrade-from-1.0.1-with-libreoffice"]`, when convenient).
5. Removing CLI does not make HST installable under Smart App Control; signing is still required (HST5).

## Merge plan

1. Append `hst-windows-no-cli-uno.patch` to `patches/libreoffice/series` on main. It is already appended on the branch
   (last line); it is independent of the other scp2 patches, and the fresh apply over the full series returns 0.
2. Merge `feat/windows-no-cli-uno`: config, patch, check, tests, workflows, probe scripts, docs.
3. Release gate (RELEASE_CHECKLIST): `check-msi-no-cli.py --msi` passes, and the smoke scenarios `upgrade-from-1.0.1`
   and `upgrade-from-1.0.1-with-libreoffice` pass on the 1.0.2 MSI.
4. Release notes: "HST Office 1.0.2 no longer installs the legacy .NET CLI-UNO assemblies into the GAC
   (fixes error 1304). .NET programs that automate an office suite through CLI-UNO should use LibreOffice."
