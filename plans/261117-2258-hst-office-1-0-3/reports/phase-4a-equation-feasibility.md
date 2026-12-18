# Pha 4c: HST Công thức (cập nhật 19/11/2026 17:00, bản cuối 892eb792)

Nhánh `feat/hst-equation-1.0.3`, đã push. Nhánh thử ghép với core-bugs và mailmerge: `test/equation-103-with-core-bugs` (cb628bf4).
Thư mục tạm: `/data/hst-agents/equation-103/`. Phần nghiên cứu khả thi (số đo, kế hoạch ban đầu) ở
`phase-4a-equation-feasibility-appendix.md`.

## Quyết định của chủ sở hữu (18/11) và cách làm
- **Q1 = (c):** chuyển theo yêu cầu (nhấp đúp hỏi, hoặc lệnh "Chuyển công thức" cho cả tài liệu, có Undo); tùy chọn
  "tự chuyển khi mở" (`MathType5ToMath`), mặc định tắt. **Q2:** Equation.3 vẫn tự chuyển như cũ.
- **Q3:** cảnh báo khi lưu .doc/.xls/.ppt mà tài liệu có công thức. **Q5:** tên giao diện "HST Công thức".
- **Q4:** đủ việc 1–8, cộng (a) thanh mẫu, (b) cung và mũi tên co giãn, (c) chuyển trong Sheets, Slides, Draw.
  Không hoãn việc nào sang 1.0.4.
- **Thin-hook:** mã HST nằm trong tệp mới mang `LicenseRef-HST-Proprietary`; tệp LibreOffice chỉ có móc "HST Office".
- **Clean-room MTEF v5:** tôi chỉ viết đặc tả (`cleanroom/spec.md`) và `mtef5converter.hxx`; bộ đọc
  (`mtef5*.cxx`) do tác tử khác viết, tôi không sửa. Quét giống mã: converter 5,8%, còn lại ≤0,7%.

## Đã làm (18/11)
| Việc | Nội dung | Nơi chính |
|---|---|---|
| 1 | Bộ đọc MTEF v5; `MathType::Parse` gặp v5 gọi `hst::mtef::ConvertEquationNative`, giữ cỡ chữ EQN_PREFS | `starmath/source/hst/mathtypeglue.cxx` |
| (b) | `widearc`, `xrightarrow`, `xleftarrow`, `xrightleftarrows`, `xrightleftharpoons`: mũi tên giãn theo chữ; ghi/đọc OMML, RTF, MathML | `hst/textarrow.cxx` |
| 5 | Nhập OMML: vế trái rỗng, `m:sPre` một chỉ số, `m:groupChr` → mũi tên, `m:acc` cung → `widearc` | `hst/ommlfixes.cxx` |
| 3, Q1 | `MathType5ToMath`: .doc/.xls/.ppt qua msfilter, .docx/.rtf trong writerfilter (không đọc được thì giữ OLE); trang Tùy chọn ▸ HST Office ▸ Công thức; job OnLoad cho .xlsx/.pptx/ODF | `writerfilter/hst/mathtypeole.cxx`; `formula_options.py`, `formula_open_job.py` |
| 4, (c) | `org.hst.office.vi:ConvertFormulas` (Writer/Sheets/Slides/Draw, một Undo, thanh tiến độ); nhấp đúp `AskConvertFormula` hỏi "Chuyển thành công thức HST / Để nguyên" (+ "Mở bằng MathType" nếu máy có MathType) | `formula_convert.py`, `formula_click.py`, `formula_mathtype_server.py` |
| Q3 | Lưu .doc/.xls/.ppt có công thức: cảnh báo, "Vẫn lưu"/"Hủy" | `formula_save_check.py` |
| 6, (a) | Bảng Phần tử thêm Mẫu Toán (15), Vật lí (10), Hoá học (9); thanh "Mẫu công thức"; lệnh `FormulaTemplates` (cờ `/org.hasontech.hstoffice.Formula/OpenTemplates`) | `hst/elementtemplates.cxx`, `hsttemplatebar.xml`, `formula_action.py` |
| 7 | Phím tắt kiểu MathType: Ctrl+F, Ctrl+/, Ctrl+R, Ctrl+H, Ctrl+L, Ctrl+J, Ctrl+9, Ctrl+[ | `Accelerators.xcu` |
| khác | Cung sát chữ (`FitArcToGlyph`); in công thức Math không bị cắt (`hst/printlayout.cxx`); giữ tỉ lệ Word hiển thị khi mở .docx/.rtf/.doc (`sw/source/core/hst/formulashownsize.cxx`); .doc ghi mũi tên có chữ bằng mẫu Equation 3.0 | |

## Sửa 19/11 (yêu cầu điều phối), mỗi mục có test hồi quy
- **widehat → embHAT (1dca57bb):** mũ rộng ghi vào .doc là trang trí `embHAT` (9); Equation 3.0 không có mũ rộng
  nên mở lại thành mũ trên ký tự giữa (giới hạn định dạng). Test `testWideHatKept`.
- **⇄/⇌ → PILE (1dca57bb, a4cfb0a4, 5963d1d8):** ghi thành PILE căn trục (valign 3) gồm tmRARROW var0 trên tmLARROW
  var1, có chữ trên/dưới; đọc lại `JoinArrowPile` gộp thành một `xrightleftarrows` (kể cả nhãn rỗng). Giới hạn: MTEF 3
  không có móc câu, ⇌ mở lại thành ⇄. Test `test_hst_mathtype_textarrow.cxx` (byte, lưu và mở lại, nhãn rỗng).
- **Đọc lại Equation 3.0 không lỗi cú pháp (5e1ec12b):** đóng nháy trước " {" trong chữ; pile không thêm align.
- **Giữ dữ liệu MathType (f8b5a500, 1828f1ca, c070d666, 12255c4e):** khi lưu .rtf, đối tượng MathType ghi lại
  `\object\objemb` với OLE 1.0 (ProgID, `Equation Native`, CLSID giữ nguyên) và `\result` là ảnh. Nhập RTF: trong ô
  bảng LibreOffice bỏ `\objdata` (fdo#53594); nay giữ riêng cho `Equation.*`, đệm `HstOleObject` để phát khi ô được
  phát lại. Sửa thêm: công thức trong hộp chữ của nhóm hình, bảng nổi có hộp chữ lồng (`rtfsdrexport.cxx`,
  `rtfexport.cxx` ngăn xếp luồng). Kiểm tra `tests/runtime/check-formula-ole-roundtrip.py`: .docx/.doc/.rtf/.rtf
  trong bảng → .rtf/.doc/.docx, so ProgID, CLSID, sha1 `Equation Native` (đỏ trước 1828f1ca, xanh sau).
- **Cỡ khi mở lại:** .rtf dùng cỡ hiển thị làm goal (a096d587); .doc do HST lưu mở ra 176% vì BLIP ptSize sai đơn
  vị, nay dùng PICF `my` (5c0c1149). Test `check-formula-shown-size.py` (`check_saved_doc`).
- **Đường chân chữ và lề (17ac1e42, eaa2d5d4, 5f0136bf):** đối tượng RTF không nhận `\up`/`\dn` và lấy khoảng sau
  đoạn làm lề dưới, mỗi dòng có công thức cao thêm. Nay `sendObject` gửi vị trí của run trong một nhóm ký tự (như
  `w:position` của .docx) và đặt lề 0; ghi lại `{\dnN{\object…}}`. 5f0136bf: MathType viết `\dn` *bên trong*
  `\result` (`{\result {\dn6 {\pict…}}}`), lúc `\object` đóng thì nhóm đó đã đóng; nay `resolvePict` giữ vị trí
  cùng ảnh, ưu tiên hơn `\dn` quanh `\object`. Đỏ trên 5963d1d8: "one-equation.rtf opens lowered by \dn6" lỗi (top
  −529); xanh mong đợi ở daf1519f, kèm `testRunPositionMovesInlineObjects` của core-bugs (core-bugs bỏ hunk của họ).

- **Công thức nhỏ thành bé tí sau khi chuyển (mathblur-103 phát hiện; 01dbf9e1, 78e3bd3b):** WMF xem trước của MathType
  là MM_ANISOTROPIC, "inch" 2307; emfio (`wmfreader.cxx`) phóng mọi WMF nhỏ hơn 1 inch lên đúng 1 inch (2540 mm100),
  nên tỉ lệ Word = 575/2540 = 0,23 ("m=0" ở s037). Nay cả C++ (`WordScale`, đọc header placeable từ GfxLink) và
  Python (`formula_size`, ghi lại WMF gốc qua GraphicProvider) lấy cỡ thật = |bottom−top| × 2540 / inch, giữ tỉ lệ
  Word (cả 150%); không đọc được header thì coi như 100%. Test: `test_formula_size` (header, 150%, không header);
  `tests/runtime/check-formula-small-equations.py` (s037 và bản sao ×1,5: mở và chuyển, mỗi công thức gấp 1,5).
- **Công thức rỗng thành thanh dài (4566f62d):** Equation.DSMT4 rỗng thành "{}", Math vẽ hộp rộng 3,5 cm. Nay
  `mathtypeglue.cxx` từ chối kết quả MTEF5 rỗng, đối tượng giữ OLE. Test `testEmptyMathType5Kept`.
- **Chuyển công thức giữ số trang (quyết định chủ dự án 15:22; 32e58d55, chỉ Python):** hộp Math thấp hơn MathType
  9–19% nên s035 19→18, s037 48→46. Nay `formula_place.py`: công thức giữ cỡ Math, đường chân trên đường chân chữ,
  khoảng cách khung (trên/dưới/trái/phải) lấp phần còn lại của chỗ phương trình cũ chiếm (vị trí bố cục ghi lại); Math
  lớn hơn chỗ cũ thì không cắt. Lỗi cũ: so `AnchorType` (enum UNO) với số 1, không bao giờ đúng. Test
  `test_formula_place` (5); `check-formula-convert-pages.py`: đỏ s035 19→18; xanh s035 19, s002 11, s037 48 (999
  công thức, 28 s). Ảnh trước/sau: `/data/hst-agents/equation-103/convert-check/` (trang 1 và 3 s037: dòng, đường chân
  y như cũ, không cắt). 30 tệp: 19 tệp có công thức giữ số trang; s011 33→34, s013 9→10, s041 33→34 (mã cũ: 33,
  10, 32): mũi tên có nhãn rỗng (`{t^o} xrightarrow {}`) cao hơn MathType vì nhãn rỗng vẫn chiếm chỗ. Sửa e055bffd
  (`textarrow.cxx`: nhãn rỗng không mở rộng hộp; test trong `testTextArrowStretches`), build starmath 35b5.
- **Luật vừa chỗ (892eb792, chỉ Python; chủ dự án chốt 16:45: ưu tiên số trang):** quy tắc 1: công thức vừa chiều
  cao chỗ cũ, lệch ≤ 1 pt thì dời vào trong. Quy tắc 2: chỉ công thức vẫn vượt chỗ cũ (trên/dưới đường chân) mới thu
  nhỏ, tối đa 25 %; công thức vừa chỗ không bao giờ thu nhỏ. Kết quả: 23/23 tệp có công thức giữ số trang (s011 33,
  s041 33). Đã đo phương án khác: chỉ quy tắc 1 → s011 34, s041 34; trần 10 % → s011 34, s041 33. Thu nhỏ (trần 25 %):
  s011 10/107 (trung vị 12,8 %, max 23 %), s041 36/310 (13,3 %, 24,4 %), s037 125/999 (98 công thức 23,9 %), s002
  30/146 (9,9 %, 24,5 %), s035 2/79. Ảnh 3 công thức s011 thu nhỏ nhiều nhất (200 %):
  `/data/hst-agents/equation-103/convert-check/fit-rule/`. Ghi chú phát hành: "Chuyển công thức giữ nguyên số trang;
  một số công thức có thể nhỏ đi tới 25 % để vừa chỗ của MathType."
- **Namespace (c5e3add7):** `writerfilter::hst` → `writerfilter::hstmath` (che `::hst` của mail merge, train 005).

## Probe trang .rtf (lưu .rtf từ HST rồi mở lại, 30 tệp, tắt tùy chọn; overlay 25df = 82cf2a65 + core-bugs + mailmerge)
| Tệp | Nguồn (HST) | Trước sửa | 5963d1d8 | 82cf2a65 | Ghi chú |
|---|---|---|---|---|---|
| s035.doc | 19 | 19 (0 OLE, toàn ảnh) | **19** | 19 | giữ 77 OLE + 20 Math |
| s037.docx | 48 | 48 (0 OLE, toàn ảnh) | 46 | **48** | 1032/1032 OLE giữ; A+B |
| s036.doc | 22 (nay) | 26 | 26 | 24 | gần nguồn hơn |
| s011.docx | 33 | 34 | 33 | 34 | Word 2021 mở .rtf này: 34 trang, khớp |
| s002.docx | 11 | 16 | 16 | 16 | không đổi; 147/147 đối tượng giữ, chưa điều tra |

- 25 tệp còn lại không đổi so với 5963d1d8.
- **s037 46 → 48:** công thức và chữ giống hệt từng cái (giữ công thức, bỏ ảnh/hình: 25 = 25 trang, mọi trang bắt đầu
  cùng chữ). Gốc (A) 9 ảnh nội dòng của .docx (GraphicObjectShape neo như ký tự, 38 cm) xuất thành `\shp` nổi, mở lại
  bao quanh THROUGH, không chiếm chỗ; (B) `\picscalex` phần trăm nguyên làm 20 ảnh nhỏ đi 1–2%. Sửa 73b738e7,
  82cf2a65 (hai bản vá HST, logic trong `sw/source/filter/ww8/hst/`): B ảnh không cắt ghi cỡ hiển thị làm goal,
  scale 100 (`testHstPictureShownSizeKept`, 65,9% về đúng trong 1 twip); A hình vẽ chứa ảnh neo như ký tự, không
  xoay/nghiêng ghi thành `\pict` nội dòng (`testHstInlineDrawPictureStaysInline`).
- **s011 33 → 34:** 2 ảnh nội dòng (GraphicObjectShape neo như ký tự) nay chiếm chỗ như ở nguồn (5963 chỉ khớp 33
  vì chúng không chiếm chỗ); 5 đường kẻ đổi THROUGH → PARALLEL (RTF gốc). Word 2021 trên HST4 (chỉ đọc) mở cùng
  tệp .rtf: s011 34, s037 48 trang, mọi ảnh nội dòng, không chồng chữ; inline-picture.rtf: ảnh nội dòng 6,00 × 4,00 cm
  (`word-check/out/`). HST khớp Word ở cả hai.

## Giới hạn định dạng (không sửa được)
- MTEF 3 (.doc Equation 3.0): không có mũ rộng, không có móc câu; ⇌ mở lại thành ⇄; `widehat` thành mũ một ký tự.
- RTF: OLE không phải công thức (ChemDraw…) trong ô bảng vẫn thành ảnh như LibreOffice gốc (chỉ giữ `Equation.*`).
- .doc đi đường `ImportOleWMF` (không có PICF) giữ nguyên cỡ.
- "Mở bằng MathType" không thử được: không máy nào có MathType (không được cài).
- Công thức trong .doc mở lại đặt đáy lên đường chân chữ (như 1.0.2 và LibreOffice gốc), không hạ như Word.

## Lệnh cho ribbon
| Nút | URL | Biểu tượng |
|---|---|---|
| Chuyển công thức | `org.hst.office.vi:ConvertFormulas` | `.uno:InsertObjectStarMath` |
| Mẫu công thức | `org.hst.office.vi:FormulaTemplates` | `.uno:InsertObjectStarMath` hoặc `.uno:ElementsDockingWindow` |
| (nhấp đúp) | `org.hst.office.vi:AskConvertFormula` | |

## Bản vá
- `hst-math-constructs-mathtype5.patch` (49 tệp), `hst-mathtype5-import-routing.patch` (30 tệp); cả chuỗi 440 bản vá
  áp fuzz 0; ghép với core-bugs b77479d1: 458 bản vá fuzz 0.
- Tệp HST mới: `starmath/source/hst/*`, `sw/source/writerfilter/hst/mathtypeole.*`, `sw/source/core/hst/
  {formulashownsize,mathtypeoledata}.cxx`, `sw/inc/hstmathtypeole.hxx`; Python tiện ích (AGPL).
- Móc mới hôm nay: `rtfattributeoutput.cxx/.hxx`, `rtfsdrexport.cxx`, `rtfexport.cxx/.hxx`, `ww8par.hxx`,
  `ww8graf2.cxx`, `ww8par4.cxx`, `rtfdocumentimpl.cxx/.hxx`, `rtfdispatchdestination.cxx`.

## Build và xác minh
- Linux q261119-082113-5e91 (5963d1d8): **18/18 đạt** (starmath qa/import/export; sw rtfexport 1–8, rtfimport 1–2,
  ww8export 1–4, ww8import). Windows q261119-082115-20cb (5963d1d8): MSI có.
- Linux 109b (3b69d975 = A/B + header + core-bugs + mailmerge): 14/15 đạt (rtfimport 1–2 có
  `testRunPositionMovesInlineObjects`, rtfexport 1–7, ww8import, ww8export 1–4); rtfexport8 lỗi biên dịch test (thiếu
  include XGraphic), sửa 82cf2a65; 25df (b32f13b4): rtfexport8 + starmath qa đạt; f0cc: `testEmptyMathType5Kept` đạt.
- 0078 (c5e3add7 + mailmerge): biên dịch được (namespace `writerfilter::hstmath`), rtfimport đạt.
- Integrator: 82cf2a65 đã ở rc/1.0.3 (0e21cf50, head 5a0e7ac5), 513 bản vá fuzz 0.
- `check-formula-small-equations.py` (25df + Python nhánh): s037 mở với tùy chọn bật: 999 công thức, không cái nào
  ngoài 0,5–2 lần (trước: "m=0" 0,23).
- 4b8587fc: gộp fix/unrepro-reports-1.0.3 (dd621588); bỏ `formula.xcs` và mục manifest khỏi tiện ích, schema nay ở
  officecfg (cùng đường `/org.hasontech.hstoffice.Formula/OpenTemplates`); test đơn vị tiện ích đạt.
- 18/11: Linux 8d3a (882187d1) 3/3, Windows 0ec2; HST5: nhấp đúp, chuyển 454/454 trong 11,3 s, Undo, cung hiện.
- **Kiểm tra màn hình (việc 3) đạt:** `screen-check/screen-check.doc` (8 công thức, 5963d1d8) mở bằng dòng lệnh trên
  HST4 (MSI 20cb, hồ sơ riêng, không nhấp), ảnh cửa sổ `screen-check/screen-check-win-hst4.png`: 8/8 khớp ảnh Linux
  mở lại (chữ trên/dưới mũi tên, ⇄, cung, không giãn); khác biệt chỉ là các giới hạn đã nêu (mũ ngắn, ⇌ → ⇄).
- macOS: chỉ build một lần trên RC tích hợp (quyết định chủ dự án).

Status: DONE_WITH_CONCERNS
Summary: Đủ 4 việc và các việc thêm; dữ liệu MathType giữ qua .rtf/.doc/.docx kể cả bảng và hộp chữ; .rtf: s035 19,
s037 48 như Word (sửa ảnh A/B); công thức nhỏ giữ cỡ thật và tỉ lệ Word; công thức rỗng giữ OLE; màn hình HST4 đạt.
Concerns/Blockers:
- Kiểm tra 150% (`check-formula-small-equations.py`, phần chuyển và bản sao ×1,5) đang chạy.
- s002 .rtf thừa 5 trang so với nguồn (trước và sau như nhau, không phải công thức): chưa điều tra.
