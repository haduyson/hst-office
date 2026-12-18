# .docx có Calc nhúng "treo" khi mở lại qua UNO trên HST3: nguyên nhân và kết luận

Ngày 16/11/2026 (Asia/Saigon). Bản thử: MSI 1.0.2 `q261115-223757-faff` (080291a8, sha256 783bf71c…), đối chứng 1.0.1 (ảnh giải nén hành chính) và LibreOffice 26.2.6.3 bản gốc có sẵn trên HST3. Máy: HST3 (chính), HST5 (đối chứng). Không sửa sản phẩm, không build, không commit.

## Kết luận

Đây là **lỗi của harness**, không phải lỗi sản phẩm, và không phải hồi quy của 1.0.2. Chỉ cách (a) treo. Cách (b) `uno_main_thread_load` và cách (c) người dùng mở tệp đều đạt trên HST3 và HST5.

Nghi vấn của agent phát hành đúng một nửa. Tải từ luồng cầu UNO là điều kiện cần, nhưng chưa đủ. Treo chỉ xảy ra khi có đủ ba điều kiện:

1. Client UNO gọi `loadComponentFromURL` mà không có `OnMainThread=True`, nên việc nhập chạy trên luồng `cppu_threadpool`.
2. Tệp .docx có đối tượng OLE. writerfilter xoá hình thay thế của OLE (`DomainMapper_Impl.cxx:5308`, `xDrawPage->remove(xShape)`), và đường này đi tới `SwFmDrawPage::remove → DelLayoutFormat → Scheduler::IdlesLockGuard`. Tệp .docx thường không đi qua đường này.
3. Luồng chính đang chạy một hộp thoại modal **đồng bộ**, tức là một vòng lặp lồng trong `Dialog::Execute`.

`IdlesLockGuard` (vcl/source/app/scheduler.cxx:280–299) chạy trên luồng phụ thì chờ `m_inExecuteCondtion`. Cờ này chỉ được đặt khi luồng chính quay về vòng lặp `Application::Execute` (svapp.cxx:362–367). Hộp thoại đồng bộ giữ luồng chính trong vòng lặp lồng, nên luồng tải phải chờ tới khi người dùng đóng hộp thoại. Đây là code upstream, có từ 2024 (3e0a2239e9).

Trên HST3, hộp modal đó do chính sản phẩm mở. Script `uno-checks.py` của tester mở một tài liệu Writer **hiện** trước. Sự kiện `onFirstVisibleTask` kích hoạt `StartupPromptsJob`. Job này mở hộp chào "HST Office chào đón bạn" khi profile mới, hoặc hộp hỏi ứng dụng mặc định với profile của kiemtra (trên HST3 tệp .docx đang gắn với WordPad). Cả hai đều là hộp Python đồng bộ.

Script của HST1 (`embed_roundtrip.py`) chỉ dùng `Hidden=True` và không mở cửa sổ hiện nào, nên không có hộp hỏi lúc khởi động và không treo. Vì vậy kết quả là "HST1 đạt, HST3 treo". Máy không phải là nguyên nhân: HST5 cho kết quả giống hệt HST3.

Các lần "treo" sau đó trong `docx-matrix.py` có nguyên nhân thứ hai, cũng do harness:

- `close(True)` trên tài liệu vừa mở hiện bị từ chối với "Controller disagree". `SfxViewShell::PrepareClose` trả false vì frame đang ở chế độ modal: hộp hỏi lúc khởi động đè lên tài liệu.
- Harness giết soffice, nên tệp `.~lock.embed.docx#` còn lại.
- Lần mở hiện tiếp theo hiện hộp "Tài liệu đang được dùng" (hỏi đồng bộ qua interaction handler). `loadComponentFromURL` chờ người dùng trả lời, tức là "treo" vô hạn.
- Với `Hidden=True`, LoadEnv dùng QuietInteraction nên trả về None ngay, không treo.

## Ma trận tái hiện (embed.docx tạo bằng 1.0.2, mỗi lần mở dùng một bản sao mới)

| # | Bản / máy | Điều kiện | (a) luồng cầu | (b) OnMainThread |
|---|---|---|---|---|
| 1 | 1.0.2 HST3 | Không có modal (Hidden=True, profile mới) | ĐẠT, A1="Bút", B3=59 | ĐẠT |
| 2 | 1.0.2 HST3 | Writer hiện trước, hộp chào đang mở | **TREO** (2305, 2403, 2504, 2701) | ĐẠT (2306) |
| 3 | 1.0.2 HST3 | Như 2, thêm hộp Thu phóng (đồng bộ) | **TREO** (2703) | ĐẠT (2704) |
| 4 | 1.0.2 HST3 | Như 2, tệp thường plain.docx | ĐẠT (0,1 s) | ĐẠT |
| 5 | 1.0.2 HST3/HST5 | Có tệp khoá cũ, Hidden=False | **TREO**: hộp "Tài liệu đang được dùng" (2303/2604) | TREO như (a) (2304) |
| 6 | 1.0.2 HST5 | Như 2 | **TREO** (2601) | ĐẠT (2602) |
| 7 | 1.0.1 HST3 | Như 2 | **TREO** (2511) | ĐẠT (2512) |
| 8 | 1.0.1 HST3 | Như 5 | **TREO** (2514) | — |
| 9 | LO 26.2.6.3 gốc, HST3 | Writer hiện, hộp Giới thiệu (bất đồng bộ, `StartExecuteAsync`) | ĐẠT (2521) | ĐẠT (2522) |
| 10 | LO 26.2.6.3 gốc, HST3 | Writer hiện, hộp Thu phóng (đồng bộ, view2.cxx:2344) | **TREO** (2711) | ĐẠT (2712) |

(c) Người dùng mở tệp bằng `soffice.exe -o <tệp>`. Đây là đúng lệnh Open của `HSTOffice.Docx`; trên HST3, nhấp đúp tệp .docx mở WordPad vì tệp không gắn với HST.

| Bản / máy | Mở nguội | Mở thêm khi hộp chào và "Mẹo của ngày" đang mở |
|---|---|---|
| 1.0.2 HST3 (2410, 2411) | 5,3 s, dữ liệu đúng | 0,66 s, dữ liệu đúng |
| 1.0.2 HST5 (2610) | 5,2 s | 0,62 s |
| 1.0.1 HST3 (2810) | 5,3 s | 1,9 s |

Lệnh mở thứ hai được chuyển qua IPC về luồng chính bằng `PostUserEvent`, nên `IdlesLockGuard` không chờ.

## Bằng chứng ngăn xếp (cdb -pv, không xâm lấn; ký hiệu export)

- Luồng tải `cppu_threadpool::ORequestThread`: `Desktop::loadComponentFromURL → SfxObjectShell::ImportFrom → FastSaxParser → writerfilter → SwFmDrawPage::remove → … → Scheduler::IdlesLockGuard::IdlesLockGuard → osl_waitCondition`.
- Luồng chính "VCL Main": `Application::Execute → … → pyuno → Dialog::Execute` (hộp Python của extension).
- Bản gốc LO 26.2.6.3 cho đúng chuỗi này: `SwFmDrawPage::remove+0x17e → IdlesLockGuard+0x102 → osl_waitCondition`, còn luồng chính ở `Dialog::Execute` của hộp Thu phóng.
- Liệt kê cửa sổ lúc treo: "HST Office chào đón bạn", "Giới thiệu HST Office", "Thu phóng và Dàn trang", hoặc "Tài liệu đang được dùng". Lần chạy gốc của tester cũng có hai SALSUBFRAME/SALFRAME (docx-hang.txt). Ảnh PrintWindow ra đen, nên tiêu đề cửa sổ là bằng chứng chính.
- Khi bị từ chối đóng: các lần thử lại sau 3 s và 10 s vẫn "Controller disagree". Lúc đó luồng chính ở `Dialog::Execute` do pyuno gọi, và trên tài liệu có cửa sổ "HST Office chào đón bạn", hoặc "HST Office" với profile của kiemtra.

## Các giả thuyết đã loại

| Giả thuyết | Kết quả |
|---|---|
| Hồi quy 1.0.2 (sửa ClipboardFormat 2905a713, OLE) | Loại: 1.0.1 treo y hệt (dòng 7, 8); 1.0.2 nhập đúng dữ liệu khi không có modal |
| Lỗi riêng của HST3 (Windows 11 N, có LibreOffice 26.2 cài cạnh, COM/OLE Excel) | Loại: HST5 cho kết quả giống hệt; .docx dùng bộ lọc Calc nội bộ (`OLEHandler::getCLSID`), không qua COM; HKCR không có Excel.Sheet.12 |
| Chỉ cần luồng UNO từ xa là treo (nghi vấn ban đầu) | Không đủ: dòng 1 và 4 tải trên luồng cầu vẫn đạt; phải có modal đồng bộ và OLE |
| Bất kỳ modal nào cũng gây treo | Loại: hộp Giới thiệu bất đồng bộ không gây treo (dòng 9); chỉ modal đồng bộ (dòng 3, 10) |
| Lỗi sản phẩm khi người dùng mở tệp | Loại: (c) đạt trên cả 1.0.1 và 1.0.2, cả khi đang có hộp chào |

## Dòng thời gian của tester (15/11, theo log)

1. Khoảng 22:13 tester lấy khoá. `uno-checks.py` mở Writer hiện (`Hidden=False`). Hộp hỏi lúc khởi động hiện lên. Tester lưu .odt/.docx, mở lại .odt (Hidden) thì đạt, còn mở lại .docx (Hidden) thì **treo**. Đây là dòng 2 của ma trận.
2. Tester giết soffice. Tệp khoá của tài liệu đang mở dở còn lại.
3. `docx-matrix.py` tạo lại embed.docx trong thư mục cũ. Mở hiện thì gặp hộp "Tài liệu đang được dùng" và **treo**. Ảnh "chỉ thấy Trang chủ" là vì hộp thoại không vẽ được trong PrintWindow.
4. Tester kết luận "TRƯỢT .docx", và báo cáo phát hành ghi lỗi 3.

## Đề xuất sửa harness (không đụng sản phẩm)

1. Mọi script Windows tải tài liệu qua `tests/runtime/uno_main_thread_load.load` (OnMainThread=True). Repo đã có quy tắc này từ fad3f6fb, nhưng `test_windows_harness_load_main_thread` chỉ quét `tests/runtime/*windows*.py`. Các script dùng một lần của tester trong scratchpad nằm ngoài phạm vi đó. Nên đưa phép thử "Calc nhúng: lưu rồi mở lại" vào repo, ví dụ `tests/runtime/check-windows-embedded-roundtrip.py`, và cho brief smoke trỏ tới script này thay vì yêu cầu tự viết.
2. Dùng profile riêng (`-env:UserInstallation`), khởi tạo xong mới gieo `Welcome/Shown=true`, `DefaultApps/Ask=false`, `ShowTipOfTheDay=false`, như `close_crash_windows.QUIET` hay `hst_gui.config`. Không dùng profile thật của kiemtra. Lưu ý: chỉ ghi registrymodifications sau khi `soffice.bin` của lần khởi tạo đã thoát. Tôi đã gặp trường hợp mục gieo bị ghi đè vì launcher trả về sớm.
3. Mỗi lần mở dùng tên tệp mới. Sau khi buộc phải giết office, xoá `.~lock.*#` của mình.
4. Khi quá thời hạn, liệt kê cửa sổ của tiến trình office (tiêu đề và lớp) trước khi kết luận là "treo". Khi `close()` báo CloseVetoException, ghi lại cửa sổ modal đang mở, đừng giết ngay. Chỉ riêng bước này đã đủ cho thấy hai lần "treo" ở đây là hộp chào và hộp tệp khoá.
5. Brief smoke (`release-1.0.2-prep/smoke-brief.md`, mục 3) cần ghi rõ ba điểm trên.

## Có cần sửa sản phẩm cho 1.0.2 không

Không cần, theo tiêu chí của nhiệm vụ: chỉ (a) treo. Người dùng thường không gặp lỗi này, vì mọi đường mở tệp (nhấp đúp, Tệp > Mở, kéo thả, IPC) đều chạy trên luồng chính.

Rủi ro còn lại thuộc về công cụ tự động hoá bên ngoài. Ví dụ, một script của khách hàng kết nối qua `--accept` vào office đang mở trên màn hình, mà không đặt OnMainThread. Script này sẽ chờ tới khi người dùng đóng hộp chào hoặc hộp hỏi. Đó là hành vi upstream; HST chỉ làm nó dễ xảy ra hơn vì có thêm hộp hỏi lúc khởi động. Nếu muốn giảm rủi ro, có hai hướng (xem câu hỏi mở). Tôi không tạo nhánh `fix/docx-ole-reopen-hang`, vì không có thay đổi sản phẩm nào để đề xuất cho 1.0.2.

## Phòng tái phát và giám sát

- Mở rộng unit test quét `loadComponentFromURL(` ra mọi script Windows của repo, hoặc chuyển phép thử OLE vào repo như mục 1.
- Harness ghi tiêu đề cửa sổ modal khi quá thời hạn hoặc khi đóng bị từ chối, để phân biệt "chờ hộp thoại" với "treo thật".

## Trạng thái máy và dọn dẹp

- HST3: bản rc 3f3a7555 ({59E952B7…}) đã được gỡ và thay bằng bản `faff` ({FDC1375E…}, FileVersion 1.0.2.10000). HST Office 1.0.2 `faff` vẫn còn cài. Đã xoá `D:\hst-test\docx-ole-reopen-hang`, gồm MSI, ảnh 1.0.1, công cụ cdb/procdump và profile tạm. Không còn tiến trình nào của tôi. Đã nhả khoá console (ABSENT). Không đụng D:\hst-build*, `smoke-102` hay phiên Admin. Slot hst3 không build trong suốt thời gian thử.
- HST5: đã có sẵn bản `faff` cài từ trước, nên tôi không cài lại. Đã xoá thư mục thử và nhả khoá.
- Bằng chứng (log, json, ngăn xếp cdb, script) nằm ở `/data/hst-agents/docx-ole-reopen-hang/`, khoảng 1,7 MB. Script chạy ma trận ở `scripts/`.

## Câu hỏi mở

1. Có muốn giảm rủi ro cho client tự động hoá ở phía sản phẩm không, ở bản sau 1.0.2? Có hai hướng. (i) `StartupPromptsJob` không mở hộp hỏi đồng bộ khi office được khởi động với `--accept` hoặc `--headless`. (ii) Chuyển hộp chào và hộp hỏi ứng dụng mặc định sang chạy bất đồng bộ, như hộp Giới thiệu dùng `StartExecuteAsync`. Cả hai đều cần chủ dự án quyết định.
2. Ai sửa harness: tester phát hành hay chủ `tests/runtime`? Sửa bằng cách đưa phép thử OLE vào repo hay bằng cách sửa brief smoke?
3. Trên HST3, .docx đang gắn với WordPad, nên hộp hỏi ứng dụng mặc định sẽ hiện mỗi lần khởi động có cửa sổ, cho tới khi được trả lời. Có nên để nguyên trạng thái này cho các lần smoke sau không?
4. Trên HST5, `Hidden=True` với tệp khoá giả (máy khác ghi) mở được bình thường, còn trên HST3 thì trả về None. Khác biệt có lẽ vì tệp khoá ghi tên máy HST3. Tôi chưa kiểm sâu, vì điểm này không ảnh hưởng kết luận.

## Bổ sung (16/11, 01:30): đã sửa harness theo chỉ đạo của coordinator

Nhánh `fix/runtime-harness-modal-safe` @ fe769829, tách từ rc/1.0.2-batch5 a9e2ef03. Nhánh chỉ sửa tests và docs, đã push và đã báo integrator. Cả năm đề xuất ở trên đều đã làm:

- `tests/runtime/windows_modal_safe.py` (166 dòng) gồm các phần sau.
  - `quiet_profile`: tạo profile riêng bằng `settle_profile`, tức chạy soffice.bin trực tiếp. Hàm chờ tới khi không còn soffice.bin nào của profile, rồi mới gieo QUIET và đọc lại tệp để kiểm.
  - `fresh_copy`: đặt tên tệp mới cho mỗi lần mở.
  - `remove_own_locks`: chỉ xoá tệp khoá có URL profile của mình.
  - `bounded` và `close_or_report`: ghi tiêu đề hộp thoại modal khi quá thời hạn hoặc khi đóng bị từ chối. Kết quả được xếp loại thành `done`, `waiting-on-dialog` hoặc `hang`.
- `tests/runtime/check-windows-embedded-calc-roundtrip.py`: script lưu Calc nhúng ra .odt và .docx, rồi mở lại ẩn và hiện. Mọi lần tải đi qua `WinOffice.load`, tức `uno_main_thread_load`. Script kiểm qua UNO rằng profile QUIET có hiệu lực.
- `tests/unit/test_windows_modal_safe.py`: 12 test. Toàn bộ `test_windows_*` cho 81 OK, `check-authored-lines` không có lỗi.
- `docs/RELEASE_CHECKLIST.md` mục E có thêm một dòng cho phép thử này. Mục 3 của brief smoke (`scratchpad/release-1.0.2-prep/smoke-brief.md`) đã được đồng bộ.

Kiểm trên HST3 với bản MSI `faff`:
- Hai lần chạy đều đạt 11/11, gồm cả đóng tài liệu .docx hiện.
- Lần chạy đối chứng bỏ QUIET (chỉ dùng để chứng minh, không commit) báo "close odt visible: Controller disagree, modal ['HST Office chào đón bạn']" và chỉ xoá tệp khoá của chính nó.

Đã nhả khoá console và xoá `D:\hst-test\harness-modal-safe`. Log nằm ở `/data/hst-agents/docx-ole-reopen-hang/evidence/harness/`.

Theo coordinator: giữ nguyên việc .docx gắn với WordPad trên HST3. Câu hỏi 1 (giảm rủi ro cho client tự động hoá) chuyển cho chủ dự án như một mục của 1.0.3.
