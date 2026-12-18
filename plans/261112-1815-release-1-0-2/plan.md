---
title: "Phát hành 1.0.2: việc cần làm lúc phát hành"
status: collecting
---

# Việc cần làm khi phát hành 1.0.2

- Đổi tệp VERSION và release.json lên 1.0.2. Bản thử nghiệm 24696ac vẫn ghi 1.0.1 (ProductVersion 1.0.1.10000).
- Website: áp dụng `website-doctien-help.patch` (trang huong-dan/tien-ich-tieng-viet: DOCTIEN mặc định chỉ đọc đến đồng) cùng lúc với bản phát hành. Trước đó giữ nguyên trang đang chạy.
- Ghi chú phát hành:
  - DOCTIEN và hộp thoại "đọc số tiền thành chữ" mặc định chỉ đọc đến "đồng". Ô `=DOCTIEN(A1)` cũ sẽ đọc tròn số đồng, làm tròn từ nửa đồng trở lên; muốn đọc xu thì ghi `=DOCTIEN(A1;"đồng";"xu")`.
  - Phiên bản trước và tự lưu khôi phục 3 phút; đếm lượt hiển thị banner.
- Thử lại trên HST4 trước khi phát hành:
  - Khôi phục, Xóa toàn bộ, hộp khôi phục sau khi tắt đột ngột, đếm banner;
  - lưu lại tệp không sửa gì thì không sinh bản trùng.

## Ghi chú nội bộ (KHÔNG đưa lên website office.hasontech.vn hay ghi chú phát hành công khai)
- Từ 1.0.2, HST Office không còn kèm bộ cầu nối .NET (CLI-UNO, cli_*.dll) dành cho lập trình viên. Lý do: bỏ bước ghi vào kho thư viện chung của Windows, nơi gây lỗi 1304 khi cài. Bộ cài nhẹ đi khoảng 2 MB. Chương trình C# điều khiển bộ office chỉ chạy được nếu máy có cài LibreOffice. Chủ dự án quyết định ngày 12/11/2026 20:0x.
