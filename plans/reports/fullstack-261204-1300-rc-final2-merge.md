# Gộp rc lần hai HST Office 1.0.5: kết quả

**Status: DONE.** Đã gộp đủ 8 nhánh vào `rc/1.0.5-test`. Test Python, kiểm áp series, các kiểm l10n, mẫu, ribbon và gla11y đều đạt. Build Windows, Linux và macOS đều thành công.

- rc trước khi gộp: `a36fab3f`. **rc sau khi gộp: `ff83b766c8abee54630b1b95a77958b70390ef0a`**. Đã đẩy fast-forward `a36fab3f..ff83b766`, không force-push.
- Không gộp vào main, không đổi VERSION, không ký, không xóa nhánh diag/*. Tôi cũng không chạm vào HST5/HST3 hay máy thử nào; build Windows chạy qua build-queue trên slot hst5 như yêu cầu.

## Các lần gộp (merge commit thường, theo thứ tự)

| # | Nhánh @ đầu nhánh | Commit gộp | Xung đột |
|---|---|---|---|
| 1 | fix/series-order-tests-1.0.5 @ 542bcead | e542ed91 | không |
| 2 | fix/draw-insert-page-from-file-1.0.5 @ e519cf49 | 9e235d28 | không |
| 3 | fix/draw-new-page-label-1.0.5 @ 89bbc7c5 | 5058d76b | `series` |
| 4 | feat/autolist-letter-paren-1.0.5 @ 2c21eb1e | bb5c8b84 | `series` |
| 5 | fix/autocorrect-po-entries-1.0.5 @ 3fb0cfc3 | 41d215f7 | `series` |
| 6 | feat/autocorrect-options-keyboard-1.0.5 @ fad6599e | 002445f7 | `series` |
| 7 | perf/xlsx-open-recalc-match-1.0.5 @ 821dc025 | 8d9bd7f5 | `series` |
| 8 | feat/bhxh-templates-1.0.5 @ d900dc9d | ff83b766 | `series` |

- Nhánh 7 được gộp một lần. Nó đã chứa sẵn fix/xlsx-open-recalc-progress (bản sửa trực tiếp, nhịp 500 ms) và perf/xlsx-open-recalc-speed. Patch progress vẫn giữ `HST_LOAD_RECALC_TICK_MS`.
- Tôi đổi thứ tự giữa nhánh 5 và 6 theo gợi ý: po-entries-fix gộp trước options-keyboard.
- **Xung đột `series`**: mọi lần đều xử lý như nhau. Giữ nguyên toàn bộ phía rc, rồi nối các dòng mới của nhánh vào cuối. Không sửa patch nào đã đóng. Sau khi gộp không có tên patch trùng.
- **`FeatureSearch.xcu`**: options-keyboard và bhxh cùng sửa tệp này nhưng git tự gộp được, không xung đột. Trong kết quả có hai node mới, `templatemanager` và `autocorrectoptionsmenu`. XML hợp lệ.

## Thứ tự cuối của series

Tổng cộng 624 patch (trước khi gộp là 615). Phần cuối như sau:

```
... hst-autocorrect-list-undo.patch
hst-autocorrect-ribbon-switch.patch
hst-autocorrect-options-button.patch
hst-draw-insert-page-from-file-fix.patch
hst-draw-new-page-label.patch
hst-autocorrect-letter-list.patch
hst-autocorrect-po-entries-fix.patch
hst-autocorrect-options-keyboard.patch
hst-calc-xlsx-recalc-progress.patch
hst-calc-open-recalc-speed.patch
hst-calc-open-recalc-match-index.patch
hst-template-search-group-name.patch
```

Có hai cặp patch cùng sửa một tệp, cả hai đều áp fuzz 0:

- letter-list và options-keyboard cùng sửa `sw/qa/core/doc/doc.cxx`.
- po-entries-fix và options-keyboard cùng sửa `UI.po`.

## Kết quả kiểm tra

| Kiểm | Kết quả |
|---|---|
| Unit test Python (`python3 -m unittest discover -s tests/unit -p 'test_*.py'`) | Trước (sau nhánh test-series): 0 FAIL / 0 ERROR. Sau 3 nhánh đầu: 3539 test, OK. **Sau cả 8 nhánh: 3582 test, 0 FAIL / 0 ERROR**, 21 skip (giống trước). |
| Áp series fuzz 0 | Cây tạm trích từ các tarball 26.8.3.1 (gốc, translations, help, dictionaries), chỉ gồm 1486 tệp mà series đụng tới. Không dùng `/data/hst-upstream/libreoffice-26.8.3.1`. Áp tuần tự với `patch --fuzz=0`: **624/624, 0 lỗi**. |
| `scripts/apply-patches.sh --check` (HST_LO_SRC = bản sao pristine) | 624/624 "applies cleanly", rc=0 |
| `scripts/l10n/check-ui-po-runs.py` | không cây: 0 problems; `--tree`: 34 source files, 0 problems |
| `scripts/check-templates.py --rebuild-check` (sau `generate-templates.py`) | PASS: 84 mẫu ODF và 33 biểu mẫu chính thức, rebuild giống từng byte |
| `scripts/patches/gla11y-fresh-tree.sh` | Có chạy vì `hst-draw-new-page-label.patch` đổi `sd/.../notebookbar.ui`. Cả 8 module đều fatal=0. Ribbon layout: 0 problem. Icon lớn: 0. **check-ribbon-v3-parity: 0 problem** (Draw có 462 → 468 command item). |
| Test liên quan sau từng cụm nhánh | Các test autocorrect*, check_ui_po_runs, draw_new_page_label, patch_series_complete và apply_patches_check đều OK. |

Không có xung đột logic nào phải sửa, và tôi không đổi test nào.

## Build

### (i) Windows MSI

- Job `q261204-125125-fd77`, slot **hst5**. hst4 đang ở trạng thái held nên dispatcher không chọn nó. Chạy từ 12:51 đến 13:30, rc=0.
- `/data/hst-build-queue/out/q261204-125125-fd77/HSTOffice_1.0.5-beta.1_Win_x86-64_en-US_vi.msi`
- SHA-256: `2cbd62b049be89d0de392254e808345baed5e296be9f25c77b50b75951cd2844`
- 176 exe/dll mang FileVersion 1.0.5.100, ProductVersion 1.0.5-beta.1.

### (ii) Linux

Tôi phải chạy hai job, vì build-queue tự gắn `--no-package` khi job có `--test`:

- Job test `q261204-125129-71d3` (vm103:1): áp đủ 624 patch, build full. Cả ba CppunitTest đều PASS: CppunitTest_sw_core_doc (224 s), CppunitTest_sc_ucalc_parallelism (133 s), CppunitTest_sc_parallelism (225 s).
- Job đóng gói `q261204-133110-e1ac` (vm103:1): áp 624 patch, chạy xong.
  - `.deb`: `/data/hst-build-queue/out/q261204-133110-e1ac/HSTOffice_1.0.5-beta.1_Linux_x86-64.deb`, SHA-256 `59e9a4345a3b30f4e9a0dab1b26492fda2f5324e543fd8e98e70ca0dc4c84ec7`.
  - `.rpm` và AppImage nằm cùng thư mục; SHA-256 của chúng có trong `SHA256SUMS`.

### (iii) macOS

- Workflow "Desktop macOS", run **47276947274** (workflow_dispatch, mode=full, ref rc/1.0.5-test @ ff83b766).
- **arm64: success** (12:51 → 13:41, khoảng 50 phút).
- **x86_64: success** (12:51 → 14:25, khoảng 1 giờ 34 phút).
- Job `sign`: skipped, đúng như dự kiến trên rc. Không chạy build release hay ký.

## Cảnh báo / ghi chú

- Đầu nhánh fix/draw-insert-page-from-file-1.0.5 là `e519cf49`; nhiệm vụ không ghi SHA cho nhánh này. Nó gồm dce6f9d4 (fix) và e519cf49 (test runtime).
- rc cục bộ trong `/home/office` đang ở `be2fe228`, tức là lệch với origin. Tôi không đụng vào nó và gộp từ `origin/rc/1.0.5-test`.
- Linux phải chạy hai job: job test (make full, có ccache, 754 s) và job đóng gói. Hai job chạy nối tiếp trên vm103, không chồng lên nhau.
- Dọn dẹp: đã xóa worktree `/home/wt/rc-final2-105` cùng nhánh tạm `merge/rc-final2-105`, và xóa cây tạm trong scratch.

## Câu hỏi còn mở

- Không có.

Status: DONE
