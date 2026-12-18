# Báo cáo phase 02: ribbon trong lớp áo khung HST

Cập nhật 21/11/2026 (Asia/Saigon). Người thực hiện: coat-p02 (Claude).

## Kết quả
- **Xong kèm lưu ý.** Ribbon (notebookbar dạng thẻ) được vẽ theo token khung, giống nhau trên Windows và Linux (gtk3), sáng/tối, 100/125 %. Mọi thay đổi chỉ là vẽ: kích thước, vị trí, thứ tự, thang co giãn, keytip, tooltip, tên accessible và banner đều giữ nguyên (đã đo, xem "Kiểm tra").
- Một patch mới: `patches/libreoffice/hst-ui-coat-ribbon.patch`. Patch áp với fuzz 0 sau toàn bộ series, `hst-ui-coat-frame-tokens.patch` và các sửa ribbon 125 % (scratch tree dựng từ bản pristine, không có tệp `.rej`). Tôi không sửa `series`, `.po`, l10n overrides hay `.suppr`. Không đổi tệp `.ui` nào, nên gla11y không áp dụng.
- **Chủ dự án:** xin duyệt ảnh [phase-02-ribbon-before-after.png](phase-02-ribbon-before-after.png): Writer Trang đầu, Windows và Linux, sáng/tối × 100/125 %, mỗi trạng thái có ảnh trước và sau.

### Nhánh
| Nhánh | Nội dung |
|---|---|
| `feat/hst-ui-coat-ribbon` (đã push) | Gốc `feat/hst-ui-coat-tokens` @894407fc + 10 commit của `fix/ribbon-125-on-rc`, gồm cả bản cuối 4dce1afb (cherry-pick sạch). Sau đó: `8477f27c`/`cbc728a0` đỏ, `ea50ec25`/`390773b7` xanh, `d3ac2024` công cụ chụp. |
| `build/hst-ui-coat-ribbon{,-red}{,-v2}`, `build/hst-ui-coat-ribbon-v3` | Nhánh tạm: phase + `hst-ui-coat-frame-tokens.patch` + `hst-ui-coat-ribbon.patch` trong series. Chỉ dùng để build, không gộp. |

## Thay đổi
- **Công tắc.** Lớp áo bật khi đủ bốn điều kiện: `HSTRibbon/OwnerDraw` bật, `FrameCoat/Ribbon` bật, lớp áo chung bật (`UiCoat`/`HST_UI_COAT`) và không ở chế độ tương phản cao (`hst::ribbon::coatActive`). Thiếu một điều kiện thì ribbon vẽ y như trước.
- **Bề mặt.** Tab control của notebookbar là một mặt phẳng `aFrameSurface` trên mọi nền tảng, không gradient (D13). Ribbon không còn vẽ pane/header native (trước đây gtk3 có viền bo). Một vạch `aFrameDivider` dày đúng 1 điểm ảnh thiết bị chạy dọc mép dưới, ngăn ribbon với tài liệu.
  - Mỗi trang ribbon nhận nền điều khiển `aFrameSurface`. Nhờ vậy tab body (native hoặc của lớp áo tầng 1) và các con trong suốt đều hiện đúng bề mặt.
- **Nhóm.** Vạch tách nhóm (FixedLine dọc) là một đường 1 px `aFrameDivider` (3,18:1 sáng, 3,48:1 tối).
  - Tiêu đề nhóm dùng `aMuted` nếu đạt 4,5:1 trên bề mặt. Ở chế độ sáng `aMuted` chỉ đạt 4,46:1, nên lấy màu caption của ribbon (#536379, 5,65:1).
  - Cỡ chữ tiêu đề giữ nguyên, không dùng `type::Caption` 0,85×. Lý do: cỡ nhỏ hơn đổi bố cục dải tiêu đề và khó đọc dấu tiếng Việt xếp chồng.
  - FixedText/FixedLine hỏi `hst::ribbon::CoatColor` lúc vẽ, nên đổi theme hoặc tương phản cao áp dụng ngay. Tiêu đề đã có màu riêng giữ màu đó.
- **Nút.** Bo `radius::Control` bằng `hst::design::DrawRoundRect` (sắc nét trên Skia/GDI/Cairo/Quartz):
  - hover: `aHover`;
  - nhấn: `aPressed`;
  - đã chọn: `aPill` + viền 1 px `aSelectedIndicator`.
  - Nút chia lớn tách hai phần bằng `aFrameDivider`.
  - Nút đang sáng không còn bị tô trước bằng màu cửa sổ, nên góc bo không lộ khung trắng.
- **Thẻ (D6).** Thẻ đang chọn có gạch chân dày `size::TabIndicator`, màu `aSelectedIndicator`, rộng bằng nhãn. Thẻ dưới chuột có viên `aHover`. Nhãn thẻ màu `aText`. Thẻ ngữ cảnh giữ dải và màu nhận diện, nút Tệp tin giữ màu thương hiệu.
- **Móc cho phase 04 (theo ghi chú S0).** `hst::ribbon::SetButtonLook(ToolBox&` hoặc `weld::Toolbar&, ButtonLook::SidebarTab)` chỉ được đọc trong `ToolBox::ImplDrawButton`, không đổi kích thước nút.
  - Khi `FrameCoat/Sidebar` bật: thẻ đang mở là viên `aPill` (bo Control) với vạch `aSelectedIndicator` 2 px ở mép đầu, giống CSS gtk3; hover `aHover`, nhấn `aPressed`. Với RTL, vạch tự lật sang phải.
  - Còn thiếu: phase 04 cần gọi móc này cho mỗi nút thẻ trong `TabBar.cxx`. Tôi không sửa tệp đó.
- `css/ribbon.cxx` vẫn rỗng, có ghi chú lý do: ribbon trên gtk3 cũng là VCL. CSS sẽ lan ra GTK của cửa sổ khác.

### Đường vẽ thực tế
Windows (Skia/GDI), gtk3 (Cairo) và macOS (Quartz) đi chung một đường:
- `TabControl::Paint` vẽ bề mặt (`tabctrl.cxx`, nhánh `bHstCoat`);
- `TabControl::ImplDrawItem` vẽ thẻ và nhãn (`DrawTabItem`);
- `ToolBox::ImplDrawButton` và `ImplErase` vẽ nút (`toolbox.cxx`);
- `FixedLine::ImplDraw` và `FixedText::ApplySettings` vẽ vạch nhóm và tiêu đề (`fixed.cxx`);
- `TabPage::Paint` vẽ tab body qua lớp áo tầng 1 với nền trang.

### Phần móc và phần của HST
- **Móc trong tệp LibreOffice (~50 dòng):** `fixed.cxx` 11, `tabctrl.cxx` 9, `toolbox.cxx` 12, `toolbox.h` 2, `NotebookbarTabControl.{hxx,cxx}` 37 (gồm vòng đời sự kiện), `Library_vcl.mk`/`Module_vcl.mk` mỗi tệp 1 dòng.
- **Tệp HST:**
  - mã mới: `vcl/source/control/HstRibbonCoat.cxx` (332 dòng, LicenseRef-HST-Proprietary) và `vcl/inc/HstRibbonCoat.hxx`;
  - API trong `include/vcl/HstRibbonPaint.hxx` (+66);
  - test: `vcl/qa/cppunit/hst/ribbon-coat-test.cxx` cùng `vcl/CppunitTest_vcl_hst_ribbon_coat.mk`, và `tests/runtime/check-ribbon-coat.py`.

## Kiểm tra
- **Đỏ:** q261120-204911-97a0 (`build/…-red-v2`). `CppunitTest_vcl_hst_ribbon_coat` chạy 8 test: 6 hỏng đều do assertion, 0 lỗi/crash. 2 test giữ nguyên hành vi cũ (công tắc tắt, tương phản cao) vẫn đạt, đúng chủ đích.
- **Xanh:**
  - q261120-204915-4166: `vcl_hst_ribbon_coat` 8/8, `vcl_hst_coat` (tầng 1, có `testTabRowIsOneSurfaceAcrossTheFullWidth`) đạt;
  - trên gốc cuối 4dce1afb: q261120-220600-e7aa, `vcl_hst_ribbon_coat` đạt.
- **Gói (đã ghim):** Linux q261120-231714-05b1, MSI q261120-220602-287d (hst5).
- **Chạy thật `check-ribbon-coat.py`.** Mỗi cặp "trước" (`FrameCoat/Ribbon=false`) và "sau" đều bật lớp áo tầng 1, nên hai ảnh chỉ khác nhau ở phase này. Các ca:
  - Writer: Trang đầu, Chèn, Bố cục, Thiết kế bảng (ngữ cảnh);
  - Sheets: Trang đầu, Công thức;
  - Slides: Trang đầu.

  Kết quả:
  - **Windows** (HST5, 100 và 125 %, sáng/tối): 56 ảnh, `compare` PASS.
  - **Linux** (Xvfb riêng :152, gtk3, chạy qua `no-hst-telemetry.sh`): 56 ảnh, `compare` PASS.
  - Mọi phần tử accessible trong ribbon (vai trò, tên, vị trí, kích thước), danh sách thẻ và kích thước ribbon giống hệt nhau trước và sau. Riêng tên banner khác vì ảnh banner xoay mỗi lần khởi động.
  - Ảnh "sau" có `aFrameSurface` phủ phần lớn ribbon và vạch divider ở mép dưới; ảnh "trước" không có.
- **Luật ribbon v3** (`collect-ribbon-v3-dumps.py` + `check-ribbon-v3-dumps.py`, Linux, Writer/Calc/Impress/Draw, rộng 1366 và 1920):
  - 100 %: 80 dump, 2 vi phạm. `clip` ở Calc Chèn @1920: `gdInsertSymbols` và `bxInsertCharmapControl` lấn qua mép banner − 8.
  - 125 %: 80 dump, 7 vi phạm. `widening` ở Writer Trợ giúp @1920: 7 nút rộng 98, cần 96.
  - **Không do patch này:** chạy lại cùng gói với `HST_UI_COAT=0` (tắt toàn bộ mã của phase) cho đúng các vi phạm đó với cùng số đo. Đây là bố cục của gốc ribbon. Calc @125 sau khi chạy lại: 0 vi phạm. Lần đầu bị trùng cổng 7632 với lượt chạy của ribbon-103-impl.
  - Bằng chứng: `/data/hst-agents/coat-p02/review/v3-rules/`.
- **Codex Sol rà chéo** (trước build đầu). Tôi sửa:
  - test dựng `FixedLine`, lớp này không export khi `--enable-mergelibs`;
  - rollback làm mất màu tiêu đề có sẵn: chuyển sang bảng đăng ký, chọn màu lúc vẽ;
  - tab body/trang phủ màu cũ lên bề mặt: thêm nền trang;
  - tô lại sau đổi theme chỉ chạy khi có banner: thêm sự kiện riêng;
  - nút bị tô màu cửa sổ trước khi vẽ;
  - màu vạch nút chia lọt sang toolbar thường;
  - gạch chân mất trên thiết bị RTL Cairo: dùng hình chữ nhật nguyên điểm ảnh;
  - divider 2 px ở 150 %;
  - biến môi trường `HST_UI_COAT` lọt vào test;
  - quét lại trang ở mỗi lần layout: giờ chỉ quét một lần.

  Chưa làm: test `OwnerDraw=false` trong tiến trình mới. Công tắc này cache theo tiến trình và là công tắc có sẵn, không thuộc patch này.
- Một lỗi build lúc đầu (q261120-2012…): `vcl/weld.hxx` đã tách thành `vcl/weld/Toolbar.hxx` trong 26.8. Đã sửa, nên có nhánh build `-v2`.

## Ảnh
- Ảnh cho chủ dự án: [phase-02-ribbon-before-after.png](phase-02-ribbon-before-after.png).
- Toàn bộ: `/data/hst-agents/coat-p02/review/`:
  - `ribbon-windows/`, `ribbon-linux/`: 7 ca × 8 trạng thái, kèm `facts.json` và `failures.txt` rỗng;
  - `ribbon-all-pairs-sheet.png`, `sheet-win100.png`.

## Vấn đề và sai lệch
- **Tệp ngoài danh sách sở hữu** (không phase nào khác sở hữu):
  - móc trong `vcl/source/control/fixed.cxx` và `vcl/inc/toolbox.h`;
  - tệp mới `vcl/source/control/HstRibbonCoat.cxx`, `vcl/inc/HstRibbonCoat.hxx`;
  - mỗi tệp `Library_vcl.mk`/`Module_vcl.mk` một dòng (phase 15 hoà giải).
- **Vạch nhấn ở `toolbox.cxx` cho thanh bên:** phase 04 cần gọi `SetButtonLook` trong `TabBar.cxx`. Cũng nên bỏ vạch vẽ bên cạnh nút trong `Theme::DrawHstTabBarFrame` để không vẽ hai lần.
- **Windows Writer cửa sổ hẹp ở 125 %:** máy chụp mở cửa sổ ~816 px logic. Thẻ ngữ cảnh "Thiết kế bảng" không lên hàng thẻ và trang trống, ở cả "trước" lẫn "sau". Đây là kích thước cửa sổ khi chụp, không phải lớp áo. Ở 100 % thẻ hiện đúng.
- **Chưa đo:**
  - `coat_corner_check.py` cho nút hover: ảnh chụp không có trạng thái hover;
  - hiệu năng trên HST1 (phase 15).

  Chi phí vẽ thêm: tra bảng `unordered_map` khi một FixedLine/FixedText vẽ (bỏ qua ngay nếu chưa đăng ký) và một lần quét cây mỗi trang ribbon.
- **Khoá console:** HST5, 23:18–23:22, 23:23–23:26, 23:26–23:35, 23:36–23:54 (≤ 20 phút mỗi lượt). Tỷ lệ hiển thị trả về 100 % (`SCALE 100`). `D:\hst-test\coatp02` đã xoá. Xvfb :152 đã dừng, gói giải nén và bản sao đã xoá.

## Đề xuất đổi chuỗi
Không có.

## Câu hỏi còn mở
1. Chủ dự án có chấp nhận tiêu đề nhóm giữ cỡ chữ hiện tại (không dùng `type::Caption`), và màu #536379 ở chế độ sáng vì `aMuted` chỉ đạt 4,46:1? Hay phase 01 làm đậm `aMuted` trên bề mặt khung?
2. Hai nhóm vi phạm luật v3 có sẵn ở gốc (Calc Chèn @1920 100 % `clip`; Writer Trợ giúp @1920 125 % `widening`) thuộc nhánh `fix/ribbon-125-on-rc` hay để sau?

Status: DONE_WITH_CONCERNS
Summary: Ribbon theo token khung (bề mặt phẳng, divider 1 px, tiêu đề đủ tương phản, nút/thẻ token, D6) cùng móc vẽ viên chọn cho thẻ thanh bên; đỏ 6/8 → xanh 8/8; so sánh chạy thật Windows/Linux đạt, không đổi kích thước.
Concerns/Blockers: Phase 04 cần gọi SetButtonLook; 9 vi phạm luật v3 có sẵn ở gốc (trùng khi tắt lớp áo); chủ dự án duyệt ảnh.
