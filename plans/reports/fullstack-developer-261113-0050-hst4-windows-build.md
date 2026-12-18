# HST4 Windows build machine: setup, first build, incremental build

Status: done. HST4 now builds the HST Office MSI locally with the same steps as `desktop-windows.yml`.
The first build was **rc/1.0.2-batch2 @ cac9177**, as decided by the owner. It passed the repo's MSI checks.
Branch `feat/hst4-windows-build` (commits 5671545, 0c24a74) is pushed. Nothing was pushed to main and no CI was dispatched.

## Result: rc/1.0.2-batch2 MSI

- Path on HST4: `D:\hst-build\out\rc-1.0.2-batch2-cac9177\HSTOffice_1.0.1_Win_x86-64_en-US_vi.msi`
- Size: 234,651,648 bytes (223.8 MiB). sha256 `246a4b992f2db7cd222255fae07d18e20d8c9bb6093b5f638ccd16b67771ca37` (also in `SHA256SUMS` and `build-info.json`).
- Properties: ProductName "HST Office 1.0.1", ProductVersion 1.0.1.10000, Manufacturer HASON TECH. UpgradeCode `{A1751BCB-…}` matches the permanent code. 5,595 File rows. Not signed (same as CI).
- `scripts/check-msi-upgrade.py --msi`: 4 Upgrade rows, 0 failures. `scripts/check-msi-coexist.py --msi`: 1,777 registry rows, 0 failures.
- **The name and version say 1.0.1** because `VERSION` on rc/1.0.2-batch2 is still `1.0.1`. The build follows the branch faithfully; if 1.0.2 was intended, VERSION has to be bumped on the branch.
- CI comparison: no CI Windows MSI exists for batch1 or batch2. The nearest one is main 24696ac (run 43164717603): artifact zip 229.7 MB, build step 9,424 s. That is the same size class. A byte-level comparison would be meaningless because the commits differ and MSI builds are not reproducible (the same commit rebuilt here differs by 40 KB).

## Timings (28 threads, Normal priority)

| Run | tree (extract+patch+sync) | configure | fetch | make + MSI | total |
|---|---|---|---|---|---|
| batch1 warm-up (stopped at about 4.5k of about 20.7k steps when batch2 was announced) | 573 s | 80 s | about 11 min | about 11 min | n/a |
| **batch2 full** (reused the warm-up's work) | 813 s | 75 s | 13 s | **4,260 s (71 min)** | **5,171 s (86 min)** |
| batch2 incremental (touched `sfx2/source/appl/appserv.cxx`) | 836 s | 76 s | 13 s | 604 s (mostly MSI packaging) | **1,539 s (26 min)** |

- The OpenSSL build (LO's nmake) runs on one thread and blocked the build for about 30 minutes. CPU sat near 100% during the rest of the build.
- The incremental sync rewrote 64 of 182,020 files and created 18. Make rebuilt only what had changed.
- Disk use: D: went from 103 to 46 GiB free (VS about 5 GB, Cygwin, a build tree of about 35 GB, tarballs). C: is at 54 GiB free; it fluctuated between 10.7 and 55 GiB for reasons outside this work.

## Toolchain installed (HST4)

- VS Build Tools 2022 17.14.37906.3 at `D:\VS2022BT`. MSVC 14.44.35207 is the same toolset as CI. clang-cl 19.1.5, ATL + Spectre libs, MSVC merge modules, CMake/Ninja, Windows SDK 10.0.26100 (the MSI tools are in the x86 bin, as LO expects), .NET Framework 4.8.1 SDK. These are exactly the components that CI's configure.log/config.log use.
- D: has 8.3 names disabled, which is why every path is free of spaces (`D:\VS2022BT`, `D:\hst-build`).
- Cygwin 3.6.12 at `D:\cygwin64`, installed with CI's package list and the pinned flex 2.6.4-2 overlay (via `build-windows.ps1 -CygwinRoot`). Native make 4.2.1-msvc and the pkgconf shim are in `D:\hst-build\bin`. NASM 3.02 and pkgconfiglite came from choco, the same as CI.
- Python 3.12.10 (NuGet package, no installer or registry entries) at `D:\hst-build\tools\python`, with Pillow 10.4.0.
- Defender exclusions were added for `D:\hst-build` and `D:\cygwin64`. Nothing else was changed: Smart App Control, the Admin session and the token were not touched.

## Repo changes (branch feat/hst4-windows-build)

- `scripts/windows/hst4-setup.ps1` (new): idempotent toolchain setup, `-Step` per part, with a C:-free guard of at least 3 GB and a versions report.
- `scripts/windows/hst4-build.ps1` (new) builds `-Ref` with optional `-ExpectSha`, `-Jobs` (default all threads), `-Priority`, `-Clean`, and `-Status`.
  - Each run uses the checked-out commit's own `trial-build.sh` for tools, extract, patch, configure, fetch and build. It extracts and patches into `stage\`, then `rsync --checksum` copies changes into `lo\`, so builds are incremental.
  - `MAKEFLAGS=PARALLELISM=N` overrides the conf's 4 without editing it. TEMP is on D:, and a lock file prevents concurrent builds.
  - Output goes to `out\<ref>-<sha7>\` with CI's renaming, `SHA256SUMS` and `build-info.json`.
- `scripts/windows/hst4-detach.ps1` (new): a one-shot scheduled task `hst-build-<name>` running as kiemtra (S4U, highest, normal priority, 3-day limit) that deletes itself when done. Log: `D:\hst-build\logs\task-<name>.log`.
- `scripts/build-windows.ps1` gains a `-CygwinRoot` parameter (default unchanged). The flex overlay no longer embeds double quotes in the bash `-c` argument, because Windows PowerShell 5.1 mangled them; CI behaviour is unchanged.
- `docs/CI.md` gets a new subsection "Build Windows cục bộ trên HST4" with usage and timings.

## How to use / check progress

```
# from /home/wt-realwin-102/tests/realwin (scripts are installed at D:\hst-build\tools\scripts\)
python3 remote.py hst4 ps <worktree>/scripts/windows/hst4-detach.ps1 -Name build -Script 'D:\hst-build\tools\scripts\windows\hst4-build.ps1' -ScriptArgs '-Ref rc/1.0.2-batch2 -ExpectSha <sha>'
# progress: a .ps1 running  D:\hst-build\tools\scripts\windows\hst4-build.ps1 -Status   (step, [build] count, build.log tail, free space)
# full log: D:\hst-build\logs\task-build.log ; make log: D:\hst-build\logs\build.log
```

If the scripts change on the branch, copy them to `D:\hst-build\tools\scripts\` again. The checkout in `D:\hst-build\repo` gets switched to whichever commit is being built, so the scripts cannot run from there.

## Cleanup state

- No scheduled tasks are left (`hst-build-setup` and `hst-build-build` both deleted themselves) and no build processes are running.
- The staging copy `D:\hst-test\hst-build-tools` was removed.
- `D:\hst-build\out\rc-1.0.2-batch2-cac9177.incremental-test\` holds the incremental-test MSI (same commit). It can be deleted.

## Unresolved questions

1. rc/1.0.2-batch2 still has `VERSION` = 1.0.1, so the MSI is HST Office 1.0.1 (ProductVersion 1.0.1.10000). Is that intended for this batch?
2. On every run the tree step costs about 14 minutes (re-extract and patch, then a checksum sync). It could be cut to a few minutes by keeping a pristine extracted tree and skipping extract when the tarballs are unchanged. Should that be done?
3. Stopping the batch1 warm-up killed compiles mid-flight. The batch2 build and its checks passed, but if an odd link error ever shows up, run once with `-Clean`.

## Follow-up (05:58): tree step cached, coordinator answers applied

- (1) VERSION 1.0.1 is intended, so nothing changed for it.
- (2) New `scripts/windows/hst4-tree.sh` (commit d527810):
  - the extracted tarballs are cached in `pristine\<key>`, where the key is the tarball sha256s plus `trial-build.sh`;
  - `stage\` is kept between runs, and each run resets only the files and directories the previous patch run changed, created or deleted;
  - the checkout's `--patch` is re-applied, changes are detected by ctime plus the file and directory lists, and only content that differs is copied into `lo\`;
  - the stage is marked invalid while patching, so a failed patch forces a full update on the next run.

  `-VerifyTree` compares the result with a fresh extract+patch. It passed on HST4 for both the full and the incremental path: stage is byte-identical, and `lo` differs only in `configure`, `aclocal.m4` and `openoffice.lst`, which the configure step rewrites. The tree step dropped from 14 to 5.5 min (reset 5 s, patch steps 5 min, walk and sync 8 s). An incremental build is now about 17 min instead of 26.
- The first verified run caught a real bug: the reset left empty directories behind, and the icon step skips its work when the theme directory exists. Directory tracking fixes it, and a stub simulation covers this case plus a negative check (a tampered `lo` fails verify).
- (3) `out\rc-1.0.2-batch2-cac9177.incremental-test\` was deleted. The canonical batch2 MSI is unchanged (sha256 246a4b99…).
- HST4 state: no scheduled tasks or build processes are left, and the staging dir was removed. D: has 38.5 GiB free because pristine and stage add about 8 GB.
