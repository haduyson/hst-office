---
title: "Lớp áo giao diện HST — Tầng 2 (khung) và Tầng 3 (hộp thoại)"
description: "Vẽ lại khung HST (ribbon, tab Tệp, thanh bên, thanh trạng thái, menu chuột phải, thanh tab tài liệu, biểu tượng) và làm lại bố cục 60–100 hộp thoại dùng nhiều nhất theo token HST."
status: in-progress
priority: P2
effort: 15 phase, ~4 tuần lịch với 4 worker
branch: feat/hst-ui-coat-tier2-3 (dựa trên feat/hst-ui-skin-tier1 @2f06f1fd)
tags: [ui, coat, design-tokens, ribbon, dialogs, layout, icons]
created: 2026-11-20
---

# Lớp áo giao diện HST — Tầng 2 và Tầng 3

Trạng thái: **đã duyệt 20/11/2026 ~09:15 (mọi quyết định theo mặc định; biểu tượng menu tái sử dụng của LO)**, đang triển khai đợt W1 (01, 09, phác thảo 08). Chủ dự án yêu cầu "tiếp tục triển khai tầng 2 và tầng 3" (20/11 ~08:50). **ĐỔI 20/11 16:20 theo chủ dự án: VÀO 1.0.3** — 1.0.3 chờ đủ 3 tầng lớp áo rồi phát hành chung; phase 15 rebase lên rc/1.0.3 và chủ dự án duyệt ảnh từng phần. Không gộp vào main khi chưa có chủ dự án duyệt.

## Kết quả mong muốn
- **Tầng 2 — khung HST:** ribbon, tab Tệp (backstage), thanh bên (sidebar), thanh trạng thái, menu chuột phải, thanh tab tài liệu, bộ biểu tượng HST — cùng ngôn ngữ thiết kế với Trang chủ v2 và lớp áo tầng 1 (token `include/vcl/hst/designtokens.hxx`, `drawhelpers.hxx`), giống nhau Windows/Linux/macOS, sáng/tối, 100/125 %.
- **Tầng 3 — hộp thoại:** làm lại bố cục 60–100 hộp thoại dùng nhiều nhất (danh sách do kế hoạch đề xuất, chủ dự án duyệt), thoáng, cân đối, khoảng cách tối thiểu đều nhau (ví dụ ô số xếp chồng trong Trang/Đoạn văn hiện chỉ cách 3 px).

## Ràng buộc
- Giữ nguyên hành vi, lệnh `.uno:`, phím tắt, khả năng tiếp cận (gla11y sạch, tên/mô tả accessible, đi bằng bàn phím), High Contrast; tiếng Việt mặc định + tiếng Anh.
- Móc mỏng vào LibreOffice; logic trong tệp HST; không nhân bản token/công cụ vẽ.
- Hiệu năng: không chậm hơn 2 % (khởi động, mở hộp thoại, vẽ lại); đo trên HST1.
- Clean-room: không lấy tài sản, biểu tượng, logo Microsoft hay sản phẩm khác.
- Build chỉ qua build-queue, ưu tiên thấp (prio 0) để không chặn vòng rc/1.0.3 (prio 35/45). HST5 đang drain; Windows build dùng hst4.
- Mỗi phần: kiểm đỏ/xanh, ảnh trước/sau, chủ dự án duyệt ảnh trước khi gộp.

## Ngoài phạm vi
Đổi chức năng hộp thoại; tài khoản/đám mây; viết lại sang Rust (kế hoạch riêng); bố cục nội dung từng panel thanh bên (chỉ làm khung thanh bên); menu gốc macOS (NSMenu, không vẽ lại được).

## Nghiệm thu
- Ảnh trước/sau mỗi thành phần tầng 2 và mỗi hộp thoại tầng 3: Windows (HST5/HST4/HST1 theo khoá console), Linux, macOS (GitHub), sáng/tối, 100/125 %.
- Bài kiểm hiện có đạt; bài kiểm mới cho bố cục (khoảng cách tối thiểu, không cắt chữ tiếng Việt, vừa 1366×768).
- Đo hiệu năng ≤ 2 %.

## Phase

| # | Phase | Tầng | Phụ thuộc | Executor | Trạng thái |
|---|---|---|---|---|---|
| 01 | [Token khung, khung CSS, công cụ chụp](phase-01-token-khung-dung-chung.md) | 2+3 | — | Claude | xong — chờ chủ dự án duyệt ảnh Trang chủ (nhánh feat/hst-ui-coat-tokens) |
| 02 | [Ribbon](phase-02-ribbon.md) | 2 | 01 | Claude | xong kèm lưu ý — chờ chủ dự án duyệt [ảnh](reports/phase-02-ribbon-before-after.png) (nhánh feat/hst-ui-coat-ribbon, trên fix ribbon 4dce1afb): đỏ 6/8 → xanh 8/8, so sánh chạy thật Windows/Linux 100/125 % đạt (không đổi kích thước/tên); móc `SetButtonLook` cho thẻ thanh bên chờ phase 04 gọi; 9 vi phạm luật v3 có sẵn ở gốc (trùng khi tắt lớp áo); [báo cáo](reports/phase-02.md) |
| 03 | [Tab Tệp (backstage)](phase-03-backstage.md) | 2 | 01 | Claude | xong kèm lưu ý (nhánh feat/hst-ui-coat-backstage): đỏ 7/7 → xanh 8/8, gla11y sạch, lint khoảng cách 9→0, fuzz 0; cột trái pill/vòng focus/mục 40 px, thẻ, Home + 4 biểu tượng lệnh từ phase 08; panel In vừa 1042 px @125 % nhờ patch rc/1.0.3 (fits 36/36); nút trang Thông tin xuống 2 hàng (không nhãn nào bị cắt ở 1040 px, 100/125 %); check-backstage của rc sửa cho panel rộng hết cửa sổ (nhánh test/backstage-full-width-panel, 123/123); hover hàng và chữ nút "In" trên GTK chuyển cho agent controls tầng 1; chờ chủ dự án duyệt [ảnh](reports/phase-03-backstage-before-after.png), [báo cáo](reports/phase-03.md) |
| 04 | [Thanh bên](phase-04-thanh-ben.md) | 2 | 01 | Claude | xong kèm lưu ý — chờ chủ dự án duyệt [ảnh](reports/phase-04-sidebar-before-after.png) (nhánh feat/hst-ui-coat-sidebar); thẻ đang mở trên Windows/macOS còn ô native + vạch nhấn, viên chọn cần móc vẽ của phase 02; [báo cáo](reports/phase-04.md) |
| 05 | [Thanh trạng thái](phase-05-thanh-trang-thai.md) | 2 | 01 | Claude | xong (nhánh feat/hst-ui-coat-statusbar, patch @1cffe374): S0 duyệt lưu ý 1–3; hover cho mọi mục bấm một lần có tác dụng ở Writer/Sheets/Slides (16 lệnh), không hover mục bấm không làm gì; đỏ 7/8 → xanh 8/8, chạy thật Linux đạt 43 kiểm tra (quét hover khớp từng mục), gõ phím ghép cặp 0,72–0,99× CPU; ảnh Windows/Linux chụp lại; chờ chủ dự án duyệt [ảnh](reports/phase-05-statusbar-before-after.png), [báo cáo](reports/phase-05.md) |
| 06 | [Menu chuột phải / menu bật lên](phase-06-menu-chuot-phai.md) | 2 | 01, đợt menu của tầng 1 | Claude | xong kèm lưu ý (nhánh feat/hst-ui-coat-menus, gói ghim Linux q261121-061608-383b / MSI q261121-051924-f67a): Windows 11 bo góc + viền DWM `aMenuBorder` (chủ dự án yêu cầu 05:16), Windows 10 viền bo trong nội dung; vòng viền cửa sổ lấy màu bề mặt; phím tắt `aMenuShortcut`; CSS menu GTK; chiều cao mục/lệnh không đổi (D4/D5); đỏ 5/6 → xanh 6/6; chạy thật 48/48 Windows (HST5 100/125 %) + 48/48 Linux; độ trễ mở menu 0,97× Windows, 0,85× Linux; chủ dự án duyệt diện mạo 06:32; móc thêm `menu.cxx` (S0 duyệt) và `vcl/win/hst/coat-menu-corners.cxx`; [ảnh](reports/phase-06-menus-before-after.png), [báo cáo](reports/phase-06.md) |
| 07 | [Thanh tab tài liệu](phase-07-thanh-tab-tai-lieu.md) | 2 | 01 | Codex Sol | xong kèm lưu ý (nhánh feat/hst-ui-coat-doctabs): D8 vạch 3 px + chấm màu ứng dụng (token mới `AppMark`), dải giữ 32 px, tab co nhường chỗ cho tên (8 tab @125 % không mất ký tự), cây trợ năng cho tab/nút đóng/"+"; đỏ 9/11 → xanh 11/11; chờ chủ dự án duyệt [ảnh](reports/phase-07-doctabs-before-after.png), [báo cáo](reports/phase-07.md) |
| 08 | [Bộ biểu tượng HST](phase-08-bieu-tuong-hst.md) | 2 | — (tích hợp sau 02–06) | Codex Astra + Claude | đang làm: W3 tích hợp xong — 50 glyph khung vào gói theme (7204dc0f; Hiện đại +162 KB, Cổ điển +52 KB chỉ nơi Colibre thiếu), Elements giữ Σ (1c805fd6); F1–F3 xanh; build q261120-185417-8cb8 xanh (2/2 test); cần phase 15 thêm dòng series, phase 03/06 nạp hst-frame/ ([báo cáo](reports/phase-08-w1.md)) |
| 09 | [Kiểm kê hộp thoại, sổ quy tắc bố cục, công cụ kiểm](phase-09-kiem-ke-hop-thoai-va-quy-tac.md) | 3 | 01 (chỉ token khoảng cách) | Claude; Codex Sol rà chéo | xong, chờ chủ dự án duyệt [danh sách 80](dialog-list.md) (A 16, B 34, C 13, D 17); [sổ quy tắc](reports/layout-rulebook.md), công cụ kiểm đỏ đúng chủ đích, [báo cáo](reports/phase-09.md) |
| 10 | [Nới khoảng cách toàn cục (.ui hàng < 4 px)](phase-10-noi-khoang-cach-toan-cuc.md) | 3 | 09 | Codex Astra | xong kèm lưu ý: 88 .ui, lint 397→9 (9 còn lại ở hstbackstage.ui của phase 03), chạy thật đỏ→xanh gen/gtk3/Windows 100/125 %; gtk3 @100 % Đoạn văn (2) và Thiết lập trình chiếu vượt 1366×768 → đợt A/C; [báo cáo](reports/phase-10.md) |
| 11 | [Đợt A — Writer và trang chữ/đoạn/trang dùng chung](phase-11-dot-a-writer.md) | 3 | 10, duyệt danh sách | Claude | xong kèm lưu ý (nhánh feat/hst-ui-coat-dialogs-a @dd7d8e1d, gói ghim q261120-212847-acaf): 60 .ui + flddok.cxx; Đoạn văn vừa 1366×768 gtk3 (700→671 px); đỏ→xanh Mục lục/Đếm từ/Đoạn văn trên Linux và Windows HST1; lint, gla11y, 4 CppunitTest đạt; chờ chủ dự án duyệt [ảnh](reports/phase-11-dialogs-a-before-after.png), [báo cáo](reports/phase-11.md) |
| 12 | [Đợt B — Sheets và biểu đồ](phase-12-dot-b-sheets.md) | 3 | 10, duyệt danh sách | Codex Astra | xong kèm lưu ý (nhánh feat/hst-ui-coat-dialogs-b @8639b964): 60 .ui + 2 hook .cxx (Hàm 13 hàng; Quay lại/Tiếp theo 6 px), lint 6→0, gla11y sạch, 5/5 CppunitTest, chạy thật đỏ→xanh gen/gtk3/Windows 100/125 %; Windows đo bằng MSI phase 10 + .ui của đợt (slot hst5 bị nhiễm domain hst-*); chờ chủ dự án duyệt [ảnh](reports/phase-12-dialogs-b-before-after.png), [báo cáo](reports/phase-12.md) |
| 13 | [Đợt C — Slides/Draw và hình vẽ](phase-13-dot-c-slides-draw.md) | 3 | 10, duyệt danh sách | Codex Sol | xong kèm lưu ý (nhánh feat/hst-ui-coat-dialogs-c): 16 .ui, Thiết lập trình chiếu vừa 1366×768 (gtk3 691 → 656 px, thứ tự Tab giữ nguyên), Đoạn văn Slides vừa khi gộp với A (700 → 631); lint/gla11y/build q261120-204616-42a2 đạt; chờ chủ dự án duyệt [ảnh](reports/phase-13-dialogs-c-before-after.png), [báo cáo](reports/phase-13.md) |
| 14 | [Đợt D — hộp thoại chung toàn ứng dụng](phase-14-dot-d-chung.md) | 3 | 10, duyệt danh sách | Claude | xong kèm lưu ý (nhánh feat/hst-ui-coat-dialogs-d): 17 hộp thoại theo sổ quy tắc + lề 6/12; gap đỏ → xanh (Tùy biến, Mẫu); Tùy chọn, Tùy biến vừa 1366×768 trên gtk3 (đỏ → xanh); Windows 100/125 % sạch; gla11y sạch; 6/6 test hộp thoại; kẹp Tùy chọn trên Windows chờ build sạch của phase 15; chờ chủ dự án duyệt [ảnh](reports/phase-14-dialogs-d-before-after.png), [báo cáo](reports/phase-14.md) |
| 15 | [Tích hợp, hiệu năng, duyệt ảnh](phase-15-tich-hop-hieu-nang-duyet.md) | 2+3 | tất cả | Claude (S0) | xong: gộp rc/1.0.3 @4efb9498 (nhánh 27493a29; xanh 24/24, fuzz 0 568 patch, gla11y 0 fatal; ảnh Linux/Windows/macOS) — [báo cáo](reports/phase-15.md) |

**Song song** (tối đa 4 worker có build; Codex không chiếm slot khi chưa build): xem [parallelization.md](parallelization.md).
**Quyết định của chủ dự án** (mỗi mục có mặc định đề xuất): xem [owner-decisions.md](owner-decisions.md).

**Quy ước chung cho mọi phase**
- Nhánh: mỗi phase một nhánh `feat/hst-ui-coat-<tên>` từ `feat/hst-ui-coat-tier2-3`; sau khi 1.0.3 phát hành, nhánh gốc rebase lên rc/1.0.3 (phase 15).
- Mỗi phase tạo **đúng một patch mới** `patches/libreoffice/hst-ui-coat-<tên>.patch`. Dòng `series` do phase 15 thêm theo thứ tự cố định (01 → 02…07 → 10 → 11…14), không phase nào sửa `series`.
- Không phase nào sửa `translations/**/*.po`, `l10n/vi-overrides.jsonl`, `solenv/sanitizers/ui/*.suppr`: đề xuất đổi chuỗi ghi vào báo cáo phase, phase 15 áp. Không thêm suppression gla11y.
- Mọi kết quả của Codex đi qua cùng bài kiểm đỏ/xanh, gla11y, bộ ảnh và rà chéo như của Claude. Diff của mỗi phase do Claude làm được Codex Sol rà chéo độc lập; diff của Codex được Claude rà. Codex và Claude không bao giờ cùng sở hữu một tệp.
- Nền: `feat/hst-ui-skin-tier1` @2f06f1fd (chứa 4ba3e431) gộp thêm `feat/hst-design-tokens-skin` mới nhất (faf78135; tier1 hiện dựa trên token c3e7fc3c, chưa có 038783c1) — phase 01 làm việc gộp này.
- Công tắc: mỗi thành phần có khoá riêng dưới `org.openoffice.Office.HSTAppearance/FrameCoat/<Thành phần>` (phase 01 tạo schema); High Contrast luôn tắt lớp áo.
- 21/11 07:52 chủ dự án: ĐỒNG Ý gộp pha 15 (lớp áo tầng 2+3) vào rc/1.0.3. Điều kiện gộp: test xanh (lỗi còn lại phải chứng minh có sẵn trên rc), fuzz 0, gla11y 0 fatal, đã chụp ảnh Windows+Linux. Không đụng main.
- 21/11 07:59 chủ dự án: tối ưu hover dòng danh sách lớp áo tầng 1 (+9 %) về ≤2 % TRƯỚC khi gộp vào rc/1.0.3 (nhánh fix/coat-list-hover-cost-1.0.3). HST1 sắp có người dùng: KHÔNG dùng HST1; đo hiệu năng và kiểm Windows trên HST4/HST5.
- 21/11 08:06 chủ dự án: HST3 cũng sắp có người dùng → không dùng HST3 (drain --hold hst3 trong hàng đợi build). Chỉ dùng HST4/HST5.
- 21/11 10:23 CHỦ DỰ ÁN: ngân sách hover 2 % = RIÊNG tô sáng hover (Linux bench µs / nền tắt lớp áo); Windows đo tuyệt đối <1 ms mỗi lần đổi dòng. Ứng viên caps 5b5fac74 đang kiểm.
- 21/11 11:45 CHỦ DỰ ÁN: CHẤP NHẬN chi phí hover hiện tại 557f4415 (~3 % riêng tô sáng Linux, <1 ms Windows); bỏ điều kiện chặn gộp. Pha 15 gộp vào rc khi các điều kiện khác đạt.
