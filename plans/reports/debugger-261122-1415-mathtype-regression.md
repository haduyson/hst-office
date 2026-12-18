# MathType bị lùi ở 1.0.3 (giáo viên báo, Windows có MathType), 22/11/2026

Nhánh `fix/mathtype-regression-1.0.4` @3d1c0289 (tách từ origin/main 069e9191), đã push, **chưa merge**. Nhánh chỉ có test (đỏ): `-red` (ProgID), `-red3` (bộ đệm); `-red2` là bản lỗi biên dịch, bỏ qua. S0 sẽ gộp vào rc/1.0.4.
Worktree `/home/wt/mathtype-regression` đã xoá. Bằng chứng nằm ở `/data/hst-agents/mathtype-regression/`. Phần chạy thật
với MathType nằm trong thư mục con `after-mathtype/` (log probe, ảnh, script `mt_probe2.py`).

Mọi kết luận về hành vi khi có MathType đều lấy từ các lượt chạy trên HST5 **sau 16:30**. Lúc đó chủ dự án đã cài MathType
7.12.3 bản dùng thử. Số liệu cũ của giai đoạn 1 (máy chưa có MathType) chỉ lấy từ các lượt sau 14:36.

## Kết luận
1. **Có hai lỗi chồng nhau ở 1.0.3**, cả hai đều trong `formula_click.py` và liên quan tới cú bấm đúp. Cả hai đã được chứng minh
   bằng MathType thật trên HST5.
   - **Lỗi A, khung registry:** `server_installed()` chỉ đọc khung registry 64-bit. MathType là chương trình 32-bit nên đăng ký ở
     WOW6432Node.
     - Trên HST5 có MathType: hàm của 1.0.3 trả **False**, hàm đã sửa trả **True** (`regview/check2.py`).
     - Vì vậy 1.0.3 coi máy là "không có MathType" và chặn cú bấm đúp.
   - **Lỗi B, cú bấm đúp bị nuốt:** sau khi chặn, `_AskLater` gửi lệnh `AskConvertFormula` bằng một URL tự dựng, chỉ có trường
     `Complete`.
     - Bộ dispatch của tiện ích so `Protocol` và `Path` nên từ chối URL này.
     - Kết quả: **không có hộp hỏi, MathType cũng không mở, không có gì xảy ra.** Với giáo viên, công thức "thành ảnh".
     - Đo trên 1.0.3 gốc: b-dbl4 16:37 và b-dbl5 17:19, chờ 24 giây sau khi bấm đúp, không có cửa sổ nào hiện
       (`b-dbl5-02a-1s-after-dblclick.png`).
     - Báo cáo trước của tôi nói 1.0.3 "hiện hộp Chuyển / Để nguyên". Điều đó suy từ mã, **chưa đo, và sai**: thực tế hộp không
       bao giờ hiện, kể cả trên máy không có MathType.
2. **Tài liệu không bị hỏng.** Trên 1.0.3 gốc, sau khi bấm đúp rồi lưu, vẫn còn 107 `ProgID="Equation.DSMT4"` (cả lúc có lẫn lúc
   không có MathType).
3. **"Quá nhiều" là hộp "MathType Error: Too many windows are open."** Đã tái lập trên HST5 (`f-one4-…`, `e-ins.txt`) và đã tìm
   ra nguyên nhân:
   - **Nguyên nhân:** khi một công thức HST (LibreOffice Math) bắt đầu chạy, tức là được chèn hoặc mở, bộ nhớ đệm OLE của Writer
     (`SwOLELRUCache`, mặc định 20 đối tượng) gỡ (unload) các đối tượng đang chạy cũ nhất.
   - Trên Windows, gỡ một công thức MathType làm MathType nạp công thức đó. Có vài chục công thức thì MathType mở tới khoảng 10
     tài liệu, rồi bật hộp lỗi hết lần này tới lần khác.
   - Ba lượt đo phân biệt được nguyên nhân:

     | Lượt | Điều kiện | Có hộp lỗi? |
     |---|---|---|
     | e-ins 18:11 | 107 công thức MathType đang chạy, chèn công thức HST mới | **Có** |
     | e-cap 18:24 | Như e-ins, nhưng bộ đệm tăng lên 500 | Không |
     | e-insl 18:18 | Gỡ hết MathType trước, rồi chèn công thức | Không |
     | e-noread 18:21 | Không công thức MathType nào đang chạy | Không |

   - Công thức MathType chỉ "chạy" khi có thứ gì chạm tới nó:
     - mở bằng MathType (bấm đúp);
     - lệnh chuyển đọc tới nó (kể cả công thức không chuyển được, vẫn bị giữ lại);
     - probe đọc `EmbeddedObject`.
   - Vì thế, chuyển **hết** thì không lỗi (b-many: 107 công thức, 74 giây, rồi mở công thức HST không lỗi). Chuyển một công thức
     hay chèn công thức HST khi còn nhiều công thức MathType đang chạy thì gặp lỗi.
   - Đây là lỗi upstream tdf#45892 / tdf#94334, có từ trước 1.0.3. 1.0.3 làm người dùng dễ gặp hơn vì có thanh gợi ý và lệnh
     chuyển.
   - **Đã sửa tận gốc** trong bản vá mới `hst-sw-ole-cache-keeps-foreign-objects.patch`: bộ đệm chỉ gỡ đối tượng của chính office
     (`SotExchange::IsInternal`), không gỡ đối tượng của chương trình khác.
     - Bản sửa thẳng vào điều kiện đã đo, vì tăng bộ đệm lên 500 thì hết lỗi.
     - **Chưa chạy được trên Windows có MathType**, vì cần bản build. Xem phần Rủi ro.
4. **Phát hiện phụ:** khi có MathType, lệnh chuyển của 1.0.3 khởi động một tiến trình MathType.exe cho **mỗi** công thức. Chuyển 107
   công thức mất 73,7 giây (máy không có MathType chỉ mất 4–10 giây). Không treo, không lỗi. Chưa sửa vì nằm ngoài phạm vi.

## Đã sửa (nhánh `fix/mathtype-regression-1.0.4` @3d1c0289)

| Việc | Commit | Kiểm chứng |
|---|---|---|
| Đọc cả hai khung registry (Python và thanh gợi ý C++ dùng `RRF_SUBKEY_WOW64*KEY`). Máy có MathType: bấm đúp mở MathType, không hiện thanh gợi ý | 8b1cc858, 6c20fb81, d711d246 | HST5 f-dbl 16:46 và f-dbl2 17:34: hiện "MathType - Equation in s011…docx". Lưu lại vẫn 107 DSMT4. Biên dịch Windows q…160945 rc=0 |
| Hộp hỏi chuyển hiện lại (DispatchHelper thay cho URL tự dựng). Máy không có MathType được hỏi đúng như thiết kế | 09a9f0a1 | Unit test mới hỏng trên mã cũ, đạt trên mã mới |
| ProgID rỗng sau khi chuyển rồi Ctrl+Z, hoặc với đối tượng mới chèn: đọc ProgID từ luồng `\1CompObj` của chính đối tượng (`sw/source/filter/ww8/hst/hstoleprogid.cxx`, móc nhỏ trong `DocxAttributeOutput::WriteOLE`) | ee114a38 (test), 64c752ad, 3e9be9ca | Đỏ: q…160931 "Expected 2, Actual 0". Xanh: q…162831 đạt. Luồng CompObj của đối tượng MathType mới tạo trên HST5 đúng là "Equation.DSMT4" |
| Ctrl+Alt+Q trong HST Writer: máy có MathType thì chèn Equation.DSMT4 mới vào ngay con trỏ (như một ký tự) rồi mở MathType như Word; máy không có MathType thì giữ công thức HST. Sheets/Slides/Draw không đổi | 64c4040c, 9d2c57ad | HST5 f-key2 17:04: đối tượng mới, MathType mở (`f-key2-02-after-ctrl-alt-q.png`). `CppunitTest_sw_hst_equation_shortcut` đạt (q…162831) cùng 4 unit test |
| "Too many windows": bộ đệm OLE không gỡ đối tượng của chương trình khác | 379265a2, 3d1c0289 (test), 234fc1a8 | Đỏ: q261122-183911-8354 (nhánh `-red3`), hỏng đúng ca mới (Expected 0, Actual 1). Xanh: q261122-183915-92f8 đạt 19/19. Biên dịch Windows: q261122-182825-ee5c rc=0 |

- Trợ giúp đã cập nhật: `help/phim-tat.html` (dòng Ctrl+Alt+Q của Writer) và `help/cong-thuc-toan.html` (Ctrl+Alt+Q, thanh gợi ý
  không hiện khi có MathType, bấm đúp mở MathType).
- **Website chưa sửa tay.** `huong-dan/` được `scripts/sync-help.py` dựng lại từ thẻ phát hành. `diem-moi` là ghi chú của bản
  1.0.3. Cả hai nên cập nhật khi phát hành 1.0.4.
- CppunitTest mới nằm trong `sw/qa/uibase/hst/mathtypekeptole.cxx`, thuộc `CppunitTest_sw_uibase_uiview`, giấy phép
  `LicenseRef-HST-Proprietary`:
  - `testOpenSaveDocxKeepsMathTypeObjects` và `testClosedInfoBarKeepsMathTypeObjects`: chặn hồi quy, đối tượng vẫn là OLE DSMT4;
  - `testUndoneDeletionKeepsMathTypeProgID`;
  - `testOleCacheKeepsMathTypeObjects`.
- Dữ liệu test: RTF tối thiểu do tôi tự tạo. Không có tệp nào của người dùng trong repo.
- Bản vá LibreOffice (`docxattributeoutput.cxx`, `ndole.cxx`, `Library_msword.mk`, `Accelerators.xcu`) vẫn theo MPL. Không có
  tệp .ui nào đổi nên không cần chạy gla11y.

## Ảnh "sau" (HST5, s011.docx, MathType 7.12.3) trong `after-mathtype/`
- Trước, 1.0.3 gốc: `b-dbl5-02a-1s-after-dblclick.png` và `b-dbl5-02-after-dblclick.png`. Bấm đúp, không có gì xảy ra.
- Sau, bấm đúp: `f-dbl2-02-after-dblclick.png`, MathType mở công thức.
- Sửa, lưu .docx, mở lại:
  - f-dbl lưu ra 108 OLE, 107 DSMT4, 0 ProgID rỗng;
  - mở lại tệp đó (f-reopen5 17:53), chọn công thức rồi nhấn Enter (cùng `LaunchOLEObj` với bấm đúp): MathType mở
    "Equation in s011-saved-by-fix…docx". Ở lượt này probe không tìm được toạ độ để bấm đúp, nên tôi dùng Enter.
  - Chưa gõ nội dung mới vào MathType: guard của harness chỉ cho gửi phím tới cửa sổ HST Office.
- Ctrl+Alt+Q: `f-key2-02-after-ctrl-alt-q.png`.
- Too many windows: `f-one4-02-too-many-windows.png`. Hộp "MathType Error: Too many
  windows are open" xuất hiện ở bản **trước khi** sửa bộ đệm. Chưa có ảnh sau khi sửa: bản sửa nằm trong C++, cần bản build
  rc/1.0.4.
- Hộp "License information" của MathType bản dùng thử hiện cùng cửa sổ MathType nhưng **không chặn** việc sửa. Tôi chỉ đóng nó
  bằng WM_CLOSE, không nhập email hay khoá.

## Kiểm thử
- Unit test: `tests/unit` đạt toàn bộ. `test_formula_tools.py` có thêm `NewEquationTest` (4 ca) và ca dispatch của hộp hỏi.
- Hàng đợi Linux:
  - q…160931 (nhánh đỏ ProgID): hỏng đúng chỗ;
  - q…160934: lỗi biên dịch thiếu `rtl/ref.hxx`, đã sửa;
  - **q261122-162831-9da5: `CppunitTest_sw_hst_equation_shortcut` và `CppunitTest_sw_uibase_uiview` ĐẠT**;
  - q…182816 và q…182821: lỗi biên dịch test (so sánh `OUStringConcat` với `OUString`), đã sửa ở 3d1c0289;
  - **q261122-183911-8354 (nhánh đỏ `-red3`): hỏng đúng ca `testOleCacheKeepsMathTypeObjects`. q261122-183915-92f8 (@3d1c0289): `CppunitTest_sw_uibase_uiview` ĐẠT, 19 test.**
- Hàng đợi Windows: q261122-160945-fb96 `--modules sw` rc=0. Đã link `swlo.dll` và `mswordlo.dll`, gồm phần C++ chỉ có trên
  Windows của thanh gợi ý và `hstoleprogid`. q261122-182825-ee5c (bản sửa bộ đệm, @234fc1a8, chỉ khác test): rc=0, đã link lại `swlo.dll`.
- HST5, chồng các tệp Python đã sửa lên bản MSI 1.0.3 giải nén:

  | Lượt | Kết quả |
  |---|---|
  | f-dbl, f-dbl2 | Bấm đúp mở MathType |
  | f-key2 | Ctrl+Alt+Q chèn công thức MathType và mở MathType |
  | f-reopen5 | Tệp lưu bằng bản sửa mở lại vẫn sửa được bằng MathType |
  | b-many | Chuyển 107 công thức trong 73,7 giây, không lỗi |

  Phần C++ (thanh gợi ý, ProgID, bộ đệm) không có trong bản 1.0.3 đã giải nén, nên chưa kiểm được trên HST5.
- Ghi chú về probe:
  - Đọc `EmbeddedObject` qua UNO làm đối tượng chạy. Các lượt có probe đọc 107 đối tượng đã tạo sẵn điều kiện cho hộp lỗi;
    lượt e-noread loại được yếu tố này.
  - MathType gọi từ phiên SSH (session 0) bị treo, có lẽ ở hộp giấy phép ẩn. Mọi lượt kiểm MathType vì vậy chạy ở console.

## Rủi ro và việc cần làm ở rc/1.0.4
1. Bản sửa bộ đệm (`ndole.cxx`) chỉ mới được chứng minh bằng thí nghiệm "bộ đệm 500 thì hết lỗi" và CppunitTest trên Linux. Cần
   kiểm lại trên Windows có MathType bằng bản build rc/1.0.4: chèn công thức HST vào s011 sau khi mở 10 công thức MathType.
   - Tác dụng phụ: đối tượng của chương trình khác không bị gỡ khỏi bộ đệm nữa, nên tốn thêm một ít bộ nhớ trong office.
     Đối tượng của chính office vẫn bị gỡ như cũ.
2. Thanh gợi ý không hiện và ProgID cho đối tượng mới chèn chỉ được kiểm trên Linux, hoặc kiểm gián tiếp (luồng CompObj). Cần
   kiểm trên bản build Windows.
3. Lệnh chuyển mất khoảng 0,7 giây mỗi công thức khi có MathType (mỗi công thức một tiến trình MathType). Chưa sửa.

## Trả lời các điểm
1. **Hành vi 1.0.2 đã trở lại** khi có MathType: bấm đúp mở MathType, lưu .docx vẫn DSMT4, mở lại vẫn sửa được. Đã đo trên HST5.
2. **Thanh gợi ý:**
   - Bấm "Đóng" không làm hỏng tài liệu.
   - Máy có MathType thì thanh không hiện (C++, đã biên dịch trên Windows, chưa chạy trên Windows).
   - Cảm giác "hoá ảnh" đến từ lỗi A và lỗi B, cả hai đã sửa.
3. **Chuyển hơn 100 công thức:** không treo, không sập (74 giây khi có MathType, 4–10 giây khi không có). "Too many windows" đã
   tái lập, đã tìm ra nguyên nhân và đã sửa trong C++.
4. **Ctrl+Alt+Q:** máy có MathType thì chèn và mở MathType; máy không có thì mở HST Công thức. Đã đo trên HST5.
5. **Toggle TeX:** đây là lệnh của add-in MathType trong Word (Alt+\), không có trong HST Office. Trong cửa sổ MathType có thể dán
   LaTeX. Chưa thử dán LaTeX vì harness không gửi phím tới cửa sổ MathType.

## Dọn dẹp
- HST5:
  - Đã dừng mọi tiến trình office, python và MathType của tôi.
  - Đã trả khoá console sau mỗi lượt (7 lượt, mỗi lượt dưới 20 phút). Không đổi tỉ lệ màn hình.
  - MathType vẫn được cài, đã ghi lại trong `C:\hst-test\installed-for-1.0.4.txt` để gỡ sau 1.0.4.
  - Thư mục `D:\hst-test\mt-reg` (bộ cài, MSI 1.0.3 giải nén, log) được giữ để kiểm rc/1.0.4. Xoá được khi không cần.
- Không dùng HST1. Trên HST4 chỉ có hàng đợi biên dịch, không click hay gõ phím.

## Câu hỏi còn mở
1. Ở máy giáo viên, cái gì đã làm nhiều công thức MathType "chạy" trước khi hộp lỗi hiện: sửa nhiều công thức bằng MathType, hay
   chuyển mà một số công thức không chuyển được? Bản sửa bộ đệm bao cả hai trường hợp, nhưng nên xin giáo viên kiểm bản rc/1.0.4.
2. Có cần giảm thời gian chuyển khi có MathType (mỗi công thức một tiến trình) trong 1.0.4 không?

Status: DONE_WITH_CONCERNS
Summary: 1.0.3 làm hỏng cú bấm đúp vì hai lỗi: không thấy MathType 32-bit (khung registry), và URL tự dựng làm cú bấm đúp bị
nuốt. Cả hai đã sửa và đo trên HST5 có MathType: bấm đúp mở MathType, lưu/mở lại vẫn DSMT4, Ctrl+Alt+Q mở MathType. Lỗi ProgID
rỗng sau Undo đã sửa, có test đỏ/xanh. "Too many windows" đã tái lập; nguyên nhân là bộ đệm OLE của Writer gỡ công thức
MathType; đã sửa trong C++.
Concerns: các bản sửa C++ (thanh gợi ý, ProgID, bộ đệm) mới chỉ biên dịch trên Windows và test trên Linux, chưa chạy trên Windows
có MathType, cần kiểm bằng bản build rc/1.0.4; website sẽ cập nhật qua sync-help khi phát hành; lệnh chuyển chậm khi có MathType.
