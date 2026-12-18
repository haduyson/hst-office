# Trang In của bảng Tệp tin: kết quả train và HST4 (15/11/2026)

Trạng thái: DONE. Nhánh đã merge rc/1.0.2-batch5 (ba7ead07, có feat/ribbon-adaptive), đã đạt train/1.0.2-021, và kiểm tra trên HST4 Windows đạt 4/4 bằng MSI của train đó.

- **Merge:** commit cfe952e6 đã push. Các tệp lấy theo batch5; hst-backstage-print.patch đứng cuối series. Bản vá sinh lại trên nền mới không thay đổi.
- **Kiểm tra trước khi đẩy:** fresh-apply kết thúc với mã 0. gla11y sạch (swriter, scalc, svx, cui, sdraw, sfx, simpress, xmlsec, vcl), bố cục ribbon 0 lỗi. Kiểm thử đơn vị đạt 2319 bài (11 bỏ qua). Số dòng tự viết đạt.
- **Train:** `train add --platform both` → feat/backstage-print đạt trong train/1.0.2-021 tại e0ea9e34.
  - Linux q261115-110309-c9e5: .deb, .rpm và AppImage.
  - Windows q261115-110309-dd3f: MSI.
- **HST4 Windows** (MSI của train, ảnh quản trị trong D:\hst-test\bsprint, chạy trong phiên riêng của kiemtra, chỉ UITest, không gửi phím, không in):
  - .uno:Print mở trang In, không mở hộp thoại, ở Writer, Sheets, Slides và Draw: 4/4 đạt.
  - Ảnh: bảng Tệp tin hiện trang In tiếng Việt với bản xem trước. Kích thước bảng khớp với việc bảng nằm dưới dải thẻ tài liệu.
  - Ảnh nằm ở `plans/reports/backstage-print-shots/windows-hst4-train021/out/`.
  - Lần chạy Windows này không đụng tới hộp "Lề trang". Hộp đó đã được kiểm tra trên Linux gtk3 (21/21, xem mục dưới).
- **Dọn dẹp:** đã dừng soffice của ảnh thử. Đã xoá ảnh cài, MSI và thư mục out trên HST4; D: còn 30,9 GiB. Chỉ còn lại các script nhỏ và tệp .hst-owner.

---

# Trang In của bảng Tệp tin: báo cáo tiếp nhận (15/11/2026)

Trạng thái: DONE_WITH_CONCERNS. Hộp "Lề trang" đã xong và đạt mọi kiểm tra trên Linux. CppunitTest_vcl_hst_print_panel đạt. Dải thẻ tài liệu vẫn hiện khi bảng Tệp tin mở. Còn treo một việc: kiểm tra UITest trên HST4 Windows, sẽ chạy bằng MSI của train sau khi feat/ribbon-adaptive vào train (theo chỉ đạo của điều phối).

## Đầu nhánh

`feat/backstage-print` @ 771b0500 (đã push, chưa merge). Nhánh dựng trên feat/ribbon-adaptive mới (92dd2420, bản ribbon đã rebase), với mọi tệp ribbon lấy theo bản của họ. Thứ tự merge vẫn là: feat/ribbon-adaptive trước, feat/backstage-print sau.

## 1. Hộp "Lề trang" (quyết định của chủ dự án)

- **Giao diện:** Writer và Sheets có dòng "Lề trang:" ngay dưới "Hướng:". Slides và Draw không có, giống bộ ứng dụng tham chiếu.
- **Writer:** dùng đúng bộ lề của Thiết lập trang (sw PageMarginUtils.hxx): Bình thường 2 cm, Hẹp 1,27 cm, Vừa 2,54/1,91 cm, Rộng 2,54/5,08 cm.
- **Sheets:** theo yêu cầu của điều phối, dùng bộ lề của menu Bố cục ▸ Lề trên ribbon Sheets: Bình thường 1,9/1,8 cm, Hẹp 1,9/0,64 cm, Rộng 2,54 cm. Sheets không có "Vừa".
- **"Lề tùy chỉnh":** hiện khi lề của tài liệu không khớp bộ nào; chọn mục này sẽ mở Thiết lập trang.
- **Áp dụng:** chọn một bộ lề sẽ đổi kiểu trang của tài liệu trong một bước hoàn tác, tên "Đổi lề trang".
  - Writer dùng .uno:PageLRMargin và .uno:PageULMargin trong một ngữ cảnh XUndoManager.
  - Sheets dùng .uno:CalcPageMargin. Lệnh này trước đây không hoàn tác được; giờ nó ghi ScUndoModifyStyle, nên Bố cục ▸ Lề của Sheets cũng hoàn tác được.
- **Xem trước:** lệnh in đang chờ vẫn ở lại trang In và bản xem trước đếm lại số trang.
  - Lỗi đã sửa: Writer chỉ dàn trang lại cho bản in khi một thuộc tính của lệnh in thay đổi, nên trước đó số trang không cập nhật.
  - Cách sửa: bảng điều khiển gán cho lệnh in một "HstLayoutRevision" mới mỗi khi tài liệu đổi lề.
- **Mã:**
  - vcl: `PrintJobPanel::SetMargins(id đang chọn, các id bỏ đi, link)`, `GetMargins()`, `UpdatePreview()`. Các mục trong hộp có id normal/narrow/moderate/wide/custom.
  - sfx2: tệp mới `hstbackstageprintmargins.{hxx,cxx}` (≤199 dòng).
  - sc: một khối trong docsh4.cxx.

## 2. CppunitTest_vcl_hst_print_panel

- Lần chạy q261114-183726-fee2 (đã có bản sửa lỗi liên kết) đã ĐẠT.
- Bài kiểm tra có thêm testMargins. Các bản dựng q261114-234330-86cc và q261115-032612-de05 (b474c693, VM103, modules vcl,sfx2,sc,Library_merged, ưu tiên 30) đều ĐẠT 1/1.

## 3. Kiểm tra lúc chạy

- **Linux gen** (`check-backstage-print.py`): 11/11 đạt. Gồm: trang In thay hộp thoại ở cả 4 ứng dụng; nút In in đúng số trang; đóng bảng thì huỷ lệnh in; "Thêm tùy chọn" và hộp thoại cổ điển cho cùng một bản in.
  - Vị trí bấm mặc định của "Thêm tùy chọn" đổi thành 395,796 vì bảng giờ nằm dưới dải thẻ.
- **Linux gtk3** (`check-backstage-print-margins.py` mới): 21/21 đạt.
  - Writer và Sheets: chọn Hẹp cho đúng lề; đúng một bước "Đổi lề trang"; xem trước đếm lại (Writer 16 → 15, Sheets 9 → 6); một lần hoàn tác trả lại lề cũ; "Lề tùy chỉnh" mở Thiết lập trang.
  - Slides: không có hộp.
  - Bảng Tệp tin là một popup mà UITest không với tới, nên bài kiểm tra điều khiển nó qua AT-SPI (`backstage_print_atspi.py`), giống các bài kiểm tra bảng Tệp tin khác. Hộp được chọn bằng phím Down trên màn hình Xvfb riêng.
  - Lưu ý: chọn bằng phím mũi tên thì mỗi mục đi qua là một lần đổi lề (mỗi lần một bước hoàn tác). Đây là cách mọi hộp thả xuống của vcl hoạt động.
- **Bản cài dùng để chạy:** .deb của feat/ribbon-adaptive a80c4e7f, cộng overlay của nhánh này, cộng hai tệp .ui đã vá. Overlay không kèm tệp .ui; chỉ dùng để thử nghiệm.
- **HST4 Windows:** chưa chạy. Theo điều phối: không dựng Windows riêng, sẽ dùng MSI của train khi nhánh lên train sau ribbon-adaptive.
- **Khác:** fresh apply kết thúc với mã 0; gla11y sạch (gồm vcl); bộ kiểm thử đơn vị đạt (2180 bài, cùng test_backstage_print_margins.py); dòng tự viết ≤199.

## 4. Dải thẻ tài liệu

Bản sửa GetPlacement của nhánh ribbon (0c08ef66, "the File page opens below the document tab strip") đã nằm trong nhánh. Trên Linux, dải thẻ và banner đều hiện khi trang In mở (ảnh `linux-gen-0115/swriter-print-page.png`). Không cần phối hợp thêm.

## Ảnh

- `plans/reports/backstage-print-shots/margins-linux-gtk3/`: Bình thường, Hẹp, Lề tùy chỉnh của Writer và Sheets, và Slides không có hộp.
- `plans/reports/backstage-print-shots/linux-gen-0115/`: trang In của 4 ứng dụng và hộp thoại cổ điển.

## Câu hỏi còn mở

- Kiểm tra trên HST4 chờ MSI của train. Ai sẽ báo khi feat/backstage-print lên train?

---

# Báo cáo trước (14/11/2026, tác tử trước)

# Backstage Print page — implementation report (2026-11-14)

Status: DONE_WITH_CONCERNS. The Print page works on Linux (gen and gtk3) and Windows (HST4). Printing from the page and from the classic dialog gives the same PDF. The File panel covers the document tab strip, which comes from the ribbon agent's placement (see Concerns).

## What was built

- **Print page in the File panel.** File ▸ In, Ctrl+P, and the ribbon or menu Print all open the Print page of the File panel instead of the print dialog. The page has:
  - on the left: one settings column with the big "In" button (printer icon), copies, printer and "Thuộc tính", range/pages, the application's own options, sides, collate, paper size, orientation and pages per sheet;
  - on the right: a live preview with first/previous/page box/next/last, a zoom slider with −/+ and the percentage, and "Cả trang";
  - below: "Thiết lập trang" (the application's page style dialog) and "Thêm tùy chọn" (the classic dialog for the same job).
- **Application options.** The applications' options come from the dialog's own UI options:
  - Sheets: "Thu phóng", "Từ đó: In các trang tính được chọn";
  - Slides: "Tài liệu ▸ Loại: Trang chiếu / Bản phát tay / Ghi chú / Dàn ý", and Màu gốc / Gam xám / Đen trắng;
  - Writer: its options.
- **Reuse of the print engine.** vcl's PrintDialog got a second form, a panel. It uses the same class, code and widget ids, and loads `vcl/ui/hstprintpanel.ui`, which is generated from `printdialog.ui`.
  - `Printer::PreparePrintJob` hands each interactive job to a host through a new `vcl::PrintJobPanel`. The File panel is the host.
  - "In" runs `Printer::ResumePrintJob`, which is exactly the path that follows the dialog's OK.
  - Leaving the page or closing the panel cancels the job, the same way the dialog's Cancel does.
- **Unchanged paths.** macOS's native dialog, API/direct printing and mail merge are untouched.
- **Branches.**
  - `feat/backstage-print` (6d3d23a2 plus the one-column follow-up) = feat/ribbon-adaptive 883755a8 + fix/backstage-blank-pages + `hst-backstage-print.patch`. It can only merge after ribbon-adaptive. Merge order: fix/backstage-blank-pages → feat/ribbon-adaptive → feat/backstage-print.
  - `verify/backstage-print-a513` is for verification only, on the ribbon placement a513bc57. Do not merge it.
- **Plan.** `plans/261114-1150-backstage-print/plan.md`.

## Root cause found on the way: blank File pages (fix/backstage-blank-pages, in the train)

- **Symptom.** On every VCL plugin (Windows, macOS, gen), all File pages except Home were blank. This also explains the earlier HST4 report that the Info page was empty.
- **Cause.** `hstbackstage.ui` contained 7 self-closing `<property name="label"/>` / `uri` elements. VclBuilder's `collectProperty` swallows the end of such an element, so the following siblings are built nested inside the previous object (a UITest dump showed pagenew under pagehome, and the other pages under pagenew).
- **Fix.** Remove those properties, and give newblank/newnd30 a label so gla11y passes.
- **Lint.** New test `tests/unit/test_ui_empty_properties.py`.
- **Explicit empty tags are fine.** `<property name="label"></property>` (with an end tag) is harmless: I verified this on gen by inserting it on the same widgets. So hstpdfviewer.ui and findreplacedialog.ui are unchanged.
- **Evidence.** `backstage-print-shots/linux-gen/batch5-export-page-{before,after}-fix.png`, `...explicit-empty-end-tag.png`.

## Tests

- **Unit.** `tests/unit/test_backstage_print.py` (13 checks: ids, layout, hand-over wiring, the resume and cancel paths, the Print page, Vietnamese strings) and `test_ui_empty_properties.py`: OK.
- **Cppunit.** `CppunitTest_vcl_hst_print_panel` checks the panel builds with every dialog id, that cancelling or destroying the panel ends the job exactly once, and host hand-over, decline and failure. Result: NOT YET RUN. Its job, q261114-183726-fee2 (linux, verify branch, `--test`), was still queued behind about 11 jobs at hand-over. The first run (q261114-125758-a44a) compiled the test but failed at link time on a private vtable entry; that is fixed, and the fix has not been built yet.
- **Linux runtime, gen/Xvfb** (`tests/runtime/check-backstage-print.py`, 11/11 PASS):
  - .uno:Print shows the page, not the dialog, in Writer, Sheets, Slides and Draw.
  - "In" prints 3/1/3/2 pages to a generic PDF printer.
  - Closing the panel cancels the job and nothing is printed.
  - "Thêm tùy chọn" opens the classic dialog, and its output has the same pages and text (pdftotext/pdfinfo) as the page's.
  - gtk3 renders the page as well (shots).
- **Windows, HST4** (kiemtra's own session, UITest only, no keys, PDF printer only): page shown in all 4 apps, 0 failures. I did not print on Windows, because "Microsoft Print to PDF" asks for a file name. The print-equivalence check is Linux-only.
- **Other checks.** Fresh apply exits 0, gla11y is clean (including vcl hstprintpanel.ui), authored-lines check OK.

Shots:
- reference suite: `/home/office/plans/reports/backstage-print-shots/reference/`
- HST Linux: `.../linux-gen/`, `.../linux-gtk3/`
- HST Windows: `.../windows/`

## Concerns

1. **The panel covers the document tab strip.** The ribbon agent's `GetPlacement` starts the panel at the bottom of the ribbon tab row, so the document tab strip is hidden while the panel is open; the banner stays visible. The owner asked for both to stay visible, so this needs their placement change.
2. **No margins drop-down.** Margins are document page style, not a print setting in the engine, so "Thiết lập trang" covers them; there are no Normal/Narrow/Wide presets on the page. Adding presets would change the document per application (Writer only has `.uno:PageLRMargin`/`.uno:PageULMargin`).
3. **"Thiết lập trang" does not come back to the page.** It cancels the job and opens the page dialog; afterwards Ctrl+P brings the page back. The page dialogs run asynchronously, so there is no reliable return.
4. **Text is "Thêm tùy chọn" / "Thiết lập trang", without "…".** This follows the project's no-ellipsis rule for Vietnamese.
5. **feat/feat/ribbon-adaptive dependency.** feat/backstage-print can only build once feat/ribbon-adaptive compiles. Their earlier tip failed on `CompactApps`; they report it is fixed in 883755a8.

## Unresolved questions

- Should the File panel leave the document tab strip visible (a GetPlacement change by the ribbon agent)?
- Do you want margin presets on the Print page despite their document-changing side effect?
