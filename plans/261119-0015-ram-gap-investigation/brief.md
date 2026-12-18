# Brief: why HST Office holds more RAM than MS Office and CHITUP when opening a file (19/11/2026 00:15)

Owner request: two independent investigators, a Claude Fable agent and Codex GPT-6.2 Astra, each find the ROOT CAUSES of why HST Office uses more RAM than Excel 2021 and CHITUP Office when it opens a file, and each proposes fixes. Target: RAM on par with MS Office and CHITUP.

You work INDEPENDENTLY. Do not read the other investigator's report (`report-fable.md` / `report-codex.md` in this folder) until yours is written.

## Measured facts, HST4 (Windows 11, Xeon E5-2680v4, 32 GB), xlsx-ketoan 50 MB, medians of 3
| | Open | Steady RAM after open (WS / private) | Save | Save peak |
|---|---|---|---|---|
| Excel 2021 | 14.8 s | 297 / 284 MB | 10.8 s | 308 MB |
| CHITUP (Linux sandbox, 8 CPU) | 13.7–15.2 s | 249 / 209 MB | 7.9 s | 763 MB |
| HST 1.0.3 base | 29.5 s | 822 / 811 MB | 41.6 s | 2.52 GB |
| HST 1.0.3 + large-file patches 1-4 | 31.1 s | 823 MB | 27.8 s | 1.90 GB |

Already known (verify, do not trust blindly):
- Linux headless heaptrack, load of ketoan-50: heap peak about 662 MB. `svl::SharedStringPool` about 190 MB (original plus upper-case copy, because Vietnamese mixed case differs). The oox `SharedStringsBuffer` RichStrings, 93–126 MB, are alive during the load tail. OUString cell text is about 196 MB.
- Formula workbooks: each shared formula cell gets its own token-array copy until regroup (about 400 MB at 50 MB); a join-on-import patch exists.
- The xlsx save builds per-cell `XclExpCellTable` records and per-cell `XclExpString` copies; patches exist.
- HST does NOT recalculate on open (`OOXMLRecalcMode` = never).
- CHITUP is a native Rust app (its own engine; crates zip, lz4, image, resvg, tiny-skia, fontdb). Details: `/data/hst-agents/chitup-analysis/report.md`.
- For docx: about 1.75 KB per paragraph in the Writer model (SwTextNode 464 B, SwTextFrame 344 B, per-cell box formats, and so on). All frames are created at load.

## What to answer
1. **Breakdown of HST's steady RAM after opening ketoan-50** (about 820 MB), compared with Excel's 297 MB and CHITUP's 250 MB:
   - the empty-process baseline (HST with an empty sheet open);
   - cell storage (`ScColumn` / mdds blocks), strings (cell text, SharedStringPool and its upper-case copies), attributes and patterns, row heights;
   - drawing and layout caches, undo, import leftovers, allocator overhead and fragmentation (glibc arenas vs Windows heap).

   Give numbers per bucket, with the method you used.
2. **Root causes, ranked by bytes:** why each bucket is larger than it needs to be (data-structure design, duplication, eager creation, leftovers, allocator), with file:line evidence in the LibreOffice 26.8.3.1 + HST sources.
3. **The same for docx** (docx-text, or the realistic 1,000-page set), against Word if numbers exist.
4. **Proposed fixes,** each with:
   - the estimated MB saved at 50 MB;
   - the risk and blast radius (ABI, threading, file-format output, undo, collaboration features);
   - the effort;
   - whether it can ship safely in 1.0.3 (cut-off 19/11 18:00) or needs a longer release.
5. **An honest gap analysis:** how close each fix set gets to Excel and CHITUP, and what part of the gap is structural (the LibreOffice architecture: UNO, VCL, the per-cell model) and cannot be closed by patches.

## Inputs
- **Sources:**
  - pristine `/data/hst-upstream/dl-26.8.3.1/` tarballs; `/data/hst-upstream/libreoffice-26.8.3.1` is PARTLY patched, so do not trust it as pristine;
  - HST patches: `/home/office/patches/libreoffice/` and `series` (read-only), and branch `perf/large-file-1.0.3` (`git -C /home/office show origin/perf/large-file-1.0.3:...`).
- **Fixtures:** `/data/hst-agents/bench-103/fx/` (ketoan, docx), corrected xlsx in `/data/hst-agents/large-file-103/fixtures-v2/`.
- **Builds:**
  - an extracted HST 1.0.3 package at `/data/hst-agents/bench-103/app-hst/opt/hst-office1.0`;
  - the large-file worker's package `/data/hst-agents/large-file-103/pkg/b061`;
  - symbols in `/data/hst-agents/large-file-103/syms/`.
- **Earlier measurements:** `/data/hst-agents/large-file-103/runs/` (heap/, steady/, perf/, snap/).

## Rules
- Read-only with respect to the repository and all branches: no commits, no pushes, no edits under `/home/office` (except your report in this folder) or other agents' folders. You may run HST headless or with Xvfb, heaptrack, perf or valgrind massif on THIS server under your own scratch folder `/data/hst-agents/ram-gap-<you>/`. Use your own profile dir and a free UNO port, and kill only processes you start.
- Never build LibreOffice on this server. Never touch the Windows test PCs. Ask S0 if you need Windows numbers.
- Never print secrets.

## Output
Write `report-<you>.md` in this folder (`report-fable.md` or `report-codex.md`), in Vietnamese with full diacritics, at most about 200 lines. Include:
- the breakdown table;
- the ranked root causes with evidence;
- the fix list (MB, risk, effort, ship-in-1.0.3 yes/no);
- the gap analysis;
- the open questions.

End with:
Status: DONE | DONE_WITH_CONCERNS | BLOCKED
