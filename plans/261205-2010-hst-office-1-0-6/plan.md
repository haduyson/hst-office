# HST Office 1.0.6: phạm vi (chủ dự án quyết 05/12/2026 20:06)

Nguồn danh sách: phiên office, 05/12 19:59 (xếp từ đơn giản đến phức tạp). Quyết định: **1.0.6 gồm nhóm 1 + nhóm 2 + lỗi mới macOS toàn màn hình "+" treo + bản sửa in chậm** (đã viết ở nhánh `perf/print-speed-investigation`). **Nhóm 3 để 1.0.7.** Nhóm 4 chưa xếp.

## Lỗi mới (chủ dự án báo)
- Trên MacBook: mở HST Office ở chế độ toàn màn hình rồi bấm dấu "+" để mở tab mới của HST Office thì ứng dụng bị treo. Linux và Windows chưa rõ. Cần debug (cần máy Mac thật qua phiên Mac).

## Bản sửa in chậm (đã có mã)
- Nhánh `perf/print-speed-investigation` (86a42b11, c064eae5): `Printer::SetPaperSizeUser` so khổ giấy lệch làm tròn → mỗi trang thương lượng lại cấu hình máy in 3 lần + ResetDC; khổ giấy theo bảng chuẩn Word. Đang build và thử trên HST3. Báo cáo `plans/reports/fable-261205-1800-print-slow-core.md`.

## Nhóm 1 (rất đơn giản)
1. Dòng gợi ý khi "Mẫu của tôi" rỗng bị cột cắt chữ.
2. Số trong thông báo xlsx "453,000" theo ngôn ngữ giao diện.
3. Mẫu .dotx/.xltx hiện tên kèm đuôi trong danh sách mẫu (doctemplates.cxx).
4. Ghi đè "X.dotx" khi gõ "X.dotm" không hỏi.
5. Glossary `vi-glossary.json` mục terms sai; 4 câu nhỏ của agent rà nhãn (Tự động tính tổng / Loại bỏ trùng lặp / Phương trình; TrackChanges "Ghi lại thay đổi"; ShowTrackedChanges "Hiện thay đổi").
6. Thêm `huong-dan/cong-thuc-toan/` và `huong-dan/tro-ly-ai/` vào `scripts/og/pages.json`.
7. Test hỏng sẵn: sc_pdf_export::testExportFitToPage_Tdf103516 (khổ Letter), sfx2 testSavedTemplateIsListed (regions: 0).
8. "Xuất PDF dạng sách" trong Sheets chỉ xuất các trang tính đang chọn.
9. Tự tạo danh sách: "i)" giữ chữ thường.
10. "Trang chiếu mới" còn sót trong Draw: menu Trang, menu chuột phải ngăn trang/thẻ trang, Tìm tính năng, hàng lệnh nhanh ribbon thu gọn.

## Nhóm 2 (đơn giản đến trung bình)
11. Nút riêng "Lưu thành mẫu…" trong backstage; hộp Lưu thành chung chọn kiểu mẫu thì sang thư mục mẫu.
12. Mẫu BHXH: B09-TS/B02-TS in trang gần trắng (vùng in / không in trang trống).
13. Dấu trang PDF theo tên trang tính: tắt mặc định "Xuất dấu trang" cho Sheets.
14. Khoảng cách chân trang mặc định 0,25 cm khi bật "Hiện chân trang" (svx hdft.cxx).
15. Nút "Đầu trang và chân trang" mờ ở bảng tính mới; nút Số trang lên sau nó; nút Số trang trong thẻ In của Xem trước khi in; "Xuất PDF" thẳng nhớ lựa chọn "In số trang".
16. Tự sửa: Enter ở dòng trống sau Ctrl+Z tạo lại danh sách; Alt+Shift+F10 trên macOS (Option+Shift+F10) kiểm trên Mac thật.
17. macOS: thanh tiêu đề tràn nội dung (`hst-macos-fullsize-titlebar.patch`).
18. Windows: hộp "Chèn trang"/"Lựa chọn mẫu" không nhận đầu vào từ tự động hóa (lỗi thật hay do công cụ); kiểm .otp.

## Để 1.0.7 (nhóm 3)
19 Ký số Authenticode (SIGN-01); 20 quy tắc $(hst_ext_OXT) phụ thuộc templates/ (hst-version.patch); 22 ribbon ≤ 50 ms / Start Center resize 16 ms; 23 xlsx hiện cửa sổ sớm + giai đoạn "đang tính lại" vào chẩn đoán treo; 24 lọc NFC/NFD + câu hỏi "Phạm vi không chứa phần đầu cột"; 30 hành vi gây Kaspersky PDM; (21 bản sửa in chậm: vào 1.0.6).

## Nhóm 4 (chưa xếp)
25 Start Center tìm tệp trong ổ đĩa; 26 "Bố trí trang" bước 2–4, gộp/tách PDF; 27 dàn trang .docx có bảng/ảnh chậm; 28 tối ưu thêm xlsx; 29 làm ấm cache macOS Intel / dựng chéo.

## Kết quả sửa toàn màn hình macOS (06/12 00:46)
- Nhánh fix/macos-fullscreen-new-tab-1.0.6 @87b1df84, run 47528621137 đạt; probe macos-15/26 hết lỗi. CHỜ chủ dự án thử macOS 27 (dmg arm64 chưa ký). Báo cáo fullstack-261205-2045-macos-tabs-no-native-group.md.

## Việc người (không phải mã)
Gửi báo cáo phát hiện nhầm cho Kaspersky; phiên Mac kiểm stapler/spctl; đổi khóa VirusTotal và mật khẩu UltraViewer HST4; phản hồi người dùng (lọc cần file mẫu, file Excel 6 MB, tệp không mở được sau cảnh báo Kaspersky).

## Lỗi "+" treo khi toàn màn hình (macOS): dữ liệu từ trolyhds (05/12 20:22)
- HST Office 1.0.4 (10000), macOS 27.2.1, MacBook chủ dự án. Chỉ treo khi toàn màn hình.
- Luồng chính không kẹt (nằm trong vòng lặp sự kiện, CPU 0–7 %). Hàng đợi NSCGSDisableUpdates kẹt: SLSReenableUpdateToken → CGSUpdateManager::enable_updates_common → semaphore_timedwait: tắt cập nhật màn hình rồi chờ WindowServer cho bật lại mãi không được. Có sự kiện chuyển Space (spacesNotificationHandler); cửa sổ mới 1152×724 tạo ở chế độ thường trong khi cửa sổ cũ toàn màn hình.
- Dữ liệu: /data/hst-mac-notify/from-mac/hst-office-fullscreen-newtab-hang-261205/ (README, sample-1/2, windows, ps).
- Hướng sửa: vcl/osx (tạo frame mới khi đang toàn màn hình, NSDisableScreenUpdates/EnableScreenUpdates, ShowFullScreen), đường "+" của thanh thẻ HST; thử NSWindowCollectionBehaviorFullScreenAuxiliary/Primary hoặc mở thành thẻ trong cùng cửa sổ toàn màn hình, không bọc bằng tắt cập nhật màn hình.

## Cập nhật tự động macOS 14:24 05/12: log báo swap OK nhưng /Applications vẫn 1.0.4 (chưa giải thích)
- Dữ liệu: /data/hst-mac-notify/from-mac/hst-office-macos-updater-261205/. Mã updater macOS không đổi 1.0.4→1.0.5; đích = bundle đang chạy (mac_app_location.update_target). Suy luận: đã thay một bản khác, không phải /Applications. Đang chờ dữ liệu thêm.
- Đề xuất (chờ chủ dự án): helper ghi đường dẫn đích và phiên bản trước/sau swap vào update.log.

## Lỗi toàn màn hình macOS: cập nhật 05/12 20:35
- Còn trên 1.0.5. Điều kiện đủ: cửa sổ có ≥ 2 thẻ (thêm bằng "+" ở cửa sổ thường) rồi bấm toàn màn hình → treo. Luồng chính rảnh, CPU 0 %, lần này không có NSCGSDisableUpdates kẹt. Dữ liệu v105/. Nghi xung đột thanh thẻ HST ↔ NSWindow tabbing (chưa chứng minh).
- ĐÃ RÕ (trolyhds 05/12 20:40): lúc 14:24 bản đang chạy là bản thử của phiên Mac trong scratchpad (/private/tmp/.../m105-47111340345/app/HST Office.app), bộ cập nhật thay đúng bản đó. KHÔNG phải lỗi. Còn đề xuất nhỏ (chờ chủ dự án): update.log ghi đường dẫn đích.
- QUYẾT (05/12): hướng B (bỏ nhóm tab NSWindow native, tabbingMode = Disallowed, mỗi thẻ một Space khi toàn màn hình), đưa vào 1.0.6. Nhánh fix/macos-fullscreen-new-tab-1.0.6. Thêm: probe toàn màn hình vào cổng phát hành macOS; mọi mục "hẹn sửa ở bản sau" phải có mục trong kế hoạch bản đó.

## Quyết định 05/12 tối (khi gộp rc 1.0.6)
- Đổi Sheets "Theo dõi thay đổi" → "Ghi lại thay đổi" và menu Xem Writer "Hiện thay đổi được theo dõi" → "Hiện thay đổi" (giữ từ khóa cũ trong Tìm tính năng). Lối tắt Linux "Công thức mới" giữ nguyên.
- VM103 đã xóa: không build Linux nội bộ; MSI trên HST, Linux/macOS trên GitHub Actions. Dọn D: HST5 trước lượt build chung.

## Quyết định 05/12 tối (nhóm Tự sửa/Draw/Mac)
- Mục 17 (thanh tiêu đề macOS) VÀO 1.0.6: giao SAU khi nhánh fix/macos-fullscreen-new-tab-1.0.6 xong, làm chồng lên nhánh đó (thiết kế 6 bước trong báo cáo fullstack-261205-2040-106-autocorrect-draw-mac.md).
- "i." (dấu chấm) cũng sửa trong 1.0.6.
- Chấp nhận cách sửa nhãn "Trang mới" qua CommandInfoProvider; ghi "fn+Option+Shift+F10" vào trợ giúp phím tắt.

## Quyết định 05/12 tối (nhóm mẫu/BHXH)
- B02-TS giữ "vừa 1 trang chiều ngang"; B01-TS áp cùng cách trong 1.0.6.
- Sửa lõi Calc: trang chỉ có nội dung trong hàng/cột ẩn không in (như Excel), VÀO 1.0.6.
- QUYẾT LẠI (05/12 21:40): thanh tiêu đề Start Center macOS LÀM LUÔN trong 1.0.6 (không chuyển 1.0.7). Nhánh feat/106-macos-start-center-titlebar chồng trên fix/macos-fullscreen-new-tab-1.0.6.
- B01-TS + lõi Calc (không in trang chỉ có nội dung ẩn) đã đẩy: feat/106-templates-backstage f80b4868.
- Quyết định 05/12 21:54: KHÔNG ghi thêm đường dẫn bản bị thay vào update.log.

## Quyết định 05/12 22:31: phát hành theo đợt ("cái nào xong trước phát hành trước")
- Windows + Linux phát hành trước, không chờ macOS. Trong macOS, bản nào xong trước (arm64) lên trước, Intel sau.
- Nếu bản sửa toàn màn hình đạt mà thanh tiêu đề Start Center chưa đạt: bản macOS phát hành KHÔNG kèm thanh tiêu đề.
- Điều kiện trước khi đưa mỗi đợt: không còn mục HỎNG nghiêm trọng khi kiểm máy thật/test C++; bản macOS cần chủ dự án thử tay lỗi toàn màn hình.
- "Điểm mới" 1.0.6: chỉ đổi trạng thái khi đủ mọi hệ điều hành (như 1.0.5). Không nhận thêm việc mới vào 1.0.6.
- Quyết định 05/12 23:45: sửa workflow Quality đỏ TRONG 1.0.6 (ngoại lệ cho quy tắc không nhận thêm việc). Nhánh fix/106-quality; tách tệp quá dài để 1.0.7.

## Việc 1.0.7: tách các tệp quá 199 dòng (trần cố định đặt ở nhánh fix/106-quality)
- 9 tệp tiện ích (trần trong `scripts/extension_exceptions.py` LINE_CEILINGS): `dialog_on_screen.py` 296, `dialogs.py` 249, `dispatch.py` 211, `excel_addin_calls_job.py` 205, `number_words.py` 201, `startup_prompts.py` 238, `version_capture.py` 219, `version_store.py` 202, `wizard_nd30.py` 245 (thư mục `extensions/hst-vietnamese-tools/python/hst_office/`).
- 2 tệp script (trần trong `scripts/check-authored-lines.py` CEILINGS): `scripts/patches/ribbon_v3_tree_check.py` 203, `scripts/templates/official.py` 308.
- Tách xong tệp nào thì xóa trần của tệp đó (test `test_ceilings_match_the_sources_still_to_split` / `test_the_frozen_files_exist_and_are_over_the_limit` báo đỏ khi tệp đã vừa giới hạn mà trần còn).

## Kết quả kiểm HST3 (06/12 00:00): plans/reports/tester-261205-2230-106-hst3.md
- HỎNG, đang sửa: (1) hộp Đầu trang và chân trang tự bật chân trang; (2) Xem trước ngắt trang lệch bản in.
- (3) B01-TS cũ trong MSI do build tăng dần không đóng lại .oxt → bản rc: xóa .oxt trong slot (hoặc build sạch) rồi kiểm băm mẫu.
- Còn kiểm trên rc: số trong thông báo xlsx (cần tệp tính lại > 3 s); nhóm Ký hiệu thẻ Chèn của Writer chỉ có biểu tượng (so với 1.0.5); theo dõi 1 lần thoát đột ngột khi đóng tài liệu qua UNO và 2 lần treo 32–47 s khi mở xlsx rất nặng.
- 06/12 00:58: thanh tiêu đề Start Center macOS (feat/106-macos-start-center-titlebar, run 47543210040) probe 15/15 trên macOS 15/26; probe thẻ toàn màn hình không hồi quy. Chủ dự án thử MỘT dmg này trên macOS 27.
- 06/12 01:16: chủ dự án DUYỆT mở pull request NHÁP rc/1.0.6 -> main khi rc sẵn sàng (để Quality chạy trên GitHub; không gộp). fix/106-quality đã gộp vào tmp/trial-106.
- 06/12 01:2x: HST3 kiểm lại build 97b27956 đạt 7/7 (tester-261206-0050-106-hst3-recheck.md). Tạo rc/1.0.6 từ tmp/trial-106, mở PR nháp. Còn chờ: CppUnit lượt build đầy đủ, chủ dự án thử macOS 27.
- 06/12 (sau 01:24): chủ dự án thử Mac đạt (toàn màn hình + mọi thứ ok), lệnh "bắt đầu phát hành". Mặc định thẻ/cửa sổ riêng: GIỮ NGUYÊN ở 1.0.6, làm ở 1.0.7.
- 06/12 01:36: PR #5 gộp vào main @75d08e61 (1.0.6). Build phát hành mode=full: Linux 47554628004, Windows 47554638176, macOS 47554647936; Quality main 47554626381; CppUnit 47553194306. Công khai CHỈ sau khi test C++ không lỗi nghiêm trọng. Chờ build: tạo release nháp (release.yml draft), đối chiếu SHA256 + 33 mẫu bhxh, rồi publish + website + feed (docs/RELEASE_CHECKLIST.md).
- 06/12 02:05 (thay quyết định phát hành theo đợt): PHÁT HÀNH MỘT LẦN đủ Windows+Linux+macOS (arm64+Intel); báo cập nhật khi đủ ba hệ; KHÔNG quét VirusTotal; câu trang chủ đã duyệt; Điểm mới đổi "Bản hiện hành" khi đăng. Điều kiện test C++ không lỗi nghiêm trọng vẫn giữ.
- 06/12 04:1x: CppUnit 47553194306 calc-pdf: hidden_content 5/5, filter_pdf 24/24, sc_pdf_export 21/22. testTdf120190 hỏng trên CI; KHÔNG tái hiện trên Windows HST3 (giống hệt 1.0.5, 48 PDF; tester-261206-0352-106-multiline-pdf.md); 1.0.5 cùng patch từng đạt trên vm103 -> nghi môi trường CI, không chặn. VIỆC: kiểm lại cùng ca trên gói Linux 1.0.6 khi build xong. 1.0.7: hàng không tự cao sau Công thức->Giá trị (có từ 1.0.5).
- 06/12 04:47: gói Linux phát hành (run 47554628004) ĐẠT cả 5 mục, testTdf120190 không tái hiện (tester-261206-0415-106-linux-release.md); tệp ở /data/hst-release/1.0.6/check-linux/ci-signed/.
- 06/12 05:37: MSI phát hành đạt (tester-261206-0500-106-windows-release.md); cài đè 1.0.5->1.0.6 CHƯA thử, đã hỏi chủ dự án (HST3). macOS x86_64 và CppUnit writer, vcl-sfx2-sd đang chạy.
- 06/12 06:00: test C++ ĐÓNG: các test đỏ còn lại (Calc 1, Writer 2, Impress 1) không phải lỗi 1.0.6; kiểm tay HST3 tự sửa i)/i. ĐẠT (1.0.5 ra I), II)). Còn: build macOS x86_64 + ký; cài đè 1.0.5->1.0.6 (chờ chủ dự án). 1.0.7: sửa điều kiện tiên quyết 2 test La Mã, testTdf126605, testTdf120190 trên CI.
- 06/12 09:0x: chủ dự án "Đồng ý" dừng tải artifact Mac (đối chiếu: SHA dmg trong log job sign = release; win/linux = artifact) và "Phát hành luôn" (bỏ thử cài đè 1.0.5->1.0.6).
- 06/12 ~09:30: CÔNG KHAI release v1.0.6 (tag @75d08e61); BHXH 33/33 msi/deb/rpm/2 dmg. Nhánh web @18c179af, đã giao remote-c4 (release-261206-0930-106-for-remote-c4.md). Còn: remote đăng web -> kiểm HEAD -> sinh/ký/đăng manifest -> gộp nhánh web.

## Phát hành 1.0.6 XONG (06/12 ~09:05)
- Release v1.0.6 công khai 08:55 (tag @75d08e61); remote-c4 đăng web 08:57 (kèm 2 ảnh og thiếu trong bảng giao) và manifest 08:59; kiểm 9/9 theo UA đạt; main @b0157019 (gộp website/release-1.0.6).
- KHÔNG thử: cài đè 1.0.5->1.0.6 trên Windows thật (chủ dự án: "Phát hành luôn"); Linux trên máy thật (chỉ container).
- Gỡ lui: web /root/backup-office-release-106-261206/, manifest /root/backup-office-release-106-upd-261206/ (máy web).
- 1.0.7 thêm: mặc định thẻ/cửa sổ riêng; hàng không tự cao sau Công thức->Giá trị; 3 test C++ đỏ do môi trường/hành vi HST; hai nút "Lề" ở Xem trước khi in; nhãn UNO "Hiện"; bảng tệp web phải gồm ảnh og; đối chiếu bản nháp bằng SHA trong log, không tải artifact.
- 06/12 10:54: kiểm nâng cấp thật trên HST3 ĐẠT (tester-261206-0952-106-upgrade-hst.md): 1.0.5->1.0.6 giữ dữ liệu/tùy chỉnh/mẫu, in 30 trang A4 66,1s->13,3s, mọi mục sửa đạt; UAC chặn bước cuối "Cập nhật ngay" từ xa (cần người bấm Có; chưa kiểm), UAC chờ ~2 phút khiến luồng chính chặn; cache bộ cài 256MB còn sau cài tay. HST3 đang chạy 1.0.6.

## Việc 1.0.7: liên kết và lấy dữ liệu giữa các tệp bảng tính (chủ dự án hỏi 06/12 18:11)
- Chủ dự án hỏi HST Sheets đã liên kết/lấy dữ liệu từ tệp khác (như tham chiếu giữa các sheet) chưa. Chưa kiểm trên bản chạy; mới đọc mã/tài liệu trên origin/main.
- Lõi Calc có sẵn tham chiếu ngoài (công thức trỏ sang tệp khác, hộp Sửa liên kết `.uno:EditLinks`, chèn dữ liệu ngoài `.uno:InsertExternalDataSource`).
- Bảng đối chiếu ribbon (data/ribbon/office-parity.json) ghi "Edit Links" (Sửa liên kết) trạng thái `missing`, trong khi patch hst-ribbon-parity-calc.patch có thêm nút `.uno:EditLinks`: cần kiểm trên bản cài xem nút có hiện ở thẻ Dữ liệu không và bảng đối chiếu có lỗi thời không.
- Cần làm: (1) trên bản 1.0.6 thử thực: gõ ='tệp.xlsx'#$Sheet1.A1 và dạng Excel [tệp.xlsx]Sheet1!A1 (mở xlsx có liên kết ngoài), đổi tên/di chuyển tệp nguồn, cập nhật liên kết, lưu/mở lại ở xlsx và ods; (2) so với Excel: Dữ liệu ▸ Truy vấn và Kết nối, Sửa liên kết, cảnh báo bảo mật "cập nhật liên kết" khi mở; (3) thêm nút/nhãn tiếng Việt còn thiếu, và tên lệnh dễ tìm ở Alt+Q ("Liên kết ngoài", "Sửa liên kết"); (4) test tự động.
