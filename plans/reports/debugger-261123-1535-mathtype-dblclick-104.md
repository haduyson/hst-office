# Bấm đúp MathType trên HST5 với 1.0.4 (25d74d35): vì sao lượt 13:25 hiện hộp "Thông tin", 23/11/2026

## Kết luận
- **Bản build 1.0.4 không có lỗi. Lỗi nằm ở cách script kiểm thử mở tài liệu.** Trên HST5, với 1.0.4.10000 đang cài (MSI run 45105329149), probe sáng nay `mt_probe2.py --scenario dblclick` vẫn mở được MathType. Thử 5 lượt, cả 5 đều đạt.
- Script chiều nay `t104-verify.py` mở tài liệu bằng `desktop.loadComponentFromURL(...)` gọi thẳng từ luồng cầu nối URP (`C:\hst-test\v104\runtime\windows_gui.py:327`), không có `OnMainThread`. Vì vậy các đối tượng OLE của tài liệu được nạp (OleLoad) trong apartment COM của luồng đó, không phải trong STA của luồng giao diện. Khi người dùng bấm đúp, luồng giao diện kích hoạt đối tượng thì `DoVerb` thất bại với `ERRCODE_SO_GENERALERROR`. Bản vá `hst-ole-activation-message.patch` đổi lỗi này thành hộp "Thông tin: Không mở được đối tượng nhúng này…". Upstream đã mô tả đúng hiện tượng này trong `embeddedobj/source/msole/olecomponent.cxx:76-81`: "opening a document in a handler thread, then trying to interact with the OLE object in GUI would fail".
- **Đã chứng minh bằng cách chỉ đổi một yếu tố**: cùng probe, cùng máy, cùng đối tượng, chỉ đổi cách nạp tài liệu.
  - Nạp trên luồng URP: hiện hộp "Thông tin", MathType không chạy.
  - Nạp trên luồng chính: MathType mở.
- Người dùng mở tệp bằng Tệp → Mở, bấm đúp trong Explorer hoặc Start Center. Các đường này đều nạp trên luồng chính, nên người dùng không gặp lỗi này.
- **Không chặn phát hành 1.0.4.** Bản sửa `fix/mathtype-regression-1.0.4` có trong gói: bấm đúp mở MathType, lưu lại vẫn còn 107 DSMT4 và 0 ProgID rỗng.

## Bằng chứng (HST5, 23/11, console qua `remote.py ui`, MathType 7.12.3 32-bit)
| Lượt | Thay đổi so với probe sáng nay | Kết quả |
|---|---|---|
| 15:44 out-dbl-104 | Không đổi gì (bản `mt_probe2.py` sáng nay) | **MathType mở**: "MathType - Equation in s011…docx" |
| 15:49 out-last | Chọn đúng đối tượng tester dùng ("Đối tượng108", 6108×575, công thức cuối ở trang 34) | MathType mở |
| 15:50 out-lastenter | Như trên, mở bằng Enter (LaunchOLEObj) | MathType mở |
| 15:54 out-r1sc | Có Start Center, tài liệu mở thành thẻ (không `--nodefault`, giống t104) | MathType mở |
| 15:58 out-r2vn | Tên tệp tiếng Việt "Thử MathType 1.0.4…docx" | MathType mở (MathType hiện "Th?" trên tiêu đề, không ảnh hưởng) |
| 15:59 out-r3sel | Giữ đối tượng đang chọn bằng API rồi mới bấm đúp (giống t104) | MathType mở |
| **16:04 out-r4urp** | **Chỉ đổi: nạp tài liệu bằng `loadComponentFromURL` trên luồng URP (giống t104)** | **Hộp "Thông tin" (SALSUBFRAME), không có MathType.exe**, đúng triệu chứng tester gặp |
| 16:06 out-r5main | Cùng lượt chạy, quay lại nạp trên luồng chính | MathType mở |

- Ở mọi lượt, probe đã định vị và bấm đúp đúng một điểm (1241,769) trên cùng một đối tượng. Lượt sáng nay cũng đã bấm vào "Đối tượng108", vì `first_object` lấy phần tử đầu của `getElementNames()`.
- Trạng thái máy không bị hỏng:
  - Registry 32-bit vẫn đúng như hôm qua: `HKCR\WOW6432Node\CLSID\{0002CE03…}` = "MathType 7.0 Equation", `LocalServer32` = `C:\Program Files (x86)\MathType\MathType.exe`, `InprocHandler32` = ole32.dll, ProgID `Equation.DSMT4`.
  - Khung 64-bit không có CLSID, và hôm qua cũng vậy.
  - HKCU không ghi đè. MathType.exe có mặt (2026.9.23.470), tự chạy được qua COM.
  - Chỉ còn một bản HST Office 1.0.4.10000.
- Tester ghi "1.0.3 cùng máy cũng lỗi". Thực ra gói đó chính là MSI 314f105a của lượt đạt lúc 06:40 (báo cáo 13:25, dòng 92). Cùng một MSI cho kết quả trái ngược. Điều này loại bỏ khả năng build lỗi và chỉ còn khác biệt về cách thao tác.
- `soffice-1.err` trong lượt t104 mt2 có `AttributeError: getShapeType` trong `formula_click.selected_class_id`. Lỗi xảy ra khi vùng chọn là văn bản có `getCount()==1` (SwXTextRanges). Ngoại lệ này đã được bắt, cú bấm đúp vẫn đi tiếp. Đây không phải nguyên nhân, chỉ làm bẩn log.

## Các giả thuyết đã loại
- **Bản sửa bị thiếu trong MSI 25d74d35:** loại. Bản cài này mở được MathType (lượt 15:44 và 16:06). Bản vá try/catch quanh `OleApplicationRegistration`/`EmbedServer` không liên quan.
- **Registry hoặc bản dùng thử MathType hỏng sau các lần gỡ/cài và lỗi 1603:** loại. Registry vẫn như hôm qua và MathType chạy bình thường.
- **Tệp/đối tượng, tên tệp tiếng Việt, Start Center/thẻ tài liệu, chọn bằng API trước khi bấm đúp:** loại (lượt r1–r3).
- **Cách nạp tài liệu (luồng URP so với luồng chính):** xác nhận (r4 và r5).

## Đề xuất sửa (không sửa vào main)
1. **Script kiểm thử, bắt buộc:** `WinOffice.load` trong runtime của t104 (`C:\hst-test\v104\runtime\windows_gui.py`, bản sao ad-hoc, không có trong repo) cần nạp tài liệu trên luồng chính. Có hai cách: gọi `uno_main_thread_load.load(...)` như `tests/runtime/windows_gui_office.py`, hoặc thêm `PropertyValue("OnMainThread", True)` vào `loadComponentFromURL`. Sau đó chạy lại mục 8 trên HST5.
2. **Code HST, tuỳ chọn, không gấp:** trong `formula_click.selected_class_id` (và `selected_embedded`), chỉ gọi `getShapeType()` khi `selection.supportsService("com.sun.star.drawing.Shape")`, để không còn traceback trong log mỗi lần bấm đúp vào văn bản. Không đổi hành vi.
3. Không cần sửa C++. Đối tượng OLE nạp ở luồng khác là giới hạn upstream đã biết. Các đường mở tài liệu của người dùng đều chạy trên luồng chính.

## Dọn dẹp
- HST5:
  - Đã xoá `C:\hst-test\dbg1535`. Không còn soffice, MathType hay python của tôi.
  - WindowsTerminal của chủ máy được thu nhỏ rồi khôi phục ở mỗi lượt (log "restored [397224]").
  - Khoá console lấy và trả theo 3 lượt (15:42–15:56, 15:56–16:01, 16:01–16:07), mỗi lượt dưới 20 phút. Không đổi tỉ lệ hiển thị.
  - Không nhập gì vào MathType: hộp License information chỉ đóng bằng WM_CLOSE.
- Không chạm HST4, HST1 hay USB token. Không build, không tạo worktree, không sửa repo.
- Log probe và các script đã sửa nằm ở `/tmp/claude-0/-home-office/9b7a3a59-b584-43cf-95a7-4b248497ec7a/scratchpad/dbg1535/` (`pull/*.console.txt`, `mt_probe2.py` có thêm `MT_PICK_SIZE`, `MT_WITH_START_CENTER`, `MT_KEEP_SELECTED` và `MT_URP_LOAD`).

## Câu hỏi còn mở
1. Ngoài mục 8, các mục khác của lượt 13:25 cũng dùng `loadComponentFromURL` trên luồng URP. Có cần chạy lại mục nào có đối tượng OLE hay lưu tệp không? (Bộ nhớ dự án: lưu qua URP cũng có thể treo với msole.)

Status: DONE
Summary: 1.0.4 (25d74d35) bấm đúp vẫn mở MathType trên HST5. Hộp "Thông tin" do script t104 nạp tài liệu trên luồng URP, nên đối tượng OLE nằm sai apartment COM. Đổi riêng yếu tố này thì tái hiện được lỗi, đổi lại thì MathType mở. Không chặn phát hành; chỉ cần sửa script kiểm thử để nạp trên luồng chính.
