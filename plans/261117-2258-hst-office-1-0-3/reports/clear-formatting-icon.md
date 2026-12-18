# Biểu tượng "Xóa định dạng" — cục tẩy trắng (HST Office 1.0.3)

Yêu cầu của chủ dự án (21/11 06:25): cục tẩy trong biểu tượng "Xóa định dạng" / "Xóa định dạng trực tiếp" đang màu đỏ, cần đổi sang màu trắng ("đã xóa sạch"). Chủ dự án đã duyệt bản vẽ lúc 06:45 (qua S0). Bản tích hợp giống từng điểm ảnh với bản đã duyệt (`compare -metric AE` = 0).

## 1. Lệnh và tệp biểu tượng (nguyên nhân gốc)

- Cả hai mục menu dùng hai lệnh: `.uno:ResetAttributes` (menu chuột phải của Writer, Sheets và Slides; menu Định dạng của Sheets) và `.uno:SetDefault` (menu Định dạng của Writer và Slides, Ctrl+M). Ribbon dùng cùng hai lệnh này (ví dụ `MenuHstEditingClear-formats` của Sheets → `.uno:ResetAttributes`). Không file `.ui` hay patch nào gọi thẳng tên ảnh.
- Trong Colibre, `links.txt` trỏ `setdefault` sang `resetattributes`, nên cả hai lệnh dùng chung một hình: chữ "A", cục tẩy đỏ (`#d42314`/`#ff9198`) và một vạch chân.
- Cục tẩy đỏ **chỉ** xuất hiện ở kiểu **Cổ điển** (`hst_classic`/`hst_classic_dark`). Đây là kiểu mặc định từ `hst-icon-theme-classic-default.patch`, gồm Colibre SVG cộng một lớp glyph HST. Lớp này trước đây không có `resetattributes`, nên VCL lấy hình đỏ của `colibre_svg`/`colibre_dark_svg`, ở cả ba cỡ `cmd/sc_` 16 px, `cmd/lc_` 24 px và `cmd/32/`.
- Kiểu **Hiện đại** (`hst_modern*`) và lớp dự phòng `hst*` vốn đã vẽ cục tẩy trắng viền mực (`icon-themes-src/hst*/glyphs/stage-1*/resetattributes.svg`). Bản tối của chúng chỉ có viền trắng, không tô, theo quy ước của Colibre tối. Hai kiểu này không đổi.
- Theme dựng từ mã nguồn HST (`scripts/brand/build-hst-icon-theme.py`), không phải từ patch LibreOffice. Vì vậy bản sửa nằm trong mã nguồn theme HST, không có tệp `.patch`, và chuỗi patch không đổi.

## 2. Bản sửa

Nhánh `fix/clear-formatting-icon-white-1.0.3`, commit `401d590f`, tách từ `rc/1.0.3` @ `b1b94421`.

- `icon-themes-src/hst-classic/{light,dark}/cmd/{sc_resetattributes,lc_resetattributes,32/resetattributes}.svg` (6 tệp mới). Chữ "A" và vạch chân là path gốc của Colibre (CC0 1.0, giữ nguyên bố cục, kể cả vạch chân xanh ở cỡ 24). Cục tẩy vẽ mới (CC-BY-4.0): hình chữ nhật nghiêng 45° đặt đúng vị trí và cỡ của cục tẩy Colibre, đầu tẩy bo tròn, có một vạch ngăn đai.
  - Nền sáng: thân trắng `#ffffff`, viền và vạch đai bằng mực Colibre `#3a3a38`. Nét 1,2 px ở 16 px, 1,15 px ở 24/32 px.
  - Nền tối: thân trắng đặc `#fafafa`. Vạch đai được khoét rỗng để nền menu tối lộ qua, nên thân tách khỏi chữ "A" trắng và vẫn đọc ra hình cục tẩy.
- `scripts/brand/draw-hst-classic-eraser.py` (mới): sinh 6 SVG trên từ Colibre của cây LibreOffice. `--check` báo khi tệp đã cũ, ví dụ sau khi Colibre đổi. Nếu không tìm thấy cục tẩy đỏ đúng dạng mong đợi, script dừng với lỗi.
- `scripts/brand/hst_classic_icons.py`: thêm `redrawn(theme)`. `overlay()` nhận thêm tham số `own`: các hình được vẽ lại sẽ trả lời chính yêu cầu của chúng và mọi link Colibre dẫn tới chúng (`sc_/lc_/32 setdefault`). Lời ghi trong `COPYING.txt` của lớp phủ cũng được cập nhật.
- `scripts/brand/build-hst-icon-theme.py`: sửa 1 dòng để truyền `classic.redrawn(theme)`.
- `icon-themes-src/hst-classic/README.md`: giải thích nguồn gốc và giấy phép.
- Không đụng tới `vcl/source/hst/coat`, `.ui` notebookbar, các patch ribbon hay các tệp của tác tử phase 06.
- Quy tắc thin-hook: không có thay đổi C++; toàn bộ là mã và tài sản của HST (Python và SVG).

## 3. Kiểm thử

- Test hồi quy mới `test_clear_formatting_erases_with_a_white_eraser` trong `tests/brand/test-hst-classic-icons.py`. Test kiểm cả hai theme ở ba cỡ: `resetattributes` và `setdefault` trỏ vào cùng hình HST, hình không còn màu đỏ của Colibre, và có thân trắng.
- `tests/brand/test-hst-classic-icons.py` 8/8 OK; `test-hst-icon-theme.py` 7/7 OK; `test-hst-modern-icons.py` 8/8 OK; `test-hst-icon-weight-check.py` 9/9 OK.
- Dựng thật lớp phủ từ cây pristine 26.8.3.1: `images_hst_classic*.zip` có 719 mục. `links.txt` có 12 alias mỗi theme (sc/lc/32 × resetattributes/setdefault × png/svg) → `hst/cmd/...resetattributes.svg`.
- Độ đậm, đo bằng `check-hst-icon-weight.measure` và so với trung vị Colibre cùng bề mặt (cut, copy, paste, formatpaintbrush, bold, italic):

| Cỡ | Nền sáng: mới / trung vị Colibre | Lệch |
|---|---|---|
| 16 px | 1,128 / 1,312 | −14 % (đạt ±15 %) |
| 24 px | 1,043 / 1,383 | −25 % (nhẹ hơn) |
| 32 px | 1,198 / 1,503 | −20 % (nhẹ hơn) |

  - Ở nền tối, thân là vùng tô đặc nên số "stroke" (+20 đến +31 %) không phản ánh độ dày nét.
  - Không tràn khung. Độ nhòe (fringe) 16 px là 0,443, bản cũ 0,422; mức này do cạnh chéo 45° vốn có của Colibre.
  - Không có cạnh mềm hơn hình gốc.
  - Ở 24/32 px icon nhẹ hơn ngưỡng vì chữ "A" của Colibre vốn đã nhẹ hơn các icon bên cạnh (−13 %), và viền tẩy 1,15 px giữ đúng như bản chủ dự án đã duyệt.
  - Có sẵn phương án nét 1,45/1,5 px ở 24/32 px, đo được −14 % / −11 %: `/data/hst-agents/clear-fmt-icon/option-heavier-24-32.png`. Phương án này chưa tích hợp; xem mục Blockers.

## 4. Hình kiểm tra

- Bảng so sánh (cũ đỏ / mới trắng; 16/24/32 px × 100/150/200 %; sáng và tối; nền menu và nền hover theo token coat `#FFFFFF`/`#DEEBFD`, `#222B38`/`#25385C`): `/data/hst-agents/clear-fmt-icon/contact-sheet-final.png`. Bảng này giống hệt bản đã duyệt `contact-sheet-v1.png`.
- Ảnh phóng 8x cỡ 16/24: `/data/hst-agents/clear-fmt-icon/zoom-16-24-v1.png`.
- Ảnh chụp thật menu chuột phải và menu Định dạng của Writer (Linux, Windows HST3/HST5): **chưa có**.
  - Theo quy tắc mới (`batch-build-rule.md`), tác tử không tự gửi job build. Ảnh sẽ chụp từ gói của đợt batch.
  - Trên máy chủ không có instdir 1.0.3 nào để thay `images_hst_classic.zip` tạm thời, và `/data` chỉ còn khoảng 18 GB (mức sàn là 17 GB), nên không giải nén gói mới.

## 5. Build

- Chưa có build id: theo luật batch, branch đã được báo "READY FOR BATCH" cho S0.
- Cần chạy `tests/brand/test-hst-classic-icons.py`. Không có CppunitTest mới.
- Ảnh cần chụp từ gói: Linux GTK3 ở 100 % và 200 %; Windows ở 100/150 % (menu chuột phải và menu Định dạng của Writer, menu chuột phải ô Sheets, nút ribbon; sáng và tối).

## 6. Dọn dẹp

- Đã push nhánh và gửi "READY FOR BATCH" cho S0. Worktree `/home/wt/clear-fmt-icon` đã gỡ, không dùng `--force`. Mọi tiến trình do tác tử này khởi động đã dừng. Không chạm `rc/1.0.3` hay `main`.
- Không dùng Codex: bản vẽ được sinh bằng script hình học, rồi tự kiểm từng cỡ bằng ảnh phóng 8x.

Status: DONE_WITH_CONCERNS
Summary: Cục tẩy đỏ chỉ có ở kiểu mặc định Cổ điển (Colibre `resetattributes`, mà `setdefault` cũng trỏ tới). Lớp phủ Cổ điển giờ thay bằng chữ "A" và vạch chân của Colibre cộng một cục tẩy trắng tự vẽ, ở 3 cỡ, sáng và tối. Bản tích hợp giống bản đã duyệt; test đơn vị đạt; nhánh đã push và báo sẵn sàng cho batch.
Concerns/Blockers:
- Ảnh chụp thật trên Linux/Windows đang chờ gói batch của S0.
- Owner quyết định: ở 24/32 px, viền tẩy nhẹ hơn trung vị Colibre 20–25 %. Phương án (a) giữ đúng bản đã duyệt (hiện tại); (b) dùng nét 1,45/1,5 px (−14 %/−11 %, ảnh `option-heavier-24-32.png`), sửa 2 số trong `draw-hst-classic-eraser.py`.
- Owner quyết định: kiểu Hiện đại tối hiện vẽ cục tẩy chỉ có viền trắng, không tô. Có cần tô trắng đặc như Cổ điển tối không?
