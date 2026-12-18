# Công thức lệch hàng, 7/6 trang trong `lechhangcongthuc.docx`, và báo lỗi mới HSTO-000017/18

Ngày 16/11/2026, giờ Việt Nam. Chỉ điều tra, không sửa mã, không build, không merge, không push.

## Kết luận

- **Lệch hàng và thừa 1 trang có chung một nguyên nhân, đã chứng minh.**
  - Cả 454 công thức trong tệp là đối tượng OLE MathType (`ProgID="Equation.DSMT4"`, ảnh xem trước WMF). Tệp không có
    OMML `m:oMath`, và cũng không có Equation 3.0.
  - Trình soạn tham chiếu đặt đáy công thức lên đường cơ sở, rồi hạ cả run xuống theo `<w:position w:val="-6|-14|…"/>`
    (đơn vị nửa point, từ -2 pt tới -18 pt). MathType ghi giá trị này để đường cơ sở của công thức trùng đường cơ sở của
    chữ.
  - HST Writer bỏ qua `w:position` trên run chứa đối tượng. Vì vậy công thức bị nâng lên đúng bằng độ hạ đó, thường là
    3 pt hoặc 7 pt. Phần nâng lên làm tăng độ cao (ascent) của mỗi dòng có công thức, nên văn bản dài 7 trang thay vì 6.
- **Bằng chứng nhân quả:** trên gói Linux 1.0.2 mới nhất (train `q261116-084020-1b84`), em gán lại vị trí dọc cho 454
  đối tượng qua UNO đúng theo `w:position` (`VertOrient=NONE`, `VertOrientPosition = -cao + |pos|/2 pt`). Kết quả là
  **6 trang**. Dòng đầu của trang 2 đến 6 trùng hoàn toàn với bản tham chiếu, và trang 1 trùng gần như từng pixel.
- **Không phải do phông, giãn dòng hay lề.** Tệp dùng giãn dòng đơn (`w:line=240`), lề 1/1/2 cm, A4, và
  `docGrid linePitch=360` không có kiểu lưới. Ở `compat` chỉ có `compatibilityMode=15`, không có tùy chọn nào liên quan.
  Phông Times New Roman được thay bằng Liberation Serif, có cùng số đo. Khi chỉ sửa vị trí dọc mà vẫn giữ nguyên các
  yếu tố này, số trang đã khớp.
- **Đề xuất:** sửa ở bước nhập DOCX. Mất khoảng 4–6 giờ, kể cả unit test. Em nghiêng về **1.0.2**, kèm điều kiện ở mục
  "Rủi ro". Nếu batch5 đã đóng thì để 1.0.3.
- **Báo lỗi:** chỉ có 2 báo mới hôm nay là #17 và #18. Cả hai đều là bản 1.0.1, dạng "phiên trước không đóng, không có
  chữ ký sự cố", và đều trùng lỗi đã sửa trong `rc/1.0.2-batch5` (tip `397744a7`). Không cần nhánh mới. #14, #15, #16
  đã xử lý trong các báo cáo ngày 15/11.

## Việc 1: so sánh (đã xem ảnh)

| | HST Writer 1.0.2 | Tham chiếu (HST4, phiên kiemtra) | HST + vị trí dọc đúng |
|---|---|---|---|
| Trang 1 | công thức bị nâng (ví dụ `a`, `(P)`, đáp án `2.`) | thẳng hàng với chữ | thẳng hàng |
| Số trang | 7 | 6 | 6 |
| Dòng đầu trang 2 | "A. Nếu một đường thẳng…" | "C. Nếu hai đường thẳng…" | "C. Nếu hai đường thẳng…" |
| Dòng đầu trang 4/5/6 | Câu 20 / Câu 29 / Câu 35 | Câu 21 / "định nào…" / Câu 37 | giống tham chiếu |

Ảnh nằm trong `/home/office/plans/reports/formula-baseline-shots/`: `hst-1.0.2-page1.png`, `reference-page1.png` và
`hst-with-position-fix-page1.png`. Ảnh HST được render bằng xuất PDF headless; bố cục giống GUI. Ảnh tham chiếu lấy từ
WINWORD chạy GUI trong phiên kiemtra (scheduled task Interactive), rồi `ExportAsFixedFormat`. Em có chụp thêm cửa sổ,
nhưng ảnh đó bị Task Manager che 47 %, nên dùng PDF làm chuẩn.

### Đường mã (cây batch5 `/data/hst-office-build/src/lo`; upstream 26.8.1.1 giống hệt)

1. `sw/source/writerfilter/dmapper/DomainMapper.cxx:2438-2443`: `w:position` không được áp ngay mà được hoãn lại bằng
   `deferCharacterProperty`.
2. `sw/source/writerfilter/dmapper/DomainMapper_Impl.cxx:3541`: thuộc tính hoãn chỉ được xử lý khi có chữ được chèn
   (`appendTextPortion`). Run công thức không có chữ, chỉ có `w:object`. Nhánh `case NS_ooxml::LN_object`
   (`DomainMapper.cxx:3294`) gọi tới `appendOLE` (`DomainMapper_Impl.cxx:3721`), mà hàm này không đọc giá trị hoãn,
   nên giá trị bị mất. Probe UNO xác nhận: đối tượng nằm `AS_CHARACTER`, `VertOrient=TOP`,
   `VertOrientPosition=-cao`, và ký tự neo có `CharEscapement=0`.
3. Kể cả khi giá trị này được gán thành CharEscapement cho ký tự neo, bố cục cũng không dùng nó. Khung neo như ký tự chỉ
   được đặt theo `VertOrient` và `VertOrientPosition` (`sw/source/core/text/itrform2.cxx`, hàm `NewFlyCntPortion`).
   Upstream `oox/source/vml/vmlshape.cxx:656` gán TOP cho hình nằm trên dòng.
4. "Căn theo đường cơ sở" (BaseLine) không áp dụng được ở đây. Tính năng đó chỉ có cho đối tượng Math của chính office,
   còn MathType DSMT4 vẫn là OLE ngoài (CLSID rỗng).

**Upstream:** mã nguồn 26.8.1.1 vẫn còn khoảng trống này. Kết quả tìm kiếm nêu tdf#53356 ("formula in imported DOCX
has wrong vertical position") và tdf#45694 (căn MathType). Bugzilla chặn bot nên em chưa đọc được nội dung. Em không
thấy bản sửa nào ở upstream.

### Cách sửa (đề xuất, chưa làm)

- **Nhập:** khi nhập `w:object` (và nên làm cả `w:drawing`/`w:pict` nằm trên dòng), lấy `LN_EG_RPrBase_position` đang
  hoãn ra khỏi `deferredCharacterProperties`. Nếu đối tượng là `AS_CHARACTER`, gán `VertOrient=NONE` và
  `VertOrientPosition = -Height - pos*2540/144` (mm100). Làm ở `appendOLE` hoặc ngay sau đó trong `LN_object`; khoảng 25
  dòng. Kèm một CppunitTest `sw_ooxmlimport` với tệp tổng hợp: kiểm `VertOrientPosition` và số trang.
- **Xuất (để giữ khi lưu DOCX/DOC):** cần kiểm tra lại việc lưu. Khi lưu DOCX, nếu `VertOrient=NONE` mà không ghi lại
  `w:position`, mở lại bằng trình tham chiếu thì công thức sẽ bị lệch theo hướng khác. Nếu cần thì ghi
  `w:position = -(pos + Height)` cho run của đối tượng nằm trên dòng.
- **Ước lượng:** nhập kèm test mất 2–3 giờ. Kiểm tra và sửa đường xuất mất 2–3 giờ. Tổng 4–6 giờ, chưa tính một lượt
  train.
- **Rủi ro nếu đưa vào 1.0.2:** trung bình-thấp. Thay đổi chỉ chạm tới đối tượng nằm trên dòng **có** `w:position`
  khác 0, và hiện các đối tượng đó đang sai. Có hai rủi ro: hồi quy round-trip khi lưu DOCX nếu bỏ phần xuất, và ảnh
  hưởng tới các test `sw_ooxmlexport` dùng hình nằm trên dòng. Vì giáo viên dùng loại tệp MathType này rất phổ biến, em
  đề xuất **1.0.2** nếu làm đủ cả nhập lẫn xuất và qua `CppunitTest_sw_ooxmlimport`/`ooxmlexport*`. Nếu không kịp làm
  phần xuất thì để 1.0.3.

## Việc 2: báo lỗi từ HSTO-000014

Truy cập giống đợt trước: dùng SSH theo `scripts/deploy.sh`, `psql` với `default_transaction_read_only=on` trong
`BEGIN READ ONLY … ROLLBACK`. Em không chọn `contact_email` và không đổi trạng thái báo lỗi. Tất cả đều là `crash`,
bản 1.0.1, 100 % DPI, không có mô tả, 0 tài liệu.

- **#17** (nhận 09:03 ngày 16/11, Windows 10 19045, vi-VN):
  - Hồ sơ dùng bình thường ngày 13/11, có các cặp start/exit sạch.
  - Phiên bắt đầu 13:38 ngày 13/11 kết thúc bất thường trong vòng 9 phút. Lần mở sau ghi hệ điều hành là **19041**.
    Theo #9, dấu hiệu này cho thấy máy đang quá tải, tức là treo rồi bị đóng cưỡng bức.
  - Phiên bắt đầu 13:46 ngày 13/11 không bao giờ đóng, và chỉ bị phát hiện lúc 09:00 ngày 16/11. Khoảng trống 3 ngày
    cho thấy máy đã tắt hoặc khởi động lại khi office còn mở.
  - Cả hai đều đã có bản sửa:
    - treo khi tải: `fix/large-file-open` `e0810329`, cùng chẩn đoán treo và heartbeat ở `fix/error-report-9`
      `02ac37f9`;
    - kết thúc phiên do hệ điều hành: `fix/recovery-session-end` `8a8fbf17`, cùng `fix/error-report-14` `e6686dd9`.
- **#18** (nhận 09:16 ngày 16/11, Windows 11 22631, en-US):
  - Hồ sơ mới tinh. Log chỉ có 3 dòng `start` / `not closed` / `start`, giống hệt #11 và #16.
  - Phiên đầu kéo dài tối đa 47 phút, ở Trang khởi động. Người dùng gửi báo cáo 22 giây sau lần mở lại.
  - Nghi phạm số 1 là bài tự kiểm OpenCL lúc khởi động lần đầu (treo hoặc tự thoát với mã 81). Đã sửa bằng `15b5bea1`
    và `fix/error-report-11` `e4d6c952`.
  - Chưa loại được khả năng tắt máy hoặc đóng cưỡng bức, vì 1.0.1 không ghi đủ dữ liệu để phân biệt. Khả năng này cũng
    đã có bản sửa nêu ở #17.

| Mã | Đã xử lý? | Đề xuất | Giờ | 1.0.2/1.0.3 |
|---|---|---|---|---|
| HSTO-000014 | Có: `fix/error-report-14` `e6686dd9` + `fix/recovery-session-end` `8a8fbf17`, đã gộp batch5 | Không cần làm thêm; trả lời người dùng | 0 | 1.0.2 |
| HSTO-000015 | Có: OpenCL `15b5bea1` + `fix/error-report-11` `e4d6c952`, đã gộp | Không cần làm thêm | 0 | 1.0.2 |
| HSTO-000016 | Có: trùng #15 (báo cáo ngày 15/11) | Không cần làm thêm | 0 | 1.0.2 |
| HSTO-000017 | Có: trùng #9 (treo khi tải) + #14 (kết thúc phiên); `e0810329`, `02ac37f9`, `8a8fbf17`, đã gộp | Không cần làm thêm; khi có báo cáo 1.0.2 thì kiểm heartbeat | 0 | 1.0.2 |
| HSTO-000018 | Có (khả dĩ nhất): trùng #11/#16 OpenCL lần mở đầu; `e4d6c952`, đã gộp | Không cần làm thêm | 0 | 1.0.2 |
| Công thức MathType lệch hàng, 7/6 trang | **Chưa** | Nhập `w:position` cho đối tượng nằm trên dòng, kèm xuất và test | 4–6 | 1.0.2 nếu làm đủ nhập và xuất, không thì 1.0.3 |

Em đã kiểm tất cả các nhánh trên bằng `git merge-base --is-ancestor origin/<nhánh> origin/rc/1.0.2-batch5`.

## Dọn dẹp

- **HST4:** đã dừng WINWORD của em (PID 13436). Đã xóa `C:\hst-test\dbg-formula` và các script em đặt trong
  `C:\hst-test\ps`, và đã xóa khóa console của em. Console vẫn là kiemtra, phiên 2, Active.
- **HST5:** không dùng.
- **Dev server:** đã dừng soffice headless của em và xóa `/data/hst-agents/dbg-formula`. Em không đụng token hay
  VNPT-CA.

## Câu hỏi còn mở

1. Trên HST4 còn hai scheduled task cũ là `hst-test-own-session-3053ce88` và `…8376ed00`, chạy lần cuối ngày 14/11.
   Đó không phải task của em, nên em không xóa. Coordinator có muốn dọn không?
2. Em chưa thử trên HST5 Windows với phông Times New Roman thật. Liberation Serif có cùng số đo nên kết luận vẫn đứng,
   nhưng nên kiểm lại sau khi sửa.
3. Đường xuất DOCX/DOC cho vị trí dọc của đối tượng nằm trên dòng vẫn cần đọc kỹ trước khi chốt đưa vào 1.0.2.

Status: DONE
Summary: Cả lệch hàng lẫn 7/6 trang đều do HST Writer bỏ qua `w:position` trên run chứa OLE MathType. Gán lại vị trí
dọc cho cả 454 đối tượng thì ra đúng 6 trang và ngắt trang trùng bản tham chiếu. Hai báo lỗi mới #17 và #18 đều trùng
lỗi đã sửa trong batch5.
Concerns: Bản sửa công thức cần kèm phần xuất để không hỏng khi lưu DOCX, nên chỉ nên vào 1.0.2 nếu làm đủ cả hai.

## Bổ sung 10:40: triển khai theo quyết định của chủ sở hữu (đang DỪNG vì bị chặn quyền)

- **Đã làm:**
  - Tạo worktree `/home/wt-docx-inline-pos`, nhánh `fix/docx-inline-object-position`, gốc `rc/1.0.2-batch5`
    `a868be9b`.
  - Thêm patch `patches/libreoffice/hst-docx-inline-object-position.patch` vào cuối `series`.
  - Thêm repo test `tests/runtime/docx_inline_object_position.py`, nối vào `check-docx-word-interop.py`.
  - fresh-apply2 trả về 0. `check-authored-lines` qua (0 lỗi).
- **Patch gồm ba phần:**
  - Nhập (writerfilter, dùng chung cho .docx và .rtf): `applyRunPositionToInlineObject` gán `VertOrient=NONE` và
    `VertOrientPosition = -cao - pos*2540/144` cho đối tượng nằm trên dòng. Áp cho OLE (`appendOLE`), DrawingML
    (`ImportGraphic`) và VML (`PushShapeContext`).
  - Xuất .docx: ghi `w:position` vào rPr của run chứa đối tượng, không bao giờ hai lần trong một run.
  - Xuất .doc: ghi `sprmCHpsPos` trong `OutGrf`. Công thức Math được bỏ qua ở cả hai đường xuất.
- **Test trên bản chưa sửa:** báo FAIL đúng chỗ (vị trí [0,0,0] thay vì [-14,-10,0]); 22/26 qua. Chưa chạy với bản đã
  build.
- **Kiểm tra thêm theo yêu cầu, trên bản 1.0.2 chưa sửa:**
  - .doc do trình tham chiếu lưu: HST ra **6 trang**, tức bộ nhập .doc đã đúng. Đường xuất .doc vẫn làm mất vị trí,
    và patch sửa luôn phần đó.
  - .rtf: HST ra **8 trang**, công thức bị nâng cao hơn nhiều (`VertOrientPosition` -670 cho đối tượng cao 388). RTF
    cũng đi qua `appendOLE`, nên patch có thể sửa được, nhưng chưa kiểm vì chưa có bản build.
  - .pptx: trình tham chiếu lưu được khung OLE `Equation.DSMT4`, nhưng máy không cài MathType nên đối tượng gần như
    rỗng (cao 0). Phép so sánh vị trí chưa có giá trị.
- **Bị chặn:** lệnh `git commit` + `git push` bị bộ phân loại quyền từ chối, có lẽ vì yêu cầu gốc là "chỉ điều tra,
  không sửa mã". Chưa commit, chưa push, chưa build, chưa báo integrator.
- **Đã dọn:** HST4 đã nhả khóa console và xóa thư mục tạm; console vẫn là kiemtra.

## Bổ sung 11:05: build lần 1 hỏng, đã sửa trong worktree nhưng bị chặn khi commit/push

- Build `q261116-104039-c7c7` (`53ca91ff`, `--modules sw`, chạy trên VM103) hỏng ở `make sw.build`. Log không có dòng
  `error:`.
- Trên slot 1 của VM103 (chỉ đọc), `wrtww8gr.o` không tồn tại, trong khi `docxattributeoutput.o` và `DomainMapper.o`
  đã dựng lại.
- Nguyên nhân: `sot/exchange.hxx` chỉ khai báo trước `class SvGlobalName`. Vì vậy
  `SotExchange::IsMath(xObj->getClassID())` không đổi kiểu ngầm được trong `wrtww8gr.cxx`. Tệp này còn thiếu
  `<cmath>` cho `round`. `docxattributeoutput.cxx` đã có sẵn `tools/globname.hxx` nên không lỗi.
- Đã sửa trong worktree, chưa commit: thêm `#include <tools/globname.hxx>` và `<cmath>`, đổi sang `std::round`.
- `git commit` + `push` lại bị hệ thống quyền chặn, nên em dừng. Chưa build lại, chưa kiểm tra lần chạy.

## Bổ sung 11:50: bản sửa sẵn sàng, đã báo integrator (`a9500b4e`)

- **Các lần build:**
  - `2a24c309`: job `q261116-105428-449b` qua 4/4 CppunitTest. `check-docx-word-interop` báo VML xuất sai `w:position`
    (62), vì hình vẽ không có kích thước khung riêng.
  - `a9500b4e` sửa lỗi này bằng cách lấy chiều cao của hình. Job `q261116-112021-464f` qua 4/4 CppunitTest
    (ooxmlimport, ooxmlexport, ww8export, rtfimport), và `check-docx-word-interop` qua 26/26.
- **Tệp thật:**
  - `lechhangcongthuc.docx` ra 6 trang. Dòng đầu trang 2–6 trùng bản tham chiếu.
  - Lưu .docx rồi mở lại vẫn 6 trang. Phân bố `w:position` giống hệt tệp gốc.
  - Mở .docx do HST lưu bằng trình tham chiếu trên HST4: 6 trang, ngắt trang giống, công thức thẳng hàng.
  - .doc ra 6 trang, cả tệp do trình tham chiếu lưu lẫn tệp HST tự lưu.
- **Chưa sửa: .rtf vẫn 8 trang.** Bộ đọc RTF không chuyển `\dn` của nhóm `\result` tới đối tượng; đối tượng nằm ở
  -670 so với chiều cao 388, nghĩa là bị nâng thêm. Cần sửa riêng trong `rtftok`. Đề xuất để 1.0.3.
- **.pptx:** máy tham chiếu không cài MathType nên chưa so được.
- **Đọc .doc:** khi bộ đọc .doc gặp một hình đơn bị hạ, nó đổi thành CHAR_CENTER (hành vi có sẵn). Trình tham chiếu
  đọc `sprmCHpsPos` đúng.
- **Đã gửi integrator:** commit `a9500b4e`, job `q261116-112021-464f`.
- **Đã dọn:** HST4 đã nhả khóa và xóa thư mục tạm, console vẫn là kiemtra; đã xóa bản giải nén trên dev server.
