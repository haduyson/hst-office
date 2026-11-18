# Rà soát triển khai native ribbon v3

## Phạm vi

- `HstRibbonLadder.cxx`: `groupLayout`, `ApplyGroupLayout`, controller/gallery, `LargeButtonWidth`, cache content.
- `PriorityMergedHBox.cxx`: `HstApplyLayout`, folding, min/full width, `PageContentWidth`.
- Manifest C++ sinh bởi `scripts/patches/generate-ribbon-layout.py`.
- Đối chiếu API VCL 26.8.3.1 trong cây upstream. Chỉ đọc; không build đầy đủ.

## Kết luận

Hướng giữ nguyên object Toolbox/MenuButton rồi đổi parent là tương thích với VCL: chính `PriorityMergedHBox` đang dùng `Window::SetParent` cho popup, và `reorderWithinParent()` là API đúng để khôi phục thứ tự. Cache mới theo `(width, content key)` làm các resize được queue trong lượt đo đầu tiên hội tụ ở lượt kế tiếp nếu key không đổi. Tuy nhiên generator hiện có một lỗi mất mapping command chắc chắn xảy ra, cùng hai rủi ro runtime cần sửa/kiểm chứng trước acceptance.

## Phát hiện mức cao

### 1. Hai controller trong cùng Toolbox sinh trùng ID, runtime bỏ mất controller thứ hai

- `style_widget()` luôn dùng ID của Toolbox nguồn cho mọi item controller `W/G` (`generate-ribbon-layout.py:121-125`). Writer `gdTableAlignment` có hai controller nguồn trong `bxHstCtxRowHeight`: `.uno:SetRowHeight` và `.uno:SetColumnWidth`. Scratch vì thế chứa hai sibling Toolbox cùng ID `bxHstCtxRowHeight` (`swriter/ui/notebookbar.ui:14122,14145`); header cũng lặp cùng ID hai lần trong mỗi state.
- `layoutWidgets()` ghi bằng `std::map::emplace` (`HstRibbonLadder.cxx:1012-1025`), nên Toolbox thứ hai không vào map. Hai manifest cell đều lấy Toolbox thứ nhất; `SetColumnWidth` không được reparent/style/measure đúng, còn cell thứ hai di chuyển lại cùng widget lần nữa.
- Đây là lỗi command mapping, không chỉ warning XML. Sửa generator theo contract đã chốt: chỉ giữ ID Toolbox nguồn khi đúng một child được tách; khi nhiều child, sinh ID ổn định riêng theo command. Thêm assert ID duy nhất trong từng group và cell ID duy nhất trong từng state. Sau regenerate, assert cả hai UNO command còn tồn tại đúng một lần.

### 2. Thứ tự accessible/focus của direct-grid phụ thuộc lịch sử resize

- Runtime chỉ `reorderWithinParent()` khi parent là row box; widget direct-grid không được reorder (`HstRibbonLadder.cxx:1142-1149`). Có 644 ID trong manifest hiện tại chuyển giữa row box và grid trực tiếp qua các state. `SetParent(pGrid)` append child, nên thứ tự child của grid sau L→S→L khác một lần mở thẳng ở L dù tọa độ vẽ giống nhau.
- VCL accessibility mặc định lấy child bằng `Window::GetAccessibleChildWindow(index)` (`vclxaccessiblecomponent.cxx:505-526`), do đó child order không chỉ là chi tiết paint. Keyboard/focus và screen-reader traversal có thể không theo thứ tự nhìn thấy, và thay đổi sau resize.
- Sửa tối thiểu: reorder xác định cho cả row box lẫn grid theo scan order của state cuối; quy định vị trí row containers, direct cells, caption và separator. Test cùng một state cho accessible child sequence giống nhau sau L→S→L và khi mở mới ở L.

### 3. Lượt thử layout vẫn mutate UI rất mạnh; cache chỉ làm nó hữu hạn

- Mỗi `render()` áp placement thật cho mọi group (`PriorityMergedHBox.cxx:458-480`). Một lần plan có thể render sau từng promote, gallery-extra và từng rung phải-sang-trái.
- Mỗi lần áp non-controller gọi `HstSetButtonWidth(0)` (`HstRibbonLadder.cxx:1035-1051`), rồi cùng render lại gọi `SetLargeButtonWidth(nLarge)` (`PriorityMergedHBox.cxx:473-477`). `HstSetButtonWidth` invalidate và `queue_resize()` mỗi khi đổi 0 ↔ width.
- Reparent cũng queue cả parent cũ và mới (`HstRibbonLadder.cxx:1142-1149,1211-1212`). Vì cache được ghi trước plan, lượt resize kế tiếp cùng width/key trả về sớm; do đó không còn vòng lặp vô hạn. Nhưng lượt đầu/tab switch vẫn phát nhiều hierarchy/layout events, có thể làm focus/accessibility nhiễu và tốn O(group²).
- Sửa tối thiểu: không reset common width về 0 trong mỗi `ApplyGroupLayout`; reset một lần trước đo natural hoặc có API đo natural bỏ qua manifest width. Tốt hơn: cache requisition từng `(group,state,promoted,galleryState,contentKey,DPI)` và chỉ commit state cuối một lần.

## Phát hiện mức trung bình

### 4. Cách resize controller W dùng API dư thừa và có thể tạo chiều cao 0

- Với `W`, code đặt width-request cho Toolbox và item window, rồi gọi `SetSizePixel(width, currentHeight)` và `SetItemWindow()` lại cùng pointer (`HstRibbonLadder.cxx:1052-1066`).
- Trong VCL, `ToolBox::SetItemWindow()` luôn `Hide()` window rồi invalidate; `SetSizePixel` có thể lấy current height bằng 0 trước lần allocation đầu. Wrapper và control cùng request width cũng có thể làm requisition lớn hơn `w` nếu Toolbox có padding.
- Ưu tiên chỉ đặt request trên lớp sở hữu kích thước contract, queue Toolbox và để layout cấp height. Chỉ gọi `SetItemWindow` khi property controller thực sự yêu cầu refresh; test font/size/spin/media trước và sau resize, kể cả lúc đang focus.

### 5. Header sinh chưa nằm trong include tree hiện tại

- `HstRibbonLadder.cxx` include `<HstRibbonLayout.hxx>` và dùng `Cell::tiles`.
- Scratch tree hiện chưa có header trong `vcl/inc`; file ngoài tree `/data/hst-agents/ribbon-103-impl/HstRibbonLayout.hxx` còn schema cũ không có `tiles[3]`. Đây là lỗi compile nếu integration dùng nhầm artifact.
- Khi tích hợp patch phải sinh lại từ script hiện tại vào `vcl/inc/HstRibbonLayout.hxx`, thêm file vào patch/build input, và có test schema/compile nhỏ để không dùng header stale.

## Banner 360–960 và width accounting

- `HstLayoutBanner()` cấp page theo slot tối thiểu 360 + gap trước; `HstApplyLayout(nWidth)` vì vậy chọn rung trong phần thật sự còn lại cho group. Sau đó `PageContentWidth()` đặt banner vào phần trống tới 960. Đây là thứ tự đúng để không hy sinh mức 360.
- Page vẫn được cấp tới biên slot tối thiểu; banner rộng hơn 360 phủ phần page không dùng. Điều này an toàn chỉ khi `PageContentWidth()` phản ánh allocation cuối. Cache hữu hạn giúp hội tụ, nhưng cần test lần mở/tab switch đầu tiên: banner không được đo từ placement trung gian.
- Kiểm bắt buộc: tại 1280, assert `banner.left >= rightmost visible group + 8 px`; tại mọi width assert slot 360–960; lặp resize qua threshold để phát hiện dao động.

## Kiểm chứng hiện tại

- API `Window::SetParent`, `reorderWithinParent`, `ToolBox::DataChanged`, `SetItemWindow`, `Window::set_property`, `Image::GetStock` đều tồn tại trong VCL 26.8.3.1.
- Bốn UI scratch parse được; không còn relation accessibility target hỏng.
- `gdExtensionHstSolutions` ma đã được loại khỏi scratch.
- Caption Writer vẫn có source `Footnotes`; yêu cầu dịch thành “Ghi chú” chưa được chứng minh trong artifact hiện tại.
- Finding cache cũ đã được sửa trong snapshot mới: key hiện hash business visibility, nhãn MenuButton, item visibility/text và kích thước item-window (`HstRibbonLadder.cxx:1302-1333`), rồi được tính lại sau commit cuối (`PriorityMergedHBox.cxx:563-565`).
- Không phục hồi rung “bare Tools” cũ: reference v3 không có rung đó; Writer standard Home chỉ có `pmhbHome`, còn Tools menu nằm trong compact UI ngoài manifest. Manifest path hiện clear `m_aHstPlanGroups` và đặt `m_nHstBareBefore=SIZE_MAX` (`PriorityMergedHBox.cxx:551-554`), đúng với contract v3.

## Câu hỏi chưa giải quyết

- Gallery property `hst-gallery-columns` có owner/controller nào xử lý và trả requisition đồng bộ trước `getLayoutRequisition()` hay chưa?
- Manifest path sẽ lưu rung/width thật của M và S riêng hay tiếp tục ghi cùng `aWidths[i]` cuối vào cả hai slot?
- Logo HASON TECH thật sẽ được đưa vào UI/asset binding ở patch nào?

Status: DONE_WITH_CONCERNS
Summary: Reparent native khả thi, cache mới làm resize hội tụ và không cần rung Tools-bare cũ. Blocker hiện tại là ID controller trùng làm runtime bỏ mất `SetColumnWidth`; controller sizing và first-pass mutation vẫn cần runtime validation.
Concerns/Blockers: Duplicate controller IDs/command mapping, first-pass mutation/focus/a11y, controller sizing, generated-header integration.
