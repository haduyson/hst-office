# Báo cáo phase 13: đợt C, hộp thoại Slides/Draw và hình vẽ

Ngày 20/11 (giờ Sài Gòn). Người thực hiện: coat-p13 (Claude). Codex Sol (`gpt-6.2-sol`) sửa `.ui` qua 3 nhóm và 3 lượt sửa; tôi rà từng diff, đo, chụp ảnh và viết báo cáo.

Trạng thái: **xong kèm lưu ý**.
- Nhánh `feat/hst-ui-coat-dialogs-c` (worktree `/home/wt/coat-p13-dialogs-c`) dựa trên `feat/hst-ui-coat-dialog-spacing` @e6f6821f. Tôi đã gộp thêm bản sửa checker 0a9ac20b của phase 09/14.
- Nhánh có đúng một patch mới: `patches/libreoffice/hst-ui-coat-dialogs-c.patch`, cùng tệp ca chạy thật `tests/runtime/data/dialog-layout-c.json`.
- Nhánh build tạm `build/hst-ui-coat-dialogs-c` thêm hai dòng series (`hst-ui-coat-dialog-spacing.patch`, `hst-ui-coat-dialogs-c.patch`) sau `hst-ui-coat.patch`. Không bao giờ gộp nhánh này.
- Không sửa series, `.po`, override, `.suppr`; không đụng `rc/1.0.3` và `main`.

## Thay đổi

16 trong 24 tệp `.ui` sở hữu có thay đổi. Chỉ đổi bố cục: lề, khoảng cách, căn lề, chỗ đặt trong lưới, `width-chars`. Không có `.cxx` nào đổi.
- **Lề (quy tắc S0 20:00):**
  - Hộp thoại có thẻ giữ `border-width` 6.
  - Gốc mỗi trang thẻ của đợt C nhận 12: possize, rotation, slantcorner, swpossize, line, linestyle, lineends, shadow, paranumberingtab.
  - Hộp thoại không thẻ nhận 12: Thiết lập trình chiếu, Nhân đôi, Chèn bảng, Fontwork, Dấu đầu dòng và đánh số.
  - Tương tác: vỏ 12, trang nhúng 0, vì trang này chỉ hiện trong hộp thoại đó.
- **Nhóm, cột và hàng:**
  - Các nhóm cách nhau 12; hai cột nhóm cách nhau 24; hàng điều khiển có viền cách nhau 6.
  - Nhãn của một khối dùng chung một cột, căn đầu dòng, căn giữa theo hàng.
  - Ô số trong một cột cùng độ rộng: lấp đầy cột lưới, có `width-chars`.
- **Thiết lập trình chiếu** (bố cục mới, vì trước đây cao 691 px trên gtk3 @100 %):
  - Cột trái: Kiểu chiếu, rồi Phạm vi.
  - Cột phải: Tùy chọn, trải qua hai hàng.
  - Hiển thị, rồi Điều khiển từ xa, trải ngang cả hộp thoại.
  - Thứ tự Tab giữ nguyên: Kiểu → Tùy chọn → Phạm vi → Hiển thị → Điều khiển.
  - Hai hộp danh sách của Phạm vi có `width-request` 160, vì hộp danh sách VCL không nhận `width-chars`. Đây là chỗ px cố định duy nhất được thêm, và chỉ là độ rộng tối thiểu.
- **Đoạn văn Slides (700 px):** chiều cao do trang `paragalignpage.ui` của đợt A quyết định. S0 đã giao việc này cho phase 11 (A @aa8e46d2); đợt C không sửa trang của A.

## Cổng kiểm

| Cổng | Kết quả |
|---|---|
| Lint tĩnh (`test_ui_layout_rulebook.py --report`) | 0 phát hiện trên 24 tệp của C, trước cũng như sau. `test_spacing` và `test_labels_of_listed_dialogs` vẫn đỏ, nhưng chỉ ở tệp của đợt khác (hstbackstage; ellipsize của A/B/D) |
| Bộ kiểm guard riêng (`/data/hst-agents/coat-p13/tools/ui_guard.py`) | Không đổi id, lớp, chuỗi, mnemonic, tín hiệu hay a11y. Thứ tự tài liệu của các điều khiển nhận focus không đổi. Ngoại lệ duy nhất: 2 `width-request` nêu ở trên |
| gla11y (`gla11y-fresh-tree.sh`, áp các hunk `.suppr` của series) | 8 mô-đun đều rc=0, fatal=0. Kết quả giống hệt cây gốc; ribbon 0 lỗi |
| Patch | Áp được với fuzz 0 trên cây `.ui` có series + phase 10 |
| Build Linux q261120-204616-42a2 (`--no-package`, prio 0, kiểm cui/sd/svx `_dialogs_test`) | xem dòng cuối |

Chạy thật bằng `hst_dialog_layout_check.py`:
- **Linux:** 16 ca (13 của danh sách và 3 ca Draw mới), Xvfb riêng, qua `no-hst-telemetry.sh`.
  - Trước: gói ghim q261120-070716-f9c5 + lớp phủ phase 10.
  - Sau: thêm lớp phủ đợt C.
- **Windows:** HST3, khoá console, môi trường đã lọc.
  - Trước: bản cài quản trị của MSI phase 10 q261120-114312-295b.
  - Sau: lớp phủ, sau khi đã kiểm 24/24 mã băm gốc.

| Lượt | Đỏ → xanh | Ghi chú |
|---|---|---|
| gtk3 @100 % vi và en, sáng/tối | Thiết lập trình chiếu fit 1 → 0 (691 → 656 px; giới hạn 689) | Đoạn văn Slides vẫn đỏ (700) cho tới khi có A |
| gtk3 @125 % vi/en | không có lỗi cứng | Thiết lập trình chiếu 760 → 713 px; mục tiêu 1366×768 @125 % chỉ báo cáo |
| gen @100/125 %, vi/en | 0 lỗi cứng trước và sau | Cảnh báo `tight` 1 px tăng nhẹ (Đường 3 → 11 ở gen 100 %); ảnh cho thấy chữ vẫn trọn |
| Windows 100/125 % vi, 100 % en | 0 lỗi trước và sau (sau bản sửa khung kép của checker) | Thiết lập trình chiếu 592 → 566 (100 %), 685 → 651 (125 %) |
| A@aa8e46d2 + C (lớp phủ, gtk3 vi) | Đoạn văn Slides 700 → 631 (100 %), 765 → 684 (125 %) | Đoạn văn Slides xanh khi gộp cả hai đợt |

- **Kích thước sau khi sửa:** hộp thoại rộng thêm 12–60 px vì lề 12 (Vị trí và kích thước +24, Đường +24, Dấu đầu dòng +48/+30). Không hộp thoại nào vượt mục tiêu cứng.
- **Hai hộp thoại không đo được ở mọi lượt:**
  - Fontwork không đo được trên gen và Windows: office kết thúc ở cả trước lẫn sau. Đây là lỗi harness đã biết từ phase 09. gtk3 đo được.
  - Thuộc tính bảng Slides @100 % trên Windows cũng kết thúc ở cả hai phía.

## Ảnh

Bảng ảnh trước/sau theo từng cấu hình (tiếng Việt; có một bộ en) nằm ở `/data/hst-agents/coat-p13/review/sheet-*.png`:
- **gtk3:** 100/125 %, sáng và tối.
- **gen:** 100/125 %.
- **Windows:** 100/125 %, cùng 100 % en.

Mỗi bảng có: Thiết lập trình chiếu, 3 thẻ Vị trí và kích thước, 3 thẻ Đường, Tạo bóng, Dấu đầu dòng, Nhân đôi, Chèn bảng, Tương tác, Fontwork. Ảnh tổng cho chủ dự án: ![](phase-13-dialogs-c-before-after.png).

## Rà chéo (Codex Sol, `codex/review.out`)

| Điểm | Xử lý |
|---|---|
| Thứ tự Tab của Thiết lập trình chiếu bị đổi (Điều khiển trước Hiển thị) | Sửa bằng bố cục mới; thứ tự giữ nguyên, guard xác nhận |
| Nhân đôi: ô số không đều | Ô số và danh sách màu lấp đầy cột như bản gốc; hàng Số bản sao thẳng cột |
| Tương tác thiếu lề vỏ 12 | Sửa: vỏ 12, trang 0 |
| Nhãn Đường dùng khoảng 12 thay vì 6 | Giữ: S4 cho phép 12 (`column-spacing` 6 hoặc 12), các cột khác của trang cũng 12 |
| Thời lượng tạm dừng lấp đầy cột | Giữ: cùng cột với các nút chọn, như bản gốc |
| Nhãn "Buttons size" mồ côi; ô số Đánh số `can-focus False` | Có sẵn từ trước (gla11y đã suppress). Không sửa vì phase 10–14 không đổi a11y/hành vi; chuyển phase 15 |

Ảnh Windows còn bắt thêm hai lỗi do bản đầu của Codex gây ra; cả hai đã sửa và đo lại:
- hộp danh sách Tương tác co còn vài px vì `halign start`;
- hộp danh sách Phạm vi/Hiển thị bị cắt chữ.

## Lưu ý

1. **Tôi tự sửa 3 chỗ máy móc trong tệp do Codex sửa** (lệch quy ước Codex/Claude không cùng tệp; tôi ghi lại để minh bạch):
   - `copydlg.ui`: bỏ một `border-width` bị đặt hai lần, và bỏ khối `<widgets>` thứ hai trong size group (khối này gộp nhãn với ô số).
   - Khôi phục `hexpand` của ô số Nhân đôi.
   - Bỏ `halign start` của ô số trong lưới để ô số lấp đầy cột.

   Mọi lượt sau đó do Codex làm.
2. **Hộp danh sách Phạm vi trong Thiết lập trình chiếu dùng `width-request` 160 px.** Ở 125 % khung không lớn theo; chữ "Trang chiếu 1" vẫn trọn trên gtk3 và Windows 125 %. Tên trình chiếu tùy chỉnh dài sẽ bị cắt trong ô, nhưng hiện trọn trong danh sách xổ xuống.
3. **Phần chưa kiểm:**
   - Không chạy UITest sd: queue từ chối UITest; ca kiểm thay là CppunitTest dialogs.
   - `swpossizepage.ui` (Vị trí và kích thước của hình trong Writer) chỉ kiểm tĩnh, chưa có đường mở tự động.
   - Launcher ribbon (`check-ribbon-launchers.py`) chưa chạy vì không đổi id hay thẻ.
   - Chưa chụp macOS và Windows tối. Đo mở hộp thoại trên HST1 để phase 15 làm.
4. **Đề xuất chuỗi cho phase 15:** tiêu đề Chèn bảng của Slides đang dịch sai thành "Chèn tệp tin" (`newtabledialog|NewTableDialog`), như phase 09 đã ghi.

## Dọn dẹp

- Đã dừng mọi Xvfb (:231–:236) và soffice tôi khởi động.
- HST3: đã xoá `D:\hst-test\coatp13` và trả khoá console. Không đổi tỉ lệ màn hình; tỉ lệ đã trả về 100 %.
- Đã xoá các bản cài trong `/data/hst-agents/coat-p13`; chỉ còn cây `.ui`, các lượt chạy và ảnh (~1 GB). Không ghim job nào.

Build Linux q261120-204616-42a2 (build/hst-ui-coat-dialogs-c @971400e0, series đủ + hai patch, gla11y của build chạy trên mọi mô-đun): **đạt**; CppunitTest cui/sd/svx `_dialogs_test` đều PASS (mở mọi hộp thoại của các mô-đun này).
