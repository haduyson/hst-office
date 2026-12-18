# Pha 4h — Launcher HST Writer/Sheets/Slides/Draw/PDF (macOS) + HST PDF mọi nền tảng

Nhánh `feat/macos-launchers-1.0.3` @ c0b4056f (đã merge `origin/feat/lo-26.8.3.1` @ 4a32e4da; MSI/deb đợt 3 build từ 076a992d,
khác biệt chỉ là commit test sw/vcl của nhánh gốc). Cập nhật 19/11/2026 ~04:40.
Làm trong worktree tách rời `/data/hst-agents/mac-launchers-103/wt`; không đụng `/home/wt-103-mac-launchers` và stash ribbon.

## Đợt 1 (đã báo cáo, tóm tắt)
- 5 launcher trong `HST Office.app/Contents/Helpers/` (thêm HST Draw, HST PDF với hộp mở tệp gốc macOS chỉ nhận PDF).
- Chép vào `/Applications` (hoặc `~/Applications`) ở lần mở đầu, thông báo một lần, làm mới khi đổi phiên bản, không trùng,
  Gỡ/Thêm lại trong Tùy chọn, mất HST Office → đề nghị đưa launcher vào Thùng rác. Mã HST, 0 dòng hook LibreOffice.
- Probe arm64 44350668919 xanh (107 PASS, 2 SKIP); bản sao launcher 1.0.2 ký thật được Gatekeeper chấp nhận (44290093568).

## Đợt 2 — theo quyết định chủ dự án 23:55
1. **HST PDF mở hộp chọn tệp chỉ PDF** (Windows, Linux; macOS giữ panel gốc). Dịch vụ extension mới
   `org.hst.office.vi.PdfOpen` (`hst_office/pdf_open.py`, đăng ký lười trong `hst_office_component.py`):
   - `service:…?begin` ghi lại cửa sổ/tài liệu đang mở; tệp trên dòng lệnh được nạp lần lượt; `service:…` cuối cùng (chạy
     trên main loop) chỉ hỏi khi dòng lệnh chưa mở gì → mở tệp chọn được trong HST PDF (`HSTPdfOpenInViewer`).
   - Hủy: không mở gì; nếu không còn cửa sổ thì office thoát (`--nodefault` nên không có Start Center). Terminate
     listener giữ office đến khi hộp thoại chạy xong.
   - Linux dùng **một** `pdf.desktop` cho cả menu lẫn "Mở bằng": `Exec=hst-office1.0 --nodefault
     "service:org.hst.office.vi.PdfOpen?begin" %U service:org.hst.office.vi.PdfOpen` → nhấp đúp .pdf không bật hộp thoại
     (không có chạy đua: tệp nạp đồng bộ giữa hai đối số). Windows: `soffice.exe --nodefault service:org.hst.office.vi.PdfOpen`.
2. **Icon HST PDF** (bản "PDF" được duyệt, một bản gốc cho mọi cỡ): `branding/icons/app/hst-pdf.svg` → `brand-spec.json`
   (module `pdf` #D0312D, `pdf_app.ico`) → sinh `assets/brand/icons/hst-pdf-{16..1024}.png` + `.svg`,
   `branding/macos/hst-pdf.icns`, `branding/windows/app-icons/pdf_app.ico`; các tệp cũ không đổi byte nào.
   `apply-icon-overrides.py` chép `pdf_app.ico` vào `sysui/desktop/icons`; macOS bỏ fallback icon Draw (launcher tự dùng
   `hst-pdf-*.png`); Linux `create_tree.sh` thêm `pdf:pdf` → `vn.hasontech.hstoffice-pdf` hicolor, `Icon=pdf`.
3. **Tài liệu trống của launcher không còn tính là "đã làm việc"** (`startup_activity.py`, mọi nền tảng): Start Center →
   tài liệu mới chưa có tệp, chưa sửa (cùng cửa sổ hoặc cửa sổ riêng, Start Center đóng đi) = chưa làm việc → welcome,
   default apps, thông báo launcher hiện như lần mở thường. Vẫn tính: mở tệp, đóng cửa sổ có tài liệu, gõ vào tài liệu,
   tài liệu trống thay một tài liệu khác. Test: `test_startup_activity_launchers.py` (5 ca) + bộ cũ. Không cần probe macOS.
4. **"Thêm vào Dock" ghim cả 5** (`app_shortcuts.MAC_APPS`; bản sao Linux lên màn hình nền vẫn 3 app); văn bản nút đổi theo.
5. **Windows** (patch mới `hst-pdf-launchers.patch`, cuối series):
   - Lối tắt "HST PDF" ở Start menu + màn hình nền (theo `CREATEDESKTOPLINK`), icon `pdf_app.ico`, AppUserModelID
     `HASONTECH.HSTOffice.Pdf`, mô tả "View PDF files and sign them digitally." / "Xem tệp PDF và ký số."; thuộc module
     HST Draw (Start menu gắn component của `pdf_app.ico`, desktop gắn `desktophelper_pdf.txt`).
   - `shortcut.pm`: lối tắt non-advertised có `IconFile` là `.ico` riêng thì được ghi vào bảng Icon (trước đây luôn bỏ).
   - Mô tả lối tắt "HST Office"/Troubleshoot/desktop: "HST Office, the office suite provided by HASON TECH. See
     https://hasontech.vn"; vi giữ bản dịch HST, thêm `msgid_new` vào `l10n/vi-overrides.jsonl` dòng 9.
   - `scripts/windows/check-app-shortcuts.ps1` (windows-smoke) kiểm thêm HST PDF: đích, tham số, AppUserModelID, icon.
6. **Linux**: `pdf.desktop` dùng icon HST PDF (mục 2) và Exec mới (mục 1).

## Hook LibreOffice vs mã HST
- `hst-pdf-launchers.patch`: 80 dòng thêm/15 bỏ trong 9 tệp LO — scp2 khai báo (`folderitem_draw.scp` 60, `module_draw.scp` 5,
  2 `.ulf` 5), `Package_misc.mk` 3, `shortcut.pm` 3 (logic), `pdf.desktop` 8, `create_tree.sh` 2, vi `draw.po` 9.
  Áp với fuzz 0 trên cây sạch giải từ `/data/hst-upstream/dl-26.8.3.1` + toàn bộ series.
- Mã HST: `pdf_open.py` (158), `startup_activity.py` (+25), `app_shortcuts(_ui).py`, `hst_office_component.py` (+3),
  `apply-icon-overrides.py`, `make-app-launchers.py`, `check-app-shortcuts.ps1`; tài sản icon; README icon.
- Test mới: `test_pdf_open.py` (9), `test_pdf_launchers_patch.py` (9), `test_hst_pdf_app_icon.py` (3),
  `test_startup_activity_launchers.py` (5); sửa `test_app_shortcuts.py`, `test_macos_app_launchers.py`,
  `test_startup_prompts_after_work.py`.

## Kiểm thử
- `ci-quality.sh`: 320 tệp test unit + tests/brand + 29 lệnh kiểm tra, 0 lỗi; các test liên quan chạy cả `python3 -I -S`
  (không uno). `generate-brand-assets.py --check` 125 tệp, `render-app-icon-masters.py --check` 8.
- **MSI** q261119-013027-7446 (`HSTOffice_1.0.3_Win_x86-64_en-US_vi.msi`, HST5 slot 2): bảng Shortcut có
  `gid_Folderitem_HstPdf`(+`_Desktop`) → `soffice.exe --nodefault service:org.hst.office.vi.PdfOpen`, Icon `pdf_app.ico`;
  bảng Icon `pdf_app.ico` + `soffice.ico`; component gắn `gm_Brand_p_Draw`, desktop có điều kiện `CREATEDESKTOPLINK=1`;
  mô tả HST Office đã đổi.
- **HST5** (khóa console 02:26–02:46, đã xóa khóa): nâng cấp 1.0.2 → MSI này thành công;
  `check-app-shortcuts.ps1 -Expect installed` ok (5 app, HST PDF icon
  `C:\WINDOWS\Installer\{…}\pdf_app.ico`). Chạy thật trong phiên console:
  - Start menu "HST PDF": hiện hộp "HST PDF — Mở tệp PDF", bộ lọc "Tệp PDF (*.pdf)", **không có Start Center**;
    bấm Hủy → office thoát hẳn (không còn cửa sổ/tiến trình).
  - Lối tắt màn hình nền + chọn `launcher-test.pdf` → mở "launcher-test.pdf — HST PDF" (trình xem).
  - Sau đó gỡ 1.0.3 (lối tắt HST PDF và `pdf_app.ico` biến mất) và cài lại 1.0.2 bản phát hành (product code
    {31FFEB7C…}, khác bản trước {6D74666D…} nhưng cùng 1.0.2.10000).
- **Linux**: `pdf.desktop` dựng bằng `brand.pl` của cây đã vá → `Exec=… --nodefault "service:…?begin" %U service:…`,
  `Icon=vn.hasontech.hstoffice-pdf`; `desktop-file-validate` sạch, cả sau bước AppImage đổi Exec. Chạy thật (Xvfb, deb
  train_1.0.3-002 q261119-014056-1075 thay extension bằng bản của nhánh, hồ sơ mới): không tệp → hộp "HST PDF — Mở tệp
  PDF", không Start Center, Hủy → office thoát; có tệp → "launcher-test.pdf — HST PDF", không hộp thoại.
  Build deb của nhánh q261119-013028-4a3f (vm103, -j5) **đang chạy** lúc nộp: chưa kiểm bộ icon hicolor `-pdf` trong deb.

## Đợt 3 — hai việc đóng trước 18:00
1. **Office không cửa sổ khi thiếu dịch vụ** (extension HST tắt/hỏng). Nguyên nhân gốc trong LO: `dispatchwatcher.cxx`
   không đếm đối số `service:` là dispatch chờ, nên `dispatchFinished()` làm bộ đếm âm (-1) và quy tắc "dòng lệnh không để
   lại cửa sổ → thoát office" không bao giờ chạy. Đề xuất "bỏ `?begin`, dùng quy tắc sẵn có" không đủ vì chính quy tắc đó hỏng.
   Sửa mỏng: 1 dòng `m_nRequestCount++;` (+ chú thích) trước `dispatchWithNotification`, trong `hst-pdf-launchers.patch`
   (commit 076a992d). Khi có dịch vụ, terminate listener của `pdf_open` giữ office đến khi hộp thoại chạy (đường veto này
   nay được dùng thật). Thiếu dịch vụ → office tự thoát (người dùng không thấy gì nhưng không còn tiến trình ẩn, lần mở sau bình thường).
   - Test: `tests/runtime/check-pdf-launcher-linux.py` (office thật, Xvfb): launcher trống → hộp PDF, không Start Center,
     đóng → thoát; có tệp → trình xem, không hộp; **dịch vụ thiếu** (tên dịch vụ không tồn tại, cùng đối số) → office thoát
     trong 60 s. Trên build cũ (train q261119-014056-1075) ca thiếu dịch vụ **FAIL** đúng như lỗi; 5 ca kia PASS.
     `test_pdf_launchers_patch.py` kiểm hook đếm trước khi dispatch.
   - **Windows MSI q261119-032117-5f3c (076a992d), HST5** (khóa 04:14–04:18, đã xóa): hộp "HST PDF — Mở tệp PDF" vẫn hiện,
     Hủy → office thoát; `soffice --nodefault service:org.hst.office.vi.PdfOpenNotInstalled` → office tự thoát, không
     cửa sổ. Sau đó gỡ và cài lại 1.0.2.
2. **Deb Linux** q261119-032115-7937 (076a992d; thay q261119-013028-4a3f đã hủy vì cùng nhánh, commit cũ hơn):
   `usr/share/icons/hicolor/{16,24,32,48,64,128,256,512}x…/apps/vn.hasontech.hstoffice-pdf.png` + `scalable/…pdf.svg` có đủ,
   trùng byte với `assets/brand/icons/hst-pdf-*`; `pdf.desktop`: `Icon=vn.hasontech.hstoffice-pdf`, Exec mới,
   `desktop-file-validate` sạch; `check-desktop-entries.py` → 9 launcher, rc=0. `check-pdf-launcher-linux.py` trên deb này:
   **6/6 PASS**, kể cả ca thiếu dịch vụ.

## Xung đột merge dự kiến
- `patches/libreoffice/series`: dòng cuối `hst-pdf-launchers.patch` — hầu hết nhánh 1.0.3 cũng thêm ở cuối; giữ cả hai, `hst-pdf-launchers.patch` đứng cuối (đã gặp và giải 1 lần khi merge 4a32e4da)
  (patch này không trùng tệp LO với patch của nhánh khác — đã kiểm mọi nhánh `origin/*1.0.3*`).
- `hst_office_component.py` (SERVICES, thêm ở cuối): features-engine, hst-equation, mailmerge, ribbon-custom, vnd-usd.
- `l10n/vi-overrides.jsonl`: ribbon, ribbon-custom, core-bugs, train sửa tệp này (không đụng dòng `TOOLTIP_SOFFICE`).
- `startup_prompts.py` với misc, unrepro-reports, updater (như đợt 1; nên thêm `"mac_launchers"` vào `FOR_PERSON`).

## Ghi chú vận hành
- HST5: hồ sơ thử `kiemtra` có mục khôi phục tài liệu sót của agent khác (`C:\hst-test\update-e2e-u4\probe.rtf`) chặn
  mọi lần mở; đã bỏ mục `RecoveryList` và chuyển `backup\hst-recovery-index.txt` sang
  `C:\hst-test\pdf-launcher\hst-recovery-index.txt.leftover`.
- `/home/wt-103-mac-launchers` vẫn bẩn do stash pop nhầm (đợt 1); stash ribbon còn nguyên — chờ chủ dự án dọn.

Status: DONE_WITH_CONCERNS
Summary: Đủ 6 mục: HST PDF mở hộp chọn tệp PDF trên Windows/Linux (Hủy không mở gì, không Start Center; đã chạy thật trên HST5), icon HST PDF ở mọi định dạng và mọi lối vào, câu hỏi khởi động không còn bị hoãn khi mở qua launcher, Dock ghim 5 app, lối tắt HST PDF + mô tả HST trên Windows (MSI q261119-013027-7446). Hook LO ~100 dòng (phần lớn khai báo scp2; logic: 3 dòng shortcut.pm + 1 dòng dispatchwatcher). Office không còn chạy ngầm khi thiếu dịch vụ; deb có đủ icon HST PDF.
Concerns/Blockers:
- macOS chưa build lại (chỉ build ở RC): icon HST PDF trong launcher, Dock 5 app và quy tắc tài liệu trống chỉ kiểm bằng unit test.
- Thiếu dịch vụ: office thoát lặng lẽ (không hiện gì) — an toàn, nhưng người dùng chỉ thấy "không có gì xảy ra"; đây chỉ xảy ra khi extension HST bị tắt/hỏng.
- Đợt 1 còn: Draw/PDF trên bản Developer ID và dmg Intel chưa kiểm.
