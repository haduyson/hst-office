# Treo khi lưu DOCX có MathType qua UNO storeToURL (HST 1.0.3)

Ngày: 21/11/2026 (Asia/Saigon). Người điều tra: debugger (uno-save-hang).

## Kết luận

- **Không đường dùng thật nào của người dùng bị ảnh hưởng.** 1.0.3 không cần sửa sản phẩm (S0 đồng ý lúc khoảng 07:00).
- Đây là lỗi **upstream LibreOffice** và chỉ có trên **Windows**. Nó xảy ra khi một client UNO từ xa (URP: script Python/Java nối qua `--accept`) làm hai việc liền nhau:
  - mở tài liệu với `OnMainThread=True`;
  - **ngay sau đó** gọi `storeToURL`. Lời gọi này chạy trên **luồng bridge**, trong lúc layout nhàn rỗi (idle layout) của luồng chính vẫn đang tải các đối tượng OLE MathType.
- Đã tái lập trên ba bản:

| Bản | Kết quả |
|---|---|
| HST rc/1.0.3 b1b94421 | treo 4/4 |
| HST 1.0.2 | treo 1/1 |
| LibreOffice 26.2.6.3 gốc | treo 2/3 |

- Đã sửa harness kiểm thử (nhánh `test/uno-store-main-thread-1.0.3`, fee65cd5): kiểm thử giờ lưu trên luồng chính.

## Tái lập

| Nền tảng / bản | Cách lưu | Luồng lưu | Kết quả |
|---|---|---|---|
| Linux, deb rc/1.0.3 (q261120-093423-73bd), Xvfb riêng, qua no-hst-telemetry.sh | storeToURL / storeAsURL; Hidden, visible, headless; load trên luồng chính và trên bridge | bridge | 7/7 lưu xong trong <1,5 s, giữ 14/14 DSMT4 |
| HST3 (Win 11), MSI rc/1.0.3 (q261120-093429-a902), headless | storeToURL | bridge, load OnMainThread | **TREO 4/4**. Tệp `.~hst-save-<pid>-0.tmp` đứng yên, giống mô tả của tester |
| HST3, 1.0.3 | storeToURL / storeAsURL | luồng chính (AsyncCallback) | 3/3 OK |
| HST3, 1.0.3 | `.uno:Save` (slot của Ctrl+S) | luồng chính | 5/5 OK (3 headless, 2 có cửa sổ) |
| HST3, 1.0.3 | storeToURL | bridge, load cũng trên bridge | 1/1 OK |
| HST3, 1.0.3 | storeToURL | bridge, cửa sổ hiện | 1/1 OK (load mất 5 s, layout đã xong) |
| HST3, 1.0.3 | storeToURL, chờ 20 s sau load | bridge | 1/1 OK |
| HST3, 1.0.3, `exam-mathtype-kept.docx` (6 đối tượng, 1 trang) | storeToURL | bridge | 1/1 OK |
| HST3, HST 1.0.2 (cài sẵn) | storeToURL | bridge | **TREO 1/1** |
| HST3, LibreOffice 26.2.6.3 gốc | storeToURL | bridge | **TREO 2/3** (lần đầu OK, profile mới) |

- Đầu vào là `control-mathtype-s032.docx` (14 đối tượng Equation.DSMT4, nhiều trang). Mỗi trường hợp dùng một bản sao riêng của tệp.
- Lần lặp đầu của harness có lỗi riêng: đọc tệp chung nên khóa `.~lock` còn lại làm lần load sau trả về None. Đã loại các lần đó khỏi số liệu.
- **Ctrl+S bằng bàn phím thật: CHƯA kiểm.** UltraViewer giữ foreground trên HST3.
  - Lần thử đầu: tổ hợp Ctrl+S, Enter, Ctrl+Q đã đi vào cửa sổ UltraViewer. Sau đó các tiến trình UltraViewer vẫn chạy bình thường.
  - Lần hai: script tự dừng vì không lấy được foreground.
  - S0 đã quyết định để mục này ở trạng thái chưa kiểm. Thay vào đó, đã kiểm chính slot `.uno:Save` trên luồng chính (5/5 OK).

## Nguyên nhân gốc (bằng chứng từ dump)

Dump đầy đủ `hang-5924.dmp` lấy bằng MiniDumpWriteDump. Tên hàm được suy từ export của DLL trong MSI, có thể lệch.

| Luồng | Trạng thái | Stack, từ dưới lên |
|---|---|---|
| Bridge 14100 | **304 s CPU user**, không chờ lock nào (quét CRITICAL_SECTION: không có chủ khác) | binaryurp, rồi `SfxBaseModel::storeToURL`, rồi DOCX export (`docxexportfilter`, `pViewShell->CalcLayout()`), rồi `SwEditShell::CalcLayout`. Vòng lặp layout vô hạn trong swlo. |
| Chính 7880 | 0,8 s CPU | `Application::Execute`, Scheduler, `SwViewShell::LayoutIdle`, format đoạn văn, khung inline, `SwOLEObj::GetOleRef`, embeddedobj (msole), `SalYieldMutex::doAcquire` (`osl_waitCondition`). Tức là đang **chờ lấy lại SolarMutex**. |

Diễn biến:

1. `embeddedobj/source/msole/olecomponent.cxx` cố ý thả SolarMutex quanh lời gọi COM (`SolarMutexReleaser` trong GetExtent, GetMiscStatus, GetCLSID, IsDirty…). Chú thích upstream ở dòng 71–119 đã cảnh báo "shiny deadlocks".
2. Khi luồng chính đang ở giữa idle layout và thả mutex, luồng bridge lấy được mutex.
3. Luồng bridge chạy CalcLayout của DOCX export trên layout đang dở. Các frame vẫn đang bị luồng chính khóa, nên layout không hội tụ và luồng bridge quay mãi.
4. Luồng chính không bao giờ lấy lại được mutex.

Dump của 1.0.2 và LO 26.2 có cùng chữ ký: một luồng không phải luồng chính chạy khoảng 60 s CPU, bằng đúng thời gian timeout.

Vì sao không xảy ra ở các trường hợp khác:

| Trường hợp | Lý do |
|---|---|
| Linux | không có OLE gốc nên không có lần thả mutex nào |
| `--convert-to`, Ctrl+S, AutoSave | lưu trên luồng chính; một luồng không thể vừa ở giữa layout vừa lưu |
| Chờ vài giây sau load, hoặc tệp một trang | idle layout đã xong trước khi lưu |

Các nghi vấn ban đầu đều đã bị loại:

| Nghi vấn | Vì sao loại |
|---|---|
| Hộp thoại modal hoặc thanh gợi ý (Q3, AskConvertFormula) | không có luồng nào ở trong Dialog/Execute; luồng chính ở idle layout |
| Chờ tạo preview OLE | luồng chính không chờ preview; nó chờ SolarMutex sau lời gọi COM |
| Kiểu deadlock clipboard gtk3 của 1.0.2 | lỗi chỉ có trên Windows; trên gtk3 Linux không treo |
| Bản vá phương trình HST | lỗi vẫn xảy ra với LO gốc. `hst-docx-inline-object-position` gọi GetOleRef khi export, nhưng luồng bridge treo trước đó, trong CalcLayout |

## Các đường người dùng

| Đường | Luồng thực hiện | Bị ảnh hưởng? |
|---|---|---|
| Ctrl+S / Lưu thành (GUI) | luồng chính (slot `.uno:Save`/`SaveAs`) | Không. `.uno:Save` 5/5 OK; bàn phím thật chưa kiểm |
| AutoSave / AutoRecovery | timer trên luồng chính | Không, cùng cơ chế với lưu trên luồng chính |
| "Chuyển công thức" (`org.hst.office.vi:ConvertFormulas`) | dispatch từ giao diện, chạy trên luồng chính | Không |
| Lưu bằng Python UNO của extension (mail merge, open_in_hst_pdf…) | chạy trong tiến trình, được gọi từ dispatch trên luồng chính. Các luồng nền (AI, banner, update, version_capture) không gọi lưu UNO | Không |
| Macro Basic / Python | luồng chính | Không |
| COM automation trên Windows | đăng ký trong STA chính | Không |
| Script ngoài nối URP, lưu ngay sau khi mở DOCX có OLE Windows | luồng bridge | **Có (upstream)**: chỉ người tự viết script tự động hóa |

## Sửa harness (`tests/` thay đổi)

- Nhánh `test/uno-store-main-thread-1.0.3`, commit fee65cd5, tách từ rc/1.0.3 b1b94421, đã push. Worktree `/home/wt/uno-save-hang` đã xóa.
- `tests/runtime/uno_main_thread_load.py`: thêm `store(ctx, doc, url, as_url=False, timeout=None, **props)`. Hàm đưa lệnh lưu vào hàng đợi bằng `com.sun.star.awt.AsyncCallback`; office thực hiện lưu trong callback, trên luồng chính. Lỗi được ném lại cho bên gọi, quá timeout thì báo TimeoutError.
- `tests/runtime/headless_office.py`: thêm `Office.store()`.
- Chuyển các check MathType sang cách lưu mới: `check-formula-ole-roundtrip.py`, `check-formula-shown-size.py`, `check-formula-convert-pages.py`, `check-formula-small-equations.py`.
  - Hai check xuất PDF: chưa chứng minh được đường PDF có treo hay không. Đã chuyển để phòng ngừa, vì xuất PDF cũng chạy layout.
- Các harness Windows chỉ lưu tài liệu tạo mới, không có OLE gốc (start-center collector, insert-symbol, regional-separators…), thì không gặp điều kiện treo nên giữ nguyên.
- `docx_inline_object_position.py` chỉ dùng ảnh PNG, cũng giữ nguyên.
- Kiểm thử:

| Kiểm thử | Kết quả |
|---|---|
| `tests/unit/test_uno_main_thread_store.py`, mới, 6 ca | xanh. Trên bản gốc: đỏ, 1 failure và 5 error |
| `discover -p 'test_*main_thread*.py'` | 14/14 OK |
| `test_windows_modal_safe.py` | OK |
| Chạy thật `check-formula-ole-roundtrip.py` trên Linux (deb rc/1.0.3) với tệp đối chứng | 16/16 PASS |

- Sửa thêm a1462ffb (bản nháp của integrator, đã review):
  - lỗi: test mới thay `com.sun.star.awt`/`unohelper` trong `sys.modules` mà không trả lại, nên `test_update_popup` chạy sau bị ImportError;
  - sửa: mỗi test dùng addCleanup để khôi phục các module này;
  - kết quả: toàn bộ `tests/unit` (2973 test) chỉ còn lỗi có sẵn trên bản gốc, `test_pdf_open.test_the_hold_refuses_termination`.
- Không cần build: chỉ có Python trong `tests/`, không có bản vá, không có job nào trên hàng đợi build.
- Driver `/data/hst-agents/omml-compat/scripts/hst_driver.py` của tester (chỉ đọc) cũng nên lưu bằng AsyncCallback hoặc `uno_main_thread_load.store`.

Phân chia mã (quy tắc thin-hook): không có. Không sửa tệp LibreOffice nào, toàn bộ thay đổi là harness Python của HST.

## Đề xuất báo lỗi upstream (chưa gửi; S0/chủ dự án quyết định)

> **Windows: storeToURL from a remote UNO (URP) client spins forever in SwEditShell::CalcLayout when the document has native OLE objects still being laid out**
>
> Steps: on Windows, start soffice with `--headless --accept=pipe,...`. From a Python URP client, call `loadComponentFromURL` with `Hidden=True` and `OnMainThread=True` on a multi-page DOCX with about 14 MathType (Equation.DSMT4) OLE objects. Then immediately call `storeToURL(..., FilterName="MS Word 2007 XML")`.
> Actual: storeToURL never returns. The URP thread uses 100 % CPU in the DOCX export's `SwEditShell::CalcLayout` (docxexportfilter.cxx). The main thread is in `SwViewShell::LayoutIdle` → `SwOLEObj::GetOleRef` → embeddedobj/msole, waiting to re-acquire the SolarMutex. Reproduced with LibreOffice 26.2.6.3 (2/3); fine when the store runs on the main thread, after a delay, or on Linux.
> Cause: `OleComponent` drops the SolarMutex around COM calls (`SolarMutexReleaser`, see the comment in olecomponent.cxx about deadlocks). While main-thread idle layout is suspended inside such a call, the URP thread takes the mutex and runs a second layout pass over frames that the suspended pass still holds. That pass never converges.
> Ideas: do not run CalcLayout from a non-main thread while an idle layout action is in progress (marshal export-time CalcLayout to the main thread), or avoid releasing the SolarMutex in OLE calls made from layout.

## Dọn dẹp

- HST3:
  - đã trả khóa console;
  - đã dừng mọi soffice/python do mình chạy;
  - đã xóa `D:\hst-test\uno-save-hang` và các script của mình trong `C:\hst-test\ps`;
  - dung lượng trống: D: 49 GB, C: 27 GB.
- Linux:
  - không còn tiến trình nào;
  - đã xóa bản giải nén deb/MSI;
  - giữ `/data/hst-agents/uno-save-hang/` (448 MB: script, dump `hang-5924.dmp`, `hang-4472.dmp` của LO, `hang-2160.dmp` của 1.0.2, stack);
  - /data còn 22 GB trống.
- Không giữ dữ liệu cá nhân. Không đụng USB token.

## Câu hỏi còn mở

1. Ctrl+S bằng bàn phím thật trên Windows chưa kiểm (UltraViewer giữ foreground trên HST3). Có cần làm trên HST1/HST5 khi console rảnh không?
2. Đường xuất PDF qua URP ngay sau load có treo không? Chưa đo. Harness đã chuyển sang lưu trên luồng chính để phòng.
3. Có gửi báo lỗi upstream không? Nếu gửi, cần tệp DOCX công khai thay cho s032.

Status: DONE_WITH_CONCERNS
Summary: Lỗi treo là race upstream của LibreOffice, chỉ trên Windows: OLE msole thả SolarMutex trong idle layout, rồi storeToURL qua URP quay vô hạn trong CalcLayout. Đã tái lập trên 1.0.3, 1.0.2 và LO 26.2 gốc. Các đường người dùng chạy trên luồng chính nên không bị ảnh hưởng; 1.0.3 không cần sửa sản phẩm. Đã đổi harness sang lưu trên luồng chính (test/uno-store-main-thread-1.0.3 @fee65cd5).
Concerns/Blockers: Ctrl+S bằng bàn phím thật chưa kiểm; đường PDF qua URP chưa đo; việc gửi báo lỗi upstream chờ S0/chủ dự án quyết định.
