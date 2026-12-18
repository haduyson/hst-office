# Windows MSI: upgrading from beta 1-4 lost program files (root cause and fix)

Date: 2026-11-07 04:42 (Asia/Saigon). Fix commit: **423412b** on main. Quality CI is green: https://github.com/haduyson/hst-office/actions/runs/42298584010. I dispatched no build and no smoke.

## Root cause
- Beta 1-4 stamped HST's own executables with FileVersion **26.8.1.1**; beta.5 stamps them **1.0.0.500**.
- During costing, Windows Installer compares each component's key file on disk with its File-table version. A higher installed version blocks the install of that component: H's log shows "Disallowing installation of component: {...} since the same component with higher versioned keyfile exists", then "Action: Null".
- The GUID does not matter: in H, soffice.com already has the new GUID {4405A3C3-...} and is still disallowed. So hst-msi-component-guids.patch alone did not help.
- RemoveExistingProducts (675) runs after costing (500) and deletes beta.4's copy. InstallFiles therefore copies nothing for those components.

It is not RemoveExistingProducts placement (it already sits between InstallValidate and InstallInitialize), not unversioned files, and not GUIDs shared with LibreOffice.

## Evidence
- H MSI = artifact of run 42264925378; its SHA256SUMS checks out. Beta.4 MSI = release v1.0.0-beta.4.
- Upgrade log (smoke 42291906771, upgrade-from-beta4) compared with the fresh install (hst-first): 200 components are skipped only on the upgrade. Disallowing lines: 187, which also cover the VC runtime merge modules; those are expected and harmless (the system already has a newer CRT).
- The File tables of all four betas give 176 files at 26.8.1.1.
- Checks on H:
  - `check-msi-upgrade.py --msi`: 0 failures, so it missed this.
  - New `check-msi-file-versions.py --msi H --old beta.4`: "176 files have a lower version" and "238 executables listed at or below 26.8.1.1".

## Every file lost on the beta.4 to beta.5 upgrade (H)
182 files in the components that are skipped only on the upgrade.

**168 HST executables, each 26.8.1.1 to 1.0.0.500:**
abplo.dll adolo.dll affine_uno_uno.dll analysislo.dll animcorelo.dll biblo.dll binaryurplo.dll bootstraplo.dll cached1.dll calclo.dll clewlo.dll cli_uno.dll 
clucene.dll cppu3.dll cppuhelper3MSC.dll cuilo.dll datelo.dll dbahsqllo.dll dbalo.dll dbaselo.dll dbaxmllo.dll dbplo.dll dbpool2.dll dbulo.dll 
deploymentgui.dll dlgprovlo.dll epoxy.dll etonyek.dll filelo.dll firebird_sdbclo.dll flatlo.dll fps.dll gengal.exe gpgmepp.dll graphicfilterlo.dll hwplo.dll 
i18nlangtag.dll inprocserv.dll introspectionlo.dll invocadaptlo.dll invocationlo.dll iolo.dll jumplistlo.dll LanguageToollo.dll librdf.dll localedata_en.dll 
localedata_es.dll localedata_euro.dll localedata_others.dll log_uno_uno.dll loglo.dll lwpftlo.dll mergedlo.dll migrationoo2lo.dll migrationoo3lo.dll 
mozbootstraplo.dll mscx_uno.dll msformslo.dll mswordlo.dll mwaw.dll mysql_jdbclo.dll mysqlclo.dll namingservicelo.dll odbcconfig.exe odbclo.dll odfgen.dll 
OGLTranslo.dll oleautobridgelo.dll ooofilt.dll opencltest.exe orcus-parser.dll orcus.dll pcrlo.dll pdffilterlo.dll pdfimportlo.dll pdfiumlo.dll 
postgresql-sdbc-impllo.dll postgresql-sdbclo.dll PresentationMinimizerlo.dll pricinglo.dll propertyhdl.dll protocolhandlerlo.dll proxyfaclo.dll 
purpenvhelper3MSC.dll python.exe pythonloaderlo.dll pyuno.pyd quickstart.exe raptor2.dll rasqal.dll reflectionlo.dll reglo.dll regview.exe revenge.dll sal3.dll 
sal_textenclo.dll salhelper3MSC.dll scdlo.dll scfiltlo.dll sclo.dll scnlo.dll scriptframe.dll scuilo.dll sdbc2.dll sdbtlo.dll sddlo.dll sdlo.dll sduilo.dll 
senddoc.exe shlxthdl.dll singleprovlo.dll skialo.dll slideshowlo.dll smdlo.dll smlo.dll smplmaillo.dll soffice.bin soffice.com soffice_safe.exe solverlo.dll 
spsupp_helper.exe spsupp_x64.dll spsupp_x86.dll staroffice.dll stocserviceslo.dll storagefdlo.dll storelo.dll svgfilterlo.dll sw_writerfilterlo.dll swdlo.dll 
sweb.exe swlo.dll swuilo.dll t602filterlo.dll textconversiondlgslo.dll twain32shim.exe UAccCOM.dll ucpchelp1.dll ucpcmis1lo.dll ucpdav1.dll ucppkg1.dll uno.exe 
unoidllo.dll unoinfo.exe unopkg.bin unopkg.com unopkg.exe unopkgapp.dll unsafe_uno_uno.dll uuresolverlo.dll vbaobjlo.dll vbaswobjlo.dll vclplug_winlo.dll 
winaccessibility.dll wininetbe1lo.dll WinUserInfoBelo.dll wpd.dll wpftcalclo.dll wpftdrawlo.dll wpftimpresslo.dll wpftwriterlo.dll wpg.dll wps.dll writerlo.dll 
writerperfectlo.dll xmlreaderlo.dll xmlsecurity.dll xpdfimport.exe 

**14 .NET GAC assembly files**, at the same version as beta.4: cli_basetypes/cli_ure/cli_oootypes/cli_uretypes/cli_cppuhelper .dll and .config, plus policy.1.0.*.dll. They live in the GAC, not in the program folder. The log shows MSI re-checking assembly components after RemoveExistingProducts. HST itself does not use them; they are for external .NET UNO clients.

## Fix (commit 423412b, appended patch `hst-msi-file-version-floor.patch`)
- New product variable `FILEVERSIONFLOOR 26.8.1.2` in the HSTOffice product. In `solenv/.../windows/file.pm` get_fileversion, any executable (.bin .com .dll .exe .pyd) below the floor is written into the File table with the floor version.
- The file itself keeps its own version resource, so Properties still shows 1.0.0.500. Fonts and merge modules (VC runtime) are not touched.
- Costing then sees 26.8.1.2 > 26.8.1.1 on disk, so the component is Local. RemoveExistingProducts removes beta.4, and InstallFiles copies into a now-empty folder.
- Later releases (1.0.0.600, ...) are floored too, which is harmless: the old product is always removed first.
- Side effect: an explicit Repair copies these files again, because the disk version is lower than the table version.
- Rejected:
  - REINSTALLMODE: package-wide; it could downgrade the system VC runtime.
  - Moving RemoveExistingProducts before costing: unsupported by Windows Installer.
  - Changing the real file versions: owner decision.

## Other changes in the same commit
- **`scripts/check-msi-file-versions.py`** (in the Quality suite and in the windows-smoke rule step):
  - Patch mode: the series must set FILEVERSIONFLOOR above 26.8.1.1.
  - `--msi`: no executable outside merge modules may be listed at or below 26.8.1.1.
  - `--old`: no same-named file's version may go down.
  - Unit tests: tests/unit/test_msi_file_versions.py.
- **`smoke-install-paths.ps1` `Assert-AllFiles`:**
  - Reads File and Component from the MSI and resolves each registered component's folder through Installer.ComponentPath.
  - Tests every file and writes the full missing list (`<name>-missing-files.txt`, also printed) before it fails.
  - Runs after every HST install: alone, with LibreOffice, after LibreOffice's uninstall, and after the upgrade.
- **windows-smoke "Update-lock templates":** `probe()` calls python with `MSYS2_ARG_CONV_EXCL='*'`, so Git Bash no longer rewrites `/org.openoffice.Office.Common/...`. It is set on the probe command only; every probe passes the same `--ignored` path.
- **Docs:** BUILD_MATRIX (MSI section) and RELEASE_CHECKLIST (check-msi-file-versions with `--old` beta.4).

## Verification
- `apply-patches --check` on a fresh tree extracted from the 26.8.1.1 tarballs: 0 ("applies cleanly: hst-msi-file-version-floor.patch"). Applying the series, then `--check` again, reports "already applied".
- `check-access-keys --strict`: 0. `ci-quality.sh`: 99 commands, 0 failures. GitHub Quality: success.
- Perl harness running the patched get_fileversion on synthetic PE version blocks:
  - 1.0.0.500 becomes 26.8.1.2; 3.13.x becomes 26.8.1.2.
  - A version above the floor is unchanged.
  - A malformed floor stops the build with an error.
- Offline table simulation with H's real File table plus the floor, against beta.4's File table: 0 files go down and 0 executables stay at or below 26.8.1.1 (before the fix: 176 and 238).

## Confidence that upgrade-from-beta4 will pass
- **High (about 85%)** for the MSI behaviour. The installer's decision is the documented key-file version comparison, and with the floor nothing on disk outranks the table.
- **Remaining risk:**
  - `Assert-AllFiles` is new PowerShell COM code that has not run on Windows; if it fails, check the script before the MSI.
  - The GAC assemblies, not verified.
  - The rebuild must include 423412b.

## Unresolved
1. Should the floor exclude GAC assemblies (the 14 cli_* files)? A floored File.Version for GAC files should be harmless, but it has not been verified.
2. Repair re-copies the floored files: acceptable?

Status: DONE_WITH_CONCERNS
New commit: 423412b
Root cause: Beta 1-4's HST executables carry version 26.8.1.1, higher than beta.5's 1.0.0.500. Windows Installer therefore skips those components at costing (whatever their GUID), and RemoveExistingProducts then deletes beta.4's copies.
Confidence: high (about 85%) that the upgrade smoke passes after a rebuild with 423412b; the new file-listing smoke code has not yet run on Windows.
