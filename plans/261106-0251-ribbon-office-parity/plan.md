---
title: "Ribbon parity with Microsoft 365 for HST Office 1.0.0"
description: "Office-style group collapse, dialog launchers, owner-drawn ribbon painting, a large Paste button and a Styles gallery, and the full Word/Excel/PowerPoint command set, all next to the fixed banner slot"
status: pending
priority: P1
effort: 113-149d
branch: main
tags: [ribbon, notebookbar, vcl, l10n, release-1.0.0]
created: 2026-11-06
---

# Ribbon parity with Microsoft 365 for 1.0.0

**Status:** pending. Work starts after the beta.5 tag. Nothing is built in `upstream/libreoffice`
until beta.5 has shipped.

## Outcome

A former Office user finds every Office command that LibreOffice can perform on the same tab and in
the same group. Groups shrink step by step, like Word's: L → M → S → a single group button. Groups
carry ↘ launchers and the ribbon is painted Office-style. All of this holds next to the unchanged
360×107 banner slot on Windows, macOS and Linux (gtk3).

## Acceptance criteria

1. **Scorecard ≥ 80 %**, with every dimension at or above its floor (below), on Linux gtk3.
   Windows and macOS are checked with a scripted checklist (phase 11).
2. **Collapse.** No group is moved into "»" while any group on that tab can still shrink. The
   group button opens the full group, and KeyTips work in it. Ribbon height stays 164/164/203 px.
   The banner stays exactly at `(1112,46,360,107)` at 1485 px and `(993,46,360,107)` at 1366 px.
3. **Launchers.** Every Office ↘ whose dialog exists in LibreOffice is present (gap-inventory.md).
4. **Paste and Styles.** Paste is 32 px with a label in all three apps. Writer's Styles gallery
   shows rendered previews, shrinks by columns, has a "More" popup, and collapses to "Kiểu".
5. **Commands.** Every `missing` row of `gap-inventory.md` is now `present`. Every `elsewhere` row
   is `present` on its Office tab; it may still also be in the ≡ menu. New tabs exist: Trợ giúp
   (all three apps), Đầu trang & Chân trang (Writer), PivotTable Analyze/Design (Sheets), and
   Phát lại (Slides).
6. **Unchanged and green:**
   - every `tests/runtime/check-ribbon-*.py`, kept or extended;
   - `scripts/l10n/check-access-keys.py --strict`;
   - KeyTips and contextual tabs;
   - original HST icons only, and the coverage audit reports 0 Colibre fallbacks for new commands.

## Likeness scorecard

`tests/runtime/ribbon_scorecard.py`, built in phase 00, computes this. The score is the weighted
sum over Writer, Sheets and Slides, with the apps weighted equally.

| # | Dimension | Weight | Measured as | Floor |
|---|---|---:|---|---:|
| D1 | Command parity | 35 % | `present on the Office tab` / `feasible Office commands` from `data/ribbon/office-parity.json`. Infeasible commands are excluded. Raw Office coverage is reported too, but not scored | 0.90 |
| D2 | Tab and group structure | 15 % | Office tabs present with the right names, in order, plus Office groups on the right tab in the right relative order (longest-common-subsequence ratio) | 0.85 |
| D3 | Scaling | 20 % | At widths 1920/1600/1485/1366/1280/1024, on every tab of each app: (a) nothing in "»" while ladder steps remain; (b) group states match the ladder report; (c) every command reachable in ≤ 2 clicks; (d) height and banner slot unchanged. Score = passed checks / all checks | 0.85 |
| D4 | Dialog launchers | 10 % | Launchers present / Office launchers with an existing LibreOffice dialog | 0.90 |
| D5 | Painting | 15 % | 10 pixel probes per app × light/dark: hover fill, pressed, checked, focus ring, group separator, centred caption, tab underline, Paste 32 px with label, launcher glyph, collapsed-group button (icon + label + ▾) | 0.75 |
| D6 | Galleries | 5 % | Writer Styles: rendered previews, ≥ 4 columns at 1485, column shrink, "More" popup, keyboard apply; large Paste in all three apps | 0.80 |

**Baseline on `origin/main` (estimate; phase 00 measures it):**

| Dimension | Estimated baseline |
|---|---|
| D1 | about 0.73 (Writer 67 %, Sheets 75 %, Slides 78 %, see gap-inventory.md) |
| D2 | about 0.8 |
| D3 | about 0.3 |
| D4 | 0 |
| D5 | about 0.2 |
| D6 | about 0.3 |
| **Total** | **about 48 %** |

An optional human check: 5 former Office users each look for the same 30 commands, and at least
85 % should be found on the first tab they try.

## Phases

| # | Phase | Effort (days) | Depends on | Stream |
|---|---|---:|---|---|
| 00 | [Baseline after beta.5 and scorecard harness](phase-00-baseline-and-scorecard-harness.md) | 4–5 | beta.5 tag | shared |
| 01 | [Machine-readable parity spec](phase-01-parity-spec-data.md) | 4–5 | 00 | B |
| 02 | [Collapse engine](phase-02-collapse-engine.md), **multi-week** | 15–20 | 00 | A |
| 03 | [Moving the `.ui` files to the new containers, and tuning ladders](phase-03-ui-migration-and-ladders.md) | 8–10 | 02; re-run after 07–09 | A |
| 04 | [Office-style painting](phase-04-office-style-painting.md), **multi-week** | 15–20 | 02 | A |
| 05 | [Dialog launchers and group KeyTips](phase-05-dialog-launchers-and-group-keytips.md) | 5–7 | 03, 10 | A (B owns the key letters) |
| 06 | [Large Paste and Styles gallery](phase-06-large-paste-and-styles-gallery.md) | 10–15 (+6–10 for hover live preview) | 02, 03, 04 | A |
| 07 | [Writer command parity](phase-07-writer-command-parity.md) | 12–15 | 01 | B |
| 08 | [Sheets command parity](phase-08-sheets-command-parity.md) | 10–12 | 01 | B |
| 09 | [Slides command parity](phase-09-slides-command-parity.md) | 8–10 (+5–8 for in-ribbon effect galleries) | 01 | B |
| 10 | [Icons for new commands](phase-10-icons-for-new-commands.md), **multi-week design** | 12–18 | 01 | B, or a designer |
| 11 | [Cross-platform validation and release](phase-11-cross-platform-validation-and-release.md) | 10–12, plus waiting for machines | 02–10 | both |

**Total:** 113–149 engineer-days, plus 11–18 days for the two optional items. The estimates include
build and GUI-test cycles and exclude owner review time.

**Calendar,** counted from 2026-11-09 and allowing about 1.5 weeks for Tết 2027:
- **One agent stream:** about 23–30 working weeks. Release in **mid-May to late June 2027**.
- **Two parallel streams:**
  - Stream A (engine and look): 02 → 03 → 04 → 05 → 06, 53–72 days.
  - Stream B (content): 01 → 07 → 08 → 09 → 10, 46–60 days.
  - Critical path: 00 + A + 11, about 67–89 days, plus about 10 % integration overhead, so 15–20
    weeks. Release in **late February to early April 2027**.
  - A third person drawing icons does not shorten the critical path, but it takes away B's main risk.

The multi-week, high-uncertainty parts are 02 (VCL layout engine), 04 (painting on three platforms),
10 (icon design) and the optional hover preview in 06.

**File ownership between the streams.** No file is edited by both streams at the same time.
- **Stream A owns:**
  - in vcl: `HstRibbon*`, the `builder.cxx` hunk, the `toolbox.hxx` hook and `tabctrl.cxx`;
  - `SidebarToolBox.cxx`, `HstRibbonKeyTips.cxx`, `StylesPreviewWindow.*`;
  - `scripts/patches/generate-ribbon-scale.py` and `generate-ribbon-look.py`;
  - the generated patch `hst-ribbon-scale-ui.patch`;
  - `data/ribbon/scaling-ladders.json` and `data/ribbon/launchers.json`.
- **Stream B owns:**
  - `hst-ribbon-parity-{writer,calc,impress}.patch` (the `.ui` content and `.po` files);
  - `*Commands.xcu`, `l10n/vi-overrides.jsonl` and `l10n/access-keys-snapshot.json`;
  - `HstKeyTipTable.hxx`, `data/ribbon/office-parity.json`, and the icon sources.
- **Integration.** B's content patches sit in `series` before A's generated patch. At each weekly
  integration A re-runs the generator and B regenerates the access-key snapshot, in one commit.

## Data flow

1. The `.ui` files, after the content patches, are rewritten by `generate-ribbon-scale.py`, which
   adds `HstRibbonTab`/`Group`, `hst-step-*` hints and launchers.
2. `VclBuilder` creates the containers.
3. At runtime: banner layout gives the page width, then `HstRibbonTab` applies the ladder, then
   group states (L/M/S/G/C), then the toolboxes re-render, and the owner-drawn paint uses the
   palette tokens.
4. KeyTips walk the visible ToolBox items and the group and launcher buttons.
5. The scorecard reads AT-SPI plus screenshots and compares them against `office-parity.json`.

Details are in [collapse-design.md](collapse-design.md).

## Risks

| Risk | Likelihood × impact | Mitigation |
|---|---|---|
| VCL layout rework: re-entrant `Resize` with the banner's deferred layout, focus loss, popup reparenting leaks | M × H | Logic in new classes only; a pure ladder helper with unit tests; determinism; a fixture `.ui` before migrating; the old containers stay for the other variants (phase 02) |
| Painting looks different or breaks on Windows/macOS, which cannot be tested (BLOCKERS QA-01, OPS-01) | H × H | Owner draw limited to the notebookbar removes the native-theme dependency; `--plugin gen` covers the non-native path on Linux; high contrast falls back to native; Q7 |
| Generator drift against content patches and upstream IDs | M × M | Edits by ID, fails loudly, `--check`, unit fixture; the integration protocol above |
| Vietnamese labels: Microsoft's own pages conflict (Trang chủ/Trang đầu, Tham chiếu/Tham khảo, Xem/Dạng xem, Phông/Phông chữ) | H × M | Keep the HST glossary decisions until screenshots of a Vietnamese Microsoft 365 exist; Q1 |
| The access-key or KeyTip namespace runs out on crowded tabs | M × M | Strict check per integration; KeyTips assign free letters automatically (`HstKeyTipTable.hxx`); ≡-only moves |
| Icon design throughput | H × M | Aliases first, batches by app (phase 10) |
| Hover live preview corrupts undo or redlining | M × H | A 2-day spike gate; it is optional (Q8) |
| Feasible-but-unimplemented slots (a slot that exists but the module rejects it) | M × L | Dispatch check per added button (`check-ribbon-tabs.py`) |
| Scope or calendar pressure on 1.0.0 | H × H | The scorecard gives an objective cut line; the owner decides (Q10). Nothing is cut silently |

## Backwards compatibility and rollback

- No document format or profile change. The ribbon state is computed, not saved.
- The `.ui` IDs are kept, so customised profiles and macros that dispatch commands keep working.
- Each phase is a separate patch in `series`, and each can be removed on its own. Remove in reverse
  order: parity patches, then 06, 04, 03, and 02 last.
- Without `hst-ribbon-scale-ui.patch` the product falls back to the beta.5 fold behaviour.

## Out of scope

- Microsoft artwork, fonts or palettes. These are never used.
- Infeasible commands that would need new engines: cloud and AI features, SmartArt, Icons,
  3D Models, ink, Read Mode and Draft, Office Clipboard history. They are listed in the inventory
  only.
- Office's Simplified single-line ribbon. Changing ribbon height or moving to three rows of small
  buttons.
- Restyling native combo boxes (font name and size). Notebookbar variants other than the Tabbed
  one. Draw, Math and Base. LibreOfficeKit.
- The HST-command relocation (VBA, UI language, USB Token, update check, the "Phần mở rộng"
  contents). It is **done in beta.5 (in progress)** and only referenced in gap-inventory.md.

## Owner answers to the open questions (2026-11-07 10:49)

1. Tab and group names: keep HST's current glossary names.
2. Draw ("Vẽ") and Record ("Ghi") tabs: omit.
3. Banner at 1280–1366 px: the banner always keeps its slot (it never hides as a ladder step).
4. 1366 px target: accepted (HST at 1366 px ≈ Word at about 1000 px).
5. Format Painter and Clear Formatting: show labels when there is room, like Office (no longer icon-only at every width).
6. Clipboard launcher: omit.
7. Hardware: Windows and Mac test machines will be available before 1.0.0, so test on real machines.
8. Styles "live preview": the hover preview, where the document changes as the pointer rests on a style, like Word.
9. Slides transitions and animations: in-ribbon effect galleries, like PowerPoint.
10. Release date: no fixed date. The owner expects about 1 week (around 2026-11-14), with the work done by AI agents.

## Open questions for the owner

1. **Tab and group names.** Should HST keep its glossary names ("Trang đầu", "Tham khảo", "Xem",
   "Phông chữ") or switch to the current Microsoft forms ("Trang chủ", "Tham chiếu", "Xem"/"Dạng xem",
   "Phông chữ")? Can someone take screenshots of a Vietnamese Microsoft 365 install to settle the
   UNVERIFIED labels?
2. **Draw ("Vẽ") and Record ("Ghi") tabs.** Recommendation: omit them, because LibreOffice has no
   ink engine.
3. **Banner and the ladder.** May the banner hide as one ladder step before a core group
   (Clipboard, Font, Paragraph, Number) collapses at widths of 1280–1366 px? The default is no; the
   slot stays fixed.
4. **The 1366 px target.** Do you accept that HST at 1366 px matches Word at about 1000 px? That is
   the cost of keeping the banner.
5. **Format Painter and Clear Formatting.** The beta.5 decision makes them icon-only at all widths.
   Keep that, or show labels in state L like Office?
6. **Clipboard launcher.** Omit it (Office's Clipboard pane does not exist), or map it to Paste
   Special?
7. **Hardware.** Will Windows and macOS test machines be available before 1.0.0? If not, may 1.0.0
   ship the Windows/macOS ribbon look as tested only through the `gen` backend?
8. **"Live previews" for Styles.** Does this mean rendered thumbnails (already there) or the
   document changing on hover, like Word? Hover preview is +6–10 days at high risk.
9. **Transitions and Animations.** Build in-ribbon effect galleries (+5–8 days, Slides), or keep
   buttons that open the sidebar?
10. **Release date.** Is there a fixed 1.0.0 date? The full scope needs about 4–5 months with two
    streams, or 6–7 months with one.

## Owner decisions (2026-11-06)

The owner accepted every recommendation above:

1. Keep HST's current tab and group names; no renames from the label research (owner, 2026-11-06): "Bố cục", "Tham khảo", "Xem", "Phông chữ" stay. Evidence: plans/reports/researcher-261106-0740-ms365-vietnamese-ribbon-labels.md.
2. No Draw ("Vẽ") or Record ("Ghi") tab.
3. The banner slot stays fixed at 1280–1366 px; groups collapse instead.
4. Accepted: at 1366 px, HST matches Word at about 1000 px.
5. Format Painter and Clear Formatting stay icon-only at all widths.
6. No Clipboard launcher: Office's Clipboard pane has no LibreOffice counterpart. Paste Special stays a ribbon command.
7. No Windows or macOS test machine. Windows/macOS ribbon look ships tested through the `gen` backend and CI builds only; this is a stated risk.
8. "Live previews" means option (a): style tiles render real sample text. No hover preview.
9. Transitions and Animations: option (a) from phase 09, ribbon buttons for the common effects where commands exist, the rest in the sidebar. No new gallery control.
10. **No 1.0/1.1 split and no fixed date.** After the beta.5 RC ships, everything not yet done goes into 1.0.0, with the full scope of this plan.
11. **Extensions tab ("Phần mở rộng"), layout A.** Replace the single text row generated from Addons.xcu with authored groups of large buttons (32 px icon, label on two lines, group caption below), in Writer, Sheets and Slides:
    - Writer: "Văn bản tiếng Việt" (Văn bản hành chính, Chuyển mã sang Unicode) · "HASON TECH" (Giải pháp HASON TECH).
    - Sheets: "Văn bản" (Văn bản hành chính) · "Định dạng Việt Nam" (Ngày dd/mm/yyyy, Tiền VND, Phần trăm) · "Dữ liệu" (Nhập CSV UTF-8) · "HASON TECH".
    - Slides: "Văn bản" · "HASON TECH".
    - Ribbon labels drop the trailing "..." (it read as clipped text). Keep LibreOffice's trailing "Phần mở rộng ▾" menu for third-party extensions, and keep the classic HST menu unchanged.
    - Mockups: the review page section "Đề xuất: bố trí lại thẻ Phần mở rộng"; renderer at scratchpad ext-mock/mock.py.
12. **Vietnamese utilities for Sheets (VnTools-like), in 1.0.0.** Native functions, not the VnTools add-in itself (Office-only COM/VBA add-in, closed licence): `DOCSO` (number to Vietnamese words, defaults "nghìn" and "lẻ" (105 = "một trăm lẻ năm"), options "ngàn" and "linh"), `DOCTIEN` (amount in words with "đồng"/"chẵn"), `BODAU`, `TACHHO`, `TACHTEN`; buttons in the Extensions tab group "Định dạng Việt Nam". libnumbertext `vi.sor` exists in the core but says "ngàn" and has no currency wording. Further VnTools features: survey report `plans/reports/researcher-261106-0913-vntools-feature-survey.md`.
    - Owner, 2026-11-06: all 8 survey items go into 1.0.0 (plain-text/formula dialog, DOCTIEN units, Writer number-to-words, "ngày dd tháng mm năm yyyy" format, sort by given name, delete blank rows, English money words, in-place bỏ dấu). Saving .xlsx/.xls warns when a sheet uses HST-only functions and offers to convert them to text. Never use the name "VnTools" anywhere; the tools live under HST and the Extensions tab (placement proposal pending owner approval).
13. **Owner, 2026-11-06 (legal review follow-up):** Sheets date buttons merge into one split button "Định dạng ngày tháng" (click = dd/mm/yyyy; ▾ = dd/mm/yyyy, "ngày dd tháng mm năm yyyy", "tháng mm năm yyyy", dd-mm-yyyy). Redesign the File (Backstage) view in 1.0.0 so it is not close to US 9,098,473 / 8,201,103 but stays familiar; owner approves the design first. No trademark notice on the website (owner decision). Document-tab colours change in beta.5 (owner picks the palette first).
14. **Owner, 2026-11-06 11:45:** ribbon parity (80–85%) stays in 1.0.0, not beta.5. Sheets Extensions tab = layout 1 (all large buttons, merged "Định dạng ngày tháng ▾"). No Windows code-signing certificate will be bought (installer stays unsigned; keep the SmartScreen note). Do now for beta.5: fix check-templates per the 29 document types; run the release-checklist items not yet run (right-click latency, no-network/no-telemetry, branding scan of the installed package). Telegram bot token entered by the owner on the admin page.
15. **Owner, 2026-11-06 11:51:** File view = design-around option 1 (drop-down panel under the File tab, ribbon and document stay visible, closes on outside click, compact lists on Mới/Mở with links to the full dialogs); in beta.5. Rename "Tập tin" → "Tệp tin" everywhere (UI, help, website, docs, tests; lowercase generic "tập tin" → "tệp tin").
16. **Owner, 2026-11-06 13:05:** beta.5 Home tab: the Kiểu group stays visible at 1366/1485 with the banner (interim shrink + collapse order); the right-end group becomes "Công cụ" = Trang đầu ▾ / Văn bản hành chính / Tìm tính năng; Tìm tính năng also in the Trang đầu ▾ menu; an icon-only Tìm và thay thế goes into Đoạn văn. Compact banner variant for windows < 1280 px is 1.0.0 work (with the collapse ladder; needs a feed field for a compact image and server support).

## Already shipped in beta.5: do not re-plan (audit 2026-11-07, tag v1.0.0-beta.5 = 5e49d28)

Read-only audit of this plan against the beta.5 tag. Items marked DONE are finished; the 1.0.0 work keeps only the "remaining" part.

- **DONE in beta.5:**
  - Decision 11: Extensions tab layout A. Sheets has 5 groups including "Tiện ích tiếng Việt", one more than the decision listed.
  - Decision 12: DOCSO, DOCTIEN, BODAU, TACHHO, TACHTEN and all 8 survey items. Still to confirm that Bỏ dấu replaces the selection in place.
  - Decision 13: the "Định dạng ngày tháng ▾" split button.
  - Decision 15: the File drop-down panel and the "Tập tin" → "Tệp tin" rename. Two test docstrings still say "Tập tin".
  - Decision 16: the Home "Công cụ" group, icon-only Tìm và thay thế, and Kiểu beside the banner (Writer).
  - Feature search, document tab colours, HASON TECH solution descriptions, banner rotation, VBA for Writer and Sheets, the HST PDF viewer and signing, STEM vector previews.
  - Windows: own ProgIDs, AUMIDs and policy key; no App Paths.
- **PARTIAL in beta.5, the rest goes to 1.0.0:**
  - Phase 02: chevron and fold exist; the step-by-step L→M→S ladder does not.
  - Phase 04: icon themes, spacing and neutral panel exist; owner-draw painting does not.
  - Phase 06: the Styles gallery has a row of previews, page buttons and "All Styles"; the More popup, column shrink and 32 px Paste in all three apps are still to do.
  - Phase 10: the beta.5 icons are done; icons for the 1.0 commands are not.
  - KeyTips: tab and button KeyTips are done; group-caption and launcher KeyTips (phase 05) are not.
  - Decision 13 File view: the drop-down shipped. The owner to confirm whether it settles the patent-distance concern or the full view is still redesigned.
- **Plan text that is out of date:**
  - Phase 00 still mentions an "uncommitted PriorityMergedHBox rewrite"; it shipped as hst-ribbon-chevron.patch.
  - "Đầu trang & Chân trang" is an Insert button in beta.5, not a tab; the tab is still new work.
  - The HST-command relocation (out-of-scope list) shipped in beta.5.
  - gap-inventory.md is a pre-beta.5 snapshot; re-run it in phase 00 before counting.
- **Windows shared names:** beta.5 deliberately keeps com.sun.star.ServiceManager, Writer.Application, Calc.Application and AppID soffice.exe (scripts/check-msi-coexist.py). Per the owner (07/11 01:00), 1.0.0 renames them to HST names with no fallback.
- **Needs a live check before planning:**
  - whether the banner is hidden or only narrowed below 1280 px, which may conflict with the "banner cannot be hidden" rule;
  - the Sheets Kiểu group at 1366 px;
  - the 24 px vs 32 px Paste button.

## 1.0.0 backlog recorded during the beta.5 RC night (2026-11-07)

- Default apps: first-start prompt "Mở tài liệu văn phòng bằng HST Office?" (Đồng ý / Để sau), same action in Tùy chọn/HST menu, Windows installer checkbox "Dùng HST Office để mở tài liệu văn phòng"; never name other vendors' products.
- Windows automation names: HST-own names matching HST apps (e.g. HSTOffice.Writer.Application, HSTOffice.Sheets.Application, HSTOffice.Slides.Application, HSTOffice.ServiceManager); separate completely from LibreOffice, do NOT keep the old shared names.
- Remaining LibreOffice-shared Windows items: SharePoint support (LOSPSupport.OpenDocuments + CLSID/TypeLib), AppID soffice.exe, "libreoffice" colour palette name.
- Party documents: mirrored margins only when the user chooses duplex printing (05-HD/VPTW 2026, IV.4.2).
- Banner slot ratio in Writer/Sheets (360x125 vs 360:104), compact banner for windows < 1280 px, Sheets Kiểu group at 1366 px.
- Build speed: self-hosted Linux runner (isolated from signing keys) and larger Windows runner.
- Windows installer over beta.1–4: beta.5 lists HST files at 1.0.0.500, below beta.1–4's 26.8.1.1, so installing over them drops 168 files. Owner rule: the MSI must list files at the user-visible version (no version floor). 1.0.0 must still install cleanly over beta.1–5, for example by detecting the old betas and removing them first with a clear Vietnamese prompt. Keep every 1.0.0 file version ≥ 1.0.0.500.
- macOS updater when the app is not in /Applications (owner report 2026-11-07, Mac M2): beta.4 and beta.5 replace the *running* bundle (`update_install.office_paths`). An app launched straight from the mounted .dmg (/Volumes/…) or from an App Translocation path is read-only, so the swap fails and the app stays on the old version. 1.0.0:
  - (a) on start from a .dmg, a translocated path or ~/Downloads, offer once "Chuyển HST Office vào thư mục Ứng dụng?" and move and relaunch it;
  - (b) the updater installs into /Applications (asking for the admin password if needed) when the running bundle isn't writable, then launches that copy;
  - (c) when an update fails, say so instead of staying silent.
  Note: beta.5 → 1.0.0 still runs beta.5's updater, so users running from the .dmg must drag the app to Applications once.
- Red stamp shows blue in HST PDF (owner report 2026-11-07; beta.5 regression, all platforms). Signed files are fine; only HST PDF's rendering is wrong (screen, thumbnails, print).
  - Cause: the viewer renders with `createBitmap(..., nAlpha=0)` (`hst-pdf-viewer.patch:2163`). That gives PDFium `BGRx`, which upstream `vcl/source/pdf/PDFiumLibrary.cxx:1655` reads as `N32BitTcRgbx`, swapping R and B.
  - Fix: change that line to `N32BitTcBgrx` (hunk in the HST patch and upstream to LibreOffice). Add a vcl unit test (red fill in a BGRx bitmap stays red) and a red-stamp pixel check in `check-pdf-viewer.py`.
  - Report: `plans/reports/debugger-261107-1006-red-stamp-turns-blue.md`.
- Signer's diagonal watermark drawn dark and on top when a PDF is opened in HST Draw (older, upstream LibreOffice sdext pdfimport, also in beta.4; HST PDF draws it correctly). Sample: iText's watermark, page-content text under ExtGState `ca 0.1`.
  - Cause 1: text opacity is dropped. `sdext/source/pdfimport/tree/drawtreevisiting.cxx:944` writes `fo:color` without `FillColor.Alpha`; only shapes get `draw:opacity`.
  - Cause 2: the last text line on a page gets its z-order at `endPage` (`pdfiprocessor.cxx:664`), after the signature-widget images.
  - Fix: write text alpha as `loext:opacity`. Flush the pending glyph line (`processGlyphLine()`) before images and polygons get a z-order. File upstream bugs and carry the fix as an HST patch.
- Tests for the blue-stamp fix must cover real workflows. All of these show blue in HST PDF beta.5 while the signed files stay red (verified 2026-11-07): scanned JPG stamp in .docx → PDF, PNG stamp with alpha, a fully scanned page PDF, and pure red text. Signing the .docx in Writer is unaffected.
- HST PDF: explain why a signature is invalid instead of a bare "Chữ ký số không hợp lệ".
  - Owner's sample `filekyso.pdf` (signed by a third-party signing tool, not HST; used only to analyse how HST views and edits it) is *correctly* invalid: 6 genuine CMS signatures, but the file was rewritten after signing (1 revision, re-encrypted, per-user download watermark added 8 minutes after the last signature; Signature6's ByteRange ends past EOF). HST, poppler and pyHanko agree.
  - Encrypted PDFs that were validly signed verify fine in HST, so this is not a false-alarm bug.
  - 1.0.0: show the signer and time from the CMS even when the digest fails (today `Signer` is null for 5/6). Detect "file rewritten after signing" (ByteRange past EOF, or no hex `/Contents` in the gap) and say so in Vietnamese: "Tệp đã bị thay đổi sau khi ký, có thể do hệ thống tải về thêm hình mờ; hãy lấy bản gốc từ người gửi."
- No fully correct beta.5 workaround: HST PDF gives a blue stamp, HST Draw a dark watermark. Advise a system PDF viewer (poppler and MuPDF verified correct) for viewing and printing, and keep signing in HST PDF; the signed file is correct.
- Blurry icons (owner report 2026-11-07, Mac M2: "icons look smeared, not crisp like the text").
  - Cause 1, macOS Retina, every HST icon: VCL rasterises icons at the surface scale on macOS only for themes whose name ends in `_svg` (`vcl/source/image/ImplImage.cxx:67-77`). `hst`/`hst_dark` are therefore rendered at 1x and upscaled 2x by Quartz/Skia, while text is drawn natively at 2x.
  - Cause 2, all platforms at 1x: the masters have a 24-unit grid and a 1.65-unit stroke, and `build-hst-icon-theme.py:55-59` reuses that geometry for 16/24/32 px. Strokes come out at 1.1/1.65/2.2 px on fractional coordinates, so 68 % (16 px) and 60 % (24 px) of inked pixels in VCL's own rasters are AA fringe.
  - Cause 3, ≥150 % on Windows/Linux: Colibre PNG fallbacks are nearest-doubled (`ImplImageTree.cxx:211-218`, `BmpScaleFlag::Fast`). There is no colour emoji in the product UI.
  - Fix:
    - (P0) treat `hst`/`hst_dark` as SVG themes in the macOS guard;
    - (P0) fall back to `colibre_svg`/`colibre_dark_svg`;
    - (P0) purge `UserInstallation/cache` on HST version change, because VCL caches rasters by name only and users would otherwise keep the beta.5 rasters;
    - (P1) pixel-snapped size-specific glyphs: hand-tuned 16 px for the 78 Home/QAT families, auto-snap for 24/32 px. Snap to VCL's pixel-centre convention (odd strokes on integer coordinates) and verify through VCL's icon cache, not rsvg;
    - (P1) a runtime sharpness check.
  - Effort (agent wall-clock): about 2.5 h for P0, plus one macOS build and an owner Retina check; about 9-11 h for P1, plus owner design review.
  - Report: `plans/reports/debugger-261107-1044-blurry-icons.md`.
- Owner 2026-11-07 11:05: when the icons are pixel-snapped (blurry-icons P1), 24 px glyphs get a bold 2 px stroke, not a light 1 px one; scale 16 and 32 px proportionally on whole pixels. The owner is also considering an optional "emoji / modern colourful" icon style that users can pick against the classic icons; the design is pending owner review.
- ND30 wizard "Loại văn bản" list: a white bar over its rows, the mouse wheel does not scroll it, and rows under a field can't be clicked (owner report 2026-11-07, Mac M2; also on Linux gtk3/gen, all platforms).
  - Cause: the list is a plain sibling `ListBox` inserted last (`wizard_nd30.py:85`). In VCL the last sibling is the bottom of the z-order (`stacking.cxx:104-109`, hit-tested last at `:658-665`), so the fields below it get the mouse, the wheel and the hover repaint (`edit.cxx:1891-1897`).
  - Fix (extension only, verified under Xvfb gtk3): insert `typeList` right after the `typeOpen` button. Add a runtime check: hover, wheel and click over the "Cơ quan ban hành" row.
  - beta.5 workaround: type to filter (no diacritics) or use ↑/↓ and Enter.
  - Report: `plans/reports/debugger-261107-1054-nd30-dropdown-overlay-scroll.md`.
