# P6: tooltip dưới mép thanh công cụ, câu mô tả, chuỗi tiếng Việt (16/11/2026 00:25)

Nhánh `rm102/p6-tooltips`, tách từ `origin/rc/1.0.2-batch5` @080291a8, đã đẩy lên origin, chưa merge.
Worktree: `/home/wt-rm102-p6`.

| Commit | Nội dung |
|---|---|
| 8c538087 | Chuỗi ghim `STR_HST_RIBBON_PIN` cho P5. Commit riêng để P5 cherry-pick. |
| f43db76a | Câu mô tả và tên của hình mẫu cho Writer; đổi chữ vi sang "thanh công cụ". |
| 9ebaaf15 | Tip hiện dưới mép thanh công cụ; nút ▾ và nút nhóm thu dùng tip giàu. |
| ed424f35 | Tên ngắn theo hình mẫu (quyết định của chủ sở hữu 15/11). |
| cf8b0e02 | Tip dùng màu trình đơn, gtk3 đọc được. |

Patch mới `hst-ribbon-mockup-tooltip.patch` đang ở dòng cuối `series`. Lead chốt vị trí, theo thứ tự P0 thì ngay sau `hst-ribbon-mockup-compact`.
Nhánh phụ `rm102/p6-vi-batch` (804e34ac) chứa chuỗi vi của nút "Hiệu ứng chữ" do P7W gửi. Chỉ gộp nhánh này **sau** patch của P7W: apply-overrides báo lỗi khi khóa chưa có trong `.po`.

## Kết quả

- **Vị trí.** Mép trên tip nằm 2 px dưới mép dưới thanh công cụ. Mép trái tip thẳng mép trái nút, cách mép cửa sổ ít nhất 4 px. Các khoảng này nhân theo tỉ lệ màn hình.
  - Vị trí tính trong `vcl/source/app/help.cxx`: đi ngược lên từ nút tới `NotebookBar`. Nếu nút nằm trong popup (thanh công cụ nổi của chế độ gọn, nhóm thu mở ra) thì tip treo dưới mép popup đó.
  - Mục trên hàng thẻ treo dưới hàng thẻ. Ở chế độ gọn, các mục này treo dưới hàng lệnh nhanh.
  - Đo trên Linux gtk3, 1366 px: mép thanh công cụ ở y = 178, tip ở y = 180; mép trái tip trùng mép trái nút Gạch chân.
- **gtk3.** GTK 3.24 đặt tooltip native theo vị trí con trỏ và bỏ qua vùng tip (`gtk_tooltip_position`: vùng cao hơn 56 px thì neo theo con trỏ). Vì vậy tip đặt dưới mép thanh công cụ luôn dùng `HelpTextWindow` của VCL.
  - Wayland: popup được toolkit đặt bằng `SalFrame::PositionByToolkit`, như menu.
  - Khi chuyển sang nút khác, tip được tạo lại thay vì di chuyển.
  - Không cần sửa `gtkframe.cxx`.
- **Màu.** Tip là thẻ sáng, viền xám, lấy màu trình đơn của theme (tối khi theme tối). Lý do: trên gtk3, chữ của tip VCL ra màu tối trên nền tooltip native đen (ảnh `after` lần đầu không đọc được).
- **Rộng tối đa 300 px.** Câu mô tả tự xuống dòng. Nếu riêng tên đã rộng hơn 300 px thì tip rộng theo tên.
- **Trễ.** Giữ `HelpSettings::GetTipDelay()` = 500 ms, nằm trong dung sai 450 ± 100 ms. Không thêm cấu hình riêng cho thanh công cụ.
- **Nút ▾ và nút nhóm thu.** `Help::ShowQuickHelp` đổi tip thường của MenuButton/PushButton trong NotebookBar thành tip giàu: dòng đầu đậm, đặt dưới mép. Ảnh xác nhận nút "Đoạn văn ▾".
- **Tên in đậm theo hình mẫu.**
  - 23 nhãn tooltip mới đặt qua vi-overrides (khóa TooltipLabel của officecfg).
  - 9 nhãn quyết định 13/11 đổi sang tên ngắn theo quyết định chủ sở hữu 15/11 ("Biểu đồ", "Ngắt trang", "Liên kết"…).
  - 15 lệnh Writer không có TooltipLabel riêng thì lấy tên từ bảng mới `app_titles` → `aHstRibbonTitles`, kèm phím tắt của lệnh ("Gạch chân (Ctrl+U)"). Nhãn menu và nhãn nút không đổi.
- **Câu mô tả Writer Trang đầu/Chèn đúng lời hình mẫu.**
  - 39 câu ở `app_descriptions.writer`.
  - 30 câu `.ui` (`TabbedWriter|hstUxTip`) đổi bằng vi-overrides.
  - Ba câu hình mẫu kết thúc bằng "…" được đổi thành dấu chấm, theo luật không để dấu ba chấm ở cuối.
  - Ba ứng dụng còn lại vẫn đủ câu cho mọi lệnh: kiểm tra phủ đạt, danh sách ngoại lệ rỗng.
- **"Thanh công cụ".**
  - Thu gọn/Hiện đầy đủ, QAT trên/dưới, hai mô tả giao diện dạng thẻ, mẹo Alt và câu WhereIsCommand đều đã đổi.
  - Thêm chuỗi mới "Ghim thanh công cụ (Ctrl+F1)" (`STR_HST_RIBBON_PIN`), đã báo P5.
  - Sau khi áp đủ series và overrides, quét lại toàn bộ `.po` vi không còn chữ "ribbon" hay "dải lệnh".

## Kiểm tra

- Unit test: 2361 test của `tests/unit` đều đạt. `test_ribbon_tooltips` có thêm 3 test (19 cùng `test_vi_ribbon_terms`): vị trí, chữ "thanh công cụ", câu và tên của hình mẫu.
- `generate-ribbon-tooltips --check` khớp. `ribbon-tooltip-inventory` khớp với cây fresh-apply: không có `.ui` mới, inventory không đổi.
- `check-authored-lines` báo 0 lỗi. `fresh-apply2` (`/data/hst-agents/rm102/p6/fresh`) trả về 0.
- Dựng Linux `--modules vcl,sfx2,Library_merged`: q261115-234351-c2ab (ed424f35) và q261115-235847-2db0 (cf8b0e02) đều đạt.
- Ảnh trước/sau, overlay trên bản batch5 q261115-214048-09db, gtk3, Xvfb 1366 px, ở `/data/hst-agents/rm102/p6/shots/` (`cmp1.png`, `cmp24.png`).
  - Câu của Writer và tên lấy từ officecfg chỉ hiện sau khi dựng đủ gói (cần `sw.mo` và officecfg), nên trên overlay vẫn là câu cũ.
  - Không còn tiến trình Xvfb hay soffice nào của tôi.

## Còn lại và rủi ro

- Nút "Chọn ▾" và "Hình dạng ▾" của Writer không có `hst-ribbon-description` trong `.ui`, nên không có tip. Việc này thuộc P7W (thêm dòng mô tả cùng mục `.po` rỗng); P6 sẽ thêm bản vi trong đợt vi-overrides.
- Windows (HelpTextWindow, 100 % và 150 %) và Wayland chưa chạy thật, để P9 kiểm.
- Ở chế độ gọn, tip của mục trên hàng thẻ treo dưới hàng lệnh nhanh, không phải dưới hàng thẻ.
- Khi không đủ chỗ ở dưới (cạnh dưới màn hình), tip đặt lên trên nút.
- Tệp ngoài danh sách sở hữu, đã báo điều phối:
  - `tests/unit/test_ui_mode_neutral_descriptions.py`: 1 dòng, điều phối đã duyệt.
  - `scripts/patches/generate-ribbon-tooltips.py`: thêm bảng tên ngắn, là bộ sinh của patch P6 sở hữu.

## Cập nhật 16/11: nhãn thanh công cụ theo hình mẫu, cả 4 ứng dụng

Nhánh `rm102/p6-tooltips` đầu nhánh b995b2f0; nhánh `rm102/p6-vi-batch` đầu nhánh e8ed7029, đã gồm toàn bộ thay đổi của `rm102/p6-tooltips`.

Tôi so nhãn trên nút của `notebookbar.ui` với tên trong 4 hình mẫu (`spec-mockup.html`, `hinh-mau-sheets/slides/draw.html`), trên cây đã áp đủ series của nhánh tích hợp @f9540c66. Nhãn khác hình mẫu được sửa trong `l10n/vi-overrides.jsonl`:
- 115 nhãn lệch từ lượt so đầu: 113 nhãn khớp thẳng hình mẫu, 2 nhãn thụt lề theo đa số.
- 7 nhãn dùng chung có tên khác nhau giữa các hình mẫu: chốt theo quyết định của điều phối ngày 16/11 (bảng dưới).

Quy tắc: mỗi lệnh dùng chung có một tên ở mọi ứng dụng. Hình mẫu Writer quyết định; nếu Writer không có lệnh đó thì lấy tên đa số của các hình mẫu còn lại.

Tên cuối của các lệnh từng có tên khác nhau giữa các hình mẫu:

| Lệnh | Tên |
|---|---|
| IncrementIndent / DecrementIndent | Tăng thụt lề / Giảm thụt lề |
| BackgroundColor | Nhãn chung giữ "Màu nền"; tên in đậm của tooltip theo từng ứng dụng: Writer "Màu nền đoạn", Sheets "Màu tô". Nhãn trên nút của Writer/Sheets cần P7 đặt label trong .ui |
| SpellOnline | Kiểm tr~a chính tả tự động |
| ChangeTheme | Giao diện |
| TextdirectionTopToBottom | Hướng chữ (hai hình mẫu hòa nhau; chọn tên ngắn) |
| CellVertCenter | Căn chữ giữa |
| MacroDialog | ~Macro |
| BasicIDEAppear | Trình soạn macro (mở trình soạn Basic) |
| Hide / Show (Sheets) | Giữ "Ẩn trang tính" / "Hiện trang tính": nhãn này cũng là mục của menu Trang tính |

Vài tên khác theo hình mẫu: Gạch chân, Căn giữa, Căn trái, Căn phải, Gạch đầu dòng, Đánh số, Phông chữ, Cỡ chữ, Tăng cỡ chữ, Giảm cỡ chữ, Gạch ngang, Màu chữ, Màu tô sáng, Thay thế, Đối tượng, Chữ nghệ thuật, Giới thiệu HST Office, Trợ giúp.

### Kiểm tra
- Phím truy cập menu: `check-access-keys.py` báo 0 lỗi nghiêm trọng. Lần sửa đầu làm phát sinh 24 lỗi; đã gỡ bằng cách:
  - chuyển `~` của vài nhãn sang chữ khác;
  - đổi tên nhãn trong 6 ngoại lệ ở `l10n/access-keys-exceptions.json`;
  - thêm 1 ngoại lệ cho "Th~ay thế" ở Writer > Edit (nhãn này không còn chữ cái nào trống trong cả 4 ứng dụng).
- Unit test: 2361 bài đạt.
- `apply-overrides` không báo thiếu khóa mới.

### Cần lưu ý
- Nhãn dùng chung cũng hiện ở menu cổ điển của mọi ứng dụng.
- Sửa sau quyết định của điều phối 16/11 (commit 5a277207 trên `rm102/p6-tooltips`; `rm102/p6-vi-batch` @ 259526ea):
  - "Màu tô" (Sheets) và "Màu nền đoạn" (Writer) chỉ còn đúng ở tên in đậm của tooltip. vi-overrides không thêm được khóa mới, mà UI.po không có khóa BackgroundColor riêng cho từng module.
  - BasicIDEAppear đổi thành "Trình soạn macro".
  - Thêm câu cho 4 lệnh Draw mới: SpacePara1, SpacePara15, SpacePara2, TextdirectionLeftToRight.
