# Phase 02 (T1): Windows over-install of beta.1–5, HST automation names, the last shared registrations, installer checkbox

**Stream:** S2 (Windows). **Depends on:** nothing for the spike. The automation names wait for Q1 (Slides) only for the
Slides object. **Agent wall-clock:** 8–12 h, including the spike. **Builds:** 0 local, because the code is Windows-only and
the Linux tree cannot build it. That means 1 spike smoke run and CI cycle C1, with C2 kept in reserve. This stream sets the
Windows pace: each code try costs about 3–4.5 h.

## Context
- Evidence: `plans/reports/fullstack-developer-261107-0605-ship-5e49d28-uninstall-first.md` and `docs/BUILD_MATRIX.md`
  § "Mã MSI trên Windows".
- What happens today when 1.0.0 installs over beta.4:
  - beta.1–4 sit under LibreOffice's UpgradeCode, with ProductVersion 1.0.0.1, and their executables are stamped 26.8.1.1;
  - costing skips every component whose key file on disk is newer (26.8.1.1 > 1.0.0.x);
  - `RemoveExistingProducts` then deletes beta.4's copies, so 168 files are missing.
- Uninstall followed by install works: 5299/5299 files.
- The owner rejected a file-version floor. The rule: 1.0.0 installs cleanly over beta.1–5, "for example by detecting the old
  betas and removing them first with a clear Vietnamese prompt". Every 1.0.0 file version is at least 1.0.0.500. With
  build number 10000, the MSI is `1.0.0.10000`.
- Upgrade table:
  - the upstream rows are at `solenv/bin/modules/installer/windows/upgrade.pm:44-49`: OLDPRODUCTS with VersionMax = the
    product version, attribute 513 (maximum inclusive), and NEWPRODUCTS with attribute 2;
  - the HST legacy row is at `:50-64`, range [1.0.0.0, 1.0.1.0), attribute 257 (`hst-msi-upgradecode.patch`);
  - Windows Installer compares only 3 fields, so beta.5 (1.0.0.500) and 1.0.0 (1.0.0.10000) are the same "1.0.0". The
    OLDPRODUCTS maximum is inclusive, so beta.5 is still found and removed. `upgrade-from-beta5` proves it.
- Automation names that are still shared:
  - `scp2/source/ooo/registryitem_ooo.scp:28-90,390-430` (`com.sun.star.ServiceManager`, `AppID\soffice.exe`, CLSID
    `{82154420-…}`);
  - `scp2/source/writer/registryitem_writer.scp:979-991` (`Writer.Application`, `{82154421-…}`);
  - `scp2/source/calc/registryitem_calc.scp:812` (`Calc.Application`, `{82154425-…}`).
  - The class objects are registered in code: `extensions/source/ole/servprov.cxx:51,56,60` and `:462-486`. The Writer
    IID is also returned at `sw/source/ui/vba/vbaapplication.cxx:448`.
- SharePoint: `shell/source/win32/spsupp/spsuppServ.cxx:127,148` registers `LOSPSupport.OpenDocuments`.
- Owner rule (07/11 01:00): separate completely and keep no old shared names. The palette name is in phase 04.

## Files owned by S2
- New appended patches (handed to S0 for `series`):
  - `hst-msi-replace-old-betas.patch`: the solenv installer modules and the msi templates for the legacy-beta handling,
    including the Vietnamese prompt text.
  - `hst-windows-own-automation-names.patch`: the three `registryitem_*.scp` files, `servprov.cxx` (new HST CLSIDs and
    ProgIDs `HSTOffice.ServiceManager`, `HSTOffice.Writer.Application`, `HSTOffice.Sheets.Application`, plus
    `HSTOffice.Slides.Application` if Q1 = b) and `vbaapplication.cxx`.
  - `hst-windows-own-sharepoint-support.patch`: `shell/source/win32/spsupp/*` and its scp2 items, giving `HSTOffice.SPSupport`
    a new CLSID and TypeLib.
  - `hst-msi-default-apps-checkbox.patch`: the "Dùng HST Office để mở tài liệu văn phòng" checkbox on the Typical path, in the
    msi dialog templates and the `.ulf` strings.
- `scripts/check-msi-coexist.py` (the names leave the "kept" list), `tests/unit/test_check_msi_coexist.py`,
  `scripts/check-msi-upgrade.py`, `.github/workflows/windows-smoke.yml`, `scripts/windows/smoke-install-paths.ps1`,
  `scripts/windows/smoke-coexist-registry.ps1`, `tests/runtime/check-windows-smoke.py`.
- The Windows paragraphs of `docs/BUILD_MATRIX.md` are written by S2 and committed by S0.

## Steps
1. **D1 morning spike, without a 3 h build.** Copy the published beta.5 MSI and edit its tables with msitools (`msibuild`),
   following the candidate design in step 2. Add a smoke input so that windows-smoke takes an MSI artifact or URL. Run
   `upgrade-from-beta4` and `uninstall-beta4-then-install` on that copy.
   - This is a valid proxy for the table logic: Upgrade, Property, CustomAction, the sequences and the dialog. It is not a
     proxy for code changes.
   - Decision by D1 12:00: which design goes into the C1 build.
2. **Over-install design.** The decision is A' (see "Escalation advice"), confirmed by the spike. The candidates were:
   - **(A)** A separate OnlyDetect Upgrade row on the legacy code, `[1.0.0.0, 1.0.1.0)`, sets `HSTOLDBETA`. When it is set,
     the install forces file reinstall, so costing does not skip the newer-stamped files.
     - **Verified on the published beta.5 MSI** (`msiinfo export`, 2026-11-07): its `ModuleSignature` table holds
       `Microsoft_VC143_CRT_X64` and `_X86` version 14.44, installed to `System64Folder`/`SystemFolder`. Configure adds them
       automatically when the merge modules are found (`configure.ac:9162-9172`, `scp2/source/ooo/vc_redist.scp:21-32`).
     - So a **global** force-reinstall (`REINSTALLMODE` with `a`) could overwrite a newer system C++ runtime. It is not
       acceptable as it stands. Any forced reinstall must be limited to HST's own components.
     - `RemoveExistingProducts` is already at 675, between `InstallValidate` (650) and `InstallInitialize` (700), its earliest
       legal place. `CostFinalize` (500) has decided before it, so moving REP alone cannot fix this.
   - **(B)** Detect the legacy product in the UI sequence and show the Vietnamese prompt: "Máy đang có bản HST Office thử
     nghiệm cũ. Bộ cài sẽ gỡ bản cũ rồi cài bản mới. Tài liệu của bạn không bị ảnh hưởng." (Tiếp tục / Thoát). Then
     remove the legacy product before the main transaction. Silent installs (`/qn`) skip the prompt and continue.
   - The prompt from the owner's rule is shown in both designs whenever a legacy beta is found and the UI is interactive.
   - Detailed advice from the escalation is appended under "Escalation advice" below.
3. Make `upgrade-from-beta4` **required** in windows-smoke, and add `upgrade-from-beta5` (install beta.5, then the new MSI:
   one Programs and Features entry, all files, ProgIDs kept).
4. **Automation names.** New CLSIDs (generated once and recorded in the patch header), the HST ProgIDs and AppID, all in one
   patch so that code and registry stay consistent. Remove the old names, with no fallback (owner).
   - windows-smoke `commands` gets a COM leg: `New-Object -ComObject HSTOffice.ServiceManager`, then create the Desktop,
     load and close a `.docx`. The same goes for `HSTOffice.Writer.Application` and `HSTOffice.Sheets.Application`.
   - With no LibreOffice installed, `Writer.Application` must not resolve.
5. **SharePoint.** Use its own ProgID, CLSID and TypeLib. `check-msi-coexist.py` then reports none of LibreOffice's.
6. **Installer checkbox:** on the Typical path, on by default.
   - The beta.5 MSI already has upstream's file-type properties `SELECT_WORD`, `SELECT_EXCEL`, `SELECT_POWERPOINT` and
     `FILETYPEDIALOGUSED` (in `SecureCustomProperties`; they are set on the Custom path's file-type dialog). The checkbox sets
     these three properties instead of adding new ones.
   - The Upgrade table of the beta.5 MSI was checked as well: the OLDPRODUCTS row has VersionMax `1.0.0.500` with attribute
     513, and the NEWPRODUCTS row has VersionMin `1.0.0.500` with attribute 2. With 1.0.0's own values (`1.0.0.10000`), beta.5
     is removed and not treated as newer.
   - When it is ticked, register HST in Capabilities (already there) and set the per-machine "ask on first start" hint
     that S4's prompt reads.
   - Windows does not allow an installer to take the user's defaults silently, so the prompt then opens Settings at HST.
     The checkbox text and the release notes must not promise more than that.

## Verification
- Spike smoke (D1), then C1 windows-smoke: `upgrade-from-beta4` finds 0 missing files and `upgrade-from-beta5` passes. The
  scenarios `hst-first`, `libreoffice-first`, `commands` (with the COM leg) and `uninstall-beta4-then-install` pass.
- `check-msi-upgrade.py --msi` and `check-msi-coexist.py --msi` find none of LibreOffice's automation, SharePoint or AppID
  names. Unit tests are updated.
- **Owner's PC (R1 and R2):** beta.4 → 1.0.0 and beta.5 → 1.0.0 with the Vietnamese prompt; the COM sample; the checkbox;
  one Programs and Features entry.

## Risks
| Risk | L × I | Mitigation |
|---|---|---|
| Over-install still drops files or leaves two entries | M × H | Table-level spike before the build; required smoke scenarios. **Fallback, owner's call:** keep "gỡ bản cũ trước" and leave Windows out of the feed, as for beta.5 |
| Forced reinstall touches shared system files | M × H | Check the merge module first; scope the force to HST components, or use design (B) |
| External scripts that use the old automation names break | certain × L | Owner's decision; release notes give the new names |
| New CLSIDs are missed in one place (scp2 vs code), so COM creation fails | M × M | One patch; COM leg in smoke; grep test for the old GUIDs |
| Each Windows try costs 3–4.5 h | H × M | Spike, then one C1 build that carries all S2 changes; C2 in reserve |

## Rollback
Append a reverse patch per item. If the over-install patch is reverted, the beta.5 policy returns: uninstall first, and
Windows stays out of the feed.

## Escalation advice (kongming, 2026-11-07; key facts re-verified)
**Recommended design: A', tables only, in one appended patch.**
- **What it does:** when a legacy beta is detected, set `REINSTALLMODE=amus` **and** `VC_REDIST=0`.
- **Why it is safe for the system runtime (verified):** the runtime merge modules are gated by
  `ComponentCondition = "VC_REDIST=1"` and are Permanent (`Attributes_Add = "0x10"`, `scp2/source/ooo/vc_redist.scp:50-72`).
  `VC_REDIST` is 1 in `msi_templates/Property.idt:64` and in the beta.5 MSI. With `VC_REDIST=0`, the CRT is not costed, so
  `a` cannot touch System32. Because the component is Permanent, removing beta.4 leaves its CRT in place.
- **Why it works without a UI:** everything runs in the execute sequence, so `/qn` and the updater's `/passive`
  (`update_helper_cmd.py:67`, which already accepts 3010) work too.

**Implementation steps:**
1. In `upgrade.pm`, add a second legacy row: same code and range, attribute 258 (OnlyDetect + MinInclusive), ActionProperty
   `HSTLEGACYPRODUCTS`. Add it to `SecureCustomProperties`. Keep the existing OLDPRODUCTS legacy row, which drives REP and
   `MigrateInstallPath`.
2. Add two type-51 custom actions (`REINSTALLMODE`=`amus`, `VC_REDIST`=`0`). Sequence them right after `FindRelatedProducts` in
   both the InstallExecute and the InstallUI sequence, under the condition `HSTLEGACYPRODUCTS`, and before costing.
3. The Vietnamese dialog (owner rule) is UI-only, on the same condition. The install never depends on it.

**Rejected designs:**
- **B** cannot work: the `_MSIExecute` mutex is held for the whole execute sequence, and `/qn`, `/qb` and `/passive` skip
  the UI sequence.
- **C** is unsupported.

**Fallback, if the owner refuses forced reinstall:** legacy upgraders install into a new folder, which splits users across
two folders.

**The spike:**
- Edit the tables of the published beta.5 MSI on the Windows runner through the `WindowsInstaller.Installer` COM object,
  after the SHA-256 check.
- Run `upgrade-from-beta4` (Assert-AllFiles), `hst-first` (a fresh install is unaffected) and `commands`.
- Assert in the log that no VC143 component is installed and that no "Disallowing" lines remain for HST files.

**Side effects to expect:**
- 3010 (reboot needed) appears more often, because in-use `shlxthdl.dll` gets overwritten. Document this for `/qn`.
- The windows-smoke "Check the MSI upgrade rules" step must learn the new row.
