# Hạ tầng build 1.0.4: mục A5 và phần quy trình, công cụ của A7

Ngày 22/11/2026, giờ Asia/Saigon. Người làm: fullstack (build-infra-1-0-4).

## Kết quả

- Nhánh `fix/build-infra-1.0.4` (đầu `52e50c1f`) đã được push và **chưa merge main**. Nhánh tách từ `origin/main`
  (069e9191) rồi gộp `origin/fix/slot-stale-ui-domain` (0c5316a0). Phải gộp vì mã hạ tầng đang chạy thật nằm trên
  `feat/build-infra-parallel` + 0c5316a0, đi trước main 43 commit. Nếu chỉ tách từ main rồi triển khai thì sẽ lùi mất
  43 commit đó. Chỉ có một xung đột (`scripts/windows/hst4-tree.sh`): giữ cả hai hàm. Sau khi gộp, các tệp hạ tầng
  trùng khớp từng byte với bản đang chạy.
- **Đã triển khai lúc 14:40**, không gián đoạn job nào. Lúc đó chỉ có 3 job Linux chạy trên vm103 và không có job
  Windows nào. Dispatcher được khởi động lại bằng `build-infra-deploy.sh`, với KillMode=process nên job đang chạy
  không bị đụng.
  - `/data/hst-build/infra-current` → `infra-52e50c1f25d2` (trước đó: `infra-0c5316a075d6`).
  - vm103 tự nhận infra `52e50c1f25d2` lúc 14:41:43.
  - `/home/wt-build-infra` (CLI mà các tác tử gọi, vẫn giữ nguyên đường dẫn) chuyển sang `52e50c1f` ở dạng
    detached. Tôi không chuyển sang tên nhánh vì nhánh đó đang được checkout trong worktree tạm; worktree tạm này
    đã xoá sau đó.
  - Runner dùng chung `/home/wt-realwin-102/tests/realwin/interactive-task.ps1`: chép bản đã sửa vào (thay đổi trong
    working tree, giống `remote.py` vốn đã sửa sẵn ở đó).
- **Sự cố do tôi gây ra trên HST5 (khoảng 14:34:30), đã báo S0 ngay.** Xem mục 3.

## 1. A5

| Việc | Kết quả |
|---|---|
| Khe `hst5:D:\hst-build-s2` (LNK1136) | **Nguyên nhân:** hai job trên s2 bị huỷ (b1a2 lúc 02:47 và 7cba lúc 05:29 ngày 20/11) trong lúc đang biên dịch `sc/source/ui`. Lệnh Cancel cũ dùng `Stop-Process -Force`, nên `cl.exe` chết giữa chừng và để lại `filtdlg.o` bị cắt cụt nhưng mtime mới. make vì thế không biên dịch lại tệp này, và hai job sau (05:55, 06:50) hỏng với LNK1136. Job ab1c (19:51 ngày 20/11) đã biên dịch lại tệp. **Kiểm hôm nay:** chạy `slot clean` thật qua hàng đợi lúc 14:42: kiểm 12.798 object (tiêu đề COFF/bigobj và độ dài bảng ký hiệu cùng bảng chuỗi), 0 tệp hỏng, khe tự mở khoá. `filtdlg.o` hợp lệ (432.839 byte, 20/11 20:16). D: còn 22,4 GB. Hai job gần nhất trên s2 (20/11 19:51, 21/11 10:17) đều xong. Theo quyết định 14:24, tôi không chạy MSI để thử lại. **Chống tái diễn:** Cancel mới xoá các object hỏng được ghi từ lúc task bắt đầu (dòng dưới). |
| Lệnh dọn, khoá khe | `build-queue.sh slot list`, `slot lock <slot> --reason`, `slot unlock <slot>`, `slot clean <slot> --reason [--full] [--keep-locked] [--no-wait]` (`scripts/build_infra/slot_control.py`). Khoá chỉ áp cho một khe, không phải cả máy như `drain`: job đang chạy vẫn chạy xong. `clean` khoá khe, chờ khe rảnh, rồi dispatcher chạy việc dọn ở tiến trình nền, không chặn việc giao job cho khe khác, và mở khoá khi xong. Windows: xoá object hỏng; `--full` xoá `lo\workdir` và `lo\instdir`. Linux chỉ nhận `--full`, chạy dưới `flock` của chính `.lock` của khe. `list` hiện các khe đang khoá. Trạng thái nằm ở `/data/hst-build-queue/slot-control.json`, nhật ký ở `logs/slot-clean-*.log`. |
| Cancel giết cả cây tiến trình | **Windows** (`hst-queue-remote.ps1 -Action Cancel`): trước khi giết, dừng scheduled task. Sau đó quét tối đa 5 lượt, giết con cháu của runner cùng mọi tiến trình có dòng lệnh chứa đường dẫn của khe (ba cách viết `D:\x\`, `D:/x/`, `/cygdrive/d/x/`) và con cháu của chúng. Có kiểm tuổi để PPID bị dùng lại không kéo nhầm tiến trình cũ. Không bao giờ giết `mspdbsrv`, tiến trình dùng chung cả máy. Cuối cùng xoá object hỏng. **Linux:** nếu job đã cancel mà sau 120 s (`cancel_kill_after_seconds`) vẫn chạy, dispatcher `systemctl kill --signal=KILL hst-local-build-s<N>-*.scope`. Scope của make nằm ngoài process group và ngoài unit của job nên TERM không tới được. Bước này chỉ chạy khi runner hoặc unit còn sống, tức là còn giữ khoá khe, nên không đụng job khác. Thử trên HST5 với khe giả `D:\hst-test\infra-104\fake`: giết đúng 6 tiến trình (runner, ping con, tiến trình mồ côi dùng `D:/...`, con của nó, các conhost); tiến trình mồi của `fake-other` còn sống; Windows Search và explorer vẫn chạy; `cut.o` bị xoá, `good.o` còn. `Clean` và `Clean -Full` cũng đạt. |
| Chặn 0c5316a0 (ghi chú A3) | Tôi hiểu ghi chú A3 là: hạ tầng phải có bước chặn của commit 0c5316a0 (`invalidate_stale_ui_domains`) trên mọi khe chung, thì mới được build `refactor/hst-l10n-catalog`. Hiện trạng: bước này có trong nhánh và đã chạy từ 20/11 22:06. Bộ công cụ Windows `c2953b7a584ea62e` (đã tính lại, khớp) có trên hst5 (22:06:36), hst4 (23:03:16) và hst3 (21/11 08:08). hst1 còn `dfded6b7`, nhưng `start()` luôn đẩy công cụ mới trước job nếu máy rảnh. vm103 có infra 0c5316a0, nay là 52e50c1f. `tests/unit/test_stale_ui_domains.py` đạt. Bản này không thêm danh sách cấm ref. Nếu "chặn" nghĩa là hàng đợi phải từ chối build một ref thì việc đó chưa làm (xem câu hỏi). |

## 2. A7, phần quy trình và công cụ

| Việc | Kết quả |
|---|---|
| `test_dialog_on_screen.py` phụ thuộc thứ tự | **Nguyên nhân:** `watch_new_documents` chỉ import `com.sun.star.document` lúc chạy, sau khi bộ stub UNO của test đã được gỡ. Vì vậy test chạy riêng tệp thì hỏng 2 phép (`test_mac_full_screen...`, `test_moved_dialog_runs_again...`), còn chạy chung với tệp khác thì có lúc đạt. **Sửa:** hai lớp test liên quan tự cấp module này bằng `mock.patch.dict(sys.modules)`. Đạt khi chạy riêng tệp (17/17), riêng từng test, đổi thứ tự cùng `test_dialogs_fit_edits` và `test_uno_main_thread_store`, và trong `discover` toàn bộ. |
| `interactive-task.ps1` trả EXIT=93 giả | **Nguyên nhân:** tệp wrapper `.cmd` gọi dòng lệnh không có `call`. Khi lệnh là một tệp `.cmd` (như `run_main.cmd`), cmd.exe chuyển hẳn sang tệp đó, nên dòng ghi mã thoát không bao giờ chạy và runner hết chờ rồi trả 93. **Sửa:** thêm `call` và `exit /b %ERRORLEVEL%`. Wscript ghi mã thoát của cả cmd.exe vào tệp tạm rồi đổi tên, nên `exit N` trong batch cũng được ghi lại. **Tái hiện trên HST3** (console-lock 14:24:16 đến khoảng 14:27, đã nhả): bản cũ với a.cmd trả 93. Bản mới: a.cmd trả 0, b.cmd (`exit /b 7`) trả 7, c.cmd (`exit 5`) trả 5, `cmd /c exit 4` trả 4. Runner đã đưa vào nhánh ở `tests/realwin/` cùng `remote.py` (trước đây chỉ có trên nhánh `test/real-windows`). |
| Regex tên test (`queue_store.py:20`) | `TEST_RE` nay nhận dấu "-" sau ký tự đầu (`CppunitTest_[A-Za-z0-9][A-Za-z0-9_-]{0,99}`). `local-build.sh` có bản kiểm lại tương tự, nay cũng nhận "-". Test mới so khớp hai regex và kiểm cả trường hợp xấu (`CppunitTest_-x`, `;rm`). Các target có "-" trong LO 26.8.3.1: `sd_import_tests-smartart`, `sd_export_tests-ooxml1..4`, `sc_opencl-1/2`, `binaryurp_test-cache`... **Chạy thử smartart:** job `q261122-144130-a44b` (origin/main 069e9191, vm103:1, infra mới): **PASS** (`CppunitTest_sd_import_tests-smartart`, 297 s; job 14:41:45 đến 15:22:06; log `/data/hst-build-queue/out/q261122-144130-a44b/test-logs/`). Đây cũng là lần đầu infra mới chạy một job Linux trọn vẹn. |
| HST3 cài lại mốc chuẩn 1.0.2 | Dùng MSI phát hành `HSTOffice_1.0.2_Win_x86-64_en-US_vi.msi`, SHA256 `4d7992a1…0614917fb`, **khớp `SHA256SUMS` tải từ GitHub release v1.0.2**. Bản này lấy từ bộ đệm `/data/hst-agents/update-real-103/dl-102/`, đã kiểm `sha256sum -c` trên máy dev và kiểm lại trên HST3. Các bước: gỡ `{FDC1375E-DBC3-4EC5-B542-AA97FF22583C}` (EXIT 0), rồi cài bằng `install-msi.ps1` (EXIT 0, 29 s). **Mã sản phẩm nay: `{31FFEB7C-E01E-4CBA-A3BF-ED3914199777}`**, ProductVersion 1.0.2.10000, UpgradeCode `{A1751BCB-2603-4428-A5DE-419B438ECFBC}`, `soffice.exe` 1.0.2. Hồ sơ người dùng không bị đụng. Đã xoá MSI tạm và script tạm trên HST3. |
| Cảnh báo sớm khi /data dưới 25 GB | `data_warn_free_gib` = 25 (`scripts/build_infra/data_disk.py`). Mỗi tick, dispatcher đo dung lượng trống của ổ hàng đợi (`/data`). Dưới ngưỡng, nó ghi cảnh báo vào journal và `alerts.log`, tối đa mỗi giờ một lần. Danh sách thư mục lớn nhất do `du -xk -d1` đo ở luồng nền, không chặn dispatcher. `build-queue.sh list` cũng in cảnh báo cho mọi tác tử. Hiện `/data` còn 42 GB nên chưa có cảnh báo. |

Tài liệu đã cập nhật: `docs/CI.md` (Cancel, khoá và dọn khe, kill scope khi cancel Linux, cảnh báo /data).

## 3. Sự cố HST5 lúc khoảng 14:34:30 (đã báo S0 lúc 14:36)

- **Chuyện gì xảy ra:** lần thử đầu tiên của Cancel mới trên khe giả có lỗi ưu tiên toán tử trong PowerShell. Trong
  `@("a", (b) + '/', ...)`, dấu phẩy ghép mảng trước rồi mới cộng, nên mảng mẫu có phần tử `"/"`. Kết quả là bộ lọc
  khớp hầu như mọi tiến trình có dòng lệnh chứa "/", và tài khoản admin đã `Stop-Process` chúng.
- **Thiệt hại đã kiểm:** máy không khởi động lại (boot 18/11). explorer, sshd, dwm, winlogon và Defender vẫn chạy.
  Windows Search bị dừng và tự khởi động lại (sự kiện 7031 lúc 14:34:34). Không có job queue nào trên HST5 lúc đó.
  Tác tử "debugger mathtype-regression" giữ console-lock HST5 từ 14:30:59, nên tiến trình của nó quanh 14:34:30 có thể
  đã bị giết. Đã nhờ S0 báo tác tử đó chạy lại.
- **Sửa và chặn tái diễn:** mỗi mẫu đường dẫn được dựng bằng một câu lệnh riêng. Nếu một mẫu ngắn hơn 6 ký tự thì
  dừng hẳn (`refusing to match processes`). Trước khi chạy giết thật, tôi chạy thử chỉ liệt kê (dry-run) trên HST5:
  với `D:\hst-build` và `D:\hst-build-s2` lúc rảnh, kết quả không có tiến trình nào. Có test văn bản trong
  `test_build_queue_slot_control.py`. Bản lỗi chưa từng được triển khai.
- Bài học cho quy trình: thử lệnh giết tiến trình trên máy dùng chung thì luôn chạy dry-run (chỉ liệt kê) trước.

## 4. Kiểm thử

- Các tệp test của hàng đợi chạy theo cách của CI (`python3 -m unittest <tệp>`, mỗi tệp một tiến trình), đều đạt:
  `test_build_queue*.py`, `test_build_train*.py`, `test_stale_*.py`, `test_build_slots.py`, `test_build_log_errors.py`,
  `test_build_queue_slot_control.py` mới (14 test), `test_build_queue_tests.py` (thêm 2 test), `test_dialog_on_screen.py`.
- `unittest discover` toàn bộ `tests/unit` trong một tiến trình: 3254 test, 1 lỗi ở `test_pdf_open.py`
  (`test_the_hold_refuses_termination`, `TerminationVetoException` thành stub). Lỗi này không liên quan đến thay đổi
  của tôi; đây là một test khác cũng phụ thuộc thứ tự, ghi lại ở mục câu hỏi, chưa sửa vì ngoài phạm vi.
- Các bước kiểm của script triển khai (py_compile, `--help`, import `dispatch_loop`, `bash -n local-build.sh`) đều đạt.
  `check-doc-links.py` đạt.
- PowerShell: ParseFile trên HST5 cho 0 lỗi. `Test-ObjectFile` cho 300 object thật đều hợp lệ, còn các bản cắt 50%,
  bản cắt 10 byte và tệp toàn 0 đều bị nhận ra là hỏng.

## 5. Quay lui

- Dispatcher: `sudo /data/hst-build/infra-current/scripts/linux/build-infra-deploy.sh 0c5316a0`. Script tạo lại
  worktree `infra-0c5316a075d6` (bản cũ đã bị prune), đổi symlink, khởi động lại dispatcher và không đụng job đang chạy.
  vm103 tự nhận infra cũ ở job sau.
- CLI: `git -C /home/wt-build-infra checkout feat/build-infra-parallel` (bản cũ là a23254b9 và không có 0c5316a0;
  0c5316a0 chỉ đổi script của khe, không đổi CLI).
- Runner: `git -C /home/wt-realwin-102 checkout tests/realwin/interactive-task.ps1`. Bản trước khi thay được giữ ở
  `/tmp/claude-0/-home-office/9b7a3a59-b584-43cf-95a7-4b248497ec7a/scratchpad/interactive-task.ps1.before`. Tệp này
  có thể không còn, nhưng bản cũ cũng chính là bản ở HEAD của worktree đó.
- `slot-control.json` và các khoá cấu hình mới (`data_warn_free_gib`, `cancel_kill_after_seconds`) không ảnh hưởng
  đến bản cũ: bản cũ không đọc chúng.
- HST3: muốn quay về bản 1.0.2 cũ ({FDC1375E}) thì cần MSI build từ queue tương ứng. Không khuyến nghị, vì mốc chuẩn
  là bản phát hành.

## Câu hỏi còn mở

- "Chặn 0c5316a0": tôi đã kiểm và giữ bước chặn của 0c5316a0 trên mọi khe. Nếu S0 muốn hàng đợi **từ chối** build một
  ref hoặc nhánh trên khe chung (danh sách cấm trong `config.json`), đó là một tính năng mới. Phạm vi đã chốt nên tôi
  chưa làm. Có cần làm không? Nếu không, có thể gỡ lệnh cấm build `refactor/hst-l10n-catalog` ở A3.
- Lần build đầu của `refactor/hst-l10n-catalog` rồi đến một nhánh thường trên cùng khe chưa được kiểm thật, vì việc
  này cần build. S0 có muốn kiểm trong đợt build gộp không?
- `test_pdf_open.py` phụ thuộc thứ tự khi chạy `discover` trong một tiến trình (CI chạy từng tệp riêng nên không lộ).
  Có ghi thành việc riêng không?
- Có muốn đưa `remote_py` của `config.json` về `/data/hst-build/infra-current/tests/realwin/remote.py`, để runner đi
  theo bản triển khai thay vì worktree `wt-realwin-102`, không? Tôi chưa đổi.

Status: DONE_WITH_CONCERNS
Summary: Đã sửa, test và triển khai (14:40, không gián đoạn job) toàn bộ A5 và phần công cụ của A7 trên nhánh fix/build-infra-1.0.4 (52e50c1f, đã push, chưa merge). Khe s2 sạch (0/12.798 object hỏng). HST3 về đúng MSI phát hành 1.0.2 {31FFEB7C-E01E-4CBA-A3BF-ED3914199777}. Concern: lần thử Cancel đầu tiên có lỗi và đã giết nhiều tiến trình trên HST5 lúc khoảng 14:34. Lỗi đã sửa, đã báo S0.
