# G10 (2): tách các nhóm ribbon quá lớn thành nút "Nhãn ▾"

Người viết: fullstack-developer. Nhánh `feat/ribbon-g10-menus`, worktree `/home/wt-ribbon-g10-menus`. Ngày 15/11/2026, giờ Asia/Saigon.

## Kết quả

Sáu nhóm quá lớn nay dùng nút có nhãn kèm menu ▾. Mọi id `gd…` giữ nguyên.

Nhánh đã đạt train 035 (đầu nhánh 0b0f678a, base batch5 @2c6eaefff9) trên cả Linux và Windows. Trên .deb của train 035, với thuật toán thu gọn hiện tại và không có regrow-chain:
- 1920 px: cả sáu nhóm có đủ nhãn;
- 1485 px: trong mỗi thẻ chỉ còn nhóm phải mất nhãn để vừa hàng.

KeyTip đúng trên Linux và Windows. Nhánh chưa được merge vào batch5; coordinator sẽ quyết.

| Ứng dụng ▸ Thẻ ▸ Nhóm | Sau khi tách |
|---|---|
| Writer ▸ Bố cục ▸ Sắp xếp (trước: 18 nút) | Vị trí ▾, Bao quanh văn bản ▾, Tiến lên ▾ (Tiến một, Nâng lên trên), Lùi xuống ▾, Căn chỉnh ▾, Nhóm ▾, Xoay ▾. "Vị trí và kích cỡ" giữ nhãn. Ngăn dẫn hướng thành nút lớn. "Chọn" chỉ còn ở Trang đầu ▸ Chọn ▾, như bộ tham chiếu; coordinator đã chấp nhận. |
| Writer ▸ Xem lại ▸ Thay đổi | Chấp nhận ▾ và Từ chối ▾ (mỗi menu có: thay đổi này / rồi chuyển tiếp / tất cả), cùng Trước và Tiếp có nhãn. |
| Sheets ▸ Bố trí trang ▸ Sắp xếp | Tiến lên ▾, Lùi xuống ▾, Căn chỉnh ▾, Nhóm ▾, Xoay ▾, Chọn, và Ngăn dẫn hướng (nút lớn). |
| Sheets ▸ Dữ liệu ▸ Phân tích | Một nút lớn "Phân tích dữ liệu ▾" chứa 10 phép kiểm định. |
| Vẽ ▸ Sắp xếp ▸ Sắp xếp | Ba nút lớn: Căn chỉnh, Tiến lên ▾, Lùi xuống ▾. |
| Vẽ ▸ Sắp xếp ▸ Xoay và lật | Ba nút lớn: Vị trí và kích cỡ, Xoay ▾, Biến đổi ▾. Menu Biến đổi có thêm mục "Chế độ biến đổi" (AdvancedMode). |

## Tệp đã thay đổi

So với `origin/rc/1.0.2-batch5`:
- `patches/libreoffice/hst-ribbon-g10-menus.patch`: mới, đứng cuối series. Patch gồm:
  - ba tệp notebookbar.ui;
  - 12 dòng trong `vcl/source/window/builder.cxx`: `hst-ribbon-description` của một ManagedMenuButton thành dòng thứ hai của tooltip;
  - các mục `.po` vi, `msgstr` rỗng;
  - suppression gla11y cho các mục menu lấy nhãn từ lệnh UNO.

  Hunk `.po` và `.suppr` nằm trong đoạn mà series để nguyên như tarball gốc.
- `l10n/vi-overrides.jsonl`: thêm 37 dòng (nhãn và câu mô tả, câu dài nhất 83 ký tự).
- `scripts/ribbon/build-keytips-parity.py`: thêm bảng `MENU_KEYS`, để nút ▾ giữ chữ khi chạy lại builder. Đã có coordinator đồng ý và agent ribbon xác nhận không đụng tệp này.
- `data/ribbon/keytips-office-parity.json` và `hst-ribbon-keytips-office.patch`: được sinh lại.
- `data/ribbon/tooltip-descriptions.json`: thêm 3 câu (AcceptTrackedChange, RejectTrackedChange, RotateLeft). `tooltip-inventory.json` và `hst-ribbon-tooltip-descriptions.patch` được sinh lại.
- `data/ribbon/adaptive-ladders.json`, chỉ thang writer pmhbReview, theo quyết định của coordinator: bước S của Ngôn ngữ đứng đầu các bước S, và trong fold Ngôn ngữ đứng trước Thay đổi. `hst-ribbon-adaptive-ladders.patch` được sinh lại, chỉ đổi hai dòng của ladder này. Không đổi thuật toán, không đổi thẻ khác.
- `tests/unit/test_ribbon_adaptive_scaling.py`: ghi ngoại lệ trên và thêm một bài kiểm cho nó.

Diff của `hst-ribbon-keytips-office.patch` (yêu cầu của coordinator):
- Bỏ các lệnh đã chuyển vào menu, nên không còn trên thẻ:
  - Writer Bố cục: ObjectAlign AA, TransformDialog PO, RotateRight AY, FormatGroup AG, WrapOn TW, BringToFront AF, SendToBack AE;
  - Writer Xem lại: AcceptTrackedChange A2, RejectTrackedChange J;
  - Sheets Bố trí trang: ObjectForwardOne AF, ObjectBackOne AE, ToggleObjectRotateMode AY, FormatGroup AG, ObjectAlign AA.
- Chữ mới cho các nút ▾, đúng các chữ cũ:
  - Writer Bố cục: PO, TW, AF, AE, AA, AG, AY;
  - Writer Xem lại: A2, J;
  - Sheets Bố trí trang: AF, AE, AA, AG, AY;
  - Sheets Dữ liệu: DA;
  - Vẽ Sắp xếp: AF, AE, AY.
- NextTrackedChange N chỉ đổi vị trí; số dòng của hunk đổi từ 490 thành 494.

Khi merge batch5 @4fe37a3a (zoom-labels), sinh lại cả bốn tệp được sinh ra; kết quả không đổi byte nào.

## Kiểm tra

Kiểm tra tĩnh trên 0b0f678a:
- fresh-apply2 (thư mục ra riêng): 0.
- gla11y: 0 lỗi; check-ribbon-layout: 0 lỗi.
- unit: tất cả OK, 11 bỏ qua, gồm test_ribbon_regrow và các bài ladder/scaling.
- `check-keytips-parity --tree`: 0 lỗi.
- tooltip inventory: đã khớp; `generate-ribbon-tooltips --check`: đã khớp.
- check-authored-lines: 0 lỗi.

check-ribbon-labels trên .deb 035, chỉ xét các nhóm đã tách:

| Nhóm | Train 019 (trước) | 1920 px | 1485 px |
|---|---|---|---|
| Writer Bố cục ▸ Sắp xếp | 18 lệnh trơ | PASS | nhóm ở trạng thái S, là nhóm duy nhất của thẻ mất nhãn |
| Writer Xem lại ▸ Thay đổi | 8 lệnh trơ | PASS | 11 lệnh trơ trên thẻ, bằng train 034 (ảnh chụp giống hệt) |
| Sheets Dữ liệu ▸ Phân tích | 10 lệnh trơ | PASS | PASS |
| Sheets Bố trí trang ▸ Sắp xếp | 9 lệnh trơ ở 1485 | PASS | là nhóm duy nhất của thẻ mất nhãn |
| Vẽ Sắp xếp và Xoay và lật | 6 lệnh trơ | PASS | PASS |

Điều đổi lại ở thẻ Xem lại, 1920 px: nút "Ngôn ngữ giao diện ▾" chỉ còn biểu tượng ▾. Đây là nhóm riêng của HST, bộ tham chiếu không có. "Ngôn ngữ văn bản" vẫn có nhãn.

Các bài khác:
- home-fit 88/88 trên .deb 035.
- tabs 41/41 và chevron 7/7, chạy trên bản 034 cộng overlay vcl của 0b0f678a.

KeyTip:
- Linux: check-keytips-office-parity đạt 59/59 trên .deb 035. Ảnh chụp KeyTip trên 031 cho thấy đủ chữ ở Writer, Sheets và Vẽ (thẻ Sắp xếp = A). Alt,A,DA mở menu Phân tích dữ liệu.
- Windows (HST5, MSI của train 031; tôi tự đặt khóa console 16:33–16:45 rồi đã xóa): đạt 8/8 lượt có ảnh chụp, gồm Alt,P,AF; Alt,A,DA; Alt,P,TW; Alt,R,A2; Alt,A,AY, và mỗi lượt mở đúng menu. check-windows-keytips-office-parity đạt 10/10.

Tooltip: nút ▾ hiện hai dòng, nhãn ở trên và câu mô tả ở dưới.

Ảnh bằng chứng, trong `/data/hst-agents/ribbon-g10-menus/`:
- trước và sau: `cmp-before-writer.png`, `cmp-after-writer.png`, `cmp-before-calc-draw.png`, `cmp-after-calc-draw.png`; `shots-031b/` (Writer Bố cục 1920); `shots-034/` và `shots-034o/` (Xem lại, trước và sau khi đổi thang); `cmp-review-1485.png`;
- KeyTip: `kt031/kt-linux-calc-draw.png`, `kt031/calc-ADA-crop.png`, `win/win-a.png`, `win/win-b.png`;
- tooltip: `tip-wrap.png`;
- log: `labels035.log`, `kt035.log`, `homefit035.log`, các thư mục `check-ribbon-*-034o`.

## Dọn dẹp

- Thư mục `D:\hst-test\ribbon-g10-menus` trên HST5 (image và MSI) đã xóa. Khóa console không còn.
- Xvfb `:247` do tôi bật đã tắt. Không còn tiến trình soffice nào của tôi.
- Còn giữ trong `/data/hst-agents/ribbon-g10-menus`: bản cài thử `deb035`, cây fresh và ảnh, để coordinator đối chiếu. Có thể xóa sau khi merge.

## Câu hỏi mở

1. KeyTip DA cho "Phân tích dữ liệu" là chữ tự chọn, vì ảnh chụp bộ tham chiếu không có add-in Analysis. Có ai kiểm được chữ thật không?
2. Có thống nhất "Bao quanh văn bản" cho cả các thẻ Ảnh và Hình của Writer (hiện ghi "Ngắt dòng văn bản") không? Việc này nằm ngoài phạm vi nên tôi chưa sửa.
3. check-ribbon-labels chưa bắt được nút ▾ đã mất nhãn (rộng hơn 40 px). Agent ribbon đã nhận sửa, nhưng phần việc 1.0.2 của họ đã xong. Ai sẽ làm việc này?
4. Tooltip của nút ▾ là tooltip thường hai dòng, không in đậm dòng đầu như tooltip giàu của các nút toolbox. Có cần làm cho giống không (đổi C++ trong 1.0.3)?
