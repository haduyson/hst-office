# macOS: hộp thoại modal HST bị che khi mở tài liệu mới ở chế độ toàn màn hình

Ngày 22/11/2026, khoảng 00:25 (Asia/Saigon). Nhánh `fix/macos-fullscreen-modal-1.0.3@1f50f47b` tạo từ origin/main, gồm 2 commit: 13ff9bdf và 1f50f47b. Chỉ sửa Python, không có patch C++.

## Kết luận

Nguyên nhân đã được chứng minh. Guard C++ (`hst-document-tab-modal-guard.patch`) mở tài liệu mới thành **cửa sổ riêng** khi cửa sổ hiện tại đang có hộp thoại modal. Ở chế độ toàn màn hình native của macOS, cửa sổ mới ("Không tên 3") đi vào **một Space toàn màn hình riêng** và được chuyển tới ngay. Cửa sổ cha ("Không tên 2") và hộp thoại con ("Văn bản hành chính") vẫn ở Space cũ. Hộp thoại vẫn giữ modal, nhưng người dùng không nhìn thấy nó.

- VCL không biết gì về việc này. Cửa sổ cha vẫn `visible=true` và không phát `windowHidden`, nên bộ theo dõi parent-hidden của bản sửa trước không chạy.
- `toFront` không làm macOS chuyển Space, dù gọi trên hộp thoại hay trên cửa sổ cha (orderFront). Hộp thoại có trở thành key window, nhưng vẫn nằm ngoài màn hình.

Bản sửa: chỉ trên macOS. Khi cửa sổ cha đang toàn màn hình mà có tài liệu mở thêm, hộp thoại **chuyển sang cửa sổ của tài liệu mới**, tức là cửa sổ đang ở Space người dùng đang xem. Nó kết thúc vòng modal rồi chạy lại trên cửa sổ đó với cùng model, nên dữ liệu đã nhập được giữ. Probe overlay trên dmg arm64 864eb920: ĐẠT ở cả cửa sổ thường lẫn toàn màn hình, và sau khi đóng hộp thoại vẫn gõ được vào tài liệu.

## Bằng chứng (`reports/evidence/macos-fullscreen-modal/`)

| Run | Bản | Kết quả |
|---|---|---|
| [44922182163](https://github.com/haduyson/hst-office/actions/runs/44922182163) | gốc | Toàn màn hình: sau khi mở thêm tài liệu, CG chỉ còn "Không tên 3" (id 201, 1024×768) kèm dải tiêu đề toàn màn hình riêng (id 202, y=-44). "Không tên 2" (168) và trình hướng dẫn (197) có `onscreen=false`. VCL vẫn báo "Không tên 2" `visible=true`. |
| [44924218348](https://github.com/haduyson/hst-office/actions/runs/44924218348) | gốc + dump NSWindow trong tiến trình | **Chứng minh:** "Không tên 3" (198) `fullscreen=true, on_active_space=true, tabbed_windows=[]`. "Không tên 2" (165) `visible=true, fullscreen=true, on_active_space=false`. Hộp thoại (194) có `parent=165`, `on_active_space=false`. Hai cửa sổ toàn màn hình độc lập, không chung native tab group, nên nằm ở hai Space khác nhau. Gọi `toFront` lên cửa sổ cha: hộp thoại `key=true`, nhưng vẫn `on_active_space=false`, `wizard-on-screen-after-parent-toFront=false`. |
| 44924218348 | overlay lần 1 (đưa cửa sổ cha rồi hộp thoại lên trước) | Toàn màn hình KHÔNG ĐẠT: hộp thoại là key nhưng ở Space khác. Giả thuyết "toFront kéo được về" bị loại. |
| [44925415141](https://github.com/haduyson/hst-office/actions/runs/44925415141) | overlay lần 2 (chuyển hộp thoại sang cửa sổ mới) | ĐẠT. Hộp thoại bị chuyển 2 lần vì OnNew và OnViewCreated cùng kích hoạt; đã sửa ở lần 3. |
| [44926283071](https://github.com/haduyson/hst-office/actions/runs/44926283071) | overlay lần 3 (13ff9bdf) | Cửa sổ thường: `wizard-on-screen-after-new-tab=true`, không chuyển hộp thoại, `typed-after-close=true`. Toàn màn hình: `wizard-on-screen-after-new-tab=true` (hộp thoại id 459 nằm trên "Không tên 3", xem ảnh), `new-document-on-screen-after-close=true`, `typed-after-close=true` (gõ vào "Không tên 3"). Log có đúng một dòng `parent moved-to-new-document`. Bản gốc chạy cùng lần: cửa sổ thường true, toàn màn hình **false**. |
| [44928297275](https://github.com/haduyson/hst-office/actions/runs/44928297275) | overlay bản cuối (1f50f47b: thêm gắn lại hook control sau khi chuyển) | Cửa sổ thường: true, `typed-after-close=true`. Toàn màn hình: `wizard-on-screen-after-new-tab=true`, `new-document-on-screen-after-close=true`, `typed-after-close=true`. Log có đúng một dòng `moved-to-new-document`; không có lỗi Python. Bản gốc chạy cùng lần: toàn màn hình **false**. |

Các giả thuyết đã loại:
- **Cửa sổ mới vào native tab group của cửa sổ cha** (`joinNativeFullScreenTabs`) và làm cửa sổ cha mất trạng thái chọn: loại, vì `tabbed_windows=[]` ở mọi cửa sổ.
- **`toFront` hộp thoại hoặc cửa sổ cha kéo được nó về**: loại, có run 44924218348 ở cả bản gốc lẫn overlay lần 1.
- **Hộp thoại bị đóng hoặc VCL ẩn nó**: loại. VCL vẫn báo nó visible và active; NSWindow vẫn `visible=true`, chỉ nằm ngoài Space đang xem.

## Bản sửa (`extensions/hst-vietnamese-tools/python/hst_office`)

- `dialog_on_screen.watch_new_documents(ctx, parent, is_open, move)`. Nếu không phải `darwin`, hàm trả về no-op ngay, không đăng ký gì. Trên macOS, nó nghe `theGlobalEventBroadcaster` để bắt `OnNew`/`OnLoad`/`OnViewCreated`. Điều kiện để chuyển hộp thoại: cửa sổ của tài liệu khác cửa sổ cha, và cửa sổ cha phủ cả màn hình (`covers_display`: kích thước ≥ `Toolkit.getWorkArea()`, vốn là toàn bộ màn hình). Khi đủ điều kiện, sau 1 giây nó gọi `move(window)` trên main thread, và chỉ gọi nếu hộp thoại vẫn là hộp thoại HST trong cùng và cửa sổ đích đang hiện.
- `dialogs.Dialog.execute`:
  - `move()` ghi lại cửa sổ đích rồi gọi `endExecute()`. Mỗi lần chạy chỉ chuyển một lần, và bỏ qua nếu đích chính là cửa sổ cha hiện tại.
  - Vòng lặp tạo lại `UnoControlDialog` với cùng model (`dispose` control cũ chỉ nhả model, không huỷ nó), `createPeer` trên cửa sổ mới, căn giữa, gắn lại listener, rồi `execute` lại.
  - Hook mới `on_moved`: gắn lại những gì đã gắn trên control (nếu không đặt thì chạy lại `on_ready`). NĐ30 (`wizard_nd30._moved`) detach/attach type picker và `ScrollBand.hook()`; `hook` được tách khỏi `attach` trong `wizard_scroll_band.py`.
  - `XDocumentEventListener` chỉ import trên macOS, trong `_new_document_listener`.
  - Phần căn giữa và gắn listener được tách sang `_attach`, không đổi thứ tự xử lý.
- Windows/Linux: luồng gọi giữ nguyên thứ tự (parent, createPeer, fit_edits, oversize, centre/listeners, on_ready, log, keep_in_front, watch_parent, execute, stop, on_closed, dispose). Hàm mới chỉ là no-op.
- Test: `tests/unit/test_dialog_on_screen.py` có thêm 6 test, tổng cộng 17 (OK):
  - darwin + toàn màn hình thì chuyển hộp thoại;
  - cửa sổ thường thì không chuyển;
  - không chuyển khi hộp thoại đã đóng, khi tài liệu đang ẩn, hoặc khi tài liệu chính là cửa sổ cha;
  - win32/linux không đăng ký listener;
  - `execute` chạy lại trên cửa sổ mới với cùng model, đúng một lần dù OnNew và OnViewCreated cùng đến, chạy lại `on_ready`, `dispose` một lần, gỡ listener;
  - NĐ30 gắn lại type picker và scroll band sau khi chuyển.

  Các test liên quan (`*dialog*`, `*tab*`, `*dispatch*`, `*startup*`, `*update_handler*`, `*nd30*`, `*wizard*`, `*mail_merge*`, `*citation*`): 524 test OK. Toàn bộ `tests/unit`: 3144 test, 1 lỗi `test_pdf_open.test_the_hold_refuses_termination`. Lỗi này có sẵn và phụ thuộc thứ tự chạy; chạy riêng thì OK.

Probe nằm ở nhánh `probe/macos-modal-hang`, head aaed2ff7. Các thay đổi:
- `scripts/macos/modal-probe-nswindows.py`: dump NSWindow trong tiến trình qua ctypes/objc;
- thử `toFront` lên cửa sổ cha;
- sau khi đóng hộp thoại, kiểm tài liệu mới còn trên màn hình và gõ phím vào được;
- overlay chỉ còn các tệp của bản sửa. Các bản sao cũ `dispatch.py`/`dialog_registry.py` đã xoá để không đè lên mã của dmg.

## Tệp đã đổi

- `extensions/hst-vietnamese-tools/python/hst_office/dialog_on_screen.py`
- `extensions/hst-vietnamese-tools/python/hst_office/dialogs.py`
- `extensions/hst-vietnamese-tools/python/hst_office/wizard_nd30.py`
- `extensions/hst-vietnamese-tools/python/hst_office/wizard_scroll_band.py`
- `tests/unit/test_dialog_on_screen.py`

## Rủi ro

- **Chỉ ảnh hưởng macOS khi cửa sổ cha đang toàn màn hình mà có tài liệu mở thêm trong lúc hộp thoại HST đang chạy.** Ngoài trường hợp đó, mã cũ chạy y nguyên.
- **Hộp thoại sau khi chuyển vẫn tác động lên tài liệu cũ** (ví dụ NĐ30 vẫn soạn vào "Không tên 2"), dù nó hiện trên tài liệu mới. Như vậy hơi lạ với người dùng, nhưng không treo và không mất dữ liệu. Sau khi đóng hộp thoại, người dùng ở lại Space của tài liệu mới.
- **Trạng thái chỉ có ở control, không lưu trong model, sẽ mất khi chuyển**: vị trí con trỏ, phần chữ đang chọn, ô đang có focus. Chữ, danh sách và checkbox thì nằm trong model nên được giữ.
- **Hộp thoại không đặt `on_moved` sẽ chạy lại `on_ready`** để gắn lại listener trên control mới. Ví dụ `citation_entry_dialog` sẽ `fill(item)` lại, và những gì người dùng vừa sửa trong lúc đó bị ghi đè bằng mục gốc. Đây là đánh đổi có chủ đích: mất vài chỉnh sửa vẫn hơn hộp thoại mất listener. Chỉ NĐ30 đã được probe trên macOS.
- **`covers_display` so với màn hình chính** (`getWorkArea`). Trên màn hình phụ có kích thước khác, toàn màn hình có thể không được nhận ra; khi đó hành vi quay về như bản 864eb920, tức lỗi vẫn còn trong trường hợp đó.
- **NSWindow của peer cũ còn tồn tại một lúc** (CG thấy 2 cửa sổ cùng tiêu đề, cái cũ `onscreen=false`) và biến mất khi hộp thoại đóng.
- **Hộp thoại của lõi LibreOffice** (không qua `dialogs.Dialog`) và welcome dialog không được bản sửa này phủ.

## Câu hỏi còn mở

- Chưa kiểm trên macOS 14 / M2 của người dùng và chưa có ai bấm tay thử. Probe chỉ chạy trên macOS 15.8.2 của runner.
- Có nên sửa thêm ở C++ để guard không tách cửa sổ riêng khi cửa sổ cha đang toàn màn hình, nhằm tránh tách Space ngay từ đầu? Việc này cần quyết định riêng và không làm trong 1.0.3.
- Chưa kiểm cách mở tài liệu bằng "+", từ Finder và từ launcher; probe dùng `loadComponentFromURL _blank`. Cả ba đều phát OnNew/OnLoad nên dự kiến cùng đi qua đường sửa này.

Status: DONE_WITH_CONCERNS
