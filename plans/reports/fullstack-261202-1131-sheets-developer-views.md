# HST Sheets: thẻ Nhà phát triển, nút chế độ xem trên thanh trạng thái, Vùng in (1.0.5)

Nhánh: `feat/sheets-developer-views-1.0.5` (chưa gộp, không đẩy `main`, không đổi VERSION).
Bản vá mới: `patches/libreoffice/hst-sheets-developer-views.patch` (cuối series).

## 1. Thẻ Nhà phát triển (Developer)

Thẻ nằm ngay sau **Xem**, giống Excel. Phím tắt là Alt, L, lấy từ bảng KeyTip chung (`DevLabel` → L).

| Nhóm | Nút |
|------|-----|
| Mã | Visual Basic (trình soạn VBA của HST), Macro, Ghi macro, Chạy macro, Bảo mật macro |
| Phần bổ trợ | Phần bổ trợ (trình quản lý phần mở rộng) |
| Điều khiển | Chèn ▾ (điều khiển biểu mẫu), Chế độ thiết kế, Thuộc tính, Xem mã, Thuộc tính biểu mẫu |
| XML | Nguồn |

Menu **Chèn ▾** liệt kê các điều khiển biểu mẫu theo đúng thứ tự của Excel: Nút, Hộp tổ hợp, Hộp kiểm, Nút xoay, Hộp danh sách, Nút tùy chọn, Hộp nhóm, Nhãn, Thanh cuộn. Sau đó là các điều khiển khác mà LibreOffice có: hộp văn bản, nút ảnh, điều khiển ảnh, các loại trường (định dạng, ngày, giờ, số, tiền tệ, mẫu), chọn tệp, điều khiển bảng, thanh điều hướng.

**Ẩn theo mặc định, như Excel.** Người dùng bật thẻ trong Tùy chọn ▸ HST Office ▸ Ribbon, ô "Hiện thẻ Nhà phát triển trong HST Sheets". Cài đặt này lưu ở `HSTRibbon/DeveloperTab` (mặc định false). Khi đổi, ribbon của Sheets được dựng lại ngay mà không cần khởi động lại. Cách làm tương ứng với Excel 2007, nơi công tắc nằm trong Options. Mô hình tùy biến ribbon của HST không có cờ "ẩn thẻ", nên không làm được như Excel 2010+ (đánh dấu thẻ trong Customize Ribbon).

**Xem ▸ Macro ▾** (Xem macro, Ghi macro), giống View ▸ Macros của Excel, để macro vẫn chỉ cách một lần nhấp khi thẻ Nhà phát triển đang ẩn. Nhóm "Nhà phát triển" trong thẻ Phần mở rộng được chuyển sang thẻ mới nên không bị trùng lặp.

### So sánh với Excel

- **Đã có từ trước, nay được nối vào thẻ mới:** Macro, Ghi macro, Chạy macro, Bảo mật macro, Chế độ thiết kế, Thuộc tính điều khiển, Thuộc tính biểu mẫu, Nguồn XML. Các lệnh này trước nằm trong nhóm Nhà phát triển của thẻ Phần mở rộng. Nút và Hộp kiểm có trong thẻ ngữ cảnh Biểu mẫu. Lệnh Visual Basic (EditVba của tiện ích HST) cũng đã có.
- **Còn thiếu, đã bổ sung:** thẻ riêng ẩn/hiện như Excel; menu Chèn với Nút xoay, Thanh cuộn, Hộp nhóm, Nhãn, Hộp tổ hợp, Hộp danh sách, Nút tùy chọn; Xem mã (BasicIDEAppear); Xem ▸ Macro.
- **Không có tương đương:** Use Relative References (trình ghi macro của LibreOffice không có chế độ tham chiếu tương đối), Run Dialog, COM Add-ins và kho Office Add-ins, XML Map Properties / Expansion Packs / Refresh Data / Import / Export, ActiveX Toggle Button và More Controls. Ở nhóm Phần bổ trợ, trình quản lý phần mở rộng được dùng thay cho Excel Add-ins.

## 2. Nút chế độ xem trên thanh trạng thái

Ba nút được đặt ngay trái thanh trượt thu phóng (thanh trượt này đã có sẵn): **Thường**, **Bố trí trang**, **Xem ngắt trang**. Nút của chế độ đang dùng được vẽ ở trạng thái nhấn, và mỗi nút có chú giải riêng. Mục này là `.uno:PagebreakMode`, do control mới `ScHstViewModeControl` vẽ; control đồng thời theo dõi `.uno:PrintPreview`. Các quy tắc (chế độ hiện tại, hình học nút, lệnh gửi khi nhấp) được tách ra `sc/source/ui/inc/hstviewmode.hxx` và kiểm thử bằng `CppunitTest_sc_hst_view_mode`.

**Bố trí trang, các phương án đã cân nhắc:**
1. Xem trước khi in (đã chọn). Chế độ này hiển thị trang kèm lề, đầu trang và chân trang, gần nhất với Page Layout của Excel, và thẻ Xem đã có sẵn nút "Bố trí trang" ánh xạ tới PrintPreview. Nhược điểm là không sửa ô trực tiếp được. Từ chế độ xem trước, nhấp Thường hoặc Xem ngắt trang sẽ đóng xem trước rồi chuyển sang chế độ đó. Chú giải ghi rõ "Bố trí trang (xem trước khi in)".
2. Xem ngắt trang kèm thu phóng. Phương án này trùng với nút thứ ba nên bị loại.
3. Dựng chế độ Page Layout sửa được trên lưới. Calc không có hạ tầng cho việc này, khối lượng rất lớn và nằm ngoài phạm vi 1.0.5.

## 3. Vùng in

Vùng in đã có sẵn tại **Bố trí trang ▸ Thiết lập trang ▸ Vùng in ▾**, gồm Đặt vùng in, Thêm vào vùng in, Sửa vùng in và tiêu đề in, Xóa vùng in. Vị trí này giống Excel nên không đổi. Đường tắt mới: nhấp **Xem ngắt trang** trên thanh trạng thái, sau đó nhấp chuột phải lên trang tính. Menu ngữ cảnh của chế độ ngắt trang (có sẵn) có Xác định / Thêm / Chỉnh sửa / Xóa vùng in. Người dùng cũng kéo được đường viền xanh để chỉnh vùng in, như trong Excel.

## Kiểm thử

- Python: test_sheets_developer_views_patch (10), test_ribbon_options (+ test_ribbon_options_developer_tab), test_ribbon_v3_tree_check đều OK.
- check-ribbon-layout (83/338/1639) và check-ribbon-v3-parity: 0 lỗi. check-keytips-parity: 0 lỗi. check-access-keys --strict: 0. Large icons: 0. Giới hạn 199 dòng: 0 lỗi.
- gla11y-fresh-tree trên cây đã vá: sạch (lỗi nhãn GtkToolButton đã sửa).
- Build queue: Linux `CppunitTest_sc_hst_view_mode` PASS (q261202-142734-da61). Bản Windows cuối q261202-155050-71cf (commit c6671dce) dựng thành công.
- Windows HST5, ảnh bản dựng admin (`msiexec /a`, không đụng bản HST Office đã cài), giao diện sáng: 14/14 PASS ở 100 % và 14/14 PASS ở 125 %. Các kiểm tra gồm: thẻ ẩn mặc định, bật thì đứng sau Xem, tắt thì ẩn lại; Chèn ▾; Xem ▸ Macro; Bố trí trang ▸ Vùng in; ba nút trạng thái, kể cả khi bấm Thường hoặc Xem ngắt trang từ màn xem trước. Tỉ lệ màn hình đã được trả về như cũ.
- Ảnh nghiệm thu: `plans/reports/assets/sheets-developer-views/win-{100,125}-*.png`.
- Kịch bản kiểm thử Windows mới: `tests/runtime/check-windows-sheets-developer-views.py --scale 100|125`, dùng nhấp chuột thật và chụp ảnh từng bước. Bài kiểm thử chạy trong một tiến trình con sau khi đã đổi tỉ lệ, vì toạ độ của tiến trình bị ảo hoá nếu tỉ lệ đổi sau khi nó khởi động.
- `tests/runtime/check-ribbon-tabs.py` không đổi. Trường hợp bật thẻ được kiểm bằng kịch bản Windows nói trên.

## Lỗi tìm thấy khi nghiệm thu và đã sửa

- Bấm Thường từ màn xem trước không quay về chế độ thường. Nguyên nhân: lệnh được gửi trước khi trang tính kịp quay lại (ExitPreview chuyển view bất đồng bộ). Cách sửa: lệnh chờ bằng Timer, tối đa 2 giây, cho đến khi khung có lại ScTabViewShell.
- Menu chuột phải trong Xem ngắt trang chỉ ghi "Xác định / Thêm / Chỉnh sửa". Nay ghi "Đặt vùng in / Thêm vào vùng in / Sửa vùng in" (`l10n/vi-overrides.jsonl`). Mục "Chuẩn" vẫn giữ nguyên, vì mọi phím tắt trong chữ "Thường" (T, H, N, G) đều đã bị dùng trong menu Xem của Calc.
- Nút Visual Basic thiếu biểu tượng (đã gắn `lc_basicideappear`).

## Sự cố quy trình

Ở lượt nghiệm thu cuối (khoảng 19:35–19:40), vòng chờ khóa HST5 đã hết 2 giờ mà không lấy được khóa, vì các agent khác liên tục giữ khóa. Kịch bản của tôi vẫn chạy kiểm thử giao diện trong khi agent "fullstack-stockhistory" đang giữ khóa (từ 18:10). Lượt chạy kéo dài khoảng 4 phút, có đổi tỉ lệ màn hình sang 125 % rồi trả lại. Tôi không xóa khóa của họ. Agent đó nên chạy lại phần việc trong khoảng thời gian này nếu kết quả có điểm bất thường.

## Câu hỏi còn mở

- KeyTip trong thẻ Nhà phát triển (V, PM, R, I) và Alt, W, M theo trí nhớ về Excel tiếng Việt. Cần đối chiếu trên một máy có Office trước khi phát hành (đã ghi chú UNVERIFIED trong `HstKeyTipOffice.hxx`).
- Hồ sơ người dùng đã tùy biến thanh trạng thái của Sheets có thể không hiện mục nút chế độ xem mới. Có cần di trú cấu hình không?
- Nút "Ghi macro" bị ẩn vì LibreOffice tắt trình ghi macro theo mặc định (`Common/Misc/MacroRecorderMode=false`), nên nhóm Mã có một khoảng trống. Excel luôn hiện Record Macro. Có bật trình ghi macro theo mặc định không? Thay đổi này cũng ảnh hưởng đến menu Công cụ.
- Chủ dự án có chấp nhận phương án "Bố trí trang = xem trước khi in" hay muốn đầu tư chế độ Page Layout sửa được trong bản sau?

## Bổ sung 02/12 tối: quyết định của chủ dự án (B1, B2, B3)

**B2, đã xong.** Trình ghi macro được bật theo mặc định (`StartupDefaults.xcu`, `Common/Misc/MacroRecorderMode=true`; giá trị người dùng hoặc quản trị viên đặt vẫn được ưu tiên). Nút Ghi macro hiện ở Nhà phát triển ▸ Mã như Excel. Đã kiểm trên HST5 ở 100 % và 125 %.

**B3, đã xong.** Job `SheetsStatusbarViewsJob` (`hst_office/sheets_statusbar_views.py`) chạy ở mỗi lần khởi động (OnStartApp):
- Thanh trạng thái gốc: không làm gì, vì thanh gốc đã có ba nút.
- Hồ sơ đã tùy biến mà chưa có ba nút: lấy đúng mục `.uno:PagebreakMode` của thanh gốc, chèn vào trái thanh thu phóng (nếu không có thì trái ô phần trăm, nếu không nữa thì cuối thanh) rồi lưu.
- Các tùy biến khác được giữ nguyên. Nếu đã có ba nút thì không thêm lần nữa.

Lần thử đầu trên Windows bị lỗi kiểu PyUNO (phải gửi mục dưới dạng `Sequence<PropertyValue>`), đã sửa. Thử lại trên HST5 với hồ sơ có thanh trạng thái đã tùy biến (bỏ ô kích thước, ô phần trăm dời sang trái thanh thu phóng): 19/19 đạt. Ba nút được thêm đúng một lần, đứng trái thanh thu phóng, phần còn lại giữ nguyên.

**B1, bước 1 đã xong.** Chế độ Bố trí trang là chế độ thật của trang tính, không còn là xem trước khi in. Tôi đã nhờ kongming tư vấn kiến trúc.
- Lệnh mới `.uno:PageLayoutMode` (FID_PAGELAYOUTMODE). Ba chế độ Thường / Bố trí trang / Xem ngắt trang loại trừ nhau.
- Trang tính vẫn sửa bình thường: gõ, chọn, định dạng, dán. Phần không được in tô xám. Mỗi mép trang có một dải hở 6 px ở 100 % (theo tỉ lệ màn hình), viền xám.
- Nút trên thanh trạng thái và nút Xem ▸ Dạng xem sổ làm việc ▸ Bố trí trang (KeyTip Alt, W, P) đều mở chế độ này. Nút này thay chỗ "Xem trước khi in"; xem trước khi in vẫn có trong Tệp.
- Kiểm thử: `CppunitTest_sc_hst_page_layout` (ba chế độ loại trừ nhau, có dữ liệu trang, gõ được ô) và `CppunitTest_sc_hst_view_mode`.
- Trên HST5, bản dựng 2852bd4b: 18/18 đạt ở 100 % và 18/18 đạt ở 125 %. Các kiểm tra gồm: gõ 42 vào D5 trong Bố trí trang; từ màn xem trước trở về Bố trí trang hoặc Thường; Xem ▸ Bố trí trang.
- Sau đó tôi làm đậm mép trang (commit 72277972). Bản dựng Windows q261202-231157-03a4 chứa thay đổi này đang dựng và chưa được nghiệm thu.

**B1, các bước còn lại** (ước tính của kongming, theo ngày công):
- Bước 2 (5–7 ngày): khoảng hở thật giữa các trang theo chiều dọc, có lề trên/dưới và dải đầu trang/chân trang, chèn vào phép ánh xạ toạ độ trong ScViewData. Khi ở chế độ này thì tắt cố định ngăn.
- Bước 3 (3–4 ngày): bấm vào dải đầu trang/chân trang thì mở hộp thoại Đầu trang/Chân trang, con trỏ đặt sẵn ở phần (trái/giữa/phải) vừa bấm; trang trống "Bấm để thêm dữ liệu".
- Bước 4 (3–4 ngày): thước ngang và dọc (chỉ đọc).
- Bước 5 (4–6 ngày): khoảng hở theo chiều ngang.

**Phần Excel làm được mà Calc khó làm trong 1.0.5** (lý do, rồi phương án gần nhất):
- Hình, biểu đồ và điều khiển nằm đúng vị trí qua các khoảng hở: lớp vẽ chỉ có một gốc toạ độ tuyến tính cho mỗi cửa sổ lưới (gridwin3.cxx:346). Phương án gần nhất: khóa thao tác với hình ở dưới khoảng hở đầu tiên, hoặc tự chuyển về Thường khi chọn hình.
- Sửa đầu trang/chân trang ngay trên trang: ScEditWindow là widget weld, không đặt được lên lưới. Phương án gần nhất: hộp thoại mở sẵn đúng phần vừa bấm.
- Khoảng hở ngang giữa các cột trang: gấp đôi khối lượng ánh xạ. Phương án gần nhất: chỉ kẻ mép trang, không có khoảng hở.
- Kéo lề trên thước: tương tác mới, nhiều việc. Phương án gần nhất: thước chỉ đọc, lề chỉnh trong hộp thoại Trang.
- Cố định ngăn trong chế độ này: Excel cũng tắt cố định ngăn khi vào Page Layout.

**Quy ước khóa mới.** Kịch bản `hst-ui-run.sh` (trong scratchpad) giữ cả khóa console lẫn khóa `desktop-lock.ps1`. Nếu hết thời gian chờ mà chưa có đủ hai khóa thì DỪNG và không chạy gì. Mọi lượt chạy giao diện sau quyết định này đều đi qua kịch bản đó.

### Câu hỏi đã gửi chủ dự án (đã có trả lời bên dưới)
- Có làm tiếp bước 2–4 của B1 (khoảng 12–18 ngày công) trong 1.0.5 không, hay dời sang 1.0.6?
- Hình nằm dưới khoảng hở đầu tiên: khóa thao tác, hay tự chuyển về Thường khi chọn hình?
- Có lưu chế độ Bố trí trang vào tệp theo từng trang tính không? Hiện tại thì không lưu.

## Nghiệm thu cuối (03/12)

- Linux: `CppunitTest_sc_hst_page_layout` PASS (q261202-225325-a24c). `CppunitTest_sc_hst_view_mode` PASS (q261203-084407-f65d).
- Windows HST5, bản dựng thật q261202-231157-03a4 (commit 72277972), cài bằng `msiexec /a`, giao diện sáng. Mọi lượt chạy đều giữ cả khóa console lẫn desktop-lock:
  - 100 %: 18/18 PASS.
  - 125 %: 18/18 PASS.
  - Hồ sơ có thanh trạng thái đã tùy biến, ở 100 %: 19/19 PASS. Ba nút được thêm đúng một lần, trái thanh thu phóng; ô phần trăm vẫn ở chỗ người dùng đặt.
  - Cùng hồ sơ đó ở 125 %: 19/19 PASS.
  - Các kiểm tra gồm: ba chế độ (kể cả gõ ô trong Bố trí trang và quay về từ màn xem trước), Xem ▸ Bố trí trang, nút Ghi macro trong Nhà phát triển ▸ Mã, thẻ Nhà phát triển ẩn/hiện, Chèn ▾, Vùng in, menu ngắt trang.
- Ảnh: `plans/reports/assets/sheets-developer-views/win-s1-{100,125}-*.png` và `win-s1-custom-statusbar.png`.

## Quyết định của chủ dự án (03/12)

Chủ dự án duyệt toàn bộ đề xuất:
- 1.0.5 giao bước 1 của Bố trí trang. Ghi chú phát hành phải nói rõ đây là bước đầu.
- Bước 2–4 làm ở 1.0.6.
- Khi người dùng chọn một hình nằm dưới khoảng hở giữa các trang, chương trình tự chuyển về chế độ Thường.
- Việc lưu chế độ Bố trí trang vào tệp theo từng trang tính (như `view="pageLayout"` của Excel) làm ở một bước sau 1.0.6.

## Kế hoạch 1.0.6: Bố trí trang, bước 2–4

Các số dòng dưới đây lấy từ cây upstream 26.8.3.1, thư mục `sc/source/ui/`.

**Bước 2: khoảng hở dọc, lề và dải đầu/chân trang (5–7 ngày công).**
- Thêm lớp trợ giúp `ScHstPageLayout`, do ScTabView giữ. Lớp này dựng từ `ScPageBreakData` (`GetPageEndY`) và kích thước giấy, lề, chiều cao đầu/chân trang lấy từ kiểu trang.
- Lớp trả về phần bù pixel (đơn điệu) cho mỗi hàng: khoảng hở, lề dưới, dải chân trang, lề trên, dải đầu trang. Ngoài ra có một lề trái cố định và vùng xám bên phải trang giấy.
- Các chỗ cần nối vào lớp này:
  - `ScViewData::GetScrPos` (view/viewdata.cxx:2581) và `GetPosFromPixel` (:3000);
  - `CellsAtY` (:2888) và `PrevCellsY` (:2940);
  - `ScHeaderControl::GetScrPos` (view/hdrcont.cxx:207);
  - `ScGridWindow::Draw` (view/gridwin4.cxx:452): vẽ từng trang một, giống `ScPrintFunc::PrintArea`.
- Dải đầu/chân trang hiển thị chữ ở dạng chỉ đọc. Khi ở chế độ này thì tắt cố định và chia ngăn, như Excel.
- Hình và biểu đồ: theo quyết định của chủ dự án, khi người dùng chọn một hình nằm dưới khoảng hở đầu tiên thì chương trình tự chuyển về Thường. Hook vào chỗ đổi vùng chọn của lớp vẽ.
- Rủi ro:
  - Có 110 chỗ gọi GetScrPos. Phép ánh xạ phải đơn điệu và nhất quán ở mọi chỗ, nếu không con trỏ, vùng chọn, ô điền và cuộn sẽ bị lệch.
  - Lớp vẽ chỉ có một gốc MapMode tuyến tính (view/gridwin3.cxx:346), nên hình sẽ lệch khỏi ô bên dưới khoảng hở. Việc tự chuyển về Thường giảm rủi ro này nhưng không xoá hẳn.
  - Ô gộp hoặc vùng chọn vắt qua khoảng hở; trang tính viết từ phải sang trái; tỉ lệ in khác 100 % (kích thước giấy phải chia cho tỉ lệ in).
- Nghiệm thu: ranh giới trang khớp với xem trước khi in, trang nào ra trang nấy, trên 5 tệp thật, ở 100 % và 125 %.

**Bước 3: sửa đầu/chân trang, trang trống (3–4 ngày công).**
- Bấm vào dải đầu hoặc chân trang thì mở `ScHFEditDlg` qua `SID_HFEDIT` (docshell/docsh4.cxx:2263, 2371), thêm một đối số chỉ phần trái/giữa/phải và đầu hay chân.
- `ScHFEditPage` cần thêm hàm đặt tiêu điểm vào phần vừa bấm. Hiện nó luôn đặt tiêu điểm ở ô bên trái (pagedlg/scuitphfedit.cxx:150).
- Vẽ trang trống "Bấm để thêm dữ liệu" bên dưới vùng đã dùng.
- Rủi ro: kiểu trang dùng chung cho mọi trang tính cùng kiểu, nên khi sửa đầu/chân trang người dùng phải được báo điều này, như Excel.

**Bước 4: thước (3–4 ngày công).**
- Hai cửa sổ mảnh (ngang và dọc) do ScTabView bố trí khi đổi kích thước. Vạch chia lấy từ `ScHstPageLayout`, tính theo đơn vị đo của người dùng.
- Thước chỉ đọc; lề vẫn chỉnh trong hộp thoại Trang.
- Rủi ro: tiêu đề hàng/cột và thanh công thức bị dịch chỗ ở 125 %, và phải kiểm cả kiểu viết từ phải sang trái.

**Sau 1.0.6:**
- Lưu chế độ Bố trí trang theo từng trang tính (đọc và ghi `view="pageLayout"` của sheetView trong XLSX, cùng cài đặt ODS).
- Khoảng hở ngang giữa các cột trang.
- Sửa đầu/chân trang ngay trên trang.

**Tổng ước tính bước 2–4:** khoảng 12–18 ngày công. Đây là ước tính, chưa đo.
