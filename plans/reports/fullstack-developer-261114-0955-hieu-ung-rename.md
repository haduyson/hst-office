# Đổi "Hoạt hình" thành "Hiệu ứng" (Animation) trong giao diện tiếng Việt

Ngày 14/11/2026, theo quyết định của chủ dự án lúc 09:5x (thay cho quyết định ngày 13/11).
Nhánh `fix/vi-animation-hieu-ung`, tạo từ `origin/rc/1.0.2-batch5`. Commit `e425bde3`, đã push; không đụng tới `main`.
Worktree: `/home/wt-hieu-ung`.

## Kết quả

Bản build Linux `q261114-103628-628c` (AppImage) đã được chạy thử dưới Xvfb với giao diện tiếng Việt:

- Hàng thẻ của Slides: Tệp tin, Trang đầu, Chèn, Thiết kế, Chuyển tiếp, **Hiệu ứng**, Trình chiếu, Xem lại, Xem, Trợ giúp, Phần mở rộng.
- Thẻ **Hiệu ứng** có Xem trước, bộ sưu tập (tên trợ năng "Kiểu hiệu ứng"), nút "Ngăn hiệu ứng" và nhóm tên "Hiệu ứng".
- Ngăn bên: ngăn "Hiệu ứng", bảng "Hiệu ứng" và dòng hướng dẫn "…để thêm hiệu ứng."
- Mẹo phím: phím A mở thẻ Hiệu ứng. Các mẹo trong thẻ là A, B, P, không mẹo nào là phần đầu của mẹo khác. `check-ribbon-keytips.py --apps impress` qua 14/14.
- Không còn tên nào chứa "hoạt" trong cây trợ năng của cửa sổ.
- Tìm "hoạt hình" trong các tệp `.mo` và registry đã cài, gặp đúng 3 chỗ, đều là chỗ cố ý hoặc không liên quan:
  1. Từ khóa của Tìm tính năng trong `FeatureSearch.xcu`, giữ theo yêu cầu.
  2. Cột "Bạn quen gọi là" của trang trợ giúp `lenh-quen-thuoc.html`: "Hiệu ứng, hoạt hình (Animations)" → "Hiệu ứng".
  3. `chart.mo`: "Kích **hoạt hình** thức ba chiều…". Đây là chữ "kích hoạt" + "hình thức", không phải Animation.
- Trong `.mo` và registry không còn "hoạt họa" hay "hoạt ảnh".

Ảnh chụp lưu ở `/home/office/plans/reports/hieu-ung-shots/`:

- `slides-1-tab-row-trang-dau.png`: hàng thẻ.
- `slides-2-tab-hieu-ung.png`: thẻ Hiệu ứng.
- `slides-3-sidebar-hieu-ung.png`: ngăn bên Hiệu ứng.
- `slides-4-keytips-hieu-ung.png`: mẹo phím.
- `evidence.json`.

## Các bước kiểm tra

| Bước kiểm tra | Kết quả |
|---|---|
| `fresh-apply2.sh /home/wt-hieu-ung …` | dòng cuối `0` |
| `scripts/patches/gla11y-fresh-tree.sh` | không module nào có lỗi fatal; bố cục ribbon: 0 vi phạm |
| `check-ribbon-layout.py --tree` | 0 |
| `tests/unit` (251 tệp, 2061 test, chạy như CI) | đều qua |
| `scripts/check-authored-lines.py` | 0 lỗi |
| `check-access-keys.py --strict` (snapshot) | 0 lỗi strict |
| `check-access-keys.py --tree` | 8 lỗi strict ở hộp thoại, giống hệt bản gốc batch5 (Calc/Math/Writer/In), không lỗi nào mới |
| `check-translations.py` cho overrides và lớp AI | số lỗi bằng bản gốc (22 lỗi cũ, không có lỗi mới) |
| `check-ui-po-runs.py` | 2 lỗi, đều có sẵn từ trước (`DocumentWindowMode`, `DetachDocumentTab`) |
| Build Linux | thành công; bước overrides ghi "3997 rows, 0 errors" |

## Cách làm

- **Chuỗi lõi**: sửa trong `l10n/vi-overrides.jsonl`. Có 51 dòng được sửa và 13 dòng mới. Các dòng mới thay những chuỗi gốc còn ghi "hoạt họa" hoặc "hoạt ảnh". `reason` ghi `Animation is "Hiệu ứng" (owner 2026-11-14)`.
- **Lớp dịch AI** (`l10n/vi/cui|officecfg|vcl|svtools.jsonl`): 14 dòng được sửa cho khớp với overrides.
- **Chuỗi nằm trong khối `.po` của patch HST**:
  - `hst-ribbon-tabs`, `hst-slides-animation-gallery-strings`, `hst-ribbon-ux-impress-draw-commands`: chỉ đổi dòng `msgstr` (dòng `+` và dòng ngữ cảnh lấy từ patch trước), không đổi số dòng nào.
  - Để chứng minh các patch này đúng: chạy lại toàn bộ series trên tarball gốc, sinh lại từng patch đích từ các chuỗi mới, rồi so với cây áp các patch đã sửa. Hai cây giống hệt nhau (`diff -r` rỗng).
  - Không sinh lại cả tệp diff, vì `diff -u` của cả tệp làm các patch lớn bị đảo hunk (thay đổi rất nhiều dòng không liên quan).
  - `hst-ribbon-ux-impress-draw.patch` được sinh lại bằng chính trình sinh của nó, trên cây đã áp các patch đứng trước. Trước khi sửa, đã kiểm tra trình sinh tái tạo đúng patch cũ (`--check`).
  - Phần mô tả của `hst-ribbon-draw.patch` được đổi cùng `draw_ribbon_data.py`, và `generate-draw-ribbon.py --check` báo "up to date".
- **Danh sách patch** `series`: không đổi.
- **Phím truy cập của thẻ**:
  - "~Hiệu ứng", phím H. Trong các chữ ASCII của "Hiệu ứng" (H I U N G), U và N đã thuộc thẻ chính (Trình chiế~u, ~Nhà phát triển).
  - H chỉ trùng với các thẻ ngữ cảnh: Thiết kế biểu đồ, Thiết kế bảng, Định dạng ảnh. Đã thêm một ngoại lệ vào `l10n/access-keys-exceptions.json`, giống cách đã làm cho "Trợ giúp".
  - Mẹo phím kiểu Office vẫn là A.
- **Snapshot phím truy cập**: chỉ thay 5 giá trị `vi` của các nhãn Animation, bằng đúng giá trị sinh lại từ cây.

## Toàn bộ chuỗi giao diện đã đổi (72)

### Thẻ và nhóm ribbon (sd, TabbedImpress)

| Tiếng Anh | Trước | Sau |
|---|---|---|
| ~Animations (tên thẻ) | H~oạt hình | ~Hiệu ứng |
| Animation (nhóm) | Hoạt hình | Hiệu ứng |
| Animation Pane (nút) | Ngăn hoạt hình | Ngăn hiệu ứng |
| Open the list of animations of this slide. (dòng 2 của chú giải) | Mở danh sách hoạt hình của trang chiếu này. | Mở danh sách hiệu ứng của trang chiếu này. |
| Play the animations of this slide. | Phát các hoạt hình của trang chiếu này. | Phát các hiệu ứng của trang chiếu này. |
| Animations (`hstanimationgallery`, tên trợ năng của bộ sưu tập) | Hiệu ứng hoạt hình | Kiểu hiệu ứng |
| Animation (`notebookbar_groups`) | Hoạt ảnh | Hiệu ứng |

### Lệnh, ngăn bên, chú giải (UI.po)

| Tiếng Anh | Trước | Sau |
|---|---|---|
| .uno:CustomAnimation, Animation | Ngăn hoạt hình | Ngăn hiệu ứng |
| .uno:HstApplyAnimation, Animation Styles | Hiệu ứng hoạt hình | Kiểu hiệu ứng |
| HstApplyAnimation, Applies an animation to the selected objects | Áp dụng hiệu ứng hoạt hình cho các đối tượng đã chọn | Áp dụng hiệu ứng cho các đối tượng đã chọn |
| HstPreviewAnimation, Plays the animations of this slide | Phát các hoạt hình của trang chiếu này | Phát các hiệu ứng của trang chiếu này |
| Open the Custom Animation Deck | Mở ngăn Hoạt hình tùy chỉnh | Mở ngăn hiệu ứng tùy chỉnh |
| Sidebar, ngăn SdCustomAnimationDeck | Hoạt hình | Hiệu ứng |
| Sidebar, bảng SdCustomAnimationPanel | Hoạt hình | Hiệu ứng |
| .uno:Text_Marquee, Text Animation | Hoạt họa chữ | Hiệu ứng chữ |

### Ngăn Hiệu ứng (sd, customanimationspanel)

| Tiếng Anh | Trước | Sau |
|---|---|---|
| Animation Deck | Bảng điều khiển Hoạt hình | Ngăn hiệu ứng |
| Animation List | Danh sách hoạt hình | Danh sách hiệu ứng |
| First select the slide element and then click 'Add'… | …để thêm hiệu ứng hoạt hình. | …để thêm hiệu ứng. |
| The animation list displays all animations… | Danh sách hoạt hình hiển thị tất cả các hoạt hình… | Danh sách hiệu ứng hiển thị tất cả các hiệu ứng cho trang chiếu hiện tại. |
| Adds another animation effect… | Thêm một hiệu ứng hoạt hình khác… | Thêm một hiệu ứng khác cho đối tượng được chọn trên trang chiếu. |
| Removes the selected animation effects from the animation list. | Gỡ bỏ khỏi danh sách dãy hoạt họa các hiệu ứng hoạt họa đã chọn. | Gỡ bỏ các hiệu ứng đã chọn khỏi danh sách hiệu ứng. |
| Click one of the buttons to move… (lên, xuống: 2 chuỗi) | …di chuyển hiệu ứng hoạt họa đã chọn… | …di chuyển hiệu ứng đã chọn lên hay xuống trong danh sách. |
| Select an animation effect category. | Lựa chọn một danh mục hiệu ứng hoạt hình. | Lựa chọn một danh mục hiệu ứng. |
| Select an animation effect. | Lựa chọn một hiệu ứng hoạt hình. | Lựa chọn một hiệu ứng. |
| Displays when the selected animation effect should be started. | Hiển thị khi nào hiệu ứng hoạt hình được chọn bắt đầu. | Hiển thị khi nào hiệu ứng được chọn bắt đầu. |
| Specifies the duration of the selected animation effect. | Chỉ định thời hạn của hiệu ứng hoạt hình được chọn. | Chỉ định thời lượng của hiệu ứng được chọn. |
| The animation starts delayed by this amount of time. | Hoạt hình bị trì hoãn bắt đầu trong một khoảng thời gian này. | Hiệu ứng bắt đầu trễ một khoảng thời gian này. |
| Plays the selected animation effect in the preview. | Chạy hiệu ứng hoạt họa đã chọn trong ô cửa sổ xem thử. | Chạy hiệu ứng đã chọn trong ô xem thử. |
| Specifies additional properties… in the Custom Animations pane. | …trong ô cửa sổ Hoạt họa riêng. | Ghi rõ các thuộc tính thêm cho phần tử đã chọn trong ngăn Hiệu ứng tùy chỉnh. |

### Hộp thoại Tùy chọn hiệu ứng (sd)

| Tiếng Anh | Trước | Sau |
|---|---|---|
| A_fter animation: | Sau hoạt hình: | Sau hiệu ứng: |
| Hide after animation | Ẩn sau xong hoạt hình | Ẩn sau hiệu ứng |
| Hide on next animation | Ẩn trên hoạt hình tiếp theo | Ẩn khi có hiệu ứng tiếp theo |
| _Text animation: | Hoạt hình văn bản: | Hiệu ứng cho chữ: |
| Text Animation (thẻ) | Hoạt họa chữ | Hiệu ứng chữ |
| Select a color to be shown after the animation ends… | …sau khi hoạt hình kết thúc… | …sau khi hiệu ứng kết thúc hoặc chọn một hiệu ứng sau khác từ danh sách |
| Select the animation mode for the text… | Lựa chọn chế độ hoạt hình cho văn bản… | Lựa chọn chế độ hiệu ứng cho văn bản của hình dạng hiện tại |
| Specifies the percentage of delay between animations of words or letters. | …giữa các hoạt hình của từ… | …giữa các hiệu ứng của từ hoặc chữ cái. |
| _Animate as part of click sequence | Hoạt hình theo thứ tự _nhấp chuột | Chạy hiệu ứng theo thứ tự _nhấp chuột |
| Select the speed of the Animation. | Lựa chọn tốc độ của hoạt hình. | Lựa chọn tốc độ của hiệu ứng. |
| Animation parameters (tên thao tác hoàn tác) | Tham số hoạt họa | Tham số hiệu ứng |
| Displays all frames of animated GIF files during the slide show. | Trong khi trình chiếu, cũng hiển thị các khung của ảnh GIF đã hoạt họa. | Trong khi trình chiếu, hiển thị mọi khung hình của ảnh GIF động. |

### Hộp thoại Animation dựng ảnh động (sd, dockinganimation)

Hộp thoại này mở từ lệnh "Ảnh động" (Animated Image) và dùng để ghép các ảnh thành ảnh động. Vì thế đã dùng "Ảnh động", không dùng "Hiệu ứng". Xem câu hỏi 1.

| Tiếng Anh | Sau |
|---|---|
| Animation (tiêu đề) | Ảnh động |
| Animation Group | Nhóm ảnh động |
| Sets the number of times that the animation is played. | Đặt số lần phát ảnh động. |
| Enter the number of seconds… in the Animation group field. | …trong vùng Nhóm ảnh động. |
| Indicates the position of the current image in the animation sequence. | Cho biết vị trí của hình ảnh hiện tại trong ảnh động. |
| Jumps to the first / last image… | Chuyển đến hình ảnh đầu tiên / cuối cùng của ảnh động. |
| Plays the animation backwards. / Plays the animation. / Stops playing the animation. | Chạy ảnh động theo trình tự ngược lại. / Chạy ảnh động. / Dừng chạy ảnh động. |
| Aligns the images in your animation. | Căn chỉnh hình ảnh trong ảnh động của bạn. |
| Deletes current image from… / Deletes all of the images… | Xóa hình ảnh hiện tại khỏi ảnh động. / Xóa tất cả hình ảnh trong ảnh động. |
| Inserts the animation into the current slide. | Chèn ảnh động vào trang chiếu hiện tại. |
| Creates a custom animation on the current slide. | Tạo ảnh động trên trang chiếu hiện tại. |

Trước khi sửa, mọi chuỗi trong bảng này đều ghi "hoạt hình".

### Tùy chọn trợ năng, chữ chạy, thư viện ảnh, định dạng (cui, svx, vcl, svtools)

| Tiếng Anh | Trước | Sau |
|---|---|---|
| Animations (khung Trợ năng) | Hoạt hình | Hiệu ứng |
| Allow other animations: | Cho phép hoạt hình khác: | Cho phép hiệu ứng khác: |
| Controls if certain other animations (marching ants)… (2 chuỗi) | …một số hoạt hình khác (ví dụ hoạt hình 'kiến bò'…)… | …một số hiệu ứng khác (ví dụ hiệu ứng 'kiến bò'…)… các hiệu ứng này… |
| Controls if previewing the animation of animated images… (2 chuỗi) | …xem trước hoạt hình của ảnh động… | …xem trước ảnh động (ví dụ GIF động)… |
| Controls if previewing the animation of animated text… (2 chuỗi) | …xem trước hoạt hình của văn bản động… | …xem trước văn bản động (như nhấp nháy và cuộn)… |
| Animation cycles: | Chu kỳ hoạt hình: | Chu kỳ hiệu ứng: |
| Select the animation effect that you want to apply to the text… | Chọn hiệu ứng hoạt họa… Để gỡ bỏ một hiệu ứng hoạt họa… | Chọn hiệu ứng bạn muốn áp dụng… Để gỡ bỏ một hiệu ứng, bật tùy chọn Không có hiệu ứng. |
| Enter the number of times that you want the animation effect to repeat. | …lặp lại hiệu ứng hoạt họa. | Nhập số lần bạn muốn lặp lại hiệu ứng. |
| Adds an animation effect to the text… | Thêm một hiệu ứng hoạt họa vào văn bản… | Thêm một hiệu ứng vào văn bản trên đối tượng vẽ đã chọn. |
| Text Animation (vcl, thẻ của hộp thoại Văn bản) | Hoạt họa chữ | Hiệu ứng chữ |
| Animations (chủ đề Thư viện ảnh, svx) | Hoạt hình | Ảnh động (chủ đề này chứa ảnh động, xem câu hỏi 1) |
| StarView bitmap/animation (SVXB) | Ảnh bitmap/hoạt hình StarView (SVXB) | Ảnh bitmap/ảnh động StarView (SVXB) |

Không còn chỗ nào bị lặp chữ kiểu "Hiệu ứng hiệu ứng". Bảng đầy đủ (72 dòng, có msgctxt) được tạo từ cây vi trước và sau khi sửa. Có thể tạo lại bằng cách so `vi-overrides.jsonl` của commit `e425bde3` với `9a2e8469`.

## Tệp ngoài lõi đã sửa

- **Trợ giúp** `extensions/hst-vietnamese-tools/help/`:
  - `giao-dien.html`: thẻ "Hiệu ứng", "bộ sưu tập hiệu ứng".
  - `lenh-quen-thuoc.html`: "Hiệu ứng, hoạt hình (Animations)" → "Hiệu ứng".
  - `phim-tat.html`: "Hiệu ứng (HST Slides)" → A.
  - `trinh-chieu.html`.
- **Website** `website/office.hasontech.vn/`: `huong-dan/giao-dien`, `huong-dan/trinh-chieu`, `diem-moi`.
- **Tài liệu**: `docs/user-guide/facts.html`, `docs/BACKLOG.md`, `docs/design/ribbon-ux-1.0.2.md`.
  - Không sửa `docs/releases/v1.0.1.md`, vì đây là ghi chép lịch sử của bản đã phát hành.
- **Thuật ngữ**:
  - `docs/L10N_GLOSSARY.md`: dòng thẻ ribbon và dòng Animation được ghi theo quyết định 14/11, kèm cách tránh lặp chữ.
  - `data/l10n/vi-glossary.json`: terms "Animation" = "Hiệu ứng", "Text Animation" = "Hiệu ứng chữ"; corrections "Animation"/"Animations" = "Hiệu ứng".
- **Tìm tính năng**: dòng `animation` thành "hiệu ứng ngăn hiệu ứng hoạt hình hoạt ảnh animation effects", vẫn giữ "hoạt hình" làm từ khóa.
- **Dữ liệu ribbon** `data/ribbon/office-parity.json`: đổi `hst_tab`, `hst_group`, `inventory_where` thành "Hiệu ứng". `office_vi` vẫn là tên của PowerPoint tiếng Việt ("Hoạt hình", "Ngăn Hoạt hình"…), vì đây là dữ kiện về Office.
- **Test**:
  - `tests/runtime/check-ribbon-tabs.py`, `check-ribbon-keytips.py`: "Hiệu ứng": "A".
  - `slides_animation_gallery_screen.py`: tên bộ sưu tập "Kiểu hiệu ứng".
  - `tests/unit/test_slides_animation_gallery_contract.py`, `test_ribbon_ux_impress_draw.py`.
- **Trình sinh patch** `scripts/patches/`: `ribbon_ux_impress_draw_data.py`, `ribbon_ux_impress_draw_edits.py` (chú thích), `generate-ribbon-ux-impress-draw.py` (mô tả), `draw_ribbon_data.py` (mô tả).

## Câu hỏi còn mở

1. Hộp thoại Animation dùng để dựng ảnh động (tiêu đề, "Nhóm ảnh động", 13 chú giải) và chủ đề "Animations" của Thư viện ảnh đã được đặt là "Ảnh động", vì cả hai đều nói về ảnh động, không phải hiệu ứng trên trang chiếu. Chủ dự án có muốn đổi hết thành "Hiệu ứng" không?
2. Phím truy cập (Alt) của thẻ là H. Phím này trùng với ba thẻ ngữ cảnh (Thiết kế biểu đồ, Thiết kế bảng, Định dạng ảnh) và đã được ghi ngoại lệ. Cần người bản ngữ duyệt, giống trường hợp "Trợ giúp".
3. "Hiệu ứng" xuất hiện ba lần liền nhau trong ngăn bên: tên ngăn, tên bảng và nhãn "Hiệu ứng:" của danh sách hiệu ứng. Giống PowerPoint, nhưng chủ dự án có thể muốn đổi tên bảng.

Status: DONE_WITH_CONCERNS
Summary: Animation đã là "Hiệu ứng" ở thẻ, nhóm, ngăn bên, lệnh, hộp thoại, chú giải, trợ giúp, website và bảng thuật ngữ. Bản build Linux đã được kiểm tra qua ảnh chụp, và trong .mo/registry không còn "hoạt hình" ngoài từ khóa tìm kiếm, cột tên quen gọi của trang trợ giúp và một chỗ trùng chữ không liên quan ("kích hoạt hình thức"). Mọi bước kiểm tra đều qua.
Concerns: (1) Hộp thoại dựng ảnh động và chủ đề Thư viện ảnh dùng "Ảnh động" chứ không dùng "Hiệu ứng". (2) Phím Alt H của thẻ trùng với thẻ ngữ cảnh, đã ghi ngoại lệ. (3) Ở `rc/1.0.2-batch5`, `access-keys-snapshot.json` đã cũ so với cây trước khi sửa (`--tree` báo "snapshot stale" cho Calc), không phải do nhánh này; nhánh này chỉ cập nhật 5 nhãn Animation.
