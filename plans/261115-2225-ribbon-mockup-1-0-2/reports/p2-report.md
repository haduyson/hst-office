# P2: hình học nhóm và nút (L/M/S/C), lưới 3 hàng, vạch, tên nhóm, luật bố cục

Người làm: agent VCL (fullstack-developer). Nhánh `rm102/p2-geometry`, tách từ `origin/rc/1.0.2-batch5` @ `080291a8`, worktree `/home/wt-rm102-p2`.
Patch mới `patches/libreoffice/hst-ribbon-mockup-geometry.patch`, dòng 423 của series (sau `hst-ribbon-large-menu-labels.patch`, dòng 420).
Điều phối duyệt việc cherry-pick `fce43525` (home-align) làm nền; Lead bỏ commit trùng khi gộp. Trạng thái: **xong trên nhánh con**, commit cuối `a7863a0e`, Lead đã gộp toàn bộ vào `feat/ribbon-mockup-102`.

## Kết quả chính

- Ba lỗi so le chủ sở hữu báo đã sửa trên ảnh thật (gtk3, vi_VN, 100 %):
  - Nút menu lớn (Chọn, Hình dạng ▾) không còn vẽ ▾ cạnh icon. Nhãn tối đa 2 dòng, ▾ ở cuối dòng 2, và ▾ đứng riêng dòng 2 khi nhãn chỉ 1 dòng ("Dán", "Bảng").
  - Mọi nút lớn trong một thẻ có chung đỉnh icon và chung dòng nhãn. Cách làm: nút lớn luôn cao bằng nội dung nhóm (76 px), dòng nhãn tính theo icon chuẩn 24 px. Vì vậy icon Dán 32 px không đẩy nhãn xuống, và "Chọn" nằm cùng dòng với "Văn bản hành chính".
  - Tìm / Thay thế thẳng cột: nút M/S bắt đầu ở mép trái cột, icon đặt ở (4,4) ở cả nút có nhãn lẫn nút chỉ icon.
- Thân ribbon cao bằng nhau ở cả 4 ứng dụng: 124 px trước P4, đo trên bản `94687bd9`. Trước đó Sheets cao 140 vì một ô cửa sổ bị ẩn, đã sửa.
- Mọi vạch rộng 1 px. Tên nhóm cùng một dòng chữ giữa các thẻ và giữa Writer với Sheets (đo theo hàng điểm ảnh). Sheets thấp hơn 2 px ở đỉnh vạch: nguyên nhân là hộp gốc trong .ui (đã chuyển Lead → P7 Sheets), không phải khung nhóm.

## Tệp đã sửa (đều thuộc phase 2)

| Tệp | Nội dung |
|---|---|
| `vcl/inc/HstRibbonGeometry.hxx` (mới, trong patch) | Hằng số hình mẫu (px logic, đổi ra px thiết bị một lần ở chỗ dùng). `firstLineWords` (twoLines của spec: không ngắt khi ≤ 7 ký tự hoặc 1 từ, trần 72 px). `largeButton`, `smallButtonWidth`, `foldedButton`, `twoRowGap`, `imageTextGap` |
| `vcl/inc/HstRibbonGrid.hxx` | Lưới M/S: ceil(n/3) cột × ceil(n/cột) nút (4 nút thành 2+2); nhóm tác giả 3 hàng (`contentRows`); LABEL_WRAP = 72 |
| `vcl/source/window/toolbox.cxx` | Nút ribbon (chỉ toolbox owner-draw của notebookbar) đo và vẽ theo hình mẫu. L: 76 px, ≥ 42 px, nhãn 2 dòng, ▾ cuối dòng 2. M/S: cao 24, icon ở (4,4), phần ▾ 12 px. Toolbox ribbon chỉ cao bằng nút và ô cửa sổ đang hiện |
| `vcl/source/control/HstRibbonLadder.cxx` | Khung nhóm (đệm 4, khe 2, dải tên 18 ở đáy, chữ căn giữa, vạch 1 px cách thân 6, nhóm phủ hết chiều cao). Nút menu lớn cùng dòng icon/nhãn. Nhóm 2 hàng giãn đều (icon +13/+46). Nút lớn đứng một mình ở M giữ L. Luật few không áp ở M. Bảng `keepsLarge`, `alternativeLayouts` (có cờ imageLeft), `statesShown`. Menu button image-top xếp cột ở M/S (ảnh trái, sc_) |
| `include/vcl/HstRibbonPaint.hxx`, `vcl/source/control/HstRibbonPaint.cxx` | `FoldedButtonSize` / `DrawFoldedButton` cho nút C (98 px, tên ≤ 84 px, 2 dòng cân, ▾). Lead dùng trong patch 423a |
| `scripts/patches/ribbon_layout_rules.py` | Cho nhóm 3 hàng ở L (tên nhóm hàng 3, nhận cả GtkBox tên + ↘). Luật mới `stagger` (lấp cột từ trên, cột sau không nhiều hơn cột trước) và `tall` (nút lớn phủ 3 hàng). `KEEP_LARGE` miễn luật few |
| `scripts/patches/check-ribbon-layout.py` | `--shots` đo thân (`--body`, mặc định 106), dòng tên nhóm ±1 px giữa các ảnh, vạch 1 px cách 6 px |
| `tests/unit/test_ribbon_layout_rules.py`, `test_ribbon_layout_shots.py` (mới), `test_ribbon_mockup_geometry.py` (mới) | Test luật, phép đo ảnh tổng hợp, test biên dịch header thuần bằng g++ và test nối dây trong patch |

Không sửa `button.cxx` hay `PriorityMergedHBox.cxx`. Thuộc tính .ui `hst-ribbon-keep-large` / `hst-ribbon-states` không dùng được: VclBuilder chuyển thuộc tính lạ cho `Window::set_property`, và hàm này bỏ qua khóa lạ. Vì thế dữ liệu theo id nằm trong các bảng C++, P7 không phải gắn gì.

## Kiểm

- Unit: `test_ribbon_mockup_geometry`, `test_ribbon_grid`, `test_ribbon_layout_rules`, `test_ribbon_layout_shots`, `test_ribbon_caption_style`, `test_ribbon_group_gaps`, `test_ribbon_group_button`, `test_ribbon_labels_arrange`: 46 test, đạt.
- `check-authored-lines.py`: 0 lỗi. `check-ribbon-layout.py --tree` trên cây fresh của nhánh: 0 lỗi luật.
- fresh-apply (`/data/hst-agents/rm102/p2/fresh`): exit 0.
- Dựng `--modules vcl,Library_merged` (VM103) đạt: `9398ae4a`, `c7fb4b1e`, `74a2063a`, `ac78d45f`, `c1008020`, `94687bd9`. Các commit sau đó (`eb6a1cd0` → `a7863a0e`) chưa dựng riêng. Theo điều phối, VM103 chỉ dành cho bản tích hợp và train, nên tôi đã hủy job `q261116-030754-d045`. Bản dựng xác minh sẽ là train tích hợp (tip `22a10e7a` hoặc mới hơn).
- Ảnh thật (gói batch5 `3f3a7555` phủ overlay, Xvfb :92, gtk3): trước ở `/data/hst-agents/rm102/p2/shots-before`, sau ở `shots-9468` (4 ứng dụng × 1366/1485/1920 × Trang đầu/Chèn). Kết quả đo ở `check-9468.txt`.

## Thêm sau khi các P7 làm .ui (theo quyết định chủ sở hữu 16/11 00:45: nhãn khớp bộ tham chiếu)

- `keepsLarge()`: Writer/Sheets Hộp văn bản; Sheets Đầu trang và chân trang, Sắp xếp và lọc, Tìm và chọn, Tách văn bản thành cột, Tùy chọn tính toán; Slides Trang chiếu mới, Hình dạng, Ảnh, 3 nút lớn của Văn bản. Id dùng chung giữa các ứng dụng được phân biệt bằng một id anh em mà chỉ ứng dụng đó có.
- Nhóm có nút trong `keepsLarge` không bị luật few. Luật few không áp ở M, và ở bản Python chỉ áp cho nhóm 2 hàng.
- `alternativeLayouts()`: Writer Đoạn văn S, Minh họa M; Sheets Căn chỉnh S, Ô M (cờ imageLeft); Slides Văn bản S.
- `statesShown()`: Sheets Kiểu (thư viện ở L, "Kiểu ô ▾" ở M/S). `keepsLabels()`: Draw Tô màu/Viền/Bóng giữ nhãn ở S.
- Icon thẳng hàng: nút M/S và menu button nhỏ (căn trái) đều đặt icon ở (4,4); ▾ là cột riêng. Nhóm 2 hàng có icon ở +13/+46.

## Lệch còn lại, có chủ

- Thân 124/128 chứ chưa 106: phần của P4. Các phép đo tương đối (đỉnh vạch 7 so với 6, dòng tên nhóm) sẽ tính lại khi có P4.
- Ô gtk3 (ô phông, ô cỡ, "Chung") cao khoảng 34 px, làm hàng chứa chúng cao hơn 24 px: phần của P3. Bố cục S 3 hàng của Số (Sheets) đã tạm bỏ vì lý do này.
- Bề rộng nhóm so với `group_widths` (±6 px) chưa đo cuối được trước khi có đủ P3/P7 trong một gói; P8/P9 đo trên train.
- Phép đo dòng tên nhóm của `--shots` theo heuristic: Sheets Chèn lệch 2 px do hình chữ của tên nhóm, dù hàng chữ đo trực tiếp trùng với Writer.
- Windows/150 %: chưa chạy (P9). Mọi hằng số nhân `GetDPIScaleFactor()`. Nút menu dựa vào khung 4 px của PushButton native; nếu Windows khác thì chỉnh ở P9.

## Câu hỏi chưa giải quyết

1. Các commit `eb6a1cd0` → `a7863a0e` chưa có ảnh thật riêng (job đã hủy theo điều phối); cần đo trên train tích hợp: lưới icon (P8 check-icon-grid), thân, keepsLarge/statesShown trên 4 ứng dụng.
2. KeyTip với widget ẩn theo bậc (`statesShown`): Lead xác nhận C++ chỉ lấy widget `IsVisible()`. Chưa kiểm trên GUI.

## Đo trên train 044 (gói Linux q261116-033517-cb49, có a7863a0e) và sửa sau đó

- `check-ribbon-layout.py --shots --body 106`, 4 ứng dụng × 1366/1485/1920 × Trang đầu/Chèn: 0 lỗi. Thân 106 ±1; mọi vạch rộng 1 px, cách thân 6 ±1, kể cả Sheets (sau 6092ca33); tên nhóm cùng dòng.
- `check-ribbon-mockup.py` (P8), Writer: thân 106 đạt ở mọi bề rộng. Từ hàng thẻ đến thanh thẻ tài liệu đo được 145, chưa đạt 147: thuộc khung P4.
- Lưới icon qua AT-SPI (`/data/hst-agents/rm102/p2/grid-044/icon-grid.json`): mọi nút nhỏ của ribbon cao 24; nút lớn toolbox cao 76, đỉnh 42. Lệch: nút menu lớn có icon cao hơn 3 px và nhãn cao hơn 2 px, vì chúng vẽ bằng phông PushButton. Dán ở đỉnh 43, lệch 1 px, chưa rõ nguyên nhân, trong dung sai ±2.
- `bc896577` (chưa dựng riêng, chờ train): menu button của ribbon dùng phông Tool như toolbox. `statesShown` chỉ áp khi nhóm có cả hai id: lỗi trên 044 làm thư viện Kiểu của Writer chỉ còn 1 ô (75 px) ở M/S, vì Writer dùng chung id `bxHomeStylesPreview`. Đã có unit test.

## Bổ sung 16/11: nút ↘ trên dòng tên nhóm, thư viện chủ đề Slides

### Commit `9d722683` trên `rm102/p2-geometry`
- Nguyên nhân tràn đáy: toolbox của nút ↘ được tính là nút nhỏ 24 × 24, trong khi dải tên nhóm chỉ cao 18 px. Hộp vì thế vượt đáy thân 106 px từ 1 đến 2 px. Ở Writer Bố cục "Thiết lập trang" và Slides Trang đầu "Bản vẽ", ↘ nằm trong một ô riêng ở hàng tên nhóm, và ô này trước đây không được tính là tên nhóm, nên lệch 5 px.
- Cách sửa:
  - `ToolBox::HstSetLauncher` cho nút ↘ (không nhãn) thành hình vuông cao bằng dải tên nhóm (18 px logic, hoặc cao bằng icon nếu icon lớn hơn), icon căn giữa.
  - `normaliseGroupFrame` áp dụng cách này cho ↘ nằm trong hộp tên nhóm, và cả ↘ nằm ở ô riêng trên hàng tên nhóm (toolbox chỉ có 1 lệnh). Ô riêng này giờ được tính là tên nhóm: cao 18, cách trên 2, căn đáy.
  - Ở bố cục thay thế, ↘ ở cột cuối của hàng tên nhóm.
  - `applyToToolBox` không đổi căn lề của ↘ nữa.
- Kiểm tra: unit test đạt (có thêm test cho ↘); fresh-apply = 0; check-authored-lines 0 lỗi. Theo Lead, không xếp job dựng; cần đo lại ở train kế tiếp bằng clip.json của P4.

### Thư viện chủ đề Slides ▸ Thiết kế
- Đây là `ThemeColorsPaneWrapper` trong svx, một `InterimItemWindow`, nhận trạng thái qua `set_property("hst-gallery-state")`.
- Control này nằm trong `hst-ribbon-ux-gallery-fit.patch`, không thuộc patch của P2.
- `8f9a6d4f` chỉ sửa `hst-ribbon-mockup-gallery-combos.patch` (thư viện Kiểu), chưa sửa control này. Cần áp dụng cùng cách sửa (`InvalidateChildSizeCache()` trước khi đo, trong `set_property`) cho người sở hữu patch đó.

## Bổ sung 16/11: Đoạn văn của Writer ở bậc S về 143 px (quyết định (a) của chủ sở hữu)

### Commit `3597a155` (kèm sửa test `ea4c06b4`) trên `rm102/p2-geometry`
- **Nguyên nhân** (đo AT-SPI trên train 047 ở 1366): nhóm rộng 204 px.
  - Gạch đầu dòng, Căn lề và Giãn dòng mang `margin-end` 6 px của bố cục L.
  - Lưới 3 cột của bố cục S dùng chung cột giữa các hàng: cột 0 = 114, cột 1 = 42, cột 2 = 36, tổng nội dung 196.
- **Cách sửa:**
  - Bố cục S của `gdHomeParagraph` thêm cờ `packed`: lưới không có khoảng cột, mỗi toolbox trừ toolbox đầu hàng có `margin-start` 2 px, `margin-end` về 0.
  - Lưới có 4 cột. Hàng 1: Danh sách (cột 0–2), Ký tự định dạng (cột 3). Hàng 2: Căn lề (cột 0–3). Hàng 3: Thụt lề, Giãn dòng, Màu nền (cột 2–3, `hexpand`).
  - Cột 2 nhận phần rộng thêm của Danh sách. Nhóm vì thế chỉ rộng bằng hàng rộng nhất: nội dung 134, nhóm 142 px, mẫu là 143.
- Lề và `hexpand` gốc được nhớ (`packedByLayout`) và trả lại ở các bậc khác. Vạch phân cách vẫn cách nội dung 3 px.
- Đã mô phỏng thuật toán `calcMaxs` của VclGrid với số đo 047: các cột ra [48, 38, 22, 26], tổng 134.
- Kiểm tra: unit test đạt; fresh-apply = 0; check-authored-lines 0 lỗi. Không xếp job dựng; cần đo ở train kế tiếp.
