# Phím tắt Ctrl+Alt+Q: công thức mới (HST Công thức) — 21/11/2026

Nhánh `fix/ctrl-alt-q-equation-1.0.3` (từ `rc/1.0.3` b1b94421, đã có `feat/hst-equation-1.0.3` @892eb792),
commit **952cf53a** (help) trên 69f7a66f (mã + test), đã push. Ref đỏ `build/ctrl-alt-q-equation-red` @15160e22 (chỉ có test).

## Lệnh được chọn
- HST Công thức không có lệnh "tạo mới" riêng. Bộ soạn của nó là trình soạn Math tại chỗ, cộng thêm:
  - thanh mẫu `hsttemplatebar`;
  - các nhóm Mẫu Toán/Vật lí/Hoá học trong bảng Phần tử.
  Mọi công thức mới đều mở trong bộ soạn này (`hst-math-constructs-mathtype5.patch`, `formula_action.py`).
- Phím tắt dùng đúng lệnh của nút "Công thức toán" ở nhóm Ký hiệu, thẻ Chèn trên ribbon:
  - Writer, Sheets: `.uno:InsertObjectStarMath`; Slides, Draw: `.uno:InsertMath`.
  Kết quả: một công thức rỗng, neo như ký tự tại con trỏ, mở ngay để soạn.
- Không dùng `org.hst.office.vi:FormulaTemplates` ("Mẫu công thức"). Lệnh này còn mở bảng Phần tử ở nhóm Mẫu và
  cần tiện ích Python. Phím kiểu MathType chỉ cần một công thức trống.
- DOCX: công thức Math nội dòng được ghi thành phương trình Word (OMML `m:oMath`), giống các công thức đã chuyển
  (`DocxAttributeOutput::WriteOLE2Obj`, nhánh `IsMath`). Điều này đọc từ mã, chưa có test riêng.

## Ứng dụng được gán và bản vá
- Gán `Q_MOD1_MOD2` (PrimaryKeys, mọi nền tảng; trên macOS là Cmd+Option+Q) cho:
  Writer (TextDocument, GlobalDocument), Sheets (SpreadsheetDocument), Slides (PresentationDocument), Draw
  (DrawingDocument).
- Bản vá `patches/libreoffice/hst-writer-ctrl-alt-q-equation.patch`, đặt **cuối `series`**.
  - Cả chuỗi 537 bản vá áp fuzz 0 trên cây sạch 26.8.3.1. Bản đỏ cũng áp fuzz 0.
- Phần móc và phần của HST:
  - móc trong tệp LibreOffice: `Accelerators.xcu` +40 dòng (chỉ là cấu hình), `sw/Module_sw.mk` +1 dòng;
  - tệp mới của HST: `sw/CppunitTest_sw_hst_equation_shortcut.mk` (39 dòng) và
    `sw/qa/extras/hst/hstequationshortcut.cxx`, chỉ để test.

## Xung đột
- Không có xung đột. `Q_MOD1_MOD2` còn trống ở mọi nơi đã kiểm tra:
  - Global và mọi module, cả Primary lẫn SecondaryKeys, trong `Accelerators.xcu` đã vá đủ chuỗi;
  - mã C++ của các bản vá HST và `sw`/`sc`/`sd`/`sfx2`/`vcl` gốc;
  - tiện ích Python (không có XKeyHandler nào bắt phím này).
- Các phím gần đó đã có chủ: Alt+Q (Tìm tính năng); Ctrl+Q (Writer xóa định dạng đoạn, các ứng dụng khác
  thoát); Alt+Shift+Q (chỉ giao diện tiếng Pháp).

## Tooltip, trình đơn, "Công thức mới"
- Trình đơn: mục Chèn ▸ Đối tượng ▸ "Công thức toán" (Slides/Draw: "Công thức") tự hiện "Ctrl+Alt+Q".
- Tooltip ribbon: nút không có tên trong `aHstRibbonTitles` và .ui không đặt `tooltip-text`.
  - Vì vậy `GetTooltipForCommand` tự thêm phím tắt: "Công thức toán (Ctrl+Alt+Q)".
  - Kết luận này đọc từ mã, chưa xem trên bản build có giao diện.
- Tôi đã thử đưa mục ra thẳng menu Chèn. Kết quả: 4 xung đột phím chữ strict (C: "~Chú thích" với "~Công thức…").
  Vì nhánh này không được sửa .po, tôi đã bỏ thay đổi đó.
- Đổi tên ribbon do `fix/ribbon-equation-buttons-1.0.3` làm.
- Mục ribbon-v3.json cho S0:
  - **Không thêm nút thứ hai.** Mục `"new"` dùng lệnh `.uno:` lấy nhãn và tooltip từ lệnh, nên sẽ trùng hệt nút
    cũ. Mục lệnh giao thức thì có `tooltip-text` cố định, nên mất phím tắt tự động.
  - Chỉ đổi `"t"` trong `gdInsertSymbols`:
    - writer/sheets: `{"k":"InsertObjectStarMath","kind":"L","t":"Công thức mới"}`;
    - slides/draw: `{"k":"InsertMath","kind":"L","t":"Công thức mới"}`.
  - Không đặt `tip` hay `icon`:
    - biểu tượng lấy từ lệnh (`lc_insertobjectstarmath` / `lc_insertmath`);
    - tooltip tự sinh: "Công thức mới (Ctrl+Alt+Q)", trên macOS là ⌥⌘Q;
    - nếu đặt `tip` cố định thì phím trong tooltip sẽ sai trên macOS.
- Chuỗi vi cần có (nhãn của mục `.uno:` lấy từ đây, không lấy từ `"t"`):

| Tệp / msgctxt | msgid | hiện tại | mới | hiện ở |
|---|---|---|---|---|
| `sw/messages.po` `TabbedWriter\|hstUxLabel` | Equation | Công thức toán | Công thức mới | nút ribbon Writer |
| `UI.po` `WriterCommands…InsertObjectStarMath` Label | ~Formula Object... | ~Công thức toán | Công t~hức mới | menu Writer |
| `UI.po` `WriterCommands…InsertObjectStarMath` TooltipLabel | Insert Formula Object | Công thức toán | Công thức mới | tooltip Writer |
| `UI.po` `CalcCommands…InsertObjectStarMath` Label | ~Formula Object... | ~Công thức toán | Công t~hức mới | ribbon và menu Sheets |
| `UI.po` `CalcCommands…InsertObjectStarMath` TooltipLabel | Insert Formula Object | Chèn công thức toán | Công thức mới | tooltip Sheets |
| `UI.po` `GenericCommands…InsertMath` Label | ~Formula Object... | ~Công thức | Công t~hức mới | ribbon và menu Slides/Draw |
| `UI.po` `GenericCommands…InsertMath` TooltipLabel | Insert Formula Object | Chèn đối tượng công thức | Công thức mới | tooltip Slides/Draw |

- Phím chữ H: tôi đã thử bằng `check-access-keys.py` trên cây tạm, kể cả khi đưa mục ra thẳng menu Chèn.
  - Không có xung đột mới ở cả 4 ứng dụng.
  - Các phương án khác đều bị trùng: "~mới" trùng "~Mục lục" (Writer) và "Chèn hà~m" (Sheets); "Cô~ng" trùng
    "~Ngắt trang"; "~thức" trùng "Ký ~tự đặc biệt"; "mớ~i" trùng "B~iểu đồ".
  - Sau khi đổi, chạy `--write-snapshot`. Snapshot trên rc/1.0.3 vốn đã cũ.
- Trợ giúp `help/phim-tat.html`: ĐÃ THÊM (952cf53a) hàng "Công thức mới (mở HST Công thức)" · Ctrl+Alt+Q vào các bảng
  Writer, Sheets và Slides. `tests/unit/test_user_guide` đạt 5/5.
- Nhánh này không sửa `Addons.xcu`, `actions.py`, `dispatch.py`, `ribbon-v3.json` hay `hst-ribbon-v3-ui.patch`.

## AltGr và bộ gõ (Windows, HST5, 21/11 05:45–05:55)
- Cách đo: gọi `ToUnicodeEx` với từng bố cục trong phiên console qua `remote.py ui`. Có giữ khóa console, không gõ
  phím, không đổi bố cục của người dùng. Bố cục Đức là đối chứng: Ctrl+Alt+Q ra "@".
- **US (00000409):** Ctrl+Alt+Q không sinh ký tự, nên đến được phím tắt. Đạt.
- **Vietnamese (0000042A, bàn phím có sẵn của Windows):** Ctrl+Alt+Q sinh "q".
  - `UnsetAltIfAltGr` (vcl/win `salframe.cxx`) thấy có ký tự nên bỏ Ctrl+Alt. Kết quả: HST gõ "q".
- **Unikey/EVKey/Telex:** HST5 không cài. Các bộ gõ này chạy trên bố cục US (không sinh ký tự), nhưng chưa kiểm tra
  trên máy. Lệnh liệt kê bộ gõ trên HST1/HST3 bị chặn quyền.
- Chưa bấm thử phím thật trong HST trên Windows, vì chưa có MSI có phím này.

## Bố cục 0000042A: AltGr nuốt Ctrl+Alt+chữ (chỉ đề xuất, chưa làm)
**(a) Phạm vi.** Đếm trong `Accelerators.xcu` đã vá đủ chuỗi, bỏ giá trị chỉ dành cho macOS. Có 31 phím
Ctrl+Alt(+Shift)+chữ, số hoặc dấu câu được gán:
- Global 5: C, E, `,`, `.`, Shift+N. Writer 11: 1/2/3 (Tiêu đề), C, D, E, F, M, Q, V, Shift+V.
- Sheets 4: C, L, Q, Shift+V. Slides 6: Shift+G/K/P, Q, V, Shift+V. Draw 4: Shift+G/K/P, Q. Tài liệu chủ 1: Q.

Trên bố cục này, mọi phím a–z, 0–9 và dấu câu bấm cùng Ctrl+Alt đều ra ký tự (đo trên HST5):
- chữ cái và `; , - . / \ ' \``: lặp lại đúng ký tự gốc;
- hàng số: 0–9 (khi không có Ctrl+Alt, hàng số gõ đ ă â ê ô và dấu thanh);
- `=` `[` `]`: ra = [ ] (khi không có Ctrl+Alt: ₫ ư ơ).

Vì vậy cả 31 phím đều thành gõ chữ. Đây là lỗi có từ trước, không do Ctrl+Alt+Q gây ra. Ctrl+Alt+F-phím và
Ctrl+Alt+mũi tên không bị ảnh hưởng.

**(b) Cách sửa hẹp, an toàn.**
- Chỗ sửa: trong vcl/win, ngay trước `UnsetAltIfAltGr`.
- Khi đang giữ Ctrl+Alt và phím sinh ra ký tự, so ký tự đó với ký tự cùng phím cho ra khi không giữ phím bổ trợ.
  Dùng `ToUnicodeEx` trên HKL hiện tại, cờ 0x4 để không làm hỏng trạng thái dấu chờ.
  - Nếu hai ký tự giống nhau, giữ Ctrl+Alt. Phím đi tới bảng phím tắt như trên bố cục US; nếu không có phím tắt
    thì không gõ gì. Không mất gì, vì bấm phím đó không kèm phím bổ trợ cũng ra đúng ký tự ấy.
  - Nếu hai ký tự khác nhau, giữ cách cũ.
- Theo quy tắc này:
  - cứu được 28/31 phím: mọi chữ cái, và `,` `.`;
  - không cứu Ctrl+Alt+1/2/3: AltGr+số là cách gõ chữ số trên bố cục này, phải giữ nguyên;
  - không cứu `=` `[` `]`.
- Bố cục có AltGr thật (Đức: "@") không bị đổi, vì ký tự AltGr khác ký tự gốc.
- Ước lượng: móc khoảng 3 dòng trong `salframe.cxx` (đường WM_KEYDOWN và đường WM_CHAR); logic khoảng 30 dòng
  trong tệp HST mới `vcl/win/hst/`.
- Test: tách hàm so sánh để test được, cộng một lần kiểm tra trên HST5 (bật bố cục 042A trong phiên thử, xong thì
  trả lại US).
- Linux (xkb `vn`) chưa kiểm tra. S0 đã duyệt và việc đã làm trên nhánh riêng
  `fix/win-altgr-same-char-shortcuts-1.0.3`, xem `win-altgr-same-char.md`.

## Test và build
- `CppunitTest_sw_hst_equation_shortcut`:
  - `testCtrlAltQIsBoundInEveryApp`: ShortCutManager của 5 module trả về đúng lệnh.
  - `testCtrlAltQStartsNewEquation`:
    - tài liệu Writer, chế độ desktop (không bật LOK);
    - gửi phím Ctrl+Alt+Q kèm 'q', như GTK gửi;
    - phím đi qua SwEditWin, SfxViewShell::KeyInput, rồi AcceleratorExecute;
    - bộ chặn dispatch của frame ghi đúng một `.uno:InsertObjectStarMath` và không có "q" nào được gõ.
- Lần 1 (test cũ chạy chế độ LOK):
  - đỏ q261121-053652-4c37: báo lỗi đúng chỗ, sau đó segfault;
  - xanh q261121-053657-9423: segfault.
  - Nguyên nhân: test tắt LOK trước khi tài liệu được hủy, nên crash lúc dọn dẹp. Đây là lỗi của test. Đã viết lại
    (69f7a66f).
- Lần 2:
  - **đỏ q261121-061311-7879 lỗi như mong đợi:** 2/2 test báo lỗi khẳng định, không crash (lệnh rỗng; 0 lệnh được
    dispatch).
  - **xanh q261121-061313-82b3 ĐẠT** (2/2 test).
- Việc chèn công thức và mở trình soạn vẫn là đường lệnh có sẵn của nút ribbon. Cần bấm thử trên gói của đợt gộp,
  trong Writer, Sheets, Slides và Draw.

Status: DONE_WITH_CONCERNS
Summary: Ctrl+Alt+Q tạo công thức mới trong HST Công thức (cùng lệnh với nút ribbon) ở Writer, Sheets, Slides và Draw.
Không có xung đột. Đỏ/xanh đạt (q261121-061311-7879 / q261121-061313-82b3). @952cf53a, bản vá cuối series, fuzz 0.
Concerns/Blockers:
- Bố cục Windows Vietnamese 0000042A: S0 chọn (1), sửa trên nhánh fix/win-altgr-same-char-shortcuts-1.0.3
  (báo cáo win-altgr-same-char.md).
- Chưa bấm thử trên máy thật và chưa xem tooltip; chờ gói đợt gộp. Unikey/EVKey chưa kiểm tra trên máy.
- Nhãn "Công thức mới" cần các chuỗi vi trong bảng trên. Ribbon do fix/ribbon-equation-buttons-1.0.3 làm.
- Scratchpad dùng chung: lúc 05:20 tôi lỡ ghi đè `mktree.sh`, `names.txt` và `files.txt` của một tác tử khác. Tệp
  `mktree.sh` đã được khôi phục. Sau đó tôi chuyển sang thư mục riêng.
