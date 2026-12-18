# Gộp rc lần bốn HST Office 1.0.5: kết quả

**Status: DONE.** Đã gộp đủ 2 nhánh vào `rc/1.0.5-test`, không có xung đột và không phải sửa thêm gì. Series 629 patch áp với fuzz 0 trên cây sạch. Unit test, các kiểm tra và ba build (Windows, Linux, macOS arm64 + x86_64) đều đạt. Linux trượt 2 test, cả hai đều là lỗi đã có từ trước.

- rc trước khi gộp: `de0e7fe0`. **rc sau khi gộp: `bd992f26d19c6403990711d2610b3159f217e3e7`**. Đã đẩy fast-forward `de0e7fe0..bd992f26`, không force-push.
- Không gộp vào main, không đổi VERSION, không ký, không xóa nhánh diag/*, không chạm máy thử nào (HST1/3/4/5). Build Windows chạy qua hàng đợi build trên slot hst5 như yêu cầu.

## Các lần gộp (merge commit thường; đầu nhánh lấy từ origin sau `git fetch`)

| # | Nhánh @ đầu nhánh | Commit gộp | Xung đột |
|---|---|---|---|
| 1 | fix/sheets-direct-pdf-active-sheet-1.0.5 @ 87fcadb9 | 8ef542d0 | không |
| 2 | fix/template-save-ooxml-ext-1.0.5 @ d3419340 | bd992f26 | không |

- Cả hai nhánh tách đúng từ `de0e7fe0`. Nhánh 1 thêm patch mới và một dòng `series`. Nhánh 2 sửa trực tiếp `hst-template-save-visible.patch` và không đụng `series`, nên không có xung đột nào, kể cả ở `series`.
- Không cần sửa thêm gì trên rc.

## Thứ tự cuối của series (629 patch, trước là 628)

```
... hst-template-search-group-name.patch
hst-sheets-new-workbook-no-header-footer.patch
hst-sheets-page-number-toggle.patch
hst-template-save-visible.patch            (nhánh 2 sửa tại chỗ)
hst-writer-inline-picture-cursor.patch
hst-sheets-direct-pdf-selected-sheets.patch (mới, cuối series)
```

## Kết quả kiểm tra (tại bd992f26)

| Kiểm | Kết quả |
|---|---|
| `python3 -m unittest discover -s tests/unit` | **3603 test, 0 FAIL / 0 ERROR**, 21 skip (trước là 3600) |
| `scripts/apply-patches.sh --check` (`HST_LO_SRC` = cây tạm) | 629/629 applies cleanly |
| Áp series fuzz 0 | Cây tạm trích từ 4 tarball 26.8.3.1 (gốc, translations, help, dictionaries), chỉ gồm các tệp series đụng tới; không dùng `/data/hst-upstream/libreoffice-26.8.3.1`. Áp `patch --fuzz=0` tuần tự: **629/629, 0 lỗi, không có hunk nào cần fuzz**. Hai patch sfx2 (guisaveas.cxx và hstbackstagewindow.cxx) áp cạnh nhau không vướng. |
| `check-ui-po-runs.py --tree` | 34 source files, 0 problems |
| `generate-templates.py` + `check-templates.py --rebuild-check` | PASS: 84 mẫu ODF và 33 biểu mẫu chính thức, rebuild giống từng byte |
| `check-ribbon-v3-parity.py --tree` | 0 problem |
| gla11y | Không chạy, vì không có tệp `.ui` nào đổi trong hai nhánh |
| `check-keytips-parity.py --tree` | 1 FAIL có sẵn từ trước (PrintPreview trên tab Page Layout của Calc), giống lần gộp ba |
| `check-authored-lines.py` | **21 lỗi (trước là 20), tăng 1**: `tests/runtime/check-windows-template-save-ext.py` (450 dòng, tệp mới của nhánh 2). `check-template-save-visible.py` vẫn nằm trong danh sách như trước (296 dòng, trước 268). |

## Build (tất cả tại bd992f26)

### (i) Windows MSI, slot hst5

- Job `q261204-234220-aa33` trên slot hst5, chạy 23:42 → 00:16, done.
- `/data/hst-build-queue/out/q261204-234220-aa33/HSTOffice_1.0.5-beta.1_Win_x86-64_en-US_vi.msi`
- SHA-256: `0da315da63b90822593772877d41e94650a26748300133b9b09a9fc0e69b37f1`

### (ii) Linux, hai job

- Job test `q261204-234227-e657` (vm103:1), chạy 23:42 → 00:28: 5/7 PASS, hai FAIL đều là lỗi có sẵn.
  - PASS: CppunitTest_sw_core_doc, CppunitTest_sw_hst_inline_picture_enter, CppunitTest_sc_ucalc_parallelism, CppunitTest_sc_parallelism, **CppunitTest_filter_pdf** (có test mới của nhánh 1).
  - CppunitTest_sc_pdf_export: Run 21, Failures 1, đúng test đã biết hỏng `testExportFitToPage_Tdf103516` (khổ Letter, scpdfexport.cxx:391). Được chấp nhận theo yêu cầu.
  - CppunitTest_sfx2_hst_backstage_templates: Run 5, Failures 1. Test **mới** của nhánh 2, `testSaveDialogOffersCanonicalExtension`, và `testSaveAsOffersTemplateFormats` đều đạt. Test hỏng là `testSavedTemplateIsListed` (của patch cũ `hst-backstage-save-as-template.patch`). Test này hỏng với cùng assertion ở mọi lần chạy trong hàng đợi: q261202-135351-637b, q261204-160906-c9cf và chính nhánh 2 (q261204-222112-bc3f). Đây là lỗi có sẵn, không do lần gộp này gây ra.
- Job đóng gói `q261204-234233-1b87` (vm103:2): áp 629 patch, chạy 23:42 → 00:11, done.
  - `.deb`: `/data/hst-build-queue/out/q261204-234233-1b87/HSTOffice_1.0.5-beta.1_Linux_x86-64.deb`
  - SHA-256: `c12d8e1df3fb06b04b7a92270827b9f5f86725ba4fc823be6baaf83fc0609f5e`
  - `.rpm` và AppImage nằm cùng thư mục (SHA256SUMS kèm theo).

### (iii) macOS

- Workflow "Desktop macOS", run **47378987422** (workflow_dispatch, mode=full, rc/1.0.5-test @ bd992f26).
- **arm64: success** (khoảng 47 phút).
- **x86_64: success** (khoảng 1 giờ).
- Job `sign`: skipped, đúng như dự kiến. Không chạy build release hay ký.

## Cảnh báo

- `check-authored-lines` tăng từ 20 lên 21 lỗi vì tệp mới `tests/runtime/check-windows-template-save-ext.py` dài 450 dòng. Đây là script kiểm thử chạy tay trên Windows, không vào sản phẩm. Nên tách tệp này nếu nhánh còn được sửa tiếp.
- `CppunitTest_sfx2_hst_backstage_templates::testSavedTemplateIsListed` hỏng ở mọi lần chạy trong hàng đợi, kể cả các lần chạy trước lần gộp này. Nên mở một mục backlog riêng; test này hiện không bảo vệ được tính năng nó kiểm.
- `check-keytips-parity` vẫn còn 1 lỗi có sẵn (PrintPreview, Page Layout của Calc), giống lần gộp ba.
- Chưa kiểm hành vi trên máy thật. Script `check-windows-template-save-ext.py` cần chạy trên một máy Windows, mà nhiệm vụ cấm chạm máy thử.
- Đĩa còn hẹp: `/data` khoảng 18 GiB trống, trong khi ngưỡng nhận build Linux là 17 GiB; D: của hst5 còn khoảng 18.9 GiB. Lúc 23:31 dispatcher từng tạm bỏ qua hst5 khi D: xuống 13.3 GiB.
- Dọn dẹp: đã xóa worktree `/home/wt/rc-final4-105`, nhánh tạm `tmp-rc-final4` và cây tạm trong scratchpad.

## Câu hỏi còn mở

- Không có.
