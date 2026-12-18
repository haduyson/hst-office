# Kiểm tra ảnh trước/sau Linux, batch-02 (HST Office 1.0.3), 21/11/2026

Status: DONE_WITH_CONCERNS
Summary: Mục 1 (Xóa định dạng) và mục 2 (Chuyển TeX ⇄ công thức) đạt. Mục 3 đạt ở phần Ctrl+Alt+Q, nhưng tooltip "Công thức mới (Ctrl+Alt+Q)" chưa chụp được vì tooltip không hiện trên màn hình Xvfb này, kể cả với nút đã có sẵn như Đậm.
Concerns/Blockers: xem mục cuối.

## Gói thử

| Vai trò | Nguồn | Job | Ghi chú |
|---|---|---|---|
| Trước | rc/1.0.3 @ffc9628bfd, gói .deb | q261119-190048-5812 | Job rc/1.0.3 Linux mới nhất có trạng thái done. SHA-256 của .deb khớp SHA256SUMS của job. |
| Sau | build/batch-02 @951f526c0c, gói .deb | q261121-074515-2780 | Gói đã ghim theo `build-queue.sh status` |

Cách chạy: hai gói được giải nén bằng `dpkg-deb -x` vào thư mục riêng, không cài đặt. Mỗi lần chạy có một hồ sơ mới. Màn hình riêng là Xvfb `:471`, 3840x2400, 96 dpi, VCL gtk3. Theme sáng là `GTK_THEME=Adwaita`, theme tối là `Adwaita:dark`. Tỷ lệ 200 % dùng `GDK_SCALE=2`. Hộp thoại chào và kiểm tra cập nhật được tắt bằng cấu hình hồ sơ. Biểu tượng trình đơn được bật (`/org.openoffice.Office.Common/View/Menu`, `ShowIconsInMenues=true`, `IsSystemIconsInMenus=false`) cho cả hai gói. Không có cửa sổ ngoài nào nằm trên màn hình này.

Sau khi xong, Xvfb đã được dừng, không còn soffice nào của batch-02 đang chạy, và đã xóa thư mục giải nén cùng hồ sơ chạy. Ảnh chụp, ảnh ghép, nhật ký và script được giữ lại.

## Mục 1: Biểu tượng "Xóa định dạng"

- Ảnh: `/data/hst-agents/batch-02-linux/clear-formatting-truoc-sau.png`
- Kết quả: **PASS** cho ribbon (thẻ Trang đầu) và menu chuột phải, ở sáng và tối, 100 % và 200 %.
- Trước (rc/1.0.3): cục tẩy đỏ ở cả bốn trường hợp.
- Sau (batch-02): cục tẩy trắng ở cả bốn trường hợp, khớp với mô tả trong `clear-formatting-icon.md`.
- Không kiểm được: thanh công cụ. Nút `.uno:ResetAttributes` trong `standardbar.xml` có `toolbar:visible="false"`, và giao diện ribbon không hiện thanh Standard. Chưa bật thanh này để chụp, nên mục "thanh công cụ" chưa được xác nhận.

## Mục 2: Chuyển TeX ⇄ công thức (Writer 100 %)

- Ảnh: `/data/hst-agents/batch-02-linux/tex-toggle-truoc-sau.png`
- Kết quả: **PASS**.
- Sau (batch-02): chọn toàn văn bản, Alt+\ tạo 4 công thức (UNO đếm được 0 → 4). Ngăn xếp hoàn tác có đúng một mục "Chuyển TeX ⇄ công thức". Một Ctrl+Z trả lại văn bản gốc, UNO xác nhận số đối tượng về 0. Nút "Chuyển TeX ⇄ công thức" hiện ở thẻ Chèn.
- Trước (rc/1.0.3): Alt+\ không làm gì (4 đối tượng → 0, văn bản không đổi), không có nút TeX.
- Ghi chú về thao tác: hộp thoại "Đã chuyển 4 công thức LaTeX thành công thức (Hoàn tác: Ctrl+Z)" xuất hiện khoảng 2 giây sau khi bấm Alt+\. Đây là hộp thoại modal, phải bấm Enter để đóng. Khi hộp thoại còn mở, Ctrl+Z không tác động vào tài liệu. Lần đầu chạy, Ctrl+Z không hoạt động vì script không đóng hộp thoại này; sau khi sửa, Ctrl+Z hoạt động. Thử nghiệm đối chứng (gõ "xyzabc" rồi Ctrl+Z trên gói sau) xác nhận Ctrl+Z hoạt động bình thường khi không có hộp thoại.

## Mục 3: Tooltip nút công thức và Ctrl+Alt+Q

- Ảnh: `/data/hst-agents/batch-02-linux/ribbon-tooltip-truoc-sau.png` (hàng 1 là hover, hàng 2 là Ctrl+Alt+Q)
- Ctrl+Alt+Q: **PASS**. Sau (batch-02) mở một công thức mới, UNO đếm 0 → 1 đối tượng, và bộ soạn công thức hiện. Trước (rc/1.0.3) không có gì xảy ra (0 → 0).
- Tooltip "Công thức mới (Ctrl+Alt+Q)": **CHƯA CHỤP ĐƯỢC**.
  - Nút công thức được làm nổi khi rê chuột (đã thử ba kiểu di chuyển: rê trực tiếp, rê theo từng bước trong nút, và tiếp cận từ ngoài cửa sổ rồi đợi 10 giây).
  - Không có tooltip nào hiện, kể cả khi rê qua nút Đậm trên thẻ Trang đầu. Vì vậy đây có vẻ là giới hạn của môi trường chụp (Xvfb không có trình quản lý cửa sổ), chưa phải lỗi của nút.
  - Kiểm tra chuỗi tĩnh bằng cách tìm "Công thức mới" và "Công thức toán" trong .mo và .xcd của hai gói không cho kết quả, nên không kết luận được gì từ đó.
  - Ảnh trước/sau của hover vẫn cho thấy nút công thức ở trước là "Công thức toán" và ở sau là "Công thức mới" (đọc được từ nhãn trên ribbon).

## Nhật ký chạy

- Mục 1: 8 lần chạy (2 gói × sáng/tối × 100/200 %). Sau khi sửa cấu hình biểu tượng trình đơn và chạy lại 200 % trên màn hình lớn hơn, cả 8 lần đều chụp được.
- Mục 2: 2 lần chạy chính thức (before, after), cộng vài lần chẩn đoán cho Ctrl+Z.
- Mục 3: 2 lần chạy chính thức, cộng 3 lần thử tooltip.

## Vấn đề và rủi ro

1. Tooltip mục 3 chưa được chụp. Cần chụp trên một phiên desktop có trình quản lý cửa sổ, hoặc trên máy Windows HST, để xác nhận chuỗi "Công thức mới (Ctrl+Alt+Q)".
2. Thanh công cụ của mục 1 chưa được chụp.
3. Độ phân giải không đồng nhất trong mục 1: ảnh 100 % được chụp trên màn hình 1920x1200 (96 dpi), còn ảnh 200 % được chụp trên màn hình 3840x2400 không cố định dpi (khoảng 100 dpi). Hai gói dùng cùng điều kiện nên so sánh trước/sau vẫn hợp lệ, nhưng tỷ lệ tuyệt đối giữa 100 % và 200 % lệch khoảng 4 %.
4. Hộp thoại kết quả chuyển TeX là modal và chặn bàn phím đến khi bấm Enter. Đây có thể là hành vi có chủ đích của HST, nhưng người dùng sẽ gặp khi Ctrl+Z ngay sau khi chuyển.
5. Thẻ Chèn ở ảnh cuối của mục 2 có thể không hoàn toàn khớp với ảnh trước/sau vì hai ảnh được chụp trên cùng cửa sổ 3726x2301 của lần chạy sau khi sửa cấu hình. Vị trí nút đã được đối chiếu lại trên ảnh cắt, nên không ảnh hưởng đến kết quả.

## Câu hỏi chưa giải quyết

- Có cần chụp tooltip trên phiên desktop có trình quản lý cửa sổ hoặc trên Windows không? Trên Xvfb trần, tooltip ribbon không hiện.
- Có cần chụp thanh công cụ chuẩn của mục 1 không? Nút này ẩn trong giao diện ribbon mặc định.
- Hộp thoại kết quả chuyển TeX có phải là hành vi cần giữ không? Nếu không, Ctrl+Z ngay sau Alt+\ sẽ bị chặn cho đến khi bấm Enter.

## Tệp

- `/data/hst-agents/batch-02-linux/clear-formatting-truoc-sau.png`
- `/data/hst-agents/batch-02-linux/tex-toggle-truoc-sau.png`
- `/data/hst-agents/batch-02-linux/ribbon-tooltip-truoc-sau.png`
- Ảnh gốc: `/data/hst-agents/batch-02-linux/shots/`
- Nhật ký bằng chứng (JSON Lines): `/data/hst-agents/batch-02-linux/work/evidence.jsonl`
- Script: `/data/hst-agents/batch-02-linux/work/` (`gui_common.py`, `item1_clear_formatting.py`, `item2_tex_toggle.py`, `item3_formula_tooltip.py`, các script chẩn đoán)
