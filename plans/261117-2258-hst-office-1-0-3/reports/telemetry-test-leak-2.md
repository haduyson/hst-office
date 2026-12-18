# Telemetry leak 2: coat-p11 dialog runs without the wrapper (20/11 19:30-20:05)

Read-only investigation (telemetry-leak-2). Nothing was deleted or changed. Counts only, no IPs or personal data.
Read paths are the same as in `telemetry-test-leak.md`: `ssh root@103.122.221.158`, then `docker exec hst-system-db-1 psql` with the container's own environment, plus the nginx log `/var/log/nginx/system.hasontech.vn.access.log` and `docker logs hst-system-api-1`. This server's public IP was held in a shell variable and compared there. It was never printed.

## 1. What the test offices report
- `inst-before` and `inst-after`, file `share/extensions/hst-vietnamese-tools/data/release.json`: `{"build": 10000, "release": "1.0.3"}`.
- **`update_test_mode` is absent, so it counts as false.** These are not test-stamped packages, so the test-URL environment variables are ignored.
- `program/versionrc`: Vendor HASON TECH, UpdateID HST_Office_26_en-US, buildid 680. It has no version field of its own.
- In nginx the HTTP User-Agent is `HSTOffice/1.0.3`.
- Wrapper timing in `/data/hst-agents/coat-p11`:
  - `tools/no-hst-telemetry.sh` was copied at 19:57:31, and `run.sh` was switched to it at 19:58:33.
  - So the "before" batch (about 19:33-19:40) and the first "after" batch (about 19:48-19:55) ran unwrapped.
  - The re-runs from 19:58 onward ran wrapped.

## 2. What was recorded

| Endpoint / table | Evidence for 19:30-20:05 | Attributable to this server? |
|---|---|---|
| GET banners.json / .sig / banner images (nginx) | From our IP, UA 1.0.3: 23 / 23 / 933 | yes, by IP |
| POST /hst-office/impressions (API log; nginx has `access_log off` here) | 22 POSTs (12:30-13:00Z: 6,3,1,1,4,2,4,1) | the API log only sees the proxy IP. The timing matches the two unwrapped batches. |
| `banner_impression_daily`, release 1.0.3, day 2026-11-20 | **5 rows, 78 impressions, 64 reports** in total since the 16:41 purge: hasontech 58/46, aios 9/8, echatbot 9/8, hst-seo 1/1, zalo-mini-app 1/1. There were 56 impression POSTs since the purge, 22 of them in this window. | yes (see below) |
| `error_reports` | 0 rows since 19:25; 0 rows for 1.0.3 in total; 0 error-report calls in the API log for the window | nothing recorded |
| update checks → `hst_office_update_check_daily`, `active_clients`, `active_windows`, `update_download/success_daily`, `download_daily` (1.0.3) | 0 rows each | the checks go to office.hasontech.vn (.239). The HOLD_VERSIONS filter keeps them out of the mirror. |
| `banner_click_daily` / `banner_click_platform_daily` | 1 click in the window (12:40Z, ai-de-lam). The day's totals are 37 clicks: windows 36, linux 1. | the tables have no version column, so this cannot be attributed. A dialog layout check does not click banners, so it is probably not a test click. |

- **Attribution:** no IP other than this server sent a `HSTOffice/1.0.3` request to system.hasontech.vn today (0 distinct other IPs).
  - So **all 78 post-purge 1.0.3 impressions come from this server.**
  - They cannot be split between coat-p11 and the other unwrapped harnesses. Our IP also fetched 1.0.3 feeds steadily from 16:41 to 19:29 (coat-p04/p05, print-speed-103), and about 40% of the POSTs fall in this window.
- I could not read the .239 update-check logs, because this server has no SSH route to .239. Whether these runs sent update checks there, and whether the filter also leaves them out of the `all` totals, is unverified. The mirror tables show 0 rows for 1.0.3.

## 3. Do existing filters cover it?
- Impressions (1.0.3): **covered.** The release-day purge in `plan.md` line 75 deletes all `release LIKE '1.0.3%'` rows. They do show on the dashboard until then.
- Update checks / active machines (1.0.3): **covered** by `.239 HOLD_VERSIONS=^1\.0\.3`. The mirror shows 0 rows.
- Error reports: nothing recorded, so nothing is needed.
- Banner clicks: **not covered** (no version column). The 1 click in the window is unattributable and probably not from the test.

## 4. Proposed purge (NOT executed; owner/S0 call)
Optional now; it is required anyway on release day.
1. Backup: `mkdir -m 700 /root/backup-hst-system/telemetry-103-2-<yymmdd-hhmm>/`, then:
   - `pg_dump --data-only --column-inserts -t 'banner_impression_daily'` → `stats-banner-impression-full.sql`;
   - `\copy (select * from banner_impression_daily where release like '1.0.3%') to '.../banner_impression_daily-1.0.3-rows.csv' csv header`.
   - Then copy the backup to `/data/hst-agents/telemetry-103/server-backup-<stamp>/`.
2. Purge in one transaction:
   ```sql
   BEGIN;
   DELETE FROM banner_impression_daily WHERE release LIKE '1.0.3%';   -- expect 5 rows today (more if harnesses keep posting)
   SELECT count(*) FROM banner_impression_daily WHERE release LIKE '1.0.3%';  -- expect 0
   SELECT release, count(*), sum(impressions) FROM banner_impression_daily WHERE release NOT LIKE '1.0.3%' GROUP BY 1;  -- compare with the pre-backup numbers
   COMMIT;
   ```
3. Do not touch the click tables or the update/active mirrors.

Better: since unwrapped 1.0.3 runs on this server keep adding rows, leave this purge to the release-day re-purge (after all harnesses use the wrapper) instead of purging twice.

Status: DONE_WITH_CONCERNS
Summary: coat-p11 offices report release 1.0.3 (build 10000), with no update_test_mode. Unwrapped runs (about 19:33-19:55) fetched the banner feed from this IP and match 22 impression POSTs. 1.0.3 impressions since the 16:41 purge total 5 rows / 78 impressions, all from this server's IP. Error reports: 0. Update-check mirrors for 1.0.3: 0 (HOLD_VERSIONS works). The impressions are covered by the planned release-day purge.
Concerns: (a) the 78 impressions are visible on the dashboard until the purge, and they mix coat-p11 with other unwrapped harnesses on this server; (b) 1 banner click in the window (linux total today: 1) cannot be attributed and is not covered by any filter; (c) unverified on .239: whether update checks from these runs were logged, and whether HOLD_VERSIONS also leaves them out of the `all` totals (no SSH route).
