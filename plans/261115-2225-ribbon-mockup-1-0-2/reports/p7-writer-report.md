# P7 Writer: báo cáo

Người làm: P7 Writer (fullstack-developer). 16/11/2026, 00:10 (Asia/Saigon). Nhánh `rm102/p7-writer` (từ `origin/rc/1.0.2-batch5` @ 080291a8), đã push.
Worktree `/home/wt-rm102-p7-writer`.

## Kết quả

Phần `.ui` của Writer đã xong và đã kiểm tĩnh. Bản dựng `--modules sw` đạt. Vectơ bậc chưa đo được: phải chờ cây tích hợp có bộ máy của P1 và P2.

| Commit | Nội dung |
|---|---|
| `0bd6be94` | `patches/libreoffice/hst-ribbon-mockup-writer.patch` (mới) và một dòng cuối `series`. Patch sửa `sw/uiconfig/swriter/ui/notebookbar.ui` và thêm 5 mục msgstr rỗng vào `translations/source/vi/sw/messages.po`. |
| `357cb2ad` | Chọn ▾ và Hình dạng ▾ (nút menu không có lệnh) có mô tả tooltip qua `hst-ribbon-description` trong .ui: "Select the whole document (Ctrl+A) or select by object." và "Draw rectangles, arrows, connectors and more.", kèm 2 mục .po msgstr rỗng. gla11y 0 lỗi; patch áp sạch trên nền. Đã gửi msgid cho P6. |
| `162b4ebe` | `scripts/brand/hst_classic_icons.py` (thêm `FORCED`) và `tests/brand/test-hst-classic-icons.py`. Điều phối giao quyền sở hữu hẹp cho việc này. |

Lead xếp vị trí patch trong series: sau `hst-ribbon-mockup-geometry`, trước `-calc/-impress/-draw`.

## Đã làm

- **Hộp gốc `box`:** lề start 4, end/top/bottom 0 (theo yêu cầu của P4). Hình mẫu có `padding-left: 4`, nên lề trái giữ 4.
- **Trang đầu:**
  - **Bảng tạm** thành nhóm 3 hàng: Dán lớn h3; Cắt, Sao chép, Sao chép định dạng là nút nhỏ có nhãn ở cột 1, hàng 0–2.
  - **Phông chữ:** bỏ nút Đổ bóng. Thêm nút menu nhỏ **Hiệu ứng chữ ▾** `btnHstHomeTextEffectsMenu:Menu HstHomeTextEffects`, chỉ có icon `sc_shadowed`, ở ô c2 r1. Menu gồm `.uno:Shadowed`, `.uno:OutlineFont`, `.uno:SmallCaps`. Màu chữ dời sang c3.
  - **Đoạn văn:** hai hàng như hình mẫu, chia thành 9 toolbox mang đúng id P2 dùng cho bảng bậc S. Đã bỏ LTR, RTL và Tăng/Giảm khoảng cách đoạn (D5).
  - **Kiểu:** bỏ `hexpand` của `gdHomeStyle`.
  - **Chỉnh sửa** thành nhóm 3 hàng: Tìm, Thay thế, Chọn. Chọn là nút menu nhỏ có nhãn.
- **Chèn:**
  - **Minh họa** thành nhóm 3 hàng: Ảnh, Hình dạng, Biểu đồ là nút lớn h3; Bộ sưu tập và Âm thanh và video ở hàng 0–1.
  - **Văn bản** thành nhóm 3 hàng: Hộp văn bản và Chữ nghệ thuật (nay là nút lớn) h3; 6 nút nhỏ có nhãn xếp 2 cột × 3, thứ tự theo `grid()` của hình mẫu.
  - Các nhóm có ít lệnh vẫn giữ 2 hàng.
- **Các thẻ khác:** không đổi, vì không vi phạm luật mới.
- **Tìm và Thay thế:** theme `hst_classic` ép dùng cặp glyph HST 16 px cho `cmd/sc_recsearch` và `cmd/sc_searchdialog` (cùng nét 1 px). Thay đổi này chỉ có hiệu lực khi gói theme được dựng lại.
- **Danh sách lệnh bỏ/thêm cho Lead:** [`p7-writer-command-delta.md`](p7-writer-command-delta.md).

## Kiểm

- **fresh-apply2.sh** (thư mục riêng `/data/hst-agents/rm102-p7-writer/fresh`): exit 0. Tệp `.ui` sau khi áp giống từng byte bản đã tác giả. `apply-patches.sh --check`: sạch.
- **gla11y-fresh-tree.sh:** `modules/swriter rc=0 fatal=0`.
- **Luật bố cục mới của P2** (`ribbon_layout_rules.py` @905be389): 0 lỗi trên cả 4 ribbon.
  - Bộ kiểm cũ của batch5 báo 1 lỗi "few" ở Bảng tạm. Luật cũ coi hàng 2 là tên nhóm; luật của P2 thay thế luật này.
- **check-keytips-parity.py --tree:** 0 lỗi. Xem mối lo 1.
- **Unit test:** 41 tệp (`tests/unit/test_ribbon_*.py`, `test_patch_series_complete.py`, `test_apply_patches_check.py`) và `tests/brand/test-hst-classic-icons.py` (7 test) đều đạt. `check-authored-lines.py`: 0 lỗi.
- **Build queue** `q261115-234952-e887` (linux, `--modules sw`): đạt, ra `/data/hst-build-queue/out/q261115-234952-e887/HSTOffice-overlay-rm102_p7-writer-162b4ebe71-sw.tar.gz`.
- **Ảnh chạy thử:** gói rc 3f3a7555 với `.ui` mới đặt lên trên bằng overlayfs, Xvfb, gtk3, vi_VN. Ảnh ở `/data/hst-agents/rm102-p7-writer/shots/` (`after-w{1366,1485,1920}-{home,insert}.png`; ảnh trước: `before-w1920-home.png`).
  - `.ui` nạp không lỗi. Các nhóm Bảng tạm, Chỉnh sửa và Văn bản hiện đúng cột 3 hàng có nhãn. Hiệu ứng chữ ▾ nằm ở hàng 2 của Phông chữ.
  - Bộ máy trong gói rc là bản cũ, nên Kiểu vẫn thu và nhóm Ký hiệu chỉ còn icon. Đây không phải số đo cuối.

## Tác động bề rộng của Hiệu ứng chữ

- P2 báo nút chỉ có icon rộng khoảng 42 px. Nút nằm ở cột c2, dưới ô cỡ chữ 46 px, nên cột c2 không rộng thêm.
- Cột c3 rộng thêm khoảng 12 px: Màu chữ (3 nút có ▾) giờ đứng riêng dưới 4 nút cỡ chữ.
- Bỏ Đổ bóng bớt khoảng 24 px ở hàng 1.
- Ước tính cả nhóm hẹp đi khoảng 12 px so với bản cũ. Chưa đo trên bản dựng có P2/P3. Vì vậy chưa thấy rủi ro lệch vectơ L/M/S, nhưng phải xác nhận ở P9.

## Mối lo

1. **KeyTip FT:**
   - `check-keytips-parity` không bắt được việc khóa `Shadowed` mất nút đích.
   - Lead cần thêm `"btnHstHomeTextEffectsMenu": ["FT", "Text Effects and Typography"]` vào `MENUS["swriter"]["HomeLabel"]` trong `scripts/ribbon/build-keytips-parity.py`, rồi sinh lại.
   - Trước khi Lead sinh lại, Alt,H,F,T chưa dẫn tới nút nào.
2. **Chữ nổi / Chữ chìm** không có trong menu: Writer không có lệnh UNO riêng cho chúng.
3. **Bản tiếng Việt của 5 chuỗi mới:** P6 đưa vào đợt `rm102/p6-vi-batch` (09:00), gộp sau patch này. Hunk `.po` đặt ở cuối tệp. Nếu patch khác cũng thêm ở cuối `sw/messages.po`, có thể xung đột ngữ cảnh.
4. **Ép glyph HST cho `sc_recsearch`/`sc_searchdialog`** áp ở mọi nơi dùng icon 16 px đó trong kiểu Cổ điển, ví dụ thanh tìm kiếm và menu Sửa.
5. **Vectơ 4.2 và `check-ribbon-mockup.py` ở 1366/1485/1920** chỉ đo được trên nhánh tích hợp có P1–P4 và bảng bậc S Đoạn văn của P2.

## Câu hỏi chưa giải quyết

- Không có.

## Vòng 2: nhãn theo bộ tham chiếu (quyết định chủ sở hữu 16/11, 00:45)

Commit `77fa494f` trên `rm102/p7-writer`. Trước khi sửa, nhánh đã fast-forward lên `feat/ribbon-mockup-102` @ebd351c6. Patch được dựng lại trên series tích hợp, tức sau `hst-ribbon-mockup-tooltip`.

Thay đổi:
- **Chèn ▸ Văn bản:** Hộp văn bản lớn (h3). 7 nút nhỏ có nhãn xếp cột 3/2/2: Văn bản tự động, Chữ nghệ thuật, Chữ hoa đầu đoạn | Trường, Dòng chữ ký | Ngày, Đối tượng.
  - Chữ nghệ thuật trở lại thành nút nhỏ.
  - Trường là lệnh riêng của HST, không có trong tham chiếu. Xếp 3/3/1 thì vi phạm luật "lone", nên dùng 3/2/2.
- **Chèn ▸ Minh họa:** cả 5 lệnh là nút lớn ở L, như tham chiếu ở 1920. Vì vậy bậc M (xếp cột nhỏ có nhãn) hẹp hơn L.
- **Chọn:** dùng lại icon `sc_selectall`. Patch `hst-ribbon-large-menu-labels` đổi icon này sang `lc_`, không hợp với nút nhỏ.
- **Trang đầu:** không đổi. Phông chữ và Đoạn văn chỉ có icon; Bảng tạm và Chỉnh sửa có nút nhỏ có nhãn.

Kiểm:
- fresh-apply 0; tệp `.ui` sau khi áp giống từng byte bản đã tác giả.
- gla11y `swriter`: 0 lỗi.
- Luật bố cục của P2: 0 lỗi trên 4 ribbon.
- `check-keytips-parity --tree`: 0 lỗi.
- 44 unit test đạt.
- Bản dựng `--modules sw`: `q261116-014721-094a`.

Ba việc thuộc bộ máy, đã báo Lead và P2. Phần `.ui` không tự làm được các việc này:
1. Luật "few" (`bFewCommands`) chặn Trang, Liên kết và Đầu/Chân trang xếp thành cột nút nhỏ có nhãn ở bậc M.
2. Ở bậc S, Hộp văn bản phải giữ dạng lớn có nhãn, như Dán.
3. Nút Hình dạng (`ManagedMenuButton`) phải được xếp vào cột ở bậc M.

## Vòng 3: các thẻ Writer khác theo bộ tham chiếu

Commit `e576ab7a` trên `rm102/p7-writer`. Trước khi sửa, nhánh đã fast-forward lên `feat/ribbon-mockup-102` @870738b6. Bản dựng `--modules sw`: `q261116-021054-38b7`.

Số đo P0 (`widths-baseline-linux.json`): ở 1366 hộp nhóm rộng 1076 px.
- **Không sửa:** Tham khảo (tổng bề rộng các nhóm ở bậc L: 1042 px), Gửi thư (1051 px), Thiết kế (392 px). Các thẻ này vừa 1366, và ở L mọi nút đã có nhãn như tham chiếu.
- **Đổi sang dạng của tham chiếu** (nút lớn cạnh cột 3 hàng nút nhỏ có nhãn): Bố cục (1489 px), Xem lại (1603 px), Xem (1267 px). Ba thẻ này không vừa 1366 nên mất nhãn, trong khi tham chiếu giữ nhãn.
  - Bố cục: Thiết lập trang, Sắp xếp.
  - Xem lại: Chính tả (Từ điển đồng nghĩa tách ra toolbox mới `bxReviewThesaurus`), Chú thích, Thay đổi.
  - Xem: nhóm Hiện.
  - Theo dõi thay đổi giữ 3 nút lớn: nhóm 3 lệnh, theo luật "few".

Kiểm:
- fresh-apply 0.
- gla11y `swriter`: 0 lỗi.
- Luật bố cục: 0 lỗi trên 4 ribbon.
- `check-keytips-parity --tree`: 0 lỗi.
- Unit test đều đạt.

Chưa đo bề rộng mới trên bản dựng thật. Nhóm Đoạn của thẻ Bố cục rộng 499 px (ô số), độ rộng đó không chỉnh được từ `.ui`, nên Bố cục có thể vẫn chưa vừa 1366.
