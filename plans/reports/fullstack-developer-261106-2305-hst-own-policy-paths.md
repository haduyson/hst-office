# HST Office reads administrator policies from its own locations

Date: 2026-11-06 23:05–23:40 (Asia/Saigon). Owner decision 23:0x: HST shares no admin policy or system configuration
location with LibreOffice on any OS, done for beta.5.

## Outcome

- **Windows** (the only OS that really shared a location): the core now reads policies from
  `HKLM`/`HKCU\SOFTWARE\Policies\HASON TECH\HST Office`.
  - The new appended patch is `patches/libreoffice/hst-own-policy-paths.patch` (165 patches in the series). The
    committed patches are unchanged.
  - From LibreOffice's key, only the HST-only `org.openoffice.Office.HSTUpdate` subtree is still read, and only while
    HST's key of the same hive has no `HSTUpdate` subtree. An empty subtree there also hides the old one.
  - The HKCU `SendAsEMailClient` value (the alternative mail sender executable) also moved to the HST key.
- **macOS and Linux**: no shared location exists in our builds. The evidence is below; nothing to fix.
- **Commits on main**:
  - 018ad53 fix(windows): read administrator policies from HST Office's own registry key
  - 787b22f test(windows): policy smoke proves another suite's policies do not reach HST Office
  - 0b3aab9 fix(website): guide update-lock templates use HST Office's own Windows policy key

## Windows details

- `configmgr/source/winreg.cxx`:
  - It opens the HST key and also the legacy key, but only when HST's key lacks `HSTUpdate` and the legacy key has it.
    It then dumps only `org.openoffice.Office.HSTUpdate` from the legacy key.
  - An RAII guard closes every opened key; upstream leaked the key on the temp-file error paths.
  - The comment examples now name the HST key.
- `shell/.../smplmailclient.cxx`: `HKCU\Software\HASON TECH\HST Office\SendAsEMailClient`.
- Templates (`scripts/release/build-update-policy-oxt.py --templates`):
  - The `.reg` files write only the HST key and contain no LibreOffice path.
  - `hst-office-go-khoa.reg` deletes the HSTUpdate key and then leaves it empty, so a beta.4 lock stays hidden.
- Guide `help/cap-nhat.html`:
  - `.reg` templates are for beta.5 and later; `.xcd`/`.mobileconfig` work from beta.4.
  - The page names the HST key, with the phrase "không xung đột với các ứng dụng office khác (nếu có)".
  - A note explains that a lock set with beta.4 or earlier templates still applies, and that applying a new template
    replaces it.
- Also updated:
  - `docs/UPDATE_ADMIN.md`: new key and a "Chuyển tiếp từ beta.1–beta.4" section.
  - Beta.5 release notes: one sentence, with no product named.
  - `update_config.py`: docstring only.
- `windows-smoke.yml`, step "Update-lock templates":
  1. Uses the new key.
  2. Sets a LibreOffice policy, `Common/Misc/ShowTipOfTheDay`. Every probe checks it with `--ignored`, so it must stay
     unlocked.
  3. Sets a beta.4-style `AllowInstall` lock under the old key; the probe `chi-tai-ve --label old-key-update-lock`
     requires it to apply.
  4. Imports each new template. "Nothing else locked" fails if the old lock leaks: `kenh-chinh-thuc` locks only
     Channel.
  5. Imports go-khoa: no property locks remain, the empty key exists, and a `none` probe runs.
  6. Cleans both keys.
- `check-update-policy.py` gained `--ignored` and `--label`. Its office plumbing moved to `update_policy_office.py`
  because of the 199-line rule; `check-python-no-bytecode.py` still loads `start_office` through it.
- Note: the policy step now needs a beta.5 or later MSI. Dispatch windows-smoke with the RC `run_id`, not an old
  `release_tag`.

## macOS / Linux: checked, not shared (evidence)

| Candidate | Finding |
|---|---|
| macOS managed prefs / CFPreferences | All core reads use `standardUserDefaults`/`kCFPreferencesCurrentApplication`, which is the bundle id `vn.hasontech.hstoffice` (vcl/osx/salframe, sal/osl/unx/uunxapi, osxlocale, localebe, fpicker). No `org.libreoffice` domain. The update lock reads `/Library/Managed Preferences/vn.hasontech.hstoffice.plist`. |
| `/Library/Application Support/LibreOffice`, `/etc/libreoffice`, `/etc/opt`, `/usr/lib/libreoffice` | No reference in core source. Upstream's only `/etc/` paths are CA bundles and fontconfig. `/etc/libreoffice/registry` is a Debian distro patch, which we don't carry. |
| CONFIGURATION_LAYERS | `xcsxcu`/`res` share/registry, bundled, shared and user extensions, and the user profile: all under the install dir (`BRAND_BASE_DIR`) or the HST profile. `winreg` exists only on Windows. |
| dconf (`/org/libreoffice/registry`) | Linux: `--disable-dconf`. macOS: configure log of run 42216994678 shows "checking whether to enable dconf... no" (pkg-config dir is empty). |
| XDG system dirs | Only `XDG_CONFIG_HOME` is used, for the user profile, which is already separate. |
| KDE/GNOME/Qt backends | `--disable-qt5/qt6/kf5/kf6`. The GTK and desktop backends read generic desktop settings (proxy, locale), not suite-owned ones. |
| Env vars | `LIBO_*`/`LO_*`/`SAL_*` are per-process debug or updater knobs (updater disabled), not config locations. Bootstrap keys can be overridden by unprefixed env vars, which is generic and set by neither suite. |
| Java / Python | `--without-java` on all OS. Python is internal on Linux and bundled on macOS/Windows. |
| Extensions | Shared and bundled extensions live under the install dir (`lounorc`). |

Windows items found that are not configuration locations, left unchanged:
- The AppUserModelIDs `TheDocumentFoundation.LibreOffice.*` (taskbar grouping and jump lists) are still shared. The
  own-ProgIDs patch kept them on purpose; this is for the Windows MSI owner to decide.
- The MSI custom action `migrateinstallpath` reads `Software\LibreOffice\Layers\HST Office\...`. The subkey is named
  after HST's product and neither suite writes it.

## Gates

- `apply-patches --check` = 0 on a pristine 26.8.1.1 tarball tree (core, translations and dictionaries; 165 patches).
- The native logic test `tests/runtime/check-winreg-policy.sh` builds the patched `winreg.cxx` with `-Werror` against
  an in-memory registry.
  - Result: 11/11 PASS.
  - The same harness on unpatched `winreg.cxx` fails 5/11, so it detects the bug.
  - Compiled outside the shared tree, which was only read; no make, no flock needed.
- `ci-quality.sh`: 93 commands, 0 failures. `check-access-keys --strict` = 0 (offline snapshot; no UI strings were
  touched).
- New unit test `tests/unit/test_hst_own_policy_paths.py` (8 tests). Existing template, guide and update_config tests
  pass.
- Not run here: Windows itself (CI windows-smoke will). A local Linux probe run of `--ignored` was blocked by the
  permission policy (it would start the office in the shared instdir).

## What beta.1–beta.4 admins must do

- **Nothing is required.** A lock applied with the old `.reg` templates (old key, HSTUpdate subtree) still applies
  after upgrading to beta.5.
- Recommended: re-apply the new template (or `hst-office-go-khoa.reg` to unlock); it replaces the old lock at once.
  GPOs that write `...\Policies\LibreOffice\org.openoffice.Office.HSTUpdate` should move to
  `...\Policies\HASON TECH\HST Office\org.openoffice.Office.HSTUpdate`.
- Optional cleanup: `reg delete "HKLM\SOFTWARE\Policies\LibreOffice\org.openoffice.Office.HSTUpdate" /f`.
- Any other HST setting an admin locked under LibreOffice's key no longer applies; it must be recreated under the HST
  key. Only the update lock was ever documented.

## Website to redeploy (not deployed)

Deploy together with the beta.5 release, not earlier: beta.4 does not read the new key.
- `website/office.hasontech.vn/huong-dan/cap-nhat/index.html`
- `website/office.hasontech.vn/huong-dan/files/hst-office-tat-kiem-tra.reg`
- `website/office.hasontech.vn/huong-dan/files/hst-office-chi-tai-ve.reg`
- `website/office.hasontech.vn/huong-dan/files/hst-office-kenh-chinh-thuc.reg`
- `website/office.hasontech.vn/huong-dan/files/hst-office-go-khoa.reg`

GitHub Quality on main 0b3aab9: https://github.com/haduyson/hst-office/actions/runs/42252981731 (success).

Worktree `/home/wt-policy` (detached, at 0b3aab9) is left in place. No processes started.

Status: DONE_WITH_CONCERNS
Summary: Windows policy layers read HST Office's own key (old-key HSTUpdate lock honoured for the transition); macOS/Linux verified not to share any config/policy location. Quality green on 0b3aab9.
Concerns: Windows code verified only on a Linux mock registry; windows-smoke on the beta.5 RC MSI is the real proof. AppUserModelIDs are still shared with LibreOffice (not config, owner/Windows agent decision). Website must be deployed only with the beta.5 release.

## Follow-up 23:40: Windows AppUserModelIDs (coordinator request)

- Commit dbb19c1 fix(windows): HST Office's own AppUserModelIDs for taskbar groups, pins and jump lists. It is on
  main, and Quality succeeded: https://github.com/haduyson/hst-office/actions/runs/42254642473.
- The new appended `hst-windows-app-user-model-ids.patch` (166 patches) changes `TheDocumentFoundation.LibreOffice.<Module>`
  to `HASONTECH.HSTOffice.<Module>` (Writer, Calc, Impress, Draw, Math, Base, Startcenter, SafeMode). It covers all
  37 occurrences in 17 files, which are every setter and consumer in the tree:
  - `framework/source/helper/titlebarupdate.cxx`: the per-window id; vcl/win `salframe.cxx` only consumes it through
    the window property store.
  - `vcl/win/app/salinst.cxx`: `SHAddToRecentDocs` with SHARD_APPIDINFO.
  - `shell/source/win32/jumplist/JumpList.cxx`: three places.
  - scp2: the Start menu shortcuts' `System.AppUserModel.ID` (folderitem_*), the `REGISTRY_ENTRY_APPUSERMODELID` macro
    and the ProgIDs' `AppUserModelID` values (registryitem_*).
- Tests:
  - `tests/unit/test_windows_app_user_model_ids.py` checks that every pinned-upstream occurrence is removed and replaced
    one-for-one, and that no old id is added.
  - With `HST_LO_SRC` set, the same test scans a patched tree (outside qa, workdir and external) for any leftover old
    id. That scan found 0 in the fully patched pristine tree.
- windows-smoke, commands scenario, new step "Taskbar ids": `scripts/windows/check-app-user-model-ids.ps1`.
  - It reads `System.AppUserModel.ID` of every Start menu `.lnk` that points into the install, through
    Shell.Application ExtendedProperty.
  - It reads `AppUserModelID` of every `HKCR\HSTOffice.*` ProgID.
  - All of them must match `HASONTECH.HSTOffice.<Module>`.
  - This step was not run here; it needs the beta.5 RC MSI.
- Gates:
  - `apply-patches --check` = 0 on a freshly extracted pristine tree.
  - `ci-quality.sh`: 94 commands, 0 failures.
  - `check-access-keys --strict` = 0.
  - No compile: only string literals changed, and the C++ lines are Windows-only.
- Users: beta testers who pinned HST Office to the taskbar must unpin and pin again once; the beta.5 notes say so.
- Left unchanged: the legacy `soffice.StarWriterDocument.6`-style ProgID names in scp2. Only their AppUserModelID
  values changed; the names are for the Windows MSI owner.

Status: DONE_WITH_CONCERNS
Summary: The AppUserModelIDs are HST's own everywhere. A static test guards it, and windows-smoke checks the installed
shortcuts and ProgIDs. Quality succeeded on dbb19c1.
Concerns: Windows behaviour is unverified until windows-smoke runs on the RC MSI.
