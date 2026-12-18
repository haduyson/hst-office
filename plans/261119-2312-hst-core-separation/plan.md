# Tách mã HST khỏi lõi LibreOffice (sau 1.0.3)

Trạng thái: **chờ** — bắt đầu sau khi phát hành 1.0.3. Chủ dự án duyệt 19/11/2026 23:12.

## Kết quả mong muốn
- Mọi nâng cấp, sửa lỗi, tối ưu của HST (từ beta1 đến nay) nằm trong tệp riêng của HST; tệp gốc LibreOffice trở về nguyên bản, chỉ còn các móc mỏng không tránh được.
- Bản dịch tiếng Việt của HST nằm trong tệp bản dịch riêng của HST, không nằm trong .po của LibreOffice.

## Hiện trạng (đo trên rc/1.0.3 582a7e91)
- 531 bản vá; 464 tệp mới của HST (~95,9 nghìn dòng); 1.352 tệp LibreOffice bị sửa (~183,5 nghìn dòng thêm vào tệp gốc).
- Phần lớn nằm ở giao diện ribbon (.ui notebookbar): hst-ribbon-v3-ui 48 nghìn dòng, hst-ribbon-draw 12 nghìn, hst-ribbon-tabs 7 nghìn, các patch ribbon-ux/parity/contextual/tooltip.
- Logic lớn khác: hst-sheets-lambda-functions (4,9 nghìn), hst-calc-conditional-format-menu (2,2 nghìn).

## Hướng làm (đề xuất, cần plan chi tiết)
1. Ribbon: chuyển các tệp .ui notebookbar thành tệp HST mới (nạp qua cấu hình), để tệp .ui gốc của LibreOffice nguyên vẹn.
2. Logic C++: dời phần thân vào tệp HST, giữ móc 1–10 dòng trong tệp gốc; mỗi móc có chú thích HST.
3. Bản dịch: tạo catalog HST riêng (vi, en) và nạp song song; bỏ các mục HST khỏi .po của LibreOffice.
4. Sửa lỗi lõi thuần (race, deadlock, crash): ưu tiên gửi upstream; trong lúc chờ giữ bản vá nhỏ, ghi rõ mã TDF.
5. Công cụ đo: thống kê dòng HST trong tệp gốc theo từng bản vá, chạy trong CI để không tăng trở lại.

## Tiêu chí nghiệm thu
- Số dòng HST thêm vào tệp gốc LibreOffice giảm mạnh (mục tiêu đặt trong plan chi tiết), có số đo trước/sau.
- Hành vi không đổi: toàn bộ bài kiểm hiện có và ảnh giao diện ribbon đạt như trước.
- Thử nâng lõi (ví dụ 26.8.3 → bản kế) nhanh hơn rõ rệt so với lần 26.8.1 → 26.8.3.

## Ràng buộc của chủ dự án (19/11 23:20)
- Tách cẩn trọng; người dùng phải thấy nhanh, mượt, chuẩn, đều, đẹp và ổn định như trước hoặc hơn.

## Cổng an toàn cho mỗi đợt tách
1. Tương đương giao diện: dump cây widget ribbon/Trang chủ trước và sau giống hệt; ảnh 100/125 %, sáng/tối, so pixel trên Windows, Linux, macOS.
2. Toàn bộ CppUnit, UITest, gla11y đạt; không sửa bài kiểm để cho qua.
3. Hiệu năng trên HST1: khởi động, mở docx 1000 trang và xlsx ketoan-50, chuyển thẻ ribbon, RAM; chậm hơn 2 % là chặn.
4. Ổn định: chạy lặp kịch bản Draw/Slides/Sheets đa luồng như 1.0.3.
5. Soát chéo khác họ mô hình trên từng diff.

## Chọn mô hình
- Đề xuất: Opus 5.5 làm chính, Codex GPT 6.2 Astra soát độc lập, Fable (kongming) cố vấn điểm khó.
- GPT 6.2 Sol chưa có bằng chứng trong dự án.
- Đợt đầu: so hai mô hình trên cùng một phần nhỏ (bản dịch Trang chủ hoặc ribbon Draw), quyết định theo số liệu.

## Định hướng giao diện (chủ dự án, 19/11 23:35)
- Giao diện HST (ribbon, tab Tệp, hộp thoại, thanh bên…) sau này cũng tách riêng khỏi LibreOffice và làm lại theo hướng hiện đại, đẹp hơn, đồng bộ với style của Trang chủ mới (v2).
- Hệ quả cho Trang chủ v2: màu, cỡ chữ, bo góc, khoảng cách, bóng, trạng thái hover/focus phải nằm trong một bộ "design token" HST dùng chung, không viết cứng trong mã Trang chủ, để các phần giao diện sau dùng lại.

## Lớp áo giao diện 3 tầng (chủ dự án duyệt 19/11 23:51)
- Tầng 1: vẽ lại điều khiển theo token HST cho cả 1.255 hộp thoại, không sửa .ui — bắt đầu ngay (plans/261119-2351-hst-ui-skin-tier1/plan.md).
- Tầng 2: phần khung HST (ribbon, Trang chủ, tab Tệp, thanh bên, thanh trạng thái, menu chuột phải, biểu tượng).
- Tầng 3: làm lại 60–100 hộp thoại dùng nhiều nhất theo mức sử dụng.
  - Việc bố cục (ghi 20/11 08:40, skin-104): các ô số (spin) xếp chồng trong hộp thoại Trang (lề trang) và Đoạn văn (thụt lề, khoảng cách) chỉ cách nhau 3 px. Tầng 1 không nới được vì ô nhập trên Windows có cửa sổ bên trong đục, che mất viền nếu vẽ lùi vào. Cần nới khoảng cách trong bố cục (tầng 3).

## Việc sau 1.0.3 (ghi 20/11 07:21)
- A11y gtk3: vị trí màn hình của mọi đối tượng hỗ trợ tiếp cận lệch lên đúng chiều cao thanh menu GTK (27 px) ở cửa sổ có thanh menu (trong HST 1.0.x: Trang chủ). Có sẵn từ LibreOffice 26.8.3.1 gốc. Bằng chứng: /data/hst-agents/start-center-103/a11y-offset/offsets.jsonl. Hướng sửa: cộng chiều cao thanh menu vào toạ độ y của khung (gtkframe.cxx / gtksalmenu.cxx), kiểu bản vá gửi upstream.
- Hạ tầng build: chỗ build hst5:D:\hst-build-s2 hỏng (filtdlg.o lỗi LNK1136, ổ HST5 còn ~13 GB); build-queue cần lệnh dọn/khoá một slot và lệnh cancel giết cả cây tiến trình; /data máy chủ 93 %.

- Việc sau 1.0.3 (chủ dự án 20/11 19:18): sửa in chậm trên Windows — đào ETW soffice.bin/spooler, đo bằng harness /data/hst-agents/print-speed-103/tools/; xem reports của 261117-2258-hst-office-1-0-3/print-speed.md. Cần hỏi máy in/driver/bản/số trang của chủ dự án.
