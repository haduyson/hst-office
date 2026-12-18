# Phase 01 spike: how citations are stored in the document (gate)

Date: 13/11/2026 (Asia/Saigon). Plan: `plans/261113-1200-hst-citations/`. Branch: `feat/citations` (worktree `/home/wt-citations`), pushed.

## Gate verdict

**PASS for option B (fieldmark `UNHANDLED` with code `ADDIN HST_CITATION {json}`), but only with one C++ patch.** On the unpatched 1.0.2 build, .docx round-trips, formatting, bulk updates and timings were all fine. Five editing and .odt defects would still have lost citations silently, so the fallback (option C) is not needed. The patch `patches/libreoffice/hst-citation-fieldmarks.patch` fixes all five. Four are verified on the local build `feat_citations-1c82d11d08`. The fifth (cursor right before a field) is fixed in commit `aaee69f`. The final build, `feat_citations-aaee69f4d8`, passes **72/72** checks in two consecutive runs, and real keys on Xvfb (Backspace and Delete, then Ctrl+Z) behave as intended.

## Defects found on the current build, all fixed by the patch

1. **Undo/Redo dropped the code.** If you delete a citation and press Undo, or press Undo then Redo after inserting one, the field came back without its code. It still looked like a citation but could no longer update. Cause: `SwHistoryTextFieldmark` did not store the fieldmark parameters. Fix: the history now stores them, and re-reads them just before removal, because an inserted field gets its code only after the insert Undo has been recorded.
2. **Undo of `.uno:TextFormFields` / `.uno:UpdateTextFormField` restored the result but not the code.** Fix: a new `SwUndoTextFieldmarkParameters` undo action is recorded inside the command's existing Undo group.
3. **Backspace right after a citation unwrapped it.** The field disappeared and its result stayed as plain text, with no warning. Fix: for `UNHANDLED` fields, the first Backspace (or Delete) selects the whole field, as Word does, and the second press deletes it. Ctrl+Z brings it back with its code. Verified with real keys on Xvfb.
4. **.odt reload deleted fields in footnotes, endnotes and text frames.** Cause: xmloff's `PopFieldmark` compared two UNO objects that stand for the same text and found them different, because `SwXFootnote::attach` does not cache itself. Fix: the check falls back to `createTextCursorByRange`, which checks by node position.
5. **A cursor right before a citation counted as inside it.** Typing, Enter or Delete there showed the read-only dialog. This also blocks typing at the start of a paragraph that begins with a citation. Fix: a collapsed cursor at the field start is editable, as it already is for form text fields (`pam.cxx`).

All 8 touched files were identical between the build tree and `upstream/libreoffice`. The patch dry-run applies cleanly, and every file passes `clang -fsyntax-only` with the build's include paths. `apply-patches.sh --check` reports that the `/data/hst-office-build/src/lo` tree is in a different series state. That is unrelated to this patch, and S0's builds applied it fine.

## Results per check (unpatched build → patched; final = aaee69f)

| Check | Unpatched | Patched |
|---|---|---|
| Insert in body (paragraph-style font), direct formatting, table, footnote; `<i>`/`<sup>`; font and size inherited; no extra paragraph | PASS | PASS |
| Multi-paragraph bibliography (one field, 3 paragraphs) | PASS (paste sets "Text body": the extension must restyle) | PASS |
| Bulk update in one Undo step, font kept | PASS | PASS |
| Undo of the update restores the codes; single-field update Undo | FAIL | PASS |
| Raw listing order (footnotes, endnotes, frames and headers come before the body) vs reading order from anchors | PASS | PASS |
| .docx save → reopen: 9.3 KB Vietnamese JSON code byte-exact, results, bibliography, fields in table/footnote/endnote/frame/header | PASS | PASS |
| .odt save → reopen | FAIL (footnote, endnote and frame fields lost) | PASS (all 5 containers) |
| Independent .docx read (stdlib XML + python-docx): `instrText` = code, correct visible text, no "ADDIN" visible, styles/table/footnote correct | PASS | PASS |
| Typing or deleting inside the result, partial selection across the field boundary: refused; cut–paste keeps the code; copy–paste keeps the code (duplicate `citationID`) | PASS | PASS |
| Delete/insert then Undo/Redo keeps the code | FAIL | PASS |
| Backspace after the field | FAIL (unwraps) | PASS (select, then delete; real keys too) |
| Typing or Delete right before the field | FAIL (read-only dialog) | PASS on aaee69f (text goes in front; Delete selects the field) |
| Tracked changes: recording switched off around the update → 0 redlines (left on: 10 redlines for 5 citations) | PASS | PASS |
| Timing in-process, 204 pages / 300 citations / 150 entries | scan 0.16 s, order 0.10 s, update 0.62 s, bibliography 0.11 s | 0.16–0.17 / 0.10 / 0.62–0.65 / 0.10 s (one `nice`d run under load: 0.47 / 0.28 / 1.01 / 0.29 s; only the ≤0.6 s no-change budget missed) |
| Word opens → saves → HST reopens | not tested (no Word available) | |

Over the UNO pipe from another process, everything is about 10× slower (scan 2–4 s). The extension's bulk work must therefore run in-process, which is how extensions run anyway.

## Findings that shape phase 04 (written into phase-04 "Giao diện UNO đã chứng minh ở phase 01")

- `.uno:TextFormFields` matches its `Fields` list by **raw mark order**. Every entry needs **both** `FieldCommand` and `FieldResult`: a missing `FieldCommand` wipes the code. Numbering uses reading order, which comes from the anchor of the footnote, endnote, frame or table holding the field.
- Bibliography paragraphs should use a document style named **"Bibliography"**. The built-in "Bibliography 1" is written to .docx under its UI name ("Thư tịch 1" in a Vietnamese UI) and comes back as a different style.
- Citation results should contain inline HTML tags only. Each `<p>` becomes a paragraph with the "Text body" style.
- Switch off tracked-changes recording around the update and restore it afterwards (owner decision: number updates are not recorded as tracked changes).
- Copy–paste duplicates `citationID`, so the refresh step must assign new IDs.

## Files (branch `feat/citations`)

- `patches/libreoffice/hst-citation-fieldmarks.patch` (new) and `patches/libreoffice/series` (+1 line at the end). Phase 06 owns `series`; the append-only conflict is trivial.
- `tests/runtime/check-citations-fieldmarks.py` (runner), plus `citations_fieldmark_uno.py`, `citations_fieldmark_sample.py`, `citations_fieldmark_checks.py`, `citations_fieldmark_edits.py`, `citations_fieldmark_perf.py`, `citations_fieldmark_inprocess.py`, `citations_docx_fields.py`. All files are ≤182 lines.
- `tests/unit/test_citation_fieldmarks_patch.py` (7 tests), `tests/unit/test_citations_docx_fields.py` (7 tests). Both pass; `scripts/check-authored-lines.py` passes.
- Plan: phase-01 results table, phase-04 interface section and the bibliography style change.
- No extension modules were touched; phases 02–03 run in parallel on `feat/citations-engine`.

## Evidence

`/data/hst-agents/citations/run-baseline/evidence.json` (unpatched), `/data/hst-agents/citations/run-1c82/evidence.json`, `/data/hst-agents/citations/run-aaee/` and `run-aaee-perf1/`, `run-aaee-perf2/` (final). Each folder also contains the saved `citations.docx` and `citations.odt` samples, plus `perf-300.docx`.

## Unresolved questions

1. Round trip through Word (open → save → reopen in HST) still needs an owner check or a Windows machine with Word. The sample is in the evidence folder (`citations.docx`).
2. The patch changes Backspace/Delete for every `UNHANDLED` field, including fields of other programs read from .docx (EndNote, Zotero-in-Word, unknown fields). They are now selected first instead of unwrapped. I consider this safer and Word-like; tell me if it should be limited to `ADDIN HST_` codes.

## Answers to the phase 01 questions

1. Word round trip: the coordinator tested it on Word 16 and asked for two changes. Both are in phase 04: duplicate `citationID` is re-keyed on update, and codes split over thousands of `w:instrText` runs are joined in linear time. HST reformats on command, update or save, not on open.
2. "Select first" on Backspace/Delete for all `UNHANDLED` fields: accepted by the coordinator and kept.

# Phases 04–07 (same branch, head `9da1777`)

Phases 04–06 are implemented and pushed: document fields and refresh, the six commands and their dialogs, icons, menu, search keywords and Alt+Shift+I. The detail is in each phase file's "Kết quả thực hiện" section. The ribbon "Trích dẫn" group belongs to the ribbon agent, which uses the command URLs unchanged.

## Phase 07 QA

| Check | Linux (.deb `9da1777`, no overlay) | Windows HST4 (MSI 0940ee4 + branch .oxt) |
|---|---|---|
| unit suite | 1544 OK | — |
| check-extensions, authored lines | PASS | — |
| check-citations-commands | 18/18 | 18/18 |
| check-citations-fieldmarks (round trips, Undo, edits, perf) | 72/72 | 72/72 |
| check-citations-dialogs (GUI, real Alt+Shift+I key) | 20/20 | not run (needs the console session) |
| in-process update, 300 citations / 150 entries | 0.66 s | 0.55 s |

- **Bug found on Windows and fixed in `9da1777`:** field results read back with CRLF between paragraphs. The bibliography therefore always looked out of date, and the save job rewrote it on every save. The fix normalises line endings in `citation_document.scan`. The runtime launcher also became portable (profile URL, `fundamental.ini`).
- **Windows install method:** `msiexec /a` into `D:\hst-test\citations` only. The installed 1.0.1 is untouched (its registration and binary date were checked). The test copy was removed afterwards.
- **Evidence:** `/home/office/plans/261113-1200-hst-citations/evidence/`, holding the JSON for both platforms and the dialog screenshots. The earlier `/data/hst-agents/citations/run-*` folders were deleted at cleanup.

Status: DONE_WITH_CONCERNS
Summary: Citation phases 01 and 04–07 are delivered on feat/citations at 9da1777. Every automated runtime check passes on the Linux .deb and on Windows HST4, and one Windows-only save bug was found and fixed.
Concerns/Blockers:
- The owner's manual acceptance (phase-07 criterion 3) is still open, and so is a hands-on check of the Windows dialogs.
- No macOS build has been tested.
- The 1.0.2 release notes for citations are not written; that belongs to the release owner.
- The ribbon "Trích dẫn" group is tested only after the ribbon branch merges.

## Update 14/11: the lookup UI, the Windows dialog check and the final QA (head `39ef7db`)

- **Online lookup** follows the privacy decision's §4.4:
  - only the "Tra cứu" and "Tìm theo dòng đã dán" buttons send anything;
  - a result only fills the form;
  - `/org.hasontech.hstoffice.Citations/OnlineLookup` = false turns both off, and the form says so;
  - the hint lines appear in vi and en;
  - the update check's proxy is used.
- **Tests for it:** `tests/unit/test_citation_lookup_ui.py`, mutation-checked, plus two runtime checks. PRIVACY.md now has the short text the coordinator gave; it is pending owner approval.
- **Engine merged to `7fbc5de`:** no contact address is sent by default, and busy services trigger a pause.
- **Windows dialog check:** `check-citations-dialogs.py --windows` with `citations_dialogs_win32.py`, run through `citations-dialogs-own-session.ps1`.
  - Keys go in as posted keyboard messages, because SendInput is refused in a disconnected session.
  - It found that the source form was 743 px tall on Windows; that is fixed (about 710 px).
- **Final QA of `39ef7db`:**
  - Linux .deb: commands 20/20, fieldmarks 72/72, dialogs 20/20. The first fieldmarks run hit the timing limit while the machine was loaded; the rerun passed.
  - Windows MSI c156 on HST4: 20/20, 72/72, 20/20, with Vietnamese labels.
- **Cleanup:** removed `D:\hst-test\citations-ui` and my scripts on HST4 and HST5, stopped Xvfb :187, and removed `/data/hst-agents/citations`. `kt-task.ps1` in `C:\hst-test\ps` on HST4 belongs to another agent and was left alone.
