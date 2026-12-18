# Writer: con trỏ không ra sau được ảnh vừa chèn (lỗi chặn 1.0.5, mục g)

Ngày 2026-12-04 (Asia/Saigon). Nhánh `fix/writer-image-cursor-after-1.0.5` (đã đẩy, chưa gộp rc). Lấy từ `origin/rc/1.0.5-test`
ff83b766. Có 3 commit: 13ff9230, 742f53d4, 9a17c68b. Không đổi VERSION.

## Nguyên nhân gốc

1. **Bản sửa trước không bao giờ chạy trong ứng dụng thật.** `hst-writer-inline-picture-enter.patch`
   (`sw/source/uibase/docvw/edtwin.cxx`, nhánh KEY_RETURN) dùng điều kiện `rSh.GetAnchorId() == RndStdIds::FLY_AS_CHAR`.
   Nhưng `SwFEShell::GetAnchorId()` (`sw/source/core/frmedt/feshview.cxx:2364-2394`) chỉ đọc neo của đối tượng vẽ.
   Gặp khung ảnh (`SwVirtFlyDrawObj`) thì hàm luôn trả `UNKNOWN`. Vì vậy khi ảnh đang được chọn, Enter rơi xuống
   KeyToView, chạy phím tắt `.uno:InsertPara`. Lúc đó shell đang hoạt động là shell ảnh, không có lệnh này, nên
   **Enter không làm gì**. Đã kiểm bằng gdb trên bản rc: `GetSelectionType()=0x2` (Graphic), còn `SwWrtShell::SplitNode`
   không bao giờ được gọi. Test CppUnit cũ vẫn qua vì trong môi trường test, Enter đi qua shell chữ còn nằm trên stack.
   Test cũ không kiểm ảnh có đang được chọn hay không.
2. **Rời ảnh đang chọn bằng phím thì con trỏ về TRƯỚC ảnh.** Lúc ảnh được chọn, con trỏ chữ nằm trong nút ảnh
   (`SwFEShell::SelFlyGrabCursor`). Khi bỏ chọn, `SwFEShell::SelectObj` đặt con trỏ ở góc trên trái của ảnh
   (`feshview.cxx:190-207`), tức là trước ký tự ảnh. Kết quả: End, Ctrl+End, Down hay gõ chữ thì hoặc không làm gì
   (shell ảnh), hoặc đưa con trỏ về vị trí 0 trước ảnh (gdb thấy đi qua `SwTextShell::ExecMove` → `RightMargin` từ nút
   ảnh). Sau đó nhấn Enter thì ảnh bị đẩy xuống dòng dưới. Đây đúng là triệu chứng chủ dự án báo.
3. **Ảnh rộng bằng vùng chữ (ảnh chụp thường như vậy):** bấm chuột vào chỗ trống bên dưới ảnh thì con trỏ rơi vào nút
   ảnh và ảnh bị chọn lại (`edtwin.cxx`, MouseButtonDown: `MoveCursor` rồi `EnterSelFrameMode()` vì
   `nSelType & Graphic`). Với ảnh này, chuột không đặt được con trỏ sau ảnh, trừ khi bấm trúng dải lề phải.

Neo mặc định: chèn ảnh (ribbon Chèn ▸ Ảnh, dán, .docx `wp:inline`) đều cho AS_CHARACTER. Giá trị này do
`Writer.xcs DefaultAnchor=2` trong patch cũ đặt và vẫn đúng. Lỗi không nằm ở neo.

## Kết quả trước/sau (giao diện thật, Linux Xvfb, xdotool kèm probe UNO, chụp màn hình)

Trước sửa: bản rc `/data/hst-build-queue/out/q261204-133110-e1ac/*.deb`. Sau sửa: cùng bản .deb đó, chép đè overlay sw của
build q261204-161856-bf84 (commit 13ff9230). Ảnh chụp: `plans/reports/assets/writer-image-cursor-261204/`
(`before-after-end-enter-abc.png`: trái là trước, phải là sau). Script dùng để kiểm nằm cùng thư mục.

| Kịch bản (sau khi chèn, ảnh đang được chọn) | rc ff83b766 | Sau sửa (build 1) |
|---|---|---|
| a) Chèn ▸ Ảnh vào đoạn trống | neo như ký tự, ảnh được chọn | như trước (giữ giống Word 365) |
| c) Enter | không làm gì | ảnh ở đoạn 1, con trỏ ở đoạn 2 mới |
| d) End / Phải / Ctrl+End | không làm gì, hoặc con trỏ về trước ảnh (offset 0) | sau ảnh (offset 1) |
| gõ "abc" | không làm gì | "abc" nằm sau ảnh |
| End → Enter → "abc" | ảnh bị đẩy xuống / không có gì | ảnh ở trên, "abc" ở đoạn dưới |
| e) Enter, chèn ảnh 2, Enter, gõ chữ | — | đoạn 1 ảnh 1, đoạn 2 ảnh 2, đoạn 3 là chữ |
| f) .docx có ảnh nội tuyến: bấm ảnh → End → Enter → "abc" | End/Enter không làm gì | đúng như trên |
| g) dán ảnh (khung đã chép, hoặc PNG từ clipboard) | con trỏ đã ở sau ảnh, không lỗi | không đổi |
| b) ảnh giữa dòng "Xin▣ chao ban": End | — | **chỉ tới ngay sau ảnh** (offset 4); nhấn End lần nữa mới tới cuối dòng (xem dưới) |
| ảnh rộng bằng vùng chữ, bấm bên dưới ảnh | ảnh bị chọn lại | build 1 chưa có phần sửa chuột: ảnh vẫn bị chọn |
| bấm bên phải ảnh nhỏ | sau ảnh | sau ảnh |

Kéo thả tệp ảnh từ trình quản lý tệp: không thử được trên Xvfb vì không có trình quản lý tệp. Đường này cũng kết thúc
ở `SwWrtShell::InsertGraphic` (ảnh được chọn), giống Chèn ▸ Ảnh, nên được cùng bản sửa phím xử lý.

## Bản sửa

Patch mới `patches/libreoffice/hst-writer-inline-picture-cursor.patch`, nối cuối `series`. Patch cũ không bị sửa. Patch mới
xóa nhánh Enter chết của `hst-writer-inline-picture-enter.patch` vì chính nhánh đó là nguyên nhân 1.
- `SwEditWin::KeyInput`: khi đang chọn ảnh neo như ký tự, đặt sau macro phím của khung và sau xử lý content control:
  - Phải: con trỏ ra ngay sau ảnh, không làm gì thêm. Trái: ra ngay trước ảnh.
  - End, Down, PgDn, Ctrl+Phải, Ctrl+End, Enter (kể cả Shift/Ctrl+Enter) và chữ gõ: con trỏ ra sau ảnh, rồi phím làm
    việc bình thường.
  - Home, Up, PgUp, Ctrl+Trái, Ctrl+Home: con trỏ ra trước ảnh, rồi phím làm việc bình thường.
  - Giữ nguyên: Alt+mũi tên, Tab, Delete/Backspace, Esc, tay nắm đang focus (Ctrl+Shift+A), chế độ chỉ đọc, ảnh neo
    kiểu khác.
  - Ngay sau khi rời ảnh, gọi `SwView::SelectShell()` để phím tắt của view (End, Down…) gặp shell chữ (commit 742f53d4).
- `SwEditWin::MouseButtonDown`: nếu cú bấm đặt con trỏ vào ảnh neo như ký tự nhưng điểm bấm nằm ngoài ảnh (bên dưới ảnh
  rộng), thì đặt con trỏ sau ảnh (hoặc trước, nếu bấm cạnh nửa trái). Bấm trúng ảnh vẫn chọn ảnh (742f53d4).
- Test: `CppunitTest_sw_hst_inline_picture_enter` có thêm testPictureAloneInParagraph, testCursorKeysLeavePicture,
  testClickBelowWidePicture, testFloatingPictureKeepsItsKeys. Bây giờ test kiểm ảnh **đang được chọn** sau khi chèn,
  đúng trạng thái trong ứng dụng thật. Test Python: `tests/unit/test_writer_inline_picture_cursor_patch.py` (6 OK).

## Kiểm tra

- Build q261204-161856-bf84 (Linux, `--modules sw`, commit 13ff9230): biên dịch qua. CppUnit: 3/5 qua. 2 test hỏng:
  `testPictureAloneInParagraph:191` (Down sau khi rời ảnh, kỳ vọng đoạn 2, thực tế đoạn 1) và
  `testCursorKeysLeavePicture:225` (End giữa dòng, kỳ vọng 9, thực tế 4). Cả hai đúng là trường hợp "phím đi tiếp qua
  phím tắt" khi shell ảnh còn trên stack, và khớp với kết quả kiểm giao diện (dòng b ở bảng trên). Commit 742f53d4 sửa
  đúng điểm này (`SelectShell()`) và thêm phần sửa chuột. **Commit này CHƯA được build/test**: lệnh submit build thứ hai
  bị bộ phân loại quyền chặn, phù hợp giới hạn "tối đa một lượt build nặng". Build 1 chỉ mất khoảng 1,5 phút biên dịch
  sw (ccache) và 8 phút test.
- Patch áp sạch lên cây rc tái dựng (upstream 26.8.3.1 + series); `diff` sau khi áp giống hệt cây đã sửa.
- Windows: chưa kiểm (chưa có MSI).
- Dọn dẹp: đã dừng soffice/Xvfb :47, đã xóa worktree `/home/wt/img-cursor-real-105` và `/data/hst-agents/img-cursor-105`.

## Câu hỏi cần chủ dự án quyết

1. Cho phép một build Linux sw nữa cho 742f53d4/9a17c68b, hoặc gộp vào lượt build chung của anh:
   `build-queue.sh submit --platform linux --ref fix/writer-image-cursor-after-1.0.5 --modules sw --test CppunitTest_sw_hst_inline_picture_enter`.
   Cần build này để xác nhận End/Down giữa dòng và bấm chuột dưới ảnh rộng. Sau đó tôi (hoặc người kiểm) chạy lại bảng
   giao diện ở trên.
2. Hành vi khác Word, cần xác nhận: khi ảnh đang được chọn, gõ chữ sẽ chèn chữ **sau** ảnh. Word thì thay ảnh bằng chữ.
   Tôi chọn cách không làm mất ảnh. Ngoài ra, Up/Down không còn đổi căn dọc của ảnh nội tuyến (Alt+Up/Down vẫn đổi).
3. Có muốn sau khi chèn, ảnh không còn được chọn nữa (con trỏ đứng sau ảnh, như Word cũ) không? Hiện vẫn giữ ảnh được
   chọn để tab "Định dạng ảnh" hiện ra, giống Word 365.

Status: DONE_WITH_CONCERNS
