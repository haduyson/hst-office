# Bản build thử 1.0.5 (rc/1.0.5-test) và kiểm trên HST5, 02/12/2026

## Kết quả chính

Nhánh tích hợp `rc/1.0.5-test` đã dựng xong, build Windows thành công, và bản MSI đã cài đè lên 1.0.4 trên HST5 (hiện 1.0.5.100). Phần lớn các mục kiểm trên máy (a–n) chưa được thực hiện, vì phiên console dùng chung không cho gửi phím đáng tin cậy. Mục d chỉ thử được một lần và không đưa ra kết luận. Không có lỗi mới nào được phát hiện trong log của lần khởi động 1.0.5.

## Tích hợp

| Bước | Kết quả |
|---|---|
| Nhánh gộp (thứ tự) | light-default, vbhc-options, formula-click-getshapetype, hang-diagnostics, save-as-template, inline-picture-enter, paste-keep-source-look, mathtype-new-equation, sau đó bổ sung sheets-parity (chỉ thị 15:14) |
| Đẩy lên origin trước khi gộp | `feat/hang-diagnostics-1.0.5`, `feat/vbhc-options-1.0.5` (trước đó chỉ có cục bộ) |
| Xung đột | Chỉ `patches/libreoffice/series` (mỗi nhánh thêm dòng cuối). Giữ cả hai bên theo thứ tự gộp, không trùng dòng. |
| Lỗi ngữ cảnh patch | `hst-writer-paste-keep-source-look.patch` không áp được ở fuzz 0 sau patch inline-picture (hai patch cùng chèn dòng vào `sw/Module_sw.mk`). Đã tạo lại hunk bằng `diff -u` (commit `7cca9f10`). Không đổi nội dung. |
| Nhãn phiên bản | Chỉ trên nhánh tích hợp: VERSION `1.0.5`, release `1.0.5-beta.1` (build số 100) (commit `74dc38ef`). `main` không đổi. |
| Head nhánh | `124f1d90` (đã đẩy lên origin, build chạy đúng commit này) |
| Chuỗi patch, fuzz 0 | 593 mục áp được trên cây LibreOffice 26.8.3.1 (gồm tệp dictionaries, help, translations). 1 mục bỏ qua: `hst-windows-csp-token-keys.patch` chạm tệp tầng tarball `external/`, đã có sẵn trên main và không đổi. Chưa kiểm được lớp này. |
| gla11y và ribbon | Đạt. 0 lỗi nghiêm trọng ở 7 module; bố cục ribbon 0 vấn đề; icon 24 px đạt; parity 0 vấn đề. |
| Dự án đầy đủ bộ unit | rc: 3446 chạy, 2 lỗi, 20 bỏ qua. main: 3385 chạy, cùng 2 lỗi. Hai lỗi có sẵn trên main, không do gộp: `test_glyphs_match_their_colibre_neighbours` (thiếu cây `/data/hst-upstream/libreoffice-26.8.3.1-pristine`) và `test_the_hold_refuses_termination` (lỗi `assertRaises` trong bộ đầy đủ). |

## Build

- Job `q261202-151835-8fd5`, ref `rc_1.0.5-test@124f1d909d`, chạy trên HST4 (D:\hst-build), trạng thái done, rc=0, log 61 dòng không có cảnh báo.
- MSI `HSTOffice_1.0.5-beta.1_Win_x86-64_en-US_vi.msi`, 255 MB, SHA256 `af4ad5de2686a1c766ce77a5985fd9f8d716103315429b514c057e403bda7866`, khớp `SHA256SUMS` và khớp bản đã chép lên HST5.

## Kiểm trên HST5

- Khóa console: giữ từ 16:30 bằng `tester-rc105`, đã nhả. HST5 bị `fullstack-developer ribbon-stable-tab-switch` (14:57) và `fullstack-start-center-scene` (16:01) giữ trước đó. Đã chờ theo quy tắc.
- Tệp `KEEP-FOR-OWNER-DEMO.txt`: không có trên HST5 và HST3 khi kiểm (trước mỗi lần cài).
- HST3: không dùng. Máy trống khóa lúc 16:30 nhưng chỉ là phương án dự phòng.
- Cài: `msiexec /i ... /qn` đè lên 1.0.4.10000, mã thoát 0. Sau cài: `HST Office 1.0.5`, `DisplayVersion 1.0.5.100`. Log khởi động có `session: start 1.0.5-beta.1 build 100`.
- Không có tiến trình soffice còn lại sau thử nghiệm. Ảnh chụp lưu tại `/home/office/plans/reports/assets/rc-105-test-261202/hst5-after-ctrl-s-case-d.png`.

| Mục | Kết luận | Ghi chú |
|---|---|---|
| a. Giao diện Sáng sau cập nhật | Chưa kiểm | Chưa mở giao diện. |
| b. Văn bản hành chính (công tắc số trang, đường kẻ mm/cm, Enter, Thẩm quyền, Kính gửi) | Chưa kiểm | |
| c. formula_click, không còn getShapeType | Chưa kiểm | Log hiện chỉ có lần khởi động 1.0.5, không có thao tác nhấp đúp. Các lỗi getShapeType ở log là của 1.0.4 (23/11). |
| d. #66 mở xlsx tự tham chiếu, Ctrl+S | Không kết luận | Tệp `cyc66.xlsx` tạo theo báo cáo debugger (ô `=CC`, tên `A0=CC*1`, `CC=Sheet1!$B$1+CC`). Thử một lần: soffice không được focus, phím Ctrl+S và Enter có thể đã gửi vào Chrome đang mở trong phiên console. Ảnh cho thấy trang pairing của Claude Code, chưa thao tác. Không lặp lại thử nghiệm. |
| e. Chẩn đoán treo | Chưa kiểm | `hangtest.py` có sẵn ở `/data/hst-agents/fullstack-hang-diag/`. |
| f. Lưu mẫu và trang Mới | Chưa kiểm | |
| g. Ảnh trong Writer | Chưa kiểm | Ảnh `/home/img/hinhtoanhoc.jpg` có sẵn. |
| h. Dán giữ phông nguồn | Chưa kiểm | |
| i. MathType | Chưa kiểm | |
| j. DOCTIEN và VND, không có chữ "chẵn"/"xu" | Chưa kiểm | Nhánh sheets-parity đã gộp. |
| k. Định dạng ngày DDD/DDDD/MMM/MMMM | Chưa kiểm | |
| l. Nhấp đúp nút điền xuống | Chưa kiểm | |
| m. Xuất PDF theo trang tính đang chọn | Chưa kiểm | |
| n. Trộn thư tên thứ/tháng | Chưa kiểm | |

## Lỗi mới

Không có lỗi mới được xác nhận. Lỗi duy nhất phát sinh trong quá trình làm việc là lỗi ngữ cảnh patch paste đã sửa ở trên, và nó chỉ xuất hiện khi chạy chuỗi tích hợp.

## Trạng thái cuối trên HST5

- Bản rc 1.0.5-beta.1 (build 100) đang được cài, giữ nguyên theo mặc định để tác tử khác có thể thử tiếp.
- Khóa console đã nhả.
- Tệp tạm đã xóa: `case-d`, `case-d.ps1`. Còn lại `C:\hst-test\rc105\cyc66.xlsx` (không xóa được vì tệp đang bị giữ), `C:\hst-test\rc105\HSTOffice_...msi` và `install.log`.
- Trên máy dev: đã xóa worktree tạm `/home/wt/rc-105-base` và bản sao LibreOffice trong scratchpad. Worktree tích hợp `/home/wt/rc-105-test` còn lại để dùng lại.

## Câu hỏi còn mở

1. Có muốn chạy tiếp a–i và j–n trong phiên console không? Cần cách gửi phím đáng tin cậy, vì phiên HST5 dùng chung với Chrome và các tác tử khác. Nếu chủ dự án muốn xem trực tiếp, nên dùng UltraViewer theo quy tắc giữ máy.
2. Nhánh sheets-parity có commit mới sau `54d81c5e` không? Tại thời điểm build, origin vẫn là `54d81c5e`. Cần `git fetch` trước khi build lại.
3. Lớp patch `external/` (`hst-windows-csp-token-keys.patch`) chưa kiểm ở fuzz 0 trên tarball xmlsec. Patch này không đổi so với main.
4. Có cần dựng lại bản rc sau khi sheets-parity có commit mới, hay chấp nhận bản build hiện tại cho lượt này?
5. Có cần chạy HST3 cho mục a không? Máy hiện trống khóa và không có tệp giữ máy.
6. Tiến trình `build-queue.sh wait` do tôi khởi động ban đầu (nohup) đã kết thúc khi job xong. Tôi không kill được bất kỳ tiến trình nào do quyền bị từ chối, nên các tiến trình wait khác còn chạy trên máy là của tác tử khác, không thuộc phần việc này.
7. Hai nhánh mới đẩy lên origin: `feat/hang-diagnostics-1.0.5` và `feat/vbhc-options-1.0.5`. Nên giữ hay xóa?

## Cập nhật 19:40: gộp sheets-parity mới, build lại, kiểm UNO chưa chạy được

- Nhánh sheets-parity có ba commit mới (`ecf6c317`): VND theo DOCTIEN, "Xuất PDF" xuất trang tính đang chọn, tên thứ/tháng trong trộn thư. Đã gộp vào `rc/1.0.5-test` (merge `1021cc24`, đã đẩy origin, nhãn vẫn 1.0.5-beta.1).
- Chuỗi patch fuzz 0 trên head mới: 594 mục áp được, 1 mục `external/` bỏ qua như trước.
- Build Windows `q261202-163742-8236` ở `1021cc24`: done, rc=0, log không có cảnh báo. MSI `HSTOffice_1.0.5-beta.1_Win_x86-64_en-US_vi.msi` SHA256 `89ce01962cd16522446a0f74d1b9c1ccf926e9985d036654779d49e3f27888c6` (chạy trên HST3 slot).
- HST5 đang chạy bản rc `124f1d90` (1.0.5.100), chưa cài bản mới.

### Kiểm UNO (theo chỉ thị 16:37): chưa chạy được

- Đã chuẩn bị `rc105-uno-checks.py` (client UNO chạy bằng `C:\Program Files\HSTOffice\program\python.exe`, soffice trên profile riêng, `--accept` chỉ 127.0.0.1, ghi `out\results.json` và ảnh). Script kiểm: f (mẫu .dotx trong thư mục mẫu và danh sách DocumentTemplates), g (ảnh trong dòng, Enter sau ảnh qua `.uno:InsertPara`, ảnh thứ hai, lưu và mở lại .docx), h (dán giữ phông Courier New 16), d (#66: storeToURL xlsx và `.uno:Save`), j/k (DOCTIEN/VND, DDD/DDDD/MMM/MMMM, lưu và mở lại), m (xuất PDF toàn bộ sổ và trang tính chọn). Script chưa được chạy trên máy nào, nên chưa có kết quả.
- Lần chạy thử đầu lúc 17:05 không thực thi (lệnh bị cắt khi chờ khóa; không có `steps.log` nào được tạo).
- HST5: từ 16:37 đến 19:37 có lúc giữ tệp `KEEP-FOR-OWNER-DEMO.txt` (không cài, không dừng gì), và liên tục bị khóa bởi các tác tử khác (`fullstack-ribbon-stable-tab-switch` 17:05, `fullstack-stockhistory` 18:10). Chờ 150 phút không có khoảng trống, nên không chạy.
- HST3: khóa `fullstack-backstage-print-clipped` từ 16:34, quá 2 giờ tại 19:38. Đây là khóa của tác tử khác, không phải của tôi, nên không gỡ.
- Hệ quả: các mục f, g, h, d, e, i, j, k, l, m, n chưa có kết luận. Không ghi Đạt cho mục nào trong lượt này.
- Dọn: không có khóa console của tôi đang giữ. Trên HST5 còn thư mục `C:\hst-test\rc105` chứa MSI cũ, `install.log`, `cyc66.xlsx` (đã bỏ qua theo chỉ thị), `rc105-uno-checks.py`, `shot.ps1`, `hinhtoanhoc.jpg`. Các tệp này được đưa lên trước khi kiểm tra tệp giữ máy; không có thao tác cài đặt hay dừng tiến trình nào.
- Tiến trình soffice.bin trên HST5 (PID 32708 từ 16:34, và các PID từ 19:36) không phải của tôi; không chạm.

### Mục cần người xem

- Start Center/Mới và hộp Tùy chọn PDF (mục f, m): cần người xem ảnh sau khi chạy.
- Nhấp đúp nút điền xuống (mục l) và nút Xuất PDF trên ribbon (mục m): chỉ kiểm được bằng thao tác giao diện, không qua UNO.

### Bước tiếp theo đề xuất

1. Khi HST5 hoặc HST3 trống khóa và không có tệp giữ máy: giữ khóa, cài MSI `89ce0196...` đè lên, chạy `rc105-uno-checks.py` qua `remote.py hst5 ui "...python.exe C:\hst-test\rc105\rc105-uno-checks.py" --timeout 1500` (chạy nền, không để lệnh cắt giữa chừng), rồi đọc `out\results.json`.
2. Sau đó chạy e (treo, dùng `hangtest.py` đã có ở `/data/hst-agents/fullstack-hang-diag/`) và i (MathType: chưa xác nhận có cài trên HST5; kiểm bằng registry trước khi kết luận).

## Cập nhật 20:35: HST3 đã cài bản 89ce0196..., chạy UNO không thành công

- Khóa HST3: lấy lúc 20:10 khi tác tử `fullstack-hst-pdf-images-pages` đã nhả. Đã nhả lúc cuối lượt; chỉ xóa khóa của chính tôi (`tester-rc105-uno`).
- Cài: SHA256 MSI khớp `89ce01962cd16522446a0f74d1b9c1ccf926e9985d036654779d49e3f27888c6`; `msiexec /i` đè lên 1.0.4.10000, mã thoát 0. Sau cài: HST Office 1.0.5 (1.0.5.100). Log cài `C:\hst-test\rc105\install-hst3.log`.
- Chạy `rc105-uno-checks.py` (UI qua `remote.py ui`, sau đó headless qua SSH): không chạy được bước nào. Hai lần đều hỏng khi lấy `com.sun.star.frame.Desktop`: `Binary URP bridge disposed during call`. Lần đầu (UI) có một lỗi sập trong Windows log: `soffice.bin` 1.0.5.100, mã `0xc0000409`, module `ucrtbase.dll`, lúc 20:13:51. Lần sau không có sự kiện sập mới, nhưng vẫn không giữ được phiên UNO.
- Đối chứng: `soffice --headless --convert-to pdf` trên cùng bản cài và cùng profile mới thoát mã 0. Nên bản cài khởi động được; vấn đề chỉ xuất hiện khi soffice chạy với `--accept` và kết nối UNO. Chưa rõ nguyên nhân (chưa biết có phải do script hay do bản rc). Cần điều tra thêm trước khi kết luận.
- Hệ quả: không có kết quả nào cho các mục f, g, h, d, j–n, m. Không ghi Đạt/Không đạt cho các mục này trong lượt này.
- Dọn: đã xóa các tệp probe của tôi trên HST3. Đã dừng hai tiến trình soffice do tôi khởi động (PID 28844 và 25900, dòng lệnh có `rc105\profile`). Bản rc 1.0.5-beta.1 còn cài trên HST3 theo mặc định. Thư mục `C:\hst-test\rc105` còn MSI, log cài, `rc105-uno-checks.py`, `shot.ps1`, `hinhtoanhoc.jpg`, `cyc66.xlsx` (fixture tự tạo, không phải tệp bị giữ trên HST5), thư mục `profile` và `out`.
- HST5: vẫn có tệp giữ máy hoặc bị tác tử khác giữ khóa; chưa chạm.

Việc tiếp theo đề xuất: (1) điều tra vì sao soffice 1.0.5 sập khi `--accept` (so sánh với 1.0.4 chính thức trên cùng máy, lấy Windows Error Reporting và log hst-office.log đầy đủ); (2) sau khi có cách khởi động UNO ổn định, chạy lại `rc105-uno-checks.py`.

## Cập nhật 21:25: kiểm UNO trên HST5 (bản rc 1.0.5.100 build 1021cc24, sha 89ce0196...)

Máy: HST5, khóa console `tester-rc105-uno` lấy 20:57:38 và nhả khi kết thúc (chỉ xóa khóa của mình). Cài 89ce0196 đè lên bản cũ bằng `msiexec /i` (lần đầu mã 3010 vì soffice.bin của HST Office đang giữ tệp; đã dừng đúng tiến trình đó và cài lại, mã 0). Cửa sổ khóa HST3 của tác tử rà chữ lệch (20:56–21:15) không trùng với lượt của tôi: lượt trên HST3 đã xong trước 20:56; lượt trên HST5 không bị ảnh hưởng.

Nguyên nhân lỗi `--accept` đã được sửa trong script (bỏ URE_BOOTSTRAP, môi trường Popen đã xóa, cổng 2091). Kết quả: office chạy ổn định qua UNO.

Bằng chứng: `plans/reports/assets/rc-105-test-261202/hst5-uno-run3-results.json`, `hst5-uno-g-results.json`. Ảnh chụp màn hình của lượt UNO KHÔNG dùng được: cả 5 ảnh đều chụp cửa sổ Chrome (pairing "Claude Code wants to connect") đang nằm trên cùng, không thấy cửa sổ HST. Đã xóa các ảnh đó khỏi assets; ảnh cũ `hst5-after-ctrl-s-case-d.png` (16:36) cũng không phải bằng chứng.

| Mục | Kết luận | Bằng chứng / ghi chú |
|---|---|---|
| f. Mẫu lưu vào thư mục mẫu | Đạt một phần | Tệp `rc105-mau-thu.dotx` (5074 byte) lưu vào thư mục mẫu của profile, có `template.main+xml`. Kiểm tra qua DocumentTemplates lỗi (API không đúng), nên chưa xác nhận danh sách Mới/Start Center. Cần người xem: mở trang Mới ở Writer/Sheets/Slides và xem mẫu vừa lưu có hiện không. |
| g. Ảnh trong Writer, Enter, ảnh thứ hai, .docx | Chưa kết luận, cần người xem | Tài liệu mới: hai ảnh đều neo AS_CHARACTER (trong dòng), ảnh đầu vẫn đứng đầu, kích thước 566×566 (1/100 mm). Nhưng danh sách đoạn là ["chu sau anh", ""]: không có đoạn riêng cho ảnh đầu, nên `.uno:InsertPara` khi đã chọn ảnh có thể không giống phím Enter. Không xác nhận được "Enter xuống dòng sau ảnh" bằng UNO. Phần .docx chưa đọc được do lỗi đóng tài liệu (đã sửa script, chưa chạy lại được). |
| h. Dán giữ phông nguồn | Đạt | Dán vào tài liệu khác: "Chu nguon Courier 16" giữ Courier New, 16 pt (`hst5-uno-run3-results.json`). |
| d. #66 mở xlsx tự tham chiếu, lưu, Ctrl+S | Đạt (trên tệp tái hiện tự tạo) | Không sập: storeToURL xlsx và dispatch `.uno:Save` đều giữ tiến trình sống. Tệp lưu lại còn `definedName` A0 và CC. Chưa thử nhấn phím Ctrl+S thật (không có phím giả lập). |
| e. Chẩn đoán treo | Chưa kiểm | Không chạy trong lượt này. |
| i. MathType | Chưa kiểm | Chưa xác nhận MathType có trên HST5. |
| j. DOCTIEN và VND giống nhau, không "chẵn", không "xu" | Đạt | 1234000: cả hai "Một triệu hai trăm ba mươi bốn nghìn đồng"; 1000000: "Một triệu đồng"; 0: "Không đồng". Lưu xlsx mở lại vẫn giữ. |
| k. Định dạng ngày | Đạt | 07/12/2026: DDD "T2", DDDD "Thứ Hai", MMM "Thg12", MMMM "Tháng Mười Hai". Mở lại xlsx vẫn đúng. |
| l. Nhấp đúp nút điền xuống | Cần người xem | Thao tác chuột, không qua UNO. |
| m. Xuất PDF theo trang tính đang chọn | Đạt một phần | Toàn bộ sổ: 2 trang; chọn Selection trên trang tính thứ hai: 1 trang. Kiểm nội dung chữ không khả dụng (PDF nén). Hộp Tùy chọn PDF (Toàn bộ sổ/Trang tính đang chọn/Vùng chọn) và nhãn "Xuất PDF" trên ribbon: cần người xem. Xuất ảnh chưa kiểm. |
| n. Trộn thư Writer, tên thứ/tháng | Chưa kiểm | |

Không ghi "Đạt" cho f và g vì kiểm tra còn thiếu (danh sách mẫu và Enter sau ảnh).

Dọn: đã dừng hai soffice do tôi khởi động (PID 8564, 19868; dòng lệnh có profile rc105); đã xóa các tệp chạy thử trên HST5 (run-*.cmd/txt). Còn trên HST5 là `C:\hst-test\rc105` (MSI 89ce0196, `rc105-uno-checks.py` đã sửa, `hinhtoanhoc.jpg`, `cyc66.xlsx`, `profile`, `out`), và bản rc 1.0.5.100 (89ce0196) đang cài. HST3 còn bản rc 1.0.5-beta.1 (bản cài 89ce0196) và thư mục tương tự, không chạy nữa.

Câu hỏi mở:
1. Enter sau ảnh chọn (g): cần người xem thử thật hoặc có muốn kiểm bằng cách khác?
2. Danh sách Mới/Start Center (f): cần người xem ảnh chụp đúng cửa sổ HST.
3. Có muốn tôi chạy e (treo) và n (trộn thư) ở lượt sau?
4. Hộp Tùy chọn PDF và nhãn "Xuất PDF" (m): cần người xem.

## Cập nhật 2026-12-03 10:55: gộp nhánh mới, build f5c9, chạy lại trên HST3

Khóa: từ 2026-12-03 nay mọi lượt giao diện đi qua `tests/realwin/console_lock.py run hst3 tester-rc105 90m -- ...` (script từ nhánh chore/test-console-lock, worktree tạm /home/wt/console-lock-tmp, gỡ sau khi xong). Các lượt của tôi giữ khóa HST3 vào khoảng 09:36–09:40, 09:41, 10:09, 10:37; mỗi lượt đã nhả khi kết thúc. Lượt chờ khóa 10:34–10:37 là do tác tử `fullstack-start-center-scene` giữ; không ghi đè khóa nào khác.

### Bản build

- rc/1.0.5-test gộp đủ 7 nhánh yêu cầu (backstage-print-clipped, ribbon-stable-tab-switch, text-vertical-centering, hst-pdf-images-pages, sheets-developer-views, bootstrap-error-dialog, start-center-stack-vcenter); xung đột chỉ ở `patches/libreoffice/series`, giữ cả hai dòng, không trùng. Head `400e0ab3`, nhãn vẫn 1.0.5-beta.1.
- Chuỗi patch fuzz 0: 601 mục áp được; 2 mục `external/` bỏ qua (`hst-windows-csp-token-keys.patch` có sẵn trên main; `hst-pdf-pages-images.patch` mới, chạm `external/pdfium/Library_pdfium.mk`, cần build kiểm).
- Build `q261203-084459-5ea7` ở `400e0ab3`: done, rc=0, không cảnh báo. MSI SHA256 `f5c9d85d5e8e9c372dcca44a2782158b86e8105089c562620d2c1cec67b30fe9`.
- HST3 đã cài f5c9 đè lên 1.0.5.100 cũ (mã 0, phiên bản 1.0.5.100).

### Kết quả theo mục (bản f5c9, HST3)

| Mục | Kết luận | Ghi chú |
|---|---|---|
| h. Dán giữ phông nguồn | Đạt | "Chu nguon Courier 16" giữ Courier New 16 pt. |
| d. #66 xlsx tự tham chiếu | Đạt (trên tệp tái hiện tự tạo) | Không sập khi storeToURL xlsx và `.uno:Save`; tệp lưu còn `definedName` A0 và CC. Chưa nhấn phím Ctrl+S thật. |
| j. DOCTIEN/VND giống nhau, không "chẵn"/"xu" | Đạt | 1234000 → "Một triệu hai trăm ba mươi bốn nghìn đồng" (cả hai hàm); 1000000 → "Một triệu đồng"; 0 → "Không đồng". Lưu và mở lại vẫn giữ. |
| k. Định dạng ngày | Đạt | DDD "T2", DDDD "Thứ Hai", MMM "Thg12", MMMM "Tháng Mười Hai"; mở lại xlsx vẫn đúng. |
| m. PDF theo trang tính đang chọn | Đạt một phần | Toàn sổ 2 trang; chọn trang tính thứ hai 1 trang. Nội dung chữ không kiểm được (PDF nén). Hộp Tùy chọn PDF và nhãn "Xuất PDF" trên ribbon: cần người xem. |
| g. Ảnh trong Writer, Enter sau ảnh, ảnh thứ hai | Cần người xem, chưa kết luận | Chèn ảnh AS_CHARACTER (trong dòng) thành công, ảnh thứ hai cũng vậy. Phím SendKeys (Enter, gõ "chu sau anh") không đến tài liệu: đoạn văn chỉ có khung ảnh, không có chữ. Ảnh chụp `g-b-after-keys` cho thấy ảnh hiển thị như ô lưới, chưa rõ có phải hiển thị ảnh JPG lỗi hay chưa vẽ xong; cần người xem. Không ghi Đạt. |
| f. Mẫu lưu vào thư mục mẫu, hiện ở Mới | Đạt một phần, cần người xem | Tệp `rc105-mau-thu.dotx` (5075 byte) có content type mẫu đúng. Danh sách DocumentTemplates không liệt kê được qua API (đối tượng chỉ có XContent). Cần người xem trang Mới/Start Center. |
| e. Chẩn đoán treo | Chưa kiểm | Không chạy trong lượt này. |
| n. Trộn thư tên thứ/tháng | Chưa kiểm | Không chạy trong lượt này. |
| i. MathType | Không kiểm được | MathType không cài trên HST3 (kiểm registry và thư mục Program Files). |

Các mục a, b, c không thuộc phạm vi lượt này (đã kiểm bởi tác tử khác).

### Lỗi và lưu ý

- Kịch bản UNO có hai lỗi đóng tài liệu (`CloseVetoException` khi đóng tài liệu mẫu; đã thay bằng `safe_close`), và lỗi chèn ảnh với con trỏ view (đã đổi sang con trỏ tạo từ text). Đây là lỗi kịch bản, không phải bản build.
- Lượt chạy gần nhất kết thúc với mã 93 (tác vụ console kết thúc không có mã thoát) sau bước chụp; không có lỗi nào được ghi trong log. Cần chạy lại nếu cần kết quả đầy đủ.
- Ảnh PrintWindow: đã chụp từng cửa sổ HST (không chụp toàn màn hình), ví dụ `g-a-picture-selected/win2-...HST_Writer.png` là cửa sổ Writer thật.

### Dọn

Đã dừng hai tiến trình soffice do tôi khởi động trên HST3 (dòng lệnh có profile `rc105`). Tệp thử còn trên HST3 trong `C:\hst-test\rc105` (MSI f5c9 và 89ce0196, script, ảnh mẫu, cyc66.xlsx, thư mục out và profile). Không cài lại hay gỡ bản rc đang cài trên HST3.

### Việc còn lại

1. Người xem: ảnh g (ảnh có hiển thị đúng không; Enter sau ảnh chọn thật), mẫu trong trang Mới (f), hộp Tùy chọn PDF và nhãn "Xuất PDF" (m).
2. Chưa làm: e (treo, dùng macro thử đã có ở `/data/hst-agents/fullstack-hang-diag/hangtest.py`) và n (trộn thư).
3. Cần build kiểm patch `hst-pdf-pages-images.patch` (external/pdfium), vì chuỗi fuzz 0 không kiểm được lớp này.

## Cập nhật 2026-12-03 (e, n)

Bản kiểm: MSI f5c9d85d (build q261203-084459-5ea7, nhánh 400e0ab3), đã cài sẵn trên HST3 và khớp SHA256. Mọi lần chạy trên HST3 đều qua `console_lock.py run`. Không chạy trên HST5 ngoài việc đẩy file và kiểm máy (HST5 vẫn cài bản 89ce0196, không đổi).

### Khóa console

| Lượt | Khóa | Thời gian giữ |
|---|---|---|
| 1 (mục e và n, phần đầu) | `tester-rc105-en` trên HST3 | 11:37:30 đến khoảng 11:45:20 (khoảng 8 phút) |
| 2 (n, chạy lại) | `tester-rc105-en` trên HST3 | 11:47:16 đến khoảng 11:48:40 (khoảng 1,5 phút; chờ 1 phút vì tác tử ribbon đang giữ) |

Đã nhả khóa sau mỗi lượt. Khóa sau đó thuộc về tác tử khác, không chạm.

### Mục e (chẩn đoán treo): đạt bằng dữ liệu, cần người xem một bước

- Cách làm: `hangdrive.py` và `hangtest.py` của `fullstack-hang-diag` (bản sao có thêm một bước chụp cửa sổ trước khi tắt). Hai kiểu treo cố ý: SendMessage tới cửa sổ của tiến trình khác (`python.exe`) và khóa critical section trong chính tiến trình. Sau 85 giây thì tắt bằng taskkill, mở lại, rồi tạo bản xem trước bằng cùng hàm với hộp thoại. Không bấm Gửi, không gửi gì.
- Kết quả, cả hai kiểu: ghi đủ hai lần (15 giây và 60 giây); có trạng thái phiên, chuỗi chờ của luồng chính, ngăn xếp gốc, ngăn xếp Python, và `schema_errors=[]`. Kích thước phần `crash` là khoảng 3,4 KB (SendMessage) và 4,3 KB (khóa), dưới giới hạn 16 KiB. Bản xem trước không có đường dẫn (không có chuỗi kiểu `X:\` hay `/home/`), không có tên tài liệu vì không có tài liệu nào mở. Tiến trình khác chỉ ghi tên `.exe` (`python.exe`).
- Ảnh: `plans/reports/assets/rc-105-test-261202/e-out-e-sendmessage-win-01-SALSUBFRAME.png` (hộp thoại hỏi có gửi báo lỗi, có dòng "Tài liệu và tên tệp của bạn không được gửi"), `e-out-e-sendmessage-win-02-SALFRAME.png` (Trang bắt đầu, không có mục gần đây). Hai ảnh của lượt khóa (`e-out-e-section-*`) có cùng kích thước và cùng nội dung.
- Cần người xem: nút "Xem nội dung sẽ gửi" của hộp thoại chưa được mở, vì mở nó là thao tác bấm trên giao diện và quy tắc chỉ cho phép bấm Gửi khi người dùng tự bấm. Người xem nên mở hộp thoại đó và xác nhận bản xem trước có đúng các mục trên.

### Mục n (trộn thư, tên thứ/tháng): đạt bằng UNO

- Kịch bản: thư kiểu Word có trường `\@ "dddd"`, `"ddd"`, `"MMMM"`, `"MMM"` trên cột Ngày sinh, merge qua `hst_office` (cùng đường với lệnh Trộn thư). Kết quả 3/3 đạt:
  - Người 1 (07/03/1985, thứ Năm): `Thứ: Thứ Năm | T5 | Tháng Ba | Thg3`
  - Người 2 (25/12/1990, thứ Ba): `Thứ: Thứ Ba | T3 | Tháng Mười Hai | Thg12`
  - Người 3 (01/01/2001, thứ Hai): `Thứ: Thứ Hai | T2 | Tháng Giêng | Thg1`
- Kỳ vọng khớp với dữ liệu vi-VN của Windows (đọc bằng PowerShell trên HST5, chỉ đọc): MonthNames, AbbreviatedMonthNames, DayNames và AbbreviatedDayNames cho cùng các chuỗi trên, trừ ký tự tiếng Việt hiển thị lỗi ở console.
- Hồi quy `tests/runtime/check-mail-merge-word.py` trên cùng bản cài: 20/20 đạt (nhập trường IF, công tắc `\#`, mở liên kết danh sách, trang theo người nhận, xuất PDF, lưu .docx và mở lại).
- Lần chạy đầu của kịch bản n bị lỗi kịch bản (thiếu docstring, và in tiếng Việt ra console cp1252). Đã sửa rồi chạy lại. Kết quả trên là của lần chạy lại.
- Chưa kiểm: ngày Chủ Nhật (`CN`, `Chủ Nhật`) vì bộ mẫu không có ngày nào rơi vào Chủ Nhật (đã có unit test). Chưa đối chiếu với Word thật vì máy thử không có Word, nên kỳ vọng dựa trên dữ liệu vi-VN của Windows và commit cc6e379e. Không có ảnh vì kiểm bằng UNO headless; hộp thoại Trộn thư trên giao diện chưa được kiểm.

### Dọn dẹp

- HST3 và HST5: đã xóa `C:\hst-test\rc105-f5c9` (scripts, admin image và MSI thử của lượt này). Trước khi xóa, kiểm tra không còn tiến trình soffice nào thuộc thư mục này trên HST5, và trên HST3 chỉ có hai tiến trình soffice không thuộc thư mục này (PID 21528, 26564) nên không chạm.
- Trên HST3 còn `C:\hst-test\rc105` (MSI f5c9, log cài, script cũ của lượt trước). Không xóa vì không thuộc lượt này.
- Worktree `/home/wt/console-lock-tmp` đã gỡ (sạch, không mất thay đổi).
- Tỉ lệ màn hình không đổi: lượt này không thao tác hiển thị.
- Không merge, không push, không đổi VERSION. Kịch bản n-date-names.py và bản sao hangdrive có bước chụp chỉ nằm trong scratchpad, chưa đưa vào repo.

### Câu hỏi mở

1. Người xem có mở "Xem nội dung sẽ gửi" của hộp thoại báo lỗi để xác nhận nội dung không có dữ liệu cá nhân không?
2. Có cần thêm mẫu ngày Chủ Nhật vào kịch bản n, hay chấp nhận unit test?
3. Tên tháng và thứ vi-VN đã đối chiếu với dữ liệu Windows, chưa đối chiếu với Word thật. Có cần kiểm trên máy có Word không?
4. Có đưa `n-date-names.py` và bước chụp của hangdrive vào `tests/runtime` không? Việc này cần quyết định riêng, không tự làm.

## Cập nhật 2026-12-03 (e, n bản repo)

Chạy lại hai kịch bản trong `tests/runtime` của nhánh `test/rc105-date-names-hang-1.0.5` (commit cuối `3fc82da4`, đã merge vào rc/1.0.5-test thành `be2fe228`) trên máy thử, cùng bản cài MSI f5c9d85d (đã kiểm SHA256). HST3 bị khóa liên tục bởi tác tử khác (ribbon-stable-tab-switch, fullstack-start-center-scene), lượt chờ 15 phút không lấy được khóa nên không chạy gì trên HST3. Lượt Windows được chạy trên HST5 (admin image giải nén từ MSI f5c9 vào thư mục thử, không đụng bản cài 1.0.5.100 của HST5).

### Kết quả từng kiểm tra (HST5, bản repo)

| Kiểm tra | Kết quả | Ghi chú |
|---|---|---|
| n: `check-mail-merge-date-names.py` | Đạt 3/3 | Tên thứ/tháng vi-VN đúng: "Thứ Năm \| T5 \| Tháng Ba \| Thg3", "Thứ Ba \| T3 \| Tháng Mười Hai \| Thg12", "Thứ Hai \| T2 \| Tháng Giêng \| Thg1". |
| Hồi quy: `check-mail-merge-word.py` (đã đổi đường dẫn và tách helper) | Đạt 20/20 | Lượt chạy trên bản đã tách `mail_merge_word_uno.py`. |
| e: `check-hang-diagnostics.py --kind sendmessage` | Đạt (lượt cuối) | Lượt đầu báo FAIL vì kiểm "đường dẫn" dương tính giả: dấu hai chấm trước ký tự xuống dòng đã escape (`capture:\n`) bị đọc như ổ đĩa. Đã sửa (giải mã `\n` trước khi kiểm), có unit test. Lượt cuối có driver đã dọn helper, trên `3fc82da4`: đủ bước 15 s, 60 s, chuỗi chờ, ngăn xếp, `schema_errors=[]`. |
| e: `check-hang-diagnostics.py --kind section` | Đạt | Chạy trên `5185ddb4` (trước lần sửa dọn helper). Nhánh critical section không dùng helper nên lần sửa đó không đổi đường chạy này. Chưa chạy lại section sau `3fc82da4`. |

Không bấm Gửi ở mục e; mỗi lượt kết thúc bằng `taskkill` của office do chính kịch bản khởi chạy. Chưa mở nút "Xem nội dung sẽ gửi" của hộp thoại báo lỗi; cần người xem.

### Giờ giữ khóa (HST5, `tester-rc105-repo`)

- Lượt 1 (n, hồi quy, sendmessage cũ): khoảng 12:33–12:37. Giờ ước lượng từ thời điểm tiến trình, vì lượt này không ghi giờ khóa chính xác.
- Lượt 2 (sendmessage và section, driver `5185ddb4`): 12:40:38 đến khoảng 12:47.
- Hai lượt 3 và 4 chạy không có kết quả (file .cmd chưa tạo thư mục `results`, rồi thiếu python.exe do xóa dở): mỗi lượt khoảng một phút, không ghi kết quả thật.
- Lượt 5 (sendmessage, driver `3fc82da4`): khoảng 13:07–13:10.
- HST3: không giữ khóa được (chờ 15 phút ba lần, bị ribbon và start-center giữ).

### Lỗi do script đã sửa trong lượt này

1. Kiểm đường dẫn của bản xem trước báo cáo gắn nhầm dấu hai chấm + xuống dòng escape thành ổ đĩa (dương tính giả). Đã sửa, unit test `test_hang_diagnostics_preview.py` (5 test).
2. `helper.kill()` chỉ dừng launcher của cửa sổ phụ, để lại hai tiến trình python-core mồ côi (PID 8672, 16504 trên HST5, chạy từ thư mục thử của tôi) ngủ 900 giây. Đã dừng đúng hai tiến trình đó (đường dẫn trong thư mục thử, không phải của người khác). Driver giờ dừng cả cây tiến trình bằng `taskkill /T` trong `finally`.
3. Kịch bản .cmd dùng ERRORLEVEL trong dòng echo không ghi được mã thoát ổn định (file mã thoát trống hoặc thiếu dòng). Kết quả đọc từ file kết quả và nhật ký, không dựa vào mã thoát đó.

### Đường dẫn người dùng đã dọn

- `tests/runtime/check-mail-merge-word.py` và `tests/runtime/mail_merge_word_samples.py`: "C:\Users\vanthu\Documents\Tron thu\" thành "C:\Tron thu\". Hành vi kiểm không đổi (đường dẫn Word chỉ cần khớp với nơi danh sách được ghi).
- Không còn "vanthu" trong `tests/`.
- `connect` và `columns` chuyển sang `tests/runtime/mail_merge_word_uno.py` (dùng chung hai kiểm tra trộn thư), để `check-mail-merge-word.py` dưới 199 dòng.

### Merge và dọn

- rc/1.0.5-test: merge có commit `be2fe228` (nhánh test `3fc82da4`), đã đẩy origin. Không rebase, không force. VERSION không đổi. Không build MSI, không merge/push main.
- Đã xóa `C:\hst-test\rc105-repo` trên HST5 (không còn tiến trình nào của thư mục này) và đã xóa bản thử trên HST3 từ trước. Không đổi tỉ lệ màn hình (không có thao tác hiển thị).
- Worktree của tôi (nhánh test, công cụ khóa) gỡ sau khi báo cáo.

### Câu hỏi mở

1. Hộp "Xem nội dung sẽ gửi" của báo lỗi chưa mở; người xem cần xác nhận bản xem trước có đúng nội dung.
2. Section chưa chạy lại sau `3fc82da4`; chỉ khác ở phần dọn helper, không đổi đường section. Nếu muốn chắc chắn tuyệt đối, cần một lượt nữa.
3. Chủ Nhật (CN) chưa kiểm trên máy; chỉ có unit test.
4. HST3 chưa chạy bản repo; chỉ HST5 (cùng SHA MSI).
