# Rà soát độc lập bố cục ribbon v3

## Phạm vi

- Đọc đặc tả v3, brief phase 2, bộ sinh `scripts/patches/generate-ribbon-layout.py`, manifest `data/ribbon/ribbon-layout.json`.
- So sánh bốn `notebookbar.ui` trong `baseline/` và `tree/` dưới `/data/hst-agents/ribbon-103-impl/`.
- Đối chiếu đường thu gọn trong `hst-ribbon-mockup-geometry.patch`.
- Chỉ đọc; không build, không sửa mã sản phẩm.

## Kết luận

Chưa đủ điều kiện phát hành. Bộ sinh giữ nguyên số `action-name`, nhưng kiểm này không chứng minh được hình học, quan hệ trợ năng, cấu hình controller hoặc hành vi thu gọn. Có bốn lỗi chặn phát hành và một rủi ro tích hợp VCL cần xử lý trước khi chụp/đo ứng dụng thật.

## Lỗi chặn phát hành

### 1. Mất hình học của 43 widget controller và 11 gallery

- Manifest yêu cầu rõ chiều rộng, ví dụ `CharFontName` 128 px và `FontHeight` 46 px tại `data/ribbon/ribbon-layout.json:85`.
- `style_widget()` tạo toolbox mới chỉ từ nút lệnh, không dùng `item.w` hoặc `item.g`, đồng thời bỏ `hexpand`, `vexpand` và packing `expand/homogeneous` của toolbox gốc (`generate-ribbon-layout.py:109-124`).
- Bằng chứng cụ thể: baseline Writer `bxHomeCharFontName` có `hexpand=True` và packing con mở rộng; bản sinh `bxHstLayoutbtnHomeCharFontName` không có các thuộc tính đó. Baseline `bxHomeStylesPreview` cũng có `hexpand/vexpand=True`, nhưng bản sinh bỏ hết và đặt `valign=start`.
- Tác động: ô phông/cỡ chữ, ô số, spin field, điều khiển media và gallery có thể co về kích thước controller tự nhiên; yêu cầu “Kiểu gallery preview phải vừa ô” không được bảo đảm.
- Sửa tối thiểu: giữ cấu hình toolbox/packing gốc cho `W` và `G`, áp `width-request` theo `w`, hiện thực riêng metadata `g`, rồi kiểm tĩnh mọi `W/G` có hình học được sinh.

### 2. Nhận diện caption quá rộng làm chồng nhãn và gãy trợ năng

- Bộ sinh coi mọi direct child là `GtkLabel`, hoặc chứa một `GtkLabel`, là caption (`generate-ribbon-layout.py:145-153`), sau đó gắn tất cả vào cùng ô `(0, 3)` (`:214-215`).
- `gdLayoutParagraphLayout` của Writer có caption thật `bxHstCaptionLayoutParagraphLayout` và hai nhãn nội dung `txtLayoutHstIndent`, `txtLayoutHstSpacing`. Bản sinh đặt cả ba chồng lên hàng caption.
- Kiểm toàn bộ relation cho thấy bản baseline có 0 target hỏng; bản sinh Writer có 4 target hỏng: `boxLeftParaMargin`, `boxRightParaMargin`, `boxAboveSpacing`, `boxBelowSpacing`. Các toolbox này bị đổi ID trong khi nhãn vẫn trỏ ID cũ.
- Sửa tối thiểu: nhận diện caption bằng relation `label-for/labelled-by` của chính group hoặc ID caption ổn định; xử lý nhãn con theo manifest, không gom chung; giữ ID nguồn cho controller hoặc viết lại relation target có kiểm chứng.

### 3. Contract `merged` và yêu cầu HASON TECH chưa được hiện thực

- Manifest đánh dấu `gdExtensionHstAddins` là `merged-large`, `merged: "HASON TECH"` (`ribbon-layout.json:1835-1846`), nhưng bộ sinh không đọc hai trường này.
- Cả bốn ứng dụng vẫn giữ group `gdExtensionHstSolutions` hiển thị với caption chữ “HASON TECH”, toolbox rỗng và separator, trong khi lệnh `ShowSolutions` đã bị chuyển sang `gdExtensionHstAddins`. Đây là group ma chiếm chiều rộng.
- Không `notebookbar.ui` nào trong tree tham chiếu `branding/icon-themes/hasontech-mark.svg`, trái với quyết định bắt buộc dùng logo thật và không có tiêu đề group.
- Sửa tối thiểu: biểu diễn source-group cần hợp nhất bằng ID trong manifest; xóa/ẩn toàn bộ group nguồn sau khi chuyển lệnh; sinh logo thật ở group đích và bỏ caption chữ; thêm kiểm không còn group rỗng.

### 4. Năm bố cục thu gọn đặc biệt không còn khớp ID

- `alternativeLayouts()` vẫn tham chiếu 31 ID toolbox/menu cũ trong năm group (`hst-ribbon-mockup-geometry.patch:924-960`).
- Kiểm trên bốn `.ui` đã sinh: 0/31 ID còn tồn tại. `findAlternativeLayout()` yêu cầu mọi child ID tồn tại (`:969-981`), nên cả năm layout đều bị vô hiệu hóa và rơi về đường generic.
- Tác động: Writer Paragraph/Insert Illustrations, Slides Insert Text, Sheets Cells/Alignment không còn ladder đã duyệt; có thể thu sai 2+2, giữ group quá rộng hoặc gập sớm.
- Sửa tối thiểu: sinh placement L/M/S theo manifest với container ID ổn định; thêm kiểm build-time rằng mọi group/cell trong bảng runtime giải được đúng một object. Không duy trì song song bảng ID cũ cho vùng đã có manifest.

### 5. Tên group “Ghi chú” chưa được áp dụng

- Manifest yêu cầu caption `Ghi chú` cho `gdReferencesReference` (`ribbon-layout.json:1027-1049`).
- `.ui` đã sinh vẫn có source string `Footnotes`; glossary hiện ánh xạ `Footnotes` thành `Cước chú`, và không có patch override sang `Ghi chú`.
- Nguyên nhân hệ thống: bộ sinh không áp hoặc xác thực `cap`, `n`, `t`; kiểm command identity không phát hiện sai metadata hiển thị.
- Sửa tối thiểu: áp caption contract theo context dịch ổn định, hoặc thêm override dịch đúng context; kiểm mọi `cap` quan trọng trên artifact đã patch.

## Rủi ro tích hợp khi reparent runtime

`Window::SetParent` là đường được VCL dùng để đưa group sống vào `NotebookbarPopup`, nên giữ nguyên object Toolbox/controller là khả thi. Tuy nhiên cần:

1. Snapshot child bằng `VclPtr` trước khi đổi parent; không duyệt `GetWindow(Next)` trong lúc reparent.
2. `SetParent` nối child vào cuối; gọi `reorderWithinParent()` theo thứ tự manifest cho mỗi row.
3. Chỉ đổi khi state thật sự đổi và chỉ `queue_resize()` một lần theo batch; phép đo ladder hiện chạy lần lượt L/M/S cho từng group.
4. Giữ caption/separator trực tiếp dưới grid; chỉ reparent command container.
5. Sửa `GroupContentKey`: hash hiện phụ thuộc thứ tự duyệt toolbox đệ quy. Reparent theo state có thể đổi key và làm đo lại mọi state ở mỗi resize. Với group manifest, hash theo thứ tự command ổn định và trạng thái visible nghiệp vụ, bỏ qua ẩn do layout.
6. Bỏ qua hoàn toàn `AuthoredCells`/alternative layout cũ cho group manifest để không dùng cell/parent đã stale.
7. Không chuyển item sống giữa các Toolbox; nếu một toolbox nguồn chứa nhiều lệnh cần cell/style khác nhau, tách ở thời điểm sinh UI.

## Kiểm đã thực hiện

- XML parse thành công cho 8 file baseline/tree.
- Số `action-name` và phân bố class có action không đổi giữa baseline/tree ở cả bốn ứng dụng.
- Không có object ID trùng trong bốn file tree.
- Quan hệ trợ năng hỏng: baseline 0; tree Writer 4; ba ứng dụng còn lại 0.
- ID của năm alternative layout: 0/31 còn tồn tại trong tree.
- Không tìm thấy tham chiếu logo `hasontech-mark.svg` trong UI đã sinh.

## Câu hỏi chưa giải quyết

- Metadata `norm` ngoài `merged-large/gallery` sẽ được chuyển thành placement state cụ thể ở bước sinh nào, và có kiểm đủ 82 tab hay chưa?
- Khi resize đang focus trong font controller/gallery/menu, VCL có giữ focus và phát đúng accessibility child events sau reparent trên Linux lẫn Windows hay không? Cần test runtime tập trung.

Status: DONE_WITH_CONCERNS
Summary: Đã xác nhận bốn lỗi chặn phát hành trong bộ sinh/bản UI hiện tại và một lỗi metadata hiển thị; hướng reparent VCL khả thi nếu giữ object sống, thứ tự, cache key và batch layout ổn định.
Concerns/Blockers: W/G geometry, caption/a11y, group HASON TECH ma và thiếu logo, ladder ID stale, caption “Ghi chú” chưa áp dụng.
