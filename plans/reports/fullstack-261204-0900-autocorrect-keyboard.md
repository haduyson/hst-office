# Alt+Shift+F10 mở menu nút "Tùy chọn tự sửa" bằng bàn phím (HST Writer, 1.0.5)

Status: DONE_WITH_CONCERNS. Đỉnh nhánh fad6599e. CppunitTest_sw_core_doc PASS (57 test). Windows chưa kiểm thật.

**Kết quả.** Patch riêng `hst-autocorrect-options-keyboard.patch` nằm cuối `series`. Ngay sau khi Tự sửa vừa tạo danh sách, nút nổi đang hiện. Bấm Alt+Shift+F10 thì menu của nút mở ra với mục đầu (Hoàn tác đánh số tự động / Hoàn tác dấu đầu dòng tự động) được chọn sẵn. Dùng ↑/↓ để chọn, Enter để chạy, Esc để đóng. Khi menu đóng, con trỏ về lại văn bản. Bản thân phím này không làm ẩn nút. Đã kiểm thật trên Linux (Xvfb, GTK3) với bản build của nhánh: gõ "1. abc" rồi Enter, Alt+Shift+F10, Enter, thì danh sách bị bỏ, chữ "1. abc" trở lại, gõ tiếp "xyz" vào dòng mới. Esc đóng menu, danh sách và nút vẫn giữ. **Windows chưa kiểm thật**: theo chỉ đạo, tôi không build MSI riêng. Menu VCL (là loại menu Windows dùng) đã được CppUnit kiểm trên Linux svp, nhưng vẫn cần kiểm trên MSI chung (xem mục Còn mở).

## Nhánh, build

- Nhánh `feat/autocorrect-options-keyboard-1.0.5` tách từ `origin/rc/1.0.5-test` a36fab3f, đã đẩy lên. Commit: bbab10cc (tính năng), aa8064ba (menu VCL chọn sẵn mục đầu), fad6599e (sửa thứ tự sự kiện trong test). Tôi không gộp vào rc, không bump VERSION, không đụng main.
- Không có MSI, theo chỉ đạo của điều phối (DevServer quá tải; MSI chung build sau khi gộp rc lần hai). Không ký, không phát hành.
- Build Linux trên vm103:
  - `q261204-091402-6b1f` (build đầy đủ, bbab10cc): CppunitTest_sw_core_doc PASS. Cây cài đặt (instdir) chép từ slot dùng cho kiểm Xvfb. Lượt build có `--test` không sinh ra .deb.
  - `q261204-104150-eff1` (`--modules sw`, aa8064ba): 56/57 đạt. Test mới `testHstAutoCorrectOptionsMenuFromKeyboard` hỏng do chính test: phím Enter của test chạy trong vòng lặp menu trước sự kiện chọn sẵn mục đầu, nên Enter chỉ đóng menu. Đã sửa ở fad6599e (gửi phím chậm một vòng sự kiện, kiểm `IsHighlighted(0)`).
  - `q261204-105707-3d1a` (`--modules sw`, fad6599e, đỉnh nhánh): CppunitTest_sw_core_doc **PASS**, 57 test, gồm 2 test mới. Test bàn phím xác nhận menu VCL (svp) mở với mục đầu chọn sẵn và Enter hoàn tác danh sách.

## Thay đổi

| Tệp | Nội dung |
|---|---|
| `patches/libreoffice/hst-autocorrect-options-keyboard.patch` (mới, cuối series) | Lệnh `.uno:HstAutoCorrectOptionsMenu` (`FN_HST_AUTOCORRECT_OPTIONS_MENU = FN_FORMAT + 21`, SwTextShell; `FastCall = FALSE` nên bị tắt khi không có nút). `SwHstAutoCorrectOptionsWin::OpenMenu()` mở menu từ vòng lặp chính, giống như khi nhấp chuột. Trên VCL thì chọn sẵn mục đầu (GTK tự làm việc này). Con trỏ về văn bản khi menu đóng. `SwEditWin::KeyInput` không ẩn nút khi phím bấm đúng là phím của lệnh này, tra trong cấu hình phím tắt nên vẫn đúng nếu người dùng đổi phím. Tooltip của nút ghi kèm phím: "Tùy chọn tự sửa (Alt+Shift+F10)". Accelerators.xcu thêm `F10_SHIFT_MOD2` cho TextDocument và GlobalDocument, mọi hệ điều hành (macOS là Option+Shift+F10). WriterCommands.xcu thêm nhãn và tooltip. vi UI.po: "Menu tùy chọn tự sửa" / "Mở menu của nút Tùy chọn tự sửa cạnh danh sách vừa tự tạo khi nhập", đặt cạnh mục WriterCommands khác để cfgex đọc được. Có 2 CppUnit. |
| `patches/libreoffice/series` | Nối cuối. Patch phụ thuộc `hst-autocorrect-options-button.patch` và `-ribbon-switch.patch`. Gỡ được độc lập: không patch nào khác dựa vào nó. |
| `extensions/hst-vietnamese-tools/FeatureSearch.xcu` | Thêm node `autocorrectoptionsmenu` ở CUỐI nhóm Keywords, ngay sau `autolistwhiletyping` và `onlineautoformat`. Thứ tự và nhóm cũ giữ nguyên. |
| `extensions/hst-vietnamese-tools/help/phim-tat.html` | Thêm một dòng vào bảng "Phím tắt trong HST Writer". Trang website chưa đụng, vì trang này được đồng bộ khi phát hành. |
| `docs/SHORTCUTS-MSOFFICE.md`, `data/ribbon/shortcuts-office-parity.json` | Thêm dòng Writer Alt+Shift+F10, `via` là patch mới (216 dòng). |
| `tests/unit/test_autocorrect_options_keyboard.py` (mới) | 11 test tĩnh: vị trí trong series, tập tệp mà patch đụng, phím gắn ở cả hai module, không patch nào khác hay extension gắn trùng phím, dòng bảng parity, slot và trạng thái, giữ nút và trả con trỏ, chọn sẵn mục đầu, nhãn tiếng Việt, CppUnit, FeatureSearch ở cuối, bảng phím tắt. |

Mặc định Tự sửa giữ nguyên: tự tạo danh sách vẫn TẮT. Khi kiểm, tôi bật tạm bằng công tắc `.uno:HstAutoListWhileTyping` trong một hồ sơ người dùng mới.

## Chiến thuật phím (đã kiểm xung đột)

- `F10_SHIFT_MOD2` trước đây trống ở mọi module và ở Global trong Accelerators.xcu (đã áp cả series). Extension HST không dùng phím này, không patch nào khác gắn nó. `check-keytips-parity.py` báo 0 lỗi ở chế độ offline.
- Shift+F10 vẫn là menu ngữ cảnh: vcl `winproc.cxx` chỉ đổi F10 thành ContextMenu khi có Shift mà không có Alt/Ctrl.
- F10 đơn và Alt đơn vẫn thuộc về KeyTips hoặc thanh menu: `IsF10` trong `hst-ribbon-keytips-office.patch` chỉ nhận F10 không có phím bổ trợ, và nhấn Alt kèm một phím khác thì KeyTips không hiện. Trên Windows, `SC_KEYMENU` bị bỏ qua khi đang giữ Shift (salframe.cxx).
- Lệnh tắt khi không có nút (trạng thái được hỏi trước khi chạy), nên lúc đó bấm Alt+Shift+F10 không làm gì.

## Kiểm

| Kiểm | Kết quả |
|---|---|
| CppunitTest_sw_core_doc, q261204-091402-6b1f (bbab10cc) | PASS |
| CppunitTest_sw_core_doc, q261204-104150-eff1 (aa8064ba) | 56/57. Test bàn phím hỏng do thứ tự sự kiện trong test, đã sửa ở fad6599e |
| CppunitTest_sw_core_doc, q261204-105707-3d1a (fad6599e) | PASS, 57 test |
| Test Python: test mới + 18 tệp liên quan (feature search, keytips, parity, series, tooltip, vi, access keys, menubar, patch lint) | 148 OK |
| `check-keytips-parity.py` offline | 0 lỗi. Có `--tree` (cây tạm, chưa merge l10n) thì có 1 lỗi Calc PrintPreview, lỗi này cũng có trên rc khi chưa có patch của tôi |
| `check-ui-po-runs.py` | Patch mới đạt. Còn 1 lỗi có sẵn của `hst-autocorrect-ribbon-switch.patch` (xem Còn mở) |
| `check-doc-links.py`, `check-access-keys.py --strict` | ok |
| Linux Xvfb, GTK3, instdir của bbab10cc | Alt+Shift+F10 mở menu, mục đầu đã chọn sẵn; Esc đóng, giữ danh sách và nút; Alt+Shift+F10 rồi Enter thì ra "1. abc" không còn danh sách; gõ tiếp vào dòng mới. Chọn mục thứ hai bằng ↓+Enter chạy đúng "Ngừng tự động tạo danh sách" |
| Bản rc a36fab3f (đối chứng) | Alt+Shift+F10 không làm gì, nút bị ẩn |

Ảnh (`plans/reports/assets/autocorrect-keyboard-261204/`): `linux-gtk-alt-shift-f10-steps.png` (danh sách và nút → menu với mục đầu chọn sẵn → sau Enter → gõ tiếp), `linux-gtk-menu-open.png`, `linux-gtk-after-escape.png`, `linux-rc-before.png`.

## Còn mở

1. **Windows chưa kiểm thật.** Cần kiểm trên MSI chung: menu VCL có chọn sẵn "Hoàn tác đánh số tự động" không, Enter có hoàn tác không, và Windows có nuốt Alt+Shift+F10 không (theo mã thì không). Gợi ý kịch bản trên HST5/HST3: bật Xem lại ▸ Tự sửa ▸ Danh sách tự động; gõ "1. abc" rồi Enter; bấm Alt+Shift+F10, rồi Enter. Kết quả đúng: "1. abc" không còn danh sách, con trỏ ở dòng mới. Lặp lại với Esc, và với "- abc".
2. **Lỗi có sẵn trong patch đã đóng** `hst-autocorrect-ribbon-switch.patch`: hai mục vi của `.uno:HstAutoListWhileTyping` bị nối vào cuối UI.po, nằm ngoài dải WriterCommands, nên cfgex bỏ qua. Theo `check-ui-po-runs.py`, nhãn và tooltip của lệnh này trong menu Công cụ ▸ Tự động sửa và trong Tìm tính năng có thể vẫn là tiếng Anh (nhãn trên ribbon lấy từ notebookbar.ui nên không bị ảnh hưởng). CI `ci-quality.sh` cũng đang báo lỗi này trên rc. Tôi không sửa, vì nó ngoài phạm vi và nằm trong patch đã đóng. Cần quyết định: sửa patch cũ, hay thêm một patch nhỏ chuyển hai mục này.
3. Phím chỉ gắn cho Writer (TextDocument, GlobalDocument). Writer/Web không có.
