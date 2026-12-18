---
title: HST Office 1.0.4
status: chờ (bắt đầu sau khi phát hành 1.0.3)
created: 2026-11-21 05:50
owner-decisions: chủ dự án và S0 thống nhất; mỗi mục ghi ngày giờ quyết định
---

# HST Office 1.0.4 — danh sách việc đã thống nhất

Mục đích: giữ mọi việc đã chốt "để sau 1.0.3 / đưa vào 1.0.4" ở một chỗ, không bị quên.
Khi bắt đầu 1.0.4: viết phase file cho từng mục, xác nhận lại phạm vi với chủ dự án.

## Quyết định chủ dự án 22/11 13:22
- A1 Trộn đề thi và A2 In chậm: tạm hoãn.
- A-OCR: làm dạng phần mở rộng tích hợp vào HST Office.
- **Chuyển hẳn sang Rust:** lên kế hoạch từ bây giờ; sau bản 1.0.4 triển khai Rust, mục tiêu không còn phụ thuộc LibreOffice. Kế hoạch: [261118-1750-hst-office-rust-suite](../261118-1750-hst-office-rust-suite/plan.md) (đang sửa lại theo quyết định này). Bộ hiện tại **cùng tồn tại** với bộ Rust (vá lỗi, bảo mật) cho tới khi từng ứng dụng Rust đạt cổng; nhân lực **chủ yếu tác tử AI**, chủ dự án duyệt.
- Phạm vi 1.0.4 **giữ nguyên** A3, A4 và B (chủ dự án từ chối đề nghị rút, 22/11 13:2x).

## A. Việc đã thống nhất đưa vào 1.0.4

| # | Việc | Quyết định | Ghi chú / nguồn |
|---|---|---|---|
| A1 | **Trộn đề thi trong HST Office** (giáo viên không cần phần mềm khác) | **TẠM HOÃN** (chủ dự án 22/11 13:22). Trước đó: 21/11 05:55 đưa vào 1.0.4 | Chi tiết bên dưới (mục "A1 — phạm vi đề xuất") |
| A2 | **In chậm trên Windows** | **TẠM HOÃN** (chủ dự án 22/11 13:22). Trước đó: 20/11 19:18 để sau 1.0.3 | Đào ETW soffice.bin/spooler, harness `/data/hst-agents/print-speed-103/tools/`; xem `261117-2258-hst-office-1-0-3/reports/print-speed.md`. Cần hỏi chủ dự án: máy in, driver, bản HST, số trang |
| A3 | **Tách bản dịch HST sang catalog riêng** và **tách mọi sửa đổi HST khỏi tệp gốc LibreOffice** (chỉ giữ móc mỏng) | Chủ dự án 19/11 23:12: sau 1.0.3 | Kế hoạch: [261119-2312-hst-core-separation/plan.md](../261119-2312-hst-core-separation/plan.md). Hiện trạng: 1.352 tệp LO bị sửa, ~183k dòng thêm. Lưu ý: cấm build `refactor/hst-l10n-catalog` trên khe chung cho tới khi hạ tầng build chặn được 0c5316a0 |
| A4 | A11y gtk3: toạ độ đối tượng hỗ trợ tiếp cận lệch lên 27 px (chiều cao thanh menu GTK) | Ghi "việc sau 1.0.3" 20/11 07:21 | Lỗi có sẵn từ LibreOffice gốc. Bằng chứng `/data/hst-agents/start-center-103/a11y-offset/offsets.jsonl`; sửa ở gtkframe.cxx / gtksalmenu.cxx, gửi upstream |
| A5 | Hạ tầng build: sửa khe hst5:D:\hst-build-s2 (LNK1136), lệnh dọn/khoá khe, cancel giết cả cây tiến trình | Ghi "việc sau 1.0.3" 20/11 07:21 | Không phải tính năng; làm sớm vì giúp mọi việc khác |
| A6 | **Chế độ chỉ đọc: bật/tắt rõ ràng, giống Word** (6 việc, chi tiết bên dưới) | Chủ dự án 22/11 00:00: đưa vào 1.0.4 | Khảo sát trên HST5, bản 1.0.3: `261117-2258-hst-office-1-0-3/reports/read-only-where.md`; ảnh `/data/hst-agents/read-only-103/shots/` |
| A7 | **Việc rút ra sau phát hành 1.0.3** (cập nhật, macOS toàn màn hình, quy trình) | S0 22/11 12:20, chờ chủ dự án xác nhận phạm vi | Chi tiết mục "A7" bên dưới; báo cáo https://claude.ai/artifact/WZnDr2LhDqPyrNj2DbSFwZ |
| A8 | **Lỗi chủ dự án báo 22/11 (sau phát hành 1.0.3)** | Chủ dự án 22/11 13:09: "xử lý luôn" | Chi tiết mục "A8" bên dưới |

### A6 — Chế độ chỉ đọc (khảo sát 21/11 trên HST5, Windows, bản 1.0.3)
Hiện trạng: không có nút hay lệnh bật/tắt chỉ đọc. Tài liệu vào chỉ đọc qua ô "Chỉ đọc" trong hộp Mở tệp, qua thuộc tính Read-only của Windows, hoặc qua "Mở chỉ đọc" ở hộp báo tệp khoá hỏng. Muốn sửa thì bấm "Chỉnh sửa tài liệu" trên thanh thông báo. Chưa có cách nào đưa tài liệu đang sửa về chỉ đọc.
1. **Thêm chỗ bật/tắt chỉ đọc trên giao diện** (thẻ Xem, có thể thêm ở Tệp tin ▸ Thông tin), dùng cho cả hai chiều. Word đặt chế độ đọc trong thẻ Xem.
2. **Sau khi bấm "Chỉnh sửa tài liệu", bỏ chữ "(chỉ đọc)"** trên thanh tiêu đề và tên thẻ (ảnh 08, 09).
3. **Tự động lưu ở tài liệu chỉ đọc:**
   - khi tài liệu chuyển sang sửa, khôi phục lại trạng thái Tự động lưu như với tài liệu thường;
   - làm rõ vì sao Tự động lưu đang Tắt mà vẫn có bản khôi phục. Hành vi này cố ý hay là lỗi?
4. **Hộp Mở và Lưu của Windows hiện tiếng Anh** (Open, File name, Save, Cancel): xem lại cách dùng hộp thoại hệ thống, hoặc ngôn ngữ của hộp này.
5. **Hộp "Lưu vào Documents" khi khôi phục tài liệu** đang chọn sẵn nút Lưu, nên bấm Enter là tệp bị chép vào Documents. Đổi nút mặc định sang nút an toàn.
6. **Bảng tính:** "Bảo vệ trang tính" và "Bảo vệ sổ làm việc" ở thẻ Xem lại dễ bị nhầm với chỉ đọc. Cần ghi rõ nhãn hoặc mẹo, và thêm vào hướng dẫn sử dụng.
- **Chưa kiểm:**
  - hộp "Tài liệu đang được dùng" khi tệp bị khoá thật;
  - bấm Lưu trong hộp Lưu thành với tệp Read-only của Windows (có thể ghi đè);
  - Ctrl+Shift+M dùng để làm gì;
  - chỉ đọc trên Bảng tính và Trình chiếu ở mức sâu;
  - giao diện tối, cỡ 125%, chế độ tương phản cao.
- **Cách làm đề xuất:** việc 1 và 2 có thể làm bằng lệnh `.uno:EditDoc` đã có, thêm nút vào ribbon. Kiểm trên Windows, macOS và Linux.


### A8 — Lỗi chủ dự án báo 22/11 (đã giao tác tử 13:10)
- **Start Center trên macOS không co giãn:** logo bị cắt ở đầu, chữ bị cắt thành "...", phần dưới bị mất. Phải thu nhỏ theo tỷ lệ mà vẫn đủ phần tử (ảnh /home/img/mini.jpg, full.jpg). Nhánh fix/start-center-fit-1.0.4.
- **de5.docx không chọn được hình để thao tác** (nghi do 1.0.3). Nhánh fix/docx-image-select-1.0.4.
- **Cập nhật macOS chạy đua:** người dùng mở app trong 22 giây chờ, nên swap diễn ra dưới chân bản cũ, rồi treo ở recovery UI. Sửa helper (staging trước khi đóng, chặn swap, khoá cập nhật, thông báo), thêm bước kiểm khi khởi động, vá C++ cho recovery UI. Chẩn đoán: reports/debugger-261122-1300-mac-update-relaunch-race.md. Nhánh fix/mac-update-race-1.0.4. Hướng dẫn trên web đã lên (main 069e9191).
- **Nút Lưu trong hộp hỏi lưu khi đóng tệp bị chữ trắng.** Nhánh fix/save-button-contrast-1.0.4.

### A7 — Việc rút ra sau phát hành 1.0.3 (S0 22/11)
- **Cập nhật:**
  - hộp "Mở tài liệu văn phòng bằng HST Office?" chặn bước tự kiểm cập nhật cho tới khi được trả lời (`startup_prompts.run` trước `update_ui`);
  - bộ nút: thanh thông báo và hộp kiểm tay không có "Để sau" (ghi chú 1.0.3 nói có) — chờ chủ dự án chọn sửa câu chữ hay thêm nút;
  - mỗi lần cập nhật cần UAC (MSI per-machine) — cân nhắc dịch vụ cập nhật cho máy trường học.
- **macOS toàn màn hình:** hộp Trích dẫn điền lại nội dung khi chuyển cửa sổ; màn hình phụ có thể không nhận toàn màn hình; hộp thoại gốc LibreOffice chưa được áp dụng.
- **Trợ giúp trong app:** câu Tự động lưu mới (main 55be0a23) vào bản build sau.
- **Quy trình/công cụ:**
  - build phát hành chạy trên main ngay từ đầu (tránh dời tag);
  - `tests/unit/test_dialog_on_screen.py` phụ thuộc thứ tự chạy;
  - `macos-tab-probe.yml` chọn dmg chưa ký (`*macos*arm64*` + `find -print -quit`) → ưu tiên `*-signed-*`;
  - runner `interactive-task.ps1` trả EXIT=93 giả;
  - regex tên test của hàng đợi (`queue_store.py:20`) không nhận "-" → smartart chưa chạy;
  - HST3 cài 1.0.2 không trùng MSI phát hành ({FDC1375E} khác {31FFEB7C}) → cài lại mốc chuẩn.

### A1 — phạm vi đề xuất (S0 21/11 05:40; chờ chủ dự án xác nhận chi tiết)
- **Nơi làm:** phần mở rộng trong bộ công cụ tiếng Việt (`extensions/hst-vietnamese-tools`), cách làm giống các lệnh công thức (Python UNO); không sửa lõi LibreOffice.
- **Bản đầu:** Writer, đề .docx (đề xuất; chờ xác nhận).
- **Ba bước cho giáo viên:**
  1. Kiểm tra đề: hiện từng câu và phương án nhận ra; đánh dấu chỗ không chắc để giáo viên sửa (không đoán bừa).
  2. Thiết lập: số mã đề, số bắt đầu (vd 101), câu giữ cố định.
  3. Tạo đề.
- **Cấu trúc đề 2025:** Phần I trắc nghiệm 4 phương án; Phần II đúng/sai (ý a–d); Phần III trả lời ngắn. Mỗi phần trộn riêng.
- **Quy tắc khi trộn:**
  - không đảo phương án kiểu "Cả A và B";
  - câu dùng chung đoạn văn hoặc hình đi cùng nhau;
  - câu được đánh dấu cố định thì giữ nguyên.
- **Đầu ra:**
  - N mã đề có tiêu đề mã đề;
  - công thức (MathType hoặc công thức Word), hình, bảng đi nguyên theo câu;
  - bảng đáp án xuất ra Sheets/Excel;
  - cùng số khởi tạo cho ra cùng các mã đề.
- **Nhận diện đáp án đúng:** gạch chân, tô đỏ, in đậm (cho giáo viên chọn kiểu).
- **Clean-room:** tự thiết kế, không chép cách làm hay giao diện của McMIX hoặc phần mềm khác; quy ước đề của Bộ GD&ĐT thì dùng được.
- **Ước lượng:** 4–6 ngày tác tử, cộng kiểm thử; cho vài giáo viên dùng thử trước khi phát hành.
- **Rủi ro chính:** đề soạn không theo chuẩn (đánh số tay, phương án trong bảng). Bước "Kiểm tra đề" là chỗ xử lý.
- **Câu hỏi còn mở cho chủ dự án:**
  - chỉ Writer có đủ cho bản đầu không;
  - có xin được 2–3 đề thật (đã bỏ thông tin cá nhân) để kiểm không.
- **Liên quan:** kết quả kiểm công thức Word và MathType ở `261117-2258-hst-office-1-0-3/reports/omml-vs-mathtype-compat.md`; chưa nguồn công khai nào xác nhận phần mềm trộn đề nào nhận OMML hay MathType, nên trộn trong HST là hướng an toàn nhất.

### A-OCR. Tiện ích OCR: ảnh scan / PDF scan → văn bản (chủ dự án 21/11 08:45: bắt đầu NGAY sau khi phát hành 1.0.3)
- **Chủ dự án 22/11 13:22:** làm dạng **phần mở rộng** tích hợp vào HST Office. Vì sau 1.0.4 chuyển sang lõi Rust, phần nhận dạng (mô hình, tiền xử lý, ra kết quả) phải là thư viện hoặc tiến trình độc lập, có giao diện dữ liệu trung lập. Chỉ lớp tích hợp mỏng (chèn kết quả vào Writer/Sheets, lệnh trên ribbon) phụ thuộc UNO, để dùng lại được trong bộ Rust.
- **Dạng:** tiện ích Python (.oxt) riêng, không vào lõi; HST ký và phát hành, cập nhật độc lập với bộ cài.
- **Bước đầu (mẫu thử):** Tesseract + dữ liệu tiếng Việt trên Windows; đo dung lượng (dự kiến +30–60 MB/hệ điều hành), tốc độ, độ chính xác trên ảnh scan đề thi thật (đã bỏ thông tin cá nhân) trước khi chốt chạy trên máy hay qua máy chủ.
- **Rủi ro:** macOS phải ký + notarize tệp chạy kèm; quyền riêng tư nếu chạy qua máy chủ; công thức toán trong ảnh scan (OCR thường không nhận) — cần hỏi phạm vi.
- **Quyết định chủ dự án (21/11 08:47):** chạy TRÊN MÁY người dùng (offline); PHẢI nhận dạng công thức toán và bảng; làm cho Writer và Sheets; KHÔNG làm cho PDF.
- **Hệ quả kỹ thuật (S0):** cần thêm mô hình nhận dạng công thức (ảnh → LaTeX, rồi chuyển sang công thức HST bằng lệnh Chuyển TeX ⇄ công thức của 1.0.3) và mô hình nhận cấu trúc bảng (Writer: bảng; Sheets: ô). Chạy offline bằng ONNX Runtime → tiện ích có thể nặng 150–300 MB; phải chọn mô hình có giấy phép cho phép dùng thương mại và kiểm trên máy cấu hình thấp của giáo viên. Mẫu thử đo cả 3 phần (chữ, công thức, bảng).
- **Liên quan:** đề xuất tách bộ tiện ích HST khỏi bộ cài (kênh cập nhật riêng) — chưa quyết.

## B. Ứng viên chưa thống nhất (cần hỏi chủ dự án; có thể đã làm trong 1.0.3)
Chủ dự án 18/11 21:00 chốt "không hoãn gì sang 1.0.4", nên trước khi đưa các mục dưới vào 1.0.4 phải kiểm xem 1.0.3 đã làm chưa.
- RAM: bảng băm địa chỉ mở cho pool (F3, −55–65 MB); nạp liblangtag khi mở Writer (W2, −31 MB). Nguồn: [261119-0015-ram-gap-investigation/synthesis.md](../261119-0015-ram-gap-investigation/synthesis.md).
- Hàm Sheets so với Excel: TRUE/FALSE trong ngữ cảnh chữ, MROUND khác dấu → #NUM!, mã lỗi #CALC!. Nguồn: [261118-1734-excel-function-gap/report.md](../261118-1734-excel-function-gap/report.md).
- Gợi ý (chưa duyệt): tách repo thành sản phẩm riêng + mã nguồn tuân thủ công khai; luật sư xem lại giấy phép; đăng ký nhãn hiệu "HST Office".

## Không thuộc 1.0.4
- Bộ ghi đối tượng MathType: nếu đợt kiểm 21/11 cho thấy cần thì làm **ngay trong 1.0.3** (chủ dự án 21/11 05:45, chấp nhận lùi phát hành).

## CHỐT PHẠM VI (chủ dự án 22/11 14:24)
"Scope của 1.0.4 này chỉ như vậy thôi nhé, không phát sinh gì thêm, bây giờ tập trung code toàn diện xong thì mới build luôn 1 lượt." Tác tử chỉ dùng hàng đợi Linux để biên dịch và test phần mình sửa. Không build gói hay build toàn bộ cho từng nền tảng. S0 gộp các nhánh vào rc/1.0.4 rồi build một lượt cho 3 hệ điều hành.

## Điều phối 1.0.4 (S0 22/11 14:00) — chủ dự án: "tập trung fix các vấn đề đã thống nhất để phát hành 1.0.4 rồi bàn tiếp rust"
| Mục | Nhánh | Báo cáo |
|---|---|---|
| A8 Start Center co giãn | fix/start-center-fit-1.0.4 | reports/fullstack-261122-1310-start-center-fit.md |
| A8 de5.docx chọn hình | fix/docx-image-select-1.0.4 | reports/debugger-261122-1310-de5-image-select.md |
| A8 cập nhật macOS + recovery UI | fix/mac-update-race-1.0.4 | reports/fullstack-261122-1310-mac-update-race-fix.md |
| A8 chữ nút Lưu | fix/save-button-contrast-1.0.4 | reports/debugger-261122-1310-save-button-contrast.md |
| Giấy phép độc quyền | chore/relicense-hst-proprietary | reports/fullstack-261122-1330-relicense-proprietary.md |
| A6 chỉ đọc | feat/read-only-toggle-1.0.4 | reports/fullstack-261122-1400-read-only-toggle.md |
| A7 thứ tự kiểm cập nhật, macOS toàn màn hình | fix/a7-update-order-mac-fullscreen-1.0.4 | reports/fullstack-261122-1400-a7-update-order-mac-fullscreen.md |
| A5 + A7 công cụ | fix/build-infra-1.0.4 | reports/fullstack-261122-1400-build-infra-1-0-4.md |
| B RAM, hàm Sheets + A4 | fix/core-ram-a11y-1.0.4 | reports/fullstack-261122-1400-core-ram-a11y.md |
| A-OCR làm thử — **tách riêng, phát hành sau 1.0.4** (chủ dự án 22/11 17:40); không gộp vào rc/1.0.4 | feat/ocr-extension-prototype | reports/fullstack-261122-1400-ocr-prototype.md |
| A8 MathType lùi so với 1.0.2 — ƯU TIÊN CAO. Nguyên nhân: 1.0.3 chỉ đọc khung registry 64-bit, không thấy MathType 32-bit. Chủ dự án 22/11 15:55 duyệt thêm: sửa ProgID rỗng sau Ctrl+Z, Ctrl+Alt+Q mở MathType mới, lỗi Too many windows (tdf#45892); cài MathType dùng thử lên HST5 | fix/mathtype-regression-1.0.4 | reports/debugger-261122-1415-mathtype-regression.md |
| Hộp HST đè hàng trên Linux (trộn thư, CachyOS/Hyprland), chủ dự án duyệt 22/11 16:4x | fix/dialog-choice-rows-1.0.4 | reports/fullstack-261122-1645-dialog-choice-rows.md |
| Trợ giúp F1 đầy đủ cho mọi thay đổi 1.0.4 (chủ dự án 22/11 16:36) | làm trên rc/1.0.4 sau khi gộp các nhánh, trước khi build: một tác tử rà toàn bộ help (extensions/hst-vietnamese-tools/help) và bản web, đối chiếu với từng thay đổi | reports/docs-1-0-4-help-audit.md |
| A3 tách lõi | **CHUYỂN SANG 1.0.5** (chủ dự án 22/11 ~14:30) | — |
| A7 nút "Để sau" | **THÊM trong 1.0.4** (chủ dự án 22/11 ~14:30); giao tác tử A7, cùng nhánh fix/a7-update-order-mac-fullscreen-1.0.4 | reports/fullstack-261122-1400-a7-update-order-mac-fullscreen.md |
| A7 UAC mỗi lần cập nhật | để sau 1.0.4 | — |
- 22/11 15:3x S0: A5 cùng phần công cụ A7 đã xong (fix/build-infra-1.0.4 @52e50c1f, đã triển khai infra-52e50c1f25d2; cách quay lui ghi trong báo cáo). HST3 đã về MSI phát hành 1.0.2 {31FFEB7C-E01E-4CBA-A3BF-ED3914199777}. Sự cố HST5 14:34: Cancel thử nghiệm bị lỗi giết phần lớn tiến trình người dùng; đã sửa, bản lỗi chưa từng triển khai.
  S0 trả lời 4 câu hỏi của tác tử:
  (1) không làm danh sách cấm ref, vì A3 đã sang 1.0.5; lệnh cấm build refactor/hst-l10n-catalog vẫn là quy tắc thủ công;
  (2) không kiểm chuỗi l10n-catalog trong đợt build gộp;
  (3) test_pdf_open.py phụ thuộc thứ tự: ghi thành việc sau 1.0.4;
  (4) giữ remote_py như hiện tại.
- 22/11 17:16 S0: fix/dialog-choice-rows-1.0.4 xong (85944ee2, 7506a0ea); gộp sạch với nhánh a7. S0 quyết: cho ô nhập và listbox đẩy hàng khi chữ rất nhỏ thì để 1.0.5, vì sẽ đổi bố cục trên macOS và phạm vi 1.0.4 đã chốt.
- 22/11 20:2x S0: chủ dự án duyệt gộp rc/1.0.4 vào main → main 05741462 (cây trùng rc 5659f59c). CI full: macOS 45028139473 (ký+notarize, xong 21:52), Windows 45028136625 (22:34), Linux 45028133616 (ký, 23:07), cả ba success. Quality 45028135414 đỏ, cùng nhóm lỗi đã có trên main.
- 22/11 20:33 S0: chủ dự án duyệt dọn gói thử: xoá 182 thư mục out cũ, /data giải phóng ~43 GB (nhật ký reports/s0-261122-2033-disk-cleanup-rc-test-builds.md).
- 23/11 06:4x S0: chủ dự án đồng ý kiểm trên máy thật. Giao 3 tác tử kiểm (Windows HST3/HST5, macOS probe CI, Linux VM103/Xvfb) + 1 tác tử soạn ghi chú phát hành (nhánh docs/release-notes-1.0.4). Phát hành cuốn chiếu theo HĐH sau khi đạt, chờ chủ dự án duyệt.
- 23/11 06:5x S0 (LỖI CỦA S0): build tối 22/11 chạy khi VERSION còn 1.0.3 nên gói mang nhãn 1.0.3, không phát hành được. Đã nâng VERSION/release.json/README lên 1.0.4 (main a5e28a9c, như 30a991b6 của 1.0.3) và build lại: Linux 45084881054, Windows 45084883730, macOS 45084886815. Kiểm chức năng tiếp trên gói cũ (cùng mã); kiểm phụ thuộc phiên bản trên gói mới. Bài học: nâng VERSION là bước đầu tiên khi gộp rc vào main.
- Ghi chú phát hành: nhánh docs/release-notes-1.0.4 (64e81cc4, ada72110), chưa merge; khi phát hành đổi thẻ Điểm mới.
- 23/11 10:2x S0: chủ dự án duyệt build một lượt sau khi xong bản sửa báo lỗi Windows. main 25d74d35 = gộp rc/1.0.4-fixes 8e6bcc2b: Sheets lưới trắng sau Start Center (cf998cf7, mọi OS; Mac cả khi mở thẳng do tdf#41775), HSTO-000047 crash xoá tệp gần đây, HSTO-000048 crash khi COM/OLE không nạp được, helper Windows 3010 + chờ mọi tiến trình. Huỷ Linux 45084881054 (đã cũ). Build mới: Linux 45105325890, Windows 45105329149, macOS 45105332888. Writer chọn+xoá: không lỗi (36/36), triệu chứng do lần chạy đầu sau cập nhật.
- Bài học: kiểm trước phát hành phải có "Start Center → Bảng tính, rê chuột, cuộn" trên cả 3 OS, khởi động app giống người dùng (không --nodefault).
- 23/11 11:15 CHỦ DỰ ÁN: "Chờ bản sửa đầy đủ rồi mới phát hành 1.0.4" cho 2 lỗi Writer (có từ LO gốc): Cột theo vùng chọn giống Word (fix/writer-columns-selection-1.0.4, sw, khoảng cách cột mặc định 1,27 cm, thanh bên đổi theo) và giãn dòng Bội số theo số dòng (fix/line-spacing-multiple-1.0.4, cui/svx, thêm 2,5/3,0 + "Tùy chọn giãn dòng…"). Build 25d74d35 đang chạy vẫn dùng để kiểm các mục khác; sau khi gộp 2 nhánh sẽ build lượt cuối + kiểm nhanh.
- 23/11 13:1x S0: main 113ee898 = gộp rc/1.0.4-writer 39ea68ab (giãn dòng Bội số a6d3aebe + chia cột theo vùng chọn 8d21853e; 585 patch fuzz 0, gla11y/ribbon sạch, ci-quality = main, CppunitTest sw_uibase_uiview + svx_hst_line_spacing PASS). Build cuối: Linux 45122249934, Windows 45122253494, macOS 45122256822. Build 25d74d35 (Win/Linux) chạy tiếp để kiểm trước các mục khác.

- 23/11 15:2x: macOS bị treo khi bấm "+" ở chế độ toàn màn hình. Chủ dự án xác nhận trên Mac thật; nghi phạm là mac_full_screen_dialogs. Lỗi cửa sổ nhảy lên xuống khi chuyển tab ở chế độ thường được gộp vào cùng nhánh sửa fix/mac-fullscreen-new-tab. Chủ dự án quyết định: ribbon cố định khi chuyển tab (một cửa sổ chứa nhiều tài liệu) để sang 1.0.5.
- 23/11 16:0x: Lỗi MathType trên Windows ở mục 8 của báo cáo tester 13:25 được xác định là do script kiểm thử, không phải do bản build: script nạp tài liệu trên luồng URP, nên đối tượng OLE nằm khác apartment COM với luồng giao diện. Probe chuẩn chạy trên 1.0.4 đạt 5/5 lần. Không chặn phát hành (debugger-261123-1535-mathtype-dblclick-104.md). Hai lỗi Mac (bấm "+" khi toàn màn hình, cửa sổ nhảy khi chuyển tab) có từ 1.0.3; bản sửa nằm ở nhánh fix/mac-fullscreen-new-tab @3c98b583, build kiểm bằng run macOS 45142171357.
- 23/11 16:1x: Chủ dự án duyệt dời sang 1.0.5 việc Việt hoá hai hộp thoại "Confirm Save As" và "This file is set to read-only…" xuất hiện khi Lưu thành ghi đè lên tệp chỉ đọc (lỗi đã có từ 1.0.3, app không treo).
- 23/11 17:01: Chủ dự án duyệt hai việc. (1) Khi probe trên máy Mac của GitHub đạt, gộp fix/mac-fullscreen-new-tab vào main và build lại đủ 3 hệ điều hành ngay, song song với việc chủ dự án thử trên Mac thật. (2) Nếu chế độ toàn màn hình trên Mac vẫn chưa ổn thì vẫn phát hành 1.0.4, kèm ghi chú tạm tránh dùng toàn màn hình khi mở nhiều tab. Lỗi Linux (ô "Bảng tính" trên Start Center không mở Calc, Writer thoát khi mở hộp Đoạn văn) đang được debugger kiểm, so 1.0.3 với 1.0.4 trong môi trường Xvfb.
- 23/11 22:45: Chủ dự án duyệt gộp. main af721b12 = merge rc/1.0.4-final, gồm fix/mac-tab-geometry-1.0.4 @44890a35 (sửa cửa sổ nhảy khi chuyển tab, mọi nền tảng) và fix/linux-startcenter-calc-1.0.4 @fecb7d1b (gtk3 ở locale C làm hỏng catalog cui và abort; lỗi có từ 1.0.3). Build cuối: Linux 45208693836, Windows 45208701130, macOS 45208709122. Lỗi treo khi bấm "+" ở toàn màn hình trên macOS phát hành kèm ghi chú tạm tránh; sửa triệt để ở 1.0.5.
- 24/11 02:15: Cả 3 build cuối đã success (Linux 45208693836, Windows 45208701130, macOS 45208709122 đã ký). Release nháp v1.0.4 (run 45245967745, chưa có tag, chưa công khai) có đủ 11 tệp. Tester đang smoke Windows trên HST5 và Linux trên VM103. Đang chờ chủ dự án thử trên Mac thật và duyệt công khai.
- 24/11 06:5x: CHỦ DỰ ÁN chọn "Phát hành ngay cả 3" (smoke Windows chưa trọn: About 1.0.4 và MathType bấm đúp đạt; tab và chia cột chưa có bằng chứng). Đã công khai GitHub release v1.0.4 (Latest, tag af721b12). Đã giao remote-f2: tai/1.0.4, /tai/*, ký manifest per-OS, /diem-moi/ thẻ 1.0.4 'Bản hiện hành', sync-help.
- 24/11 06:55: remote-f2 phát hành xong (tai/1.0.4, /tai/*, feed đã ký per-OS báo 1.0.4, website). Đã gộp website/release-1.0.4 vào main 18f54b5f. 1.0.4 ĐÃ PHÁT HÀNH.
