# Ghi chú hình mẫu thanh công cụ HST Sheets

Tệp: `hinh-mau-sheets.html` (khoảng 2,0 MB, tự chứa; chỉ tải Google Fonts). Ngày 15/11/2026, giờ Asia/Saigon.
Phạm vi: chỉ HST Sheets. Ban đầu giao cả ba ứng dụng; điều phối đã đổi phạm vi giữa chừng, Slides và Draw nay do hai tác tử khác làm.

## Nguồn dữ liệu
- **Thẻ, nhóm, lệnh:** `sc/uiconfig/scalc/ui/notebookbar.ui` của bản đã áp toàn bộ bản vá trên `rc/1.0.2-batch5`, đọc tại `/data/hst-agents/integrator-102/fresh`, chỉ đọc. Lệnh của các nút có menu mà tệp .ui không ghi (trong các nhóm Ô và Chỉnh sửa) được lấy từ ảnh chụp thật.
- **Tên nhóm tiếng Việt:** `data/ribbon/office-parity.json` (trường `hst_group`) và ảnh chụp `homefit035/home-fit-calc-*.png`, `shots-after/calc-*`.
- **Tên lệnh HST:** `extensions/hst-vietnamese-tools/Addons.xcu`. Tên các lệnh khác lấy theo ảnh chụp; chỗ nào ảnh không có thì dùng cách gọi của hình mẫu Writer.
- **Hàng lệnh nhanh (Ctrl+F1):** thẻ Trang đầu lấy đúng theo `data/ribbon/quick-rows.json` (calc pmhbHome). Thẻ Chèn dùng hàng tự soạn theo cùng dạng. Các thẻ khác lấy lệnh chính của từng nhóm.
- **Phím tắt trong tooltip:** chỉ lấy từ `data/ribbon/shortcuts-office-parity.json`, những dòng `status` là match hoặc changed. Dòng deviation không hiện. Không có phím tắt nào tự đặt ra.
- **Câu mô tả trong tooltip:** `data/ribbon/tooltip-descriptions.json`.
- **Thứ tự thu gọn gốc để so sánh:** `data/ribbon/scaling-ladders.json`.
- **Biểu tượng:** dùng lại đúng các biểu tượng hình mẫu Writer đã nhúng; phần còn lại lấy từ Colibre SVG (`/data/hst-upstream/libreoffice/icon-themes/colibre_svg`, theo `links.txt`); lệnh nào Colibre không có thì dùng biểu tượng HST (`icon-themes-src/hst/glyphs`).
- **Tên kiểu ô:** `sc/messages.po` tiếng Việt (STR_STYLENAME_*).
- **Quy luật:** `spec-mockup.html`. CSS và khung trang được chép nguyên văn; phần khác nhau ghi trong `engine-notes.md`.

## Kết quả (Chromium headless, 96 DPI)
| Thẻ | 1366 | 1485 | 1920 |
|---|---|---|---|
| Trang đầu | Kiểu ô ở mức C (là nhóm thư viện duy nhất), dùng 97,7 % | Không nhóm nào C, Kiểu ô còn 3 ô, 97,7 % | Không nhóm nào C, 99,1 % |
| Chèn | Tất cả ở mức L, 99,3 % | Tất cả ở mức L | Tất cả ở mức L |
| Các thẻ khác | Không nhóm nào ở mức C ở cả ba bề ngang | | |

Không lỗi JS. Không nhóm nào tràn sang banner. Chữ tiếng Việt hiển thị đúng dấu. Đã thử giao diện sáng và tối, chế độ thu gọn, thanh công cụ nổi và tooltip.
Bản dựng hiện tại ở 1366 px thu 4 nhóm của Trang đầu (ảnh "trước" có trong trang).

## Các chỗ sắp xếp lại và lý do (trang cũng ghi lại các ý này)
1. **Tách "Kiểu ô" thành nhóm thư viện riêng**, ô 96 px, hiện 6/4/3 ô. Nhóm "Kiểu" giữ Định dạng có điều kiện và Định dạng bảng. Ở 1366 px buộc phải thu một nhóm: khi thư viện còn 3 ô và mọi nhóm khác đã ở mức S, các nhóm vẫn cần 1149 px mà chỉ có 1066 px. Tách ra thì nhóm bị thu chỉ là thư viện, đúng quyết định ngày 15/11.
2. **Sao chép định dạng chuyển từ Phông chữ sang Bảng tạm** (giống Writer). Dán đặc biệt nằm trong menu ▾ của Dán.
3. **Phông chữ chỉ có hai mức L và C**, gồm 2 hàng như Writer. Thêm Xóa định dạng, Viền, Màu tô.
4. **Căn chỉnh:** ở mức L có nhãn "Ngắt dòng" và "Gộp và căn giữa"; ở mức S là lưới 3 hàng. Hai nút hướng chữ phải sang trái và trái sang phải không đặt trên mặt nhóm.
5. **Số:** ô "Chung" 128 px nằm ở hàng riêng. Định dạng tiền VND (HST) đứng đầu hàng nút.
6. **Thứ tự thu gọn Trang đầu:** Kiểu ô M, Kiểu ô S, Bảng tạm S, Căn chỉnh S, Ô M, Số S, Kiểu S, Ô S, Chỉnh sửa S, rồi Kiểu ô C, sau đó các nhóm khác; Phông chữ thu sau cùng. Thứ tự gốc của sản phẩm thu Chỉnh sửa và Ô trước nên các lệnh có tên mất chữ sớm.
7. **Trả lại chỗ thừa sau khi thu gọn**, giống bước refill của sản phẩm, để các nhóm dùng ≥ 95 % chỗ.
8. **Chừa 20 px cho nút ˄**, để tên nhóm cuối không bị nút đè lên.
9. **Thẻ Phần mở rộng:** Addons.xcu không quy định lệnh nào vào nhóm nào. Tôi xếp như sau: Văn bản (Bỏ dấu, Tách họ tên, Sắp xếp theo tên), Định dạng Việt Nam (Định dạng tiền VND, dd/mm/yyyy, Định dạng phần trăm), Dữ liệu (Nhập CSV, Xóa dòng trống), Tiện ích tiếng Việt (Đọc số thành chữ, Chuyển TCVN3/VNI), HASON TECH, Phần mở rộng, Nhà phát triển.

## Câu hỏi cho chủ sở hữu
1. Ở 1366 px, thư viện Kiểu ô phải thu. Chủ sở hữu có duyệt việc tách "Kiểu ô" khỏi nhóm "Kiểu" như mục 1 không? Nếu không tách, nhóm bị thu sẽ là cả nhóm Kiểu, kéo theo Định dạng có điều kiện.
2. Ở 1920 px, Bảng tạm, Căn chỉnh và Số chỉ còn biểu tượng để Kiểu ô vẫn hiện 3 ô. Hay chủ sở hữu muốn ở 1920 px giữ chữ cho Cắt, Sao chép, Sao chép định dạng và thu Kiểu ô thay vào đó?
3. Tên kiểu ô "Tệ" và "Trung lập" (bản dịch gốc) có cần đổi thành "Xấu" và "Trung tính" không?
4. Bỏ hai nút hướng chữ phải sang trái và trái sang phải khỏi nhóm Căn chỉnh: có đồng ý không?
5. Cách xếp các lệnh HST vào nhóm trong thẻ Phần mở rộng (mục 9): có đúng ý không?
6. Thứ tự thu gọn mới khác `scaling-ladders.json` của sản phẩm. Nếu duyệt, đội sản phẩm cần sửa tệp này cho khớp.
