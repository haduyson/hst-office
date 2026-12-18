# de5.docx: "không chọn được hình" trong HST Office 1.0.3 Writer

Ngày: 2026-11-22 (Asia/Saigon). Tệp gốc `/home/img/de5.docx` chỉ được đọc. Ngoài máy dev chỉ dùng bản đã làm sạch chữ
(HST5, đã xoá sau khi dùng) hoặc tệp tổng hợp (runner macOS, repo).

## Kết luận

**Có hồi quy trong 1.0.3, nhưng không nằm ở khả năng chọn đối tượng.** Hình vẫn chọn được trên mọi nền tảng (có tay nắm,
thanh trạng thái báo kích thước, menu chuột phải đầy đủ, kéo đổi được kích thước). Thứ biến mất là **tab ngữ cảnh
"Định dạng ảnh" trên ribbon** khi cửa sổ không đủ rộng. Trên MacBook Retina 1440x900 pt (máy của chủ dự án), với cửa
sổ toàn chiều rộng, chọn ảnh xong thì hàng tab dừng ở "Phần mở rộng". Mọi lệnh ảnh (Cắt xén, Thay ảnh, Xoay, Vị trí và
kích cỡ, Thuộc tính...) trông như đã bị xoá. Điều này khớp với nghi ngờ "1.0.3 đã ẩn một phần tử".

Chuỗi nguyên nhân:
1. 1.0.3 làm hàng tab dài thêm: thêm tab "Sử dụng gần đây" (3d3fa596 `feat(ribbon): customize the ribbon and a recently
   used tab`) và công tắc "Tự động lưu" ở đầu hàng (00caa224 `feat(autosave)`). Cả hai đều không có trong v1.0.2.
2. `hst-ribbon-tabs-fit-row.patch` (đã có từ 1.0.2) bỏ khỏi hàng **mọi tab vượt quá chỗ trước nút ≡**, tức dải tab ở
   đầu phải (`NotebookbarTabControlBase::ImplPlaceTabs`, khối `item.maRect.Right() > nRowEnd`).
3. Tab ngữ cảnh luôn được thêm vào **cuối** hàng, nên là tab đầu tiên bị bỏ. Nó chỉ còn lại trong menu ≡ và KeyTips,
   và người dùng không tìm ra.

de5.docx **không** có MathType/OLE (không `w:object`, không `mc:AlternateContent`), nên không trùng với lỗi MathType của
nhánh fix/mathtype-regression-1.0.4. Bản sửa này không đụng phần MathType.

## 1. Tệp de5.docx

| Câu hỏi | Kết quả |
|---|---|
| Inline hay anchor | 2 ảnh `wp:inline` (neo như ký tự), mỗi ảnh một đoạn căn giữa |
| Header/footer, watermark | Không có |
| behindDoc, locked, bảo vệ | Không; không `w:documentProtection`; `formProt=false`; chỉ khoá tỉ lệ (`noChangeAspect`) |
| OLE / MathType / canvas / group | Không; chỉ `pic:pic` |
| Khác | Ảnh 1 có crop `a:srcRect`; tạo bởi `LibreOffice/26.8.3.1$Linux_X86_64` lúc 2026-11-21T22:55Z |

UNO (1.0.3 headless): 2 `SwXTextGraphicObject`, `AS_CHARACTER`, `ContentProtected=False`, `PositionProtected=False`,
`isReadonly()=False`; `controller.select()` trả True.

Ghi chú phụ: mỗi hình là **một PNG phẳng** (ảnh 1: 2 tam giác + 1 hình vuông; ảnh 2: đàn chim). Không thể chọn riêng
một tam giác hay một con chim, Word cũng vậy. Đó là giới hạn của tệp do công cụ sinh đề tạo ra, không phải lỗi.

## 2. Tái hiện

| Nền tảng / bản | Cách | Kết quả |
|---|---|---|
| Linux 1.0.3 (`/data/hst-release/1.0.3/linux-main` .deb) | Xvfb, xdotool click thật, de5 | chọn được, tab "Định dạng ảnh" có ở 1600 px, kéo tay nắm đổi kích thước 6886→8714 |
| Linux 1.0.3 chỉ đọc | `ReadOnly=True` | vẫn chọn được (lệnh sửa bị khoá như upstream) |
| Windows 1.0.3 và 1.0.2 (HST5, 1920 px) | SendInput click thật, bản làm sạch | `SwXTextRanges` → `SwXTextGraphicObject`, tab hiện (màn hình rộng) |
| macOS 1.0.3, 1024 pt 1x (run 44995283219) | cliclick, tệp tổng hợp | chọn được, menu chuột phải đủ |
| **macOS 1.0.3, Retina 1440x900 pt (run 44997432687)** | màn hình ảo HiDPI, cửa sổ rộng hết màn hình | **chọn được nhưng không có tab "Định dạng ảnh"**; hàng tab hết ở "Phần mở rộng" |

Quét độ rộng trên Linux, cùng tài liệu, ảnh đang chọn (1600 → 960 px):
- 1.0.2 (`/data/hst-agents/integrator-102/release-1.0.2`): tab "Định dạng ảnh" có ở **mọi** độ rộng, kể cả 960 px.
- 1.0.3: tab **mất ở 1024 px và 960 px** (vẫn còn ở 1093 px). Windows 1366x768 ở 125 % có 1093 px logic, sát ngưỡng.
- Phông trên macOS rộng khoảng 1.5 lần phông gen trên Linux, nên trên Mac ngưỡng vượt quá 1440 pt.

So sánh 1.0.2..1.0.3 (884 commit), các hướng đã loại:
- `hst-writer-image-align-and-margin-select.patch` (chọn dòng ở lề trái): chỉ tác động khi click bên trái vùng body và
  `IsObjSelectable` sai. Click trên ảnh vẫn chọn ảnh.
- `hst-writer-mathtype-no-border.patch`: chỉ bỏ đường biên khi vẽ, không chạm hit-test.
- `hst-writer-close-with-focused-comment.patch`: chỉ chạm `GetFocus` khi view không có PostItMgr.
- Ribbon/menu: không có dòng xoá nào ở `SelectObject`, `GraphicDialog`, `TransformDialog`, `Crop`... (diff các patch
  ribbon chỉ đánh số lại hunk). Nhập DOCX: không thay đổi nào áp dụng cho tệp này. Không có patch 1.0.3 nào đụng
  `vcl/osx`.
- Tiến trình lai 1.0.2/1.0.3 sau cập nhật trên Mac (`debugger-261122-1300-mac-update-relaunch-race.md`): sample lúc 12:58
  không có `libswlo`, tức chưa mở tài liệu Writer nào. Lỗi tab tái hiện được trên bản 1.0.3 sạch, nên không cần tới
  tiến trình lai để giải thích.

## 3. Dòng thời gian (+07)

- 21/11 05:55: de5.docx được tạo (LibreOffice 26.8.3.1, Linux).
- 22/11 12:55: Mac cập nhật 1.0.2 → 1.0.3 (có race, báo cáo riêng). 13:03: de5.docx cùng ảnh Start Center macOS
  (`/home/img/full.jpg`, `mini.jpg`) được đặt lên máy dev.
- 13:13–14:10: tái hiện headless, Linux, HST5 (13:26–13:41, khoá console, DPI 96 không đổi), macOS 1x.
- 14:00: quét độ rộng Linux 1.0.2/1.0.3 tìm ra ngưỡng. 14:30: macOS Retina 1440 pt xác nhận.

## 4. Cách sửa (nhánh `fix/docx-image-select-1.0.4`, commit 79fe49c3 và 27afc015, đã push)

Patch mới `patches/libreoffice/hst-ribbon-contextual-tab-stays-on-row.patch` (cuối series):
- `vcl/inc/HstRibbonTabsFit.hxx` (mới, header-only): `tabsLeftOff(widths, ranks, room)`. Khi hàng chật, bỏ trước các
  tab hiện trong mọi context (Plain), từ phải sang; tiếp đến tab ngữ cảnh (Contextual); cuối cùng mới đến nút "Tệp tin"
  (Kept), cho tới khi phần còn lại vừa hàng.
- `vcl/source/control/tabctrl.cxx` `ImplPlaceTabs`: xếp hạng từng tab. Tab ngữ cảnh là tab có page không có
  `Context::Any`, cùng tiêu chí với phần vẽ tab ngữ cảnh. Gọi helper với `room = nRowEnd - nOffsetX + 1`, rồi xếp liền
  các tab còn lại. Khi không có tab ngữ cảnh, kết quả đúng như cũ (dải tab đầu phải). Tab bị bỏ vẫn vào được qua menu ≡
  và KeyTips (`HstIsOffRow` không đổi).
- Không đụng MathType, không đổi .ui (không cần gla11y), không thêm tính năng.

## 5. Kiểm thử

- `CppunitTest_vcl_hst_ribbon_tabs_fit` (mới, 4 test; độ rộng tab Writer 1.0.3 đo trên Linux): ảnh được chọn giữ tab ở
  760 px; không có ảnh thì bỏ dải đầu phải như cũ; hàng rộng giữ đủ tab; hàng rất hẹp vẫn vừa. Biên dịch bằng g++ và
  cppunit của hệ thống: OK (4 tests). Với hành vi cũ thì `testSelectedPictureKeepsItsTab` trượt.
- `tests/unit/test_ribbon_contextual_tab_stays_on_row.py` (3 test) cùng `test_patch_series_complete`,
  `test_ribbon_tabs_fit_row`: OK. Cả bộ `tests/unit` (3147 test): 1 lỗi `test_pdf_open...test_the_hold_refuses_termination`.
  Lỗi này phụ thuộc thứ tự chạy (chạy riêng thì đạt, cả trên origin/main), không liên quan.
- Patch áp sạch lên trạng thái cuối của series (dựng lại tabctrl.cxx/hxx và Module_vcl.mk từ tarball 26.8.3.1 cùng 20
  patch liên quan); `queue_patch_lint`: không lỗi.
- Hàng đợi build (Linux, `--no-package`):
  - `q261122-142708-ab72` @79fe49c3: build có tabctrl.cxx đã sửa biên dịch đạt; `CppunitTest_vcl_hst_ribbon_coat` PASS.
    Test mới lỗi biên dịch (`CPPUNIT_PLUGIN_IMPLEMENT` cần `<sal/types.h>`), đã sửa ở 27afc015.
  - `q261122-144903-1d11` @27afc015: `CppunitTest_vcl_hst_ribbon_tabs_fit` **PASS** (334 s).
- Theo quyết định 14:24 của chủ dự án: không build gói hay bản đầy đủ; S0 gộp vào rc/1.0.4 rồi build một lượt.

## 6. Việc còn lại

- Sau khi rc/1.0.4 build xong: kiểm trên Mac 1440 pt (hoặc chạy lại probe `probe/de5-image-select-mac` với dmg
  rc/1.0.4) rằng ảnh được chọn có tab "Định dạng ảnh"; kiểm cửa sổ hẹp trên Windows 1366x768 ở 125 %.
- Đề xuất ngoài phạm vi, chỉ ghi lại: ở độ rộng dưới khoảng 1100 px (Linux) vẫn có tab thường bị đẩy vào menu ≡. Có thể
  thu gọn nhãn "Tự động lưu" sớm hơn, hoặc cho tab ngữ cảnh tự mở khi chèn ảnh (đã có cho lệnh chèn).
- Probe macOS (nhánh `probe/de5-image-select-mac`, workflow `macos-spell-probe.yml` chỉ trên nhánh này): bước giải mã
  PNG 2880x1800 bằng Python thuần làm driver hết thời gian 300 s trước khi kịp ghi JSON. Ảnh chụp vẫn đủ làm bằng chứng.
- Race cập nhật macOS: theo báo cáo `debugger-261122-1300-mac-update-relaunch-race.md`.

## Câu hỏi chưa giải quyết

- Cửa sổ Writer trên Mac của chủ dự án rộng bao nhiêu (toàn màn hình hay nhỏ hơn)? Dù thế nào, ở 1440 pt tab đã mất.
- "Thao tác" người dùng cần có gồm sửa từng hình con trong ảnh không? Nếu có thì cần tệp gốc dạng vector từ công cụ
  sinh đề.
