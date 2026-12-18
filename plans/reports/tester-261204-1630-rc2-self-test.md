# Tự kiểm rc lần hai 1.0.5 bằng giao diện thật (Linux Xvfb + Windows HST4)

Status: DONE_WITH_CONCERNS
Summary: Linux xong toàn bộ A–F, H. Windows HST4 xong A, B, E, F, H và nhãn của D. Phần Windows dừng ở bước chèn trang từ tệp, vì hộp con của HST không nhận đầu vào từ tự động hóa sau hai lần thử. G không kiểm được: HST4 không có MathType, còn HST1 và HST5 bị cấm. Không có mục nào FAIL theo tiêu chí đã giao. Có 4 lỗi phụ ngoài tiêu chí: mẫu BHXH có trang trắng, Enter tái tạo danh sách sau Ctrl+Z, "i)" thành "I)", và hộp con Windows kẹt khi tự động hóa (chưa rõ nguyên nhân).

Bản kiểm: rc/1.0.5-test @ ff83b766. Linux: `.deb` q261204-133110-e1ac, giải nén riêng, hồ sơ sạch, gtk3, Xvfb :163 (1600×1000). Windows: ảnh quản trị `D:\hst-test\inst-ff83b766` (soffice.exe 1.0.5-beta.1) trên HST4, màn hình 1920×1040, tỷ lệ 100 %, hồ sơ gieo sẵn (tắt chào đón, Mẹo của ngày, kiểm cập nhật, phục hồi và hỏi báo lỗi; UILocale vi). Ảnh Windows chụp bằng PrintWindow, chỉ lấy các cửa sổ của soffice.bin, không chụp màn hình. Không bấm "Gửi" báo lỗi lần nào. Không đụng HST1, HST3, HST5, `D:\hst-build`.

## Bảng kết quả

| Mục | Linux | Windows HST4 | Ghi chú ngắn |
|---|---|---|---|
| A. Tự sửa | ĐẠT | ĐẠT (trừ nhãn và Tìm tính năng, chưa kiểm trên Windows) | Mặc định tắt. Menu có 3 mục, dấu ✓ đúng. Nút nổi, Ctrl+Z, Alt+Shift+F10, mũi tên, Esc, Enter đều đúng. "i) abc" ra "I)" (La Mã HOA). Lỗi phụ: Enter ở dòng trống sau Ctrl+Z tạo lại danh sách. |
| B. Cuộn 110 %/150 % | ĐẠT | ĐẠT | s037.docx (1032 công thức MathType). Không có vệt chữ. Trên Windows ở 150 % có một ảnh bitmap lệch pha 1 px sau cú cuộn dài; mắt không thấy. |
| C. Mẫu BHXH | ĐẠT, có lỗi phụ | chưa kiểm | 33 mẫu (9 văn bản + 24 bảng tính), 4 nhóm. TK1-TS, Mẫu 01-ĐĐ, D02-LT mở bình thường. Mẫu TK1-TS có trang 2 trắng. B02-TS, B09-TS có trang trắng khi xuất. |
| D. Draw chèn trang từ tệp | ĐẠT | nhãn ĐẠT; chèn: KHÔNG KẾT LUẬN | Linux: .odg +2, .odp +3, .pptx +3, .pdf +2, .fodg +2 trang, tổng 13. Draw ghi "Trang mới", Slides ghi "Trang chiếu mới" (cả hai máy). Windows: hộp "Chèn trang" của .pdf có hiện, nhưng không bấm OK được. |
| E. Sheets xuất PDF trang tính đang chọn | ĐẠT | ĐẠT | PDF 1 trang, chỉ có trang tính 2. Đầu trang in tên trang tính ("Chi"), đúng lỗi đầu trang đã biết. |
| F. Xlsx nhiều công thức | ĐẠT (thời gian không so được) | ĐẠT | Windows: có thanh "Đang tính lại công thức…". IsHungAppWindow = 0 ở cả 150/150 mẫu. Infobar "453,000 công thức, 8 giây". Tiêu đề cửa sổ hiện sau 21,5 s, nội dung vẽ xong ở khoảng 24–28 s kể từ lúc chạy. |
| G. MathType | — | KHÔNG KIỂM ĐƯỢC | HST4 không cài MathType (chỉ có Office 2021 và HST Office 1.0.4). HST1 và HST5 không được dùng. |
| H. Start Center, Sheets/Slides/Draw | ĐẠT | ĐẠT | Mở được, không crash, thoát êm. Có ghi nhận phụ về hộp "Lựa chọn mẫu" trên Windows. |

Ảnh: `/home/office/plans/reports/assets/rc2-self-261204/`. Tiền tố `a…h` là Linux, `win-…` là Windows.

## Chi tiết

### A. Tự sửa (Writer)

Linux:
- Trong hồ sơ sạch, gõ "1. abc" + Enter vẫn là chữ thường, không tạo danh sách (`a02-default-typed.png`).
- Xem lại ▸ Soát lỗi ▸ Tự sửa có 3 mục: Tùy chọn tự sửa / Tự định dạng khi nhập ✓ / Danh sách dấu đầu dòng và đánh số tự động (`a04-tu-sua-menu-off.png`). Bấm mục thứ ba thì dấu ✓ hiện (`a05-tu-sua-menu-on.png`).
- Sau khi bật, "1. abc" + Enter thành danh sách "1. Abc / 2." và nút nổi "Aa" hiện ở lề (`a07-list-button.png`).
- Ctrl+Z trả lại đúng "1. abc" chữ thường, con trỏ ở dòng mới. Ctrl+Z lần nữa thì xóa dòng mới (`a08-ctrlz-1.png`, `a08-ctrlz-2.png`).
- Alt+Shift+F10 mở menu của nút, mục "Hoàn tác đánh số tự động" được chọn sẵn (`a09-altshiftf10-menu.png`). Mũi tên xuống chuyển sang "Ngừng tự động tạo danh sách". Esc đóng menu, nút vẫn còn. Mở lại rồi Enter thì hoàn tác về "1. abc" (`a10`…`a13`).
- Các mẫu khác (`a21`…`a26-pattern.png`):
  - "- abc" ra "–"
  - "a) abc" ra a), b), c)
  - "c) abc" ra c), d), e)
  - "A. abc" ra A., B., C.
  - "(a) abc" ra (a), (b), (c)
  - **"i) abc" ra "I) II) III)"**, tức số La Mã HOA. Lý do: ngôn ngữ văn bản mặc định là Anh (Mỹ), nên bảng tự sửa đổi "i" thành "I" trước khi nhận dạng danh sách. Word cho "i)" chữ thường. Tiêu chí "La Mã" vẫn đạt.
- Tìm nhãn: Công cụ ▸ Tự động sửa lỗi có "Danh sách tự động ✓" (`a33-tools-autocorrect-sub.png`).
- Tìm tính năng (`a41`–`a43-search.png`):
  - "danh sách tự động" → Công cụ ▸ Tự động sửa lỗi ▸ Danh sách tự động
  - "autocorrect" → … ▸ Tùy chọn sửa lỗi tự động
  - "tự sửa" → Trong khi gõ, Tùy chọn, Danh sách tự động, …

Windows HST4 (`win-wa*.png`, `win-a-keyboard-strip.png`, `win-a-patterns-strip.png`):
- Kết quả giống Linux: mặc định tắt, menu ✓, nút nổi, Ctrl+Z, Alt+Shift+F10, mũi tên, Esc, Enter.
- Các mẫu danh sách cũng giống Linux, kể cả "I)".
- Chữ "def" hiện thành "dè" vì bộ gõ EVKey (Telex) đang chạy trong phiên console của HST4. Đây không phải lỗi HST.

**Lỗi phụ (ngoài tiêu chí), cách tái hiện tối thiểu trên Linux** (`a14-undo-then.png`, `a15-undo-then-enter-empty.png`):
1. Bật danh sách tự động.
2. Gõ "1. abc", Enter. Danh sách được tạo.
3. Ctrl+Z. Dòng trở về "1. abc", con trỏ ở dòng trống bên dưới.
4. Enter. Dòng "1. abc" phía trên lại thành danh sách và nút nổi hiện lại.

Word không làm vậy. Ngoài ra, nếu bật công tắc khi phía trên đã có một dòng "1. abc" gõ lúc công tắc còn tắt, thì Enter ở dòng trống kế tiếp cũng biến dòng đó thành danh sách (`a06-list-and-button.png`).

Nghi: tự định dạng của lõi khi tách đoạn rỗng xét lại đoạn trước. Không do `hst-autocorrect-list-undo.patch`, vì patch đó chỉ có test, nhưng test của patch không bao trường hợp này. Chưa kiểm trên Windows.

### B. Cuộn ở 110 % và 150 %

Cách đo:
- Tệp: s037.docx (đề thi thật, 1032 công thức MathType OLE, `w:zoom 110`).
- Mỗi lượt gồm: 6 lần cuộn 1 nấc, 3 lần vuốt 6 nấc, 1 lần cuộn dài 30 nấc, 2 lần vuốt lên 6 nấc.
- Sau mỗi lượt chụp một ảnh. Sau đó buộc HST vẽ lại toàn trang bằng Ctrl+F10 hai lần (bật rồi tắt dấu định dạng) và chụp lại.
- So hai ảnh, ngưỡng chênh > 40/255.

Kết quả:
- Linux 110 %: chỉ con trỏ văn bản nhấp nháy khác nhau. Không có vệt (`b110-worst-…png`).
- Linux 150 %: như trên (`b150-worst-…png`).
- Windows 110 %: chỉ khác con trỏ 1×19 px (`wb110-worst-…png`).
- Windows 150 %: không có vệt chữ. Lượt cuộn dài 30 nấc có 761 px khác, tất cả nằm trong một ảnh bitmap (hình núi). Dịch 1 px theo chiều dọc thì khớp gần hết, nên đây là lệch pha 1 px. Chênh tối đa 59/255, mắt không thấy (`wb150-worst-…png`).

Lưu ý:
- Trên Linux gtk3/Xvfb lỗi gốc có thể không hiện ngay cả ở 1.0.4, nên kết quả Windows mới là bằng chứng chính.
- Trên Linux, một số ký hiệu trong công thức (Ĥ, B̂…) hiện ô vuông do thiếu phông. Windows hiển thị đúng.

### C. Mẫu BHXH (chỉ kiểm trên Linux)

- Tệp ▸ Mới ▸ Mẫu, gõ "BHXH":
  - lọc Tài liệu văn bản: 9 mẫu;
  - lọc Tất cả ứng dụng: 33 mẫu khác nhau, đếm qua AT-SPI kèm cuộn;
  - lọc Bảng tính: 24 mẫu.
- Có 4 nhóm "Biểu mẫu BHXH — Bảng tính đơn vị, người tham gia / Bảng tính nội bộ / Đơn vị, người tham gia / Nội bộ" (`c05-categories.png`).
- Tạo tài liệu từ mẫu:
  - TK1-TS mở thành "Không tên 12" (`c10`);
  - Mẫu 01-ĐĐ mở thành văn bản có bảng (`c20`);
  - D02-LT mở trong Sheets, bảng có viền và ô gộp giữ nguyên (`c21`).

Lỗi phụ trong dữ liệu mẫu (xuất PDF bằng chính bản rc để đếm trang trắng):
- **TK1-TS có trang 2 trắng** (`c15-tk1-ts-zoomout.png`, `c17-tk1-p3.png`). Nguyên nhân trong `bhxh-tk1-ts.ott`: sau bảng "Ghi chú" có 2 đoạn rỗng (Standard và P16) tràn sang trang 2. Đoạn "HƯỚNG DẪN LẬP" kế tiếp lại có `fo:break-before="page"`. Hệ quả: in ra sẽ có một tờ trắng.
- B02-TS (24 trang) có các trang 12, 16, 20, 24 trắng. B09-TS có trang 3 trắng. B01-TS ra 52 trang; có thể vùng in/khổ chia nhỏ quá.
- Ngôn ngữ văn bản của TK1-TS là "Bồ Đào Nha (Bra-xin)", nên kiểm chính tả tiếng Việt sẽ sai. Mẫu 01-ĐĐ đúng là "Việt".
- Nghi: dữ liệu mẫu của nhánh feat/bhxh-templates-1.0.5 (2e21578c, 4ae680cf).

### D. Draw: chèn trang từ tệp

- Tệp mẫu tạo bằng chính HST headless: .odg/.fodg/.pdf 2 trang (từ PDF mẫu BHXH), .odp/.pptx 3 trang chiếu (từ .fodp tự viết).
- Linux, Trang ▸ Chèn trang từ tệp:
  - hộp chọn trang hiện đủ danh sách trang (`d04`, `d1-*-pages-dialog.png`);
  - có hộp hỏi co giãn kích thước trang, đã chọn "Không";
  - số trang 1 → 3 → 6 → 9 → 11 → 13 (`d1-*-inserted.png`, `d20-draw-13-pages.png`).
- Nhãn nút đầu: Draw ghi "Trang mới" (`d01`, `win-d01-draw-trang-moi.png`); Slides ghi "Trang chiếu mới" ở Trang đầu và Chèn (`h02`, `h03`, `win-h01`). Slides không có tab "Trang".
- Windows: chọn mau-pdf.pdf thì hộp "Chèn trang" hiện (`win-d02-…png`). Cú nhấp OK không có tác dụng. Phím Enter mở menu hệ thống của hộp (`win-d03-dialog-stuck-system-menu.png`). Đã thử hai lần, rồi dừng theo quy tắc. Không kết luận được việc chèn trên Windows.

### E. Sheets: xuất PDF trang tính đang chọn

- three.xlsx có 3 trang tính Thu/Chi/Tong, mỗi trang 30 dòng "MOT/HAI/BA dòng n". Chọn "Chi", rồi Tệp tin ▸ Xuất ▸ Tùy chọn xuất PDF. "Trang tính đang chọn (C)" đã được chọn sẵn (`e03`, `win-e01`).
- PDF ra 1 trang, chỉ có "HAI dòng 1…30", không có MOT/BA. Đúng trên cả hai máy (`e04-pdf-page1-top.png`, `win-e03-export-sheet2.pdf`).
- Đầu trang in "Chi" (tên trang tính). Đây là lỗi đầu trang đã biết; với trang tính tên mặc định sẽ in "Trang tính 2".

### F. Xlsx nhiều công thức (fheavy-nocache.xlsx)

Windows HST4, hồ sơ đã qua lần khởi động đầu, mở như nhấp đúp. Lấy mẫu mỗi giây, chụp mỗi 3 giây:
- Khoảng t≈2 s: thanh "Nạp tài liệu".
- Khoảng 5–9 s: "Đang tính lại công thức…", thanh có tiến (`win-f01-recalc-progress.png`).
- Khoảng 12 s: "Nạp tài liệu" lần nữa.
- 18,2 s (21,5 s kể từ lúc chạy): tiêu đề "fheavy-nocache.xlsx — HST Sheets".
- Khoảng 20 s: cửa sổ có tiêu đề nhưng còn xám, chưa có nội dung (`win-f02-titled-grey.png`).
- Ở ảnh t≈25 s: bảng tính đã vẽ xong và có infobar "Tệp không có kết quả công thức lưu sẵn nên đã được tính lại (453,000 công thức, 8 giây). Lưu lại tệp để lần sau mở nhanh hơn." (`win-f03-painted-infobar.png`).
- IsHungAppWindow = 0 ở cả 150 mẫu, không có "Không phản hồi".
- So sánh: tham chiếu 14,5 s là HST1 headless (máy khác); 1.0.4 mất 119,9 s.

Linux (`f01`, `f02`, `f10`):
- "Nạp tài liệu" 3,7–20,6 s; "Đang tính lại công thức…" 23–61 s; cửa sổ xám 65–76 s.
- Infobar báo "41 giây".
- Lúc đo máy đang tải rất nặng (load average 60 trên 32 lõi), nên thời gian không dùng để so được.

Ghi nhận:
- Sau khi tính xong có một khoảng cửa sổ xám không có thanh tiến trình: Windows khoảng 3–7 s, Linux khoảng 11 s.
- Số trong infobar viết "453,000" (dấu phẩy kiểu Anh), trong khi giao diện là tiếng Việt.

### G. MathType

- HST4 không cài MathType (đã kiểm Uninstall registry). HST1 và HST5 bị cấm dùng.
- Vì vậy chưa kiểm được việc chèn công thức mới và vị trí so với đường cơ sở.
- Quan sát thêm, không thay thế được phép kiểm: với công thức MathType OLE có sẵn trong s037.docx, các công thức nằm trong dòng (φ, N, α) đứng đúng dòng chữ trên cả Linux và Windows (`b00-s037-open.png`, `win-b00-s037-110.png`). Ảnh của người dùng (công thức cao hơn dòng) là trường hợp chèn mới.

### H. Start Center và các module

- Linux: Start Center (`h00`), Writer, Sheets, Slides (kèm hộp chọn mẫu), Draw đều mở được, không crash. Ctrl+Q và "Không lưu" cho 15 tài liệu, tiến trình thoát với mã 0.
- Windows: Start Center (`win-h00`), Sheets, Slides, Draw đều mở được, không crash, thoát êm, không còn soffice.

Ghi nhận phụ trên Windows, có thể do tự động hóa:
- Khi hộp "Lựa chọn mẫu" của Slides còn mở, tôi yêu cầu mở thêm Start Center và Draw. Start Center không mở.
- Sau đó hộp "Lựa chọn mẫu" không nhận cú nhấp hay Esc nữa (`win-h01-slides-chooser-stuck.png`), dù cửa sổ Draw vẫn nhận nhấp bình thường.
- Hộp "Chèn trang" ở mục D cũng kẹt như vậy, kể cả trong lượt chạy sạch sau đó.
- Các hộp con khác vẫn nhận đầu vào trong cùng phiên: hộp Thu phóng, hộp Tùy chọn PDF, hộp Lưu.

### Ghi nhận khác

- Linux gtk3: ở trang Tệp tin (backstage) của Sheets, ô phông, ô "Chung" và hộp Kiểu của ribbon vẫn vẽ đè lên đầu trang (`e01-backstage.png`).
- Windows: ở backstage Sheets, cột "Tên" trong danh sách Gần đây trống (`win-e02-…png`), trong khi Start Center vẫn hiện tên tệp. Có thể do cách chụp PrintWindow; chưa kiểm bằng mắt trên màn hình thật.
- HST4 không có công cụ khóa chung: `console_lock.py` chỉ nhận hst3/hst5. Tôi gọi thẳng `hst-console-lock.ps1` trên HST4, giữ khóa từ 16:50 và nhả lúc 18:06 (trạng thái FREE).
- Lúc 18:04, trong khi tôi đang giữ khóa, một tác vụ UI của agent khác (`hst-test-ui-572810d2`, chạy `word-lines-run.cmd`) bắt đầu chạy trên console HST4. Nó trùng với hai lượt cuối của tôi (18:03–18:05). Tôi không đụng vào tác vụ đó.
- Dọn dẹp:
  - Linux: soffice thoát êm; đã dừng Xvfb :163 và dbus của tôi; đã xóa tệp thử trong scratchpad.
  - HST4: đã xóa `D:\hst-test\rc2self` (hồ sơ, tệp thử) và `C:\hst-test\ps\rc2self-*`. Không còn soffice. `D:\hst-test\inst-ff83b766` vẫn giữ nguyên.

## Câu hỏi còn mở

1. Có cần sửa ba điểm sau cho 1.0.5 không?
   - Mẫu TK1-TS trang 2 trắng.
   - Trang trắng ở B02-TS và B09-TS.
   - Ngôn ngữ pt-BR của TK1-TS.
2. "i) abc" ra "I)" do tự sửa i→I khi văn bản đặt ngôn ngữ Anh (Mỹ). Có muốn giữ "i)" chữ thường như Word không?
3. Enter ở dòng trống sau Ctrl+Z tạo lại danh sách. Có coi là lỗi cần sửa không?
4. Cần người kiểm tay trên Windows hai việc:
   - Chèn trang từ tệp (.pdf và các định dạng khác) trong Draw;
   - kiểm hộp "Lựa chọn mẫu"/"Chèn trang" có thật sự kẹt không, hay chỉ do công cụ tự động hóa.
5. G cần một máy có MathType ngoài HST5 (hoặc chờ HST5 rảnh) để kiểm chèn công thức mới.
6. Tác vụ word-lines của agent khác chạy trên HST4 lúc 18:04 khi tôi còn giữ khóa. Cần thống nhất cơ chế khóa cho HST4.
