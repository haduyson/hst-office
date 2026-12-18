# Pha 3B: lỗi lõi HST Office 1.0.3

Nhánh `fix/core-bugs-1.0.3` (worktree `/home/wt-103-bugs`), đã push. Scratch `/data/hst-agents/bugs-103/` (`scripts/`,
`t18/`, Windows `win/`, chứng cứ `win-results/`). Linux: Xvfb `:131`/`:132`; Windows: HST5 (khóa console), HST4 qua
agent benchmark (script chỉ đọc). "hook/HST" = dòng thêm/bớt trong tệp LibreOffice / dòng trong tệp mới của HST.

## Đợt 19/11 sáng (chủ: không để gì sang 1.0.4)

### s036.doc: 24 → 23 → 22 trang (Word 22)
- Nguyên nhân 1 (đã sửa, 5d71d593): ảnh nổi bao vuông cạnh công thức rộng; Word giữ đối tượng inline cạnh ảnh nổi,
  tràn lề phải. `hst-writer-wide-object-beside-float.patch` (hook +8, HST +58). 24 → 23.
- Nguyên nhân 2 (đã sửa, f0b3710a): sau ảnh nổi bên trái, Writer cộng thêm thụt lề đoạn (`CalcFlyWidth`); Word bắt
  đầu chữ ở mép ảnh (HST4: 225,05 pt; Writer 261,1). `hst-writer-indent-beside-float.patch`, cổng `TAB_OVER_MARGIN`,
  đoạn LTR, không áp cho split fly. Hook +6, HST +34. Test `testIndentNotAddedBesideFloatInWordLayout` /
  `...Otherwise`: đỏ `b84f` FAIL đúng (2340 vs 3060), xanh `6eab` 31/33 PASS (ooxmlexport10/14 lỗi font có sẵn ở RC).
  Một mình bản sửa này chưa đổi số trang (đếm bằng Times New Roman thật và bằng Liberation: vẫn 23).
- Nguyên nhân 3 (trang còn lại): so từng đoạn với Word, 5 đoạn trang 20–22 (273, 278, 303, 309, 322) mỗi đoạn thêm
  1 dòng. Writer vẽ đậm, Word thường: HST4 báo Normal đậm, đoạn bài tập kiểu ký tự `res_gen1`, Word Bold = hỗn hợp
  (chỉ "Bài N:" đậm), P273 2 dòng (Writer 3). Bỏ đậm 30 đoạn đó bằng UNO: đúng 22 trang.
  Gốc: bold của run là thuộc tính bật/tắt (sprm 0x81 "ngược với kiểu"); Word lấy giá trị kiểu = kiểu đoạn XOR kiểu ký
  tự, `SwWW8ImplReader::Read_BoldUsw` chỉ xét kiểu ký tự khi run có kiểu ký tự.
- Sửa: `hst-writer-doc-toggle-bold-char-style.patch` (79fed6cd): `hst::sw::ww8::ToggleStyleValue` (tệp HST mới
  `sw/source/filter/ww8/hstwwtogglestyle.*`). Chỉ import .doc; run không có kiểu ký tự giữ nguyên.
  Hook +5/-2 (ww8par6.cxx), mk +1, HST +50, test +40, .doc nhỏ do Word 2021 tạo (base64; tác giả "Admin").
- Test `CppunitTest_sw_ww8import testToggleBoldOverCharacterStyle`: tệp Word (Normal đậm, run kiểu ký tự tắt đậm):
  Word thường, Writer trước sửa đậm. Đỏ `c95a` (334c726f, chỉ test): FAIL đúng dự kiến (Expected 100, Actual 150).
  Xanh `c144` (79fed6cd): 7/7 PASS (ww8import, ww8export 1–4, core_text, core_layout).
- Probe 30 tệp (đếm qua PDF), trước = overlay f0b3, sau = overlay c144: chỉ s036 đổi 23 → 22 = Word; 29 tệp còn lại
  không đổi (s023 7 vs Word 6: có từ trước, không liên quan).

### #18 RAM trang In: ~20 MB mỗi lần mở (1.0.2 cũng vậy)
- Nguyên nhân (heaptrack 10 vòng + gdb watch refcount): mỗi job in không có máy in tự tạo `Printer`
  (`PreparePrintJob`, hộp chọn máy in); không ai dispose; danh sách máy in của vcl (`mpFirstPrinter`/`mpNext`/`mpPrev`,
  VclPtr) giữ nó sống cùng `PhysicalFontCollection` riêng (~281 mmap font mỗi job). Cả Writer/Sheets/Slides.
- Sửa: `hst-print-job-printer-release.patch` (8451570e): `vcl::hst::JobPrinter` (ImplPrinterControllerData) giữ máy
  in job tự tạo (`setPrinter`, mọi caller tạo máy in mới) và dispose khi job đổi máy in hoặc kết thúc; máy in đưa
  vào constructor (VCLXPrinter, API cũ) vẫn của chủ nó. Hook +5 (print3.cxx), mk +1, HST +71.
- Test: `CppunitTest_vcl_hst_print_panel` `testJobPrinterEndsWithTheJob`, `testGivenPrinterStaysWithItsOwner` +
  vcl_lifecycle: PASS (`8f07`). `tests/runtime/check-backstage-print-repeat.py`: thêm kiểm tra tăng mỗi lần mở
  sau 2 lần khởi động (trung vị bước < 4 MB).
- Đỏ/xanh thật (overlay vcl không nạp trên deb mergelibs → gói đầy đủ):
  đỏ deb train 1.0.3 (8244, cùng cấu hình) gen 8 vòng: +18,6 MB/vòng, 2579 mmap font; repeat gtk3 trên overlay cũ:
  trung vị 20–23 MB/lần (Writer/Sheets/Slides). Xanh gói `c12b` (8451570e): gen 8 vòng RSS phẳng, 331 mmap;
  gtk3 10 vòng: 619 mmap cố định từ vòng 3; repeat gtk3: trung vị 0,3–1,9 MB/lần, PASS.

### Phần chuỗi tiếng Anh của #18 (audit)
- Chuỗi vi đã có: vcl.mo của deb 1.0.3 có `hstprintpanel|…` và `printdialog|labelprinter` ("Máy in"). gen và gtk3 với
  LANG=en_US.UTF-8: panel tiếng Việt hoàn toàn. Ảnh của chủ: UI tiếng Anh (English UK) → panel tiếng Anh là đúng.
- Lỗi thật tìm được: gtk3 + LC_MESSAGES C/C.UTF-8 + UI vi → mọi chữ .ui tiếng Anh (gettext của glibc bỏ qua
  LANGUAGE ở locale C), chữ từ code vẫn vi. Sửa: `hst-gtk-ui-translation-c-locale.patch` (ab42395d): ở locale C,
  `load_ui_file` đưa GtkBuilder tệp .ui đã dịch bằng catalog của LibreOffice (domain của interface, context từng chữ,
  như VclBuilder), bỏ cờ translatable. Hook +6/-1 (gtkinst.cxx), mk +1, HST +178.
- Kiểm: repeat check gtk3 dưới LANG=C.UTF-8, UI vi: đỏ deb train (8244) 4 ứng dụng FAIL "the panel is in
  Vietnamese" (More Options…, Number of copies:, Page Setup…, Print, Printer, Range and Copies, Whole Page); xanh gói
  `a31d` (ab42395d) 4 ứng dụng × 4 lần mở: 0 failure (kể cả bộ nhớ: trung vị 0,4–1,5 MB/lần). Ảnh:
  `/data/hst-agents/bugs-103/rep-cgreen/*-print-4.png` (cả panel Tệp tin tiếng Việt). Windows HST5, MSI `a248`
  (giải nén): check-backstage-print 4 ứng dụng PASS, ảnh trang In tiếng Việt `win-results/bp-a248/*.png`.

### #22 trên Windows (audit)
- HST5, 1.0.2 cài sẵn, `tests/runtime/check-writer-close-with-focused-comment-win.py` (phiên console, cùng bước
  Linux: content control, ghi chú đang sửa, xuất PDF ghi chú ở lề, đóng): UNO close 5/5, SetForegroundWindow + focus
  10/10, `.uno:CloseDoc` 8/8: không sập. Ảnh trước khi đóng: ghi chú đang sửa (con trỏ), cửa sổ ở trước.
  Không tái hiện trên Windows (VCL Windows chuyển focus qua WM_SETFOCUS, không gọi `GetFocus` đồng bộ khi hủy).
  Xanh trên MSI `a248` (có bản sửa): UNO close 5/5, `.uno:CloseDoc` 3/3 PASS (khóa 11:58–12:03, đã nhả).

### #1 Sheets chèn hàng (audit)
- `CppunitTest_sc_ucalc_sharedformula` trên e82022c0 (`9386`): FAIL biên dịch tại ucalc_sharedformula.cxx:2822
  (toán tử ?: với hai OUStringConcat khác kiểu; bọc mỗi nhánh bằng `OUString(...)`). Nhánh của worker khác, chưa sửa.

### RTF hunk 4 (xung đột với nhánh công thức)
- Bỏ hunk `beforePopState` OBJECT của `hst-rtf-inline-object-position.patch` (b77479d1) cùng member và phần ghi vị
  trí trong `resolvePict` chỉ hunk đó dùng; giữ phần ảnh (kể cả ảnh \result đệm trong ô bảng) và test. Series áp
  fuzz 0. Merge thử `test/core-bugs-103-with-equation` (aee70daf; `da17` lỗi biên dịch vì thiếu module officecfg),
  `7530`: `testRunPositionMovesInlineObjects` FAIL 2/3 vật được dời. Trường hợp code công thức bỏ sót: \dn nằm TRONG
  nhóm \result của \object (dạng Word ghi công thức MathType); `beforePopState(OBJECT)` đọc vị trí từ trạng thái của
  \object, khi nhóm \result đã pop. Đề xuất (đã gửi điều phối): nhớ vị trí ở `resolvePict` khi `m_bObject`, dùng khi
  trạng thái \object không có.
  Điều phối: nhánh công thức đã sửa trường hợp này (5f0136bf); kết quả rtfimport tính là job `2057` (daf1519f), không
  phải `7530`.

## Đợt 18/11 21:00 (tóm tắt, chi tiết trong lịch sử báo cáo)
- #22 Writer SIGSEGV đóng khi ghi chú có focus: `hst-writer-close-with-focused-comment.patch` (hook +7). Test đơn vị
  chỉ chặn lùi (không tái hiện headless); đỏ/xanh thật Linux xdotool: 1.0.2/deb gốc sập trong 3 vòng; overlay e436
  10/10 PASS.
- #19 Slides đóng tài liệu media qua UNO từ luồng khác: `hst-impress-paint-while-view-destroyed.patch` (hook +7/-1).
  HST4 1.0.2 FAIL chu kỳ 1; HST5 MSI 959a PASS 2/2.
- #14 gtk3 `RunDialog::canceldialog`: đã sửa trước; 1.0.2 sập 2/17, gói có bản vá 42/42 không sập.
- Hiển thị chữ ký: `hst-signature-not-verified-label.patch` ("(chưa xác minh)", viewer không tự xác thực lại).
  check-signature-not-verified: Linux 6/6, HST5 6/6.
- Trộn thư sập khi thoát (`SwDoc::~SwDoc`): `hst-mail-merge-close-document-at-quit.patch` (hook +17, HST +98);
  check-mail-merge-engine-at-quit đỏ 1.0.2 (-6) / xanh. «Họ_và_tên» trong probe: do thiếu nhánh Trộn thư (đã giải thích).
- #3 RTF MathType thu nhỏ: `hst-rtf-object-scale.patch`; rtfimport đỏ d81e / xanh e76d.
- #10, #2, #4, #6, #17, #18 chồng khung (gtk3): đạt; #12, #1, #7: không tái hiện (đã đo).

## Build
- Linux queue: `0b9f`, `6eab` (s036), `8f07` (vcl #18), `c12b` (gói 8451570e), `c95a`/`c144` (toggle), `a31d` (gói
  ab42395d: gtk C locale), `da17`/`7530` (merge công thức: ww8import PASS, rtfimport FAIL như trên), `9386` (#1).
  Windows MSI `a248` (8451570e), đã giải nén trên HST5 `D:\hst-test\core-bugs-103\a248`.
- ooxmlexport10/14 FAIL có sẵn (font, cũng ở RC 25a1c42b); đã chuyển chủ nhánh gốc.

## Dọn dẹp
- HST5: khóa 09:14–09:26 và 11:58–12:03 (theo lịch điều phối), đã nhả; còn `C:\hst-test\core-bugs-103` (script, kết
  quả) và `D:\hst-test\core-bugs-103` (MSI a248 giải nén, ~1 GB) cho lần kiểm sau; không đụng cài đặt 1.0.2.
- Máy chủ: Xvfb :131 (pid 1305424), :132 (pid 3893277) của em (dừng khi bàn giao); đã xóa worktree merge (nhánh thử
  `test/core-bugs-103-with-equation` còn trên origin) và các cây overlay lớn.

Status: DONE_WITH_CONCERNS
Summary: s036 22 trang = Word (thêm bản sửa bật/tắt đậm .doc, probe 30 tệp chỉ s036 đổi); #18 RAM sửa gốc (máy in
của job không bị dispose), đỏ/xanh gen + gtk3; gtk3 locale C dịch .ui đúng, đỏ/xanh; #22 Windows không tái hiện; RTF
hunk 4 đã bỏ theo nhánh công thức.
Concerns/Blockers:
- \dn trong \result: FAIL trên merge thử 7530; công thức đã sửa ở 5f0136bf; job `2057` (daf1519f) đã bị hủy, kết quả rtfimport tính theo lần chạy của nhánh công thức.
- #1: test của nhánh unrepro không biên dịch (ucalc_sharedformula.cxx:2822), chủ nhánh đó cần sửa.
