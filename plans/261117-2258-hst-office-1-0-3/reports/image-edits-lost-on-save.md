# Ảnh chỉnh sửa bị mất sau khi lưu (Writer) — 21/11/2026

Phản ánh của người dùng (21/11 06:10): chỉnh ảnh chèn trong file, lưu, đóng, mở lại thì ảnh trở về như lúc mới chèn.

## Kết luận
- **Lỗi chưa được sửa trong rc/1.0.3.** Lỗi tái hiện y hệt trên bản 1.0.2 và rc/1.0.3 (b1b94421), cả trên Linux lẫn Windows.
- Chỉ **.docx và .doc** bị mất dữ liệu; với .odt mọi chỉnh sửa đều được giữ lại.
- Nguyên nhân nằm ở bộ xuất/nhập Word của LibreOffice gốc, không phải ở patch nào của HST.
- Bản sửa gồm một patch duy nhất, `hst-writer-image-edits-roundtrip.patch`, trên nhánh `fix/image-edits-lost-on-save-1.0.3`.
  - Batch-02 đã chứa 87771636. Kết quả trên Windows: **102 → 122/168 ca OK**, không có ca nào hồi quy.
  - Các phần bổ sung sau đó (ảnh liên kết, crop, bóng, vị trí ảnh xoay) đi vào **batch-06** (READY @ a45600f6).

## Tái hiện (dựng tổng hợp, không cần file của người dùng)
Harness: `/data/hst-agents/image-edits-save/scripts/roundtrip.py`, chạy UNO headless.
- Mỗi lần chạy dùng profile mới, `OnMainThread=True`, rồi `.uno:Quit`.
- Trên Linux, office được chạy qua `no-hst-telemetry.sh`.
- Khi mở lại, harness đọc **bản sao** của file vừa lưu.

Ma trận:
- 4 loại file gốc: HST inline; HST neo; docx kiểu Word có ảnh inline; docx kiểu Word có ảnh neo kèm wrap. Có thêm ảnh liên kết (fixture globalfilter).
- 3 định dạng: docx, odt, doc.
- 21 kiểu chỉnh sửa: 16 kiểu đơn và 5 tổ hợp. Các thao tác xoay, lật, bộ lọc và kiểu ảnh HST đều đi qua dispatch như khi bấm trên UI.
- 2 cách lưu: Ctrl+S và Save As.

| Build | Linux (336 ca) | Windows (168 ca, Ctrl+S) |
|---|---|---|
| 1.0.2 phát hành | 216 OK | HST1: trùng Linux từng ca |
| rc/1.0.3 (q261120-093423-73bd / q261120-093429-a902) | 216 OK, trùng 1.0.2 | HST1 và HST4: 102 OK |
| batch-02 (Linux q261121-074515-2780 / Win q261121-071801-8349, chứa 87771636) | **244 OK** | **HST4: 122 OK** |

Kết quả trước khi sửa (mọi ca .odt đều OK; Ctrl+S và Save As cho kết quả như nhau):

| Chỉnh sửa | docx | doc |
|---|---|---|
| Đổi kích thước, crop, lật ngang | OK | OK |
| Xoay 90° | ảnh inline mở lại to gấp 4/3 (gấp 3 nếu đã kéo méo tỉ lệ) | mất góc xoay |
| Lật dọc | mất | OK |
| Sáng + tương phản, gamma, R/G/B, trong suốt | mất | mất / bị đổi |
| Xám/watermark kèm sáng/tương phản | mất phần sáng/tương phản | mất cả chế độ màu |
| Kiểu ảnh HST (viền + bóng) | mở lại thành **shape** (mất tab Picture), khung nhỏ đi 106 (phần bóng) | ảnh inline nhỏ dần sau mỗi lần lưu (6003 → 4733) |
| Neo "vào đoạn" | trở thành neo "vào ký tự" | như docx |
| Ảnh liên kết | mất sáng/tương phản/trong suốt | mất cả nhận diện liên kết lẫn chỉnh màu |

Kiểm tra XML cho thấy dữ liệu mất ngay lúc ghi: không có `a:lum`, `a:alphaModFix` hay `flipV`, và `wp:extent` = 2880995 thay vì 2160270.

## Nguyên nhân (file:line trên cây 26.8.3.1 đã áp series)
1. `docxattributeoutput.cxx` (~5800, `FlyFrameGraphic`): chỉ ghi grayscl/biLevel/washout, `flipH` và `rot`.
2. `docxattributeoutput.cxx:5701` (tdf#138953): coi `rSize` là hộp bao của ảnh đã xoay, trong khi khung không được dàn trang theo phép xoay, nên ảnh bị phóng 4/3.
3. `GraphicImport.cxx:841/1990`: không chép `Transparency`; ảnh có flipV bị giữ dạng shape.
4. `GraphicImport.cxx:~823`: `outerShdw` nằm trong grab bag EffectProperties nên ảnh có bóng bị giữ dạng shape; kích thước shape không gồm bóng (export `docxsdrexport.cxx:718` đã trừ bóng).
5. `wrtw8esh.cxx` (`WriteGrfAttr`, `WriteGrfFlyFrame`, `WritePlc`): không ghi xoay, gamma hay trong suốt. Bên đọc, `msdffimp.cxx` ~3960 và `fillproperties.cxx:833` bake sáng+tương phản; với ảnh liên kết thì bỏ qua cả khối chỉnh màu.
6. `ww8graf.cxx:2671/2178`: bỏ qua góc xoay khi đọc. `ww8graf2.cxx:620`: khung inline bị ghi đè bằng kích thước không tính viền.
7. (do bản sửa xoay DOC) `wrtw8esh.cxx` `WritePlc`: vị trí đặt tay của ảnh xoay là góc khung chưa xoay, nhưng được tính tâm như hộp bao, nên ảnh lệch (w−h)/2.

## Bản sửa
Nhánh `fix/image-edits-lost-on-save-1.0.3` (dựng từ rc/1.0.3 b1b94421):

| Commit | Nội dung |
|---|---|
| 9539374c, 87771636 | DOCX/DOC: các thuộc tính, xoay, lật dọc, kích thước ảnh inline có viền |
| 5fa18d47 | ảnh liên kết giữ chỉnh sửa như Word |
| 61d8e1b2 | ảnh xoay mà khung không xoay giữ kích thước (cả ảnh neo) |
| cc321f44 | ảnh có thiết lập được bake vẫn giữ crop (bản bake mất độ phân giải gốc nên crop to ra 4/3) |
| 751e8faa, 2ef3adbf, 445711bb | ảnh docx chỉ có bóng thường (outerShdw không blur/scale/skew) mở lại là **ảnh Writer** có bóng, đúng kích thước, như Word; bóng blur và hiệu ứng khác vẫn là shape |
| e9a0a531, a45600f6 | DOC: ảnh xoay đặt vị trí bằng tay giữ vị trí (hook DOCX đã thử rồi bỏ: upstream tdf123569 chứng minh vị trí docx vốn đúng) |

Patch nằm cuối series và áp với fuzz 0. Phần sửa chia theo quy tắc thin-hook: hook nhỏ trong file LO, logic nằm trong `sw/source/filter/ww8/hst/hstpictureadjust.*` và `sw/source/writerfilter/hst/hstpictureimport.*` (`LicenseRef-HST-Proprietary`). Không đụng tới file của các nhóm image-align, mathtype-border, Ctrl+Alt+Q và TeX.

**Ghi và đọc lại được:**
- DOCX: `a:lum` (chỉ sáng hoặc chỉ tương phản), `a:alphaModFix`, `flipV`, grayscl/biLevel/washout; kích thước ảnh xoay; ảnh có bóng vẫn là ảnh.
- DOC: gamma (266), góc xoay (4), sáng/tương phản khi chỉ có một trong hai, khung chưa xoay, vị trí ảnh xoay, kích thước ảnh inline có viền.

**Bake vào ảnh xuất ra** (vì định dạng không có chỗ lưu). Đây là **thiết kế có chủ đích**: ảnh trông như lúc lưu, còn thanh chỉnh trở về mặc định. Harness vẫn báo các ca này là "LOST" vì đọc giá trị thanh chỉnh.
- DOCX: gamma; R/G/B; invert; sáng **và** tương phản cùng lúc; watermark kèm sáng/tương phản; xám/đen trắng đi kèm các mục trên.
- DOC: trong suốt; R/G/B; invert; sáng và tương phản cùng lúc; watermark kèm sáng/tương phản.

**Ảnh liên kết (quyết định của owner: "giống Word"):** ảnh luôn giữ liên kết, không bao giờ âm thầm nhúng.
- Ghi như thuộc tính của liên kết: DOCX dùng `a:lum`, `alphaModFix`, xám/đen trắng/watermark, lật và xoay; DOC dùng escher, kể cả gamma vì Word lưu được gamma.
- Watermark kèm sáng/tương phản được ghi thành sáng +50 và tương phản −70.
- Bị bỏ: gamma (chỉ với DOCX), R/G/B, invert; với DOC còn bỏ thêm trong suốt.

**Giới hạn định dạng (S0 chọn phương án B, 21/11):** neo "vào đoạn" mở lại thành neo "vào ký tự". Word chỉ có một kiểu neo, nên không có chỗ để lưu.
- Vị trí và cách dàn trang vẫn giữ nguyên; khác biệt chỉ thấy ở menu Anchor.
- Phương án dùng cờ "Lock anchor" làm dấu hiệu đã bị loại, vì nó làm thay đổi tài liệu Word thật.
- Ảnh xoay trong docx mở lại là shape (upstream fdo#70457); shape đo vị trí theo hộp bao nên số `HoriOrientPosition` khác, nhưng ảnh không dịch chuyển.

## Test (red/green)
`CppunitTest_sw_hst_image_edits_roundtrip`: **33 ca**. Sửa kỳ vọng 2 test upstream: ooxmlexport2 `testTransparentShadow`, ooxmlexport8 `testShadow` (ảnh có bóng nay là ảnh Writer).
- Thuộc tính và XML.
- So từng pixel các mục bake.
- Xoay: ảnh neo, inline, có lật.
- Viền DOC inline qua 2 lần lưu.
- Bóng DOCX: vẫn là ảnh, giữ bóng và kích thước qua 2 lần lưu (inline, neo).
- Vị trí ảnh xoay đặt tay (DOCX, DOC).
- Crop của ảnh bake (150 dpi), cho DOCX và DOC.
- Ảnh liên kết (4 ca).

Nhánh red: `fix/image-edits-lost-on-save-1.0.3-red` @ `bba706e3`, chỉ chứa test, cùng tên patch. Green: `a45600f6`.

## Build / job
| Job | Commit | Kết quả |
|---|---|---|
| q261121-073405-d250 (quick check 1) | 5fa18d47 | biên dịch OK; 26/27 (ảnh xoay neo 8003 thay vì 6000), đã sửa ở 61d8e1b2 |
| q261121-075833-4c60 (quick check 2) | 61d8e1b2 | **PASS 27/27** |
| q261121-082857-db7c (quick check 3) | 751e8faa | 29/30: ảnh có bóng vẫn là shape, dẫn tới 445711bb |
| q261121-092311-05d4 (quick check 5, 36 target) | 445711bb | 34/36: vòng lặp trong test; tdf123569 do hook docx, đã bỏ |
| q261121-122047-8129 (quick check 6) | a45600f6 | **PASS 9/9** (hst, ooxmlexport16/2/8, ww8export 1–4, ww8import) |
| batch-02 Windows q261121-071801-8349 | 87771636 | xem bên dưới |

## Kiểm chứng
**Windows HST4** (headless qua SSH, admin extract vào `D:\hst-test\image-edits\`, không dùng console/input). Lưu bằng Ctrl+S, 168 ca:

| Định dạng | rc/1.0.3 | batch-02 |
|---|---|---|
| docx | 40/84 | 52/84 |
| odt | 42/42 | 42/42 |
| doc | 20/42 | 28/42 |
| Tổng | 102 | **122** (+20 LOST→OK, 0 OK→LOST) |

46 ca còn "LOST" trên batch-02:
- Các mục bake theo thiết kế (thanh chỉnh về 0, ảnh vẫn đúng).
- Neo "vào đoạn" (giới hạn định dạng).
- Bóng: ảnh trở thành shape, khung −106 (DOCX); đã sửa ở 445711bb.
- Crop to ra 4/3 khi kèm mục bake: **hồi quy do 87771636**, đã sửa ở cc321f44.
- D: còn 35,6 GB trống cả trước lẫn sau khi chạy; thư mục đã xoá; chỉ dừng các tiến trình do tôi khởi chạy.

**Linux, 61d8e1b2** (overlay của quick check 2 áp lên AppImage rc): docx+doc đạt 80/126, bằng Windows batch-02. Hiện tượng gấp 3 lần ở combo-all inline không còn. Các lỗi kích thước còn lại chỉ là bóng và crop, cả hai đã sửa sau đó.

**Linux, batch-02** (q261121-074515-2780), 336 ca, Ctrl+S và Save As: **216 → 244 OK** (docx 104/168, odt 84/84, doc 56/84). Phần còn lại gồm các mục giống Windows, cộng thêm vị trí ảnh xoay (đã sửa ở a45600f6 cho DOC; với DOCX chỉ là cách shape đo vị trí).

HST1 (06:59–07:02, baseline): đã dọn sạch. HST1 và HST3 hiện không được dùng (theo S0).

## Dọn dẹp
- Worktree `/home/wt/image-edits-save` đã xoá.
- Đã xoá các bản giải nén và cây tạm trong `/data/hst-agents/image-edits-save/`, chỉ giữ lại `scripts/`.
- Mọi office do tôi khởi chạy đều đã thoát.

Status: DONE_WITH_CONCERNS
Summary: Lỗi do bộ lọc Word gốc. Batch-02 nâng kết quả: Windows 102 → 122/168, Linux 216 → 244/336. Bản sửa crop, bóng, ảnh liên kết và vị trí ảnh xoay (33 test, quick check 6 xanh) đã READY cho batch-06.
Concerns/Blockers:
- Neo "vào đoạn" trở thành "vào ký tự" là giới hạn định dạng, theo phương án B mà S0 đã chọn.
- Ảnh docx có bóng blur hoặc hiệu ứng khác vẫn là shape, vì Writer không vẽ được bóng blur.
- Ảnh xoay trong docx vẫn mở lại thành shape (upstream).
- Bản batch-06 chưa chạy lại ma trận và chưa có bước kiểm tra UI trên HST5.
- Các mục bake sẽ về mặc định khi mở lại; ảnh vẫn trông như cũ.
- Ảnh liên kết trong DOC giữ gamma vì Word lưu được, hơi khác chỉ đạo "bỏ gamma".
- `a:lum` hiển thị trong Word có thể lệch nhẹ; chưa đối chiếu được bằng Word.
- Chưa đo AutoSave/recovery, nút X qua UI, Compress và External edit (các thao tác này dùng cùng bộ lọc / cùng đường ReRead).
