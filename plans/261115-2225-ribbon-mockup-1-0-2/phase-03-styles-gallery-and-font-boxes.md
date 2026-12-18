# Phase 3: thư viện Kiểu ô 96 px và ô phông 128 / ô cỡ 46

Người làm: agent svx. Ước lượng: 6 giờ (1–2 lần dựng `--modules svx`). Phụ thuộc: P0; `fix/ribbon-home-alignment` nếu nó sửa thư viện (mục 2 của P0).

## Bối cảnh (đã kiểm)

- `hst-ribbon-styles-gallery-states.patch`: thư viện nhận `hst-gallery-state` từ thang (`F/vcl/source/control/HstRibbonLadder.cxx:134`) và giữ 6/4/3 ô
  (`F/svx/source/tbxctrls/StylesPreviewWindow.cxx:1263-1276`, `HST_PREVIEWS = {6,4,3}`), ô 100 px + đệm = 106 (`stylespreview.ui`), chữ nhiều dòng,
  "view vẫn lấy chỗ thừa" ⇒ ở 2400 px thư viện giãn và trống (`/data/hst-agents/home-align/before/w2400.png`).
- Ô phông khoảng 175 px, ô cỡ khoảng 98 px trên Linux (ảnh 1920 hiện tại); hình mẫu 128 / 46.

## Yêu cầu

1. Thư viện: ô 96 × 74 px, tên một dòng (cắt bằng "…" nếu dài), xem trước bằng phông/cỡ/màu của kiểu; bề rộng cố định theo bậc: L 6 ô, M 4, S 3
   (+ cột cuộn 16 px gồm ▴ ▾ và nút "Xem hết các kiểu", viền 1 px). **Không giãn** theo chỗ thừa. Ô đang chọn viền 2 px màu nhấn.
2. Tên ngắn (D6): Kiểu đoạn văn mặc định → "Thường", Thân văn bản → "Văn bản", Tiêu đề 1/2 → "Tiêu đề 1/2", Tựa đề → "Tựa đề", Trích dẫn → "Trích dẫn";
   chỉ là nhãn hiển thị trong thư viện ribbon; tên kiểu trong tài liệu không đổi. Bảng ánh xạ là dữ liệu trong mã svx; chuỗi vi qua P6 (`vi-overrides.jsonl`).
3. Ô phông 128 px, ô cỡ 46 px khi nằm trong notebookbar (thanh công cụ thường không đổi), 2 hàng như hình mẫu.
4. Hợp đồng với P1: bề rộng yêu cầu của nhóm Kiểu ở mỗi bậc = n × 96 + 16 + 2 (+ đệm nhóm 8 do box tính).

## Tệp sở hữu

`svx/source/tbxctrls/StylesPreviewWindow.cxx`, `svx/source/inc/StylesPreviewWindow.hxx`, `svx/source/tbxctrls/tbcontrl.cxx`, `svx/uiconfig/ui/stylespreview.ui`
(nếu cần; chạy gla11y) → patch `hst-ribbon-mockup-gallery-combos.patch`; `tests/unit/test_ribbon_styles_gallery_states.py`.

## Bước

1. Xác nhận với home-align tệp nào nó sửa; rebase lên nó.
2. Thư viện: bề rộng cố định theo trạng thái, ô 96, một dòng, cột cuộn; bỏ giãn.
3. Ô chọn: hàm đặt bề rộng riêng cho notebookbar (đọc cờ "trong ribbon" từ cha là `NotebookbarToolBox`).
4. gtk3: ô là `InterimItemWindow` chứa GtkComboBox gốc; đặt `set_size_request` và `width-chars`; nếu theme ép rộng tối thiểu > 46, đo và ghi lại (D9).
5. Dựng `--modules svx`, phủ, chụp Writer/Sheets/Slides/Draw Trang đầu 1920.

## Kiểm

Đo trên ảnh: ô phông 128 ±2, ô cỡ 46 ±2 (gtk3 theo D9), ô Kiểu 96 ±1, số ô 6/4/3 đúng bậc; 2400 px thư viện không trống và không giãn.

## Rủi ro

- macOS: ô chọn là NSComboBox, bề rộng tối thiểu khác; chỉ ghi bằng chứng (D7).
- Sheets ô "Kiểu ô" và Slides thư viện chủ đề dùng mã khác (`hst-ribbon-ux-gallery-fit.patch`): không đụng ở phase này, chỉ đo.

## Rollback

Gỡ dòng `hst-ribbon-mockup-gallery-combos` khỏi `series`.
