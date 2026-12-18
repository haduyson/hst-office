# Previous versions: unmodified re-save no longer adds a copy

Status: done. Branch `fix/previous-versions-unmodified-save` (commit e53c573) is pushed. Not merged to main.
Worktree: /home/wt-prev-dedupe.

## Cause
Each save of an OOXML or ODF file writes the save time into the file, so the bytes always change. The store's SHA-256
dedupe therefore never matched, and every Ctrl+S on an unmodified document stored the previous file as a new copy.

## Fix
- `version_capture.remember(path)` runs on the new `OnSaveDone`/`OnSaveAsDone` events. It records the written file's
  `(st_size, st_mtime_ns, st_ino)` in memory. This costs one stat and reads nothing.
- In `before_save(..., modified=...)`: when the document is unmodified and the file's stat still matches the record,
  no copy is kept and the outcome is `"unchanged"`. Any staged copy is discarded.
- If another program changed the file, its size, time or file id no longer matches, so the file is still kept even
  though the document is unmodified.
- First save after opening (no record yet): the file is kept, as before. That file may hold content that was never
  stored. The cost is at most one duplicate per opening. I did not use an OnLoad-time record because it would add
  another event and skip a file that was never captured.
- `OnUnload` and turning the feature off both clear the record. Save As records only the new path, and the old path
  keeps its own record.
- Jobs.xcu: the PreviousVersionsJob is added to `OnSaveDone` and `OnSaveAsDone`.

## Files
- extensions/hst-vietnamese-tools/python/hst_office/version_capture.py (179 lines)
- extensions/hst-vietnamese-tools/python/hst_office/version_job.py (81 lines)
- extensions/hst-vietnamese-tools/Jobs.xcu
- tests/unit/test_version_unmodified_save.py (new, 6 tests): unmodified re-save gives "unchanged"; modified save gives "stored"; an external change (including same size with a different time) gives "stored"; Save As target; unload/disable clears the record; a missing file drops the record
- tests/unit/test_version_registration.py (adds the expected events)
- docs/PREVIOUS_VERSIONS.md (event list, and a new paragraph on unmodified saves, including the FAT 2 s mtime limit)

## Gates
- `test_version*.py`: 58 OK. Full suite: 1273 OK (10 skipped).
- check-authored-lines: 0 failures. build-extensions + check-extensions: PASS. check-doc-links: ok.

## Unresolved questions
- The plan /home/office/plans/261112-1159-previous-versions/plan.md is not tracked in the repo, and I was told not to
  edit /home/office, so I left it unchanged.
- This should be re-checked on Windows (HST4): save a .docx twice with no edits and confirm only one copy is kept.
- On FAT/exFAT, mtime is rounded to 2 s. An external edit that keeps the same size within the same 2 s window would be
  missed. This is documented and was accepted.
