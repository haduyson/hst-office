# Phase 15 — Tích hợp lớp áo tầng 2+3 vào rc/1.0.3

Trạng thái: **xong — đã gộp vào rc/1.0.3 @4efb9498** (`--no-ff`, đầu nhánh 27493a29; cập nhật 21/11 15:30).

## Nhánh và nền
- Worktree `/home/wt/coat-p15`, nhánh `feat/hst-ui-coat-integration-1.0.3`, tạo từ `rc/1.0.3` @b1b94421.
- Đã gộp (`--no-ff`, theo thứ tự): menus @00a62ace (kéo theo tokens @894407fc, tier1 @2f06f1fd, tier1-controls2 @0b421de9,
  design-tokens-skin), ribbon @d3ac2024, backstage @5215decd, sidebar @afc865c8, statusbar @68c11e05, doctabs @596c885e,
  icons @67295bbb, dialogs-a @dd7d8e1d, dialogs-b @8639b964, dialogs-c @1c509bd7, dialogs-d @8248196a (kéo theo
  dialog-spacing @e6f6821f, dialog-inventory @7a9abb35). Tier 1 trước đó chưa có gì trong rc/1.0.3.
- Gộp lại rc ba lần (không force-push): @d154ae2a (b263f833), @01189e31 (fc517dcf, guard tab + OMML) và @4affbbe9
  (27493a29, batch-05: OMML 659ea57e, border 5cc3819c, statusbar 189fbdad; không xung đột). Xung đột git duy nhất: đuôi
  `series` — giữ dòng của rc trước, khối lớp áo sau.
- Bản sửa hover `fix/coat-list-hover-cost-1.0.3` @557f4415 (4048d35f). Ứng viên caps 5b5fac74 không lấy (chậm hơn trên Linux,
  lệch 2–8 điểm ảnh góc). Chủ dự án chấp nhận chi phí hover của 557f4415 (21/11 11:45): khoảng 3 % riêng phần tô sáng trên
  Linux, dưới 1 ms mỗi lần đổi dòng trên Windows.

## Series (fuzz 0)
- Thêm sau `hst-ui-coat.patch`: `hst-ui-coat-frame-tokens`, `hst-ui-skin-tier1-controls2`, `hst-ui-coat-switch-high-contrast`
  (mới, pha 15), `-ribbon`, `-backstage`, `-sidebar`, `-statusbar`, `-menus`, `-doctabs`, `-dialog-spacing`, `-dialogs-a`…`-d`;
  `hst-ui-coat-icons.patch` ngay sau `hst-icon-theme-fractional-scale.patch`.
- Kiểm: script dựng cây từ `/data/hst-upstream/libreoffice-26.8.3.1-pristine` + tarball translations/dictionaries, áp từng
  patch `--fuzz=0`. Đầu nhánh 27493a29 (rc @4affbbe9): **568/568 áp sạch**, không `.rej`.
- Hòa giải ngữ cảnh hunk (không đổi nội dung thêm): `vcl/Module_vcl.mk` (ribbon, statusbar, menus), `vcl/Library_vcl.mk`
  (statusbar; ribbon sau `HstRibbonRow` của rc), `sfx2/Module_sfx2.mk` (sidebar sau backstage), `NotebookbarTabControl.hxx`
  (ribbon, sau `Paint` của rc).
- `framework/Module_framework.mk`: patch icons thêm `CppunitTest_framework_menuimages` vào cuối danh sách slowcheck, làm hỏng
  ngữ cảnh của `hst-document-tab-modal-guard.patch` (rc). Sửa phía lớp áo: test icons đăng ký trên dòng riêng sau `endif`;
  patch của rc giữ nguyên (754c03af).
- AppMark: khối `hst::design::AppMark`/`Palette::aAppMark` dời từ patch doctabs sang `hst-ui-coat-frame-tokens.patch`.

## Sửa mã
- **TabBar:** `TabBar::Item` gọi `hst::ribbon::SetButtonLook(…, ButtonLook::SidebarTab)`; `Theme::DrawHstTabBarFrame` bỏ vạch
  nhấn vẽ trùng; test sidebar đổi theo.
- **High Contrast GTK (nguyên nhân chứng minh bằng gdb trên gói thật):**
  1. `Window::ImplUpdateGlobalSettings` gọi `UpdateSettings` của khung (nơi `ApplyGtkCoat` cài CSS) rồi mới áp
     `Accessibility/HighContrast`/`SAL_FORCE_HC`. Sửa: vcl chuyển style cuối cho listener (`SetGlobalStyleListener`/
     `NotifyGlobalStyle`, 1 lời gọi trong `settings.cxx`).
  2. Kiểm thật trên Linux cho thấy vẫn chưa đủ: `MenuBarWindow::ImplInitStyleSettings` và `MenuFloatingWindow::ApplySettings`
     gọi thẳng `UpdateSettings` của khung; gtk3 lấy high contrast chỉ từ tên theme GTK nên CSS được cài lại sau thông báo
     (vết gdb: ADD → NOTIFY → REMOVE → … → ADD cuối từ `Application::SetSettings`). Sửa (ed87938b): backend gtk3 nhớ chế độ
     high contrast cuối của LibreOffice và không cài CSS khi nó bật.
  - Kiểm `hc-check.py` (hộp thoại Đoạn văn, theme Adwaita, `HighContrast=2`): trước sửa — bật/tắt lớp áo khác nhau; sau sửa
    (gói 754c03af) — **giống hệt**; đối chứng không high contrast vẫn khác (lớp áo hiện).
- **readSwitch:** cấu hình chưa đọc được → dùng mặc định (bật) nhưng không nhớ. Test `coat-switch-test.cxx` (3 ca).
- **Thẻ tài liệu đã sửa đổi (b6c781a6):** ảnh tích hợp cho thấy tab có dấu sửa đổi ● cắt tên thành "Không t…" dù dư chỗ (cả
  Linux và Windows): độ rộng tự nhiên của lớp áo không tính chỗ dấu. Sửa: `CoatTabChromeWidth(fScale, bModified)` cộng
  dấu + khe; tab chưa sửa giữ nguyên từng điểm ảnh. `testChromeWidthMatchesPaint` chạy cả tab đã sửa.
- **a11y đợt C:** `presentationdialog.ui`, `paranumberingtab.ui` (label-for/labelled-by), bỏ suppression thừa trong `sdraw.suppr`.
- **Checker:** `--all` gồm ca riêng của các đợt; 6 đề xuất của templates-dialog.md. Unit test
  `tests/unit/test_hst_dialog_layout_check_windows.py` 9/9.

## Chuỗi
- Hai đề xuất (tiêu đề Chèn bảng của Slides; nhãn Preset/Format/Field ở Đầu trang/Chân trang của Sheets) **đã có sẵn** trên
  `fix/vi-insert-table-title-1.0.3` (nay trong rc). Không nhân bản. `check-access-keys.py --strict`: 0 lỗi.

## Kiểm tĩnh và unit
- gla11y (`scripts/patches/gla11y-fresh-tree.sh` trên cây đã áp series của 27493a29): 8 mô-đun rc=0 fatal=0; bản build
  đầy đủ (UIConfig chạy gla11y, lỗi fatal làm hỏng build) xanh.
- `test_ui_layout_rulebook.py` 17/17.
- Bộ unit Python (391 tệp `tests/unit` + `tests/brand`, cách chạy của `ci-quality.sh`): 1 lỗi `test_mail_merge_design`
  (ImportError `XCallback`) — **lỗi y hệt trên rc @01189e31**. `test-hst-icon-weight-check.py` đạt trên cả rc và nhánh
  (~290 s; lần đầu quá 600 s do máy tải nặng).

## Build
- Xanh đầy đủ q261121-101703-d09f @4048d35f: 22/22 PASS. Hover (controls2): di chuột 596,9 µs, tắt lớp áo 556,2 µs
  (×1,073 cả danh sách); cuộn một dòng 2226,4 µs vs 2342,4 µs.
- Xanh cuối q261121-134854-8e87 @27493a29: **24/24 PASS** (22 của pha + `sw_core_view`, `framework_dispatch` của batch-05).
  Hover: 572,3 µs vs 565,3 µs tắt lớp áo (×1,012 cả danh sách). Chủ dự án đã chấp nhận chi phí hover của 557f4415.
- Gói Linux q261121-123900-32e5 và MSI q261121-123903-e0ce @b6c781a6 (pin; giống lớp áo của đầu nhánh, sau đó chỉ thêm
  batch-05 của rc).

## Ảnh và kiểm máy thật
- Linux (Xvfb, gtk3, gói q261121-101608-9949): `/data/hst-agents/coat-23/phase-15-linux-before-after.png` (48 cặp).
  0 tệp `.ui` có `domain="hst-`. Kiểm hộp thoại gtk3 vi 100 %: 137 hộp thoại, 0 lỗi bố cục; Tùy chọn cao 1104×824 > 1366×768
  trên gtk3 (đã biết từ phase 09: 1120×861), Windows là cổng.
- Windows HST5 (giải nén `msiexec /a`, không cài): 0 tệp `.ui` có `domain="hst-` (1276 tệp). Tùy chọn và Tùy biến vừa
  1366×768 @100 %, 0 lỗi (MSI cuối). Bảng ảnh cuối `/data/hst-agents/coat-23/phase-15-windows-before-after.png`: 72 cặp
  (3 ứng dụng × ribbon/sidebar/thanh trạng thái/thẻ tài liệu/backstage/menu chuột phải × sáng/tối × 100/125 %), không hồi quy;
  tab đã sửa hiện đủ "Không tên 1 ●". Thang chia trả về 100 %. Bản giải nén trên HST5 và HST4 đã xóa.
- Hiệu năng (driver `coat-perf.py`, lớp áo 0/1 xen kẽ, mỗi thao tác đo tới khi office rảnh):
  - HST5 (phím UITest trong office, n=6): tỉ lệ bật/tắt 0,88–1,14 (Ký tự 1,06; Kiểu trang 1,14; Tìm-thay 1,11; menu
    chuột phải 0,98; cuộn trang 0,88; thẻ tài liệu 0,91).
  - HST4 (không phím, phiên Admin rảnh, 100 %, n=9): 0,92–1,03 trừ Tùy biến: một lượt bật lớp áo bị nhiễu cả 3 mẫu
    (12,9 s/2,8 s/4,9 s); hai lượt bật còn lại bằng lượt tắt (~0,8 s sau lần mở đầu ~2,8 s).
  - Linux gtk3 125 %: 137 hộp thoại, 0 lỗi; 12 hộp thoại vượt 1366×768@125 trên gtk3 (chỉ ghi nhận, như phase 09).
- macOS: run 44851700151 (full); probe ảnh 44872385096 trên nhánh tạm `build/hst-ui-coat-macos-shots` (không gộp).

## Tệp dùng chung với nhánh khác
`patches/libreoffice/series` (đuôi), `vcl/Module_vcl.mk`, `vcl/Library_vcl.mk`, `sfx2/Module_sfx2.mk`,
`framework/Module_framework.mk`, `framework/source/uielement/documenttabbar.cxx`, `hst-ribbon-v3-ui.patch` (ngữ cảnh).

## Sai sót và lưu ý
- Lượt đo HST4 đầu tiên (perf-hst4-final) chạy **có** phím UITest (sự kiện VCL trong tiến trình office, không phải nhập liệu
  OS) do `perf.cmd` chỉ chuyển 4 tham số nên `--no-keys` bị rơi. Đã đo lại bằng `perf2.cmd` với `--no-keys`; số chính thức
  của HST4 là lượt này.
- Khi hủy lượt HST4 đang chạy (MSI đang build trên HST4), đã gỡ 2 tác vụ `hst-test-ui-*` còn sót, trong lúc khóa console
  là của coat-p15; cả hai do lượt của tôi tạo.
- Ba lần gửi nhầm mã job cho S0 (đã đính chính ngay).
- Ảnh macOS (run 44851700151 @765f5c2f) còn lỗi cắt tên tab đã sửa ở b6c781a6; chưa có dmg mới cho đầu nhánh.
- `test_mail_merge_design` lỗi ImportError `XCallback` cả trên rc: lỗi có sẵn, không thuộc pha này.
