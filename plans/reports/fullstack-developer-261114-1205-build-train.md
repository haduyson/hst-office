# Build queue step 1 (retention, submit rules) and step 2 (build train): live (14/11/2026, Asia/Saigon)

Plan: [planner-261114-1200-build-batching.md](planner-261114-1200-build-batching.md), steps 1 and 2, as approved by the owner.

## Outcome
- **Step 1 deployed 12:27** as `infra-a63aca37`. The first retention pass deleted 124 outputs and **freed 13.21 GiB**:
  41 cancelled, 18 failed, 25 invalidated, 30 merged into batch5, and 10 beyond the 2-per-branch limit.
  - `/data` went from 16 to 29 GiB free. Linux builds had been held at the 17 GiB admission floor ("disk: 15.9 GiB free").
  - `out/` went from 27 to 14 GiB. It was 15 GiB and `/data` had 26 GiB free at 13:20, after new builds.
- **Step 2 deployed 12:41** (`infra-42d0a986`). Review fixes were deployed at 12:52 (`infra-2aa9cfb1`, current).
- **The live train passed.** `train/1.0.2-001` = `rc/1.0.2-batch5@ae6b228e52` + `feat/ribbon-adaptive`, `fix/pdf-toolbar-balance` and `fix/page-setup-dialog`. It went from merge to both builds done in 34 min:
  - Linux job q261114-124306-d1bc: .deb, .rpm and .AppImage.
  - Windows job q261114-124306-f143: MSI.
  - In the series the 6 new patches were appended in merge order; vi-overrides was merged as a union.
  - All 3 branches now report `passed`.
- **No drain, and no running job was touched.** The dispatcher restarts left running builds alone (KillMode=process), and the Windows tools did not change.
- Branch `feat/build-train` is pushed, and `/home/wt-build-infra` was fast-forwarded to 2aa9cfb1. Commits: a63aca37 (step 1), 42d0a986 (train) and 2aa9cfb1 (review fixes).
- **Incident:** I first edited the live worktree `/home/wt-build-infra`. For a few minutes direct CLI calls failed with an ImportError (the dispatcher was not affected). I restored it right after the coordinator flagged it. All development has been in `/home/wt-build-infra-dev` since then.

## Step 1 rules
- **Retention** (runs after each finished job and every 10 min; `build-queue.sh retention [--dry-run]` runs it now and prints the space freed):
  - keep the newest 2 outputs per platform + branch + kind, and the newest 3 train builds;
  - failed, cancelled and invalidated outputs go after 6 h;
  - builds of commits already merged into `integration_branch` go after 12 h; for `rc/*` and train builds only the count rule applies;
  - never deleted: pinned jobs (`pin <id> --reason`, `unpin <id>`), active jobs, jobs an active train uses, train results of candidates and confirmation builds.
  - I set live `config.json` `retention_per_branch` from 3 to 2.
- **Superseding:** a submit of a newer commit cancels the queued job of the same branch + platform + kind and records `superseded_by`. It never cancels a running job, a bare-sha submit, a train job or a confirmation build.
- **Tests/docs-only refusal:** a commit is refused (exit 2) when its diff against the branch's last build that still has output, or without one its merge base with batch5, only touches `tests/`, `docs/`, `plans/` or `*.md`. The message names the build to use instead. `--force --integrator` overrides. When git cannot tell, the submit is allowed.
- **Priority cap:** above 50 is capped to 50 with a notice. The integrator is a ref matching `rc/1.0.2-batch*` or a submit with `--integrator`.

## Step 2: build train
- **Commands:**
  - `train add <branch> [--platform linux|windows|both]`
  - `train remove`
  - `train status [<branch>|<train>] [--json]`
  - `train wait <branch>` (exit 0 passed and prints outputs, 1 ejected/failed, 2 timeout)
  - `train start --integrator`
- **When a train starts:** at 4 ready branches, when the oldest has waited 90 min, or when a carry-over from a failed train is waiting. One train is active at a time, bisect halves included.
- **How it is built:**
  - origin batch5 + the branch tips, merged in a private clone at `/data/hst-build-queue/train/repo`.
  - series and vi-overrides use the `merge=union` driver, then are de-duplicated: series keeps the first line, vi-overrides keeps the row merged last, which matches the integrator's rule.
  - A branch whose patches touch the same LibreOffice file as an already chosen branch waits for the next train.
  - A merge conflict with batch5 ejects the branch with no build. A conflict with another member moves it to the next train.
  - Merges use a fixed identity, dates and messages, so they are deterministic.
  - The train is pushed only as a new `refs/heads/train/*`. Pushing over an existing train branch is refused, and there is no force push anywhere.
  - Then one Linux and one Windows job at priority 70.
  - `train/*` branches older than 2 days whose builds are over are deleted from origin. Only branches the queue created are deleted.
- **Attribution:**
  1. `does not apply: X.patch` → the branch that owns that patch;
  2. compile errors, gla11y FATAL lines or `make ***` naming a LibreOffice file → the branch whose patches touch it;
  3. a one-branch train → that branch;
  4. otherwise bisect by halves, rebuilding only the failing platforms, for at most 2 rounds. If several branches remain, all of them are ejected.
  - Ejected branches get a confirmation build at priority 40 on the same commit. The other branches ride the next train at once.
  - Cancelled jobs and infra failures are retried without blame (3 attempts).
  - If batch5 itself fails at the same commit, nobody is blamed and trains hold until batch5 moves.
  - If both halves pass alone but the whole train fails, the branches are flagged as an interaction rather than passed.
- **State:** `train/branches.json` and `train/trains/NNN.json` with members, sha, jobs, results, attribution and events. The dispatcher log has `train train/1.0.2-NNN: ...` lines.
- **Rollback:** `"train_enabled": false` in `config.json`, or `build-infra-deploy.sh <older commit>`.

## Review (code-reviewer subagent) and fixes
- Confirmed safe: running jobs are never touched, only train refs are pushed or deleted with no force, and restarts create no duplicate jobs.
- Fixed in 2aa9cfb1, each with a test:
  - candidates are saved before the train record, and each change checks the candidate still belongs to that train, so a redo after a crash changes nothing twice;
  - a reconcile pass returns candidates left in a finished train;
  - attempts are counted only for cancelled or infra-failed trains;
  - a broken base holds trains;
  - interaction failures are not reported as passed;
  - one bad branch no longer blocks train starts;
  - train results and confirmation builds are protected from retention;
  - git errors are scrubbed of credentials;
  - confirmation builds are never superseded;
  - a forced start is kept until a train is saved;
  - malformed records are skipped.
- Accepted as a known limit: `train add|remove` can wait a few tens of seconds while the dispatcher merges or pushes (documented).

## Tests
- New test files:
  - `test_build_queue_rules.py` (8)
  - `test_build_queue_rules_cli.py` (2, real entry point and scratch git origin)
  - `test_build_train.py` (10: rules, real-format error lines from gcc, MSVC and gla11y, union merge, determinism, push/delete guards)
  - `test_build_train_flow.py` (13: pass, patch attribution with carry-over, 2-round bisect, interaction, retries, conflicts, broken base hold, crash redo, confirmation not superseded, unrelated history, removal, deleting branches after 2 days)
  - `test_build_train_cli.py` (1, end to end through `dispatch --once`)
- Results:
  - all queue tests: 65 OK on the final commit;
  - full `tests/unit` discover: 1491 OK, 10 skipped (run before the review fixes; the changed modules' tests are green after them);
  - doc links OK.
- No deliberately broken patch was run live, to save build time. That path is covered by the flow tests.

## Files (worktree `/home/wt-build-infra-dev`, branch `feat/build-train`)
- New: `scripts/build_infra/queue_git.py`, `queue_retention.py`, `queue_train.py`, `queue_train_git.py`, `queue_train_store.py`, `queue_train_ops.py`, `queue_train_tick.py`, `queue_train_judge.py`, `queue_train_cli.py`; `tests/unit/build_train_fixtures.py` and the 5 test files above.
- Changed: `queue_store.py` (config defaults; `HST_QUEUE_REPO`), `queue_rules.py`, `queue_ops.py`, `queue_cli.py`, `queue_core.py`, `dispatch_loop.py`, `tests/unit/build_queue_fixtures.py`, `test_build_queue.py`, `test_build_queue_tests.py`, `docs/BUILD_MATRIX.md` (rules + section "Build train").
- In total 25 files, +2432/−39.
- Host: `/data/hst-build-queue/config.json` `retention_per_branch` 3→2; new state directory `/data/hst-build-queue/train/` (clone about 63 MB).

## Unresolved questions
1. `integration_branch` is fixed in config (`rc/1.0.2-batch5`). When the integrator moves to batch6, `config.json` must be updated. Should it instead follow the highest `rc/1.0.2-batch*` automatically?
2. The integrator identity is the honour flag `--integrator`, which is not an authorization check. Is that enough, or should it be restricted to particular users?
3. Live `train/1.0.2-001` is green on 3 branches. The integrator could fast-forward a batch to it; since it is the same sha, there is no rebuild.

Status: DONE
Summary: Step 1 (retention of failed/merged outputs, superseding, tests/docs-only refusal, priority cap) is live and freed 13.2 GiB. Step 2 (build train with deterministic merges, safe push/delete and attribution with 2-round bisect) is live, and the first real train passed on Linux and Windows.

## Follow-up (16:10): disk pressure and the Windows overlay collect failure
Deployed as `infra-a75fc8c7`; `/home/wt-build-infra` was fast-forwarded to it.

**Disk:**
- Cause: `retention --dry-run` showed 0 because every one of the 57 queue outputs (16.6 GiB) was a `done` job that the rules keep on purpose: 2 per branch, the 12 h grace for merged branches, and pins.
- Fix: retention has a disk-pressure mode. When `/data` is below `retention_pressure_free_gib` (22 GiB, just above the 17 GiB admission floor), it keeps only the newest output per group and drops the grace periods. Pins, active jobs and train results stay protected.
- Output directories without a job record are now removed after 6 h.
- Result: the first pass freed **9.07 GiB** (56 outputs). `/data` went from 14.4 to 25 GiB free, and the held job q261114-144828-442a started.

**Windows overlay:**
- Cause: not a leftover directory. `Export-Overlay` wrote the list file `FILES` next to the `files\` directory. NTFS is case-insensitive, so both are the same path, and every Windows `--modules` job would fail; q261114-150830-9714 was the first ever.
- Fix: the list is now `FILES.txt` (apply-build-overlay.ps1 reads it), and each run stages in its own `tmp\overlay-<pid>`.
- Both scripts parse with 0 errors on HST5. The stale `D:\hst-build\tmp\HSTOffice-overlay-a6b119f4c5-...` directory was removed. The console was not touched.
- The hosts get the new tools when idle (or by drain).
- Job 9714 needs a resubmit.

**Not deleted, owner's decision:**
- `/data/hst-agents` directories that were not modified in the last 2 h and that no process uses: sheets-formula 4.5 G, large-open-ship 3.9 G, hsto7 2.4 G, engine-version 1.9 G, docx-perf 1.7 G, hsto9 1.4 G, build-cache 1.3 G (about 17 G in total). hsto6 (7.9 G) is still in use.
- `/data/hst-build/out` holds 1.4 G of manual `local-build.sh` outputs from 13/11 (batch2–4, citations, convert-to-number).

## Follow-up (18:00–19:45): VM103 remote Linux build host, disk-shortage classification, HST5 checks
Deployed as `infra-e3d2bd2f` (branches feat/build-infra-fixes and feat/build-train merged); `/home/wt-build-infra` was fast-forwarded to it.

**VM103** (Ubuntu 24.04, 16 cores, 31 GiB, 96 GB disk; DHCP address 192.168.1.166):
- **Access:** I verified the host key against the brief and pinned it in `/data/hst-build-queue/known_hosts-vm103`. The permission system refused the one-time sshpass step, so the owner installed the dedicated key `/root/.ssh/hst-vm103_ed25519` himself; the coordinator deleted the password file.
- **Code:**
  - `dispatch_remote_linux.py`, `remote_host.py` and `dispatch_linux_pool.py`: dev-server slots first, then the hosts listed in `linux_remote_hosts`.
  - `remote-build-host-setup.sh` and `remote-build-host-seed.sh`.
  - `local-build.sh`: optional `HST_LOCAL_SLICE`; docker is only needed to create a base chroot; branding and `check-mo-fresh.py` now run inside the chroot (857f78e1); nested-slice cgroup paths are handled.
- **Anti-hang measures:**
  - `hst-build.slice` caps all builds together: MemoryMax 22G, no swap, 12-core CPUQuota, IOWeight 10.
  - Make jobs are capped at 12 in total.
  - Each job runs as a transient unit with nice 10, idle I/O and OOMScoreAdjust 500.
  - earlyoom prefers to kill compilers and linkers and avoids sshd; sshd and journald have OOMScoreAdjust -1000.
  - Builds stop below 15 GiB free disk.
  - Every SSH call is bounded (10 s connect timeout, keep-alives, a hard timeout).
  - A host that does not answer for 300 s goes offline, and its jobs are requeued with avoid_hosts. Leftover units are stopped when it comes back. Jobs longer than 6 h are stopped and requeued.
- **Incident:** I enabled VM103 before verifying it, and 5 jobs failed within seconds. The cause: branding ran on the host's Python, which has no Pillow there. I took VM103 out of the pool and requeued the jobs for the dev server. The fix runs those steps inside the chroot.
- **Verification**, batch5 cf9b7fc0:
  - VM103: 1326 s (patch 357, configure 50, make 588, package 325); peak of the build slice 9.4 GiB; MemAvailable never below 28.3 GiB; disk 57 GB free.
  - Dev-server reference q261114-183412-80db: 3327 s.
  - The .deb file lists are identical (6516 entries; same permissions and Installed-Size). Only the entry timestamps differ, inside 20 icon-theme zips; their members and CRCs are identical.
  - The branding render in the CI image (Pillow 9.0.1) is byte-identical to the host-Python render (Pillow 10.2.0): 11 of 11 files.
- **Live since 19:38.** First job: q261114-192309-453c (fix/recovery-session-end, --modules sal) done in 173 s, with the overlay copied back.
- **Not yet observed:** a train leg running on VM103 (train-008's Linux leg went to a free local slot).

**Disk shortage counts as infra** (1dcf9b1e):
- "X: has N GiB free, below M GiB" and Linux disk-stop are now requeued, and the build train treats them as an error with no blame.
- No job goes to a Windows slot with less than 15 GiB free.
- Below 25 GiB the dispatcher warns in the journal, in alerts.log and above `list`.
- New read-only `build-queue.sh disk-report`.
- Train 005 had gone into bisect because of infra failures. Its halves ended as errors with no blame, no branch was ejected, and all 5 branches rode train-008.

**hst5:D:\hst-build-s2 is not corrupted:**
- Nothing interrupted the slot between c01f and dc28.
- In dc28's MSI only mergedlo.dll was rebuilt; the Calc DLLs are byte-for-byte c01f's.
- The crash most likely comes from the ToolBox code change itself.

**Open:**
- VM103 needs a static IP or a DHCP reservation (MAC bc:24:11:e5:38:fa).
- Both Windows D: drives are below 25 GiB.
- The two VM103 slots running at the same time have not yet been observed live.

## Follow-up (15/11 00:00–03:00): HST3 joins the Windows pool, HST1 test-only, all Linux builds on VM103
- **Linux on VM103 only** (14/11 22:26): `linux_local_enabled=false` (infra-94ad6298). Running local jobs finished. Queued Linux jobs show "waiting for vm103 (N/2 slots busy | OFFLINE)" in `list`. VM103 prunes old slot logs and stale queue files after each job.
- **HST3 (U2U-SEO3)** is in `windows_slots` with jobs 24 (infra-54b91d4f).
  - **Setup:** `hst4-setup.ps1` (steps Prereqs, VisualStudio, Cygwin, TmpAcl, Tools, Python) took 11 min. Its Report output is identical to HST4's: VS BT 17.14.37906.3, MSVC 14.44.35207, clang-cl 19.1.5, SDK 10.0.26100, .NET 4.8.1, Cygwin 3.6.12, NASM 3.02, Python 3.12.10.
  - **Defender:** a single exclusion, D:\hst-build. It is needed because LibreOffice's configure writes the EICAR test string into the trees, and Defender's real-time protection removes it. I did not run an EICAR probe myself, because it would trigger an RMM alert. Cygwin was not excluded.
  - **First full build (-j24):** 9114 s in total (tarballs 1119, tree 1549, configure 105, fetch 535, make + MSI 5777). Peak commit 21.1 GiB; free RAM never below 13.4 GiB; D: at 50.1 GiB free afterwards, C: at 29 GiB.
  - **Verification:** its MSI of 9a3e6e8687 has the same 5743 files as HST4's build q261114-215105-78ab, and 5756 rows in the MSI File table. All differences are build metadata:
    - zip containers: identical members and CRCs;
    - PE files: a median of 15 differing bytes; mergedlo, etonyek and wpftwriterlo additionally differ in MSVC's per-build anonymous-namespace names;
    - gallery: the same entries in another order;
    - security3.fdb: 5 header bytes.
- **HST1 stays test-only.** A slot needs about 44.6 GiB (measured on HST4: 43.5 for the tree + 1.1 for Cygwin), and D: has only 46.6 GiB free. Its VS is an older 17.14.36705 on C:, which has 20.5 GiB free. I installed nothing on HST1 and did not touch the USB token or the Admin profile.
- **All Windows slots now use jobs = threads − 4 (24)**, in config and in the code default.

## Bổ sung (15/11 05:00–05:50): lỗi push sang VM103 của chân Linux train 014–016 và cảnh báo overlayfs
Đã triển khai `infra-d3725646` (commit d3725646); `/home/wt-build-infra` đã fast-forward.

**Lỗi "remote unpack failed: eof before pack header was fully read"**
- Nguyên nhân: commit của train được tạo trong clone riêng của train (`/data/hst-build-queue/train/repo`) rồi push lên origin. Khi gửi job sang VM103, dispatcher push commit từ repo của hàng đợi (`/home/office/.git`, qua worktree triển khai). Job của train là job nội bộ nên không có bước `git fetch`, vì vậy repo này chưa có commit đó.
- Khi đó `pack-objects` phía máy dev chết vì thiếu object, VM103 nhận luồng rỗng và báo "eof before pack header". Thông báo `fatal:` của phía máy dev bị cắt mất, vì lỗi chỉ giữ 300 ký tự cuối của stderr.
- Bằng chứng: `/home/office` chỉ có `origin/train/1.0.2-014`, `-015` và `-016` lúc 05:39 (reflog), tức là sau cả ba lần hỏng (04:06, 04:36, 04:59). Lúc 05:44 chân Linux của train-017 hỏng y hệt, rồi chạy được 22 giây sau, khi một lần fetch khác đã kéo commit về.
- Phía VM103 không có vấn đề: 56 GB trống, không có thư mục `incoming-*` hay `tmp_objdir` sót lại, không có OOM; push bằng tay sau đó vẫn chạy được.
- Cách sửa: trước khi push, runner kiểm tra commit có trong repo hàng đợi chưa; nếu chưa thì `git fetch origin` (và nếu cần thì fetch đúng sha); nếu vẫn thiếu thì báo lỗi rõ ràng. Thông báo lỗi giữ cả phần đầu stderr, nơi có dòng `fatal:` của git. Đã có test chạy git thật.

**Cảnh báo overlayfs "upperdir/workdir is in-use by another mount"**
- Hai slot không dùng chung upper/work: inode khác nhau, mỗi slot có thư mục riêng.
- Nguyên nhân thật: overlay của slot được mount dưới `/`, là mount shared (mặc định của systemd). Lúc mount, overlay lan sang namespace riêng của các dịch vụ (fwupd, udevd, resolved, networkd, logind, polkit, timesyncd, ModemManager, earlyoom). `--make-private` chạy sau khi mount nên đã muộn; lúc gỡ mount ở host, bản sao trong các namespace đó vẫn còn và giữ upper/work của slot. Lần mount sau của chính slot đó vì thế bị cảnh báo.
- Trên VM103 có 45 mount như vậy, riêng fwupd giữ 37. Máy dev cũng bị (56 cảnh báo), nhưng máy dev không còn build Linux.
- Cách sửa trong `local-build.sh`: bind-mount riêng tư điểm mount của slot trước, rồi mới mount overlay lên trên, nên không còn gì lan ra ngoài. `umount_tree` gỡ cả hai lớp mount chồng nhau.
- Đã thử thật trên máy dev bằng thư mục tạm và một namespace kiểu dịch vụ: cách cũ làm overlay hiện trong namespace đó, cách mới thì không.
- Trên VM103 đã gỡ 45 bản sao cũ bằng `nsenter … umount -l`, chỉ trong namespace của các dịch vụ, nên build đang chạy ở slot 1 không bị ảnh hưởng. Hiện còn 0 bản sao.
- Trên máy dev, các bản sao cũ nằm cả trong tiến trình của agent khác (node, uvicorn, celery), nên tôi không đụng tới. Slot Linux của máy dev không còn được dùng.

**Train:** không sửa tay trạng thái train nào. Train 014, 015 và 016 kết thúc ở trạng thái error, không quy lỗi; các nhánh được chuyển sang train-017. Chân Linux của train-017 đang build trên vm103:2. Chân Linux của train kế tiếp sẽ được theo dõi để xác nhận nó chạy được ngay lần đầu.
- **Xác nhận lúc 06:13:** train-018 (feat/sheets-lambda, feat/ribbon-tooltips, fix/error-report-14) tự bắt đầu, không ai sửa tay. Log dispatcher ghi "vm103: fetched b81267a65a64 from origin before pushing it", và chân Linux q261115-061331-f48c bắt đầu trên vm103:2 ngay lần đầu, lúc 06:13:36.

## Bổ sung (15/11 14:30–14:56): chân Linux của train 027 hỏng "exit 1" trên vm103:1
Đã triển khai `infra-2846db97` (commit 2846db97); `/home/wt-build-infra` đã fast-forward.

**Nguyên nhân thật: không phải OOM, cũng không phải do đổi -j.**
- 06:44:11 UTC: đổi share từ -j6 lên -j12. Scope make cũ được dừng gọn (SIGCONT rồi SIGTERM) đúng lúc nó đang đóng gói .deb (`epm`, `dpkg-deb`). Make mới chạy -j12 trong scope có MemoryMax 9011M vẫn chạy tiếp, hoàn tất lúc 06:53. Không có sự kiện OOM nào.
- 06:45:06: unattended-upgrades bắt đầu nâng khoảng 150 gói (libc6, systemd, perl, ...). Lúc 06:45:11, needrestart **khởi động lại** hai unit job của hàng đợi đang chạy (`hstq-…ff59` ở slot 1 và `hstq-…5689` ở slot 2).
- Unit tạm thời khi bị restart sẽ chạy lại đúng lệnh cũ. Lần chạy thứ hai của `local-build.sh` thoát ngay với exit 1. Lệnh của unit ghi log bằng `>`, nên log bị ghi đè và dispatcher không thấy dòng lỗi nào. Make cũ thì chạy mồ côi tới 06:53.
- Hệ quả: job bị coi là lỗi build thật. Train 027 bị chia đôi, hai nửa 028 và 029 đều đạt, nên quy tắc "tương tác" đánh `ejected` oan cho fix/extension-heap-corruption và feat/ribbon-adaptive.

**Đã sửa:**
- Lệnh của unit job trên máy từ xa chỉ chạy một lần. Nếu unit bị restart, nó ghi thêm dòng `dispatcher: the job unit was restarted on the build host …` (lỗi hạ tầng), nên job được xếp lại hàng đợi và train không phán xét nó. Log chỉ ghi nối thêm, không ghi đè. Đã có test chạy bash thật hai lần.
- `local-build.sh`: sau khi giữ khoá slot, dừng mọi scope make còn sót của chính slot đó, để make mồ côi không ghi vào cây mà job mới đang dùng. Áp dụng cho mọi máy build.
- VM103: thêm `/etc/needrestart/conf.d/hst-build.conf`, để needrestart không bao giờ restart `hstq-*` hay `hst-local-build-*`. Đã thêm vào `remote-build-host-setup.sh`. Hiện không còn scope mồ côi, và khoá của cả hai slot đều trống.
- Hai nhánh bị loại oan đã được đưa lại hàng chờ bằng lệnh thường `build-queue.sh train add` (không sửa tay trạng thái train). Cả ba nhánh của train 027 giờ đang `ready` cho train kế tiếp.

**Đề xuất cho chủ dự án:** unattended-upgrades vẫn tự cài cập nhật bảo mật trên VM103 trong giờ build. Rule needrestart đã chặn việc restart job, nhưng nếu muốn máy build ổn định hơn thì có thể cho cập nhật chạy theo lịch, vào lúc rảnh. Việc này cần chủ dự án quyết định.
