[Báo cáo điều tra RAM của Codex](/home/office/plans/261119-0015-ram-gap-investigation/report-codex.md)

**Ưu tiên sửa bộ nhập bảng chuỗi XLSX.** Trên Linux, với cùng nội dung ketoan-50, đổi sang cách lưu chuỗi trực tiếp trong ô làm RSS sau mở giảm từ **852,7 xuống 677,7 MB**. HST xuất hai bản CSV giống nhau từng byte. Phép đo cho thấy bộ nhập đã giải phóng đối tượng tạm, nhưng allocator vẫn giữ nhiều trang nhớ.

Đối chứng viết hoa toàn bộ văn bản giảm thêm chi phí tạo và lập chỉ mục bản chữ hoa. Khi phối hợp hai đối chứng, RSS còn **523,4 MB**. Đây là kết quả trên tệp thử nghiệm Linux. Mức tiết kiệm của bản vá trên Windows vẫn cần đo.

Trên HST4, bốn bản vá hiện có đã giảm đỉnh RAM khi lưu từ **2,52 xuống 1,90 GB**, còn RAM sau mở là **823 MB**, so với **822 MB** ở bản gốc. Báo cáo cũng phân tích Writer trên tài liệu **977 trang**. Hai mốc còn thiếu là RAM khi mở sheet trống trên HST4 và RAM của Word trên cùng DOCX.

Status: DONE_WITH_CONCERNS