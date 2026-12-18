# Ghi chú cho HST Office 1.1.x: lỗi so khổ giấy lệch làm tròn (in chậm trên Windows) và khả năng liên quan tới dàn trang

Ngày 05/12/2026. Nguồn: `plans/reports/fable-261205-1800-print-slow-core.md` (điều tra bằng đo, 1.0.5-beta.1 trên HST3), nhánh sửa `perf/print-speed-investigation` (đang làm cho 1.0.x). Chủ dự án muốn 1.1.x tránh lỗi tương tự và xem lõi dàn trang có bị lệch vì cùng nguyên nhân hay không.

## Lỗi
- `Printer::SetPaperSizeUser` (`vcl/source/gdi/print.cxx`, 26.8.3.1 dòng ~1305–1314) so khổ giấy đang đặt (1/100 mm do driver báo, A4 = 21000 × 29700) với khổ yêu cầu SAU khi đổi qua điểm ảnh máy in rồi đổi ngược. A4 ở 600 dpi là 4961 điểm ảnh, đổi ngược ra 21002 × 29701. Hai số không bao giờ bằng nhau, nên hàm luôn kết luận "giấy đã đổi".
- Hệ quả mỗi trang in (A4/A3/A5, mọi trang ngang; Letter/Legal không dính): `PrinterController` gọi hàm này 3 lần (`modifyJobSetup`, `getFilteredPageFile`, `printFilteredPage`, `vcl/source/gdi/print3.cxx`); mỗi lần trên Windows: `OpenPrinter`, 4 `DocumentProperties`, 5 `DeviceCapabilities`, `CreateIC`, dựng lại danh sách phông máy in (~360 ms); thêm `ResetDCW` ở `WinSalPrinter::StartPage` (~282 ms). Khoảng 1,9 giây mỗi trang, chỉ ~0,3 giây là vẽ. 30 trang A4: 64 giây; cùng nội dung Letter: 12,5 giây; Word: 4 giây.
- Là lỗi LibreOffice gốc (26.2.6.3 cũng thế; bug 133685), không do Skia/bitmap/DPI.

## Điều 1.1.x nên kiểm (để không mắc tương tự)
1. Mọi chỗ so khổ giấy/kích thước qua vòng đổi đơn vị (1/100 mm ⇄ điểm ảnh máy in ⇄ twip ⇄ EMU): so bằng cùng một đơn vị gốc của tài liệu/driver, có dung sai làm tròn rõ ràng (± 1 đơn vị) hoặc so khóa khổ giấy (DMPAPER_*), không so số thực sau khi đổi qua lại.
2. Bảng khổ giấy dùng đúng bảng chuẩn như Microsoft Word / DMPAPER_* (A4 210×297, Letter 215,9×279,4, Legal 215,9×355,6, …) thay vì suy từ điểm ảnh máy in. Nhánh sửa 1.0.x đang chuẩn hóa theo hướng này.
3. Đường in không được gọi lại thương lượng cấu hình máy in (`DocumentProperties`/`CreateIC`/`ResetDC`) cho từng trang nếu cấu hình không đổi; đo bằng số lời gọi trên mỗi trang (script đo: `scripts/perf/print-speed/` trên nhánh, dữ liệu `/data/hst-agents/print-slow-core/`).

## Khả năng liên quan tới dàn trang bị lệch (GIẢ THUYẾT, CHƯA KIỂM)
Writer dàn trang tham chiếu "thiết bị in" (máy in làm thiết bị đo, kích thước trang, lề, vùng in). Nếu khổ trang của tài liệu bị đổi qua điểm ảnh máy in rồi đổi ngược (21000 → 4961 điểm → 21002 hoặc 21001/21003 ở các độ phân giải khác), thì khổ/vùng nội dung của trang có thể lệch 1–3 đơn vị 1/100 mm so với giá trị gốc của tài liệu; lệch nhỏ như vậy có thể: (a) làm dòng cuối trang/ngắt dòng khác Word ở mép; (b) đổi số trang của tài liệu dài (lệch tích lũy theo đoạn); (c) làm tệp .docx lưu lại có khổ giấy 11906×16838 twip thành giá trị lạ. Cách kiểm đề xuất cho 1.1.x:
- Mở tài liệu A4 chuẩn, đọc `PageStyle.Width/Height` (UNO) trước và sau khi gán máy in (đổi máy in, mở hộp in, `.uno:Print` rồi hủy): có đổi không (21000 × 29700 ↔ 21002 × 29701)?
- Bật/tắt "Dàn trang độc lập với máy in / dùng số đo máy in" và so số trang, ngắt dòng của vài tài liệu .docx dài trên máy có/không có máy in mặc định.
- Nếu có lệch: chặn chuyển đổi khứ hồi, giữ khổ giấy gốc của tài liệu làm nguồn sự thật cho dàn trang.
Đây chỉ là hướng nghi ngờ do chủ dự án nêu; chưa có đo hay bằng chứng trên lõi dàn trang. 1.0.x sẽ đo khi sửa xong và cập nhật vào báo cáo trên.
