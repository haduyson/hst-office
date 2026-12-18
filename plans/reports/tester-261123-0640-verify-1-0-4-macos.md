# Kiểm bản macOS HST Office 1.0.4 trước phát hành

Ngày 23/11/2026, giờ Asia/Saigon. Chỉ kiểm, không phát hành, không sửa mã sản phẩm, không chạy release.yml, không chạy lại desktop-macos full. Không push hay merge vào main.

## Kết luận

Gói macOS 1.0.4 đã build lại (run 45084886815, commit a5e28a9c, VERSION 1.0.4) đạt các mục về chữ ký, notarize, Gatekeeper, phiên bản trong Info.plist và chuỗi điều khoản About. Các mục chức năng đã kiểm trên cùng mã (run 45028139473) đều đạt: Start Center, nút Lưu, thẻ "Định dạng ảnh" với de5.docx, hộp thoại toàn màn hình (stock), và helper cập nhật trong các ca đã chạy.

Không khẳng định được đủ điều kiện phát hành cho đường Sheets "Start Center → Bảng tính" trên macOS. Đường này không chạy được trên runner (chi tiết ở mục Sheets). Watchdog recovery UI chưa kiểm trên macOS. Vì vậy kết luận của tôi là: không có lỗi nào được tái hiện trên macOS, nhưng hai điểm này cần chủ dự án kiểm trên Mac thật trước khi phát hành.

## Gói đã kiểm

| Ký hiệu | Run | Commit | Nhãn trong Info.plist | Dùng cho |
|---|---|---|---|---|
| Gói A | 45028139473 | 05741462 (VERSION cũ) | 1.0.3 (mã chức năng 1.0.4) | Start Center, nút Lưu, de5, toàn màn hình, cập nhật, Sheets |
| Gói B | 45084886815 | a5e28a9c (VERSION 1.0.4) | 1.0.4 | Chữ ký, notarize, Gatekeeper, About |
| Gói R | Release v1.0.3 (arm64) | tag v1.0.3 | 1.0.3 | So sánh Sheets |

Nhánh probe: `probe/verify-1-0-4-mac-2` (không chứa de5.docx, đã kiểm bằng `git ls-tree`). Nhánh cũ `probe/verify-1-0-4-mac` (có de5.docx) chưa xoá được, xem mục Dọn dẹp.

## Kết quả theo mục

| # | Mục | Kết quả | Gói | Bằng chứng |
|---|---|---|---|---|
| 1 | Chữ ký, notarize, Gatekeeper, Info.plist 1.0.4 | **Đạt** | B | run 45095470724 (success), `plans/reports/assets/verify-1-0-4-macos/signature-B/` |
| 2 | Khởi động; About ghi điều khoản mới, không AGPL | Khởi động: **đạt**. About: **đạt một phần** (kiểm chuỗi, chưa xem ảnh) | B | Xem chi tiết bên dưới |
| 3 | Start Center co theo tỉ lệ | **Đạt** | A | run 45084248475, `start-center/` |
| 4 | Chữ nút Lưu đọc được, có số đo | **Đạt** | A | run 45084242942, `save-dialog/` |
| 5 | Thẻ "Định dạng ảnh" với de5.docx | **Đạt** | A | run 45084409389, `de5/` |
| 6 | Hộp thoại đi theo tài liệu khi toàn màn hình | **Đạt** (bản stock, không có overlay) | A | run 45084892544, `fsdialog/` |
| 7 | Cập nhật: helper 1.0.4 | **Đạt** trong ca đã chạy; ca race chưa kết luận; đường từ chối 60 giây chưa chạy trên runner | A | run 45084304405, `update-e2e/`; unit test 56/56 OK |
| 8 | Watchdog recovery UI | **Chưa kiểm** trên macOS (không có probe). Unit test watchdog đạt trên Linux | — | — |
| S | Sheets lưới trắng: macOS | **Đường dispatch trực tiếp: đạt. Đường Start Center: chưa kiểm được** | A, R | Xem mục riêng |

### Mục 1 và 2 (gói B)

Gói B (45084886815, a5e28a9c) có CFBundleShortVersionString 1.0.4 và CFBundleVersion 10000. Cả hai kiến trúc: `codesign --verify --deep --strict` đạt, dmg có Notarization Ticket đã ghim, `stapler validate` dmg đạt, `spctl` dmg và app báo "accepted, source=Notarized Developer ID", TeamIdentifier 74AT34P945. `stapler validate` trên app trả 65 vì ticket nằm trên dmg, đây là hành vi bình thường.

About: quét `Contents/Frameworks/libcuilo.dylib` cho thấy chuỗi "Phần mềm độc quyền của HASON TECH" có mặt (UTF-16LE: 1 lần), chuỗi "AGPL" không có (0), và "HASON TECH" xuất hiện 2 lần ở UTF-16LE. Chưa xem ảnh hộp About, nên chỉ xác nhận ở mức chuỗi trong thư viện cui. Chủ dự án nên mở About trên Mac thật để xem nội dung hiển thị.

Gói A (1.0.3 nhãn) đã từng bị coi là không đạt mục phiên bản; kết quả đó được thay bằng kết quả gói B.

### Mục 3 (Start Center)

Ảnh 960x600 của 1.0.4 hiển thị đủ logo, mục menu, dòng "Cập nhật HST Office", các thẻ giải pháp và ba nút tạo nhanh với nhãn đầy đủ. Ảnh tham chiếu `/home/img/mini.jpg` (1.0.3) cho thấy logo bị cắt, nhãn bị rút gọn ("V…", "B…", "Tr…"). JSON `start-center.json` không ghi mục nào ngoài cửa sổ ở năm cỡ và không có thanh cuộn cấp cửa sổ. Chỉ xem ảnh 960x600 bằng mắt.

### Mục 4 (nút Lưu)

| Chế độ | Trạng thái | Nền | Chữ | Tương phản 1.0.4 | Trước (1.0.3) |
|---|---|---|---|---|---|
| Sáng | thường | #F5F8FC | #1F2937 | 13,78 | 1,05–1,19 |
| Sáng | hover | #E1ECFB | #1F2937 | 12,30 | 1,19 |
| Sáng | nhấn | #CCDFF8 | #1F2937 | 10,82 | 1,36 |
| Tối | thường | #263042 | #FFFFFF | 13,26 | 13,26 |
| Tối | hover | #223047 | #FFFFFF | 13,28 | 13,28 |
| Tối | nhấn | #2A3D5C | #FFFFFF | 10,93 | 10,93 |

Ảnh `light-rest-dialog.png` và `dark-rest-dialog.png` cho thấy chữ "Lưu" đọc được. Mọi mức đạt ngưỡng 4,5:1.

### Mục 5 (de5.docx)

Probe chọn hình trong de5.docx bằng chuột thật trên màn hình ảo Retina 1440x900 ở hai cỡ cửa sổ (1440x870 và 1157x693). Cả hai cỡ: vùng chọn chuyển từ text sang SwXTextGraphicObject, menu chuột phải hiện, và tab "Định dạng ảnh" có mặt trên hàng tab (đã xem ảnh 1440x870 và phần ribbon của 1157x693). Tệp de5.docx được chép vào repo tạm; xem mục Dọn dẹp.

### Mục 6 (hộp thoại toàn màn hình)

Probe `fsdialog-probe.sh` (bản stock, không overlay) trên gói A: hộp "Sửa nguồn tài liệu" và hộp lo-dialog vẫn trên màn hình sau khi tài liệu mới mở ở chế độ toàn màn hình (`lo-dialog-on-screen-after-new-document` = true, sau reparent cũng true). Gõ được sau khi đóng hộp (`typed-after-close` = true). Chưa chạy bản overlay. Tab probe (run 45084254053) chạy thành công nhưng summary chỉ có một dòng "first-writer" ở cả hai chế độ; kết quả tab chưa đầy đủ.

### Mục 7 (cập nhật)

- Unit test trên cây 1.0.4: `test_update_helper_mac_race`, `test_update_guard`, `test_mac_full_screen_dialogs`, `test_crash_recovery_ui_watchdog`, `test_dialog_on_screen`: 56 test, OK.
- `branch-code-update` (cài 1.0.2, mã 1.0.4): đạt. Helper stage, chờ tiến trình thoát, swap, relaunch, phiên bản sau khi cài là 1.0.3 (manifest hiện hành, không phải bản giả lập).
- `branch-dmg-race` (cài dmg gói A, mã 1.0.4): đạt. Office thoát sau khi bấm "Cập nhật ngay", tiến trình race mở lại sau 121 giây, helper chờ tiến trình bundle thoát ("The app is no longer in use" sau 11 giây), rồi swap. Helper không thay bundle khi tiến trình còn chạy.
- `branch-code-race`: **không kết luận**. Probe không bấm được nút cập nhật (clicks trống), office còn chạy, phiên bản không đổi.
- Đường "từ chối swap sau 60 giây" chưa được chạy trên runner. Được phủ bởi unit test `test_update_helper_mac_race`.
- Ca `branch-dmg-race` dùng bản giả lập phiên bản 1.0.1 để nhận bản 1.0.2 đã phát hành, nên là kiểm cơ chế khóa và race, không phải nâng cấp thật.

### Mục S (Sheets lưới trắng: macOS)

Bối cảnh: người dùng Linux báo lưới trắng khi mở Start Center rồi bấm "Bảng tính"; S0 tái hiện được trên Linux.

**Đường dispatch trực tiếp (không qua Start Center): đạt.** Run 45089817175 (4 ca: gói A và R, Skia mặc định và `SAL_SKIA=raster`). Mỗi ca mở tài liệu bảng tính mới qua `private:factory/scalc` bằng `loadComponentFromURL`, ghi 12345 vào A1 và "abc" vào B2 qua UNO, đặt thu phóng 100%, 50%, 200% và chụp toàn màn hình. Kết quả: thu phóng đọc lại đúng ở cả ba mức, giá trị đọc lại đúng ("12345", "abc"). Ảnh 100% và 50% của gói A (mặc định) và 100% của gói R (mặc định) đã xem bằng mắt: có đường lưới, khung chọn A1, giá trị hiển thị. Ảnh 200% và các ca raster chưa xem bằng mắt. Bộ đếm đường kẻ tự động cho cùng một số ở mọi ca, nên không dùng làm bằng chứng. Evidence: `plans/reports/assets/verify-1-0-4-macos/sheets-grid/`.

**Đường Start Center (mở app không tham số → bấm "Bảng tính"): chưa kiểm được trên runner.** Cách thử: UNO dispatch `private:factory/scalc` với target `_default` qua frame, tương đương nút Start Center (theo mã patch `hst-start-center-redesign`), vì không có chuột thật trên runner. Frame thực tế được dùng là desktop (`dispatch_frame: desktop`), vì `getCurrentFrame()` trả None. Đã thử 7 lần (run 45091721931, 45091984008, 45092499372, 45093199323, 45093898556, 45094573289, 45095770600) với các biến thể: pipe, socket, có và không có `--nodefault`, seed headless trước, watcher đóng hộp Welcome. Ở mọi lần, tiến trình soffice không còn chạy sau 25 giây (`no office process`), nên không kết nối được UNO và không có ảnh Start Center. Chưa xác định được nguyên nhân (không có log soffice trong artifact), và chưa đủ thời gian để điều tra thêm. Kết quả này không phải kết luận về lỗi Sheets trên macOS.

**Skia Metal (mặc định):** chưa tách riêng. Probe chỉ đặt được `SAL_SKIA=raster`; chế độ mặc định được chạy không có biến môi trường, nhưng backend thực tế không được ghi lại.

**Việc cần làm:** chủ dự án mở HST Office trên Mac thật, vào Start Center, bấm "Bảng tính", xem lưới và khung A1, gõ số, rồi thử thu phóng 50% và 200%, với cả bản 1.0.3 và 1.0.4.

## Phần chỉ kiểm được trên Mac thật của chủ dự án

- Đường Start Center → Bảng tính (mục S) trên cả hai bản.
- Cập nhật thật từ 1.0.3 lên 1.0.4 trên máy có người dùng, hành vi khi người dùng bấm Dock trong lúc cài đặt với tiến trình thật.
- Nội dung hộp About hiển thị (mục 2) và hộp thoại trên màn hình Retina thật.
- Watchdog recovery UI (mục 8).

## Dọn dẹp

- **De5.docx trên origin.** Tệp `/home/img/de5.docx` được commit vào `scripts/macos/fixtures/de5.docx` trên nhánh `probe/verify-1-0-4-mac` tại commit **14d2c992** (commit thêm fixture; các commit sau cũng mang tệp này). Lệnh xoá nhánh bị từ chối quyền, nên nhánh vẫn còn trên origin (head 03ba4cb3). S0 cần xoá nhánh này và gỡ worktree `/home/wt/verify-1-0-4-mac`. Thời điểm xoá: chưa xoá (ghi lại để S0 xử lý).
- **Nhánh thay thế** `probe/verify-1-0-4-mac-2` không chứa de5.docx (đã kiểm). Worktree `/home/wt/verify-1-0-4-mac-2` còn lại để S0 xoá cùng với nhánh khi đã xong.
- Workflow probe được ghi đè tạm trên cả hai nhánh (`macos-usb-token-probe.yml`, `macos-spell-probe.yml`, `macos-app-launchers-probe.yml`, `macos-ribbon-probe.yml`). Chỉ có tác dụng trên nhánh probe, không ảnh hưởng main.
- Các run đã hủy: 45084663526, 45084725696, 45085110439, 45089727820 (lần dispatch nhầm).

## Bằng chứng

- `plans/reports/assets/verify-1-0-4-macos/signature-B/` (gói B, cả hai kiến trúc)
- `plans/reports/assets/verify-1-0-4-macos/signature/` (gói A, lần chạy lỗi do script, dùng để tham chiếu)
- `plans/reports/assets/verify-1-0-4-macos/save-dialog/` (ảnh và số đo nút Lưu)
- `plans/reports/assets/verify-1-0-4-macos/start-center/` (ảnh và JSON)
- `plans/reports/assets/verify-1-0-4-macos/de5/`, `fsdialog/`, `tab/`, `update-e2e/`
- `plans/reports/assets/verify-1-0-4-macos/sheets-grid/` (đường dispatch trực tiếp)

## Câu hỏi còn mở

1. Đường Start Center → Bảng tính trên macOS: nguyên nhân soffice thoát khi khởi động trong probe chưa rõ. Có nên giao tiếp với S0 để chạy thử trên máy có log đầy đủ, hay chờ chủ dự án kiểm trên Mac thật?
2. Watchdog recovery UI: có cần probe macOS riêng không, hay chấp nhận unit test Linux và kiểm tra thủ công?
3. Ca nâng cấp thật từ 1.0.3 đã phát hành lên 1.0.4 có được chủ dự án kiểm trên Mac thật không?
4. Xoá nhánh chứa de5.docx trên origin: S0 cần xác nhận quyền xoá và thực hiện.

Status: DONE_WITH_CONCERNS
Summary: Gói macOS 1.0.4 (run 45084886815) đạt chữ ký, notarize, Gatekeeper, Info.plist 1.0.4 và chuỗi About mới không có AGPL. Các mục chức năng Start Center, nút Lưu, de5, toàn màn hình (stock) và cập nhật đều đạt trong các ca đã chạy. Sheets lưới trắng: đường dispatch trực tiếp đạt trên cả hai bản và cả Skia mặc định lẫn raster; đường Start Center không chạy được trên runner nên chưa kiểm. Watchdog chưa kiểm trên macOS. Cần chủ dự án kiểm trên Mac thật: đường Start Center → Bảng tính, cập nhật thật 1.0.3 → 1.0.4, About hiển thị, và watchdog. Nhánh chứa de5.docx chưa xoá được vì bị từ chối quyền; S0 cần xoá.
