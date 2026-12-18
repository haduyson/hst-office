# Chèn › Ký hiệu: ô đánh dấu và ký hiệu như trên Windows (symbol-103)

Nhánh `fix/insert-symbol-1.0.3` (từ `origin/feat/lo-26.8.3.1` 5c696fa9, không đổi `.ui` ribbon). Đầu nhánh: xem cuối báo cáo.
Bằng chứng: `reports/evidence/insert-symbol/`. Báo cáo người dùng: "Chèn ký hiệu không có ô đánh dấu và các ký hiệu như trên Windows".

## Kết luận ba cách hiểu

| Cách hiểu | Có thật? | Xử lý |
|---|---|---|
| 1. Nút Chèn › Ký hiệu (thả xuống) thiếu ☐☑☒, dấu tích, mũi tên… | **Có** | `hst-symbol-defaults.patch` |
| 2a. .docx từ Word có ô Wingdings hiện sai chữ trên Linux | Không (với .docx do Word lưu) | chỉ kiểm, thêm kiểm tra runtime |
| 2b. Hộp thoại Ký tự đặc biệt tìm "hộp kiểm", "dấu tích" | **Có** (chỉ tìm được tên tiếng Anh) | `hst-symbol-search-vietnamese.patch` |
| 3. Ô đánh dấu bấm được (content control) | Không, đã có | đề xuất đổi nhãn cho chủ ribbon |

## 1. Danh sách thả xuống của Ký hiệu

- Nguyên nhân: `.uno:CharmapControl` đã là danh sách thả xuống (Ưa thích + Gần đây + "Ký tự khác"), nhưng
  mặc định là của upstream trong `officecfg/.../Common.xcs`: 12 ký tự ưa thích € ¥ £ © Σ Ω ≤ ≥ ∞ π † ‡ và
  danh sách gần đây trống ("Không có ký tự gần đây"). Ảnh: `linux-symbol-dropdown-before.png`.
- Sửa (`hst-symbol-defaults.patch`, chỉ dữ liệu cấu hình, không có mã):
  - Ưa thích (12/16, còn 4 chỗ để người dùng tự thêm; nếu đủ 16 thì nút "Thêm vào mục yêu thích" bị khoá):
    ☐ ☑ ☒ ✓ ✔ ✗ • → ⇒ ° ± ×.
  - Gần đây (như bộ sưu tập của Word, ký tự người dùng chèn từ hộp thoại sẽ đẩy dần ra): ≤ ≥ ≠ ≈ ∞ ÷ ← ↑ ↓ € © ₫ №.
  - Tất cả là ký tự Unicode, không dùng mã Wingdings. Phông: DejaVu Sans cho ☐☑☒✓✔✗⇒ (HST đóng gói trên mọi
    nền tảng, có đủ các glyph này); Times New Roman (phông mặc định của HST Writer) cho các ký tự còn lại.
    Liberation Serif/Times New Roman không có ô và dấu tích; nếu để rơi về phông dự phòng, Linux vẽ ☑ ✔ bằng
    emoji màu (đã thấy với Segoe UI Symbol).
  - Hồ sơ người dùng đã đổi danh sách thì giữ nguyên. Hành vi "gần đây" không đổi (upstream chỉ ghi
    lại ký tự chèn từ hộp thoại, không ghi ký tự chèn từ danh sách thả xuống).
- Kết quả: `linux-symbol-dropdown-after.png`; bấm ☑ chèn ☑, phông DejaVu Sans.
- Phông trên các nền tảng: MSI Windows 1.0.3 (q261119-104829-9514) có `DejaVuSans.ttf`, `opens___.ttf`;
  `build-config/macos-*.conf` không có `--without-fonts` nên macOS đóng gói phông như Linux/Windows; trên
  Linux Times New Roman được thay bằng Liberation Serif (cùng số đo).
- Word 2021 (HST4, aa074e75, mở chỉ đọc): HST4 có cài DejaVu Sans nên thử thêm bản đổi tên phông thành
  "DejaVu Sans HSTMissing" (giữ đúng mục bảng phông HST ghi) để giả lập máy không có DejaVu. Word vẽ đủ mọi ký hiệu,
  đơn sắc, đúng cỡ chữ, không ô rỗng (`word2021-hst-docx-without-dejavu.png`, `word2021-hst-docx-dejavu.png`);
  ✗ ✓ ✔ ⇒ chỉ khác nét chút ít. Times New Roman 7.03 có • → ← ↑ ↓ ° ± × ÷ ≤ ≥ ≠ ≈ ∞ € © ₫ №, KHÔNG có ⇒ ☐ ☑ ☒ ✓ ✔ ✗,
  nên tách phông như trên là đúng. Giữ DejaVu Sans (S0 hỏi 13:3x; không cần chuyển sang phông đoạn văn/Segoe UI Symbol).

## 2. Phông ký hiệu Wingdings

- .docx kiểu Word (`w:sym` Wingdings F0A8/F0FE/F0FD, Wingdings 2 F0A3/F052/F054, cùng các ký tự ¨ þ ý gõ
  bằng phông Wingdings; bảng phông có `w:charset 02` như Word luôn ghi): trên Linux các ô ☐☑☒ được vẽ qua
  OpenSymbol, đúng hình (`linux-wingdings-docx-render.png`). Bảng `unotools/source/misc/fontcvt.cxx` ánh xạ
  Wingdings A8→E470, FE→E4C4, FD→E4C3, Wingdings 2 A3→E57C, 52→E531, 54→E533; OpenSymbol có đủ các glyph đó.
- Ngoài phạm vi, không sửa: tệp do công cụ khác sinh **thiếu** bảng phông thì ¨ þ ý hiện thành chữ (VCL chỉ
  đổi mã khi biết phông là phông ký hiệu). Wingdings 0x78 (⌧) ra glyph OpenSymbol E443 trông như ¤ (lỗi glyph
  có sẵn của OpenSymbol), không liên quan đến ô đánh dấu.
- Hộp thoại Ký tự đặc biệt: "ballot box" tìm ra ☐☑☒, "check mark" tìm ra ✓✔ (`linux-dialog-search-ballot-box.png`);
  "hộp kiểm"/"hop kiem" không ra gì (`linux-dialog-search-hop-kiem-before.png`). Nguyên nhân: `SearchUpdateHdl`
  chỉ so với tên Unicode tiếng Anh (`u_charName`).
- Sửa (`hst-symbol-search-vietnamese.patch`): tệp HST mới `svx/source/dialog/hstsymbolsearch.{hxx,cxx}`
  (SPDX LicenseRef-HST-Proprietary) gồm tên tiếng Việt của khoảng 35 ký hiệu (hộp kiểm, ô đánh dấu, hộp chọn,
  dấu tích, dấu x, mũi tên…, độ, cộng trừ, xấp xỉ, vô cực, đồng/vnd, số thứ tự…). Khớp một phần tên, không
  phân biệt hoa thường và dấu (chuẩn hoá NFD của ICU, bỏ dấu, đ→d). Hook: `cuicharmap.cxx` +7 dòng (include, một
  đối tượng, một nhánh `if`), `Library_svx.mk` +1, `Module_svx.mk` +1.
- Lưu ý (không sửa): hộp thoại chỉ tìm trong phông đang chọn. Trên Windows, khi phông đang chọn là Times New Roman
  (không có ☐), tìm "ballot box" hay "hộp kiểm" sẽ trống; người dùng phải chọn DejaVu Sans, Segoe UI Symbol
  hoặc Wingdings. Danh sách thả xuống ở mục 1 tránh được tình huống này.

## 3. Ô đánh dấu bấm được (content control)

- Đã có: Writer › Phần mở rộng › Nhà phát triển › Điều khiển nội dung › "Hộp chọn" (`.uno:InsertCheckboxContentControl`)
  chèn ☐ là content control (`linux-ribbon-content-control-checkbox.png`). Xuất .docx ra `w14:checkbox`
  (checkedState 2612, uncheckedState 2610); sau khi tích và lưu lại, đọc lại được `Checked=True`.
- Bấm chuột thật vào ô trong HST (Linux) đổi cả trạng thái và glyph: lưu ra `w14:checked=1` + `☒`
  (`linux-content-control-clicked.png`). Đặt `Checked` qua API thì chỉ đổi trạng thái, glyph giữ ☐ (Word hiện ☐);
  đó là lỗi của harness, không phải của sản phẩm; kiểm tra runtime đã sửa (commit 5935c139).
- Word 2021 mở chỉ đọc `hst-checkbox-clicked.docx` (lưu từ HST sau cú bấm thật): ContentControls(1) Type 8,
  Checked False, ☐; ContentControls(2) Type 8, Checked True, ☒ (`word2021-hst-checkbox-clicked.png`). Word chưa xuất
  được PDF trên HST4 từ khoảng 12:50 (treo ExportAsFixedFormat, đây là vấn đề của máy, không phải của tệp); ảnh chụp đủ làm bằng chứng.
- Đề xuất nhãn "Hộp kiểm" thay "Hộp chọn" (dễ nhầm với "Ô đánh dấu" = điều khiển biểu mẫu cũ `.uno:CheckBox`
  ngay dưới). Chủ ribbon a8b30dcb đồng ý nhưng chuyển S0 quyết cho 1.0.3 (cần build lại, cập nhật KeyTip, parity).

## Kiểm thử

- Unit (Python) `tests/unit/test_symbol_defaults.py`: đỏ trên 5c696fa9 (thiếu bản vá), xanh 6/6 trên nhánh.
- CppUnit `CppunitTest_svx_hst_symbol_search` (5 test: gấp dấu, ô/dấu tích, không dấu, ký hiệu khác, không khớp):
  chạy cục bộ: OK (5); hàng đợi q261119-122657-f92c (`--modules svx`, afeb7f8b): PASS.
- Runtime GUI (Xvfb, AppImage train 006 + overlay svx của q261119-122657-f92c + main.xcd mặc định mới): tìm
  "hộp kiểm" ra ☐☑☒, "dau tich" ra ☑✓✔, "mũi tên" ra 8 mũi tên, "ballot box" vẫn ra ☐☑☒
  (`linux-dialog-search-*-after.png`).
- Runtime `tests/runtime/check-insert-symbol.py` (headless, hồ sơ mới; chạy bằng `program/python` của bản cài):
  mặc định danh sách thả xuống; ô Wingdings chỉ vẽ bằng OpenSymbol; content control khứ hồi .docx.
  Bản train 006 (gốc): FAIL / PASS / PASS. Cùng bản + overlay svx + `main.xcd` mặc định mới: PASS / PASS / PASS.
- **train/1.0.3-011** (chỉ nhánh này, 5935c139 trên e35b1353): PASSED 15:17, Linux q261119-140828-6584 (7/7 test, có
  CppunitTest_svx_hst_symbol_search), Windows q261119-140828-7b16 (MSI). AppImage của train: `check-insert-symbol.py`
  PASS 3/3; GUI: danh sách thả xuống mới (`linux-train011-symbol-dropdown.png`), tìm "hộp kiểm" ra ☐☑☒
  (`linux-train011-search-hop-kiem.png`).
- Sau train có thêm 60a3f990 (chỉ test): unit test đòi mọi ký hiệu gán Times New Roman phải nằm trong tập glyph đã đo
  của TNR 7.03 trên HST4 (theo yêu cầu S0).
- `apply-patches.sh --check` trên cây sạch (tệp từ cây pristine + translations/dictionaries từ tarball): cả series
  áp sạch; hai bản vá mới áp với fuzz 0. Không đổi `.ui` nên không cần gla11y.

## Hook / mã HST

- `hst-symbol-defaults.patch`: chỉ dữ liệu `Common.xcs` (+54/−26 dòng XML), không có mã.
- `hst-symbol-search-vietnamese.patch`: hook 9 dòng trong tệp LibreOffice; mã HST 176 dòng (hxx 38 + cxx 138),
  kiểm thử HST 122 dòng (cxx 100 + mk 22).

## Việc tiếp / ngoài phạm vi

- Đổi nhãn "Hộp chọn" thành "Hộp kiểm": chờ S0 quyết (do chủ ribbon làm).
- Danh sách ứng viên tách mã theo quy tắc hook mỏng: không có (cả hai bản vá đều mới và đã tách sẵn).
- Đầu nhánh `fix/insert-symbol-1.0.3`: 60a3f990 (sau train 011 chỉ thêm test).

Status: DONE
Summary: Cách hiểu 1 có thật: danh sách thả xuống Ký hiệu nay có ☐☑☒✓✔✗, mũi tên, dấu toán, ₫, №, bằng Unicode trong phông có glyph trên mọi hệ điều hành. Hộp thoại Ký tự đặc biệt tìm được bằng tên tiếng Việt. Ô Wingdings từ .docx của Word và ô đánh dấu nội dung đã đúng từ trước; Word 2021 đọc lại đúng tệp HST lưu.
Concerns/Blockers: Đổi nhãn "Hộp chọn" thành "Hộp kiểm" chờ S0 quyết. Tệp .docx không do Word sinh, thiếu bảng phông, vẫn hiện ¨þý thành chữ (không sửa). Trên Windows, khi phông đang chọn là Times New Roman, tìm "hộp kiểm" trong hộp thoại vẫn trống vì phông đó không có glyph.
