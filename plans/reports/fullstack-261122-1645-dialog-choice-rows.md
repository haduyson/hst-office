# Sửa hộp thoại Python UNO của HST bị đè hàng trên Linux (1.0.4)

Ngày 2026-11-22 (Asia/Saigon). Nhánh `fix/dialog-choice-rows-1.0.4` (từ `origin/main` 069e9191), đã push, chưa merge main. Không build gói.

## Kết quả

Hai commit:

- `85944ee2 fix(dialogs): grow radio/check rows and spin fields to the size the GTK theme draws them`
- `7506a0ea docs(help): explain missing dialog title bars on Hyprland and other tiling compositors`

| Việc | Trạng thái |
|---|---|
| A. `fit_choice_rows` | Xong. Radio và checkbox được giãn tới chiều cao ưu tiên của peer. Hàm dùng chỗ trống bên dưới trước, phần còn thiếu thì đẩy các control bên dưới và đáy hộp xuống. Control đã vừa thì không đổi gì. |
| B. Ô số có spin | Xong, làm chung qua `fit_spin_widths`: mọi control có `Spin=True` được nới tới chiều rộng ưu tiên, và các control cùng hàng bên phải dời theo, không vượt lề phải. Áp dụng cho `from`/`to` của Finish & Merge và `start` của `mail_merge_rule_dialog`. |
| C. Mục hỏi đáp Hyprland | Xong, thêm vào `help/meo-hay.html` (neo `#hyprland`) và `website/.../huong-dan/meo-hay/index.html`. |

## Tệp thay đổi

- `extensions/hst-vietnamese-tools/python/hst_office/dialog_native_sizes.py` (mới, 99 dòng): `fit_choice_rows`, `fit_spin_widths`, `fit_all`.
- `dialog_edit_heights.py`: tách bước đổi pixel sang AppFont thành `pixels_to_units(peer, pixels, horizontal=False)` để `fit_edits` và hàm mới dùng chung. Hành vi của `fit_edits` không đổi; vòng lặp có thêm giới hạn 64 bước để không treo khi phép đổi đơn vị trả sai.
- `dialogs.py`: thêm `dialog_native_sizes` vào dòng import, và gọi `dialog_native_sizes.fit_all(self)` ngay sau `createPeer` trong `execute()`, trước `fit_edits`.
- `dialog_modeless.py` (pop-up cập nhật) và `welcome_dialog.py`: hai chỗ này dựng hộp qua helper nhưng tự gọi `createPeer`, nên cũng gọi `fit_all` ngay sau đó.
- `tests/unit/test_dialog_native_sizes.py` (mới, 11 test).
- `help/meo-hay.html` và `website/office.hasontech.vn/huong-dan/meo-hay/index.html` (cùng nội dung, mỗi tệp thêm 18 dòng).

**Lệch so với đề bài.** Hàm đặt trong module riêng `dialog_native_sizes.py`, `dialogs.py` chỉ thêm import và lời gọi. Lý do: làm giống `dialog_edit_heights.fit_edits` (cũng là module riêng), và giảm đụng độ với nhánh a7. Mã mới dùng `LicenseRef-HST-Proprietary` kèm `Copyright (C) 2026 HASON TECH`.

## Lưu ý gộp nhánh cho S0

- Nhánh `fix/a7-update-order-mac-fullscreen-1.0.4` sửa `dialogs.py` ở chú thích `on_moved` (khoảng dòng 77-81) và trong `_move_to` (khoảng dòng 211-217). Nhánh này chỉ sửa dòng import (dòng 11) và thêm một dòng ở `execute` (dòng 160). Hai nhánh không chạm cùng đoạn.
- Đã chạy `git merge-tree` giữa nhánh a7 và nhánh này: gộp sạch, không xung đột.
- `_move_to` không cần gọi lại `fit_all`, vì model giữ nguyên kích thước đã giãn. Có test chứng minh chạy hai lần không đổi thêm.

## Kiểm thử

**Unit**
- `test_dialog_native_sizes` có 11 test:
  - Ở cấu hình vừa (gtk3 Adwaita 10 pt, Windows, macOS, gen), `fit_choice_rows` không đổi bố cục.
  - Ở Windows, macOS và gen, `fit_all` không đổi gì.
  - Bố cục thiết kế ban đầu không có control nào chồng nhau.
  - Ở ba case radio cao (7 pt, `GDK_SCALE=2` với `GDK_DPI_SCALE=0.5`, indicator 24 px): radio đủ cao, không control nào chồng nhau, thứ tự hàng giữ nguyên, lề đáy giữ nguyên.
  - Hàng "From recipient" dời nguyên khối, kèm hai ô số và chữ "to".
  - Khi còn chỗ trống bên dưới thì không dời gì.
  - Hai checkbox cùng hàng chỉ đẩy hàng dưới một lần.
  - Chạy hai lần không đổi thêm.
  - Không có peer thì giữ bố cục.
  - Ô spin nới đúng 53 đơn vị, và không vượt lề phải.
- `test_dialogs_fit_edits`, `test_welcome`, `test_update_popup` và `test_user_guide` đều qua.
- `test_dialog_on_screen` chạy riêng có 2 test fail, nhưng trên `origin/main` sạch cũng fail đúng 2 test đó, nên lỗi có sẵn chứ không do nhánh này (nhánh a7 có sửa tệp test này).
- Toàn bộ `tests/unit` chạy bằng `discover`: 3155 test, 1 lỗi, 19 bỏ qua.
  - Lỗi là `test_pdf_open.Run.test_the_hold_refuses_termination`. Đây là lỗi thứ tự chạy có sẵn: `test_ai_assistant`, `test_ai_ribbon_map` hay `test_automation_start` chạy trước sẽ để lại stub `com.sun.star.frame` không phải exception.
  - Tái hiện được chỉ với các tệp test chưa sửa (ví dụ `python3 -m unittest test_automation_start test_pdf_open`); chạy riêng thì qua.
  - Không liên quan thay đổi này: mã mới không import `com.sun.star.frame`.

**Xvfb** (gói 1.0.3 `linux-main` trong `/data/hst-agents/mailmerge-hyprland/deb`, plugin gtk3; Xvfb `:163`, cổng 22163)
- "Trước" dùng mã Python có sẵn trong gói; "sau" dùng mã Python của worktree, nạp qua URP. Hộp được mở bằng `Dialog.execute` thật, chạy trong thread, nên đi đúng đường gọi trong `dialogs.py`.
- Đã dựng 4 hộp: Finish & Merge, Lời chào (greeting, 2 checkbox), Khối địa chỉ (1 checkbox) và cảnh báo lưu xlsx (1 checkbox).

| Cấu hình | Trước | Sau |
|---|---|---|
| Adwaita:dark mặc định | Radio vừa; ô số chỉ hiện "1 < >" bị che một phần | Radio không đổi (y và chiều cao giống hệt); ô số 51 đơn vị = 115 px, hiện đủ số và hai nút |
| Chữ 7 pt | Vòng tròn radio chạm và đè nhau; ô số trống | Hàng radio cao 14 đơn vị, không đè; hộp cao 262 → 275; ô số hiện số |
| `GDK_SCALE=2` + `GDK_DPI_SCALE=0.5` | Đè nặng | Hàng cao 20 đơn vị, không đè; hộp cao 262 → 317 |
| Theme indicator 24 px (BigRadio-dark) | Đè như ảnh của người dùng | Hàng cao 17 đơn vị, không đè; hộp cao 262 → 294; checkbox của hộp Lời chào cũng hết đè |
| Lời chào, Khối địa chỉ, cảnh báo lưu (Adwaita:dark) | | Số đo trước và sau giống hệt |
| gen (VCL tự vẽ) | | Số đo của cả 4 hộp trước và sau giống hệt |

Ảnh, số đo và script đặt ở `/home/office/plans/reports/assets/dialog-choice-rows-261122/`:
- ảnh và số đo: `before-*.png`/`after-*.png` và `*.txt`;
- script: `run_dialogs.sh` và `show_dialogs.py`.

Đã dừng mọi Xvfb và soffice do mình khởi động: không còn Xvfb `:163` và không còn soffice của profile tạm; profile tạm đã xoá. Không dùng HST1 và HST4.

## Vấn đề còn lại (ngoài phạm vi)

- Ở chữ 7 pt và `GDK_DPI_SCALE=0.5`, GTK3 vẫn vẽ ô nhập và listbox cao 34 px. Trong khi đó `fit_edits` chỉ giãn trong khoảng trống, không đẩy hàng, nên ô "File name" đè dòng "Example", và ô "Save in folder" đè hàng E-mail (xem `after-s2dpi05-finish.png`). Ô số cũng ưu tiên cao 38 px so với 34 px được cấp. Muốn sửa thì cho `fit_edits` (và listbox) đẩy hàng như `fit_choice_rows`. Việc này làm đổi bố cục macOS, vì edit ở đó cũng được giãn, nên cần chủ dự án quyết.
- Số liệu Windows và macOS trong unit test là kích thước control native điển hình, không đo trên máy. Hàm chỉ chạy khi chiều cao ưu tiên lớn hơn chiều cao đã đặt. Nên chụp xác nhận trên Windows (HST4, chỉ chụp) và macOS khi build chung.
- Cú pháp windowrule trong trang trợ giúp theo đúng báo cáo chẩn đoán: 0.45 trở về trước, 0.53/0.54 và 0.55+ (Lua). Với các bản khác, trang dẫn người dùng xem tài liệu Hyprland của đúng bản. Câu `center = true` trong ví dụ Lua suy ra từ ví dụ `float = true` của báo cáo, chưa kiểm trên máy có Hyprland.

## Câu hỏi chưa giải quyết

1. Có muốn mở rộng việc đẩy hàng sang ô nhập và listbox (vấn đề còn lại thứ nhất) trong 1.0.4 không?
2. app_id thật của hộp gtk3 trên Wayland (`soffice` hay `vn.hasontech.hstoffice-*`) vẫn chưa xác nhận. Ví dụ trong trang trợ giúp khớp cả hai.

Status: DONE_WITH_CONCERNS
Summary: Đã thêm `fit_choice_rows` và `fit_spin_widths` (module `dialog_native_sizes`, gọi từ `Dialog.execute`, từ hộp không modal và từ hộp chào mừng) cùng mục hỏi đáp Hyprland trong help và trên web. Trên Xvfb, hết đè radio và checkbox ở cả 3 cấu hình lỗi; ở Adwaita mặc định và gen, vị trí và chiều cao radio, checkbox giữ nguyên. Còn lại: ô nhập và listbox vẫn có thể đè khi chữ rất nhỏ, ngoài phạm vi.
