# Local Linux .deb build on /data (2026-11-13, Asia/Saigon)

## Outcome
- The batch2 .deb was built locally with the same steps as CI: `/data/hst-office-build/out/rc_1.0.2-batch2-cac9177cb5/HSTOffice_1.0.1_Linux_x86-64.deb` with `SHA256SUMS` (sha256 `bde59da6…7f3a`, 197 MB, package `hst-office` `1:1.0.1-1`). The branch's VERSION is still 1.0.1.
- The batch1 full build was dropped on the coordinator's instruction, because batch2 is a superset of batch1. That build had been stopped twice: once to apply the resource caps, once to switch to batch2.
- The wrapper `scripts/linux/local-build.sh` and a docs section in `docs/BUILD_MATRIX.md` are on branch `feat/local-linux-build` (commits 7ac86ad and 546f4d4, pushed; nothing pushed to main, no CI dispatched).

## Setup (everything under /data/hst-office-build)
- `chroot/` (3.0 GB) is the root filesystem of the CI image `ubuntu:22.04@sha256:076e7bf8…`, exported once with docker. The image was then removed so nothing stays in `/var/lib/docker` on `/`. `ci-build.sh --deps` was run inside it (libreoffice build-dep, clang-20 / lld-20 from apt.llvm.org with the key fingerprint checked), plus ccache.
  - I used a chroot instead of a docker container because docker's data root is on `/` (95% full). The toolchain alone is several GB.
- `src/` (15 GB) is `HST_WORK` for `ci-build.sh`. It holds:
  - `lo/`: the 26.8.1.1 tarballs plus translations and dictionaries, extracted by `ci-build.sh --extract`.
  - `dl/`: tarballs copied from `/home/office/upstream/cache/libreoffice` (read-only) and checked against the sha256 in the lock file.
  - `pristine.git`: a git index of the untouched tree. It sits outside `lo/` because a `.git` inside the tree would make LibreOffice treat it as a git build.
- `external-tarballs/` (5.9 GB) was seeded read-only from `/home/office/upstream/libreoffice/external/tarballs` and is hard-linked into `lo/`. `ccache/` holds 0.6 GB of a 20 GB maximum. `logs/` has one folder per run plus `ci/` for the phase logs. `out/` holds the packages.
- Disk: about 25 GB used on /data, which now has 135 GB free. Root `/` is unchanged at 11 GB free.
- Host apt packages installed: none. Everything was installed inside the chroot: the full `apt-get build-dep libreoffice` set for jammy, clang-20, lld-20, libclang-rt-20-dev, libomp-20-dev, ninja-build, python3-pil and ccache.

## How the wrapper works and how to use it
```
sudo scripts/linux/local-build.sh rc/1.0.2-batch2      # ref (fetches origin; origin/<ref> wins)
sudo scripts/linux/local-build.sh -j 8 /path/worktree  # includes uncommitted changes; the label gets "-dirty"
sudo scripts/linux/local-build.sh --umount             # cleans up the chroot mounts after a run was killed
```
Options: `--reconfigure`, `--fresh` (re-extract and rebuild everything), `--no-package`.

- **Phases:** the wrapper runs the target branch's own `ci-build.sh` for `--deps`, `--extract`, `--patch`, `--options`, `--configure`, `--fetch` and `--package`. Its own build step runs the same `make GIT_NEEDED_SUBMODULES=` with the same HST environment.
- **Patch re-sync:** every run puts the files the series touched back to pristine (from the index) and deletes the files and empty folders the series added. It then runs `ci-build.sh --patch` and gives any file whose content didn't change its old mtime back.
  - Verified: a re-run of the same ref reported "0 changed". Switching from batch1 to batch2 reported 62 changed files. A one-line patch edit reported 1 changed file.
- **Configure** only runs again when its inputs change: a file that `Makefile.in` watches, `autogen.input`, or the HST version header.
- **Translations:** when a `.po` file changes, the wrapper deletes that language's `.mo` files, its `XcuResTarget` and its `registry_<lang>.xcd`. This covers the known gap in `SHARED_BUILD_SLOTS.md`, where make doesn't rebuild those.
- **Output** goes to `out/<branch>-<sha>/` with `SHA256SUMS`. A lock file allows only one run at a time.

## Resource caps (owner instruction, applied from 01:39)
- make runs in `systemd-run --scope -p MemoryMax=24G -p MemorySwapMax=0 -p CPUQuota=1600%`, under `nice -n 19 ionice -c3` and `oom_score_adj` 500.
- Parallelism is `-j12` by default, and the wrapper refuses to go above 16.
- If MemAvailable drops below 6 GiB, or swap use grows by more than 1 GiB, the scope is frozen (`cgroup.freeze`) until 8 GiB are available again.
  - A second pause, or any pause caused by swap, stops make and restarts it with half the jobs (minimum 2).
  - If memory doesn't recover within 30 minutes, the run aborts.
  - If the memory cap kills make, it retries with half the jobs.
- Only one heavy link (a linker using at least 1 GiB) runs at a time; the others are paused until it finishes.
- The disk check stops the build if /data has less than 5 GiB free.
- Observed during the batch2 build: MemAvailable never went below 22 GiB, swap use stayed flat (about 12.3–13.0 GB, held by other processes), and the guard never triggered. The scope's memory peak was a few GB.

## Timings
| Run | patch sync | configure | make | package | total |
|---|---|---|---|---|---|
| Initial setup (deps / extract+index) | — | 66 s | — | — | deps 362 s, extract 470 s |
| batch2 full build (with caps, -j12; ccache mostly cold) | 197 s | skipped | 6340 s (1 h 46 min) | 79 s | 6617 s (1 h 50 min) |
| Incremental: one-line edit inside `hst-ribbon-addons-block.patch` (comment in PriorityHBox.cxx) | 207 s | skipped | 753 s | 78 s | **1039 s (17 min)** |

- In the incremental run, make spent most of its time relinking `libmergedlo` and its dependants (48 links) and rerunning the EPM installer for all 38 packages.
- The patch phase is about 200 s on every run. That time is spent in CI's own `--patch` step (273 patches applied twice as dry runs, the Vietnamese overlays, and generating the 6 HST icon themes). The wrapper runs that step unchanged so it matches CI.

## Equivalence with CI
- The batch1 CI run 43272674650 was still in progress when I finished, so I compared against main's CI deb in `/data/hst-agents/build-cache/43164714228/` (same 1.0.1).
- **Control fields:** Package, Version (`1:1.0.1-1`) and Depends are identical. Installed-Size differs by +84 KiB.
- **File list:** 6341 files locally vs 6340 in CI. The only extra file is `hst-vietnamese-tools/python/hst_office/open_in_hst_pdf.py`, which batch2 adds.
- **File sizes:** 52 files differ, mostly ribbon `.ui` and `.xcu` files. Only 3 binaries differ: `libmergedlo.so` (+40 KB), `libxmlsecurity.so` and `libEngine12.so`. All three are code that batch2 changes. Every other binary has exactly the same size.
- **Toolchain:** `libmergedlo.so` from both builds has the same compiler string (`Ubuntu clang version 20.1.8 …`) and the same glibc floor (GLIBC_2.35).
- Once 43272674650 finishes, compare its deb file list with a local batch1 build (`sudo scripts/linux/local-build.sh rc/1.0.2-batch1`, which is incremental from batch2).

## Process and cleanup
- Nothing is still running: no `hst-local-build-*` scope, no wrapper process, and no mounts under the chroot. The test worktree and the test output from the incremental run were removed.
- The old tree under `/home/office` was only read and was not modified.

## Concerns
- **Host `/dev/null` is broken:** it is owned by `hstbuild:ubuntu` with mode `crw-r--r--` (since 17 Sep), so non-root processes cannot write to it. I did not change it; the chroot uses its own `/dev`. Fixing it is a host decision: `chown root:root /dev/null && chmod 666 /dev/null`.
- **Differences from CI** that don't change what gets compiled: a chroot instead of a docker container, ccache in CC/CXX, `PARALLELISM`, and the `check-coexistence.sh` step is not run.
- ccache hit rate is still low (about 10–14%) because this was the first full build. Later rebuilds will benefit.
- `scripts/linux/preflight-local.sh` reports that the actionlint binary is missing from this worktree. That is unrelated to this change; shellcheck passes.

## Unresolved questions
- Should the wrapper also run `check-coexistence.sh` (it installs the distribution's LibreOffice in a container on the host's docker)?
- Should the old `/home/office/upstream/libreoffice` tree (18 GB) be removed now that /data has a working tree? That is the owner's decision.

Status: DONE_WITH_CONCERNS
Summary: The local CI-equivalent build works. The batch2 .deb is in /data/hst-office-build/out/rc_1.0.2-batch2-cac9177cb5/ (full build 1 h 50 min with caps; one-patch incremental rebuild including packaging 17 min) and matches main's CI deb apart from the changes batch2 makes.
Concerns/Blockers: CI run 43272674650 has not finished, so the comparison is against main's CI deb 43164714228. Host /dev/null permissions are broken and I left them unchanged.
