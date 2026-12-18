# macOS: HST Office treo toàn bộ khi mở thẻ Writer mới (HST Office 1.0.2)

Ngày 21/11/2026 · nhánh `fix/modal-dialog-visible-parent-1.0.3@83f5b27f` (chỉ sửa Python, không có patch C++)

## Kết luận

Nguyên nhân đã được chứng minh trên máy macOS thật (GitHub runner macos-15, bản dmg 1.0.2 lấy từ run 43814629096, commit 9aa9a2fd):

1. Lệnh gây ra hộp thoại không nằm trên thanh thẻ. Đó là **HST ▸ "Văn bản hành chính"** (`org.hst.office.vi:Nd30Wizard`) chọn từ menubar macOS khi đang ở một thẻ Sheets. `MenuBarManager::Select` đẩy `AsyncMenuExecute`, rồi gọi `dispatch.Handler.dispatch` (Python). Vì tài liệu không phải Writer, `_frame_for` mở một tài liệu Writer mới bằng `loadComponentFromURL("private:factory/swriter", "_blank")`. Tài liệu này trở thành **thẻ Writer mới**, nên người dùng thấy "mở thẻ Writer". Ngay sau đó, vẫn trong lệnh menu ấy, trình hướng dẫn NĐ30 chạy modal với cha là cửa sổ của thẻ Writer mới đó.
2. Trên macOS, hộp thoại là child window của cửa sổ cha. Khi một thẻ khác mở trong cùng cửa sổ (nút "+", Tệp ▸ Mới, mở tệp từ Finder hay launcher, hoặc bấm HST ▸ NĐ30 lần nữa vì lần đầu chậm), `DocumentTabGroup` sẽ park thẻ đang chứa trình hướng dẫn. Bản patch `hst-macos-tab-windows` thực hiện việc park bằng `orderOut`, và macOS ẩn luôn child window theo cửa sổ cha. VCL vẫn coi hộp thoại là visible và vẫn ở trong `Dialog::Execute`. Kết quả: hộp thoại không nằm trên màn hình, nhưng đầu vào của cả ứng dụng bị chặn. Ứng dụng không sập, CPU thấp, log trống. Đây đúng là trạng thái người dùng mô tả.

## Bằng chứng

| Lần chạy | Kết quả |
|---|---|
| mac run 44843837715, bản gốc (windowed và fullscreen) | Sau khi chọn HST ▸ NĐ30 từ thẻ Sheets, trình hướng dẫn hiện ra. Sau khi mở thêm một thẻ Writer, cửa sổ "Văn bản hành chính" (id 76, 623×681 ở (0,25)) có `onscreen=false`, trong khi VCL báo `visible=True`. Thẻ chứa nó (Không tên 2) đã bị park. |
| cùng run, `sample` luồng chính | `AsyncMenuExecute → pyuno::Adapter::invoke → PyUNO_callable_call → UnoDialogControl::execute → Dialog::Execute → Application::Yield`, khớp với stack của người dùng. |
| cùng run, gọi `XTopWindow.toFront()` qua UNO | Hộp thoại trở lại màn hình (`onscreen=true`) ở cả hai chế độ. Đây là cơ sở cho phần sửa. |
| mac run 44843837715, bản đã sửa (overlay Python) | Sau khi mở thêm thẻ, trình hướng dẫn vẫn trên màn hình (id 303, đã căn giữa ở (200,26)). Log có dòng `INFO dialog: modal 'Văn bản hành chính' from Nd30Wizard, parent requested`. |
| mac run 44842914015 (fullscreen, vô tình bấm 2 lần) | Hai trình hướng dẫn mở ra. Cái thuộc thẻ bị park nằm ngoài màn hình (id 163). Sau khi đóng cái còn thấy được, ứng dụng ở đúng trạng thái treo như người dùng gặp. |

Kích thước cũng khớp. Cửa sổ 720×552 ở (0,0) trong báo cáo của người dùng là trình hướng dẫn NĐ30: 570×330 AppFont, theo font hệ thống của máy (runner 1024×768 cho 623×681). Vị trí (0,0) là hành vi bình thường của hộp thoại dựng bằng code: chúng được đặt ở góc trên trái cửa sổ cha, không phải dấu hiệu lỗi.

Các giả thuyết đã loại:
- **Nút "+" trên thanh thẻ tự mở hộp thoại Python.** Nút này chỉ đi qua `DocumentTabGroup::newTab → DispatchHdl → lcl_dispatch(private:factory/*)`, không đi qua `AsyncMenuExecute` và không gọi Python. Nó chỉ là tác nhân park thẻ.
- **Job OnNew/OnLoad hoặc lời nhắc khởi động** (welcome, default apps, update, banner, mail merge). Các job đó chạy qua `AsyncCallback` chứ không phải `AsyncMenuExecute`. Các lời nhắc khởi động cũng bị bỏ qua khi người dùng đã bắt đầu làm việc (`startup_activity`).
- **`setVisible(False)` trước `createPeer`.** Hộp thoại vẫn hiện bình thường khi thẻ cha không bị park (run 44842914015, chế độ windowed).

Bằng chứng lưu tại `reports/evidence/macos-tab-open-hang/`. Kịch bản probe nằm ở nhánh `probe/macos-modal-hang` (`scripts/macos/modal-probe*.{sh,py,swift}`; workflow `macos-tab-probe.yml` chạy với `--ref`).

## Module windows và các hệ điều hành khác

- **Module windows** (cửa sổ chỉ Writer hoặc chỉ Sheets): cùng cơ chế. Bất kỳ cửa sổ nào có thẻ, khi một thẻ đang chạy hộp thoại HST bị park vì có tài liệu khác mở vào cửa sổ đó (Finder, launcher HST Writer/Sheets, "+"), đều gặp lỗi này trên macOS. Áp dụng cho mọi hộp thoại tạo qua `dialogs.Dialog`, không chỉ NĐ30. Riêng NĐ30 gọi từ một cửa sổ Sheets độc lập thì mở Writer sang cửa sổ Writer, nên không tự park chính nó.
- **Linux (gtk3, Xvfb, gói deb 1.0.2):** đã chạy cùng kịch bản. Thẻ cha bị park nhưng trình hướng dẫn vẫn được map, không treo (`out-linux-stock.log`). Bản sửa chạy đúng: lệnh được hoãn, hộp thoại căn giữa (101,79), có dòng log (`out-linux-fix.log`).
- **Windows (HST5, admin extract MSI 1.0.2, không cài, không gửi phím/chuột):** cùng kịch bản (lệnh NĐ30 phát từ user event trong office, sau đó mở thẻ Writer khác). Bản gốc: thẻ "Không tên 2" bị park nhưng trình hướng dẫn vẫn `IsWindowVisible=true` ở (0,0), **không treo** (`windows-hst5-stock.json`). Bản sửa Python: trình hướng dẫn được căn giữa (382,166), vẫn hiện và nằm trên cùng sau khi mở thẻ mới (`windows-hst5-fixed.json`). Khoá console giữ khoảng 10 phút rồi đã xoá; không đổi display scaling; đã xoá `D:\hst-test\modal102`.

## Phần sửa (Python, `extensions/hst-vietnamese-tools`)

- Module mới `hst_office/dialog_on_screen.py`, được `Dialog.execute` gọi:
  - **Chọn cha đang hiển thị:** nếu cha được yêu cầu đang ẩn, dùng cửa sổ của frame hiện tại; nếu không có thì dùng cửa sổ đang active.
  - **Căn giữa** hộp thoại trên cửa sổ cha.
  - **Ghi `diag_log`** gồm tiêu đề hộp thoại, lệnh đã mở nó và loại cha được chọn.
  - **Đưa hộp thoại lên trước** (`toFront`) sau 0,3 / 1 / 2,5 giây, và mỗi khi cửa sổ cha bị ẩn trong lúc hộp thoại đang chạy (`XWindowListener.windowHidden`). Chỉ làm vậy khi nó là hộp thoại HST trong cùng nhất và không có hộp thoại khác đang active, để không đè lên message box hay file picker do chính nó mở.
- `dispatch.py`: lệnh phải mở tài liệu mới trước (Nd30Wizard từ Sheets, ImportCsv từ Writer) giờ chạy khi thẻ mới đã hiện và tải xong (`run_when_settled`), không chạy bên trong lệnh menu nữa.
- Test: `tests/unit/test_dialog_on_screen.py` (11 test, OK). Các test liên quan (`test_dispatch_no_document`, `test_dialogs_fit_edits`, `test_startup_prompts`, `test_ui_language`, `test_update_handler`, `test_mac_app_location`, `test_error_report_install_id`, `test_appearance_options`) đều OK. Toàn bộ `tests/unit`: 2978 test, 1 lỗi `test_pdf_open.test_the_hold_refuses_termination`. Lỗi này có sẵn trên rc/1.0.3: phụ thuộc thứ tự chạy sau `test_dispatch_no_document`, chạy riêng thì pass.

## Phòng tái diễn

- Mỗi hộp thoại modal của HST giờ để lại một dòng log. Báo cáo lỗi sau này sẽ cho biết hộp thoại nào đang chặn và lệnh nào đã mở nó.
- Guard C++ (làm luôn trong 1.0.3 theo yêu cầu của S0): nhánh `fix/macos-modal-tab-park-guard-1.0.3@30f49464`, patch `hst-document-tab-modal-guard.patch` ở cuối series (vị trí 537), dry-run fuzz 0 trên trạng thái cuối series của các tệp liên quan. Phần này phủ cả hộp thoại của lõi LibreOffice.
  - `framework/inc/documenttabmodal.hxx` (mới, HST): `ownsModalDialog()` đọc bộ đếm modal của VCL (`Window::IsInModalMode`).
  - `DocumentTabGroup::chooseGroup`: cửa sổ đang có hộp thoại modal (cửa sổ người dùng đang làm việc hoặc cửa sổ module dùng gần nhất) không nhận thẻ mới; tài liệu mới mở ở cửa sổ riêng.
  - `DocumentTabGroup::park`: thẻ đang có hộp thoại modal không bị ẩn và không chuyển focus; timer 500 ms sẽ park nó sau khi hộp thoại đóng.
  - Hook trong tệp LibreOffice chỉ có 1 dòng: thêm test vào `Module_framework.mk`. `documenttabgroup.cxx/.hxx` là tệp của HST.
  - Test: `CppunitTest_framework_hstdocumenttabmodal`.
  - Quick check Linux: job `q261121-074418-c9f1` hoàn tất 08:16: `framework.build` thành công, `CppunitTest_framework_hstdocumenttabmodal` PASS (1 pass, 0 fail).
  - Chưa kiểm trên macOS: phải có dmg build từ nhánh này. Lệnh dispatch `desktop-macos.yml` từ phiên của tôi bị chặn (việc build full là của integrator), cần integrator chạy.

## Câu hỏi còn mở

- Phần sửa Python đã kiểm trên macOS 15.8 (runner), Linux và Windows 11 (HST5). Chưa kiểm trên macOS 14.6.1 / M2 của người dùng, và chưa có ai bấm tay để thử.
- Guard C++ chưa được kiểm trên macOS vì cần một dmg build từ `fix/macos-modal-tab-park-guard-1.0.3`. Sau khi có dmg: chạy `macos-tab-probe.yml --ref probe/macos-modal-hang -f run_id=<run> -f overlay=false`. Kỳ vọng: `wizard-on-screen-after-new-tab=true` và thẻ mới mở ở cửa sổ riêng.
- Chưa biết chính xác người dùng đã park thẻ bằng cách nào ("+", Finder, hay bấm hai lần); cả ba đi qua cùng một cơ chế.

Status: DONE_WITH_CONCERNS
Summary: Treo là do trình hướng dẫn NĐ30 bị macOS ẩn theo thẻ cha khi thẻ đó bị park. Đã chứng minh trên macOS runner, Linux và Windows không treo. Có hai lớp sửa: Python (đã kiểm trên cả 3 hệ điều hành) và guard C++ trong DocumentTabGroup (có cppunit, đã gửi quick check Linux).
Concerns: Guard C++ cần dmg build để kiểm trên macOS (integrator); chưa có kiểm thử tay trên macOS 14.
