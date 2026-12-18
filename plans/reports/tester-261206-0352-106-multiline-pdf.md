# Ô xuống dòng khi xuất PDF/in trong HST Sheets: 1.0.6 so với 1.0.5 (HST3)

**Kết luận: KHÔNG có lỗi người dùng thấy được, và cũng không hồi quy.** Ở cả 4 ca, 2 khổ giấy (Letter, A4) và 3 kiểu xuất, bản thử 1.0.6 và bản 1.0.5 phát hành cho PDF giống hệt nhau. Mỗi PDF có 2 đối tượng chữ riêng là "5" và "6", nằm ở hai dòng; không mất dòng, không dính thành "56". Vì vậy lỗi CI `testTdf120190` ("thực tế 1") không tái hiện được trên bản Windows thật. Nhiều khả năng nguyên nhân nằm ở môi trường CI hoặc ở chính kỳ vọng của test, không phải ở mã xuất PDF của bản phát hành.

Bằng chứng nằm trong `plans/reports/assets/106-multiline-pdf/`.

## Bản kiểm

| Bản | MSI (SHA-256) | soffice.bin |
|---|---|---|
| 1.0.6 thử (q261206-000941-0810, ref `97b27956`) | `3ae97990…4db6` | 1.0.5.10000 |
| 1.0.5 phát hành | `3576b3d1…4d41` | 1.0.5.10000 |

Cả hai bản đều được giải nén bằng `msiexec /a` vào thư mục riêng, mỗi lượt chạy dùng một hồ sơ mới.

## Cách làm

Tôi chạy 4 ca trên mỗi bản, mỗi ca với 2 hồ sơ:
- **Hồ sơ mặc định:** ngôn ngữ tài liệu là Anh (Mỹ) theo Windows, nên khổ giấy là **Letter** (21590×27940).
- **Hồ sơ `ooSetupSystemLocale=vi-VN`:** khổ giấy là **A4** (21001×29700).

Mỗi ca xuất PDF bằng `calc_pdf_Export` theo 3 cách: chỉ vùng chọn A1 (`Selection`), cả trang tính, và vùng chọn A1 có thêm `PDFUACompliance`, đúng như cách test làm. Kết quả: 4 ca × 2 hồ sơ × 3 kiểu × 2 bản = 48 PDF.

Đầu trang và chân trang mặc định đều tắt ở cả hai bản. Cũng vì vậy mà PDF không có "Sheet1"/"Page 1" như test upstream mong đợi.

## Kết quả (giống nhau ở cả hai bản và cả hai hồ sơ)

| Ca | Chiều cao hàng 1 (UNO, 1/100 mm) | Ngắt dòng ô | pdftotext -layout | Đối tượng chữ trong PDF |
|---|---|---|---|---|
| 1. `=5&CHAR(10)&6`, rồi `.uno:ConvertFormulaToValue` | 487 (một dòng) | tắt | `5` / `6` | 2 (BT=2) |
| 2. Giữ nguyên công thức | 487 | tắt | `5` / `6` | 2 |
| 3. Gõ tay 5, Alt+Enter, 6 | 841 (hai dòng) | tắt | `5` / `6` | 2 |
| 4a. Lưu ca 1 thành .xlsx rồi mở lại | 841 | bật | `5` / `6` | 2 |
| 4b. Lưu ca 3 thành .xlsx rồi mở lại | 841 | bật | `5` / `6` | 2 |

- **Vị trí chữ (pdftotext -bbox, đơn vị pt):** trùng nhau giữa hai bản đến từng số lẻ.
  - Ca 1 và 2: "5" ở y=47.31, "6" ở y=58.42.
  - Ca 3 và 4: "5" ở y=57.37, "6" ở y=68.49.
  - Bảng đầy đủ: `ana.txt`.
- **Ảnh PDF:** `pdf-montage.png`, gồm ca 1 và ca 3 của bản 1.0.5 và của bản thử. Hai dòng tách rời.
- **Xem trước khi in** (thay cho in ra giấy): `trial-vi-c1-printpreview.png` và `rel-vi-c1-printpreview.png` đều hiện hai dòng.
- **Số liệu UNO từng ca:** `*-res-a.json`, `*-res-b.json`.

## Điểm phụ (có từ trước, không phải hồi quy)

Ở ca 1 và ca 2, ô có ngắt dòng bị tắt và hàng 1 không tự cao lên, nên chiều cao hàng vẫn là 487. Hệ quả:
- Trên màn hình ô chỉ hiện "6" (`crop-screen-c1-c3.png`).
- Trong PDF, dòng "6" tràn xuống vùng của hàng 2.

Bản 1.0.5 phát hành cũng y hệt. Đây là hành vi sẵn có của upstream, không chặn bản 1.0.6.

## Môi trường và dọn dẹp

- **Khóa console:** `tester-106c-hst3`, lấy lúc 03:54 khi đang FREE và nhả lúc 04:06; sau đó trạng thái lại FREE.
  - Lúc lấy khóa, máy không có soffice hay tác vụ `hst-test-ui*`, idle 9703 s.
- **Script:** chỉ dùng script mang tiền tố `t106c-`, ảnh chụp chỉ lấy cửa sổ soffice của tôi bằng PrintWindow.
- **Phạm vi:** không in ra giấy, không cài đè bản trên máy, không sửa mã, không build.
- **Máy in:** đọc lại sau khi xong, máy in vẫn như trước.
- **Đã xóa:** `D:\hst-test\t106c-hst3` và `C:\hst-test\ps\t106c-*`, không còn tiến trình nào.

## Câu hỏi còn mở

1. Lỗi CI được báo là "kỳ vọng 2, thực tế 1". Mã upstream của `testTdf120190` thì kỳ vọng 5 đối tượng: Sheet1, Page, 1, 5, 6. Vậy có bản vá HST nào sửa test này không? Nếu có, cần xem log CI để biết đối tượng duy nhất kia là "56" hay là chữ khác. Nó cũng có thể đến từ font hoặc headless trên máy CI.
2. Test này có chạy (và qua) ở CI của 1.0.5 không? Nếu ở 1.0.5 nó cũng hỏng hoặc bị bỏ qua, thì đây là lỗi môi trường CI có từ trước.

Status: DONE
Summary: Xuất PDF ô xuống dòng ở 1.0.6 cho kết quả giống hệt 1.0.5 (2 đối tượng chữ "5" và "6", hai dòng) ở mọi ca, mọi khổ giấy; không phải lỗi thật, không hồi quy.
Concerns/Blockers: Nguyên nhân CI đỏ chưa rõ; cần log CI hoặc diff test của bản vá (xem câu hỏi mở).
