# Phím Alt (KeyTips), chữ gạch dưới của thẻ và phím tắt theo bộ văn phòng tham chiếu

Ngày 14/11/2026, theo quyết định của chủ dự án: "Phím Alt của thẻ hiệu ứng nên để giống như MS Office để cho người dùng quen thuộc, các phím tắt/phím nóng nên để giống MS office."

- Nhánh `fix/keytips-office-parity`, tạo từ `origin/rc/1.0.2-batch5`, đã merge `e425bde3` (Hiệu ứng), batch5 mới nhất và `a2a99d9d` (harness-no-blind-keys).
- Đã push, chưa merge. Đầu nhánh: `def579d3`. Đã thêm vào build train cho cả Linux và Windows. Worktree: `/home/wt-keytips`.
- Các commit chính:
  - `eb4ab9a2`: KeyTips, nhãn thẻ, phím tắt và bài kiểm tra.
  - `52dd9ae3`: sửa nút trùng trong `Accelerators.xcu`.
  - `ef535ecd`: tra KeyTip theo lệnh, bỏ phần tham số `?…`.
  - `0e915b32`: số 1–9 của thanh truy cập nhanh liền nhau, không nhảy số.
  - `c916520b`: sửa trên Windows, Alt và F10 nay hiện KeyTips.
  - `9d97a125`: trên Windows, khi đang hiện thanh menu cổ điển, Alt mở thanh menu.

## 1. Dữ liệu tham chiếu (HST4)

- **Bộ cài trên HST4:** Office 2021 LTSC 16.0.15601, 32-bit, chỉ có giao diện **tiếng Anh**. Không có gói vi-VN, nên KeyTips tiếng Anh được dùng làm chuẩn.
- **KeyTips:**
  - Lấy bằng UI Automation (`AccessKey`) trong phiên riêng của kiemtra. Dùng các bản dump chụp sáng 14/11 trên chính máy này (`ribbon-vs-msoffice-shots/raw`).
  - Đã gom thành `data/ribbon/office-keytips-reference.json`: chữ của mọi thẻ chính và thẻ ngữ cảnh, 904 nút cấp một, chữ của các nhóm khi thu gọn và phím tắt ghi trong chú giải.
  - Công cụ gom: `scripts/ribbon/extract-office-keytips.py`.
- **Phím tắt Word:** đọc trực tiếp hôm nay bằng `Application.FindKey` cho mọi tổ hợp Ctrl/Alt/Shift/F (195 phím).
- **Phím tắt Excel, PowerPoint:** hai ứng dụng này không có API tương tự. Phím được lấy từ chú giải trên máy (ví dụ "Bold (Ctrl+B)"). Một số dòng ghi nguồn `docs`, là danh sách phím tắt công bố của hãng.
- **Chữ của các thẻ:**

| Ứng dụng | Thẻ |
|---|---|
| Văn bản | F, H, N, G, P, S, M, R, W, Y |
| Bảng tính | F, H, N, P, M, A, R, W, Y |
| Trình chiếu | F, H, N, G, K, A, S, R, W, Y |

  Thẻ Draw là JI. Thẻ Record của trình chiếu là C.
- **Chưa có dump:** HST Draw/PDF không có ứng dụng tương ứng; các thẻ dùng chung (Trang đầu, Chèn, Xem lại, Xem, Trợ giúp, thẻ ngữ cảnh) được so với trình chiếu. Thẻ Developer, Shape Format, Header & Footer và Playback cũng không có dump: Developer chưa bật, Shape Format/Header & Footer/Playback chưa được chụp.

## 2. Đối chiếu (trước → sau)

### Chữ của thẻ, Alt+chữ

| Thẻ HST | Chữ tham chiếu | HST trước | HST sau | Trạng thái |
|---|---|---|---|---|
| Tệp tin | F | F | F | khớp |
| Trang đầu | H | H; nhãn gạch chữ R | H; nhãn không gạch chữ nào | đã sửa |
| Chèn | N | N; nhãn gạch C | N | đã sửa |
| Thiết kế (Writer, Slides) | G | G; nhãn gạch K | G | đã sửa |
| Bố cục / Bố trí trang | P | P; nhãn gạch B | P | đã sửa |
| Tham khảo | S | S; nhãn gạch M | S | đã sửa |
| Gửi thư | M | M; nhãn gạch I | M | đã sửa |
| Công thức | M | M; nhãn gạch N | M | đã sửa |
| Dữ liệu | A | A; nhãn gạch D | A | đã sửa |
| Chuyển tiếp | K | K; nhãn gạch Y | K | đã sửa |
| **Hiệu ứng** | A | A; nhãn "~Hiệu ứng" gạch **H** (trùng Trang đầu, phải có ngoại lệ) | A; không gạch | đã sửa, đã bỏ ngoại lệ |
| Trình chiếu | S | S; nhãn gạch U | S | đã sửa |
| Xem lại | R | R; nhãn gạch L | R | đã sửa |
| Xem | W | W; nhãn gạch X | W | đã sửa |
| Trợ giúp | Y | Y; nhãn gạch G | Y | đã sửa |
| Phần mở rộng | X (Add-ins) | X; nhãn gạch M/P | X | đã sửa |
| Thẻ ngữ cảnh | JT, JL, JP, JC, JO… | như tham chiếu; nhãn gạch H/G/N… | như tham chiếu, không gạch | đã sửa |

- Trong VCL, bộ nghe phím của KeyTips chạy trước mnemonic. Vì vậy Alt+H đã mở Trang đầu từ trước, nhưng chữ gạch dưới trên nhãn chỉ một phím khác.
- Bộ văn phòng tham chiếu không gạch dưới chữ nào trên nhãn thẻ. HST nay cũng vậy: nhãn thẻ ribbon tiếng Việt không còn `~`, sửa bằng `l10n/vi-overrides.jsonl` (68 dòng), không đụng `.ui`.

### Chữ của lệnh trong từng thẻ

| Ứng dụng | Lệnh có tương ứng | Đúng chữ tham chiếu (trước) | Đúng chữ tham chiếu (sau) |
|---|---|---|---|
| Writer | 155 | 81 | 155 |
| Sheets | 110 | 41 | 110 |
| Slides | 90 | 35 | 90 |
| Draw/PDF (thẻ chung) | 65 | 30 | 65 |

Số liệu có được bằng cách chạy lại thuật toán gán chữ trên `notebookbar.ui` của cây fresh-apply (`keytips_model.simulate`). Vài ví dụ:

- Xem lại ▸ Chú thích mới: L → **C**.
- Xem lại ▸ Chính tả: C → **S**.
- Dữ liệu ▸ Sắp xếp A→Z / Z→A: A/D → **SA/SD**.
- Slides Chèn ▸ Trang chiếu mới: I → **SI** (ở Trang đầu vẫn là I).
- Ảnh ▸ Cắt: C → **V**.
- Bố trí trang ▸ Lề: M; Thiết lập trang: SP.
- Writer Xem ▸ Thước: auto → **R**.
- Công thức ▸ Chèn hàm: auto → **F**.

Toàn bộ bảng ở `data/ribbon/keytips-office-parity.json` (420 lệnh).

### Phím tắt Ctrl/F (210 dòng, `data/ribbon/shortcuts-office-parity.json`)

| Ứng dụng | Khớp sẵn | Đổi cho khớp | Khác, có lý do |
|---|---|---|---|
| Writer | 56 | 6 | 11 |
| Sheets | 48 | 11 | 5 |
| Slides | 33 | 8 | 6 |
| PDF | 19 | 2 | 5 |

Các phím đã đổi, với lệnh bị thay ghi trong ngoặc. Lệnh bị thay vẫn còn trên ribbon hoặc menu, và được liệt kê trong `docs/SHORTCUTS-MSOFFICE.md`.

- **Writer:**
  - Ctrl+F2: xem trước khi in (thay Trường).
  - Ctrl+Shift+E: theo dõi thay đổi (thay "nhảy tới chú thích/neo").
  - Ctrl+Shift+8 / Ctrl+*: dấu định dạng.
  - Shift+F7: từ điển đồng nghĩa (thay tự kiểm tra chính tả).
  - Ctrl+Alt+F: chú thích cuối trang. Ctrl+Alt+D: chú thích cuối văn bản.
- **Sheets:**
  - Ctrl+F2: xem trước khi in (thay hộp thoại Hàm).
  - Shift+F3: Chèn hàm (thay xoay vòng kiểu chữ).
  - Shift+F9: tính lại (thay theo dấu ô tham chiếu).
  - Ctrl+5: gạch ngang chữ (thay giãn dòng 1,5).
  - Ctrl+Shift+F3: tạo tên. Shift+F2: chú thích.
  - Ctrl+9 / Ctrl+0: ẩn hàng / ẩn cột.
  - Alt+Shift+→ / ←: nhóm / bỏ nhóm.
  - Shift+F7: từ điển đồng nghĩa.
- **Slides:**
  - Alt+F8: Macro.
  - Ctrl+Shift+> / <: cỡ chữ.
  - Shift+F7: từ điển đồng nghĩa.
  - Shift+F9: lưới. Alt+Shift+F9: thước.
  - Ctrl+T: Phông chữ. Ctrl+Alt+V: Dán đặc biệt.
- **PDF:** F12 Lưu thành, Shift+F7 từ điển đồng nghĩa.

Còn khác, kèm lý do:

- F1: Trợ giúp do hệ điều hành mở, không qua bảng phím.
- Ctrl+F1: HST chưa có thu gọn ribbon (1.0.3).
- Word Ctrl+Shift+C/V và Ctrl+Alt+V: HST theo bản 2024 trở đi (Ctrl+Alt+C/V cho định dạng, quyết định đã ghi trong tài liệu), còn máy HST4 là bản 2021. Xem câu hỏi 1.
- Ctrl+Shift+A (chữ hoa): HST chưa có lệnh tương ứng.
- Shift/Ctrl/Ctrl+Shift+F12 của Word: phím cũ trùng Ctrl+S/O/P. HST giữ Dấu đầu dòng và Chèn bảng như đã ghi trong tài liệu.
- Excel Ctrl+E (Flash Fill) và Ctrl+Alt+L (áp dụng lại bộ lọc): HST chưa có lệnh.
- Excel Ctrl+Shift+F: HST giữ Tìm ngược; Định dạng ô dùng Ctrl+1.
- Slides và PDF không có xem trước khi in.
- PowerPoint Ctrl+Shift+C/V cho đối tượng: HST chưa có lệnh.
- Alt+F11 ngoài Writer và Sheets: HST chỉ có trình soạn VBA ở hai ứng dụng này.

## 3. Thay đổi

- **Patch mới, nối cuối `series`:**
  - `hst-ribbon-keytips-office.patch`:
    - Thêm bảng sinh tự động `sfx2/source/notebookbar/HstKeyTipOffice.hxx`, theo khóa "ứng dụng/thẻ/lệnh", với các hàm `preferred` và `prioritise`.
    - Sửa nhỏ `HstRibbonKeyTips.cxx`: tra chữ theo thẻ đang mở. Chữ tham chiếu được ưu tiên; chữ chung nào trùng tiền tố thì nhường và lệnh đó lấy chữ trống.
    - Lệnh được tra không kèm `?tham số` (yêu cầu của điều phối viên, phục vụ các nút mở hộp thoại kiểu `?Page`).
    - Patch được sinh bằng `scripts/patches/generate-keytips-office-parity.py`, có tùy chọn `--check`.
  - `hst-msoffice-shortcuts-parity.patch`: `Accelerators.xcu`.
- **Dữ liệu:**
  - `data/ribbon/office-keytips-reference.json`, `keytips-office-parity.json`, `shortcuts-office-parity.json`.
  - `l10n/vi-overrides.jsonl`: nhãn thẻ bỏ `~`.
  - `l10n/access-keys-exceptions.json`: bỏ 5 ngoại lệ "> Tabs", trong đó có ngoại lệ Alt+H của Hiệu ứng.
  - `l10n/access-keys-snapshot.json`: sinh lại từ cây fresh-apply có merge-vi và overrides. Snapshot Calc cũ cũng đã được làm mới.
- **Kiểm tra trong CI:** `scripts/check-keytips-parity.py` thuộc nhóm `scripts/check-*.py` nên tự chạy trong `ci-quality.sh`. Script báo lỗi khi:
  - chữ của thẻ khác bảng;
  - hai chữ trong một thẻ trùng tiền tố;
  - patch không được sinh lại sau khi bảng đổi;
  - một nhãn thẻ gạch dưới chữ mà Alt+chữ đó không mở thẻ;
  - một phím ở trạng thái "đổi" không có trong patch;
  - một patch sau đó hoặc tiện ích HST gán đè phím parity.

  Với `--tree`, script chạy lại thuật toán gán chữ trên `.ui` và đọc `Accelerators.xcu` của cây, kể cả nút khai báo trùng.
- **Unit test:**
  - `tests/unit/test_keytips_office_parity.py`: biên dịch C++ của header sinh tự động; có ca hồi quy cho nhãn "~Hiệu ứng", ca lệnh `?Page` và ca phím bị gán đè.
  - `test_vi_ribbon_terms.py`: cập nhật vì nhãn thẻ không còn `~`.
- **Kiểm tra trên máy thật:**
  - `tests/runtime/check-keytips-office-parity.py` (Linux, xdotool).
  - `tests/runtime/check-windows-keytips-office-parity.py` (Windows, phím thật qua lớp nhập có kiểm soát, chỉ gửi tới cửa sổ HST đã xác minh).
- **Tài liệu:** `docs/SHORTCUTS-MSOFFICE.md`.
- **Không đụng `.ui`** và mã bố cục ribbon. Chỉ `HstRibbonKeyTips.cxx` có thêm vài dòng, qua patch mới; đã báo điều phối viên.

## 4. Kiểm tra

| Bước kiểm tra | Kết quả |
|---|---|
| `fresh-apply2.sh /home/wt-keytips …` | dòng cuối `0` |
| `gla11y-fresh-tree.sh` | 0 lỗi fatal; ribbon layout 0 vi phạm |
| `check-keytips-parity.py` (offline / `--tree`) | 0 lỗi / 0 lỗi |
| `check-access-keys.py --strict` | 0 lỗi strict; `tab-bars` 0 xung đột; 0 ngoại lệ thừa |
| `check-access-keys.py --tree`, có hộp thoại | 3 lỗi strict, đều ở hộp thoại sẵn có (textimportcsv, tpviewpage, printdialog), không lỗi mới |
| `tests/unit` (toàn bộ, chạy như CI) | đều qua |
| `check-authored-lines.py` | 0 lỗi |
| Windows HST4, MSI build `q261114-124016-ff07` (52dd9ae3), phiên riêng của kiemtra | Đọc bảng phím qua UNO (`ShortCutManager`): **210/210 PASS**. `mergedlo.dll` chứa bảng KeyTip sinh tự động |

- **Bản build Linux đầu tiên lỗi.** `officecfg` báo `9_MOD1` của Sheets bị khai báo hai lần, vì nút này đã có giá trị riêng cho tiếng Đức và tiếng Thụy Điển. Đã sửa ở `52dd9ae3` và bộ kiểm tra nay bắt lỗi này.
- **Linux GUI**, bản build `q261114-144828-442a` (ef535ecd), Xvfb, tiếng Việt:
  - `check-ribbon-keytips.py`: **45/45 PASS**.
  - `check-keytips-office-parity.py`, chạy cả bốn ứng dụng: mọi thẻ mở đúng bằng chữ của bộ tham chiếu, kèm ảnh chụp từng thẻ; tên thẻ không còn gạch dưới.
  - Phím lệnh: Alt, R, C thêm chú thích; Alt, A, SA sắp xếp A→Z; Alt, N, SI và Alt, H, I mở danh sách bố cục, Enter thêm trang chiếu (giống bộ tham chiếu).
  - Phím tắt: Ctrl+Alt+F, Ctrl+Shift+E, Ctrl+5, Ctrl+9, Shift+F3, Ctrl+F2, Alt+F8, F12 đều đúng.
  - Lần chạy đầu có 5 FAIL, đều do bài kiểm tra: chú thích rỗng bị xoá khi nhấn Esc, kiểm tra xem trước khi in sai cách, và chưa biết SI mở danh sách bố cục. Đã sửa bài kiểm tra; chạy lại Writer, Slides và Sheets thì 0 FAIL.
  - Commit cuối đã được thêm vào build train (`train add`, Linux).
- **HST4 không chạy được phím thật.** Phiên kiemtra trên HST4 đang ngắt kết nối nên không có input desktop. Đã thử gửi phím bằng PostMessage kèm AttachThreadInput: VCL không nhận, kể cả một ký tự thường.
- **Phím thật chạy trên HST5,** ở phiên console, sau khi giữ khóa `console-lock`. Kết quả xem mục 5.

## 5. Kết quả phím thật trên Windows (HST5, phiên console, có khóa)

- **Trước khi sửa** (MSI 52dd9ae3, hai lần chạy lúc 16:05 và 16:35):
  - Phím tắt chạy đúng.
  - Alt không hiện KeyTips. Ảnh chụp cho thấy hàng thẻ không có chữ nào, và nhãn thẻ cũng không gạch dưới.
- **Nguyên nhân** (lỗi có sẵn từ 1.0.1/batch5, không do nhánh này gây ra):
  - Trên Windows, sau khi nhả Alt (và sau F10), VCL nhận SC_KEYMENU và gửi thêm một phím KEY_MENU (`vcl/win/window/salframe.cxx:4974`).
  - `HstRibbonKeyTips` coi KEY_MENU là "F10 lần nữa" nên đóng ngay các KeyTips vừa mở.
  - Đoạn mã Alt/F10 của 52dd9ae3 giống hệt batch5. Vì vậy 1.0.1 và batch5 cũng không có KeyTips trên Windows.
  - Đã thử chạy bản batch5 để đối chứng, nhưng lần chạy hỏng trong harness (UNO bị ngắt khi ứng dụng tự khởi động lại lần đầu) trước khi gửi phím.
- **Cách sửa** (`c916520b`, `9d97a125`, chỉ trên Windows, `#ifdef _WIN32`):
  - Phím KEY_MENU đi kèm ngay sau Alt/F10 được bỏ qua.
  - Khi đang hiện thanh menu cổ điển, Alt để KEY_MENU đi tiếp tới thanh menu, nên Alt mở thanh menu như trước.
  - GTK không đổi.
- **Sau khi sửa** (MSI `q261114-165229-aba0`, 9d97a125, 17:27–17:34): **10/10 PASS**.
  - Alt hiện chữ F H N G P S M R W Y X Q và số 1–6 của thanh truy cập nhanh.
  - Alt+N không gõ chữ nào vào văn bản.
  - Alt, R, C; Alt, A, SA; Alt, N, SI, Enter; Alt, H, I, Enter đều đúng.
  - Ctrl+Alt+F, Ctrl+Shift+E, Ctrl+5, Ctrl+9 và Ctrl+T (Slides) đều đúng.
  - Ảnh chụp ở `D:\hst-test\keytips2\out2` trên HST5.
- **Chưa chạy trên Windows:** Alt và F10 khi đang bật thanh menu cổ điển.
  - Bài kiểm tra đã sẵn sàng: `check-windows-keytips-office-parity.py --menubar` (commit 4241ea78). Nó đọc GetMenuBarInfo/fBarFocused để biết thanh menu có đang được chọn không, và chụp ảnh.
  - HST4 không chạy được: phiên kiemtra đang ngắt kết nối nên không có input desktop.
  - HST5 không chạy được: lúc 17:40 máy đổi khóa SSH (ED25519 SHA256:oy1tzsnZ… thay cho SHA256:gm/nXKK2…). Tôi không chấp nhận khóa mới khi chủ dự án chưa xác nhận, nên chưa kết nối.
- **Build train:** nhánh đã được thêm vào train cho cả Linux và Windows, đầu nhánh 4241ea78. `train add` không có tùy chọn ưu tiên.
- **Không dọn được thư mục thử trên máy Windows.** Lệnh xoá bị chặn bởi quyền thao tác. Các thư mục còn lại: `D:\hst-test\keytips` trên HST4; `D:\hst-test\keytips`, `keytips2`, `keytips-b5` trên HST5. Tất cả nằm trong vùng thử, không có tiến trình nào còn chạy.

## 6. Cập nhật 14/11 tối: quyết định của chủ dự án và thanh trình đơn cổ điển

- **Phím sao chép/dán định dạng của Writer** (Windows/Linux, `7c77ae81`), theo bộ Office 2021 trên máy tham chiếu:
  - Ctrl+Shift+C sao chép định dạng, Ctrl+Shift+V dán định dạng.
  - Ctrl+Alt+V mở Dán đặc biệt.
  - Ctrl+Alt+Shift+V dán văn bản thuần.
  - macOS giữ phím cũ.
  - Đã cập nhật bảng (211 dòng), tài liệu và patch.
- **Thanh trình đơn cổ điển:** sửa một lỗi có sẵn từ `hst-menubar-toggle`.
  - Trước đây `MenubarShown()` tìm thanh trình đơn bằng cách đi ngược lên từ hàng thẻ. Ribbon nằm trong border window, cạnh WorkWindow chứ không nằm trong nó, nên không bao giờ thấy thanh trình đơn.
  - Hậu quả: khi thanh trình đơn đang hiện, Alt, F10 và Alt+chữ vẫn mở mẹo phím.
  - Nay hàm lấy client của border window. Khi thanh trình đơn hiện, Alt, F10 và Alt+chữ thuộc về nó trên mọi hệ điều hành.
- **Linux** (bản build `q261114-180919-4c77`, 7c77ae81):
  - `check-keytips-office-parity.py`: **59/59 PASS**, kể cả chế độ thanh trình đơn. Khi thanh hiện, Alt và F10 không mở mẹo phím; khi thanh ẩn lại, Alt hiện mẹo phím.
  - `check-ribbon-keytips.py`: **45/45 PASS**.
- **Windows HST5** (MSI `q261114-180920-0f1d`):
  - Ma trận phím: **10/10 PASS**.
  - Khi thanh trình đơn hiện: F10 rồi Mũi tên xuống mở trình đơn (**PASS**).
  - Khi thanh trình đơn ẩn lại: Alt, N về mẹo phím (**PASS**).
  - **Alt (nhấn rồi thả) chưa kích hoạt thanh trình đơn (FAIL).** Mẹo phím không còn chiếm Alt, và chữ gạch dưới của thanh trình đơn đã hiện, nhưng thanh không được chọn. Đây không phải lỗi mới: trước đây Alt chỉ làm mẹo phím nháy rồi tắt. Để tìm nguyên nhân cần một buổi gỡ lỗi trên HST5. Hướng tìm: đường SC_KEYMENU → KEY_MENU tới `MenuBarWindow` (`menubarwindow.cxx:750`).
- **Nhãn thẻ tiếng Anh:** làm sau khi feat/ribbon-adaptive merge, theo điều phối viên. Agent ribbon xác nhận nhánh của họ không sửa nhãn thẻ trong `.ui`.

## Câu hỏi còn mở

1. (Đã quyết) Phím sao chép/dán định dạng của Writer theo bản 2021.
2. (Đã quyết) Nhãn thẻ tiếng Anh: sửa sau khi feat/ribbon-adaptive merge.
3. (Đã quyết, đã làm) Khi thanh trình đơn hiện, Alt thuộc về thanh trình đơn trên mọi hệ điều hành.
4. Alt (nhấn rồi thả) trên Windows chưa kích hoạt thanh trình đơn cổ điển: làm tiếp ngay hay để thành việc riêng sau?
