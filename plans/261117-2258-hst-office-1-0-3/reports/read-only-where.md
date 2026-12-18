# Chế độ chỉ đọc trong HST Office 1.0.3: bật/tắt ở đâu

Ngày 21/11/2026, giờ Asia/Saigon. Máy thử: HST5 (kiemtra), cài MSI 1.0.3 `q261121-174033-3b16` (sha256 c2fec310…af72, commit 864eb920), đã trả về 1.0.2.10000 lúc 23:37. Ảnh và `index.txt`: `/data/hst-agents/read-only-103/`.

## Kết luận

- **Không có lệnh bật/tắt "chế độ chỉ đọc" riêng trong ribbon, menu hay tab nào của Writer.** Đã duyệt Trang đầu, Xem lại, Xem, Tệp tin > Thông tin và menu ba gạch. Phím Ctrl+Shift+M không có tác dụng nhìn thấy được.
- **Vào chế độ chỉ đọc** chỉ có ba đường: tick "Chỉ đọc" trong hộp Mở tệp, đặt thuộc tính Read-only của Windows lên tệp, hoặc gặp tệp khoá cũ rồi chọn "Mở chỉ đọc".
- **Thoát chế độ chỉ đọc** (cho sửa) là nút "Chỉnh sửa tài liệu" trên thanh thông báo. Không có hộp hỏi nào.
- **Từ tài liệu đang sửa quay về chỉ đọc**: không tìm thấy lệnh trong giao diện. Chỉ kiểm được bằng cách tắt office rồi mở lại có tick "Chỉ đọc".

## Cách bật/tắt, theo từng đường

| # | Thao tác | Đường đi chính xác (nhãn đang hiện trên máy) | Kết quả | Ảnh |
|---|---|---|---|---|
| A1 | Bật: mở tệp có tick chỉ đọc | Ctrl+O (từ Writer, Sheets, Slides) > hộp "Open" (kiểu Windows) > tick ô **Chỉ đọc** ở góc dưới trái > chọn tệp > Open | Tiêu đề "ro-mau.docx (chỉ đọc) — HST Writer", thanh thông báo, Tự động lưu Tắt và mờ | 26, 29, 32, 33 |
| A2 | Bật: tệp có thuộc tính Read-only của Windows | Mở tệp bình thường | Tự chỉ đọc, cùng thanh thông báo như A1 | 07 |
| A3 | Bật: tệp có khoá cũ (.~lock) | Mở tệp > hộp "Tệp khóa bị hỏng" > nút **Mở chỉ đọc** | Tệp mở chỉ đọc (đã kiểm). Nút "Thông báo" và "Hủy" có trong hộp nhưng chưa bấm | 16, 17 |
| B1 | Tắt: sửa tệp đang chỉ đọc | Thanh thông báo "Tài liệu này được mở ở chế độ chỉ đọc." > nút **Chỉnh sửa tài liệu** (góc phải thanh) | Thanh biến mất, ribbon sáng lên, không có hộp hỏi. Đã gõ thử được | 07, 08 |
| B2 | Lưu tệp Read-only của Windows sau khi sửa | Ctrl+S | Mở hộp **Save As** của Windows, nhãn tiếng Anh. Đã bấm Cancel (Esc), tệp gốc không đổi (đã kiểm hash). Chưa thử nút Save | 10, 11 |
| C1 | Từ sửa về chỉ đọc | Không có lệnh. Đã thử Ctrl+Shift+M (không có tác dụng), tab Xem lại, Xem, menu ba gạch, Tệp tin > Thông tin | Chưa tìm được đường nào | 12, 13, 14, 15, 06 |

Lưu ý về A3: tệp khoá giả do chúng ta tạo có nội dung không đúng định dạng của HST, nên hộp báo "Tệp khóa bị hỏng", không phải hộp "Tài liệu đang được dùng" như báo cáo tham chiếu. Tệp khoá thật do HST tạo ra (mở rồi buộc đóng office) chỉ tạo ra hộp Khôi phục, chưa tới được hộp khoá thật. Xem mục chưa xác minh.

## Bảng tính và trình chiếu

- **Bảng tính (.xlsx)**: mở bình thường, không có chữ "chỉ đọc" trên tiêu đề, Tự động lưu Bật (ảnh 23-2). Tab **Xem lại** có nhóm **Bảo vệ** với **Bảo vệ trang tính** và **Bảo vệ sổ làm việc** (ảnh 24). Đây là bảo vệ bằng mật khẩu/khoá, không phải chỉ đọc. Dễ nhầm với "chỉ đọc", nên cần nhãn rõ hơn.
- **Trình chiếu (.pptx)**: mở bình thường (ảnh 25), Tự động lưu Bật. Ctrl+O cho hộp Open có ô Chỉ đọc giống Writer (ảnh 26). Chưa thử mở bản trình chiếu ở chế độ chỉ đọc hay bấm "Chỉnh sửa".

## Chỗ khó tìm, lệch so với Word, và đề xuất cho 1.0.4

1. **Không có chỗ nào để chuyển chế độ.** Word có chế độ đọc trong tab Xem. HST không có lệnh tương đương, người dùng chỉ thấy nút "Chỉnh sửa tài liệu" khi đã ở chế độ chỉ đọc. Cân nhắc thêm lệnh "Chế độ chỉ đọc"/"Chỉnh sửa" ở tab Xem hoặc Tệp tin > Thông tin.
2. **Tiêu đề không cập nhật sau khi bấm "Chỉnh sửa tài liệu".** Sau B1, tiêu đề cửa sổ và nhãn tab vẫn là "ro-thuoc-tinh.docx (chỉ đọc)" (ảnh 08, 12). Người dùng có thể nghĩ tài liệu vẫn chỉ đọc.
3. **Tự động lưu tắt và mờ ở tài liệu chỉ đọc, và vẫn tắt sau khi bấm Chỉnh sửa tài liệu** (ảnh 07, 08, 33). Người dùng có thể không biết vì sao không tự lưu. Chưa rõ tại sao vẫn có bản tự lưu, xem mục sau.
4. **Hộp Save As và Open của Windows dùng nhãn tiếng Anh** ("Save As", "File name", "Save as type", "Save", "Cancel", "Open") trong khi giao diện là tiếng Việt (ảnh 10, 26). Đây là lệch ngôn ngữ cần sửa cho bản Việt hoá.
5. **Hộp "Lưu vào Documents" có nút mặc định là Lưu.** Sau lần buộc đóng, hộp Khôi phục hỏi có giữ bản tự lưu thành tệp không, lưu vào `C:\Users\kiemtra\Documents`, với nút "Lưu" được chọn sẵn (ảnh 21). Nhấn Enter là chép file vào Documents. Nên đổi mặc định sang "Hủy" hoặc bỏ đường này.
6. **Hộp Khôi phục có "Loại bỏ tất cả" rồi hộp Xác nhận với nút mặc định "Không"** (ảnh 19). Hành vi này ổn, nhưng nhãn "Có/Không" cần nói rõ đang xoá gì.
7. **Hộp "Mở tài liệu văn phòng bằng HST Office?"** hiện ngay lần mở đầu sau khi cài 1.0.3 (ảnh 01), cùng hộp Mẹo. Đây là một phần của đợt set-as-default, không liên quan trực tiếp đến chỉ đọc, nhưng xuất hiện ngay lúc người dùng mở tài liệu đầu tiên.
8. **Bảng tính và trình chiếu không có hướng dẫn riêng** về chỉ đọc. Chưa kiểm chi tiết hai ứng dụng này.

## Tự động lưu và bản khôi phục (quan sát, chưa kết luận)

Sau khi gõ chữ Z vào `ro-thuoc-tinh.docx` lúc khoảng 22:47 và buộc đóng office, hộp Khôi phục liệt kê một bản tự lưu của tài liệu này lúc **22:56**, trong khi nút Tự động lưu đang Tắt. Nghĩa là tắt Tự động lưu không ngăn bản khôi phục được ghi. Cần xác minh thêm bằng lượt kiểm riêng trước khi nói rõ hành vi này.

## Trạng thái máy và dọn dẹp

- HST5: khoá console lấy và trả bốn lần (22:23–22:41, 22:42–22:57, 22:58–23:19, 23:22–23:34), rồi lần khôi phục 23:34–23:37. Lần cuối khoá đã trả, `FREE`.
- Cài 1.0.3 đè lên 1.0.2 (msiexec /qn): exit 0, soffice 1.0.3.10000.
- Khôi phục: gỡ 1.0.3 exit 0, cài lại 1.0.2 từ `HST-Office-1.0.2-restore.msi` (sha256 4D7992A1…17FB, lấy từ LocalPackage cũ `C:\WINDOWS\Installer\1200a65c.msi`) exit 0, đăng ký `HST Office 1.0.2 | 1.0.2.10000 | {31FFEB7C-E01E-4CBA-A3BF-ED3914199777}`, soffice 1.0.2.
- Hồ sơ `AppData\Roaming\HSTOffice` 253 tệp và `AppData\Local\HSTOffice` 3 tệp, khôi phục từ bản sao lúc 22:23.
- Hash thư mục `C:\Program Files\HSTOffice`: 5802 tệp trước và sau, 0 khác biệt, 0 tệp thừa.
- Documents: không có tệp mới trong ngày (đã kiểm sau khi khôi phục).
- Đã xoá thư mục làm việc `D:\hst-test\read-only-103` và `C:\hst-test\read-only-103`, các kịch bản của lượt này trong `C:\hst-test\ps` (chỉ xoá tệp có dòng đầu `# read-only-103`), và `C:\hst-test\realwin\profile-paths-222258.txt` do lệnh đọc trạng thái của chúng ta tạo. Không đụng tới tệp của người khác.
- Không dùng HST1, HST3, HST4. Không dùng mật khẩu, mọi kết nối bằng khoá SSH.
- Một lần đóng office bị buộc (`taskkill`) để tránh treo, khiến HST hiện hộp báo lỗi và hộp Khôi phục. Đã xử lý bằng Không và Loại bỏ tất cả, không gửi báo cáo lỗi nào.

## Chưa xác minh

1. Tệp khoá thật do HST tạo ra. Lần thử thứ hai và thứ ba bị hộp Khôi phục chen vào, chưa thấy hộp "Tài liệu đang được dùng" của bản thật.
2. Nút Save trong hộp Save As với tệp Read-only của Windows (có thể tạo bản sao hoặc ghi đè). Chưa thử vì không muốn ghi tệp thử của hệ thống.
3. Đường từ tài liệu đang sửa về chỉ đọc bằng thao tác Đóng trong giao diện, chưa thử.
4. Ý nghĩa của Ctrl+Shift+M trong HST: không thấy tác dụng nên chưa xác định.
5. Bảng tính và trình chiếu ở chế độ chỉ đọc (ô Chỉ đọc đã kiểm trên Writer, chưa kiểm trên Sheets/Slides), và hộp Bảo vệ trang tính (chưa mở).
6. Các trường hợp giao diện tối, 125%, tương phản cao, bật macro trên .xlsm.
7. Nguyên nhân bản tự lưu xuất hiện khi nút Tự động lưu đang Tắt (mục trên).

Status: DONE_WITH_CONCERNS. Đã trả máy về 1.0.2 và xác minh hash. Một số đường vào chế độ chỉ đọc đã chắc chắn, nhưng còn bốn câu hỏi mở ở trên.
