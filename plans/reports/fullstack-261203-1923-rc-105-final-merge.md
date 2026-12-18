# rc/1.0.5-test: gộp cuối, build MSI Windows và kiểm trên HST5 (03/12/2026)

## Kết quả chính

- Đầu rc cuối trên origin là **`c6dfde8f`**: commit trợ giúp "chẵn" của điều phối, đặt trên `035bc7cb` của tôi.
- MSI đã build và kiểm là bản của **`035bc7cb`**. `c6dfde8f` chỉ thêm 2 dòng trong `extensions/hst-vietnamese-tools/help/tien-ich-tieng-viet.html`, không đổi mã hay patch.
- MSI: `/data/hst-build-queue/out/q261203-200302-7da7/HSTOffice_1.0.5-beta.1_Win_x86-64_en-US_vi.msi`, 255 266 816 byte.
  - SHA256 `15d63da9a39cdb201b24b925476de93951ef18ab40dbe3e8bd4bf6e6f9ee6225`, khớp `SHA256SUMS` và khớp bản chép lên HST5.
  - Job đã `pin` để không bị dọn.
- Kiểm trên HST5 (admin image): mở/đóng ba ứng dụng, khôi phục, HST PDF và in đạt hết. Ribbon chỉ lỗi ở các mục ≤ 50 ms đã hoãn sang 1.0.6. Start Center chỉ đạt phần thao tác; phần MSAA và phần đo kéo cuộn/đổi cỡ chưa có kết quả, vì lỗi của bộ kiểm.
- **Chưa chạy:** trộn thư, chẩn đoán treo, chạy lại Start Center (run-e) và đo Start Center (run-f). Lượt đầu lỗi kịch bản. Lượt chạy lại chờ khóa HST5 gần 1 giờ (`debugger-scroll52` giữ từ 21:45) nên tôi đã dừng chờ để nộp báo cáo.

## 1. Gộp nhánh (merge --no-ff, worktree `/home/wt/rc-105-final`, đã gỡ)

| # | Nhánh @ commit | Merge | Ghi chú |
|---|---|---|---|
| 1 | `feat/start-center-1.0.5` @ `3ebc1eb6` | `e5a250b9` | Không xung đột. `series` thêm `hst-start-center-chrome.patch`, `hst-start-center-search.patch`. |
| 2 | `fix/ribbon-stable-tab-switch-1.0.5` @ `e15db8de` | `b1f9ac46` | Xung đột `series` (nhánh chèn 3 patch sau `hst-ribbon-stable-tab-switch.patch`). Giữ cả hai bên; 3 patch ribbon (`tab-accessible-selection`, `plus-tab-window-geometry`, `autorecovery-deferred-registration`) đặt **cuối series**. Chỉ `plus-tab-window-geometry` và `start-center-chrome` cùng đụng `vcl/win/window/salframe.cxx`, ở hai hunk cách nhau (1694 / 1709). Cả hai áp không fuzz. |
| 3 | `test/text-vcenter-sidebar-narrow-1.0.5` @ `f2437481` | `dea954d8` | Chỉ tests. |
| 4 | `feat/hst-pdf-images-pages-1.0.5` @ `6a016e02` | `8a74d82b` | D1 (hỏi trước khi trích trang tệp có bảo vệ). Chủ dự án duyệt làm trong 1.0.5; nhánh đã nghiệm thu trên HST5. |
| 5 | `feat/sheets-developer-views-1.0.5` @ `0883a5d1` | `a7627df1` | Chỉ tài liệu nghiệm thu và ảnh. |
| 6 | `feat/start-center-1.0.5` @ `15fe95ed` (theo chỉ thị điều phối) | `035bc7cb` | Sửa link macOS trong `hst-start-center-scene` / `smooth-scroll-resize`. |

Push: `ef13c6a6..a7627df1..035bc7cb`, chỉ fast-forward. Điều phối sau đó thêm `c6dfde8f`.

### Nhánh `--no-merged` còn lại, không gộp

- `feat/start-center-1.0.5-chrome` và `-search`: đã nằm trọn trong `feat/start-center-1.0.5`.
- `chore/test-console-lock`: công cụ kiểm thử, không phải mục trong plan 1.0.5. Tôi chỉ dùng bản lấy từ nhánh, không gộp. Cần chủ dự án quyết có gộp không.
- `fix/save-as-template-1.0.5-red`, `fix/inline-picture-enter-1.0.5-red`, `fix/paste-keep-source-look-1.0.5-red`: nhánh test "đỏ" trước khi sửa. Bản sửa (nhánh không có `-red`) đã có trong rc. Không gộp.
- `build/coat-list-hover-cost*-diag`: chẩn đoán, có ghi "not for merging".
- `diag/*`: không đụng.
- Các nhánh nêu trong đề bài đều đã có trong rc trước lượt này: `backstage-print-clipped`, `sheets-parity`, `bootstrap-error-dialog`, `hang-diagnostics`, `text-vertical-centering`.

### Kiểm chuỗi patch

- Áp tiến 608 patch trên bản sao các tệp bị chạm, lấy từ `/data/hst-upstream/libreoffice-26.8.3.1`. Không copy cả cây.
- So với rc cũ `ef13c6a6`: không có lỗi hay fuzz mới. Vài lỗi `.ui`/`.po` có sẵn ở cả hai, do lớp overlay của build thật.
- Không patch đổi nào chạm `.ui`: phần `.ui` của `hst-pdf-pages-images.patch` y hệt bản cũ. Vì vậy không chạy gla11y.
- Unit (`tests/unit`, 427 tệp): 421 đạt, 6 lỗi. Cả 6 lỗi y hệt trên `ef13c6a6`, nên không do lượt gộp:
  - 4 test "patch X phải cuối series / sau mọi patch app.cxx": `crash_handler_bounded_flush`, `crash_recovery_ui_watchdog`, `light_appearance_default`, `pdf_pages_images_patch`;
  - `hst_icon_frame_set`: thiếu cây pristine;
  - `mail_merge_design`: thiếu `XCallback`, môi trường dev.
- Build `q261203-200302-7da7`: done, log 0 cảnh báo.

## 2. Vì sao build trên slot hst5 hỏng (q261203-200034-5712)

- Tôi đã huỷ job `q261203-194700-e853` (a7627df1) khi job đang chạy trên `hst5:D:\hst-build`, để build lại trên 035bc7cb. Job hủy kết thúc 20:00:37.
- Lúc huỷ, `hst4-tree.sh` đã xoá `.hst-key` của stage ("stage is only trusted again once this run completes"). Vì vậy job kế tiếp `5712` (20:00:50) phải chạy "full update" và gặp lỗi:

  ```
  [tree 20:01:06] full update (clean=0)
  rm: cannot remove '/cygdrive/d/hst-build/stage/lo/icon-themes': Directory not empty
  FAILED line 102: rm -rf "$STAGE"
  ```

  Nhiều khả năng tiến trình của job vừa huỷ vẫn đang giữ hoặc ghi tệp trong stage lúc đó.
- Chạy lại ngay (`7da7`, 20:03) thì "full update" xoá được stage, dựng lại từ pristine, rồi cập nhật `lo` bằng so nội dung (`rsync -c`). Job thành công.
- Như vậy đây **không** phải lỗi "stage không cập nhật tệp do patch tạo" như ở slot s2 (`hst-own-titlebar.cxx` cũ). Ở đây là xung đột giữa job vừa huỷ và job kế tiếp trên cùng slot. Không cần `--clean`.
- Đề xuất: dispatcher chờ cây tiến trình của job huỷ dừng hẳn trước khi giao slot cho job khác. Tôi chưa sửa build-infra.

## 3. Kiểm Windows trên HST5

Cách làm:
- Không đụng bản HST Office đã cài trên máy. Bản thử là ảnh quản trị `msiexec /a` (mã 0) vào `D:\hst-test\rc105-final\inst`.
- Các lượt UI đều qua `console_lock.py run hst5 fullstack-rc105-final` (khóa console và khóa desktop): 21:16–21:18, 21:18–21:24, 21:24–21:38, 21:38–21:44. Mỗi lượt nhả khóa khi xong.
- Tỉ lệ 100 % (96 DPI) từ đầu đến cuối, không đổi lần nào.
- Không dùng HST3, HST1, HST4.

Bằng chứng: `plans/reports/assets/rc-105-final-261203/`.

| Mục | Kết quả | Chi tiết |
|---|---|---|
| Mở/sửa/lưu/đóng/mở lại Writer, Sheets, Slides; thoát office | **Đạt 14/14** | Không còn dialog sót lại, không còn soffice.bin của profile. Ảnh `*-new.png`, `*-reopened.png`. |
| Ribbon: chuyển tab (`check-windows-ribbon-stable-tab-switch.py`, nền sáng) | **Đạt, trừ mục hoãn** | 97 mục, 16 FAIL, tất cả là "new document shown within 50 ms" (152–210 ms), mục đã hoãn 1.0.6. MSAA lần chuyển đầu đạt. |
| Ribbon: nút "+" | **Đạt** | Thẻ mới vào cùng cửa sổ, phóng to phủ vùng làm việc (`zoomed`, rect −8,−8,1928,1040), MSAA báo "Chèn". Ảnh `ribbon-plus.png`. |
| Khôi phục: tài liệu tạo sau cùng / 5 tab (`check-recovery-kill-windows.py --only tabs`, `--only first`) | **Đạt 3/3 + 3/3** | Năm tài liệu đều được khôi phục; bản sao đầu có trong 45 s. |
| HST PDF ảnh↔PDF, sửa trang, D1 (`check-windows-pdf-page-edit.py`) | **Đạt 19/19** | Fixture tự tạo: PDF 6 trang, bản AES-128 cho phép chép, mẫu cấm chép của patch, 4 ảnh. Ảnh `100-1` … `100-6`. |
| In (backstage) với Writer, Sheets, Slides (`check-backstage-print-dialogs-windows.py`) | **Đạt 70/0** | Kiểm ở cửa sổ thường và phóng to. Dialog Thuộc tính và Thêm tùy chọn thuộc cửa sổ tài liệu, nằm trong vùng làm việc, kéo được, đóng được. |
| Start Center: thanh tiêu đề, ô tìm (`sc_chrome_check.py`) | **Đạt 26/31, 5 mục MSAA chưa kết luận** | Đạt: NCHITTEST, phóng to/khôi phục, kéo và nhấp đúp thanh tiêu đề, Win+Left, Escape, gõ Telex "Tiếng Việt", Ctrl+A/C/X/V/Z. 5 mục MSAA (nút thanh tiêu đề, ô tìm, F10/Alt hiện menu, giá trị ô tìm) FAIL vì thiếu `sc-msaa.ps1` của bộ kiểm (MSAA trả rỗng), không do bản build. Lượt chạy lại (run-e) đã có sẵn tệp này nhưng chưa chạy. |
| Start Center: kéo cuộn, đổi cỡ (`scm_measure.py`) | **Chưa có kết quả** | Khởi động được hai lần (cửa sổ hiện sau 1,4–2,5 s). Bộ đo dừng ở "screen not composing" vì màn hình console không compose. Cần chạy lại với `--printwindow` (run-f, đã chép lên máy). |
| Trộn thư, tên thứ/tháng (`check-mail-merge-date-names.py`) | **Chưa chạy** | Lượt đầu: lỗi kịch bản (`.cmd` tạo sẵn thư mục `--out`, script `os.makedirs` báo đã tồn tại). |
| Chẩn đoán treo sendmessage và section (`check-hang-diagnostics.py`) | **Chưa chạy** | Cùng lỗi kịch bản như trên. |

## 4. Cần người xem

- Ảnh HST PDF `100-3-tao-pdf-tu-anh.png`, `100-5-hoi-trich.png`, `100-6-cam-trich.png`: chữ tiếng Việt và nút trên hộp thoại.
- Ảnh ribbon `ribbon-first-switch-chen.png`, `ribbon-plus.png`, và ảnh mở/đóng ba ứng dụng.
- Start Center: menu F10/Alt và trình đọc màn hình. Cần MSAA chạy lại, hoặc người xem bằng NVDA.
- Chẩn đoán treo: nút "Xem nội dung sẽ gửi" (như các lượt trước).

## 5. Trạng thái máy và dọn dẹp

- Khóa: không giữ khóa nào. Tiến trình chờ khóa của run-e đã dừng bằng SIGTERM trước khi lấy được khóa; khóa của `debugger-scroll52` không bị đụng.
- HST5 còn `D:\hst-test\rc105-final`, để chạy tiếp run-e/run-f. Thư mục gồm: MSI, `inst` (ảnh quản trị), `repo/tests/runtime`, `h`, `fx`, `out`, `work`, `run-a..f.cmd`. Xoá được khi xong.
- Không có tiến trình soffice nào của tôi còn chạy: mỗi bộ kiểm tự dừng office của profile mình.
- `C:\hst-test\scm\chrome\sc-msaa.ps1` của tác tử Start Center chỉ được sao sang thư mục của tôi, không sửa.
- Worktree `/home/wt/rc-105-final` đã gỡ (đã push). Worktree cũ `/home/wt/rc-105-test` (nhánh local `rc/1.0.5-test` @ be2fe228, cũ) của tác tử khác: không đụng.
- Không đổi main, VERSION, tag/release, nhánh diag/*. Không chạy macOS workflow.

Status: DONE_WITH_CONCERNS
Summary: Đầu rc cuối c6dfde8f. MSI kiểm trên 035bc7cb (q261203-200302-7da7, SHA256 15d63da9…6225). Trên HST5, mở/đóng ba ứng dụng, ribbon (trừ mục ≤ 50 ms đã hoãn), "+", khôi phục, HST PDF và in đều đạt. Trộn thư, chẩn đoán treo, MSAA và đo cuộn/đổi cỡ của Start Center chưa có kết quả.
Concerns: run-e/run-f chưa chạy vì HST5 bị khóa; dispatcher giao slot ngay khi job huỷ chưa dừng hẳn; 4 unit test "patch phải cuối series" luôn đỏ trên nhánh tích hợp.

## Câu hỏi mở

1. Có chạy tiếp run-e (trộn thư, treo ×2, Start Center MSAA) và run-f (đo cuộn/đổi cỡ) trên HST5 khi máy rảnh không? Mọi thứ đã sẵn trong `D:\hst-test\rc105-final`; chỉ cần `console_lock.py run hst5 <tên> 90m -- remote.py hst5 ui 'D:\hst-test\rc105-final\run-e.cmd' --timeout 3000`, rồi làm tương tự với run-f.
2. Có gộp `chore/test-console-lock` vào rc/main không? Công cụ này đang được mọi tác tử dùng.
3. Bốn unit test đòi patch của mình phải nằm cuối `series` luôn đỏ trên nhánh tích hợp. Có sửa các test này để chấp nhận patch đứng sau mà không đụng cùng tệp không?
4. Có sửa dispatcher để chờ tiến trình của job huỷ dừng hẳn trước khi giao slot không?

## Cập nhật 23:30: run-e và run-f (theo trả lời của điều phối)

- Khóa HST5: chờ từ 22:47 theo hàng, không break khóa của `debugger-scroll52`. Lấy được khóa lúc 23:18; giữ đến 23:26 (run-e) và 23:26–23:28 (run-f), nhả sau mỗi lượt.
- Bản kiểm: cùng ảnh quản trị MSI `15d63da9…6225` (035bc7cb).
- Tỉ lệ màn hình: 100 % suốt, không đổi; `AppliedDPI` = 96.

| Mục | Kết quả | Chi tiết |
|---|---|---|
| Trộn thư, tên thứ/tháng (`check-mail-merge-date-names.py`) | **Đạt 3/3** | "Thứ Năm \| T5 \| Tháng Ba \| Thg3", "Thứ Ba \| T3 \| Tháng Mười Hai \| Thg12", "Thứ Hai \| T2 \| Tháng Giêng \| Thg1". |
| Chẩn đoán treo, kiểu sendmessage | **Đạt** | Phát hiện treo sau khoảng 25 s; taskkill lúc 85 s; mở lại; bản xem trước báo cáo đạt; không có đường dẫn ổ đĩa hay thư mục người dùng. Ảnh `hang-win-01-SALSUBFRAME.png` (hộp hỏi gửi), `hang-win-02-SALFRAME.png`. Không bấm Gửi. |
| Chẩn đoán treo, kiểu section | **Đạt** | Cùng các bước như trên. |
| Start Center: thanh tiêu đề, ô tìm, MSAA (`sc_chrome_check.py` có thêm `sc-msaa.ps1`) | **Đạt 31/31** | Đạt cả 5 mục MSAA còn thiếu ở lượt đầu: nút thanh tiêu đề, ô tìm có tên, F10 hiện menu đọc được, Alt hiện menu, giá trị ô tìm "Tiếng Việt". Ảnh `sc-p100-*.png`. |
| Start Center: kéo cuộn, đổi cỡ (`scm_measure.py --printwindow`) | **Không đo được, cần người xem** | Khởi động đạt: cửa sổ hiện sau 1,41 s, vẽ xong 1,74 s, không có lần chặn trên 50 ms. Bộ đo vẫn dừng ở bước "screen not composing": khi rê chuột lên mục, ảnh chụp trước và sau giống nhau, kể cả với PrintWindow. Bộ đo được viết trước khi scene vẽ thẳng lên surface Skia (`7f83a2cb`), nên nhiều khả năng chụp GDI không thấy được khung hình của scene. Không phải bằng chứng lỗi của bản build, nhưng cũng chưa có số kéo cuộn/đổi cỡ. Cần người kéo cuộn và đổi cỡ trên HST5, hoặc dùng bộ đo Desktop Duplication (DXGI) như bộ kiểm ribbon. |

- `sc-msaa.ps1`: thư mục harness trong `plans/reports/assets/start-center-chrome-search-261203/harness/` không có tệp này. Tôi sao bản `C:\hst-test\scm\chrome\sc-msaa.ps1` của agent Start Center sang thư mục của tôi, không sửa bản gốc.
- Dọn: đã xoá `D:\hst-test\rc105-final` (lúc xoá không còn tiến trình nào chạy từ thư mục này). Không giữ khóa nào. Bằng chứng ở `assets/rc-105-final-261203/`.

### Tổng kết sau cập nhật

Mọi mục kiểm Windows đều đạt, trừ hai chỗ. Thứ nhất, ribbon còn các mục "≤ 50 ms" đã hoãn sang 1.0.6. Thứ hai, kéo cuộn và đổi cỡ Start Center chưa có số đo vì bộ đo không đọc được khung hình của scene, nên cần người xem.

Status: DONE_WITH_CONCERNS
Summary: run-e đạt hết: trộn thư 3/3, treo ×2, Start Center 31/31. run-f không đo được kéo cuộn/đổi cỡ vì giới hạn của bộ đo. HST5 đã dọn, ở 100 %.
Concerns: kéo cuộn/đổi cỡ Start Center cần người xem hoặc bộ đo DXGI.

### Câu hỏi mở (bổ sung)
5. Có cần viết lại bộ đo kéo cuộn/đổi cỡ Start Center bằng DXGI Desktop Duplication, hay để chủ dự án tự kéo thử trên HST5/HST3?
