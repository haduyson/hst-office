# Smoke test HST Office 1.0.4 bản Linux cuối (23/11/2026, giờ Asia/Saigon)

## Kết luận

Cả sáu mục yêu cầu đều **ĐẠT**. Gói đã build từ `af721b12`, có bản sửa `fecb7d1b` (locale C), kiểm chữ ký, cài và chạy trên VM103. Không có mục KHÔNG ĐẠT và không có S0.

Có năm phát hiện không chặn (mục "Phát hiện"). Hai trong số đó là lỗi người dùng có thể thấy: bấm đúp mục gần đây mở tài liệu hai tab, và cảnh báo GTK khi mở hộp Đoạn văn từ ribbon. Ba phát hiện còn lại là log lỗi bị nuốt và hai câu hỏi về nhãn/vị trí mục. Quyết định phát hành là của người điều phối.

## Run build

- Run `45208693836` (desktop-linux, main `af721b12`): `success`. Job `linux-deb` và `sign` đều thành công. Run tạo lúc 15:45Z (22:45 giờ Saigon), hoàn thành khoảng 18:19Z (01:19 ngày 24/11 giờ Saigon), tức khoảng 2 giờ 34 phút. Lệnh `gh run watch ... --exit-status` thoát mã 0.
- Artifact `hst-office-linux-deb-signed-45208693836` (721437998 byte) chứa cả deb, rpm, AppImage, SHA256SUMS và các tệp `.asc`.

## Kết quả theo mục

| # | Mục | Kết quả | Bằng chứng |
|---|---|---|---|
| 1 | Gói: sha256, GPG, rpm -K, cài deb, About, AppImage | ĐẠT | Xem "Gói" bên dưới; About hiện `Phiên bản: 1.0.4 (X86_64)` (`shots/26-about.png`) |
| 2 | Locale C: ô "Bảng tính" 2 lần, Đoạn văn, script kiểm tra | ĐẠT (deb và AppImage) | Xem "Mục 2" bên dưới |
| 3 | Giãn dòng "Nhiều" 1,3, menu 2,5 / 3,0 / Tùy chọn | ĐẠT | `shots/11-nhieu-13.png`, `12-ribbon-linespacing-menu.png`, `13-after-25.png`, `14-tuy-chon.png` |
| 4 | Start Center: "Xóa khỏi danh sách" | ĐẠT | `shots/19-recent-menu.png`, `20-after-remove.png` |
| 5 | Tab: 3 tài liệu, 2 vòng chuyển, toạ độ cửa sổ | ĐẠT (xem ghi chú đo) | `shots/15-tabs-open.png`, `16-tabs-after-cycles.png`; `logs/tabs-pixels.log` |
| 6 | Chia cột cho đoạn được chọn | ĐẠT (kiểm nhanh) | `shots/22-cols-menu.png`, `23-cols-applied.png` |

### Gói

Các tệp được tải từ artifact của run và kiểm như sau.

- sha256 khớp SHA256SUMS cho 7 tệp (AppImage, deb, rpm, hai `.asc`, SHA256SUMS và khoá). Sha256 deb khớp giá trị in trong log build (`b57c3b0b…`).
- GPG: `SHA256SUMS.asc` và `AppImage.asc` đều "Good signature" từ "HASON TECH Linux packages", khoá `8FA2DAFC493AD9D02430F8D89A9FF0C36A2E3617`, trùng với `data/hst/RPM-GPG-KEY-hasontech` trong repo. Trust chưa được đặt nên gpg báo cảnh báo, như các lần trước.
- `rpm -K` trong container fedora:42 với khoá repo: `digests signatures OK`, thoát 0.
- Cài deb trên VM103 bằng `apt-get install ./…deb`: thoát 0, `hst-office 1:1.0.4-1`, `install ok installed`. `soffice --version` in `HST Office 1.0.4`.

Sha256 (lấy từ artifact của run `45208693836`):

- `HSTOffice_1.0.4_Linux_x86-64.deb`: `b57c3b0b6d1fc9a6e9319e1b54aa90592f2bea1de0cc194a282e9dce529a3f3c` (223281872 byte)
- `HSTOffice_1.0.4_Linux_x86-64.rpm`: `2eef978dffe0123777f55a3aea372613cc6cc37f7fde2a95663bd47fb432c707` (224203213 byte)
- `HSTOffice_1.0.4_Linux_x86-64.AppImage`: `4988cdc7edd2dc8d6056d6534d3d6188de90315087ff5f7a30073fe41b568b93` (273947128 byte)
- `HSTOffice_1.0.4_Linux_x86-64.SHA256SUMS`: `2cc940aaa6a0c849fecf395632647559cb7da6bff34e547c92d486a5cccdc5f5`
- `HSTOffice_1.0.4_Linux_x86-64.SHA256SUMS.asc`: `0c50cfea1a6a60ce1b1ee479b4db7af8422c96f601c3648bdb74000897ac3a1d`
- `HSTOffice_1.0.4_Linux_x86-64.AppImage.asc`: `1e383a927709a1b47d90512cbf00f418e60435b0407538afc2fb22b02f7ff1b7`

Ghi chú về việc tải: `gh run download` không ghi file trong hơn 20 phút, nên tải bằng 8 luồng byte-range từ URL ký tạm. Một luồng bị ngắt và URL hết hạn; phần body 403 đã lỡ được nối vào tệp. Tôi cắt tệp về đúng kích thước hợp lệ, tải lại phần còn thiếu bằng URL mới, rồi kiểm tra toàn bộ: kích thước zip khớp 721437998, `unzip -t` không lỗi, và sha256 khớp. Ngoài ra, thư mục scratchpad còn một gói 1.0.4 cũ (build 09:08, trước bản sửa). Gói đó bị loại khỏi đường kiểm, mọi số liệu ở trên chỉ lấy từ artifact của run này.

### Mục 2

- Profile mới, `LANG=C.UTF-8`, deb 1.0.4: Start Center hiện, đóng hộp chào đón. Bấm đúp ô "Bảng tính" trong hai phiên khác nhau. Cả hai lần Calc mở với lưới (`shots/04-sheets-tile-1.png`, `shots/s2-c-tile-b-after-tile.png`). `last-session.err` rỗng và log không có exception.
- Hộp Đoạn văn mở từ Writer không crash (`shots/09-paragraph-dialog.png`).
- `tests/runtime/check-gtk-ui-catalog-c-locale.py` chạy trên gói đã cài (`LC_ALL=C.UTF-8`, gtk3): `.uno:TipOfTheDay: ok`, `.uno:ParagraphDialog: ok`, `PASS`.
- AppImage (sha đã khớp): đã giải nén bằng `--appimage-extract`. Bấm đúp ô "Bảng tính" hai phiên, Calc mở cả hai lần, `last-session.err` rỗng. Script kiểm tra trên python và soffice của AppImage cũng `PASS`.
- Lưu ý: khi mở tài liệu từ Start Center trong profile mới, hộp "Mở tài liệu văn phòng bằng HST Office?" hiện ra và chặn thao tác. Tôi chọn "Để sau" (cùng cách lượt kiểm trước đã làm).

### Mục 3

- Hộp Đoạn văn: chọn "Nhiều", ô "Tại" nhập 1,3. Locale C hiển thị `1.30`, tức là 1,3 theo dấu thập phân của locale. Nhấn OK, dòng giãn ra.
- Menu giãn dòng trên ribbon có: 1,0 / 1,15 / 1,5 / 2,0 / 2,5 / 3,0 / Tùy chọn giãn dòng, và phần "Giá trị tự chọn". Chọn "Giãn dòng: 2,5" thì hộp Đoạn văn hiện `Nhiều 2.50`. Mục "Tùy chọn giãn dòng" mở hộp Đoạn văn.
- Chưa bấm riêng mục 3,0 (chỉ thấy trong menu). Chưa kiểm xuất DOCX (`line=312`).

### Mục 4

- Danh sách "Gần đây" có 4 tệp. Mục t-tab2.docx: menu "..." → "Xóa khỏi danh sách". Tệp biến mất khỏi danh sách, không crash, Start Center vẫn chạy.

### Mục 5

- Mở t-tab1, t-tab2, t-tab3 vào cùng một cửa sổ, cộng t-cols (đã sửa), thành bốn tab. Chuyển qua lại bốn tab trong hai vòng, tổng 8 lần chuyển.
- Đo bằng điểm ảnh sau mỗi lần chuyển (`logs/tabs-pixels.log`): thanh tiêu đề ở cùng vị trí (`94B6E0` tại (800,4)) và mép trái, mép phải của khung luôn là nền cửa sổ (`F6F5F4`). Ảnh chụp trước và sau cũng cho thấy thước và dải tab nằm yên.
- Ghi chú đo: `xdotool getwindowgeometry` trên cùng một ID cửa sổ báo `0,38 1600x981` khi t-tab3 đang hoạt động và `57,50 1486x901` khi chuyển sang tab khác (`logs/tabs-cycle.log`). Khung cấp cao nhất không dịch về mặt điểm ảnh, nên số liệu này có vẻ là hình học của cửa sổ con bên trong. Chưa xác định chắc chắn. Xem câu hỏi mở.

### Mục 6

- Chọn một câu trong đoạn 2 (bấm ba lần, 12 từ), chọn "Bố cục → Cột → 2 cột". Phần chọn được tách thành hai cột, thanh trạng thái hiện "Phần1". Tài liệu thử không được lưu. Chưa kiểm Ctrl+Z và chưa mở lại tệp đã lưu.

## Phát hiện (không chặn, cần xử lý sau)

1. **Bấm đúp mục gần đây mở tài liệu hai tab.** Bấm đúp một mục trong "Gần đây" (t-cols và t-tab1 đều lặp lại) mở cùng một tài liệu thành hai tab trong cùng cửa sổ (`shots/27-recent-dbl-once.png`). Chưa rõ có sẵn ở 1.0.3 không.
2. **Cảnh báo GTK khi mở hộp Đoạn văn từ ribbon.** Mỗi lần mở qua menu "Tùy chọn giãn dòng" hoặc nút mũi tên nhóm Đoạn văn, stderr ghi 8 dòng `GtkBox does not have a child property called left-attach/top-attach` (`logs/hst-office-profile-c.log`, `last-session-profile-c.err`). Hộp vẫn mở và hoạt động. Khi script kiểm tra mở hộp này bằng dispatch thì không có cảnh báo. Chưa xác định nguồn trong mã.
3. **Lỗi bị nuốt trong `formula_click.py` khi bấm đúp hoặc bấm ba để chọn văn bản trong Writer.** Log ghi `ERROR formula_click: AttributeError: getShapeType` (hai dòng cho mỗi lần bấm, vì có cả dòng ERROR và dòng traceback). Bấm đơn, chọn toàn bộ (Ctrl+A) thì không lỗi. Nguyên nhân: `selected_class_id` trong `extensions/hst-vietnamese-tools/python/hst_office/formula_click.py` (dòng 34–47) gọi `selection.getShapeType()` khi `getCount() == 1`, nhưng vùng chọn văn bản không có phương thức này. Lỗi được `try/except` bắt, không thấy ảnh hưởng hiển thị. Đường gọi tương tự có trong v1.0.3 (`selected_embedded`), nên về logic đây không phải hồi quy của 1.0.4. Chưa chạy lại trên 1.0.3 để xác nhận bằng thực nghiệm. Chưa kiểm nhánh bấm đúp lên công thức MathType thật.
4. **Nhãn "2 cột".** Menu hiện "2 cột", không phải "Hai cột" như ghi chú yêu cầu. Chỉ ghi nhận, cần đối chiếu ghi chú phát hành.
5. **Vị trí các mục 2,5 / 3,0 / Tùy chọn giãn dòng.** Các mục này nằm trong menu giãn dòng trên ribbon. Hộp Đoạn văn có danh sách Đơn, 1,15 dòng, 1,5 dòng, Đôi, Nhiều, Tối thiểu, Cộng thêm, Chính xác, không có 2,5 hay 3,0.

Ngoài ra có hộp "Mở tài liệu văn phòng bằng HST Office?" hiện khi mở tệp từ Start Center trong profile mới. Đây có thể là hành vi có chủ đích, chỉ ghi nhận.

## Dọn dẹp VM103

- Dừng toàn bộ tiến trình test theo tên chính xác: soffice.bin, Xvfb, openbox, xdotool. `pgrep` đều 0.
- Gỡ 143 gói thêm vào trong lượt này bằng `apt-get purge` theo danh sách, rồi `autoremove --purge`. Trước khi gỡ, kiểm tra không có gói baseline nào bị đổi (`comm -23` rỗng). Sau khi gỡ, `dpkg-query` cho 679 gói `ii`, `diff` với `ii-pre.txt` rỗng.
- `dpkg` đã xoá `/opt` cùng gói hst-office. Đã tạo lại `/opt` với `root:root 755`.
- Đã xoá staging `/data/hst-agents/smoke-1-0-4-final` (gồm gói, tài liệu thử, profile, ảnh, log). Thư mục `/data/hst-agents` do lượt này tạo nên cũng đã xoá.
- Cache apt còn các tệp `.deb` đã tải, không chạy `apt-get clean` để tránh ảnh hưởng máy build.
- Không đụng HST1, HST4, không build trên máy chủ dev. Không in mật khẩu, token hay SSHPASS. Chỉ dùng tài liệu tự tạo.

## Hạn chế của lượt kiểm

- Màn hình là Xvfb và openbox, không phải màn hình thật. Mọi thao tác chuột và phím đi qua xdotool. Phím tắt (Ctrl+W) đôi khi không tới được cửa sổ, nên đóng cửa sổ phải dùng nút X.
- Không có bản 1.0.3 để so sánh. Các nhận định "có sẵn" và "không phải hồi quy" dựa trên đọc mã và diff, không dựa trên chạy thử.
- Không kiểm Slides, PDF, trộn thư, tự lưu, và không kiểm xuất DOCX.

## Câu hỏi chưa giải quyết

1. Số liệu xdotool cho cửa sổ tab (0,38 1600x981 so với 57,50 1486x901) có phải lỗi của bản sửa `hst-document-tab-geometry-in-place` không? Đo điểm ảnh cho thấy khung không dịch. Cần một lượt kiểm trên màn hình thật hoặc đo bằng công cụ xem cây cửa sổ (`xwininfo`, `xprop`), vốn chưa cài trên VM103.
2. Có cần sửa phát hiện 1 (bấm đúp mục gần đây mở hai tab) trước khi phát hành không?
3. Cảnh báo GtkBox (phát hiện 2) có xuất hiện trên 1.0.3 không, và có ảnh hưởng bố cục không?
4. Có chấp nhận nhãn "2 cột" thay cho "Hai cột" không?
5. Mục 2,5 / 3,0 / Tùy chọn giãn dòng có đúng là nằm trên ribbon, như đã thấy, không?

Status: DONE_WITH_CONCERNS
Summary: Gói Linux 1.0.4 cuối (run 45208693836, build có fecb7d1b) đạt sha256, GPG, rpm -K, cài deb và About 1.0.4. Ô "Bảng tính" mở Calc hai lần trên deb và AppImage ở locale C.UTF-8, script kiểm tra locale C đạt, giãn dòng, xóa khỏi danh sách, tab và chia cột đều đạt. Có năm phát hiện không chặn, gồm bấm đúp mở hai tab và cảnh báo GTK. VM103 đã trả về 679 gói và xoá staging.
