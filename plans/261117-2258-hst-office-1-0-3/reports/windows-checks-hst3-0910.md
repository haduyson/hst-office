# Kiểm tra trên Windows HST3, HST Office 1.0.3 (win-checks-0910)

Ngày 2026-11-21, giờ Asia/Saigon. Máy: HST3 (192.168.1.123) duy nhất. HST1, HST4 và HST5 không được chạm.

## Kết quả ngắn

- **Trạng thái: BLOCKED (dừng một phần).** Mục 1 đạt ở 100 %. Mục 2 có một ảnh base đạt. Mục 3 đến mục 7 chưa chạy.
- Lượt chạy mục 2 tiếp theo bị từ chối vì người dùng console `kiemtra` đang hoạt động (nhàn rỗi 43 giây). Theo quy tắc máy, tôi dừng, nhả khóa lúc 09:49 và không chạy tiếp.
- Theo chỉ đạo của S0 (điều phối viên), bỏ ảnh 200 % của mục 1 vì ảnh 100 % đã đủ bằng chứng cho đường viền.
- Đã dọn dẹp: `D:\hst-test\wc` đã xóa, khóa `C:\hst-test\console-lock.txt` đã nhả, không còn tác vụ `hst-test-ui-*`, không còn tiến trình soffice nào của tôi. D: còn 49.4 GB trống.

## Ghi chú về phiên bản đã kiểm tra

| Nhãn | Thư mục trên HST3 | Gói MSI (SHA-256 đầu) | Commit trong build-info |
|---|---|---|---|
| base (rc/1.0.3) | `D:\hst-test\wc\base` | `d0849407...` (q261120-093429-a902) | b1b9442 |
| b02 | `D:\hst-test\wc\b02` | `d91dbf0d...` (q261121-071801-8349) | 951f526c |
| b03 | `D:\hst-test\wc\b03` | `39a8a4fe...` (q261121-080951-a579) | 40bc7b55 |

Ba gói đã được kiểm tra SHA256SUMS và đều đạt. Đã chạy `msiexec /a` (không cài đặt) cho cả ba, cả ba đều có `program\soffice.exe`.

## Mục 1: đường viền MathType (base so với b02)

- **100 %, s002.docx trang 7: PASS.** Bản base có khung xám quanh các công thức (ví dụ `y = x³ − 9x + 2`, khoảng `[0; 4]`). Bản b02 không còn khung. Bảng biến thiên và hình đồ thị vẫn hiện đủ ở cả hai.
- **100 %, s035.doc trang 15 và 16: PASS.** Bản base có khung xám quanh công thức. Bản b02 không còn khung. Hình ABCD và các công thức vẫn hiện đủ.
- Ảnh so sánh: `/data/hst-agents/win-checks-0910/item1-truoc-sau.png` (hàng trên s002 trang 7, hàng dưới s035 trang 16; trái là base, phải là b02).
- Ảnh gốc: `/data/hst-agents/win-checks-0910/pull/item1/` (`s002p6/p7/p8`, `s035p2/p3/p15/p16`, mỗi bản một bộ).
- **200 %: không chụp (theo chỉ đạo của S0).** Ghi chú kỹ thuật: thử mở hộp thoại Thu phóng qua tab Xem ▸ Thu phóng và chọn Tùy chỉnh được (ảnh `pull/item1-200/zoomdlg-base-100-light-1.png`). Lần chạy đầu sau đó bị treo khi mở s002.docx (xem mục Vấn đề về treo).
- **Treo khi mở s002 trên b02: không tái hiện.** Ba lần mở s002 hoặc s035 trên b02 (lúc 09:18, 09:23 và 09:27) đều xong trong khoảng 12 đến 14 giây, không có tiến trình nào khác đang chạy.

## Mục 2: biểu tượng Xóa định dạng

- **base, sáng, 100 %: PASS (bằng chứng base).** Nút Xóa định dạng nằm trên ribbon Trang đầu, vị trí khoảng (301,79). Ảnh: `/data/hst-agents/win-checks-0910/pull/item2/ribbon-base-100-light-1.png`. Menu chuột phải có mục "Xóa định dạng Ctrl+Space", ảnh `pull/item2/menu-base-100-light-2.png`.
- Chưa có ảnh b02 để so sánh. Chưa chạy: base tối, và cả hai bản ở 150 %.
- Chưa xác nhận được bằng ảnh rằng cục tẩy đã trắng; ảnh ribbon ở 100 % không phóng đủ lớn để thấy màu. Cần cắt phóng lớn khi chạy lại.

## Mục 3 đến mục 7: chưa chạy

Lý do: lượt mục 2 thứ hai bị từ chối vì console đang có người dùng. Các mục 3 (TeX, b02), 4 (Ctrl+Alt+Q, b03), 5 (bố cục Việt và Đức, b03), 6 (căn ảnh, b03) và 7 (hộp thoại NĐ30, b03) chưa có bằng chứng nào.

## Vấn đề về treo khi mở tài liệu (cần xem)

- Lượt chạy mục 1 lúc 09:31 kết thúc không sạch: hộp thoại Thu phóng còn mở khi dừng, nên tôi phải diệt tiến trình soffice. Tệp khóa tài liệu `.~lock.s002.docx#` còn lại.
- Lượt kế tiếp (09:33, cùng profile base) treo ngay ở bước `open`. Đã xóa tệp khóa và diệt tiến trình, nhưng lượt thứ hai (09:39) vẫn treo cùng chỗ, và tệp khóa được tạo lại ngay khi mở. Ảnh chẩn đoán cho thấy cửa sổ HST bị đen (canvas không vẽ): `/data/hst-agents/win-checks-0910/pull/diag/hang-diag-3.png`.
- Không có procdump trên HST3. Không chụp được dump tiến trình. Chỉ có danh sách tiến trình và ảnh cửa sổ.
- Khi dùng **profile mới** và bản sao tài liệu mới (mục 2, base sáng 100 %, lúc 09:47), mở s002 chạy sạch trong khoảng 11 giây. Vì vậy chưa đủ bằng chứng để coi đây là lỗi sản phẩm. Giả thuyết hợp lý hơn là profile hoặc khóa tài liệu còn sót sau lần dừng cưỡng bức. Chưa kiểm chứng riêng được điều này.
- Theo yêu cầu của S0, nếu mở tài liệu treo với profile mới và không có gì khác đang chạy thì mới cần dump. Điều kiện đó không xảy ra, nên không có dump nào.

## Các điểm không đúng quy trình (phải báo)

1. **Một lần nối lệnh bằng `&&`:** lệnh đẩy tệp fg-guard.ps1 và lệnh chạy console được nối bằng `&&` (09:14). Bước đẩy không phải lượt console, nên không gây hại, nhưng vi phạm quy tắc.
2. **Lượt 09:29 chạy khi máy vừa có người dùng:** chỉ số nhàn rỗi là 82 giây sau khi script chờ 30 giây. Script đã tự chờ thay vì dừng. Từ lượt 09:31 trở đi tôi đặt chờ bằng 0 để dừng ngay khi máy bận.
3. **Dừng cưỡng bức tiến trình của mình ở 09:31, 09:46 và 09:49:** đã xác minh các tiến trình đó có đường dẫn `D:\hst-test\wc\` trước khi diệt.
4. **Bộ công cụ đã chỉnh:** kit của batch-02 ghi chú "HST5 only" và đường dẫn `D:\hst-test\batch02`. Tôi tạo bản sao cục bộ `/data/hst-agents/win-checks-0910/kit/` và đổi đường dẫn sang `D:\hst-test\wc`. Chỉ đổi đường dẫn và danh sách build; logic không đổi.

## Ngoài phạm vi và các điểm đã làm đúng

- Không cài đặt gói nào. Không chạm USB token, máy in, HST1, HST4 hay HST5.
- Không có tác vụ `hst-test-ui-*` nào còn sót (kiểm tra lúc 09:44 và cuối phiên).
- Thanh thông báo "Tài liệu có 146 công thức MathType..." (s002) và "79 công thức" (s035) xuất hiện ở cả hai bản. Đây là câu hỏi mở từ báo cáo trước; ảnh cho thấy nó có ở base và b02 như nhau.
- Mỗi ảnh có một vùng đen ở góc dưới bên phải (khoảng 1520 đến 1920 px, từ 730 px trở xuống). Vùng này không nằm trong phần cắt của mục 1 và không do cửa sổ khác chồng lên (`masked_fraction` bằng 0). Nguyên nhân chưa rõ.
- Các ảnh chụp trong lượt base có banner quảng cáo eChatbot/AIOS đang chuyển; không liên quan kết quả.

## Câu hỏi còn mở

- Có cần chủ máy HST3 xác nhận khi nào người dùng `kiemtra` rời máy để tiếp tục mục 2 đến 7?
- Lỗi treo khi mở tài liệu sau lần dừng cưỡng bức có phải là lỗi sản phẩm không? Cần một lượt có chủ đích: mở tài liệu, dừng cưỡng bức khi hộp thoại đang mở, rồi mở lại trên cùng profile, và chụp dump nếu treo (cần procdump hoặc comsvcs MiniDump).
- Lượt treo trong báo cáo batch-02 (HST5) có thể cùng nguyên nhân với lỗi này. Chưa kiểm chứng được.
- Cần biết "Classic theme" trong yêu cầu mục 2 có phải là chủ đề biểu tượng `hst_classic` mặc định (đúng với `clear-formatting-icon.md`) và sáng/tối được chọn qua ApplicationAppearance hay không. Ảnh base sáng đã xác nhận theme mặc định, nhưng chưa xác nhận bằng cách đọc cấu hình.

Status: BLOCKED
Summary: Mục 1 đạt ở 100 % trên hai mẫu (base có khung, b02 không còn khung). Mục 2 có một ảnh base đạt. Mục 3 đến 7 chưa chạy vì console có người dùng. Đã dọn dẹp và nhả khóa.
Concerns: Lỗi treo khi mở tài liệu sau lần dừng cưỡng bức chưa rõ nguyên nhân và chưa có dump. Có ba điểm không đúng quy trình (mục trên). Cần xác nhận của chủ máy trước khi chạy tiếp.
