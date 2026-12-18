# Báo cáo phase 14 — Đợt D: hộp thoại chung toàn ứng dụng

Ngày 20/11/2026 (Asia/Saigon). Người làm: coat-p14 (Claude). Rà chéo: Codex Sol (`gpt-6.2-sol`, chỉ đọc).
Nhánh `feat/hst-ui-coat-dialogs-d` (worktree `/home/wt/coat-p14`, từ `feat/hst-ui-coat-dialog-spacing` @e6f6821f,
đã gộp `feat/hst-ui-coat-dialog-inventory` mới nhất). Đúng một patch mới: `patches/libreoffice/hst-ui-coat-dialogs-d.patch`.
Nhánh build dùng một lần: `build/hst-ui-coat-dialogs-d` (thêm 2 dòng `series`: dialog-spacing + dialogs-d; không gộp).
Không sửa `series`, `.po`, `l10n/vi-overrides.jsonl`, `.suppr`; không chạm rc/1.0.3, main.

## Đã làm

17 hộp thoại của đợt D (Tìm và thay thế, Siêu kết nối, Tùy chọn, Ký tự đặc biệt, Chính tả, Tùy chọn PDF, Từ điển
gần nghĩa, Mẫu, Dán đặc biệt, Thuộc tính tài liệu, Văn bản thay thế, Tiện ích mở rộng, Chữ ký số, Nén ảnh, Tùy biến,
Giới thiệu, Bộ chọn macro); 38 trong 45 tệp `.ui` sở hữu đổi, cùng 2 tệp `.cxx` (`cui/source/options/treeopt.cxx`,
`cui/source/customize/acccfg.cxx`). Thêm `tests/runtime/data/dialog-layout-d.json` (Tìm và thay trong Sheets và Slides).

| Việc | Chi tiết |
|---|---|
| Lề (quy tắc S0 20:00) | Hộp thoại không thẻ: `border-width` 12 (13 hộp). Có thẻ (Tùy biến, Siêu kết nối, Tùy chọn, PDF, Thuộc tính, Tìm và thay, Ký tự đặc biệt): khung giữ 6, mọi trang gốc 12 (23 trang). Trang Mô tả: khung cuộn 0 vì viewport đã 12 (Codex chỉ ra lề kép) |
| Tìm và thay thế | Hàng nút lệnh, mở rộng "Nâng cao", bảng Đi tới thẳng cột với ô tìm (12 px trong); khoảng nhóm 12 (trước: 15/10 lộn xộn). Giữ nguyên nhãn thẻ của 49422c95 (không đụng vùng nhãn thẻ; patch áp fuzz 0 cả trên bản rc, chỉ lệch dòng −3) |
| Ký tự đặc biệt | Hai trang thẻ có lề 12 (trước: lưới chạm viền thẻ); nhãn Tìm kiếm/Phông/Tập hợp con cách ô 4 px |
| Tùy biến | Ô "Đối tượng" và nút bánh răng cách 6 (trước 1 px, `gap` đỏ). `acccfg.cxx`: danh sách trang Bàn phím 10/9 → 8/7 hàng (trang cao nhất, danh sách vẫn cuộn) để vừa 1366×768 |
| Tùy chọn | `treeopt.cxx`: vùng trang vẫn 30 hàng; trên màn hình nhỏ kẹp thêm "chiều cao màn hình − 190 px" (chỗ cho hàng nút, thanh tiêu đề, thanh tác vụ) bên cạnh kẹp 80 % sẵn có. Từ 1080 px trở lên không đổi |
| Mẫu | Thân–hàng nút 12 (trước 2); hai nút chuyển chế độ xem cách 6 (trước 0, `gap` đỏ trên gtk3) |
| Nhãn (L1) | 41 nhãn trường cột 0 chuyển căn đầu dòng: Thuộc tính tài liệu (Chung, Mô tả, Thống kê), Ký PDF, Tạo PDF hình mờ, Nén ảnh |
| Dấu "…" (V1) | Dòng trạng thái tìm kiếm (có xuống dòng) bỏ ellipsis. Ba nhãn dữ liệu (đường dẫn đích Siêu kết nối, danh sách thuộc tính tìm/thay) giữ ellipsis: Codex chỉ ra bỏ đi làm hộp thoại phình theo dữ liệu; thêm 3 ngoại lệ có lý do |

Mã `.cxx`: 7 dòng mã + 3 dòng chú thích, toàn bộ là "móc" nhỏ trong tệp LibreOffice; tệp HST mới: 0 dòng.

## Kiểm tra

**Tĩnh** (`test_ui_layout_rulebook.py --report`, cây series + phase 10 + patch). 45 tệp sở hữu: trước 4 phát hiện mở
(4 ellipsize), sau 0 (3 ngoại lệ có lý do). Hai bài đỏ còn lại đều của tệp đợt khác (9 ellipsize trong 5 tệp, nav
`hstbackstage.ui` của phase 03). Unit 13 OK. `check-access-keys.py`: 0 lỗi strict (không đổi mnemonic, chuỗi).

**gla11y** (tham số của build, `.suppr` đã áp series): cui, svx, sfx, xmlsec, filter, desktop, swriter: rc=0, fatal=0.

**Chạy thật Linux** (`hst_dialog_layout_check.py`, Xvfb riêng :251–:255, qua `no-hst-telemetry.sh`). Trước = gói ghim
q261120-070716-f9c5 + 88 `.ui` của phase 10; sau = cùng gói + 38 `.ui` của patch. Gap/clipped/fit cứng:

| Lần chạy | Trước | Sau (.ui) |
|---|---|---|
| gen 100 vi | Tùy biến gap 2 | sạch |
| gen 125 vi | Tùy biến gap 2 | sạch |
| gtk3 100 vi | Tùy biến gap 2 + fit; Mẫu gap 3; Tùy chọn fit | Tùy biến fit, Tùy chọn fit (cần `.cxx`, xem build) |
| gtk3 125 vi | Tùy biến gap 2; Mẫu gap 3 | sạch |
| gen/gtk3 100 en_US | như vi | như vi |
| gtk3 100 vi tối | — | như sáng |

Kích thước tăng 12–24 px mỗi chiều do lề (Ký tự đặc biệt gtk3 100 %: 928×686 + khung = 725 ≤ 728, còn 3 px).
Tìm và thay thấp hơn 13 px. Mẫu đo được trên gtk3. Trên gen và Windows, Mẫu không đo được ("dialog window gone",
như phase 09); chỉ kiểm bằng ảnh.

**Gói cuối** (Linux q261120-210609-5940, `.ui` trùng khớp cây làm việc, 0 `.ui` cũ). Cả 17 hộp thoại trên gen và gtk3,
ở 100 % và 125 %: 0 gap, 0 clipped. Trên màn hình thật 1366×768 (Xvfb 1366×768), gtk3 100 %: Tùy chọn 682 + 39 = 721 ≤ 728
(trước 757, **đỏ → xanh**); Tùy biến 643 + 39 = 682 (trước 766, **đỏ → xanh**). Gen: 575 / 482. Duyệt cả 45 trang của cây
Tùy chọn bằng bàn phím (gtk3, 1366×768): hộp thoại giữ nguyên 1104×682, không trang nào đẩy cao hơn. Trên Xvfb
1920×1200, Tùy chọn vẫn 824, vì kẹp theo màn hình thật; ở đó không phải mục tiêu 1366×768. 1920×1080 @125 %: đạt.
Gen 125 %: Tùy biến báo "dialog window gone" một lần, chạy lại thì sạch; Mẫu làm sập gen (lỗi đã biết từ phase 09).

**Tùy chọn trên màn hình thật 1366×768, trước khi sửa** (Xvfb 1366×768, gói trước): gtk3 718 + 39 = 757 > 728, vì kẹp 80 % của bản
gốc chưa đủ; gen 575, vừa. Lần build đầu dùng 24 hàng ở mọi màn hình. Codex chỉ ra trên VCL việc đó cắt trang cao, vì
size request thay chiều cao tự nhiên. Kẹp 70 % (thử, không build ra máy) sẽ kẹp cả Windows ở 1366×768 theo tính toán (bản gốc ở đó đã vừa:
600 + 70 + 39 ≤ 728). Bản cuối dùng min(80 %, cao − 190): gtk3 578 + 104 + 39 = 721 ≤ 728; Windows mất tối đa 22 px.

**Windows** (HST3, sau đó HST5 bị khoá liên tục; phiên kiemtra, khoá console, môi trường sạch, đo vùng làm việc
1920×1032 @100 % / 1920×1020 @125 %, thang đo trả về 100 %). Trước = MSI q261120-100228-e233 + 88 `.ui` phase 10;
sau = MSI q261120-195148-ab1c + 38 `.ui` cuối. Hai bên chạy trong một lượt khoá trên cùng máy.

| Lần chạy | Trước | Sau |
|---|---|---|
| win 100 vi | Tùy biến gap 2 (1 px) | sạch; Tùy biến 634 → 574 px cao |
| win 125 vi | Tùy biến gap 1 | sạch (1920×1080 @125 % đạt hết) |

1366×768 @125 % (chỉ báo cáo): trước Tùy chọn, Thuộc tính, Tùy biến; sau Tùy chọn, Thuộc tính, Ký tự đặc biệt (+24 px lề).
MSI ab1c còn bản Tùy chọn 24 hàng, nên Tùy chọn trên Windows ở lượt này chưa phải bản cuối. Bản cuối trên màn hình
1080 giữ đúng kích thước gốc (707 px, vừa), vì kẹp chỉ tác động màn hình < 1080. Trên Windows không có ảnh tối (bộ kiểm
không đặt ApplicationAppearance).

**Lỗi công cụ đã sửa (S0 giao):** trên `--plugin win`, bộ kiểm cộng khung 16×39 vào hình chữ nhật ngoài vốn đã gồm
khung, nên mọi `fit` Windows cao thêm 39 px. Ví dụ Thuộc tính tài liệu 709 bị báo 748 > 728. Commit 0a9ac20b trên
`feat/hst-ui-coat-dialog-inventory`, kèm self-test; đã báo đợt A/B/C (B, C đã gộp).

**Build** (nhánh `build/hst-ui-coat-dialogs-d`, series đầy đủ áp được): Linux q261120-195144-a878: 6/6 CppunitTest
`_dialogs_test` đạt (cui, svx, sfx2, filter, desktop, sw; mở mọi hộp thoại của module, gồm Tùy chọn, Tùy biến).
Windows MSI q261120-195148-ab1c đã build. Vòng cuối `build/hst-ui-coat-dialogs-d-v2`: gói Linux q261120-210609-5940,
MSI q261120-210611-a71c bị loại: slot hst5 còn 1.103 `.ui` cũ của bản thử l10n (S0). Hàng đợi từ chối build lại
cùng SHA, và S0 chọn không build lại (b). MSI ab1c đã kiểm: 1.276 `.ui`, 0 `domain="hst-`.
**Phạm vi xác minh `.cxx`:** hàng của Tùy biến (`acccfg.cxx`) có trong ab1c, nên đã xác minh trên Windows. Kẹp cuối của
Tùy chọn (`treeopt.cxx`) chỉ xác minh trên Linux. Build Windows sạch của phase 15 phải kiểm Tùy chọn và Tùy biến vừa
1366×768 @100 %.

**Tìm và thay thế + 49422c95:** dùng gói q261120-180318-cde6 (có 148a098a và 49422c95), đè `findreplacedialog.ui` đã
áp các hunk của patch này (fuzz 0, lệch −3 dòng). `check-find-replace-labels.py` (bản rc/1.0.3) đạt hết, cả vi lẫn en-US.

## Ảnh trước/sau
- [phase-14-dialogs-d-before-after.png](phase-14-dialogs-d-before-after.png): (1) Tùy chọn, Tùy biến trên màn hình 1366×768 gtk3 (gói cuối); (2) Tùy biến Windows 100 %; (3) gtk3 100 % vi sáng: Ký tự đặc biệt, Tìm và thay, Thuộc tính, PDF, Siêu kết nối.
- `/data/hst-agents/coat-p14/review/`: bảng tối, ảnh từng trang mọi lần chạy (`run/*`), Windows (`win/results/*`).

## Rà chéo Codex Sol (6 điểm)
1–2 (trung bình) nhãn dữ liệu bỏ "…" làm hộp thoại phình: **đã sửa** (giữ ellipsis + ngoại lệ). 3 (trung bình) 24 hàng
cắt trang trên VCL: **đã sửa** (giữ 30 hàng, kẹp min(80 %, cao − 190) chỉ khi màn hình nhỏ). 4 (thấp) lề kép trang Mô tả: **đã sửa**. 5 (thấp) Tìm và thay không
có lề 12 đều trên/dưới cho nội dung từng chế độ (các phần dùng lề riêng): chấp nhận, nội dung nằm ngoài sổ thẻ do
`hst-dlg-find-replace.patch`, đổi cấu trúc là đổi hành vi. 6 (thấp) `sfx2 cmisinfopage.ui` và `sc statisticsinfopage.ui`
(trang của Thuộc tính tài liệu) còn lề 6: ngoài danh sách sở hữu, chuyển phase 15 / đợt B.

Hiệu năng: chỉ đổi lề, khoảng cách, căn nhãn và số hàng yêu cầu; không thêm mã chạy, nên không đo trên HST1 (phase 15 đo).
Dọn dẹp: Xvfb :251–:258 và mọi soffice của tôi đã dừng; thư mục D:\hst-test\coatp14 trên HST5 và HST3 đã xoá; không ghim build.

## Câu hỏi còn mở
1. Phase 15: `cmisinfopage.ui` (sfx2) và `statisticsinfopage.ui` (sc) cần lề trang 12 theo quy tắc S0; ai sở hữu?
2. Phase 15: build Windows sạch phải kiểm Tùy chọn và Tùy biến vừa 1366×768 @100 % (kẹp `treeopt.cxx` mới chỉ xác minh trên Linux).
3. Bộ kiểm chưa đo Mẫu trên gen/Windows, chưa có ảnh tối trên Windows, chưa chạy macOS (theo quyết định build macOS một lần ở RC).

Status: DONE_WITH_CONCERNS
Summary: 17 hộp thoại đợt D theo sổ quy tắc và quy tắc lề; gap đỏ → xanh (Tùy biến, Mẫu), Tùy chọn và Tùy biến vừa 1366×768
trên gtk3 (đỏ → xanh), Windows 100/125 % sạch, gla11y sạch, 6/6 test hộp thoại đạt, kiểm nhãn Tìm và thay của rc vẫn đạt.
Concerns: kẹp Tùy chọn chưa xác minh trên Windows (MSI v2 hỏng do slot, phase 15 kiểm); Ký tự đặc biệt gtk3 100 % chỉ còn
3 px dư; hai trang ngoài sở hữu còn lề 6.
