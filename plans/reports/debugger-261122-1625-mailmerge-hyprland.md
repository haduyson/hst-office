# Hộp "Finish & Merge" vỡ bố cục trên CachyOS + Hyprland (HST Office 1.0.3)

Ngày 2026-11-22 (Asia/Saigon). Việc này chỉ chẩn đoán: không sửa repo, không build, không commit.

## Tóm tắt

- **Hộp thoại là của HST.** Đây là hộp Python UNO dựng bằng toạ độ cố định theo đơn vị AppFont, không phải tệp `.ui` của LibreOffice. Mã ở `extensions/hst-vietnamese-tools/python/hst_office/mail_merge_finish_dialog.py:24-53`, dựng qua helper `dialogs.py:66-118`. Tệp trong gói 1.0.3 giống hệt `v1.0.3`.
- **Nguyên nhân đè nhau.** Mỗi hàng radio cao 10 AppFont và cách nhau 12 AppFont (dòng 27 và 33). AppFont tỉ lệ theo cỡ chữ giao diện. Còn vòng tròn radio do theme GTK3 vẽ có kích thước cố định theo pixel (`indicator-size` cộng spacing, border và padding; xem `vcl/unx/gtk3/salnativewidgets-gtk.cxx:2022-2047`). Khi vòng tròn cao hơn 12 AppFont (khoảng 1,5 lần chiều cao chữ), các hàng đè lên nhau. Điều này xảy ra khi chữ nhỏ so với widget: font giao diện nhỏ, `GDK_DPI_SCALE` hoặc text-scaling dưới 1, hoặc theme có indicator lớn. Lỗi đã tái hiện được trên Xvfb với gtk3.
- **Thanh tiêu đề.** Lỗi không phải của HST. Hyprland luôn báo cho GTK3 rằng compositor tự trang trí cửa sổ (SSD), nhưng Hyprland lõi không vẽ thanh tiêu đề. Vì vậy mọi cửa sổ GTK3 đều không có thanh tiêu đề, kể cả hộp thoại gốc của LibreOffice. Người dùng có thể đặt windowrule để hộp nổi và nằm giữa màn hình (xem mục 3).
- **Đề xuất sửa.** Thêm vào `dialogs.py` một bước tự giãn hàng radio/checkbox theo chiều cao ưu tiên của peer, cùng kiểu với `dialog_edit_heights.fit_edits`, và nới ô số. Công sức khoảng 1 ngày. Rủi ro thấp cho Windows/macOS nếu bước này không làm gì khi bố cục đã vừa.

## 1. Hộp thoại của ai

| Thành phần | Tệp:dòng |
|---|---|
| Lớp `FinishDialog`, kích thước 300x262 AppFont | `extensions/hst-vietnamese-tools/python/hst_office/mail_merge_finish_dialog.py:24` |
| 5 radio "What do you want to do?": y = 18 + i·12, cao 10 | `mail_merge_finish_dialog.py:26-28` |
| 3 radio "Recipients": y = 94 + i·12, cao 10 | `mail_merge_finish_dialog.py:31-34` |
| 2 `NumericField` có Spin, rộng 40 | `mail_merge_finish_dialog.py:35-37` |
| Bật/tắt nhóm File name/Folder và nhóm E-mail theo hành động | `mail_merge_finish_dialog.py:68-73` |
| Helper `Dialog`: `UnoControlDialogModel`, toạ độ Map AppFont, chỉ edit một dòng được nới chiều cao | `hst_office/dialogs.py:66-118`, `dialog_edit_heights.py:25-40` |
| Chuỗi tiếng Anh ("What do you want to do?", "Recipients", "From recipient", tiêu đề "Finish & Merge") | `mail_merge_texts.py:141-171` |

Mã nguồn LibreOffice gốc không có hộp nào mang chuỗi này (`grep` trong `upstream/libreoffice` chỉ thấy `dbaccess generalpagewizard.ui`, không liên quan). Chỉ hộp này của HST dùng `RadioButton`. Có 15 module khác dùng checkbox với cùng helper và cùng rủi ro, nhưng các hàng checkbox ở đó thưa hơn.

**Loại gói.** Từ ảnh không suy ra được bản AppImage hay rpm/deb. Trên Arch, AppImage là khả năng cao nhất. Điều này không ảnh hưởng chẩn đoán: AppImage 1.0.3 chứa đúng cây `/opt/hst-office1.0` của gói .deb, chỉ có plugin `gtk3` và `gen` (không có qt5/qt6/kf), và dùng GTK3 cùng theme của máy người dùng.

## 2. Nguyên nhân các phần tử đè nhau

### Giả thuyết và kết quả kiểm tra

Mọi phép thử dùng gói 1.0.3 `linux-main`, Xvfb, plugin gtk3 (trừ khi ghi khác), hộp được mở thật qua URP bằng `FinishDialog`. Script nằm ở `plans/reports/assets/mailmerge-hyprland-261122/show_finish.py` và `run_case.sh`.

| Case | 12 AppFont = | Chiều cao ưu tiên của radio | Kết quả | Ảnh |
|---|---|---|---|---|
| gtk3, Adwaita:dark, chữ 10 pt, scale 1 | 27 px | 22 px | Vừa, không đè | `gtk3-adwaita-dark-s1.png` |
| gtk3, Adwaita:dark, `GDK_SCALE=2` | 27 px logic | 22 | Vừa (thu nhỏ còn 50%) | (không lưu) |
| gtk3, Adwaita:dark, chữ **7 pt** | 20 px | 22 | **Vòng tròn chạm và đè nhau; số trong ô spin biến mất; edit đè dòng "Example"** | `gtk3-dark-font7.png` |
| gtk3, `GDK_SCALE=2 GDK_DPI_SCALE=0.5` | 14 px | 22 | **Đè nặng, chữ radio bị cắt** | `gtk3-dark-scale2-dpi05.png` |
| gtk3, theme thử có indicator 24 px (Adwaita-dark cộng CSS, đặt trong `/data/hst-agents/mailmerge-hyprland/themes`) | 27 px | **38** | **Đè giống ảnh người dùng** | `gtk3-bigradio-s1.png` |
| gen (VCL tự vẽ) | 18 px | 13 | Vừa, nhưng không có giao diện tối | `gen-s1.png` |

Ảnh nằm trong `/home/office/plans/reports/assets/mailmerge-hyprland-261122/`.

### Kết luận

- **Fractional scaling hay `GDK_SCALE` nguyên tự nó không gây lỗi.** Với `GDK_SCALE=2`, mọi thứ cùng nhân đôi và vẫn vừa. Phần lớn là vậy cả với fractional scaling, vì GTK3 vẽ ở scale nguyên rồi compositor mới thu nhỏ.
- **Lỗi xuất hiện khi tỉ lệ giữa chữ và widget lệch.** Đo trên ảnh người dùng: đường kính vòng tròn khoảng 1,5 lần khoảng cách hàng. Trên Adwaita-dark mặc định, tỉ lệ này chỉ khoảng 0,8. Tức là ở máy người dùng, widget GTK lớn khoảng 1,8 lần so với chữ. Các nguyên nhân phổ biến trên Hyprland:
  - font giao diện nhỏ đặt trong nwg-look hoặc gsettings;
  - `text-scaling-factor` dưới 1;
  - đặt `GDK_DPI_SCALE` dưới 1, thường đi kèm `GDK_SCALE=2` theo các hướng dẫn cho XWayland;
  - theme có indicator lớn.

  Màu vòng tròn được chọn (đĩa xanh nhạt, chấm tối) khớp với Adwaita-dark hoặc adw-gtk3-dark.
- **Lỗi gốc nằm trong thiết kế của HST.** Bố cục AppFont cố định giả định rằng ô radio cao không quá 10 AppFont. Không có bước nào đo lại chiều cao ưu tiên của radio hay checkbox như `fit_edits` đã làm cho edit. Các hộp `.ui` gốc của LibreOffice dùng widget và bố cục GTK thật nên không bị.
- **Ô số "1 < > to 2 < >".** Ô rộng 40 AppFont (88 px khi chữ 10 pt). GTK3 đặt hai nút spin nằm ngang nên chiếm gần hết ô (chiều rộng ưu tiên là 115 px). VCL vẽ ký hiệu SPIN_LEFT/RIGHT, tức các chữ `<` `>` (`vcl/source/control/spinfld.cxx:210-219`). Hiện tượng này có ở cả case mặc định. Khi chữ nhỏ, chữ số bị che hẳn.
- **Ô nhập và nút "lẫn vào nền".** Ảnh chụp lúc đang chọn "Edit individual documents". Theo `mail_merge_finish_dialog.py:70-73`, khi đó nhóm File name, Insert column name, Save in folder, Browse và toàn bộ nhóm E-mail bị đặt `Enabled=False`. Trạng thái tắt của theme tối (adw-gtk3-dark gần như không có viền entry) mờ đến mức trông như mất. Đây là hệ quả của thiết kế cộng với theme, không phải lỗi màu của HST (HST không đặt màu cho các control này). Dòng "Example: … .pdf" vẫn hiện khi chọn Edit; đây chỉ là điểm phụ.
- **"Nằm chồng lên tài liệu".** Hộp modal có cửa sổ cha nên Hyprland cho nó nổi và đặt giữa cửa sổ cha. Hành vi này là bình thường. Cảm giác "chồng" chủ yếu vì không có thanh tiêu đề.

## 3. Thanh tiêu đề trên Hyprland

**Bằng chứng.** Trong mã Hyprland, `src/protocols/ServerDecorationKDE.cpp`, compositor luôn gửi `ORG_KDE_KWIN_SERVER_DECORATION_MANAGER_MODE_SERVER` và bỏ qua yêu cầu của client. Chú thích trong mã ghi: "send default mode of SSD, as Hyprland will never ask for CSD". `XDGDecoration.cpp` cũng luôn trả về `MODE_SERVER_SIDE`. GTK3 tôn trọng giao thức KDE này nên bỏ thanh tiêu đề tự vẽ, trong khi Hyprland lõi không vẽ thanh tiêu đề nào (chỉ có plugin `hyprbars`).

**Phía LibreOffice.** `GtkSalFrame` tạo cửa sổ có trang trí bình thường, với type hint `DIALOG` (`vcl/unx/gtk3/gtkframe.cxx:1728-1765`). HST không tắt decoration.

**Kết luận.** Đây là hành vi chung của Hyprland với mọi ứng dụng GTK3, gồm cả cửa sổ chính và hộp `.ui` gốc của LibreOffice. Không phải lỗi của HST.

**Cách người dùng tự xử lý:**
- Di chuyển hộp bằng SUPER + kéo chuột trái (bind `movewindow` mặc định).
- Hoặc thêm windowrule. Trước hết chạy `hyprctl clients` khi hộp đang mở để xem `class` và `title` thật. Trên X11, dialog gtk3 có class `soffice`, còn cửa sổ chính là `vn.hasontech.hstoffice-*`; app_id trên Wayland cần xác nhận lại.
  - Hyprland 0.53/0.54 (cú pháp `match:`):
    ```
    windowrule = float on, match:class ^(soffice|vn\.hasontech\.hstoffice.*)$, match:title ^(Finish & Merge|Hoàn tất và trộn)$
    windowrule = center on, match:class ^(soffice|vn\.hasontech\.hstoffice.*)$, match:title ^(Finish & Merge|Hoàn tất và trộn)$
    ```
  - Hyprland 0.45 trở về trước: `windowrulev2 = float, class:^(soffice|vn\.hasontech\.hstoffice.*)$, title:^(Finish & Merge)$` (và tương tự với `center`).
  - Hyprland 0.55 trở lên (cấu hình Lua): `hl.window_rule({ match = { class = "...", title = "..." }, float = true })`.
  - Từ 0.46, regex phải khớp toàn bộ giá trị. Rule float là rule tĩnh nên phải khớp ngay lúc cửa sổ mở, theo tiêu đề có sẵn khi tạo.
- Muốn có thanh tiêu đề thì cài plugin `hyprbars`.

## 4. Đề xuất sửa (chủ dự án quyết đưa vào 1.0.4 hay không)

| # | Việc | Công sức | Rủi ro Windows/macOS |
|---|---|---|---|
| A | Trong `dialogs.py`, ngay sau `createPeer`, thêm `fit_choice_rows`: lấy `getPreferredSize().Height` của RadioButton/CheckBox, đổi sang AppFont (như `fit_edits`). Nếu cao hơn `Height`, giãn control đó và đẩy mọi control nằm dưới xuống thêm đúng phần chênh, rồi tăng `model.Height` của hộp. Không làm gì nếu tất cả đã vừa. | 0,5–1 ngày, gồm test đơn vị cho phép đẩy hàng và ảnh chụp gtk3 Adwaita, font 7 pt, theme indicator lớn | Thấp. Trên Windows và macOS radio/checkbox cao khoảng 13–18 px, không vượt 10 AppFont nên bước này không chạy. Cần một lượt ảnh chụp Windows (HST4, chỉ chụp, không click) và macOS để xác nhận. Hộp có thể cao hơn màn hình nhỏ, nhưng `on_oversize` đã có. |
| B | Ô số: đặt `Width` theo chiều rộng ưu tiên của peer (hoặc tối thiểu khoảng 60 AppFont) và dời "to"/ô thứ hai cho tương ứng. Hoặc bỏ `Spin=True` chỉ trên gtk3. | 1–2 giờ | Thấp. Trên Windows/macOS nút spin dọc và hẹp nên ô rộng hơn chỉ thừa chỗ. |
| C | (Tuỳ chọn) Nhóm không áp dụng thì ẩn thay vì tắt, hoặc thêm một dòng gợi ý, để theme tối không còn cảnh "ô lẫn vào nền". | 2–4 giờ, có thay đổi UX | Trung bình về UX. Cần thống nhất với mockup 04 trong `plans/261113-1215-mail-merge-ux`. |
| D | Chuyển sang bố cục tự co giãn (.ui/weld). Extension Python không có API weld nên phải thêm mã C++ trong `patches/`. | Nhiều ngày | Cao. Không phù hợp cho 1.0.4. |

Khuyến nghị: làm A + B, khoảng 1 ngày kể cả kiểm thử 3 nền tảng. Phương án A sửa luôn cho 15 module dùng checkbox. Phần thanh tiêu đề chỉ cần thêm một mục FAQ hoặc trợ giúp cho người dùng Hyprland/Sway, không sửa mã.

Phòng tái diễn: thêm vào bộ kiểm tra GUI trên Linux một ma trận "font 7 pt + theme indicator 24 px". Script repro ở thư mục assets dùng lại được.

## Dọn dẹp

Xvfb `:161` và các soffice của từng case (cổng 22161) đều đã dừng ở cuối mỗi case; profile tạm đã xoá. Chỉ còn bản gói đã giải nén, theme thử và ảnh trong `/data/hst-agents/mailmerge-hyprland/`. Không đụng tới HST1 và HST4.

## Câu hỏi chưa giải quyết

1. Cấu hình thật của người dùng: tên GTK theme, font và cỡ chữ giao diện (`gsettings get org.gnome.desktop.interface font-name` và `text-scaling-factor`), `GDK_SCALE`/`GDK_DPI_SCALE`, scale màn hình trong `hyprctl monitors`, bản AppImage hay gói. Những thông tin này sẽ xác nhận tỉ lệ khoảng 1,8 lần đo từ ảnh.
2. Trong ảnh người dùng, vòng tròn có vẻ được vẽ trọn, còn trên Xvfb/X11 nó bị cắt theo khung control. Có thể đây là khác biệt khi vẽ trên Wayland; chưa kiểm được vì máy dev không có compositor Wayland.
3. app_id thật của dialog gtk3 trên Wayland (`soffice` hay `vn.hasontech.hstoffice-*`) để rule `match:class` chính xác.

Status: DONE_WITH_CONCERNS
Summary: Hộp Finish & Merge là hộp UNO Python toạ độ AppFont cố định của HST. Theme GTK3 vẽ vòng radio theo pixel cố định, lớn hơn hàng 12 AppFont khi chữ nhỏ so với widget, nên các hàng đè nhau (đã tái hiện trên Xvfb). Thanh tiêu đề mất là hành vi chung của Hyprland (luôn báo SSD nhưng không vẽ). Đề xuất A+B khoảng 1 ngày, rủi ro thấp cho Windows/macOS.
