# Chất lượng xuất công thức sang .docx (OMML) và .rtf, 21/11/2026

Nhánh `fix/omml-export-quality-1.0.3`, tạo từ rc/1.0.3 b1b94421, đã push. Commit 9307395a (bản sửa), add8c20f (makefile test), 659ea57e (việc bổ sung theo S0 08:20); đầu nhánh 659ea57e.
Bản vá `patches/libreoffice/hst-omml-export-quality.patch`, ở dòng cuối (537) của `series`.
Worktree `/home/wt/omml-export-quality` đã gỡ (cả hai lần). Bằng chứng nằm trong `/data/hst-agents/omml-export-quality/`.

## Nguyên nhân (đã chứng minh trong mã)
Mã nằm ở `starmath/source/ooxmlexport.cxx` (cây đã vá đủ 536 bản vá).
1. **Tên hàm nghiêng.** `SmOoxmlExport::HandleText` chỉ ghi `m:rPr` cho chữ trong ngoặc kép
   (`m:lit`/`m:nor`). Tên hàm (`sin`, `cos`, `log`, `lim`, `func det`) là nút chữ dùng phông hàm, đứng thẳng
   trong StarMath, nhưng được ghi thành `m:r` trần. Theo ECMA-376 phần 1, §22.1.2.112, một run OMML sẽ nghiêng
   nếu không có `m:sty m:val="p"`. Ngay cả `lim`, vốn đã nằm trong `m:func/m:fName`, cũng nghiêng: PDF của Word
   ra 𝑙𝑖𝑚, 𝑠𝑖𝑛, 𝑑𝑒𝑡.
2. **Nhãn `\xrightarrow` nằm sai chỗ.** `HandleVerticalBrace` ghi các mũi tên có chữ của HST
   (`TXRIGHTARROW`…) giống ngoặc dưới: `m:limLow` chứa `m:groupChr` với `pos=bot`, `vertJc=top`, và có chú
   thích "TODO not sure if pos and vertJc are correct". Theo §22.1.2.117, `vertJc` chọn phần nào nằm trên
   đường chân chữ. Với `top`, nhãn `t°` nằm ở đường chân chữ, còn mũi tên nhỏ treo bên dưới (Word hiện
   "t° trên, → dưới đường chữ"). Trong StarMath (`textarrow.hxx`), mũi tên mới là thứ nằm trên đường chân chữ,
   giống một phép quan hệ.
3. **Mất căn cột.** `HandleMatrix` không ghi `m:mPr`. `alignl`/`alignr` là nút Align, và bộ xuất bỏ qua nút
   này, nên Word căn giữa mọi cột. Khi đọc lại, `SmOoxmlImport::handleM` cũng không đọc `m:mcJc`. Lỗi có ở
   **cả xuất lẫn nhập**.
4. **(bổ sung) "sinx" dính nhau.** Word chỉ chèn khoảng giữa tên hàm và đối số bên trong `m:func`. Cây StarMath
   không có nút "hàm + đối số": `sin x + 1` là các nút anh em (`SmTextNode` phông hàm, rồi `x + 1`). StarMath
   không có SmFuncNode, nên không bọc `m:func` an toàn được (cũng sẽ đổi văn bản khi khứ hồi, hỏng
   `testMathMso2k7`).
5. **(bổ sung) Hàng của `stack` căn giữa** (hệ `\left\{\begin{array}{l}`). Bộ xuất ghi `m:eqArr` và bỏ qua `alignl`.
   Thử trên Word 2021: `m:eqArr` có điểm căn `m:aln` (hộp toán tử giả `m:box/m:opEmu`, §22.1.2.3) ở đầu hoặc cuối
   hàng **không** căn trái (ảnh `probe2-docx-140dpi.png`, 2b/2c). `m:m` một cột với `mcJc=left` thì căn trái đúng (2d).
   Ký tự `&` không phải cơ chế của spec OMML XML nên không dùng.
6. **(bổ sung) RTF** (`rtfexport.cxx`) có đúng lỗi 1 và 2: không có `\msty`, và `\mvertJc` cố định là `top`.
7. **(bổ sung, S0 hỏi) Số mũ 2 của "(a + b)²" bị tách xa** trong ảnh 3a/3b: lỗi nằm ở **mẫu tôi viết tay**
   (`sup('', r('2'))` tạo `m:sSup` có đáy rỗng), không phải ở bộ xuất. Trong StarMath, `( a + b )` không có
   left/right vẫn là nút ngoặc, nên bộ xuất ghi `m:sSup/m:e/m:d(…)` và số mũ đặt đúng trên ngoặc. Test
   `testBracketPowerShape` và ảnh `after2-140dpi.png` chứng minh điều này.

## Cách sửa (bản vá thứ 537, sạch nguồn: chỉ theo ECMA-376 phần 1 §22.1, không dịch ngược Word/MathType)
- Tệp HST mới `starmath/source/hst/ommllayout.{hxx,cxx}` (LicenseRef-HST-Proprietary):
  - `WriteOmmlUprightName`: thêm `m:rPr/m:sty p` cho nút chữ dùng phông hàm và không nghiêng. Có `ital sin`
    thì vẫn để nghiêng. Biến giữ kiểu nghiêng của Word.
  - `OmmlGroupCharVerticalJustification`: mũi tên có chữ ghi `vertJc=bot`. Ngoặc trên và ngoặc dưới giữ
    nguyên giá trị cũ (`bot`/`top`).
  - `WriteOmmlMatrixColumns`: đọc căn lề của từng ô theo đúng cách bố cục ma trận đọc
    (`GetLeftMost()->GetRectHorAlign()`, kể cả chữ ngoặc kép mặc định căn trái), rồi ghi
    `m:mPr/m:mcs/m:mc(m:count 1, m:mcJc left|right)`. Nếu mọi cột đều căn giữa thì không ghi gì, nên XML
    của ma trận thường không đổi. Cột có các ô căn khác nhau thì để căn giữa, vì `mcJc` chỉ có một giá trị
    cho mỗi cột.
  - `ReadOmmlMatrixColumnJustification` / `OmmlAlignedMatrixCell`: khi nhập, đọc `m:mcJc` (lặp lại theo
    `m:count`, chặn trong khoảng 1–255, tối đa 1024 cột) và trả về ô dạng `alignl {…}`/`alignr {…}`.
    Ô trống không bọc.
  - (bổ sung) `WriteOmmlFunctionSpace` / `…AfterScripts`: sau tên hàm thêm một run khoảng mảnh U+2009
    có đánh dấu `m:sty p`. Nếu tên hàm có chỉ số (`cos^2`) thì khoảng đứng sau phần chỉ số; `lim` (đã là
    `m:func`) thì không thêm. Khi nhập, `IsOmmlFunctionSpace` bỏ **đúng** run đó (sty p và chỉ có U+2009), nên
    văn bản công thức không đổi khi khứ hồi. Run U+2009 của Word mà không có sty p thì vẫn giữ.
  - (bổ sung) `WriteOmmlAlignedStack`: `stack` có mọi hàng cùng căn trái (hoặc cùng căn phải) được ghi
    thành `m:m` một cột với `mcJc` tương ứng. `OmmlMatrixFormula` đọc `m:m` một cột căn trái/phải trở lại
    thành `stack {alignl …}`. Stack căn giữa, stack có hàng căn khác nhau và các dòng `newline` của công
    thức (nút gốc) vẫn là `m:eqArr`. Ma trận một cột căn giữa vẫn là `matrix`.
  - (bổ sung) `RtfMathUprightName`: tên hàm ghi `\msty0`. Lệnh RTF toán là tên OMML; ST_Style theo thứ tự
    p, b, i, bi, và Word ghi `\msty2` cho chữ nghiêng. Word 2021 đã xác nhận `\msty0` hiện đứng.
    `\mvertJc` dùng chung hàm với OMML.
  - (bổ sung) Sửa thêm lỗi nhập cũ: ô đầu hàng trống làm mất dấu `#` (hàng bị lệch cột).
- Móc vào tệp LO:
  - `ooxmlexport.cxx` +21/−2, `ooxmlexport.hxx` +2 (một thành viên);
  - `ooxmlimport.cxx` +17/−9, `rtfexport.cxx` +5/−2;
  - `Library_sm.mk` +1, `CppunitTest_starmath_qa_cppunit.mk` +6.
  **Móc LO: 52 dòng; mã HST: 335 dòng (cộng 361 dòng test).**
- Đối tượng OLE MathType chưa chuyển không phải SmDocShell, không đi qua `SmOoxmlExport`, nên vẫn giữ
  nguyên từng byte. Tôi không đụng đường đó.
- Không đổi: `.ui`, chuỗi dịch, đường OLE MathType.

## Kiểm thử
- Cppunit mới `starmath/qa/cppunit/test_hst_omml_layout.cxx`, chạy trong target `CppunitTest_starmath_qa_cppunit`.
  Test xuất bằng `SmDocShell::writeFormulaOoxml`, dò XML bằng XPath, rồi phát lại XML đó thành luồng token như
  writerfilter và đọc lại bằng `readFormulaOoxml`:
  - `testFunctionNamesUpright`: sin/cos/log/det/lim có `m:sty p`; `x`, `A` không có `m:rPr`; chữ "khi " giữ
    `m:nor`; `ital sin` không có sty; đọc lại vẫn ra `sin x + det A`.
  - `testTextArrowOnBaseline`: `pos=bot`, `vertJc=bot`, chr →, nhãn trên ở `groupChr/e`, nhãn dưới ở `limLow/lim`;
    đọc lại vẫn ra `{t} xrightarrow {x}`; overbrace (top/bot) và underbrace (bot/top) không đổi.
  - `testMatrixColumnAlignment`: aligned cho ra `mcJc` right,left, và sau khi đọc lại bố cục vẫn là right,left;
    cases cho ra left,left, đi khứ hồi vẫn left,left; ma trận căn giữa không có `m:mPr` và đọc lại vẫn là
    `matrix{1#2##3#4}`; cột có ô căn khác nhau không có `m:mPr`.
  - `testMatrixColumnsFromWord`: XML kiểu Word, có `m:baseJc` trước `m:mcs`, `m:count 2` và `m:count 0` (sai
    miền), ra được `alignl{a}#alignl{b}#alignr{c}#` và cột thứ tư vẫn căn giữa.
  - (bổ sung) `testFunctionSpace`:
    - có run U+2009 kèm sty p sau sin, sau cả `sSup` của cos², và sau det;
    - không có run nào trong `m:sSup/m:e` hay trong `m:func` của lim; tổng cộng đúng 3 run;
    - đọc lại không còn U+2009; run U+2009 của Word không có sty p thì được giữ.
  - (bổ sung) `testBracketPowerShape`: `( a + b )^{2}` trong ô aligned ra một `m:sSup` có `m:e/m:d` ( ) chứa 3
    run và sup 2; không có `m:sSup/m:e` rỗng.
  - (bổ sung) `testAlignedStack`:
    - hệ alignl cho ra `m:d/m:e/m:m`, 1 `mc` left, 2 hàng, không có `eqArr`, đọc lại thành
      `stack{alignl{x+y=3}#alignl{…`;
    - stack alignr khứ hồi đúng `stack{alignr{a}#alignr{b+c}}`;
    - `stack{a # b}`, stack có hàng căn khác nhau và `alignl a newline alignl b` vẫn là `eqArr`;
    - `matrix{a ## b}` vẫn là matrix.
  - (bổ sung) `testRtfMath`: `{\mr \msty0 sin}`, `{\mr \msty0 det}`, `{\mr x}`; mũi tên có `{\mvertJc bot}`,
    underbrace có `{\mvertJc top}`.
- Không build trên máy dev. Đã kiểm `g++ -fsyntax-only -std=c++20` cả 5 TU (tệp HST, ooxmlexport,
  ooxmlimport, rtfexport, test) trên header của cây 26.8 đã cấu hình, có thêm phần đè các header đã vá: sạch, kể cả khi
  bật `-Wall -Wextra -Wshadow`. Ca đối chứng âm (cố ý gài lỗi) thì báo lỗi đúng.
- Chuỗi bản vá: áp tuần tự `patch --fuzz=0` đủ 537 bản vá trên bản sao tối thiểu
  của cây gốc 26.8.3.1 (kèm translations/dictionaries/help từ tarball đã ký): OK ở cả ba commit; `apply-patches.sh --check` sạch ở add8c20f.

## Word 2021 thật (HST4)
- Cách chạy: COM, chỉ đọc, Word ẩn, không nhấp, không gõ phím giả.
- Phiên SSH (session 0) không mở được tài liệu nào, kể cả tệp đối chứng `tex-toggle.docx`. Vì vậy tôi chạy
  qua `remote.py ui`: tác vụ ẩn trong phiên console, có giữ `console-lock.txt` (khoảng 4 phút, đã gỡ).
- Phiên Word đầu tiên của tôi treo khi Quit (PID 4860, session 0, do tôi mở); tôi chỉ dừng đúng PID đó.
- Lần đầu: `omml-before-after.docx` (`mkdocx.py`, ảnh `word-before-after-130dpi.png`): cặp cũ/mới cho tên hàm,
  mũi tên, aligned, cases. Cả bốn đều đúng ở bản mới (số mũ tách xa ở 3a/3b là lỗi của mẫu, xem mục 7).
- (bổ sung) `probe2.docx`/`probe2.rtf` (`mkprobe2.py`) để chọn cách làm, kết quả ở `probe2-docx-140dpi.png` và
  `probe2-rtf-140dpi.png`:
  - U+2009 kèm sty p cho khoảng giống hệt `m:func` (1b so với 1c);
  - eqArr có `m:aln` không căn trái được, `m:m` một cột căn trái được;
  - RTF: `\msty0` hiện đứng, `\msty2` hiện nghiêng; `\mvertJc bot` đặt mũi tên trên đường chân chữ.
- (bổ sung) `after2.docx` (`mkafter2.py`): OMML viết đúng như mã bổ sung sinh ra cho các mẫu tex-toggle. Word
  mở được 7 OMath (`after2.docx.pdf`, `after2-140dpi.png`) và hiện đúng:
  - `sin² x + cos² x = 1`, `tan x = sin x/cos x`, `log₂ 8 + ln e³`, `cos 30°`, `det|…|`, `lim sin x/x`:
    tên hàm đứng, có khoảng như Word;
  - hoá: mũi tên trên đường chân chữ;
  - aligned: P căn phải, (a+b)² liền ngoặc;
  - cases và hệ: căn trái.
- Khoá console: hai lần, mỗi lần dưới 4 phút, đã gỡ. Không còn WINWORD; không đổi tỉ lệ màn hình; không dùng
  HST1/HST3.
- Ảnh trên gói build thật (Writer lưu .docx rồi Word mở): chờ gói của đợt build.

## Build (luật kiểm tra nhanh 07:30)
- Lần 1 **q261121-073100-c293** (9307395a): FAIL. Target test thiếu `use_custom_headers oox/generated`
  (`tokens.hxx`), đã sửa ở add8c20f. Lần 2 **q261121-075751-2197** (add8c20f): PASS sau 524 giây.
- Lần 3 (S0 đã duyệt) **q261121-083504-0fd0**, ref 659ea57e: **PASS**; `CppunitTest_starmath_qa_cppunit` biên dịch và chạy hết trong 306 giây (8 test mới cùng các test HST công thức).
- Chưa chạy red: theo luật mới, đợt build (batch-04) chạy red và bộ lớn.
  - Ở cây gốc, test mới fail vì không có `ommllayout.hxx`, nên chính bản vá này là red.
  - Bộ cần chạy thêm ở đợt: `CppunitTest_sw_ooxmlexport2` (các test khứ hồi công thức `testMath*`) và
    `CppunitTest_sw_ooxmlimport`.

## Giới hạn, việc sau
- Khoảng sau tên hàm là ký tự U+2009 thật trong .docx. Trình đọc khác Word sẽ thấy một khoảng mảnh, tức
  vẫn đúng nghĩa. HST đọc lại thì bỏ nó.
- Stack căn trái hiện ở Word dưới dạng ma trận một cột. Mở lại trong HST thì về đúng `stack`. Ngược lại, một
  `matrix` một cột căn trái/phải của HST cũng sẽ mở lại thành `stack`; hai dạng vẽ giống nhau.
- RTF chưa có khoảng sau tên hàm và căn cột: S0 chỉ yêu cầu lỗi 1 và 2 cho RTF.
- `func det` sau khi đi qua .docx thành định danh `det` (nghiêng trong HST). Lỗi này có từ trước và không đổi.

Status: DONE_WITH_CONCERNS
Summary: Mọi điểm đều đã có nguyên nhân trong mã và đã sửa trong cùng một bản vá:
- tên hàm đứng, kèm khoảng như `m:func` bằng U+2009 sty p (bị bỏ khi đọc lại, văn bản không đổi);
- mũi tên có chữ nằm trên đường chân chữ (vertJc bot);
- căn cột ma trận khi xuất và nhập (mcJc); stack căn trái/phải thành `m:m` một cột rồi đọc lại thành stack;
- RTF `\msty0` và `\mvertJc`;
- số mũ tách xa chỉ là lỗi của mẫu viết tay.
Có 8 test Cppunit; Word 2021 trên HST4 hiện đúng tất cả. Chuỗi 537 bản vá áp fuzz 0.
Concerns: bộ sw ooxmlexport/ooxmlimport còn chờ đợt build; ảnh trên gói thật chờ gói của đợt.
