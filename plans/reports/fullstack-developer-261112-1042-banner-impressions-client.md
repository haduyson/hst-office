# Banner impressions: client (HST Office 1.0.2)

Branch `feat/banner-impressions` (worktree `/home/wt-banner-imp`), pushed to origin, not merged.
Commits: `8a5ba1b` feat(banners) data layer and tests, `359cd82` feat(ribbon) widget patch, `fa99f2d` docs(banners).

## Status

DONE_WITH_CONCERNS. One expected unit test failure: `test_patch_series_complete.test_every_patch_file_is_applied`.
It fails because the new patch file is not in `series` yet, which you asked me not to change.

**Line to append to `patches/libreoffice/series`** (at the end; it only touches `HstRibbonBanner.{hxx,cxx}`, which no later patch changes):

```
hst-ribbon-banner-impressions.patch
```

## What changed

| File | Change |
|---|---|
| `python/hst_office/banner_impressions.py` (new, 144 lines) | `Counter`: keeps counts in memory, merges them into `hst-banners/impressions.json` at most every 60 s (on the caller's worker thread) and on `flush()`. Includes `prune`/`merge`/`load`/`save`. Limits: 7 days (today−6…today+1), 24 ids/day, 5000/id/day. Atomic write under a kernel lock `impressions.lock`. A failed write keeps the counts pending. |
| `python/hst_office/banner_impressions_report.py` (new) | `body()` builds the schema v1 body (≤ 8 KiB, oldest days dropped first). Also `may_send`/`should_send`, `after_response`, and `report()`. |
| `banner_feed.py` | New kwargs `impressions_allowed` (callable, default never) and `poster` (for tests). `shown(id)` counts a display. `_refresh` calls `_report_impressions()` right after `claim_attempt` succeeds and before the manifest fetch, so it shares the feed's stamp and lock. |
| `banner_uno.py` | `execute` handles `Shown` (counts it and returns `""`). `feed_for_context` reads `SendInstallId` through `update_config.settings`; an unreadable setting means no counting. It passes `lambda: update_install_id.current(sending) is True` and registers an `XTerminateListener` that flushes on exit. |
| `banner_fetch.py` / `banner_http.py` | `post_status`: one JSON POST through the same private helper, 5 s deadline, same proxy and `User-Agent: HSTOffice/<release>`, `Content-Type: application/json`. No redirects; an HTTP error status counts as an answer. |
| `banner_urls.py` | `IMPRESSIONS_URL`. |
| `banner_store.py` | `publication_lock(root, name="publish.lock")` now takes a lock file name; existing behaviour is unchanged. |
| `patches/libreoffice/hst-ribbon-banner-impressions.patch` (new) | Widget timer and `ShownThread` (below). |
| `docs/BANNERS.md` | Removed "telemetry" / "There is no display telemetry". New section "Display counting" (definition, local file, exact request, answer table, when nothing is sent, how to stop). Updated the cache, runtime, widget and integration sections. |
| `docs/PRIVACY.md` | Summary sentence lists the display counts. The SendInstallId "Tắt" bullet says unticking also stops banner counts. The Banner bullet is rewritten: feed, click link, display definition, what is sent and when, how to turn it off. |
| `tests/unit/banner_payload_fixtures.py` | Stub for `com.sun.star.frame`. |
| Tests (new) | `test_banner_impressions.py` (12), `test_banner_impressions_report.py` (19), `test_banner_impressions_transport.py` (7). |

No website or user-help pages were touched.

## Impression definition as implemented

- **New card:** when the widget's `DeliverHdl` sets a card whose id differs from the last card change (`maShownId`), it starts a 1 s main-thread timer.
- **In view:** `maImage` is decoded, `IsReallyVisible()` is true, and the `WorkWindow` is not `IsMinimized()`.
- **When it counts:** the card must be in view at both the start and the end of the second. If it is not, the timer re-checks every second while the control is visible. A hidden slot (`Place` with an empty rect) stops the timer; it restarts when the slot is placed again.
- **One count per card change:** `maShownId` survives `Reset()`. Rescaling, the wide/compact switch and a one-item rotation redeliver the same id, so they do not count again. A card replaced within the second is not counted. A, then B, then A counts three times.
- **Reporting:** `ShownThread` calls `BannerFeed.execute({Shown: id})`. The UI thread never calls Python, and nothing is posted back. `dispose` joins the last thread.

## How it was verified

- The full unit suite (`python3 -m unittest discover -s tests/unit`) ran 1215 tests with 1 failure, the expected series-completeness test. The baseline before my changes was 1177 OK.
- `check-workflows.py`, `check-doc-links.py` and `check-authored-lines.py` pass (0 files over 199 lines).
- After `build-extensions.py`, `check-extensions.py` and `--require-banner-key` both PASS, and the new modules are packaged.
- The widget sources were rebuilt by applying the series' banner hunks in order (banner, msvc-long, compact, slot-anchor). The patch applies to that state and reproduces my edited files.
- The edited `HstRibbonBanner.cxx` passes `g++ -std=c++20 -fsyntax-only -Wall -Wextra` against the configured tree's headers in `/home/office/upstream/libreoffice` (read-only). A full LibreOffice build and a GUI run were **not** done.
- No network was used in tests: the transports are stubbed, and the helper subprocess was checked only to refuse a non-HTTPS POST.

## Decisions within the spec

- **Report timing:** sent before the manifest fetch inside the claimed attempt. This way a failing feed request cannot skip the report.
- **No sending outside production:** nothing is sent from test-stamped packages or with a `FeedURL` testing override, so production stats stay clean. Those counts stay local and expire.
- **SendInstallId off:** stops counting as well as sending ("không đếm gì thêm"). It is read once per process; unticking applies at once through `update_install_id.current`, while ticking it again applies at the next start at the latest.
- **Network error, 429, 5xx, other statuses:** counts are kept. On 2xx or 400, only the sent amounts are subtracted, so displays counted during the request survive.
- **Final flush:** the terminate-listener write runs on the main thread at shutdown. It is one small atomic write; every other write happens off the UI thread.

## Open questions

1. Please append the series line above when integrating. Until then, `test_patch_series_complete` fails on this branch, as on earlier feature branches.
2. A Windows/macOS/Linux GUI check of the 1 s rule and the minimized case is still needed. `IsMinimized` depends on the backend reporting window state (Wayland may not).
3. Other docs still say "no telemetry" or "no network besides update check": `docs/RELEASE_CHECKLIST.md:26`, `docs/EXTENSION_CONTRACT.md:31`, the README "Không theo dõi cách dùng", and the `SendInstallId` row of `docs/UPDATE_ADMIN.md` (an admin lock now also stops display counts). They were outside the requested scope, so I left them. Should they be updated?
4. The server must accept `release` values with a `-beta.N` suffix, which beta builds would send. Test-stamped packages never send.
