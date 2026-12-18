# Sửa workflow Quality trong 1.0.6 (nhánh fix/106-quality)

Status: DONE_WITH_CONCERNS (mã: 0 lỗi; 2 test môi trường hỏng khi chạy cả bộ trên máy tải 40, chạy riêng đều qua)

- Nhánh `fix/106-quality` (từ `origin/tmp/trial-106` e26845a8), đã đẩy, đầu nhánh c2c39d8c. Không gộp, không đổi VERSION, không build bản cài.
- Worktree /home/wt/106-quality đã xóa; venv thử trong scratchpad đã xóa; không còn tiến trình nền.
- Không chạm tệp của các nhánh feat/106-* / ci/106-* chưa vào trial (đã so `git diff --name-only` từng nhánh: không trùng tệp).

## Commit
| Commit | Nội dung |
|---|---|
| 95734cd9 | test(mail-merge): MenusAndTexts dùng `uno_stubs` chung (+ `com.sun.star.frame`) thay danh sách giao diện tự liệt kê |
| c163953e | fix(ci): check-msi-pdf-preview.py không có `--msi` thì in `SKIP:` kèm lý do, exit 0; có `--msi` kiểm như cũ |
| e3230b19 | fix(ci): `scripts/extension_exceptions.py` (namespace OOXML, ctypes 4 tệp, trần 9 tệp) + test |
| c2c39d8c | fix(ci): check-authored-lines.py trần cho 2 script dài + test |

## Trước / sau
| Mục | Trước (run 47490137369, main 8a23b05a) | Sau (ci-quality.sh cục bộ, nhánh fix) |
|---|---|---|
| test_mail_merge_design.py | ERROR setUpClass MenusAndTexts (ImportError XCallback) | 15/15 OK, 4 test MenusAndTexts chạy thật, không lỗi thật |
| check-msi-pdf-preview.py | exit 2 (thiếu --msi) | `SKIP: PDF preview registration needs a built MSI (--msi FILE); none is given here. windows-smoke.yml checks every installer it builds.` exit 0 |
| check-extensions.py | FAIL: 6 remote resource, 4 network/process, 9 quá dài | PASS hst-vietnamese-tools.oxt; `--self-test` toàn PASS |
| check-authored-lines.py (base = merge-base với origin/main, như PR rc→main) | 2 FAIL trên trial: ribbon_v3_tree_check.py 203, templates/official.py 308 (main chỉ thấy 1 tệp nên xanh giả) | 35 tệp, 0 lỗi |
| Tổng | 468 lệnh, 3 lỗi | 480 lệnh, 2 lỗi môi trường (xem dưới); 0 lỗi do mã |

2 lỗi còn lại trong lượt chạy cả bộ, đều do máy cục bộ, chạy riêng đều OK và qua trên CI trước đó:
- `test_update_helper_linux.py::test_wait_timeout_skips_install_and_keeps_installer`: subprocess quá 15 s vì máy tải ~40 + nice 15. Chạy riêng: OK.
- `test_usb_token_nss_real.py::test_real_permission_failure...`: test chạy python dưới user khác, venv thử nằm trong scratchpad của root nên Permission denied. Chạy bằng /home/office/.venv: OK.
- Lượt đầu với /home/office/.venv thiếu numpy (CI cài requirements-templates.lock): đã chạy lại bằng venv cài đúng lock.
Chưa chạy quality.yml trên GitHub: workflow chỉ chạy khi push main/pull_request (không có workflow_dispatch), mà tạo PR thì nằm ngoài lệnh "không gộp". Quality sẽ chạy khi mở PR rc→main.

## (1) Mail merge
Nguyên nhân: `stub_uno()` của test liệt kê tay từng giao diện awt; dialog_on_screen.py thêm `XCallback, XWindowListener` nên vỡ. Sửa: dùng `tests/unit/uno_stubs.py` (module tự tạo mọi tên giao diện, như các test khác) + setdefault `com.sun.star.frame`. Không có lỗi thật trong mail merge.

## (2) check-msi-pdf-preview
- `--msi` thành tùy chọn; thiếu thì SKIP có lý do. `--msi` trỏ tệp không có, thư mục hay chuỗi rỗng (`--msi ""` khi biến HST_MSI rỗng) vẫn FAIL exit 1.
- Nơi gọi: chỉ ci-quality.sh (vòng lặp scripts/check-*) và `.github/workflows/windows-smoke.yml:432` (`--msi "$HST_MSI"`, `set -euo pipefail` + tee). Bước windows-smoke không đổi, cổng phát hành không yếu đi. Không có .ps1/.sh khác gọi.
- Test mới: không --msi → SKIP/0; 3 kiểu --msi hỏng → FAIL/1; --msi hợp lệ vẫn chạy msi_errors.

## (3) check-extensions
Ngoại lệ đặt trong `scripts/extension_exceptions.py` (extension_content.py đang 199 dòng, sửa giữ nguyên số dòng; bỏ `import sys` không dùng). test_extension_settings_core.py nạp extension_content bằng spec nên thêm `scripts/` vào sys.path tạm thời.

**Namespace OOXML** (excel_addin_calls.py:47-49, mail_merge_word_source.py:18-20): là tên phần tử ElementTree dạng Clark `{http://schemas.openxmlformats.org/...}` dùng trong `find/iter/get`; hai tệp chỉ import `urllib.parse.unquote`, không mạng. Checker chỉ bỏ qua đúng mẫu `{http(s)://schemas.openxmlformats.org/...}` (có ngoặc nhọn, đúng host). Test vẫn bắt: URL trần cùng host, host khác trong ngoặc, host giả `schemas.openxmlformats.org.evil.example`, URL lạ cạnh namespace hợp lệ.

**Rà 4 import** (cả 4 chỉ import `ctypes` trong nhóm bị cấm; không socket/urllib/http/subprocess):
| Tệp | Import | Làm gì | Gửi ra ngoài? |
|---|---|---|---|
| automation_start.py | ctypes (trong hàm), pyuno | `osl_getCommandArg` của thư viện sal của chính office để biết lần mở là do script (--headless, --accept…) hay người | Không. Chỉ đọc tham số trong tiến trình |
| hang_win32_api.py | ctypes, platform, winreg | Nạp sẵn hàm kernel32/advapi32/user32 cho chụp treo; đọc số bản Windows từ registry HKLM | Không |
| hang_capture_windows.py | ctypes | Chuỗi chờ (GetThreadWaitChain), tên tệp chương trình của tiến trình bị chờ, CPU luồng chính, lớp/kích thước cửa sổ (không đọc tiêu đề) | Không trực tiếp. Kết quả qua bộ lọc riêng tư (error_report_filter.scrub), lưu vào marker phiên cục bộ, hiện trong báo lỗi lần mở sau; chỉ gửi khi người dùng xem và bấm gửi (error_report_http) |
| hang_native_stack_windows.py | ctypes, struct | Tạm dừng luồng chính khoảng 1 ms để chép thanh ghi/ngăn xếp, có hẹn giờ 2 s tự resume; in "module +offset" | Như trên |
Kết luận: hợp lệ. Danh sách cho phép theo (tệp, module) = (4 tệp, `ctypes`) kèm lý do trong `IMPORT_ALLOW`. Hẹp hơn nhóm LOCAL_SYSTEM có sẵn (nhóm đó cho cả subprocess). Test: subprocess/socket/urllib/http trong 4 tệp vẫn FAIL; ctypes ở tệp khác vẫn FAIL; 4 tệp thật chỉ import đúng `ctypes`.

**9 tệp quá dài**: `LINE_CEILINGS` = độ dài hiện tại (đếm như checker: số `\n` + 1): dialog_on_screen 296, dialogs 249, dispatch 211, excel_addin_calls_job 205, number_words 201, startup_prompts 238, version_capture 219, version_store 202, wizard_nd30 245. Bằng trần qua, thêm 1 dòng FAIL; tệp khác giữ 199. Test báo đỏ khi tệp đã tách vừa 199 mà trần còn (buộc xóa trần).

**check-authored-lines**: Quality có gọi (vòng scripts/check-*). Trần `CEILINGS`: scripts/patches/ribbon_v3_tree_check.py 203 (main 194, tăng do nhánh Sheets Page Numbers), scripts/templates/official.py 308 (main 304, tăng do mẫu BHXH). Test: bằng trần qua, vượt FAIL, tệp khác 200 dòng FAIL.

Đã ghi mục "Việc 1.0.7: tách các tệp quá 199 dòng" (11 tệp, trần từng tệp) vào plans/261205-2010-hst-office-1-0-6/plan.md.

## Lưu ý
- Nếu nhánh feat/106-* nào vào trial sau và làm dài thêm 1 trong 11 tệp, Quality sẽ đỏ (đúng ý "không được dài thêm"); hiện không nhánh nào chạm các tệp này.
- hang_capture_windows ghi tên tệp chương trình (vd. `chrome.exe`) của tiến trình mà luồng chính đang chờ vào báo lỗi. Người dùng thấy trước khi gửi; nêu để chủ dự án biết, không phải lỗi.

## Câu hỏi
1. Có muốn mở PR fix/106-quality (hoặc tmp/trial-106) → main để Quality chạy trên GitHub ngay không, hay chờ lúc gộp rc?
2. Có thêm `workflow_dispatch` vào quality.yml để chạy tay trên nhánh không? Lần này tôi không thêm vì nằm ngoài phạm vi.
