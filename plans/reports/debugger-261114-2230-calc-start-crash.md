# Calc chết khi khởi động với hồ sơ mới trên HST4 (fix/calc-start-crash)

Trạng thái: đã tìm ra nguyên nhân gốc. Đây là **lỗi do bộ kiểm thử (harness)** gây ra, không phải lỗi hồi quy của
batch5 hay của train. Harness mở tài liệu qua cầu UNO (luồng URP) chứ không mở trên luồng chính, nên trên Windows
hai luồng cùng dựng giao diện của một khung tài liệu. Bản sửa nằm ở harness: tải tài liệu với `OnMainThread=True`,
giống cách các UI test của upstream đang làm. Không cần bản vá cho sản phẩm.

## Kết quả đo (HST4, phiên riêng của kiemtra, chỉ mở Calc, hồ sơ mới mỗi lần)

| Bản dựng | Cách tải | Số lần | Chết |
|---|---|---|---|
| train/1.0.2-009 @9a3e6e86 (q261114-215105-78ab, bản batch5 mới nhất) | luồng cầu (harness cũ) | 20 | **3** (lần 9, 15, 20) |
| train/1.0.2-009 (cùng image) | `OnMainThread=True` (harness đã sửa) | 20 | **0** |
| 1.0.1 phát hành (MSI a522669c…, mergedlo a8367d01…) | luồng cầu | 20 | **12** |
| train-008 (đo thêm, bị dừng ở lần 10) | luồng cầu | 9 | 1 |

Bản 1.0.1 cũng chết, nên lỗi không mới. Lượt đo 1.0.1 chạy khi HST4 bận hơn (agent khác chạy office trong cùng
phiên, đồng thời có một bản dựng Windows trên HST4), nên tỉ lệ 12/20 phản ánh cả mức tải, không chỉ riêng phiên bản.
Lượt đo `OnMainThread` cũng chạy trong lúc máy có tải từ agent khác, vậy mà không lần nào chết.

## Chuỗi bằng chứng

1. Mã ngoại lệ trong WER: lỗi `KERNELBASE+0x6567c`, mã 0 (gồm cả report e8c1064f) là lệnh `RaiseException(0)` mà
   SalAbort phát ra sau khi trình xử lý lỗi của office đã chạy. Đây không phải ngoại lệ C++ (mã của ngoại lệ C++ là
   0xE06D7363). Lỗi thật sự là access violation trong mergedlo. Ghi chú `last-fault.txt` cho thấy điều này, và
   `end=exit255` có nghĩa là luồng chính đã chết trong khi office chạy với `--norestore`, nên không có sự kiện WER nào.
2. Hai bản dump đầy đủ của train-009 (WER LocalDumps chỉ áp dụng cho soffice.bin, đã gỡ sau khi đo) cho thấy luồng
   bị lỗi là **luồng URP**. Ở đáy ngăn xếp là `binaryurplo`, `Desktop::loadComponentFromURL` và `SfxFrameLoader`.
   Luồng này đi từ `SidebarController` qua `PanelFactory` → `PanelLayout` → `VclBuilder`, rồi vào
   `ComboBox::ComboBox` (dump 1) hoặc `ListBox::ListBox` (dump 2), sau đó là `ImplListBoxFloatingWindow` →
   `FloatingWindow` → `Window::ImplInit`. Lỗi nằm ở `pParent->mpWindowImpl->mpFrameData->mnDPIX`, đọc địa chỉ 0x10.
   Theo RTTI trong vtable, `pParent` chính là ComboBox (hoặc ListBox) đang được dựng, và `mpWindowImpl` của nó bằng
   null, tức là nó đã bị dispose giữa chừng lúc đang dựng.
3. Cơ chế: `WinSalInstance::SendWndMessage_impl` (vcl/win/app/salinst.cxx:669) tạo frame bằng cách gửi SendMessage
   sang luồng chính và nhả SolarMutex khi gọi từ luồng khác. Trong khoảng thời gian đó, luồng chính tự cập nhật
   sidebar/notebookbar và đụng vào những ô chưa dựng xong. Có thêm ba dạng lỗi cùng cơ chế:
   - `ComboBox::DataChanged` → `m_pImplLB->Resize()` khi list còn null. Nguồn là `SvtMiscOptions` đầu tiên trong
     `ToolbarUnoDispatcher` của panel Styles, gọi `SetIconTheme` → `Application::SetSettings`. Thấy ở base ad725440
     và train-008.
   - `sfx2::sidebar::TabBar::DataChanged`, kích hoạt từ notebookbar. Thấy ở train-009, lần 20.
   - Trên 1.0.1: luồng chính chết trong một timer của sc, cùng lúc luồng URP đang đứng trong
     `ComboBox` → `FloatingWindow` → `Window::ImplInit` (của một InterimItemWindow).
4. Kiểm chứng ngược: khi tải với `OnMainThread=True`, việc tạo frame xảy ra ngay trên luồng chính, nên SolarMutex
   không bị nhả và không còn tranh chấp. Kết quả là 0/20, so với 3/20 trên cùng image. Upstream cũng đi theo hướng
   này: `uitest/uitest/test.py` mặc định truyền `OnMainThread=True`.

Đã cân nhắc và loại bỏ:
- (a) Lỗi hồi quy do toolbar-two-rows hay train: base, 008, 009 và cả 1.0.1 đều chết.
- (b) Ngoại lệ C++: mã thật là 0xC0000005.
- (c) Thêm guard null trong ComboBox/ListBox. Tôi đã viết thử bản vá kèm CppUnit `vcl_lifecycle` (ed2b92c9), nhưng
  nó chỉ chặn được dạng DataChanged. Dạng "dispose giữa chừng" và dạng TabBar/sc vẫn còn. Vì vậy tôi đã rút bản vá,
  hủy các job q261114-225644-127d, -225646-4f13 và -230441-eaad, và xóa nhánh probe.

## Các đường đi của sản phẩm (theo yêu cầu của coordinator)

- **COM/OLE automation** (HSTOffice.ServiceManager, Writer/Sheets.Application): an toàn theo phân tích mã.
  `OleServer` được tạo trong `Desktop::OpenClients_Impl` (app.cxx:2011, chạy qua PostUserEvent trên luồng chính).
  Luồng chính đã ở chế độ STA (`SalData`, CoInitialize APARTMENTTHREADED, salinst.cxx:213). Vì vậy
  `o2u_attachCurrentThread` không chuyển được sang MTA (RPC_E_CHANGED_MODE), và `CoRegisterClassObject` đăng ký class
  object trong STA chính. Mọi lời gọi COM từ script của người dùng do đó được chuyển vào message loop của luồng
  chính. **Chưa kiểm chứng thực nghiệm:** tôi đã viết script COM 20 lần (`csc-com-starts.ps1`) nhưng không chạy
  hợp lệ được. Trong phiên kiemtra trên HST4, office của các agent khác (rse, largetext) chạy liên tục. Mỗi office HST
  đều đăng ký cùng một class object, nên lời gọi COM có thể rơi vào office của agent khác. Script có cơ chế chặn
  việc này, và đã từ chối chạy. Coordinator đã chỉ định chạy trên HST1 (192.168.1.121). Lúc 01:5x ngày 15/11, trên HST1
  chỉ có phiên console của Admin, kiemtra không có phiên tương tác nào (`query user`). Theo chỉ dẫn, tôi dừng ở đây
  và không tự tạo phiên. Kết luận dựa trên phân tích mã vẫn giữ nguyên.
- **Extension hst-vietnamese-tools**: an toàn. Các luồng nền (kiểm tra cập nhật, tải bản cập nhật, banner feed,
  error report, heartbeat, version capture) chỉ làm việc mạng hoặc file và trả kết quả về luồng chính qua
  `AsyncCallback` (`update_ui.on_main_thread`). Các chỗ gọi `loadComponentFromURL` (dispatch, welcome, ND30, mail
  merge, PDF) đều chạy từ dispatch hoặc dialog trên luồng chính. Lời nhắc khởi động và welcome dùng `run_later`, tức
  là cũng qua AsyncCallback.
- **Launcher, Start Center, mở file theo liên kết**: an toàn. Lần mở đầu tiên chạy qua `OpenClients_Impl` trên luồng
  chính. Các lần mở sau đi từ luồng IPC, nhưng được chuyển vào `ProcessDocumentsEvent` bằng `PostUserEvent`
  (officeipcthread.cxx:271).
- **Cập nhật và khởi động lại**: an toàn. Luồng nền chỉ tải về, giao diện chạy qua `on_main_thread`. Sau khi khởi
  động lại là một tiến trình mới, mở tài liệu trên luồng chính.

Kết luận: lỗi chỉ xảy ra khi một client UNO ở xa (harness, script dùng socket hoặc URP) tải tài liệu có giao diện.
Đây là giới hạn sẵn có của LibreOffice trên Windows, và client nên truyền `OnMainThread=True`. Theo quyết định
của coordinator, bản 1.0.2 không thay đổi sản phẩm. **Ứng viên cho 1.0.3:** trên Windows, tự chuyển
`loadComponentFromURL` gọi từ luồng ngoài vào luồng chính để bảo vệ client automation bên ngoài. Việc này đổi hành vi
của client và có rủi ro deadlock, nên cần thiết kế riêng.

## Bản sửa (nhánh fix/calc-start-crash @fad3f6fb, dựa trên rc/1.0.2-batch5 @01b290b2, đã push, chưa merge)

- `tests/runtime/windows_gui_office.py`: `WinOffice.load` mặc định truyền `OnMainThread=True`. Vẫn có thể truyền
  `OnMainThread=False` khi cố ý muốn thử tải từ luồng cầu.
- `tests/runtime/hst_gui_windows.py`: `Office.load` cũng truyền `OnMainThread=True`.
- Kiểm thử hồi quy `tests/unit/test_windows_harness_load_main_thread.py`: 4 test, đều đạt. Khi bỏ bản sửa đi thì 3
  test thất bại.
- Chỉ đụng tới tests/, nên theo build budget không cần build. Fresh-apply không liên quan vì không đổi series. Dòng
  0 duy nhất có được là từ lần thử bản vá vcl, nay đã rút.
- Commit thứ hai (fad3f6fb), theo quyết định của coordinator: thêm helper chung
  `tests/runtime/uno_main_thread_load.py`. `WinOffice.load`, `hst_gui_windows.Office.load` và 7 script trước đây gọi
  `loadComponentFromURL` trực tiếp đều chuyển sang dùng helper này, mặc định `OnMainThread=True`. Bảy script đó là
  `check-windows-ui-language.py`, `check-close-crash-handler-windows.py`, `check-windows-regional-separators.py`,
  `check-windows-tab-switch-flash.py`, `check-recovery-kill-windows.py`, `recovery_windows.py` và
  `windows_smoke_ui.py`. Test hồi quy có thêm một kiểm tra lint: test thất bại nếu một script Windows trong
  tests/runtime gọi `loadComponentFromURL` trực tiếp. Đã thử khôi phục `recovery_windows.py` về bản cũ, test thất
  bại đúng như mong đợi. Toàn bộ tests/unit: 2196 test đạt (11 bỏ qua). Thay đổi chỉ nằm trong tests/, không build.

## Ngăn tái diễn và giám sát

- Mọi check GUI trên Windows nên tải qua helper. Có thể thêm một bước lint trong tests/unit để chặn
  `loadComponentFromURL` không có `OnMainThread` trong các file `*windows*`.
- Khi gặp "URP bridge disposed" trong lúc tải, đọc `last-fault.txt` trước rồi mới đổ lỗi cho nhánh đang kiểm thử.

## Dọn dẹp

Đã gỡ khóa registry LocalDumps\soffice.bin trên HST4 (kiểm tra lại: không còn). Đã xóa D:\hst-test\csc (image,
dump, kết quả; D: còn trống 26.2 GiB). Đã dừng mọi tiến trình và task của tôi. Kết quả thô lưu ở
`/tmp/claude-0/-home-office/9b7a3a59-b584-43cf-95a7-4b248497ec7a/scratchpad/fix-calc-start-crash/results/`.

## Câu hỏi còn mở

- Chưa chạy được phép thử COM 20 lần vì kiemtra chưa đăng nhập HST1. Sẽ chạy khi có phiên của kiemtra trên HST1.

Status: DONE_WITH_CONCERNS
Summary: Calc chết khi khởi động trên HST4 là do harness tải tài liệu trên luồng cầu UNO. Khi đó Windows nhả
SolarMutex lúc tạo frame drop-down, và luồng chính đụng vào các ô chưa dựng xong. Có hai dump chứng minh, số đo là
3/20 với cách tải cũ và 0/20 với OnMainThread, còn bản 1.0.1 chết 12/20. Đã sửa harness và chuyển cả 7
script check Windows sang dùng helper OnMainThread trên nhánh fix/calc-start-crash @fad3f6fb (chỉ đổi tests). Mối lo
còn lại: phép thử COM chưa chạy vì kiemtra chưa đăng nhập HST1.
