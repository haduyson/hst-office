# Dàn trang văn bản thuần lớn trong HST Writer (fix/large-text-layout)

Cập nhật 15/11/2026 (agent tiếp quản). Báo cáo phân tích gốc của agent trước vẫn ở lịch sử git của tệp này.

## Kết quả

- **HST4, MSI thật (không overlay), cùng một harness:**
  - 10 MB: từ 42,7 s xuống 23–26 s.
  - 50 MB: từ 1253 s xuống 101–117 s.
  - Số trang trùng khớp với bản gốc: 2471 trang cho 10 MB và 12359 trang cho 50 MB.
- **Crash:** 0 trên 20 lần mở trên MSI thật. Cách đếm là sự kiện WER 1000 khớp đúng pid và đường dẫn ảnh cài đặt của từng lần chạy.
- **Lỗi mới, đã sửa (ddfe1c45):** trong phiên bị ngắt kết nối (disconnected) của kiemtra, Writer đo chiều cao dòng bằng 0. Khi đó phần ước lượng trang làm treo việc mở tệp 10 MB quá 20 phút. Đã thêm điều kiện chặn, và với điều kiện này cả 10 MB lẫn 50 MB đều mở xong trong phiên đó.
- **Linux:** CppunitTest_sw_core_layout PASS (job q261115-002929-6671).
- **Train:** nhánh được nhận, hiện ở trạng thái in-train trong train/1.0.2-013 tại ddfe1c45.

## Số đo trước/sau

Môi trường:

- "Phiên 0 GUI" nghĩa là office chạy có cửa sổ (vclplug_win, Skia) trong phiên SSH.
- Bố cục được tính toàn bộ qua `getRendererCount`, tức là CalcLayout giống như khi in.
- HST4 đồng thời là máy build, nên thời gian có nhiễu.

| Trường hợp | Gốc | 53993f21 (MSI c614) | ddfe1c45 + guard (MSI b4d3) |
|---|---|---|---|
| Phiên 0 GUI, 10 MB | 42,7 s (1 lần) | 25,0–25,7 s (5/5) | 23,3–25,9 s; một lần 59 s khi máy đang build (5/5) |
| Phiên 0 GUI, 50 MB | 1253 s (1 lần) | 99–109 s (5/5) | 101–117 s; một lần 181 s (5/5) |
| Phiên riêng kiemtra (disconnected), 10 MB | 41–44 s, chỉ 1 trang | treo > 1200 s (bị kill) | 46,6–48,1 s, 1 trang (5/5) |
| Phiên riêng kiemtra (disconnected), 50 MB | chưa đo | chưa đo | 203–257 s, 1 trang (5/5) |
| Linux (agent trước), 50 MB | 1249 s | 118 s | không thay đổi logic với văn bản bình thường |

Crash đếm theo WER cho đúng pid và đường dẫn ảnh: gốc 0/2, MSI c614 0/10 (phiên 0), MSI b4d3 0/20 (10 lần phiên riêng, 10 lần phiên 0). Mọi soffice.bin đều thoát với mã 0.

## Crash "Skia copyArea" trước đây: không phải do nhánh

- **Sự kiện WER trong ngày:** ảnh `largetext\after` (overlay) abort 5 lần trong khoảng 19:22–19:31. Ảnh gốc `largetext\ref` cũng abort 2 lần, lúc 17:42 và 18:06. Cả 7 lần cùng chữ ký `ucrtbase.dll 0xc0000409 @0x7f61e`. Báo cáo trước ghi "gốc 0/8" là sai.
- **Dump của 2 lần crash overlay (pid 21092, 17988):** hai stack giống hệt nhau. Bản ghi exception là 0xc0000409 với tham số 7 (FAST_FAIL_FATAL_APP_EXIT), tức `abort()`.
  - Đường gọi: `LayoutManager::AsyncLayoutHdl` → `implts_setStatusBarPosSize` → `Window::ImplPosSizeWindow` → `SkiaSalGraphicsImpl::copyArea` → `privateCopyBits` → `SkiaHelper::makeCheckedImageSnapshot`. Hàm cuối gọi abort khi `makeImageSnapshot(bounds)` trả về null (vcl/skia/SkiaHelper.cxx:656).
  - Trên stack không có frame nào của sw, và dump không nạp module Vulkan, tức Skia chạy chế độ raster.
  - Thời điểm crash là lúc thanh trạng thái dời từ y=699 xuống y=721, trên cửa sổ 1024×745 của phiên 0.
- **Thư mục CrashDumps dùng chung:** `CrashDumps` của kiemtra chứa dump của mọi agent. Các agent csc, hsto9, tb2r, … gây ra rất nhiều crash KERNELBASE khác, nên việc gán crash theo thời gian là không tin cậy.
- **Kết luận:** đây là lỗi vcl/Skia có sẵn, xuất hiện khi chạy GUI ở phiên 0. Nó không liên quan đến bản vá sw và không tái hiện trong 32 lần chạy hôm nay.

## Lỗi trong phiên bị ngắt kết nối (nguyên nhân đã chứng minh)

- **Hiện tượng:** trong phiên riêng của kiemtra (đang disconnected, chạy qua `windows-own-session-task.ps1`), với cả bản gốc và bản sửa:
  - con trỏ ở cuối tài liệu có Y = 0, chỉ có 1 trang và trang hiển thị trắng;
  - "Hello world" đo được rộng 49 đơn vị, trong khi phiên 0 đo được 66.
  - Máy in mặc định giống nhau ở cả hai phiên (Microsoft Print to PDF), nên nguyên nhân nằm ở GDI của phiên disconnected chứ không phải máy in.
- **Cơ chế:** ước lượng của bản vá lấy chiều cao dòng tối thiểu bằng cỡ chữ. Vì vậy nó tạo khoảng 2471 trang, rồi bố cục thật kéo mọi đoạn văn về trang 1, tốn O(đoạn × trang).
- **Bằng chứng:** cùng MSI c614, cùng phiên, 10 MB:
  - `HST_SW_TEXT_PAGINATION=0`: 44 s;
  - bật bản vá: hơn 1200 s.
- **Cách sửa (ddfe1c45):** trong `SwLayHelper::EstimateTextHeight`, nếu thiết bị đo chiều cao dòng nhỏ hơn một nửa cỡ chữ thì tắt ước lượng (`mnTextPageBudget = 0`). Văn bản đó quay về đường bố cục cũ.
  - Với văn bản bình thường, kết quả không đổi; xem bảng ở trên.
  - Người dùng Remote Desktop ngắt kết nối có thể gặp đúng trường hợp này, nên điều kiện chặn này cần thiết.

## Thay đổi nhánh

- **d8593ae1:** merge rc/1.0.2-batch5 vào nhánh. Nhánh trước đó chậm 105 commit và xung đột ở `series`; đã giải quyết bằng cách giữ bản vá ở cuối danh sách.
- **ddfe1c45:** thêm điều kiện chặn ở trên.
- **Kiểm tra:** fresh-apply2 kết thúc 0, `check-authored-lines` không có lỗi.
- **Không** merge hay push gì lên main.

## Build đã dùng

| Job | Nội dung | Kết quả |
|---|---|---|
| q261114-215904-c2d2 | Linux, gói 53993f21 | done |
| q261114-215905-c614 | Windows, MSI 53993f21 | done |
| q261115-000846-b0ab | Windows `--modules sw` | lỗi link: sfx2 của set-as-default không được build lại; đây là giới hạn của `--modules`, không phải lỗi code |
| q261115-002929-6671 | Linux `--test` | PASS |
| q261115-010105-b4d3 | Windows, MSI ddfe1c45 | done; được build riêng để kiểm tra điều kiện chặn theo yêu cầu của coordinator |

## Phòng tái phát

- **Đếm crash:** chỉ đếm theo sự kiện WER khớp pid và đường dẫn ảnh, không dựa vào thư mục CrashDumps dùng chung.
- **Harness:**
  - đo bằng GUI ở phiên 0 kèm `getRendererCount`;
  - kiểm tra phiên riêng với 10 MB để phát hiện lại kiểu treo này.
- **Lỗi Skia:** abort ở `privateCopyBits` khi chạy GUI phiên 0 nên được báo riêng cho người phụ trách vcl.

## Câu hỏi còn mở

- Vì sao GDI trong phiên Windows disconnected trả về chiều cao dòng bằng 0? Lỗi này có từ bản gốc và nằm ngoài phạm vi nhánh này.
- Abort do snapshot Skia trả về null khi chạy GUI ở phiên 0 chưa tái hiện lại được, nên chưa có cách sửa.
- Chưa đo bản gốc với tệp 50 MB trong phiên riêng.
