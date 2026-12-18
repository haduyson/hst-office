# Train tập dượt train/1.0.3-005 (integrator-103, 19/11/2026)

## Kết quả
- `train/1.0.3-005` = `origin/feat/lo-26.8.3.1@5c696fa9` + 13/16 nhánh, đã push **631789ea**. Không rebase, không đụng main.
- Đề bài ghi 17 nhánh nhưng chỉ liệt kê 16. Hai nhánh 1.0.3 còn lại đều đã nằm sẵn trong train: `fix/quality-ci-1.0.3` đã ở trong nền, `feat/sheets-1.0.3-engine` đã ở trong `feat/sheets-1.0.3`.
- Thứ tự merge theo BUILD_MATRIX "Build train": nhánh chuyển tiếp trước, rồi nhánh chờ lâu nhất. Không nhánh nào có carry hay ready_since, nên xếp theo tên nhánh. series/vi-overrides gộp union + dedupe như `queue_train_git`.
- Tách tạm toàn bộ dải 1.0.3 lên nền mới nhất: lúc 09:04, mọi đầu nhánh đều có commit mà train 004 chưa có.

## Đầu nhánh (09:04)
| Nhánh | SHA | Trong train |
|---|---|---|
| feat/features-engine-1.0.3 | dbdf6137 | có (đầu nhánh sau đó đã lên 9594eedc) |
| feat/hst-equation-1.0.3 | 5963d1d8 | có |
| feat/macos-launchers-1.0.3 | c0b4056f | có |
| feat/mailmerge-1.0.3 | 5771ef4e | có |
| feat/misc-1.0.3 | f160da47 | **bỏ ra** |
| feat/pdf-preview-1.0.3 | 44da0390 | có |
| feat/ribbon-1.0.3 | 4c5d61e2 | có |
| feat/ribbon-custom-1.0.3 | 36d015aa | có |
| feat/sheets-1.0.3 | acee2dca | có |
| feat/vnd-usd-1.0.3 | b00ecc73 | có |
| fix/core-bugs-1.0.3 | 8451570e | **bỏ ra** (đầu nhánh sau đó đã lên eceb6f29) |
| fix/unrepro-reports-1.0.3 | e82022c0 | **bỏ ra** |
| fix/updater-1.0.3 | 8c51fda7 | có |
| fix/user-reports-1.0.3 | ca9cf3d7 | có |
| perf/large-docx-1.0.3 | dff76335 | có |
| perf/large-file-1.0.3 | 441ca406 | có |

## Xung đột không cơ học: nhánh bị bỏ ra
1. **feat/misc × feat/macos-launchers**, tệp `hst_office/startup_prompts.py`. Gộp chữ thì dễ, nhưng `test_automation_start` hỏng 2 test: thông báo `mac_launchers` không nằm trong `FOR_PERSON`. S0 đã quyết: có đưa vào. Đã sửa cục bộ (eb129451, xem mục cuối).
2. **fix/unrepro-reports × features-engine (ai.xcs) + hst-equation (formula.xcs)**, tệp `META-INF/manifest.xml`. Commit 9917d79a của unrepro chuyển mọi .xcs vào officecfg. S0 đã quyết theo thiết kế của unrepro. Đã thêm Formula.xcs vào patch core cục bộ (b1992b0f). AI.xcs đã có sẵn trong patch và giống hệt bản của features-engine. Chủ features-engine và equation sẽ tự bỏ .xcs khỏi phần mở rộng.
3. **fix/core-bugs × feat/hst-equation**: git không báo xung đột, nhưng hunk 4 của `hst-rtf-inline-object-position.patch` không áp lên `rtfdocumentimpl.cxx` (Destination::OBJECT). Equation đã viết lại phần gửi đối tượng (`sendObject` + bộ đệm ô bảng) và đã chuyển run position. S0 quyết: giữ cách của equation; core-bugs bỏ hunk 4, giữ test `testRunPositionMovesInlineObjects`.

## Xung đột cơ học: chỉ giải trên train (chủ nhánh cần làm lại khi gộp thật)
- `OptionsDialog.xcu` + `test_appearance_options.py`: features-engine (AI) × equation (Công thức) × ribbon-custom (Ribbon). Giữ cả ba trang; test mong 8 nhãn.
- `actions.py`, `dispatch.py` (import, tên lệnh): features-engine × equation. Giữ cả hai bên.
- `hst_office_component.py` SERVICES: features-engine × macos-launchers (PdfOpen), mailmerge × vnd-usd. Giữ tất cả.
- `icon-themes-src/hst/metadata/families.json`: features-engine (ChemFormula) × ribbon (biểu tượng AI). Merge 3 chiều theo `family`: 494 mục, không mục nào bị cả hai bên sửa, định dạng giữ nguyên từng byte.
- `Jobs.xcu`: vnd-usd × mailmerge × equation. **Lỗi ẩn:** equation × mailmerge tự gộp mà không báo xung đột, sinh ra hai nút anh em `Events/OnLoad`, làm `test_excel_addin_calls` hỏng. Đã gộp lại thành một nút OnLoad (FormulaOpen, ExcelAddinCalls, MailMergeWord).
- `startup_prompts.py` + `test_startup_prompts.py`: updater × macos-launchers. `run()` đồng bộ launcher trước, rồi `_update_resume` (S0 đã duyệt thứ tự này).
- `scripts/perf/large-file-memcap-linux.sh`, `large_file_fixtures_huge.py`: large-docx mang bản cherry-pick của 7d9c9253. Lấy bản mới hơn của large-file (bao trùm bản cũ).
- **Vỡ thứ tự series** (commit 631789ea, chỉ sửa ngữ cảnh hunk):
  - `sc/Module_sc.mk`: `hst-calc-table-auto-expand` (features-engine) × sheets (`dynamic-array-engine` fuzz 2; `excel-parity`, `bond-functions`, `1900-dates` không áp).
  - `sw/Library_sw.mk`: equation × large-docx (`hst-sw-large-docx-pagination`, `hst-sw-page-count-above-65535` không áp).
  - Dispatcher không bao giờ cho các cặp này đi chung một train (chung tệp LibreOffice), nên lần gộp cuối sẽ vướng lại nếu không có một chủ nhánh dựng lên trên nhánh kia.

## Kiểm tra
- Cây kiểm tra tối thiểu (không chép cả cây): 1 135 tệp mà series đụng tới, lấy từ `libreoffice-26.8.3.1-pristine`, cộng tệp vi trong translations và dictionaries giải nén từ tarball; tổng 56 MB.
- `apply-patches.sh --check`: rc 0, áp được 493/493 patch.
- Fuzz khác 0: chỉ `hst-sheets-excel-1900-dates.patch` (docsh2.cxx hunk 2, fuzz 2). Lỗi này có sẵn khi chỉ ghép nền + sheets, nên thuộc chủ sheets.
- Offset khác 0: 112 dòng (94 dòng của patch nền, 19 dòng của patch nhánh). Danh sách: `train-1-0-3-005-offsets.txt`.
- Lint series:
  - Không có dòng trùng, không có patch mồ côi; giữ đúng thứ tự series của nền và của từng nhánh.
  - Lint patch của hàng đợi chỉ báo nhầm: thiếu `translations/` trên cây pristine (S0: bỏ qua), và `hst/` mới (đã có cc82dc79, chạy lại sạch).
- `gla11y-fresh-tree.sh`: rc 0; ribbon v3 parity: 0 lỗi.
- tests/unit: 343/344 tệp đạt. `test_usb_token_nss_real` hỏng cả trên nền (do môi trường).

## Build (priority 30, SHA 631789ea)
| Job | Loại | Kết quả |
|---|---|---|
| q261119-093308-9470 | Linux đóng gói | đang chờ |
| q261119-093309-4727 | Windows MSI | đang chạy (hst4) |
| q261119-093311-8419 | Linux, 6 test smoke của train | đang chờ |

Linux tách thành 2 job vì `submit --test` bỏ đóng gói (chỉ job nội bộ của train mới vừa test vừa đóng gói).

## Việc của S0 sau quyết định (đã commit cục bộ, CHƯA push)
- Hệ thống quyền của phiên đã chặn lệnh push lên nhánh chủ. Các commit nằm trong `/tmp/claude-0/-home-office/9b7a3a59-b584-43cf-95a7-4b248497ec7a/scratchpad/owner-branch-commits.bundle`.
- `fix/unrepro-reports-1.0.3` → dd621588:
  - b1992b0f: thêm Formula.xcs vào patch core; test core-settings đạt.
  - dd621588: bọc `OUString(...)` hai nhánh toán tử ba ngôi ở `ucalc_sharedformula.cxx:2822`.
  - Series áp fuzz 0. Test `CppunitTest_sc_ucalc_sharedformula` **chưa chạy** vì cần push SHA trước.
- `feat/macos-launchers-1.0.3` → eb129451: merge misc vào, `mac_launchers` vào `FOR_PERSON`, thêm test; `test_automation_start` đạt.

## Cập nhật 11:15: train 005 hỏng, dựng train 009
- Windows 4727 của train 005 **hỏng biên dịch**: `DomainMapper_Impl.cxx:9244 'NestedCode' is not a member of 'writerfilter::hst'`.
  - Nguyên nhân: equation thêm `namespace writerfilter::hst`; bên trong writerfilter, namespace này che `hst` toàn cục mà mailmerge dùng (`hst::wordmerge::`).
  - Đã huỷ Linux 9470 và 8419 (GCC tra tên theo cùng quy tắc, chắc chắn hỏng y như vậy).
- Chủ sở hữu đã duyệt push và S0 đã push hai nhánh: unrepro dd621588, launchers eb129451. Đã gửi job q261119-110218-b83e (`--modules sc --test CppunitTest_sc_ucalc_sharedformula`, prio 40).
- `train/1.0.3-009` @1087d910 (số 006–008 đã do dispatcher dùng), gồm đủ 16 nhánh:
  - features 03fadb6b, equation 5f0136bf, launchers eb129451, mailmerge 5771ef4e, misc 3bbdc153, pdf-preview 0d6ed09a;
  - ribbon 03365bd8, ribbon-custom 3bb86dea, sheets f8add2ef, vnd-usd b00ecc73, core-bugs b77479d1, unrepro dd621588;
  - updater 0954ae64, large-docx b5757197, large-file 441ca406;
  - user-reports ca9cf3d7 đã có sẵn trong train khi tới lượt merge.
- Kiểm tra 009:
  - apply-check: rc 0, 510/510 patch; fuzz chỉ còn ca sheets docsh2 (có sẵn); 121 dòng offset.
  - lint sạch (cc82dc79); gla11y rc 0; tests/unit 349/350 (NSS hỏng cả trên nền).
- Build 009: Linux đóng gói q261119-111107-dc99, Windows q261119-111110-2bf4, Linux test q261119-111112-5df0 (6 smoke + `sw_rtfimport` + `sc_ucalc_sharedformula`).

## Các chỗ giải chỉ trên train, nhánh chủ CHƯA sửa (train cuối không được dựa vào)
1. `OptionsDialog.xcu` + `test_appearance_options.py`: features-engine × equation × ribbon-custom (xung đột git; giữ cả 3 trang).
2. `actions.py`, `dispatch.py`: features-engine × equation.
3. `hst_office_component.py`: features-engine × macos-launchers; mailmerge × vnd-usd.
4. `icon-themes-src/hst/metadata/families.json`: features-engine × ribbon.
5. `Jobs.xcu`, gộp thành một nút OnLoad: vnd-usd × mailmerge × equation. Phần equation × mailmerge tự gộp mà không báo xung đột, sinh nút trùng.
6. `startup_prompts.py` + `test_startup_prompts.py`: updater × macos-launchers (thứ tự đã duyệt: sync rồi resume).
7. `manifest.xml` + xoá `formula.xcs`: equation (chủ nhánh đang sửa).
8. `scripts/perf/large-file-*`: large-docx (cherry-pick cũ) × large-file.
9. Ngữ cảnh `sc/Module_sc.mk`: features-engine `hst-calc-table-auto-expand` × sheets (4 patch).
10. Ngữ cảnh `sw/Library_sw.mk`: equation × large-docx (2 patch).
11. `::hst::wordmerge` trong patch trộn thư: mailmerge × equation (equation sẽ đổi tên namespace).
- Mục 1–6 và 8 là xung đột git giữa các nhánh. Chúng sẽ xuất hiện lại ở lần gộp cuối, trừ khi một chủ nhánh merge nhánh kia vào nhánh mình trước.
- Mục 9–10 cần một chủ nhánh dựng lại patch trên patch của nhánh kia.

Status: DONE_WITH_CONCERNS
Summary: Train 005 đã dựng và push với 13/16 nhánh; check/lint/gla11y sạch; 3 build đang chạy. Phát hiện 3 xung đột thiết kế, 8 chỗ giải cơ học và 2 chỗ vỡ thứ tự series.
Concerns/Blockers: Chưa push được nhánh chủ (bị chặn quyền), nên train 006 và test sc_ucalc_sharedformula phải chờ. Kết quả build 9470/4727/8419 đang chờ.

## rc/1.0.3 (S0 quyết 13:40: theo cách làm rc/1.0.2-batch5)
- Tạo từ đầu train 009 (1087d910) sau khi 009 xanh: Linux dc99 (deb/rpm/AppImage), Windows 2bf4 (MSI). Merge tiếp, không rebase, không đụng main.
- 03f86047: làm mới ngữ cảnh Module_sc.mk/Library_sw.mk (mục 9–10); patch trộn thư lấy lại nguyên bản vì equation đã đổi namespace thành `writerfilter::hstmath` (mục 11 hết). Mục 7 hết: equation đã tự bỏ formula.xcs.
- 0e21cf50: thêm `tests/unit/test_extension_xcu_unique_nodes.py` (hỏng khi .xcu có hai nút anh em trùng tên, ví dụ hai Events/OnLoad).
- Vòng 3 @45881c00: 516/516 patch fuzz 0, `apply-patches --check` rc 0, lint sạch, tests/unit 350/351 (NSS hỏng cả trên nền).

| Vòng rc | SHA | Linux đóng gói | Windows | Linux test |
|---|---|---|---|---|
| 1 | 0e21cf50 | 5888 xong | 35ce xong | bf23 (9 target) đang chạy |
| 2 | 5a0e7ac5 | – | 9f2c (cho cổng 125 % của ribbon) | – |
| 3 | 45881c00 | fee8 | 0521 | b954 (11 target) |

## Bảng nhánh trong rc/1.0.3 (cập nhật 15:10)
| Nhánh | Đầu nhánh trong rc | Job xanh chứng minh |
|---|---|---|
| feat/lo-26.8.3.1 (nền) | e35b1353 | nền; train 011 đang build |
| feat/features-engine-1.0.3 | 8108d384 | chưa có job riêng của đầu nhánh; build rc |
| feat/hst-equation-1.0.3 | 82cf2a65 | q261119-140539-25df (2/2, trên merge b32f13b4) |
| feat/macos-launchers-1.0.3 | eb129451 | tests/unit; build rc (macOS: CI RC) |
| feat/mailmerge-1.0.3 | 5771ef4e | build rc |
| feat/misc-1.0.3 | 3bbdc153 | build rc |
| feat/pdf-preview-1.0.3 | 0d6ed09a | build rc |
| feat/ribbon-1.0.3 | ef5e1b59 (c08b9865 + 2 commit chỉ có test) | Windows riêng 2e2d bị huỷ; dùng rc 9f2c/0521 |
| feat/ribbon-custom-1.0.3 | 6daf9f23 | train 008 passed (3bb86dea) + commit chỉ có test |
| feat/sheets-1.0.3 | c507f80d | q261119-114325-4666 (12/12) |
| feat/vnd-usd-1.0.3 | b00ecc73 | build rc |
| fix/core-bugs-1.0.3 | b77479d1 | build rc (`sw_rtfimport` trong b954) |
| fix/unrepro-reports-1.0.3 | dd621588 | q261119-110218-b83e (`sc_ucalc_sharedformula` đạt) |
| fix/updater-1.0.3 | 62d56824 | train 006 passed (9701b457) + script test |
| fix/user-reports-1.0.3 | ca9cf3d7 | có sẵn qua nhánh khác; build rc |
| perf/large-docx-1.0.3 | b5757197 | train 007 (đang build) |
| perf/large-file-1.0.3 | 6dc6f03b | q261119-112359-4742 (9/9) + 5f6b/59d7 |
| fix/mathtype-blur-1.0.3 | 88e7e4f9 (= 5dcc06e2 + nền) | q261119-141022-6afa (`sw_core_view` đạt) |
| fix/insert-symbol-1.0.3 | 60a3f990 (afeb7f8b + test) | q261119-122657-f92c (`svx_hst_symbol_search` đạt) |
| fix/draw-a11y-crash-1.0.3 | chưa merge | đang chờ chủ nhánh gửi job xanh |

## Smoke rc trên MSI cuối (sau 18:00, Windows HST5, script đã có sẵn trên HST5)
1. Pop-up cập nhật, hai giai đoạn "Để sau" và "Bỏ qua" (script update-popup drive).
2. Shift+F10 → "Tùy chỉnh ribbon…" → Enter mở hộp thoại (kiểm thay đổi 6daf9f23).

## BẢNG CUỐI 18:00: rc/1.0.3 @b1b273d7 (vòng cuối, đẩy lúc 17:32)
Build vòng cuối (prio 35): Linux đóng gói q261119-173237-99b5, Windows q261119-173241-002e, Linux test q261119-173245-6bd4 (19 target).
Kiểm tra: 527/527 patch fuzz 0, `apply-patches --check` rc 0, gla11y rc 0, tests/unit 354/355 (NSS hỏng cả trên nền), lint sạch.

| Nhánh | Đầu nhánh trong rc | Job xanh chứng minh | Test riêng trong job test rc |
|---|---|---|---|
| feat/lo-26.8.3.1 (nền) | e35b1353 | nền | 6 test smoke |
| feat/features-engine-1.0.3 | 8108d384 | build rc | sc_hst_table_input, filter_pdf, sc_ucalc_sharedformula; unit test_ai_* |
| feat/hst-equation-1.0.3 | 892eb792 (e055bffd + Python) | q261119-154022-35b5 (starmath 3/3) | starmath_qa_cppunit, sw_rtfexport8; unit test_formula_place |
| feat/macos-launchers-1.0.3 | eb129451 | tests/unit (test_automation_start…) | unit |
| feat/mailmerge-1.0.3 | 5771ef4e | build rc | sw_hst_mailmerge_word, sw_hst_merge_result_pages; unit test_mail_merge_* |
| feat/misc-1.0.3 | 3bbdc153 | build rc | svx_unit; unit test_automation_start |
| feat/pdf-preview-1.0.3 | 0d6ed09a | build rc | unit test_check_msi_pdf_preview (Explorer: smoke Windows) |
| feat/print-cancel-back-1.0.3 | b289f2cc | q261119-164845-9909 (vcl_hst_print_panel) | vcl_hst_print_panel |
| feat/ribbon-1.0.3 | 1b2ec337 | gla11y/parity trên merge; MSI rc d2ae, 002e | unit test_ribbon_* |
| feat/ribbon-custom-1.0.3 | fadda75f | train 008 passed | unit |
| feat/sheets-1.0.3 | c507f80d | q261119-114325-4666 (12/12) | sc_ucalc_formula, sc_cond_format |
| feat/vnd-usd-1.0.3 | b00ecc73 | build rc | unit test_excel_addin_calls, test_number_words_addin |
| fix/core-bugs-1.0.3 | b77479d1 | build rc | sw_rtfimport (testRunPositionMovesInlineObjects) |
| fix/draw-a11y-crash-1.0.3 | 33bd03a9 | q261119-163247-09c4 (sd_a11y); đỏ 23b1 hỏng đúng | sd_a11y |
| fix/insert-symbol-1.0.3 | 60a3f990 | q261119-122657-f92c | svx_hst_symbol_search |
| fix/mathtype-blur-1.0.3 | 88e7e4f9 | q261119-141022-6afa; job đỏ 1183 còn trong hàng đợi | sw_core_view |
| fix/measure-unit-cm-1.0.3 | 440ee22b | q261119-145755-f721 + q261119-151312-01cf (8/8 sc) | – |
| fix/sharedformula-crash-1.0.3 | 3b5c7196 | q261119-170019-50e5 (4/4); đỏ ed19 crash | sc_ucalc_sharedformula |
| fix/unrepro-reports-1.0.3 | dd621588 | q261119-110218-b83e | sc_ucalc_sharedformula |
| fix/updater-1.0.3 | 1b3990d7 | train 006 passed + script test | unit |
| fix/user-reports-1.0.3 | ca9cf3d7 (qua nhánh khác) | build rc | sw_uiwriter9; unit test_update_handler |
| perf/large-docx-1.0.3 | b5757197 | train 007 | sw_core_layout, sw_ooxmlexport |
| perf/large-file-1.0.3 | 6dc6f03b | q261119-112359-4742 (9/9) | sc_cond_format |

**Không vào (lùi sang vòng ~20:00):**
- feat/mathtype-hintbar-1.0.3 1fb50643: job q261119-171850-b3e0 hỏng biên dịch (`cppu::WeakReferenceHelper` không tồn tại, cần `css::uno::WeakReferenceHelper`).
- Chấm trạng thái máy in của print-103 (fc3842f3; chủ sở hữu cho gia hạn riêng).

**Ghi chú phát hành:** "Chuyển công thức giữ nguyên số trang; một số công thức có thể nhỏ đi tới 25 % để vừa chỗ của MathType."

## Sau 18:00 (S0 17:33)
- Job đỏ phải HỎNG: mathblur 1183 (gửi lại prio 34 sau khi job Linux rc chạy), a11y 063e và 270c (đang chạy).
- macOS: build MỘT lần trên SHA rc cuối sau vòng ~20:00 (chấm trạng thái máy in + thanh gợi ý). Nếu vòng 20:00 trễ quá 21:00, build trên b1b273d7.
- Smoke Windows trên MSI 002e: cập nhật Để sau/Bỏ qua; Shift+F10 → Tùy chỉnh ribbon; trang In Hủy/Quay lại ở 125 %; Draw bảng không treo (ribbon phụ trách); đơn vị đo cm.

## Quyết định chủ sở hữu 18:40 (qua S0)
- Nhãn đơn vị giữ "Xenti-mét".
- Kiểm tra macOS cho #15/#16 (launcher): chỉ dùng build GitHub macOS (`desktop-macos.yml`, mode full) trên SHA rc cuối cùng, kèm test launcher và các bước smoke/launch có trong workflow; báo đạt/hỏng.
- Start Center mới (feat/start-center-1.0.3, home-103, dự kiến xanh khoảng 23:00) vào 1.0.3, đi chung một vòng rc với cảnh báo tệp lớn (feat/large-doc-warning-1.0.3). Vòng ~20:00 vẫn giữ: chấm trạng thái máy in (b289f2cc..3c900658), thanh gợi ý đến 9b678ff1, test watchdog a11y, fill-style của ribbon nếu xanh kịp.
- macOS và các workflow GitHub chỉ chạy ở vòng cuối cùng.
- Ghi chú phát hành: "Tệp chữ thuần rất lớn (trên 200 MB) có thể không mở được với 16 GB RAM; HST cảnh báo khi mở tệp trên 100 MB."

## Vòng rc 19:00 @ffc9628b
- Thêm: chấm trạng thái máy in (b289f2cc..3c900658, 5efc), thanh gợi ý 9b678ff1 (14da), test watchdog a11y 4f92f705 (f967).
- 529/529 patch fuzz 0, gla11y rc 0, tests/unit 355/356 (NSS hỏng cả trên nền).
- Build: Linux q261119-190048-5812, Windows q261119-190051-ce92, test q261119-190054-e0c5 (20 target).
- Build b1b273d7: Windows 002e xong, Linux 85f9 xong (deb/rpm/AppImage); test 6bd4 còn chờ.
- Chờ vòng Start Center: feat/large-doc-warning-1.0.3 084f3496 (xanh 4caf đang chạy), fill-style của ribbon nếu xanh; macOS + workflow GitHub chỉ ở SHA cuối.
- 21:11: rc ffc9628b XANH trọn vẹn. Windows ce92 MSI, Linux 5812 deb/rpm/AppImage, test e0c5 20/20 đạt (gồm `sc_ucalc_sharedformula`: bản sửa crash có hiệu lực).
- Cảnh báo tệp lớn 23eb29af (xanh 7424) đã merge cục bộ cho vòng ~23:00.

### 22:25: Start Center 234264d4 (green 494e) đã merge vào rc cục bộ
- rc-1.0.3 cục bộ = **590dda53** (4ab4584a + `merge --no-ff` 234264d4). Chưa push; chờ S0 trả lời lúc 22:40 về lỗi khởi động lần đầu và fill-style.
- apply-patches --check rc=0 (531/531), fuzzscan: không có FUZZ/FAIL, gla11y-fresh-tree rc=0 (sfx 0 fatal; ribbon v3 0 lỗi), unit 357/358 (riêng NSS lỗi, base cũng lỗi).
- Ghi chú: nhánh feat/start-center-1.0.3 đã lên ac441f66 (sửa repaint tile, 1 commit, chỉ hst-start-center-redesign.patch). Commit này KHÔNG có trong rc.

### 22:37: rc/1.0.3 đã push = **e03e0ba4** (ffc9628b..e03e0ba4, fast-forward)
- Thêm so với ffc9628b: large-doc 23eb29af, AI e1774ffe, ribbon-custom acea6764, Start Center 234264d4, ribbon fill-style 75388afa (S0 duyệt 22:45: mã nguồn ổn, chỉ MSI hỏng).
- ac441f66 (Start Center, repaint tile) KHÔNG vào: job 5afc vẫn đang build lúc push, nên theo quy tắc của S0 bỏ ra.
- Kiểm tra trên e03e0ba4: apply-check 531/531 rc=0, fuzzscan không FUZZ/FAIL, gla11y rc=0 (ribbon v3 0 lỗi), unit 357/358 (NSS như base).
- Đã nộp, prio 35: Linux package q261119-223704-32d9; Linux test q261119-223706-ad22 (22 target duy nhất: e0c5 đã có sc_hst_table_input). macOS mode=full: GitHub run 44556858794.
- Windows: CHƯA nộp; chờ S0 "go" (lỗi khởi động lần đầu là rò môi trường harness trên HST5). Đã gửi SHA cuối cho wininfra-103.

### 22:52: rc/1.0.3 CUỐI = **582a7e91** (e03e0ba4 + ac441f66, xanh 5afc)
- Kiểm tra: apply-check 531/531 rc=0, fuzzscan không FUZZ/FAIL, gla11y rc=0, unit 357/358 (NSS như base).
- Đã huỷ job của e03e0ba4: 32d9, ad22, d39a (Windows do S0 nộp), GitHub run 44556858794.
- Job mới, prio 35, theo SHA: Linux package q261119-225226-0bfc, Linux test q261119-225228-2cda (22 target), Windows q261119-225231-2846, macOS mode=full run 44559709143. Đã báo wininfra-103.
- S0: chủ dự án HOÃN phát hành 1.0.3 (khoảng 22/11) để làm lại Start Center giống mockup 100 % (home-103, nhánh feat/start-center-v2-1.0.3). Các job của 582a7e91 vẫn chạy hết để làm mốc so sánh; sẽ có thêm 1 vòng rc khi chủ dự án duyệt Start Center v2. Không merge vào main.
- Vòng rc kế tiếp (Start Center v2): S0 yêu cầu merge thêm test/start-center-checks-1.0.3 @218f5be6 (chỉ test + docs/BRAND.md; đạt trên 0bfc: banner 79/79, unsaved-documents 7/7).
- Vòng rc kế tiếp: S0 thêm fix/recovery-first-copy-1.0.3 @196dde44 (đỏ 3/4 lỗi → xanh 4/4; check-unsaved-documents 13/13 × 3; patch nằm cuối series).
- Vòng rc kế tiếp: S0 thêm fix/banner-fit-1.0.3 @6708ef47 (Linux 36/36, Windows 100 % 18/18, 125 % 18/18). Danh sách vòng: 218f5be6, 196dde44, 6708ef47, cộng Start Center v2 khi chủ dự án duyệt.

### 04:11 20/11: kết quả mốc 582a7e91
- Linux package q261119-225226-0bfc: XONG (đạt).
- Linux test q261119-225228-2cda: 22/22 PASS.
- Windows q261119-225231-2846: XONG; wininfra-103 cài thử trên HST1, khởi động sạch 3/3 (cửa sổ ~4,2 s). Lỗi "khởi động lần đầu" là rò môi trường harness, không phải lỗi MSI.
- macOS run 44559709143: arm64 ĐẠT (dmg verify đạt, 5 launcher ok, coexistence 0 lỗi). x86_64 TRƯỢT: hết ngân sách build 5 h (budget-stop sau 18034 s, ccache đã lưu), không có dmg; không phải lỗi mã.
- Đề nghị: vòng rc Start Center v2 chạy macOS lại (cache x86_64 đã ấm), hoặc `gh run rerun 44559709143 --failed` nếu cần dmg x86_64 của 582a7e91.

### 07:05 20/11: vòng rc cuối, chuẩn bị cục bộ (chưa push, chưa build)
- rc-1.0.3 cục bộ = 2590c7b6, trên 582a7e91: v2 56e878f7 → 47b1e57b (bỏ banner khỏi Start Center, menu giãn theo mockup; f38b PASS), banner-fit 6708ef47, recovery 196dde44, checks 218f5be6 → 28b09b82, sửa collector aa4e1efa (chỉ trên rc; 47b1e57b mang cùng thay đổi).
- Cổng trên 4e2… (trước 28b09b82, chỉ khác 1 script runtime): apply 534/534 rc=0, fuzz 0, gla11y rc=0, unit 360/361 (NSS như base). Cây sạch so với HEAD.
- Chờ: SHA xanh của ribbon-103 cho fix/backstage-print-fits-1.0.3 (d2b8a714: Windows b176 hỏng do hạ tầng).
- Đã biết: phần tĩnh của check-start-center-banner.py còn theo thiết kế cũ (hststartcenter.ui, btnSolution*), nên sẽ lỗi trên v2 dù không còn banner.

### 09:34 20/11: rc/1.0.3 CUỐI = **b1b94421** (582a7e91..b1b94421, fast-forward)
- Gồm: Start Center v2 47b1e57b, banner-fit 6708ef47, recovery 196dde44, checks 795f18e1, sửa collector aa4e1efa, print-close 965638e0 (Windows 9568 / Linux 22ea xanh), find-replace 49422c95 (2331; red 19 lỗi trên 22ea → xanh).
- Cổng: apply 536/536 rc=0, fuzz 0, gla11y rc=0, unit 362/363 (NSS như base), cây sạch so với HEAD trước khi push.
- Job prio 35 theo SHA: Linux package q261120-093423-73bd, Linux test q261120-093427-ed86 (22), Windows q261120-093429-a902 (hst4), macOS run 44661771558. Đã gửi id cho ribbon-103 và wininfra-103.

### 12:05 20/11: kiểm tra runtime trên gói rc b1b94421 (73bd Linux, a902 Windows)
| Kiểm tra | Linux 73bd | Windows a902 (HST5) |
|---|---|---|
| Start Center redesign (light/dark × 100/125 × vi/en) | 8/8 PASS | collector 100 %: 21 PASS; 125 %: 17 PASS + 4 INFO (1366x768 cuộn hàng thẻ cuối, đã biết), 0 FAIL; judge 8/8 |
| Start Center top border | PASS | – |
| Start Center checks (795f18e1) | 73/73 | – |
| Banner-fit | 36/36 | 36/36 (judge trên Linux) |
| Recovery first copy | 4/4 | qua check-recovery-kill-windows "first": PASS (harness first-copy chỉ chạy Linux: signal.SIGKILL) |
| Recovery kill (Windows) | – | 11/12; bigsave lỗi vì thiếu fixture lon.docx (không có trong repo), không phải lỗi sản phẩm |
| Unsaved documents | 13/13 | – |
| Find-replace labels (vi+en) | 30/30 ok; đỏ trên 22ea: 19 lỗi | all passed; đỏ trên 1782: 19 lỗi |
| Print-close / fits (ribbon-103) | 24/24, fits gen 36/36 | 42/42, fits 36/36 |
| Linux test ed86 | 22/22 PASS | – |
- Ảnh/log: /data/hst-agents/integrator-103/rt/linux-b1b9/, /data/hst-agents/integrator-103/win/out-a902-collect/{sc,bf}/, /data/hst-agents/integrator-103/win/out-a902-ui/, out-a902-fr/, out-1782-fr/.
- HST5: lượt 1 vượt giờ (11:04–11:23 hết timeout ui, tiến trình còn chạy; lấy lại lock 11:23–11:33 cho banner-fit 125 %, tỉ lệ màn hình đã trả về 100 %). Các lượt sau ≤7 phút.
- macOS run 44661771558 đang chạy.
- 12:16: lỗ hổng bigsave đã đóng. Nhánh mới test/recovery-bigsave-fixture-1.0.3 @ac98ab2b (trên rc b1b94421): tests/runtime/make_large_docx_fixture.py tạo .docx tổng hợp ~18,8 MB (văn bản, bảng, ảnh nhiễu có seed; không dữ liệu cá nhân; cùng byte mỗi lần), bigsave dùng nó khi không có lon.docx; unit test 5 OK. Windows a902: check-recovery-kill-windows 13/13 PASS. Vào vòng rc sau.

### 13:10 20/11: tổng kết cho quyết định phát hành (rc/1.0.3 = b1b94421)
- Build: Linux 73bd (deb/rpm/AppImage) đạt; test ed86 22/22; Windows a902 (hst4, sha256 d0849407…) đạt; macOS run 44661771558 đạt cả arm64 và x86_64 (dmg verify đạt, 5 launcher ok; coexistence arm64 0 lỗi, x86_64 bỏ qua theo workflow).
- Runtime: tất cả xanh (bảng 12:05) + recovery kill Windows 13/13 với fixture tổng hợp; first-start a902 3/3 trên HST5 (wininfra-103; HST1 console không phải kiemtra).
- Vòng sau: test/recovery-bigsave-fixture-1.0.3 @ac98ab2b (chỉ test).
- Dọn: đã xoá image/MSI trên HST5 (C:\ và D:\hst-test\int103) và image cục bộ; giữ log/ảnh trong /data/hst-agents/integrator-103/{rt,win}. Xvfb :213 đã dừng.
