# Kiểm trực quan giao diện Sáng mặc định trên HST3 (02/12/2026)

## Kết luận

Cập nhật thật từ HST Office 1.0.2 lên bộ cài nhánh `feat/light-default-1.0.5` (job q261202-125056-a8c2) chạy đúng: mọi hồ sơ mở lần đầu đều Sáng, mở lại vẫn Sáng, lựa chọn Tối hoặc Tự động của người dùng được giữ sau khi đổi. Ảnh cho thấy các cửa sổ kiểm tra đều sáng. Hai điểm chưa đạt đầy đủ: bộ cài báo phiên bản **1.0.4.10000** (không phải 1.0.5), và kiểm hình ảnh chưa đầy đủ vì cửa sổ của chủ máy che một phần vài ảnh. HST3 đã trả về 1.0.2 sạch.

## Đầu vào

- MSI nhánh: `HSTOffice_1.0.4_Win_x86-64_en-US_vi.msi`, SHA256 `0f4b8053…64a5bb`, khớp `SHA256SUMS` và khớp sau khi chép sang HST3. Không build lại.
- MSI 1.0.2: lấy từ bộ nhớ tạm của scratchpad, SHA256 `4d7992a1…917fb`, khớp bản phát hành.

## Kết quả từng mục

| Mục | Kết quả | Ghi chú |
|---|---|---|
| 1. Trước cập nhật (1.0.2) | Đạt | Ba hồ sơ: Tự động chưa đổi (không có khoá nào), Tối chọn trong Tùy chọn ▸ HST Office ▸ Diện mạo (lưu `mode 2`), Sáng chọn cùng cách (lưu `mode 1`). Chủ đề màu riêng: danh sách "Chủ đề HST Office" chỉ có Tự động, Sáng, Tối. Không làm được chủ đề đặt tên riêng qua giao diện. |
| 2. Cài đè và mở lần đầu | Đạt, có ghi chú | Cài đè thành công (nâng cấp chính, một sản phẩm HST còn lại). Hồ sơ Tự động, Tối cũ và Sáng cũ đều mở Sáng, cờ `HstLightAppearanceApplied` ghi `true`, lần mở hai vẫn Sáng. Ảnh (Start Center, Writer, Sheets, Slides, Tùy chọn ▸ Diện mạo, backstage, hộp thoại Văn bản hành chính, HST PDF) của hồ sơ Tối cũ được xem bằng mắt: không thấy thành phần tối. Ảnh của hai hồ sơ còn lại chỉ kiểm bằng cấu hình. Chỉ ghi được ba khung đầu của lần mở đầu tiên (hồ sơ Tối cũ), không có cho hồ sơ khác. |
| 3. Đóng mở lại và chọn lại | Đạt (cấu hình) | Nút Giao diện thẻ Xem bấm một lần: Sáng sang Tối, mở lại vẫn Tối. Tùy chọn chọn Tự động: lưu và giữ sau khi mở lại. Tùy chọn chọn Tối: lưu và giữ sau khi mở lại. Chế độ tối của Windows (`AppsUseLightTheme` tạm về 0) ở chế độ Tự động: đã ghi cấu hình Tự động, ảnh đã chụp nhưng chưa xem bằng mắt. Đã khôi phục Windows về sáng. |
| 4. Hiển thị 100% và 125% | Đạt một phần | Đổi tỉ lệ 100 sang 125 bằng `windows_dpi.set_scale` và đã khôi phục về 100. Ở 125%, trạng thái Sáng và ảnh Writer, Start Center, Diện mạo đã chụp; ảnh bị cửa sổ Command Prompt của chủ máy che một phần. Mức 100% lấy từ các ảnh giai đoạn sau cập nhật. |

Đặc biệt cần biết, trước cập nhật (1.0.2): chọn Tối trong Tùy chọn không đổi ngay các cửa sổ đang mở (Writer mới mở sau khi chọn vẫn sáng). Sau khi đóng mở lại, ảnh Writer của hồ sơ Tối bị che một phần nên chưa đủ để kết luận. Ảnh hộp "Mẹo của ngày" của hồ sơ Tối cho thấy tiêu đề tối với nội dung sáng, đây là trạng thái lẫn đã ghi nhận ở bản 1.0.2 (`pre/startcenter-pre-dark.png`).

## Các điểm khác

- Phiên bản: bộ cài báo `HST Office 1.0.4.10000` (mã {379D0D24-9AE0-4396-AF36-9324A421A40A}), tên tệp cũng là 1.0.4, trong khi nhánh là 1.0.5. Cần xác nhận đây là chủ ý của bản thử hay thiếu bump phiên bản trước khi phát hành.
- Trên 1.0.2, banner "Đã có HST Office 1.0.4 — bản mới" hiện trong tài liệu. Đây là hành vi có sẵn, không liên quan thay đổi.
- Lần cài đầu bị ngắt phiên SSH nhưng msiexec tiếp tục chạy đến hết (log `Installation success or error status: 0`).
- Một lần nhấp bị chặn đúng thiết kế (cửa sổ Command Prompt của chủ máy nằm trên hộp Tùy chọn); không có sự kiện nào được gửi đi, sau đó đưa hộp thoại lên trước rồi nhấp lại.
- Tệp `C:\hst-test\KEEP-FOR-OWNER-DEMO.txt` không tồn tại ở mọi lần kiểm (trước mỗi lần cài và dừng tiến trình).

## Trạng thái cuối trên HST3

- Sản phẩm: HST Office 1.0.2, 1.0.2.10000, {31FFEB7C-E01E-4CBA-A3BF-ED3914199777}. `soffice.exe` 1.0.2. MSI 1.0.2 khớp SHA256.
- Không còn soffice nào chạy. Khoá console `C:\hst-test\console-lock.txt` đã được nhả (khoá của tester-a886ec39, nội dung đúng là của mình).
- Đã xoá `D:\hst-test\light-default-261202` (hai MSI, hồ sơ thử, kết quả đã kéo về) và `C:\hst-test\light-default` (harness và script).
- Đã xoá `C:\hst-test\ps\lock.ps1` và `state.ps1` do tôi đẩy lên. Hai tệp `interactive-task.ps1` và `idle-probe.ps1` là hạ tầng chung của `remote.py ui`, còn lại.
- Đã khôi phục: `AppsUseLightTheme=1`, DPI 100%.
- Hồ sơ người dùng thật của tài khoản `admin` không bị đụng (mọi hồ sơ thử nằm dưới `D:\hst-test\light-default-261202\profiles`, nay đã xoá).
- Không dừng tiến trình nào của người khác: job build `hst-build-q-261202-143425-ac4b`, các ứng dụng của chủ máy và msiexec dịch vụ không bị đụng.
- Tôi có tạo nhầm một tệp rỗng `/home/office/scratchpad_probe.ps1` và đã xoá ngay.

## Ảnh bằng chứng

Thư mục: `/home/office/plans/reports/assets/light-default-hst3-261202/` (23 ảnh JPEG, khoảng 3,1 MB). Tên có tiền tố theo thứ tự: `01-04` trước cập nhật, `05-14` sau cập nhật, `15-17` chọn lại, `18-20` 125%, `early-*` ba khung đầu lần mở đầu của hồ sơ Tối cũ.

## Câu hỏi còn mở

1. Bộ cài nhánh báo 1.0.4.10000 và tên tệp 1.0.4. Đây có phải bản 1.0.5 chưa bump phiên bản không? Ảnh hưởng đến cách gọi bản kiểm.
2. "Chủ đề màu riêng": giao diện chỉ có ba mục Tự động, Sáng, Tối. Chủ đề riêng có nghĩa là một mục khác (ví dụ chủ đề ứng dụng bật bằng "Bật chủ đề ứng dụng", hoặc màu nền tài liệu) không?
3. Hành vi cũ của 1.0.2: chọn Tối trong Tùy chọn không đổi cửa sổ đang mở, cần khởi động lại. Có cần đưa mục này vào ghi chú phát hành không?
4. Trạng thái lẫn trong hộp "Mẹo của ngày" ở 1.0.2 (tiêu đề tối, nội dung sáng) cần được chủ dự án xác nhận bằng mắt trên máy khác.
5. Chế độ Tự động khi Windows tối và các ảnh 125% cần xem lại khi cửa sổ của chủ máy không che màn hình.
6. Chưa kiểm HST5 và chưa kiểm hồ sơ Tự động có chủ đề màu Windows khác.

Status: DONE_WITH_CONCERNS
Summary: Cập nhật 1.0.2 sang nhánh Sáng đạt về cấu hình và phần lớn ảnh; HST3 đã trả về 1.0.2 sạch và khoá console đã nhả.
Concerns/Blockers: Bộ cài báo phiên bản 1.0.4 chứ không phải 1.0.5; ảnh 125% và Windows tối bị che một phần hoặc chưa xem bằng mắt; chủ đề màu riêng không có trong giao diện.
