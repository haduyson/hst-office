# Hỏng heap khi chạy kèm extension hst-vietnamese-tools — nguyên nhân gốc và bản sửa

Ngày 15/11/2026 (Asia/Saigon). Nhánh `fix/extension-heap-corruption` (từ `origin/rc/1.0.2-batch5` @ 750ad3d1), commit 7775b7db, đã push và `train add --platform both`.

## Kết luận

Lỗi nằm trong lõi Writer, không nằm trong code Python của extension. `SwXTextDocument::GetNumberFormatter()` tạo lười (lazy) đối tượng gộp "number formats supplier" (`m_xNumFormatAgg`) mà không có khóa nào. Hàm này được gọi từ `queryInterface`, `getTypes` và `getSomething`, và cả ba hàm đều chạy không giữ SolarMutex.

Trong lúc chuyển đổi hàng loạt, có hai luồng cùng hỏi một tài liệu vừa nạp:

- Luồng cầu UNO (cppu_threadpool) phục vụ client chuyển đổi, vì pyuno phía client introspect tài liệu từ xa.
- Luồng chính, nơi extension chạy hai việc. Thứ nhất là session heartbeat: cứ 10 giây nó duyệt các frame, controller và model. Thứ hai là job "Phiên bản trước" trên sự kiện OnModifyChanged. Office giao sự kiện này trên luồng chính, không phải luồng nạp.

Khi cả hai luồng cùng thấy `m_xNumFormatAgg` còn rỗng, mỗi luồng tạo một đối tượng gộp và gán đè lên nhau. Một tham chiếu bị thả trong khi luồng kia vẫn đang dùng. Kết quả là heap hỏng muộn, ở chỗ không liên quan (SwDoc dtor, vcl dispose, StgWriter, libxml2), hoặc SIGSEGV khi cầu nối thả một model đã bị giải phóng.

Không có extension thì chỉ luồng cầu nối gọi các hàm này, nên không có race. Vì vậy upstream 26.8.1.1 và bản bỏ extension không crash.

Bản sửa thêm `hst-sw-numformat-agg-race.patch` (series append-only):
- Dùng một `std::recursive_mutex` để tuần tự hóa việc tạo đối tượng gộp. Khóa là đệ quy vì `setDelegator` có thể hỏi lại tài liệu.
- `Invalidate()` và `InitNewDoc()` lấy cùng khóa, để con trỏ doc shell và đối tượng gộp không bao giờ bị đọc khi đang reset dở.
- Thêm unit test `testNumberFormatsSupplierConcurrentQuery` vào CppunitTest_sw_uibase_uno: 40 vòng, hai luồng cùng hỏi `XNumberFormatsSupplier` và phải nhận về cùng một đối tượng.

## Bằng chứng

**1. Chia đôi theo thành phần.** Mỗi biến thể là một bản cài hardlink với bản sao extension riêng, chạy 1602 tệp hoặc chạy từ tệp 700.

| Biến thể | Kết quả |
|---|---|
| Đầy đủ (train-008/b5) | crash mọi lần (hơn 10 lần, tệp 59–1146) |
| Bỏ dịch vụ banner; gói train-017 đã có fix banner-detach | vẫn crash, loại banner |
| Bỏ toàn bộ Events trong Jobs.xcu | 3/3 sạch |
| Bỏ component Python | 1/1 sạch |
| Job no-op (không đụng `Environment.Model`) | 1/1 sạch |
| Job no-op kèm một luồng Python rảnh | 2/2 sạch |
| Chỉ heartbeat | crash |
| Chỉ "Phiên bản trước" | crash |
| "Phiên bản trước" chép đồng bộ, không tạo luồng | crash |
| Job chỉ gọi `model.hasLocation()` / chỉ `getattr` | crash |
| Như trên nhưng chỉ trên OnUnload (chạy trên luồng nạp) | sạch |
| Như trên nhưng chỉ trên OnModifyChanged | crash |
| Extension mới chạy trên bản build cũ 1.0.0 (Python 3.12 của hệ thống) | crash, không phụ thuộc Python 3.13 |

**2. Đây là race thật.** Cùng gói đầy đủ, ghim 1 CPU: 2/2 sạch. Ghim 4 CPU: 2/2 crash. Valgrind memcheck (tuần tự hóa các luồng) không thấy lỗi nào.

**3. Luồng chạy job.** Log job cho thấy OnModifyChanged có lúc chạy trên luồng chính (tid bằng pid), còn OnUnload luôn chạy trên luồng cppu_threadpool.

**4. Cơ chế dưới gdb (gói chính thức, không cần symbol).**
- Đặt breakpoint ở hàm tạo `SvNumberFormatsSupplierObj`. Thanh ghi `rbx` của frame 1 chính là `SwXTextDocument this`.
- Với extension (3 lần chạy): có 1–2 model bị tạo **hai** đối tượng gộp, một lần từ luồng chính (stack `introspection → SwXTextDocument::getTypes → GetNumberFormatter`) và một lần từ cppu_threadpool. Cả 3 lần sau đó đều crash.
- Đối chứng không có job: 881 model, 0 trùng, không crash.
- Với `GLIBC_TUNABLES=glibc.malloc.perturb=165`, crash biến thành SIGSEGV trong `freeUnoInterfaceProxy`: `pCppI->release()` gọi lên vùng nhớ đã free, proxy kiểu `XComponent`. OID khớp đúng một `SwXTextDocument` đã bị hủy trong cùng lần xử lý release đó, tức là model bị thả thiếu một tham chiếu.

**5. Dòng thời gian của một lần crash (tp-full1).**
- Tệp 849 nạp.
- Trên tài liệu này xảy ra race tạo đối tượng gộp.
- Client thả tài liệu.
- Luồng cầu nối thả proxy thứ nhất, model về 0 và bị hủy.
- Proxy `XComponent` thứ hai gọi `release` trên vùng nhớ đã free và crash.

## Kiểm lại sau khi sửa

- Build qua build-queue (`--modules sw --test CppunitTest_sw_uibase_uno`, q261115-110328-303a): build đạt, test pass. fresh-apply2 trên thư mục riêng kết thúc với mã 0.
- Gói train-021 (`e0ea9e34`, chứa tip batch5) có extension mới nhất:
  - Trước khi sửa: crash ở tệp 202.
  - Overlay của nhánh này: **3/3 lần chạy đủ 1602 tệp trong cùng một tiến trình, 0 crash.**
- GUI Linux (Xvfb, gtk3, cửa sổ hiện, dbus-run-session): 300 tài liệu mở → lưu → đóng liên tiếp, có extension (chỉ bỏ hộp chào đón), **0 crash, 0 lỗi**.
  - Cùng phép thử trên gói train-008 cũ crash ở tài liệu 215. Lỗi đó khác: SIGSEGV trên luồng chính trong một user event, đọc `GetOutputSizePixel` của cửa sổ đã dispose. Đây là lớp lỗi banner-detach/border-window đã sửa ở train-017, gói train-021 có fix nên không gặp.
- Bản 1.0.1 phát hành (`pkg/rel101`): 2/2 lần chạy đủ 1602 tệp, không crash. Extension 1.0.1 chưa có heartbeat và job "Phiên bản trước", nên không có code nào chạm vào model trên luồng chính trong luồng công việc này. Race trong lõi vẫn tồn tại ở 1.0.1 (là code upstream) nhưng kịch bản này không kích hoạt nó.

## Người dùng thật có gặp race này khi không có client UNO bên ngoài không?

Gần như không gặp với các đường dẫn đang có trong sản phẩm. Race chỉ xảy ra khi có **hai luồng khác nhau** cùng gọi `queryInterface`/`getTypes`/`getSomething` lên một tài liệu Writer vừa nạp. Trong phiên làm việc bình thường (không có client UNO bên ngoài), mọi bên chạm tới model đều chạy trên luồng chính. Tôi đã kiểm các bên sau:

- **Truy cập hỗ trợ (accessibility).** Trên Linux, ATK/AT-SPI chạy trên vòng lặp chính của gtk3. Trên Windows, MSAA/IA2/UIA đi qua thông điệp cửa sổ của luồng chính (STA) và giữ SolarMutex. Các bên này hỏi đối tượng accessible chứ không hỏi `XNumberFormatsSupplier` của model.
- **Tự lưu/AutoRecovery.** Timer của framework chạy trên luồng chính. Lưu khẩn cấp lúc crash và lưu khi kết thúc phiên (`hst-session-end-store`) đều chạy trên luồng chính. Luồng watcher của SIGTERM chỉ `PostUserEvent`.
- **COM/automation (Windows).** Class object được đăng ký trong STA chính, nên lời gọi COM được marshal về luồng chính. Mở tệp qua IPC từ phiên thứ hai cũng đi bằng `PostUserEvent` về luồng chính. Đây là kết luận của điều tra fix/calc-start-crash.
- **Luồng nền của extension.** Tôi đã rà mọi `threading.Thread`/`threading.Timer`:
  - Các luồng banner-feed, update-check/download, error-report, version-stage/prune và mac-app-location chỉ làm mạng hoặc I/O tệp, rồi trả kết quả về luồng chính qua `AsyncCallback`.
  - Luồng heartbeat và Timer của welcome chỉ gọi `addCallback`.
  - Không luồng nào gọi phương thức lên tài liệu.
  - Các luồng C++ `HstBanner*` gọi dịch vụ Python BannerFeed, dịch vụ này chỉ đọc cấu hình và gọi Desktop, không chạm vào tài liệu.
  - `pyunoGCThread` chỉ `Py_XDECREF`, tức là chỉ thả tham chiếu và không gọi `queryInterface`.
- **Luồng nội bộ của LibreOffice.** Gồm ThreadPool lúc nạp/lưu (giải nén zip, sax), BufferedDecomposition, configmgrWriter. Các luồng này không gọi UNO lên `SwXTextDocument`.

Người dùng vẫn có thể gặp lỗi trong ba trường hợp:
1. Có bất kỳ client UNO ngoài tiến trình nào: `soffice --accept` kèm script, unoconv, các công cụ trộn thư/chuyển đổi của bên thứ ba, hoặc harness kiểm thử của chúng ta.
2. Macro Python hoặc Basic của người dùng tự tạo luồng rồi đụng vào tài liệu.
3. Extension bên thứ ba có luồng nền gọi API tài liệu.

Trong cả ba trường hợp, phía bên kia của race chính là code HST chạy trên luồng chính (heartbeat, "Phiên bản trước"), nên bản vá lõi vẫn cần thiết.

Trên Windows (HST1, gói train-021 **chưa sửa**, có extension), tôi chạy đủ 1602 tệp trong một tiến trình 2 lần: 2/2 không crash (mỗi lần 9 phút, chỉ 2 lần load trả null). Như vậy trên Windows race vẫn có trong code nhưng chưa thấy biểu hiện. Bộ cấp phát heap của Windows khác glibc, và phép thử này không bắt được một đối tượng gộp bị rò rỉ hoặc bị thả sớm một cách âm thầm.

## Phòng tái diễn

- Bản vá lõi bịt race. Nên gửi lên upstream LibreOffice: code của `unotxdoc.cxx` y hệt bản 26.8.1.1.
- Lỗ hổng giám sát: smoke Linux không có phép chuyển đổi hàng loạt cùng tiến trình có extension.
  - Đề xuất đưa harness (`convert.py`, `run.sh`, danh sách 1602 tệp) vào kiểm tra định kỳ trên máy nhiều nhân.
  - Bật thêm `glibc.malloc.perturb` để crash xảy ra sớm và đúng chỗ.
- Lưu ý cho code extension:
  - Mọi lời gọi UNO từ Python lên tài liệu, trên luồng chính hay luồng job, đều có thể chạy song song với luồng cầu nối.
  - Heartbeat duyệt frame/model mỗi 10 giây làm tăng khả năng gặp các race kiểu này. Nên cân nhắc lấy thông tin app/modified từ các job OnLoad/OnUnload thay vì duyệt định kỳ. Đây là cải tiến độc lập với bản sửa này, chưa làm.

## Tệp liên quan

- Bản vá: `/data/hst-agents/ext-heap/wt/patches/libreoffice/hst-sw-numformat-agg-race.patch`
- Harness: `/tmp/claude-0/-home-office/9b7a3a59-b584-43cf-95a7-4b248497ec7a/scratchpad/fix-extension-heap-corruption/` (`run.sh`, `convert.py`, `run-trace2.sh`, `nf.py`, `gui-run.sh`)
- Log các lần chạy: `/data/hst-agents/ext-heap/runs/`; các biến thể cài đặt: `/data/hst-agents/ext-heap/inst-*`

## Chuyển sang 1.0.3 (theo coordinator)

- Cứng hóa extension: heartbeat không duyệt frame/controller/model định kỳ nữa mà lấy app/modified/loading từ các job OnLoad/OnNew/OnUnload/OnModifyChanged. Job "Phiên bản trước" bỏ qua model chưa nạp xong khi nhận OnModifyChanged.
- `loadComponentFromURL` trả về null với 39–170/1602 tệp trên Linux (dao động giữa các lần chạy, có cả khi bỏ extension). Trên Windows chỉ có 2/1602. Không gây crash.

## Cổng kiểm trên gói train chính thức (train/1.0.2-028 @284c92c5, base 822978dd)

- **Linux** (`q261115-135535-305e/HSTOffice_1.0.1_Linux_x86-64.deb`, gói gốc, không overlay): 3 lần chạy, mỗi lần đủ 1602 tệp trong một tiến trình, có gdb gắn vào. Kết quả **3/3 không crash**, không có "office gone", không có tín hiệu nào. Số lần load trả về null lần lượt 169/123/173; đây là lỗi đã biết, đã chuyển sang 1.0.3.
- **Windows HST1** (phiên kiemtra qua SSH, ảnh quản trị `msiexec /a` trong `D:\hst-test\ext-heap`, chỉ dùng tệp kiểm thử upstream): 1 lần chạy đủ 1602 tệp trong một tiến trình, mất 9,2 phút. Kết quả **không crash**, không có sự kiện WER, 2 lần load trả null.
  - Train 028 dùng lại MSI của train/1.0.2-027 (`q261115-132617-001d`, @928e7d64, có nhánh này).
  - Đối chứng trên MSI train-021 chưa sửa: 2/2 lần cũng không crash, như đã ghi ở trên.
- Đã dọn dẹp: xóa ảnh cài đặt và các MSI trên HST1 (giữ lại corpus nhỏ, kết quả và tệp `.hst-owner`). Không còn tiến trình nào của tôi chạy trên dev server.

## Câu hỏi mở

Không còn câu hỏi chặn việc merge. Hai việc đã chuyển sang 1.0.3 được liệt kê ở mục trên.
