---
title: "HST Office 1.0.0, full scope (option B): 2026-11-07 to about 2026-11-21..24"
description: "Full-scope plan for 1.0.0 after the last beta (owner option B): user-facing fixes first, then ribbon content, then the ribbon engine, with agent wall-clock estimates and four real-machine rounds"
status: pending
priority: P1
effort: "about 140-200 agent-hours across 8 streams; about 12 CI cycles (10 dev + 2 RC); about 10-12 h of owner time"
branch: main
tags: [release-1.0.0, ribbon, windows-installer, macos-updater, pdf, schedule]
created: 2026-11-07
---

# HST Office 1.0.0: full-scope plan (option B)

## Tóm tắt cho anh (tiếng Việt)

Anh đã chọn hướng B: làm đủ mọi việc cho bản chính thức 1.0.0 và lùi ngày phát hành. Em dự kiến phát hành vào
thứ Bảy 21/11/2026. Nếu lần thử cuối còn lỗi thì chậm nhất là thứ Ba 24/11. Các trợ lý AI bắt đầu làm ngay từ trưa nay,
thứ Bảy 7/11.

Công việc chia làm ba nhóm và làm nối tiếp nhau:

- **Nhóm 1, các lỗi người dùng gặp và các việc anh đã quyết.** Gồm biểu tượng bị mờ, con dấu đỏ hiện thành xanh trong
  HST PDF, hình mờ bị tối trong HST Draw, giải thích vì sao chữ ký không hợp lệ, cập nhật trên Mac khi chạy từ tệp .dmg,
  cài đè lên bản thử cũ trên Windows, câu hỏi "Mở tài liệu văn phòng bằng HST Office?", tên tự động hóa riêng của HST
  (chỉ cho phần quản lý chung, Văn bản và Bảng tính), tùy chọn in hai mặt cho mọi loại văn bản hành chính (văn bản Đảng có lề đối xứng; văn bản theo Nghị định 30 làm đúng như quy định), tên bảng màu, và bốn sai lệch mẫu
  văn bản còn lại từ beta.5. Nhóm này xong trước lần thử máy thật sáng thứ Hai 9/11 và được sửa nốt trong tuần.
- **Nhóm 2, phần nội dung thanh công cụ cho giống Office.** Gồm đủ lệnh theo từng thẻ, các thẻ mới, nút ↘ ở góc nhóm,
  nhãn cho Sao chép định dạng và Xóa định dạng, nút Dán lớn, biểu tượng cho lệnh mới, và ô tìm tính năng luôn hiện trên
  thanh công cụ. Ô tìm này chỉ làm sau khi anh duyệt mẫu. Nhóm này xong khoảng thứ Tư 11/11.
- **Nhóm 3, phần khó.** Gồm các nhóm nút thu nhỏ dần như Word, vẽ nút kiểu Office trên cả ba hệ điều hành, xem trước kiểu
  chữ khi rê chuột, bộ hiệu ứng ngay trên thanh công cụ của Trình chiếu, và ảnh quảng bá thu gọn khi cửa sổ hẹp dưới
  1280 điểm ảnh (cần cả phía máy chủ system.hasontech.vn). Nhóm này làm từ nay đến khoảng thứ Ba 17/11.
- **Bộ biểu tượng tùy chọn kiểu hiện đại, nhiều màu**, đặt cạnh bộ biểu tượng cổ điển nét 2 điểm ảnh. Người dùng tự chọn.
  Mẫu sẽ gửi anh duyệt trước. Nếu anh chọn vẽ lại toàn bộ biểu tượng thì việc này thuộc nhóm 3.

Mỗi tính năng khó vẫn có một công tắc. Công tắc chỉ để phòng khi cần quay lại cách cũ, không phải để cắt bớt việc.

**Anh cần dành thời gian cho các lần thử trên máy Windows và máy Mac thật:**
- lần 1, sáng thứ Hai 9/11 lúc 8:00, khoảng 1 tiếng rưỡi;
- lần 2, sáng thứ Sáu 13/11 lúc 8:00, khoảng 2 tiếng;
- lần 3, em đề nghị sáng thứ Ba 17/11, khoảng 1 tiếng, để xem giao diện mới trên máy thật;
- lần 4 là nghiệm thu cuối, em đề nghị sáng thứ Sáu 20/11, khoảng 2–3 tiếng.

Ngoài ra anh duyệt biểu tượng, các mẫu thiết kế và ảnh chụp, mỗi lần 15–30 phút. Việc phát hành vẫn chờ anh đồng ý.

## Status
In progress from 2026-11-07 11:30. The owner chose **option B** (full scope; the answers are at the end of this file).
Disk: 32 GB free after the 11:12 cleanup. Beta.5 = tag `v1.0.0-beta.5` = 5e49d28 (173 patches). `origin/main` = f2e6cbd.
The two design proposals still pending are the visible feature-search box and the optional colourful icon theme. Both
have slots in the schedule.

## Outcome
HST Office 1.0.0 is published on office.hasontech.vn for Windows, Linux and macOS, with the full scope verified:
- every T1 item;
- ribbon content parity (T2);
- the T3 ribbon engine and look on all three platforms, on by default;
- the compact banner;
- the feature-search box and the optional colourful icon theme, as approved by the owner.

## Acceptance criteria
1. **T1, all verified with evidence:**
   - the red stamp renders red in HST PDF in the 4 real workflows, on screen, in thumbnails and in print;
   - the Draw watermark keeps its opacity and order;
   - the reason for an invalid signature is shown, with the signer and time;
   - the macOS move-to-Applications prompt, the admin install and the failure message work;
   - windows-smoke `upgrade-from-beta4` (now required) and `upgrade-from-beta5` find 0 missing files;
   - no `com.sun.star.ServiceManager`, `Writer.Application`, `Calc.Application`, `AppID\soffice.exe` or `LOSPSupport`
     registration in the HST MSI;
   - `HSTOffice.ServiceManager`, `HSTOffice.Writer.Application` and `HSTOffice.Sheets.Application` work through COM.
     There is no Slides object (owner);
   - the default-apps prompt appears once, with working per-OS actions and the Tùy chọn and HST menu entries;
   - "In hai mặt" works for every administrative type: Party documents get mirrored margins only when it is chosen
     (05-HD/VPTW IV.4.2); ND30 types follow the cited ND30/2020 Phụ lục I clause;
   - no palette named "libreoffice";
   - the beta.5 known issues are closed, including the 4 template and VBA deviations (body top 20.61 mm, công văn bottom
     282.7 mm, the danh-muc copy moving 1.3 mm, VBA Writer 25/28), which are all fixed;
   - icons are sharp: on macOS Retina, HST icons are rasterised at 2x; there is no Colibre PNG fallback; the stale icon
     cache is purged on update; and 16 px glyphs are pixel-snapped (`plans/reports/debugger-261107-1044-blurry-icons.md`).
2. **T2:**
   - scorecard D1 ≥ 0.90 and D4 ≥ 0.90 on Linux;
   - the new tabs exist, and the Paste button is 32 px in all three apps;
   - the coverage audit shows 0 icon fallbacks, and `check-access-keys.py --strict` = 0;
   - the visible feature-search box works as approved: diacritic-insensitive, with its shortcut, in all three apps;
   - the colourful icon theme is selectable next to the classic theme, if the approved design puts it in T2.
3. **T3:**
   - every feature passes its gate (G1–G3 in phase 06) and is **on** in the release;
   - total scorecard ≥ 80 % with every dimension at or above its floor;
   - the compact banner below 1280 px works end to end, with the feed field and system.hasontech.vn;
   - the switches stay as rollback safety only. With all of them off, behaviour equals beta.5.
4. **Release gate** (phase 07) passes. The owner signs real-machine rounds R1–R4 and approves publishing. The release goes out
   through the draft-release route to the website hosting only.
5. **Product rules hold:**
   - no Microsoft or LibreOffice names in new user-facing text;
   - no thick one-sided borders in the UI or on the website;
   - `series` only appended to, and every committed patch byte-identical (`git diff 5e49d28 -- patches/libreoffice/*.patch`
     shows only added files).

## Tiers, estimates and risk
"Agent h" is active agent wall-clock time. "Local" counts incremental builds in the shared tree, about 20–60 min each,
one at a time. "CI" counts the full 3-platform cycles the item needs (shared: one cycle carries everything merged).

| Tier | Item | Phase | Agent h | Local | CI | Depends on | Verification | Risk (L × I) |
|---|---|---|---:|---:|---:|---|---|---|
| T1 | Blue stamp (PDFium BGRx) | [01](phase-01-t1-pdf-viewer-and-signatures.md) | 1 | 1 | C1 | none | CppUnit + red-pixel probe on 4 workflows; owner Win/Mac | L × M |
| T1 | Draw watermark opacity and order | [01](phase-01-t1-pdf-viewer-and-signatures.md) | 2–3 | 1–2 | C1 | none | sdext suite + corpus render diff | M × M |
| T1 | Reason for invalid signatures | [01](phase-01-t1-pdf-viewer-and-signatures.md) | 3–4 | 1–2 | C1 | none | 5 pyHanko fixtures: verdict + reason | M × H |
| T1 | Windows over-install of beta.1–5 | [02](phase-02-t1-windows-installer-and-names.md) | 3–5 + spike | 0 | C1 (+C2) | spike D1 | smoke `upgrade-from-beta4` (required), `upgrade-from-beta5`; owner PC | H × H |
| T1 | HST automation names (ServiceManager, Writer, Sheets), SharePoint, AppID | [02](phase-02-t1-windows-installer-and-names.md) | 2–3 | 0 | C1 (+C2) | none | MSI table check + COM create in smoke; owner PC | M × M |
| T1 | Default-apps prompt, Tùy chọn, HST menu, Windows installer checkbox | [04](phase-04-t1-default-apps-party-margins-and-fixes.md), [02](phase-02-t1-windows-installer-and-names.md) | 5–7 | 0–1 | C1 | S3 hook | unit + Linux runtime; owner Win/Mac | M × M |
| T1 | macOS updater (a)(b)(c) | [03](phase-03-t1-macos-updater.md) | 5–7 | 0 | C1 | none | unit + dry-run; owner Mac R1/R2 | M × H |
| T1 | "In hai mặt" for ALL administrative types (ND30 + Party) in the wizard, plus the HST menu toggle | [04](phase-04-t1-default-apps-party-margins-and-fixes.md) | 4–6 (incl. 1 h ND30 Phụ lục I lookup) | 0 | C2 | ND30 clause lookup | PDF margin/numbering measurement per type, front and back; clause cited in code comment and help | M × M |
| T1 | 4 template and VBA deviations (all fixed) | [04](phase-04-t1-default-apps-party-margins-and-fixes.md) | 4–7 | 0–1 | C2 | none | `check-templates`, template-layout PDF measurement, VBA Writer 28/28 | M × M |
| T1 | Palette name, known-issue sweep, banner slot ratio | [04](phase-04-t1-default-apps-party-margins-and-fixes.md), [06](phase-06-t3-ribbon-engine-and-look.md) | 5–8 | 2 | C2 | none | named tests | L × M |
| T1 | Blurry icons P0: macOS rasterises `hst` at backing scale, `colibre_svg` fallback, icon-cache purge on version change | [05](phase-05-t2-ribbon-content-parity.md) (S7) | 2.5–3 | 1–2 | C1 (macOS) | none | VCL icon-cache sharpness metric at 1x/2x; owner Retina check R1 | L × H |
| T1 | Blurry icons P1: pixel-snapped 16 px Home/QAT glyphs, auto-snap 24/32 px, runtime sharpness check | [05](phase-05-t2-ribbon-content-parity.md) (S7) | 9–11 | 0 (icon zips) | C2 | P0; before T2 icons | fringe share at 16 px well below today's 0.68 median; owner design review D2 | M × M |
| T2 | Baseline, scorecard, parity spec | [05](phase-05-t2-ribbon-content-parity.md) | 5–7 | 0 | – | none | scorecard deterministic ±0 | L × M |
| T2 | Writer / Sheets / Slides commands, new tabs, Paste 32 px, labels | [05](phase-05-t2-ribbon-content-parity.md) | 14–20 | 7–8 | C2, C3 | spec | parity check, tabs, contextual, keytips | M × M |
| T2 | Launchers ↘ | [05](phase-05-t2-ribbon-content-parity.md) | 3–4 | 1 | C3 | Writer patch | dispatch per launcher, keytips | L × M |
| T2 | Icons for new commands | [05](phase-05-t2-ribbon-content-parity.md) | 6–10 | 0 | C3 | spec | coverage audit 0; owner sheets ×3 | H × M |
| T2 | Visible feature-search box (after design approval) | [05](phase-05-t2-ribbon-content-parity.md) (S5) | 1.5 design + 4–6 | 1–2 | C4 | owner approval D2 | diacritic-insensitive search from the box; shortcut; fits 1366 px with the banner | M × M |
| T2/T3 | Optional colourful (emoji-style) icon theme next to the classic 2 px theme | [05](phase-05-t2-ribbon-content-parity.md) (S7) | 2–3 design + 8–12 (recolour of the existing geometry, T2) or 25–40 (full new set, T3) | 0 | C5–C7 | owner approval D3; after the P1 snapping | theme selectable in Tùy chọn; coverage audit 0 for both themes, light and dark; owner sheets | M × M (T2) / H × M (T3) |
| T3 | Collapse ladder, Styles shrink and More, group tips, compact banner (client, feed field, server via the hstsystem session) | [06](phase-06-t3-ribbon-engine-and-look.md) | 22–33 | 13–22 | C5–C7 | content freeze D4 | scaling, home-fit, keytips; G2 | H × H |
| T3 | Owner-draw painting on 3 OS | [06](phase-06-t3-ribbon-engine-and-look.md) | 10–14 | 6–10 | C5–C8 | ToolBox hook | panel probes gtk3+gen; owner look G3 | H × H |
| T3 | Styles hover live preview | [06](phase-06-t3-ribbon-engine-and-look.md) | 11–16 | 4–6 | C6–C8 | spike G1 | unmodified + undo unchanged after hover | H × H |
| T3 | Slides in-ribbon effect galleries | [06](phase-06-t3-ribbon-engine-and-look.md) | 8–12 | 4–6 | C6–C8 | Slides content | gallery applies effect; a11y | H × M |
| – | Integration, RC1/RC2, publishing | [07](phase-07-integration-release-gate-and-publish.md) | 8–12 | – | RC1 (+RC2) | all | release gate | M × H |

**Totals:**

| Tier | Agent h | Local builds | Wall-clock with the parallel streams |
|---|---:|---:|---|
| T1 | 44–62 | 7–12 | D0–D2 to green, fixes through R2 (D6) |
| T2 | 42–62 (+ icon theme as T2: 10–15) | 9–11 | D0–D4, feature-search box D3–D5 |
| T3 | 51–75 (+ full icon theme as T3: 27–43) | 27–44 | D1–D10, mostly local build loops plus rounds R2 and R3 |

## Streams and file ownership
No two streams edit the same file. Full file lists are in each phase file. **S0 is the only writer of `patches/libreoffice/series`.**

| Stream | Scope | Owns (summary) |
|---|---|---|
| S0 captain | integration, slots, CI, RC, publishing | `series`, `VERSION`, `release.json`, docs, desktop and release workflows, `ci-quality.sh` |
| S1 PDF | T1 PDF and signatures | `PDFiumLibrary.cxx` + test, sdext pdfimport, xmlsecurity helper/hstpdf, `svl` cryptosign, PDF/signature tests |
| S2 Windows | T1 installer and names | solenv installer modules, scp2 registry items, `extensions/source/ole/servprov.cxx`, `sw/source/ui/vba/vbaapplication.cxx`, `shell/source/win32/spsupp`, MSI dialogs, `windows-smoke.yml`, `scripts/windows/*`, `check-msi-*.py` |
| S3 macOS updater | T1 updater | `update_install.py`, `update_helper_*.py`, `update_outcome.py`, `update_texts.py`, new `mac_app_location.py` |
| S4 product UX | T1 prompts, Party, palette, template and VBA deviations, sweep | `Jobs.xcu`, `welcome_job.py`, new `default_apps.py`, options page, `Addons.xcu`, `nd30_party.py`, `templates/**` and their generators, the VBA Writer sample/test files, palette patch, stale tests |
| S5 ribbon content | T2, feature-search box | the three `notebookbar.ui` content patches, vi `.po` for sw/sc/sd, `EnumContext`, `SfxNotebookBar.cxx`, `HstKeyTipTable.hxx`, ribbon data JSON, access-key files |
| S6 ribbon engine | T3 (+ banner ratio, compact banner) | `HstRibbon*`, `builder.cxx`, `toolbox*`, `tabctrl.cxx`, `PriorityMergedHBox.cxx`, `SidebarToolBox.cxx`, `HstRibbonKeyTips.cxx`, banner geometry, `StylesPreviewWindow.*`, sw preview slot, sd gallery, generators |
| S7 icons | T1 blurry icons, T2 icons, colourful theme | `icon-themes-src/hst/**`, icon build and audit scripts, `vcl/source/image/ImplImage.cxx`, `ImplImageTree.cxx`, the icon-cache purge hunk |

## Data flow (what crosses stream boundaries)
- **Patches.** A stream writes a new `.patch` file in its worktree, together with its tests. S0 appends the series line, runs
  `apply-patches.sh --check`, runs the local build in a slot, then merges. Committed patch bytes never change afterwards.
- **`.ui` content.** S5's content patches are frozen on D4 18:00. S6's generator reads the patched `.ui` and writes
  `hst-ribbon-scale-ui.patch` once. Fixes after that point are small appended patches.
- **Start-up prompts.** S3 exports `offer_move_once()`. S4's dispatcher calls it first, then the welcome dialog, then the
  default-apps prompt.
- **Windows installer checkbox.** S2 sets an MSI property, and S4's first-start logic reads the resulting registration state
  so that it does not ask again.
- **The CI cycle.** One commit of `main` produces the Linux, Windows and macOS builds, then windows-smoke and the runtime suite.
  Defects go back to the owning stream.

## Dependency graph
- S1, S2, S3, S4, S7 and the S5 spec work start on D1, with no blockers. S2 starts with the over-install spike.
- S4's start-up order needs S3's `offer_move_once()` (D1 evening).
- The S5 app patches go Writer → Sheets → Slides, because the keytip table and the snapshot are shared, and freeze on D3 18:00.
- S6: the pure ladder helper, painting of buttons and tabs, and the spikes start on D1. Ladder migration needs the content
  freeze (D4). The galleries need the Slides content (D3). The compact banner needs the feed field agreed with the
  hstsystem session (request on D0).
- The feature-search box needs owner approval (D2 17:00). The colourful icon theme needs owner approval (D3 17:00) and
  the P1 snapping in the build script.
- RC1 (D5 14:00) needs every stream merged and the feature freeze (D5 12:00).
- Publishing needs R2 signed and the owner's approval.

## Schedule (Asia/Saigon), from Sat 2026-11-07 11:30
Local build slots in the shared tree run one build at a time and are handed out by S0. Each CI cycle builds all three
platforms from one `main` commit and then runs windows-smoke, about 4–5.5 h in total. The usual pattern is one cycle at
13:00–14:00, landing in the evening, and one at 21:00, landing overnight.

| Day | Streams at work | Local build slots | CI | Owner |
|---|---|---|---|---|
| **D0 Sat 11-07** from 11:30 | All 7 streams launch (briefs below). S2 over-install spike; S1 stamp + watermark; S7 icon P0; S3 diagnose (c); S4 start-up dispatcher; S5 baseline + spec; S6 ladder helper + hover spike. S0 asks the hstsystem session for the compact-banner feed field | 13–15 S1 · 15–16 S7 · 16–18 S1 · 18–24 S6 / S5 | Spike smoke about 15:00 · **C1 21:00** (T1 batch 1) | – |
| **D1 Sun 11-08** | T1 fixes from C1; S1 signature reason; S4 Party + palette + template deviations; S5 Writer; S6 engine on the fixture; S7 P1 snapping. S5 feature-search box design (1.5 h); S7 colourful icon theme design (2–3 h) | 08–12 S1/S4 · 12–24 S6 / S5 | **C2 21:00** (T1 complete, for R1) | – |
| **D2 Mon 11-09** | T1 fixes from R1; S5 Sheets; S6 Writer Home migration on a copy, painting of buttons and tabs | S1/S2/S4 fixes 10–13 · S5 / S6 after | **C3 21:00** (T1 fixes + Writer content) | **R1 08:00–09:30** (C2: all T1, Retina icons). 17:00: feature-search design, 16 px glyph sheet, icons batch 1 (30 min). G1 hover-spike result 18:00 |
| **D3 Tue 11-10** | S5 Slides + launchers; S6 painting, galleries spike; S7 batch 2 | S5 morning · S6 afternoon/night | **C4 21:00** (T2 content wave + feature-search box start) | 17:00 colourful icon theme design + icons batch 2 (30 min) |
| **D4 Wed 11-11** | S5 feature-search box, **content freeze 18:00**; S6 generator run 18:00–21:00 (one appended patch); S7 batch 3 + colourful theme start | S5 morning · S6 afternoon/night | **C5 21:00** (T2 complete + T3 wave 1) | 17:00 icons batch 3 (15 min) |
| **D5 Thu 11-12** | S6 ladders on all tabs, painting; S5 scorecard fixes; compact banner client; S7 colourful theme | S6 most of the day | **C6 13:00** (for R2) | G2 19:00: ladder + painting screenshot matrix on Linux (30 min) |
| **D6 Fri 11-13** | Fixes from R2; S6 hover preview + Slides galleries | S6 | **C7 21:00** | **R2 08:00–10:00** (C6): T1 acceptance, T2 tour, first look at T3 on Win + Mac |
| **D7 Sat 11-14** | S6 T3 fixes; S7 colourful theme batches; compact banner end to end with the server | S6 | **C8 21:00** | Colourful theme sheet 17:00 (15 min) |
| **D8 Sun 11-15** | S6 T3 fixes; S5 scorecard ≥ 80 % run | S6 / S5 | **C9 21:00** (for R3) | – |
| **D9 Mon 11-16** | G3 on Linux: every `check-ribbon-*` green, scorecard ≥ 80 %; docs | S6 fixes | – | Screenshot review 19:00 (30 min) |
| **D10 Tue 11-17** | Fixes from R3 | fixes | **C10 21:00** | **R3 08:00–09:00** (C9) T3 look and behaviour on Win + Mac (date to confirm, Q1) |
| **D11 Wed 11-18** | **Feature freeze 12:00**; S0 version 1.0.0, release notes, docs | 08–12 last fixes | **RC1 14:00 → about 19:30**, then all smoke scenarios and the full runtime suite overnight | – |
| **D12 Thu 11-19** | RC1 evidence; fixes queue | fixes | **RC2 21:00** only if needed | – |
| **D13 Fri 11-20** | Fixes from R4 | – | **RC2 14:00** if R4 found issues | **R4 08:00–11:00** acceptance on RC1 (date to confirm, Q1) |
| **D14 Sat 11-21** | S0 publishing: draft → download → hosting → feed → website | – | – | **Publishing approval 09:00**; post-publish update test (30 min) |
| **D15–D17 Sun 11-22 to Tue 11-24** | Buffer for a failed RC2 or round R4 | – | RC3 if needed | Re-check |

## Verdict (option B)
- **T1 and T2 are on track to finish early.** T1 is green for R1 on D2 and is closed by R2 on D6. T2 is done by the
  content freeze on D4; the feature-search box follows on D5.
- **T3 sets the release date.** It needs 27–44 serialized local builds, two real-machine rounds (R2 for the first look,
  R3 for acceptance) and the server side of the compact banner. The full scope is publishable on **Sat 2026-11-21**, with
  Sun 11-22 to Tue 11-24 as buffer for one failed RC or round.
- **The colourful icon theme is the scope item that can move the date.** Recolouring the existing geometry fits as T2.
  A full new set (T3, 25–40 h) runs in S7 in parallel and fits by D11 only if the owner approves the design on D3.
- **Switches are rollback safety only.** Every T3 feature ships on. A switch is turned off only if a release-blocking
  defect appears after RC1 and the owner agrees.
- **Accelerators the owner could still add:** a larger Windows runner, which costs money, or a second local build tree
  (32 GB is free now, but it would halve the CPU per build).

## Risks (plan level)
| Risk | L × I | Mitigation |
|---|---|---|
| Disk fills again during the T3 build loops | M × H | 32 GB free after the cleanup; S0 checks before each slot and keeps at least 15 GiB |
| One build tree serializes S1, S5 and S6 | H × H | Slot calendar; `.ui`-only rebuilds; T3 behind switches; T1 slots first |
| A broken stream blocks a shared CI cycle | M × H | Merge only after the local build and focused tests are green; S0 can drop a commit before dispatch |
| R3 or R4 dates slip | M × H | Each round's checklist is ready the day before; one buffer day per round in D15–D17 |
| The server side of the compact banner is late (hstsystem session) | M × M | Agree the feed field on D0; the client tolerates a missing field and shows the normal banner until the server ships |
| The colourful icon theme as a full set | M × M | Design decision on D3; it runs in S7, which builds icon zips only and does not use the build tree |
| The over-install fix fails in CI | M × H | Spike on D1; fallback: keep "gỡ bản cũ trước" plus Windows left out of the feed, as for beta.5 (owner decides) |
| Owner review queue (icons, matrix, look, R1, R2) | M × M | Fixed review times in the schedule; small batches |
| CI flakes (the Windows first-document crash flake, the Slides close abort) | M × M | Re-run once; known flakes are listed in the evidence |

## Backwards compatibility and migration
- Documents: no format change. The ribbon state is computed, not saved.
- Profiles: the palette rename falls back to the default palette. The T3 switches are new keys with defaults.
- Windows: beta.1–5 are replaced in place (phase 02). External scripts that use `Writer.Application`,
  `Calc.Application` or `com.sun.star.ServiceManager` must switch to the HST names. This was the owner's decision
  ("no fallback"); it is stated in the release notes.
- macOS: beta.5 users who run from the .dmg must drag the app to Applications once (the old updater cannot do it).
- Linux: an apt upgrade from `1:1.0.0~beta.5-1` to `1:1.0.0-1` (`docs/BUILD_MATRIX.md`, epoch rule).
- Updates: beta installs follow the newest of beta and stable, so they are offered 1.0.0 (`update_logic.py:9`).

## Test matrix (summary; detail per phase)
| Level | What |
|---|---|
| Unit | PDFium conversion, sdext import, signature classifier, MSI table checks, updater location and outcome, prompt order, Party margins, ladder helper, scorecard arithmetic, keytip table |
| Integration (Linux runtime, Xvfb) | `check-pdf-viewer`, `check-digital-signature`, `check-update-*`, `check-defaults`, `check-templates`, every `check-ribbon-*`, `check-style-gallery`, scorecard, access keys |
| CI end to end | the 3-platform builds; windows-smoke (6 scenarios + COM); deb lifecycle and coexistence; macOS sign and notarize |
| Real machines (owner) | R1, R2, R3 and R4 checklists in phase 07 |

## Rollback
- Per item: append a reverse patch, or revert the stream's extension commits.
- T3: turn the switch off (rollback safety only; every feature ships on).
- After publishing: re-deploy the previous signed feed. A broken 1.0.0 is fixed forward as 1.0.1.

## Open questions for the owner
1. **Q1 Rounds R3 and R4.** Proposed: R3 on Tue 2026-11-17 08:00 (about 1 h, T3 look and behaviour) and R4 on Fri
   2026-11-20 08:00 (2–3 h, final acceptance on RC1). Do these dates work?
2. **Q2 Colourful icon theme scope.** Is it a recolour of the existing glyphs (T2, about 8–12 h), or a full new set (T3,
   about 25–40 h)? The design sheet comes on D3 17:00.
3. **Q3 Feature-search box placement.** Where should it go: in the tab row to the right of the tabs, or in the Công cụ
   group? The design sheet comes on D2 17:00.
4. **Q4 Windows snapshots.** Can the Windows PC take snapshots between the beta.4 and beta.5 over-install legs, or is a
   reinstall acceptable?

## Owner answers (2026-11-07 11:10)

1. **Option B:** full scope (T1 + T2 + T3), and the release date moves to about 2026-11-21 to 11-24. No 1.0/1.1 split.
2. **Windows automation names:** HSTOffice ServiceManager, Writer and Sheets only. No new Slides object.
3. **Real machines:** a Windows PC and a Mac are available Mon 2026-11-09 08:00 and Fri 2026-11-13 08:00. The schedule must add later real-machine rounds for the extended date.
4. **Party documents:** "In hai mặt" in the Văn bản hành chính wizard, plus an HST menu toggle for existing documents. Approved.
   **Owner, 11:19:** the "In hai mặt" option must cover ALL administrative documents (the ND30 state types too), not only Party documents. Party documents keep mirrored margins on duplex (05-HD/VPTW IV.4.2). For ND30 types, look up what ND30/2020 Phụ lục I says about two-sided printing and its margins (e.g. whether the left and right margins swap on even pages). Use mirrored margins only if the decree calls for them; otherwise duplex only sets the print option, page numbering and the even/odd page handling. Cite the clause.
5. **Leftover beta.5 deviations, all fixed in 1.0.0:**
   - body top 20.61 mm;
   - công văn bottom 282.7 mm;
   - the danh-muc copy moving 1.3 mm;
   - VBA Writer at 25/28.
6. **Disk cleanup:** done 11:12. About 23 GB of stale session scratch and partial artifact zips were removed; 32 GB is now free (84 % used).
7. **File view:** the beta.5 drop-down panel settles decision 13. No full-view redesign.
8. **Compact banner below 1280 px:** must be done for 1.0.0, including the feed field and the system.hasontech.vn side.

## Stream launch briefs
These rules apply to every stream:
- Work in a worktree of `origin/main`. The `/home/office` checkout is dirty, and `git pull --autostash` is not allowed.
- Do not edit `patches/libreoffice/series`. Hand the patch file and the series line to S0.
- Do not change committed patches.
- Local builds run only in S0's slot, as hstbuild under the lock.
- No Microsoft or LibreOffice names in user-facing text, and no thick one-sided borders.
- End with Status DONE / DONE_WITH_CONCERNS / BLOCKED / NEEDS_CONTEXT.
- Reports go to `/home/office/plans/reports/`.

| Stream | Phase file | Files owned (summary; full list in the phase) | First task | Done check |
|---|---|---|---|---|
| **S1 PDF** | [phase-01](phase-01-t1-pdf-viewer-and-signatures.md) | `vcl/source/pdf/PDFiumLibrary.cxx`, `vcl/qa/cppunit/PDFiumLibraryTest.cxx`, sdext pdfimport tree, `xmlsecurity/source/helper/pdfsignaturehelper.cxx`, `xmlsecurity/source/hstpdf/*`, `xmlsecurity/inc/strings.hrc`, `svl/source/crypto/cryptosign.cxx`, vi `xmlsecurity`/`sfx2` `messages.po`, `check-pdf-viewer.py`, `pdf_samples.py`, `check-digital-signature.py`, `signature_*.py` | Write `hst-pdfium-bgrx-colour.patch` (`N32BitTcRgbx` → `N32BitTcBgrx` in the BGRx branch) plus the red-fill CppUnit test for `nAlpha` 0 and 1; build in the D0 13:00 slot | The PDFium CppUnit test passes, and `check-pdf-viewer.py` shows red > blue in the stamp area for the #FF0000 sample |
| **S2 Windows** | [phase-02](phase-02-t1-windows-installer-and-names.md) | solenv installer modules (`upgrade.pm` etc.), msi templates, `scp2/source/{ooo,writer,calc}/registryitem_*.scp`, `extensions/source/ole/servprov.cxx`, `sw/source/ui/vba/vbaapplication.cxx`, `shell/source/win32/spsupp/*`, `windows-smoke.yml`, `scripts/windows/smoke-*.ps1`, `check-msi-*.py` + tests, `check-windows-smoke.py` | Spike design A': add a windows-smoke input for an edited MSI. On the runner, edit the beta.5 MSI tables (legacy OnlyDetect row → `HSTLEGACYPRODUCTS`; type-51 CAs `REINSTALLMODE=amus`, `VC_REDIST=0`, after FindRelatedProducts in both sequences), then run `upgrade-from-beta4`, `hst-first` and `commands` | `upgrade-from-beta4` finds 0 missing files; the log shows no VC143 component installed and no "Disallowing" for HST files; `hst-first` and `commands` pass |
| **S3 macOS updater** | [phase-03](phase-03-t1-macos-updater.md) | `update_install.py`, `update_helper_cmd.py`, `update_helper_scripts_mac.py`, `update_outcome.py`, `update_texts.py`, new `mac_app_location.py`, the matching `tests/unit/test_update_*.py`, `check-update-install*.py` | Diagnose (c): in dry-run mode with a read-only bundle path, find why no failure outcome is recorded; write a failing unit test that reproduces it | The unit test fails on main for the identified cause; the report names the exact line |
| **S4 product UX** | [phase-04](phase-04-t1-default-apps-party-margins-and-fixes.md) | `Jobs.xcu`, `welcome_job.py`, new `default_apps.py`, options page, `Addons.xcu`, `nd30_party.py`, `nd30_page.py`, `templates/**` and their generators, VBA Writer sample/test files, palette patch, the stale tests listed in the phase | (1) Write the start-up prompt dispatcher (order: crash → mac move hook → welcome → default apps → update) with unit tests; S3's `offer_move_once()` is a stub until S3 delivers. (2) In parallel, look up ND30/2020 Phụ lục I on two-sided printing and margins and write the duplex rule table per type (ND30 types and Party), with the clause cited | (1) The unit tests prove one modal prompt per start and the snooze rule; the menu-order test still passes. (2) A report in `plans/reports/` gives the rule per type, each with its clause (ND30 Phụ lục I section; 05-HD/VPTW IV.4.2 for Party), and lists any type with no rule |
| **S5 ribbon content** | [phase-05](phase-05-t2-ribbon-content-parity.md) | the three `notebookbar.ui` content patches, vi `sw`/`sc`/`sd` `messages.po`, `*Commands.xcu`, `EnumContext.*`, `SfxNotebookBar.cxx`, the sw header/footer context, `HstKeyTipTable.hxx`, `data/ribbon/office-parity.json`, `launchers.json`, `l10n/vi-overrides.jsonl`, `access-keys-snapshot.json`, `ribbon_scorecard.py`, `check-office-parity.py`, `check-ribbon-{tabs,contextual,home-fit,keytips}.py`, the feature-search box | Phase 00: write `ribbon_scorecard.py` + unit test and measure the baseline on the existing 5e49d28 build in the shared tree (no rebuild) | Two runs give the same score (±0); the baseline JSON and Markdown are in `build/` and the summary is in a report |
| **S6 ribbon engine** | [phase-06](phase-06-t3-ribbon-engine-and-look.md) | `HstRibbon*`, `builder.cxx`, `toolbox*`, `tabctrl.cxx`, `PriorityMergedHBox.cxx`, `Library_vcl.mk`, `SidebarToolBox.cxx`, `HstRibbonKeyTips.cxx`, `HstRibbonPalette.*`, `NotebookbarTabControl.cxx`, `HstBannerGeometry.hxx`, `StylesPreviewWindow.*`, the sw preview slot, the sd gallery, `generate-ribbon-{scale,look}.py`, `scaling-ladders.json`, the switch schema, `check-ribbon-{scaling,panel,banner}.py`, `check-style-gallery.py`, `test_ribbon_scaling.py` | Write the pure ladder helper `vcl/inc/HstRibbonScaling.hxx` (no LibreOffice types) with `tests/unit/test_ribbon_scaling.py` (monotonic, exact boundary, overflow, empty ladder) | `test_ribbon_scaling.py` passes; no build is needed for this step |
| **S7 icons** | [phase-05](phase-05-t2-ribbon-content-parity.md) (S7 part) | `icon-themes-src/hst/**`, metadata, `build-hst-icon-theme.py`, `audit-hst-icon-coverage.py`, `tests/brand/test-hst-icon-theme.py`, `vcl/source/image/ImplImage.cxx`, `ImplImageTree.cxx`, the icon-cache purge hunk, the colourful theme | Blurry-icon P0 patch: the macOS `_svg` guard (`ImplImage.cxx:67-77`) accepts `hst`/`hst_dark`; fall back to `colibre_svg`/`colibre_dark_svg`; purge the icon cache on a version change | The local build passes; under `GDK_SCALE=2` and the gen backend the cached rasters are 2x; the macOS check is queued for C1 and R1 |
| **S0 captain** (coordinator) | [phase-07](phase-07-integration-release-gate-and-publish.md) | `series`, `VERSION`, `release.json`, docs, desktop/release/quality workflows, `ci-quality.sh` | Publish the D0 slot calendar; request the compact-banner feed field from the hstsystem session | Slots posted; the request is acknowledged |

## Owner answers (2026-11-07 11:26)
- **Real-machine rounds:** any time; earlier rounds are welcome. R3 on 17/11 and R4 on 20/11 are confirmed, and S0 may call extra rounds.
- **Windows PC snapshots:** always available.
- **Codex GPT 6 Astra:** approved for small, verifiable tasks on its own branch, with every diff reviewed by Claude before merge. The owner also wants a comparison of Codex against Claude for the icon/emoji artwork, and Codex's version is used if it looks better.

## Owner decisions (2026-11-07 12:17), design review
1. **Developer tab ("Nhà phát triển") is removed.** Its commands (macros, VBA editor, form controls, XML/add-in items) merge into the "Phần mở rộng" tab as groups. No separate Developer tab in Writer, Sheets or Slides. Owner: S5.
2. **Feature-search box, option A:** a box in the tab row placed right AFTER the last tab (now "Phần mở rộng"). It stretches to fill all the remaining space up to the ≡ button. It shrinks when contextual tabs need room and collapses to a magnifier icon. Keys: Shift+Esc and Alt+Q, with Q reserved in KeyTips. Owner: S6 for the tab-row widget, S5 for the popup anchoring and KeyTip reservation.
3. **Default icon style is "Hiện đại (nhiều màu)"**, and it must be pixel-crisp (2 px stroke at 24 px, snapped). "Cổ điển" remains an option.
4. **Colourful set:** Codex's aesthetic, but every icon must keep the SAME shape and silhouette as the classic HST glyph, just adding colour. Examples: Xóa định dạng = an eraser; Màu nền đoạn văn = a square bucket. Use Claude's V2 as the shape reference. It covers all ~455 icons so the tabs never mix styles. Owners: Codex draws, S7 integrates and checks sharpness, the owner reviews batch 1 (Home + quick access).
5. **Icon-style choice lives on a NEW Options page "Giao diện"**: "Kiểu biểu tượng: Hiện đại (nhiều màu) / Cổ điển". Owner: S4 (options page). S7 provides the hst_modern / hst_modern_dark packs and the SymbolStyle values.
- **Owner 12:29:** reuse upstream (Colibre) icons wherever HST has no glyph; draw new ones only for commands with no icon in any theme (S7 batch W1). The hst_modern coverage gate covers HST's own masters only; other commands fall back to Colibre in both styles.
- **Owner 12:40:**
  - Modern batch 1 style accepted.
  - "Xóa định dạng" becomes a white eraser (white body, ink outline; in dark mode a light body with a light outline that keeps contrast).
  - ↘ dialog launchers stay, Office-style (no Bảng tạm launcher).

## S0 status (2026-11-07 13:10)
- S4 done on s4/product-ux (3440273, eef7aa9, 544982b, c7baeaa); series to append: hst-vba-word-paragraph-scope.patch, hst-palette-own-name.patch. Resumed for: offer_move_once first (and no default-apps prompt on macOS outside /Applications), sweep items, harness hide-welcome fix.
- Codex c1 (d3f2bed) and c3 (1306822) accepted; c2 fixed (66b6ed1). c2 resumed: suppress space-before at page top (AddParaTableSpacingAtStart=false) for all types, muc-luc layout test grows rows.
- Owner question: "Diện mạo" (core) next to new "Giao diện" page — rename?
- S6 engine shots sent to hstsystem (13:15). Integration note: vi sfx.mo also needs a full l10n rebuild for STR_HST_TAB_SEARCH (delete workdir MoTarget sfxvi.mo with xscvi.mo).
- S6 D0 done (10 commits to 8a492f4, 6 series lines, tab-search-strings after S1). Resumed 13:20: collapse engine, G1 hover-preview spike build, Slides transitions gallery. Owner Qs: compact slot y; 2 px selected-tab bar.
- S5 D0 done (19264fd, 825f675, b5c382b, ecb43e0); baseline scorecard 57.3 %. Writer patch appends AFTER S6 collapse ladder. S5 owns chart rows, Page Color controller, Header/Footer + Pivot contexts (separate patches, droppable). Resumed 13:25.
- Owner 13:38: compact banner keeps per-app vertical centring; 2 px selected-tab bar OK.
- Owner 13:40: keep the Options page name "Giao diện".
- S1 review fixes done (59e27e9, 4505ded, 48990d6); 3 series lines unchanged. Resumed 13:46: show unverified signer for sig 6 when /Contents is inside the file.
- S0 integration 14:15: worktree /home/wt-s0-integ, branch s0/integration (7bcd0ed) = main + s2/windows + s1/pdf + codex c1 + c3; series 180 lines; unit 743 OK. Series --check queued on the lock. Next: S3+S4, S7, S6, S5, c2.
- 14:20 series --check on integration: all 7 new patches apply cleanly, exit 0.
- Owner 14:30: keep R2 on Fri 13/11; no early CI; C1 stays 21:00 as planned. Keep coding.
- 14:42 owner bug: ND30 dialog lags when switching fields → debugger on fix/nd30-field-lag (from s4/product-ux); target 1.0.0.
- 14:47 owner bug: ND30 dialog field text not vertically centred, descenders clipped (y) → same debugger/branch.
- 14:58 owner: upstream LibreOffice icons look much sharper; consider using them. Comparison (beta.5 hst / 1.0.0 hst / hst_modern / colibre, VCL 1x+2x + metric) running; decision A/B/C to owner after.
- 15:15 integration 1ea91fb = + s3/mac-updater + s4/product-ux (b74d5da, 2d06012); series 182; unit 827 OK; --check clean. Pre-existing failures (update-lock ribbon button, digital-signature harness, dialogs-writer hang/autofit, fixed ports) → fix/suite-failures agent.
- 15:35 integration 6aaa101 = + s6/ribbon-engine (12 lines; series 194); unit OK; --check clean. Disk cleaned 12→21 GB. S5 (80.8 %) lines wait for S6 hst-step generator patch. S6: generator, H&F context, Slides gallery control. S5: keytip false positive, feature-search patch, Pivot.
- 15:40 S5 feature-search patch a18c253 (after S5 five lines; S6 ladder-order + scale-ladders after). Mac shortcut Option+Cmd+K (Option+Q types a character). Home "Tìm tính năng" button removed, kept in Trang đầu ▾ menu. Keytip "Ô" false positive fixed 9b331c4.
- 15:45 icon comparison (review page v36): sharpness HST beta.5 68 %, HST classic 1.0.0 30 %, HST modern 22 %, Colibre 22 %, Sukapura 23 %. Gap is weight/contrast, not sharpness. Agent recommends B + ~7 redraws. Waiting owner choice.
- Owner 15:47: icons B+C — keep HST Hiện đại default with heavier/darker ink + redraw ~7 softer glyphs; "Cổ điển" option becomes Colibre (SVG) layered with HST glyphs for HST-only commands (+ dark).
- 15:55 integration c59731a = + codex c2 (b6b0967, gap paragraph accepted); unit OK. Motto-line checks → poppler rewrite pending on c2.
- 15:55 shared tree leftover (S6 STR_HST_TAB_SEARCH in vi sfx2 .po) blocked S5 slot → S6 to clean+verify. S5 new: pivot-context (1a40662), header-footer-tab (c87b09c). Proposed order: S6 12 → S5 five → S6 ladder-order, scale-ladders → S5 feature-search, pivot-context, header-footer-tab. Codex c11/c12 done 13:07, not intaken → S7 agent to intake with new ink.
- Owner 16:00: default-apps box ticked (hst-msi-default-apps-ticked.patch, integration); Zalo compact banner eSpace logo OK; no upstream gerrit; new signed PDF sample /home/img/7667.SKHCN.CNTT.29.10.2026.signed.signed.signed.pdf; Slides 2nd gallery → Codex if safe; Codex review S2+S6 (Claude verifies).
- 16:10 integration e938740 = + c2ad91a (header rules via poppler, no silent skips; 202 cases 0 fail). Next for c2: rules under titles/summaries. Signature-check silent skips → suite-fix agent.
- 16:15 owner re-stressed: diagonal watermark text in signed PDFs must stay faint in every path (viewer, print, Draw, signed output, Draw export) → S1 with per-path pixel checks.
- 16:20 Codex reviews: c13 (S2) 2 findings, both false positives in integration context (series by S0; marker read by S4 default_apps). c14 (S6) 8 findings; #1 hover preview drops direct formatting (verified), #5 banner generatedAt reuse (verified), #7 int overflow (verified), #3/#4/#6/#8 plausible → S6 to fix. Verdict: Codex review useful; brief it with integration context next time.
- 16:25 integration + c2 2f4decd (title/summary/subtitle rules measured, 0 fail). c1–c3 complete.
- 17:20 integration: + fix/suite-failures (update-lock was stale harness; digital-signature via Draw; dialogs-writer hang fixed; free ports; silent skips → BLOCKED); + ci fix: windows-smoke PowerShell parse via bash. ci-quality: 4 files over 199 lines → Codex c16. AutoFit 3+ columns product bug → fix/autofit-columns. S5 round 3: 81.8 %, D3 down due to S6 ladder folding early; feature-search, pivot, header/footer tabs done; S5 rescore waits for S6 ladder fixes (build8). S5 caused the 15:37 .po overwrite via a symlinked scratch dir (cleaned).
- 17:30 Codex c16 line-limit split verified (unit OK, authored-lines 0) and merged: integration 9a4eb82. render-banners --check not runnable here (playwright browser mismatch, same before split).
- 17:55 integration bb518bd = + s7/icons (3 lines; ink, c11/c12 393 masters, hst_classic Colibre) + s1/pdf (watermark group opacity, 7667 fixture, encrypted-PDF viewer signing message). Codex c17 eChatbot brand (f22a4e1, accent #0b6fc1, ink #172b3f, tint #f3f6f9); c18 chibi running. Owner Qs: upright paintbrush; encrypted PDF signing in viewer.
- Owner 17:52: encrypted-PDF signing in the HST PDF viewer IN 1.0.0 (→ S1); upright Format Painter brush approved.
- Owner 17:55: after the eChatbot banner is rendered, send it to the hstsystem session to update system.hasontech.vn.
- 18:10 integration 4107ae0 = + fix/autofit-columns (hst-table-autofit-whole-table.patch; series 199). Encrypted-PDF signing permissions: owner delegated → option A (Acrobat practice): bit 9|6 for existing field, 4&6 for new field, else refuse with message + permissions-password unlock keeping original encryption.
- 18:30 integration + fix/nd30-field-lag (Tab focus trap in type list; one-line fields sized to platform height). Lag was a focus trap, not latency. R1: check ND30 dialog on Mac M2 2x + Windows. probe/nd30-field-lag-mac remote branch left (delete needs owner OK).
- 19:00 integration 1cd0886 = + fix/nd30-integration (test import-order fix; line splits); unit OK, authored-lines 0. Plan: ~20:30 ci-quality on integration, then fast-forward main and dispatch C1 (mode=full) at 21:00.
- 20:00 integration f6f05c5 = + eChatbot banner (new brand + chibi, generatedAt 2026-11-07T12:45:00Z) + S1 encrypted-PDF signing (hst-pdf-sign-encrypted.patch); series 200; --check clean; ci-quality 122/0. C1 at 21:00: ff main → integration, dispatch desktop-linux/windows/macos mode=full, then windows-smoke.
- 20:25 S6 merge-ready 093f119 (round 3 + all review fixes; 25 lines incl. S5). S5 to merge S6, resolve feature-search test conflicts, append the 25 lines, combined build + checks → into integration for C2 (Sun 21:00). C1 tonight = integration f6f05c5 (no ribbon chain). Codex c15 brief ready for Slides animations gallery.
- Owner 20:55: eChatbot banner new design approved (hstsystem may publish).
- 21:00 eChatbot banner live on system.hasontech.vn (hstsystem 88a3a02, feed generatedAt 13:58:29Z). Asked hstsystem to publish compact art for the other 6 items (client shows only items with compact art in compact mode).
- 21:02 C1 dispatched on main f6f05c5 (main fast-forwarded from f2e6cbd): Linux 42379540221, Windows 42379543709, macOS 42379546729, Quality 42379525554. windows-smoke auto-dispatches with run_id after Windows succeeds.
- Owner 21:15: approved publishing compact art for the other 6 banners on system.hasontech.vn → sent to hstsystem.
- 21:45 C1 first attempt failed at patch step on all 3 OS: hst-ribbon-tab-search-strings.patch .po hunk made against overlaid shared-tree .po (CI applies to pristine translations tarball). Fixed in 141a9f7 (entry moved before versions-dialog entries; verified on pristine 26.8.1.1 tarball + shared tree). Whole series verified against pristine sources. C1 re-dispatched: Linux 42381457863, Windows 42381460249, macOS 42381462878. One flaky unit error under load (passed on rerun). LESSON: patches touching translations/source/vi must be checked against the pristine tarball (scratchpad/pristine/vi-only.py).
- 21:35 owner screenshot /home/img/vbhc.jpg (Windows): ND30 type list still overpainted by hovered fields (white boxes). Linux-only verification missed it. Likely VCL sibling no-clip + Windows hover repaint → make the list a real popup. Assigned debugger a5527 (fix/nd30-type-popup), verify via Windows/macOS CI probes.
- 22:15 integration + s5/ribbon-content 10a39b9 (S5+S6 ribbon chain, 227 series lines; scorecard 82.5 %; home-fit 34/44, D3 0.68 open). For C2 Sun 21:00. apply-patches --check reverse-loop bug (does real patch -R) → to fix.
- 22:40 integration + fix/nd30-type-popup b1ad7ae (type list is a FloatingWindow popup; Windows probe 0% leakage hover/repaint; macOS repaint clean). For C2.
- 00:40 C1 result: Linux ✓, Windows ✓, macOS ✓ (build). windows-smoke 42394190859 ✗ all jobs: SPSupport ProgID CLSID empty (5 install-path jobs); commands job: open scalc/document tabs/help root. Debugger assigned (fix/c1-windows-smoke).
- 02:55 integration e157940 = + fix/c1-windows-smoke (smoke SPSupport check follows CurVer; crash-dump capture; new patches hst-windows-sharepoint-unregister-both-views, hst-style-box-disposed-window). Full 229-line series applies to pristine 26.8.1.1 (except known dictionaries hunks not downloaded). Open: icon-theme → style box timer crash root cause (mitigated, not proven); C1 MSI still stamped 1.0.0-beta.5/1.0.0.500 — decide R1 build version before C2.
- Owner 05:17: no rc/beta stamp; builds are 1.0.0 now (owner uninstalls old office before testing). release.json → 1.0.0 (build 10000).
- Owner 05:24: test builds stay 1.0.0; the PUBLIC release will be stamped 1.0.1 so test installs (1.0.0) auto-update. Bump VERSION + release.json to 1.0.1 at feature freeze; website/notes/feed say 1.0.1.
- 05:40 Codex c19 (apply-patches --check fix, + fuzz inside applied prefix by S0) merged f7bc59c; --check on shared tree: 173 applied + 56 apply, exit 0. Codex c15 animations gallery committed on codex/c15-slides-animations → S6 to build/verify.
- 05:40 Owner: pull work forward. C2 dispatched NOW on main f7bc59c (Linux 42421255466, Windows 42421258315, macOS 42421261292); windows-smoke ×3 auto after Windows. S5 started R2 ribbon round (home-fit, Styles gallery, D3). Test builds for the owner: GitHub Actions artifacts (owner = maintainer; never give GitHub links to users).
- 06:00 R1 checklist published https://claude.ai/artifact/GREZT3g3tagzYM9CUXNzef (download links filled when C2 done; GitHub run artifact links for the owner only).
- 05:50 target release 1.0.1 Tue 10/11 (proposed to owner). Codex c20 S4 review: 7 medium findings → S4 fix/s4-review. docs-manager preparing 1.0.1 notes/site/feed drafts on release/1.0.1-prep. c21 (S5 review) running.
- 06:00 S0 decision (per owner rule "labels when room"): Home at 1485 keeps Styles gallery, Format Painter/Clear icon-only; labels when they fit (~1920); at 1366 gallery → Kiểu button before Clipboard folds. S5 found 6 commands missing image property (hst-ribbon-command-images.patch).
- 06:10 release/1.0.1-prep pushed (notes docs/releases/v1.0.1.md, site 1.0.1 via /tai/<platform> redirects, help pages, feed draft update/1.0.1-draft/, checklist publish-1.0.1-checklist.md). Merge into integration at RC1 (Mon); site deploy only at publish via remote-5f with owner approval. Beta channel cleared after beta.5 files are deleted.
- 06:20 integration + s6 79fd170 (Slides animation gallery 26/26, disposed-window guards in both galleries); series 233; --check clean; unit OK. S6 → R2 engine (ladder order option A, banner y per app, 1280 off-by-one, heights).
- 06:40 integration + fix/s4-review (7 Codex findings fixed). ci-quality 135/1: two S6 animation test files over 199 lines → S6.
- 07:00 integration + s5/ribbon-r2 (command-images, accessibility-groups; scorecard 84.2 %). D6 criterion changed: gallery ≥2 tiles at 1485, ≥4 at 1920, Kiểu button OK at 1366. Waiting S6 R2 engine. C2 still building.
- 07:10 disk cleanup 16→23 GB (s1, c1-smoke, s7-icons, update-outcome). Orphan oosplash PID 1782370 (9 days, from deleted scratchpad/o4, this session) — kill denied by classifier; owner may stop it.
- 07:15 C2: macOS ✓; Windows build ✗ (make exit 2 at step 14078, 4511 s) → debugger a521 (fix/c2-windows-build). Linux running. Smoke not dispatched.
- 07:20 C2 Windows error: CommandPopup.cxx:562 MSVC C2440 (typed_flags cast) in hst-ribbon-feature-search.patch → corrected (353d4dc). main 9b6c879; Windows rebuild 42429097550; smoke ×3 auto. a521 pre-scanning new C++ patches for other MSVC pitfalls.
- 07:30 a521 MSVC pre-scan: no further compile pitfalls found in post-f2e6cbd patches; link stage awaits run 42429097550.
- 08:00 integration + S6 R2 f205246 (group-button rung, tools-first, constant heights/banner y per app, 1280 frame fix); series 241; --check clean. Follow-up to S5: Paragraph must stay visible at 1485 (add compact rung; gallery collapses first); Writer Tools grid 129→120 px so heights match.
- 08:25 Slides Paragraph at 1485 short 130 px: approved late rung "Công cụ" → bare ▾ (S6, ~64 px) + S5 Find/Select-All move (~50) + ≥20 px from Slides Font group. Writer fixed (173 px, banner y 52, Paragraph visible at 1485).
- 08:50 integration 5f340ed + S6 tools-bare rung (2 lines); --check clean. Waiting S5 r3 trim for Slides 1485. Windows C2 rebuild still running.
- 10:40 C2 Windows rebuild 42429097550 ✓ (MSI artifact 13602367861 linked in checklist); Linux ✓; macOS ✓. windows-smoke 42443280207 running, 42443331988 pending (one cancelled by concurrency).
- 10:55 internal test drafts (maintainer-only, fast CDN): v1.0.0-test.1 (Windows MSI from 42429097550 @9b6c879), v1.0.0-test.1.mac (macOS arm64/x86_64 + Linux deb @f7bc59c). Delete both drafts after testing. Tag regex forbids "-" in suffix.

- 08/11 10:5x: s5/ribbon-r3 merged into s0/integration (cf46f7c), with the series order tools-rows → paragraph-compact → bare lines. hst-ribbon-home-tools-rows.patch regenerated with -U10, because at 3-line context it falsely reverse-applied on pristine → "inconsistent tree" → CI would fail. Fresh-tree apply OK; unit tests 971 OK. D6 0.625/0.80, assigned to S6: two_tiles_1485 (rung experiment, otherwise accept 1 tile) and keyboard_apply (fix). more_popup deferred out of 1.0.1, probe kept.
- 08/11 11:2x: s6/d6-keyboard merged (f36dd95; hst-style-gallery-keyboard-apply: Enter/double click apply the style, arrows page across). two_tiles_1485 reverted (~112 px short, 1 tile accepted for RC1). S6 to rescore D6 for all 3 apps on a clean build. A debugger is on the Windows smoke "help root exists" failure: the office exits after tab_checks.
- 08/11 12:4x: Windows smoke "help root exists" root cause (debugger): the ToolBarManager 50 ms update timer runs on the main thread while a UNO thread is inside RemoveControllers (on Windows, dispose releases the SolarMutex) → the half-disposed SvxStyleToolBoxControl::FillStyleBox crashes (exit 255 = second fault, no dump). Fix hst-toolbar-no-update-while-removing-controllers merged (625dc19). Added unit test test_patch_series_complete (a patch file missing from series). Windows full build 42451657161 at 625dc19; next: smoke with commands ×3–4. Lesson: the integ worktree had been detached by `git checkout HEAD~0`; check `git status -sb` before pushing.
- 08/11 13:5x: owner's R1 Mac M2 feedback:
  - (1) no move-to-Applications question (M1);
  - (2) no default-apps question (M2);
  - (3) the ND30 "Loại văn bản" popup doesn't follow mouse hover on macOS;
  - (4) owner didn't find the Cổ điển/Hiện đại choice; it is at Tùy chọn ▸ HST Office ▸ Giao diện ▸ Kiểu biểu tượng, not "Giao diện người dùng";
  - (5) Start Center thumbnails of signed PDFs show the diagonal stamp dark.
  Debuggers dispatched: Mac R1 for (1)–(3), PDF thumbnail for (5). Everything else on the Mac checklist OK.
- 08/11 14:06 OWNER DECISION: Cổ điển becomes the default icon style, Hiện đại the option. Assigned to S6, in the same slot as the Change Case icon and the rescore.
- 08/11 14:1x: owner asked whether today's Mac issues also hit Windows. Windows parity debugger dispatched: options pages, start-up prompts on starts 1–3 (MSI checkbox on/off), ND30 hover, signed-PDF thumbnail (synthetic PDF only; the owner's file is never uploaded). It also adds these checks to windows-smoke permanently and runs the toolbar fix smoke ×3–4 on build 42451657161. Gap found: options pages and start-up prompts were tested on Linux CI only.
- 08/11 14:3x: signed-PDF thumbnail fixed, merged 4c05628 (hst-pdf-viewer-recent-thumbnail). Cause: HST PDF never wrote a thumbnail, so it kept the Draw-import one; that one is dark when made by an import without the opacity patch (older builds). Fix: the viewer stores a PDFium page-1 thumbnail on each open; stale ones refresh when the file is next opened. The fix still needs a compile at full series state: the next full CI build (RC1).
- 08/11 14:5x: OWNER APPROVED: Codex writes the automated R1 checklist (c22, worktree /home/wt-r1-auto, branch test/r1-auto): r1-auto-windows.yml and r1-auto-macos.yml (quarantined dmg, launch from the dmg, fresh profile, real OS input, synthetic PDFs only). New rule: no build goes to the owner before r1-auto passes on both OSes; the owner keeps only owner-only items (USB token, look).
- 08/11 15:4x:
  - **S6:** the Change Case icon was redrawn in all themes (the 118 px text button came from S6's stale theme packs; CI was fine). Cổ điển is the default (hst-icon-theme-classic-default) and the gallery keyboard cursor is fixed. Merged aa1586f.
  - **Slot 26:** 1 tile at 1485 with 23 px left over; keyboard 8/8; scaling 24/24 in both styles; home-fit 72/72; scorecard 90.5%, D3 0.851. D6 is 0.857 with more_popup deferred, as decided earlier.
  - **r1-auto:** merged ba6b3ee. M2 now allows the welcome on the first start from /Applications, with the default-apps question on the next start (matches the one-modal-per-start design). First runs: Windows 42463692515 on build 42451657161, macOS 42463695091 on build 42421261292.
  - **Review page:** v41, adds the Cổ điển and icon section.
- 08/11 15:5x: Mac R1 debugger results:
  - **ND30 hover:** a bug on every platform (a plain listbox has no mouse-move-select). Fixed in Python, merged 0a7c745.
  - **Move question:** not reproducible on CI, including a quarantined/translocated launch; most likely the ask-once marker move-offered=1.0.0 was already there. Waiting for the owner's data.
  - **Default-apps question:** by design (the copy is not in /Applications, and the beta profile's "Để sau" snooze survives deleting the app). Follow-up: make the ask per release.
  - **Blank Giao diện page:** not reproducible. Hypothesis: the owner clicked the parent node; follow-up assigned.
  - Note: probe overlays on the macOS bundle need the compiled-python cache dirs removed.
- 08/11 16:0x: Windows parity results:
  - **Root cause of blank HST option pages and missing start-up questions on upgraded profiles:** the extension description.xml was "1.0.0" in every build, so dp_manager never re-registers the extension and old profiles keep beta.5's component list. Fix: build-extensions.py stamps a per-build version. Merged with the Windows parity checks (ui-parity, unticked, old-profile scenarios) at 4232b0d.
  - **Toolbar crash fix confirmed:** command smoke 34/34 in 4 of 4 runs, 0 crashes.
  - **COM automation step:** red since before (HSTOffice.ServiceManager, "not implemented"); debugger assigned.
  - **Full builds of all 3 OS at 4232b0d:** Windows 42465399901, macOS 42465402287, Linux 42465404605. Next: r1-auto on both platforms with these builds.
- 08/11 16:2x: macOS CI confirms the stale registration is the cause of the owner's Mac issues 1, 2 and 4 (probe 42465489581; the earlier probe used a beta.5 test build, not the published 5e49d28). The version stamp fixes all three from start 1. The per-release default-apps ask is merged (b984aed). Parent-node hypothesis refuted. TODO: r1-auto macOS needs an old-profile (published beta.5) scenario, as Windows has.
- 08/11 17:3x: the first r1-auto runs were harness failures, not product results:
  - Windows: windows-tools.ps1 was never committed (my commit glob); fixed in 2909ae9.
  - macOS: the run hung to the 120-minute timeout.
  - macOS build 42465402287 failed at sign: the macos-signing environment allows only main. Re-dispatched on main as 42470998955 (2909ae9).
  - Debugger assigned to make r1-auto green on both platforms, plus a macOS old-profile scenario using the published beta.5.
- 08/11 19:2x: COM automation smoke fixed (3 test bugs: PowerShell's COM binder hits the bridge's E_NOTIMPL type info, Documents is a method, and the modal welcome on the default profile); merged a762cb2. Deferred past 1.0.1: a bridge patch for PowerShell member syntax (upstream behaves the same). Open: skip the start-up prompts for automation-started offices.
- 08/11 to 10/11: weekly usage limit paused work; the r1-auto debugger stopped mid-run. 10/11 09:3x: full builds green on all 3 OS: Win 42465399901 (4232b0d), mac 42470998955 (2909ae9, main), Linux 42465404605. r1-auto debugger resumed.
- Release date: Tue 10/11 is NOT met. Remaining gates: r1-auto green on both OS → RC1 (merge release/1.0.1-prep, bump to 1.0.1, full CI + smoke + r1-auto) → owner acceptance → publish.
- 10/11 14:5x: RC1 prep merged into main at 0c28492: release/1.0.1-prep merged; VERSION and release.json are 1.0.1; the notes add the animations gallery, gallery keyboard, Cổ điển default, Change Case icon, upgrade-from-beta fix, Windows close crash and PDF thumbnail; help and website name Cổ điển as the default.
- r1-auto: no hangs. Windows 10/15, macOS 5/8, old beta.5 profile 20/20.
  - P1 (blocker): Windows office crashes when a document closes (W4/W9/W12). Debugger assigned.
  - P2 (owner question): English Windows gets an English core UI (vi langpack not installed by default).
  - P3: macOS doesn't reopen itself after the move. Debugger assigned.
  - Harness gap: no UNO accessibility for the ribbon on Win/mac, so W8/W9/W10/M4/M7/M8 fail; OS-accessibility reader assigned to the r1 debugger.
- Owner asked for progress updates in Vietnamese.
- 10/11 15:0x: owner reports:
  - HST PDF on Windows paints the selection as opaque navy bars over the text; debugger assigned (it also checks mac/Linux and the English viewer toolbar strings).
  - OWNER DECISION: the UI is Vietnamese by default and only a user change overrides it; fullstack dev assigned.
  - Asked hstsystem for user reports 002 and 003.
  - Owner asks what Windows 7 support would take; analysis given.
- 10/11 15:0x: hstsystem reports imageCompact live for all 7 banners (generatedAt 2026-11-10T07:57:44Z, verified 7/7 against the client code, DB backed up). Reading reports HSTO-000002/000003 needs owner approval in the hstsystem session (production DB); not done here.
- 10/11 15:1x: user reports, both beta.5:
  - HSTO-000002: Linux Mint 22.3 crash, "mở hai tab word, chỉnh lề", with empty systemInfo/log/crash. Debugger assigned: reproduce on current code, plus fix the empty crash payload.
  - HSTO-000003: Windows 11 en-US, "can't switch to Vietnamese UI". Same as P2 (vi langpack not installed); added to the Vietnamese-default task's acceptance.
- 10/11 15:2x: owner requests:
  - (a) Local diagnostics so reports carry real data: a rotating local log of HST exceptions and errors, crash capture with a crash marker, and reports that attach systemInfo, log and crash signature by default with an opt-out and a preview. Added to the HSTO-000002 debugger's scope.
  - (b) Windows right-click / Open with ▸ HST Sheets (and maybe Writer/Slides) takes long and seems hung; debugger assigned to test every launch route × app × build, then add them to CI.
- 10/11 to 11/11: Vietnamese UI default merged (cb4cb7a): hst-ui-language-vi-default (UILocale default vi; a user/admin choice wins) and hst-msi-vi-langpack (MSI always installs vi and en, including on upgrades). Windows full build 42786113915 green; windows-smoke 42881258266 is verifying the 3 HSTO-000003 cases. Agents hit the weekly limit and then a billing error; 6 resumed 11/11 02:0x.
- 11/11 02:2x: macOS reopen after move fixed and merged (65d5e4e). Cause 1: the Dock quickstarter's terminate veto (fixed by setting SuspendQuickstartVeto like Cmd+Q). Cause 2: the helper inherited URE_BOOTSTRAP/PYTHONPATH from the translocated bundle, so the reopened copy crashed (helpers now get a clean env). The same bug affected the macOS updater's quit-and-install; fixed by the same change but not tested end to end. Needs the next macOS build to confirm; r1-auto M2 to fail if it doesn't reopen.
- 11/11 02:2x:
  - **Windows smoke 42881258266 on the vi-default build 42786113915:** 9/9 scenarios green, incl. upgrade-from-beta5 with the vi cases, ui-parity-old-profile, commands and COM.
  - **Windows close crash:** two root causes proven from first-fault dumps:
    - W9: the feature-search popover's closed handler double-deletes CommandListBox when the view closes with search open (upstream bug).
    - W4: SidebarToolBox::ChangedIconHandler uses the empty frame interface of a closing frame during a close on another thread.
    Both patched and merged (4709363). Only UNO/automation closes are exposed; not reproduced by hand. W12 not captured yet.
  - **Full builds at 4709363:** Windows 42883707817, macOS 42883713643. Next: r1-auto W4/W9/W12 and M1/M2.
- 11/11 02:3x: HST PDF opaque selection (Windows only) fixed and merged (hst-pdf-viewer-translucent-highlight).
  - Cause: Windows OutputDevice::DrawTransparent(rect) goes to Skia privateDrawAlphaRect, which uses SkBlendMode::kSrc and so overwrites instead of blending.
  - Verified on Windows build 42784952212 (light and dark); windows-smoke has a new selection check.
  - Follow-ups (later): other DrawTransparent(rect) callers on Windows+Skia are still affected, so consider a vcl fix or upstream report; in Windows dark mode the PDF toolbar's "/ 1" label overlaps the search box and "Edit in HST Draw" is clipped.
- 11/11 02:4x: HSTO-000002 did not reproduce on Linux (current code or the published beta.5 deb) across every margin route and tab action; no root cause.
  - **Local diagnostics merged (77dde69):** rotating filtered log in the profile, session crash marker, per-OS crash signature (Linux fatal signal + faulthandler, macOS .ips, Windows event 1000), diagnostics ticked by default (owner request), and PRIVACY.md updated. The mac and Windows signature readers are only unit-tested.
  - **Follow-up:** HST document commands from the Start Center raise AttributeError; fix assigned.
- 11/11 02:5x: Start Center HST document commands now show 'Hãy mở hoặc tạo một tài liệu trước khi dùng lệnh này.' instead of AttributeError; diagnostics test hook gated by test mode. Merged 7dc1340.
- 11/11 03:4x: owner's checklist of 5 items:
  1. Crash info in reports: done (local diagnostics, 77dde69).
  2. Download counts on system.hasontech.vn, reconciled with Telegram: sent to hstsystem.
  3. Per-app shortcuts (Windows desktop/Start, macOS Dock launchers, Linux .desktop): fullstack dev assigned.
  4. "Calc threaded" is the About version-info line from vcl GetHWOSConfInfo.
  5. 26.8 engine version visible to users: items 4 and 5 merged into one "HST version everywhere" sweep (About, generator metadata, OS file versions, Info.plist, deb); fullstack dev assigned.
- 11/11 03:4x: download counts. Owner decided in the hstsystem session: downloads only (no telemetry); remote-5f counts on the office host from logs with one rule and serves daily aggregates at /stats/downloads.json (allowlisted); hstsystem pulls them for the dashboard and the Telegram report; the old bot counter retires. Relayed to remote-5f.
- 11/11 03:5x: downloads.json live on the office host (allowlisted to .158), recomputed every 5 minutes from logs. 31/10–10/11: 804 real downloads under the new rule, vs 1406 "Bấm tải" (302 clicks) and 1406 "Tải hoàn tất" (any GET 200, not unique) in Telegram. Nightly log gap fixed. The CI UA list stays empty (GitHub Actions IP ranges already excluded). Pending: hstsystem dashboard + Telegram; retiring the old Telegram lines after hstsystem's go; owner question on switching the public thong-ke.json counter.
- Ops route for docs (deployment guide): the download counter is /usr/local/lib/hst/hst-office-downloads.py (cron */5) on 103.122.221.239, publishing /stats/downloads.json; the nightly Telegram report is hst-office-stats.py at 23:58.
- 11/11 04:0x: remote-5f: the site deploys by hand with tar|ssh (never deletes), so server-only /stats/ and thong-ke.json are safe. Any future rsync deploy must use --exclude 'stats/' --exclude 'thong-ke.json'.
- 11/11 04:0x: OWNER DECISIONS: thong-ke.json moves to the new rule (relayed to remote-5f). Active machines counted both ways: (a) estimate from update-check traffic now; (b) an anonymous install ID with the update check from 1.0.1, with opt-out and PRIVACY.md updated.
- 11/11 04:1x: thong-ke.json switched (backups kept on the host). Landing page downloads: 1470 → 865 (804 site + 61 GitHub old betas). Windows 1235→689, macOS 188→138, Linux 47→38. Visits 2906 unchanged.
- 11/11 04:2x: hstsystem deployed the download stats page (f8a06bd, migration 0005; system.hasontech.vn/biz/hst-office-downloads), 804 rows matched exactly; first Telegram daily at 08:00. Step D (retire the old Telegram lines) relayed to remote-5f. hstsystem is confirming the active-machines metric with the owner directly (it reverses the earlier downloads-only choice).
- 11/11 04:3x: step D done on the host. downloads.json has updateRule/updateChecks/active30d. Active-machines estimate asOf 2026-11-11: 511 (Windows 417, macOS 82, Linux 13), IP-based. For 1.0.1, remote-5f plans installs30d from ?i=<uuid4>; the uuids never leave the host.
- 11/11 04:2x: OWNER DECISIONS: HST Draw gets the HST ribbon (S6 assigned: notebookbar, engine reuse, branding sweep, tests, screenshots); HST Base hidden everywhere but .odb still opens (added to the shortcuts agent). Draw ribbon is ~1-2 weeks; whether 1.0.1 waits for it is an open question for the owner.
- 11/11 04:2x: OWNER: 1.0.1 first; the Draw ribbon goes in 1.0.2. Base hide is in 1.0.1.
- 11/11 04:3x: hstsystem deployed 'Máy đang dùng (ước tính, 30 ngày)' (23f5979, migration 0006, owner-approved, DB backed up). 511 matches the source exactly; the Telegram 08:00 report includes it. TODO when 1.0.1 ships: tell hstsystem that installs30d is live.
- 11/11 04:5x: merged into main dd42f47:
  - **anonymous install ID:** ?i=<uuid4> on the manifest GET only; opt-out in Tùy chọn ▸ HST Office ▸ Cập nhật; core-schema lock patch; PRIVACY updated;
  - **per-app shortcuts:** Windows desktop and Start, macOS launchers in Contents/Helpers plus "Thêm vào Dock", Linux desktop copy;
  - **HST Base hidden** everywhere, .odb still opens;
  - **HST version everywhere:** generator HSTOffice/1.0.1, PDF/EPS/HTML producers, About shows "Sheets: tính đa luồng", 62 vi Calc/Impress strings renamed; interop exceptions documented.
  macOS build 42883713643 failed on a translations tarball SHA mismatch during download (transient). Full builds at dd42f47: Windows 42909750696, macOS 42909758359, Linux 42909766579; plan windows-smoke, r1-auto and the macOS launcher probe on them.
  Open questions for later: English UI Calc/Impress renames; versionrc ExtensionUpdateURL; keep the "HST Office" desktop shortcut; whether to copy the macOS launchers to /Applications.
- 11/11 05:5x:
  - **r1 OS-accessibility reader merged (06b20b2):** W8/W9/W10/W2 pass on Windows at 100% and 150%. The macOS M4/M7/M8 measurements pass but await a build with the vi default. M2 now fails when the app doesn't reopen itself.
  - **Windows right-click open hang fixed (7c2b69d):** HST start-up dialogs opened mid-load and held the import. They now wait until no visible frame is loading; 82/82 routes pass with an overlay; new r1 item W16.
  - **Main briefly red:** welcome_job lost `import traceback` in the merge; fixed in 5dec870 (it logs through diag_log now).
  - **macOS build 42909758359 failed:** wrong lipo argument order in make-app-launchers.py; fixed in 2c04246.
  - **Full builds at 2c04246:** Windows 42918028283, macOS 42918033788, Linux 42918039144. This is the RC1 candidate unless the PDF dark-toolbar fix lands first.
- 11/11 06:3x: S6 Draw ribbon done on s6/draw-ribbon (4 patches + 'Mở trong HST PDF'; slot 28: draw-pdf-edit 10/10, scaling 32/32, home-fit 97/97, Draw scorecard floors pass). HELD for 1.0.2. Decisions: force the viewer for 'Mở trong HST PDF'; 27 handler-less menu commands go to the 1.0.2 backlog. Freed 8 GB from my scratchpad (21 GB free).
- 11/11 06:4x: S6 added the 5th Draw patch hst-pdf-open-in-viewer-explicit (HSTPdfOpenInViewer=true bypasses the Options setting; slot 29, draw-pdf-edit 11/11). Branch s6/draw-ribbon 2aefd54 HELD for 1.0.2; series lines in order: hst-ribbon-draw, hst-ribbon-scale-ladders-draw, hst-ribbon-tools-bare-draw, hst-ribbon-draw-engine, hst-pdf-open-in-viewer-explicit.
- 11/11 07:1x: PDF dark toolbar fixed (leftover paint under the transparent viewer window; the viewer now paints its own background) plus hst-skia-alpha-rect-blend (Windows Skia drawAlphaRect overwrote instead of blending; Calc Text Import header was black). Verified on the branch's Windows build 42901355776. Merged to main. Current builds at 2c04246 lack it, so the RC1 build must be re-dispatched at the final head.
- 11/11 07:1x: RC1 candidate builds at 797fe85: Windows 42929299711, macOS 42929304060, Linux 42929308541 (the builds at 2c04246 were cancelled; the macOS one had already completed).
- 11/11 08:0x: macOS pre-RC runs on build 42918033788 (2c04246):
  - **r1-auto 42929394182:** M1, M2 (reopened itself; default-apps question on start 2), M5, M6, M7, M8 PASS; M4 SKIP (owner review); vi default confirmed on English macOS. M3 FAIL (CloseVetoException after the shell-opened docx; LaunchServices handlers OK). old-profile timed out downloading the beta.5 DMG.
  - **Launcher probe 42929399081:** launchers exist, signed, Gatekeeper OK, right module cold and warm, Dock pinning OK, Base hidden, .odb opens. FAIL: more than one office process, launchers stay running, the probe can't close the office.
  - Debugger assigned.
- 11/11 09:3x: merged fix/mac-rc1-findings (hst-ipc-new-document-no-wait; probe/r1 harness fixes; r1-auto-macos 42944258769 green). RC1 rebuild at 3ce40ed: win 42947117847, mac 42947121659, linux 42947125495. Early Windows checks on 42929299711 (797fe85).
- 11/11 09:4x: owner: no beta.5 mirror; Welcome-on-top deferred to 1.0.2; slow Windows splash → debugger on fix/windows-slow-startup.
- 11/11 10:2x: hstsystem confirmed (read-only) error-report API stores systemInfo/log/crash (limits match client) and the admin detail dialog shows all three (monospace, scroll, copy). Nothing needed before 1.0.1; optional: list marker for reports with log/crash, taller log block (owner to decide).
- 11/11 13:5x: mac RC1 build 42947121659 (3ce40ed, arm64 rerun after curl exit 18): r1-auto-macos 42974567478 green, launcher probe 42974571047 green (IPC no-wait patch verified).
- 11/11 14:4x: merged fix/windows-rc1-r1 (+series hst-priority-hbox-disposed-children, hst-pdf-viewer-print-frame-lock) and fix/windows-slow-startup (lazy extension, per-profile pyc cache, splash track). Final RC1 builds at 54b53ec: win 42981163516, mac 42981303627, linux 42981172695. After: windows-smoke install_paths, r1-auto-windows (procdump default + procdump=false), r1-auto-macos, launcher probe, startup-timing (RC1 vs 42929299711; plus mac 42929304060/linux 42465404605 baseline). Branches to delete later (needs owner OK, classifier blocked): probe/startup-timing, ci/windows-rc1-r1-build, probe/w12-close-under-print.
- 11/11 14:5x: owner OK: deleted probe/startup-timing, ci/windows-rc1-r1-build, probe/w12-close-under-print. 1.0.2 backlog: staple mac app before dmg (Gatekeeper first launch).
- 11/11 16:3x: hstsystem 83655c4 live: report list badges Nhật ký/Sự cố (hasLog/hasCrash flags), taller log block with line count. Owner's 3 new items (vi 'Cách tính', active machines vs range, menu renames) sent to hstsystem. Quality-green agent on fix/quality-green.
- 11/11 16:5x: hstsystem a7202a4 live: 'Cách tính' fully vi; active machines = fixed 30-day (labelled) + new daily 'Máy kiểm tra cập nhật theo ngày' panel following range; menus renamed Banner / Thống kê sử dụng (URLs unchanged). Per-window distinct counts would need remote-5f (not requested).
- 11/11 17:0x: Windows RC1 42981163516 failed: Cygwin flex 2.6.5 (released today) → sqlflex.cxx C3861 yy_fatal_error. Pinned flex 2.6.4-2 (sha512 from setup.ini) in build-windows.ps1 (ad1a8ac). Merged fix/quality-green (5457e8b; Quality green on PR #2). main 9da89af. Windows rebuild 43000471110; mac checks on 42981303627: r1 43000476270, probe 43000480933. Mac/Linux artifacts are from 54b53ec (product-identical; build-extensions output byte-identical).
- 11/11 17:1x: mac RC1 42981303627: r1-auto-macos 43000476270 green, launcher probe 43000480933 green; Quality 43000459482 green on main 9da89af.
- 11/11 17:4x: Windows 43000471110 failed at fetch: transient translations tarball SHA mismatch (flex pin worked: 'flex 2.6.4'). Rerun.
- 11/11 19:0x: Linux RC1 42981172695 green (54b53ec); startup-timing linux dispatched. Windows rerun 43000471110 in progress.
- 11/11 19:5x: owner approved HST4 (and HST5) for real-Windows acceptance via SSH key (account kiemtra); key /root/.ssh/hst-wintest_ed25519. Non-destructive: upgrade over 1.0.0, timing, r1, window-only screenshots.
- 11/11 20:0x: OWNER DECISION: publish 1.0.1 official tonight if all gates pass except USB-token signing (→1.0.2). Prepare publish (checklist) now.
- 11/11 20:1x: owner approved hosting quota 3072→4096 MB and archiving beta.5 after 1.0.1 verified; relayed to remote-5f.
- 11/11 20:16: remote-5f raised hasontech quota 3072→4096 MB (owner confirmed there; backup /root/backup-quota-20261111/), ~1600 MB free.
- 11/11 20:2x: Windows RC1 43000471110 green (9da89af). Dispatched windows-smoke 43028405602, r1-auto-windows 43028411174, startup-timing 43028417129.
- 11/11 20:4x: OWNER chose option A (rebuild linux 43029969555 + mac 43029975117 at 9da89af; publish ~01:00–02:00 12/11, release date 12/11; I proceed overnight under the publish-on-green approval). Owner approved root README update to 1.0.1.
- 11/11 20:5x: release/1.0.1-final 9eb64b2 ready (date 12/11, README 1.0.1, checklist release.yml cmd with commit 9da89af, win 43000471110, linux 43029969555, mac 43029975117). Run release.yml only after linux+mac green and mac r1/probe green on 43029975117.
- 11/11 20:5x: owner: HST4/HST5 idle 24/7 → 1.0.2: local incremental Windows build on HST5 (SSH-driven, no self-hosted runner).
- 11/11 21:1x: Windows RC1 r1-auto 43028411174: W1–W15 PASS at 100 and 150 (W12/W13/W15 fixed), W16 FAIL only 'double-click while closing → NO WINDOW' (sheets@100; sheets+slides@150). Evidence: the new scalc/simpress→soffice.bin starts at +1.4s and exits at ~11s without a window while the old office terminates → IPC request handed to a terminating office is lost. Pre-existing race (seen on 797fe85 too), no crash/data loss → 1.0.2 backlog. windows-smoke 43028405602 9/9 green. HST5 install blocked by Smart App Control (unsigned MSI, pre-existing) → owner decision on code signing cert. HST4 1.0.0→1.0.1 upgrade OK.
- 11/11 21:1x: OWNER: publish 1.0.1 tonight despite unsigned MSI; add SAC FAQ to site + known limitation; no paid code-signing cert (budget).
- 11/11 21:2x: SAC FAQ on homepage (#cai-dat-windows-bi-chan) + known limitation in notes, release/1.0.1-final 815b962.
- 11/11 21:2x: HST4 real-machine RC1: 1.0.0→1.0.1 upgrade PASS (profile kept, vi UI, Cổ điển), warm starts Writer 1.8–2.0 s / Sheets 1.5–1.7 / Slides 1.6–1.7, first start 10.8 s; 10 clean closes. 1.0.2 backlog: Controlled Folder Access toast on every start (soffice writes to Documents at startup; also in 1.0.0); terminate() veto in first ~2 s.
- 11/11 21:3x: startup-timing 43028417129 (same runner): RC1 warm 0.67–0.71 s vs old 0.92–0.94 s (−25%), first start 2.26 s vs 4.54 s (−50%); compiled before frame 0 (was 95). Stock LO 0.50, HST no-ext 0.49.
- 11/11 22:4x: HST4 found CRASH: first formula spreadsheet on a fresh profile crashes soffice (OpenCL init with old NVIDIA driver GT 730 / 456.71; WER bucket 1649460677314183863 KERNELBASE). Pre-existing (upstream UseOpenCL=true). Fix: StartupDefaults.xcu UseOpenCL=false (A/B verified). Asked owner: publish 9da89af tonight vs rebuild with fix (~05:00).
- 11/11 23:4x: Linux 43029969555 (9da89af) FAILED in coexistence check (runner DNS: could not resolve archive.ubuntu.com) → Linux must rebuild anyway (~3–4.5h), so option B costs no extra time. Merged fix/opencl-default (15b5bea, UseOpenCL=false) to main; rebuilding all three at 15b5bea: linux 43060587987, win 43060593422, mac 43060602039. Release commit becomes 15b5bea; update checklist run ids after builds.
- 12/11 02:4x: linux 43060587987 failed at 23:49 (apt DNS, Pillow step) — noticed late because the watcher was sequential. Rerun. Win 43060593422 + mac 43060602039 green at 15b5bea; checks: smoke 43090497289, r1-win 43090502418, r1-mac 43090507716, probe 43090513585. Lesson: watch builds in parallel, not sequentially.
- 12/11 03:1x: at 15b5bea all green: windows-smoke 43090497289, r1-auto-windows 43090502418 (16/16), r1-auto-macos 43090507716, launcher probe 43090513585. Waiting linux rerun 43060587987.
- 12/11/2026 06:14: 1.0.1 đã phát hành lên office.hasontech.vn (xem publish-1.0.1-checklist.md, mục Kết quả). main=7055a21.
