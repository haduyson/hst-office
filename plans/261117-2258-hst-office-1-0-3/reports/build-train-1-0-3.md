# Build train 1.0.3 – báo cáo hạ tầng build (18/11/2026)

## Kết quả
- Train đã trỏ sang 1.0.3 qua `config.json` (`integration_branch=feat/lo-26.8.3.1`, `train_prefix=train/1.0.3-`).
  Bản sao lưu: `/data/hst-build-queue/config.json.bak-20261118-before-train-103`. Lịch sử 1.0.2 (`trains/001..049.json`) vẫn đọc được.
- Train chỉ báo "passed" khi mọi build **và** mọi test của job Linux đạt; quy lỗi theo test có kiểm chứng trên nền.
- Job test trùng commit được gộp (hợp danh sách test). Đã gộp 3 job `commit@8db343ae` sc thành `q261118-215809-9318` (34 test).
- Sửa gấp (S0 yêu cầu): job `--modules` không còn rơi vào slot chưa có build đầy đủ (VM103 slot 4).
- Dispatcher triển khai bằng `build-infra-deploy.sh` (KillMode=process, job đang chạy ở vm103/Windows không bị ảnh hưởng). Bản đang chạy: `infra-b9a6bca7cb0a`.

## Giả định 1.0.2 tìm thấy
- `integration_branch` mặc định `rc/1.0.2-batch5`, `train_prefix` mặc định `train/1.0.2-` (đã là cấu hình, chỉ đổi config).
- Số train đếm chung mọi prefix và tệp `trains/NNN.json` → prefix mới sẽ thành `train/1.0.3-050`. Đã sửa: đếm theo prefix, tệp `trains/<tên>.json`.
- Union series/vi-overrides: không phụ thuộc phiên bản, giữ nguyên (đã kiểm trên nhánh thật).
- Chuỗi phiên bản: lấy từ `VERSION` của ref được build, hàng đợi không giả định gì. Từ nền@30a991b600 `VERSION` đã là 1.0.3 (chủ nhánh nền).
- Retention coi build của chính `integration_branch` là "đã merge" và xoá sau 12 h: đã sửa.
- `integrator_refs` = `rc/1.0.2-batch*`, `rc/1.0.3-*` (S0 duyệt; sao lưu `config.json.bak-20261119-before-integrator-103`).

## Commit (nhánh `feat/build-infra-parallel`, đã push, không force)
- `9030fcd1` feat(build-queue): test runs of one queued commit share one build
- `74bd44d4` feat(build-queue): trains pass only on green tests and are named per release
- `8c00bf8a` fix(build-queue): --modules jobs only go to slots that hold a complete build
- `b9a6bca7` fix(build-queue): a passed train note counts only the tests that passed
- `3fc9db11` test(build-queue): cặp đỏ/xanh cùng test, SHA chung tiền tố không bao giờ bị gộp (đã thử đột biến)
- `2d69971c` feat(build-queue): test hỏng chạy lại 1 lần trên commit train (song song với lượt trên nền); đạt lần hai
  → `flaky_tests`, không quy lỗi/bisect. `9257a845`: tài liệu. `5fe45f1b`: `train status`/`train wait` in dòng
  `FLAKY … each one is a defect to fix` (không bao giờ đạt lặng lẽ).
- `d66d6450` fix(build-queue): build hỏng giữ dòng lỗi compiler/linker (kèm ngữ cảnh) trước đuôi log; `wait`/`status`
  hiện khối này (trước đây chỉ `tail -60`, toàn warning — ca q261119-003609-1547).
- `c73b96af` fix(build-queue): job Linux của train đóng gói sau khi chạy test.
- `adc9dbca` feat(build-queue): `submit`/`train add` lint patch mới/đổi (header a/ b/, đường dẫn -p1 trong module);
  0 báo nhầm trên 442 patch, chặn 9cb43166. File lạc của 9cb43166 đã tự bị dọn ở mọi slot (kiểm read-only).
- `f74bde6d` feat(build-queue): `submit --test T --test-name N --gdb` (backtrace TestTdf150606 → gallery HST, đã gửi
  chủ nền; sửa ở 6b9ff70d). **Lưu ý:** `/data/hst-upstream/libreoffice-26.8.3.1` KHÔNG pristine (có code HST). Đang chạy bản `f74bde6d`.
- Tài liệu: `docs/BUILD_MATRIX.md` (Build train, `--test`; `train status 7` = số theo prefix hiện tại). Ghi chú agent: `/data/hst-agents/build-train-103.md`.

## Train kiểm tra gì
- Job Linux: build → `train_tests` (sw_core_layout, sw_ooxmlexport, sc_ucalc_formula, sc_cond_format, sd_import_tests,
  starmath_qa_cppunit) + test thành viên khai báo (`train add --test`) → đóng gói. gla11y chạy trong `make` (FATAL làm build hỏng).
- Test hỏng → chạy đúng các target đó trên commit nền (1 job, dùng chung). Hỏng cả trên nền: ghi `base_test_failures`, không quy lỗi.
- Quy lỗi: patch → compile/gla11y → `test` (dòng `<tệp>:<dòng>:Assertion` trong tệp nhánh đụng; bỏ SAL_WARN) → single → bisect (nửa bisect chạy cùng bộ test). Build xác nhận chạy lại test hỏng.

## Test đã chạy
- `tests/unit` (queue, train, slots): 153 test đạt (trước thay đổi: 100). Mới: `test_build_train_test_set.py` (7),
  `test_build_queue_test_merge.py` (6), thêm vào `test_build_train.py`, `test_build_queue_rules.py`, `test_build_slots.py`,
  `test_build_queue_remote.py`, `test_build_queue.py`.

## Dry-run
- Fixture qua CLI thật (`build-queue.py`, origin tạm): `train add` 2 nhánh → `dispatch --once` → push `train/1.0.3-001`
  (cạnh `train/1.0.2-049` cũ), series `hst-base, hst-docx, hst-sheets`, vi-overrides giữ dòng nhánh sau; job Linux
  package+7 test, job Windows package, priority 70; 1 test hỏng → job nền → hỏng cả trên nền → train `passed`,
  `train wait` thoát 0 kèm đầu ra.
- Dữ liệu thật, không push, không build: merge `perf/large-docx-1.0.3` + `feat/sheets-1.0.3` lên `8db343ae` sạch
  (`b843b75a`), series union đủ (không thiếu/thừa patch), 1 dòng vi-override bị thay theo luật. `fix/core-bugs-1.0.3`
  bị hoãn sang train sau vì cùng đụng `sw/Library_sw.mk` với large-docx.
- Train thật (S0 chọn, chạy thử tích hợp): `train/1.0.3-001` = nền@73111731a3 + large-docx@3abcfad263 + sheets@939f126a15,
  đã push `09406beb63`. Kết quả: build Linux + 6/6 test đạt, MSI Windows đạt, flaky: không, base fail: không.
  **Không đầy đủ:** job Linux không ra .deb (local-build.sh bỏ đóng gói khi có `--test`) → sửa `c73b96af`
  (`--package`; job đóng gói không có gói không bao giờ "đạt", không được dedupe). Chạy lại: `train/1.0.3-002`
  (nền@30a991b600, push `9f36d6d2cc`): **đạt trọn vẹn** trong 67 phút: build + 6/6 test + .deb/.rpm/AppImage 1.0.3
  (`q261119-014056-1075`), MSI 1.0.3 (`-f8b7`); flaky/base fail/quy lỗi: không; `train wait` thoát 0 cho cả hai nhánh.

## Sửa gấp slot 4 (VM103)
- Nguyên nhân: `free-slot` chỉ xét rảnh/bộ nhớ, không xét slot có `instdir/program/soffice`; slot 4 chưa từng build đầy đủ.
- Sửa: `free-slot --complete` cho job `--modules`; build đầy đủ ưu tiên slot chưa đầy đủ (gieo slot); job `--modules`
  không chặn hàng Linux; lỗi "no complete build" (Linux và Windows) được xếp lại không tính lượt (tối đa 5).
- Trạng thái slot: VM103 chỉ slot 4 thiếu; Windows hst3/hst4/hst5 (cả D:\hst-build-s2) đủ; hst1 không kết nối được (scp 255).
- Đã xếp lại tay `q261118-215523-a67e` (đỏ, bf56d8f3) và `-49eb` (xanh, 4c6102f5); 49eb sau đó bị core-bugs huỷ
  (đã có job xanh gộp `-0eeb`). Job gộp vào a67e là `-ba23` (cùng SHA đầy đủ bf56d8f3), không phải 49eb (tin nhắn trước ghi nhầm). Kiểm chứng thật: `-5ad1` (bắt đầu
  ở slot 4 lúc 23:26 bởi bản cũ) được tự xếp lại 23:38 không tính lượt; slot 4 nhận build đầy đủ `q261118-220712-a002` để gieo slot.

## Rủi ro còn mở
- Windows không chạy CppunitTest: phần Windows chỉ xác nhận build/MSI.
- Test chập chờn: đã có 1 lần chạy lại; test chập chờn cả hai lần vẫn có thể gây bisect sai.
- Job test train làm build Linux dài thêm khoảng 25–30 phút; job nền chiếm thêm 1 slot khi có test hỏng.
- Gộp job test: `wait` báo cả test người khác; chọn slot Windows chưa xét build đầy đủ (chỉ xếp lại).
- HST5 D: từ 17,4 lên 26,4 GiB trống: S0 duyệt xoá 10 thư mục 1.0.2 cũ trong D:\hst-test (8,79 GiB; kiểm >24 h,
  không tiến trình, đổi tên trước khi xoá). Retention không còn gì để thu; dự phòng: bỏ slot D:\hst-build-s2 (~41 GiB).

## Câu hỏi: không còn.
