# Lõi 1.0.4: RAM (F3, W2), hàm Sheets, a11y gtk3 (A4) — báo cáo (22/11/2026 15:40)

Nhánh `fix/core-ram-a11y-1.0.4` (đã push, chưa merge main), đỉnh `f30cc057`, tách từ origin/main `069e9191`.

## Kết quả ngắn
| Mục | Trạng thái | Ghi chú |
|---|---|---|
| F3: bảng băm địa chỉ mở cho pool | **Đã làm** | ketoan-50: RSS steady **−57 MiB (≈ −60 MB)**; heap của pool 115,9 → 60,7 MB |
| W2: nạp liblangtag trễ khi mở Writer | **Đã có trong 1.0.3**, không làm lại | `hst-editeng-autocorrect-language-without-liblangtag.patch` (d9cdc147) |
| TRUE/FALSE trong ngữ cảnh chữ | **Đã có trong 1.0.3** | `hst-sheets-excel-parity.patch` (ccacf4d1, 4a3571b9) |
| MROUND hai đối số khác dấu ra #NUM! | **Đã có trong 1.0.3** | cùng patch (ccacf4d1, efac22e5) |
| Mã lỗi #CALC! | **Đã có trong 1.0.3** | cùng patch (51f956f2) |
| A4: toạ độ a11y gtk3 lệch 27 px | **Đã sửa** | AT-SPI: offset 27 → 0; bản mô tả upstream ở cuối báo cáo (chưa gửi) |

## 1. Các mục 1.0.3 đã làm (kiểm bằng `git merge-base --is-ancestor <commit> v1.0.3`)
- **W2.** Commit d9cdc147 nằm trong v1.0.3, patch đứng ở dòng 507 của series.
  - Cách làm: hàm `HstIsPlainLanguageCode` trả lời cho mã ngôn ngữ thuần, nên AutoCorrect không còn gọi `LanguageTag::isValidBcp47`. Nhờ vậy liblangtag không bị nạp khi mở Writer.
  - Theo heaptrack ghi trong patch, Writer trống giảm 39,9 MB.
  - Test `CppunitTest_editeng_core` đạt ở job q261119-020309-212d và ở các train 1.0.3-003/004.
- **Ba mục hàm Sheets.** Các commit ccacf4d1, 51f956f2, efac22e5 và 4a3571b9 đều nằm trong v1.0.3.
  - Phạm vi: tài liệu dùng cú pháp Excel, tệp .xlsx/.xls, và .ods do HST lưu. Tệp .ods cũ không có dấu HST vẫn giữ kết quả số như trước.
  - Test: `CppunitTest_sc_hst_excel_parity` (gồm testCalcError và các ví dụ MROUND) và `CppunitTest_sc_mathematical_functions_test` (mround.fods).
  - Cả hai test đạt ở các job q261119-034917-5f75, q261119-084456-1092 và q261119-114325-4666, trên commit c507f80d (có trong v1.0.3).
- Lưu ý: checkout `/home/office` vẫn đang ở main 1.0.2. Mọi kiểm tra trên đều chạy với origin/main và tag v1.0.3.

## 2. F3 — `hst-svl-string-pool-open-addressing.patch`
- **Cách làm.** `svl::SharedStringPool::Impl` bỏ `std::unordered_map<StringWithHash, OUString>` và dùng `HstStringPoolTable` (tệp HST mới, `LicenseRef-HST-Proprietary`).
  - Bảng dò tuyến tính trên hai mảng phẳng: cặp con trỏ chuỗi/chuỗi hoa (16 B) và hash 32 bit (4 B).
  - Tải tối đa 4/5, mỗi lần tăng thêm một nửa. Chỉ số ô tính bằng trộn Fibonacci rồi nhân-dịch về `[0, capacity)`.
  - Sau purge, các phần tử được dời lại về đúng chuỗi dò trong một lượt, bắt đầu từ một ô vốn trống trước khi purge. Thuật toán này đã được mô phỏng Python qua 300 lượt ngẫu nhiên, có cả trường hợp va chạm hash nặng, và đều đúng.
- **Không đổi hành vi.**
  - `intern` vẫn trả cùng `rtl_uString` cho các chuỗi bằng nhau và dùng chung chuỗi hoa.
  - Số tham chiếu pool giữ trên mỗi chuỗi giữ nguyên (chuỗi tự là chữ hoa thì 2 tham chiếu).
  - `purge` theo đúng hai lượt như cũ.
  - Giao diện công khai và layout `SharedStringPool` (pimpl) không đổi, nên không ảnh hưởng ABI với sc.
- **Móc vào tệp gốc:** `sharedstringpool.cxx` và `Library_svl.mk`. Test mới gồm `CppunitTest_svl_hst_string_pool` và một dòng trong `Module_svl.mk`.

### Số đo F3
**(a) Heap của riêng pool, đo trong tiến trình test** (`testMemoryPerEntry`, glibc `mallinfo2`, uordblks + hblkhd).
- Số entry: 1.924.229, bằng số entry của pool khi mở ketoan-50.
- Các chuỗi được tạo sẵn trước khi đo và đều tự là chữ hoa, nên phần heap tăng thêm chỉ là cấu trúc của pool.
- Hai bản build cùng một cây trên khe vm103. Bản mốc dùng nhánh tạm `test/string-pool-baseline-1.0.4`: chỉ thêm test, giữ pool cũ.

| Bản | Heap pool | B/entry |
|---|---|---|
| Pool cũ (unordered_map), job q261122-150023-5d84 | 115,9 MB | 60,2 |
| Pool mới, job q261122-150020-3c4f | 60,7 MB | 31,5 |

**(b) RSS steady khi mở tệp thật** `xlsx-ketoan-50mb.xlsx` (bản sao từ `ram-gap-fable/runs/ketoan-trim/`).
- Cách dựng hai bản cài:
  - Gốc chung là gói `HSTOffice_1.0.3_Linux_x86-64.deb` (bản phát hành, linux-main).
  - Bản mốc phủ overlay của job 5d84, bản sửa phủ overlay của job 3c4f. Cả hai cùng module svl+vcl+sc, cùng cây build.
  - Giữa hai bản chỉ khác `libmergedlo.so` (chứa svl) và `libvclplug_gtk3lo.so`, đã kiểm bằng `cmp`.
- Cách đo:
  - Theo đúng phương pháp đo RAM ngày 19/11: Xvfb riêng, VCL gen, profile mới, nạp qua UNO, giữ 20 giây.
  - Chờ tiến trình rảnh (4 lần 5 giây liên tiếp, mỗi lần dưới 10 tick CPU), rồi đọc `/proc/PID/status`.
  - Chạy xen kẽ base/fix, mỗi bản 3 lượt.
  - Script: `/data/hst-agents/core-ram-a11y-104/tools/measure.sh`; kết quả: `/data/hst-agents/core-ram-a11y-104/runs/ketoan-{base,fix}-{1,2,3}/snap.txt`.

| Bản | VmRSS (MiB) 3 lượt | TB | RssAnon TB | Thời gian nạp TB |
|---|---|---|---|---|
| base | 740,8 / 747,7 / 747,3 | 745,3 | 580,5 | 45,0 s |
| fix | 693,4 / 687,1 / 684,0 | 688,2 | 523,5 | 44,7 s |

- **Diễn giải:**
  - Giảm 57 MiB RSS (≈ 60 MB), khớp với số heap ở (a) (−55 MB) và nằm trong ước 55–65 MB.
  - Thời gian nạp không chậm đi; chênh lệch nằm trong mức dao động giữa các lượt.
  - Mức nền 745 MiB thấp hơn con số 918 MB đo ngày 19/11 vì 1.0.3 đã có bản sửa SST (F1).
  - Chưa đo WS trên Windows (HST4). Chỉ cần một gói đầy đủ, nên việc này để cho lượt build chung của S0.

### Test F3 (hàng đợi Linux, `--no-package`)
- Job q261122-152051-9e62 (nhánh, f30cc057): đạt cả `CppunitTest_svl_hst_string_pool`, `CppunitTest_svl_qa_cppunit` (test pool gốc của upstream) và `CppunitTest_sc_ucalc` (có purge pool).
- So với mốc: `build-queue.sh compare q261122-152053-b211 q261122-152051-9e62` không có REGRESSION.
  - Trên pool cũ, mọi test hành vi mới đều đạt, chỉ `testMemoryPerEntry` trượt (60,2 B so với ngưỡng 40). Điều này cho thấy hành vi hai bản như nhau.

## 3. A4 — `hst-gtk3-frame-content-position.patch`
- **Nguyên nhân.** `SalFrameGeometry` của GtkSalFrame được hiểu là vùng nội dung VCL, tức event box nằm dưới thanh menu:
  - kích thước lấy từ drawing area;
  - `UpdateGeometryFromEvent` lấy vị trí từ sự kiện chuột so với event box.
  - Riêng `signalConfigure` lại ghi vị trí của toplevel, cao hơn nội dung đúng bằng chiều cao thanh menu (27 px).
  - Vì vậy `OutputToAbsoluteScreenPixel` (dùng cho extents a11y, popup tọa độ tuyệt đối, `SetPointerPos`) bị lệch cho tới khi có sự kiện chuột đầu tiên. Người dùng chỉ dùng bàn phím thì lệch mãi.
  - Thêm nữa, HST dựng thanh menu trên idle, sau khi cửa sổ đã hiện, nên nội dung dịch chuyển mà không có configure event nào.
- **Sửa** (chỉ trong gtkframe.cxx/.hxx, không cần sửa gtksalmenu.cxx):
  - `signalConfigure` cộng thêm offset của event box trong GtkWindow (lấy bằng `gtk_widget_translate_coordinates`; bằng 0 khi không có thanh menu).
  - Top decoration tính cả thanh menu, nên "vị trí − decoration" vẫn là mép khung cửa sổ.
  - `DrawingAreaResized` cập nhật lại khi offset đổi (thanh menu hiện/ẩn, toàn màn hình) và gửi `SalEvent::Move`.
  - `SetScreen` trừ offset trước `gtk_window_move`.
  - Trạng thái cửa sổ vẫn dùng `gtk_window_get_position`, nên vị trí lưu/khôi phục không đổi.
- **Kiểm bằng AT-SPI:** chạy `tests/runtime/check-gtk3-a11y-offset.py` (tệp mới, làm lại từ `probe-offset.py`), so y của root pane với y của container GTK chứa nó.

| Bản | Start Center | Writer bật thanh menu (.uno:Menubar) | Writer tắt lại |
|---|---|---|---|
| 1.0.3 gốc | root 25 / container 52 → **lệch 27** | root 0 / container 27 → **lệch 27** | 0 |
| 1.0.3 + overlay sửa | 52 / 52 → 0 | 27 / 27 → 0 | 0 |
- Kết quả: 1.0.3 gốc trượt 4/8 kiểm; bản sửa đạt 8/8.
- Cách chạy lại:
  1. Dựng một Xvfb, ví dụ `Xvfb :463 -screen 0 1366x768x24`.
  2. Chạy `python3 tests/runtime/check-gtk3-a11y-offset.py --instdir <opt/hst-office1.0> --display :463`. Khi chạy bằng root, script tự chuyển sang hstbuild và dbus-run-session.
- **Hồi quy** trên cùng bản sửa:
  - `check-start-center-top-border.py` đạt (top inset 0, có dải thẻ tài liệu).
  - `check-gtk-menubar-lazy-build.py` đạt 7/7.
  - Build vcl và gtk3 sạch trong job q261122-142820-de40.
- Patch áp được ở fuzz 0 trên trạng thái series, và cũng áp được lên `gtkframe.cxx` gốc của 26.8.3.1.

## Commit (một mục một commit; thêm 3 commit sửa test)
- 3c41fe73 perf(svl): pool mở địa chỉ (F3).
- 6b600034 fix(a11y): toạ độ gtk3 (A4).
- 87ed151b, 4349a3e7, f30cc057: chỉ sửa test của F3 (lỗi biên dịch về kiểu const/OUStringConcat; dữ liệu va chạm hash chọn nhầm vùng ký tự có chữ hoa).
  - Không gộp được vào commit F3 vì force-push bị chặn. S0 có thể squash khi gộp vào rc/1.0.4.

## Ghi chú vận hành
- Không build gói, chỉ dùng `build-queue.sh submit --no-package --modules … --test …`. Theo yêu cầu của S0 lúc 14:24, không làm thêm việc ngoài phạm vi đã giao.
- Đã dừng Xvfb :463 do tôi khởi động. Không còn tiến trình soffice nào của tôi.
- Còn để lại, chờ dọn (xem câu hỏi):
  - nhánh remote `test/string-pool-baseline-1.0.4` (chỉ dùng để đo, KHÔNG gộp);
  - thư mục `/data/hst-agents/core-ram-a11y-104` (hai bản cài thử khoảng 1,6 GB, cùng runs/ và out-*/ làm bằng chứng).

## Phát hiện thêm (ghi lại, không tự làm)
- Có 1 lần trong 4 lượt chạy `check-start-center-top-border.py` trên bản overlay sửa in ra backtrace, nhưng test vẫn PASS. 3 lượt sau không lặp lại; trên bản gốc 0/2.
  - Nghi do overlay trộn 31 thư viện build trên khe vào gói phát hành.
  - Nên chạy lại kiểm này trên gói của lượt build chung rc/1.0.4.
- Quan sát thêm từ mã: lỗi gốc cũng làm popup VCL định vị theo toạ độ tuyệt đối, và `SetPointerPos`, lệch 27 px cho tới khi có sự kiện chuột. Bản sửa chữa luôn phần này. Chưa có kiểm GUI riêng cho popup.

## Bản mô tả gửi upstream (chỉ soạn, KHÔNG gửi)
**Tiêu đề:** gtk3: frame position from configure events ignores the native menu bar, so accessible objects are reported one menu bar height too high

**Bugzilla (component: LibreOffice / UI, VCL gtk3; keywords: accessibility):**
With the GTK3 VCL plugin and a window that shows the native menu bar (e.g. Start Center, or a Writer document with the standard menu), every VCL accessible object reports a screen position one menu bar height (27 px here) above where it is drawn. Steps: start `SAL_USE_VCLPLUGIN=gtk3 soffice` with the AT-SPI bridge, do not move the mouse over the window, query with Accerciser/pyatspi the extents of the "root pane" of the frame and of its parent GTK container. Actual: root pane y = 25, container y = 52 (menu bar 25..52). Expected: equal. Seen on 26.8.3.1; related to tdf#160837 / tdf#159369 (offset disappears without the native menu bar). Orca flat review, magnifiers following focus and AT-SPI test drivers point above the objects; keyboard-only users never trigger the mouse event that corrects it.

**Commit message (Gerrit):**
```
gtk3: keep the frame position at the VCL content below the native menu bar

The frame geometry describes the VCL content: its size comes from the
drawing area and UpdateGeometryFromEvent derives its position from
mouse events relative to the event box, which sits below the native
menu bar. signalConfigure however stored the toplevel's position from
the configure event, which is above the content by the menu bar
height. Window::OutputToAbsoluteScreenPixel adds that position, so
accessible extents, absolutely positioned popups and SetPointerPos
were off by the menu bar height until the next mouse event over the
window; the menu bar can also appear or disappear (.uno:Menubar, full
screen) without a configure event.

Add the event box's offset inside the GtkWindow to the configure
position, count the menu bar into the top decoration (position minus
top decoration stays the frame's top, as GetWindowExtentsAbsolute and
embedded frames expect), update both when the drawing area is
allocated with a different offset, and subtract the offset again in
SetScreen before gtk_window_move. Window state keeps using
gtk_window_get_position, so saved positions are unchanged. On Wayland
the configure position is 0 and the offset equals what mouse events
already yield.
```
**Diff:** the same hunks as the vcl part of `patches/libreoffice/hst-gtk3-frame-content-position.patch` (they apply unchanged on 26.8.3.1, offsets of 10–111 lines). A diff against the pristine 26.8.3.1 tree: `/home/office/plans/reports/assets/gtk3-frame-content-position-upstream-26.8.3.1.diff`. Before sending, rebase it on upstream master and remove the "HST Office" comments.

## Câu hỏi còn mở
1. Có xoá nhánh remote `test/string-pool-baseline-1.0.4` và thư mục `/data/hst-agents/core-ram-a11y-104` không? Tôi để lại vì chúng là bằng chứng số đo, và việc xoá nhánh remote cần S0 đồng ý.
2. Ai gửi bản mô tả lên upstream (Bugzilla/Gerrit), và gửi bằng danh nghĩa nào?
3. S0 có muốn squash 3 commit sửa test vào commit F3 khi gộp vào rc/1.0.4 không?
