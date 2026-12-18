# Báo cáo: ribbon đứng yên khi chuyển thẻ tài liệu (1.0.5)

Cập nhật ngày 03/12/2026, 19:40 (Asia/Saigon). Nhánh `fix/ribbon-stable-tab-switch-1.0.5` đã đẩy lên origin, commit cuối e15db8de. Chưa merge, không đẩy main, không đổi VERSION. Patch `patches/libreoffice/hst-ribbon-stable-tab-switch.patch` (lượt 1–2) và ba patch mới của lượt 3 nằm cuối `series`. Thiết kế: [fullstack-261202-1430-ribbon-stable-tab-switch-design.md](fullstack-261202-1430-ribbon-stable-tab-switch-design.md).

Bản build cuối (lượt 3):

- Linux `q261203-164936-622f` (commit f6e87c7f, đủ ba bản sửa).
- Windows `q261203-172552-8c86` (commit f6e87c7f). Bản này build sạch, nhưng các số đo Windows ở dưới lấy từ `q261203-154304-6179` (commit 2d363a5d). Commit 2d363a5d đã có hai bản sửa MSAA và cửa sổ "+"; các commit sau chỉ thêm bản sửa khôi phục (mã chung, đo trên Linux) và kiểm thử.
- Sau commit f6e87c7f chỉ còn e15db8de, gồm thay đổi kiểm thử và mô tả patch, không đổi mã.

Bản build cuối của lượt 1–2: Linux `q261203-101201-d5e0`, Windows `q261203-100106-9c36`.

## Lượt 3 (03/12, chiều): sửa ba lỗi có sẵn

Chủ dự án đã duyệt sửa ba lỗi có sẵn trong 1.0.5 (câu hỏi 1–3 của lượt trước). Cả ba bản sửa nằm trên cùng nhánh, mỗi lỗi một patch mới ở cuối `series`. Không patch cũ nào bị sửa.

| Lỗi | Patch | Commit |
|---|---|---|
| MSAA/AT-SPI báo sai thẻ ribbon của cửa sổ vừa hiện | `hst-ribbon-tab-accessible-selection.patch` | 30a4b80a → 2d363a5d (bản cuối) |
| Cửa sổ của thẻ "+" không phóng to (lệch ~10 px) trên Windows | `hst-plus-tab-window-geometry.patch` | 34592f2a |
| Tài liệu tạo sau cùng không được khôi phục | `hst-autorecovery-deferred-registration.patch` | 43c9687f, f6e87c7f |

Các commit kiểm thử đi kèm: d6137ac7 (Linux nghe sự kiện chọn thẻ qua AT-SPI), 2d363a5d (Windows kiểm cửa sổ "+" có phóng to không), 5bcb8011 (kiểm thử khôi phục chờ AutoSave lưu đủ). Commit 5bcb8011 cũng chứa một cách sửa khôi phục đầu tiên (đăng ký tài liệu khi có view); cách này sai hướng và đã được thay ở 43c9687f (xem mục lỗi 2).

**Máy Windows: dùng HST5 thay HST3.** Trên HST3, cửa sổ "Book1 - Excel" của chủ dự án đang mở. Theo chỉ đạo, tôi không đụng vào cửa sổ đó và chuyển toàn bộ việc Windows sang HST5 (1920×1080, đo ở 100 % và 125 %, trả về 100 % trong `finally`; nhật ký xác nhận "restored (1920, 1080) 100"). Mỗi đợt giữ khóa bằng `console_lock.py run hst5 fullstack-ribbon-stable` (khóa console và khóa desktop của hst-office-ba). Không dùng HST1 hay HST4.

### Lỗi 1: trình đọc màn hình đọc sai thẻ ribbon của cửa sổ vừa hiện

- **Nguyên nhân, đã chứng minh bằng trace trước khi sửa.**
  - Thẻ ribbon của cửa sổ thẻ đang ẩn được đặt bằng `TabControl::SetCurPageId`. Hàm này không phát TabpageActivate/TabpageDeactivate, nên `VCLXAccessibleTabControl` không đổi trạng thái SELECTED.
  - Bản sửa đầu (30a4b80a) dựa vào sự kiện WindowShow của trang. Trace trên bản Linux có ghi log (sự kiện con của tab control, `SetSelected`, `SetCurPageId`) cho thấy cách này không đủ. Sau khi ribbon của B được đặt lúc B còn ẩn, accessible của B chỉ nhận các sự kiện không có dữ liệu cửa sổ, kể cả khi B hiện lại.
  - Lý do: `Window::Show(false)` của một frame bật `mbSuppressAccessibilityEvents`. `Show(true)` chỉ tắt cờ này sau khi đã làm các cửa sổ con hiện thật, nên sự kiện WindowShow của trang không đến được accessible nào. Ribbon đang hiện thì vẫn nhận sự kiện bình thường.
  - MSAA (cầu Windows) giữ trạng thái theo sự kiện, nên đọc ra thẻ cũ. AT-SPI hỏi trạng thái mỗi lần đọc, nên đọc đúng nhưng không được báo khi thẻ đổi.
- **Bản sửa (2d363a5d).** `TabControl::ImplChangeTabPage` là nơi mọi lần đổi trang hiện tại đều đi qua (cả `SetCurPageId` lẫn `SelectTabPage`). Hàm này giờ gọi accessible hiện có của control (nếu có) để đặt trạng thái SELECTED của mọi trang theo trang hiện tại, dù cửa sổ đang hiện hay ẩn. `SetSelected` chỉ báo khi có thay đổi, nên khi người dùng tự chọn thẻ thì sự kiện vẫn chỉ báo một lần. Bản sửa không phát TabpageActivate, vì backstage của sfx2 nghe sự kiện đó.
- **Không có CppUnit test.** `TabPage` không được export khỏi thư viện gộp, nên CppUnit test không link được (job `q261203-135826-276c` lỗi link). Hai kiểm tra GUI dưới đây thay thế.
- **Trước và sau:**

| Kiểm tra | 1.0.4 / trước | Bản sửa |
|---|---|---|
| Linux AT-SPI: chuyển thẻ có báo "Trang đầu" được chọn không | FAIL, không có sự kiện nào (vẫn nghe được 8 sự kiện focus) | PASS: ("Trang đầu", 1), ("Chèn", 0) |
| Linux AT-SPI: đối chứng, bấm thẻ "Chèn" | PASS | PASS |
| Windows HST5 MSAA, lần chuyển đầu, 100 % | FAIL: báo "Trang đầu" trong khi màn hình hiện "Chèn" | PASS, 16/16 lần đọc đúng thẻ |
| Windows HST5 MSAA, lần chuyển đầu, 125 % | FAIL (như trên) | PASS, 16/16 |
| Windows HST5 MSAA, nút "+" | lượt trước FAIL ("Tệp tin") | PASS ở 100 % và 125 % ("Chèn") |

  Bản Windows dùng để đo là `q261203-154304-6179` (commit 2d363a5d). Bản Linux là `q261203-154300-6459` (cũng 2d363a5d). Kiểm tra Linux đầy đủ trên bản này: 106 mục, chỉ FAIL 16 mục "≤ 50 ms" đã hoãn sang 1.0.6.

### Lỗi 3: cửa sổ của thẻ "+" không phóng to trên Windows

- **Nguyên nhân, đã chứng minh bằng trace trước khi sửa.** Tôi dùng một bản Windows có ghi log (mọi lần `WinSalFrame::SetWindowState` và `ShowWindow`, kèm IsZoomed, showCmd và hình chữ nhật cửa sổ), chạy trên HST5. Kết quả:
  1. Cửa sổ "+" nhận hình học của thẻ gốc (đang phóng to) và hiện ra đúng dạng phóng to: zoomed=1, (-8,-8,1928,1040).
  2. Ngay sau đó (16 ms), một `SetWindowState` dạng Normal áp cấu hình cửa sổ đã lưu của module Writer (`ooSetupFactoryWindowAttributes` = "12,35,1920,1009;1") lên cửa sổ đang hiện. Lệnh này do `PersistentWindowState` gọi khi tài liệu gắn vào frame (COMPONENT_ATTACHED). Thẻ "+" hiện cửa sổ trước khi tài liệu gắn vào, nên lệnh đến sau.
  3. Kết quả là cửa sổ thành dạng Normal ở (4,4,1940,1052). Vùng làm việc là (0,0,1920,1032), nên thanh trạng thái bị che.
  4. Phần lệch 10 px là một lỗi thứ hai. Với cửa sổ đang phóng to, `SetWindowState` đặt vị trí Normal bằng `SetWindowPlacement`, tính theo tọa độ vùng làm việc. Nhưng hàm trừ gốc của vùng làm việc *đã nới thêm 10 px* (phần nới chỉ dùng để kiểm tra cửa sổ có nằm trong màn hình), nên cửa sổ dịch phải và xuống 10 px. Lệch này không do viền DWM hay bóng đổ.
- **Bản sửa (34592f2a).**
  - `PersistentWindowState` không áp cấu hình đã lưu lên cửa sổ đã hiện, giống quy tắc sẵn có của `LoadEnv::impl_applyPersistentWindowState`.
  - `WinSalFrame::SetWindowState` tính vị trí Normal theo đúng gốc vùng làm việc.
- **Trước và sau (HST5, 1920×1080):**

| | Trước | Sau |
|---|---|---|
| 100 %, cửa sổ "+" | IsZoomed False, showCmd 1, (4,4,1940,1052); vùng làm việc (0,0,1920,1032) | IsZoomed True, showCmd 3, (-8,-8,1928,1040), phủ hết vùng làm việc |
| 125 %, cửa sổ "+" | IsZoomed False, (2,2,1940,1040) | IsZoomed True, showCmd 3, (-9,-9,1929,1029); vùng làm việc (0,0,1920,1020) |
| Mục kiểm tra mới "the new tab window is maximized ... covers the work area" | (chưa có) | PASS ở 100 % và 125 % |

  Ảnh: [trước 100 %](assets/ribbon-stable-tab-switch/windows-100-plus-window-before.png), [sau 100 %](assets/ribbon-stable-tab-switch/windows-100-plus-window-after.png), [trước 125 %](assets/ribbon-stable-tab-switch/windows-125-plus-window-before.png), [sau 125 %](assets/ribbon-stable-tab-switch/windows-125-plus-window-after.png). Số "trước" đo trên bản chỉ có trace, chưa có bản sửa. Mốc 1.0.5-beta.1 trong Program Files cho cùng kết quả (4,4,1940,1052) ở 100 % và (2,2,1940,1040) ở 125 %.

### Lỗi 2: tài liệu tạo sau cùng không được khôi phục

- **Triệu chứng.** Ở các lượt lỗi, những tài liệu không được khôi phục cũng **không có bản sao** trong thư mục backup lúc tiến trình bị giết. Thư mục backup được chép lại ngay sau SIGKILL để kiểm. Khôi phục đã trả về đúng và đủ những gì AutoSave đã lưu. Vậy lỗi nằm ở chỗ AutoSave không bao giờ lưu các tài liệu đó, không phải ở bước khôi phục.
- **Nguyên nhân, đã chứng minh trước khi sửa.** Lỗi nằm trong module phục hồi chung (`framework/source/services/autorecovery.cxx`), không nằm ở ribbon. Bản sửa nhỏ nên tôi sửa luôn.
  1. *Dòng thời gian của các lượt lỗi.* Kiểm thử được chạy thêm bộ ghi: sự kiện tài liệu, nội dung thư mục backup, và trạng thái "đã sửa" kèm thời gian bẩn của từng tài liệu, mỗi 0,5 giây. Lượt lỗi `c-deb104-4` (1.0.4):
     - Tài liệu 2, 3, 4 bẩn 100–125 giây cho tới lúc crash nhưng không có bản sao nào.
     - Trong lúc đó AutoSave **lưu tài liệu 1 lần thứ hai** (giây 69,7). Như vậy một lượt lưu đã chạy mà bỏ qua 2–4: AutoSave không biết đến chúng.
     - Sự kiện OnNew của 2–4 đến trong vài giây quanh lúc AutoSave lưu tài liệu 1 lần đầu.
     - Lượt lỗi `deba11y-8` (bản có patch ribbon) cho cùng hình ảnh. Ở các lượt PASS, không có lượt lưu nào chạy khi OnNew đến.
  2. *Mã nguồn.*
     - AutoRecovery chỉ ghi nhận một tài liệu khi nhận OnNew hoặc OnLoad. sfx2 gửi các sự kiện này qua một idle (`SfxEventAsyncer_Impl`).
     - `implts_saveDocs` giữ danh sách tài liệu suốt một lượt lưu (`CacheLockGuard`, `LOCK_FOR_CACHE_USE`).
     - `implts_registerDocument` cần thêm phần tử vào danh sách (`LOCK_FOR_CACHE_ADD_REMOVE`), nên `CacheLockGuard::lock` ném `RuntimeException` khi danh sách đang được dùng.
     - Lần ghi nhận duy nhất của tài liệu bị mất theo ngoại lệ đó. Từ đó AutoSave không bao giờ lưu tài liệu này.
  3. *gdb.* Gắn gdb vào kiểm thử chạy trên 1.0.4 cho thấy cả 12/12 lần `Application::Reschedule` trong lượt đó đều nằm bên trong `SfxBaseModel::storeToRecoveryFile`. Lời gọi đến từ thanh tiến trình của bộ xuất XML, dưới timer của AutoRecovery. Nghĩa là trong lúc lưu, văn phòng chạy một vòng sự kiện lồng, và idle OnNew có thể chạy đúng lúc danh sách đang bị khóa.
  4. *Vì sao thường là "bảng tính tạo sau cùng".* Các tài liệu mở sau cùng là những tài liệu có OnNew đến muộn nhất. OnNew đến 27–45 giây sau tài liệu, vì idle phải chờ văn phòng mở xong các tài liệu tiếp theo. Timer của AutoSave có độ ưu tiên cao hơn idle, nên khi cả hai cùng sẵn sàng thì lượt lưu chạy trước, rồi OnNew được giao bên trong lượt lưu đó.
- **Bản sửa (43c9687f, f6e87c7f).** Khi danh sách đang được dùng, tài liệu được giữ lại (tham chiếu yếu) và được ghi nhận bằng một timer 200 ms sau khi lượt lưu kết thúc. Nếu lúc đó lại có một lượt lưu khác đang chạy thì nó chờ tiếp. Tài liệu đã đóng trong lúc chờ thì được bỏ qua.
- **Cách sửa đầu tiên bị thay.** Ban đầu (5bcb8011) tôi cho rằng chỉ do OnNew đến muộn, nên ghi nhận tài liệu mới ngay khi có view. Dòng thời gian của lượt lỗi `c-deb104-4` bác bỏ giả thuyết đó: OnNew của các tài liệu bị mất đã đến từ lâu trước lúc crash. Tôi đã bỏ cách đó ở 43c9687f.
- **Sửa kiểm thử.**
  - Kiểm thử cũ chờ cố định 75 + 10 giây. Lời gọi `vnd.sun.star.autorecovery:/doAutoSave` trong đó không làm gì cả: `implst_classifyJob` không biết lệnh này nên trả về "không có việc".
  - Kiểm thử mới chờ tối đa 4 phút cho đến khi **mọi tài liệu có bản sao chứa nội dung vừa sửa** (đọc `content.xml` trong bản sao). Nếu quá thời gian thì FAIL, nên lỗi "không bao giờ lưu" của sản phẩm vẫn bị bắt.
  - Chỉ kiểm "có bản sao" là không đủ. Tài liệu mới đã ở trạng thái "đã sửa" ngay khi mở, nên bản sao đầu được tạo trước khi kiểm thử sửa nội dung. Một lượt thử với cách chờ đó đã khôi phục ra tài liệu rỗng.
- **Kết quả, kịch bản nhiều lượt xen kẽ 1.0.4 / bản sửa:** bản Linux cuối `q261203-164936-622f` (commit f6e87c7f, có đủ ba bản sửa) đặt cạnh 1.0.4. Chạy 15 lượt mỗi bản, xen kẽ trên ba màn hình Xvfb chạy song song (máy build có tải 10–12), bằng kiểm thử mới.

| | 1.0.4 | Bản sửa |
|---|---|---|
| Lượt PASS hết | 12/15 | 15/15 |
| AutoSave không bao giờ lưu tài liệu (sau 4 phút) | 3/15: "Không tên 4" (1 lượt) và "Không tên 3, 4" (2 lượt), tức đúng các bảng tính tạo sau cùng | 0/15 |
| Thời gian từ lúc sửa đến khi mọi bản sao có nội dung mới | 17–30 s ở các lượt PASS | 27–31 s (một lượt 71 s) |

  Với kiểm thử cũ (chờ cố định) trước khi sửa: 1.0.4 lỗi 2/38 lượt, các bản có patch ribbon lỗi 2/28 lượt. Bản có ghi log ở nhánh chỉ dùng để chẩn đoán chạy 12 lượt không lỗi, nhưng trong 12 lượt đó không có lần ghi nhận nào phải chờ. Tình huống chạy đua này hiếm, nên bằng chứng chính là bảng trên: 3/15 lượt lỗi ở 1.0.4 so với 0/15 ở bản sửa, cùng chuỗi nguyên nhân 1–4.

## Kết luận ngắn (lượt 1–2)

Từ mục này trở xuống là kết quả của lượt 1–2. Những chỗ nói MSAA FAIL, cửa sổ "+" lệch, lỗi khôi phục, hoặc "xem câu hỏi 1–3" đã được thay bằng kết quả của lượt 3 ở trên.


- **Nguyên nhân đã đo** (không đổi so với báo cáo trước). Ribbon không bị dựng lại khi chuyển thẻ. Người dùng thấy "nháy" vì ba lý do:
  - Mỗi thẻ có cửa sổ và ribbon riêng, nên thẻ ribbon đang chọn nhảy theo tài liệu.
  - Trên Linux, cửa sổ mới chỉ được vẽ sau khi kích hoạt frame xong.
  - Trên Windows, cửa sổ thẻ đang ẩn chưa có sidebar; sidebar chỉ xuất hiện khi frame được kích hoạt.
- **Bản sửa.**
  - Cửa sổ nhớ thẻ ribbon của từng ứng dụng và đặt sẵn thẻ đó khi cửa sổ thẻ mới còn ẩn. Áp dụng khi chuyển thẻ, đóng thẻ, kéo thẻ ra, thả thẻ vào cửa sổ khác, và (mới trong lượt này) khi tạo thẻ bằng nút "+".
  - Linux: thẻ mới được vẽ trước, rồi mới kích hoạt frame.
  - Windows: frame được kích hoạt khi cửa sổ còn bị che, rồi bỏ che ngay sau khi layout và vẽ xong.
- **Đạt, theo các quyết định chủ dự án đã duyệt:**
  - Linux: giữ thẻ ribbon 64/64 lần chuyển; nút Đậm 8/8 mỗi lượt; 0 khung trung gian; ảnh đầu tiên ở 51–182 ms.
  - Windows HST3 ở 100 % và 125 %, nền sáng và nền tối: giữ thẻ ribbon (ảnh chụp xác nhận cả lần chuyển đầu); 0 khung trung gian ở Writer trong các lượt cuối; tốc độ ngang 1.0.4 (ảnh đầu tiên ở 175–263 ms với nền sáng, 256–382 ms với nền tối).
  - Nút "+": thẻ mới nhận thẻ ribbon đang chọn của ứng dụng, trên cả Linux và Windows.
- **Chưa đạt:** mốc ≤ 50 ms. Theo quyết định của chủ dự án, việc này để sang 1.0.6 (xem mục Kế hoạch 1.0.6).
- **Lỗi 'before the crash' của kiểm thử khôi phục** không do patch này. 1.0.4 cũng lỗi y như vậy. Nguyên nhân là kiểm thử đếm cửa sổ đúng lúc danh sách cửa sổ còn đang thay đổi. Kiểm thử đã được sửa để chờ (xem mục Kiểm thử khôi phục).

## Nút "+" nhận thẻ ribbon đang chọn

- **Cách làm.** Khi bấm "+", cửa sổ ghi lại thẻ ribbon đang hiện của ứng dụng đó. Khi tài liệu mới vào cửa sổ và là thẻ đang hiện, thẻ ribbon đã nhớ được đặt ngay khi ribbon của tài liệu mới có mặt.
- **Lỗi của bản build đầu.** Bản đầu (d54d9db4) chỉ đặt thẻ một lần, nên chưa đạt: thẻ mới vẫn hiện "Trang đầu". Dò bằng gdb cho thấy ribbon của tài liệu mới được dựng hai lần, một lần khi tải và một lần cho tài liệu đã tải xong, và lần dựng sau chọn lại thẻ đầu. Bản sửa (17f3e0e8) đặt lại thẻ đã nhớ nếu cần, trong 2 giây sau khi ribbon đầu tiên có mặt.
- **Kết quả.**
  - Linux: PASS ở cả bốn lượt (sáng/tối, 100/125 %). Thẻ mới "Không tên 1" nằm trong cùng cửa sổ và hiện "Chèn". Ảnh: [sáng 100 %](assets/ribbon-stable-tab-switch/linux-light-100-writer-plus-new-tab.png), [tối 125 %](assets/ribbon-stable-tab-switch/linux-dark-125-writer-plus-new-tab.png).
  - Windows HST3: thẻ mới vào cùng cửa sổ (PASS ở cả bốn lượt, sáng/tối, 100/125 %). Ảnh cho thấy ribbon hiện "Chèn": [sáng 100 %](assets/ribbon-stable-tab-switch/windows-light-100-plus-new-tab.png), [sáng 125 %](assets/ribbon-stable-tab-switch/windows-light-125-plus-new-tab.png), [tối 125 %](assets/ribbon-stable-tab-switch/windows-dark-125-plus-new-tab.png). Riêng MSAA báo thẻ được chọn là "Tệp tin", kể cả khi đọc lại sau 2 giây, nên mục MSAA của kiểm tra này FAIL dù ảnh đúng. Tôi coi ảnh là bằng chứng (xem câu hỏi 1).
- **Quan sát phụ trên Windows.** Cửa sổ của thẻ mới tạo bằng "+" không còn phóng to hết màn hình mà lệch khoảng 10 px; thanh trạng thái bị thanh tác vụ che một phần. Bản 1.0.5-beta.1 trong Program Files của HST3 (không có patch này) cũng như vậy, và thẻ mới ở đó hiện "Trang đầu" ([ảnh](assets/ribbon-stable-tab-switch/windows-base-light-100-plus-new-tab.png)). Vậy lỗi lệch cửa sổ có từ trước, không do patch (xem câu hỏi 3).

## Số đo trước và sau

Hai tài liệu Writer 50 trang trong một cửa sổ HST Writer, mở như từ trình quản lý tệp. Mỗi lượt có 8 lần chuyển để đọc trạng thái và 8 lần chuyển để đo thời gian, bằng Ctrl+Alt+. và Ctrl+Alt+, xen kẽ. "Ảnh đầu tiên" là khung hình đầu tiên khác ảnh trước, tính từ lúc nhấn phím. "Khung trung gian" là khung hình không phải ảnh trước cũng không phải ảnh sau, ở dải ribbon và dải thẻ, hoặc ở vùng tài liệu.

| Chỉ số | 1.0.4 Linux | Bản cuối Linux (4 lượt) | 1.0.4 Windows HST5 | Bản cuối Windows HST3 |
|---|---|---|---|---|
| Lần dựng ribbon mỗi lần chuyển | 0 | 0 | không đo | không đo |
| Giữ thẻ ribbon đang chọn | 0/8 | 64/64 | 0/8 | 15/16 theo MSAA; 16/16 theo ảnh |
| Nút Đậm theo tài liệu mới | 8/8 | 8/8 mỗi lượt | 8/8 | 8/8 |
| Ảnh đầu tiên (ms) | 184–978, trung vị 232 | 51–182, trung vị 61–103 | 215–271 | sáng 100 %: 187–263; sáng 125 %: 175–244; tối 125 %: 290–382; tối 100 %: 256–349 |
| Lần chuyển có khung trung gian (Writer) | 0/16 | 0/64 | 4/16 | 0/16 ở mỗi lượt cuối (xem ghi chú) |

Ghi chú đo:

- Linux (gtk3, Xvfb, không compositor). Trạng thái ribbon đọc qua AT-SPI. Hai dải màn hình được chụp khoảng 600 lần/giây bằng XGetImage. Máy build dùng chung có tải trung bình tới 86 trong lúc đo, nên trung vị dao động giữa các lượt. Có 1 lần chuyển trên 64 (tối 125 %, lần đầu ngay sau khi chọn "Chèn") đổi thẻ chậm hơn 1,5 giây nên bị tính là "không chuyển". Lần chuyển kế tiếp vẫn bắt đầu từ thẻ B, tức là lần chuyển đó có xảy ra, chỉ đến muộn.
- Windows dùng DXGI Desktop Duplication để lấy từng khung hình được trình bày, và MSAA để đọc trạng thái ribbon. Bản thử được cài dạng admin image ở `D:\hst-test\ribbon-stable\inst`, không đè bản trong Program Files. Tỉ lệ 125 % được đặt bằng `DisplayConfigSetDeviceInfo` (như `tests/runtime/r1auto/windows_dpi.py`), có hiệu lực ngay, rồi đặt lại 100 % sau lượt đo. Nhật ký xác nhận tỉ lệ thật là 125 rồi về 100.
- **Sửa cách đo trên Windows.** Kiểm tra Windows trước đây đặt sai hai dải đo. Vị trí của cửa sổ tài liệu mà UNO trả về là tương đối so với một cửa sổ cha bên trong, nên "dải ribbon" thực ra chỉ là thanh tiêu đề: ở 100 % dải này không có ô mẫu nào, còn ở 125 % nó trùng hiệu ứng đổi màu thanh tiêu đề của Windows khi kích hoạt, nên báo 8–15 khung trung gian ở mọi lần chuyển. Còn "dải tài liệu" thì phủ cả ribbon lẫn tài liệu. Như vậy câu "dải ribbon 0 khung trung gian trên Windows" trong báo cáo trước không có giá trị. Riêng con số tổng (số lần chuyển có khung trung gian) vẫn dùng được, vì dải tài liệu cũ đã phủ ribbon. Kiểm tra giờ tìm dải thẻ tài liệu trên màn hình (vạch màu nhấn của thẻ đang chọn): dải ribbon tính từ dưới thanh tiêu đề tới hết dải thẻ, dải tài liệu tính từ dưới dải thẻ.
- Với cách đo mới, mỗi lượt cuối ở 100 % và 125 % đều có 0/16 lần chuyển Writer có khung trung gian. Lượt 100 % đầu tiên hôm nay (cách đo cũ) có 2/16, và các lượt hôm qua có 2–4/16, ngang 1.0.4. Vì vậy trên Windows khung trung gian vẫn có thể xuất hiện thỉnh thoảng; tôi không khẳng định là đã hết hẳn.
- Dòng thời gian Windows (UNO listener cùng DXGI, 6 lần chuyển, sáng 100 %): ảnh đầu tiên ở 197–329 ms, 0 khung trung gian. Hôm qua: bản sửa 199–265 ms, mốc 1.0.5-beta.1 195–316 ms.

### Lần chuyển đầu tiên trên Windows: thẻ ribbon có giữ không

- Kiểm tra giờ chụp màn hình ngay sau lần chuyển đầu tiên, rồi đọc MSAA hai lần cách nhau 1 giây.
- Ở cả bốn lượt (sáng/tối, 100/125 %), MSAA báo "Trang đầu" ở cả hai lần đọc. Ảnh chụp ở cả bốn lượt đều cho thấy B hiện thẻ "Chèn" với các nhóm Trang, Bảng, Minh họa, Liên kết: [sáng 100 %](assets/ribbon-stable-tab-switch/windows-light-100-first-switch-chen.png), [tối 100 %](assets/ribbon-stable-tab-switch/windows-dark-100-first-switch-chen.png), [sáng 125 %](assets/ribbon-stable-tab-switch/windows-light-125-first-switch-chen.png), [tối 125 %](assets/ribbon-stable-tab-switch/windows-dark-125-first-switch-chen.png).
- Kết luận: lần đầu cũng giữ thẻ ribbon. Lỗi là trạng thái MSAA cũ của cửa sổ vừa hiện lần đầu, không phải lỗi của bản sửa.

## Cửa sổ HST Office tổng (nhiều ứng dụng)

Start Center, hai tài liệu Writer và một bảng tính trong một cửa sổ, chuyển vòng 8 lần bằng Ctrl+Alt+.

- Linux (bốn lượt): ribbon đúng ứng dụng 8/8, 0 khung trung gian, ảnh đầu tiên ở 42–360 ms.
- Windows HST3: ribbon đúng ứng dụng 8/8 ở mọi lượt. Có 1–3/8 lần chuyển có 1–2 khung trung gian ở dải ribbon, khi ribbon đổi từ ứng dụng này sang ứng dụng khác. Ảnh đầu tiên ở 122–423 ms.
- Ở báo cáo trước, kịch bản Linux này FAIL khi chạy sau kịch bản Writer. Nguyên nhân nằm ở kịch bản kiểm thử, không phải ở sản phẩm: Xvfb không có trình quản lý cửa sổ nên bàn phím đi theo con trỏ, mà kịch bản Writer để con trỏ ngoài mọi cửa sổ. Kịch bản giờ đưa con trỏ về giữa màn hình trước khi chạy và PASS.

## Kéo thẻ ra và thả lại

PASS ở cả bốn lượt Linux. Thẻ B kéo ra mang theo "Chèn"; thả lại vào cửa sổ A thì vẫn giữ "Chèn".

## Kiểm thử khôi phục ('before the crash')

Tôi chạy `check-document-window-modes-recovery.py` xen kẽ trên hai bản, cùng điều kiện (Xvfb :93), tổng cộng 14 lượt mỗi bản:

| | 1.0.4 (bản phát hành) | Bản sửa |
|---|---|---|
| Lượt PASS hết | 11/14 | 11/14 |
| 'before the crash' FAIL | 1/14 | 0/14 |
| 'recovery: every document back' FAIL | 2/14 | 3/14 |

- **'before the crash'.** Ở lượt lỗi của 1.0.4, danh sách cửa sổ in ra ngay sau đó có đúng 4 cửa sổ, và cả 4 tài liệu đều có nội dung. Như vậy kiểm thử đọc danh sách cửa sổ hai lần: lần đầu (để chấm) thấy số khác 4, lần sau (để in) thấy 4. Kiểm thử chấm ngay khi frame thứ năm xuất hiện mà không chờ, trong lúc danh sách cửa sổ đang đổi. Lỗi này có ở cả 1.0.4 và không do patch. Tôi đã sửa kiểm thử để chờ tối đa 10 giây cho đủ 4 cửa sổ rồi mới chấm (7c9df3bd); kiểm thử mới chạy trên bản cuối PASS 4/4 lượt.
- **'recovery: every document back'.** Lỗi này có ở cả hai bản với tỉ lệ ngang nhau. Bảng tính mới tạo sau cùng (thẻ thứ hai của cửa sổ HST Sheets) không được khôi phục. Đây là lỗi có sẵn (lưu tự động hoặc khôi phục), không do patch. Tôi không sửa vì nằm ngoài phạm vi việc này (xem câu hỏi 2).

## Ảnh chụp

Linux, sau các lần chuyển:

- Sáng 100 %: [Writer](assets/ribbon-stable-tab-switch/linux-light-100-writer.png), [HST Office](assets/ribbon-stable-tab-switch/linux-light-100-office.png), ["+"](assets/ribbon-stable-tab-switch/linux-light-100-writer-plus-new-tab.png).
- Tối 100 %: [Writer](assets/ribbon-stable-tab-switch/linux-dark-100-writer.png), [HST Office](assets/ribbon-stable-tab-switch/linux-dark-100-office.png), ["+"](assets/ribbon-stable-tab-switch/linux-dark-100-writer-plus-new-tab.png).
- Sáng 125 %: [Writer](assets/ribbon-stable-tab-switch/linux-light-125-writer.png), [HST Office](assets/ribbon-stable-tab-switch/linux-light-125-office.png), ["+"](assets/ribbon-stable-tab-switch/linux-light-125-writer-plus-new-tab.png).
- Tối 125 %: [Writer](assets/ribbon-stable-tab-switch/linux-dark-125-writer.png), [HST Office](assets/ribbon-stable-tab-switch/linux-dark-125-office.png), ["+"](assets/ribbon-stable-tab-switch/linux-dark-125-writer-plus-new-tab.png).

Windows HST3, bản cuối. HST3 không có `C:\hst-test\scripts\windows\capture-screenshot.ps1`, nên tôi đẩy script của repo vào thư mục riêng `C:\hst-test\ribbon-stable\scripts\windows\`. Script chụp cả màn hình của phiên console bằng `CopyFromScreen`, vì kịch bản chạy trong phiên đó, nên không cần dùng PrintWindow.

- Sáng 100 %: [Writer](assets/ribbon-stable-tab-switch/windows-light-100-writer.png), [HST Office](assets/ribbon-stable-tab-switch/windows-light-100-office.png), [lần chuyển đầu](assets/ribbon-stable-tab-switch/windows-light-100-first-switch-chen.png), ["+"](assets/ribbon-stable-tab-switch/windows-light-100-plus-new-tab.png).
- Sáng 125 %: [Writer](assets/ribbon-stable-tab-switch/windows-light-125-writer.png), [HST Office](assets/ribbon-stable-tab-switch/windows-light-125-office.png), [lần chuyển đầu](assets/ribbon-stable-tab-switch/windows-light-125-first-switch-chen.png), ["+"](assets/ribbon-stable-tab-switch/windows-light-125-plus-new-tab.png).
- Tối 125 %: [Writer](assets/ribbon-stable-tab-switch/windows-dark-125-writer.png), [HST Office](assets/ribbon-stable-tab-switch/windows-dark-125-office.png), [lần chuyển đầu](assets/ribbon-stable-tab-switch/windows-dark-125-first-switch-chen.png), ["+"](assets/ribbon-stable-tab-switch/windows-dark-125-plus-new-tab.png).
- Tối 100 %: [Writer](assets/ribbon-stable-tab-switch/windows-dark-100-writer.png), [HST Office](assets/ribbon-stable-tab-switch/windows-dark-100-office.png), [lần chuyển đầu](assets/ribbon-stable-tab-switch/windows-dark-100-first-switch-chen.png), ["+"](assets/ribbon-stable-tab-switch/windows-dark-100-plus-new-tab.png).
- Mốc 1.0.5-beta.1, sáng 100 %: ["+"](assets/ribbon-stable-tab-switch/windows-base-light-100-plus-new-tab.png), thẻ mới hiện "Trang đầu".

## Kiểm thử

Lượt 3:

- Linux, bản cuối của bản sửa MSAA (2d363a5d): `check-ribbon-stable-tab-switch.py` đầy đủ được 106 mục, chỉ FAIL 16 mục "≤ 50 ms". Hai mục AT-SPI mới đều PASS.
- Windows HST5 (2d363a5d), 100 % và 125 %: `check-windows-ribbon-stable-tab-switch.py` có các mục MSAA (lần chuyển đầu và nút "+") đều PASS, mục cửa sổ "+" phóng to cũng PASS. Còn FAIL: các mục "≤ 50 ms" (đã hoãn) và 1–2 mục "no intermediate picture" của kịch bản HST Office tổng, mục này đã có từ lượt trước.
- Khôi phục: 15 lượt mỗi bản (xem mục Lỗi 2).
- Không thêm được CppUnit test cho phần accessibility vì `TabPage` không được export. Patch hình học và patch khôi phục được kiểm bằng kiểm tra GUI và kịch bản khôi phục.
- Xếp chồng patch ở fuzz 0:
  - Ba nhánh `feat/sheets-developer-views-1.0.5`, `feat/start-center-1.0.5` và `feat/start-center-1.0.5-scene` chỉ thêm patch mới, không sửa patch cũ.
  - Không patch nào của các nhánh đó đụng `tabctrl.cxx`, `vclxaccessibletabcontrol.*`, `persistentwindowstate.cxx`, `vcl/win/window/salframe.cxx` hay `autorecovery.cxx`. `Module_vcl.mk` (do `feat/start-center-1.0.5` đụng tới) không còn nằm trong patch của tôi.
  - Mỗi patch mới đều được áp thử với `patch -F0` lên cây có đủ series.
- Bằng chứng thô (log rút gọn, trace, backtrace gdb, kết quả 15×2 lượt) nằm ở [assets/ribbon-stable-tab-switch/evidence-round3/](assets/ribbon-stable-tab-switch/evidence-round3/).
- Các build chẩn đoán (`diag/*`) chỉ dùng để ghi log. Tôi đã xóa các nhánh này cả ở máy và trên origin.

Lượt 1–2:

- Unit (build queue): `CppunitTest_framework_hst_documenttabribbon` PASS trên commit cuối (job `q261203-120830-5c94`).
- Offline: `tests/unit/test_ribbon_stable_tab_switch.py` 10/10 PASS, gồm kiểm tra cho nút "+" và Timer kích hoạt trên Linux.
- Runtime: `check-ribbon-stable-tab-switch.py` (Linux) và `check-windows-ribbon-stable-tab-switch.py` (Windows). Cả hai chỉ FAIL ở mục ≤ 50 ms. Bản Windows còn FAIL thêm ở mục MSAA của lần chuyển đầu và của nút "+"; ảnh chụp cho thấy cả hai thực ra đúng.
- Hồi quy Linux trên bản cuối:
  - `check-document-tabs.py` 41/0.
  - `check-module-windows.py` 11/0.
  - `check-ui-mode-tabs.py` 7/0 (1.0.4: 6/1, lỗi cũ "modes in turn on Calc").
  - `check-tab-switch-flash.py` 38/8. Kiểm tra này vẫn dao động trên cả hai bản như đã báo (1.0.4: 4 và 10 lỗi trên 46).
  - `check-document-window-modes-recovery.py` (đã sửa để chờ) 4/4 lượt PASS.
- Xếp chồng patch ở fuzz 0 đã kiểm lại với bản cuối trên `origin/feat/sheets-developer-views-1.0.5` (0883a5d1), `feat/start-center-1.0.5` (e7e945ba) và `feat/start-center-1.0.5-scene` (86e23f95). Không có tệp nào trùng với patch của các nhánh này.
- Thay đổi khác trong lượt này: Linux thêm một Timer 100 ms song song với Idle kích hoạt (cái nào đến trước thì chạy). Mục đích là để cửa sổ vẽ lại liên tục không giữ việc kích hoạt quá lâu. Đây là biện pháp phòng xa: tôi chưa chứng minh được nó sửa một lỗi cụ thể nào. Lần "không chuyển" từng thấy ở kịch bản HST Office tổng hóa ra là lỗi con trỏ của kịch bản như đã nêu ở trên.

## Khóa máy

Lượt 3, chỉ dùng HST5. Mỗi đợt giữ khóa bằng `console_lock.py run hst5 fullstack-ribbon-stable 20m`, gồm khóa console và khóa desktop của hst-office-ba, được làm mới trong khi chạy. Mỗi đợt dài khoảng 35–40 phút:

- 14:39: trace hình học, bản chưa sửa.
- 15:45: trace, có bản sửa cửa sổ "+".
- 16:50: bản cuối, đo MSAA và cửa sổ "+".

Mọi đợt đều đặt lại 100 % trong `finally`. Ngoài các đợt này, tôi chỉ chép tệp và giải nén MSI qua SSH. Trên HST3 tôi không chạy gì, kể cả việc đóng, thu nhỏ hay đưa cửa sổ khác lên trên "Book1 - Excel". Một lần thử đóng Excel ở đầu lượt đã bị trình kiểm soát quyền chặn, trước khi có chỉ đạo; sau đó không có thao tác nào khác. Không dùng HST1 hay HST4.

Lượt 1–2:

- HST3 được dùng theo từng đợt ngắn, mỗi đợt giữ khóa bằng `console_lock.py run hst3 ribbon-stable-tab-switch` (từ `origin/chore/test-console-lock`, 0190abce). Các đợt giữ khóa bắt đầu lúc 11:03, 11:16, 11:45 và 11:48 (hai đợt ngắn để dò vị trí dải thẻ), 11:54, 12:07 và 12:31. Mỗi đợt dài 4–20 phút, đợt cuối kết thúc khoảng 12:46. Khi khóa bận thì kịch bản chờ, không bao giờ ghi đè.
- Không dùng HST5 trong lượt này. Không dùng HST1 hay HST4.
- Ngoài thời gian giữ khóa, tôi chỉ chép tệp và giải nén MSI (msiexec /a) qua SSH, không chạy giao diện.

## Kế hoạch 1.0.6: chuyển thẻ ≤ 50 ms

Hướng đi: **giữ sidebar ở cửa sổ ẩn.**

- Hiện nay sidebar chỉ được gắn vào cửa sổ thẻ khi frame được kích hoạt. Vì vậy trên Windows, nếu muốn không lộ ảnh dở dang (cửa sổ chưa có sidebar, rồi trang dịch sang trái khi sidebar xuất hiện) thì phải kích hoạt khi cửa sổ còn bị che. Phần tốn thời gian nhất là sidebar và các việc bất đồng bộ do kích hoạt gây ra, khoảng 100–200 ms.
- Nếu cửa sổ thẻ đang ẩn vẫn giữ sidebar đã dựng sẵn và đã layout (và chỉ cập nhật ngữ cảnh khi có thay đổi), thì có thể trình bày cửa sổ ngay mà không đổi bố cục. Khi đó kích hoạt có thể chạy sau khi đã trình bày, như đang làm trên Linux.
- Linux cũng được lợi: kích hoạt tốn khoảng 250 ms CPU mỗi lần chuyển, vì sidebar mở `tabbutton.ui` 18 lần.
- Các bước đề xuất:
  1. Đo lại từng phần chi phí của kích hoạt (sidebar, controller, thanh trạng thái) trên Windows và Linux.
  2. Giữ `SidebarController` sống qua lần ẩn thẻ, không hủy và dựng lại.
  3. Trên Windows, đổi về thứ tự trình bày trước, kích hoạt sau.
  4. Đo lại bằng hai kiểm tra runtime hiện có, với mục tiêu ≤ 50 ms và 0 khung trung gian.
- Phương án dự phòng nếu vẫn không đạt: một cửa sổ chủ dùng chung ribbon và sidebar cho mọi thẻ (phương án A trong tài liệu thiết kế). Thay đổi này lớn hơn nhiều.

## Câu hỏi còn mở

Ba câu hỏi của lượt trước (MSAA, khôi phục, cửa sổ "+") đã được chủ dự án duyệt và sửa trong lượt 3. Còn lại:

1. Tài liệu mới của HST Office ở trạng thái "đã sửa" ngay khi mở: thời gian bẩn tính từ lúc tạo view, trước mọi thao tác. Hệ quả là bản sao đầu tiên được lưu khi tài liệu còn rỗng. Tôi chưa tìm nguồn gốc vì ngoài phạm vi; chỉ ghi nhận để chủ dự án quyết định có mở việc riêng hay không.
2. Trên Windows HST5, kịch bản HST Office tổng (nhiều ứng dụng) vẫn có 1–2/8 lần chuyển có khung trung gian ở dải ribbon khi đổi ứng dụng, giống HST3 ở lượt trước. Việc này nằm trong kế hoạch 1.0.6.
