# Báo lỗi 1.0.3 Windows HSTO-000047 và HSTO-000048: hai crash thật, đã sửa trên fix/error-report-47-1.0.4 (23/11/2026)

## Kết luận

Nhánh `fix/error-report-47-1.0.4` (449d5307, bc076257, 17e339f5) sửa cả hai crash 1.0.3 Windows mới; cả hai đều còn
trên main `a5e28a9c`. #48 được phân tích ở mục riêng bên dưới. Phần còn lại của mục này nói về #47.

HSTO-000047 là crash thật của 1.0.3. Mã trên origin/main `a5e28a9c` (1.0.4) vẫn còn lỗi này, nên em đã sửa trên nhánh
`fix/error-report-47-1.0.4`.

- Người dùng mở menu chuột phải của một tệp trong Start Center và chọn "Xoá khỏi danh sách" (Remove from list).
- `HstStartCenterWindow::ReloadFiles` thay `aFiles` bằng danh sách mới trước, rồi `FillLists` mới tìm tệp đang có tiêu
  điểm. Nó tra tệp đó bằng chỉ số hàng của danh sách cũ (`aRecent`/`aPinned`) trong danh sách mới, vốn đã ngắn hơn.
- Nếu hàng có tiêu điểm là hàng cuối, chỉ số trỏ quá cuối vector. `OUString aURL` lúc đó là rác, nên office bị access
  violation trong `rtl_uString_acquire`.
- Nếu không phải hàng cuối, office không crash nhưng tiêu điểm nhảy sang tệp khác.
- "Xoá danh sách gần đây" cũng đi đường này: danh sách mới rỗng, nên chỉ cần tiêu điểm ở hàng thứ 2 trở xuống là crash.

Lỗi này không trùng với lỗi "Sheets lưới trắng khi tạo bảng tính từ Start Center"
(`fix/sheets-blank-cells-linux-1.0.4`). Hai lỗi có triệu chứng và đường mã khác nhau.

## Báo lỗi mới từ 22/11 (status `new`)

| Mã | Nhận (giờ VN) | Bản / HĐH | Ứng dụng | Tóm tắt | Xếp loại |
|---|---|---|---|---|---|
| HSTO-000044 | 22/11 06:18 | 1.0.2 / Win 10 19045 | Start Center | Phiên 06:00:40 không đóng; heartbeat cuối 10 s sau khi mở; phát hiện 17 phút sau; 0 tài liệu; không có chữ ký | Không đủ dữ liệu. Start Center của 1.0.2 là bản cũ (BackingWindow), nên không liên quan #47. Khác máy với #47 (install_id khác) |
| HSTO-000045 | 22/11 15:21 | 1.0.1 / Win 10 19045 | – | Phiên 21/11 14:50 không đóng, phát hiện 22/11 15:18 (~24 giờ); 0 tài liệu | Như #19/#23 (tắt máy qua đêm, đã xử lý từ 1.0.2) |
| HSTO-000046 | 22/11 20:49 | 1.0.1 / Win 11 26200 | Sheets | Phiên 20:28 không đóng, phát hiện 20:48; 1 tài liệu Sheets, có đề nghị khôi phục | Không đủ dữ liệu: 1.0.1 không có heartbeat và chữ ký |
| **HSTO-000047** | 23/11 07:57 | **1.0.3** / Win 10 19045, vi-VN, 100 %, Skia raster | Start Center | AV c0000005 `sal3.dll+0x46a60`, ngay sau khi cập nhật 1.0.2 → 1.0.3 | **Lỗi thật**, đã sửa trên nhánh |
| **HSTO-000048** | 23/11 08:17 | **1.0.3** / Win 11 26200, vi-VN, Skia raster | – (crash trước khi mở được gì) | Crash vài giây sau **mỗi** lần mở: 5 lần trong khoảng 01:10–01:16 UTC, không phiên nào có heartbeat. Ngoại lệ C++ e06d7363 không được bắt, ném từ `cppuhelper3MSC.dll` | **Lỗi thật** (chuyện máy người dùng không tải được DLL biến thành crash ở mọi lần mở), đã sửa trên nhánh |

Phân loại chung: (a) đã sửa trong bản trước, (b) lỗi thật, (c) môi trường hoặc không đủ dữ liệu. Theo cách này: #44 và
#46 là c; #45 là a (đã xử lý từ 1.0.2); #47 và #48 là b, sửa trong 1.0.4 bằng nhánh `fix/error-report-47-1.0.4`,
**chưa có trên main `a5e28a9c`**. Không báo lỗi nào trùng với "Sheets lưới trắng" hay "chọn đoạn văn rồi xoá không được
trong Writer".

Lần truy vấn lại theo yêu cầu của S0 (khoảng 09:00) chỉ thấy thêm #48, nhận lúc 08:17. Em chưa thấy báo lỗi nào nhận
khoảng 09:00. Kết quả truy vấn cuối cùng ở mục "Câu hỏi còn mở".

Các báo lỗi #38–#43 (20–21/11, bản 1.0.2) cũng đang `new` nhưng nhận trước 22/11, nên em không xếp loại lại ở đây.

## HSTO-000048: crash ngay mỗi lần mở vì không tải được `oleautobridgelo.dll`

Ký hiệu hoá (MSI v1.0.3):

| Khung | Hàm | Cách nhận diện |
|---|---|---|
| `KERNELBASE+0xc569a`, `VCRUNTIME140+0x5277` | `RaiseException` / `_CxxThrowException` | e06d7363 là mã ngoại lệ C++ của MSVC |
| `cppuhelper3MSC+0x9c759` | Hàm tải thư viện component (0x9c1c0), đúng nhánh `throw` sau chuỗi `"loading component library <"` … `"> failed"` | `osl_loadModule` thất bại, sinh `CannotActivateFactoryException` |
| `+0x916d8` … `+0x8b261` | Service manager: tải implementation (`"com.sun.star.loader.SharedLibrary"`), rồi `createInstance` | Chuỗi trong hàm |
| `mergedlo+0x14d279a` | `Desktop::OpenClients_Impl`, ngay sau `createInstance("com.sun.star.bridge.OleApplicationRegistration")` | Literal tại 0x14d277b; cùng hàm có `--nologo`, `OOO_EXIT_POST_STARTUP` |
| `+0x21740dc`, `+0x25b913c`, `vclplug_winlo`, `USER32` | Sự kiện người dùng của vòng thông điệp | Đây là user event `OpenClients_Impl` lúc khởi động |

`services.rdb` của 1.0.3 ánh xạ `OleApplicationRegistration` tới `$LO_LIB_DIR/oleautobridgelo.dll`. Mã upstream
`desktop/source/app/app.cxx:2004-2006` gọi `createInstance` cho `OleApplicationRegistration` và `EmbedServer` mà không
có `try`. Không patch HST nào đụng tới đoạn này, nên main `a5e28a9c` vẫn vậy. Chỉ cần Windows không tải được DLL này là
ngoại lệ thoát khỏi user event và office crash ở mọi lần mở.

Vì sao máy này không tải được DLL thì báo cáo không đủ dữ liệu để biết. Thông điệp ngoại lệ (có tên tệp và lý do) không
được ghi lại. Những gì đã kiểm:

- DLL có trong MSI.
- Mọi phụ thuộc của DLL đều là thứ mà `mergedlo.dll` cũng dùng, và `mergedlo.dll` đã tải được.
- Mọi binary trong MSI đều chưa ký (0/201), nên Smart App Control không thể chặn riêng DLL này.

Khả năng cao nhất là phần mềm diệt virus đã cách ly hoặc chặn riêng `oleautobridgelo.dll`. Khả năng thứ hai là cài đặt
bị thiếu tệp. Log chỉ có các phiên 1.0.3 từ 01:10 UTC, tức là máy cài mới. Máy này khác với máy của #47 (install_id
khác).

Bản sửa: `17e339f5`, patch mới `hst-windows-com-registration-no-start-crash.patch`, đặt cuối series. Mỗi lần đăng ký COM
được thử riêng trong `try`/`catch (const css::uno::Exception&)` kèm `TOOLS_WARN_EXCEPTION`. Hai component này chỉ phục
vụ COM automation và nhúng đối tượng office vào chương trình khác, nên khi lỗi thì office vẫn mở bình thường, chỉ thiếu
hai tính năng đó. Test: `tests/unit/test_windows_com_registration_no_start_crash.py` kiểm hunk của patch. Test đỏ khi
chưa có patch (1 error), xanh khi có (2 OK). Đường khởi động này chỉ có trên Windows và chỉ hỏng khi bản cài bị hỏng,
nên không viết được CppUnit đỏ/xanh trên Linux.

Giới hạn kiểm chứng: hàng đợi không cho build Windows `--no-package` (Windows luôn build MSI), mà việc này không được
build gói. Vì vậy đoạn mã `#ifdef _WIN32` này **chưa được biên dịch trên Windows**. Bản build Linux chỉ kiểm được patch
áp đúng vào cây. S0 sẽ biết bản này biên dịch được hay không khi build lại rc 1.0.4.

## Dòng thời gian HSTO-000047 (giờ VN, theo log của máy người dùng)

| Lúc | Sự kiện |
|---|---|
| 07:45:05–07:47:49 | Phiên 1.0.2 thoát bình thường (`exit`) |
| 07:55:32 | 1.0.3 `start` và `exit` trong cùng giây: lần chạy đầu sau khi cập nhật |
| 07:55:39 | 1.0.3 `start` |
| 07:55:49 | Heartbeat cuối: 0 tài liệu, ứng dụng đang hoạt động là "Trang bắt đầu" |
| giữa 07:55:49 và 07:56:27 | Crash: AV trong `sal3.dll`, trình bắt crash của office kết thúc tiến trình (exit 255) |
| 07:56:27 | Lần mở sau: "previous session ended: crash" |
| 07:57:39 / 07:57:46 | Hộp "HST Office" rồi hộp "Báo lỗi cho HASON TECH"; báo cáo gửi lúc 07:57:48 |

## Chuỗi bằng chứng

Em lấy MSI của bản phát hành v1.0.3 (sha256 `ee5329bc…`, khớp SHA256SUMS), giải nén bằng `msiextract`, rồi đối chiếu
offset bằng `.pdata`, bảng export/IAT và các chuỗi `.rdata`.

| Khung | Hàm (RVA) | Cách nhận diện |
|---|---|---|
| `sal3.dll+0x46a60` | `rtl_uString_acquire` (+0) | Export đúng địa chỉ |
| `mergedlo+0x11d3074` | `HstStartCenterWindow::FillLists` (0x11d3010) | `this->mxCanvas` (+0x48); gọi `ItemFile(maFocus@+0x8d8)` (0x11ccf20), rồi `rtl_uString_acquire(*pFocus)` = `pFocus->aURL`; sau đó gán `aQuery` (+0x278) |
| `0x11ccf20` | `HstStartCenterCanvas::ItemFile` | Part 4/5 được gộp về 3 (`itemOf`). Kiểm `nIndex < aRecent.size()` (+0x208/+0x210), trả `aFiles.data() + aRecent[n]*0x40` (+0x1f0). **Không kiểm `aRecent[n] < aFiles.size()`** |
| `+0x11d37dd` | `ReloadFiles` (0x11d3760) | Gọi `LoadRecentFiles` rồi `FillLists` |
| `+0x11d408f` | `ShowFileMenu` (0x11d3be0), nhánh `MENU_REMOVE` (đã inline `RemoveFromList`) | Có `PopupMenu::PopupMenu()` và `"file:"` (EnableItem). Ngay trước điểm trả về là `SvtHistoryOptions::DeleteItem(PickList, url, true)` (hàm dùng các literal `ItemList`/`OrderList`), xoá khỏi `aTimes` (băm ×37), rồi `ReloadFiles` |
| `+0x11df5c6` | `PendingActionHdl` | Hành động `"menu"` được đăng qua `PostUserEvent` |
| `+0x21740dc`, `+0x25b913c`, `vclplug_winlo`, `USER32` | `ImplWindowFrameProc` / sự kiện người dùng của vòng thông điệp Windows | Khớp với `PostUserEvent` |

Mã nguồn (`patches/libreoffice/hst-start-center-redesign.patch`, giống nhau ở v1.0.3 và origin/main `a5e28a9c`):

- `sfx2/source/startcenter/hststartcenterfiles.cxx`, `ReloadFiles`: `rModel.aFiles = LoadRecentFiles(); FillLists();`.
  Trong patch của main là dòng 3933–3937.
- `FillLists`: `mxCanvas->ItemFile(aFocus)` → `pFocus->aURL`, chạy trước khi `aRecent`/`aPinned` được dựng lại. Trong
  patch là dòng 3962–3964.
- `sfx2/source/startcenter/hststartcentercanvas.cxx`, `ItemFile`: `&maModel.aFiles[maModel.aRecent[aItem.nIndex]]`.
  Trong patch là dòng 2717–2727.
- `Command(ContextMenu)` gọi `SetFocusItem(aHit)` trên hàng được bấm chuột phải. Vì vậy tệp bị xoá chính là tệp đang có
  tiêu điểm. Nếu đó là hàng cuối của bảng (không lọc tìm kiếm), chỉ số cũ `n-1` bằng đúng kích thước mới, tức là quá
  cuối vector.

Các giả thuyết em đã loại:

1. Crash do cập nhật hoặc profile cũ khi mở lần đầu sau cập nhật: không đúng, vì stack nằm trọn trong đường xử lý menu
   tệp của Start Center.
2. Race với luồng đọc thời gian tệp (`RecentFileTimes`): không đúng, vì stack chạy trên luồng chính, trong
   `ShowFileMenu` → `ReloadFiles`, và callback thời gian không có trên stack.
3. Lỗi giống "Sheets lưới trắng" (bộ đệm kép của frame): không đúng, vì 0 tài liệu, không có Sheets, và hàm khác.

## Bản sửa

Nhánh `fix/error-report-47-1.0.4` (tách từ origin/main `a5e28a9c`, đã push, chưa merge):

- `449d5307` test(start-center): thêm 2 test vào `CppunitTest_sfx2_hst_startcenter`.
  - `testReloadKeepsFocusedFile`: đặt tiêu điểm ở hàng 2, xoá tệp ở hàng 1 khỏi lịch sử, rồi dispatch
    `vnd.org.libreoffice.recentdocs:ClearRecentFileList` để đọc lại. Tiêu điểm phải ở lại đúng tệp cũ. Với mã cũ,
    tiêu điểm nhảy sang tệp khác.
  - `testClearListWithFocusedFile`: đặt tiêu điểm ở hàng cuối, xoá sạch lịch sử, rồi dispatch như trên. Với mã cũ,
    office đọc từ vector rỗng và crash (SEGV).
- `bc076257` fix(start-center): `ReloadFiles` lấy URL của tệp đang có tiêu điểm (`FocusedFileURL()`) trước khi thay
  `aFiles`, rồi gọi `FillLists(rFocusURL)`. `FillLists()` không tham số vẫn dùng cho tìm kiếm và `refill`, vì ở đó
  `aFiles` không đổi.

Kết quả test qua hàng đợi (Linux, `--no-package --test CppunitTest_sfx2_hst_startcenter`):

- Đỏ `q261123-081558-b5b6` @449d5307: `testClearListWithFocusedFile` bị Segmentation fault.
- Đỏ `q261123-084711-0eba` @449d5307, chạy riêng `testReloadKeepsFocusedFile`: hststartcenter.cxx:481, kỳ vọng
  "Kế hoạch ngân sách 2027.xlsx", thực tế "Báo cáo tổng kết quý 3.docx" (tiêu điểm nhảy sang tệp khác).
- Xanh `q261123-081732-4e70` @bc076257: CppunitTest_sfx2_hst_startcenter đạt toàn bộ (1/1 target).
- Kiểm cả nhánh `q261123-090113-5b3c` @17e339f5 (có thêm patch của #48): patch áp đúng (`applied: hst-windows-com-registration-no-start-crash.patch`), CppunitTest_sfx2_hst_startcenter đạt.

Xung đột khi gộp: `fix/sheets-blank-cells-linux-1.0.4` cũng sửa cùng tệp patch. Nó đổi dòng đầu hunk
`@@ -0,0 +1,N @@` của `sfx2/qa/cppunit/hststartcenter.cxx` (840 → 857), còn nhánh này đổi dòng đó 840 → 909. Khi gộp
nhánh thứ hai sẽ có xung đột ở đúng dòng đó. Cách giải: giữ cả hai đoạn test, rồi đặt N = 926
(840 + 17 + 69). Các hunk khác không chồng nhau, vì nhánh này không sửa `hststartcentercanvas.cxx`.

## Ảnh hưởng tới phát hành 1.0.4

- Gói 1.0.4 đang kiểm (main `a5e28a9c`) vẫn crash khi xoá tệp ở hàng cuối khỏi danh sách gần đây, hoặc khi xoá cả
  danh sách lúc một hàng tệp không phải hàng đầu đang có tiêu điểm. Thao tác này phổ biến, và Start Center là màn hình
  đầu tiên người dùng thấy.
- #48: nếu một máy không tải được `oleautobridgelo.dll`, cả 1.0.3 lẫn main hiện tại đều không dùng được trên máy đó.
  Bản sửa chỉ thêm `try`/`catch`, rủi ro rất thấp.
- Em đề nghị gộp nhánh vào rc/1.0.4 trước khi phát hành. Bản sửa nhỏ, chỉ đổi thứ tự đọc tiêu điểm, không đổi giao
  diện, chuỗi hay ABI ra ngoài sfx2.
- Không có bản vá ngắn hơn ở phía người dùng. Cách tránh tạm thời: đừng xoá tệp ở hàng cuối bằng menu chuột phải.

## Phòng tái diễn

- Gốc của lỗi là thiết kế: `aRecent`/`aPinned` lưu chỉ số vào `aFiles`, nên mỗi lần thay `aFiles` mà chưa dựng lại hai
  danh sách đó thì chỉ số bị lệch. Đến nay chỉ `ReloadFiles` thay `aFiles`. Nếu sau này có chỗ khác cũng thay, cần tìm
  tiêu điểm trước hoặc giữ URL thay cho chỉ số.
- Trình giám sát: chữ ký crash 1.0.3 có offset trong `mergedlo`. Nên nhóm báo lỗi theo hàm (bằng `.pdata` của MSI phát
  hành) để thấy ngay khi có lỗi lặp lại ở máy khác.

## Câu hỏi còn mở

0. Truy vấn lại lúc 09:23 (read-only): sau #47 chỉ có #48. Nếu chủ dự án thấy một báo lỗi khoảng 09:00, có thể nó chưa
   tới máy chủ (máy người dùng gửi lại sau), hoặc đó chính là #48.

1. #48: không biết vì sao máy không tải được `oleautobridgelo.dll`. Nên ghi thông điệp của ngoại lệ C++ (tên tệp và
   lý do) vào ghi chú lỗi đầu tiên, và nên hỏi người dùng xem có phần mềm diệt virus nào đã cách ly tệp không. Đoạn mã
   sửa của #48 chưa được biên dịch trên Windows; S0 sẽ biết khi build lại rc.
2. Em chưa tái hiện trên Windows thật (HST5 đang được tác tử kiểm 1.0.4 dùng). Chuỗi bằng chứng từ stack đã đủ để kết
   luận và test Linux đã tái hiện crash. Nếu S0 muốn kiểm trên máy thật, có thể chạy trên HST5 khi máy rảnh: mở 1.0.3,
   bấm chuột phải hàng cuối của bảng gần đây, chọn "Xoá khỏi danh sách".
3. Thứ tự gộp với `fix/sheets-blank-cells-linux-1.0.4`: S0 hoặc integrator cần chỉnh dòng đầu hunk như mô tả ở trên.
