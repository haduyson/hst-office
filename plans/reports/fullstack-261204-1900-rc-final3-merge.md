# Gộp rc lần ba HST Office 1.0.5: kết quả

**Status: DONE_WITH_CONCERNS.** Đã gộp đủ 6 nhánh vào `rc/1.0.5-test`. Để series áp được với fuzz 0, tôi phải sửa một dòng ngữ cảnh trong patch mới `hst-sheets-page-number-toggle.patch`. Unit test, các kiểm tra và ba build (Windows, Linux, macOS) đều đạt. Linux chỉ trượt `testExportFitToPage_Tdf103516`, là test đã biết hỏng từ trước. Chưa gộp nhánh fix/bhxh-blank-pages-lang-1.0.5 vì lệnh gộp bị hệ thống quyền chặn (xem phần Cảnh báo).

- rc trước khi gộp: `ff83b766`. **rc sau khi gộp: `6dd865ed81e19274b68e0b7c1e333b4263084f9c`**. Đã đẩy fast-forward `ff83b766..6dd865ed`, không force-push.
- Không gộp vào main, không đổi VERSION, không ký, không xóa nhánh diag/*, không chạm máy thử nào (HST1/3/4/5).

## Các lần gộp (merge commit thường; đầu nhánh lấy từ origin sau `git fetch`)

| # | Nhánh @ đầu nhánh | Commit gộp | Xung đột |
|---|---|---|---|
| 1 | fix/labels-review-1.0.5 @ 6ff05143 | a0fd3c58 | không |
| 2 | fix/sheets-pdf-no-sheetname-1.0.5 @ 1a06fe03 | 8f5cf2e0 | không |
| 3 | feat/sheets-page-number-toggle-1.0.5 @ e73e02f8 | e3852c91 | không |
| 4 | fix/template-save-visible-1.0.5 @ 293fff19 | 62ca566d | `series` |
| 5 | fix/writer-image-cursor-after-1.0.5 @ 9a17c68b (đầu mới nhất trên origin) | afeda64f | `series` |
| 6 | fix/bhxh-sheets-no-header-1.0.5 @ 7f481b80 | 69c539ea | không |
| + | sửa ngữ cảnh patch (xem dưới) | 6dd865ed | — |

- **Xung đột `series`**: giữ nguyên phía rc, nối dòng mới của nhánh vào cuối. FeatureSearch.xcu (nhánh 1 và 3) được git tự gộp, không xung đột.
- **Sửa thêm trên rc, commit `6dd865ed`**: `hst-sheets-page-number-toggle.patch` không áp được với fuzz 0 trên cây sạch. Hunk 2 của `translations/source/vi/sc/messages.po` lấy ngữ cảnh `msgstr "Thu phóng khi in"`. Chuỗi này do overlay `l10n/vi-overrides.jsonl` sinh ra, mà build chạy overlay *sau* khi áp patch, nên khi áp patch cây chỉ có `msgstr "Thu phóng"` của bản gốc. Tôi đổi đúng một dòng ngữ cảnh đó thành `"Thu phóng"`; nội dung thêm vào không đổi. Patch này mới có trong 1.0.5 và chưa phát hành, nên không phạm quy tắc "không sửa patch đã đóng". Nên đưa thay đổi này về nhánh feat/sheets-page-number-toggle-1.0.5 nếu nhánh còn tiếp tục được sửa.

## Thứ tự cuối của series (628 patch, trước là 624)

```
... hst-calc-open-recalc-match-index.patch
hst-template-search-group-name.patch
hst-sheets-new-workbook-no-header-footer.patch
hst-sheets-page-number-toggle.patch
hst-template-save-visible.patch
hst-writer-inline-picture-cursor.patch
```

Patch page-number-toggle phụ thuộc no-header-footer: nhánh 3 tách từ nhánh 2 và vẫn đứng sau nó trong series.

## Kết quả kiểm tra

| Kiểm | Kết quả |
|---|---|
| `python3 -m unittest discover -s tests/unit` (tại 6dd865ed) | **3600 test, 0 FAIL / 0 ERROR**, 21 skip (trước gộp là 3582) |
| Áp series fuzz 0 | Cây tạm trích từ 4 tarball 26.8.3.1 (gốc, translations, help, dictionaries), chỉ gồm các tệp series đụng tới; không dùng `/data/hst-upstream/libreoffice-26.8.3.1`. Áp `patch --fuzz=0` tuần tự: **628/628, 0 lỗi, 0 .rej, không có hunk nào cần fuzz** (sau commit sửa ngữ cảnh). |
| `check-ui-po-runs.py --tree` | 34 source files, 0 problems |
| `check-templates.py --rebuild-check` (sau `generate-templates.py`) | PASS: 84 mẫu ODF và 33 biểu mẫu chính thức, rebuild giống từng byte |
| `gla11y-fresh-tree.sh` (8 module) | fatal=0 ở mọi module; ribbon layout 0 problem (83 tab, 338 nhóm, 1641 lệnh); icon lớn 0 |
| gla11y module `filter` (`pdfgeneralpage.ui` do nhánh 3 đổi; script không tự quét module này) | rc=0, 0 FATAL, 0 cảnh báo mới |
| `check-ribbon-v3-parity.py` | 0 problem (sheets: 847 → 859 command item) |
| `check-keytips-parity.py --tree` | 1 FAIL: `calc ViewLabel: PrintPreview (Page Layout, 'P') has no button on the tab`. **Lỗi có sẵn**: cùng lỗi này xuất hiện trên cây ff83b766 (đã gỡ ngược 4 patch mới). Không do lần gộp này gây ra. |
| `check-authored-lines.py` | Trước gộp đã không đạt (19 lỗi), nên chỉ ghi để tham khảo. Sau gộp là 20 lỗi, thêm `tests/runtime/check-template-save-visible.py` (268 dòng, của nhánh 4). |

## Build (tất cả tại 6dd865ed)

### (i) Windows MSI, slot hst5

- Job `q261204-182813-47ff` trên slot hst5, chạy 18:28 → 19:05, done.
- `/data/hst-build-queue/out/q261204-182813-47ff/HSTOffice_1.0.5-beta.1_Win_x86-64_en-US_vi.msi`
- SHA-256: `b4dc337fc724b58f4baf168c6514274494c0fdd9c4bae2eeccd6c1abd375a7e8`

### (ii) Linux, hai job

- Job test `q261204-182817-1497` (vm103:1): 4/5 PASS.
  - PASS: CppunitTest_sw_core_doc, CppunitTest_sw_hst_inline_picture_enter, CppunitTest_sc_ucalc_parallelism, CppunitTest_sc_parallelism.
  - CppunitTest_sc_pdf_export: Run 21, **Failures 1**, đúng test đã biết hỏng `testExportFitToPage_Tdf103516` (khổ Letter, scpdfexport.cxx:391). 20 test còn lại đạt; được chấp nhận theo yêu cầu.
- Job đóng gói `q261204-182820-aa19` (vm103:2): áp 628 patch, chạy 18:28 → 18:53, done.
  - `.deb`: `/data/hst-build-queue/out/q261204-182820-aa19/HSTOffice_1.0.5-beta.1_Linux_x86-64.deb`
  - SHA-256: `b32cc6985b27c04d4bfc4eb2049a3f4eb02cdd812fa00c7010627a8540ad128f`
  - `.rpm` và AppImage nằm cùng thư mục.

### (iii) macOS

- Workflow "Desktop macOS", run **47325537355** (workflow_dispatch, mode=full, rc/1.0.5-test @ 6dd865ed).
- **arm64: success** (khoảng 1 giờ 12 phút).
- **x86_64: success** (khoảng 1 giờ 20 phút).
- Job `sign`: skipped, đúng như dự kiến. Không chạy build release hay ký.

## Cảnh báo

- **Chưa gộp fix/bhxh-blank-pages-lang-1.0.5 (7a7ffb5b).** Điều phối viên đã báo bổ sung, sau khi build đã gửi, là cần gộp nhánh này thành một merge riêng khi build xong. Tôi chạy lệnh gộp nhưng bộ phân loại quyền của auto mode chặn lại, vì nhiệm vụ gốc dặn không gộp nhánh này. Tôi không tìm cách lách. Việc cần làm còn lại:
  - gộp nhánh vào rc, rồi chạy `generate-templates.py` và `check-templates.py --rebuild-check`;
  - nhánh là con của 7f481b80 (fix/bhxh-sheets-no-header) và chỉ đổi dữ liệu mẫu, nên dự kiến không xung đột.
  - **MSI, .deb và gói macOS ở trên đều KHÔNG chứa nhánh này.**
- Commit sửa ngữ cảnh patch `6dd865ed` nằm trực tiếp trên rc (xem phần Các lần gộp).
- `check-keytips-parity` báo 1 lỗi có sẵn từ trước lần gộp (PrintPreview trên tab Page Layout của Calc). Cần một nhánh riêng để chạy lại `scripts/ribbon/build-keytips-parity.py`.
- Dọn dẹp: đã xóa worktree `/home/wt/rc-final3-105`, worktree phụ ff83b766, nhánh tạm `rc-final3-tmp` và cây tạm `/data/hst-build/tmp-rc-final3-tree`.

## Câu hỏi còn mở

- Ai sẽ gộp fix/bhxh-blank-pages-lang-1.0.5 vào rc, và có cần build lại MSI cho nhánh này không? Nhánh chỉ đổi dữ liệu mẫu.
