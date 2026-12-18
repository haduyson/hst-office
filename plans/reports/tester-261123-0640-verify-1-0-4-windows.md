# Kiểm bản Windows HST Office 1.0.4 trên máy thật

Ngày 23/11/2026, giờ Asia/Saigon. Bằng chứng: `/home/office/plans/reports/assets/verify-1-0-4-windows/` (ảnh, log, results.json, probe.json).

## Kết luận

Bản Windows **chưa đủ điều kiện phát hành**. Chưa kiểm được phần quan trọng nhất của lượt này:

- Cài 1.0.4 trên HST3 và kiểm About ghi điều khoản mới, không còn AGPL: **chưa làm**. Gói 1.0.4 đang được build lại (run 45084883730, commit a5e28a9c), run chưa xong khi báo cáo này được viết.
- Đường gây lỗi Sheets lưới trắng (Start Center → Bảng tính): **chưa kiểm xong trên Windows**. Lượt click chưa chạy được vì ảnh Start Center bị cửa sổ khác che và có một hộp "Lỗi" chưa rõ nguyên nhân xuất hiện.
- Nút Lưu trong hộp đóng tài liệu, hộp Mở/Lưu, Start Center cửa sổ nhỏ, ghi đè tệp read-only và trộn thư: **không kiểm được** trong lượt này.
- Kiểm HST5 bằng MathType (bấm đúp, lưu, Ctrl+Alt+Q, chèn công thức HST khi có 107 MathType, Undo) **đạt**. Đây là gói MSI nhãn 1.0.3 (run 45028136625), không phải gói 1.0.4 đã nâng VERSION.

## Gói đã kiểm

| Gói | Nguồn | SHA-256 | Dùng cho |
|---|---|---|---|
| `HSTOffice_1.0.3_Win_x86-64_en-US_vi.msi` | Run 45028136625, artifact `hst-office-windows-msi-45028136625` | `314f105a7d0f6ff2d5df206d409e279f54cbdbf61bd9cc0332f33e2fe40f368a` (khớp SHA256SUMS) | HST5, mục MathType và Sheets trực tiếp. Nhãn 1.0.3 nhưng mã chức năng giống 1.0.4 theo S0 |
| Run 45084883730 (main a5e28a9c, VERSION 1.0.4) | Đang chạy khi viết báo cáo | Chưa có | Chưa dùng. Dành cho kiểm About 1.0.4, cài đè HST3 và tên MSI |

Tải artifact qua `gh run download` bị đứt ở 109 MB và báo thành công giả, nên tôi tải lại bằng API. Bản tải đủ 250 092 516 byte.

## Trạng thái máy trước và sau

| Máy | Trước lượt | Sau lượt |
|---|---|---|
| HST3 (U2U-SEO3) | HST Office 1.0.2.10000, `{31FFEB7C-E01E-4CBA-A3BF-ED3914199777}` | Vẫn 1.0.2. Chưa cài gì thêm |
| HST5 (HST-05) | HST Office 1.0.2.10000 (bản cũ ghi để báo), MathType 7.12.3 bản dùng thử | Đã cài đè gói nhãn 1.0.3, đăng ký `HST Office 1.0.3.10000`, `{55B3D982-BEEC-4E9E-8B12-3084CDB61130}`, exit 0. MathType vẫn cài |
| HST4 (U2U-SEO4) | HST Office 1.0.2.10000 | Không thay đổi. Chỉ đọc trạng thái, không click, không gõ phím |

Ghi chú: MathType trial vẫn cài trên HST5 (`C:\hst-test\installed-for-1.0.4.txt`). Thư mục `D:\hst-test\msi-pkg` (MSI 250 MB) và `C:\hst-test\verify104` (script, ảnh) còn trên HST5 để xoá sau khi phát hành. Trên HST3 có một file rỗng `C:\hst-test\ps\null` do tôi gửi nhầm lệnh thăm dò; file này vô hại.

## Mục 1: HST3 (cài đè 1.0.4, About, docx/xlsx, tự lưu)

**Chưa kiểm.** Lý do: cài đè 1.0.4 phụ thuộc gói mới của run 45084883730. Đã làm mốc trước khi cài:

- About 1.0.2 (`.../hst3-about-102/out-about-102/about-1.png`): phiên bản 1.0.2 (X86_64), dòng "Phần mềm nguồn mở — xem Trợ giúp → Thông tin giấy phép". Đây là văn bản cũ cần thay đổi ở 1.0.4.
- Kịch bản `hst3_verify.py` (About, mở/lưu docx và xlsx với chữ tiếng Việt, AutoSave chờ tối đa 330 giây) đã viết và đẩy lên `C:\hst-test\verify104` trên HST3. Chưa chạy trên 1.0.4.

Việc còn lại: đợi run 45084883730, tải MSI, kiểm sha256, cài đè trên HST3, chạy `hst3_verify.py` (phase about, files, autosave), và cuối cùng trả HST3 về 1.0.2 nếu cần theo yêu cầu của chủ dự án.

## Mục 2: HST5 (MathType và các kiểm giao diện)

Ghi chú chung: các kịch bản chạy ở console, qua `remote.py ui`, mỗi lượt dưới 20 phút. Không đổi tỉ lệ hiển thị. Không nhập email hay khoá MathType. Probe `mt_probe2.py` và `mt_probe3.py` (thêm kịch bản `insertha` và `undo`) lấy từ `/data/hst-agents/mathtype-regression/after-mathtype/` và bản sao trong scratchpad.

| Kịch bản | Kết quả | Bằng chứng |
|---|---|---|
| Bấm đúp công thức mở MathType | **Đạt.** "MathType - Equation in s011…" mở. Nhấn vào công thức, không có hộp lỗi | `hst5/out-dbl-103label/probe.log`, ảnh `02-after-dblclick` |
| Lưu .docx còn đủ DSMT4 | **Đạt.** Sau lưu: 108 OLE, 107 DSMT4, 0 ProgID rỗng | `probe.log` dòng SAVE |
| Mở lại vẫn sửa được | **Chưa kiểm.** Probe chỉ phân tích lại tệp, chưa mở công thức đã lưu để sửa | — |
| Ctrl+Alt+Q chèn công thức MathType mới | **Đạt.** "MathType - Equation in …", sau lưu 108 DSMT4, 0 ProgID rỗng. Dùng phím tắt mặc định, không bind thêm | `hst5/out-newkey-103label/` |
| Không còn "Too many windows" (e-ins) | **Đạt.** Chèn công thức HST (`.uno:InsertObjectStarMath`) khi 107 công thức MathType đang mở: không có cửa sổ "MathType Error", 107 DSMT4 còn nguyên, có 1 công thức HST | `hst5/out-insertha-103label/probe.log` |
| ProgID sau Ctrl+Z | **Đạt.** Xoá một công thức MathType rồi Undo, lưu: 107 DSMT4, 0 ProgID rỗng | `hst5/out-undo-103label/probe.log` |
| Nút Lưu trong hộp đóng tài liệu đọc được | **Không kiểm được.** Lượt 1 hộp bị cửa sổ khác của chủ máy che hoàn toàn. Lượt 2, sau khi nâng hộp lên trên, ảnh trắng trơn, không thấy chữ | `hst5/out-ui-a/a-close-question-2.png` |
| Thẻ Định dạng ảnh khi chọn ảnh trong de5.docx | **Đạt.** Thẻ "Định dạng ảnh" hiện trên ribbon, hình được chọn có tay nắm. Dùng nguyên bản de5.docx như yêu cầu | `hst5/out-ui-b/b-de5-picture-selected-1.png` |
| Nút "Chỉ đọc" ở thẻ Xem | **Đạt (hiện diện).** Nút "Chỉ đọc" nằm trong nhóm Dạng xem, KeyTip F. Trạng thái bật/tắt chưa kiểm | `hst5/out-ui-c/c-view-tab-1.png` |
| Hộp Mở/Lưu: tiêu đề, OK, "Tên tệp tin" tiếng Việt | **Không kiểm được.** Ảnh bị che gần hết (masked khoảng 1,9) | `hst5/out-ui-d/` |
| Lưu thành ghi đè tệp Read-only | **Không kiểm được.** Lệnh lưu bị treo, lượt bị dừng sau 700 giây (exit 93). Đã dừng các tiến trình còn lại | `hst5/out-ui-e/` (không có results.json) |
| Start Center ở cửa sổ nhỏ (800×600, 640×480) | **Không kiểm được.** Ảnh bị che (masked khoảng 2); lượt có thêm hộp "Lỗi" chưa rõ nội dung | `hst5/out-ui-f/`, `hst5/out-sc-1/` |
| Hộp trộn thư không đè hàng | **Chưa kiểm.** Chưa tìm được lệnh mở hộp trộn thư để điều khiển | — |

Ghi chú về lượt kiểm: nhiều ảnh bị che bởi một cửa sổ `WindowsTerminal` của chủ máy (vị trí 18,26 đến 1147,661). Tôi không đóng hay di chuyển cửa sổ đó. Kịch bản đã thêm bước nâng cửa sổ HST của mình lên topmost trước khi chụp rồi trả lại. Cách này làm được với hộp đóng tài liệu và thẻ Xem, nhưng không đủ với Start Center.

Lỗi trong quá trình kiểm: hộp "Mở tài liệu văn phòng bằng HST Office?" xuất hiện khi chạy Start Center với hồ sơ mới, đã sửa bằng `quiet_profile`. Hộp "Lỗi" trong lượt Start Center sau đó chưa rõ nguyên nhân. Ảnh `hst5/out-sc-1/sc-start-2.png` cần xem lại khi có cửa sổ không bị che.

## Mục 3: HST4

Không click, không gõ phím, không cài đặt. Chỉ đọc trạng thái (`hst-state.ps1`): HST Office 1.0.2.10000, không có gói 1.0.4. Không có kiểm chức năng nào trên máy này.

## Sheets lưới trắng: Windows

Yêu cầu của S0: kiểm đúng đường Start Center → Bảng tính, trên 1.0.4 và trên 1.0.3 nếu có.

- **Đường Start Center → Bảng tính trên HST5 (gói nhãn 1.0.3): chưa kiểm xong.** Lượt 1 (`start_center_sheets.py`, không click) mở được Start Center (rect 130,130 đến 1570,883) nhưng ảnh bị che gần hết và có hộp "Lỗi" (296,311). Lượt click chưa chạy. Chưa có kết luận về vùng lưới trắng trên đường này.
- **Đường trực tiếp (Ctrl+N hoặc `private:factory/scalc`) trên HST5: lưới hiện.** Ảnh `hst5/out-sheets-hst5/zoom-200-1.png` và `typed-1.png` cho thấy đường kẻ lưới và số ô. Giá trị UNO đúng: A1 = 12345, C3 = `=A1*2` cho 24690. Cuộn, đổi trang tính, thu phóng 50/100/200% đều chạy. Khung A1 không kiểm được vì bị vùng đen che.
- **Cài đặt hiển thị HST5** (`registrymodifications` qua UNO): `UseSkia = True`, `UseOpenCL = False`, `UseOpenGL` và `ForceSkiaRaster` không có khoá này trong build.
- **HST3 với gói 1.0.4: chưa kiểm.** Đợi run 45084883730.

## Việc còn mở

1. Đợi run 45084883730 xong. Tải MSI, kiểm sha256, cài đè trên HST3, chạy `hst3_verify.py`.
2. Chạy đường click Start Center → Bảng tính trên HST5 khi ảnh không bị che, và trên HST3 với 1.0.4.
3. Điều tra hộp "Lỗi" trong lượt Start Center.
4. Điều tra lượt lưu tệp read-only bị treo.
5. Hoàn thiện các kiểm bị che hoặc chưa làm: nút Lưu, hộp Mở/Lưu, Start Center nhỏ, trộn thư.

Status: BLOCKED
Summary: Bản Windows chưa đủ điều kiện phát hành. Trên HST5, các kịch bản MathType (bấm đúp, lưu, Ctrl+Alt+Q, chèn công thức HST khi có 107 MathType, Undo) và Định dạng ảnh đạt. Sheets lưới hiện khi mở trực tiếp, nhưng đường Start Center → Bảng tính chưa kiểm xong. HST3 và About 1.0.4 chưa kiểm vì đang chờ run 45084883730. Nhiều mục giao diện bị che hoặc treo nên chưa có kết luận.

Câu hỏi còn mở:
1. Hộp "Lỗi" xuất hiện khi mở Start Center có phải lỗi thật của 1.0.4 không? Cần xem nội dung khi cửa sổ không bị che.
2. Lưu thành lên tệp read-only trên Windows treo ở đâu? Có phải hộp lỗi modal không hiện ra trên màn hình không?
3. Có chấp nhận gói nhãn 1.0.3 (run 45028136625) làm bằng chứng cho mục MathType không, hay cần chạy lại trên gói 1.0.4 (run 45084883730)?
4. Chủ máy có thể đóng hoặc di chuyển cửa sổ WindowsTerminal che màn hình trong các lượt kiểm tiếp theo không?
