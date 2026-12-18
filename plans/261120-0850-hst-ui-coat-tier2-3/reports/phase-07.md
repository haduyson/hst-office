# Báo cáo phase 07: thanh tab tài liệu theo lớp áo HST

Cập nhật 21/11/2026 (giờ Sài Gòn). Thực hiện: coat-p07 (Claude: đọc thiết kế, rà mọi diff, build, test, ảnh, báo cáo); Codex Sol (`gpt-6.2-sol`) viết mã theo từng bước, rà chéo độc lập một lượt.

## Kết quả
- **Trạng thái: xong kèm lưu ý.** Dải tab tài liệu vẽ theo token khung; màu ứng dụng chỉ còn là vạch 3 px trên tab đang chọn và chấm trước tên (D8); dải giữ 32 px.
- Một patch mới: `patches/libreoffice/hst-ui-coat-doctabs.patch`, áp fuzz 0 sau cả series + `hst-ui-coat-frame-tokens.patch`. Không sửa `series`, `.po`, l10n, `.suppr`; không đổi `.ui` (gla11y không áp dụng); không thêm chuỗi giao diện.
- Nhánh `feat/hst-ui-coat-doctabs` (từ `feat/hst-ui-coat-tokens` @894407fc), đã push; worktree `/home/wt/coat-p07-doctabs` đã gỡ.
- Nhánh build tạm (không gộp): `build/hst-ui-coat-doctabs` = đầu nhánh + dòng series (frame-tokens, doctabs) + gộp `feat/hst-ui-coat-icons` @67295bbb và dòng `hst-ui-coat-icons.patch` để có glyph `hst-frame`; `build/hst-ui-coat-doctabs-red`.

## Thay đổi
- **Giao diện** (`framework/source/uielement/hstdocumenttabcoat.cxx`, tệp HST mới; `documenttabbar.cxx` chỉ rẽ nhánh):
  - nền dải `aFrameSurface`; chữ giữ phông công cụ của dải (độ đậm theo `type::Body`): phông `type::Body` (phông ứng dụng) làm dải cao 33 px trên Linux 125 %, trái D8, nên giữ cỡ phông cũ — lệch yêu cầu "chữ `type::Body`" giống phase 05; tab chọn nổi `aFrameSurfaceRaised`, bo trên `radius::Control`, nối liền tài liệu bên dưới; 3 hàng trên cùng của tab chọn là màu ứng dụng;
  - tab khác phẳng, hover viên bo `aHover`; vạch ngăn ngắn `aFrameDivider` giữa các tab phẳng; đường đáy `aFrameDivider`, hở dưới tab chọn;
  - chấm màu ứng dụng 6 px trước tên mọi tab; tên màu `aText` (tab chọn đậm), "…" chỉ khi hết chỗ; tooltip tên đầy đủ đã có sẵn (`RequestHelp`);
  - dấu "đã sửa" là chấm `aText` (không còn dùng màu ứng dụng);
  - nút đóng và "+" dùng glyph `hst-frame/16/tabclose|tabnew` của bộ biểu tượng (phase 08, bản nét mảnh 67295bbb), vòng tròn hover `aHover` (`aPressed` trên tab đang hover); thiếu glyph thì vẽ vector `aIcon`;
  - khi dải phải co tab (nhiều tài liệu): tab không chọn, không hover nhường chỗ nút đóng cho tên; tab chọn bỏ chấm (đã có vạch). Đạt yêu cầu S0: 8 tab @125 % hiện ít nhất bằng số ký tự như trước (ảnh writer-8 125 %).
  - Tắt lớp áo, High Contrast, `FrameCoat/DocumentTabs=false`: giữ nguyên cách vẽ và bố cục cũ.
- **Màu ứng dụng (token mới, S0 duyệt)**: `hst::design::AppMark` + `Palette::aAppMark[5]` trong `designtokens.hxx/.cxx` (một khối riêng; phase 15 có thể dời). Giá trị lấy đúng điểm dừng gradient biểu tượng ứng dụng trên Trang chủ: Writer `#466FE3`, Sheets `#1E8E3E`, Slides `#E8590C`, PDF `#E5483F`; **Draw `#A86A00` là giá trị đã chỉnh** (màu hổ phách đậm nhất của biểu tượng `#D58A08` chỉ 2,6:1 trên nền sáng). Mọi màu ≥ 3,3:1 trên `aFrameSurface`/`aFrameSurfaceRaised` sáng và tối. `documenttabgroup.cxx`: `lcl_moduleColor` hết màu viết cứng; module lạ dùng `aMuted`. Màu này dùng cho cả kiểu cũ (một nguồn duy nhất).
- **Trợ năng** (`hstdocumenttabaccessible.cxx`, tệp HST mới, cả hai kiểu vẽ): dải là `PAGE_TAB_LIST` "Thẻ tài liệu"; mỗi tài liệu một `PAGE_TAB` (tên, mô tả "đã sửa", trạng thái chọn, hành động chuyển tab); trong mỗi tab nút `PUSH_BUTTON` "Đóng thẻ"; nút "+" "Mở trong thẻ mới". Hành động được đẩy sang vòng lặp chính, bỏ khi dải ẩn/khóa/đổi tab; sự kiện trợ năng không chạy trong Paint (gộp một user event).
- **Móc vs mã HST**: tệp HST mới 1 149 dòng (coat 453, trợ năng 696) + test 591; móc: `documenttabbar.*` +182/−20 (tệp do HST tạo từ trước, giấy phép MPL: rẽ nhánh lớp áo, giao diện host trợ năng, theo dõi đổi bố cục), `documenttabgroup.cxx` +13/−12, token +16, makefile 4 dòng (`Library_fwk.mk` 3, `Module_framework.mk` 1 — tệp dùng chung, phase 15 hòa giải).
- **Ngoài danh sách sở hữu** (không phase nào khác sở hữu): `include/vcl/hst/designtokens.hxx`, `vcl/source/hst/designtokens.cxx` (S0 cho phép), `framework/Library_fwk.mk`, `tests/runtime/hst_frame_shot_cases.py` (dải giờ là `PAGE_TAB_LIST`), `tests/runtime/hst_gui_x11.py` (kiểm màu tab chỉ quét nửa trái, tránh banner xoay vòng), `tests/runtime/hst_doctabs_shots.py` (mới). `css/doctabs.cxx` để rỗng: dải là VCL.

## Kiểm thử
- **Đỏ**: q261121-004018-2218 (stub trên giao diện cuối): `CppunitTest_framework_hst_documenttabcoat` chạy 11, hỏng 9, toàn bộ assertion, không lỗi/crash (2 test đạt sẵn: token đủ 3:1, test phông — test phông sau đó viết lại thành `testCoatKeepsToolFontSize`, vốn cũng đạt với stub).
- **Xanh**: q261121-032905-ce61 (đầu nhánh cuối fdca82ff): `CppunitTest_framework_hst_documenttabcoat` 11/11 và `CppunitTest_vcl_hst_coat` đạt. Test gồm: tương phản AppMark, ánh xạ module, điểm ảnh dải sáng/tối 100/125 %, hover nút đóng, glyph dự phòng, kích thước nút đóng, chiều rộng khung = phần vẽ, tab co giữ chỗ tên, tab hẹp ẩn nút đóng, phông giữ cỡ của dải, cây trợ năng + hành động.
- **Chạy thật Linux** (gói cuối q261121-032901-00ad; flash và thời gian chuyển tab đo trên gói q261121-004011-deb9 ngay trước sửa phông, Xvfb riêng, qua `no-hst-telemetry.sh`):
  - `check-document-tabs.py` (gói cuối): 39 đạt, 2 hỏng "Calc/Impress không có menubar cổ điển". Heuristic này đo vạch ribbon phía trên dải, ảnh hai bản giống nhau ở hàng đó; bản gốc cũng hỏng ca Impress, lượt trước của tôi chỉ hỏng Impress → lỗi chập chờn có sẵn, không do dải. Kiểm màu tab đạt (Writer xanh dương, Sheets xanh lá, Slides cam).
  - `check-tab-switch-flash.py` (Xvfb 1920×1080): 46 lần chuyển, hỏng 1 (`tabs impress -> impress`); bản gốc hỏng 2 (cùng ca impress + writer) — không hồi quy.
  - Thời gian chuyển tab (60 lần × 3 vòng, xen kẽ): gốc trung vị 213–220 ms, sau 206–215 ms → không chậm hơn (≈ −4 %, trong nhiễu). Không phải đo HST1 (việc của phase 15).
- **Rà chéo Codex Sol** (`codex-review.log`): sửa — sự kiện trợ năng trong Paint (blocker), bỏ sót sự kiện hình học/trạng thái, hành động khi dải ẩn/khóa, độ rộng tab không khớp phần vẽ, hàng đáy tab chọn trên mọi backend. Không sửa (có lý do): màu cũ cho kiểu nền tảng (S0/chủ dự án chọn một nguồn màu), phản chiếu RTL (giao diện chỉ vi/en), cache module (đo không chậm), DPI của test chiều cao (máy build 96 DPI).

## Ảnh
- Bộ đầy đủ `/data/hst-agents/coat-p07/review/`: `windows/` (HST1, 1920×1080, sáng/tối × 100/125 %, 10 ca: Writer/Sheets/Slides 1/3/8 tài liệu + Writer 14 = tràn dải), `linux/` (Xvfb 1366×768 gtk3, như trên + ca hỗn hợp Writer+Sheets+Slides trong cửa sổ HST Office), cặp trước/sau từng ca ở `pairs-windows/`, `pairs-linux/`. "Trước" = gói phase 01 (q261120-100214-b4a7 / MSI q261120-100228-e233); một tab cạnh tab chọn đang hover.
- Ảnh tổng: [phase-07-doctabs-before-after.png](phase-07-doctabs-before-after.png) (trên: trước, dưới: sau). Chiều cao dải trước/sau: 32 px ở mọi ca, cả hai nền tảng.
- Ghi chú: 8 tab tên ngắn vẫn vừa dải ở 1366/1920 px nên thêm ca 14 tab để thấy tràn. Windows không có ca hỗn hợp (khởi động `--nodefault`, không có Trang chủ).
- Khóa console HST1: 8 lượt, mỗi lượt ≤ 18 phút; tỉ lệ hiển thị trả về 100 % (đã kiểm). `D:\hst-test\coatp07` đã xóa; không còn tiến trình của tôi. Không dùng HST4 (cần di chuyển con trỏ để hover).
- Gói ghim: Linux q261121-032901-00ad (mã cuối), MSI q261121-004013-efb2 (f6603aa4, trước sửa phông: trên Windows phông công cụ và phông ứng dụng như nhau, ảnh trước/sau cùng cỡ chữ và cùng 32 px nên không build lại MSI).

## Lưu ý
1. Tab đang hover khi dải bị co hiện nút đóng nên tên ngắn lại trong lúc hover (tooltip vẫn có tên đầy đủ).
2. High Contrast: không kiểm được bằng ảnh trên Linux (theme GTK HighContrast không áp trong Xvfb của máy này); đường mã đi qua `FrameCoatActive` (phase 01 đã có test High Contrast).
3. Glyph `tabclose/tabnew` lấy từ nhánh phase 08; phase 15 cần thêm `hst-ui-coat-icons.patch` vào series, nếu thiếu thì dải vẽ dấu vector.

## Câu hỏi còn mở
1. Phase 15: giữ `AppMark` trong khối token này hay dời về patch token chung?

Status: DONE_WITH_CONCERNS
Summary: Dải tab tài liệu theo lớp áo HST (D8: vạch 3 px + chấm màu ứng dụng, giữ 32 px), token AppMark, cây trợ năng; đỏ 9/11 → xanh 11/11; ảnh Windows HST1 + Linux sáng/tối 100/125 % đủ 1/3/8/14 tab.
Concerns/Blockers: phase 15 thêm dòng series cho doctabs và icons; HC chưa kiểm bằng ảnh; phông giữ cỡ của dải (lệch "type::Body"); check-document-tabs còn lỗi heuristic menubar có sẵn.
