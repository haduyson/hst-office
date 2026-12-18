# Phase 4g — Tùy chỉnh ribbon và thẻ "Sử dụng gần đây"

- Nhánh: `feat/ribbon-custom-1.0.3` (worktree `/home/wt-103-ribbon-custom`), HEAD `36d015aa`.
- Đã merge `origin/feat/ribbon-1.0.3` mới nhất (`6570a8e6`), trong đó có bản sửa lỗi Draw không có ribbon `a5f0111b`.
- Trạng thái: xong. Đã kiểm trên máy thật cả Linux và Windows (HST4, theo chỉ định của S0).

## Bố cục mã

- Module gbuild mới `hst/`, toàn bộ là mã HST (`LicenseRef-HST-Proprietary`), mô tả trong `hst/README.md`.
  - `hst/ribbon/core/` chỉ dùng C++ chuẩn:
    - JSON;
    - layout mặc định và layout hiệu lực;
    - `custom-<app>.json` (merge, diff, gói xuất/nhập);
    - các thao tác sửa của hộp thoại;
    - lịch sử lệnh: xếp hạng `count·0.5^(tuổi/7)`, 30 ngày, tối đa 300 lệnh, danh sách lệnh nhiễu có ghi chú;
    - kế hoạch thẻ gần đây.
    Dựng thành thư viện tĩnh `hst_ribbon_core`.
  - `hst/ribbon/lo/` là adapter liên kết vào sfx:
    - `ribbon-custom-controller`: đọc ribbon đã dựng, áp tùy chỉnh trước layout đầu tiên, thẻ gần đây, các hook;
    - `ribbon-customize-dialog`: hộp thoại;
    - `ribbon-usage-recorder`: ghi theo lô (timer 60 giây và khi thoát);
    - `ribbon-custom-service`: UNO `vn.hasontech.hst.RibbonCustomization` (XJob);
    - `ribbon-ui-markup`: sinh `.ui` nhóm v3;
    - `ribbon-profile-files`: tệp hồ sơ tại `<user>/hst-ribbon/`.
  - Test: `hst/qa/unit/ribbon-core-test.cxx` (`CppunitTest_hst_ribbon_core`, 15 test).
- `sfx2/uiconfig/ui/hstribboncustomizedialog.ui` là tệp mới. Nó không có GtkImage nào, và các `.ui` sinh ra cũng không.
- Patch: `hst-ribbon-custom.patch` (tệp mới) và `hst-ribbon-custom-hooks.patch` (hook), đặt cuối `series`.
- Extension:
  - Tùy chọn › HST Office › Ribbon: `OptionsDialog.xcu`, `dialogs/Ribbon.xdl`, `python/hst_office/ribbon_options.py`;
  - nút Tùy chỉnh ribbon, công tắc thẻ, Xóa lịch sử.
- Test runtime: `tests/runtime/check-ribbon-customize.py` (Linux) và `tests/runtime/check-windows-ribbon-customize.py`.

## Số dòng hook so với mã HST

| Loại | Dòng |
|---|---|
| Hook C++ trong tệp LibreOffice: `SfxNotebookBar.cxx` +2, `unoctitm.cxx` +3, `NotebookbarTabControl.cxx` +3 | 8 |
| Hook trong tệp HST của ribbon-103 (`HstQuickAccess.cxx`) | +4/−1 |
| Khai báo dựng: `RepositoryModule_host.mk` +1, `Library_sfx.mk` +10, `UIConfig_sfx.mk` +1, `sfx.component` +4 | 16 |
| Bản dịch `translations/source/vi/sfx2/messages.po` (40 chuỗi) | 200 |
| Mã HST mới (`hst/` cùng `.ui`) | 5658 |
| … trong đó core / adapter | 2023 / 2603 |

Kiểm tra include: lệnh `grep '#include <' hst/ribbon/core` chỉ ra header chuẩn (`algorithm array cmath cstddef cstdint cstdio cstdlib map optional set string string_view utility vector`). Core không dùng header UI hay header LibreOffice nào.

## Cách hoạt động (tóm tắt đợt 1)

Hook trong `SfxNotebookBar::StateMethod` áp tùy chỉnh trước layout đầu tiên (Tabbed `notebookbar.ui` của Writer,
Calc, Impress, Draw; không áp khi chạy LOK). Thẻ gần đây đứng sau Trang đầu, được dựng khi hiện ra, bớt lệnh cho
vừa. Lịch sử ghi ở `SfxDispatchController_Impl::dispatch` (map trong bộ nhớ, ghi tệp theo lô). Lối vào: nhấp phải
vào hàng thẻ hoặc nền nhóm, menu chuột phải của lệnh, Tùy chọn › HST Office › Ribbon.

## Các lỗi tìm ra khi kiểm và cách sửa

1. **Biên dịch** (queue `q261118-161143-7d16`): thiếu `vcl/commandevent.hxx` và `tools/long.hxx`, `startsWith` nhận concat. Sửa ở `8caeb373`.
2. **CppunitTest** (`q261118-171434-5520`): `CPPUNIT_PLUGIN_IMPLEMENT` cần `sal/types.h`. Sửa ở `ddda5017`.
3. **Tắt thẻ và Tùy chỉnh từ Tùy chọn không có tác dụng**:
   - Nguyên nhân: notebookbar nằm trong border window chứ không phải con của WorkWindow, nên `TabControl::GetSystemWindow()` trả về null, và Reloader/`OfFrame` không tìm ra ribbon.
   - Sửa: so khớp qua cửa sổ của frame (`SystemOf(xFrame)`) ở `d7bd256e`.
4. **Lệnh nhiễu**: Writer tự dispatch `.uno:UpdateInputFields` khi mở tài liệu, nên lệnh này đã được thêm vào danh sách nhiễu (`d7bd256e`).
5. **Nhóm sinh ra lệch hàng v3 3 px** (dump: band 21, edge 21):
   - Nguyên nhân: `PriorityHBox` của trang sinh ra dùng `valign=center`, khác với thẻ có sẵn.
   - Sửa ở `7ec8164a`: bỏ `valign=center`, thêm `spacing 6` và grid `row-spacing 3` / `column-spacing 4` như nhóm có sẵn.
   - Kết quả: 0 vi phạm.

## Kiểm thử

| Mục | Kết quả |
|---|---|
| `CppunitTest_hst_ribbon_core`, queue `q261118-180606-040d` | PASS |
| Core qua g++ ASan/UBSan độc lập (chỉ test core) | OK, 15 test |
| `tests/unit` toàn bộ (2538 test) | OK |
| `gla11y-fresh-tree.sh` | 0 fatal; layout v3 0 lỗi; parity v3 0 lỗi (ribbon mặc định không đổi) |
| Patch áp lên cây sạch | khớp từng byte |
| Dựng Linux (deb, rpm, AppImage) | `q261118-180607-5e13`, `q261118-190430-a4dd`, `q261118-195513-296b` |
| Dựng Windows (MSI) | `q261118-171436-18f1`, `q261118-190431-527e`, `q261118-203545-d12f` (`6570a8e6`) đều OK |
| GitHub Linux package | run `44305963276` vẫn chạy lúc 21:41 (đã hơn 2 giờ) |
| Runtime Linux (Xvfb, AT-SPI) trên `6570a8e6` | **60/60 PASS**, 4 ứng dụng |
| Dump layout v3 của thẻ "Của tôi" và "Sử dụng gần đây" (`check-ribbon-v3-dumps.py`) | 8 dump, 0 vi phạm |
| Windows HST4, MSI `d12f` (`check-windows-ribbon-customize.py`) | **29/29 PASS**, 4 ứng dụng |

Runtime Linux (Writer, Sheets, Slides, Draw): thẻ gần đây, lịch sử ghi ra hồ sơ, thẻ "Của tôi" sau khởi động lại, menu
chuột phải (QAT + "Tùy chỉnh ribbon…"), công tắc tắt/bật. Bằng chứng: `/data/hst-agents/ribbon-custom-103/evidence/linux/`.

Windows HST4 (MSI `d12f`, image quản trị, a11y UNO, không gõ/nhấp; khóa 21:19–21:40): 29/29 PASS, 4 ứng dụng.
Bằng chứng: `/data/hst-agents/ribbon-custom-103/evidence/windows-hst4/`.

## Vấn đề mở

- Bề rộng còn trống của thẻ gần đây là ước lượng: TabControl trừ vị trí trang, trừ scale×(360+8+8+12) dành cho banner nhỏ nhất. Dump cho thấy layout v3 đạt, nhưng số lệnh tối đa ở cửa sổ hẹp chưa đo riêng.

## Đợt 2 (19/11)

HEAD `fadda75f` (sửa ở `3bb86dea`, test Windows `fcbdd976`/`6daf9f23`; merge ribbon `ef5e1b59` + lo `e35b1353` lúc 15:30, fuzz 0: 453 patch, unit OK), đã push.
- **Merge base:** `origin/feat/ribbon-1.0.3` `77760660` (mới hơn 4c5d61e2) rồi `b387e30c` lúc 13:10 (đều sạch), và
  `origin/feat/lo-26.8.3.1` `5c696fa9` (xung đột `series`: giữ dòng base, hai patch ribbon-custom vẫn ở cuối).
- **Fuzz 0:** cây pristine 26.8.3.1 (+ .po từ tarball translations), series = lo 5c696fa9 + ribbon b387e30c + 2 patch
  của nhánh: 453 patch áp được với `--fuzz=0` (kiểm lại lúc 13:10).

**Quyết định của chủ dự án (19/11 01:00): tắt thẻ "Sử dụng gần đây" KHÔNG được xóa lịch sử.**
- Nguyên nhân/hiện trạng: mã 36d015aa đã đúng (`SetRecentEnabled` chỉ ghi `settings.json`, `ClearHistory` chỉ chạy
  từ "Xóa lịch sử"). Nhưng quy tắc nằm trong adapter (cần LO), không có test nào giữ nó.
- Sửa (`3bb86dea`, chỉ mã HST): thêm `hst/ribbon/core/ribbon-usage-store.{hxx,cxx}` (`UsageStore`, C++ chuẩn, không
  I/O, tệp hồ sơ qua callback). Store giữ công tắc và lịch sử từng ứng dụng: tắt thì ngừng ghi, giữ lịch sử trong bộ
  nhớ và trong hồ sơ; chỉ `clearAll()` mới xóa. `ribbon-usage-recorder.cxx` (adapter) chỉ còn I/O hồ sơ, timer và
  mutex (242 còn 183 dòng). README `hst/`, header patch đã cập nhật.
- Red/green: `testSwitchingOffKeepsTheHistory` trong `CppunitTest_hst_ribbon_core`. Test đỏ trước (chưa có
  `UsageStore`); sau khi sửa thì 16/16 OK (g++ ASan/UBSan độc lập). **Đột biến** `setRecentEnabled(false)` → `clearAll()`
  làm test FAIL (dòng 355), tức là test thật sự bắt được việc xóa khi tắt. Queue `q261119-093308-6406`
  (`--modules hst,sfx2`, 3bb86dea): adapter biên dịch được, CUT PASS. Python: `test_ribbon_options`
  thêm "tắt không gọi clearHistory" (OK).
- Hook/HST-owned của đợt 2: 0 dòng trong tệp LibreOffice; +193 dòng mới (store) và −59 dòng (recorder), đều là mã HST.
- Hạ tầng: lint patch của queue chặn module mới `hst/`; S0 đã sửa (infra cc82dc79), sau đó submit bình thường.

**Kiểm tra Windows HST5** (`tests/runtime/check-windows-ribbon-customize-menus.py`, MSI `q261119-100536-a1c0` của
3bb86dea, image quản trị, không chuột: chọn thẻ/focus qua a11y UNO, Shift+F10 và phím mũi tên/Enter/Escape bằng
SendInput có guard), lần 13:58, `/data/hst-agents/ribbon-custom-103/evidence/windows-hst5b/`:
- **Quyết định của chủ dự án giữ được trên Windows**: Writer và Calc tắt rồi bật lại thì lệnh đã dùng vẫn còn trên thẻ
  (PASS). Khởi động lại khi đang tắt thì thẻ vẫn tắt; bật lên thì lịch sử còn nguyên (PASS).
- Shift+F10 trên hàng thẻ mở menu có "Tùy chỉnh ribbon…", nhưng Enter không mở hộp thoại (6/16 FAIL, đều ở bước
  menu bàn phím). Nguyên nhân có khả năng nhất: menu mở bằng phím chưa tô sáng mục nào. Script sửa ở `6daf9f23`:
  nhấn Down cho tới khi mục được chọn (đọc trạng thái a11y), rồi mới Enter.
  **Chưa chạy lại** bản sửa này trên HST5: các lượt sau dành cho pop-up cập nhật (ưu tiên phát hành). Mở hộp thoại
  qua menu chuột phải đã PASS trên Linux; trên Windows mới chứng minh được là menu có mục này.
- Trên Linux, menu chuột phải và hộp thoại đều PASS (Writer/Sheets/Slides, .deb train-008).

**Runtime Linux trên .deb train-008** (`check-ribbon-customize.py`, Xvfb :144): Writer/Sheets/Slides 55 PASS. Draw:
4 check **bị chặn** bởi crash (không phải lỗi ribbon-custom; S0 giao cho a11ycrash-103). Draw crash trong `libsdlo.so` (+0x488850 ← +0x1f925b) khi AT-SPI đi qua cây a11y; lần khởi động sau hiện câu
hỏi gửi báo lỗi, chặn thẻ. **Crash cùng stack trên .deb train-006 (base + updater, KHÔNG có ribbon-custom)**, nên
không do nhánh này. Đã báo S0 lúc 14:20.

**Build:** train `train/1.0.3-008` (3bb86dea, --test CppunitTest_hst_ribbon_core): **passed** (Linux + Windows, 7 test gồm CppunitTest_hst_ribbon_core). Unit
`tests/unit` 2583 OK (14 skip). gla11y: không có thay đổi `.ui` trong đợt này.

## Concerns (quyết định của chủ dự án)

- Hook trong `HstQuickAccess.cxx` (tệp của ribbon-103) được sửa trong patch của tôi, không sửa patch của họ. Cần S0 xác nhận.
- Lệnh chỉ thêm được vào nhóm do người dùng tạo. Nhóm có sẵn chỉ được ẩn, hiện hoặc đổi thứ tự, và không đổi tên.
- Windows: chưa có lần chạy xanh cho bước Shift+F10 → Enter mở hộp thoại tùy chỉnh (script đã sửa ở `6daf9f23`, đã
  đẩy lên HST5, chờ một lượt khoảng 8 phút).

Status: DONE_WITH_CONCERNS. Quyết định của chủ dự án (tắt thẻ không xóa lịch sử) đã làm, có test đỏ/xanh, train-008
passed, chạy đúng trên Windows và Linux; fuzz 0 trên ribbon `ef5e1b59` + lo `e35b1353`. Còn mở: Shift+F10 trên Windows và
Draw (bị chặn bởi crash a11y của base).
