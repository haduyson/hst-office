# Phím tắt lệch so với bộ tham chiếu (56 dòng)

Nguồn: `data/ribbon/shortcuts-office-parity.json` (trạng thái khác `match`). Lập bởi P8 ngày 15/11/2026. Chủ sở hữu gợi ý: nhánh `fix/keytips-office-parity` (sở hữu keytips và accelerator theo quy tắc chung). Cổng P8 (`tests/runtime/check-ribbon-parity-data.py`) giữ FAIL cho đến khi mọi dòng khớp hoặc chủ sở hữu duyệt ngoại lệ bằng văn bản.

Cột: ứng dụng, lệnh của bộ tham chiếu, phím tham chiếu, lệnh HST (`hst`), trạng thái, lý do ghi trong dữ liệu.

| Ứng dụng | Lệnh tham chiếu | Phím tham chiếu | Lệnh HST | Trạng thái | Lý do ghi trong dữ liệu | Chủ sở hữu gợi ý |
|---|---|---|---|---|---|---|
| writer | Print preview | Ctrl+F2 | (không có) | changed | (chưa ghi lý do) | fix/keytips-office-parity |
| writer | Help | F1 | (không có) | deviation | F1 opens Help through the window system, not an accelerator | fix/keytips-office-parity |
| writer | Thesaurus | Shift+F7 | (không có) | changed | (chưa ghi lý do) | fix/keytips-office-parity |
| writer | Collapse ribbon | Ctrl+F1 | (không có) | planned | Ctrl+F1 collapses the ribbon: not a deviation; P5 (compact mode) implements it in 1.0.2, not yet in batch5 | P5 (compact mode), 1.0.2 |
| writer | Reset paragraph | Ctrl+Q | HstResetParagraph | deviation | same feature: removes direct paragraph formatting | fix/keytips-office-parity |
| writer | Copy format | Ctrl+Shift+C | (không có) | changed | (chưa ghi lý do) | fix/keytips-office-parity |
| writer | Paste unformatted text | Ctrl+Alt+Shift+V | PasteUnformatted | deviation | the reference PC inserts AutoText; HST keeps paste as plain text here (moved from Ctrl+Shift+V, owner 2026-11-14) | fix/keytips-office-parity |
| writer | Paste format | Ctrl+Shift+V | (không có) | changed | (chưa ghi lý do) | fix/keytips-office-parity |
| writer | Track changes | Ctrl+Shift+E | (không có) | changed | (chưa ghi lý do) | fix/keytips-office-parity |
| writer | Show ¶ | Ctrl+Shift+8 | (không có) | changed | (chưa ghi lý do) | fix/keytips-office-parity |
| writer | Insert date | Alt+Shift+D | InsertDateFieldVar | deviation | same feature: a date field that updates | fix/keytips-office-parity |
| writer | Insert time | Alt+Shift+T | InsertTimeFieldVar | deviation | same feature: a time field that updates | fix/keytips-office-parity |
| writer | All caps | Ctrl+Shift+A | ParaLeftToRight | deviation | no All Caps toggle command; Ctrl+Shift+A keeps Left-to-right paragraph | fix/keytips-office-parity |
| writer | Footnote | Ctrl+Alt+F | (không có) | changed | (chưa ghi lý do) | fix/keytips-office-parity |
| writer | Endnote | Ctrl+Alt+D | (không có) | changed | (chưa ghi lý do) | fix/keytips-office-parity |
| writer | Paste special | Ctrl+Alt+V | (không có) | changed | (chưa ghi lý do) | fix/keytips-office-parity |
| writer | Save | Shift+F12 | DefaultBullet | deviation | legacy alias of Ctrl+S; Shift+F12 keeps Bullets (documented) | fix/keytips-office-parity |
| writer | Open | Ctrl+F12 | InsertTable | deviation | legacy alias of Ctrl+O; Ctrl+F12 keeps Insert Table | fix/keytips-office-parity |
| writer | Print | Ctrl+Shift+F12 | RemoveBullets | deviation | legacy alias of Ctrl+P; keeps Numbering off | fix/keytips-office-parity |
| calc | Print preview | Ctrl+F2 | (không có) | changed | (chưa ghi lý do) | fix/keytips-office-parity |
| calc | Help | F1 | (không có) | deviation | F1 opens Help through the window system, not an accelerator | fix/keytips-office-parity |
| calc | Thesaurus | Shift+F7 | (không có) | changed | (chưa ghi lý do) | fix/keytips-office-parity |
| calc | Collapse ribbon | Ctrl+F1 | (không có) | planned | Ctrl+F1 collapses the ribbon: not a deviation; P5 (compact mode) implements it in 1.0.2, not yet in batch5 | P5 (compact mode), 1.0.2 |
| calc | Calculate sheet | Shift+F9 | (không có) | changed | (chưa ghi lý do) | fix/keytips-office-parity |
| calc | Insert function | Shift+F3 | (không có) | changed | (chưa ghi lý do) | fix/keytips-office-parity |
| calc | Create names | Ctrl+Shift+F3 | (không có) | changed | (chưa ghi lý do) | fix/keytips-office-parity |
| calc | Comment/Note | Shift+F2 | (không có) | changed | (chưa ghi lý do) | fix/keytips-office-parity |
| calc | Hide rows | Ctrl+9 | (không có) | changed | (chưa ghi lý do) | fix/keytips-office-parity |
| calc | Hide columns | Ctrl+0 | (không có) | changed | (chưa ghi lý do) | fix/keytips-office-parity |
| calc | Strikethrough | Ctrl+5 | (không có) | changed | (chưa ghi lý do) | fix/keytips-office-parity |
| calc | Reapply filter | Ctrl+Alt+L | (không có) | deviation | no Reapply filter command | fix/keytips-office-parity |
| calc | Flash fill | Ctrl+E | AlignHorizontalCenter | deviation | no Flash Fill; Ctrl+E keeps Center | fix/keytips-office-parity |
| calc | Font settings | Ctrl+Shift+F | RepeatSearch | deviation | Format Cells is Ctrl+1; Ctrl+Shift+F keeps Find Previous | fix/keytips-office-parity |
| calc | Group | Alt+Shift+Right | (không có) | changed | (chưa ghi lý do) | fix/keytips-office-parity |
| calc | Ungroup | Alt+Shift+Left | (không có) | changed | (chưa ghi lý do) | fix/keytips-office-parity |
| impress | Print preview | Ctrl+F2 | (không có) | deviation | Slides has no print preview | fix/keytips-office-parity |
| impress | Help | F1 | (không có) | deviation | F1 opens Help through the window system, not an accelerator | fix/keytips-office-parity |
| impress | Thesaurus | Shift+F7 | (không có) | changed | (chưa ghi lý do) | fix/keytips-office-parity |
| impress | Collapse ribbon | Ctrl+F1 | (không có) | planned | Ctrl+F1 collapses the ribbon: not a deviation; P5 (compact mode) implements it in 1.0.2, not yet in batch5 | P5 (compact mode), 1.0.2 |
| impress | Macros | Alt+F8 | (không có) | changed | (chưa ghi lý do) | fix/keytips-office-parity |
| impress | VBA editor | Alt+F11 | MacroDialog | deviation | VBA editor only in Writer and Sheets; Alt+F11 opens the Macros dialog | fix/keytips-office-parity |
| impress | Grow font | Ctrl+Shift+> | (không có) | changed | (chưa ghi lý do) | fix/keytips-office-parity |
| impress | Shrink font | Ctrl+Shift+< | (không có) | changed | (chưa ghi lý do) | fix/keytips-office-parity |
| impress | Gridlines | Shift+F9 | (không có) | changed | (chưa ghi lý do) | fix/keytips-office-parity |
| impress | Ruler | Alt+Shift+F9 | (không có) | changed | (chưa ghi lý do) | fix/keytips-office-parity |
| impress | Font dialog | Ctrl+T | (không có) | changed | (chưa ghi lý do) | fix/keytips-office-parity |
| impress | Copy formatting | Ctrl+Shift+C | (không có) | deviation | no copy-formatting command for objects; use the Clone Formatting brush | fix/keytips-office-parity |
| impress | Paste formatting | Ctrl+Shift+V | PasteSpecial | deviation | no paste-formatting command for objects; Ctrl+Shift+V keeps Paste Special | fix/keytips-office-parity |
| impress | Paste special | Ctrl+Alt+V | (không có) | changed | (chưa ghi lý do) | fix/keytips-office-parity |
| draw | Save As | F12 | (không có) | changed | (chưa ghi lý do) | fix/keytips-office-parity |
| draw | Print preview | Ctrl+F2 | (không có) | deviation | HST PDF has no print preview | fix/keytips-office-parity |
| draw | Help | F1 | (không có) | deviation | F1 opens Help through the window system, not an accelerator | fix/keytips-office-parity |
| draw | Thesaurus | Shift+F7 | (không có) | changed | (chưa ghi lý do) | fix/keytips-office-parity |
| draw | Collapse ribbon | Ctrl+F1 | (không có) | planned | Ctrl+F1 collapses the ribbon: not a deviation; P5 (compact mode) implements it in 1.0.2, not yet in batch5 | P5 (compact mode), 1.0.2 |
| draw | Macros | Alt+F8 | (không có) | deviation | HST PDF has no macros UI | fix/keytips-office-parity |
| draw | VBA editor | Alt+F11 | MacroDialog | deviation | VBA editor only in Writer and Sheets | fix/keytips-office-parity |

Lưu ý: dữ liệu không có dòng cho ⌘⌥R (macOS, đề xuất D10). Cần thêm dòng khi chủ sở hữu chốt D10.
