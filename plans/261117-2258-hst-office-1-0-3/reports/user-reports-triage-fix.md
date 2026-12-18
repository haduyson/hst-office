# Báo lỗi người dùng 1.0.2: phân loại và sửa cho 1.0.3

Nhánh `fix/user-reports-1.0.3` (worktree `/home/wt-103-userreports`, gốc `feat/lo-26.8.3.1` bea989bd), đã push.
Scratch: `/data/hst-agents/user-reports-103/`. Cập nhật: 19/11 05:30.

## Phân loại (33 báo cáo: export 15:30 + export 19:38)
Bảng: `/data/hst-agents/user-reports-103/triage.md`. Đề xuất trạng thái:
`/data/hst-agents/user-reports-103/status-proposal.json` (mode 600; không tự áp dụng).

| Lớp | Số | Mã |
|---|---|---|
| a: đã sửa trong bản phát hành | 20 | 1, 3, 4–19, 23, 24 |
| b: đã sửa trên nhánh 1.0.3 | 1 | 27 (core-bugs a0ecd835) |
| c: lỗi thật | 6 | 31, 32 (đã sửa trên nhánh này); 25, 28, 29, 30 (MFPlay, chưa tái hiện) |
| d: không xử lý được | 5 | 2, 20, 21, 22, 33 |
| chưa xếp | 1 | 26 |

Đề xuất trạng thái:
- 20 `resolved`;
- 7 `in_progress` (25, 27–32);
- 5 `ignored` (2, 20–22, 33; #33 đã là `ignored` trên máy chủ);
- 1 `new` (26).

## 1. HSTO-000031: Writer sập ở "Đặt làm mặc định" của hộp Kiểu trang (đã sửa)
- **Tái hiện trên 1.0.2:** tài liệu có đầu trang → Kiểu trang → "Đặt làm mặc định" → "Chỉ tài liệu này".
  - HST4 (cài 1.0.2): sập đúng offset của người dùng `swlo+0x33be3b`, thoát 255, không lưu khẩn cấp.
  - Linux 1.0.2: gdb cho ngăn xếp trùng báo cáo.
- **Nguyên nhân (mã HST):** `sw::hst::ApplyDefaults` đổi kiểu trang từ một bản sao dùng chung định dạng đầu trang với
  kiểu gốc; OK của hộp thoại sau đó gắn vào trang một đầu trang không có nội dung.
- **Sửa:** dùng `SwDoc::CopyPageDesc`, như hộp thoại vẫn làm. +9 dòng trong tệp HST `hstsetasdefault.cxx`, 0 dòng hook.
- **Test** `CppunitTest_sw_uiwriter9 testHstSetAsDefaultPageWithHeader`, +57 dòng:

  | Build | Commit | Kết quả |
  |---|---|---|
  | `q261118-182659-bd05` | `fd64e235` (chỉ có test) | đỏ |
  | `q261118-182701-25fe` | `19c6cb1f` (có bản sửa) | xanh, 50/50 |

- **Windows:** MSI nhánh không còn sập (HST5); giữ nguyên chữ đầu trang thường và trang đầu (HST4).

## 2. HSTO-000032: không kéo được cửa sổ khi đang mở trang In (đã sửa, phương án A)
- **Nguyên nhân:** bảng Tệp tin (cả trang In của Ctrl+P) là `weld::Popover`, trên Windows là cửa sổ popup riêng. Bấm
  thanh tiêu đề sinh `WM_NCLBUTTONDOWN`, VCL (`vcl/win/window/salframe.cxx`) đóng mọi popup: trang In đóng, lệnh in bị
  huỷ; khi popup giữ chuột, cửa sổ không di chuyển; Win+mũi tên/phóng to không mang popup theo. 1.0.2 trên HST5: kéo
  thì trang In biến mất (`win/p32f.py`, `res/f102.out`).
- **Sửa:** `hst-file-panel-in-window.patch` (cuối series, chỉ `sfx2/source/backstage/hst*` + `hstbackstage.ui`; 0 dòng
  hook, ~170 dòng HST): bảng là `InterimItemWindow` con của cửa sổ tài liệu, đúng chỗ drop-down cũ; anh em cắt vùng
  của bảng (`EnableClipSiblings`, cả bảng); đặt lại khi đổi cỡ; vẫn đóng bằng Esc, Alt+F, thẻ Tệp tin, "←", bấm ra
  ngoài (tài liệu, ribbon) hay khi chạy lệnh. Fuzz 0 trên HEAD, `feat/lo-26.8.3.1`, `feat/ribbon-1.0.3`; gla11y sfx 0.
  Lỗi lộ ra khi kiểm và đã sửa: thẻ Tệp tin không đóng bảng (1028a7a1); tài liệu vẽ đè bảng (0e4870b8, 0cbd14c4).
- **Test** `check-backstage.py` (gtk3, AT-SPI) thêm: bảng thuộc cửa sổ tài liệu; đi theo khi dời cửa sổ 90,70; thẻ Tệp
  tin đóng bảng. 1.0.2: đỏ ở Writer/Sheets/Slides (bảng đứng yên ở 12,312). Nhánh: xanh (12,311 → 102,381).
- **Kết quả build 0cbd14c4** (Linux `q261118-220712-a002`, MSI `q261118-220713-a14b`):
  - Linux: check-backstage 123/123, flows 35/35 (1.0.2: 116/123 và 28/32, đỏ đúng ở các kiểm mới).
  - In + lề in, trong container riêng `ur103-print` (cups-pdf, openbox, vi_VN): nhánh 11/11 + 21/21, 1.0.2 cũng vậy.
  - Windows HST5 (100 % và 125 %): kéo tiêu đề (cả sau khi bấm trong bảng), Win+Left/Up/Down, phóng to/khôi phục:
    trang In vẫn mở, xem trước nguyên vẹn, bảng trên ribbon; Esc, Alt+F, Down, "←" đúng. Ctrl+P rồi Enter: 8/8 ra hộp
    "Save Print Output As" như 1.0.2 (WER LocalDumps bật lúc thử, không dump; đã gỡ khoá).
  - macOS: theo owner, kiểm trên RC (run 44314921874 bị huỷ).
- **Lỗi test cũ, đã sửa** (d4ee0fca, 2c238995, ca9cf3d7), không phải lỗi sản phẩm: AT-SPI "icon" xem trước kiểu đoạn
  giữ focused cũ; trang In tìm nút "Xem trước khi in" đã ẩn; danh sách gần đây tìm khi đang ở trang Xuất; lệnh mở/đóng
  làm bảng đóng rồi test bấm "Lưu" của ribbon; không có máy in, hộp hỏi ứng dụng mặc định giữ bàn phím; không có WM
  thì cửa sổ mở sau không được bàn phím; lề in cần vi_VN + gtk3. Một lần office "biến mất" sau Enter trên Windows là do
  giới hạn 200 s của `remote.py ui` (Stop-ScheduledTask), không phải sập.
- Lưu ý môi trường: chạy test bằng root trên display dùng chung để lại AT_SPI_BUS trỏ socket của root.

## 2b. Thêm vào bảng Tệp tin (coordinator giao)
- `hst-backstage-booklet-update.patch` (sau patch bảng; chỉ tệp HST + po vi). Fuzz 0 trên 3 ref; gla11y sfx 0.
- **"Xuất PDF dạng sách"** (trang Xuất): `.uno:ExportDirectToPDF` với FilterData `Booklet=true`. Cần
  `hst-pdf-export-booklet.patch` (`feat/features-engine-1.0.3`); coordinator gộp cả hai vào RC.
- **"Cập nhật HST Office"** (trang Thông tin) + dòng "Đã có phiên bản mới để cài đặt.": phần mở rộng (2695c009) có
  `org.hst.office.update:Available` (IsEnabled = biết bản mới; báo lại sau mỗi lần kiểm tra; chạy = cài hoặc kiểm tra).
  Phần mở rộng cũ: gọi `:Check`; không có phần mở rộng: ẩn mục. Chấm trên thẻ Tệp tin: ribbon-103.
- **Test:** unit +4 (đỏ trước/xanh sau; 249 test update xanh); runtime flows: FilterData `{Booklet: True}`, mục có và
  chạy `:Available`, dòng báo theo trạng thái — xanh trên nhánh, đỏ trên 1.0.2.

## 3. HSTO-000033: không phải lỗi
Người dùng muốn "GGT - […]". Mẫu dùng "/GGT-[…]" đúng Nghị định 30 (nối bằng gạch nối, không cách). Giữ `ignored`.

## 4. MFPlay khi trình chiếu (25, 28, 29, 30): không tái hiện được
- **Bộ deck** (`decks/`, sha256 trong `decks/dl/SHA256SUMS`):
  - Apache POI test-data (Apache-2.0): EmbeddedAudio.pptx, EmbeddedVideo.pptx.
  - LibreOffice `sd/qa/unit/data` (MPL-2.0): video-loop-mute, animation-sound-embedded, media-placeholder (video liên kết
    bị hỏng), narration-non-media-shape, slide-video-thumbnail.odp, media_embedding.odp.
  - Tự tạo (python-pptx + ffmpeg): own-autoplay (720p H.264 tự chạy ở trang 1), own-multivideo (3 video mỗi trang,
    có WMV), own-audio-1080p (nhạc chạy qua các trang + H.264 1080p 60 MB).
- **Bộ thử** `win/show2.py`, thao tác như người dùng:
  - mở 2–5 deck từ dòng lệnh; F5 qua SendInput vào cửa sổ đang ở trước (keys.ps1);
  - kiểm tra `isRunning()` và cửa sổ toàn màn hình "Trình bày: …" 1921x1081;
  - kịch bản ngẫu nhiên: sang trang khi video đang chạy, Esc giữa video, kết thúc khi media còn đang tải, khởi động lại
    nhanh nhiều lần, Ctrl+W đóng tài liệu rồi mở lại.
- **Kết quả (HST5, trình chiếu chạy thật: isRunning, cửa sổ "Trình bày", MFPlay.dll đã nạp):**
  - 1.0.2: 9 vòng hợp lệ × 220–250 s, 16–78 thao tác mỗi vòng: **không sập**.
  - MSI nhánh 0cbd14c4 (có bản vá Shutdown 5511b978): 6 vòng × 221–226 s, 33–45 thao tác: **không sập**.
  - Không tính: các vòng trước 20:30 ngày 18/11 (keys.ps1 gửi "A,B" như một chuỗi; trước đó nữa trình chiếu chưa chạy).
- **Phòng hờ cần owner quyết định** (theo tư vấn kongming, CHƯA thêm vào code):
  - Đối tượng callback MFPlay riêng có con trỏ ngược (weak), bị ngắt ở `ReleaseMediaPlayer`; bỏ qua sự kiện của player
    không còn hiện hành.
  - Không gọi `Shutdown` khi `CreateMediaItemFromURL`/`SetMediaItem` còn dở; Shutdown + Release sau khi sự kiện đang chờ về.
  - Lợi: chặn được use-after-free phía HST và trường hợp Shutdown giữa lúc tạo media (giả thuyết khoảng 60 %).
  - Rủi ro: khoảng 60–100 dòng trong tệp LO `avmedia/source/win/player.cxx`; vòng đời phức tạp hơn; có thể rò một player
    nếu sự kiện không bao giờ về (cần timeout); không có bản tái hiện để chứng minh.
  - Đề nghị: không đưa vào 1.0.3 nếu không tái hiện được; chỉ giữ bản vá Shutdown của core-bugs (5511b978).

## Commit (fix/user-reports-1.0.3)
| Nhóm | Commit |
|---|---|
| CI | 50f3b531 |
| MFPlay | 5511b978 |
| #31 | 9a799767, dd87872f, 3d59ca0f, fd64e235, 19c6cb1f |
| #32 | 3b1c3ab1, 1028a7a1, 0e4870b8, 0cbd14c4 |
| Sách PDF, Cập nhật | 2695c009, 0cbd14c4 |
| Test (cổng trống, harness) | 316e8f26, d4ee0fca, 2c238995, ca9cf3d7 |

## Sự cố quy trình
- 18:24: chạy trên HST5 khi khoá đang của equation-103. Đã báo; từ đó mọi lần chạy qua `scripts/locked.sh`, kiểm tên và
  thời điểm lấy khoá.
- 19:42–20:45: giữ khoá quá 20 phút. Từ đó mỗi lần giữ dưới 20 phút.
- 20:57–21:05: office của tôi chiếm cổng 22431 cố định, nên check #18 của core-bugs gắn nhầm vào. Kết quả trong khoảng đó
  đã bỏ và chạy lại; các test backstage nay lấy cổng trống (316e8f26).

## Câu hỏi mở
1. Phòng hờ MFPlay (mục 4): owner quyết định có thêm hay không, sau 19/11 12:00.

Status: DONE_WITH_CONCERNS
Summary: 33 báo cáo đã phân loại và có đề xuất trạng thái. #31 và #32 đã sửa, có test đỏ/xanh, kiểm trên Linux và Windows (cả 125 %); thêm nút "Xuất PDF dạng sách" và mục "Cập nhật HST Office". MFPlay không tái hiện sau 15 vòng.
Concerns: (1) Phòng hờ MFPlay chờ owner quyết. (2) Nút sách PDF chỉ đúng khi RC có cả `hst-pdf-export-booklet.patch`. (3) macOS của #32 và hai mục mới chỉ kiểm trên RC. (4) `update_handler.py` cần gộp với `fix/updater-1.0.3` ở RC.
