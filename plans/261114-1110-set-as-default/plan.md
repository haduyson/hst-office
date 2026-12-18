# Set As Default ("Đặt làm mặc định") — 1.0.2

Status: implemented on `feat/set-as-default` (patch `hst-set-as-default.patch`), verification in progress.

## Outcome
Writer Phông chữ / Đoạn văn / Thiết lập trang and Sheets Định dạng ô / Thiết lập trang get a button
"Đặt làm mặc định" that asks "Chỉ tài liệu này / Mọi tài liệu mới". "Mọi tài liệu mới" persists across restarts
for every new document (Ctrl+N, Start Center, launchers), in any UI language.

## Constraints / non-goals
- Never write into the installation; never touch a template the user picked themselves.
- Documents opened from .docx/.xlsx only change when the user chooses "this document".
- Not in Slides (the reference presentation app has no such button). No number formats, borders, fill.

## Design
1. sfx2: `SfxTabDialogController` gets a hidden `hstsetdefault` button plus two virtuals
   (`HstDefaultQuestion`, `HstApplyDefault`). The values are the input set plus the pages' changes, read without
   `Ok()`. The scope question lives in `sfx/ui/hstdefaultscopedialog.ui`.
2. `sfx2::hst::UpdateDefaultTemplate`: loads the module's current default template, or InitNew when there is none,
   applies the change, stores it to `<profile>/user/hst/default-templates/<module>.<ext>` through a .tmp file and
   registers it with `SetStandardTemplate`. Because it sits outside the template folders, documents get no
   template link and no "update styles" prompt.
3. Writer (`sw::hst`): the Default Paragraph Style (whitelists per Font/Paragraph) and the Default Page Style
   (`ItemSetToPageDesc`), changed with `ChgFormat` / `ChgPageDesc` (undoable).
4. Sheets (`sc::hst`): the Default cell or page style through `ScUndoModifyStyle` (undo, row heights, repaint).
5. Access keys: D (Paragraph, Page Setup), A (Writer Font: Hidden=D, Help=H), none (Format Cells).

## Acceptance
- CppunitTest_sw_uiwriter9 / CppunitTest_sc_uicalc2 `testHstSetAsDefault*` pass.
- tests/runtime/check-set-as-default.py: Justified + 1.5 lines for all new documents survive a restart;
  "this document only" leaves new documents unchanged; Sheets centered default survives a restart.
- Windows HST4 screenshots in plans/reports/set-as-default-shots/.

## Risks / rollback
Additive hunks in files that fix/page-setup-dialog also touches (tmpdlg, styledlg, templatedialog8.ui).
Rollback: drop the series line. To reset defaults, users run Templates ▸ Reset Default, or delete the profile file.
