# Nghiên cứu khối nút cuối thẻ, hàng tên thẻ và thanh trình đơn

**Kết luận:** nên bỏ khối nút cuối thẻ, vì người dùng quen ribbon không có khái niệm này và phần lớn nội dung của nó trùng lặp. Thanh trình đơn nên tiếp tục ẩn mặc định nhưng phải giữ đầy đủ, vì ô Tìm tính năng (Alt+Q) lấy lệnh từ đó. Tôi chỉ đọc mã nguồn và 24 ảnh chụp (đều là thẻ "Trang đầu"), không chạy ứng dụng. Mọi nhận định về hình ảnh ở thẻ khác là suy từ mã.

Ký hiệu: W/S/P/D là tệp `notebookbar.ui` của Writer/Sheets/Slides/Draw.

## A. Khối nút cuối thẻ

### Nó là gì
- Đây là thiết kế gốc của giao diện Tabbed: một nút mang đúng tên thẻ (ví dụ "Chèn ▾"), kèm 0–3 biểu tượng nhỏ, không có tên nhóm (W:5899–5980).
- Nút mở một trình đơn do người thiết kế chọn sẵn cho thẻ đó, không phải bản sao trình đơn cổ điển. Ví dụ trình đơn của thẻ "Xem" có cả mục bật Thanh trình đơn (W:2334–2486, mục ở W:2368).
- Khi thiếu chỗ, khối này bị thu trước mọi nhóm (`PriorityHBox.cxx:120–125`). Lúc đó nó chỉ còn một ký hiệu rộng 15 px, không tên, không chú thích (`DropdownBox.cxx:38–43`). Muốn tới lệnh phải bấm hai lần.
- Riêng "Trang đầu", HST đã biến khối thành nhóm "Công cụ" có tên (W:4347–4479); ảnh 1485 px cho thấy nó đã thu thành "Công cụ ▾".

### Kiểm kê
Tổng cộng 62 khối: Writer 15, Sheets 14, Slides 17, Draw 16.

| Thẻ | Writer | Sheets | Slides |
|---|---|---|---|
| Trang đầu | nhóm "Công cụ": nút "Trang đầu ▾", Văn bản hành chính, Chính tả, Quản lý phần mở rộng (W:4340) | "Trang đầu ▾", Sắp xếp tăng, Lọc tự động (S:4642) | "Trang đầu ▾", Trình chiếu (P:4480) |
| Chèn | Ảnh, Hình vẽ (W:5899) | Làm mới bảng tổng hợp, Hình vẽ (S:5909) | Ảnh, Hộp văn bản, Trang chiếu mới (P:5997) |
| Bố cục / Bố trí Trang / Thiết kế | hộp thoại Trang (W:7204) | hộp thoại Định dạng trang (S:6837) | nút "Thiết kế ▾" mở trình đơn Trang chiếu, Bố trí (P:6360) |
| Tham khảo / Dữ liệu / Trình chiếu | Cập nhật tất cả (W:8034) | Tìm và thay thế, Sắp xếp tăng (S:8809) | Trình chiếu (P:7042) |
| Xem lại | Quản lý thay đổi (W:9735) | Chấp nhận thay đổi (S:9654) | Chèn chú thích (P:7778) |
| Xem | Thu phóng (W:10677) | Thu phóng (S:10561) | Thu phóng (P:9002) |
| Phần mở rộng | chỉ có nút, hộp biểu tượng rỗng, kèm vạch ngăn (W:20758–20840) | rỗng (S:18541) | rỗng (P:18143) |
| Thẻ ngữ cảnh | 7 thẻ (W:12199–19131) | 6 thẻ, đa số là Tô màu và Đường viền (S:12502–17177) | 9 thẻ (P:9963–17220) |
| Không có khối | Thiết kế, Gửi thư, Trợ giúp, Thiết kế Bảng, 2 thẻ Biểu đồ, Đầu trang & Chân trang | Công thức, Trợ giúp, Thiết kế Bảng, Bảng tổng hợp, 2 thẻ Biểu đồ | Chuyển tiếp, Hoạt hình, Trợ giúp, Thiết kế Bảng, 2 thẻ Biểu đồ |

- **Draw:** mọi thẻ đều có khối (D:2862–13816). Tôi mới đọc chi tiết thẻ "Trang đầu" (D:3948–3973).
- **Thẻ "Tệp tin":** cũng có khối (W:3119) nhưng người dùng không thấy, vì bấm "Tệp tin" mở màn hình tệp tin.

Lỗi phát hiện thêm:
- Thẻ 3D của Slides trỏ tới trình đơn "Menu 3d" không tồn tại trong tệp Slides (P:17234; chỉ Draw có, D:7). Nút "3D ▾" nhiều khả năng không mở ra gì; cần thử trên bản chạy.
- Thẻ "Chèn" của Sheets đặt lệnh làm mới bảng tổng hợp ở khối này (S:5954), sai chỗ.

### Người dùng cảm nhận thế nào
- Nút trùng tên với thẻ đang mở, nên khó hiểu nó dùng để làm gì.
- Không có tên nhóm và kiểu trình bày khác các nhóm còn lại, nên trông như phần làm dở.
- Các biểu tượng kèm theo phần lớn lặp lại lệnh có ngay trên thẻ.
- Trên một thẻ có thể có tới ba kiểu "xem thêm": ký hiệu của khối, mũi tên tràn của dải lệnh, và nút ≡ góc phải.
- Mặt tích cực: theo bản kiểm kê ngày 06/11, 42 lệnh chỉ tới được qua trình đơn này (`data/ribbon/office-parity.json`, các dòng `inventory_where` bắt đầu bằng "≡").

### Khuyến nghị: bỏ, làm hai bước
**Bước 1 (cho 1.0.2):**
- Viết script liệt kê lệnh chỉ có trong trình đơn thẻ; `scripts/ribbon/check-office-parity.py:40` đã tính sẵn dữ liệu này.
- Thẻ nào không có lệnh "chỉ ở đây" thì bỏ khối ngay.
- Các thẻ còn lại: bỏ biểu tượng trùng, giữ tạm một nút.
- Sửa lỗi 3D của Slides.
- Ẩn khối và vạch ngăn ở "Phần mở rộng" khi không có tiện ích bên thứ ba.

**Bước 2 (trong G2):** chuyển các lệnh "chỉ ở đây" vào nhóm, nút xổ hoặc mũi tên góc nhóm, rồi bỏ nốt.

Thiết kế đích theo thẻ:

| Thẻ | Đích |
|---|---|
| Trang đầu | Bỏ nút "Trang đầu ▾". Writer giữ nhóm có tên; ở G2 đổi thành "Chỉnh sửa" (Tìm, Thay thế, Chọn) và "Văn bản hành chính". Sheets đưa Sắp xếp/Lọc vào "Chỉnh sửa". Slides bỏ nút Trình chiếu. |
| Chèn | Bỏ hẳn. Lệnh còn thiếu đưa vào nút xổ của nhóm "Văn bản" và "Ký hiệu". |
| Bố cục / Bố trí Trang | Bỏ. Hộp thoại trang thành mũi tên góc nhóm "Thiết lập Trang". |
| Tham khảo | Bỏ. "Cập nhật tất cả" vào nhóm "Mục lục". |
| Dữ liệu, Trình chiếu, Thiết kế (Slides) | Bỏ; các lệnh đều đã có trên thẻ. |
| Xem lại | Bỏ. Quản lý/chấp nhận thay đổi vào nhóm "Thay đổi". |
| Xem | Bỏ. Hộp thoại thu phóng thành mũi tên góc nhóm "Thu phóng". Mục bật Thanh trình đơn đã có sẵn trên thẻ (W:10081). |
| Thẻ ngữ cảnh | Bỏ. Tô màu/Đường viền thành mũi tên góc nhóm tương ứng. |
| Phần mở rộng | Chỉ hiện khi có tiện ích bên thứ ba, dưới dạng nhóm có tên. |
| Draw | Dựng ribbon mới (G1b) không có khối này ngay từ đầu. |

Tiêu chí nghiệm thu:
1. Không còn nút mang tên thẻ ở cuối thẻ nào, trừ nhóm tiện ích bên thứ ba khi có.
2. Số lệnh "chỉ có trong trình đơn thẻ" bằng 0.
3. Mọi lệnh từng nằm trong các trình đơn này vẫn có trên ribbon hoặc trong thanh trình đơn, và tìm được bằng Alt+Q.
4. Ở 1920/1485/1366/1100 px, không thẻ nào có nút ký hiệu không tên; mỗi thẻ có tối đa một mũi tên tràn.
5. Thẻ "Phần mở rộng" khi không có tiện ích ngoài: không nút, không vạch ngăn thừa.
6. Mẹo phím Alt không gán chữ cho nút đã bỏ.

## B1. Hàng tên thẻ

- **Thứ tự thẻ chính** của Writer, Sheets, Slides quen thuộc, không cần đổi.
- **Thẻ ngữ cảnh chen giữa "Xem" và "Trợ giúp"** (W:10773–19229 đứng trước Trợ giúp ở W:19726). Khi chọn bảng hay ảnh, "Trợ giúp" và "Phần mở rộng" bị đẩy sang phải. Nên chuyển thẻ ngữ cảnh ra cuối hàng.
- **Viết hoa không thống nhất:** "Bố trí Trang", "Thiết kế Bảng", "Định dạng Ảnh" viết hoa chữ thứ hai, còn "Trang đầu", "Xem lại", "Phần mở rộng" thì không. Kiểu viết hoa được lấy có chủ ý theo bộ office quen thuộc (`l10n/vi-overrides.jsonl`, các mục `TableTabLabel`, `LayoutTabLabel`). Cần anh/chị chọn một kiểu.
- **Cùng một nghĩa, hai từ:** Writer dùng "Bố cục", Draw dùng "Bố trí". Draw còn dùng "Ảnh", "Vẽ", "Bảng" trong khi ba ứng dụng kia dùng "Định dạng Ảnh", "Định dạng Hình dạng", "Bố trí Bảng" (`l10n/vi/sd.jsonl`, nhóm `TabbedDraw`). Sửa cùng G1b.
- **"Tệp tin"** trông giống hệt các thẻ khác dù mở màn hình riêng. Nên tô nền màu nhấn (làm sau).
- **Ô tìm kiếm** đặt sau thẻ cuối, tự thu thành kính lúp ở 1100 px (ảnh chụp). Tốt. Draw chưa có ô tìm, banner và mẹo phím (`NotebookbarTabControl.cxx:417`); thuộc G1b.
- **Nút ≡ góc phải** chứa Mới, Gần đây, Đóng (trùng "Tệp tin"), chọn kiểu giao diện, thanh công cụ, tùy chỉnh, tùy chọn, trợ giúp, báo lỗi, cập nhật, giới thiệu (`sw/uiconfig/swriter/popupmenu/notebookbar.xml:11–23`). Nó thiếu mục bật Thanh trình đơn. Mục chọn kiểu giao diện cho phép người dùng rời ribbon sang chế độ HST không chăm sóc.
- **Banner** nằm trong thân ribbon, không ảnh hưởng hàng thẻ. Sau khi bỏ khối cuối thẻ, cạnh banner sẽ là một nhóm bình thường.

## B2. Thanh trình đơn

**Cấu trúc:** giữ dạng gốc. Mục riêng của từng ứng dụng theo mã lệnh trong `menubar.xml` (tôi chưa đối chiếu nhãn tiếng Việt hiển thị):
- Writer: Kiểu, Bảng, Biểu mẫu (`.uno:FormatStylesMenu`, `TableMenu`, `FormatFormMenu`).
- Sheets: Kiểu, Trang tính, Dữ liệu (`FormatStylesMenu`, `SheetMenu`, `DataMenu`).
- Slides: Trang chiếu, Trình chiếu (`SlideMenu`, `SlideShowMenu`).
- Draw: Trang, Hình dạng (`PageMenu`, `ShapeMenu`).

Menu HST được thêm qua `Addons.xcu:14–22`, không áp dụng cho Draw.

**Nên tiếp tục ẩn.** Hai hàng chữ gần giống nhau (Tệp tin, Chèn, Xem) xếp chồng sẽ gây rối. Nhưng không được cắt bớt nội dung: ô Tìm tính năng lập chỉ mục từ thanh trình đơn và menu HST (`hst-feature-search.patch:266–269`).

**Khi người dùng bật lên:**
- Lựa chọn được lưu và áp cho mọi cửa sổ cùng ứng dụng (`SfxNotebookBar.cxx:435–481`, `510–543`).
- Trình đơn "Xem" cổ điển không có mục để tắt lại (`sw/.../menubar/menubar.xml:181–255`). Người dùng phải quay về thẻ "Xem" của ribbon. Vì mục này không nằm trong thanh trình đơn, có thể Alt+Q cũng không tìm ra nó.
- Phím Alt+chữ bị ribbon bắt trước, không kiểm tra thanh trình đơn có đang hiện hay không (`HstRibbonKeyTips.cxx:384`, `404–436`; chỉ chừa chữ F ở dòng 425). Các chữ gạch chân trên thanh trình đơn có thể không hoạt động. Cần thử trên bản chạy, kể cả F10.

**Thuật ngữ cần sửa theo quyết định 6:**
- "Thanh menu" còn ở nhãn lệnh chính (`l10n/vi/officecfg.jsonl:852`) và bảng thuật ngữ (`data/l10n/vi-glossary.json:1413`). Một biến thể khác đã ghi "Thanh trình đơn" (`l10n/vi/sw.jsonl:1842`).
- "Phương tiện" còn ở tên nhóm trên thẻ "Chèn" của Writer và Slides (`l10n/vi-overrides.jsonl:3192`, `3226`) và `office-parity.json:753–755`, `9051–9053`.

**Menu HST có vài điểm lạ:**
- Một lệnh hai tên: "Đọc số thành chữ" ở Sheets và "Đổi số thành chữ" ở Writer (`Addons.xcu:108`, `118`).
- "Định dạng ngày dd/mm/yyyy" xuất hiện hai lần (`:45–47` và `:175–177`).
- "Kiểm tra cập nhật" trong menu HST nhưng "Kiểm tra cập nhật HST Office" trong Trợ giúp (`:277`, `:355`).
- Mục "Ngôn ngữ giao diện" mang tên nút `m8` nhưng đặt sau `m15` (`:282`); cần xem thứ tự hiển thị thực tế.

**Draw:** chế độ Tabbed đang đặt hiện thanh trình đơn (`ToolbarMode.xcu:864`). Khi Draw chuyển sang ribbon ở G1b phải đổi thành ẩn cho giống ba ứng dụng kia.

## Ưu tiên và công sức

| Việc | Khi nào | Công |
|---|---|---|
| Đổi "Thanh menu" thành "Thanh trình đơn"; "Phương tiện" thành "Đa phương tiện" | 1.0.2 | 0,5–1 ngày |
| Thêm mục Thanh trình đơn vào trình đơn "Xem" cổ điển và nút ≡ (4 ứng dụng) | 1.0.2 | 0,5 ngày |
| Khối cuối thẻ, bước 1 | 1.0.2 | 2–3 ngày |
| Thử phím Alt và F10 khi bật thanh trình đơn, ghi vào tài liệu | 1.0.2 | 0,5–1 ngày |
| Thống nhất nhãn trong menu HST | 1.0.2 | 0,25 ngày |
| Khối cuối thẻ, bước 2 | G2 | 3–5 ngày |
| Draw: ẩn thanh trình đơn, menu HST, tên thẻ, không dựng khối cuối thẻ | G1b | khoảng 1 ngày |
| Chuyển thẻ ngữ cảnh ra cuối hàng | G3 | 2–3 ngày |
| Dọn nút ≡ | G3, hoặc 1.0.2 nếu anh/chị đồng ý | 0,5 ngày |
| Thống nhất kiểu viết hoa tên thẻ và nhóm bằng script | G3 | 1 ngày |
| Phân xử phím Alt/F10 giữa ribbon và thanh trình đơn | G3 | 2–3 ngày |
| Tô nền "Tệp tin"; rà các mục gốc trong Trợ giúp (`menubar.xml:852–860`) | Sau | 1–1,5 ngày |

## Quyết định cần chủ dự án

1. **Khối cuối thẻ:** bỏ hẳn (tôi khuyến nghị), hay giữ một nút thống nhất "Lệnh khác ▾"?
2. **Bước trung gian ở 1.0.2:** chấp nhận một số thẻ còn tạm một nút cho tới G2, hay dồn hết vào G2?
3. **Viết hoa tên thẻ:** giữ kiểu "Bố trí Trang" như bộ office quen thuộc, hay viết đúng chính tả "Bố trí trang"?
4. **Nút ≡:** có bỏ Mới/Gần đây/Đóng, mục chọn kiểu giao diện và mục thanh công cụ không?
5. **Thẻ ngữ cảnh:** chuyển ra cuối hàng, sau "Phần mở rộng"?
6. **Phím Alt khi bật thanh trình đơn:** ưu tiên ribbon (hiện tại) hay thanh trình đơn?
7. **Menu HST:** có thêm cho Draw không; có giữ "Văn bản hành chính" trong Sheets và Slides không?

---

# Appendix (English, for implementers)

## A. Trailing block mechanics
- Structure: `sfxlo-DropdownBox` with class `priority-1`, `pack-type end`, sibling of the page's `PriorityMergedHBox`. It holds an `svtlo-ManagedMenuButton` with id `<x>:Menu <Name>` plus a `SectionBottomNN` toolbox (W:5899–5987).
- Collapse order: `PriorityHBox::Resize` folds the block as soon as the groups at full width do not fit beside it (`PriorityHBox.cxx:117–172`). The caption/bare rung exists only for blocks listed in `HstRibbonBlocks.hxx:34–37` (Writer and Impress `pmhbHome`).
- Collapsed appearance: `SymbolType::MENU`, `set_width_request(15)`, quick help copied from the box, which has none (`DropdownBox.cxx:38–43`). Only blocks with a group caption get "caption ▾" (`:66–86`). A click reparents the content into a `NotebookbarPopup` (`:140–171`).
- Block ids per file:
  - W: 3119, 4340, 5899, 7204, 8034, 9735, 10677, 12199, 13651, 16023, 16944, 17778, 18347, 19131, 20758.
  - S: 2909, 4642, 5909, 6837, 8809, 9654, 10561, 12502, 14509, 15286, 15882, 16407, 17177, 18541.
  - P: 2966, 4480, 5997, 6360, 7042, 7778, 9002, 9963, 10993, 13264, 13967, 14489, 15282, 15859, 16438, 17220, 18143.
  - D: 2862, 3915, 5015, 5657, 6217, 7088, 7758, 8684, 9869, 10567, 11086, 11875, 12594, 13362, 13487, 13816.
- Defects:
  - P:17234 references `Menu 3d`, which is not defined in the simpress file.
  - `Menu Reference` is defined but unused (P:1543, D:1417).
  - `Menu Tools` is empty in Writer (W:2330–2333).
  - S:9654 is the Review block but has id `Reference-Menu`.
  - P:4530 has id `Home-Findbar` but dispatches `.uno:Presentation`.
  - S:15300 (Object tab) reuses `Menu Draw`.
  - W:20791–20799 is an empty toolbox, followed by `separator50` at W:20825.
- Menu-only commands: 42 entries in `office-parity.json` have `inventory_where` starting with "≡ " (snapshot 2026-11-06). `office_parity_ui.py:164` separates tab-menu commands from ribbon drop-downs; `check-office-parity.py:40` emits the "≡" locations. Extend it to list every menu-only command per page, including those outside the parity set.
- Suggested gates:
  - Structural lint: no `ManagedMenuButton` whose menu is the page's own tab menu inside a `priority-1` DropdownBox.
  - Every `:Menu X` reference resolves to a `GtkMenu` in the same file.
  - Parity "≡-only" count is zero.
  - Extend `check-ribbon-scaling.py` to assert no unnamed DropdownBox button is visible at the four test widths.
- Prefer generator edits (`scripts/patches/generate-ribbon-*.py`) over hand edits. The removed `MenuButton` msgctxt entries need cleanup in `l10n/vi-overrides.jsonl` and `l10n/access-keys-snapshot.json`.

## B. Tab row and menu bar
- Contextual pages sit between View and Help in child order (W: View 9831, Table Design 10773 … HeaderFooter 19229, Help 19726, Extension 19936). Moving them changes packing positions and key-tip expectations.
- Menubar toggle: `.uno:Menubar` is on the View page (W:10081, S:10107, P:8282, D:6711) and in the View tab menu (W:2368, S:2207, P:2231, D:2076). It is absent from all four `menubar/menubar.xml` files and from `popupmenu/notebookbar.xml`.
- Persistence: `ToggleMenubar` writes `HasMenubar` on the current mode node (`SfxNotebookBar.cxx:535–541`). `ShowMenubar` applies to every frame of the same application (`:453–481`). Startup reads `HasMenubar` at `:391–404`.
- Draw: `Active=Default` at `ToolbarMode.xcu:802–804`; Tabbed `HasMenubar=true` at `:864`.
- Key handling: `KeyTips::ModKeyHdl` and `KeyHdl` gate only on tab-row visibility (`HstRibbonKeyTips.cxx:384`, `404–436`). There is no menubar-visibility check; Alt+F is exempt at `:425`. Runtime checks are needed for mnemonics with the menubar visible, and for F10 with it hidden and visible.
- Feature search index: module menu bar settings plus `Addons.xcu` `OfficeMenuBar` (`hst-feature-search.patch:98`, `266–269`). I did not verify whether ribbon-only commands are indexed.
- Terminology edits:
  - `.uno:Menubar` label: `l10n/vi/officecfg.jsonl:852`, `data/l10n/vi-glossary.json:1413`, `l10n/access-keys-snapshot.json:937–938`.
  - `labelInsertMedia`: `l10n/vi-overrides.jsonl:3192`, `3226`, `l10n/access-keys-snapshot.json:934`, `936`.
  - `office-parity.json:753–755`, `9051–9053`.
- `Addons.xcu`:
  - The Context list omits `com.sun.star.drawing.DrawingDocument` (`:22`).
  - Duplicate `NumberToWords` labels (`:108`, `:118`).
  - Duplicate `FormatDate` (`:45`, `:175`).
  - Node `m8` is declared after `m15` (`:282`).
  - The en-US values are Vietnamese (`:27–29`).

## Not verified
- No runtime checks and no non-Home screenshots.
- Draw trailing-block contents beyond Home.
- Vietnamese labels of the classic top-level menus.
- Position of the HST add-on menu in the menu bar.
- Visual styling of contextual tabs.
- Targets of the upstream Help entries.
