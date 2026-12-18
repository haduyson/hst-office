# Writer: Backspace deletes a whole selected table (table-delete-103)

Owner approval 20/11 16:44; owner decision (via S0): exactly like Word, NO dedicated shortcut, no accelerator hook.

## Result
- Branch `fix/writer-table-backspace-1.0.3` (base rc/1.0.3 b1b94421), pushed. Deliverable: the patch file + runtime check; series NOT edited.
- Series line to add (end of the series, after `hst-recovery-first-copy-registered-modified.patch`):
  `hst-writer-backspace-deletes-selected-table.patch`
- Build-only branches (series line included, for the queue): `build/writer-table-backspace-green` (2c10aed6), `build/writer-table-backspace-red` (4d53c709, tests without the hook). Delete them after merge.

## Root cause
Backspace (.uno:SwBackspace -> SwBaseShell::ExecDelete FN_BACKSPACE -> SwWrtShell::DelLeft) treats a table-mode selection like any selection: `Delete()` clears the selected cells' content. Nothing in the path ever removes the table; only Table > Delete > Table (FN_TABLE_DELETE_TABLE -> SwFEShell::DeleteTable) does.

## Fix (hst-writer-backspace-deletes-selected-table.patch)
- Hook (LO files, 5 lines): `sw/source/uibase/shells/basesh.cxx` +3 (include + `if (hst::DeleteWholeSelectedTable(rSh)) break;` at the top of `case FN_BACKSPACE`), `sw/Library_sw.mk` +1, `sw/CppunitTest_sw_uibase_wrtsh.mk` +1.
- HST-owned (LicenseRef-HST-Proprietary, ~135 lines): `sw/source/uibase/hst/selectedtabledelete.cxx`, `sw/source/uibase/inc/hstselectedtabledelete.hxx`. Calls LO APIs only (GetTableSelCrs, MoveTable, SttSelect/EndSelect, DeleteTable); no copied LO code.
- Logic: table mode, every content box of ONE table selected (box count == table's sort boxes, all boxes owned by that table -> innermost fully selected table for nested), no read-only selection, no protected cell, not a DDE table, not a table already tracked-deleted in Show Changes -> cursor into a paragraph owned by that table, select it, `DeleteTable()` inside one undo group (UI_TABLE_DELETE). Otherwise returns false and Backspace behaves as before.
- Hooked at FN_BACKSPACE (keyboard Backspace only), not in DelLeft: DelLeft is also called by autotext/autocorrect/content-control code, which must keep replacing the selection.
- Delete key: untouched (still clears cells). Shift+Backspace: untouched. No shortcut, no .po, no .ui changes (gla11y not affected).
- Cursor: same as Table > Delete > Table: the paragraph after the table. A Writer body never ends with a table (the last empty paragraph follows it, like Word's final paragraph mark), so "table at document end" lands in that paragraph.
- Track changes: same core call as .uno:DeleteTable -> rows recorded as tracked row deletions (HasTextChangesOnly=false); Reject All restores.

## Tests
- CppunitTest `sw/qa/uibase/hst/selectedtabledelete.cxx` (in CppunitTest_sw_uibase_wrtsh), real key events (postKeyEvent), fixtures `sw/qa/uibase/hst/data/hst-*.fodt`, 10 cases: whole table + Backspace deletes (cursor "after", exactly one undo action, Undo restores), whole table + Delete clears only, partial cell selection (Shift+Right x3) unchanged, cell-text selection unchanged, inner nested table, outer table whose first cell starts with a nested table, table at start, table at end, table-only document, track changes on.
- Red q261120-165747-36af (4d53c709): 7 fail (all "deletes" cases), the 3 "unchanged" cases pass. Green q261120-165750-255e: 27/28 (my wrong at-end expectation, see Cursor above), fixed -> green q261120-172052-2acb (2c10aed6): CppunitTest_sw_uibase_wrtsh PASS (28/28).
- Patch check: full series + this patch on a scratch copy (pristine files + dictionaries/translations from the tarballs): `apply-patches.sh --check` all 537 apply; this patch applies at fuzz 0.

## Runtime
- Script: `tests/runtime/check-writer-table-backspace.py` (Linux: xdotool keys on own Xvfb :147; Windows: keybd_event to the foreground window after activate()/GetForegroundWindow check; fresh profile; OnMainThread load; quits with .uno:Quit via XUITest.executeCommandForProvider).
- Linux: reference .deb of b1b94421 (q261120-093423-73bd) + green sw overlay (q261120-165750-255e): all PASS (backspace deletes, cursor in "after", Ctrl+Z restores; delete clears; partial keeps; nested deletes inner only; quit exit 0). Control on the unpatched .deb: backspace + nested FAIL as expected, others PASS. Evidence: /data/hst-agents/table-backspace-103/evidence/.
- Windows HST5 (17:50-17:53, console lock held/released, kiemtra console, scrubbed env, fresh profile, scaling untouched): admin image of the b1b94421 MSI (q261120-093429-a902) + green sw overlay (q261120-165856-1bc5, swlo.dll): all PASS with real keybd_event input (same 4 cases as Linux), quit exit 0, no leftover soffice. D:\hst-test\tb103 removed.

## Notes for the integrator
- Add the series line above before `train add` of this branch; the build/* branches are only for the queue.
- Ribbon: no button needed (owner: no shortcut). Nothing for phase 2.

Status: DONE
Summary: Backspace on a whole selected table now deletes it like Word (one undo, cursor after the table, tracked like Delete Table); Delete and partial selections unchanged. CppunitTest red/green, Linux and Windows HST5 runtime checks with real keys pass.
Concerns/Blockers: none; S0 must add the series line.
