# Vietnamese UI by default on every OS

Branch `feat/vietnamese-ui-default` (worktree `/home/wt-vi-default`, commit 76a0844, based on origin/main 0c28492), pushed. Linux runtime checks pass on a private overlay. Windows and macOS changes need a full build. No CI was dispatched, because builds 42465399901 and 42470998955 contain neither change and the C++/main.xcd parts cannot be overlaid.

## Cause (Windows P2 / HSTO-000003)
- Upstream `SelectLanguage` (setup_native sellang.cxx) keeps only the langpacks that match the Windows UI languages. On English Windows it sets `gm_Langpack_r_vi` to Absent (msi-install.log: `Request: Absent`), so vi is not in InstalledLocales. Switching to Vietnamese in Options then has nothing to load, which is the HSTO-000003 symptom.
- The Upgrade rows carry MigrateFeatures (513, and 257 for the legacy row), and MS docs confirm that Absent states are migrated. A plain Property table fix (`UI_LANGS=en,vi`) would therefore fix fresh installs but not upgrades from beta.4/beta.5. A C++ change is needed.
- On Linux and macOS the vi pack is always shipped (single .deb; one app bundle; `--with-lang=vi`), but `UILocale` defaulted to empty, meaning "follow the OS". An en_US Linux showed an English core UI (confirmed by the design report probe and by this run's `[en_US Default]` case).

## Mechanism
1. `hst-ui-language-vi-default.patch` changes the `Linguistic.xcs` UILocale schema default from `<value/>` to `<value>vi</value>`. This follows the same pattern as hst-spell-auto-off.
   - Why the user choice wins: the schema default is the lowest configmgr layer. A value in `user/registrymodifications.xcu`, written by Options, by HST ▸ Ngôn ngữ giao diện, or as empty for "Default/Theo máy", overrides it. A finalized admin .xcd or registry policy also overrides it.
   - Updates replace only the installation's main.xcd, so stored choices persist. A profile that never stored a choice follows the new default (vi).
   - The existing hst-language-selection logic is unchanged: it never erases a choice. If the vi pack is missing, that session falls back to the OS language and nothing is written.
   - Options shows the effective value (Vietnamese) and writes only when the user changes it.
   - Same mechanism on all OSes.
2. `hst-msi-vi-langpack.patch`:
   - sellang.cxx: when `UI_LANGS` is not set, `vi` and `en` are always relevant. The selected langpacks are set to `INSTALLSTATE_LOCAL`, and matching dictionaries are selected the same way.
   - windowscustomaction_ooo.scp: the action now runs `behind_MigrateFeatureStates` (sequence 602, no collision) instead of before it. This lets it override a migrated Absent state.
   - Unchanged: it runs only when `NOT Installed`; Custom Setup and `ADDLOCAL` choices are respected; an admin's `UI_LANGS=` still selects exactly what it lists. A Modify that removes vi stays removed until the next major upgrade.
   - Children have FollowParent (attributes 10), so setting the parent pulls them in. This is source-derived and not yet observed on Windows.

Both patches are appended at the end of the series with 8 context lines. They are made against pristine 26.8.1.1 plus hst-spell-auto-off (the only other patch touching these files). fresh-apply2.sh: `apply exit 0`, both applied, `--check` shows 0 non-applied. The patched xcs went through officecfg's schema_val/schema_trim; its output differs from the build's `workdir/XcsTarget/.../Linguistic.xcs` only by `<value>vi</value>`.

## HSTO-000003 acceptance cases
1. Fresh install, English Windows, shows Vietnamese. Patch 2 installs the pack and patch 1 selects vi.
   - Test: smoke-install-paths `hst-first` runs `Assert-UiLanguagePacks` and `fresh-default` (stored none, UI vi, vi installed).
   - Test: r1-auto `vietnamese_by_default` runs before every probe item.
2. Switching vi↔en in Options works both ways once the pack is present.
   - Test: `fresh-english` / `fresh-back-to-vi` on Windows.
   - Linux `[default]` phase: en-US wins after 2 restarts and switching back works (passed).
3. Upgrade over beta.5 with an English profile makes vi available. This needs behind-migration plus LOCAL (patch 2).
   - Test: `upgrade-from-beta5` creates two beta.5 profiles. The one with no choice must show vi after the upgrade. The one with an explicit en-US choice keeps en-US, has vi installed, switches to vi, and must be vi on the next run.
   - Pack files are also asserted after upgrade-from-beta4 and uninstall-beta4-then-install.

## Files
- patches/libreoffice/hst-ui-language-vi-default.patch (new), hst-msi-vi-langpack.patch (new), series (+2)
- tests/unit/test_vi_ui_default.py (new, 10 tests): schema default vi, not finalized or mandatory, nillable=false; no other series patch or extension .xcu sets UILocale; sellang adds vi/en first and forces LOCAL; scp position and condition; r1 seed has no UILocale; the default phase exists.
- tests/runtime/check-language-selection.py:
  - New `default` phase.
  - Resolution cases now separate "nothing stored" (vi on en/vi/fr) from a stored "Default" (follows the OS).
  - partial expectations use DEFAULT.
  - restart starts from explicit en-US and shortcut from a stored "", so both still test a real change.
- tests/runtime/check-windows-ui-language.py (new): headless probe of an installed office on one profile. It reports stored / effective / ooLocale / InstalledLocales / "Không tên"-vs-"Untitled" title, with optional `--set`. It is portable, so it was also exercised on Linux.
- scripts/windows/smoke-install-paths.ps1: `Assert-UiLanguagePacks`, `Invoke-UiLanguage`, wired into all install scenarios.
- tests/runtime/r1auto:
  - office.py: no UILocale seed; new `ui_language()`.
  - probe.py: the Vietnamese-by-default assertion before each item.
  - ribbon.py (W9), pdf_checks.py (W12), permission_check.py (W14): Vietnamese text only.
  - support.py: docstring.
- docs/r1-auto.md, README.md (vi default and how to change it), extension help giao-dien.html (one sentence).

## Tests
- `python3 -m unittest discover -s tests/unit`: 1022 run, OK (6 skipped).
- `scripts/check-workflows.py`: ok, 18 workflows.
- Linux runtime: hard-linked private instdir with only main.xcd replaced (the compiled schema change spliced in), LANG=en_US.UTF-8, fresh profiles, own Xvfb :113.
  - `check-language-selection.py --phases default,resolution`: 35/35 PASS.
  - Fresh profile: stored None, effective vi, ooLocale vi, title "Không tên 1".
  - After en-US is written: "Untitled 1" on two restarts, en-US still in registrymodifications.xcu.
  - Back to vi works.
  - fr_FR with nothing stored gives vi; stored "" on en_US/fr_FR gives en-US.
- `check-windows-ui-language.py` on Linux: the a/b/c chain (none→vi, set en-US; en-US, set vi; vi) all PASS.
- Not run: partial/lock/restart/shortcut phases (their edits only change start configuration), Windows/macOS natives, ps1 parse (no pwsh locally; CI's check-ps-syntax covers it).
- Cleanup: Xvfb stopped, private instdir deleted (disk 17 G free), shared tree untouched (main.xcd still `<value/>`), no build slot taken.

## macOS / Linux notes
- macOS bundle and Linux deb ship vi, so the schema default alone makes them Vietnamese. On macOS the OS language otherwise comes from the system (AppleLanguages), which is why the r1 macOS default must come from config.
- Because the r1 seed was removed, r1-auto on the old builds 42465399901/42470998955 will now fail the new precondition and the Vietnamese-only W9/W12/W14/M7/M8 checks. This is intended; run r1 only on a new build.

## Concerns
- A full Windows build (sellangmsi.dll + scp2 + main.xcd) and a macOS build are needed. Then dispatch windows-smoke (install_paths=true, which covers cases 1–3) and r1-auto-windows/macos on the new runs.
- Patch 2's feature-state behavior (LOCAL over a migrated Absent, FollowParent children) is source-derived. It will only be proven by the windows-smoke upgrade-from-beta5/beta4 logs.
- A user who used Modify to remove vi gets it back at the next major upgrade (owner rule: vi always installed).
- check-language-selection.py was already about 480 lines before this change; the local 199-line authored check flags it because it was touched. It was not split, since that is out of scope.

Status: DONE_WITH_CONCERNS
Summary: Vietnamese is now the UILocale default on every OS (schema default; any user or admin choice wins and persists), and the MSI always installs the vi and en-US packs, also over upgrades from beta.4/beta.5. Unit and Linux Xvfb runtime checks pass, and Windows smoke and r1 checks were extended for all three HSTO-000003 cases.
Concerns/Blockers: A full Windows and macOS build is needed before windows-smoke and r1-auto can verify. The MSI feature-state override is not yet proven on Windows. r1-auto on the old builds will fail by design.
