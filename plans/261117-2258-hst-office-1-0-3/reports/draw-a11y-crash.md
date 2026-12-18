# HST Draw (Linux gtk3) bị văng khi AT-SPI duyệt cây trợ năng — a11ycrash-103

Cập nhật: 19/11/2026 16:20. Nhánh `fix/draw-a11y-crash-1.0.3` (gốc `origin/feat/lo-26.8.3.1` e35b1353), tip `6a654c46`.

## Kết luận
- Nguyên nhân gốc: race "kiểm tra rồi mới khoá" trong mã trợ năng slide sorter **của LibreOffice** (sd). Lỗi upstream,
  **không phải hồi quy**: 1.0.2 cũng văng (2/8 vòng), mã y hệt trong 26.8.1.1 và 26.8.3.1.
- Đã sửa (`hst-sd-slidesorter-a11y-lock-order.patch`). CppUnit red/green đạt. Kiểm runtime trên gói RC có overlay
  libsdlo đã sửa: không văng (xem mục Kiểm chứng).

## Tái hiện (mục 1)
- Môi trường: Xvfb riêng `:391/:392`, bus AT-SPI riêng (at-spi-bus-launcher + at-spi2-registryd, `dbus-run-session`,
  hstbuild), `GTK_MODULES=gail:atk-bridge`. Duyệt cây kiểu accerciser bằng pyatspi (tên, vai trò, trạng thái, thuộc tính,
  quan hệ, toạ độ, văn bản), rồi `Desktop.terminate()` qua UNO.
- Script mới `tests/runtime/check-draw-a11y-walk-terminate.py`: mỗi vòng dùng profile mới, duyệt cả cây, một luồng client
  hỏi liên tục name/state/index (xoá cache), đổi kích thước cửa sổ, rồi terminate qua UNO. Vòng hỏng khi exit ≠ 0
  (văng = 134), có "Fatal exception" hoặc còn `session.json`.
- Kết quả trước khi sửa (Draw):

| Gói | Văng / số vòng | Stack |
|---|---|---|
| RC 1.0.3 q261119-134859-5888 (mới nhất) | 1/6 | `GetPageSelector` ← libsdlo+0x1f93a7 |
| train-008 (deb008) | 1/4 (script mới); ≈1/2 với `check-ribbon-customize.py --shots` | như báo cáo gốc |
| 1.0.2 q261116-120637-0700 | 2/8 | +0x4885a0←0x1f924b←0x1f91b1 và biến thể `IsPageSelected` |
| train-009 (`check-ribbon-customize.py`, không `--shots`) | 0/1 | — |

- Trigger thật: harness gọi `office.stop()` → `desktop.terminate()` qua cầu UNO. Không phụ thuộc ribbon-custom.

## Nguyên nhân (mục 2, đã chứng minh)
- Giải mã stack trên libsdlo bị strip (cùng mã với RC, BuildID RC = train-009 `d8d1fa9e…`): RTTI → relocation →
  typeinfo → vtable của `AccessibleSlideSorterObject/View`, cộng các lời gọi PLT (`ensureAlive`, `SdPage::GetName`,
  `osl_acquireMutex`):
  - `+0x488850` = `SlideSorterModel::GetPageDescriptor` (`MutexGuard(maMutex)` với model = null, `rsi=0`);
  - `+0x1f925b` = `AccessibleSlideSorterObject::GetPage()`, `+0x1f91c1` = `getAccessibleName()`, `+0x1f930d` = thunk;
  - biến thể: `+0x1f93a7` = `getAccessibleStateSet()` → `SlideSorterController::GetPageSelector()`;
  - phía dưới: gtk3 `atkwrapper` ← at-spi2-atk 2.52 `add_pending_items` (idle cache → `object-registered` → `get_name`).
- Lỗi thật là SIGSEGV (Signal 11). `Application::Abort` (Signal 6) chỉ là bộ xử lý crash. Không phải assertion, không phải
  DisposedException lọt ra ngoài.
- Cơ chế:
  1. `GtkSalData::Yield` chạy `g_main_context_iteration` trong `SolarMutexReleaser`. Idle/D-Bus của atk-bridge gọi vào
     đối tượng UNO trên luồng chính **không giữ SolarMutex**, và atkwrapper không tự khoá.
  2. `AccessibleSlideSorterObject::getAccessibleName/getAccessibleStateSet/getAccessibleIndexInParent` gọi
     `ensureAlive()` **trước** `SolarMutexGuard`, nên qua được kiểm tra rồi đứng chờ khoá.
  3. `Desktop.terminate()` chạy trên **luồng cầu UNO** và giữ SolarMutex: `~SlideSorterViewShell` → dispose view và
     page object → huỷ `SlideSorter`.
  4. Luồng chính có khoá, dùng `mrSlideSorter` đã chết → SIGSEGV.
- Bằng chứng gdb (tracer Python không dừng, gắn vào RC/deb008, 3/3 lần bắt được), `work/lt008c-1/gdb/t.3902565`:
  `thr=56 shell_dtor` → `thr=56 view_disposing` → `thr=56 oacc_disposing obj 636e0ee7ce90`, rồi SIGSEGV trên Thread 1
  với r14 = đúng đối tượng đó. Luồng chính vào `getAccessibleStateSet` lần cuối 2,3 s trước khi dispose. Lần `lt008-1`:
  `obj_name` lúc .850, `shell_dtor` .884, dispose .922, rồi SIGSEGV.
- Phạm vi thực tế: cần một luồng khác giữ SolarMutex mà đóng hoặc thoát (client UNO từ xa như harness, luồng
  extension…). Người dùng chỉ bật Orca rồi đóng bằng giao diện (luồng chính) thì không chạm race này. Vẫn sửa vì
  crash có thật và thứ tự khoá sai.
- Chỉ Draw thấy: lượt duyệt đi vào ngăn Trang (slide sorter "Xem trang chiếu" → "Trang 1"). Slides có cùng mã (xem
  mục 4).

## Sửa (mục 3)
- `patches/libreoffice/hst-sd-slidesorter-a11y-lock-order.patch` (cuối series): lấy SolarMutex **trước** kiểm tra
  disposed (đúng thứ tự `OExternalLockGuard` của upstream):
  - `AccessibleSlideSorterObject`: 3 hàm;
  - `AccessibleSlideSorterView`: 12 hàm đổi chỗ, và thêm SolarMutex cho `getAccessibleChildCount/getAccessibleChild`.
    Hai hàm này trước chỉ khoá `m_aMutex`, trong khi `disposing()` reset `mpImpl` dưới SolarMutex.
  - Lời gọi đến muộn giờ ném `DisposedException`; atkwrapper bắt được và báo DEFUNCT.
- Thin-hook: +27/−25 dòng trong 2 tệp LO (chỉ đổi thứ tự khoá, không có logic để tách ra tệp HST). Tệp HST mới: test
  145 dòng (`LicenseRef-HST-Proprietary`) + 2 dòng hook trong `CppunitTest_sd_a11y.mk`. Không có ứng viên tách thêm.
- Upstream: chưa có bug TDF. Đề nghị gửi "sd a11y: AccessibleSlideSorterObject/View check disposed before taking the
  SolarMutex (crash with AT-SPI when closing from a UNO thread)".
- Bổ sung theo yêu cầu S0 (không để sang 1.0.4):
  - `hst-sd-docview-a11y-lock-order.patch`: SolarMutex trước `ensureAlive()` ở 3 chỗ của `AccessibleDocumentViewBase`
    (`getAccessibleChild`, `getAccessibleAtPoint`, `getBackground`).
  - Cùng patch, 4 chỗ phải sửa theo để không sinh deadlock: `getAccessibleChildCount/getAccessibleChild` của
    `AccessibleDrawDocumentView` và `AccessibleOutlineView`. Lý do: bản ghi đè giữ `m_aMutex` rồi gọi lớp cơ sở; nếu
    chỉ lớp cơ sở khoá SolarMutex thì luồng đọc giữ `m_aMutex` chờ SolarMutex, trong khi `dispose()` (dưới SolarMutex)
    chờ `m_aMutex`.
  - `hst-svx-table-cell-a11y-lock-order.patch`: `AccessibleCell::getAccessibleName` khoá trước, kiểm sau.
  - Thin-hook: docview 8 dòng thêm (1 include + 7 guard) trong 3 tệp LO; cell đổi chỗ 2 dòng. Tệp HST mới: test
    `HstDocumentViewDisposeRace.cxx`, `HstTableCellDisposeRace.cxx`.
- Phát hiện: bản red docview đầu tiên (q261119-153709-3d65) **treo** thay vì fail. Đây là deadlock thật của mã chưa sửa:
  `getAccessibleAtPoint` giữ `m_aMutex` trong khi `getBounds()` của con (`OExternalLockGuard`) chờ SolarMutex, còn
  `dispose()` thì chờ `m_aMutex`. Đã huỷ job, thêm watchdog 20 s vào test (in "deadlock", `_Exit(1)`) để CI không treo.
  Liên quan đến vụ treo Windows của S0 (báo riêng cho S0).

## Test
- CppUnit: `hst-sd-slidesorter-a11y-dispose-race-test.patch` → `sd/qa/unit/a11y/HstSlideSorterDisposeRace.cxx` trong
  `CppunitTest_sd_a11y`. Luồng test giữ SolarMutex; luồng khác gọi `getAccessibleName`, `getAccessibleStateSet` của
  page object và `getAccessibleChildCount` của view; luồng test dispose view rồi nhả khoá; kỳ vọng `DisposedException`.
  Test tất định, không phụ thuộc thời điểm.
  - Red: **q261119-145031-d8c2** (116d377b): 3 test mới FAIL đúng assertion, 3 test upstream đạt.
  - Green: **q261119-145040-8e9c** (c0f07fbc): PASS. `build-queue.sh compare`: `CppunitTest_sd_a11y fail → pass (fixed)`.
- Docview: red **q261119-155520-063e** (52c1141b, nhánh phụ `fix/draw-a11y-crash-1.0.3-docview-red`), green tại tip
  **q261119-155928-e428** (6a654c46, prio 50 theo S0, gồm cả cell): PASS lúc 16:15; đã báo integrator. Green docview trước watchdog q261119-153713-34fb (f48d531b) đã PASS.
- Cell: red **q261119-154443-23b1** (cea017b9); green nằm trong q261119-155928-e428.
- `apply --check` fuzz 0 trên bản pristine (chuỗi 6 patch) (không patch nào khác trong series chạm các tệp này).
- Runtime Linux: `tests/runtime/check-draw-a11y-walk-terminate.py` (commit 4343b6dc).

## Kiểm chứng
- Gói RC + chỉ thay `libsdlo.so` bằng bản của job green (overlay `HSTOffice-overlay-commit-c0f07fbc17-sd`), bản sao
  hard-link riêng, cùng script: Draw **20/20 vòng** và Slides **12/12 vòng** không văng.
- Trước khi sửa: Draw văng 4/18 vòng (RC 1/6, deb008 1/4, 1.0.2 2/8), tức khoảng 22%. Xác suất 20 vòng liền không văng ở
  tỉ lệ đó dưới 1%.
- Lưu ý: RC có thêm patch đụng header vcl/svl so với nền của green, nên overlay chỉ là kiểm khói. Kiểm chứng cuối là gói
  Linux của RC sau khi tích hợp (integrator).

## Writer / Sheets / Slides (mục 4)
- Cùng script, train-009, mỗi ứng dụng 3 vòng: Writer 3/3, Sheets 3/3, Slides 3/3 không văng (duyệt 1013 / 3009 /
  851 nút).
- Slides dùng chung `AccessibleSlideSorter*`, nên có cùng race về lý thuyết; bản sửa phủ cả Slides.

## Treo Draw trên Windows HST5 (rc 9f2c, dump của ribbon-103)
- Đọc 4 dump full-memory ngoài console (Python minidump + export/IAT của DLL trong MSI 9f2c, quét chủ sở hữu
  CRITICAL_SECTION; không cần PDB). Cả 4 dump cùng một vòng khoá AB/BA, không liên quan trợ năng.
- Luồng bridge URP: `XSelectionSupplier::select` từ Python → ViewShellManager cập nhật shell stack (giữ `maMutex`,
  rec=2) → đổi ngữ cảnh sidebar → tạo panel → FloatingWindow → CreateFrame khác luồng của Windows:
  `ReleaseSolarMutex; SendMessageW; AcquireSolarMutex` (vclplug_winlo+0x9fa1), kẹt ở AcquireSolarMutex.
- Luồng UI: giữ SolarMutex, chạy slot SfxDispatcher của DrawViewShell → accessor ViewShellManager → chờ `maMutex`.
- OnMainThread=True không giúp vì select() vẫn chạy trên luồng bridge. Linux không treo vì không nhả SolarMutex khi tạo
  frame. Bản sửa doc-view/cell không phủ lỗi này.
- Sửa: `DrawController::select` gọi từ luồng khác được chuyển sang luồng chính (`vcl::solarthread::syncExecute`,
  cùng idiom sfx2 OnMainThread); select/getSelection khoá SolarMutex trước ThrowIfDisposed. Hook 4 dòng trong
  DrawController.cxx, logic ở header HST `sd/source/ui/inc/HstControllerMainThread.hxx`.
- Test `HstControllerSelectThread` (Draw và Impress, vì DrawController dùng chung): luồng phụ bỏ chọn, luồng chính
  bơm sự kiện, listener phải nhận thông báo trên luồng chính; watchdog 20 s.
- Calc/Writer: `ScTabViewObj::select`, `SwXTextView::select` chỉ giữ SolarMutex, không có mutex riêng giữ qua cập nhật
  shell/sidebar, nên không có vòng khoá này; không thêm hook (ghi lại lý do).
- Red 6673ceca → q261119-163249-270c FAIL đúng chỗ (Draw và Impress: "selection changed on the calling thread");
  green 33bd03a9 → q261119-163247-09c4 PASS.
- Runtime (ribbon-103, HST5, rc d2ae có 33bd03a9): chuỗi Draw giữ nguyên 13/13 dispatch qua bridge và 13/13
  OnMainThread, UI luôn phản hồi, đóng sạch (rc 9f2c chưa sửa: treo).

## Bàn giao
- Tip hiện tại 33bd03a9 (gồm 6a654c46). Green trước: q261119-155928-e428 (6a654c46) PASS, đã vào rc vòng 5.
- Red cell 23b1: FAIL assertion (:101). Red doc-view 3d65/063e: treo đúng deadlock (watchdog cũ nằm sau dispose()
  nên không bắn); đã sửa test: watchdog luồng riêng trước dispose(), tip 4f92f705, green f967 PASS / red e440 FAIL trong ~20 s.
- Walk-terminate trên gói rc Linux thật q261119-181920-85f9 (b1b273d7, có mọi bản sửa): Draw **20/20**, Slides **12/12**
  không văng. Kiểm khói thêm: deb 5888 + overlay f967: 20/20 và 12/12.
- Test doc-view: watchdog chuyển sang luồng riêng trước dispose(); red e440 kết thúc trong ~20 s với thông báo
  "deadlock", green f967 PASS; tip 4f92f705 đã giao integrator cho vòng ~20:00.

Status: DONE_WITH_CONCERNS
Summary: Crash Draw/AT-SPI (Linux) đã sửa, kiểm chứng trên gói rc thật (20/20 + 12/12); khoá trước khi kiểm cho
doc-view và table cell; deadlock Windows Draw (select từ luồng bridge) đã sửa ở DrawController, runtime HST5 13/13 + 13/13.
Concerns/Blockers: cần mở bug TDF upstream (TOCTOU ensureAlive, ViewShellManager/CreateFrame); test race slide
sorter và cell không có watchdog; nếu sau này có mutex riêng gây deadlock, CI sẽ treo; nên thêm cùng mẫu luồng riêng.
