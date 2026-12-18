# Gộp rc cuối HST Office 1.0.5: kết quả

**Trạng thái: DONE_WITH_CONCERNS.** Phần gộp, đẩy nhánh, build Windows, Linux và macOS đều đạt. Phần kiểm GUI trên HST5 chỉ làm được một phần.

- Đầu rc: `rc/1.0.5-test` @ `a36fab3ffee0bc8555b722d9ecf947e2b2f1723e`. Đẩy fast-forward `c6dfde8f..a36fab3f`, không force-push, không gộp vào main.
- MSI: `/data/hst-build-queue/out/q261204-030725-06c2/HSTOffice_1.0.5-beta.1_Win_x86-64_en-US_vi.msi`, build trên slot hst5, SHA-256 `e35a4ee66cfaeabba2dec7f71c29cbc81ebd3d006d44fbf0f7b05b858c9bf8d5`.
- Linux: job `q261204-030542-a33c` (vm103) đạt. Đủ 615/615 patch của series đều áp được. Gói `.deb` có SHA-256 `d6bfaaa6f66fc125d113d8d19d18848c12cef000c9f558d632e2ebc1acbc8283`; SHA của `.rpm` và AppImage nằm trong `SHA256SUMS` cùng thư mục.
- macOS: run **47192197617** (mode=full, ref rc/1.0.5-test @ a36fab3f) đạt. arm64 success sau 48 phút, x86_64 success sau 1 giờ 34 phút. Job `sign` tự bỏ qua (skipped).
- VERSION giữ nguyên `1.0.5`. Không đổi mặc định AutoCorrect: patch ribbon-switch ghi rõ "The default is not changed (off)", và lúc gộp tôi không sửa patch nào.

## Các lần gộp (merge commit thường)

| # | Nhánh | Commit gộp | Xung đột |
|---|---|---|---|
| 1 | feat/small-items-1.0.5 @ 47dd2138 | c933a85b | `series` |
| 2 | fix/scroll-ghost-52-1.0.5 @ 69be2f1e | 6d67a598 | `series` |
| 3 | feat/feature-search-keywords-1.0.5 @ 805e4ceb | cd301c64 | `series` |
| 4 | feat/autocorrect-options-1.0.5 @ ac8ca6dd | a36fab3f | `series`, `FeatureSearch.xcu` |

- `series`: giữ nguyên toàn bộ phía rc, các patch mới nối vào cuối theo thứ tự nhánh: file-dialog-save-prompts-vi, sheets-calc-error-empty-nested-arrays, sw-scroll-whole-pixels, feature-search-rank-bonus, autocorrect-list-undo, autocorrect-ribbon-switch, autocorrect-options-button. Ba patch autocorrect giữ đúng thứ tự undo → ribbon-switch → options-button. Bảy patch mới không sửa trùng file với nhau, cũng không trùng file với các patch rc đứng sau điểm tách nhánh.
- `FeatureSearch.xcu`: giữ cả hai phía. Nhóm Keywords lệnh thông dụng (bold … commandpopup) đứng trước, sau đó là 2 node `autolistwhiletyping` và `onlineautoformat` ở cuối Keywords. XML hợp lệ, không có tên node trùng.

## Unit test (tests/unit, `python3 -m unittest discover`)

- Baseline rc c6dfde8f: 3519 test, 4 FAIL, 2 ERROR.
- Sau khi gộp (a36fab3f): 3532 test, đúng 4 FAIL và 2 ERROR như baseline. 13 test mới (keywords, save prompts, #CALC!, ux) đều qua, kể cả các test về series, FeatureSearch, keywords, ribbon và tiếng Việt.
- Bốn test "patch phải đứng cuối series" đã hỏng **từ trước, không do tôi gây ra**:
  - `test_crash_handler_bounded_flush`, `test_crash_recovery_ui_watchdog` và `test_light_appearance_default` hỏng vì `hst-desktop-bootstrap-error-message.patch` (đã có trên rc) sửa lại `desktop/source/app/app.cxx`.
  - `test_pdf_pages_images_patch` đòi `series[-1] == hst-pdf-pages-images.patch`. Trên baseline patch cuối là autorecovery-deferred-registration, tức test đã hỏng sẵn; sau khi gộp patch cuối là autocorrect-options-button.
  - Không có test nào đòi một patch mới phải đứng cuối, nên tôi không đổi thứ tự các patch cũ.
- Hai ERROR có sẵn từ trước: `test_hst_icon_frame_set` (thiếu colibre_svg trong cây pristine) và `test_pdf_open` (TerminationVetoException không phải kiểu exception).

## Build Windows: ghi chú về slot

Job đầu `q261204-030539-4306` bị dispatcher xếp vào hst4. Thực tế hst4 không còn hold (drain.json: state done, hold false từ 01:39), nhưng đã lỗi mt.exe c101008d ở xmlsecurity.dll 6 lần liên tiếp. Tôi khóa tạm slot hst4 (khi đó không ai giữ khóa) có ghi lý do, hủy job của mình rồi gửi lại. Job mới chạy trên hst5, sau đó tôi mở khóa hst4 ngay, theo đúng tiền lệ 22:50 ngày 03/12. Không phá khóa của ai.

## Kiểm trên HST5 (console_lock owner `fullstack-rc-final-105`, đã nhả khóa, màn hình trả về 100%)

- Cài: dùng `msiexec /i` từ `D:\hst-test\inst-a36fab3f\`, mã thoát 0. ARP chỉ còn một mục "HST Office 1.0.5" 1.0.5.100 với product code mới `{0923654A-…}`. Log ở `D:\hst-test\inst-a36fab3f\install.log`.
- Khởi động bình thường: **đạt**. Start Center lên kèm cửa sổ chào mừng, Writer mở được tài liệu mới.
- Tìm tính năng (Alt+Q):
  - "tự sửa" ra Công cụ ▸ Tự động sửa lỗi ▸ Trong khi gõ / Tùy chọn sửa lỗi tự động / **Automatic Lists** / Áp dụng…
  - "autocorrect" ra Tùy chọn sửa lỗi tự động.
  - "danh sách" ra Danh sách nhiều cấp, Gạch đầu dòng, Đánh số, … và **Automatic Lists**.
- Mặc định tự tạo danh sách: gõ "1. abc" + Enter vẫn là chữ thường, không thành danh sách, tức vẫn **TẮT**.
- Menu Xem lại ▸ Soát lỗi ▸ Tự sửa và cuộn Writer ở 110%: **chưa kiểm được**. UIA không thấy các nút ribbon, nên tôi chuyển sang bấm theo tọa độ. Đến khoảng 04:12, console HST5 thôi xử lý input: ảnh chụp đứng ở khung 04:12, hộp thoại không nhận click hay Enter, idle của console vẫn tăng. Màn hình HST5 tự tắt sau 300 giây; gọi SetThreadExecutionState không đánh thức được. Ngoài ra, mỗi lần phải dừng cưỡng bức tiến trình thì hộp "Lần trước HST Office bị đóng đột ngột" lại chặn lần mở sau. Bản thân menu Tự sửa đã được agent Tự sửa chụp trên HST5 bằng build ac8ca6dd. Patch không đổi khi gộp.

## Dọn dẹp

Đã xóa worktree `/home/wt/rc-final-105` và nhánh cục bộ tạm. Không còn soffice nào của profile thử chạy trên HST5. Các nhánh diag/* còn nguyên. Không ký, không phát hành.

## Câu hỏi còn mở

1. Phần nhãn của lệnh `.uno:HstAutoListWhileTyping` trong đường dẫn menu Công cụ ▸ Tự động sửa lỗi hiện ra tiếng Anh "Automatic Lists", dù UI.po của patch đã có "Danh sách tự ~động". Lỗi này đến từ nhánh autocorrect, không do gộp. Có cần agent Tự sửa xem lại msgctxt hoặc bước dịch trên Windows trước khi chốt rc không?
2. Có ai làm được việc đánh thức hoặc mở khóa màn hình HST5 (trực tiếp tại máy) để kiểm nốt menu Tự sửa và cuộn ở 110% trên MSI này không? HST3 cũng là một lựa chọn.
3. hst4 không còn hold nhưng vẫn lỗi mt.exe xmlsecurity.dll. Có nên khóa hoặc drain lại hst4 để job của người khác không rơi vào đó không?
4. Bốn test "must be last" hỏng sẵn (do bootstrap-error-message và pdf-pages-images) cần sửa ở test hay ở thứ tự series. Việc này để ai làm?
