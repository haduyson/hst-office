# Thử bản macOS x86_64 (HST Office 1.0.5-beta.1) trên runner Intel của GitHub Actions

Ngày 2026-12-04. Bản thử: Desktop macOS run 47111340345 (rc/1.0.5-test @ 035bc7cb, không ký), artifact
`hst-office-macos-x86_64-dmg-47111340345` (`HSTOffice_1.0.5-beta.1_macOS_x86_64.dmg`, 327 196 028 byte,
sha256 0dfce3a9…a294). Mốc so sánh: artifact arm64 của cùng run.

## Kết luận

- **Bản Intel khởi động được và chạy đúng.** Cả 5 probe đều xanh trên macos-15-intel (macOS 15.7.9, x86_64 gốc, không
  qua Rosetta). Start Center, ribbon của Writer, Sheets và Slides, các tab tài liệu và việc mở, đóng module đều vẽ và
  chạy như bản arm64.
- **Kiến trúc:** cả 260 tệp Mach-O trong bundle đều là x86_64 (bản thuần, không phải universal), và `soffice` là
  "Mach-O thin (x86_64)". Bản arm64 cũng có 260 tệp, tất cả là arm64.
- **Noto Sans có trong .dmg:** `Contents/Resources/fonts/truetype/NotoSans-Regular.ttf` (825 628 B) và
  `NotoSans-Bold.ttf` (838 072 B), giống hệt bản arm64. Chữ của Start Center hiển thị bằng Noto Sans, đủ dấu tiếng Việt.
- **Chữ ký và Gatekeeper (bản không ký):** chữ ký ad-hoc; `codesign --verify --deep --strict` đạt. `spctl` từ chối,
  có hoặc không có cờ quarantine giả lập (exit 3). `syspolicy_check` báo "Notary Ticket Missing" (exit 70). Ký lại
  ad-hoc vẫn đạt; chuyển đổi headless sang PDF chạy được. Mọi mã thoát trùng khớp với arm64. Kết quả này đúng với một
  bản chưa ký: người dùng sẽ bị Gatekeeper chặn cho đến khi bản được ký và notarize.
- **Khác biệt Intel và arm64 chỉ đến từ runner, không từ bản build.** Runner Intel chậm hơn khoảng 2 lần: cửa sổ đầu
  tiên hiện sau 7–8 s (arm64: 3–4 s), lần chạy đầu với hồ sơ mới mất 13–23 s (arm64: 6–13 s). Màn hình runner Intel
  là 1920x1080 ở 73 DPI, còn arm64 là 1024x768 ở 72 DPI. Vì vậy ribbon trên Intel đủ rộng để hiện hết các nhóm, còn
  trên arm64 ribbon gập lại.
- **Không có lỗi nào do bản build x86_64.** Những điểm lệch trong bảng dưới đều do probe (viết cho arm64 với màn hình
  1024x768, thời gian chờ cố định) hoặc do runner.

## Run id

| Probe | Intel (x86_64, macos-15-intel) | arm64 (macos-15, mốc) | Thời gian Intel |
|---|---|---|---|
| startup | 47163418539 | 47163459849 | ~14 phút |
| Start Center | 47163426983 | 47163471280 | ~6 phút |
| ribbon | 47163434287 | 47163481627 | ~10 phút |
| tab | 47163442531 | 47163489702 | ~17 phút (driver hết 300 s ở cả hai chế độ) |
| signature (sign=false) | 47163451305 | 47163497550 | ~10 phút |

Cả 10 run đều xanh. Job `sign` của probe signature bị bỏ qua (`sign=false`), nên environment macos-signing không được
dùng tới.

## Chi tiết từng phần

### Khởi động (startup probe)
Đã thử 6 trường hợp: bản gốc (shipped) và bản phủ code extension của checkout (current), mỗi bản với 3 kịch bản (lần
đầu có hộp chào, lần hai, hộp chào hiện lại). Cả 6 trường hợp đều mở cửa sổ Start Center 1536x804. Hộp chào được đóng
bằng nút "Đóng" và sau đó chỉ còn Start Center.

| trường hợp | Intel: cửa sổ đầu (ms) | arm64 (ms) |
|---|---|---|
| shipped, lần đầu | 22672 | 12952 |
| shipped, lần hai | 7612 | 4089 |
| current, lần đầu | 12933 | 5811 |
| current, lần hai | 7113 | 3811 |

Ở lần chạy thứ hai, cả hai kiến trúc đều hiện hộp 602x152 "Lần trước HST Office bị đóng đột ngột…". Lý do là probe
dừng soffice bằng `kill`/`kill -9` giữa các trường hợp. **Phân loại: do probe.** Hộp này là tính năng báo lỗi của bản
1.0.5, không phải lỗi. Ảnh: `assets/macos-intel-261204/intel-startup-crash-prompt.jpg` và
`intel-startup-first-run-welcome.jpg`.

Trên arm64, bảng tóm tắt ghi "n/a" cho hộp chào ở lần chạy đầu. Nguyên nhân là màn hình 1024x768 làm Start Center
(819x575) nhỏ hơn hộp chào (731x772), nên cách đoán của `startup-probe-summary.py` bị nhầm. **Phân loại: do probe
(cỡ màn hình).**

### Start Center (5 cỡ cửa sổ)
Intel: 960x600, 1100x700, 1280x800, 1440x900 và phóng to (1920x942). Không có mục nào nằm ngoài cửa sổ và không có
thanh cuộn (`outside: []`, `scroll_bars: []`), với 27 hoặc 29 mục. Trên arm64, các cỡ lớn bị màn hình giới hạn ở chiều
cao 656, nhưng kết quả cũng không có mục nào nằm ngoài.

Các phần đều vẽ đúng trên Intel:
- Thanh tiêu đề tự vẽ: dải mảnh có ba nút đèn và không có chữ tiêu đề, giống hệt arm64.
- Ô tìm "Tìm kiếm tài liệu gần đây": có biểu tượng kính lúp, chữ mờ gợi ý và viền bo.
- Logo, menu trái, khối "HASON TECH - Giải pháp chuyển đổi số", ba nút tạo nhanh, danh sách "Gần đây" (5 tệp, 2 tệp
  được ghim) và cột "Được ghim" (hiện khi cửa sổ từ 1280 trở lên).

Ảnh:
- `intel-start-center-960x600.jpg`, `intel-start-center-1280x800.jpg`, `intel-start-center-maximized.jpg`
- `arm64-start-center-maximized.jpg`
- `compare-start-center-intel-left-arm64-right.jpg` (bên trái là Intel, bên phải là arm64)

### Ribbon: Writer, Sheets, Slides (sáng, tối, mặc định, override) và mở, đóng module
Probe đã mở và đóng đủ 12 lần (3 module × 2 giao diện × 2 biến thể). Trên Intel, ribbon hiện đủ: Tệp tin, Trang đầu,
Sử dụng gần đây, Chèn, Bố trí trang, Công thức, Dữ liệu, ô "Tìm tính năng…" và banner HASON TECH/AIOS. Ảnh:
`intel-ribbon-calc-default-light.jpg`, `intel-ribbon-impress-default-light.jpg`, `intel-ribbon-writer-override-light.jpg`,
`arm64-ribbon-*.jpg`.

Hai điểm lệch, cả hai **do probe (thời gian chờ cố định)** chứ không do bản build:
- **Writer, sáng, mặc định (Intel):** sau 12 s hộp chào chưa là `window 1`, nên `close_welcome` dùng phím Return dự
  phòng. Return kích hoạt nút đang có tiêu điểm "Xem hướng dẫn chuyển đổi nhanh", làm Safari mở trang trợ giúp. Cửa sổ
  Safari này còn nằm đè trong các ảnh sau (`intel-ribbon-writer-default-light.jpg`). Trên arm64, cả 8 lần đều bấm được
  "Đóng".
- **Slides (Intel):** hộp "Lựa chọn mẫu" hiện muộn hơn 12 s nên vẫn còn mở trong ảnh. Trên arm64 hộp này được đóng.

Giao diện tối: ảnh "dark" của cả hai kiến trúc vẫn sáng (`intel-ribbon-calc-default-dark.jpg`). Đây không phải khác
biệt giữa Intel và arm64; probe chỉ đổi `AppleInterfaceStyle` qua `defaults`, mà ứng dụng đang chạy có thể không nhận.
**Phân loại: do probe/runner.**

### Tab tài liệu
Trên Intel, ở cả cửa sổ thường và toàn màn hình, các bước sau đều chạy: mở Writer, "+" sang Writer mới, Sheets mới,
Slides mới (tối đa 3 tab, toàn màn hình không bị thoát). Ví dụ: new-calc 6.9–18.6 s, new-impress 4–4.8 s.

Driver dừng ở 300 s (exit 142) trên **cả hai kiến trúc**, nhưng ở hai chỗ khác nhau:
- **Intel:** bước `open-file` mở ra hộp "Tệp 'sample.odt' bị hỏng…" và hộp này chặn UNO. Nguyên nhân là probe lưu bằng
  `storeToURL(..., ())` không ghi rõ bộ lọc, nên tệp nhận định dạng lưu mặc định của HST là DOCX (trong
  sample.odt có `word/document.xml`) nhưng mang đuôi .odt. **Phân loại: do probe.** Ảnh:
  `intel-tab-open-file-repair-dialog.jpg`.
- **arm64:** ngay bước `popup-first`, cú bấm theo tọa độ trên màn hình 1024x768 trúng popup nhóm "Phông chữ" của
  ribbon đã gập, thay vì nút "+". Popup này giữ UNO và driver treo. **Phân loại: do probe (tọa độ, cỡ màn hình).** Ảnh:
  `arm64-tab-ribbon-popup-blocks.jpg`.
- `popup-first` trên Intel kết thúc với `ok=False` sau 41 s: đường dẫn tệp bị gõ vào thân văn bản thay vì vào hộp mở
  tệp. Bản sample lấy lúc đó cho thấy luồng chính đang rỗi (`mach_msg`, `psynch_cvwait`), không bị treo CPU. **Phân
  loại: do probe (điều khiển popup bằng tọa độ và phím).**

### Chữ ký và kiến trúc (signature probe)
Bằng chứng đầy đủ: `assets/macos-intel-261204/intel-signature-probe.txt`. Tóm tắt kết quả nằm ở phần Kết luận.

## Thay đổi trên nhánh `ci/macos-intel-probe-1.0.5`
Nhánh tách từ origin/rc/1.0.5-test (c6dfde8f). Commit **5a968f1e** đã được đẩy lên origin.

- `scripts/macos/fetch-probe-dmg.sh` (mới): tải dmg theo `arch` từ artifact `hst-office-macos-<arch>-dmg-<run_id>`
  (có tùy chọn ưu tiên bản đã ký) hoặc từ release tag. Script dừng nếu runner không chạy gốc đúng kiến trúc (kiểm
  `uname -m` và `sysctl.proc_translated`), và kiểm tra rằng tải về đúng một dmg.
- Các probe startup, start-center, ribbon, tab và signature có thêm input `arch` (`arm64|x86_64`, mặc định arm64, nên
  hành vi cũ không đổi). Với x86_64, probe chạy trên `macos-15-intel`. Nhóm concurrency của arm64 giữ nguyên tên; x86_64
  dùng nhóm riêng `-x86_64`.
- startup, ribbon và signature có thêm input `run_id`, và các job probe có quyền `actions: read`.
- Job `sign` của probe signature giữ nguyên: nó vẫn chỉ chạy khi `sign=true` và lấy dmg từ release tag.
- `scripts/macos/signature-probe.sh` có thêm hai kiểm tra, kết quả FAIL sẽ làm probe thoát với mã khác 0:
  - mọi tệp Mach-O đều chứa kiến trúc của runner;
  - bundle có NotoSans-Regular.ttf và NotoSans-Bold.ttf.
- `scripts/check-workflows.py`: cho phép job probe của startup, ribbon và signature có quyền `actions: read`.
  `check-workflows.py` báo ok cho 24 workflow; `tests/unit/test_check_workflows.py`: 25 test đạt; shellcheck sạch.

Cách chạy lại, ví dụ:
`gh workflow run macos-start-center-probe.yml --ref ci/macos-intel-probe-1.0.5 -f arch=x86_64 -f run_id=47111340345`.
GitHub cho chạy từ nhánh này vì các file workflow đã có sẵn trên main.

## Giới hạn
- Runner GitHub là máy ảo có phiên GUI nhưng không có màn hình vật lý. Vì vậy chưa kiểm được: Retina/HiDPI (runner
  Intel ở scale 1, 73 DPI), GPU thật, hiệu năng trên máy Intel thật, màn hình ngoài, và hành vi Gatekeeper khi người
  dùng tải tệp qua trình duyệt (ở đây cờ quarantine chỉ là giả lập).
- Phiên bản macOS của hai runner khác nhau (Intel 15.7.9, arm64 15.8.2).
- Biến thể "current" của startup probe phủ code extension của rc @ c6dfde8f lên bản build 035bc7cb, nên lệch nhỏ so với
  bản build.

---
Status: DONE_WITH_CONCERNS
Summary: Bản macOS x86_64 1.0.5-beta.1 khởi động và vẽ Start Center, ribbon, tab giống arm64. Toàn bộ 260 Mach-O đều là
x86_64, Noto Sans có trong .dmg, và chữ ký ad-hoc đạt (Gatekeeper từ chối như dự kiến vì chưa ký). Không có lỗi nào do
bản build.
Concerns: probe tab và ribbon có lỗi riêng của probe (thời gian chờ cố định, tọa độ theo màn hình 1024x768, lưu
sample.odt bằng định dạng mặc định DOCX, đổi giao diện tối bằng `defaults`), làm một số bước không đo được trên cả hai
kiến trúc.

Câu hỏi mở:
1. Có sửa các probe này không (đợi hộp chào bằng vòng lặp thay cho sleep 12 s, lưu sample.odt với bộ lọc
   "writer8", định vị nút "+" theo accessibility thay cho tọa độ)? Việc này nằm ngoài phạm vi lần thử này.
2. Có gộp nhánh ci/macos-intel-probe-1.0.5 vào rc/main không? Tôi chưa gộp, theo đúng ràng buộc.
3. Có cần thử thêm trên máy Intel thật (Retina) trước khi phát hành bản x86_64 không?
