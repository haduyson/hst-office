# S2 Windows: over-install of beta 1-5, HST automation names, SharePoint, default-apps checkbox

Date: 2026-11-07 (Asia/Saigon). Branch **s2/windows** (worktree /home/wt-s2-win), pushed. Nothing published, no desktop
build dispatched, no local build (all of this is Windows-only code; nothing was applied to the shared tree).

## Outcome
- **Spike passed (design A' confirmed):** smoke run **42339219450** installed an edited beta.5 MSI over beta.4.
  `upgrade-from-beta4`: **5299 of 5299 files**, 0 of the 29 C++ runtime components installed, **0 "Disallowing" lines**,
  HSTLEGACYPRODUCTS detected and REINSTALLMODE=amus applied, msiexec exit 0, beta.4 removed, one Programs and Features
  entry, same folder, it starts and converts, and uninstalling it afterwards leaves 0 program files. `hst-first` and
  `commands` pass; the fresh install detects no old beta and forces no reinstall.
- The design is implemented as four new appended patches, with the checks and smoke scenarios for C1.

## Spike
- New windows-smoke inputs: `msi_edit` (`none` | `legacy-reinstall`) writes a copy of the downloaded, checksum-verified
  MSI with table edits (`scripts/windows/smoke-edit-msi.ps1`, WindowsInstaller COM), and `scenarios` (JSON list) runs a
  subset of the matrix.
- Edits: Upgrade row (LibreOffice's code, 1.0.0.0-1.0.1.0, attributes 258, HSTLEGACYPRODUCTS); HSTLEGACYPRODUCTS added to
  SecureCustomProperties; type-51 actions `REINSTALLMODE=amus` and `VC_REDIST=0` at 101/102 (execute) and 151/152 (UI),
  condition HSTLEGACYPRODUCTS, right after FindRelatedProducts.
- First dispatch 42338763293 failed at the download: v1.0.0-beta.5 is still a **draft** release, which the workflow token
  cannot see. Re-run with the beta.5 build artifact (run 42264925378, expires 2026-11-20).
- Log facts: the fresh install (hst-first) still shows 19 "Disallowing" lines, all for the runtime merge-module components
  (the runner's CRT is newer). That is upstream behaviour and harmless; the forced-reinstall path has none because
  VC_REDIST=0 keeps those components out of costing.

## Patches (new files only; series lines below)
1. `hst-msi-replace-old-betas.patch`: `upgrade.pm` writes the detect-only twin of the legacy row (258,
   HSTLEGACYPRODUCTS). The msi templates add HSTLEGACYPRODUCTS to SecureCustomProperties, plus `HstLegacyReinstallMode` /
   `HstLegacyNoVcRedist` (CustomAc, InstallE 101/102, InstallU 151/152). `HstLegacyBeta` is the Vietnamese notice dialog
   (UI only, `HSTLEGACYPRODUCTS And Not Installed`, UI 640, before InstallWelcome): "Máy đang có bản HST Office thử nghiệm
   cũ. Bộ cài sẽ gỡ bản cũ rồi cài bản mới. Tài liệu của bạn không bị ảnh hưởng." with Tiếp tục / Thoát. Its strings are
   in Control.ulf and the vi msi_languages.po. The install never depends on the dialog: /qn, /passive and the updater run
   the execute sequence only.
2. `hst-windows-own-automation-names.patch`: new CLSIDs, generated once and recorded in the patch header:
   - HSTOffice.ServiceManager (+.1) and its AppID: {BAB2DE94-F543-4763-B27C-C88CA8B1E606};
   - HSTOffice.Writer.Application: {46108D44-89EA-4AC1-8190-DF4362FBAFCC};
   - HSTOffice.Sheets.Application: {EE151D41-E628-4D5C-BD96-9BD4B596C916}.

   It changes the three `registryitem_*.scp` files, `servprov.cxx`, and the coclass IID in `sw/source/ui/vba/vbaapplication.cxx`.
   The old names are removed with no fallback. `AppID\soffice.exe` is dropped: it maps an exe name, it carried no AppID
   value, and every suite with a soffice.exe shares it. The Sheets LocalServer32 key moves into the Calc module (upstream had
   it in Writer's).
3. `hst-windows-own-sharepoint-support.patch`: class {28290BF3-5BD8-46EB-8DE2-F579F43C84F5} (also the coclass id),
   TypeLib {4911128C-9CD7-417C-A187-792464493057}, ProgID HSTOffice.SPSupport.OpenDocuments(.1-.5), and a HST type-library
   helpstring. The IOWSNewDocument* interface IIDs stay (they are Microsoft's). The hard-coded start error "Could not start
   LibreOffice" becomes "Không khởi động được HST Office. Mã lỗi 0x…".
4. `hst-msi-default-apps-checkbox.patch`: a checkbox on the SetupType page, shown for Typical only, with the text "Dùng HST
   Office để mở tài liệu văn phòng".
   - It sets the property HSTDEFAULTAPPS. The box **starts unticked for now** (coordinator; the owner decision is pending).
     The default is one line, `HSTDEFAULTAPPSUI` in Property.idt: 0 = unticked, 1 = ticked. HSTDEFAULTAPPS itself must stay
     unset by default, because an MSI checkbox shows ticked whenever its property has any value, "0" included. When the
     switch is 1, the UI-sequence action HstDefaultAppsOn sets HSTDEFAULTAPPS=1. Silent installs and the updater change
     nothing unless HSTDEFAULTAPPS=1 is passed (commit 42125d8).
   - When it is 1, execute actions at 490-492 set SELECT_WORD/EXCEL/POWERPOINT before Regallmsdocdll (498), so those types
     are registered to HST.
   - A hidden module `gid_Module_Root_Reg_DefaultApps` holds the DWORD **ChosenAtInstall=1** under
     `Software\HASON TECH\HST Office\DefaultApps` (root -1: HKLM per machine, HKCU per user), with the condition
     HSTDEFAULTAPPS=1. This is the coordinator/S4 contract, unchanged.
   - Choosing Custom clears HSTDEFAULTAPPS. Upstream's Custom NewDialog event moves from ordering 0 to 2, so that the
     clearing event runs first.

Verification of the patches:
- On a fresh tree extracted from the 26.8.1.1 core, dictionaries and translations tarballs, `apply-patches.sh --check`
  gives rc 0 ("applies cleanly" for all four, at the end of the series). Applying them, then running `--check` again,
  reports "already applied". The series was restored afterwards.
- Each patch dry-runs at fuzz 0 on the shared tree (read-only).
- `perl -c` passes on the patched upgrade.pm, and `msgfmt --check` passes on the patched po.
- `msi-vietnamese-base.py` turns the four new strings Vietnamese in the en-US slots.
- With the four series lines simulated (then reverted), `ci-quality.sh` ran **97 commands with 0 failures**.

## Checks and smoke (C1 gate)
- `check-msi-upgrade.py` accepts and **requires** the detect-only row.
  - Forced-reinstall checks: each of REINSTALLMODE and VC_REDIST must be set only on HSTLEGACYPRODUCTS, by type 51,
    between FindRelatedProducts and CostInitialize, in both sequences, with no other setter. REINSTALLMODE containing `a`
    in the Property table is an error.
  - This works in patch mode and with `--msi`. The beta.5 MSI now fails with 5 errors, as intended.
  - The table reader and these rules moved to `scripts/msi_forced_reinstall.py`, to keep the script under 199 lines.
- `check-msi-coexist.py`: the automation names and their class ids (82154420/21/25), AppID\soffice.exe, LOSPSupport and
  the old SharePoint CLSID/TypeLib now fail. Nothing is listed as "kept" except the OLE embedding CLSIDs. The beta.5 MSI
  gives 26 failures, as intended.
- windows-smoke:
  - `upgrade-from-beta4` is required and checks the install log (runtime, Disallowing, detection, REINSTALLMODE).
  - New `upgrade-from-beta5` scenario. Beta.5 is downloaded from
    https://office.hasontech.vn/tai/1.0.0-beta.5/HSTOffice_1.0.0-beta.5_Win_x86-64_en-US_vi.msi and checked against the
    pinned sha256 645f605a…f219 (HEAD returns 200 and 228683776 B). The release and the run artifact are no longer used.
  - Beta.4 (for upgrade-from-beta4 and uninstall-beta4-then-install) still comes from the public GitHub pre-release
    v1.0.0-beta.4. It is there today: asset HSTOffice_1.0.0_Win_x86-64_en-US_vi.msi, 222765056 B. Its sha256
    4b3d7dcf…bc29 is now pinned in the workflow, besides the release's own SHA256SUMS (commit f5039c2). **That source
    disappears if the release or its asset is deleted**, and beta.4 is not on the download site any more. To keep it, host
    the same file on office.hasontech.vn (the hash pin stays valid) or never delete that release.
  - `commands` installs with HSTDEFAULTAPPS=1 and requires ChosenAtInstall=1. `hst-first` (silent, unticked) requires it
    to be absent.
  - New COM leg (`smoke-com-automation.ps1`):
    - LibreOffice's three ProgIDs do not resolve;
    - HSTOffice.ServiceManager creates the Desktop, then writes and reloads a .docx and writes an .xlsx;
    - HSTOffice.Writer.Application and HSTOffice.Sheets.Application open them.
  - The registry checks (smoke-coexist-registry.ps1) cover the LibreOffice automation names as `lo_*` (absent with HST
    alone, untouched by HST's install and uninstall) and HST's own as `hst_*` (correct CLSID, server in HST's folder).
- Unit tests: test_msi_upgrade.py has 23 tests and test_check_msi_coexist.py has 4. Everything passes except
  `test_patch_is_in_the_series`, which needs the series lines.

## Ownership notes
- Outside the phase list, approved by the coordinator:
  - `sc/source/ui/vba/vbaapplication.cxx` (Calc coclass IID = the new Sheets CLSID);
  - `extensions/source/activex/SOActiveX.cxx` (CoCreateInstance of the ServiceManager CLSID);
  - new `scripts/msi_forced_reinstall.py`;
  - new `scripts/windows/smoke-edit-msi.ps1` and `smoke-com-automation.ps1`.
- Strings: the new installer strings go into `translations/source/vi/.../msi_languages.po` inside the patches, as
  hst-pdf-viewer.patch does. `l10n/` was not touched.

## Docs (S0 commits; proposed text for docs/BUILD_MATRIX.md § Mã MSI trên Windows)
Replace the bullet "**Beta 1–4 phải được gỡ trước khi cài beta.5**…" with:
> - Từ 1.0.0, **cài đè lên beta 1–4 được**, kể cả cài im lặng và cập nhật trong ứng dụng
>   ([`hst-msi-replace-old-betas.patch`](../patches/libreoffice/hst-msi-replace-old-betas.patch)). Beta 1–4 đóng dấu tệp
>   .exe/.dll của HST là 26.8.1.1, cao hơn phiên bản thật (1.0.0.x) mà MSI ghi. Một dòng Upgrade chỉ phát hiện (thuộc tính
>   258, cùng mã và khoảng phiên bản với dòng gỡ) đặt `HSTLEGACYPRODUCTS`; khi đó, ngay sau `FindRelatedProducts` và
>   trước khi tính chi phí, `REINSTALLMODE=amus` buộc chép tệp bất kể phiên bản trên máy, và `VC_REDIST=0` bỏ các component
>   thư viện C++ (merge module, điều kiện `VC_REDIST=1`, vĩnh viễn) ra khỏi việc cài, nên thư viện trong System32 không
>   bao giờ bị ghi đè. Cài có giao diện thì hiện thông báo tiếng Việt trước trang chào (Tiếp tục / Thoát). Mã thoát 3010
>   (cần khởi động lại) gặp thường hơn vì tệp đang dùng của bản cũ (phần mở rộng Explorer) được thay. 56 phông chữ HST
>   trong thư mục Fonts cũng được chép lại, cùng tệp như cũ. Windows smoke:
>   `upgrade-from-beta4` và `upgrade-from-beta5` bắt buộc đạt.

Replace the bullet "Giữ nguyên có chủ đích (tên API tự động hóa …)" with:
> - Tên tự động hóa riêng ([`hst-windows-own-automation-names.patch`](../patches/libreoffice/hst-windows-own-automation-names.patch)):
>   `HSTOffice.ServiceManager` {BAB2DE94-F543-4763-B27C-C88CA8B1E606}, `HSTOffice.Writer.Application`
>   {46108D44-89EA-4AC1-8190-DF4362FBAFCC}, `HSTOffice.Sheets.Application` {EE151D41-E628-4D5C-BD96-9BD4B596C916}; không
>   ghi `com.sun.star.ServiceManager`, `Writer.Application`, `Calc.Application` hay `AppID\soffice.exe`. Script bên ngoài
>   phải dùng tên mới. SharePoint: `HSTOffice.SPSupport.OpenDocuments`, CLSID {28290BF3-5BD8-46EB-8DE2-F579F43C84F5},
>   TypeLib {4911128C-9CD7-417C-A187-792464493057}
>   ([`hst-windows-own-sharepoint-support.patch`](../patches/libreoffice/hst-windows-own-sharepoint-support.patch)).
> - Ô "Dùng HST Office để mở tài liệu văn phòng" ở kiểu cài Typical, hiện mặc định tắt (một dòng `HSTDEFAULTAPPSUI` trong
>   Property.idt: 0 tắt, 1 bật)
>   ([`hst-msi-default-apps-checkbox.patch`](../patches/libreoffice/hst-msi-default-apps-checkbox.patch)): đăng ký các
>   loại tệp Word/Excel/PowerPoint cho HST Office và ghi DWORD `ChosenAtInstall=1` dưới
>   `Software\HASON TECH\HST Office\DefaultApps` (HKLM, hoặc HKCU khi cài cho một người). Windows không cho bộ cài tự
>   đặt ứng dụng mặc định của người dùng; lần mở đầu tiên đưa người dùng tới Cài đặt. Cài im lặng mặc định tắt; bật bằng
>   `HSTDEFAULTAPPS=1`.

Also: docs/CI.md (windows-smoke row) should mention the `msi_edit` and `scenarios` inputs, the required
`upgrade-from-beta4`, `upgrade-from-beta5`, and the COM leg. Release notes should give the new automation names.

## Risks and open points
- Fonts: the 56 font components in the Fonts folder are rewritten with the same files on the beta 1-4 path. The
  coordinator accepted this, and it is noted in the BUILD_MATRIX text. The VC runtime is the only merge module, and it is
  excluded.
- The COM leg is new and has not passed yet (beta.5 has the old names). If HST's first-start dialogs appear on a
  COM-started office, the step could hang; it is capped by `timeout 900`.
- The checkbox UI path (interactive install, the default state, hidden on Custom) is only checkable on a real PC (R1).
  The smoke covers the silent forms: ticked via HSTDEFAULTAPPS=1, unticked by default.
- The beta.4 source can disappear (see above).

## Smoke runs (all on branch s2/windows; MSI = beta.5 build artifact 42264925378)
| Run | Inputs | Result |
|---|---|---|
| 42338763293 | release_tag v1.0.0-beta.5, msi_edit legacy-reinstall | failed at download: beta.5 is a draft release |
| **42339219450** | run_id 42264925378, msi_edit legacy-reinstall, upgrade-from-beta4 / hst-first / commands | **all green: the spike** |
| 42341235708 | same, plus upgrade-from-beta5, with the C1 checks | failed as intended: the beta.5 MSI still has LibreOffice's automation names (check-msi-coexist 26 failures, check-msi-upgrade fails without the new rows) and no ChosenAtInstall. It shows the new gates fire |
| 42341414987 | commands only | the new step "Parse the PowerShell smoke scripts" passes (all 7 scripts); the install then stops at the ChosenAtInstall check, as intended for beta.5 |

The new PowerShell code (the COM leg, upgrade-from-beta5, the registry and log checks) is parsed, but it runs for the
first time against the C1 MSI.

## Series lines to append (in this order, after hst-no-libreoffice-runtime-names.patch)
```
hst-msi-replace-old-betas.patch
hst-windows-own-automation-names.patch
hst-windows-own-sharepoint-support.patch
hst-msi-default-apps-checkbox.patch
```

## Commits on s2/windows (base f2e6cbd)
- e8cc0c9 ci(windows-smoke): install over beta.4 is required; try MSI table edits without a build
- 513e3c3 feat(msi): check the detect row and forced-reinstall actions for the old betas
- 9c0ebc5 feat(msi): install over the old betas without losing files
- f238ab6 refactor(msi): move MSI table reading and forced-reinstall rules into a module
- df36161 feat(windows): HST Office's own automation and SharePoint names
- 3ed9fef feat(msi): checkbox to use HST Office for office documents
- c01641e ci(windows-smoke): COM leg, default-apps hint and upgrade from beta.5
- 4602079 ci(windows-smoke): parse the PowerShell smoke scripts before installing
- 42125d8 feat(msi): default-apps checkbox starts unticked behind one switch
- f5039c2 ci(windows-smoke): fetch beta.5 from the download site; pin beta.4 and beta.5 hashes

After the change, the fresh-tree check passes again: apply-patches --check rc 0 with all four patches, a second run
reports "already applied", and check-msi-upgrade / check-msi-coexist in patch mode report 0 failures.

## Unresolved questions
1. Should beta.4 be hosted on office.hasontech.vn (or its GitHub release protected), so that the beta.4 scenarios keep a
   source? Its hash is pinned, so a re-hosted copy can be checked.
2. Owner decision pending: should the default-apps box start ticked? It is a one-line switch (`HSTDEFAULTAPPSUI`).

Status: DONE_WITH_CONCERNS
Summary: The spike passed (0 missing files, no runtime component installed, no Disallowing; hst-first and commands green), so design A' is confirmed. The four patches, the checks and the smoke scenarios are on s2/windows for C1. The new smoke code is parsed, but it has only run against beta.5, where the new gates fail as intended.
Concerns: the COM leg and upgrade-from-beta5 run for the first time in C1; the beta.4 source is a GitHub pre-release asset that can be deleted.
