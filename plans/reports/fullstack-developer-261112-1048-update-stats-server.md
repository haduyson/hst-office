# Update stats on system.hasontech.vn (Thống kê sử dụng)

Branch `feat/update-stats`, commit `65ece6e`, pushed to origin. Not merged, not deployed.

## Changes
- `apps/api/hst_system/integrations/hst_office/download_source_contract.py` (new): SourceError, VIETNAM, MAX_ROWS, PLATFORMS, CLIENT_PLATFORMS, VERSION moved here so download_stats and update_stats share them without import cycle; download_stats re-exports the same names.
- `update_stats.py` (new): models `hst_office_update_download_daily` (day, from_version, version, platform[file key], downloads) and `hst_office_update_success_daily` (... platform[client key], machines); strict optional parse of `updateDownloads` / `updates` (exact field set, version regex incl. "unknown", platform whitelist, int 0..1e9, max 20000 rows, no future day, no duplicates); apply replaces days present per key, absent key keeps data; totals by range (total, byPath from→to, byPlatform, byDay); Telegram lines.
- `download_stats.py`: parse/apply/sync wired; status stores `updateKeys` (keys present in last OK pull) so UI can tell "not published" from "published but empty". Telegram 08:00 per coordinator: heading "Thống kê sử dụng HST Office ngày …", "Lượt tải mới: N", "Tải bản cập nhật trong ứng dụng: N" (when key published or day has data), "Cập nhật thành công: N máy" (only when that day has rows); link text "Mở trang Thống kê sử dụng".
- `router_downloads.py`: response adds `updates: {downloads, success}` each `{published, total, byPath, byPlatform, byDay}`, same range as downloads.
- `migrations/versions/0010_hst_office_update_daily.py`: additive, two tables; downgrade drops them.
- Web: `pages/downloads/update-stats-card.tsx` (new) + `downloads-page.tsx`: order Lượt tải mới → Lượt cập nhật → Máy đang dùng; two numbers; per-part day chart, from→to bar list ("unknown" shown "Không rõ"), platform donut; "Nguồn chưa công bố số liệu cập nhật" when neither key published; "Chưa có máy nào cập nhật được ghi nhận…" when `updates` exists but empty; "Cách tính và nguồn số liệu" rewritten in Vietnamese.
- README paragraph updated.
- Tests: `apps/api/tests/test_update_stats.py` (new; with/without keys, 21 invalid cases, per-key day replacement, bad pull keeps data, range totals today/7d/all/custom, live-shape fixture with empty `updates`, Telegram lines); `test_download_stats.py` Telegram labels updated.

## Verification
- pytest full suite: 294 passed (own throwaway Postgres on 127.0.0.1:55442, removed after).
- Alembic upgrade head → 0010, downgrade 0009, upgrade again on fresh DB; autogenerate compare shows no drift for new tables.
- `npm run build` (hst-check source + tsc + vite): pass.
- `scripts/run-e2e.sh`: 10 passed. E2E env has no pulled stats, so the new card with data was not rendered in a browser; covered by typecheck + API tests only.

## Deploy steps (for S0, not done)
1. Fix migration chain at merge: banner-impressions branch also likely adds `0010`. Renumber one (e.g. this to `0011`, `down_revision` = banner's) so heads are linear.
2. Merge to main, build image, `scripts/deploy.sh` (restarts api, publisher, downloads); alembic upgrade head runs as usual.
3. Check: page shows three sections; next pull (≤15 min) sets `updateKeys`; Telegram next 08:00 shows the new lines.

## Incident to note
First `run-e2e.sh` attempt hit a name conflict with another session's running `hst-system-e2e-db` container; the script's EXIT trap then ran `docker rm -f hst-system-e2e-db` and removed that other session's container (script design: trap set before `docker run`). The other run may have failed around 10:56; it was later restarted by its owner. Suggest hardening the script (only remove the container it created) in a separate change. I waited for ports to free before re-running.

## Unresolved questions
- None blocking. Optional: browser-check the card once real data is in staging/prod.
