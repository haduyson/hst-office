# Tương thích OMML và MathType với phần mềm trộn đề (HST Office 1.0.3)

Cập nhật: 21/11/2026, khoảng 06:00–06:15 (giờ Asia/Saigon). Người thực hiện: tác tử tester.
Thời lượng: khoảng 35 phút làm việc thực tế trên 5 giờ được phép.

## Kết luận nhanh

- **Câu hỏi chính (giáo viên có bị lỗi khi HST ghi OMML thay vì MathType?): chưa trả lời được.** Không có phần mềm trộn đề nào được kiểm thử thực tế, vì không tải được bản chính thức đã xác minh và không có MathType để so sánh.
- **Phần HST đã kiểm chứng được:** HST 1.0.3 ghi công thức mới và công thức đã chuyển thành OMML đúng cấu trúc (6/6). Công thức MathType chưa chuyển được giữ nguyên dạng OLE qua vòng mở–lưu (14/14 đối tượng, dữ liệu nhị phân giống hệt từng byte).
- **Đề xuất cho chủ dự án:** quyết định "có cần HST ghi MathType thật trong 1.0.3" hiện là **không xác định**. Cần thêm hai việc trước khi quyết (xem mục Khuyến nghị).

## 1. Công cụ trộn đề (bước 1, chỉ từ nguồn công khai)

Không nguồn công khai nào xác nhận công cụ nào đọc OMML hoặc giữ công thức MathType khi trộn đề. Mọi ô đều là "không xác định (chưa kiểm thử)".

| Công cụ | Đọc OMML? | Đọc MathType? | Công thức còn sau khi trộn? | Nguồn và ghi chú |
|---|---|---|---|---|
| McMIX | không xác định | không xác định | không xác định | Tài liệu VietTUG (2014) ghi chỉ xử lý *.doc. Bài FPT Shop không nêu định dạng. Chưa xác minh trang tải chính thức. |
| Easy Mixer | không xác định | không xác định | không xác định | Cùng tài liệu VietTUG: chỉ *.doc. |
| TestPro | không xác định | không xác định | không xác định | Nhập đề từ Word (Word 2003 trở lên), trả kết quả về Word. Không nói về công thức. Chưa tìm thấy trang nhà phát triển. |
| Lino | không xác định | không xác định | không xác định | Soạn đề trong Word rồi nhập. Không nói về công thức. |
| AZtest | không xác định | không xác định | không xác định | Có nhập đề từ Word. Không nói về công thức. |
| Young Mix, ED Quiz | không xác định | không xác định | không xác định | Young Mix: không nêu định dạng đầu vào. ED Quiz: xuất XML. |

Nguồn: [FPT Shop, 5 phần mềm trộn đề miễn phí](https://fptshop.com.vn/tin-tuc/giai-tri/5-phan-mem-tron-de-trac-nghiem-cho-giao-vien-mien-phi-2022-149727), [FPT Shop, top 5 phần mềm trộn đề 2024](https://fptshop.com.vn/tin-tuc/giai-tri/phan-mem-tron-de-trac-nghiem-177971), [FPT Shop, hướng dẫn McMIX](https://fptshop.com.vn/tin-tuc/for-gamers/cach-dung-phan-mem-tao-de-thi-trac-nghiem-mcmix-205170), tài liệu VietTUG (Google Groups, "Thi mot so luu y va de trac nghiem bo sung"). Các nguồn này đều là bài viết tóm tắt, không phải tài liệu của nhà phát triển.

Bước 3 (chạy thử bản dùng thử trên Windows) **chưa thực hiện**. Lý do: không xác minh được trang tải chính thức, miễn phí, không cần tài khoản cho McMIX, TestPro hay Lino. Trang edusoft.net.vn (nêu trong một tài liệu cũ cho McMIX) hiện chỉ hiển thị "Welcome to AQTech Company!", không phải trang sản phẩm. Không cài phần mềm từ nguồn không xác minh.

## 2. File test đã tạo

Nguồn đối chứng: `/data/hst-agents/omml-compat/control/control-mathtype-s032.docx` (bản sao của `equation-103/corpus/s032/s032.docx`, 14 đối tượng `Equation.DSMT4`, 0 OMML).

File đề 6 câu trắc nghiệm (tiếng Việt, đáp án A–D, đáp án đúng gạch chân, mỗi câu một đáp án đúng):

| File | Công thức | Kết quả đo |
|---|---|---|
| `tests/out/exam-new-equation.docx` | 6 công thức mới tạo trong HST 1.0.3 (Math qua UNO) | 6 `m:oMath`, 0 OLE, 6 đáp án gạch chân đúng vị trí |
| `tests/out/exam-mathtype-converted.docx` | 6 MathType (từ đối chứng) đã chạy lệnh HST "Chuyển công thức" (`org.hst.office.vi:ConvertFormulas`) | 6 `m:oMath`, 0 OLE còn lại |
| `tests/in/exam-mathtype-kept.docx` | 6 MathType gốc, không chuyển (đầu vào) | 6 `Equation.DSMT4` |

Lưu ý về nội dung: 6 công thức MathType được lấy từ đối chứng nên không khớp với đề bài. Vì vậy các câu hỏi chỉ kiểm tra cấu trúc, không kiểm tra ý nghĩa toán học. File mới và file chuyển có cùng nội dung chữ. Định dạng đáp án (A., B., ... gạch chân) là giả định chung, chưa đối chiếu với định dạng yêu cầu của phần mềm trộn đề nào.

Phiên bản HST dùng: 1.0.3.10000, giải nén từ MSI `D:\hst-test\sc103\v4\HSTOffice_1.0.3_Win_x86-64_en-US_vi.msi` (20/11 07:17) trên HST5 bằng `msiexec /a`, không cài vào máy. Đã kiểm tra bản này có lệnh ConvertFormulas và AskConvertFormula. Chưa đối chiếu được commit của MSI với `origin/rc/1.0.3` (b1b94421, 20/11 09:30), vì tên MSI không ghi commit. Không build trên máy chủ này.

## 3. HST có giữ đối tượng MathType chưa chuyển không (mở → lưu .docx)

Phép thử dùng chế độ dòng lệnh (`soffice --convert-to`) trên HST 1.0.3 trên HST5. Kết quả:

| Đầu vào | Đầu ra | ProgID `Equation.DSMT4` | Đối tượng OLE | Ghi chú |
|---|---|---|---|---|
| control-mathtype-s032.docx | control-mathtype-s032.docx | 14/14 | 14/14 | SHA-1 của 14 tệp `oleObject*.bin` trùng 100% với đầu vào. Có luồng "Equation Native" và CLSID gốc. |
| exam-mathtype-kept.docx | exam-mathtype-kept.docx | 6/6 | 6/6 | Đối tượng OLE còn nguyên. Rel thừa bị bỏ, không ảnh hưởng. |

Điều chưa kiểm chứng: "vẫn chỉnh sửa được như MathType" chỉ suy ra từ cấu trúc OLE còn nguyên. Không có MathType để mở đối tượng (xem mục 4).

Vấn đề cần lưu ý: lưu bằng UNO (`storeToURL`) cho tệp đối chứng bị treo (tệp tạm `.~hst-save` đứng yên, soffice không thoát). Lưu bằng dòng lệnh thì không bị. Chưa xác định nguyên nhân: có thể do cách gọi từ harness trên luồng bridge, hoặc do chính đường lưu OLE. Nên điều tra trước khi dùng UNO để kiểm thử đường lưu MathType.

## 4. MathType trial (bước 4): chưa cài

- Trang của Wiris (store.wiris.com, bản Windows) yêu cầu nhập email trước khi tải bản dùng thử 30 ngày, có CAPTCHA. Hướng dẫn chính thức ghi: "You can Evaluate MathType for 30 days by enrolling your email."
- Theo yêu cầu gốc, không đăng ký bằng email cá nhân hoặc email của chủ dự án, và dừng nếu cần tài khoản. Vì vậy **không gửi email nào**.
- Thông điệp của S0 lúc 06:00 yêu cầu dùng email của chủ dự án. Tôi không thực hiện. Lý do: yêu cầu gốc cấm việc này, và thông điệp từ agent không phải sự đồng ý trực tiếp của chủ dự án. Đã báo lại cho main. Nếu chủ dự án đồng ý trực tiếp, cần làm rõ phạm vi (một form, không dùng email đó ở chỗ khác, không tick marketing) và việc tải có thể gửi qua email hay không.
- Không có kết quả (a) Convert Equations trên MathType và (b) nhấp đúp đối tượng MathType trong HST.

## 5. Word trên HST4 (bước 5): chưa có ảnh so sánh

- HST4 có Word 16.0. Đã thử mở ba file bằng Word COM ở chế độ không hiển thị, xuất PDF. Lệnh `Documents.Open` trả về rỗng, không có lỗi. Không xuất được PDF nào.
- Đã dừng đúng tiến trình WINWORD do test khởi động (PID 17540 và 15624). Không còn tiến trình Word nào do test tạo ra.
- Để có ảnh, cần mở Word trong phiên console của HST4 qua `remote.py ui`. Việc này dùng màn hình của chủ máy, nên cần xin phép và giữ khóa console. Chưa làm.
- Ảnh song song: không có. Đường dẫn ảnh: không có.

## 6. Dọn dẹp

- Không cài phần mềm nào lên HST1, HST3, HST4, HST5. Không giữ khóa console (`C:\hst-test\console-lock.txt`), không có khóa nào do test tạo.
- HST4: đã xóa `C:\hst-test\omml-compat` (chỉ thư mục của test). Không còn tiến trình soffice hay WINWORD do test.
- HST5: đã dừng các tiến trình soffice và python do test khởi động. Còn lại `D:\hst-test\omml-compat\` gồm bản giải nén HST 1.0.3 (khoảng 738 MB), thư mục `out\` và log `driver-log.txt`, để tái lập. Có thể xóa khi cần.
- Trên Linux: `/data/hst-agents/omml-compat/` gồm `control/`, `tests/in/`, `tests/out/`, `scripts/` (build_exam.py, hst_driver.py, cli-roundtrip.ps1, inspect_docx.py).
- Không ghi email, tài khoản hay mật khẩu vào báo cáo hay log.

## 7. Khuyến nghị

Trả lời câu hỏi chính: **không xác định (unknown).** Lý do:

1. Không có bằng chứng nào cho thấy công cụ trộn đề của giáo viên đọc hay giữ OMML. Nguồn công khai chỉ cho thấy McMIX và Easy Mixer (theo tài liệu cũ) chỉ đọc .doc, nên file .docx có công thức OMML có thể là rủi ro. Đây là giả thuyết, chưa kiểm chứng.
2. Phía HST đã hoạt động đúng: công thức mới và công thức chuyển ra OMML hợp lệ, công thức chưa chuyển vẫn là MathType OLE. HST 1.0.3 không cần ghi MathType thật nếu không có công cụ nào yêu cầu MathType.

Để có câu trả lời "có" hoặc "không", cần:

- Xác định 2–3 công cụ mà giáo viên thật sự dùng (hỏi trực tiếp giáo viên hoặc tổ bộ môn, không cần dữ liệu cá nhân). Với mỗi công cụ, chạy bản chính thức trên HST5 hoặc HST3, nhập `exam-new-equation.docx` và `exam-mathtype-converted.docx`, trộn, kiểm tra công thức còn đúng hay không.
- Chủ dự án quyết định có cho phép đăng ký bản dùng thử MathType và bằng email nào, để kiểm tra (a) và (b). Nếu không, phương án này bị bỏ qua.
- Điều tra lỗi treo khi lưu đối tượng MathType bằng UNO trước khi dùng UNO cho các kiểm thử tiếp theo.

Đề xuất trước mắt: không quyết định ghi MathType thật trong 1.0.3 chỉ dựa trên báo cáo này.

## Trạng thái

Status: DONE_WITH_CONCERNS
Summary: Đã kiểm chứng HST 1.0.3 ghi OMML đúng (6/6) và giữ nguyên MathType chưa chuyển (14/14, nhị phân giống hệt). Chưa kiểm được phần mềm trộn đề nào, chưa có MathType trial, chưa có ảnh Word. Câu hỏi chính chưa trả lời được.
Concerns/Blockers:
- Bước 3: không xác minh được trang tải chính thức, miễn phí, không cần tài khoản cho McMIX, TestPro, Lino.
- Bước 4: Wiris yêu cầu email. Chưa đăng ký. Cần chủ dự án xác nhận trực tiếp nếu muốn dùng email của chủ dự án (một form, không dùng ở chỗ khác).
- Bước 5: Word COM không mở được file trong phiên SSH trên HST4. Cần phiên console và xin phép.
- Lưu bằng UNO bị treo với tệp có MathType; dòng lệnh thì ổn. Chưa điều tra nguyên nhân.
- Thông điệp S0: S0 không nhận được tin nhắn. Đã gửi cho main.

## Câu hỏi còn mở

1. Giáo viên dùng công cụ trộn đề nào? Cần danh sách thật từ tổ bộ môn hoặc chủ dự án.
2. Chủ dự án có cho phép dùng email của chủ dự án cho form trial MathType không? Nếu có, xác nhận trực tiếp với người thực hiện.
3. Có cho phép mở Word trong phiên console của HST4 để chụp ảnh so sánh không?
4. Lỗi treo khi lưu MathType bằng UNO có phải lỗi sản phẩm không? Cần ai điều tra?
5. Có xóa bản giải nén HST 1.0.3 trên HST5 (khoảng 738 MB) sau khi báo cáo được duyệt không?
