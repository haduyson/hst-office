# Pha 02 — G0-B: 6 phép thử và quyết định đi tiếp (tuần 2–8 sau T0)

## Bối cảnh
Hai báo cáo nghiên cứu khác nhau ở hai điểm: giao diện native (egui) hay web (Tauri), và có làm PDF trước hay không. Chủ sở hữu đã chốt làm PDF trước. Các điểm còn lại được quyết định bằng số đo dưới đây. Mã viết trong spike là mã nháp, nằm ở `spikes/`. Mã nháp chỉ được đưa vào `crates/` sau khi đã qua rà clean-room.

## Yêu cầu
- Có 6 phép thử, mỗi phép có ngưỡng đạt/không đạt đo được.
- Kết quả ghi vào `decisions/G0-go-no-go.md` để chủ sở hữu duyệt.

## Các phép thử
**S1. Bộ gõ tiếng Việt** (chặn tiến độ). Thử cho cả hai lựa chọn: egui 0.37 (winit 0.30) và Tauri 2.12 (WebView2, WKWebView, WebKitGTK).
- **Ma trận:**
  - Windows 10/11 với Unikey, EVKey, OpenKey, cùng bộ gõ tiếng Việt của Windows;
  - macOS với OpenKey, EVKey bản Mac nếu có, và bộ gõ hệ thống (Telex, VNI);
  - Ubuntu 24.04 với ibus-bamboo, ibus-unikey, fcitx5-bamboo, trên cả X11 và Wayland.
  
  Mỗi bộ gõ thử cả kiểu Telex và VNI. Mỗi bộ gõ thử cả chế độ gửi phím xóa (backspace) lẫn chế độ preedit, nếu bộ gõ có.
- **Ô nhập cần thử:**
  - ô Tìm;
  - ô Lý do ký;
  - ô mật khẩu (kiểm tra bộ gõ không làm hỏng ký tự ASCII);
  - ô số trang;
  - một hộp chữ nhiều dòng, làm mẫu cho chú thích ở v1.2.
- **Kịch bản:**
  - 60 từ có dấu khó, như "người", "nghiêng", "khuỷu", "ướt", "Đắk Lắk";
  - sửa dấu giữa từ, chọn rồi gõ đè, Backspace, Ctrl+Z, dán;
  - gõ nhanh 15 ký tự/giây.
- **Cách gõ:** máy gõ phím bằng scan code, để bộ gõ chặn được phím: Windows dùng `SendInput`, macOS dùng `CGEvent`, Linux X11 dùng `xdotool`. Wayland gõ tay theo kịch bản và quay màn hình.
- **Đạt:** 0 ký tự mất, lặp hoặc sai trên mọi ô của ma trận, sau 3 lượt mỗi ô. Chuỗi kết quả là NFC. Nếu một toolkit trượt bất kỳ ô nào trên Windows với Unikey hoặc EVKey, toolkit đó bị loại.

**S2. Render: độ trung thực và tốc độ.** So PDFium (`pdfium-render` 0.9.5, nhị phân `bblanchon/pdfium-binaries` chromium/8165) với hayro 0.9.0. Cả hai chạy sau trait `PageRenderer`.
- Mẫu: bộ mẫu vàng và bộ tổng hợp.
- Tiêu chí:
  - SSIM với ảnh Adobe;
  - tỉ lệ trang có lỗi nhìn thấy;
  - mở được tệp AES-128/256 mà không cần mật khẩu người dùng (cả 3 tệp ký thật đều mã hóa AES; hai tệp S001, S002 có `change:no`);
  - JBIG2/JPX;
  - vẽ đúng ExtGState `/ca` (bài học hình mờ ở 10 % độ đậm);
  - màu đỏ không thành xanh, tức thứ tự kênh BGRx/RGBx được kiểm ngay trên ảnh;
  - API trích chữ (hayro chưa có thì phải tự viết; tính thành người-tuần);
  - kích thước nhị phân;
  - fuzz 1 giờ không có panic hay sập (mỗi backend).
- **Quy tắc chọn:**
  - Chọn hayro nếu: hayro không thua PDFium quá 1 điểm phần trăm về số trang đạt; trích chữ tự viết không quá 4 người-tuần; tốc độ không quá 1,5 lần chậm hơn.
  - Ngược lại chọn PDFium.
  - Dù chọn bên nào, vẫn giữ trait để có thể đổi.

**S3. Ký số được công nhận.** Gồm một nguyên mẫu `hst-pdf-sign` dùng `cms` 0.2.3, `x509-cert`, `cryptoki` 0.12.1 và crate `windows`.
- **Hai biến thể:**
  - `ETSI.CAdES.detached` theo PAdES B-B/B-T, không có thuộc tính signing-time, có signing-certificate-v2;
  - `adbe.pkcs7.detached` có signing-time.
- **Khóa:**
  - Trước tiên: SoftHSM2, `.pfx` thử nghiệm và chứng thư thử nghiệm trong kho Windows.
  - Sau đó, **khi chủ sở hữu đồng ý và ngồi tại máy**: token thật VNPT-CA trên HST4. Đó là CSP CryptoAPI không có KSP CNG (`debugger-261112-1808`), nên phải đi đường CryptoAPI cũ: ký bằng hash dựng sẵn rồi đảo thứ tự byte của chữ ký.
  - Tác tử chỉ chuẩn bị tệp và kịch bản. Không tác tử nào đăng nhập token.
- **Đạt:**
  - Adobe Reader trên Windows và macOS báo hợp lệ khi đã tin chứng thư gốc;
  - mọi công cụ kiểm của nhà nước mà chủ sở hữu chỉ định đều báo hợp lệ;
  - ký lần 2 lên tệp đã ký: cả hai chữ ký đều hợp lệ;
  - ký lên tệp AES chỉ có mật khẩu chủ: được từ chối kèm thông báo đúng, hoặc vẫn ký đúng khi có mật khẩu quyền (`researcher-261107-1757`).

**S4. Ribbon v3 trên toolkit mới.**
- Viết `hst-ui-ribbon`, một hàm thuần: đầu vào là dữ liệu thẻ và nhóm theo lược đồ `data/ribbon/ribbon-v3.json` (nhánh `feat/ribbon-1.0.3`, commit 0044bdd1), các hàm đo chữ và bề rộng sẵn có; đầu ra là danh sách hình chữ nhật.
- Đặc tả luật lấy từ `de-xuat-chot-v3.md` và mockup v3.
- Dựng thẻ HST PDF: Trang đầu, Ký số, Xem, Trợ giúp. Bố cục thẻ do UI/UX thiết kế theo khuôn mockup v3 và chủ sở hữu duyệt trước tuần 5.
- Xuất bản dump bố cục cùng định dạng mà `tests/runtime/ribbon_v3_rules.py` (`dump_findings`) đọc.
- **Đạt:**
  - mọi luật trong `RULES` cho 0 lỗi ở 9 bề rộng (1280…2560) × tỉ lệ 100/125/150/200 %;
  - banner nằm trong 360–960 × 96 (±1 px) và không bao giờ ẩn;
  - thang thu nhóm đơn điệu;
  - KeyTips hiện khi bấm Alt, chọn được bằng bàn phím;
  - thời gian dàn lại khi đổi kích thước dưới 2 ms.

**S5. Kích thước bộ cài.** Dựng bản thử "xem + ký" cho mỗi toolkit, xuất 3 gói: MSI (cargo-wix), dmg universal và .deb.
- **Đạt (đề xuất):**
  - Windows MSI ≤ 30 MB;
  - dmg universal ≤ 45 MB;
  - .deb ≤ 30 MB;
  - cài xong ≤ 120 MB.
- Với Tauri, phải cộng WebView2 ngoại tuyến nếu máy đích chưa có. Cần dữ liệu từ khách hàng (câu hỏi mở).

**S6. So hiệu năng với bản cũ** (theo yêu cầu bổ sung của điều phối). Đo trên cùng máy và cùng tệp, bằng `tools/perf-probe` (pha 01).
- **Máy:** HST4, HST5, máy Linux đo, máy macOS.
- **Ứng dụng:** HST PDF trong HST Office 1.0.2 và 1.0.3; Adobe Acrobat Reader trên Windows và macOS (Adobe không có bản Linux); nguyên mẫu mới của mỗi toolkit.
- **Lặp:** 10 lượt mỗi phép. Báo trung vị và p90.

| Chỉ số | Cách đo | Ngưỡng đạt cho nguyên mẫu mới |
|---|---|---|
| Khởi động lạnh tới trang đầu (api-gopy.pdf) | Xóa bộ đệm tệp trước mỗi lượt: Linux `sync; echo 3 > /proc/sys/vm/drop_caches`, macOS `sudo purge`, Windows khởi động lại hoặc RAMMap "Empty Standby List". Tính từ lúc tạo tiến trình tới khung hình đầu có trang 1 khớp ảnh tham chiếu | ≤ 1,0 s trên HST4 và ≤ 50 % thời gian của HST PDF 1.0.3 |
| Khởi động ấm tới trang đầu | Lượt thứ 2 trở đi, không xóa bộ đệm | ≤ 0,4 s; không chậm hơn Adobe |
| RAM đỉnh | Tổng cây tiến trình, từ lúc mở tới khi cuộn hết api-gopy.pdf | ≤ 250 MB và ≤ 40 % của HST 1.0.3 |
| RAM ổn định | Mở trang 1, chờ 30 s, đo; cuộn tới cuối, chờ 30 s, đo lại | ≤ 150 MB |
| Bộ cài / cài xong | Byte của tệp tải về; `du -sb` thư mục cài. Với HST Office ghi cả bộ, vì HST PDF hiện tại cần cả bộ | Theo S5; báo tỉ lệ so với HST Office |
| Mở và cuộn api-gopy.pdf (79 trang) | (a) Nhấn End, đo thời gian tới khi trang 79 hiện đủ. (b) Cuộn bánh xe tự động 2 trang/giây từ đầu tới cuối, đo tỉ lệ khung hình còn trang trắng (chỗ giữ trang). (c) Thời gian vẽ khung (mốc nội bộ, chỉ ứng dụng mới) | (a) ≤ 0,5 s; (b) ≤ 2 % khung trắng, không trang nào trắng quá 200 ms; (c) p95 ≤ 16 ms |
| Kiểm chữ ký 2 tệp ký thật (S001: 6 chữ ký; S002: 5 chữ ký) | Tính từ lúc mở tới khi thanh trạng thái hoặc bảng chữ ký có kết luận cuối. Ứng dụng HST đọc qua cây truy cập (AT-SPI, UIA, AX). Adobe đếm khung hình trên bản quay 60 fps tới khi dải thông báo chữ ký hiện | ≤ 1,0 s mỗi tệp. Kết luận khớp Adobe cho từng chữ ký: hiện nay đa số chữ ký của cả hai tệp là "Digest Mismatch" theo `pdfsig`, tức tệp bị sửa sau khi ký |

Báo cáo S6 ghi tỉ lệ "mới so với 1.0.3" và "mới so với Adobe" cho từng chỉ số, để chủ sở hữu thấy được con số đo thật về việc bản Rust nhẹ hơn bao nhiêu.

## Bảng quyết định đi tiếp
| Kết quả | Quyết định |
|---|---|
| S1 đạt với egui | Chọn egui. Tauri chỉ được chọn khi S1 cũng đạt và S4/S5 tốt hơn rõ |
| S1 chỉ đạt với Tauri | Chọn Tauri, chấp nhận thêm kích thước WebView2 |
| S1 không đạt với cả hai | **Dừng.** Hỏi ý kiến `kongming` và chủ sở hữu: sửa winit/egui upstream (2–4 tuần), hoặc dùng ô nhập native của hệ điều hành chồng lên ứng dụng |
| S3 không được công cụ nhà nước công nhận | Dừng phần ký. Có thể phát hành bản chỉ để xem trước, nếu chủ sở hữu muốn |
| S2, S4, S5, S6 lệch ngưỡng ≤ 20 % | Đi tiếp, có kế hoạch khắc phục ở pha 03 |
| S2, S4, S5, S6 lệch ngưỡng > 20 % | Chủ sở hữu quyết định |

## Tệp và crate
`spikes/ime-egui`, `spikes/ime-tauri`, `spikes/render-bench`, `spikes/sign-proto`, `crates/hst-ui-ribbon` (bản đầu), `tools/perf-probe`, `decisions/G0-go-no-go.md`.

## Các bước
1. Tuần 2–4:
   - S1 chạy song song cho hai toolkit;
   - S2;
   - viết đặc tả ribbon từ v3.
2. Tuần 4–6:
   - S3 với khóa mềm, rồi buổi ký với token thật cùng chủ sở hữu;
   - S4.
3. Tuần 6–8:
   - S5 và S6;
   - tổng hợp quyết định;
   - chủ sở hữu duyệt.

## Kiểm tra
Mỗi phép thử có tệp kết quả JSON và ảnh hoặc bản quay ở `/data/hst-samples/g0/`. Bảng quyết định trỏ tới từng tệp đó.

## Rủi ro
| Rủi ro | Khả năng × tác động | Giảm thiểu |
|---|---|---|
| egui/winit lỗi khi bộ gõ gửi phím xóa (Backspace) | Cao × Cao | Thử Tauri song song từ ngày đầu; sẵn sàng vá winit (Apache-2.0) |
| Công cụ kiểm của nhà nước không chấp nhận CAdES, hoặc đòi định dạng riêng | Trung bình × Cao | Thử cả hai SubFilter; hỏi chủ sở hữu danh sách công cụ |
| Không lịch được buổi dùng token thật với chủ sở hữu | Trung bình × Trung bình | Đặt lịch ngay ở tuần 1; nếu chưa có thì dùng chứng thư thử nghiệm của CA (nếu CA cấp) |
| Đo không công bằng giữa các ứng dụng | Trung bình × Trung bình | Đo ngoài bằng cùng một phương pháp; cùng máy, cùng tệp, xóa bộ đệm tệp trước mỗi lượt |

## Quay lui
Mã spike không vào sản phẩm. Nếu "không đạt" thì dừng ở cuối pha 02. Chi phí chìm là 6–8 tuần. HST Office không bị ảnh hưởng.
