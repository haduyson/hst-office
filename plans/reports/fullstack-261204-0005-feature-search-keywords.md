# Tìm tính năng (Alt+Q / Shift+Esc): từ khóa thông dụng Việt/Anh và sửa xếp hạng — 1.0.5

Nhánh `feat/feature-search-keywords-1.0.5` (tách từ `origin/rc/1.0.5-test` @ `c6dfde8f`), đã đẩy lên origin. Không
merge rc/main, không đổi VERSION. Worktree `/home/wt/fsearch-kw` (gỡ khi xong).

Commit đầu nhánh: `805e4ceb` (origin/feat/feature-search-keywords-1.0.5)

| Commit | Nội dung |
|---|---|
| `0689fedd` fix(search) | patch mới `hst-feature-search-rank-bonus.patch` (cuối `series`): thưởng chỉ đổi thứ tự trong cùng hạng |
| `7f826999` feat(search) | `FeatureSearch.xcu`: 29 node mới + thêm từ cho 52 node có sẵn; test mới; ghi chú glossary |
| `805e4ceb` test(search) | `check-feature-search.py`: thêm truy vấn "in dam", "canh giua", "align left", "chen ngay", "bold" |

## 1. Từ khóa (FeatureSearch.xcu)

Áp dụng danh sách đề xuất của agent đo, sau khi đối chiếu từng lệnh với menu/ribbon thật (cây tham chiếu
`/data/hst-office-build/src/lo`: `*/uiconfig/*/menubar/menubar.xml`, `ui/notebookbar.ui`; các patch ribbon trong
series). Quyết định khác đề xuất:

| Đề xuất | Thực tế trên HST | Làm |
|---|---|---|
| `.uno:LeftPara` / `.uno:RightPara` | ribbon Writer và Slides dùng `.uno:StartPara`/`.uno:EndPara` (nhãn "Căn trái"/"Căn phải"); Sheets dùng `.uno:AlignLeft`/`AlignRight`/`AlignHorizontalCenter`/`AlignBlock`; LeftPara chỉ có ở menu Slides | từ khóa gắn StartPara/EndPara/CenterPara/JustifyPara + 4 lệnh Align* của Sheets. Không gắn LeftPara/RightPara: lệnh có từ khóa mà không có trên menu/ribbon được thêm thành mục riêng (`addKeywordOnlyContent`), sẽ ra hai dòng "Căn trái" |
| `.uno:FontColor` | không có trên ribbon/menu nào; nút màu chữ là `.uno:Color` ("Màu chữ") ở cả 3 ứng dụng | gắn `.uno:Color` |
| `.uno:NewDoc` | nhãn "Mẫu" (trình quản lý mẫu); nút "Mới" của ribbon/menu Tệp là `.uno:AddDirect` ("Tài liệu mới") | gắn `.uno:AddDirect` |
| node mới `autofiltercmd` (`.uno:AutoFilter`) | `.uno:AutoFilter` là lọc của biểu mẫu Base; Sheets dùng `.uno:DataFilterAutoFilter`, đã có node `autofilter` | chỉ thêm "bộ lọc tự động" vào node `autofilter` |
| `insertdatefield` | Writer `.uno:InsertDateField`; Slides `.uno:InsertDateFieldFix`; Sheets `.uno:InsertCurrentDate` (ribbon) | 3 node cùng bộ từ |
| "đẩy ra" (giảm thụt lề) | trùng đúng nhãn "Đẩy ra" của `.uno:ExtrusionToggle` | bỏ |
| `copy` chỉ "copy" | — | thêm "chép copy"; "dán tệp" giữ theo bộ đo |

Từ chung ("in", "copy", "cut", "open", "center", "new") quyết định bằng mô phỏng (sau sửa xếp hạng): "in" → In,
In hai mặt, In trực tiếp…; "copy" → Lưu thành (có "save a copy"), Sao chép; "cut" → Cắt; "open" → Mở; "center" →
Căn giữa (Sheets: Gộp và căn giữa, Căn giữa); "tô" không kéo Sắp xếp lên dù có "sort a to z" (nhãn "Tô…" đứng
trước). Từ khóa chỉ khớp ở hạng 75/65, luôn dưới mọi nhãn khớp nguyên từ, nên giữ được. Không có tên hãng khác.

Thêm phần tiếng Anh (mục 2) theo tên nút ribbon thông dụng cho các lệnh phổ biến, ưu tiên nhóm điểm thấp:
"insert page break", "numbered list", "bullet list", "insert footnote/endnote", "insert header/footer", "insert
link", "insert chart/equation/symbol/bookmark/caption", "cross-reference", "insert table of contents", "spelling
and grammar", "export as pdf", "open file", "new document", "show/hide", "show markup", "accept all", "view macros",
"custom sort", "sort smallest to largest", "merge & center", "insert rows/columns", "delete rows", "insert pivot
table", "clear all formatting", "change case", "paper size", "start mail merge", "tell me"… Không nhồi toàn bộ.

## 2. Lỗi xếp hạng

Nguyên nhân: `scoreMatch` cộng thưởng (+8 lệnh HST, +5 lệnh có từ khóa) vào chính hạng; các hạng cách nhau 5–10
nên "Chèn trích dẫn" (nguyên từ của nhãn 90 + 13 = 103) vượt "Dán" (nguyên nhãn 100). Sửa: patch MỚI
`patches/libreoffice/hst-feature-search-rank-bonus.patch` ở cuối `series` (không sửa patch cũ), `scoreMatch` trả
`hạng * 100 + thưởng`, thưởng ≤ 13 chỉ đổi thứ tự trong cùng hạng, đúng chú thích của patch gốc. Patch tạo từ tệp
của cây tham chiếu đã chứng minh ở trạng thái series (4 patch đụng `CommandPopup.cxx` reverse-apply fuzz 0), áp
dụng lại fuzz 0 ra đúng tệp mong muốn; không patch nào sau nó đụng tệp này. Bộ máy sắp xếp chỉ dùng điểm để so
sánh (`stable_sort`), không có ngưỡng nào khác.

## 3. Test

- `tests/unit/test_feature_search_ux.py`: bản mô phỏng Python theo công thức mới; GATE so hạng; thêm khẳng định
  "Định dạng tiền VND" trước "Cố định cột đầu tiên" (cùng hạng, thưởng xếp trước). 197 dòng (giới hạn 199).
- `tests/unit/test_feature_search_keywords.py` (mới): 117 truy vấn mẫu (Việt có dấu, không dấu, cách gọi, Anh; cả
  NFD) cho lệnh đã thêm; lệnh không có trên ribbon không được có từ khóa; "Dán"/"dan"/"DAN" ra Paste trước "Chèn
  trích dẫn" (có và không có từ khóa); thưởng không vượt hạng ở mọi mức khớp nhãn và từ khóa; kiểm nội dung patch và
  thứ tự series. Đột biến: thay mô phỏng bằng công thức cũ thì test thưởng/xếp hạng thất bại.
- `tests/unit` toàn bộ: 427 tệp, 420 qua. 7 lỗi: 6 có sẵn trên rc (chạy lại trên worktree rc sạch, cũng lỗi):
  `test_crash_handler_bounded_flush`, `test_crash_recovery_ui_watchdog`, `test_hst_icon_frame_set`,
  `test_light_appearance_default`, `test_mail_merge_design`, `test_pdf_pages_images_patch`;
  `test_citation_engine` lỗi khi chạy song song 8 luồng (đo thời gian), chạy riêng qua.
- `check-authored-lines.py`: 15 lỗi như rc (không thêm tệp nào quá 199 dòng). `check-doc-links.py` qua.
  `check-extensions.py`: các lỗi có sẵn ở tệp Python của extension, không liên quan `FeatureSearch.xcu`.
- Không đụng `.ui` nên không cần gla11y.

## 3b. Chạy thật

Bản dựng hàng đợi của nhánh @`7f826999`: Linux `q261203-235439-41c9` (deb 1.0.5-beta.1), Windows
`q261203-235454-966c` (MSI, HST5).

- **Linux/Xvfb** (`:147` riêng, đã dừng; deb giải nén vào thư mục riêng, đã xoá): `check-feature-search.py` chạy
  được nhưng 38/56 mục FAIL, phần lớn là mục có sẵn không liên quan (popup "under the box" lệch vị trí ở cả 3 ứng
  dụng; xdotool trên Xvfb không gõ được chữ có dấu nên "dán" thành "dn"; nhiều truy vấn cũ như "dinh dang",
  "van ban hanh chinh" trả rỗng do ô chưa nhận chữ). Mục mới qua: "align left" → Trang đầu ▸ Căn trái, "chen ngay"
  → Chèn ▸ Ngày. Đo trực tiếp bằng probe (bấm vào ô rồi gõ, có văn bản chọn và clipboard): "dan" → **Trang đầu ▸
  Dán** đứng đầu; "in dam", "bold" → Đậm; "canh giua", "align center" → Căn giữa; "copy" → Lưu thành, Sao chép;
  "cut" → Cắt; "paste" → Dán; "insert page break" → Chèn ▸ Ngắt trang; "chen so trang" → Trường số trang, Chèn ▸
  Số trang; "xuat ra pdf" → Tệp tin ▸ Xuất PDF; "highlight" → Màu tô sáng; "font color" → Màu chữ. Lưu ý: Dán/Sao
  chép/Cắt chỉ hiện khi lệnh bật (clipboard có nội dung, có vùng chọn), đúng hành vi lọc lệnh bị tắt. Vì vậy mục
  "dán" không đưa vào check tự động.
- **HST5** (khóa `console_lock.py` từ `origin/chore/test-console-lock`, chủ `fullstack-fsearch-kw`, lấy được ngay,
  nhả sau mỗi lượt; không dùng HST1/HST3/HST4): không cài đè bản HST Office 1.0.5 (1.0.5.100) đang cài; MSI giải
  nén kiểu admin (`msiexec /a`) vào `D:\hst-test\fsearch-kw`, chạy với hồ sơ riêng; DPI 96 (100 %) không đổi; sau
  cùng đã xoá thư mục (D: 20,5 GB trống). Ảnh: `plans/reports/assets/fsearch-kw-261204/` — `hst5-dan.png` (gõ
  "dán": Trang đầu ▸ Dán đầu, Dán đặc biệt kế tiếp, "Chèn trích dẫn" xuống dưới), `hst5-in-dam.png`,
  `hst5-q-bold.png` (Trang đầu ▸ Đậm), `hst5-canh-giua.png` (Căn giữa), `hst5-q-align-left.png`,
  `hst5-chen-so-trang.png`, `hst5-q-xuất-ra-pdf.png`, `hst5-copy.png`. Lượt thứ hai bị hộp "Lần trước HST Office bị
  đóng đột ngột" do lượt đầu tắt bằng Stop-Process (chỉ ở hồ sơ riêng, đã xoá); lượt ba dùng hồ sơ mới và đóng bằng
  Alt+F4.

## 4. Số liệu độ phủ trước/sau (mô phỏng offline)

Script: bản sao `scratchpad/kw/fm.py`, `eq.py` (từ `fsearch_measure.py`, `evaluate_queries.py`; thêm `FS_ROOT`,
`TIERED=1` = công thức mới). Bộ "cách gọi" đổi lệnh đích cho đúng ribbon (LeftPara→StartPara, RightPara→EndPara,
FontColor→Color, NewDoc→AddDirect, AutoFilter→DataFilterAutoFilter) và lệnh nhóm Calc/Trình chiếu đo trong đúng
ứng dụng; các cụm truy vấn giữ nguyên.

| Đo | Trước (số agent đo) | Trước (lệnh đích đúng) | Chỉ sửa xếp hạng | Sau (xếp hạng + từ khóa) |
|---|---|---|---|---|
| Nhãn Việt top 5 Writer | 1457/1462 | 1457/1462 | 1462/1462 | 1462/1462 |
| Nhãn Việt top 5 Sheets | 1296/1304 | 1296/1304 | 1304/1304 | 1304/1304 |
| Nhãn Việt top 5 Slides | 1222/1223 | 1222/1223 | 1222/1223 | 1222/1223 |
| Cách gọi Việt (230 cụm) | 138 (60 %) | 143 (62 %) | 144 (63 %) | **222 (97 %)** |
| Tên Anh Word/Excel (106 cụm) | 68 (64 %) | 70 (66 %) | 70 (66 %) | **105 (99 %)** |
| Tên Anh thêm (68 cụm, mới) | — | 10 (15 %) | 10 (15 %) | 66 (97 %) |
| Tên Anh gốc mọi lệnh (W/S/Sl) | 7,9/10,0/7,5 % | như trước | như trước | 9,4/11,7/8,9 % (không phải mục tiêu) |

Theo nhóm (Việt + Anh, sau): Định dạng chữ 98 %, Đoạn văn 95 % (trước 41 %), Chèn 96 % (57 %), Bố trí trang 100 %,
Kiểm tra 100 %, Tệp và in 100 % (57 %), Hiển thị 94 %, Chỉnh sửa 100 % (48 %), Công cụ 80 %, Calc 98 %, Trình chiếu
100 %, Trợ giúp 100 % (25 %). Tổng 327/336 = 97 % (mục tiêu ≥ 90 %).

9 cụm còn ngoài top 5 đều do nhãn khác chứa đúng chữ đó (nhãn luôn trên từ khóa, đúng thiết kế): "gạch dưới"
(Gạch dưới đơn/kép…), "đẩy ra", "danh sách đánh số", "cuối trang" (Đi tới cuối trang…), "siêu liên kết", "ghi chú"
(Chú thích cuối trang/Ghi chú…), "macro", "điều hướng", "bộ lọc". Mô phỏng offline lấy mọi nhãn của UI.po nên
tính cả lệnh không có trên menu/ribbon và lệnh bị tắt; giao diện thật ít đối thủ hơn.

## 5. 20 nhãn do AI dịch cần người duyệt

CharBackColor, ResetAttributes, FormatPaintbrush, IncrementIndent, DecrementIndent, InsertSection,
InsertPageNumberField, InsertObjectStarMath, InsertReferenceField, InsertDateField, PageDialog, WordCountDialog,
ExportDirectToPDF, ShowTrackedChanges, MacroManager, AutoSum, InsertRowsBefore, InsertColumnsBefore,
HandleDuplicateRecords, CommandPopup. (Không đổi nhãn nào trong việc này.)

## 6. Ba nhãn lệch giữa tarball 26.8.1.1 và overlay

Bản dịch 26.8.1.1 (tarball và cây tham chiếu đều là 26.8.1.1) có `InsertGraphic` = "Trang", `DataDataPilotRun` =
"Bộ lọc", `Redo` = "Lặp lại"; overlay `l10n/vi/officecfg.jsonl` có "Ảnh", "Bảng tổng hợp", "Làm lại". Trong bản
dựng Linux của hàng đợi (`q261203-164936-622f`, `registry_vi.xcd`) nhãn là "Ả~nh", "Bảng tổng hợp", "~Làm lại":
sản phẩm hiện đúng. Không có tarball bản dịch 26.8.3.1 trên máy để đối chiếu chuỗi gốc.

## Status

Status: DONE_WITH_CONCERNS
Summary: Thêm 29 node từ khóa + bổ sung 52 node (lệnh đích theo ribbon thật) và patch mới sửa thưởng xếp hạng; mô phỏng 327/336 (97 %) cụm Việt/Anh vào top 5, nhãn Việt không tụt; xác minh trên bản dựng Linux và ảnh thật HST5 ("dán" ra Dán đầu tiên).
Concerns/Blockers: check-feature-search.py trên Xvfb hiện FAIL hàng loạt ở mục có sẵn (vị trí popup, gõ chữ có dấu, ô chưa nhận chữ) — cần người sở hữu harness xem; InsertPageNumberField không có trên menu/ribbon Writer nên hiện thành mục riêng "Trường số trang" (vẫn chạy được); nhánh chưa merge vào rc.

## Câu hỏi mở

1. Chủ dự án có muốn từ khóa thêm cho `.uno:LeftPara`/`.uno:RightPara` (menu Slides) dù tạo dòng trùng tên "Căn trái"?
2. "dán tệp" (từ bộ đo) không phải cách gọi thật; giữ hay bỏ?
3. Có muốn gỡ từ khóa của `.uno:InsertPageNumberField` (hiện thành mục riêng "Trường số trang" cạnh "Chèn ▸ Số trang")?
4. Ai sửa harness `check-feature-search.py` trên Xvfb (lỗi có sẵn, không do nhánh này)?
