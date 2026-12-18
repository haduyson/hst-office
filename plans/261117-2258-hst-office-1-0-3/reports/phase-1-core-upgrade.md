# Nâng lõi HST Office 1.0.3 lên LibreOffice 26.8.3.1

Cập nhật: 18/11/2026 tối, Asia/Saigon. Worktree `/home/wt-103-core`, nhánh `feat/lo-26.8.3.1`, gốc `288b581b`, head `23a61a6b` (đã push, không merge main).
Bản đầy đủ trước khi rút gọn (phase 1a–1c): `/data/hst-agents/core-upgrade-103/evidence/phase-1-core-upgrade.before-1d.md`.

## Tóm tắt phase 1a–1c (đã rút gọn)
- Nguồn: 4 tarball 26.8.3.1 khớp SHA-256 và chữ ký GPG (khóa `C2839ECA…AFEEAEA3`); tag `80b13170…`, commit `861effc5…`; ghi trong `upstream/libreoffice-lock.json` kèm validator. Pin 26.8.3.1 cho Linux (VM103), Windows (HST4/HST5), macOS.
- Bản đồ xung đột: 66 tệp giao giữa thay đổi upstream và 440 patch HST. 22 patch được tái tạo ngữ cảnh (giữ ý định, tên và vị trí); 3 patch VBA/lambda được chỉnh theo API mới của upstream; bỏ `hst-vba-ide-error-crash.patch` và `hst-sw-findall-no-match-crash.patch`, vì upstream đã sửa cùng lỗi.
- Còn 438 patch, áp từ pristine với `--fuzz=0`. 8 bước overlay đạt; gla11y đạt 8 module (0 fatal); 4 tệp `notebookbar.ui` giống từng byte với 1.0.2.
- Sửa thêm: `a0d06ba5` tái tạo patch xmlsec của tarball ngoài (upstream đổi `return(-1)` thành `return(0)`); `b2dafdb6` thêm include `XVBACompatibility` trong `hst-vba-ods-project-name.patch`.
- macOS full **SUCCESS** cả arm64 và x86_64 trên `b2dafdb6`: https://github.com/haduyson/hst-office/actions/runs/44167409286 . Các commit sau đó chỉ đổi script build Linux/Windows và test, nên không chạy lại macOS.
- `ci-quality.sh`: 2.548 unit/brand test. Các lỗi của lượt đầu đã sửa; giới hạn idempotent của overrides PO là lỗi có từ 1.0.2.

## Phase 1d (18/11): build, đối chiếu test và smoke trên máy thật

### Build
| Nền tảng | Job | SHA | Kết quả |
|---|---|---|---|
| Linux (VM103) | `q261118-080145-4b77` | `0d192ed4` | done; .deb/.rpm/AppImage |
| Windows (HST5) | `q261118-031624-91c4` | `b2dafdb6` | done, nhưng MSI hỏng `ctypes` (xem dưới) |
| Windows (HST5) | `q261118-101303-99cf` | `bddb4a2b` | done; MSI SHA-256 `87f02090…9611` |
| macOS arm64/x86_64 | run 44167409286 | `b2dafdb6` | SUCCESS |
- Job test nhánh `q261118-075047-7a1d` thất bại do lỗi infra: script cũ báo `local-build.sh` dòng 415, vì job bắt đầu 07:57, trước khi `infra-89f932e5` được triển khai lúc 08:01. Đã gửi lại một lần: `q261118-081221-b861`.

### Lỗi nâng lõi tìm thấy và đã sửa: MSI thiếu libffi cạnh Python mới
- Triệu chứng: trên HST5, python.exe của MSI `b2dafdb6` báo `ImportError: DLL load failed while importing _ctypes`. Office mới không mở được UNO socket trong 180 s; các module extension dùng `ctypes` (updater nâng quyền, USB token worker, default apps, system_boot) đều bị ảnh hưởng. MSI 1.0.2 không bị.
- Nguyên nhân (đã chứng minh trên `D:\hst-build\lo` của HST5): 26.8.3.1 nâng Python đi kèm từ 3.13.15 lên 3.13.18. `workdir\Package\libffi.filelist` (ngày 13/11) vẫn ghi `python-core-3.13.15/lib/libffi-8.dll`, vì makefile và tarball libffi không đổi nên gbuild không dựng lại gói. MSI do đó chứa `libffi-8.dll` trong thư mục 3.13.15, không nằm cạnh `python-core-3.13.18\lib\_ctypes.pyd`. Quy tắc upstream `$(PYTHON_VERSION)` vẫn đúng; lỗi chỉ xảy ra ở build tăng dần.
- Sửa: commit `bddb4a2b` thêm `invalidate_stale_python_packages()` vào `scripts/windows/hst4-tree.sh`. Hàm này bỏ mọi `workdir/Package/*.filelist` (kèm stamp `prepared` và `ExternalPackage`) ghi một `python-core-*` khác với `PYTHON_TARBALL` của `download.lst`. Coordinator đã mirror sang infra (`d043add2`, `infra-current` = `infra-d043add26119`).
- Test: `tests/unit/test_stale_python_packages.py`, 3 test đạt và thất bại khi không có bản sửa; `test_check_mo_fresh` 5/5 đạt.
- Xác minh: MSI `q261118-101303-99cf` có `libffi-8.dll` cạnh `_ctypes.pyd`, không còn thư mục 3.13.15; trên HST5 `import ctypes` đạt (3.13.18).

### Đối chiếu 64 CppunitTest (Linux)
- Baseline `25a1c42b` `q261117-234320-8db0`: 60 đạt, 4 lỗi có sẵn (`i18npool_test_breakiterator`, `sfx2_misc`, `sw_ooxmlexport10`, `sw_ooxmlexport14`).
- Nhánh `q261118-081221-b861`: 59 đạt, 5 lỗi. 4 lỗi trùng baseline (có sẵn). 1 regression: `xmlsecurity_pdfsigning` (`testSignatureProblems`, X509Datas rỗng). Log: `evidence/compare-phase1d.log`.
- Nguyên nhân regression: 26.8.3 thêm kiểm tra /ByteRange trong `svl::crypto::Signing::Verify(SvStream&)` và trả về ngay khi range vượt cuối tệp, trước khi đọc CMS. HST báo tệp như vậy là bản sao không đầy đủ (`PDFSignatureProblem::Incomplete`, `hst-pdf-signature-reason.patch`) và vẫn hiện người ký, nên mất chứng thư người ký.
- Sửa: commit `29c8355e`, patch mới `hst-pdf-signature-incomplete-signer.patch` (sau `hst-pdf-signature-reason.patch`). Giữ kiểm tra range, chỉ đọc phần byte tệp có, vẫn parse chữ ký để biết người ký, kết quả luôn "không xác minh" (`SecurityOperationStatus_UNKNOWN`). Xác minh `q261118-200354-5585`: `xmlsecurity_pdfsigning`, `xmlsecurity_signing`, `xmlsecurity_signing2` đều đạt.
- Review bảo mật độc lập (`plans/reports/code-reviewer-261118-2055-pdf-signature-incomplete.md`): an toàn để phát hành. Đã xử lý M1/T2/L3/L4 trong `23a61a6b`:
  - Test mới `testVerifyRangePastEndNeverVerifies` gọi thẳng `Signing::Verify` trên `good-pades.pdf`. Range cuối dài hơn tệp 1 byte (các byte đọc được vẫn khớp CMS) phải cho kết quả false + UNKNOWN và vẫn có người ký. Range bắt đầu sau EOF (`size+1`, `SIZE_MAX-5`) phải cho false + UNKNOWN, không crash.
  - Sửa comment upstream mâu thuẫn; tạo lại hunk đúng vị trí trong series (offset 0, fuzz 0; cả 77 patch chạm svl/xmlsecurity/include áp sạch).
  - Xác minh `q261118-205709-72da` (3 target xmlsecurity): 3/3 đạt. Mutation (bỏ hai dòng ép UNKNOWN, nhánh tạm `debug/pdf-verify-mutation`, đã xóa sau khi chạy) `q261118-205722-88e4`: chỉ test mới thất bại, đúng ở assertion T1, nên test bắt được việc gỡ bảo đảm.
  - L1 (hộp thoại chữ ký LO và CertificateViewer có thể báo chứng thư hợp lệ cho chữ ký không hợp lệ) có sẵn từ trước, chuyển chủ sở hữu.

### Smoke Linux (.deb `q261118-080145-4b77`, container ubuntu:24.04, user không đặc quyền, Xvfb riêng)
- Probe smoke (`smoke_core.py`, dùng `hst_gui`, `check-office-roundtrip` và `pdf_viewer_uno`): 11/11 đạt. Writer/Sheets/Slides/Draw khởi động; docx/xlsx/pptx tạo → lưu → mở lại → lưu lần hai → mở lại, giữ chữ Việt và công thức Sheets; Draw xuất PDF; PDF mở trong HST PDF; khung ký PDF mở rồi đóng mà không ký, không dùng chứng thư hay token.
- `check-office-roundtrip.py`: 9/9 đạt. `check-hst-version-everywhere.py --release 1.0.2`: 42/0, About ghi `1.0.2 (X86_64)`, không có phiên bản engine.
- Ribbon: `ribbon_scorecard` Writer/Sheets/Slides/Draw, observation giống hệt 1.0.2 (71,1 %, D1–D6 trùng).
- `check-branding.py --release 1.0.2`: version fields đạt; quét tên ra 2.319 hit, giống hệt từng dòng với gói 1.0.2. Phần quét tên vốn không đạt từ 1.0.2 và không nằm trong pipeline.
- Python đi kèm của gói Linux: 3.13.18, `import ctypes` đạt.

### Smoke Windows (HST5, giữ console-lock, giải nén MSI quản trị vào `C:\hst-test\core-upgrade-103`, không cài)
- MSI `bddb4a2b`: smoke 11/11 đạt (cùng các mục như Linux). About ghi `1.0.2 (X86_64)` và "Copy version info" không có dòng engine.
- Công cụ `check-hst-version-everywhere` chưa hỗ trợ Windows. Tôi dùng shim trong scratch để bỏ bước `soffice --version`; nhóm documents vẫn dừng ở URL `file://C:\…` kiểu Linux, và 1.0.2 cũng dừng y như vậy.
- Ribbon Writer/Sheets (MSAA, 7 độ rộng × 2 tab): cấu trúc nút, nhãn và kích thước trùng 1.0.2, trừ ba điểm. Trạng thái nút Dán phụ thuộc clipboard; chữ banner luân phiên; và các ô thư viện kiểu dáng Writer cao 68 px thay vì 74 px (khác biệt thật nhỏ, chuyển cho ribbon worker).
- `check-branding.py` trên MSI giải nén bằng `msiextract`: version fields đạt; hit tên giống hệt 1.0.2. Khác biệt duy nhất về tệp so với 1.0.2 là Python 3.13.15 → 3.13.18.
- Lock HST5 được giữ ngắn và xóa ngay sau mỗi lượt; đã chờ khi updater-103, ribbon-103, misc-103 hoặc pdfpreview-103 đang giữ. Không chạm USB token.

### Hai test bị sandbox chặn
- Chạy lại tại chỗ, nay đạt cả hai: `test_usb_token_nss_real` 7/7 (gồm `test_real_permission_failure…`, vì UID map đã đầy đủ) và `test_linux_signing_release_gate` 8/8. Log: `sandbox-tests-phase1d.log`.
- Hàng đợi chỉ nhận target gbuild (`CppunitTest_*`/`PythonTest_*`/`module.check`), nên không cần và cũng không thể chạy hai test này qua queue.

### Draw không có ribbon (backlog dòng 20): có sẵn từ 1.0.2, đã sửa
- Tái hiện bằng profile mới: Draw không có tab ribbon, notebookbar hay menubar ở cả 1.0.2 (`q261116-120637-0700`, MSI `q261116-120638-2af3`) lẫn bản mới, trên Linux gtk3 và Windows. Slides/Writer/Sheets bình thường. Không phải do môi trường test: thay `sdraw/ui/notebookbar.ui` bằng tệp của Slides thì Draw hiện ribbon.
- Nguyên nhân gốc (build đo đạc trên nhánh `debug/draw-ribbon-init`, không merge, job `q261118-160623-f46d`): `hst-ribbon-mockup-draw.patch` để lại một `GtkImage` cấp cao `imgHstArrangeTransform` không ai tham chiếu. VclBuilder dựng ảnh mồ côi này thành cửa sổ con thứ hai của NotebookBar, nên `isLayoutEnabled()` trả false, NotebookBar không được layout (tab control chỉ 6×3 px) và nhánh khởi tạo một lần trong `NotebookbarTabControl::StateChanged` không chạy.
- Sửa: commit `a5f0111b`, patch mới `hst-ribbon-draw-unused-image.patch` (sau `hst-ribbon-large-icons-24.patch`) bỏ 5 dòng của ảnh mồ côi. Test `tests/unit/test_ribbon_unused_images.py` quét cả series cho 4 tệp `notebookbar.ui`; trước bản sửa thì test bắt được ảnh. gla11y 0 fatal (`evidence/gla11y-draw-fix.log`).
- Xác minh: gói Linux `q261118-173127-b061`, Draw hiện ribbon, smoke 11/11. Windows: build `q261118-174424-cb47` của ribbon-103 chứa `a5f0111b`, nên không build riêng.

### Phân loại lỗi Sheets/Writer coordinator giao
Baseline 1.0.2 `25a1c42b` (`q261118-172823-9fee`) lỗi y hệt nhánh ở cả 5 target, nên tất cả thuộc loại (a): có sẵn, không do 26.8.3.1.
| Target / test | Nguyên nhân | Xử lý |
|---|---|---|
| `sw_core_text` testContentControlPDFComments | `hst-msoffice-defaults.patch` đổi lề mặc định 2 cm → 2,54 cm, control lệch 11,5 pt | Cập nhật kỳ vọng (53.249, 627.901, đo từ PDF xuất thật) trong patch đó: `88494488`. Xác minh `q261118-204034-61bd`: đạt (1/1) |
| `sc_subsequent_filters_test2` (3 lỗi: testTdf131536, testTdf160371, testErrorOnExternalReferences) | Cú pháp Excel A1 trên UI | Cập nhật chuỗi testTdf131536/160371 trong `hst-sc-qa-excel-formula-syntax.patch`: `6a663648`. testErrorOnExternalReferences: xem dưới |
| `sc_subsequent_filters_test` testNonAsciiWithDotXLSX, testTdf143809 | Cú pháp Excel A1 (`'Новый.лист'!A1`, `CEILING.ODF`) | Cập nhật kỳ vọng: `6a663648` |
| `sc_subsequent_export_test2` testTdf118990 | Cú pháp tham chiếu ngoài Excel `['file://…']Sheet1!A1:B5` | Cập nhật kỳ vọng: `6a663648` |
| Xác minh sc `q261118-203703-0b36` | | `export_test2`, `cond_format` đạt; testTdf131536/160371, testNonAsciiWithDotXLSX, testTdf143809, testTdf118990 nay đạt. Chỉ còn 4 sai lệch ghi dưới (3 CSV mã lỗi + testErrorOnExternalReferences) |

### Phase 1e (18/11 tối): sửa nốt mọi lỗi có sẵn (chủ sản phẩm: không hoãn)
Commit: `c4817a15` (2 patch mã); `8db343ae`, `66314086`, `b55a0127`, `d5b15915` (kỳ vọng test); `73111731` (repo unit test); `30a991b6` (VERSION 1.0.3). Không động tới Writer close crash (#22, core-bugs).
- **`sc_uicalc2` testTdf124818 crash = lỗi thật, người dùng gặp được, có từ 1.0.2.**
  - Trong workbook mới, Ctrl+C hoặc Ctrl+X trên vùng ô có biểu đồ làm HST Sheets chết: SIGSEGV ở `ScDocument::SetOptimalHeight`, sau đó abort. Tái hiện trên .deb 1.0.2 `q261116-120637-0700` và trên bản mới (`smoke/probes`, `chartcopy.py`).
  - Backtrace từ build đo đạc `q261118-213018-8d2d`: `CutToClip` → `CopyToClip` → `ScTransferObj::SetDrawClipDoc` (biểu đồ là OLE) → `ScDocShell::InitNew` → `AdjustRowHeight`.
  - Nguyên nhân: `hst-sheets-default-font-size.patch` coi mọi shell có medium không tên là workbook mới, nên chỉnh chiều cao dòng của sheet 0. Shell bọc tài liệu clipboard lại chưa có sheet nào.
  - Sửa: patch mới `hst-sheets-clipboard-shell-no-row-heights.patch` bỏ qua tài liệu clipboard và chỉ chỉnh khi có sheet 0. Không đổi kỳ vọng test.
- **testAutoSum: kỳ vọng xung đột với hành vi HST có chủ đích.** Bộ ghi Excel A1 của chính upstream (`compiler.cxx` ConventionXL_A1::makeRefStr, giống tarball gốc) in range một ô thành ô, như Excel; giá trị 4 không đổi. Kỳ vọng `=SUM(B13,B10)` kèm comment nêu `hst-sheets-excel-formula-conventions.patch`.
- **testTdf107994: không phải lỗi sản phẩm; test phụ thuộc thời điểm layout.**
  - Trong office thật, cả GUI lẫn svp headless: cố định ngăn tại C3 rồi GoToStart thì về C3, đúng.
  - Probe `q261119-075429-da4a`: khung 800×600 của tài liệu mới có lúc chưa được layout. Khi đó vùng tài liệu và lưới đều 0×0, C3 bị cuộn lên góc trái và không cố định được gì. Sau `XLayoutManager::doLayout()` thì vùng tài liệu 800×429, lưới 698×343, test đạt.
  - Probe `q261119-134215-3a37` đo 5 tài liệu mới cho mỗi giao diện:
    - giao diện Tabbed (mặc định của HST, `hst-defaults`): 3/5 tài liệu vẫn 0×0 sau ProcessEventsToIdle, nhưng cả 5 có kích thước 400 ms sau đó. Layout đầu chạy bằng timer, không bị mất;
    - thanh công cụ cổ điển: 5/5 có kích thước ngay.
  - Sửa: test gọi `doLayout()` trước khi cố định ngăn; comment nêu số đo và `hst-defaults`. uicalc testMouseMergeRef cũng chập chờn vì cùng nguyên nhân, được sửa cùng cách.
  - **Phía người dùng đã đo và đóng mục này.** Đo trên .deb 009 (gtk3, Xvfb 1920×1080, profile mới, 5 lượt mỗi trường hợp; script `smoke/probes/firstlayout.py`), tính thời gian từ lúc khung hiện ra đến lúc vùng tài liệu có kích thước thật (trung vị):

    | Tài liệu | Giao diện Tabbed | Thanh công cụ cổ điển |
    |---|---|---|
    | Calc | 49 ms | 505 ms |
    | Writer | 79 ms | 529 ms |

    Tabbed không làm chậm gì người dùng thấy được, còn nhanh hơn cổ điển. Hiện tượng 0×0 chỉ do ProcessEventsToIdle của CppunitTest trả về trước khi timer layout chạy. Không cần gdb.
  - Test chạy lại: uicalc và uicalc2 đạt 2/2 ở `q261119-140504-3de0` (head `e35b1353`).
- **testErrorOnExternalReferences: sửa hành vi HST.** Tên hàm đã biết vốn in hoa (`=sum(1;2)` → `=SUM(1,2)`, đo trên bản mới). Lỗi thật nằm ở tên lạ: HST hạ chữ thường (`=Foo` → `=foo`, `=myName+1` → `=myname+1`, và tham chiếu ngoài kiểu Calc của test), còn Excel giữ nguyên như khi gõ. Patch mới `hst-sheets-unknown-name-spelling.patch` mở rộng quy tắc "giữ chính tả" vốn đã có cho .xlsx sang cú pháp Excel A1/R1C1; cú pháp Calc/ODF không đổi. Test upstream giữ nguyên kỳ vọng gốc; thêm `testHstUnknownNameKeepsSpelling`.
- **3 test CSV mã lỗi ODS: cập nhật kỳ vọng theo HST.** Dò toàn bộ CSV bằng UNO trên bản mới (cả giá trị cache lẫn tính lại), có 10 ô lệch:
  - `#NUM!` thay `Err:502` cho SQRT(-1), ACOSH(0), BITAND/BITOR/BITXOR số âm, và ERRORTYPE 503 thay 502 (`hst-sheets-num-errors.patch`);
  - `CELL("Address")` = `Logical!$A$1` (cú pháp Excel A1).
  Đã sửa 4 tệp CSV, chỉ test này dùng; comment nằm trong test. Tất cả ở `hst-sc-qa-excel-formula-syntax.patch`.
- Cả series áp ở fuzz 0 (165 patch chạm sc/formula/include/officecfg); hai patch mới áp ở offset 0.
- **Lỗi khác trên base (job 4552/fcad, coordinator giao thêm), đều là kỳ vọng xung đột với hành vi HST có chủ đích:**
  - testFunctionLists: thêm các hàm Excel gốc của HST (PERCENTOF, GROUPBY, PIVOTBY, TRIMRANGE, ARRAYTOTEXT, VALUETOTEXT, REGEX*, DBCS, PHONETIC); `B` đổi thành BINOM.DIST.RANGE. Danh sách lấy từ office thật, bỏ các hàm add-in Analysis.
  - Cú pháp Excel A1: testInvalidBareBiff5 (`=TRUE`), testTdf94627 (`Sheet1!$A$1`), testFormulaReferenceXLS (`Two!$A$2`), testFormulaRefSheetNameODS (công thức kiểu Calc không parse được dưới Excel A1, nên giá trị là 0).
  - Phông mặc định Calibri/Carlito (`hst-msoffice-defaults.patch`): testTdf152053 (1145, không phải 1162), testCommentSize (1260, không phải 1386).
  - Repo unit test `test_condformat_fill_cache_iterator` từng giữ patch qa chỉ một tệp; nay giữ đúng ranh giới thật: chỉ sửa `sc/qa/unit` (`73111731`).
- **VERSION 1.0.3 (`30a991b6`)**, giống commit bump 1.0.2: `VERSION`, `data/hst/release.json`, README.
  - Mọi tên gói/MSI, header phiên bản, About, Info.plist và tem extension (1.0.3, build 10000) đều suy ra từ hai tệp đó.
  - MSI giữ UpgradeCode cố định; ProductVersion 1.0.3.10000; dòng OLDPRODUCTS gỡ 1.0.2.10000 tại chỗ (`check-msi-upgrade.py` 0 lỗi). Seed GUID component không đổi; thư mục cài và profile theo `1.0`.
  - Không đổi manifest cập nhật đã phát hành (`website/.../latest*.json`).
  - `tests/unit` và `tests/brand`: 323 tệp, 2.557 test đều đạt. Preflight Windows/macOS/Linux, `check-workflows` và `check-doc-links` đạt.
- **7 lỗi large-file-103 báo trên base (export_test3/4/5).** Trước đó chưa có commit nào của tôi phủ các lỗi này; nay cả 7 đều đã sửa:
  - **testTdf131372 và testEmptyExternalDefinedNames: sửa thật** (`49333181`, `hst-sheets-xlsx-keep-error-value-formulas.patch`). Patch `hst-sheets-excel-formula-conventions` bỏ khỏi .xlsx mọi công thức có lỗi mã. Vì vậy `=#N/A` và tên ngoài chưa có giá trị (`[1]!HelloWorld`) bị mất khi lưu; Excel vẫn nhận các công thức này. Nay chỉ bỏ công thức không biên dịch được (lỗi cú pháp, như `=1+*2`).
  - **testTdf147088: sửa thật** (`32f00b5b`, `hst-sheets-xlsx-hst-generator-known.patch`). HST ghi generator là `HSTOffice/1.0.x`, nhưng phần nhập xlsx chỉ tin kết quả cache của tệp do "Microsoft" hoặc "LibreOffice" tạo. Hậu quả: tệp .xlsx do chính HST lưu bị tính lại mọi công thức chữ khi mở, và bị tính lại toàn bộ nếu mọi kết quả số bằng 0.
    - Probe chứng minh: sửa giá trị cache trong tệp xlsx do HST lưu → khi mở vẫn hiện kết quả tính lại, không giữ giá trị cache.
  - **testSupBookVirtualPathXLS và testTdf163554: chỉ sửa kỳ vọng**, theo cú pháp Excel A1 (`hst-sheets-excel-formula-conventions`): `['file:///…']Sheet1!A1` và `'First:Last'!B1`. Thứ tự sheet (bug gốc) vẫn được kiểm.
  - **testTdf121716: chỉ sửa kỳ vọng** (`hst-msoffice-defaults`). Header không có phông riêng nên lấy phông bảng tính mặc định tĩnh: Calibri ở HST, Liberation Sans ở upstream. Phông mặc định của tệp là Liberation Sans, nên xlsx ghi `&"Calibri"`. Upstream đạt chỉ vì hai phông này tình cờ trùng nhau.
  - **testTdf165733: chỉ sửa kỳ vọng** (`hst-sheets-default-font-size`). Các hàng trống của workbook mới cao theo cỡ 11 pt nên được ghi vào .ods (3 ô thay vì 1). XPath nay chỉ chọn ô có ngày; giá trị và round trip vẫn được kiểm.
  - Cả 4 thay đổi kỳ vọng nằm trong `81daa468`. Series áp dụng ở fuzz 0.
- **Phần làm thêm sau 9f7d (19/11 sáng).** 9f7d làm lộ thêm các lỗi trước đó chưa ai chạy trên base. Tất cả đã sửa:
  - **testEmptyExternalDefinedNames: sửa thật thêm một bước** (`2aae2abc`). Probe cho thấy Calc nhập `[1]!HelloWorld` và `TRIM([2]!…)` với lỗi mã 520/510, nên công thức vẫn bị bỏ. Nay công thức có tham chiếu ngoài, tên ngoài hoặc tên Calc không đọc được thì vẫn được ghi, vì Excel phân giải được; `=1+*2` vẫn bị bỏ.
  - **Chỉ sửa kỳ vọng, đều trong patch 414 kèm comment nêu patch HST sở hữu:**
    - testInvalidBareBiff5: `=FALSE`.
    - filters-test testTdf90299 và uicalc testPasteAsLink: cú pháp Excel.
    - uicalc2 testAutoSum: thêm hai chỗ ô đơn, `=SUM(F13,F10)` và `=SUM(E29,E25)`.
    - copypaste testTdf126421: `Sheet1!A1:AMJ2`.
  - **Test về cú pháp riêng của Calc** (testExternalReferences, testTdf103994, testTdf150219, testTdf153790, testTdf173608) chuyển tài liệu sang `GRAM_NATIVE` bằng helper `FormulaGrammarSwitch` có sẵn của upstream.
  - **testTdf56036 và testTdf119162** nay bấm Alt+Enter: ở HST, như Excel, Alt+Enter xuống dòng trong ô, còn Ctrl+Enter điền vùng chọn (`hst-msoffice-shortcuts`).
  - **sc_functions_test_old** không phải target thật: tarball 26.8.3.1 không có nguồn của nó (make báo "No rule"), nên đã bỏ khỏi danh sách job.
- **Xác minh sc cuối** (7 bộ coordinator yêu cầu: filters_test3, export_test4, uicalc, uicalc2, copypaste, filters_test, export_test2) trên head `5c696fa9`: `q261119-085011-7c07`: **7/7 đạt**.
- **Các job sc trung gian:**
  - `9f7d` (39 target, head `81daa468`): 32 đạt; các lỗi còn lại đã sửa như trên.
  - `6e20`: 5/7 đạt.
  - `e253`: 6/7 đạt; testMouseMergeRef chập chờn, đã sửa.
  - Repo `tests/unit`: 313/313 tệp đạt sau mọi thay đổi patch.

- **sw_layoutwriter bị abort trên base (large-docx-103 báo; coordinator giao cho base).**
  - **Nguyên nhân thứ nhất: TestTdf150606.** Trích backtrace có symbol do infra lấy (q261119-032938-60ee): sau `.uno:DeleteTable`, idle của style gallery (`UpdateStylesList` → `ShowPage` → `GetCachedPreview` → `StyleItemController::DrawText`) vẽ tên một style bằng phông riêng của style đó là Gentium Basic. Cả upstream lẫn HST đều không đóng gói phông này.
    - Vẽ tên style bằng phông của chính style là thiết kế `DrawEntry` của upstream và giống Word. Người dùng không bị ảnh hưởng: phông được thay thế, không crash.
    - Chỉ guard test `SAL_NON_APPLICATION_FONT_USE=abort` phản đối, nên tôi sửa trong test: thay tạm Gentium Basic bằng Liberation Serif trong lúc chạy test. Chữ của tài liệu không dùng phông này, nên layout được kiểm không đổi.
  - **Lỗi lộ ra sau đó: testForcepoint94 abort với "Times New Roman".** Phông mặc định của HST Writer (`hst-defaults`) cần glyph fallback. Guard nay chấp nhận đúng hai cặp thay thế có chủ đích: Times New Roman → Liberation Serif và Calibri → Carlito. Thông báo abort cũng ghi tên phông thay thế (`hst-vcl-test-font-guard-hst-defaults.patch`, `4a32e4da`). Không có biến môi trường thì không có gì đổi.
  - **Kết quả:** `CppunitTest_sw_layoutwriter` đạt toàn bộ ở job `q261119-042933-39c3`, kể cả các test trước đó bị che sau điểm abort.
  - **sw_layoutwriter2** (chạy kèm): testTdf108021, testTdf125334 và testTdf127304 hỏng vì chart không có phông riêng nên lấy phông bảng tính mặc định Calibri (vẽ bằng Carlito, hẹp hơn). Nhãn trục vì thế ít xuống dòng hơn và không xoay. Các test này nay vẽ Calibri bằng Liberation Sans trong lúc chạy, giữ nguyên kiểm tra của upstream (`hst-sw-qa-layout-hst-default-fonts.patch`). Lượt đầu (`025c`) vẫn hỏng, vì chart lấy phông có sẵn đầu tiên trong danh sách, tức Carlito, chứ không phải Calibri. Test nay thay cả hai phông bằng Liberation Sans (`77cf68dc`). Đạt: `q261119-054542-2ec8`.
- **sw_ooxmlexport10/14** (coordinator giao): hỏng vì `hst-docx-east-asian-font-without-cjk-text.patch` cố ý ghi phông East Asian bằng phông Latin khi tài liệu không có chữ CJK. Đây là kỳ vọng: test kiểm phông gốc sau khi mở và phông Latin sau khi lưu (`hst-sw-qa-docx-east-asian-font-without-cjk-text.patch`, `218f815e`). Đạt cả hai: `q261119-055707-eda0`.

### Phát hiện phụ: Writer crash khi đóng (có sẵn từ 1.0.2)
- Tài liệu mới → content control → comment đang ở chế độ soạn → xuất PDF với `ExportNotesInMargin=true` (xuất thành công) → `close(True)`: SIGSEGV ở `SwPostItMgr::HasActiveSidebarWin` từ `SwView::~SwView`.
- Tái hiện 2/2 trên 1.0.2 và trên bản mới, nên không do nâng lõi. Đề nghị thêm vào backlog core-bugs. Log: `smoke/fix/ccpdf-crash.log`; script: `smoke/probes/cc_pdf.py`.

### Lỗi infra trong lượt này (đã xử lý)
- Job `--modules` thất bại trên slot chưa có full build; lỗi hardlink khác ổ trên slot 4 (/data2), infra sửa ở `33592e0e`, đã gửi lại một lần.
- Một lần push bị từ chối vì remote đã đi tiếp: fetch + rebase, không force; job cũ đã hủy.

### Bằng chứng
`/data/hst-agents/core-upgrade-103/smoke/`: `base/`, `new/` (Linux), `win-base/`, `win-new2/` (Windows), `branding-*.log`, `names-*.txt`, `msi-filelist.diff`. Probe đã chép vào `smoke/probes/` (`smoke_core.py`, `version_win.py`, `win_draw_shot.py`, `draw_*.py`, `cc_pdf.py`, script lock HST5). Commit phase 1d: `bddb4a2b`, `a5f0111b`, `29c8355e`, `6a663648`, `88494488`, `23a61a6b`.

Status: DONE_WITH_CONCERNS
Summary: Lõi 26.8.3.1 build đạt trên Linux, Windows và macOS. Smoke Linux/Windows đạt, ngang 1.0.2. Base `feat/lo-26.8.3.1` @ `e35b1353` đã xanh ở mọi bộ test được giao:
- sc: 7/7 ở `7c07`;
- sw: layoutwriter, layoutwriter2, ooxmlexport10/14;
- repo unit: 313/313 tệp.

Sửa thật:
- crash khi copy biểu đồ;
- chính tả tên lạ;
- xlsx giữ công thức `#N/A` và tên ngoài;
- xlsx do HST lưu giữ kết quả cache;
- regression ký PDF;
- Draw không có ribbon;
- MSI thiếu libffi.

Các thay đổi còn lại chỉ sửa kỳ vọng, mỗi chỗ có comment nêu patch HST sở hữu. VERSION đã lên 1.0.3.
Concerns/Blockers:
- Trong CppunitTest, layout đầu của khung tài liệu mới (giao diện Tabbed) đến sau ProcessEventsToIdle. Hai test UI đã gọi `doLayout()`; các test UI khác có thể chập chờn vì cùng lý do. Phía người dùng đã đo: không bị chậm (49–79 ms, nhanh hơn thanh công cụ cổ điển).
- Writer crash khi đóng tài liệu có comment đang soạn sau khi xuất PDF có ghi chú lề: có từ 1.0.2, thuộc backlog core-bugs.
- L1 (hộp thoại LO và CertificateViewer) có từ trước, đã chuyển chủ sở hữu.
- Ô thư viện kiểu dáng Writer trên Windows cao 68 px thay vì 74 px: đã chuyển cho ribbon worker.
- macOS chưa build lại sau `b2dafdb6`; theo quy định, chỉ build một lần trên RC.
