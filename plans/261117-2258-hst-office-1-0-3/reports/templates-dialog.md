# Hộp thoại Mẫu (Templates), Fontwork, Thuộc tính Bảng (Slides): sập thật hay lỗi của bộ kiểm?

Tác tử: templates-crash-103 (debugger). Ngày 20/11/2026, giờ Asia/Saigon.
Gói đã thử: rc/1.0.3 b1b94421 (Linux .deb q261120-093423-73bd, Windows MSI q261120-093429-a902) và 1.0.2 phát hành
(q261116-120637-0700 / q261116-120638-2af3). Không có bản nhị phân LibreOffice 26.8.3.1 gốc trên máy chủ, nên phần
so với bản gốc làm bằng mã nguồn pristine (`/data/hst-upstream/libreoffice-26.8.3.1-pristine`).

## Kết luận

**Người dùng không gặp lỗi sập này. Đó là lỗi của bộ kiểm (harness artefact), nhưng nó chạm vào một lỗi tiềm ẩn có thật của VCL gốc.**

- Mở và đóng hộp thoại theo đường thật của người dùng thì không sập. Đã thử 3 lần mỗi mô-đun (Writer, Sheets, Slides), trên Linux gen và gtk3, Windows HST3, với cả rc và 1.0.2.
- Lỗi sập chỉ xảy ra khi `hst_dialog_layout_check.py` gửi yêu cầu đóng (X11 `WM_DELETE_WINDOW`, Windows `WM_CLOSE`) vào **tooltip**. Bộ kiểm gửi yêu cầu này tới mọi cửa sổ cấp cao mới xuất hiện, kể cả tooltip. Tooltip hiện lên vì con trỏ chuột đứng giữa màn hình, đúng chỗ hộp thoại mở ra.
- Thông báo "dialog window gone" có nguyên nhân riêng. Bộ kiểm chọn nhầm cửa sổ chờ "Mẫu đang được khởi tạo cho lần sử dụng đầu tiên" của bản gốc. Cửa sổ này tự đóng sau khoảng 1,5 giây.
- Slides › Thuộc tính Bảng không sập. Trên Windows, khi chạy ngay sau Thuộc tính trang chiếu, office **treo** (Not Responding). Lý do: bộ kiểm chèn bảng bằng `DispatchHelper` qua luồng cầu nối (URP).
  - Chèn bảng bằng dispatch trên luồng chính thì đạt.
  - Đây là loại lỗi bộ kiểm đã ghi trong quy tắc chung (19/11). Xem mục 5.
- Lỗi trong VCL là use-after-dispose trong `ImplHandleClose` (vcl/source/window/winproc.cxx): có sẵn trong mã 26.8.3.1 gốc và trong 1.0.2; không bản vá HST nào sửa `winproc.cxx` hay `help.cxx`. Đã viết bản sửa tối thiểu kèm bài kiểm đỏ/xanh trên nhánh `fix/templates-dialog-1.0.3` (chưa merge).

## Bằng chứng

### 1. Đường người dùng: không sập

Hộp thoại mở bằng `UITest.executeDialog`, tức dispatch trên luồng chính, giống bấm menu. Hộp thoại đóng bằng phím
Escape thật (xdotool), hoặc bằng yêu cầu đóng gửi vào **chính hộp thoại**, giống bấm nút X.

| Gói / nền | Mẫu W/S/Sl ×3 | Fontwork ×3 | Bảng Slides ×3 |
|---|---|---|---|
| rc, Linux gen | 9/9 + 5/5 (đóng bằng WM) | 3/3 | 3/3 |
| rc, Linux gtk3 | 9/9 | – | – |
| 1.0.2, Linux gen | 9/9 | 3/3 | 3/3 |
| 1.0.2, Linux gtk3 | 9/9 | – | – |
| rc, Windows HST3 (WM_CLOSE vào hộp thoại) | 9/9 | 3/3 | 3/3 |

Linux: qua `no-hst-telemetry.sh`, Xvfb riêng, hồ sơ mới. Windows: phiên kiemtra, khoá console, môi trường sạch, python của chính gói.
1.0.2 trên Windows chưa chạy (bộ chạy của tôi treo vì pipe, đã dừng).

### 2. Gửi đóng vào tooltip: sập ngay, xác định được

Thí nghiệm `exp_close.py` / `tpl_cases.py tooltip`. Kết quả "1/1 sập" nghĩa là sập ở lần thử đầu tiên. Ở lần chạy 1.0.2 Fontwork, lần đầu chưa có tooltip, nên sập ở lần thứ hai.

| Gói / nền | Mẫu | Fontwork |
|---|---|---|
| rc, gen | 1/1 sập | 1/1 sập (cả chế độ "đóng tất cả") |
| 1.0.2, gen | 1/1 sập | sập ở lần thử thứ 2 |
| rc, Windows HST3 | – | 1/1 sập (office biến mất) |

So sánh: gửi đóng **chỉ vào hộp thoại** thì không sập (5/5 Mẫu, 3/3 Fontwork).

Backtrace (gdb gắn vào soffice.bin của rc). Giống hệt ở mọi lần sập của bộ kiểm và của thí nghiệm:
```
SIGSEGV in vcl::Window::ImplGetWindow() const        (libmergedlo +0x3558644)
#1/#2 winproc.cxx (ImplHandleClose ← ImplWindowFrameProc)
#3-5  libvclplug_genlo (X event: ClientMessage WM_DELETE_WINDOW)
#7    Dialog::Execute (Mẫu)  |  Application::Execute (Fontwork, không modal)
```
Log: `/data/hst-agents/templates-crash-103/run/{exp-rc-tooltip,loop-g100-3,loop-g125-3,loop-fw-*,cases-rc-fw-*,cases-r102-*}.gdb.*.log`.

**Chạy lại chính bộ kiểm** (rc, gen, 3 lần mỗi mức): Mẫu sau Tùy biến, ở 100 % và 125 %: 2 lần "dialog window gone", 1 lần SIGSEGV
(tóm tắt ghi "office ended: cannot get value ServiceManager", đúng như phase 14). Fontwork: 6/6 SIGSEGV, cùng chữ ký.
Windows HST3: bộ kiểm tái hiện "office ended: illegal object given!" (Fontwork) và "dialog window gone" (Mẫu).

### 3. Cơ chế lỗi (mã 26.8.3.1 gốc)

`ImplHandleClose` (winproc.cxx:2254) chạy như sau:
1. Nó kết thúc popup và gọi `ImplDestroyHelpWindow(false)`.
2. Nếu yêu cầu đóng nhắm vào khung (frame) của tooltip, thì cửa sổ được đóng chính là `ImplBorderWindow` của `HelpTextWindow`. Bước 1 đã dispose cửa sổ đó, vì `VclPtr` trong `ImplWindowFrameProc` chỉ giữ cho đối tượng còn tồn tại.
3. Dòng `pWindow->ImplGetWindow()` (2286) sau đó đọc `mpWindowImpl`, lúc này đã là null, và gây SIGSEGV.

Một trình quản lý cửa sổ thật không gửi `WM_DELETE_WINDOW` tới tooltip (cửa sổ override-redirect, không có nút X). Alt+F4 cũng đi tới cửa sổ đang có tiêu điểm chứ không tới tooltip. Vì vậy người dùng không chạm được vào đường này. Chỉ phần mềm bên ngoài gửi WM_CLOSE vào HWND của tooltip mới gây ra nó.

### 4. "dialog window gone": chọn sai cửa sổ (Mẫu)

`Platform.wait_new` trả về danh sách lấy **trước** lúc ngủ 2 giây, và `run_case` lấy `new[-1]`.
- Ở hồ sơ mới, cửa sổ mới đầu tiên là `WaitWindow_Impl` (`doctemplates.cxx:467`, "Mẫu đang được khởi tạo cho lần sử dụng đầu tiên.", 279×46, ROOT_PANE); nó biến mất ở giây 1,8.
- Hộp thoại "Mẫu" (vai trò DIALOG) xuất hiện sau đó, cùng một tooltip (vai trò TOOL_TIP).

Nhật ký: `/data/hst-agents/templates-crash-103/run/dbg.log`, ảnh `run/dbg2/transient.png`. gtk3 không bị vì bộ kiểm dùng AT-SPI.

Trên Windows còn một điểm: nếu `close_hwnd` không đóng được, bộ kiểm gọi `endExecute()` trên cả cửa sổ không phải hộp thoại. Đây là nguồn khả dĩ của "illegal object given!" (chưa chứng minh riêng). Ngoài ra, mọi ngoại lệ ngoài `measure()` đều bị ghi thành "office ended".

### 5. Slides › Thuộc tính Bảng (Windows 100 %)

Đường người dùng đạt 3/3 (rc và 1.0.2 Linux gen, rc Windows HST3). Bộ kiểm trên Windows chạy Chèn bảng → Thuộc tính Bảng: đạt.
Bộ kiểm trên Windows có Thuộc tính trang chiếu đứng trước Thuộc tính Bảng: 3/3 lần treo.
- `soffice.bin` báo `responding=False`, slide không có bảng, không hộp thoại nào mở. Ảnh: `/data/hst-agents/templates-crash-103/win/shots/chk-rc-d-hang.png`.
- Ở phase 13, bộ chạy của họ ghi việc này thành "Binary URP bridge disposed".

Thí nghiệm phân biệt (Windows; trước đó mở/đóng Thuộc tính trang chiếu 2 lần): chèn bảng qua `DispatchHelper` từ luồng cầu nối
(như `setup_document` của bộ kiểm) thì treo; chèn bằng `UITest.executeCommandWithParameters` trên luồng chính thì 2/2 đạt. Linux gen không treo cả hai cách.

Kết luận: đây là lỗi của bộ kiểm (dispatch qua luồng cầu nối chạy đua với luồng chính). Chưa lấy được dump của luồng treo. Không có bản sửa sản phẩm.

## Đề xuất sửa bộ kiểm (cho chủ sở hữu tests/runtime/hst_dialog_layout_check.py)

1. `wait_new`: sau khi ngủ, lấy lại danh sách cửa sổ. Chọn cửa sổ có vai trò DIALOG/ALERT còn tồn tại. Bỏ qua TOOL_TIP (64) và các cửa sổ đã biến mất.
2. `close()`: chỉ gửi yêu cầu đóng tới hộp thoại đã chọn và các cửa sổ DIALOG/ALERT khác. **Không bao giờ** gửi tới TOOL_TIP, vì tooltip tự mất cùng hộp thoại.
3. Windows: chỉ gọi `endExecute` khi queryInterface ra `XDialog`.
4. `run_case`: chỉ ghi "office ended" khi kiểm tra cầu nối (bridge) thấy chết thật. Ghi lỗi của bộ kiểm riêng.
5. `setup_document`: mọi dispatch chuẩn bị (InsertTable, InsertGraphic, Copy...) phải chạy trên luồng chính, qua `UITest.executeCommandWithParameters`. Không dùng `DispatchHelper` qua cầu nối.
6. Tuỳ chọn: đặt con trỏ ra góc màn hình trước khi mở hộp thoại để tooltip không hiện. Trên Xvfb thì `xdotool mousemove 0 0`.

## Bản sửa VCL (nhánh fix/templates-dialog-1.0.3, gốc b1b94421, ĐÃ PUSH, CHƯA MERGE)

- `hst-vcl-help-window-close-request-test.patch` (bài kiểm đỏ):
tệp mới `vcl/qa/cppunit/HstHelpWindowClose.cxx` (HST-owned) + 2 dòng trong `vcl/CppunitTest_vcl_lifecycle.mk` (có external harfbuzz cho `salframe.hxx`).
  Bài kiểm hiện một tooltip, gửi `SalEvent::Close` vào khung của nó, rồi kiểm: tooltip đã dispose, cửa sổ cha còn, không sập.
- `hst-vcl-help-window-close-request.patch` (bản sửa): `if (bWasPopup || pWindow->isDisposed()) return;` trong `ImplHandleClose`.
  Hook: 2 dòng trong tệp LO; logic HST-owned: 0 dòng (chỉ tệp kiểm).
- Hai patch thêm ở cuối series. `patch --fuzz=0` áp sạch, vì không patch nào khác sửa các tệp này.
- Commit (không force-push): 2b9438cb test, edee5676 fix, 4334486a và 9124fbe5 sửa bài kiểm. Nhánh dùng một lần `build/templates-dialog-red`: series bỏ dòng sửa, để chạy đỏ.
- Build/test (VM103, `--modules vcl --test CppunitTest_vcl_lifecycle`):
  - lần 1, q261120-225646-b291 / q261120-225649-e593: lỗi biên dịch thiếu `hb.h`, đã sửa;
  - lần 2, q261120-231324-5311 / q261120-231328-07cf: cả hai đều "quick help window was not created", vì khung tooltip thuộc border window; đã sửa cách tìm;
  - lần 3:
    - **đỏ** q261120-232933-bf25 (b0d2761d): SIGSEGV `vcl::Window::ImplGetWindow` ← `ImplHandleClose` ← `ImplWindowFrameProc`. Offset trùng hệt với lần sập ở sản phẩm (+0x3558644 / +0x356e31d / +0x356c6e5).
    - **xanh** q261120-232935-9b8c (9124fbe5): CppunitTest_vcl_lifecycle PASS, 10 bài.

Kiểm lại trên máy thật sau bản sửa: chưa làm, vì cần gói. Ưu tiên thấp, vì đường người dùng vốn không sập.

## Môi trường / dọn dẹp

- Đã dừng mọi Xvfb (:271–:290) và soffice tôi khởi động. Khoá console HST3 đã trả.
- Đã xoá `D:\hst-test\tplcrash` (HST3), bản giải nén trên máy chủ và worktree `/home/wt/templates-crash-103`. Còn 15 MB log/công cụ ở `/data/hst-agents/templates-crash-103/`.
- Telemetry: mọi lần chạy Linux đều đi qua `no-hst-telemetry.sh`. HST3 đã chặn host này sẵn.

Status: DONE_WITH_CONCERNS
Summary: Cả ba ca ở rc/1.0.3 đều là lỗi của bộ kiểm, người dùng không gặp. Lỗi sập ở Mẫu và Fontwork xảy ra vì bộ kiểm gửi WM_DELETE_WINDOW/WM_CLOSE vào tooltip, chạm một lỗi use-after-dispose có sẵn trong VCL gốc (có cả ở 1.0.2). "dialog window gone" là do bộ kiểm chọn nhầm cửa sổ chờ lần đầu. Bảng Slides treo vì bộ kiểm dispatch qua luồng cầu nối. Bản sửa VCL 2 dòng kèm bài kiểm đỏ/xanh nằm trên fix/templates-dialog-1.0.3, chưa merge.
Concerns/Blockers:
- Bộ kiểm cần sửa theo các mục 1–5. Chủ sở hữu tests/runtime (phase 09/15) quyết định; tôi không sửa vì không phải tệp của tôi.
- Bản sửa VCL là tuỳ chọn: chỉ bảo vệ trước công cụ bên ngoài gửi WM_CLOSE vào tooltip.
  - Lựa chọn của S0: (a) đưa vào 1.0.3, rủi ro thấp, 2 dòng; (b) để sau 1.0.3.
  - Chưa kiểm trên gói, chưa build Windows.
- 1.0.2 trên Windows chưa chạy lại sau khi bộ chạy của tôi bị treo (lỗi pipe, đã dừng). 1.0.2 trên Linux đã cho thấy lỗi có sẵn.
- Không có bản nhị phân LibreOffice 26.8.3.1 gốc, nên phần so với bản gốc chỉ dựa trên mã nguồn.
- Treo khi dispatch qua luồng cầu nối trên Windows chưa có dump.
