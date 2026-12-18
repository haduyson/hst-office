# Ship the 5e49d28 MSI; beta 1-4 users uninstall first (windows-smoke evidence)

Date: 2026-11-07 06:31 (Asia/Saigon). Commits on main: 5b52d7a, 2fb90de, **697978c** (head).
Smoke run: **42311795292** (run_id=42264925378, install_paths=true): https://github.com/haduyson/hst-office/actions/runs/42311795292
No desktop build was dispatched, and nothing was published. None of the beta-blocking launch-condition work was committed or pushed (it existed only in scratch copies and was discarded).

## Changes
- **5b52d7a** reverts the version floor: `hst-msi-file-version-floor.patch` and its series line are removed, together with `check-msi-file-versions.py` and its test.
  - check-msi-file-versions.py is also gone from the windows-smoke rule step and the Quality suite.
  - Kept: the `MSYS2_ARG_CONV_EXCL` fix in the update-lock probe, and Assert-AllFiles.
  - New scenario `uninstall-beta4-then-install`. `upgrade-from-beta4` becomes informational.
  - Release notes changed (Vietnamese): Windows users of beta 1-4 must uninstall first, and must not install over the old beta.
  - BUILD_MATRIX and RELEASE_CHECKLIST updated.
- **2fb90de** fixes and extends the smoke script:
  - Assert-AllFiles now finds each component's folder from the MSI's Directory table. Besides the components Windows Installer registered, it also expects unconditional components of installed features. Before this fix it reported "0 missing" on the broken upgrade, because the skipped components are not registered.
  - The new scenario no longer falls into the side-by-side branch.
  - Recovery leg added to upgrade-from-beta4 (requested later).
- **697978c**: the MSI record column index is passed as a plain `[int]`. A pipeline `$_` caused DISP_E_TYPEMISMATCH, which is why run 42311334080 failed.

Gates: `apply-patches --check` = 0 on a fresh tree from the tarballs (apply followed by `--check` reports "already applied"). `check-access-keys --strict` = 0. Quality suite: 97 commands, 0 failures. GitHub Quality on 5b52d7a: success (42310077859).

## Scenario results (run 42311795292, all jobs green)
| Scenario | Result |
|---|---|
| commands | success |
| libreoffice-first | success |
| hst-first | success |
| uninstall-beta4-then-install | **success**. Beta.4 installs (1.0.0.1, under LibreOffice's code) and `msiexec /x` exits 0. **Leftovers: 0** (no files, no HST keys, no registered product, no Programs and Features entry). Then beta.5 installs: own UpgradeCode, one Programs and Features entry, own registry keys and ProgIDs, Assert-AllFiles finds **all 5299 files**, every taskbar AppUserModelID is `HASONTECH.HSTOffice.*` (check-app-user-model-ids.ps1), and `--version` plus a headless conversion work. |
| upgrade-from-beta4 (informational) | **expected failure, recorded**: "hst-office-after-upgrade: 168 of 5299 files missing" (the 168 sit in components Windows Installer did not register). The job does not fail on it. |
| upgrade-from-beta4: recovery leg (must pass) | **PASSED**. The broken beta.5 is removed with `msiexec /x {ProductCode}` (exit 0). **Leftovers: 0**, no beta.4 product still registered, no Programs and Features entry. Reinstalling the same MSI gives all 5299 files (0 unregistered), and `--version` plus conversion work. So affected users can recover exactly this way: uninstall HST Office in Settings > Apps, then run the beta.5 installer again. |

Earlier attempts: 42310237244 (the new scenario took the wrong branch; commands hit the known first-document crash flake) and 42311334080 (COM type mismatch). Both are fixed in the commits above.

## Every file missing after installing beta.5 over beta.4 (168, all under C:\Program Files\HSTOffice\)
These are the HST executables whose beta.4 version (26.8.1.1) is higher than beta.5's (1.0.0.500):
abplo.dll adolo.dll affine_uno_uno.dll analysislo.dll animcorelo.dll biblo.dll binaryurplo.dll bootstraplo.dll cached1.dll calclo.dll clewlo.dll cli_uno.dll clucene.dll 
cppu3.dll cppuhelper3MSC.dll cuilo.dll datelo.dll dbahsqllo.dll dbalo.dll dbaselo.dll dbaxmllo.dll dbplo.dll dbpool2.dll dbulo.dll deploymentgui.dll dlgprovlo.dll 
epoxy.dll etonyek.dll filelo.dll firebird_sdbclo.dll flatlo.dll fps.dll gengal.exe gpgmepp.dll graphicfilterlo.dll hwplo.dll i18nlangtag.dll inprocserv.dll 
introspectionlo.dll invocadaptlo.dll invocationlo.dll iolo.dll jumplistlo.dll LanguageToollo.dll librdf.dll localedata_en.dll localedata_es.dll localedata_euro.dll 
localedata_others.dll loglo.dll log_uno_uno.dll lwpftlo.dll mergedlo.dll migrationoo2lo.dll migrationoo3lo.dll mozbootstraplo.dll mscx_uno.dll msformslo.dll mswordlo.dll 
mwaw.dll mysqlclo.dll mysql_jdbclo.dll namingservicelo.dll odbcconfig.exe odbclo.dll odfgen.dll OGLTranslo.dll oleautobridgelo.dll ooofilt.dll opencltest.exe 
orcus-parser.dll orcus.dll pcrlo.dll pdffilterlo.dll pdfimportlo.dll pdfiumlo.dll postgresql-sdbc-impllo.dll postgresql-sdbclo.dll PresentationMinimizerlo.dll 
pricinglo.dll propertyhdl.dll protocolhandlerlo.dll proxyfaclo.dll purpenvhelper3MSC.dll python.exe pythonloaderlo.dll pyuno.pyd quickstart.exe raptor2.dll rasqal.dll 
reflectionlo.dll reglo.dll regview.exe revenge.dll sal3.dll salhelper3MSC.dll sal_textenclo.dll scdlo.dll scfiltlo.dll sclo.dll scnlo.dll scriptframe.dll scuilo.dll 
sdbc2.dll sdbtlo.dll sddlo.dll sdlo.dll sduilo.dll senddoc.exe shlxthdl.dll singleprovlo.dll skialo.dll slideshowlo.dll smdlo.dll smlo.dll smplmaillo.dll soffice.bin 
soffice.com soffice_safe.exe solverlo.dll spsupp_helper.exe spsupp_x64.dll spsupp_x86.dll staroffice.dll stocserviceslo.dll storagefdlo.dll storelo.dll svgfilterlo.dll 
swdlo.dll sweb.exe swlo.dll swuilo.dll sw_writerfilterlo.dll t602filterlo.dll textconversiondlgslo.dll twain32shim.exe UAccCOM.dll ucpchelp1.dll ucpcmis1lo.dll 
ucpdav1.dll ucppkg1.dll uno.exe unoidllo.dll unoinfo.exe unopkg.bin unopkg.com unopkg.exe unopkgapp.dll unsafe_uno_uno.dll uuresolverlo.dll vbaobjlo.dll vbaswobjlo.dll 
vclplug_winlo.dll winaccessibility.dll wininetbe1lo.dll WinUserInfoBelo.dll wpd.dll wpftcalclo.dll wpftdrawlo.dll wpftimpresslo.dll wpftwriterlo.dll wpg.dll wps.dll 
writerlo.dll writerperfectlo.dll xmlreaderlo.dll xmlsecurity.dll xpdfimport.exe 

Full paths: artifact windows-install-paths-upgrade-from-beta4-42311795292, file hst-office-after-upgrade-missing-files.txt.

## Not changed, for the coordinator
The website FAQ entry `#windows-libreoffice` (website/office.hasontech.vn/index.html) still says the old beta "được thay tự động" (is replaced automatically) and that you only need to download and install, without uninstalling. That is now wrong. Proposed text: "Hãy gỡ bản cũ trong Cài đặt > Ứng dụng, rồi cài bản 1.0.0-beta.5. Nếu đã lỡ cài đè và HST Office không mở được: gỡ HST Office trong Cài đặt > Ứng dụng rồi chạy lại bộ cài." I did not change the website.

Status: DONE
Commit: 697978c
Smoke run: 42311795292
