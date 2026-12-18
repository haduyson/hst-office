# Thiết kế: ribbon đứng yên khi chuyển thẻ tài liệu (1.0.5)

Ngày 02/12/2026 (Asia/Saigon). Nhánh `fix/ribbon-stable-tab-switch-1.0.5`, patch `hst-ribbon-stable-tab-switch.patch` (cuối series).

## Hiện trạng đã đo (1.0.4, trước khi sửa)

Cơ chế: mỗi thẻ tài liệu là một task frame với cửa sổ top-level riêng (`DocumentTabGroup`, `framework/source/services/documenttabgroup.cxx`). Mỗi cửa sổ có menubar, ribbon (NotebookBar), sidebar và thanh trạng thái riêng. Khi chuyển thẻ, cửa sổ của thẻ mới được hiện ra (trên Windows được che bằng DWM cloak cho tới khi vẽ xong), rồi cửa sổ cũ bị ẩn trong một idle ưu tiên thấp nhất.

Đo trên Linux (gtk3, Xvfb), với hai tài liệu Writer 50 trang trong một cửa sổ HST Writer. Script: `tests/runtime/check-ribbon-stable-tab-switch.py`. Lượt đếm cuộc gọi dùng gdb gắn vào các hàm ribbon xuất khẩu; lượt đo thời gian lấy mẫu màn hình bằng XGetImage, khoảng 600 lần/giây.

- **Ribbon không bị dựng lại.** Mỗi lần chuyển có 0 lần gọi `SystemWindow::SetNotebookBar`, `CloseNotebookBar` và `makeNotebookbarTabControl`, 0 lần `SystemWindow::Resize` và `LayoutManager::doLayout`. `SfxNotebookBar::StateMethod` được gọi 4 lần nhưng không dựng gì.
- **Ribbon vẫn đổi theo tài liệu.** Mỗi cửa sổ giữ thẻ ribbon của riêng nó. A đang ở "Chèn" thì chuyển sang B hiện "Trang đầu", quay lại A lại là "Chèn" (sai ở 8/8 lần chuyển A→B). Người dùng thấy như mỗi tab có một ribbon riêng.
- **Chậm.** Tài liệu mới hiện sau 190–990 ms (trung vị 231 ms). Luồng chính bận khoảng 250 ms để kích hoạt frame (sidebar dựng lại thanh tab, `tabbutton.ui` được mở 18 lần, cùng ngữ cảnh ribbon, dispatcher và sự kiện truy cập). Toàn bộ việc này chạy trước khi gtk kịp vẽ cửa sổ mới.
- **Windows (HST5).** Thẻ mới chỉ được bỏ che trong idle ưu tiên thấp nhất, tức là sau cả layout nền của tài liệu lớn: 215–271 ms tới khi nội dung bắt đầu đổi (trung vị 240 ms), ổn định sau 222–1175 ms, 4/16 lần chuyển có 6–9 khung hình trung gian ở vùng tài liệu. Số liệu đầy đủ ở báo cáo kết quả.

## Các phương án đã cân nhắc

| Phương án | Kết luận |
|---|---|
| (A) Một cửa sổ chủ duy nhất; frame của các thẻ thành cửa sổ con và dùng chung NotebookBar/menubar | Đúng nghĩa đen "một ribbon", nhưng phải viết lại TaskCreator, LayoutManager (menubar gắn vào SystemWindow), SfxWorkWindow, sidebar, Window menu, CloseDispatcher, khôi phục sau sự cố, tách/gộp thẻ và nhóm thẻ native của macOS. Đây là việc nhiều tuần, không làm trong 1.0.5. |
| (C) Chuyển một NotebookBar giữa các cửa sổ rồi gắn lại controller | Loại. Controller (SidebarToolBox, NotebookbarTabControl, keytips, biểu đồ) chốt frame lúc dựng và không có API gắn lại, nên "gắn lại" thực chất là dựng lại. Thêm vào đó, cửa sổ vẫn bị đổi như cũ. |
| (B+) Giữ cửa sổ riêng từng thẻ. Ribbon thành trạng thái của cửa sổ chứa, áp vào thẻ mới trước khi hiện. Thẻ mới được trình bày sớm, không lộ trạng thái dở dang | **Chọn.** Đạt các tiêu chí đo được (0 lần dựng ribbon, giữ thẻ ribbon, trạng thái nút theo tài liệu mới, ≤ 50 ms) với bán kính ảnh hưởng nhỏ. Ghi rõ với chủ dự án: mỗi thẻ vẫn có bản ribbon riêng, nhưng bản này luôn được giữ giống hệt nhau. |

## Thiết kế chọn (B+)

1. **Mỗi cửa sổ có một ribbon cho mỗi ứng dụng.**
   - `Group::aRibbonPages` ánh xạ module → id trang ribbon (tên trong .ui), xem `framework/inc/documenttabribbon.hxx`.
   - `carryRibbon` chạy trước khi cửa sổ thẻ mới hiện ra: ghi lại trang của thẻ đang rời, rồi đặt trang đã nhớ của module đó cho thẻ mới. Áp dụng khi chuyển thẻ, khi đóng thẻ (thẻ bên cạnh hiện lên) và khi thả thẻ sang cửa sổ khác. Cửa sổ tách ra nhận lại bản đồ của cửa sổ cũ.
   - Cửa sổ HST Office tổng nhớ riêng thẻ ribbon cho từng ứng dụng. Ví dụ Writer → Sheets → Writer thì quay về đúng thẻ ribbon cũ của Writer.
   - Thẻ kéo ra thành cửa sổ mới mang theo thẻ ribbon mà cửa sổ cũ đang hiện.
   - Thẻ mới tạo bằng nút "+" của một cửa sổ nhận thẻ ribbon mà cửa sổ đó đang hiện cho ứng dụng ấy. Khi bấm "+", `DispatchHdl` ghi lại trang của thẻ đang hiện và đánh dấu nhóm. Khi cửa sổ của tài liệu mới vào nhóm và là thẻ đang hiện, `takeNewTabRibbon` bắt đầu theo dõi bằng một Timer 50 ms. Ribbon của tài liệu mới được dựng trong lúc tải, rồi được dựng lại một lần nữa cho tài liệu đã tải, và lần dựng lại chọn thẻ đầu tiên. Vì vậy trang đã nhớ được đặt ngay khi có ribbon và đặt lại nếu cần trong 2 giây sau đó; nếu sau 3 giây vẫn chưa có ribbon thì thôi. Việc theo dõi dừng khi thẻ đó không còn là thẻ đang hiện. Nếu hộp Mở bị hủy, dấu của nhóm được xóa ở lần `activate()` kế tiếp.
2. **Đặt trang trong vcl.** `hst::ribbon::GetRibbonPage` / `ShowRibbonPage` và `NotebookbarTabControlBase::HstShowPage`:
   - Dùng `SetCurPageId`, không dùng `SelectTabPage`, để không chạy handler chọn trang (ribbon gọn sẽ thả trang đè lên tài liệu), rồi gọi `Resize()` để layout xong ngay khi cửa sổ còn ẩn.
   - Chỉ đổi trang khi thẻ ribbon đó đang hiện trong ngữ cảnh hiện tại và đang bật. Thẻ ngữ cảnh của tài liệu khác (ví dụ Bảng) thì giữ nguyên ribbon của thẻ mới.
   - Trạng thái nút (Đậm, cỡ chữ...) đã là của tài liệu mới vì controller của ribbon gắn với frame của chính nó.
3. **Trình bày sớm, không lộ trạng thái dở dang.**
   - Linux (gtk3): `activate()` vẽ cửa sổ mới; kích hoạt frame (`focus`) chạy trong một Idle `POST_PAINT`. Với gtk3, nguồn vẽ có ưu tiên glib 120, cao hơn scheduler của vcl (300), nên cửa sổ được vẽ lên màn hình trước khi kích hoạt. Một Timer 100 ms chạy song song với Idle đó, cái nào đến trước thì kích hoạt, để cửa sổ đang vẽ lại liên tục (ví dụ có hình động) không giữ việc kích hoạt quá lâu. Có kiểm tra để lượt chuyển cũ không kích hoạt nhầm khi đã có lượt chuyển mới.
   - Windows: đo trên HST5 cho thấy cửa sổ thẻ đang ẩn chưa có sidebar; sidebar chỉ được thêm khi frame được kích hoạt, làm vùng tài liệu hẹp lại và trang dịch sang trái. Nếu trình bày trước rồi mới kích hoạt, màn hình lộ hai ảnh trung gian. Vì vậy trên Windows frame được kích hoạt ngay khi cửa sổ còn bị che (DWM cloak), rồi một Idle `POST_PAINT` vẽ, chờ DwmFlush và bỏ che, tức là sau layout và vẽ do kích hoạt gây ra nhưng trước việc nền của tài liệu lớn (1.0.4 chờ tới idle thấp nhất).
   - Khi đóng một thẻ ẩn đã sửa, vẫn kích hoạt ngay vì hộp hỏi lưu cần frame đó.
   - macOS giữ thứ tự cũ, vì nhóm thẻ toàn màn hình native là việc riêng.
4. **Không đụng tới:** danh sách thẻ/nhóm ribbon, thanh trạng thái, Start Center, `SfxNotebookBar.cxx` (nhánh Sheets giao diện đang sửa tệp này), menubar và cơ chế park/cloak của 1.0.4.

## Rủi ro và cách kiểm

- Sau khi đã trình bày, kích hoạt có thể vẽ lại vài vùng (caret, sidebar). Lượt đo thời gian đếm các khung hình trung gian ở cả dải ribbon và dải tài liệu (gồm thanh tab sidebar).
- Phím bấm ngay sau khi chuyển rơi vào cửa sổ mới, vì cửa sổ này đã có focus của hệ điều hành. Lượt chuyển liên tiếp đã có kiểm tra như ở bước 3.
- Kiểm thử:
  - Unit: `CppunitTest_framework_hst_documenttabribbon`.
  - Runtime Linux: `check-ribbon-stable-tab-switch.py`, với ba lượt gdb, trạng thái AT-SPI và thời gian.
  - Runtime Windows: `check-windows-ribbon-stable-tab-switch.py`, với ba lượt trạng thái MSAA, DXGI từng khung hình và HST Office tổng.
  - Hồi quy: `check-document-tabs.py`, gồm tách thẻ, đóng thẻ, khôi phục.
