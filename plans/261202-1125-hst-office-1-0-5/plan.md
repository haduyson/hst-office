# HST Office 1.0.5 — danh sách việc

Trạng thái: **đã duyệt phạm vi (chủ dự án 02/12/2026 11:25)**, chưa bắt đầu làm.
Nguồn: 101 báo lỗi trên system.hasontech.vn (đến #101, 02/12), plan 1.0.4 (mục dời), BACKLOG, góp ý trực tiếp của chủ dự án.
Nguyên tắc: góp ý của người dùng chỉ làm khi trùng hành vi của MS Office hoặc chủ dự án duyệt.
Máy thử tái hiện: **HST5 và HST3**. HST1 và HST4 đang dùng đối chiếu bản mobile, không dùng.

## Nhóm 1 — ổn định (làm trước)
- Cụm treo Writer 1.0.4 (#53, #55, #56, #65, #92, #94, #101), chưa rõ nguyên nhân.
- #66 stack overflow `scfiltlo.dll` khi Ctrl+S trong Sheets (xuất xlsx).
- Lỗi Python `formula_click: AttributeError: getShapeType` (15 báo lỗi, xem báo cáo trong chat): sửa `formula_click.py`.
- #101: `ToggleDuplex` không tìm thấy `locales\vi.json` (kiểm bộ cài Windows).
- #62 (màn hình xanh), phiên không đóng không dấu vết (#51, #60, #67, #96–#99): thu thêm dữ liệu chẩn đoán.

## Nhóm 2 — giao diện
- **Start Center làm lại cho mượt, nhẹ, đẹp, nhanh, dễ dùng** (được phép sửa mã lõi LibreOffice). Nền: plan 261119-1745-start-center-redesign.
- Giao diện mặc định sáng (BACKLOG; cách làm cần chủ dự án duyệt).
- Ribbon cố định khi chuyển tab (HST Office tổng giữ ribbon con theo ứng dụng).
- Biểu tượng ribbon lớn hơn, bố trí giống Word (#87).

## Nhóm 3 — Văn bản hành chính (NĐ 30)
- Công tắc tự đánh số trang (#38, #84, #88).
- Tuỳ chỉnh độ dài đường kẻ dưới tên cơ quan (#8).
- Enter trong ô nhiều dòng xuống dòng, không đóng hộp thoại (#57); sửa ô "Thẩm quyền ban hành" (#83), "Kính gửi" (#86).
- Bỏ qua: #91 ("+" chỉ tạo tệp trống), #89.

## Nhóm 4 — theo MS Office
- Hộp thoại In không kéo được và bị ẩn (#32, #80).
- Chép Writer sang Writer mất định dạng (#40). Cần tái hiện.
- Sheets: nhấp đúp nút điền để điền xuống (#49).
- Cuộn trang lag, vệt mờ (#52).
- Dữ liệu cần hỏi lại người dùng: #63 (footnote), #64 (#VALUE!).
- `DOCTIEN` và `VND` cho cùng kết quả, bỏ chữ "chẵn" (đổi kết quả hàm: ghi vào ghi chú phát hành).
- Định dạng ngày `DDD` = "T2", `DDDD` = "Thứ Hai".
- Sheets: thẻ **Nhà phát triển** với điều khiển biểu mẫu đủ như Excel.
- Sheets: nút Thường / Bố cục trang / Xem ngắt trang ở thanh trạng thái; xác định vùng in.
- Xuất PDF/ảnh: chọn sheet đang chọn / toàn bộ / vùng chọn / khoảng trang.
- Writer: chèn ảnh, Enter xuống dòng được, chèn ảnh mới dưới ảnh.
- MathType: Ctrl+Alt+Q thoát sau 10–15 s; công thức căn lệch khi gõ thêm chữ (tái hiện trên HST5/HST3).
- Mất tính năng tự tạo Templates (nghi lỗi, tái hiện trên HST5/HST3).

## Nhóm 5 — HST PDF
- Tạo PDF từ thư mục ảnh; chèn ảnh vào PDF.
- Xoá, xoay, sắp xếp trang rồi lưu lại thành PDF, không phải lưu ODS.

## Nhóm 6 — đã dự kiến từ trước
- A3 tách lõi (plan 261119-2312-hst-core-separation).
- macOS: treo khi bấm "+" ở toàn màn hình; đưa script probe vào main làm cổng phát hành.
- Việt hoá hộp thoại "Confirm Save As" và "read-only".
- Ô nhập, listbox đẩy hàng khi chữ rất nhỏ (macOS).
- Mã lỗi `#CALC!`.
- Trang tải: hướng dẫn "Giữ tệp" khi Edge chặn (#85, #95).

## Câu hỏi còn mở
- Cách đổi giao diện mặc định sang sáng.
- Phạm vi mới của Start Center (làm tiếp 261119-1745 hay thiết kế lại).

## Bổ sung ngày 2026-12-03 (chủ dự án quyết đưa vào 1.0.5)
- Tự sửa kiểu Word: Ctrl+Z hoàn tác đánh số/gạch đầu dòng tự động đúng như Word, công tắc nhanh trên ribbon (tự tạo danh sách, Tự sửa khi gõ), nút nổi "Tùy chọn Tự sửa" (bắt buộc trong 1.0.5). Chủ dự án quyết 2026-12-03 (sau cùng): KHÔNG bật mặc định, giữ mặc định hiện tại (tắt theo LibreOffice); người dùng tự bật bằng công tắc. Nhánh feat/autocorrect-options-1.0.5.
- #52 (cuộn lag, chữ ma): bắt buộc xử lý trong 1.0.5. Nhánh fix/scroll-ghost-52-1.0.5. Chủ dự án chấp nhận 2026-12-03: sửa vệt chữ khi cuộn (patch hst-sw-scroll-whole-pixels, zoom không phải 100 %); "lag" chưa tái hiện được, mở lại nếu có thêm dữ liệu (CPU/GPU, zoom, tệp mẫu).

## Để lại cho 1.0.6 (chủ dự án đã quyết 2026-12-03)
- Start Center: cho phép tìm tệp trong ổ đĩa (hiện ô tìm chỉ lọc danh sách "Tài liệu gần đây"; đã xác nhận trên macOS rằng danh sách trống ở hồ sơ mới là đúng, không phải lỗi).
- Start Center: đổi cỡ cửa sổ khi mở rộng còn khoảng 27 ms so với mục tiêu 16 ms; chấp nhận cho 1.0.5, tối ưu thêm sau.
- Ribbon: chuyển tab ≤ 50 ms (giữ thanh bên trong cửa sổ ẩn).
- "Bố trí trang" các bước 2–4; gộp/tách PDF; helper fundamentalrc dùng chung.
- Thanh tiêu đề tràn nội dung trên macOS (`hst-macos-fullsize-titlebar.patch`) chưa làm.

## Việc sau khi phát hành 1.0.5 (chủ dự án đồng ý 2026-12-04)
- Gộp nhánh ci/macos-intel-probe-1.0.5 (5a968f1e; thêm input `arch` cho 5 probe macOS, chạy được trên macos-15-intel) vào main SAU khi 1.0.5 phát hành. Không gộp vào rc.
- Sửa ba điểm yếu của probe: chờ hộp thoại bằng vòng lặp (thay sleep 12 s), lưu sample.odt với bộ lọc writer8, tìm nút "+" bằng accessibility thay cho tọa độ.
- Không cần thử trên máy Intel thật (chủ dự án quyết 2026-12-04); chấp nhận giới hạn của runner GitHub đã ghi trong plans/reports/fullstack-261204-0102-macos-intel-probe.md.
- Slot build hst4:D:\hst-build đang drain --hold (lỗi mt.exe c101008d ghi manifest xmlsecurity.dll); cần xử lý rồi `build-queue.sh drain hst4 --cancel`.
- Sửa harness tests/runtime/check-feature-search.py trên Xvfb (38/56 mục trượt do popup lệch vị trí, xdotool không gõ chữ có dấu).

## Bổ sung ngày 2026-12-04 cho 1.0.6 (chủ dự án quyết)
- Draw: bốn chỗ còn hiện "Trang chiếu mới" (menu Trang, menu chuột phải ngăn trang/thẻ trang, Tìm tính năng, hàng lệnh nhanh ribbon thu gọn). Cách sửa: trả nhãn chung `.uno:InsertPage` về "Trang mới", giữ "Trang chiếu mới" cho Slides ở tooltip, hàng lệnh nhanh, Tìm tính năng. Chỉ nút chính tab Trang làm trong 1.0.5.
- Ghi giai đoạn "đang tính lại" vào chẩn đoán treo (unresponsive.captures). (Telegram 287, 2026-12-04: tiến trình + vẽ lại VÀ tối ưu tốc độ tính lại lúc mở xlsx đều làm trong 1.0.5, nhánh perf/xlsx-open-recalc-speed-1.0.5.)
- Lọc: cân nhắc chuẩn hóa NFC/NFD khi so sánh trong Autofilter nếu người dùng xác nhận nguyên nhân; câu hỏi hộp "Phạm vi không chứa phần đầu cột" nên nói rõ dòng 1 sẽ thành tiêu đề.
- CalibrationTest bị skip vì cây pristine 26.8.3.1 mất; symlink upstream/libreoffice hỏng.

## Nhánh diag đã xoá trên origin (chủ dự án 2026-12-04, Telegram 325)
Khôi phục: `git push origin <SHA>:refs/heads/<tên>`.
- diag/start-center-search-ink = 706887a2c8
- diag/start-center-win-present = 45d83431
- diag/start-center-win-present-2 = a3459668
Sáu nhánh diag cũ (tháng 11: large-file-open, mac-update-apply, sfcrash-*, sharedformula-crash-nobreak) giữ nguyên, chưa có chỉ đạo xoá.

## Quyết định 2026-12-04 chiều (chủ dự án)
- Mở tệp xlsx nhiều công thức: 19,6 s mới hiện cửa sổ (1–19 s đầu chưa có cửa sổ, chưa chụp được thanh tiến trình). Chủ dự án: điều tra lượt đang làm; nếu chưa sửa được thì CỨ PHÁT HÀNH, không chặn 1.0.5. Việc còn lại cho 1.0.6: cho cửa sổ hiện sớm trước khi tính lại.
- Ba lỗi chặn phát hành (f mẫu tự lưu không hiện trong Mẫu / "Mẫu của tôi"; g con trỏ sau ảnh Writer; m PDF in tên trang tính + tùy chọn in số trang, mặc định theo Excel) — đang sửa, nhánh fix/template-save-visible-1.0.5, fix/writer-image-cursor-after-1.0.5, fix/sheets-pdf-no-sheetname-1.0.5.
- Web: Quyền riêng tư + hướng dẫn Edge đã duyệt triển khai (remote-f2); ghi chú 1.0.5 (diem-moi) giữ lại tới khi f/g/m kiểm xong.

## Việc cho 1.0.6 từ nhánh sửa m (PDF không in tên trang tính)
- Khoảng cách chân trang 0,00 cm khi bật "Hiện chân trang" (svx `hdft.cxx:355-418`, SvxHFPage::Reset không nạp khoảng cách khi chân trang tắt): đặt mặc định 0,25 cm.
- Dấu trang PDF theo tên trang tính khi xuất từ Sheets (`docuno.cxx:2416`): Excel không tạo; tắt mặc định "Xuất dấu trang" cho Sheets hoặc bỏ dấu trang theo trang tính.
- Test có sẵn hỏng trên khổ Letter (locale en-US): `CppunitTest_sc_pdf_export::testExportFitToPage_Tdf103516` (dòng scpdfexport.cxx:387, co theo chiều rộng A1:G50 vẫn 2 trang); nghi phông/chiều cao dòng mặc định HST. Hàng đợi HST chưa từng chạy đích test này trước 04/12.

## Việc cho 1.0.6 từ nhánh sửa f (mẫu tự lưu)
- Mẫu OOXML (.dotx/.xltx) hiện tên kèm đuôi trong danh sách mẫu (doctemplates.cxx): bỏ đuôi như mẫu ODF.
- Nút riêng "Lưu thành mẫu…" trong trang Lưu thành của backstage (hiện chỉ chọn định dạng mẫu như Word).
- Dòng gợi ý khi "Mẫu của tôi" rỗng bị cột cắt chữ: rút ngắn.
- Hộp Lưu thành chung: đổi "Kiểu tệp tin" sang kiểu mẫu vẫn lưu ở thư mục đang mở (Word tự chuyển sang thư mục mẫu).
- Kiểm f trên Windows (đường SSH/UNO tới HST1/HST4 chưa dùng được cho agent): kiểm trên MSI cuối.

## Phát hành 1.0.5 (05/12/2026)
- main @ a915fa84 (gộp rc bd992f26 + ghi chú cuối + nâng phiên bản release.json 1.0.5, README). 3603 test đạt.
- Build phát hành trên GitHub (mode=full): Linux run 47417375314, Windows run 47417380362, macOS run 47417386093 (cho phiên Mac tải arm64).
- Mẫu BHXH trong gói build cục bộ cũ (oxt không phụ thuộc templates/): kiểm băm 33 tệp hst-bhxh-* trong artifact CI với templates/bhxh/ trước khi công khai. 1.0.6: thêm phụ thuộc templates/ cho quy tắc $(hst_ext_OXT) trong hst-version.patch.

## Kết thúc phát hành 1.0.5 (05/12/2026)
- Tag v1.0.5 @ a915fa84; main @ cuối = gộp website/release-1.0.5 và ci/macos-intel-probe-1.0.5. Release GitHub v1.0.5 công khai (10 tệp, SHA256SUMS đủ 10 dòng).
- Web (remote-f2): đợt 1 Windows+Linux (đã gỡ lui 10:01 rồi bật lại 10:54 sau quét VirusTotal; manifest bật lại 11:00), đợt 1c macOS arm64 (12:05), đợt 2 (13:35) macOS Intel + trang + manifest cả ba hệ điều hành; 13:38 bỏ đoạn Kaspersky khỏi diem-moi theo chủ dự án.
- Kaspersky Plus báo PDM:Trojan.Win32.Generic.nblk trên soffice.exe 1.0.5 (máy người dùng, 09:44): VirusTotal soffice.exe 0/69; MSI 1.0.5 và 1.0.4 cùng bị Trend Micro HEUR_NAMETRICK.D. Báo cáo phát hiện nhầm cho Kaspersky: nội dung soạn sẵn ở plans/reports/security-261205-1100-virustotal-kaspersky-1-0-5.md, CHƯA gửi (cần người có tài khoản). Ký số Authenticode: chưa (SIGN-01).
- Việc 1.0.6 bổ sung: ký số Authenticode; quy tắc $(hst_ext_OXT) phụ thuộc templates/; Xuất PDF dạng sách xuất cả sổ; i) → I) La Mã hoa; Enter sau Ctrl+Z tạo lại danh sách; "Đầu trang và chân trang" mờ ở bảng tính mới; cửa sổ xlsx nặng hiện sau ~19 s; dấu trang PDF theo trang tính; khoảng cách chân trang 0,00 cm; Alt+Shift+F10 trên macOS chưa thử; hộp Chèn trang trên Windows (HST4) không nhận đầu vào từ tự động hóa; build macOS Intel lạnh trên main rất chậm (cache theo nhánh): làm ấm cache trước ngày phát hành.
