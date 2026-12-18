# Chế độ chỉ đọc 1.0.4 (A6): bật/tắt hai chiều và các chữ xung quanh

Ngày 22/11/2026, giờ Asia/Saigon. Nhánh `feat/read-only-toggle-1.0.4` (từ origin/main 069e9191), đã push, chưa merge.
Worktree `/home/wt/read-only-1-0-4` (xoá khi xong). Không build gói, không build MSI/macOS (quyết định S0 14:24).

## Kết quả

Đã làm đủ 6 việc. Phát hiện chính: lỗi của việc 2 và 3 có cùng một nguyên nhân. Bấm "Chỉnh sửa tài liệu" trên tài liệu
mở chỉ đọc thì office nạp lại tệp **vẫn ở chế độ chỉ đọc**, chỉ mở khoá giao diện (mã gốc LibreOffice,
`SfxViewFrame::ExecReload_Impl` đặt lại `SID_DOC_READONLY=true`). Vì vậy tiêu đề giữ "(chỉ đọc)", Tự động lưu vẫn Tắt và
mờ, và Ctrl+S hỏi tên mới (hộp Lưu thành) **kể cả khi tệp ghi được**. Đã kiểm trên bản 1.0.3 Linux cho Writer, Sheets,
Slides: cả 3 ứng dụng đều bị.

| # | Việc | Đã làm |
|---|---|---|
| 1 | Nút bật/tắt hai chiều | Thẻ **Xem** của Writer, Sheets, Slides: nút lớn **"Chỉ đọc"** / "Read-Only" (`.uno:ReadOnlyDoc`, sáng khi tài liệu đang chỉ đọc, ảnh `lc_openreadonly`) đầu nhóm Dạng xem (vòng 2, theo chủ dự án); KeyTip Writer Alt, W, F (như Read Mode của Word). **Tệp tin ▸ Thông tin**: nút "Chuyển sang chỉ đọc" / "Chỉnh sửa tài liệu" (đổi chữ theo trạng thái, ẩn khi tài liệu chưa có tệp). |
| 2 | Bỏ "(chỉ đọc)" sau khi chuyển sang sửa | Sửa gốc: chuyển sang sửa thì mở tệp để ghi (nếu tệp ghi được); tiêu đề chỉ ghi "(chỉ đọc)" khi tài liệu đang không sửa được. Tệp có thuộc tính Read-only của Windows: sau khi bấm sửa cũng không còn "(chỉ đọc)" (Ctrl+S vẫn mở Lưu thành vì không ghi đè được). |
| 3 | Tự động lưu khi chuyển sang sửa | Khôi phục như tài liệu thường (do sửa gốc ở việc 2); lựa chọn Bật/Tắt của phiên được giữ qua lần chuyển. Giải thích bản khôi phục: xem mục dưới. |
| 4 | Hộp Mở/Lưu Windows tiếng Anh | Nguyên nhân: hộp hệ thống của Windows vẽ chữ theo ngôn ngữ của Windows (HST3, HST5: Windows en-US). Đã đặt tiêu đề, nút OK và nhãn "Tên tệp tin:" theo ngôn ngữ giao diện HST qua `IFileDialog`. Còn lại tiếng Anh (Windows không có API): Cancel, "Save as type:", ngăn điều hướng, hộp "Confirm Save As". |
| 5 | Hộp "Lưu vào Documents" | Khi hộp hiện sau "Loại bỏ tất cả", nút mặc định là **Hủy** (Enter không chép gì). Sau một lần khôi phục có tài liệu lỗi, "Lưu" vẫn là mặc định (ở đó Hủy là xoá bản cứu được). |
| 6 | Bảo vệ trang tính / sổ làm việc | Giữ nhãn (theo Excel), sửa mẹo: "Khóa các ô của trang tính này, có thể đặt mật khẩu. Không phải chế độ chỉ đọc." và "Khóa thứ tự và tên các trang tính, ô vẫn sửa được. Không phải chế độ chỉ đọc." Thêm mục hướng dẫn (help và web). |

### Tự động lưu Tắt mà vẫn có bản khôi phục: cố ý, không phải lỗi

Hai cơ chế khác nhau. **Tự động lưu** (nút gạt) ghi thẳng vào tệp gốc. **Thông tin khôi phục** (AutoRecovery, 3 phút,
bản đầu 30 giây sau lần sửa đầu) ghi bản sao riêng vào hồ sơ người dùng để cứu khi sập, và chạy cả khi nút Tắt
(`framework/source/services/autorecovery.cxx`: chỉ bỏ qua bản khôi phục khi tài liệu vừa được tự động lưu vào tệp).
Ca khảo sát 21/11 là tệp `ro-thuoc-tinh.docx` có thuộc tính Read-only, đã bấm sửa và gõ chữ Z: Tự động lưu không ghi
được vào tệp nên bản khôi phục là đường duy nhất giữ chữ Z. Hành vi đúng. Hướng dẫn "Khôi phục tài liệu" đã ghi rõ điều
này.

## Tệp đã sửa (commit f7df4c0a, 3f7802b8, 596e3d4b; vòng 2: 8d6fc0a8, 0df77daf)

- `patches/libreoffice/hst-read-only-toggle.patch` (mới, cuối series): sfx2 `viewfrm.cxx`, `sfxbasemodel.cxx`,
  `hstbackstage.ui`, `hstbackstagewindow.{cxx,hxx}`, `hstbackstage.hrc`; svx `docrecovery.cxx`; fpicker
  `VistaFilePickerImpl.cxx`, `include/fpicker/strings.hrc`; po vi của sfx2 và fpicker; 3 ca test mới trong
  `sfx2/qa/cppunit/test_hstautosave.cxx`.
- Ribbon sinh lại bằng generator: `data/ribbon/ribbon-v3.json` → `hst-ribbon-v3-ui.patch`;
  `keytips-office-parity.json` → `hst-ribbon-keytips-office.patch`; `scripts/patches/ribbon_ux_calc_tips.py` →
  `hst-ribbon-ux-calc.patch`. Theo đó: `check-ribbon-v3-parity.py` (EditDoc là lệnh thêm), `check-ribbon-layout.py`
  (1637 lệnh), `tests/unit/data/ribbon-v3-mockup-blocks.txt` (chạy lại `ribbon-v3-mockup-blocks.js`).
- `tests/unit/test_read_only_toggle_patch.py` (mới, `LicenseRef-HST-Proprietary`).
- Hướng dẫn: `extensions/hst-vietnamese-tools/help/{dinh-dang-office,bang-tinh-co-ban,khoi-phuc-tai-lieu}.html` và
  cùng nội dung ở `website/office.hasontech.vn/huong-dan/<trang>/index.html` (mục mới "Chế độ chỉ đọc", "Bảo vệ trang
  tính và sổ làm việc", hai đoạn về Tự động lưu/khôi phục). `docs/SHORTCUTS-MSOFFICE.md`: chỗ mới của Chế độ sửa.

Toàn bộ series áp sạch từ nguồn gốc 26.8.3.1 (fuzz 0 với patch mới; 3 patch đã lệch sẵn trên cây thử do thiếu tệp
dictionaries/help, không liên quan). gla11y-fresh-tree: 0 fatal ở cả 8 module; layout ribbon 0 lỗi; ảnh 24 px 0 lỗi;
parity ribbon 0 lỗi.

## Kiểm thử

- Hàng đợi build Linux `q261122-145530-5b3c` (f7df4c0a, `--no-package`): build PASS; `CppunitTest_sfx2_hst_autosave`
  PASS (có 3 ca mới: chuyển sửa rồi về chỉ đọc trên tệp mở chỉ đọc, Ctrl+S ghi tại chỗ, tiêu đề, Tự động lưu; giữ lựa
  chọn Tự động lưu qua hai lần chuyển; tệp có thuộc tính chỉ đọc), `CppunitTest_sfx2_hst_backstagecoat` PASS.
- Unit test Python: mọi tệp `tests/unit` liên quan ribbon/keytip/patch PASS, kể cả `test_ribbon_v3_pack`. Ba tệp lỗi
  sẵn trên main, không liên quan: `test_ribbon_layout_shots` (ảnh cũ), `test_dialog_on_screen`, `test_mail_merge_design`
  (cần UNO).
- Unit test `tests/unit/test_read_only_toggle_patch.py`: 8/8 PASS.
- **Chạy thật trên Linux (Xvfb)**: overlay module `q261122-152540-eb49` (sfx2, svx, sw, sc, sd, kèm các .ui đã vá) đè lên
  .deb 1.0.3. Mở tệp chỉ đọc theo hai cách (ô "Chỉ đọc" và thuộc tính chỉ đọc), cho cả Writer, Sheets và Slides:

  | Bước | 1.0.3 (trước) | Nhánh này |
  |---|---|---|
  | Mở bằng ô "Chỉ đọc" | "(chỉ đọc)", Tự động lưu mờ | như cũ |
  | Bấm Chế độ sửa | **vẫn "(chỉ đọc)"**, Tự động lưu mờ, không có tệp khoá | **hết "(chỉ đọc)"**, Tự động lưu **Bật**, có tệp khoá |
  | Ctrl+S | **mở hộp Lưu thành**, tệp không ghi | **ghi tại chỗ**, không hỏi |
  | Bấm Chế độ sửa lần nữa | (không có chiều này) | về "(chỉ đọc)", Tự động lưu mờ, tệp khoá được nhả |
  | Tệp có thuộc tính chỉ đọc, bấm sửa | vẫn "(chỉ đọc)" | hết "(chỉ đọc)", Tự động lưu mờ (không ghi được), Ctrl+S mở Lưu thành |

  Ghi tại chỗ vào tệp có thuộc tính chỉ đọc bằng API: lỗi ghi (`ErrorCodeIOException 0x507`), tệp **không** bị đổi.
- **Hộp hỏi giữ bản tự lưu** sau "Loại bỏ tất cả", trên 1.0.3 Linux: nút Lưu là mặc định, đúng như khảo sát
  (ảnh `/data/hst-agents/read-only-104/probe/w103r/shots/v103-3-keep-question.png`). Với bản sửa, mặc định là Hủy. Phần
  này chỉ kiểm qua mã và build, chưa chạy lại ca này trên overlay.
- **Tệp đang bị người khác khoá** (hai office cùng mở `lock.docx`): khi bấm Chế độ sửa ở office thứ hai, hộp "Tài liệu
  đang được dùng" hiện (Mở chỉ đọc / Thông báo / Mở / Hủy). Trên 1.0.3 không có hộp này vì office không mở tệp để ghi.
  Lần chạy đầu thấy một lỗi do chính thay đổi này gây ra: bấm **Hủy** thì tài liệu mở khoá mà không có quyền ghi (gõ
  được, không còn "(chỉ đọc)"). Đã sửa ở commit 596e3d4b: lần chuyển sang sửa thất bại hoặc bị huỷ thì tài liệu ở lại chỉ
  đọc. Overlay `q261122-155947-ba31`: bấm Hủy thì tài liệu về "(chỉ đọc)", người
  giữ khoá vẫn là office kia. Ma trận ở bảng trên đã chạy lại trên commit cuối, kết quả như cũ.
- Commit cuối 596e3d4b: `q261122-160005-21d7` build PASS, `CppunitTest_sfx2_hst_autosave` PASS.

## Các mục "Chưa kiểm" của plan

Windows chạy trên HST3 (Windows 10 Pro N 23H2, en-US, bản HST Office 1.0.2 đã cài). Có giữ console-lock từ 15:05 đến
15:20 và đã trả. Không đổi cỡ hiển thị. HST5 không vào được ("No route to host"). Không build MSI nên **các thay đổi của
nhánh chưa chạy trên Windows**. Phần fpicker Win32 chưa được biên dịch lần nào (Linux không build `fpicker/source/win32`).
S0 cần xem kết quả build Windows ở rc/1.0.4.

| Mục chưa kiểm | Kết quả |
|---|---|
| Hộp "Tài liệu đang được dùng" khi tệp bị khoá thật | Windows 1.0.2: hộp hiện đúng khi mở tệp đang bị một office khác giữ, chữ tiếng Việt, nút Mở chỉ đọc (kèm ô Thông báo) / Mở bản sao / Mở (mờ) / Hủy (ảnh `win/out/B-in-use.png`). Linux, nhánh này: hiện cả khi bấm Chế độ sửa trên tệp bị khoá (mục Kiểm thử). |
| Bấm Lưu trong Lưu thành với tệp Read-only của Windows | Windows 1.0.2: bấm Save thì hiện "Confirm Save As" (tiếng Anh, hỏi ghi đè). Công cụ kiểm không bấm được Yes trong hộp này (ảnh `win/out/A3-after-yes.png` vẫn còn hộp), nên **chưa kết luận** trên Windows; tệp không bị đổi. Linux (nhánh này): ghi đè bị từ chối (lỗi 0x507), tệp nguyên. Cần một người bấm tay một lần trên Windows. |
| Ctrl+Shift+M | Phím toàn cục là `.uno:EditDoc`. Writer: Giảm thụt lề (HST ghi đè theo Word), không đổi chế độ. Sheets: **bật/tắt chỉ đọc** (Windows 1.0.2 và Linux). Slides: xoá định dạng, không đổi chế độ. |
| Chỉ đọc trên Bảng tính và Trình chiếu | Cùng lỗi với Writer trên 1.0.3 và cùng được sửa (bảng trên). Thẻ Xem có nút Chế độ sửa ở cả hai ứng dụng. |
| Hộp Mở/Lưu Windows | Windows 1.0.2: tiêu đề "Save As"/"Open", nút "&Save"/"&Open"/"Cancel", "File name:", "Files of type:" tiếng Anh. Các ô HST thêm vào ("Chỉ đọc", "Lưu bằng mật khẩu", ...) đã tiếng Việt. Vậy nguyên nhân là ngôn ngữ Windows. |
| Giao diện tối, cỡ 125%, tương phản cao | **Chưa kiểm.** Nút mới dùng biểu tượng sẵn có của lệnh và kiểu nút của trang Thông tin, nên không có màu viết cứng. |
| macOS | **Chưa kiểm**: không build macOS theo quyết định S0. Thay đổi sfx2/svx dùng chung cho mọi hệ. Phần hộp tệp chỉ có trên Windows. |

## Vòng 2: theo trả lời của chủ dự án (22/11 16:35)

Commit 8d6fc0a8 và 0df77daf, trên origin/main 069e9191 (đã có 55be0a23, không xung đột).

1. **Nút thẻ Xem đổi thành "Chỉ đọc"** ("Read-Only"). Dùng lệnh `.uno:ReadOnlyDoc` có sẵn của LibreOffice: cùng đường
   xử lý với `.uno:EditDoc` nhưng trạng thái ngược lại, nên nút sáng khi tài liệu chỉ đọc. Tên ngắn chỉ đổi trên ribbon,
   qua `hst-ribbon-label` của nút (context `Tabbed*|btnViewHstReadOnlyDoc`, bản vi "Chỉ đọc" trong po của sw/sc/sd).
   Menu, thanh công cụ và ô tìm tính năng vẫn dùng tên lệnh "Chế độ chỉ đọc". Lần đầu tôi thử `ContextLabel` trong
   GenericCommands.xcu, nhưng ribbon không đọc nhãn đó (ảnh chụp vẫn hiện "Chế độ chỉ đọc"), nên đã bỏ cách này.
   - Mẹo: tiêu đề đậm "Chỉ đọc", dòng mô tả "Bật để chỉ xem tài liệu, không sửa được; tắt để sửa lại."
     (`data/ribbon/tooltip-descriptions.json` → `hst-ribbon-tooltip-descriptions.patch`).
   - Ảnh: lệnh không có ảnh riêng, nên nút dùng `cmd/lc_openreadonly.png`. Ảnh này có ở bộ HST, HST hiện đại và
     Colibre; kiểu cổ điển lấy của Colibre.
   - Generator (`scripts/patches/ribbon_v3_ui.py`) nhận thêm hai khoá cho mục `.uno:` mới: `"icon"` và `"lbl"`.
   - KeyTip Writer vẫn là Alt, W, F.
   - Lần chuyển hỏng hoặc bị huỷ bấm từ nút này cũng để tài liệu ở chỉ đọc. Ca CppUnit giữ lựa chọn Tự động lưu giờ bấm
     `.uno:ReadOnlyDoc` hai lần.
   - gla11y-fresh-tree: 0 fatal ở cả 8 module; layout ribbon 0 lỗi (1637 lệnh); ảnh 24 px 0 lỗi; parity 0 lỗi. Unit
     test liên quan ribbon/keytip/tooltip/help PASS.
2. Nút ở Tệp tin ▸ Thông tin: giữ nguyên.
3. Ctrl+Shift+M: giữ nguyên.
4. Hộp tệp Windows: help "Lưu tệp văn bản, bảng tính, trình chiếu" có thêm đoạn: tiêu đề, nút Mở/Lưu và nhãn Tên tệp tin
   theo ngôn ngữ HST Office, còn nút Hủy, ô kiểu tệp, ngăn thư mục và câu hỏi ghi đè theo ngôn ngữ Windows.
5. Help "Khôi phục tài liệu": thay câu sai bằng mô tả đúng. Ô "Tự động lưu tài liệu vào tệp gốc" (chọn sẵn,
   `RecoveryDefaults.xcu`) là mặc định của nút Tự động lưu cho tài liệu mở sau. Bỏ chọn nếu chỉ muốn lưu khi tự bấm Lưu.
   Thông tin khôi phục vẫn được lưu. Đã sửa ở cả help và web. Help và web của "Chế độ chỉ đọc", "Bảng tính cơ bản",
   `docs/SHORTCUTS-MSOFFICE.md` đổi theo nút "Chỉ đọc".

Kiểm thử vòng 2:
- **Build:** commit cuối 0df77daf, `q261122-173549-2955` (build đủ, `--no-package`) PASS. `CppunitTest_sfx2_hst_autosave`
  PASS. 8d6fc0a8 (`q261122-165313-748d`) cũng PASS.
- **Chạy thật trên Linux:** overlay `q261122-173551-6fdf` (sfx2, sw, sc, sd và .mo vi) đè lên .deb 1.0.3, kèm các .ui đã
  vá. Ở thẻ Xem của Writer, nút ghi "Chỉ đọc", sáng khi mở chỉ đọc và tắt khi đang sửa. Ảnh:
  `/data/hst-agents/read-only-104/probe/w8/shots/c-ro.png` và `c-rw.png`.
- **Chưa kiểm:** chưa chụp thẻ Xem của Sheets và Slides. Hai ribbon này sinh từ cùng dữ liệu và đã qua kiểm layout.
- **Nhận xét:** ở cửa sổ rộng 1600 px, nút nằm ở cỡ vừa (một hàng, có chữ) chứ không phải nút lớn. Bố cục co giãn của
  ribbon tự chọn cỡ này; nút "Chế độ sửa" trước đây cũng vậy. Không đổi gì.
- Một lần overlay chỉ gồm `postprocess` bị lỗi hạ tầng (`fcfg_langpack_vi.xcd` cần danh sách filter của bản build đủ),
  không phải lỗi của nhánh. Bản build đủ ở trên đã qua bước này.

## Dọn dẹp

- HST3: đã dừng probe (chỉ tiến trình python/soffice của `C:\hst-test\ro104`), không còn soffice chạy, đã trả
  `console-lock.txt` lúc 15:20; thư mục `C:\hst-test\ro104` đã xoá.
- Linux: đã dừng Xvfb :143 do tôi bật; đã xoá worktree `/home/wt/read-only-1-0-4`. Thư mục làm việc
  `/data/hst-agents/read-only-104` chỉ giữ ảnh và kết quả (`probe/*/shots`, `win/out`); bản giải nén AppImage, .deb và
  cây thử đã xoá. Sau vòng 2 cũng xoá lại như vậy, chỉ giữ ảnh và kết quả.

Status: DONE_WITH_CONCERNS
Summary: Làm đủ 6 việc và các yêu cầu vòng 2 trên nhánh feat/read-only-toggle-1.0.4 (5 commit, đã push, chưa merge, nằm trên origin/main 069e9191). Nút thẻ Xem giờ là "Chỉ đọc" (.uno:ReadOnlyDoc), sáng khi chỉ đọc, kèm mẹo, ảnh và help/web cập nhật. Câu sai về tự động lưu trong help "Khôi phục tài liệu" đã sửa, help có thêm ghi chú về hộp tệp Windows. Build đủ và CppUnit PASS, chạy thật trên Linux đúng. Lo ngại: phần hộp tệp Windows chưa được biên dịch và chưa chạy trên Windows/macOS (chờ build rc/1.0.4).

## Câu hỏi còn mở

1. Sau khi build Windows ở rc/1.0.4: cần kiểm lại chữ tiếng Việt của hộp Mở/Lưu/Chọn thư mục, và bấm tay một lần Lưu
   thành ghi đè tệp Read-only.
