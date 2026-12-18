---
title: "Ribbon 1.0.2 đúng hình mẫu đã duyệt"
description: "Đưa ribbon của Writer, Sheets, Slides, Draw về đúng hình mẫu 1.0.2: chuỗi thu gọn cố định, hình học 106 px, banner, chế độ gọn, tooltip; cổng duyệt bằng ảnh thật cạnh hình mẫu."
status: pending
priority: P1
effort: 62h
branch: rc/1.0.2-batch5 (tích hợp ở feat/ribbon-mockup-102)
tags: [ribbon, notebookbar, banner, 1.0.2, release-blocker]
created: 2026-11-15
---

# Ribbon 1.0.2 đúng hình mẫu đã duyệt

Trạng thái: **bản nháp chờ điều phối duyệt** (15/11/2026 22:45, Asia/Saigon). Chỉ là kế hoạch, chưa sửa mã, chưa dựng.
Nền: `rc/1.0.2-batch5` @ `080291a8`. Cây tham chiếu đã áp đủ series tới `hst-ribbon-g10-menus.patch`:
`/data/hst-agents/integrator-102/fresh` (gọi tắt là **F**; `/data/hst-office-build/src/lo` cũ hơn batch5 183 commit, không dùng).
Đặc tả: [`spec-mockup.html`](spec-mockup.html). Số đo và ảnh hình mẫu chụp lại bằng Chromium headless: [`reference/`](reference/)
(`mockup-expected.json`, 15 ảnh PNG, script `render-mockup*.py`).

## 1. Kết luận chính (đã kiểm trên mã, không suy đoán)

1. **Hình mẫu không mới.** Phần thân của `spec-mockup.html` giống từng byte bản v2 `scratchpad/ribbon-103-mockup/ribbon-1-0-3.html`
   mà `plans/261114-1130-ribbon-adaptive/plan.md` đã nhắm. Dữ liệu thang của hình mẫu đã nằm trong
   `data/ribbon/adaptive-ladders.json` và sinh ra `F/vcl/inc/HstRibbonLadders.hxx:38` (Trang đầu, khớp 13/13 bước).
   Riêng thẻ Chèn lệch một bước: mã có `["gdInsertText","M"]` đứng đầu (`HstRibbonLadders.hxx:43`), hình mẫu cho nhóm Văn bản
   thang `L,S,C`, không có M.
2. **Ribbon thật lệch hình mẫu vì bộ máy, không vì dữ liệu.** Hàm chọn bậc của hình mẫu (`solve`, spec dòng 568–574) là đúng
   `hst::ribbon::select()` (`F/vcl/inc/HstRibbonScaling.hxx:104-150`): đi theo chuỗi, bỏ bước không tiết kiệm, dừng khi vừa.
   Nhưng `PriorityMergedHBox::HstApplyLadder` sau đó còn:
   - thay kết quả bằng `fitByPriority()` khi hàng đã vừa (`F/vcl/source/control/PriorityMergedHBox.cxx:524-537`), tức mở lại nhóm theo
     mức dùng, trái chuỗi; báo cáo regrow-chain đã đo được thuật toán này tự lật nhãn (Bảng tạm có nhãn ở 1366 nhưng mất ở 1485);
   - cộng thêm 3 ô xem trước (3 × 106 px) vào bậc L và 1 ô vào bậc M của nhóm có `hexpand` (Kiểu) (`PriorityMergedHBox.cxx:476-484`),
     nên ở 1920 px Kiểu bị thu thành "Kiểu ▾" (ảnh `/data/hst-agents/home-align/before/writer-1920-Trang_đầu.png`);
   - chạy `fitByPriority` lần nữa cho các nhóm còn hiện sau khi gập (`PriorityMergedHBox.cxx:615-636`).
3. **Nhóm thật rộng hơn hình mẫu.** Ở 1920 px nhóm Phông chữ của Writer rộng khoảng 430 px (hình mẫu 294 px): ô phông khoảng 175 px
   (mẫu 128), ô cỡ khoảng 98 px (mẫu 46). Ribbon cao 165 px tính cả hàng thẻ (`F/sfx2/source/notebookbar/NotebookbarTabControl.cxx:1072`),
   thân khoảng 123–130 px, hình mẫu 112 (3 + 106 + 3). Vì vậy thử "chuỗi cố định" trên nhánh `feat/ribbon-regrow-chain` mà không sửa
   bề rộng đã làm 56 lệnh mới mất nhãn: chuỗi đúng nhưng nhóm quá rộng nên phải đi sâu hơn trong chuỗi.
   **Hệ quả cho kế hoạch: sửa hình học trước hoặc cùng lúc, đo bề rộng thật, rồi mới bật chuỗi thuần.**
4. **Phần lớn khung đã có, cần chỉnh cho khớp số đo:** banner theo bề rộng cửa sổ (`F/include/vcl/HstBannerGeometry.hxx:156-167`),
   chế độ gọn 80 px và ribbon nổi (`HstRibbonCompact.cxx:55`, `F/vcl/source/control/HstRibbonDrop.cxx`), hàng lệnh nhanh
   (`data/ribbon/quick-rows.json`), lưới 3 hàng và nhãn 2 dòng (`hst-ribbon-adaptive-grid.patch`, `F/vcl/inc/HstRibbonGrid.hxx:27`
   LABEL_WRAP 62), tooltip giàu (`hst-ribbon-rich-tooltips.patch`, nhưng "vị trí không đổi": chưa hiện dưới mép ribbon).
5. **Lỗi tiềm ẩn khi thân về 106 px:** `slotFor()` trừ lề dọc 2 px mỗi bên (`HstBannerGeometry.hxx:113-122`), nên trong thân 106 px banner
   ở 1920 chỉ còn 353 × 102, không phải 360 × 104 như đặc tả. Phase 4 phải sửa.
6. **Hình mẫu tự nó không đạt "≥ 95 %" ở mọi nơi:** Chèn 1485 dùng 92,6 %, Chèn 1920 dùng 86,5 % (mọi nhóm đã ở L). Tiêu chí đo được
   thay thế: chuỗi "tối thiểu" (lùi bước cuối cùng đã áp thì không còn vừa) và ≥ 95 % ở những ô mà hình mẫu đạt ≥ 95 %.

## 2. Phạm vi và giả định

- **Hình mẫu chỉ đặc tả Writer, thẻ Trang đầu và Chèn** (`TABS` chỉ có `home`, `insert`, spec dòng 418–463; bấm thẻ khác báo
  "giữ như ribbon cũ", dòng 666). Hai thẻ này phải khớp **đúng vectơ bậc** ở 1366/1485/1920 (mục 4.2).
- **Giả định A1 (cần chủ sở hữu xác nhận, D1):** mọi thẻ khác của Writer và mọi thẻ của Sheets, Slides, Draw theo **cùng luật** của
  hình mẫu: thân 106 px, một đường tên nhóm, đệm 4 px, vạch 1 px, L→M→S→C, lưới 3 hàng, nhãn 2 dòng, ô phông 128/46, banner, chế độ gọn,
  tooltip. Thứ tự chuỗi theo luật (phase 1, mục "Luật chuỗi"): thư viện thu trước, nhóm định dạng thu sau cùng. Không có vectơ
  bậc cố định cho các thẻ đó; tiêu chí là bất biến (mục 4.3) cộng duyệt ảnh.
- **Giả định A2:** "rộng cửa sổ W" là bề ngang ngoài của cửa sổ do `SetWindowPos`/xdotool đặt, đúng như `windowSlotWidth` dùng
  `SystemWindow::GetSizePixel()` (`NotebookbarTabControl.cxx:603-604`).
- **Giả định A3:** chỉ đổi HÌNH THỨC; mỗi ứng dụng giữ lệnh riêng (quy tắc chung). Ngoại lệ là lệnh hình mẫu không có trên Trang đầu của Writer
  (D5).
- Không làm: thanh tiêu đề tự vẽ (G19), trang In trong Tệp tin, thư viện kiểu ảnh/bảng.

## 3. Các phase

Một nhánh tích hợp `feat/ribbon-mockup-102` (Lead). Mỗi phase là một nhánh con `rm102/pN-…` từ batch5, **một patch mới riêng**,
sửa **tập tệp nguồn LibreOffice rời nhau**, nên các patch giao hoán và dựng `--modules` riêng được. Thứ tự dòng trong `series` chốt trước
(phase 0), Lead gộp vào nhánh tích hợp rồi mới `train add`.

| # | Phase | Người làm | Tệp chính (sở hữu độc quyền) | Phụ thuộc | Giờ |
|---|---|---|---|---|---|
| 0 | [Nền, đo bề rộng thật, chốt series](phase-00-baseline-measure-and-integration-contract.md) | Lead (engine) | `hst-ribbon-dump-widths.patch` mới | `fix/ribbon-home-alignment` đã gộp hoặc đã khai báo tệp | 3 |
| 1 | [Bộ máy: chuỗi thuần như hình mẫu](phase-01-engine-fixed-chain.md) | Engine | `PriorityMergedHBox.cxx/.hxx`, `HstRibbonRegrow.hxx`, `HstRibbonScaling.hxx`, `adaptive-ladders.json` + bộ sinh | P0 | 6 |
| 2 | [Hình học nhóm: nút L/M/S, lưới, vạch, tên nhóm](phase-02-group-geometry-vcl.md) | VCL | `toolbox.cxx`, `toolbox2.cxx`, `HstRibbonLadder.cxx`, `HstRibbonGrid.hxx`, `HstRibbonPaint.cxx`, `ribbon_layout_rules.py`, `check-ribbon-layout.py` | P0 | 10 |
| 3 | [Thư viện Kiểu 96 px, ô phông 128 / cỡ 46](phase-03-styles-gallery-and-font-boxes.md) | svx | `StylesPreviewWindow.cxx/.hxx`, `tbcontrl.cxx` | P0, home-align | 6 |
| 4 | [Khung: thân 106, banner, Tệp tin, thẻ tài liệu](phase-04-ribbon-frame-body-banner.md) | sfx2 | `NotebookbarTabControl.cxx/.hxx`, `HstBannerGeometry.hxx`, `tabctrl.cxx`, `documenttabbar.cxx` | P0 | 5 |
| 5 | [Chế độ gọn Ctrl+F1, ribbon nổi, hàng lệnh nhanh, QAT](phase-05-compact-mode-overlay-quick-row.md) | sfx2-compact | `HstRibbonCompact*.cxx/.hxx`, `HstRibbonDrop.cxx`, `quick-rows.json`, `notebookbarshortcuts.xml` ×4 | P0; P4 cho số đo hàng thẻ | 6 |
| 6 | [Tooltip dưới mép ribbon, câu mô tả, chuỗi vi](phase-06-tooltips-and-strings.md) | strings | `HstRibbonTooltip.cxx/.hxx`, `help.cxx` (nếu cần), `tooltip-descriptions.json`, `l10n/vi-overrides.jsonl` | P0 | 5 |
| 7 | [Nội dung .ui theo ứng dụng (4 agent song song)](phase-07-app-ui-content.md) | W / S / I / D | mỗi agent một `notebookbar.ui` | P0, P2 (luật), P3 (độ rộng ô) | 5+4+4+3 |
| 8 | [Công cụ kiểm và bảng ảnh so sánh](phase-08-verification-tools-contact-sheets.md) | Tester | `tests/runtime/check-ribbon-mockup.py` và các tệp kiểm mới | không (bắt đầu ngay) | 6 |
| 9 | [Tích hợp, train, ma trận Linux/Windows/DPI](phase-09-integration-trains-matrix.md) | Lead | `series`, keytips sinh lại, `docs/design/ribbon-ux-1.0.2.md` | P1–P8 | 8 |
| 10 | [Cổng duyệt cuối của chủ sở hữu](phase-10-owner-gate-release.md) | Lead + điều phối | ảnh trong `gate/` của plan | P9 | 2 + chờ duyệt |

Tổng công: khoảng 62 giờ-agent; đường găng khoảng 40 giờ đồng hồ (mục 7).

### Đồ thị phụ thuộc

```text
home-align (đang làm) ─┐
P8 (công cụ) ──────────┼───────────────────────────────┐
P0 ─┬─ P1 (bộ máy) ────┤                               │
    ├─ P2 (hình học) ──┼─ P7W/P7S/P7I/P7D (.ui) ──┐    │
    ├─ P3 (svx) ───────┘                          ├─ P9 (train, ma trận) ─ P10 (chủ sở hữu duyệt) ─ dựng phát hành
    ├─ P4 (khung) ─ P5 (gọn) ─────────────────────┤
    └─ P6 (tooltip, chuỗi) ───────────────────────┘
```

P0 và P1 cùng sửa `PriorityMergedHBox.cxx` nên do **một** agent làm nối tiếp (patch P1 đứng sau patch P0). Ngoài cặp đó, không hai phase nào sửa cùng tệp.
P1–P6 và P8 chạy song song ngay sau P0. P7 cần luật 3 hàng của P2 (bước 1 của P2, khoảng 1 giờ) và số đo ô phông của P3.

## 4. Tiêu chí chấp nhận đo được

Đo trên gói dựng từ train, `vi_VN`, 100 % (96 DPI) trừ khi ghi khác. Dung sai ±1 px cho kích thước, ±2 px cho vị trí, trừ khi ghi khác.
Nguồn số: `reference/mockup-expected.json`.

### 4.1 Hình học chung (mọi ứng dụng, mọi thẻ, mọi bề rộng)

| Hạng mục | Giá trị |
|---|---|
| Hàng thẻ | 35 px |
| Thân ribbon | 106 px giữa hai dải trắng 3 px (tổng 112); từ đỉnh hàng thẻ tới đỉnh thanh thẻ tài liệu: **147 px** |
| Thanh thẻ tài liệu | 32 px, luôn hiện |
| Nhóm | đệm 4 px hai bên; vạch ngăn 1 px, cách đỉnh và đáy thân 6 px; nội dung 76 px; tên nhóm ở dải 18 px cách nội dung 4 px; **đường chân chữ tên nhóm giống nhau ±1 px giữa mọi thẻ và 4 ứng dụng** |
| Nút lớn (L) | icon 24 px trong ô 32 px; nhãn ≤ 2 dòng, cao dòng 15 px, ngắt ở dấu cách cân nhất; ▾ cuối dòng 2; rộng ≥ 42 px; nút có menu chia 2 vùng bấm |
| Nút vừa (M) / nhỏ (S) | icon 16 px; hàng 24 px, cách 2 px, 3 hàng (y = 4, 30, 56 trong thân); M có nhãn bên phải, S chỉ icon; không cột so le |
| Ô phông / ô cỡ | 128 px / 46 px (gtk3: xem D9), xếp 2 hàng |
| Thư viện Kiểu (Writer) | ô 96 × 74 px, 1 dòng tên ngắn; L 6 ô, M 4 ô, S 3 ô, rồi "Kiểu ▾"; cột cuộn 16 px (▴ ▾ thêm) |
| Nhóm thu (C) | một nút cao 98 px, icon + "Tên nhóm ▾" trên đường tên nhóm; bấm mở cả nhóm ở bậc L ngay dưới |
| Tooltip | dòng 1 in đậm "Tên (Phím tắt)", dòng 2 câu tiếng Việt; rộng ≤ 300 px; mép trên = mép dưới ribbon + 2 px; trễ 450 ms ±100 |
| Chế độ gọn | dải 80 px = hàng thẻ 35 + hàng lệnh 45; nút lệnh nhanh cao 30 px, icon 16 + nhãn; banner 260 × 75 đứng ngang 2 hàng, đỉnh y = 2–3 px; ribbon nổi bắt đầu ngay dưới hàng thẻ, kết thúc trước banner (rộng W − 276 px), Esc đóng |
| Trang Tệp tin | phủ dưới hàng thẻ; banner giữ ở góc trên phải |
| Đơn điệu | quét 1100→1920 px bước 10: không nhóm nào lên bậc lớn hơn khi cửa sổ hẹp lại (58 thẻ) |
| Chuỗi tối thiểu | tại mọi bề rộng, lùi bước cuối đã áp thì hàng không còn vừa |

### 4.2 Banner và Writer (đúng vectơ hình mẫu)

| W | Banner (rộng × cao) | Writer ▸ Trang đầu (Bảng tạm, Phông chữ, Đoạn văn, Kiểu, Chỉnh sửa, Tiện ích Việt) | Writer ▸ Chèn (Trang, Bảng, Minh họa, Liên kết, Chú thích, Đầu/chân trang, Văn bản, Ký hiệu) | Dùng chỗ (Trang đầu / Chèn) |
|---|---|---|---|---|
| 1366 | 260 × 75 | S, L, S, S (3 ô), L, M | L, L, L, M, L, M, S, S | ≥ 98 % / ≥ 95 % |
| 1485 | 269 × 77–78 | L, L, S, S (3 ô), L, M | L, L, L, M, L, M, S, L | ≥ 99 % / chuỗi tối thiểu |
| 1920 | 360 × 104 | L, L, L, M (4 ô), L, L | tất cả L | ≥ 95 % / tất cả L |
| 1920 @150 % (1280 logic) | 390 × 113 thiết bị (260 × 75 logic) | S, L, S, S, L, S | L, L, L, S, L, M, S, S | chuỗi tối thiểu |
| gọn (mọi W) | 260 × 75 | hàng lệnh: Dán, Cắt, Sao chép, Đậm, Nghiêng, Gạch chân, Căn giữa, Gạch đầu dòng, Tìm, Văn bản hành chính | hàng lệnh 12 lệnh theo hình mẫu (D8) | — |

Ở 1366: không nhóm nào ở C trên Trang đầu và Chèn của Writer. Ở 1485: Trang đầu đủ chữ ngoài nút định dạng; Chèn chỉ 6 nút nhỏ của Văn bản mất chữ.
Ở 1920: không lệnh nào ngoài nhóm định dạng là icon trơ (`check-ribbon-labels.py`).

### 4.3 Sheets, Slides, Draw và các thẻ khác của Writer (luật, không vectơ)

| Bất biến | 1366 | 1485 | 1920 |
|---|---|---|---|
| Hình học 4.1 | đạt | đạt | đạt |
| Banner | 260 × 75 | 269 × 77–78 | 360 × 104 |
| Trang đầu: số nhóm ở C | 0 (D4: tối đa 1, chỉ thư viện) | 0 | 0 |
| Thư viện (Kiểu ô của Sheets, chủ đề Slides) thu trước nhóm khác | đạt | đạt | đạt |
| Lệnh trơ ngoài nhóm định dạng | — | ≤ bản train 028 trên từng thẻ | 0 trừ danh sách cho phép hiện có |
| Đơn điệu, chuỗi tối thiểu | đạt | đạt | đạt |

### 4.4 Kiểm thử phải xanh

`check-ribbon-mockup.py` (mới, P8) 0 lỗi; `check-ribbon-home-fit.py` (kỳ vọng cập nhật ở P8) đạt hết; `check-ribbon-labels.py` (bắt cả nút ▾ chỉ còn icon);
`check-keytips-office-parity` 59/59 Linux, `check-windows-keytips-office-parity` 10/10; `check-ribbon-tabs`, `-chevron`, `-equal-height`, `-banner`;
`check-ribbon-layout.py --tree` và `--shots` 0 lỗi; `gla11y-fresh-tree.sh` 0 lỗi nghiêm trọng; fresh-apply 0; unit test đủ; `check-authored-lines.py` 0.

## 5. Bộ ảnh so sánh (cổng cuối)

Ma trận: 4 ứng dụng × {1366, 1485, 1920} × {Trang đầu, Chèn} ở chế độ đầy đủ, cộng Writer gọn và ribbon nổi (1366, 1920), Tệp tin (1366),
tooltip (1366), nhóm thu mở ra (1100), Windows 150 % (1920 vật lý). Mỗi tấm: **trên** là ảnh hình mẫu cùng bề rộng (Writer; với Sheets/Slides/Draw là
ảnh Writer cùng bề rộng làm thước hình học), **dưới** là ảnh thật Linux gtk3, **thứ ba** là ảnh thật Windows HST5, kèm bảng số đo tự động (thân, đường tên
nhóm, banner, vectơ bậc, % chỗ). Sinh bằng `ribbon_mockup_contact.py` (P8), lưu ở `plans/261115-2225-ribbon-mockup-1-0-2/gate/`. Chi tiết: phase 10.

## 6. Rủi ro chính (chi tiết trong từng phase)

| Rủi ro | Khả năng × tác động | Giảm thiểu |
|---|---|---|
| Phông thật (Segoe UI 9 pt trên Windows, phông UI gtk3) rộng hơn Noto Sans của hình mẫu, vectơ bậc lệch một nấc | Cao × Cao | P0 đo bề rộng thật trên cả hai nền; P1 mô phỏng chuỗi ngoại tuyến với số đo thật trước khi dựng; chỉnh đệm trong dung sai; nếu vẫn lệch, chủ sở hữu chọn (D9) |
| gtk3: ô phông/cỡ là GtkComboBox gốc, bề rộng tối thiểu theo theme (ô cỡ 46 px có thể không đạt) | Cao × Vừa | P3 đặt `width-chars`/CSS cho ô trong notebookbar; dự phòng ô cỡ ≤ 56 px trên gtk3 (D9) |
| Windows: VCL win vẽ nút toolbar theo theme hệ thống (đệm khác gtk3), icon 150 % lấy ảnh @2x | Vừa × Cao | ma trận HST5/HST3 100 % và 150 % ở P9; mọi hằng số nhân `GetDPIScaleFactor()`; kiểm `lround` ở biên |
| DPI 150 %: làm tròn tích lũy làm thân 106 × 1,5 = 159 lệch 1 px giữa thẻ | Vừa × Vừa | chiều cao thân tính một lần từ logic × DPI (P4), các phần con tính từ cùng một gốc; kiểm đường tên nhóm ±1 px |
| macOS: VCL osx vẽ combo/nút bằng NSControl; Ctrl+F1 trùng phím hệ thống "bật/tắt điều hướng bàn phím" | Cao × Vừa | macOS chỉ là bằng chứng (CI `macos-ribbon-probe.yml`), không chặn cổng (D7); đề xuất ⌘⌥R như bộ tham chiếu trên Mac (D10) |
| Chuỗi thuần làm mất nhãn như lần regrow-chain | Vừa × Cao | không gộp P1 trước P2/P3/P7; cổng P1 là mô phỏng với số đo thật của bản đã có P2/P3/P7 (phase 9) |
| Đụng tệp với `fix/ribbon-home-alignment` (`vcl/source/control/button.cxx`, thư viện Kiểu) | Vừa × Vừa | P0 đọc diff nhánh đó; P3 bắt đầu sau khi nó gộp hoặc tiếp quản phần thư viện (mục phase 0) |
| `series` là tệp chung, train song song đòi tệp rời nhau | Cao × Thấp | mọi nhánh con chỉ thêm một dòng ở vị trí đã chốt; Lead gộp; train chạy nhánh tích hợp |
| Bỏ lệnh khỏi Trang đầu Writer làm lệch bảng KeyTip | Vừa × Vừa | Lead sinh lại `hst-ribbon-keytips-office.patch` một lần ở P9, có đồng ý của điều phối (nhánh keytips sở hữu tệp) |

## 7. Ước lượng và lịch (Asia/Saigon)

Tốc độ thật: train 40–90 phút, 2 train song song (tệp rời nhau), 5 slot Windows, dựng `--modules` 30–60 phút, kiểm cổng khoảng 15 phút.

| Mốc | Thời điểm dự kiến |
|---|---|
| P0 xong (số đo thật 4 ứng dụng × 3 bề rộng, series chốt) | 16/11 03:00 |
| P1–P6, P8 xong trên nhánh con, mỗi nhánh 1–2 lần dựng `--modules` | 16/11 12:00 |
| P7 (4 ứng dụng) xong, gla11y + check-ribbon-layout sạch | 16/11 15:00 |
| Train tích hợp 1 (Linux + Windows) | 16/11 15:00–16:30 |
| Ma trận Linux + vòng sửa 1 | 16/11 16:30–21:00 |
| Train 2 | 16/11 21:00–22:30 |
| Ma trận Windows HST5/HST3 100 % và 150 % | 16/11 22:30 – 17/11 03:00 |
| Vòng sửa 2 + train 3 (dự phòng) | 17/11 03:00–12:00 |
| Bảng ảnh cổng cuối gửi chủ sở hữu | 17/11 14:00 |
| Chủ sở hữu duyệt (phụ thuộc chủ sở hữu) | 17/11 chiều–tối |
| Dựng phát hành, smoke, nguồn cập nhật (chuẩn bị phát hành chạy song song từ 16/11) | 18/11 |
| Phát hành | 19/11, dự phòng 20/11 |

## 8. Rollback

Mỗi phase là một patch mới đứng cuối series, sửa tệp rời nhau: gỡ một dòng `series` (và revert commit nhánh con) là về hành vi batch5, không kéo theo phase khác,
trừ P7 phụ thuộc luật P2 (gỡ P2 thì gỡ cả P7). P1 có công tắc `HSTRibbon/CollapseLadder` sẵn có (`HstRibbonLadder.hxx:40-42`); thêm nhánh mã "chuỗi thuần" sau một
cờ cấu hình mới mặc định bật để có thể tắt mà không dựng lại (chi tiết phase 1). Patch sinh lại (ladders, tooltip, keytips) có bản cũ trong git.

## 9. Quyết định cần chủ sở hữu

| # | Câu hỏi | Mặc định nếu chưa trả lời |
|---|---|---|
| D1 | Thẻ khác và 3 ứng dụng kia theo cùng luật của hình mẫu (mục 2, A1)? | Có |
| D3 | QAT: hình mẫu có 6 nút (Mới, Mở ▾, Lưu ▾, Hoàn tác ▾, Làm lại ▾, In); quyết định G15 ngày 14/11 để mặc định 3 nút (Lưu, Hoàn tác, Làm lại) | Theo hình mẫu: 6 nút |
| D4 | Trang đầu của Sheets/Slides/Draw ở 1366: cho phép tối đa 1 nhóm thư viện ở C? | Mục tiêu 0, chấp nhận 1 (chỉ thư viện) |
| D5 | Writer Trang đầu bỏ các lệnh hình mẫu không có: Đổ bóng chữ, Trái sang phải, Phải sang trái, Tăng/Giảm khoảng cách đoạn (vẫn có trong hộp thoại ↘, menu Giãn dòng ▾ và Alt+Q); ở bậc S nhóm Đoạn văn còn 12 lệnh như hình mẫu (ẩn Thụt lề treo, Sắp xếp, Viền) | Theo hình mẫu |
| D6 | Thư viện Kiểu hiện tên ngắn (Thường, Văn bản, Tiêu đề 1, Tiêu đề 2, Tựa đề, Trích dẫn); tên kiểu trong tài liệu không đổi | Theo hình mẫu |
| D7 | Nền tảng ràng buộc cho vectơ đúng: Windows 100 % và Linux gtk3 100 %; Windows 150 % theo vectơ 1280 logic; macOS chỉ là bằng chứng | Như vậy |
| D8 | Hàng lệnh nhanh: hình mẫu nói "10 lệnh" nhưng dữ liệu thẻ Chèn của nó có 12 | Theo dữ liệu hình mẫu: 12 |
| D9 | Nếu phông thật làm lệch một nấc hoặc gtk3 không cho ô cỡ 46 px: chấp nhận lệch đã ghi (ô cỡ ≤ 56 px trên gtk3) hay cắt đệm thêm? | Cắt đệm trong dung sai; còn lệch thì hỏi lại kèm ảnh |
| D10 | macOS: thu gọn bằng ⌘⌥R (như bộ tham chiếu trên Mac) thay cho Ctrl+F1 | Có, kèm Ctrl+F1 khi hệ thống không chiếm |

D2 không còn là câu hỏi: hình mẫu ghi rõ ở 1485 thẻ Chèn chỉ bỏ chữ 6 nút nhỏ của Văn bản, nên bỏ bước `gdInsertText M` (`HstRibbonLadders.hxx:43`).

## 10. Câu hỏi chưa giải quyết

1. Nhánh `fix/ribbon-home-alignment` chưa có commit (worktree `/home/wt-ribbon-home-align` sạch ở `080291a8`); thấy nó đang thử `vcl/source/control/button.cxx`
   (`/data/hst-agents/home-align/vcl/source/control/`). Cần agent đó báo tập tệp cuối cùng trước khi P3 bắt đầu.
2. Phông UI thật của bản Linux (gtk3) là phông nào trên máy người dùng Ubuntu (Ubuntu, Noto Sans, DejaVu)? Kiểm thử dùng phông của máy dựng; chênh lệch được ghi ở P0.
3. `feat/ribbon-adaptive` (worktree `/home/wt-ribbon-adaptive`) và `feat/ribbon-regrow-chain` có còn agent giữ không? Kế hoạch này tiếp quản tệp của chúng; điều phối cần
   xác nhận để không ai sửa song song.
