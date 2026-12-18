# 1.0.6: đổi nhãn ghi/hiện thay đổi và ghi chú phát hành nháp

Status: DONE_WITH_CONCERNS

Nhánh `feat/106-labels-notes` (từ `origin/tmp/trial-106` e26845a8), đã đẩy, chưa gộp: `2a33eb3b` (nhãn), `35d594e5` (ghi chú). Không build, không dùng máy Windows, không đổi VERSION hay trang web. Worktree đã xóa.

## Nhãn

| Chỗ | Cũ | Mới |
|---|---|---|
| Lệnh `.uno:TraceChangeMode` của Sheets | Theo dõi thay đổi | Ghi lại thay đổi (phím G) |
| Nút ribbon Xem lại của Sheets | Theo dõi thay đổi | Ghi lại thay đổi |
| Writer, menu Xem (`.uno:ViewTrackChanges`) | Hiện thay đổi được theo dõi | Hiện thay đổi (phím Y, không trùng) |

- Tên cũ là từ khóa Tìm tính năng cho cả hai lệnh. Cập nhật test, `docs/L10N_GLOSSARY.md`, trợ giúp `giao-dien.html`, `ribbon-v3.json`.
- Giữ nguyên "Theo dõi thay đổi" vì là tên nhóm, không phải nhãn lệnh: tên nhóm ribbon Xem lại (Writer và Sheets) và trình đơn con Chỉnh sửa ▸ Theo dõi thay đổi.

## Ghi chú phát hành

`docs/releases/v1.0.6.md`, theo mẫu v1.0.5. Bản nháp Sheets PDF đã gộp vào và xóa. 25 dòng chứa `CHỜ KIỂM` (gồm chú thích đầu tệp). Phải xóa nhãn và chú thích ẩn trước khi phát hành.

- Không gắn nhãn: in nhanh hơn trên Windows (đã đo trên HST3), biểu mẫu BHXH (đã kiểm dữ liệu bằng bản 1.0.5), dòng trợ giúp phím MacBook.
- Gắn nhãn: hai mục macOS (toàn màn hình, thanh tiêu đề Start Center; hai nhánh này chưa nằm trong `tmp/trial-106`) và các mục C++ hay nhãn chưa thấy trên bản dựng.
- "Hạn chế đã biết": lỗi 1.0.5 mà 1.0.6 sửa được chuyển thành chú thích ẩn, để thêm lại nếu mục tương ứng không đạt.

## Kiểm tra

- `unittest discover` tests/unit: 3651 test, OK, 21 bỏ qua.
- `check-doc-links.py`: đạt. `check-access-keys.py --strict` (snapshot): 0 lỗi strict; hộp thoại không kiểm (cần cây nguồn).
- `check-authored-lines.py`: 2 lỗi quá 199 dòng ở `ribbon_v3_tree_check.py` và `official.py`, nhánh này không sửa hai tệp đó.

## Còn hở và câu hỏi

- Chưa thấy nhãn mới trên bản dựng. Cần xem khi có rc: nút Sheets ở ribbon, menu Xem của Writer, Alt+Q.
- Alt+Q trong Writer có thể liệt kê hai mục cùng tên "Hiện thay đổi" (lệnh của menu Xem và lệnh của ribbon). Chưa kiểm được vì không build. Có chấp nhận không?
- Số đo in trong ghi chú ("67 giây còn khoảng 20 giây" trên máy thử) có công bố không, hay chỉ ghi "nhanh hơn rõ rệt"?
