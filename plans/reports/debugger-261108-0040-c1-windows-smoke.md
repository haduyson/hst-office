# C1 windows-smoke failures (run 42394190859, MSI of Desktop Windows run 42381460249, main 141a9f7)

Date: 2026-11-08 (Asia/Saigon). Worktree /home/wt-c1-smoke, branch **fix/c1-windows-smoke** (from origin/s0/integration
c42a056, pushed). The failing scripts are identical on main and integration (`git diff origin/main origin/s0/integration`
touches no scripts/windows file, check-windows-smoke.py or windows-smoke.yml).

## Outcome
| Failure | Cause | Kind | Fix |
|---|---|---|---|
| 1a. `HSTOffice.SPSupport.OpenDocuments is HST Office's class … ()` (5 install-path jobs) | test reads `<ProgID>\CLSID`; spsupp writes the class id only under the versioned ProgID (`.5\CLSID`) and `CurVer` | **test bug** (the `lo_spsupport` check was vacuous too) | script follows `CurVer` (fixed, verified) |
| 1b. (surfaced after 1a) libreoffice-first: uninstall leaves `CLSID\{28290BF3…}\InprocServer32` | `regsvr32 /u spsupp_x64.dll` exits 5: x86 unregistration removes the shared TypeLib first, x64 `DllUnregisterServer` returns before removing its class | **product bug**, inherited from upstream (LibreOffice 26.8.2 also exits 5) | new patch, **needs a full build** |
| 2. commands: `open scalc`, `document tabs`, `help root exists` | soffice.bin crashes (AV, read of 0) in `SvxStyleToolBoxControl::FillStyleBox`, called from ToolBarManager's async controller update, while Sheets opens after Writer closed; the other 2 checks fail only because the office is dead | **product crash**, triggered by this cycle's HST icon themes (S7) | new patch, **needs a full build** |

The SharePoint patch itself is effective in the build: `CLSID\{28290BF3…}\InprocServer32` = `…\HSTOffice\program\spsupp_x64.dll` in every job,
and the MSI log shows `reg_dlls` running `regsvr32 /s spsupp_x86.dll|spsupp_x64.dll`, both exit 0. Component, feature, Registry
table and 32/64-bit view are all fine. S2's probe runs could not catch this: the beta.5 MSI they installed had the old names.

## 1a. SharePoint ProgID reads empty (test)
- Evidence: `shell/source/win32/spsupp/registrar.cxx` `RegisterProgID` writes `Prog.Comp.N\CLSID`, and for the default
  version only `Prog.Comp` (default value) and `Prog.Comp\CurVer`. There is never a `Prog.Comp\CLSID`. In
  libreoffice-first, `lo_spsupport` (`LOSPSupport.OpenDocuments\CLSID`) read null even with LibreOffice 26.8.2 installed:
  that "absent" check could never fail.
- Fix (`scripts/windows/smoke-coexist-registry.ps1`, commit 4295110): `Get-ProgIdClsid` resolves the class id as
  CLSIDFromProgID does: `<ProgID>\CLSID`, else the CLSID of the version that `CurVer` names. It is used for every `hst_*`
  automation name and for `lo_spsupport`.
- Verified: run **42397834172** passes `HSTOffice.SPSupport.OpenDocuments is HST Office's class {28290BF3…} ({28290BF3…})`
  in hst-first, upgrade-from-beta4, upgrade-from-beta5, uninstall-beta4-then-install (all 4 jobs green) and libreoffice-first.

## 1b. 64-bit SharePoint class left after uninstall (product)
- Evidence (run 42397834172, libreoffice-first): `FAIL: uninstalling HST Office removes its own class ids and ProgIDs
  (hst_spsupport_server '' -> 'C:\Program Files\HSTOffice\program\spsupp_x64.dll')`. hst-office-uninstall.log:
  `regsvr32 /s /u spsupp_x86.dll` returned 0, `regsvr32 /s /u spsupp_x64.dll` **returned 5** (DllUnregisterServer
  failed). hst-first's libreoffice-uninstall.log shows the same exit 5 for LibreOffice's own DLL: upstream behaviour,
  newly visible because S2 added `hst_spsupport_server` to the "removed on uninstall" comparison.
- Mechanism: `DllUnregisterServer` returns early when `UnRegisterTypeLib` fails, before it calls `UnRegisterObject`.
  Both DLLs register one TypeLib under HKCR\TypeLib, which WOW64 shares, and the x86 DLL unregisters first. (The exact
  failing call is inferred: it is the only failure path before `UnRegisterObject` that the x86 call does not hit.)
  The ProgIDs are shared, so the x86 call removed them; only the x64 view's CLSID stays.
- Fix: new patch `patches/libreoffice/hst-windows-sharepoint-unregister-both-views.patch` (appended to the series,
  after hst-windows-own-sharepoint-support.patch; commit 313aa9c). `DllUnregisterServer` always runs `UnRegisterObject`.
  It applies at fuzz 0 on the pristine 26.8.1.1 file plus the SharePoint patch.
  **Needs a full build.** Until then, libreoffice-first keeps failing on this line, and it should.

## 2. Office crash while opening Sheets (product)
Timeline (42394190859): 17:03:16, Check for Updates closed; the Writer document is closed. 17:03:21, `loadComponentFromURL(scalc)` gets
`DisposedException: Binary URP bridge disposed during call`. `tab_checks` and help then fail with
`UnknownPropertyException: cannot get value ServiceManager` (dead bridge). The diagnostics step found no soffice.bin left.

Evidence chain (the new crash-dump step, runs 42397834172 and later):
- Application log 1000: soffice.bin 1.0.0.500 faults. The KiUserExceptionDispatch context (run **42405502668**) shows
  `c0000005`, a read of address 0 at mergedlo RVA 0x1b4cb5e: `mov rcx,[rsi+80h]; mov rax,[rcx]`, a call through a null
  `std::unique_ptr<weld::ComboBox>`.
- The function is identified from its disassembly, without PDBs:
  - `[rcx+1E0h]` is m_pStyleSheetPool, `[m_pImpl+40h]` is m_pBox, and `word [rcx+238h] != 0xFFFF` is m_nActFamily.
  - It is followed by GetActFamily's switch around 0x15A5 = SID_STYLE_FAMILY_START (5000+541), which maps to SfxStyleFamily
    Char/Para/Frame/Page/Pseudo = 1/2/4/8/16.
  - That is `SvxStyleToolBoxControl::FillStyleBox()` calling `pBox->get_active_text()` while the box's widget is
    already released (`SvxStyleBox_Impl::dispose` resets m_xWidget).
- The caller chain is the same RVAs in all 9 dumps:
  Scheduler, then `ToolBarManager::AsyncUpdateControllersHdl`, then `UpdateControllers` (the frame references the string
  "com.sun.star.util.XUpdatable", read from mergedlo.dll extracted from the MSI). Then `SvxStyleToolBoxControl::update`,
  `SfxStatusListener::ReBind`, `SfxDispatchController_Impl` (unoctitm), `SfxStatusListener::statusChanged`, and
  `SfxStyleControllerItem_Impl::StateChangedAtStatusListener`, which goes through SetFamilyState and Update into FillStyleBox.
  The stack goes up to `Application::Execute`: the 50 ms timer fires from the main loop, not from a nested yield.

Hypotheses tested (each run installs MSI 42381460249 and runs the smoke in the standard step position):
| Hypothesis | Run(s) | Result |
|---|---|---|
| Harness: Esc/endExecute sent to the 0x0 window | 42406269704 | crash before any new window was handled → eliminated |
| S4 start-up modal blocks load | screenshots 21-_0x0.png | no dialog on screen at crash; process gone → eliminated |
| Ribbon engine features (CollapseLadder, OwnerDraw, StyleHoverPreview, SlidesEffectGalleries all off) | 42406590117 | still crashes → eliminated |
| Writer page colour controller (new ColorToolBoxControl) | only a 1-run negative (42402194163, where every variant passed) | not the frame; the crash is in the style box |
| Ribbon UI at all (classic toolbars) | 42406596300 | Sheets opens, then the same timer crashes later in `ReBind` on an **already disposed** SvxStyleToolBoxControl → same bug class |
| Document tabs (DocumentTabs=false) | 42407121704 | still crashes → eliminated |
| **HST icon theme** (SymbolStyle=colibre) | 42407126760, 42407625090 | **34/34 pass twice, no dump** |
| hst_classic icon theme | 42407630167 | crashes |

Rate: 11 of 12 runs with an HST icon theme crashed in this step position (the exception is 42402194163, where 4 earlier
office runs in the same job preceded the smoke). Beta.5, whose icon setup predates S7, passed the same sequence in run
42311795292. Conclusion: this is a product regression in C1. The crash is a lifecycle race in the style box controller:
a ToolBarManager update reaches a controller whose item window or the controller itself is already disposed. This
cycle's HST icon themes (hst-icon-theme-hidpi-and-cache, -modern-default, -classic-colibre) are the trigger. The exact
icon-theme code path that puts the toolbar into that state is **not proven** (no symbols).

Fix: new patch `patches/libreoffice/hst-style-box-disposed-window.patch` (appended to the series; commits 7f57922, 0060733,
500f547):
- `update()` returns when the controller is disposed (m_pImpl gone) and skips released listeners;
- `FillStyleBox()` and `SelectStyle()` use `Impl::LiveBox()`, which is nullptr when the VCL box `isDisposed()`.
It applies at fuzz 0 after hst-ribbon-page-color.patch on the pristine 26.8.1.1 tbcontrl.cxx. It is not compiled here
(Windows/LO build only). **Needs a full build**; verify with windows-smoke `commands` (several runs, since the crash is a race).

## Monitoring added (commit 4295110)
- The windows-smoke `commands` job turns on WER LocalDumps for soffice.bin. Collect diagnostics then runs
  `scripts/windows/print-office-crashes.ps1`: Application-log events 1000/1001/1026, the dumps, and a cdb stack. The
  dumps are uploaded in the evidence artifact.
- Before this, a crashed office looked like a harness failure (DisposedException) with no evidence.

## Verification runs
- Run 42397834172 (fix branch): the SharePoint ProgID check passes in all 5 install-path scenarios. 4 scenarios are
  green. libreoffice-first fails only on 1b (needs the build). commands has the crash.
- Crash and bisect runs: 42403187153, 42404376772, 42405502668, 42406027497, 42406269704, 42406590117, 42406596300,
  42407121704, 42407126760, 42407625090, 42407630167.
- Invalid probes:
  - 42398544220 / 42399189328: the probe used port 2107, which a system process (PID 3612) listens on, so every start hung.
  - 42402194163: an outlier where every variant passed.
- Probe branches were deleted.
- Local checks: the related unit tests pass (test_windows_coexist_registry, test_check_msi_coexist, test_windows_progids,
  test_msi_upgrade). The workflow YAML parses.

## For S0 (Sunday 21:00 cycle)
Merge fix/c1-windows-smoke. Two new patches at the end of the series:
- hst-windows-sharepoint-unregister-both-views.patch;
- hst-style-box-disposed-window.patch.
After the build, dispatch windows-smoke with install_paths=true, and rerun `commands` 2-3 times.

## Unresolved questions
- Which icon-theme code path lets ToolBarManager keep a live timer over a disposed style box or controller? A debug or
  PDB build would show it, and an upstream report may be worth filing.
- `SvxFontNameToolBoxControl` keeps the same raw m_pBox pattern and is not guarded. No crash was seen there.
- The C1 build calls itself 1.0.0-beta.5 / 1.0.0.500 (MSI name, "You are using the latest version (1.0.0-beta.5)"). Is
  that the intended version stamp for the 1.0.0 cycle?

Status: DONE_WITH_CONCERNS
Summary: The SPSupport failure was a test bug, now fixed and verified. It uncovered an upstream-style uninstall leak (x64
SharePoint CLSID), fixed by a new patch. The commands failure is a real C1 office crash (SvxStyleToolBoxControl::FillStyleBox
on a disposed style box from ToolBarManager's async update), triggered by the new HST icon themes. Both product fixes are
new patches that need the full build.
