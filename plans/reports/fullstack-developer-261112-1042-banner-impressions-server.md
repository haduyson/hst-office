# Banner impressions: server (system.hasontech.vn)

Status: DONE. Branch `feat/banner-impressions` (worktree `/home/wt-sys-banner-imp`), commit `d1cb445`, pushed to `origin` (https://github.com/hasontech/system.git). Not merged into main, not deployed.

## Changes

- `apps/api/hst_system/integrations/hst_office/impressions_intake.py` (new): `POST /hst-office/impressions` per contract v1.
  - 413 when the body exceeds 8192 bytes (checks Content-Length first, then the stream). 429 from an in-memory per-IP sliding window (20 per 60 s per worker; it backs up nginx). 400 `{"error":"invalid"}` for: a non-JSON Content-Type, invalid UTF-8 or JSON, duplicate JSON keys, `schemaVersion` not the integer 1 (booleans and strings rejected), `release` not SemVer or longer than 80 characters, `days` not 1 to 7 entries, a repeated day, a day that is not a real YYYY-MM-DD date or falls outside [today−30, today+1] in UTC+7, `counts` not 1 to 24 ids, an id not matching `[a-z0-9][a-z0-9-]{0,63}`, or a count that is not an integer from 1 to 5000.
  - Otherwise 204. Ids not in the catalog are dropped silently. The catalog is the slugs in `banner_links` (published) plus `banners` (draft).
  - A database error returns 503, so the client keeps its counts and resends. All responses are `Cache-Control: no-store`. IP is only held in limiter memory. No IP, machine id or User-Agent is stored.
- `models.py` adds the table `BannerImpressionDaily` / `banner_impression_daily`:
  - Primary key: `integration, slug, day, release`.
  - Columns: `impressions`, and `reports` (+1 for each accepted body that contains that banner and day).
- `migrations/versions/0010_banner_impression_daily.py`: additive only (`create_table`, nothing else); revises 0009.
- `main.py`: registers the router and the limiter on `app.state`.
- `router_clicks.py`: `GET /api/integrations/hst-office/clicks` adds `impressions` and `reports` to each item and a top-level `impressions` total, using the same period and range as the clicks.
- `deploy/nginx/system.hasontech.vn.conf`:
  - New zone `hst_system_impressions` (10r/m).
  - New `location = /hst-office/impressions`: non-POST returns 405, `client_max_body_size 8k`, `limit_req burst=20 nodelay` returning 429, `access_log off`, `error_log /dev/null crit` (so limit rejections don't log IPs), proxied through the existing snippet.
- Web:
  - New `apps/web/src/pages/banners/impressions-panel.tsx`: panel "Lượt hiển thị và tỉ lệ bấm" with a table of Banner / Lượt hiển thị / Lượt bấm / Tỉ lệ bấm (shows "—" when there are no impressions) / Số máy báo cáo, plus a Vietnamese note on how impressions are counted.
  - It is on the Thống kê tab and follows the existing period selector.
  - The header now also shows "· N lượt hiển thị", and the old "không đo lượt hiển thị" text is removed.
  - Types are in `click-period.tsx`.
- Tests: new `apps/api/tests/test_banner_impressions.py` (41 cases) covering aggregation, unknown ids, day bounds, 27 invalid bodies, edge limits, content type, 413, 429, limiter expiry, POST only, and the stats API. The E2E test in `apps/web/e2e/portal.spec.ts` now posts a report (including an unknown id) and checks that the table row reads `eChatbot 4 1 25% 1`.
- Docs: `README.md` (impressions paragraph; removed "App không gửi gì thêm"), `docs/deployment-guide.md` (how to roll out an nginx site change).

## Verification (local)

- pytest, full suite on Postgres 16: 305 passed.
- `npm run build` (hst-check source, tsc, vite): pass.
- `./scripts/run-e2e.sh`: 10 passed.
- Alembic: upgrade to head, downgrade to 0009, then upgrade again all succeed on a fresh database; autogenerate shows no diff for the new table.
- nginx: `nginx -t` passes on the site file in a scratch prefix. A live scratch instance returned 405 for GET, 413 for a 9000-byte body, and 429 after 21 requests; its access log stayed empty.

## Deploy steps (for whoever deploys; not done here)

1. Merge `feat/banner-impressions` after review. Take a `pg_dump` backup per the guide; the migration only creates a table.
2. Run `./scripts/deploy.sh` from the merged commit. The `migrate` service runs `alembic upgrade head`, which applies 0010. The web build is part of the image.
3. nginx:
   - Back up `/etc/nginx/sites-available/system.hasontech.vn`.
   - Copy `deploy/nginx/system.hasontech.vn.conf` over it.
   - Run `nginx -t`, then `systemctl reload nginx`.
   - Compare the HTTP codes of the shared sites before and after.
   - Until this is done, `/hst-office/impressions` returns 404 from the `^~ /hst-office/` catch-all, and 1.0.2 clients keep their counts.
4. Check:
   - `curl -s -o /dev/null -w '%{http_code}' -X POST -H 'Content-Type: application/json' -d '{"schemaVersion":1,"release":"1.0.2","days":[{"day":"<today>","counts":{"khong-co":1}}]}' https://system.hasontech.vn/hst-office/impressions` should return 204. The unknown id means no row is written.
   - A GET should return 405.
   - The Banner › Thống kê tab should show the new panel.

## Notes / deviations

- "Số máy báo cáo" over a multi-day range is summed per day (one machine reporting on 3 days counts as 3). The UI note says this. True distinct machines across a range can't be derived without a machine id, which the contract excludes.
- CTR divides clicks from all versions by impressions from 1.0.2+ only, so it can be inflated (even above 100%) until older versions fade out. The note calls it "chỉ để tham khảo".
- The impression day is the client machine's date; the click day is Vietnam time.
- Labels: the new table uses "Lượt bấm" / "Tỉ lệ bấm" as requested. The existing charts still say "Lượt click" (unchanged, because E2E depends on them).
- Offices behind one NAT IP: nginx allows a burst of 20, then 10 per minute. Any excess gets 429, and the client retries on its next daily cycle.

## Unresolved questions

- Should the Danh sách tab also get Lượt hiển thị / Tỉ lệ bấm columns? It is currently only on Thống kê.
- Should the existing "Lượt click" labels be renamed to "Lượt bấm" for consistency? This needs an E2E text update.
