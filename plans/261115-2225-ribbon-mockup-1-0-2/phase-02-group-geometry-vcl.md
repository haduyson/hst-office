# Phase 2: hình học nhóm trong VCL (nút L/M/S, lưới 3 hàng, vạch, tên nhóm)

Người làm: agent VCL. Ước lượng: 10 giờ (luật 1 h, C++ 6 h, 2 lần dựng `--modules vcl`, kiểm 2 h). Phụ thuộc: P0.

## Bối cảnh (đã kiểm)

- `hst-ribbon-adaptive-grid.patch` đã có lưới 3 hàng 24/2 px, nhãn lớn ngắt 2 dòng (`LABEL_WRAP = 62`, `F/vcl/inc/HstRibbonGrid.hxx:27`), nút lớn có menu
  chia hai vùng (`ImplToolItem::GetDropDownRect`), xếp nút lớn thành cột ở M/S (`stackLargeButtons`, `F/vcl/source/control/HstRibbonLadder.cxx:250-344`),
  ẩn nhãn ở S (`HstRibbonLadder.cxx:95, 178`).
- `F/vcl/inc/HstRibbonGrid.hxx` và `ribbon_layout_rules.py` vẫn mang luật "nút nhỏ giữ 2 hàng" ở bậc L (gap list G03), nên `.ui` không tác giả được bố cục
  3 hàng có chữ ở L như hình mẫu (Bảng tạm, Chỉnh sửa, Văn bản).
- Ảnh 1920 hiện tại (`/data/hst-agents/home-align/before/writer-1920-Trang_đầu.png`): "Sao chép định dạng" là nút lớn, Chỉnh sửa lệch hàng, khoảng trống trong nhóm.

## Yêu cầu (số đo trong `reference/mockup-expected.json` › `geometry_px`)

1. **Luật trước (giờ đầu, mở khóa P7):** `scripts/patches/ribbon_layout_rules.py` cho phép ở bậc L: cột 3 hàng nút nhỏ có nhãn (24 px, cách 2 px), hàng
   định dạng 2 hàng (`rows2`) cho nhóm có ô chọn; vẫn cấm cột so le và nút nhỏ đứng một mình. `check-ribbon-layout.py --tree` theo luật mới;
   `--shots` thêm đo: thân 106, đường tên nhóm ±1 px giữa thẻ, banner (P4) và vạch 1 px.
2. Nút lớn: icon 24 px căn giữa ô 32 px, đệm trên 5 px; nhãn tối đa 2 dòng, cao dòng 15 px, ngắt ở dấu cách cân nhất theo số ký tự (thuật toán
   `twoLines` của spec dòng 481–483: không ngắt khi ≤ 7 ký tự hoặc một từ), bề rộng ≥ 42 px; ▾ là "ký tự" cuối dòng 2 (nhãn 1 dòng có menu thì ▾ ở dòng 2 riêng).
   Bỏ giới hạn cố định 62 px; giữ hằng số làm trần 72 px cho nhãn rất dài.
3. Nút M: icon 16 + nhãn bên phải, đệm 4 px, khoảng icon–nhãn 5 px; nút split nhỏ có vùng ▾ 12 px. Nút S: chỉ icon, ô 22 px. Lưới: cột chia đều
   `ceil(n/3)` cột, `ceil(n/cols)` nút mỗi cột, đổ trên→dưới rồi trái→phải (spec `grid()`, dòng 490–491).
4. Nhóm: đệm trái/phải 4 px; vạch ngăn 1 px màu theo theme (mẫu `#c4c4c4`) từ y+6 tới đáy−6; tên nhóm ở dải 18 px, cách nội dung 4 px; nút ↘ 15 × 15
   ở góc phải dải tên (tên chừa 18 px bên phải khi có ↘).
5. Nút nhóm thu (C): cao 98 px, rộng ≥ 48 px, icon lớn của lệnh đầu, nhãn tên nhóm tối đa 84 px rồi xuống dòng, ▾ sau nhãn, đáy nhãn trên đường tên nhóm.
   Nút này do `PriorityMergedHBox::HstGroupButton` tạo (`PriorityMergedHBox.cxx:330-353`, tệp của P1): P2 chỉ cung cấp hàm vẽ/đo trong
   `HstRibbonPaint.cxx`, P1 gọi. Hợp đồng ghi trong `HstRibbonPaint.hxx`.
6. Mọi hằng số là px logic × `GetDPIScaleFactor()`, làm tròn một lần ở chỗ dùng.

## Tệp sở hữu

`vcl/source/window/toolbox.cxx`, `vcl/source/window/toolbox2.cxx`, `vcl/inc/toolbox.h`, `include/vcl/toolbox.hxx`, `vcl/source/control/HstRibbonLadder.cxx`,
`vcl/inc/HstRibbonLadder.hxx`, `vcl/inc/HstRibbonGrid.hxx`, `vcl/source/control/HstRibbonPaint.cxx`, `include/vcl/HstRibbonPaint.hxx` (patch mới
`hst-ribbon-mockup-geometry.patch`); `scripts/patches/ribbon_layout_rules.py`, `scripts/patches/check-ribbon-layout.py`;
`tests/unit/test_ribbon_grid.py`, `test_ribbon_layout_rules.py`, `test_ribbon_caption_style.py`, `test_ribbon_group_gaps.py`, `test_ribbon_group_button.py`,
`test_ribbon_labels_arrange.py`.
Không sửa: `vcl/source/control/button.cxx` (nhánh `fix/ribbon-home-alignment`), `PriorityMergedHBox.cxx` (P1).

## Bước

1. Luật + `check-ribbon-layout` + unit test; push sớm nhánh con, báo P7 (khoảng 1 giờ sau khi bắt đầu).
2. `HstRibbonGrid.hxx`: hàm thuần cho nhãn 2 dòng và lưới (unit test dựng bằng trình dịch như `test_ribbon_banner_geometry.py`).
3. `toolbox.cxx`: đo/vẽ nút lớn và split theo hàm thuần; `HstRibbonLadder.cxx`: bậc M/S và stack.
4. `HstRibbonPaint.cxx`: vạch, dải tên, nút nhóm C.
5. fresh-apply (thư mục riêng), dựng `--modules vcl`, phủ lên gói, chụp Writer Trang đầu/Chèn 1366/1485/1920, so bề rộng nhóm với `group_widths` (dung sai ±6 px mỗi nhóm
   trước khi có P3/P7).

## Kiểm

Unit đủ; `check-ribbon-layout.py --tree` 0 lỗi trên cây có P2+P7; ảnh: nút L/M/S đúng số đo bảng 4.1 của plan (đo bằng `ribbon_mockup_geometry.py` của P8).

## Rủi ro

- `toolbox.cxx` dùng cho mọi thanh công cụ: mọi nhánh mới chỉ chạy khi toolbox là của ribbon (cờ grid/ribbon có sẵn, opt-in). Kiểm thêm thanh công cụ thường
  của Writer (chế độ "Đơn") không đổi ảnh.
- Windows vẽ nền nút theo theme (`ControlType::Toolbar`), viền hover có thể ăn 1 px: đo trên HST5 ở P9, chỉnh đệm bằng hằng số riêng cho win nếu cần.
- 150 %: nhãn 2 dòng 15 px × 1,5 = 22,5 → làm tròn mỗi dòng khác nhau; dùng chiều cao dòng làm tròn một lần.

## Rollback

Gỡ dòng `hst-ribbon-mockup-geometry` khỏi `series` (phải gỡ cả P7 vì `.ui` mới dựa vào luật 3 hàng); revert luật Python.
