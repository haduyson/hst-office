# Slow start-up splash on Windows, macOS and Linux — root cause, measurements, fix

Date: 2026-11-11 (Asia/Saigon). Branch: `fix/windows-slow-startup` (worktree `/home/wt-slow-start`, from origin/main
3ce40ed). Not merged.

## Executive summary

**Root cause (all three OSes):** the HST extension runs Python inside the splash phase and does far more Python work
there than it needs to.

- **OnStartApp crash job.** The office loads the extension's Python component for this job while the splash is up.
  That component eagerly imported every HST module (ND30, encodings, CSV, VBA, update, banner…), 94–188 modules.
- **Start Center menus.** Before the first window shows, the Start Center menus create both HST command handlers and
  call `addStatusListener` on them 39 times. Their modules pulled in the command code and the network stack
  (`ssl`, `http.client`, `email`).
- **No bytecode on Windows and Linux.** The installers ship no `.pyc`, and `hst-python-no-bytecode.patch` set
  `PYTHONDONTWRITEBYTECODE=1`. So every start compiled about 95 (Windows) to 160 (Linux) modules from source, and on
  the first start of a profile 187–318.

Stock LibreOffice 26.8.2, and HST with its extension removed, start in the same time on the same runner (0.38 s warm).
Everything above that is HST's Python.

**Fix (pushed; head 56504d2; being merged to main by S0 with owner approval), 3 parts:**

1. **Lazy component.** `hst_office_component.py` registers services by name with constructors that import their
   module on first creation.
2. **Light command handlers.** The handlers and start-up jobs that the office creates before the first window are
   light: `dispatch.py` answers from command names, the update handler moved to `update_handler.py`, and the proxy
   setting moved to `office_proxy.py`.
3. **Per-user bytecode cache.** `hst-python-no-bytecode.patch` now sets `PYTHONPYCACHEPREFIX=<profile>/cache/python` on
   Windows and Linux. macOS keeps `PYTHONDONTWRITEBYTECODE=1`, because its bundle ships checked `.pyc`.

Also fixed: the splash progress track (it ended two-thirds across and looked cut off on the right).

**Result (CI, same runner, warm start, launch to Start Center window):**

| OS | Before | After |
|---|---|---|
| Windows | 0.72 s | 0.56–0.61 s |
| Windows, Defender real-time scanning on | 0.93 s | 0.61–0.63 s |
| Linux | 0.99 s | 0.56–0.64 s |
| macOS | 2.55 s | 1.68 s |

The first start of a new profile improves even more (Linux 2.35 → 1.22–1.73 s; macOS 8.69 → 3.68 s). Details below;
the build-based check of the C++ part is in "Verification of the built MSI".

## How it was measured

New workflow `.github/workflows/startup-timing.yml` (dispatch-only; runs were made through a throwaway
`probe/startup-timing` branch with a push trigger, because a new workflow cannot be dispatched before it is on main).
It installs the real installer on `windows-2022`, `macos-15` (copied to `/Applications` from a quarantined dmg),
`ubuntu-24.04` (Xvfb).

Harness: `scripts/perf/startup-timing.py`.
- It samples the office's top-level windows every 20 ms through EnumWindows, X11 or CGWindowList, and records splash
  shown, splash gone and first Start Center frame.
- It quits each start cleanly through UNO (`startup-quit-office.py`).
- Starts: `fresh` (empty profile), `warm` (×3), and `cold` (the file cache emptied first: RAMMap `-Ew -Es -Em -Et`
  on Windows, `drop_caches` on Linux, `purge` on macOS).
- Optional tracer `scripts/perf/startup_trace/sitecustomize.py`, injected only in measurement runs through PYTHONPATH,
  logs:
  - every module import with its time;
  - every source compile;
  - every HST job, handler and start-up callback with its thread;
  - every DNS lookup and connect with its thread.
- Same runner per job: HST, HST without its extension (`noext`), the extension built from the branch (`lazy`), plus
  bytecode (`lazy-pyc`: installation compiled; `lazy-cache`: per-user cache emulated by setting `sys.pycache_prefix`
  at interpreter start), stock LibreOffice 26.8.2 (`lo`), and Windows Defender real-time scanning on with the runner
  image's `C:\`/`D:\` exclusions removed (`scan-*`).

Runs (Desktop builds: Windows MSI 42929299711, macOS signed arm64 dmg 42929304060, Linux deb 42465404605):

| Run | Content |
|---|---|
| 42951562822 | baseline + split variants, all OSes |
| 42956405953 | Linux/macOS: lazy registration and emulated cache (its Windows job hit a harness bug, fixed) |
| 42957286290 | all OSes: light handlers too; Windows with scanning, 125 %/150 % |
| 42963182666 | an independent repeat of run 3 on new runners (its cold-repeat inputs were lost in a probe-branch merge) |
| (see Verification) | the Windows MSI built from this branch |

## Measured breakdown — before

Warm start, medians of 3 unless one value. Times are seconds from launch.

| OS (run) | HST | HST, no ext | stock LO | Python up | Python imports before window | compiled before window |
|---|---|---|---|---|---|---|
| Windows (3) | 0.72 | 0.38 | 0.38 | 0.36 | 0.26 s | 95 modules, 0.12 s |
| Windows (1, slower runner) | 0.90 | 0.51 | 0.51 | 0.46 | 0.30 s | — |
| Linux (3) | 0.99 | 0.38 | 0.37 (run 2) | 0.31 | 0.48 s | 160 modules, 0.38 s |
| macOS (3) | 2.55 | 1.04 | 1.16 | 1.75 | 0.36–0.41 s | 0 (bundle ships `.pyc`) |

Windows warm timeline (run 3, `hst-trace`):

| Event | Time |
|---|---|
| splash shown | 0.13 s |
| Python up (OnStartApp) | 0.36 s |
| 94 HST modules imported | until 0.61 s |
| crash job | 0.61 s, 0.025 s long |
| Start Center menus query the HST handlers (39 calls) | — |
| onFirstVisibleTask: banner 0.037 s, start-up prompts | — |
| frame | 0.77 s |

First start of a new profile (registration + one restart, both HST and LO restart):
- Windows: HST 1.54, no ext 0.84, LO 2.02 (LO's first run right after its install).
- Linux: HST 2.35, no ext 1.02, LO 1.19.
- macOS: HST 8.69, no ext 3.34, LO 4.34.
- With Windows scanning on, the first start after install: HST 8.78 s, LO 4.52 s. All `.py` files are scanned on
  first read (imports before the window 2.4 s).

Cold (emptied file cache):
- Windows: runner disk reads dominate. Single samples ranged 6.2–20.5 s across variants in two runs, including stock
  LO (6.2 s / 8.5 s) and HST without its extension (8.6 s / 8.3 s). So HST and LO cannot be ranked cold there.
- Linux is stable across runs 3 and 4:
  - HST: 1.53 / 1.58 s
  - lazy-cache: 1.13 / 1.12 s
  - lazy-pyc: 1.07 / 1.08 s
  - no ext: 0.80 / 0.77 s
  - stock LO: 0.95 s

## Suspects — confirmed or eliminated

| Suspect | Verdict | Evidence |
|---|---|---|
| Bundled extension registration every start (version stamp) | Eliminated per start | Warm starts run one soffice.bin (no restart), `user/extensions/bundled/lastsynchronized` kept. Registration and restart happen only on the first start, as for stock LO (2 pids both). It did load the whole component there: lazy registration cut the first start (macOS 8.69 → 3.68 s, Linux 2.35 → 1.66 s). |
| Python/pyuno start of the HST extension | **Confirmed, dominant** | HST − no-ext = 0.34 s (Windows), 0.61 s (Linux), 1.5 s (macOS) warm. The traces put 94–103 HST modules and 95–160 compiles before the window. |
| welcome_job, update check, install ID | Not on the splash path, except imports | Welcome and default-apps run via `run_later` after the window. The update check, its install ID and the banner fetch run on worker threads (`hst-update-check`). Before the fix their modules were imported on the main thread before the window; now they are not. |
| Network on the start path | Eliminated | Every getaddrinfo/connect was on `hst-update-check` (or banner) threads; main-thread network count 0 in every trace. |
| Windows Defender scanning DLLs | Amplifier, not cause | The runner image has real-time scanning off and `C:\`, `D:\` excluded. With them removed: HST warm 0.72 → 0.93 s, LO 0.38 → 0.44 s. Scanning hits HST's extra Python files. After the fix: 0.61–0.63 s, except the first start after the cache is written (1.48 s once: new `.pyc` files are scanned on first read). |
| Java runtime detection | Eliminated | Built `--without-java` (build-config). No `javasettings_*.xml` in any profile after start. |
| Fonts and Skia initialisation | Eliminated as HST-specific | HST without its extension = stock LO on the same runner (0.38/0.38 s Windows, 0.38/0.37 s Linux). |
| Quickstarter | Not a factor | Every start creates a new soffice.bin; no resident process. |
| Profile migration | Eliminated | `hst-no-other-suite-profile-migration.patch` empties the migration source list; first start only. |
| Splash progress updates | Eliminated | Same splash code and progress path in no-ext and LO, which start in 0.38 s. Splash-visible time tracks frame time. |
| macOS Gatekeeper first-launch verification | Confirmed, macOS-only, one-time | Quarantined copy from the signed dmg: `spctl --assess` 8.3–11.8 s, `codesign --verify --deep --strict` 6.6–8.9 s (4 runs) (7,898 files, 758 MB). Only the dmg is stapled (`sign-notarize.sh`), not the app inside. Not fixed here (see recommendations). |

## Fix

1. **Lazy component.** `extensions/hst-vietnamese-tools/python/hst_office_component.py` registers a table of
   (module, class, implementation name, services) with constructors that import the module on first creation. The
   Sheets functions stay eager: they are registered only when their UNO type exists, as before.
2. **Light handlers.**
   - `dispatch.py` answers `queryDispatch` from `ACTION_COMMANDS` (names) and imports `actions`/`usb_token` when a
     command runs. `dispatch.COMMANDS`/`dispatch.Host` still resolve.
   - `update_handler.py` is new: the update command handler, importing `update_job`/`update_ui` on dispatch.
     `update_job` re-exports its names.
   - `office_proxy.py` is new: `banner_uno` reads the proxy without `update_ui`.
3. **Bytecode cache.** In `patches/libreoffice/hst-python-no-bytecode.patch`, `pyuno_loader.cxx` sets
   `PYTHONPYCACHEPREFIX=${…bootstrap:UserInstallation}/cache/python` outside macOS, unless either variable is already
   set. If the profile path cannot be resolved, it falls back to `PYTHONDONTWRITEBYTECODE=1`. Nothing is written next
   to installed sources, so the macOS seal and the clean MSI/deb uninstall still hold. `series` is unchanged (same
   patch name).
4. **Splash.** `assets/brand/brand-spec.json` and `branding/libreoffice/progress.conf` change `PROGRESSSIZE` from 385,8
   to 584,8. The track now ends 30 px from the right edge, matching its 30 px left margin and the tagline.
   - At 100 %, 125 % and 150 % the Windows splash window is exactly 644×199 device pixels and the bitmap is whole
     (CI crops in run 42957286290: `hst-*-splash.png`). Nothing is clipped; the short track was the only right-side
     "cut".

Tests:
- `tests/unit/test_component_lazy_registration.py` (new). Loading the component imports no service module. Every
  table row matches its module's constant and class and is created on demand. The services created before the first
  window import no command or network module. The configured jobs and handlers are registered. It fails on the
  previous code.
- `tests/unit/test_dispatch_no_document.py`: command names = `actions.COMMANDS`.
- `tests/unit/test_startup_phases.py`: harness logic.
- `tests/brand/test-brand-assets.py`: the progress track rule.
- `tests/runtime/check-python-no-bytecode.py` was updated for the profile cache (Linux instdir; not run here).

Checks run:
- `python3 -m unittest discover -s tests/unit`: 1173 tests OK (10 skipped).
- `tests/brand/test*.py` all OK.
- `scripts/check-workflows.py` OK.
- `scripts/check-extensions.py` on the built oxt: PASS.
- `scripts/check-doc-links.py` OK.
- Fresh-tree apply (`fresh-apply2.sh`): last line 0; outdir deleted.
- Patched `pyuno_loader.cxx` passes `g++ -fsyntax-only` against the shared tree headers.

Docs: `docs/CI.md` gains a section on the startup timing workflow and an updated bytecode paragraph.

## Measured — after (same runner as "before")

| OS (run) | Warm start (shipped → fixed) | First start (shipped → fixed) | Python imports before window |
|---|---|---|---|
| Windows (3) | 0.72 → 0.62 lazy, 0.61 lazy-cache, 0.56 lazy-pyc | 1.54 → 1.29 lazy, 1.07 lazy-pyc | 0.26 s, 95 compiled → 0.08 s, 0 compiled |
| Windows (4, repeat) | 0.75 → 0.71 lazy, 0.59 lazy-cache, 0.68 lazy-pyc (LO 0.41) | 1.76 → 1.47 / 2.19 / 1.34 | — |
| Windows, scanning on (3) | 0.93 → 0.70 lazy, 0.61–0.63 lazy-cache | 8.78 → 2.37–2.85 (order effect: first variant after enabling scanning) | — |
| Windows, scanning on (4) | 0.87 → 0.69 lazy, 0.73 lazy-pyc, 0.81 lazy-cache (LO 0.47) | 9.09 → 1.92–3.36 | — |
| Linux (3) | 0.99 → 0.81 lazy, 0.64 lazy-cache, 0.56 lazy-pyc | 2.35 → 1.66 / 1.73 / 1.22 | 0.48 s, 160 compiled → 0.065 s, 0 compiled |
| Linux (4, repeat) | 1.02 → 0.82 / 0.66 / 0.56 (LO 0.41) | 2.22 → 1.62 / 1.70 / 1.17 | 0.50 s, 160 compiled → 0.068 s, 0 compiled |
| macOS (3) | 2.55 → 1.68 | 8.69 → 3.68 | 103 → ~52 HST modules |
| macOS (4, repeat; noisier runner, LO 0.96) | 2.20 → 1.74 | 6.79 → 4.87 | — |

Remaining gap to stock LO (warm), 0.18 s on Windows and Linux, is the Python runtime start and the crash job at
OnStartApp, plus the handlers and banner/start-up jobs (~0.06 s). The emulated cache misses the modules `site` imports
before `sitecustomize` runs; the real `PYTHONPYCACHEPREFIX` covers them from `Py_Initialize`, so expect it near
`lazy-pyc`.

## Verification of the built MSI

Not done on this branch.
- The Windows build 42963726516 (started from the branch at 9000d0b) was cancelled by the coordinator. The owner
  approved merging the branch to main.
- The C++ bytecode-cache hunk has not yet run in a native build. Evidence so far:
  - it applies to a fresh tree;
  - it compiles with `g++ -fsyntax-only`;
  - the independent review checked the macro, `-env` precedence and Windows env handling;
  - CI measured its effect through emulation (`lazy-cache`: `sys.pycache_prefix` set at interpreter start).
- The extension changes were measured as the real code (overlaid on the shipped installers).
- Next step (sent to the coordinator): on the combined RC1 build at main, run:

```
gh workflow run startup-timing.yml --ref main -f windows_run_id=<RC1 Windows> -f windows_baseline_run_id=42929299711 \
  -f macos_run_id=<RC1 macOS> -f linux_run_id=<RC1 Linux> -f variants=hst,trace,noext,lo,scale150,scan -f overlay_extension=false
gh workflow run startup-timing.yml --ref main -f macos_run_id=42929304060 -f linux_run_id=42465404605 -f variants=hst,trace,noext,lo
```

Expected:
- Windows `hst` warm ≈ 0.56–0.61 s against `base` ≈ 0.72 s on the same runner.
- "compiled before frame" 0 from the second start on.
- HST − noext ≤ 0.2 s warm.
- The scale150 crops show the track spanning the card.

## Independent review (code-reviewer)

No blockers. Should-fix items, all addressed in 129a747 and 6ea31d6:
1. **Stale `.pyc` across releases.** Extension files had one fixed ZIP time in every build, and Python checks only
   mtime and size.
   - Fixed: `build-extensions.py` now gives each entry a reproducible time derived from its content.
   - Test: `tests/unit/test_extension_entry_times.py`.
2. **The moved update handler had no tests.** Added `tests/unit/test_update_handler.py` (five commands and the
   ManualCheck menu state).
3. **The "stay light" test did not make the Start Center's calls.** It now calls `queryDispatch`, `queryDispatches`
   and `addStatusListener` and runs the start-up jobs before checking `sys.modules`. This exposed the duplex status
   importing ND30 code for non-Writer frames, which is fixed.

Nits fixed: docs inputs list, the probe environment strip, the patch comment about `-I` helpers, test idioms.

Accepted as-is:
- `PYTHONPYCACHEPREFIX` is inherited by other Python processes started from the office (harmless, per-version file
  names).
- The cache adds a few MB under the Roaming profile on Windows, next to LO's own caches.

## Lines to append to `series`

None: the only LibreOffice patch change is inside the existing `hst-python-no-bytecode.patch` (applies to a fresh
tree; series check last line 0).

## Recommendations

1. Merge the branch, then run `Startup timing` from main on the next Desktop builds to confirm on real installers.
2. **macOS first launch:**
   - Staple the notarization ticket to `HST Office.app` before it goes into the dmg (or notarize the app zip). Today
     only the dmg is stapled, so the copied app is assessed without a ticket.
   - Trim the bundle (7,898 files, 758 MB); the one-time Gatekeeper check scales with it.
3. **Monitoring.** Add `startup-timing` (warm and fresh, `hst` vs `noext` on one runner) to the release checklist.
   Alert when HST − no-ext exceeds 0.25 s warm. Keep `test_component_lazy_registration.py` as the guard against new
   eager imports on the start path.
4. Optional next step: move the crash job's environment line (`platform` WMI query on Windows, `plistlib` on macOS)
   off the main thread. It costs 0.03 s warm and 0.2 s cold on Windows. Moving the job itself to onFirstVisibleTask
   would lose `RecoveryInfo/Crashed`, which the recovery dialog resets first, so it was not done.

## Unresolved questions

- I could not see the owner's screenshot (rule: no files from /home/img). "Cut off on the right" is matched to the
  short progress track; window and bitmap are whole at 100/125/150 %. macOS Retina was not measured (no HiDPI
  runner mode without a virtual display).
- Windows cold-start numbers on hosted runners are dominated by disk reads (6–20 s for stock LO too); a reboot-like
  cold start on a real PC was not measured.
- `tests/runtime/check-python-no-bytecode.py` (updated) needs a Linux instdir built with the new patch; not run here.
- Linux exits 134/139 (abort/segfault) were seen intermittently at quit, with both the shipped and the new extension,
  under Xvfb without a window manager. Pre-existing and unrelated to start-up; not investigated.

Status: DONE_WITH_CONCERNS
Summary: The long splash comes from the HST extension's Python running during the splash phase: an eager import of
every module, command handlers the Start Center creates before its window, and no bytecode on Windows/Linux, so
95–160 modules compile every start. Fixed with lazy registration, light handlers and a per-profile bytecode cache.
CI warm starts: Windows 0.72→0.56–0.61 s (0.93→0.61–0.81 s with scanning), Linux 0.99→0.56–0.64 s, macOS
2.55→1.68 s; first starts 30–60 % faster. The splash progress track no longer looks cut off. Branch pushed (56504d2),
unit tests pass, no series lines to append.
Concerns/Blockers:
- The C++ cache hunk is verified only by apply, a syntax compile, review and emulation; the branch build was
  cancelled, so it needs the RC1 build plus the startup-timing dispatch above.
- macOS Gatekeeper first launch (8–12 s, one-time) is not fixed: the app inside the dmg is not stapled.
- Windows cold starts on hosted runners are too noisy to compare.
- The owner's screenshot was not seen.
