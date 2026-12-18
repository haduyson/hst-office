# Telemetry leak from 1.0.3 test launches (telemetry-103, 20/11 ~16:40-16:50)

Owner approval: 20/11 ~16:45, "đồng ý cả 2".

## Task 1: stop the leak

### Test PCs (hosts file: `0.0.0.0` and `::` for system.hasontech.vn, then DNS flushed)
Route: `remote.py <host> ps`. `kiemtra` over SSH has an elevated admin token, so no password or Admin login was needed. Console lock not taken (no GUI). HST1's USB token was not touched.

| PC | Hosts backup | Resolve-DnsName | TCP 443 | HTTPS | Status |
|---|---|---|---|---|---|
| HST1 | `C:\hst-test\hosts.bak-261120-1642` | `::`, `0.0.0.0` | False | name not resolved | DONE, re-checked |
| HST4 | `C:\hst-test\hosts.bak-261120-1642` | `::`, `0.0.0.0` | False | name not resolved | DONE, re-checked |
| HST5 | `C:\hst-test\hosts.bak-261120-1642` | `::`, `0.0.0.0` | False | name not resolved | DONE, re-checked |

HST3: the owner approved it later (S0, 20/11). It is DONE 20/11 16:55 (S0: apply + verify, backup C:\hst-test\hosts.bak-261120-1655)

### VM103 (build/test VM, 192.168.1.166)
- The slot instdirs ship the `hst-vietnamese-tools` extension, including the banner code.
- Nothing in the build uses system.hasontech.vn at runtime. The URLs in `render-banners.py` are only strings, and the live-feed unit test is opt-in.
- Done: appended the same 2 lines to `/etc/hosts`. Backup: `/etc/hosts.bak-telemetry-103-261120-0944` (VM clock is UTC).
- Checked: `getent` returns 0.0.0.0, and curl to 443 gets connection refused.

### This server (Xvfb harnesses)
- The code has no switch for this. The test URL environment variables work only in packages stamped `update_test_mode`, and 1.0.3 test packages are not stamped. So the fix is in the harness.
- Wrapper `tests/runtime/no-hst-telemetry.sh`:
  - branch `test/no-telemetry-launch`, commit `2b1497ea`, pushed; worktree `/home/wt-telemetry-103`;
  - it runs the command in a private mount namespace whose `/etc/hosts` also maps system.hasontech.vn to 0.0.0.0 and ::;
  - it refuses to run the test if the name still resolves to anything else;
  - it needs root, because unprivileged user namespaces are blocked by AppArmor here. Drop to hstbuild inside with `runuser`.
- Verified as hstbuild inside the wrapper:
  - the name resolves only to `0.0.0.0` and `::`, and HTTPS gets connection refused;
  - office.hasontech.vn still returns 200, and loopback works.
- Outside the wrapper, the host still resolves 103.122.221.158, so the deploy route is unaffected.
- I did not run a full soffice end-to-end run inside the wrapper. The only proof is resolver-level: glibc `files` comes first in nsswitch.
- Added one rule to `/data/hst-agents/common-rules-103.md` (section "No telemetry from test launches").
- Caveat: harnesses that are already running were not started through the wrapper, so they can still post. Seen at 16:45: coat-p04, coat-p05 and print-speed-103. They belong to other agents and were left alone.

## Task 2: purge 1.0.3 stats on system.hasontech.vn
- Access: `ssh root@103.122.221.158`, then `docker compose exec db psql` with the container's own environment. No credentials were printed.
- Tables with a version field: `banner_impression_daily`, `hst_office_download_daily`, `hst_office_update_check_daily`, `hst_office_active_clients`, `hst_office_active_windows`, `hst_office_update_download_daily`, `hst_office_update_success_daily`, and `error_reports` (product_version).
- `banners.min/max_version` is configuration, not stats.

### Backup (taken before any delete)
- Server: `/root/backup-hst-system/telemetry-103-261120-1641/` (mode 700/600):
  - `stats-tables-full.sql`: data-only `pg_dump --column-inserts` of all 7 stats tables, in full;
  - `banner_impression_daily-1.0.3-rows.csv`: the 11 deleted rows.
- Local copy: `/data/hst-agents/telemetry-103/server-backup-261120-1641/` (same files; aggregates only, no personal data).

### Counts (rows; the total of the count column is in brackets)

| Table | 1.0.3* before | After | Other versions before = after | Action |
|---|---|---|---|---|
| banner_impression_daily | 11 (854 impressions, 806 reports) | **0** | 1.0.1: 21/9909, 1.0.2: 35/340311, unchanged | DELETED, one transaction, checked inside it |
| hst_office_download_daily | 0 | 0 | - | none needed |
| hst_office_update_download_daily (version / from_version) | 0 / 0 | 0 | - | none needed |
| hst_office_update_success_daily (version / from_version) | 0 / 0 | 0 | - | none needed |
| hst_office_update_check_daily | 6 (1.0.3: 4, beta.1: 1, beta.2: 1) | 6 | - | NOT deleted, see below |
| hst_office_active_clients | 10 (1.0.3: 4, beta.1: 3, beta.2: 3) | 10 | - | NOT deleted, see below |
| hst_office_active_windows | 78 (ip 34, install 34, noid 10) | 78 | - | NOT deleted, see below |
| error_reports | 0 (versions present: 1.0.0, 1.0.0-beta.5, 1.0.1, 1.0.2) | - | - | count only; nothing to ask the owner |

- Re-checked about 5 minutes after the delete: still 0 rows for 1.0.3 in banner_impression_daily.
- Caches and Telegram: the stats APIs compute live from the tables, and there is no impression cache. The Telegram 08:00 summary has no impression line. Nothing needed refreshing.

### Why the update-check, active-machine and active-window rows were not deleted
- These three tables are a mirror. Every pull from `https://office.hasontech.vn/stats/downloads.json` replaces them: whole days for checks and active30d, and the whole window set per kind. The pull is made by the `downloads` service, about every 15 minutes.
- The source is `/usr/local/lib/hst/hst-office-downloads.py` on 103.122.221.239, a cron job every 5 minutes that counts from the update-check logs of office.hasontech.vn. At 09:40Z the document still contained 1.0.3 rows:
  - updateChecks: 6;
  - active30d: 10;
  - activeWindows: 34;
  - installWindows: 34;
  - noIdWindows: 10.
- So a delete here would come back within about 15 minutes. These rows also come from update checks to **office.hasontech.vn**, which the system.hasontech.vn block does not stop.
- The `version="all"` / `platform="all"` total rows include the test machines too. They cannot be separated on this side.
- A durable fix has to go to the counter on .239, and it has two parts:
  - exclude unreleased versions (1.0.3*) and/or the test PCs' IPs;
  - the windows are recomputed from logs, so the totals correct themselves once the filter is in.
- This server has no SSH route to .239 (port 22 refused). Changes there go through the website session remote-5f.

## Concerns / for S0
1. Needs a handoff to remote-5f (owner call): filter 1.0.3* (or the test-PC IPs) in the .239 counter. Until then, the dashboard's "Máy đang dùng" (machines in use) count includes the test machines.
   - 1.0.3 `install` windows add up to 4700 across windows and platforms. That suggests every fresh test profile counts as a new install id.
2. Test launches still send update checks to office.hasontech.vn. Options:
   - (a) also block office.hasontech.vn on the test PCs and in the wrapper. This breaks update tests unless they use the local test server.
   - (b) filter on .239 by IP or version (preferred).
3. HST3 was approved later but is offline (no route to host or ARP at 16:50), so it is not blocked yet.
4. Harnesses already running (coat-p04/p05, print-speed-103) keep posting until they are restarted through the wrapper. More 1.0.3 impressions can arrive after the purge, so a final re-purge before release is advisable, using the same SQL and the same backup.

Status: DONE_WITH_CONCERNS
Summary: system.hasontech.vn is blocked on HST1/4/5 and VM103, and there is a pushed namespace wrapper for this server's harnesses plus a common-rules line. After a full backup, the 11 banner-impression rows for 1.0.3 were purged; error reports for 1.0.3: 0.
Concerns/Blockers: the update-check, active-machine and active-window rows for 1.0.3 (6/10/78) are mirrored from the .239 counter and would come back on the next pull, so they need a source-side filter via remote-5f. Update checks to office.hasontech.vn from test launches are still unblocked. HST3 is not blocked.
