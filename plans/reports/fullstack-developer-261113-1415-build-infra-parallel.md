# Parallel local build infrastructure: Linux slots, build queue, HST4/HST5 Windows pool (2026-11-13, Asia/Saigon)

## Outcome
- Branch `feat/build-infra-parallel` (worktree `/home/wt-build-infra`) is pushed. It started from `origin/rc/1.0.2-batch4`, with `feat/local-linux-build` and `feat/hst4-windows-build` merged in first. HEAD is `725098f` at the time of writing. No CI was dispatched, nothing was pushed to main, and quality.yml only runs on pushes to main.
- **Linux:** 4 build slots run on `/data/hst-build`. The old tree `/data/hst-office-build` became slot 1 by a rename, with its state kept. Slots 2–4 are warm copies of it: about 11–12 GB each, made in about 5 min each.
- **Admission controller:** start a build only if MemAvailable ≥ budget + 8 GB, total jobs ≤ 28 and `/data` free ≥ 17 GB.
  - `-j` is 20 when a slot runs alone and is shared out as other slots start or finish.
  - Each slot runs in a systemd scope with MemoryMax and MemorySwapMax=0, a proportional CPUQuota, nice 19 and idle I/O.
  - A global freeze guard comes on top of the per-slot guards.
- **Queue:** `scripts/build-queue.sh` with submit/status/wait/list/cancel. It dedupes by commit + platform + options and keeps the last 3 outputs per branch.
  - The dispatcher is the systemd unit `hst-build-queue` (Restart=on-failure, Nice=10). It runs from the frozen deploy `/data/hst-build/infra-current` and sends Windows jobs to the HST4/HST5 pool.
  - Other agents have been using it since about 15:30: 60+ jobs so far.
- **Windows:** HST4 has 1 slot and HST5 has 2.
  - HST5 was set up like HST4. The owner turned Smart App Control off, and I added a Prereqs step to `hst4-setup.ps1` that installs Chocolatey and Git.
  - Real limits are measured below.
- **Partial builds:** `--modules a,b` builds only those modules and produces a test-only patch overlay (a `.tar.gz` with `apply-build-overlay.sh` for an extracted `.deb`, or a `.zip` with `apply-build-overlay.ps1` for an MSI admin image). Applying it to an extracted reference `.deb` was verified.
- **Docs:** `docs/BUILD_MATRIX.md` gets two sections, "Hàng đợi build cục bộ (agent tự dùng)" and "Build cục bộ giống CI (Linux .deb): slot song song". `docs/CI.md` gets "Build Windows cục bộ trên HST4/HST5" plus "Nhiều máy, nhiều slot và hàng đợi". Both are in Vietnamese.
- **Tests:** `tests/unit/test_build_slots.py` and `tests/unit/test_build_queue.py`, 35 tests. They cover:
  - water-filling, budgets, the memory/disk/job gates, shrink/grow, freezing the youngest slot, swap baseline, free-slot with lock and exclude;
  - submit, dedupe, validation, cancel, wait, retention;
  - dispatcher priority/FIFO per platform, start failure, cancel, infra requeue (twice, then failed) versus real build errors, and Windows jobs per host.
  - shellcheck is clean, and every `.ps1` parses on Windows PowerShell 5.1 (on HST4).

## How agents use it
```bash
scripts/build-queue.sh submit --platform linux|windows --ref <branch|sha> [--priority N] [--no-package] [--modules sc,sw]   # -> job id
scripts/build-queue.sh wait <id>      # prints /data/hst-build-queue/out/<id>/HSTOffice_*.deb|.msi (or the overlay); else log tail, exit 1
scripts/build-queue.sh status <id> | list [--all] | cancel <id>
```
- The commit is pinned at submit time.
- Dedupe: an identical job that is queued, running, or done with its output still present gives back the same id.
- Order: priority from -100 to 100 (higher first), then FIFO, strictly within each platform.
- Logs are in `/data/hst-build-queue/logs/<id>.log`. Failed Windows jobs include the tail of make's log.
- Infrastructure failures are requeued automatically, at most 2 times (`infra_retries`). These are a script changed under a job, a busy slot, mount or chroot problems, a runner exiting without a status, start errors, a vanished task, and network/SSH/SSL errors. Real make errors are not retried.
- Deploying infra: `sudo scripts/linux/build-infra-deploy.sh <commit>` creates a new `infra-<sha>` worktree, switches the symlink atomically, restarts the dispatcher (running builds keep their version) and prunes versions no process uses.
  - Windows tools are copied to a host only while no build runs there.
  - `local-build.sh` is parsed as a whole (a `{ … exit; }` group).

## Linux slots and budgets
| Item | Value |
|---|---|
| Layout | `/data/hst-build/{chroot (base, read-only via overlayfs per slot), ccache (shared, max 30G), external-tarballs, out, locks, slots/1..4}` |
| Canonical in-chroot paths | `/data/hst-office-build/{src,checkout,ccache,logs}` in every slot. Trees can be copied between slots without rebuilding, and ccache is shared. |
| `/data/hst-office-build` | Compatibility directory: `src` → slot 1, used by other agents' header syntax checks. `ccache` is a plain file, so an old `local-build.sh` fails instead of creating a new tree. |
| Budget | `clamp(4 + 0.4·jobs, 6, 12)` GB → scope MemoryMax (MemoryHigh 90%), CPUQuota = jobs × 100% |
| Admission | MemAvailable − (reserved but unused) ≥ budget + 8 GB; jobs ≤ 28; `/data` ≥ 17 GB. The reservation is released when make ends; packaging is light. |
| Module jobs in the queue | capped at `-j6` (6.4 GB), so three fit on the ~28 GB that is usually free |
| Guards | Global: MemAvailable < 6 GB or swap growth > 1 GB freezes the youngest slot. Per slot (kept from before): thaw at 8 GB; a second pause or a swap pause restarts at half the jobs; a scope OOM retries at half the jobs; one heavy link at a time; stop below 5 GB of disk. |

## Measured (Linux)
- **Demo 1, three module jobs submitted at 15:02:03** (rc/1.0.2-batch4, sc / sw / sd):
  - All ran at once on slots 1–3, each `-j6` with 6.4 GB.
  - Job totals: 433 s, 224 s and 411 s. Patch phases took 192–404 s in parallel; make took 151 s, 27 s and 5 s.
  - Their make phases overlapped only partly.
- **Demo 2, three jobs at 15:16:47** (feat/sheets-convert-to-number, sc / sc,sw / sc,sd):
  - At 15:20:06 all three were admitted together: 18 jobs and 3 × 6.4 GB.
  - MemAvailable never went below 27 GB.
  - Totals were 210 s, 234 s and 216 s, with make taking 37–52 s.
- **Full incremental `.deb` through the queue** (rc/1.0.2-batch4 on slot 1):
  - It started alone at `-j20` with 12 GB.
  - When a second full build arrived it was admitted at `-j14`, and slot 1 restarted its make at `-j14` / 9.6 GB 8 s later.
  - Totals: 1223 s (patch 141, make 896, package 79) and 1011 s (patch 171, make 737, package 101).
- **Real limit:** the server has 47 GB of RAM, swap is full (16/16 GB) and other services use about 20 GB. That leaves about 24–29 GB MemAvailable, so only **1–2 full builds** run at the same time. The controller held further full builds back correctly (log: "memory: 15.5 GiB effectively available, need 9.6 + 8"). Three small module jobs do fit.
- **Disk:** after 4 slots `/data` had 73 GB free (the clone reserve is ≥ 15 + ccache growth + 5 GB). It is now **36 GB**, because other agents' copies in `/data/hst-agents` grew to 37+ GB. For example `large-open-ship` is a 20 GB copy of slot 1's tree. I reported this to the coordinator. The root disk is untouched by this work.
- `/data/hst-upstream/libreoffice` (18 GB) is still referenced through `/home/office/upstream/libreoffice` and was left alone. The slots don't need it; only the tarball cache under `/home/office/upstream/cache` is used. Deleting it would free 18 GB once nothing references it (owner's decision).

## Windows pool
| Host | Slots | Why |
|---|---|---|
| HST4 (28 threads, 32 GB) | 1 (`D:\hst-build`) | Tree about 40 GB (lo 33 + stage 3.5 + pristine 3.5). D: has about 37 GB free. C: has varied between 10 and 56 GB for outside reasons. Owner workload holds about 15 GB of RAM. |
| HST5 (E5-2680 v4, 28 threads, 32 GB) | 2 (`D:\hst-build`, `D:\hst-build-s2`) | D: 130 GB: two trees (~80 GB) leave ~37 GB. A full `-j28` build peaks at ~21 GB commit (8 GB of that is baseline). A second build on the host gets `-j14`. A third slot would push D: below 15 GB, or need C: plus ~30 GB of RAM. |

- **Jobs per build:** `-Jobs` = slot threads / (builds already running on that host + 1). Pinned tarballs are shared from `D:\hst-build\dl`.
- **HST4 incremental MSI through the queue** (rc/1.0.2-batch4): 18 min = tree 332 s + configure 66 s + make/MSI 666 s, plus about 1 min to pull the MSI back. Output: `/data/hst-build-queue/out/q261113-150312-68d2/HSTOffice_1.0.1_Win_x86-64_en-US_vi.msi` (sha256 `d386cf85…`, `sha256sum -c` OK).
- **HST5 first full build:** tree 1223 s, fetch 631 s, configure 122 s, make 4831 s (80.5 min), then a failure in MSI packaging (see the HST5 section).
- **HST5 incremental MSI after the ACL fix** (fix/error-report-9, queue job q261113-181532-b4be): 1392 s at `-j14` while HST5-2 was building at the same time. Tree 478 s, configure 103 s, make/MSI 789 s. The MSI is 234 MB and `sha256sum -c` is OK. HST5 packaging is confirmed fixed.
- **Concurrent:** HST4, HST5-1 and HST5-2 have been building at the same time since 17:57. With two builds on HST5, the peak observed was 15.1 GB commit (12.8 GB used); HST5-2's first full build was still running at report time.

## HST5 setup (owner-approved scope)
- **Smart App Control:** the owner switched SAC off at 14:33; my own attempt was blocked by the permission system and I reported it. I verified an unsigned test exe runs (exit 7) and logged that in `C:\hst-test\hst5-sac-change.txt`.
- **Toolchain:** `hst4-setup.ps1 -Step All` installed it. The new Prereqs step installs Chocolatey (its install.ps1 checked with Authenticode) and Git. The rest matches HST4 exactly: VS BT 17.14.37906.3, MSVC 14.44.35207, clang-cl 19.1.5, SDK 10.0.26100, .NET 4.8.1, Cygwin, NASM 3.02, pkgconfiglite, Python 3.12.10 + Pillow, and Defender exclusions for `D:\hst-build` and `D:\cygwin64`.
- **Tarballs:** HST5's NuGet Python fails the HTTPS check on the tarball downloads (`CERTIFICATE_VERIFY_FAILED`). I pushed the pinned tarballs (sha256 matches the lock) instead of changing the certificate store.
- **MSI packaging:** it failed on HST5 with `expand.exe 0x80070005` while unpacking VC merge modules into Cygwin `/tmp`.
  - I reproduced it in an S4U task. The cause: the directory is owned by the build user and gives Administrators no access; Windows 11 build 26200 behaves differently from 22631.
  - Fix: the new `TmpAcl` setup step grants Administrators and SYSTEM inherited full control on `D:\cygwin64\tmp`. It is applied on HST5 and the reproduction then passes.
  - The affected citations job was requeued (q261113-181135-cd84).
- **Autologon:** kiemtra's password is not available to me, so I did not configure it and sent the owner-run Sysinternals Autologon steps instead. The owner set it up and rebooted at 17:45.

## Incidents fixed along the way
- **Live edits:** my in-place edit of `local-build.sh` in the worktree hit running jobs. Job 2e45 ran its package phase twice, and the coordinator's q…f393 failed with a syntax error.
  - Fixed by frozen versioned deploys, parsing the script as a whole, and automatic infra requeue.
  - The job that started from the worktree was given back its exact bytes in place.
- **Windows status parsing:** status replies with raw control characters (from `ConvertTo-Json` in PowerShell 5.1) were unparseable; they now parse with `strict=False`.
- **Slot probe:** the probe for root `D:\hst-build` matched `D:\hst-build-s2`, which kept HST5-1 idle. It now matches `<root>\tasks\` exactly.
- **Pulled file modes:** scp gave MSI files odd modes; they are now set to 644.

## Files (worktree `/home/wt-build-infra`)
- New:
  - `scripts/linux/build-slots.py`, `build-slots-setup.sh`, `build-infra-deploy.sh`, `hst-build-queue.service`;
  - `scripts/build-queue.py`, `build-queue-dispatcher.py`, `build-queue.sh`;
  - `scripts/windows/hst-queue-remote.ps1`, `hst4-make-targets.sh`;
  - `scripts/overlay/apply-build-overlay.{sh,ps1}`;
  - `tests/unit/test_build_{slots,queue}.py`.
- Changed: `scripts/linux/local-build.sh`, `scripts/windows/hst4-build.ps1`, `hst4-setup.ps1`, `docs/BUILD_MATRIX.md`, `docs/CI.md`.
- Host changes:
  - dev server: `/etc/systemd/system/hst-build-queue.service`;
  - HST5: tools under `D:\hst-build`, Chocolatey, Git, Defender exclusions, the ACL on `D:\cygwin64\tmp`.

## Unresolved questions
1. Should `/data/hst-upstream/libreoffice` (18 GB) be deleted? The slots don't use it, but `/home/office/upstream/libreoffice` still links to it.
2. Other agents' full-tree copies under `/data/hst-agents` (37+ GB, growing) are now the main disk risk. Should there be a rule to read `/data/hst-office-build/src/lo` instead?
3. Windows tool updates wait until a host is idle. A continuously busy host keeps older tools; current HST5 tools are 82fc2a37, and the machine-level ACL fix is already applied there. Is a "drain host" command wanted?
4. HST5's NuGet Python lacks the CA chain for the tarball host. Only a tarball change would need a download, and the workaround is to push the files. Should the certificate store be fixed (security setting, owner's decision)?
5. `trial-build.sh`'s 3-day budget stop runs `taskkill /IM make.exe` machine-wide. With 2 slots per host that would also kill the other slot's build. It is only reached after 3 days and it is CI's script, so I left it unchanged.

Status: DONE_WITH_CONCERNS
Summary: Four admission-controlled Linux slots, a self-service build queue (systemd dispatcher, dedupe, retention, priorities, infra requeue, test-only module overlays) and a three-slot Windows pool (HST4 ×1, HST5 ×2) are live and in use by agents. The Linux 3-job and HST4 Windows demos passed with measured budgets.
Concerns/Blockers: Server RAM only allows 1–2 concurrent full Linux builds. /data free is down to 36 GB because of other agents' tree copies. HST5 tool updates wait for an idle host. The HST5-2 first full build was still running at report time.

## Follow-up (18:45–19:15): coordinator decisions applied
Deployed version: `infra-694013695812` (commit 6940136), via `build-infra-deploy.sh`. Running builds kept their own version.
1. **`/data/hst-upstream/libreoffice`** is kept, as decided. To revisit after 1.0.2.
2. **Agent rule for build trees** is now in `docs/BUILD_MATRIX.md` (agent usage section):
   - read `/data/hst-office-build/src/lo`, never copy full trees;
   - at most one private writable tree, only for unit tests that need it, deleted when the task ends.
   - A disk refusal by the admission controller now lists the 5 largest `/data/hst-agents` directories. The `du` result is cached for 10 min in `locks/agents-usage.json`. The list appears in the job's `wrapper.log` and in the dispatcher journal ("linux jobs held: …"). Unit-tested.
3. **`build-queue.sh drain <host> [--no-wait|--cancel]`:**
   - It stops scheduling new jobs on that Windows host, waits until the host is idle (no queue job running and no slot `build.lock` held), force-deploys the tools, then resumes.
   - HST4 drained at 18:58 and got tools ff0730d7.
   - The HST5 drain was cancelled because slot 2 is in its 1.5 h first build, which held a priority-60 job off idle slot 1. HST5 picks up the new tools at its next idle moment, or when drained again. Its running tools already have the machine-level ACL fix.
4. **Certificate store untouched.**
   - `hst4-setup.ps1 -Step Python` installs `certifi==2026.10.23` with `--require-hashes` (wheel and sdist sha256 from PyPI). It is installed on HST4 and HST5.
   - `hst4-build.ps1` sets `SSL_CERT_FILE` and `REQUESTS_CA_BUNDLE` to that bundle only while `fetch-sources.py` runs; it still verifies the lock's sha256.
   - Verified on HST5 with the build's Python: without the bundle the request fails with `CERTIFICATE_VERIFY_FAILED`; with it the mirror answers 206.
   - Pinned tarballs are now shared from `D:\hst-build\dl` for all slots.
5. **`trial-build.sh`** is unchanged. `docs/CI.md` notes that its 3-day stop runs `taskkill /IM make.exe|cl.exe|link.exe` machine-wide and would also stop the other slot's build.

Also found and fixed:
- HST5 slot 2's first build failed in configure: LibreOffice refuses to build when Defender scans the directory.
- `hst4-setup.ps1 -Step Defender -ExtraRoots D:\hst-build-s2` added the exclusion; it was applied on HST5 and is documented.
- This configure error is now an infra-failure pattern, so such jobs are requeued.
- Tests: 37 unit tests pass.

## Follow-up (20:08): .rpm and .AppImage in local Linux builds
Deployed as `infra-66f0ad1af3e8` (commit 66f0ad1).
- **Packaging:** `local-build.sh` `do_package()` runs `ci-build.sh --rpm-appimage` after `--package`, but only when the built ref's `ci-build.sh` has that flag.
  - The check is `grep -- '--rpm-appimage)'` on the checkout's copy. Checked on real branches: `feat/linux-rpm-appimage` → .deb + .rpm + .AppImage; `rc/1.0.2-batch4` → .deb only.
  - The output gets `SHA256SUMS` and exactly the `.deb`/`.rpm`/`.AppImage` files it lists, verified with `sha256sum -c`.
  - The queue now collects `.rpm` and `.AppImage` as outputs.
- **Chroot:**
  - `rpm` and `file` are added to the base chroot's package list (`update_base`). This does not trigger a rebuild, because the deps marker is unchanged; the shared chroot was not rebuilt.
  - Until the next rebuild, `--rpm-appimage` installs them itself into the slot's overlay layer, which leaves the base untouched.
- **Tests:** new `tests/unit/test_local_build_packages.py` (flag detection, copying only what SHA256SUMS lists, .deb-only refs, checksum mismatch, unexpected names) and a queue output test. 42 unit tests pass.

## Follow-up (22:16): test mode in the queue (live)
Deployed as `infra-1faaac1c1a7a` (commit 1faaac1; the test mode itself is ad0991f).
- **Usage:**
  - `scripts/build-queue.sh submit --platform linux --ref <branch> --test 'CppunitTest_sc_ucalc CppunitTest_xmlsecurity_signing'`
  - `wait <id>` prints PASS/FAIL per target plus the tail of each failing log; it exits 3 when any test failed and 0 when all passed.
  - `compare <baseline-id> <branch-id>` shows the results side by side and marks REGRESSION (exit 3) or fixed.
- **What a test job does:**
  - It builds the ref incrementally in a slot (no package), then runs each target with `make <target>` inside the slot chroot.
  - Each target gets the build's own environment (HST_VERSION_*, HST_REPO_ROOT, ccache), its own systemd scope and the admission/guard logic.
  - Accepted targets: `CppunitTest_*`, `PythonTest_*`, `<module>.check|unitcheck|slowcheck|subsequentcheck`. UITests are refused because they need a display.
- **Results:**
  - `out/<id>/test-results.json` and `out/<id>/test-logs/<target>.log`, also stored in the job as `test_results`.
  - A failing test leaves the job `done`; a failing build makes it `failed`.
- **Queue behaviour:**
  - Dedupe applies to the same commit with the same test list.
  - Retention now groups jobs per platform + branch + kind (package, overlay, test), so test runs never evict a branch's packages.
  - Admission waits are logged once per reason kind, then every 5 minutes.
- **Verified end to end** (q261113-213944-25f2, rc/1.0.2-batch4, slot 3):
  - incremental build: 17 min, while sharing the server with three other builds;
  - `CppunitTest_tools_test`: PASS in 267 s;
  - a misspelled target: FAIL ("No rule to make target") in 113 s;
  - `wait` exited 3 with both lines and the failing tail.
- **Tests:** 50 unit tests pass (new: target validation, key/dedupe, wait exit codes, compare, retention per kind, dispatcher command and result reading, local-build.sh option validation).
- **Docs:** `docs/BUILD_MATRIX.md` has a new subsection "`--test`: chạy test LibreOffice trong slot", and the agent rule now says to run CppunitTests with `submit --test` instead of a private tree.

## Follow-up (13/11 23:00 – 14/11 00:10): stale Windows translations, release check, HST5 reboot
- **Root cause:** LibreOffice's make never rebuilds `.mo`, `registry_vi.xcd` or `XcuResTarget/*/vi` when a `.po` changes (documented in `docs/SHARED_BUILD_SLOTS.md`). `hst4-tree.sh` passed each ref's merged `.po` into `lo\` but invalidated nothing, so every incremental Windows MSI shipped the catalogues of its slot's first full build:
  - HST4: from 01:44;
  - HST5-1: from 16:16;
  - HST5-2: from 19:14.
  - On HST4's tree the new checker found 7 stale catalogues: sw/sc/sd ribbon labels, missing cui and sfx strings, avmedia, wpt.
  - Linux was unaffected: `local-build.sh`'s invalidation works, and all slots are fresh (34 catalogues each).
- **Fix:**
  - `hst4-tree.sh`, and `local-build.sh` as a safety net, drop a language's `.mo`/registry/XcuRes files whenever one of its `.po` is newer than its oldest `.mo`.
  - New `scripts/l10n/check-mo-fresh.py` compiles each vi `.po` like gbuild (`msguniq | msgfmt`) and compares every entry with the `.mo` in instdir. It runs:
    - in `hst4-build.ps1` after make, before the MSI is collected;
    - in `local-build.sh` before packaging;
    - in CI: `desktop-windows.yml`, and `desktop-linux.yml` through `ci-build.sh --check-translations`. A stale catalogue fails the job. Workflow checks pass; the steps have not run on GitHub yet.
  - Verified on Windows: the first post-fix builds on HST4 and on HST5-1/-2 report "34 vi catalogues checked, 0 stale". The new ribbon MSI (q261113-230512-acc6, 4b8c211) has `sw.mo` at 5650 entries and contains "Tiện ích Việt".
- **Affected and invalidated:** 28 queue MSIs. That is every Windows queue MSI built before the fix except q261113-184234-3f10 (HST5-2's first build). New `build-queue.sh invalidate <id> --reason`: the job is marked failed, its files are kept, and a resubmit builds fresh.
  - Also affected: the MSIs built directly with hst4-build.ps1 in HST4 `D:\hst-build\out` after batch2.
- **Released installers:**
  - 1.0.1's MSI on the website is byte-identical to the GitHub release asset, which was built by CI on a fresh runner. Checked against 1.0.1 (15b5bea)'s rebuilt vi `.po`: 32 catalogues, 0 stale. Control: the stale feb7924 queue MSI shows 19 stale.
  - No 1.0.0 Windows MSI was ever published.
- **Other changes:**
  - `drain --hold` keeps a host idle after deploying (maintenance).
  - "extracting MergeModule.CABinet failed" is now an infra failure (requeue). The underlying HST5 problem was the ACL issue already fixed with `-Step TmpAcl`.
  - The slot-root Defender exclusion step is unchanged.
- **HST5 reboot:**
  - Sequence: drained with hold, both running builds finished and passed the check, rebooted at 00:05:49 with `shutdown /r` (logged in `C:\hst-test\hst5-reboots.txt`), back at 00:06:34.
  - kiemtra auto-logged on to the console (Active); AutoAdminLogon=1 with no plaintext DefaultPassword.
  - Synthetic-input test in the console session: foreground explorer (no NVDisplay dialog); SendKeys into Notepad was read back via the clipboard: INPUT OK.
  - HST5 resumed and took a ribbon job.
- **Tests:** 81 unit tests pass (including test_check_workflows).
