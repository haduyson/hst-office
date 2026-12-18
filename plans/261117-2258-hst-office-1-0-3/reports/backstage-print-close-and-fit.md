# Trang In của bảng Tệp tin: đóng tài liệu khi trang In đang mở (chặn phát hành 1.0.3) và bảng bị cắt ở 125 %

Cập nhật: 20/11/2026 07:00 (Asia/Saigon). Worktree `/home/wt-103-printfix`, nhánh `fix/backstage-print-fits-1.0.3` (từ
`rc/1.0.3` 582a7e91), SHA cuối **965638e0**. Bằng chứng: `print-close-evidence/` cạnh file này.

## 1. Đóng tài liệu Writer khi trang In đang mở: office crash (chặn phát hành)

- **Nguyên nhân.** Trang In giữ lệnh in chờ (`vcl::PrintJobPanel`) mà không chặn tài liệu (hộp thoại In gốc là modal,
  nên LibreOffice gốc không vào được trạng thái này). Đóng tài liệu Writer khi lệnh in còn chờ → Writer huỷ view với
  lệnh in còn mở → `Application::Abort` (Windows 0xc0000409 fail-fast, KERNELBASE+0xc569a; Linux SIGABRT 134 /
  SIGSEGV 139). Sheets, nút X và Tệp tin › Thoát không bị.
- **Đường gây lỗi của người dùng:** kết thúc phiên Windows (WM_QUERYENDSESSION, AutoRecovery đóng tài liệu, chạy trên
  luồng chính), SIGTERM của systemd/logind trên Linux, `XCloseable.close(True)` từ macro hoặc tiện ích.
- **Trả lời S0.** (1) Sau crash, lần mở sau có đề nghị khôi phục và tài liệu sửa dở quay lại. (2) Bản 1.0.2 phát hành
  cũng crash y hệt (đã chạy lại trên bản phát hành).
- **Sửa** (`hst-backstage-print-job-ends-before-close.patch`): `PrintPageCloseGuard` (XCloseListener) gắn vào khung và
  tài liệu của lệnh in mà trang In nhận. Khi một trong hai được hỏi đóng (`queryClosing`, trước mọi đóng), nó đóng
  bảng Tệp tin, nên lệnh in bị huỷ trước. 3329822b thêm include `XModel3` để clang (Linux) build được.
- **Test:** unit `tests/unit/test_backstage_print_job_ends_before_close.py`. Runtime (đỏ/xanh)
  `tests/runtime/check-backstage-print-close.py` (Windows) và `check-backstage-print-close-linux.py` (gtk3, Xvfb riêng,
  env sạch, kết thúc phiên = SIGTERM tới soffice.bin).

| Ca | Windows đỏ (rc 1782) | Windows xanh | Linux đỏ (rc train-015 .deb) | Linux xanh |
|---|---|---|---|---|
| Kết thúc phiên / SIGTERM, Writer | **crash** 0xc0000409 + dump | đạt | **SIGABRT 134** | đạt |
| close(True) macro, Writer | **crash** exit 255 | đạt | **SIGSEGV 139** | đạt |
| terminate macro, .uno:Quit, X, Ctrl+W, Esc; mọi ca Sheets | đạt | đạt | đạt | đạt |

  - Windows xanh: 26b6 (4ca6968b), đủ ma trận, 0 dump. Linux xanh: q261120-055505-2405 (d2b8a714, đã ghim), 24/24.
  - SHA cuối 965638e0: Windows q261120-065012-fd79, Linux q261120-065016-22ea. Kết quả: mục 4.
- **Ctrl+W trong Writer.** Báo trước đây là "Ctrl+W không làm gì khi trang In có focus". Đây là **lỗi harness, không
  phải lỗi sản phẩm**: Windows từ chối `SetForegroundWindow` của script chưa nhận input, nên phím không tới office.
  Khi check thật sự đưa cửa sổ lên trước (một lần nhấn Shift, rồi AttachThreadInput; Alt thì bật KeyTip và nuốt Esc)
  và mỗi ca dùng hồ sơ mới, Ctrl+W và Esc chạy đúng ngay trên rc 1782. Patch giữ focus (4ca6968b) **đã bỏ** (1c3119cf).
- **Đường nào gọi terminate/close ngoài luồng chính** (S0 hỏi): không có đường nào chạy qua bridge hay luồng phụ.
  - Updater: terminate trong tiến trình, trên luồng chính.
  - pdf_open: chỉ terminate khi không còn khung.
  - Tiện ích Vietnamese-tools: close(True) chỉ trên tài liệu ẩn.
  - AI, banner, heartbeat: không đóng, không terminate.
  - Kết thúc phiên Windows: luồng chính; đây chính là ca crash và đã sửa.

## 2. Bảng In bị cắt ở 125 % trong cửa sổ 1042 px

- **Nguyên nhân.** `BackstageWindow::GetPlacement` chặn mép phải bảng ở mép trái banner, dù bảng bắt đầu dưới dải thẻ
  tài liệu, thấp hơn đáy banner. Kết quả: bảng chỉ rộng 552 px.
- **Sửa** (`hst-backstage-panel-beside-banner.patch`, `sfx2/source/backstage/hstbackstageplacement.hxx`): chỉ chừa
  banner khi banner thực sự chồng lên dải dọc của bảng.
- **Test:** unit `tests/unit/test_backstage_panel_placement.py` (đỏ: 552 thay vì 1014/1032/1356). Runtime
  `tests/runtime/check-backstage-print-fits.py`: 125 %, cửa sổ 1024/1042/1366; nút nằm trong bảng, trạng thái nằm trong
  vùng cài đặt, bảng chạm mép phải cửa sổ.
- Kết quả: mục 4.

## 3. Ribbon 125 % (tạm dừng theo S0)

`hst-ribbon-item-window-fits-toolbox.patch` (nhánh `feat/ribbon-1.0.3`, d2c09f22). Cửa sổ item của ribbon được kẹp
trong vùng trong của toolbox. Ô font tên/cỡ ở 125 % đã nguyên khung và đọc rõ "Ỗng Ửng Ặc Ẫy" (7d45). Graf/Thiết kế bảng
(d6a9), so 100 % từng điểm ảnh và đổi `native_cut` thành thông tin: **chưa làm**. Chỉ vào rc nếu xanh kịp.

## 4. Kết quả trên SHA cuối 965638e0

- Linux q261120-065016-22ea (đã ghim): **24/24 đạt** (`print-close-evidence/linux-green-22ea-965638e0.txt`).
- Windows q261120-082312-9568 (hst4, đã ghim; fd79 hỏng do cây build hst5:s2, không do mã):
  - Ma trận đóng: **42/42 đạt**, 0 dump (`windows-close-green-9568-965638e0.txt`).
  - Fits 125 %: đỏ trên 1782, bảng chỉ rộng 694/712/1036 trong cửa sổ 1024/1042/1366. Xanh trên 9568: bảng chạm mép
    phải ở cả 3 bề rộng, Writer và Sheets, **36/36 đạt**.

## 5. Chạy lại trên gói rc/1.0.3 cuối b1b94421 (của integrator)

- Windows q261120-093429-a902 (hst4), HST5: ma trận đóng **42/42 đạt**, 0 dump; fits 125 % **36/36 đạt**.
- Linux q261120-093423-73bd: check đóng (gtk3, SIGTERM) **24/24 đạt**. Fits trên `gen` (100 %, Xvfb) đạt cả 6 ca, bảng
  chạm mép phải. Trên gtk3, UITest không thấy widget gốc nên check fits không tìm được trang In; đây là giới hạn
  harness.
- Bằng chứng: `print-close-evidence/*a902*`, `*73bd*`.

Status: DONE_WITH_CONCERNS
Summary: crash khi đóng tài liệu Writer từ trang In (chặn phát hành) đã sửa, đỏ/xanh trên Windows và Linux; bảng In không còn bị cắt ở 125 %.
Concerns/Blockers: ribbon 125 % tạm dừng (Graf/Bảng, so 100 %, native_cut); check fits không chạy được trên gtk3 (UITest).
