# P7 Slides: thanh công cụ HST Slides theo hình mẫu 1.0.2 (báo cáo)

Ngày 16/11/2026, 03:25 (Asia/Saigon). Nhánh `rm102/p7-slides` tách từ `origin/feat/ribbon-mockup-102` @870738b6. Commit **4ba202bd** và **f6433b90** (quyết định của điều phối lúc 03:25) đã push, chưa merge.
Worktree `/home/wt-rm102-p7-slides`. Patch mới `patches/libreoffice/hst-ribbon-mockup-impress.patch`, nối cuối `series`; theo P0, Lead xếp ở vị trí 430.
Hình mẫu theo: `hinh-mau-slides.html` bản đã duyệt lúc 02:14, kể cả bản sửa icon thẳng hàng lúc 02:17 (Đoạn văn là nhóm 2 hàng).

## Kết quả

Phần `.ui` của Trang đầu và Chèn đã theo hình mẫu và qua mọi kiểm tĩnh. Bản dựng `--modules sd` đạt. Còn hai chỗ phụ thuộc người khác:
- 1 lỗi luật "few": hết khi gộp luật mới của P2.
- 2 lỗi KeyTip: hết khi Lead sinh lại MENU_KEYS.

Chi tiết ở mục Kiểm.

## Đã làm

Patch sửa `sd/uiconfig/simpress/ui/notebookbar.ui`. Mọi id nhóm `gd…` cũ giữ nguyên.

**Trang đầu** (thứ tự nhóm: Bảng tạm, Trang chiếu, Phông chữ, Đoạn văn, **Bố cục**, Bản vẽ, Chỉnh sửa)
- **Bảng tạm** dùng lưới 3 hàng:
  - Dán lớn cao 3 hàng; Cắt, Sao chép, Sao chép định dạng ở cột nhỏ có nhãn. Sao chép định dạng chuyển sang từ Phông chữ.
  - Bỏ nút Dán đặc biệt riêng; lệnh này vẫn có trong menu Dán ▾.
  - Tên nhóm ở hàng 3.
- **Trang chiếu:** Trang chiếu mới ▾ lớn cao 3 hàng. Cạnh đó là `.uno:DuplicatePage` và `.uno:DeletePage`, nhãn ngắn **"Nhân đôi"** và **"Xóa"** đặt qua `hst-ribbon-label`. Tooltip vẫn dùng tên đầy đủ của lệnh.
- **Phông chữ** gồm 2 hàng, chỉ có icon:
  - Hàng 1: ô phông, ô cỡ, Tăng, Giảm, Đổi hoa/thường, Xóa định dạng.
  - Hàng 2: Đậm, Nghiêng, Gạch chân, Gạch ngang, Bóng chữ, Chỉ số dưới, Chỉ số trên, Giãn ký tự, Tô sáng, Màu chữ.
  - Bóng chữ trước đây có trong .ui nhưng bị ẩn, nay hiện ra.
- **Đoạn văn** gồm 2 hàng, chỉ có icon:
  - Hàng 1: Gạch đầu dòng, Đánh số, Giảm cấp, Tăng cấp, Giãn dòng.
  - Hàng 2: 4 nút căn lề.
  - "Căn chữ ▾" đứng cuối hàng 2 (c2 r1, dưới Giãn dòng). Đây là menu gộp 3 lệnh căn chữ theo chiều dọc.
  - Bỏ nút **"Hướng chữ"** (f6433b90, theo quyết định của điều phối). Lý do: hai lệnh hướng chữ duy nhất của sd bị tắt khi chưa bật hỗ trợ ngôn ngữ Á Đông (`sd/source/ui/view/drtxtob.cxx:359-366`), và nút trên thanh công cụ bị ẩn hẳn (`svx/source/tbxctrls/verttexttbxctrl.cxx:105`, `134-140`). Không có lệnh nào khác luôn bật, nên người dùng tiếng Việt không bao giờ thấy nút này. Đã báo P7 Draw làm giống vậy.
  - Bỏ Thụt lề treo, Trái sang phải, Phải sang trái, Tăng/Giảm khoảng đoạn, vì hình mẫu không có. Các lệnh này vẫn có trong menu Định dạng, thanh bên và hộp thoại Đoạn văn.
- **Bố cục** là nhóm mới `gdHomeHstLayouts`, chứa `.uno:AssignLayout` ▾ chuyển từ nhóm Trang chiếu. Nhãn nút và tên nhóm đều là "Bố cục". Nút lớn "Bố cục ▾" **khớp bộ tham chiếu**: ứng dụng trình chiếu tham chiếu cũng dùng nút thả xuống Layout ▾. Điều phối đã chốt, không làm thư viện ô.
- **Bản vẽ:**
  - Hình dạng ▾ lớn cao 3 hàng.
  - Cột nhỏ có nhãn gồm **Sắp xếp ▾**, Tô màu, Viền. Menu Sắp xếp ▾ gồm thứ tự lớp (4 lệnh), **Căn chỉnh** (6 lệnh) và Nhóm/Bỏ nhóm. Hai nút Sắp xếp và Căn chỉnh cũ đã bỏ.
- **Chỉnh sửa:** cột 3 hàng có nhãn gồm Tìm, Thay thế, Chọn ▾. Chọn ▾ nay có icon `sc_selectall`.

**Chèn**
- **Văn bản:** 6 nút lớn theo thứ tự Hộp văn bản, Đầu trang và chân trang, Chữ nghệ thuật, Ngày giờ, Số trang chiếu, Đối tượng khác (bậc L). Bỏ cụm 5 icon không chữ (chữ dọc và 4 lệnh Fontwork).
- **Ký hiệu:** Đối tượng công thức đứng trước Ký hiệu.
- **Các nhóm khác** đã có đủ lệnh nút lớn như hình mẫu. Hình mẫu yêu cầu thêm:
  - Biểu đồ là nút nhỏ có nhãn ở 1366 và 1485.
  - Ngày giờ, Số trang chiếu, Đối tượng chỉ còn icon.
  
  Hai yêu cầu này cần bộ máy thu nhóm về bậc M/S. P2 đã làm phần này: `keepsLarge` @857b26a1 và bố cục S của gdInsertText @2572fd89.

**Không có** SmartArt và Macro VBA. Mọi nút gọi lệnh UNO thật.

**Chung**
- Lề hộp gốc (start 4, còn lại 0) đã có trong `hst-ribbon-mockup-root-margins.patch` của Lead, nên patch này không làm lại.
- Lưới theo hợp đồng của P2:
  - Nhóm 3 hàng: nút lớn cao 3 hàng; nút nhỏ ở hàng 0/1/2 xếp từ trên xuống, cùng cột; tên nhóm ở hàng 3; vạch cao 4.
  - Phông chữ và Đoạn văn là nhóm 2 hàng.
  - Nhóm ít lệnh giữ 2 hàng, như Writer.
- Chuỗi:
  - Thêm 7 msgid với msgstr rỗng vào `translations/source/vi/sd/messages.po`. Hunk chèn ngay sau mục "Align", không đặt ở cuối tệp, để tránh đụng patch Draw.
  - Thêm 8 dòng cuối `l10n/vi-overrides.jsonl`. Trong đó có dòng đổi "Layout" (`TabbedImpress|hstRibbonLabel`) từ "Bố trí" thành **"Bố cục"**. Chuỗi này chỉ nút đó dùng.
- **Icon Ngày giờ** (f6433b90): `.uno:InsertDateAndTime` nay dùng icon ô ngày.
  - Colibre và Colibre tối: patch thêm 3 liên kết (`sc_`, `lc_`, `32/`) vào `icon-themes/colibre*/links.txt`. Colibre SVG và hst_classic dùng lại các liên kết này.
  - Các theme HST (hst, hst_dark, hst_modern, hst_modern_dark): thêm alias trong `icon-themes-src/hst/metadata/integration-map.json`.
  - Test mới: `tests/brand/test-insert-date-and-time-icon.py`.
- gla11y: thêm 17 dòng vào `solenv/sanitizers/ui/modules/simpress.suppr` cho các mục menu và 2 nút mới. Các mục này lấy nhãn từ lệnh lúc chạy, giống các menu Hst sẵn có trong tệp. Điều phối đã duyệt thay đổi này.

Danh sách lệnh thêm, bỏ, chuyển chỗ: [p7-slides-command-delta.md](p7-slides-command-delta.md).

## Kiểm

| Kiểm | Kết quả |
|---|---|
| fresh-apply2 (outdir riêng `/data/hst-agents/rm102-p7-slides/fresh`) | apply exit 0, `--check` 0. `.ui` và `.po` sau khi áp giống từng byte bản đã tác giả |
| `gla11y-fresh-tree.sh` | 0 lỗi nghiêm trọng ở mọi mô-đun |
| `check-ribbon-layout.py --tree`, luật P2 @2572fd89 (có `KEEP_LARGE`) | **0 lỗi** trên 4 ribbon |
| cùng kiểm, luật trên `feat/ribbon-mockup-102` hiện tại | 1 lỗi "few" ở gdHomeSlide, đúng như đã tính trước. Phải gộp P2 trước P7 Slides |
| `check-keytips-parity.py --tree` | 3 lỗi chờ sinh lại: ObjectPosition (G) và CellVertTop (AT) đã vào menu Sắp xếp ▾ và Căn chữ ▾; TextdirectionTopToBottom (AX) bị bỏ cùng nút Hướng chữ. Hết lỗi khi Lead thêm MENU_KEYS (bên dưới) và sinh lại. Mọi KeyTip khác giữ nguyên |
| test icon (`test-insert-date-and-time-icon`, `test-hst-icon-theme`, `test-hst-classic-icons`) | đạt |
| unit (`test_ribbon_*`, `test_keytips_office_parity`, `test_patch_series_complete`, `test_apply_patches_check`, `test_draw_ribbon`, `test_vi_*`) | 338 test đạt (2 skip) |
| `check-authored-lines.py` | 0 lỗi |
| dựng `--modules sd` q261116-025418-21c1 (VM103) | đạt. `sd.mo` có đủ các bản dịch mới, ví dụ "Nhân đôi", "Xóa", "Căn chữ", "Hướng chữ", "Bố cục" |
| chạy thật (gói batch5 của P7 Sheets, hardlink, thay `.ui` và `sd.mo`; Xvfb :297, gtk3) | Impress mở bình thường, `.ui` nạp không lỗi, đủ nhóm và nút. Ảnh ở `/data/hst-agents/rm102-p7-slides/shots/` |

Về ảnh chạy thật:
- Ảnh dùng **bộ máy batch5** (chưa có P1/P2/P4), nên mức thu gọn và chiều cao thân chưa phải kết quả cuối.
- Xvfb không có trình quản lý cửa sổ nên không đổi được bề rộng; vì vậy ba ảnh 1366/1485/1920 cùng bề rộng.
- Phải kiểm lại vectơ bậc trên train tích hợp (P9).

## Đã gửi Lead / P1 / P2

- **Thứ tự thu gọn (P1)**, theo `steps` và `tiers` của hình mẫu:
  - pmhbHome: Layouts C → Clipboard S → Paragraph S → Drawing S → Slide S → Editing S → Editing C → Drawing C → Slide C → Clipboard C → Paragraph C → Font C.
  - pmhbInsert: Graphic M → DrawingObjects M → Text S → Symbols C → Links M → Links S → Graphic S → DrawingObjects S → Slide M → Media C → Links C → Comments C → DrawingObjects C → Graphic C → Text C → Tables C → Slide C.
  - Tiers ở 1366: Home có Clipboard S, Paragraph S, Layouts C; Insert có Graphic M, DrawingObjects M, Text S, Symbols C.
  - Tiers ở 1485: Home như 1366; Insert có DrawingObjects M, Text S.
  - Ở 1920 mọi nhóm L.
  - Lead đã nhận, kèm danh sách id nhóm cuối cùng.
- **KeyTip cần sinh lại (Lead):** thêm `MENU_KEYS["simpress"]["HomeLabel"] = {"btnHstHomeArrangeMenu": ["G", "Arrange"], "btnHstHomeAlignTextMenu": ["AT", "Align Text"]}` vào `build-keytips-parity.py`, rồi sinh lại (bảng mới sẽ không còn TextdirectionTopToBottom AX). Lead đã nhận.
- **P2:**
  - Miễn luật few, `keepsLarge` và bố cục S của gdInsertText: đã làm @857b26a1 và @2572fd89.
  - Icon cùng độ lệch x (4, 4): đã làm @eb6a1cd0.
  - Nhóm 2 hàng giãn hàng (+13/+46): đã xác nhận.

## Mối lo

1. **Thư viện Bố cục:** điều phối đã chốt dùng nút lớn "Bố cục ▾", khớp bộ tham chiếu. Mục này không còn là lệch.
2. **Hướng chữ** đã bỏ (xem trên). Nếu sau này cần lại, phải có lệnh hướng chữ luôn bật, tức phải viết mã C++.
3. **Icon Ngày giờ** đã xử lý. Ảnh chạy thật trước đó dùng theme chưa có liên kết; sẽ xem lại trên gói train.
4. **Hộp văn bản ▾ (chọn hộp chữ dọc) chưa có.** `.uno:Text` không có điều khiển thả xuống. Chữ dọc đã rời thẻ Chèn (xem command-delta).
5. **Thứ tự gộp:** cần P2 (luật `KEEP_LARGE`, `keepsLarge`, bố cục S) đứng trước patch này. Vectơ 1366/1485/1920 chỉ đo được trên train có P1–P4.

## Dọn dẹp

- Không xếp thêm job `--modules` cho f6433b90 (Lead yêu cầu kiểm trên gói train tích hợp). Đã dừng mọi tiến trình tôi chạy: Xvfb :297 và soffice với profile riêng. Đã kiểm bằng `pgrep`, không còn sót.
- Còn lại thư mục `/data/hst-agents/rm102-p7-slides`, gồm cây base/fresh, gói hardlink `pkg`, ảnh và overlay. Giữ lại để kiểm lại khi có train.
