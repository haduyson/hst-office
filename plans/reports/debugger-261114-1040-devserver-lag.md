# DevServer lag — 2026-11-14 10:35–10:50 (+07)

Read-only investigation. Nothing was killed, reniced or cancelled.

## Verdict

The lag comes from the CPU, and an agent is causing it on purpose. A CPU-contention repro in `/data/hst-agents/pdf-load` runs `load.sh 30`. That script starts **30 busy-loop bash processes at nice 0** on this 32-core machine. With them running, CPU sat at 86% user, 10% sys and 0% idle at 10:48. Load average was 44–46, and CPU pressure (PSI some avg10) was 30%. The repro was started by the main Claude session (PID 380646, session 9b7a3a59) through `draw-loop.sh 10 30`. It kills the loops only after 10 Draw runs. Run 1 took about 4 minutes, so the loops should stop around 11:20–11:25. If runs hang, each one can take up to 900 s, which pushes the worst case to about 13:00.

The local Linux build runs alongside it (queue job `q261114-103628-628c`, slot 1, `make -j20`). That build is capped at nice 19 with idle I/O, CPUQuota 2000% and 12 GiB, so it barely competes with interactive work. It does get starved by the nice-0 loops, so it will finish later. The build alone gave load 10–18 and about 80% idle at 10:35, which is not laggy.

Memory is a secondary factor and not acute. Swap is 100% full (16 GiB). However, MemAvailable is 28 GiB and swap in/out is about 0 pages/s (`vmstat` si/so = 0, `sar -W` < 1.5/s), and memory PSI is 0. The swapped pages are cold: Docker services account for about 10 GiB RSS and several GiB of swap, and long-lived Claude sessions account for about 6.8 GiB RSS. No OOM events were logged in the last 3 days.

Disk I/O is idle (sda/sdb %util < 1%). Disk space is tight: `/` has 20 GB free (90% used) and `/data` has 26 GB free. That leaves 9 GB above the queue's 17 GB floor. `/data/hst-build-queue/out` holds 23 GB in 103 job folders.

## Timeline (sar, 10-min averages)

| Time | %user | %nice | %idle | load1 | What was running |
|---|---|---|---|---|---|
| 09:30–09:40 | 10–12 | 5–9 | 70 | 8 | Build in slot 1 (09:27–09:48) |
| 09:50 | 27 | 13 | 50 | 51 | `load.sh` created 09:48; repro run r1 09:55; slot 2 build 09:44–10:04 |
| 10:00 | **76** | 4 | **15** | 29 | Repro runs r2/r3 with loops, plus slot 2 build |
| 10:10–10:20 | 52–55 | 2–9 | 32–34 | 29 | Repro runs c1/c2, plus slot 1 build from 10:15 |
| 10:30 | 15 | 5 | 70 | 10 | No loops |
| 10:42–now | 86 | 5 | **0** | 44–46 | `draw-loop.sh 10 30` → `load.sh 30`, plus build q…628c |

The high **%user** is the key evidence. All queue builds run at nice 19 and show up as %nice. The heavy un-niced CPU therefore comes from the loops, not from the builds.

## Top consumers right now

- **30 × `bash ./load.sh 30`** (PIDs 2008550–2008580, parent 2008547, cwd `/data/hst-agents/pdf-load`): 72–97% CPU each, about 25 cores in total, nice 0. Owner: the main Claude session's pdf-load repro.
- **Build `q261114-103628-628c`** (`local-build.sh` PID 1912438, scope `hst-local-build-s1-20261114-103637-1`): nice 19, `-j20`, 3.4 GiB. It is legitimate.
- **Office harnesses**: two runs are active. One is the batch5 smoke on `:151` (`soffice.bin` 1823866, 460 MB). The other is the banner run (`soffice.bin` 1923371, 420 MB). Both are legitimate.
- **Docker services** (96 containers: chatedu, chatbiz, echatbotv2, erp-dev, …): about 10.4 GiB RSS. Each uses little CPU, but they hold most of the swap.
- **Claude/Codex agents**: 11 `claude` processes use about 6.8 GiB. The main session, PID 380646, alone uses 1.9 GiB RSS plus 0.3 GiB swap and is about 20% CPU. There are 6 `codex` processes.

## Stale or orphan candidates (not touched)

| PID | Command | Age | RSS | Likely owner | Why stale | Suggested action / risk |
|---|---|---|---|---|---|---|
| 1782370 (+ zombie 1782591) | `oosplash --headless … pipe,name=hstdiag2` from scratchpad `o4/lo-full` | 15.8 d | 2 MB | Old pipe-diag session | Parent is init and its `soffice.bin` child is defunct | Kill 1782370, which also reaps the zombie. Low risk. |
| 34329 | `Xvfb :210` | 11.6 h | 79 MB | Unknown agent | Parent is init and no harness references `:210` | Kill. Low risk; confirm no agent uses `:210`. |
| 1518496 | `Xvfb :164` (`pdf-load/xvfb164.pid`) | 23 min | 169 MB | pdf-load repro | The g1/g2 runs that used it ended 10:31–10:35; parent is init | Kill after the pdf-load agent finishes. Low risk. |
| 2931685, 3223988 (+ 22 chrome children) | `agent-browser` daemons with headless Chrome 152 | 10.8 d | about 280 MB total | Old browser-automation sessions | Parent is init, idle for 10 days | Kill both trees. Low risk; a browser task would relaunch them. |
| 2957547, 4060798 | `codex` zombies under codex app-server 6096 | 29 d / 23 h | 0 | Codex daemon | Never reaped | Harmless. They clear when the app-server restarts. |

These are not stale and should be left alone: `Xvfb :163` (in use by the current draw-loop), `:151` (batch5 smoke), `:171` and `:236` (children of the live main session), the build scope, and the soffice runs.

## Recommendations

1. **Immediate, owner's call.** Ask the main session to stop or shorten the CPU-contention repro. Stopping it means `xargs kill < /data/hst-agents/pdf-load/load.pids`, then stopping `draw-loop.sh` (PID 2008546). Risk: this ends that agent's experiment, so let the agent decide. A gentler option is to renice the loops to 19 (`renice 19 $(cat load.pids)`). Renicing keeps contention on the build but frees interactive response, although the repro may then no longer reproduce its race.
2. **Process fix for future repros.** CPU-load generators should be started at nice 19 or inside a `systemd-run --scope -p CPUQuota=…` cgroup. They should also set a hard deadline (`timeout`) on `load.sh` itself, so the loops can't outlive a killed driver. Today the loops are killed only on the driver's happy path, so a crashed driver would leave 30 orphaned spinners.
3. **Low-risk cleanup.** Clean up the orphans listed above (about 0.5 GB RSS). This is cosmetic for CPU, but it shrinks swap and Xvfb clutter.
4. **Memory before the RAM upgrade.** Swap is fully used by cold Docker and agent pages. That is not the cause today, but there is zero swap headroom. If one tool spikes, it will hit the OOM killer directly; builds set `oom_score_adj=500` and `MemorySwapMax=0`. Options: restart idle multi-week Claude sessions (several date from 35 days ago), stop unneeded dev containers, or add swap until the RAM arrives.
5. **Disk.** Prune old `/data/hst-build-queue/out` artifacts (23 GB). That keeps `/data` comfortably above the 17 GB queue floor, which currently has 9 GB of margin.
6. **Monitoring.** Alert on non-nice CPU above 80% for 5 minutes. Also flag processes whose names match `while :` or `load.sh` running longer than 30 minutes.

## Unresolved questions

- The owner of `Xvfb :210` (PID 34329) could not be determined. Its environment shows no client.
- Whether the pdf-load agent still needs the full 10 runs is the main session's call.
