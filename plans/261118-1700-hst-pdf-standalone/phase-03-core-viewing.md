# Pha 03 — Lõi xem: mô hình PDF, render, chữ, khung ứng dụng, ribbon (tháng 3–4)

## Bối cảnh
- Pha này làm sau khi pha 02 đạt và đã chọn render và toolkit.
- Đặc tả hành vi nằm ở `specs/viewer-ux.md`. Nguồn của đặc tả: trợ giúp `lam-viec-voi-pdf.html` mục 2, bố cục `hstpdfviewer.ui`, `check-pdf-viewer.py` và các báo cáo lỗi. Người viết đặc tả rút các bài học này vào đó; người cài đặt không đọc báo cáo gốc.

## Yêu cầu (ngang bản hiện tại)
- **Mở tệp:**
  - nhấp đúp, dòng lệnh `hst-pdf <tệp>`, Mở…, danh sách gần đây;
  - mở tệp mã hóa: nếu cần mật khẩu người dùng thì hỏi;
  - tiêu đề cửa sổ là "<tên tệp> — HST PDF".
- **Trang:**
  - chỉ render trang đang thấy, có bộ đệm;
  - ảnh thu nhỏ vẽ dần lúc rảnh;
  - thời gian tới trang đầu không phụ thuộc số trang.
- **Điều hướng:**
  - cuộn chuột, Page Up/Page Down, Home/End;
  - bấm ảnh thu nhỏ;
  - ô Trang + Enter.
- **Thu phóng:**
  - nút −/+;
  - ô tỉ lệ có Vừa chiều rộng, 50–300 % và ô gõ tay;
  - Vừa trang;
  - Ctrl + cuộn chuột.
- **Tìm:**
  - Ctrl+F, có dấu, không phân biệt hoa thường; Enter tới kết quả sau, Shift+Enter về kết quả trước;
  - tô vàng, thanh trạng thái ghi "Kết quả i/n";
  - so khớp sau khi chuẩn hóa NFC, kể cả với phông có dấu dựng sẵn hoặc dấu tổ hợp.
- **Chọn và chép chữ:**
  - kéo chuột, vùng chọn tô xanh **trong suốt và hòa màu**, không phủ đặc (bài học thanh màu xanh đậm trên Windows);
  - Ctrl+C;
  - trang quét không có chữ thì báo rõ.
- **Thanh trạng thái:** trang đang xem, trạng thái chữ ký (pha 04 điền), kết quả tìm, thời gian mở tệp.
- **Bố cục:**
  - ribbon v3 (crate `hst-ui-kit`) với Bảng tin HST;
  - dải ảnh thu nhỏ bên trái, trang ở giữa, bảng Ký số bên phải (pha 05).
- **Màu:** màu đúng trên màn hình, ảnh thu nhỏ và bản in. Có bài test màu đỏ thuần, đo giá trị điểm ảnh.
- **Hỗ trợ tiếp cận:**
  - AccessKit: mỗi trang là một nút có tên "Trang N" và nội dung chữ của trang;
  - ribbon, ô nhập và thanh trạng thái có tên tiếng Việt;
  - thông báo kết quả tìm qua live region.
- **Tiếng Việt toàn bộ giao diện**, theo chính sách hiện tại "nội dung hệ thống tiếng Việt ở mọi ngôn ngữ giao diện". Chuỗi nằm ở `hst-i18n`.

## Crate và quyền sở hữu
| Crate | Chủ | Ghi chú |
|---|---|---|
| `hst-pdf-model` | Pha 03 | Đọc xref, luồng đối tượng, bản sửa (mỗi `%%EOF`), Standard Security Handler R2–R6 (RC4/AES), ghi gia tăng. Đề xuất dựa trên `lopdf` 0.47 (MIT) và tự viết phần ghi gia tăng nếu `lopdf` không giữ nguyên byte. Pha 04/05 chỉ dùng qua API công khai; muốn sửa thì gửi yêu cầu cho chủ crate |
| `hst-pdf-render` | Pha 03 | Trait `PageRenderer`, `ThumbnailCache`. Backend đã chọn ở S2 |
| `hst-pdf-text` | Pha 03 | Trích ký tự kèm hộp bao, tìm, vùng chọn |
| `hst-ui-ribbon`, `hst-ui-kit`, `hst-i18n` | Pha 03 | Bộ dàn ribbon dùng lại cho Sheets |
| `apps/hst-pdf/src/{window,view,thumbs,search,statusbar}` | Pha 03 | |

## Luồng dữ liệu
1. Tệp đi vào `hst-pdf-model`, cho ra `Document` gồm danh sách trang, các bản sửa, thông tin mã hóa và trường chữ ký.
2. `PageRenderer::render(page, scale, clip)` trả về ảnh RGBA8 premultiplied. Thứ tự kênh được ghi tường minh trong kiểu dữ liệu, để không nhầm BGRx/RGBx.
3. Ảnh qua bộ đệm LRU rồi tới toolkit vẽ ra.
4. `hst-pdf-text` cho ra `TextPage` (ký tự, hộp bao, NFC). Từ đó có kết quả tìm và vùng chọn, rồi tới clipboard và AccessKit.

## Các bước
1. `hst-pdf-model`: đọc, mã hóa, liệt kê bản sửa. Fuzz bằng cargo-fuzz trên CI hằng đêm.
2. Lắp backend render, bộ đệm, ảnh thu nhỏ vẽ dần, thu phóng.
3. Trích chữ, tìm, vùng chọn, clipboard.
4. Khung ứng dụng:
   - ribbon v3 gồm các thẻ đã được chủ sở hữu duyệt ở S4, banner (đọc `banners-online.json` schema 2 qua `hst-update`), KeyTips;
   - phím tắt theo `docs/SHORTCUTS-MSOFFICE.md` nếu áp dụng được: Ctrl+O, Ctrl+P, Ctrl+F, Ctrl+C, Ctrl+±;
   - Backstage (thẻ Tập tin) chỉ gồm Mở, Gần đây, In, Thông tin, Thoát.
5. AccessKit và kiểm bằng NVDA, VoiceOver, Orca.
6. Test giao diện tự động, chuyển các khẳng định của `check-pdf-viewer.py` (phần xem) thành test Rust trên bộ tổng hợp:
   - số trang khớp;
   - có mực trên trang;
   - tiêu đề cửa sổ;
   - tìm "hợp đồng dịch vụ" ra đúng số kết quả;
   - chép được chữ có dấu.

## Kiểm tra
- **Visual diff** trên bộ mẫu vàng, so với ảnh Adobe:
  - ≥ 98 % số trang đạt ngưỡng S2;
  - không trang nào sập.
- **Thời gian tới trang đầu:**
  - tệp 50 trang dưới 0,3 s, tệp 300 trang dưới 0,5 s (bản cũ là 1,0 s và 1,5 s);
  - tệp 1.000 trang dưới 0,8 s.
- **RAM:** đạt ngưỡng S6.
- **Ribbon:** `ribbon_v3_rules` cho 0 lỗi ở 9 bề rộng.
- **Ma trận bộ gõ** của S1 chạy lại trên ô Tìm và ô Trang: 0 lỗi.

## Rủi ro
| Rủi ro | Khả năng × tác động | Giảm thiểu |
|---|---|---|
| `lopdf` không đọc được tệp hỏng hoặc tệp lạ | Trung bình × Trung bình | Có chế độ sửa xref như các trình đọc khác (quét lại `obj`); fuzz; mẫu tệp hỏng nằm trong bộ vàng |
| Trích chữ sai với phông TCVN3 hoặc thiếu ToUnicode | Cao × Trung bình | Báo "không chép được chữ" thay vì chép ra rác; tùy chọn chuyển mã TCVN3 để sau v1 |
| Ảnh thu nhỏ làm chậm cuộn | Trung bình × Trung bình | Một luồng nền có độ ưu tiên thấp, hủy được |

## Quay lui
Các crate được đánh phiên bản trong workspace. Nếu backend render lỗi nặng thì đổi sang backend còn lại qua trait (cờ biên dịch `render-pdfium` / `render-hayro`). Chưa phát hành ra ngoài, nên không có dữ liệu người dùng cần chuyển đổi.
