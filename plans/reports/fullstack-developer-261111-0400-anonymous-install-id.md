# Anonymous install ID: implementation report

Branch `feat/anonymous-install-id`, commit `3476903`, in worktree `/home/wt-install-id` (based on origin/main `7dc1340`). Not pushed.

## Outcome

From 1.0.1, HST Office sends a random install ID with the manifest request of each update check. Users can turn it off in **Công cụ ▸ Tùy chọn ▸ HST Office ▸ Cập nhật**, and administrators can lock it. All unit tests pass (1079), `check-extensions` passes, and all 26 checks of the new Linux runtime check pass.

## What the server sees (for counting)

Only the manifest GET carries the ID. The `.sig` GET, the "Cập nhật ngay" flow, installer downloads and error reports do not.

```
GET /update/latest-2.json?i=95a37952-2f7d-4c04-a880-85cdb9713a25 HTTP/1.1
Host: office.hasontech.vn
User-Agent: HSTOffice/1.0.1 (Windows)          # (Windows|macOS|Linux|Other)
Accept: */*
Cache-Control: no-cache
```

- **Fallback manifest.** When `latest-2.json` cannot be fetched, the request is `GET /update/latest.json?i=<id>` instead.
- **ID format.** The ID is always a lowercase canonical UUID4, matching `^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$`. Any other value is never put in the URL.
- **Counting.** Machines in use = distinct `i` values in the access log over a period (for example 30 days). Group by the User-Agent to split by version and OS.
- **Requests without `i`** come from:
  - releases before 1.0.1;
  - users who unticked the box;
  - machines where the administrator locked it off;
  - profiles that cannot be written to (the ID is not sent if it cannot be stored, so such a profile is never counted again at each check).
- **Expected over-counting.** Each user profile has its own ID, and a reset profile gets a new one. Several users on one machine, or a profile reset, therefore count as several "machines".

## Files

- **Extension code** (`extensions/hst-vietnamese-tools/`):
  - `python/hst_office/update_install_id.py` (new): ID creation and validation, `feed_url`, `for_check`, and the per-session opt-out flag.
  - `update_fetch.py`: adds `?i=` to the manifest request only. Error messages are redacted and drop the chained cause; `ValueError` is now caught as a fetch error. The redirect and 64 KiB limits are unchanged.
  - `update_job.py`: both the start-up check and the menu check attach the ID on the main thread.
  - `update_config.py`: new settings `SendInstallId` (an admin key) and `InstallId`.
  - `update_logic.py`: docstring only.
  - `error_report_filter.py`: `scrub` replaces every UUID with `<ID>`. This filter feeds `diag_log` and error reports.
- **Options page:**
  - `update_options.py` (new, handler `org.hst.office.vi.OptionsUpdate`);
  - `dialogs/Update.xdl` (new);
  - `OptionsDialog.xcu` (new leaf "Cập nhật");
  - `hst_office_component.py` (registration).
- **Extension schema:** `update.xcs` gets `SendInstallId` (default true) and `InstallId` (default empty).
- **Core patch:** `patches/libreoffice/hst-update-install-id-config.patch` (new, appended at the end of `series`) adds `SendInstallId` to the core `HSTUpdate.xcs`.
- **Admin tooling:** `scripts/release/build-update-policy-oxt.py` gets a `--no-install-id` flag.
- **Docs:**
  - `docs/PRIVACY.md`, `docs/UPDATE_CHECK.md`, `docs/UPDATE_ADMIN.md`, `docs/releases/v1.0.1.md`, `README.md`, `docs/user-guide/facts.html`;
  - help pages `cap-nhat.html` (new section `#ma-may`), `bat-dau.html`, `meo-hay.html`, plus their copies under `website/.../huong-dan/`.
- **Tests:**
  - new: `tests/unit/test_update_install_id.py`, `test_update_install_id_request.py`, `test_update_options.py`, `install_id_support.py`, `tests/runtime/check-update-install-id.py`;
  - adjusted: `test_appearance_options.py` (new leaf label), `test_update_job.py` (stubs the ID), `tests/runtime/check-update-notify.py` (its fake static server ignores the query, as the real one does).

## Decisions

- **Why a core patch was needed.** configmgr reads `.xcd` files and the HKLM policy key before extension schemas are loaded, and drops data for components it does not know yet (`xcuparser.cxx`, "unknown component"). So `SendInstallId` set only in `update.xcs` could be locked only by a shared policy extension, HKCU, or the macOS profile. Putting it in the core `HSTUpdate` schema makes it lockable the same way as the other update settings.
- **The patch.** It touches only that `.xcs` and was applied on a fresh tree with `fresh-apply2.sh` (exit 0; 0 patches not already applied on recheck). The extension copy of `SendInstallId` stays as a fallback for cores without the patch. `update_config` reads the core first.
- **Unticking keeps the stored ID.** The stored ID is kept but not used, so ticking the box again does not count the machine twice.
- **A check already under way follows the latest choice.** The start-up check retries after 2 and 10 minutes using the request data captured at start. To honour "unticked means no ID", `update_install_id.set_sending` is consulted on each attempt, so an untick after the check began also drops the ID from its retries.
- **Where the box lives.** There was no Options page for update settings: AutoCheck lives in the update result dialog. So I added one HST page, "Cập nhật", containing only the requested checkbox, an explanatory note, and a lock note.

## Tests

- **Unit suite** (`python3 -m unittest discover -s tests/unit`): 1079 tests OK (6 skipped). The new tests cover:
  - ID format: UUID4 only, uuid1 rejected, no hardware read;
  - persistence: the ID is stored once, then reused;
  - opt-out: no ID is sent or created;
  - an ID that cannot be stored is not sent;
  - admin locks (core finalized, legacy finalized, macOS) and the policy builder;
  - query building and rejection of invalid IDs;
  - the exact request lines against a local HTTP server;
  - no ID in error messages (500, 404, connection refused);
  - no ID in the `diag_log` file or `recent()`;
  - the options page handler: load, save, locked state.
- **Extension checks:** `scripts/check-extensions.py` PASS, `check-authored-lines.py` 0 failures, `check-doc-links.py` ok, `check-branding.py` ok.
- **Linux runtime check** (`tests/runtime/check-update-install-id.py`, run under the shared `lo-make.lock`): 26/26 PASS.
  - The automatic check sent `/latest.json?i=<uuid4>`; the `.sig` request had no ID; the ID was stored in the profile.
  - The page showed the box ticked and editable by default.
  - The menu check sent the same ID. After unticking and OK, `SendInstallId` was false and the next check sent `/latest.json` with no query.
  - After ticking again, and after a restart, the same ID was sent.
  - With the policy oxt (`--keep-autocheck --no-install-id`): the box was unticked and greyed out with the lock note, OK wrote nothing, and the check sent no ID.
  - Screenshot: `plans/reports/fullstack-developer-261111-0400-anonymous-install-id-options-page.png`.
- **Cleanup:** the private instdir copy, test outputs and `dist/` were deleted, and my Xvfb `:157` was stopped.

## Concerns

- The runtime check ran on the current shared instdir, whose core is built **without** the new patch. It therefore exercised the extension-schema fallback and the shared-oxt lock. The core-schema path (`.xcd` or HKLM lock of `/org.openoffice.Office.HSTUpdate/SendInstallId`) is covered by unit tests (resolve precedence) and the fresh-apply check, but not yet by a real build. The next full build should confirm it, for example with `check-update-lock.py`-style `.xcd` plus `--no-install-id`.
- The privacy text says the server only logs the query in its access log and that HASON TECH counts distinct IDs. The server side (log retention, counting job) must match this text.

## Unresolved questions

- Should the downloadable admin templates (help/files, profile `tat-kiem-tra`) also lock `SendInstallId=false`? I left them unchanged, since that profile already stops all contact with the server. The guide explains how to add the key.
- What access-log retention period should `PRIVACY.md` state, if the owner wants one?

Status: DONE_WITH_CONCERNS
Summary: The anonymous UUID4 install ID is sent as `?i=` on the manifest request only, with an opt-out box (ticked by default) in Tùy chọn ▸ HST Office ▸ Cập nhật, admin locks, docs and tests. Unit suite, extension checks and the 26-step Linux runtime check all pass.
Concerns/Blockers: The core-schema lock path (`.xcd`/HKLM) comes from a new patch appended to `series`; it is verified by fresh apply and unit tests but not yet by a rebuilt core. The server-side counting and retention must match the PRIVACY.md wording.
