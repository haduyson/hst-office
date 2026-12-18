# Phase 04 (T1): default-apps prompt, Party duplex margins, palette name and known-issue sweep

**Stream:** S4 (product UX, extension and config). **Depends on:** S3 delivers `offer_move_once()` before the start-up
order is wired; the Windows installer checkbox is in phase 02. **Agent wall-clock:** 15–22 h (this includes the duplex option for all types and the 4 template and VBA deviations).
**Builds:** 1–2 local builds (palette, Sheets page dialog), and CI cycles C1 and C2.

## Context
- Owner decisions: the default-apps prompt is exactly "Mở tài liệu văn phòng bằng HST Office?" (Đồng ý / Để sau). The same
  action goes in Tùy chọn and the HST menu, plus a Windows installer checkbox (phase 02). Never name other vendors' products.
  Earlier estimate: 3–4 h (memory, 2026-11-07 00:30).
- Windows already shows an upstream start-up notice about file types, in Vietnamese since `hst-windows-fileassoc-vi.patch`
  (`vcl/win/app/fileregistration.cxx`). It must be replaced by the new prompt, never shown together with it.
- Start-up prompts already exist: the crash prompt (`error_report_crash.py`, Jobs.xcu `OnStartApp`/`onFirstVisibleTask`),
  the welcome dialog (`welcome_job.py`) and the update notice (`update_job.py`).
- Party documents: mirrored margins only when the user chooses duplex printing (05-HD/VPTW 2026, IV.4.2). Duplex cannot be
  stored per template. Research: `plans/reports/template-audit-261106-1454-multipage.md:252-255`. Code: `nd30_party.py`.
- The colour palette is named "libreoffice" in the palette list (`extras/source/palettes/libreoffice.soc`). That is
  user-facing text.

## Files owned by S4
- `extensions/hst-vietnamese-tools/Jobs.xcu`, `welcome_job.py`, a new `default_apps.py` (plus per-OS helpers in it), and the
  extension's options page and `Addons.xcu` (HST menu item).
- `nd30_party.py`, `nd30_page.py` and the Party templates under `templates/` (only the Party set).
- A new patch `hst-palette-own-name.patch` (`extras/source/palettes/*`, `extras/Package_palettes.mk`, the
  `officecfg` default palette name).
- A new patch for the Sheets Page dialog width, if the fix is in `.ui` (`sc/uiconfig/scalc/ui/pagetemplatedialog.ui` or the
  HST page-tab patch's files). Check first that S5 does not own the file. If it does, hand this item to S5.
- Stale tests named in the beta.5 Final RC report: `check-feature-search.py`, `check-nd30-entry.py`, `check-vi-intro.py`,
  `check-extensions.py`, `check-templates.py`, the ribbon-banner fallback test, and the two "Tập tin" docstrings.

## Steps
1. **Start-up order (one modal prompt per start):** crash report, then the macOS move to Applications (S3), then the
   welcome dialog (first run), then the default-apps prompt (first run after welcome; "Để sau" means ask again in 14 days,
   at most 3 times), then the update notice (non-modal). One dispatcher in `Jobs.xcu` and `default_apps.py` enforces it.
2. **Default-apps actions per OS:**
   - **Linux:** `xdg-mime default vn.hasontech.hstoffice-<module>.desktop <type>` per user, for the ODF and OOXML types
     the launchers declare.
   - **macOS:** `LSSetDefaultRoleHandlerForContentType` (ctypes, CoreServices) for the UTIs of the types HST declares.
   - **Windows:** apps cannot set defaults silently. Open Settings at HST's page
     (`ms-settings:defaultapps?registeredAppMachine=HST Office`; the exact registered name must match `Capabilities`,
     [UNVERIFIED]). Turn off the upstream check with `Common/Misc/PerformFileExtCheck=false` in the extension config, so only
     one prompt appears.
   - Never name other products in any text. Show types as "tài liệu văn bản (.doc, .docx)".
3. **Tùy chọn → HST Office → Chung:** a button "Dùng HST Office để mở tài liệu văn phòng". HST menu: the same item. It is
   placed before the last two items ("Giải pháp HASON TECH" and "Kiểm tra cập nhật" stay last; a unit test guards this).
4. **"In hai mặt" for ALL administrative types** (owner 11:10 and 11:19, binding). The wizard offers "In hai mặt" for
   every type, ND30 state types and Party documents alike. The HST menu gets "In hai mặt" as a toggle for existing
   documents (current page style).
   - **Party documents:** mirrored margins when duplex is on, 20/20/30/15 mm front and 20/20/15/30 mm back
     (05-HD/VPTW IV.4.2). Off keeps today's margins.
   - **ND30 types, look-up first (about 1 h):** read ND30/2020 Phụ lục I (page layout, margins, page numbering) for
     anything on two-sided printing.
     - Apply mirrored margins **only** if the decree calls for them.
     - Otherwise, duplex sets only the print option (two-sided), page numbering, and even/odd page handling (the
       auto-inserted blank pages stay at the LibreOffice default, owner 2026-11-06 21:45).
   - **Citations:** cite the exact clause in a code comment in `nd30_page.py` and in the F1 help line. Record the rule
     table in a report in `plans/reports/`. If Phụ lục I is silent, say so explicitly and keep ND30 margins unchanged.
   - Duplex cannot be stored per template, so the choice is stored as a document property and drives the page style
     when the document is created and when the toggle is used.
   - **Estimate:** 4–6 h, up from 2–3 h.
5. **Palette name:** rename the "libreoffice" palette to an HST name, for example "HST Office" (check with the owner in
   the screenshot review). A profile that selected the old name falls back to the default palette; test that.
6. **Known-issue sweep** (from the beta.5 Final RC report): update the stale tests to the shipped behaviour; Sheets page
   dialog at most 1366×768 usable; confirm that Bỏ dấu replaces the selection in place; re-run the five not-rerun suites
   (update-lock, update-install, digital-signature, banner-service, dialogs-writer). The owner wants all 4 deviations
   fixed (11:10): body top 20.61 mm, công văn bottom 282.7 mm, the danh-muc copy moving 1.3 mm, and VBA Writer 25/28.
   Estimate 4–7 h; check with `check-templates`, the template-layout PDF measurement and the VBA Writer suite at 28/28.
7. **Banner slot ratio** in Writer and Sheets (360×125 vs 360:104): this is S6 territory (banner layout files). It is listed
   in phase 06 so that this stream does not touch the banner code.

## Verification
- Unit tests: prompt order, show-once/snooze arithmetic, per-OS command building, menu order, and the duplex rule per type
  (Party mirrored; ND30 per the cited clause).
- Linux runtime: first start shows the prompt once, and accepting changes `xdg-mime query default` for the declared types.
  `check-coexistence.sh` still passes, because install alone changes nothing.
- `check-templates.py` and the Party set: both duplex states render with the right margins (PDF measurement, as in the
  template audit).
- **Owner (R1 and R2):** on Windows the prompt opens Settings at HST; on Mac, accepting makes .docx open in HST; on both, no
  second prompt appears.

## Risks
| Risk | L × I | Mitigation |
|---|---|---|
| Two prompts on the same start (welcome + default apps, or the upstream Windows notice) | M × M | One dispatcher; upstream check off by config; a runtime test counts the modal dialogs at first start |
| Windows Settings deep link differs between Windows 10 and 11 | M × L | Fall back to `ms-settings:defaultapps`; the owner checks on the real PC |
| macOS LaunchServices refuses UTIs that HST does not declare | L × M | Use only the declared UTIs (`hst-macos-odf-owner-rank.patch` lists them) |

## Rollback
Revert the S4 extension commits. The palette patch is reverted by an appended reverse patch.
