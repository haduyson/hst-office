# HST Writer: nút Cột chia cột theo vùng chọn, giống Word

Ngày 23/11/2026, giờ Asia/Saigon. Việc được chủ dự án duyệt lúc 11:15 để đưa vào 1.0.4. Chẩn đoán gốc nằm ở [debugger-261123-1052-writer-columns-line-spacing.md](debugger-261123-1052-writer-columns-line-spacing.md), Lỗi 1, phương án A.

## Kết quả

Việc đã xong và test xanh. Nhánh `fix/writer-columns-selection-1.0.4` @ `8d21853e` tách từ `25d74d35` và đã push. Tôi chưa merge vào main. S0 đã được báo lúc có test xanh.

- Patch mới: `patches/libreoffice/hst-sw-columns-apply-to-selection.patch` (sửa 3 tệp LibreOffice, vẫn giữ MPL). Không sửa patch nào khác, kể cả `hst-ribbon-ux-writer.patch`: ribbon đã gửi đúng lệnh `.uno:PageColumnType`, còn popup là `PageColumnControl` của sw.
- `series`: thêm đúng một dòng `hst-sw-columns-apply-to-selection.patch`, đặt sau `hst-writer-html-paste-no-absolute-frames.patch` (nhóm Writer). Dòng này cố ý không nằm ở cuối tệp, để không đụng dòng mà tác tử giãn dòng đang thêm.
- Không tệp nào trong series chạm vào `viewtab.cxx`, `PageColumnControl.cxx` hay `sw/qa/uibase/uiview/uiview.cxx`. Patch áp ở fuzz 0 lên mã gốc 26.8.3.1 (`patch --fuzz=0`). Không đổi `.ui` nên không phải chạy gla11y.

## Hành vi mới (`SwView::ExecTabWin`, `SID_ATTR_PAGE_COLUMN`)

Các bước được xét theo thứ tự sau:

1. **Con trỏ nằm trong section có cột.** Section được chọn là section gần nhất bao con trỏ có từ 2 cột trở lên, bỏ qua section mục lục. Nếu có vùng chọn thì hai đầu vùng chọn phải nằm trong cùng section đó, hoặc vùng chọn trùng đúng một section. Khi đó lệnh đổi cột của chính section ấy:
   - Hai, Ba, Trái, Phải: gọi `UpdateSection`.
   - Một: xem mục "Lựa chọn khi bấm Một" bên dưới.
2. **Có vùng chọn và chèn section được.** Điều kiện giống mục "Lựa chọn" của hộp Định dạng ▸ Cột: `IsInsRegionAvailable()`, và hai đầu vùng chọn cùng một section, hoặc cả hai không nằm trong section nào. Khi đó lệnh chèn section mới bao đúng vùng chọn với số cột đã chọn, tên tự sinh ("Phần1"…). Một kèm vùng chọn không tạo section 1 cột vô nghĩa. Nó đi xuống bước 3.
3. **Các trường hợp còn lại:** đổi cột của kiểu trang như cũ.

Các điểm chung:

- **Trái/Phải:** giữ tỉ lệ 2:1 như kiểu trang vẫn làm. Trái có cột trái rộng gấp đôi, Phải ngược lại. Tỉ lệ này nay tính trên bề rộng chữ, không tính khoảng cách cột, nên `StateTabWin` vẫn nhận ra Trái/Phải khi khoảng cách khác 0.
- **Khoảng cách cột mặc định 1,27 cm (720 twip):** áp cho section mới, cho section và kiểu trang khi chuyển từ 1 cột lên nhiều cột, và khi khoảng cách hiện tại là 0. Cột đã có khoảng cách khác 0 thì giữ nguyên. Ở vùng hẹp (ô bảng), tổng khoảng cách bị giới hạn ở mức nửa bề rộng.
- **Hoàn tác:** mỗi lần bấm là một bước Undo. Chèn section được gom trong `INSSECTION`, đổi section trong `CHGSECTION`, gỡ section trong `DELSECTION`. Đường kiểu trang vẫn là một bước `ChgPageDesc` như trước.
- **Đầu vào:** giá trị nằm ngoài 1..5 (chẳng hạn từ macro) bị bỏ qua và ghi `SAL_WARN`. Trước đây các giá trị đó ra 2 cột.
- **`StateTabWin`:** khi con trỏ nằm trong section có cột (cùng quy tắc như bước 1), lệnh báo số cột và kiểu Trái/Phải của section đó. Ngoài trường hợp này, lệnh báo theo kiểu trang. Trạng thái được cập nhật mỗi lần con trỏ di chuyển, vì `SelectShell` gọi `InvalidateAll`.
- **"Thêm tùy chọn":** mở `.uno:FormatColumns` (FN_FORMAT_COLUMN), hộp có ô "Áp dụng cho". Khi FormatColumns bị tắt, ví dụ lúc đang chọn một hình vẽ, mục này lùi về hộp kiểu trang như cũ.
- **Thanh bên Trang ▸ Cột** dùng chung `SID_ATTR_PAGE_COLUMN`, nên cũng đổi theo hành vi mới (giống Word). Thay đổi này đã được chấp nhận theo yêu cầu, mục 7.

### Lựa chọn khi bấm Một trong section

- Section chỉ dùng để chia cột thì bị **gỡ**: `DelSectionFormat` giữ nguyên chữ và Undo một bước đưa section trở lại. Section được coi là "chỉ chia cột" khi thỏa hết các điều kiện sau:
  - là section nội dung thường;
  - không bảo vệ, không ẩn, không có điều kiện;
  - trong format chỉ có các thuộc tính `RES_COL`, `RES_COLUMNBALANCE`, `RES_FRM_SIZE`, `RES_CNTNT` (liên kết tới nút của chính section), `RES_FILL_ORDER` (do layout cột tự ghi, colfrm.cxx:255/265), `RES_FRAMEDIR` = Environment, `RES_PROTECT`/`RES_EDIT_IN_READONLY` ở giá trị tắt, hoặc những thuộc tính chỉ lặp lại giá trị mặc định.
- Mọi section khác **được giữ lại và đặt về 1 cột**, ví dụ section có thuộc tính khác như gom chú thích cuối, nền hay lề, hoặc section nhập từ DOCX.
- Lý do: section do chính nút Cột tạo ra thì gỡ đi là đúng ý người dùng. Sau khi gỡ, trạng thái hiện "1 cột", và lần bấm Hai tiếp theo khi không có vùng chọn sẽ đổi kiểu trang đúng quy tắc 3, thay vì để lại một section rỗng nghĩa mà nút không còn chạm tới. Section mang thêm cài đặt thì không bị xóa, nên không mất dữ liệu.
- Rủi ro còn lại: một liên kết hay tham chiếu chéo trỏ tới tên của section tự sinh sẽ mất đích sau khi section bị gỡ. Trường hợp này hiếm, vì các section đó có tên tự sinh "PhầnN".

## Test (CppunitTest_sw_uibase_uiview, `sw/qa/uibase/uiview/uiview.cxx`)

| Test | Kiểm |
|---|---|
| `testPageColumnTypeSelectionInsertsSection` | Có vùng chọn, bấm Hai: có 1 section 2 cột chứa đúng "B", kiểu trang 1 cột, khoảng cách 720, trạng thái 2, số bước Undo +1, một Undo đưa tài liệu về như cũ |
| `testPageColumnTypeSelectionLeftColumns` | Trái: tỉ lệ chữ 2:1 khi có khoảng cách, trạng thái 4, kiểu trang không đổi |
| `testPageColumnTypeInColumnSection` | Con trỏ trong section 2 cột: trạng thái 2. Bấm Ba: section 3 cột, khoảng cách 720. Bấm Một: section bị gỡ, chữ "B" còn, trạng thái 1, một Undo đưa section 3 cột trở lại |
| `testPageColumnTypeOneKeepsSectionWithOtherSettings` | Section có gom chú thích cuối: bấm Một thì section còn, 0 cột |
| `testPageColumnTypeNoSelectionChangesPageStyle` | Không vùng chọn, không section: kiểu trang 2 cột, khoảng cách 720, Undo một bước |
| `testPageColumnTypeSelectionDocxExport` | DOCX có `w:p/w:pPr/w:sectPr[w:type=continuous]/w:cols[@w:num=2][@w:space=720]`, sectPr của thân tài liệu không có 2 cột |

Các lượt chạy qua hàng đợi (`--no-package --modules sw --test CppunitTest_sw_uibase_uiview`):

| Job | Commit | Kết quả |
|---|---|---|
| `q261123-113017-8bf6` | `2bc29577`, chỉ có test | **Đỏ**: 6/6 test mới hỏng, 19 test cũ đạt |
| `q261123-113040-a971` | `5c912afe` | 1 test hỏng: section tự tạo không được nhận là "chỉ chia cột", do có `RES_CNTNT` |
| `q261123-115359-f2e3` | `a39b2b1a` | 1 test hỏng: còn `RES_FILL_ORDER`. Tôi thêm thông báo liệt kê which-id vào test (commit `f748f6d2`, job `q261123-121147-f460`) để xác định đúng thuộc tính |
| `q261123-122318-21ec` | `8d21853e` | **Xanh**: 25/25 |

## Thử thật trên Linux (Xvfb, gtk3, locale vi_VN)

Môi trường thử: gói deb main 05741462 (`/data/hst-agents/verify-1-0-4-linux/artifact`) cộng overlay sw của job `q261123-122318-21ec`. Ảnh lưu ở `plans/reports/assets/writer-columns-selection-261123/` (`truoc-sua/` và `sau-sua/`).

| Bước | Trước khi sửa (gói gốc) | Sau khi sửa (overlay) |
|---|---|---|
| Bôi đen đoạn 2, bấm Hai | Kiểu trang 2 cột, không có section (cả tài liệu bị chia) | Có section "Phần1" 2 cột chỉ bao đoạn 2, kiểu trang 0 cột, khoảng cách 1,27 cm (`02-after-two-columns`) |
| Lưu DOCX | 1 sectPr `nextPage` có `w:cols num=2 space=0` | 3 sectPr: `nextPage`, `continuous` có `w:cols num=2 space=720 equalWidth=true`, `continuous` |
| Mở lại DOCX | Section nhập 2 cột, khoảng cách 0 | Đoạn 2 vẫn 2 cột, khoảng cách 1,27 cm (`03-reopened-docx`) |
| Trong section nhập từ DOCX, bấm Một | Không đổi (nút đổi kiểu trang) | Section về 0 cột và được giữ lại, vì section nhập từ DOCX mang thêm thuộc tính (`04-reopened-one-column`) |
| Tài liệu mới, Ba trên vùng chọn rồi Một | Kiểu trang 3 cột, rồi về 1 | Section 3 cột (1,27 + 1,27 cm), rồi section bị gỡ, chữ còn |
| Bấm thật trên ribbon: Bố cục ▸ Cột ▸ 2 cột (xdotool) | Không thử | Có section "Phần1" 2 cột (`10`–`12`) |
| Thêm tùy chọn, con trỏ trong section | Không thử | Hộp Cột có "Áp dụng cho: Phần hiện tại", 2 cột, giãn cách 1,27 cm (`14-more-options`) |
| Ctrl+Z | Không thử | Section biến mất sau một bước (`15-after-ctrl-z`) |

Sau khi thử xong, tôi đã dừng Xvfb `:117` và mọi soffice mình bật. Không còn tiến trình nào.

## Giới hạn và điểm cần biết

- Popup Cột của ribbon (`PageColumnControl`, mã gốc) không tô sáng mục đang chọn. Trạng thái mới của `StateTabWin` hiện ra ở thanh bên Trang ▸ Cột. Muốn popup cũng tô sáng thì phải sửa thêm trong `PageColumnControl` (ngoài phạm vi việc này).
- Kiểu trang đã có nhiều cột mà bôi đen rồi bấm Hai: section mới nằm trong một cột của trang. Đây cũng là hành vi của hộp FormatColumns gốc, vì section của LibreOffice không vượt được cột trang. Word sẽ cắt section trang ra.
- Vùng chọn nằm bên trong một section có cột: lệnh đổi cột của cả section đó, không lồng thêm section mới. Tôi chọn cách này để tránh cột lồng trong cột. Word sẽ cắt section ra làm ba.
- Vùng chọn vắt qua ranh giới section, hoặc vùng chọn trong bảng ở chế độ chọn ô: lệnh đổi kiểu trang như cũ (quy tắc 3).
- Kiểu trang có nhiều cột với khoảng cách 0 (ví dụ do HST cũ tạo ra) sẽ được nâng lên 1,27 cm khi bấm lại nút.
- Chưa chạy `check-docx-word-interop` và các test sw khác. Thay đổi chỉ nằm trong `ExecTabWin`/`StateTabWin` của một slot và trong popup, nhưng nên để lượt build 1.0.4 đầy đủ chạy bộ kiểm thường lệ.

## Dọn dẹp

- Đã xoá cây riêng `/data/hst-agents/writer-columns-sel` (mã trích từ tarball, deb giải nén, overlay).
- Đã xoá worktree `/home/wt/writer-columns-sel` sau khi push.

## Câu hỏi còn mở

- Có cần popup ribbon tô sáng mục cột đang dùng không? Nếu có thì phải làm thêm một thay đổi nhỏ trong `PageColumnControl`.
- Có nên thêm ca "chia cột vùng chọn" vào `check-docx-word-interop.py` như chẩn đoán đã đề xuất không?

Status: DONE
Summary: Nút Cột (ribbon và thanh bên) nay tạo section có cột quanh vùng chọn, hoặc đổi section có cột đang chứa con trỏ; các trường hợp khác vẫn đổi kiểu trang. Khoảng cách cột mặc định là 1,27 cm, Undo một bước, DOCX ra ngắt section liên tục. Test đỏ trước khi sửa (6/6 hỏng), xanh sau khi sửa (25/25), và đã thử thật trên Xvfb.
