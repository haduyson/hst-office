# Planning brief: HST Office rebuilt entirely in Rust

You are the planner. Write an execution-grade plan, not code. The plan will be split among several AI coding agents (Claude Opus workers) who build in parallel and must integrate cleanly.

## Owner decisions (binding, 18/11/2026)
1. Build a new HST Office fully in Rust: closed source (`LicenseRef-HST-Proprietary`); MIT/Apache-2.0/BSD/ISC/Zlib dependencies allowed with notices; no GPL/LGPL/AGPL; no copied MPL (LibreOffice) code.
2. **App order: PDF → Slides → Sheets → Writer.** Each app ships only when it is solid ("làm phần nào chắc ăn phần đó"). Until an app passes its gates, the existing LibreOffice-based HST Office stays the fallback, with a hand-off for unsupported files/features.
3. **PDF and Draw merge into one app, "HST PDF"**: View/Sign v1 → "Sửa" (edit) v1.1–1.2 → "Vẽ" (draw) v2. Drop 3D, fontwork, form controls and media from the Draw scope.
4. **Two first-class UI languages: Vietnamese and English.** The default is Vietnamese. Every string goes through the i18n system from day one; no hard-coded strings; tests run in both locales.
5. **UI/UX follows today's HST Office standard**: ribbon v3 rules, the "Bảng tin HST" banner 360–960 px, KeyTips, ribbon customization plus the "Sử dụng gần đây" tab. Design authority:
   - /data/hst-agents/ribbon-103-redesign/claude-final/de-xuat-chot-v3.md and mockup-chot-v3.html;
   - `git show origin/feat/ribbon-1.0.3:data/ribbon/ribbon-v3.json`;
   - `git show origin/feat/ribbon-1.0.3:tests/runtime/ribbon_v3_rules.py`;
   - the 1.0.3 ribbon-customization core design in /home/office/plans/261117-2258-hst-office-1-0-3/phase-4g-ribbon-customize-recent-brief.md.
6. **Reuse what HST built from beta1 to 1.0.3, selectively.** Every row of the feature inventory must map to a phase/crate, or be marked "dropped (owner to confirm)". HST-owned logic (Python extension, the 1.0.3 HST-owned C++ modules, data, specs, tests) is ported or reused. LibreOffice-patch behaviour is re-specified from the patch DESCRIPTION headers and rewritten clean-room.
7. **VBA:** own Rust interpreter, Excel object model first, then Word, then UserForm. Built-in VND()/USD() (shipping in 1.0.3 on LibreOffice) must exist in the Rust Sheets v1. Add-ins: .xlam/.dotm after VBA, XLL (UDF, Windows) later. No COM/VSTO, no Office Web Add-ins, no Power Query.
8. **No usage telemetry.** Crash reports only, as today.
9. **Coding starts after HST Office 1.0.3 ships** (T0). Team: 2–3 developers plus AI agents (unconfirmed; plan for this and show how the plan scales to 5).

## Read these inputs (all in /home/office unless absolute)
- plans/261118-1615-office-core-replacement-research/:
  - synthesis.md: all decisions so far;
  - report-claude-opus.md and report-codex-astra.md;
  - report-chitup-analysis.md: a Rust office competitor. Learn from its 73-crate layout and its failures;
  - report-vba-addins-draw.md;
  - **feature-inventory.csv and feature-inventory.md: 205 HST features; mandatory mapping input**.
- plans/261118-1700-hst-pdf-standalone/: the existing detailed HST PDF plan (plan.md, phase-01..08, research-notes.md). Make it the PDF track of the new plan. Reuse it; adjust it to the merged PDF+Draw scope and the shared workspace; do not duplicate it.
- plans/261118-1734-excel-function-gap/report.md, if it exists (Excel function gap list for Sheets).
- README.md and docs/ for current product facts.

**CLEAN-ROOM RULE:**
- Do NOT read LibreOffice source code or the diff bodies of patches/libreoffice/*.patch. Only their description headers (the text before the first `---`/`diff` line) are allowed.
- Do NOT read files under /data/hst-upstream.
- The plan itself must enforce the clean-room process: spec writers separate from implementers, a read log, similarity scans, and AI agents blocked from LibreOffice paths.

## What the plan must contain
Write into this directory (the current working directory):
- `plan.md`: the index, at most about 150 lines. Frontmatter: title, status: draft, created: 2026-11-18. Include:
  - the outcome;
  - non-goals;
  - the app tracks and milestones (T0-relative);
  - a dependency graph (mermaid);
  - acceptance criteria per app;
  - risks;
  - owner questions;
  - links to every phase file.
- `phase-NN-<slug>.md` files. Each has:
  - context;
  - requirements;
  - **crates/files owned (exclusive ownership per phase, so agents never edit the same files)**;
  - interfaces consumed/provided;
  - steps;
  - tests and validation commands;
  - go/no-go criteria;
  - risks;
  - rollback.
- Required phase content:
  1. **Foundation:**
     - repo `hst-core` (private) as a single Cargo workspace;
     - the crate map with layer rules (core crates free of UI; checked by a dependency-graph test plus cargo-deny);
     - coding standards;
     - error handling;
     - logging;
     - the CI matrix (Windows/macOS/Linux plus WASM check);
     - release profile hardening against reverse engineering: strip, `--remap-path-prefix`, LTO, `panic=abort` where safe, no secrets in binaries;
     - the clean-room process;
     - the golden sample corpora and visual/round-trip diff harnesses;
     - perf probes;
     - the Vietnamese IME test harness (missing today; it is a blocker).
  2. **Shared platform crates, with contracts defined up front:**
     - document model primitives, units and geometry;
     - text shaping and layout primitives (Vietnamese diacritics);
     - fonts, fallback and metric-compatible substitution (CHITUP's failure);
     - rendering (GPU with a CPU fallback that is remembered per machine);
     - the command system: stable command IDs mapped from today's `.uno:` command names in ribbon-v3.json, plus undo/redo transactions;
     - the ribbon v3 packer and layout crate, ported from the HST rules;
     - ribbon customization and the recent-commands store (a port of 4g);
     - **i18n**: choose and justify, e.g. Fluent (fluent-rs) vs ICU MessageFormat (icu4x); covers vi/en catalogs, plurals, number/date/currency formats for vi-VN and en-US, a pseudo-locale check, the string ID policy, translator workflow, and reuse of HST's existing Vietnamese glossary and translations (data/, extension locales);
     - settings and profile;
     - the updater (same channels/keys policy as today, or new keys; owner question);
     - crash reporting;
     - the installer per OS;
     - the hand-off protocol to the legacy HST Office;
     - accessibility (AccessKit);
     - printing;
     - clipboard;
     - file associations.
  3. **HST PDF track:** reuse plans/261118-1700-hst-pdf-standalone, adjusted to the merged PDF+Draw scope (v1 view/sign, v1.1–1.2 edit including Vietnamese text editing, v2 draw), plus the 4 inventory gaps:
     - D-001: Draw's PDF-editing ribbon;
     - D-002: PDF import that keeps watermark opacity and drawing order;
     - F-019: Explorer preview;
     - F-020: booklet export.
  4. **HST Slides track:**
     - PPTX import/export fidelity;
     - slide model;
     - layout and masters;
     - text and Vietnamese;
     - images and charts (read-only first?);
     - transitions and animations (scope tiers);
     - presenter mode;
     - slideshow, including the media-close crash lessons from 1.0.2 user reports;
     - export to PDF with a text layer (CHITUP exported images only);
     - templates;
     - the HST Slides features from the inventory (P-rows).
  5. **HST Sheets track:**
     - XLSX import/export;
     - the formula engine: evaluate IronCalc as a fork/base vs an own engine, with criteria; dynamic arrays and Flash Fill re-specified from HST's own 1.0.3 specs; the Excel function gap list; VND()/USD() and DOCSO/DOCTIEN/BODAU/TACHHO/TACHTEN;
     - charts;
     - printing;
     - the S-rows of the inventory.
  6. **HST Writer track:**
     - DOCX model;
     - Word-compatible layout engine (pagination, tables, floating objects, footnotes);
     - ND30 tools;
     - mail merge with Word-compatible rules (1.0.3 decisions);
     - equations (OMML plus the HST MathType 4–7 reader port);
     - citations;
     - TCVN3/VNI;
     - track changes;
     - the W-rows.
  7. **Cross-app tracks:**
     - VBA interpreter (tiers);
     - add-ins;
     - VND/USD;
     - the extension tools (E-rows);
     - updater/installer (I-rows);
     - ribbon/shell (X-rows).
  8. **Legacy coexistence and migration:**
     - how users get each new app while the LibreOffice-based suite still ships;
     - default app switching only after the gates pass;
     - the final retirement criteria for LibreOffice.
- An **inventory mapping file**: `inventory-mapping.csv` with columns `inventory_id, target_phase, target_crate, action (reuse/port/respec-rewrite/new-core/drop), notes`. Cover every one of the 205 rows.
- An **agent work-package catalogue**: `work-packages.md`. Small units of 1–5 agent-days, each with:
  - an ID;
  - the owning crate/files;
  - inputs (specs, tests);
  - the definition of done (tests that must pass);
  - dependencies.

  Integration rules:
  - trunk-based branches;
  - interface-first PRs (traits/types land before implementations);
  - contract tests per crate boundary;
  - a merge queue;
  - who reviews;
  - how conflicts are avoided (exclusive ownership).

  This is the key to "các tác tử chia nhau việc sẽ viết tốt hơn và dễ ráp vào hơn".
- Timelines as T0-relative ranges, with stated assumptions. Mark every guess "[Đoán]". Cite crate versions and licences checked today, with URLs.

## Style
Write the plan files in Vietnamese with full diacritics; identifiers, crate names and code stay in English. Be concrete and testable; no filler. Each phase file stays under about 200 lines.

Finish by listing the files you wrote and the open owner questions.
