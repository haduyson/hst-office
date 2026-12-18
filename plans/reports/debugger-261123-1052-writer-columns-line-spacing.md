# HST Writer: chia cột theo vùng chọn và giãn dòng 1,3 (chẩn đoán, chưa sửa)

Ngày 23/11/2026, giờ Asia/Saigon. Báo lỗi 10:52 từ người dùng qua chủ dự án.

## Tóm tắt

Cả hai lỗi đều tái hiện được trên HST Office 1.0.3 (Linux, gói deb chính thức) và trên gói Linux CI của main 05741462, cha trực tiếp của 25d74d35 xét theo các tệp liên quan; kết quả giống hệt nhau.

1. **Chia cột cả tài liệu.** Nút Bố cục ▸ Cột trên ribbon gửi `.uno:PageColumnType`. Lệnh này luôn đổi số cột của **kiểu trang** hiện tại (mọi trang dùng "Kiểu dáng trang mặc định"), không quan tâm vùng chọn. Lỗi có từ LibreOffice gốc, HST không vá đường này. LibreOffice gốc vẫn làm được việc chia cột cho vùng chọn, nhưng chỉ qua hộp Định dạng ▸ Cột (`.uno:FormatColumns`) với "Áp dụng cho: Lựa chọn". Hộp đó tạo một section 2 cột quanh đoạn đã chọn. Khi lưu DOCX, section này thành hai ngắt section liên tục, giống cách Word làm. Mục "Thêm tùy chọn" trong popup ribbon lại mở hộp Thiết lập trang, tab Cột, và hộp đó **ẩn** ô "Áp dụng cho". Vì vậy người dùng ribbon không có đường nào để chia cột chỉ cho một đoạn.
2. **Không đặt được giãn dòng 1,3.** Chế độ "Nhiều" (Proportional) có nhận 1,3 dòng, nhưng ô giá trị tính bằng **%** (số nguyên, tối thiểu 6%). Gõ `130%` hoặc `130` thì đúng (130%). Gõ `1.3` theo kiểu Word thì ra **13%**, vì locale vi_VN coi dấu chấm là dấu phân cách hàng nghìn. Gõ `1,3` thì ra **6%** (1,3% bị kẹp lên mức tối thiểu). Cả hai trường hợp đều cho các dòng chồng lên nhau, và người dùng thấy như "không cho phép". DOCX có `w:line="312" w:lineRule="auto"` mở ra đúng 130% và lưu lại vẫn là `312`, nên định dạng tệp không có lỗi. Đây là lỗi giao diện và đơn vị, có từ LibreOffice gốc. HST không đổi phần giãn dòng của hộp Đoạn văn.

Cả hai lỗi đều phải sửa C++ thì mới giống Word ở mọi lối vào. Mỗi lỗi có một phương án tạm chỉ dùng ribbon/Python, ghi ở mục Đề xuất.

## Môi trường và cách tái hiện

- 1.0.3: `/data/hst-release/1.0.3/linux-ci/HSTOffice_1.0.3_Linux_x86-64.deb`, giải nén vào `/data/hst-agents/writer-columns-spacing/r103`.
- main: CI chưa có gói Linux của 25d74d35 (run 45105325890 đang chạy lúc 11:00). Tôi dùng gói Linux thành công gần nhất trên main, run 45028133616 (05741462). Gói deb lấy từ bản đã tải sẵn ở `/data/hst-agents/verify-1-0-4-linux/artifact` (chỉ đọc). `libmergedlo.so` có giờ 22/11 22:58, khớp với artifact của run đó, và khác bản 1.0.3. Commit này là tổ tiên của 25d74d35 và chỉ khác ở 3 tệp không liên quan: `hst-start-center-redesign.patch`, `hst-windows-com-registration-no-start-crash.patch` và `series`. Từ v1.0.3 đến 25d74d35 không có patch nào đụng tới `viewtab.cxx`, `PageColumnControl`, `column.cxx`, `regionsw.cxx`, `paragrph.cxx`, `paraindentspacing.ui` hay `ParaLineSpacingControl`.
- Kịch bản dò (đã xoá cùng thư mục làm việc; bản nháp đầu còn ở `/tmp/claude-0/-home-office/9b7a3a59-b584-43cf-95a7-4b248497ec7a/scratchpad/probe_cols_spacing.py`) dùng `tests/runtime/hst_dialog_uitest.py` (UITest, plugin svp, không dùng Xvfb), locale vi_VN, hồ sơ người dùng mới. Thư mục làm việc đã được xoá khi xong.

## Lỗi 1: chia cột một đoạn thì cả tài liệu bị chia

### Đường đi của lệnh (bằng chứng)

| Thành phần | Vị trí | Hành vi |
|---|---|---|
| Nút ribbon `btnLayoutPageColumnType` | `patches/libreoffice/hst-ribbon-ux-writer.patch:4740-4743`, nhóm `gdLayoutPageLayout` ở `scripts/patches/ribbon_ux_writer_tabs.py:67` | `action-name` = `.uno:PageColumnType` (GtkMenuToolButton, popup `PageColumnPopup`) |
| Popup Một, Hai, Ba, Trái, Phải | `sw/source/uibase/sidebar/PageColumnControl.cxx:90-114` (bản gốc 26.8.3.1, HST không vá) | gửi `SID_ATTR_PAGE_COLUMN` với giá trị 1..5 |
| "Thêm tùy chọn" | `PageColumnControl.cxx:116-120` | `FN_FORMAT_PAGE_COLUMN_DLG` (`.uno:PageColumnDialog`) mở hộp kiểu trang (TemplateDialog8), tab "Cột" |
| Xử lý `SID_ATTR_PAGE_COLUMN` | `sw/source/uibase/uiview/viewtab.cxx:559-615` | dựng `SwFormatCol` từ `rDesc.GetMaster()`, rồi gọi `rSh.ChgPageDesc(rSh.GetCurPageDesc(), aDesc)`. Không kiểm `HasSelection()`, không kiểm `GetCurrSection()`. Khoảng cách cột (gutter) = 0 |
| Hộp `.uno:FormatColumns` (gốc) | `sw/source/ui/frmdlg/column.cxx:121-127, 177-180, 266-274` | khi có vùng chọn thì thêm mục "Lựa chọn". Bấm OK thì gửi `FN_INSERT_REGION` với `RES_COL`, tức là chèn section có cột |
| `.uno:InsertSection` | `sw/source/uibase/dialog/regionsw.cxx:84-98, 143-145` | nhận tham số `Columns` (`SID_ATTR_COLUMNS`), gọi `rSh.InsertSection` quanh vùng chọn (gutter 0) |

### Kết quả chạy thử (1.0.3; main: giống hệt)

Tài liệu có 3 đoạn, bôi đen đoạn 2.

- `.uno:PageColumnType=2`: kiểu trang `Standard` chuyển thành **2 cột**, số section = 0. Cả tài liệu bị chia cột, đúng như báo lỗi.
- Hộp `.uno:FormatColumns`: ô "Áp dụng cho" có `['Lựa chọn', 'Kiểu trang: Kiểu dáng trang mặc định']` và mặc định chọn **Lựa chọn**. Đặt 2 cột rồi bấm OK thì kiểu trang vẫn 0 cột và có section `Phần1` 2 cột bao đúng đoạn 2. LibreOffice gốc **làm được**.
- `.uno:InsertSection?Columns:short=2` với vùng chọn cho kết quả giống hệt. Lưu DOCX ra 3 `w:sectPr`: `nextPage`, rồi `continuous` có `<w:cols w:num="2" w:space="0">`, rồi `continuous`. Đây là cấu trúc Word dùng khi chia cột một đoạn. Mở lại DOCX trong HST thì đoạn 2 vẫn nằm trong section 2 cột.
- `.uno:PageColumnDialog` (mục "Thêm tùy chọn") mở tab "Cột" của hộp kiểu trang. `applytolb` có nhưng **bị ẩn**, nên hộp này chỉ đổi được kiểu trang.

### Nguyên nhân

`viewtab.cxx:559-615` luôn áp số cột cho kiểu trang. Ribbon HST nối thẳng nút Cột vào lệnh này (`hst-ribbon-ux-writer.patch:4743`). Word có hành vi khác:
- có vùng chọn thì chèn ngắt section liên tục quanh vùng chọn và đặt số cột cho section đó;
- không có vùng chọn thì đổi số cột của section hiện tại.

Có thêm một hệ quả. Khi con trỏ đã nằm trong một section có cột, các nút trên ribbon vẫn đổi kiểu trang, nên người dùng không trả section đó về 1 cột từ ribbon được. Trạng thái `StateTabWin` (`viewtab.cxx:1441+`) cũng chỉ đọc cột của kiểu trang.

### Đề xuất (giống Word)

- **A. Khuyến nghị: sửa C++, patch mới, ví dụ `hst-sw-columns-selection.patch`, trong `SwView::ExecTabWin`, mục `SID_ATTR_PAGE_COLUMN`:**
  1. Nếu `rSh.HasSelection() && rSh.IsInsRegionAvailable()` và vùng chọn không trùng một section sẵn có: dựng `SwFormatCol` theo bề rộng vùng (như `regionsw.cxx:88-97`), gồm cả hai kiểu Trái/Phải 2/3, rồi `InsertSection`. Gom tất cả trong một nhóm Undo `SwUndoId::INSSECTION`.
  2. Nếu không có vùng chọn và con trỏ nằm trong section: đổi `RES_COL` của section đó (`UpdateSection`), giống "This section" của Word.
  3. Các trường hợp còn lại giữ hành vi kiểu trang như hiện nay.
  4. `StateTabWin` báo cột của section hiện tại để nút trên ribbon sáng đúng.
  5. Nên đặt khoảng cách cột mặc định 1,27 cm như Word (hiện là 0, xuất DOCX ra `w:space="0"`, chữ hai cột dính nhau).

  Công sức khoảng 1–1,5 ngày, gồm test CppUnit (uiwriter: chọn đoạn, PageColumnType=2, kiểm 1 section 2 cột và kiểu trang 1 cột, rồi kiểm DOCX ra 3 sectPr) và chạy lại `check-docx-word-interop`. Rủi ro trung bình-thấp: chỉ một hàm xử lý, nhưng thanh bên Trang ▸ Cột dùng chung slot nên cũng đổi theo (theo hướng giống Word). Cần kiểm thêm khi vùng chọn nằm trong bảng, khung (frame) hoặc chú thích cuối trang, những chỗ `IsInsRegionAvailable()` trả false thì phải lùi về kiểu trang hoặc tắt nút.
- **B. Bản vá rất nhỏ, có thể đưa vào 1.0.4:** đổi mục "Thêm tùy chọn" của popup sang `FN_FORMAT_COLUMN` (`.uno:FormatColumns`) ở `PageColumnControl.cxx:118`. Hộp này đã chạy thử: có "Lựa chọn" và mặc định chọn nó khi có vùng chọn. Phải sửa một dòng C++. Rủi ro thấp. Nó chưa sửa hành vi của các nút Một/Hai/Ba.
- **C. Không dùng C++, chỉ ribbon và Python:** thay popup bằng menu `Menu HstLayoutColumns` (như `Menu HstLayoutBreaks` trong `ribbon_ux_writer_strings.py:139`). Mỗi mục gọi một lệnh Python của extension `hst-vietnamese-tools` (ví dụ `org.hst.office.vi:Columns`). Lệnh này kiểm vùng chọn rồi gửi `.uno:InsertSection?Columns:short=n` (đã thử dạng URL: đã chạy trên main, ra section `Phần1` 2 cột) hoặc `.uno:PageColumnType`. Kiểu Trái/Phải 2/3 làm qua API `TextSection.TextColumns`. Công sức khoảng 1 ngày, vẫn phải dựng lại gói vì `.ui` của ribbon nằm trong patch. Nhược điểm: mất ô xem trước và biểu tượng ngang/dọc của popup, thanh bên vẫn sai, và thêm một lối đi qua Python trên cả ba hệ điều hành.
- **Hướng dẫn tạm cho người dùng (không cần sửa mã):** bôi đen đoạn, gõ "chia cột" vào ô Tìm lệnh (FeatureSearch trỏ tới `.uno:FormatColumns`, `extensions/hst-vietnamese-tools/FeatureSearch.xcu:451-454`), chọn số cột, để "Áp dụng cho: Lựa chọn", rồi bấm OK.

## Lỗi 2: giãn dòng 1,3

### Lối vào

- Ribbon Trang đầu ▸ Đoạn: `btnHomeLineSpacing`, `.uno:LineSpacing` (`hst-ribbon-ux-writer.patch:2604`). Popup gốc `ParaLineSpacingControl` (svx, HST không vá) có 4 nút "Giãn dòng: 1 / 1,15 / 1,5 / 2" và khung "Giá trị tùy chỉnh" với danh sách 8 chế độ cùng ô `percent_box` tính bằng % (`svx/uiconfig/ui/paralinespacingcontrol.ui:160-216`, `lower`=6; `ParaLineSpacingControl.cxx:71, 345-346`). Popup **không có** mục "Tùy chọn giãn dòng…". Hộp Đoạn văn chỉ mở được bằng mũi tên mở rộng của nhóm Đoạn hoặc từ menu chuột phải.
- Hộp Đoạn văn, tab "Thụt lề và Giãn cách": `hst-dlg-paragraph.patch` chỉ thêm Đặc biệt/Bằng và danh sách Căn lề, không đổi giãn dòng. Danh sách giãn dòng chạy thử ra `['Đơn', '1,15 dòng', '1,5 dòng', 'Đôi', 'Nhiều', 'Tối thiểu', 'Cộng thêm', 'Chính xác']`, nghĩa là bản dịch đã dùng "Nhiều" giống Word. Ô giá trị là `spinED_LINEDISTPERCENT`, `FieldUnit::PERCENT` (`cui/source/tabpages/paragrph.cxx:969`), phạm vi 6..65535 (`cui/uiconfig/ui/paraindentspacing.ui:25-31`), đọc và ghi `SetPropLineSpace` (`paragrph.cxx:296-299, 1051, 1120-1126`).

### Kết quả chạy thử (chế độ "Nhiều")

| Gõ vào ô | 1.0.3 | main |
|---|---|---|
| `130%` | 130% (đúng) | 130% (đúng) |
| `130` | 130% (đúng) | 130% (đúng) |
| `1.3` | **13%** | **13%** |
| `1,3` | **6%** | **6%** |
| `1,3` ở chế độ "Tối thiểu" | 1,3 cm (Mode=1, 1300) | 1,3 cm |

DOCX `w:line="312" lineRule="auto"` (1,3), `276` (1,15) và `300` (1,25) mở ra Mode=0 PROP với 130/115/125, và lưu lại vẫn là `312/276/300`. Định dạng tệp không có lỗi. Lệnh `.uno:LineSpacing` với `LineSpacing.Mode=0, LineSpacing.Height=130` đặt đúng 130% (1.0.3 và main).

### Nguyên nhân

Word hiển thị chế độ "Multiple" theo **số dòng**: nhận số thập phân 0,06–132, mặc định hiện "1,3" cho giãn dòng 1,3. LibreOffice hiển thị cùng giá trị đó theo **phần trăm nguyên** (`paragrph.cxx:969`, `paraindentspacing.ui:25-31`; ô trên ribbon ở `ParaLineSpacingControl.cxx:71`, `paralinespacingcontrol.ui:214-219`). Người quen Word gõ `1.3` hoặc `1,3`. Trong locale vi_VN, bộ phân tích số đọc `1.3` thành 13 (dấu chấm là dấu phân cách hàng nghìn) và đọc `1,3` thành 1,3%, giá trị này làm tròn và kẹp lên 6%. Ô không báo lỗi, chỉ lặng lẽ đặt 13% hoặc 6%. Cơ chế giãn dòng của LibreOffice làm được 1,3. Lỗi nằm ở đơn vị hiển thị, không phải thiếu tính năng.

### Đề xuất (giống Word)

- **A. Khuyến nghị: sửa C++, patch mới, ví dụ `hst-line-spacing-multiple.patch`.** Ở chế độ "Nhiều", ô hiển thị số dòng có 2 chữ số thập phân, phạm vi 0,06–132, đổi qua lại theo `PropLineSpace = round(value*100)`. Cần sửa:
  - `SvxStdParagraphTabPage`: Reset, FillItemSet, `LineDistHdl_Impl`, `set_unit(FieldUnit::NONE)` + `set_digits(2)`, cùng adjustment trong `.ui`;
  - `ParaLineSpacingControl`: `percent_box`.

  Có thể thêm phép thử ngược: chuỗi có `%` thì hiểu là phần trăm, để người quen LibreOffice vẫn gõ được "130%". Đồng thời thêm vào popup ribbon mục "Tùy chọn giãn dòng…" (`.uno:ParagraphDialog`), và nếu được thì thêm các nút 2,5 và 3,0 như Word. Công sức khoảng 0,5–1 ngày, cộng thêm việc mở rộng `tests/runtime/dialogs_writer_paragraph_font_cases.py` (gõ "1,3" ra 130). Rủi ro thấp-trung bình: trang `SvxStdParagraphTabPage` dùng chung cho Writer, Calc, Impress, Draw và hộp kiểu đoạn, nên thay đổi có ở mọi nơi (đúng ý giống Word/PowerPoint) và phải chạy lại `check-dialogs-writer/slides/sheets`. Phải giữ đúng giá trị khi đọc kiểu có sẵn (ví dụ 115 hiện "1,15").
- **B. Không dùng C++, chỉ ribbon:** thay popup `.uno:LineSpacing` bằng menu `Menu HstHomeLineSpacing` gồm 1,0 / 1,15 / 1,3 / 1,5 / 2,0 / 2,5 / 3,0. Các mục dùng `.uno:LineSpacing?LineSpacing.Mode:short=0&LineSpacing.Height:short=NNN` (dạng URL đã chạy thử trên main: Height=125 ra đúng 125%), cùng mục "Tùy chọn giãn dòng…" trỏ tới `.uno:ParagraphDialog`. Công sức khoảng 0,5 ngày, sửa `ribbon_ux_writer_*.py` và sinh lại patch. Rủi ro thấp, nhưng menu tĩnh không có dấu chọn cho giá trị hiện tại, và **không sửa** được ô % trong hộp Đoạn văn, tức là đúng chỗ người dùng báo.
- **Hướng dẫn tạm:** trong hộp Đoạn văn chọn "Nhiều" và gõ `130` (hoặc `130%`).

## Mốc thời gian

- 10:52: nhận báo lỗi.
- 10:56: bắt đầu tải gói deb main (run 45028133616).
- 11:00–11:08: chạy thử 1.0.3 xong. Lỗi 1: PageColumnType chia cả trang, FormatColumns "Lựa chọn" tạo section. Lỗi 2: "1.3" ra 13%, "1,3" ra 6%. DOCX 312 giữ đúng.
- 11:13: chạy thử main xong, kết quả giống 1.0.3. Đã dừng tiến trình tải chậm (khoảng 5 MB/phút) và dọn dẹp.

## Đề xuất đưa vào phiên bản

- 1.0.4 (đang build): có thể nhận lỗi 1 phương án B (một dòng C++) và lỗi 2 phương án B (chỉ ribbon). Cả hai rủi ro thấp, nhưng vẫn phải dựng lại gói.
- 1.0.5: lỗi 1 phương án A và lỗi 2 phương án A (giống Word hoàn toàn, có test).

## Giám sát và phòng tái diễn

- Thêm vào `check-docx-word-interop.py` một ca "chia cột vùng chọn". Hiện chưa có test nào kiểm rằng cột chỉ áp cho vùng chọn.
- Thêm vào `dialogs_writer_paragraph_font_cases.py` một ca nhập giãn dòng kiểu Word.

## Câu hỏi còn mở

- Có muốn thanh bên (Trang ▸ Cột) cũng đổi theo hành vi giống Word không? Phương án A sẽ đổi cả thanh bên.
- Khoảng cách cột mặc định nên là 1,27 cm như Word hay giữ 0 như LibreOffice?
- Popup giãn dòng có cần thêm nút 2,5 và 3,0 như Word không?

Status: DONE
