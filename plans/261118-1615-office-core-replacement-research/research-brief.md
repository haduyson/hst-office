# Research brief: how to build HST Office's own office core (replacing LibreOffice)

## Context
- HST Office is a Vietnamese office suite (Writer, Sheets, Slides, Draw, PDF) built today on the LibreOffice 26.8 core.
  - That core is about 168,000 files and about 8.5 M lines, of which about 7.1 M are C++.
  - The installer is roughly 300–400 MB.
- HST's own layer is about 2–3 % of that:
  - 438 patches;
  - a Python extension;
  - new HST-owned modules: a MathType reader, dynamic arrays, a ribbon customization module.
- The owner (Hason Tech) wants to move toward an office suite that is 100 % HST's own code and replaces the LibreOffice core, mostly for code ownership and licensing freedom.
- Market reference the owner gave: "CHITUP Office", a Vietnamese suite whose installer is under 30 MB and is said to be fully featured. Find out what it really is and how it is built.
- The owner has heard of office engines being written in Rust or Go.

## Questions to answer, with sources and dates
1. **The current landscape (2024–2026)** of office suites and document engines, and how each is built:
   - language, rendering (native, canvas/WebGPU, web view), file-format engine and license;
   - at least ONLYOFFICE, Collabora/LibreOffice (incl. WASM), WPS, Google Docs/Sheets canvas rendering, Microsoft Office web (Fluid), Zoho, SoftMaker, Calligra, AbiWord/Gnumeric;
   - newer projects in Rust, Go, Zig or TypeScript (docx/xlsx/pptx engines, spreadsheet calc engines, layout engines, e.g. typst-like layout, cosmic-text/parley, formula engines, IronCalc, Univer, docx-rs, umya-spreadsheet, calamine, excelize);
   - anything else that is current.
2. **CHITUP Office:**
   - What it is: its origin, whether it is a rebrand or wrapper of another engine (e.g. WPS, ONLYOFFICE desktop, a web view), and how it reaches under 30 MB.
   - Its real feature and file-fidelity limits.
   - Its license.
   Only state what sources support, and say clearly when something is unknown.
3. **Architecture options for an HST-owned core.** For each, give pros and cons, the size, the effort and the risk:
   - (a) a native Rust core with its own layout and rendering;
   - (b) a TypeScript/WASM engine in a web view shell (Tauri or Electron), like ONLYOFFICE or Univer;
   - (c) a hybrid: a Rust core compiled to WASM plus a web UI;
   - (d) building on an existing permissively licensed engine (MIT/Apache) versus copyleft ones (ONLYOFFICE AGPL, LibreOffice MPL);
   - (e) staying on LibreOffice and replacing it module by module.
4. **The hard parts, quantified where possible.** For each one, say what existing open-source pieces cover it, and under which licenses:
   - Word-compatible text layout (line breaking, Vietnamese diacritics/shaping, tables, floating objects, footnotes, pagination);
   - DOCX/XLSX/PPTX import/export fidelity;
   - the formula engine (Excel compatibility, incl. dynamic arrays);
   - charts;
   - equations (OMML/MathType);
   - PDF export/signing;
   - printing;
   - accessibility;
   - Vietnamese input/IME;
   - legacy formats (.doc/.xls/.ppt, TCVN3/VNI fonts).
5. **A realistic roadmap for a small team (about 3–8 developers plus AI agents):**
   - which app first (e.g. Sheets or a PDF tool before Writer);
   - an MVP scope that is "good enough for Vietnamese offices and schools";
   - a parallel run with HST Office on LibreOffice during the transition;
   - time and cost ranges;
   - the go/no-go criteria at each stage.
6. **Licensing and IP:**
   - which components can be used in closed source;
   - clean-room needs, given that HST's team has read LibreOffice code;
   - the trademark side.

## Output
- Write in Vietnamese with full diacritics, using clear headings. Use tables for comparisons.
- Cite every factual claim with a URL and, if possible, a date. Mark guesses as guesses.
- Length: at most about 400 lines.
- End with a clear recommendation, and the 3–5 most important unknowns to verify next.
