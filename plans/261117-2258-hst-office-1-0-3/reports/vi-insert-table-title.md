# Tiêu đề hộp thoại Chèn bảng (vi) — 1.0.3

Nhánh: `fix/vi-insert-table-title-1.0.3` (từ rc/1.0.3 @b1b94421), worktree `/home/wt-103-vi-inserttable`.
Commit: `18d62f2f` fix(l10n), `2b9ac2bd` test(runtime).

## Nguyên nhân gốc
- Bản dịch tiếng Việt của upstream (libreoffice-translations-26.8.3.1, `translations/source/vi`) dịch sai
  `cui/messages.po` `newtabledialog|NewTableDialog` "Insert Table" thành "Chèn tập tin"; bước glossary của
  `apply-overrides.py` (tập tin → tệp tin) đổi thành "Chèn tệp tin". `l10n/vi/*.jsonl` chỉ điền chuỗi trống,
  `l10n/vi-overrides.jsonl` không có dòng nào cho khóa này, nên chuỗi sai ra thẳng `cui.mo`.
- Đã xác nhận trong gói rc q261120-093423-73bd (msgunfmt `resource/vi/LC_MESSAGES/cui.mo`).

## Rà soát cùng loại lỗi (bảng/đối tượng bị dịch thành "tệp tin")
Quét toàn bộ .mo vi đã ship (msgunfmt 33 tệp) + tarball upstream: msgstr chứa "tệp/tập tin" mà msgid không nói về
tệp. Kết quả thực sự sai, đã sửa:
1. `cui/messages.po` `newtabledialog|NewTableDialog` "Insert Table": "Chèn tệp tin" → "Chèn bảng" (tiêu đề hộp thoại Slides/Draw).
2. `sd/messages.po` `STR_INSERT_TABLE` "Insert Table": "Chèn tệp tin" → "Chèn bảng" (tooltip nút chèn bảng trong khung giữ chỗ bố cục Slides, `viewoverlaymanager.cxx`).
3. `sd/messages.po` `breakdialog|label2` "Broken down metaobjects:": "Các siêu tệp tin được chia nhỏ:" → "Các siêu đối tượng được chia nhỏ:".

Không sửa (đã đúng trong gói ship nhờ overlay `l10n/vi`): `filter` `xmlfiltertabpagegeneral|label2` (upstream "_Tên tập tin",
ship "Tên _bộ lọc:"), `sw` `mmmailbody|femalecolft`, `mmsalutationpage|femalecolft` (upstream "Tên tập tin", ship "Tên trường").
Ngoài phạm vi (help, HST không ship trợ giúp offline / không có override helpcontent2): vài lỗi lệch biến trong
`helpcontent2/.../sbasic/shared.po` (err62/295/95x… mang chuỗi "tập tin" của mã lỗi khác) và `simpress/00.po` feldbf5.

## Sửa (thin: chỉ dữ liệu, không đụng mã LO)
`l10n/vi-overrides.jsonl` +3 dòng ở cuối tệp. Integrator lấy đúng 3 dòng này:
```
{"file": "cui/messages.po", "msgctxt": "newtabledialog|NewTableDialog", "msgid": "Insert Table", "msgstr": "Chèn bảng", "reason": "mistranslation: the Insert Table dialog title (Slides/Draw) read 'Chèn tệp tin' (Insert File)"}
{"file": "sd/messages.po", "msgctxt": "STR_INSERT_TABLE", "msgid": "Insert Table", "msgstr": "Chèn bảng", "reason": "mistranslation: the Insert Table placeholder button tooltip on Slides layouts read 'Chèn tệp tin' (Insert File)"}
{"file": "sd/messages.po", "msgctxt": "breakdialog|label2", "msgid": "Broken down metaobjects:", "msgstr": "Các siêu đối tượng được chia nhỏ:", "reason": "mistranslation: metaobjects were called 'siêu tệp tin' (metafiles) in the Break dialog"}
```
Không đổi `patches/libreoffice/series`, không patch mới. Hook/HST-owned: 0 dòng mã LO.
Xung đột khi merge: chỉ có thể là xung đột "cùng thêm ở cuối tệp" với nhánh khác — giữ cả hai phía.

## Kiểm thử
- Unit mới `tests/unit/test_vi_table_not_file.py`: đỏ khi bỏ 3 dòng (3 failures), xanh khi có.
- `test_vi_terms`, `test_vi_no_ellipsis`, `test_vi_ribbon_terms`, `test_vi_tone_*`, `test_vi_ui_default`, `test_keytips_office_parity`: OK.
- `check-access-keys.py --strict`: 0 problems, 0 stale; `check-ui-po-runs.py`: 0 problems.
- `apply-overrides.py --tree <bản sao translations vi>`: 3 khóa ra đúng chuỗi; chạy lại idempotent. (3 lỗi
  `findreplacedialog|hsttab*` có sẵn do cây patched /data/hst-upstream cũ hơn rc, không liên quan.)
- `scripts/ci-quality.sh`: chạy tới giới hạn 15 phút của tôi; lỗi duy nhất là `test_citation_engine.test_thousand_items_are_fast` (1.04 s > 1.0 s khi máy đang build; chạy lại riêng: OK) — không liên quan.
- Probe runtime mới `tests/runtime/check-vi-insert-table-title.py` (svp, UITest + XAccessible, Slides và Draw),
  chạy qua `/home/wt-telemetry-103/tests/runtime/no-hst-telemetry.sh`.

## Build và xác minh runtime (Linux, vm103)
- ĐỎ — gói rc cũ q261120-093423-73bd (.deb): Slides và Draw: window text 'Chèn tệp tin', accessible name ['Chèn tệp tin'] → 4 failure(s).
- XANH — build q261120-180318-cde6 (linux, prio 0, @18d62f2f; log: `overrides: 4284 rows, 51 files changed, 0 errors`), .deb: Slides và Draw: window text 'Chèn bảng', accessible name 'Chèn bảng' → all checks passed. `sd.mo` của gói: STR_INSERT_TABLE = "Chèn bảng", breakdialog|label2 = "Các siêu đối tượng được chia nhỏ:".
- Tooltip nút placeholder (STR_INSERT_TABLE) chỉ kiểm qua .mo, chưa có probe GUI riêng.
- Đã dừng Xvfb :91, xóa bản giải nén; /data còn 23 GB.

## Mục 2 — Sheets: nhãn đầu trang/chân trang tiếng Anh (commit 023b1e6f)
- Nguyên nhân: upstream `sc/uiconfig/scalc/ui/headerfootercontent.ui` để "Preset", "Format", "Field" (labelFT_PRESET/FORMAT/FIELD)
  và tooltip "Bold", "Italic", "Underline" (buttonBTN_BOLD/ITALIC/UNDERLINE, cũng là tên trợ năng của nút ảnh) KHÔNG có
  `translatable="yes"` → không có msgid trong .po, không thể sửa bằng dòng vi-overrides (khóa không tồn tại = lỗi).
- Sửa: patch mới `hst-sheets-headerfooter-labels-translatable.patch` (chỉ .ui + vi .po, 0 dòng C++), series ngay sau
  `hst-dlg-sheets-chart.patch`. Tiếng Việt: Định sẵn (khớp tip "định sẵn" của chính trang), Định dạng, Trường, Đậm,
  Nghiêng, Gạch dưới (theo data/l10n/vi-glossary.json).
- Rà soát các hộp thoại Đầu/Chân trang và Kiểu trang (sc headerfooter*/pagetemplatedialog/sheetprintpage/pagescalepage,
  svx headfootformatpage, cui pageformatpage/borderpage/areatabpage): chỉ còn 6 chuỗi trên; "_Standard" của
  pagetemplatedialog được sfx2 đặt lại bằng chuỗi đã dịch.
- Kiểm: unit `tests/unit/test_vi_sheets_headerfooter_labels.py`; series tests OK; patch + mọi patch sau nó trên 2 tệp
  áp fuzz 0 (giả lập filterdiff); gla11y 0 cảnh báo mới; msgfmt --check OK; check-access-keys --strict 0.
  Không chồng với `hst-ui-coat-dialogs-b.patch` (hunk dòng 86, của tôi 112+).
- Runtime (probe `tests/runtime/check-vi-sheets-headerfooter-labels.py`, Chèn > Đầu trang và chân trang): ĐỎ trên rc
  q261120-093423-73bd (7 failure, cả 6 chuỗi tiếng Anh); XANH trên build q261120-230048-c1a8 @023b1e6f (all passed;
  probe Chèn bảng cũng xanh lại trên build này).
- Integrator: lấy nhánh (3 commit) hoặc: dòng series `hst-sheets-headerfooter-labels-translatable.patch` sau
  `hst-dlg-sheets-chart.patch` + tệp patch + 2 tệp test.

```
Status: DONE
Summary: 3 chuỗi vi dịch sai sửa qua vi-overrides; 6 chuỗi Sheets đầu/chân trang không dịch được sửa bằng patch nhỏ; đỏ trên rc q261120-093423-73bd, xanh trên build q261120-230048-c1a8.
Concerns/Blockers: không; integrator merge nhánh fix/vi-insert-table-title-1.0.3 (3 commit); worktree /home/wt-103-vi-inserttable cần xóa sau khi merge.
```
