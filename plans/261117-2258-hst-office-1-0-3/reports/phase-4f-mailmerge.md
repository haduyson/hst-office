# Phase 4f — Trộn thư tương thích Word (1.0.3)

- **Nhánh:** `feat/mailmerge-1.0.3` (worktree `/home/wt-103-mailmerge`, dựa trên `feat/lo-26.8.3.1`), HEAD **5771ef4e**, đã push.
- **core-bugs:** fadac1d3 (số trong ô Text giữ là chữ) đã cherry-pick thành 75011b15, không xung đột. Bản sửa lõi crash khi thoát 5d880fe8 nằm ở `fix/core-bugs-1.0.3`.
- **Bộ đệm:** `/data/hst-agents/mailmerge-103/`.

## Nguyên nhân gốc (tái hiện trên LO hệ thống, cùng mã writerfilter)
- **IF:** writerfilter không cho MERGEFIELD lồng trong IF (`IsFieldNestingAllowed`), nên trường trong bị bỏ và IF thành ConditionalText hỏng. Lưu .docx thì ghi `IF FORMULA Nam …`, nên Word cũng hỏng.
- **Switch:** `FIELD_MERGEFIELD` chỉ lấy tên trường. `\#` `\@` `\*` `\b` `\f` mất khi mở và không được ghi lại.
- **Nối nguồn:** import chỉ hiểu query do LO ghi. Export ghi tên nguồn nội bộ `HST_TronThu_…` mà Word không mở được. Không có cơ chế tự nối lại.
- **Trang trống:** mỗi người nhận đánh lại số trang từ 1 (Word cũng ghi `pgNumType start=1`). Writer coi số lẻ là trang phải nên chèn trang trống trước người 2 và 3 (`sw::IsRightPageByNumber`): 3 thư thành 5 trang, in 5 tờ.

## Sửa
**C++, 2 patch mới ở cuối series** (`--fuzz=0` sạch trên cây bung từ tarball cùng toàn bộ series):
- `hst-docx-word-mail-merge-fields.patch`:
  - Import: MERGEFIELD có switch, và IF có MERGEFIELD lồng, thành trường CSDL có tên cột là chính lệnh Word, ví dụ `IF { MERGEFIELD Giới_tính } = "Nam" "Ông" "Bà"`.
  - Export DOCX: ghi lại lệnh, trường lồng là `fldChar` thật. DOC/RTF ghi văn bản hiển thị.
  - `w:mailMerge` kiểu Word (quan hệ `mailMergeSource`, connectString OLE DB, query `` `Sheet$` `` hoặc CSV, `odso`, `doNotSuppressBlankLines`) khi grab bag có `HSTMailMergeSource`.
- `hst-mail-merge-result-no-blank-pages.patch`: tài liệu có thuộc tính người dùng `HSTMergeResult` thì trang đánh lại số giữ nguyên chỗ, như Word.
  - Kiểu trang chỉ-trái/chỉ-phải vẫn quyết định như upstream. Tài liệu khác không đổi.

**Python (extension HST)**, mở rộng lớp trộn thư sẵn có:
- **Tính trường theo luật Word** (`mail_merge_word_parse.py`, `mail_merge_word_fields.py`):
  - MERGEFIELD và IF với `=` `<>` `<` `<=` `>` `>=`. Số so như số, chữ so có phân biệt hoa thường; `*` và `?` là ký tự đại diện.
  - IF lồng, MERGEREC/MERGESEQ.
  - Tên kiểu Word `Họ_và_tên` khớp với tiêu đề `Họ và tên`.
- **Định dạng** (`mail_merge_word_numbers.py`, `mail_merge_word_pictures.py`): `\#`, `\@`, `\*` Upper/Lower/Caps/FirstCap/Arabic/roman/alphabetic, `\b`/`\f`.
- **Tìm và nối danh sách** (`mail_merge_word_source.py`, `…_link.py`, `…_job.py`, job OnLoad):
  - Đọc `w:mailMerge`, rồi tìm tệp theo thứ tự: đường dẫn ghi trong thư, đường dẫn tương đối, cùng tên cạnh văn bản.
  - Không thấy thì hỏi [Tìm tệp]/[Bỏ qua]. Đường dẫn mạng phải xác nhận trước.
  - Văn bản không bị đánh dấu đã sửa và không sinh bước Undo.
  - Với `w:doNotSuppressBlankLines` thì đặt `EmptyDbFieldHidesPara=false`.
- **Bản trộn** (`mail_merge_output.py`):
  - Đánh dấu `HSTMergeResult` trong meta.xml trước khi mở bản trộn.
  - `PrintEmptyPages=false` cho "ra văn bản" và "ra máy in".
  - Dispose engine `com.sun.star.text.MailMerge` ngay sau `execute`.
- **Sửa nhỏ:** `mail_merge_session/fields/table/context/texts/check.py`, `Jobs.xcu`, `hst_office_component.py`. Trợ giúp: mục 6 trong `help/tron-thu.html`.

### Thin-hook: số dòng
- **Hook trong tệp LibreOffice:**
  - Trường Word: `DomainMapper_Impl.cxx/.hxx` 22, `ww8atr.cxx` 9, `docxattributeoutput.cxx` 5, `docxexport.cxx` 3, 3 tệp `.mk` mỗi tệp 1 dòng.
  - Trang: `trvlfrm/flowfrm/pagechg/laycache.cxx` 11 dòng thêm và 4 dòng sửa; `Library_sw.mk` và `Module_sw.mk` mỗi tệp 1.
  - Tổng khoảng 60 dòng.
- **Tệp mới của HST (`LicenseRef-HST-Proprietary`):**
  - `writerfilter/hst/hstwordmergeimport` 98 dòng; `ww8/hst/hstwordmergeexport` 183.
  - `core/layout/hst/hstmergeresultlayout` 72.
  - Test: `hstmailmergeword.cxx` 253 và `hstmergeresultpages.cxx` 86, cùng 2 tệp `.mk` của chúng.
- **Python HST:** 7 module mới `mail_merge_word_*.py`, 889 dòng, cộng khoảng 90 dòng sửa.
- Patch cũ cần tách sau: không có.

## Quyết định của chủ dự án
1. **Ngày không có `\@`:** dd/MM/yyyy.
2. **`\#`:** đọc dấu `.`/`,` theo cách mẫu được viết.
3. **Dòng trống:** theo đúng Word (A).
   - Đính chính: khi thiếu `w:doNotSuppressBlankLines` (mặc định), Word **bỏ** đoạn chỉ gồm trường rỗng (ECMA-376 §17.14.12). Báo cáo trước của tôi nói ngược lại là sai.
4. **Trang trống:** A + B, chỉ cho bản trộn (23:30, 18/11).

## Kiểm thử
- **Python unit:**
  - `test_mail_merge_word_fields` 17 test, `…_word_source` 14, `test_mail_merge_output` 7. Các test này kiểm: dispose engine kể cả khi lỗi, không giữ tham chiếu, đánh dấu meta.xml mà mimetype vẫn đứng đầu.
  - Toàn bộ `tests/unit` đạt; `check-authored-lines` 0 lỗi.
- **CppunitTest mới:**
  - `sw_hst_mailmerge_word`: import, khứ hồi DOCX (trường lồng, `w:mailMerge`, rels, `doNotSuppressBlankLines` có/không), engine trộn cột lệnh Word.
  - `sw_hst_merge_result_pages`: có cờ 3 trang; không cờ 5 trang như upstream; kiểu trang chỉ-phải như upstream.
- **Runtime** `tests/runtime/check-mail-merge-word.py` (4 cách: xlsx, csv, và cả hai với `--keep-blank-lines`; `mail_merge_word_pages.py`):
  - Mở thư: tự nối danh sách, không đánh dấu đã sửa.
  - Trộn: 26/26 dòng như Word, dòng trống đúng theo thư.
  - Số trang 3: trên màn hình, PDF xuất và in ra tệp.
  - PDF: một tệp mỗi người. Lưu .docx đúng, mở lại đúng.

## Build
- **VM103 `q261118-121214-f6de`** (87d8bb5a, build đầy đủ): 8/8 PASS. Gồm `sw_hst_mailmerge_word`, `ooxmlfieldexport`, `mailmerge`, `mailmerge2`, `ooxmlimport`, `ooxmlimport2`, `writerfilter_dmapper`, `ww8export`.
- **VM103 `q261118-143701-50da`** (d07596de): 8/8 PASS.
- **VM103 `q261119-022240-e34d`** (be515ad1): 7/10 PASS.
  - Đạt: `core_layout`, `mailmerge`, `mailmerge2`, `odfexport`, `ooxmlexport`, `ooxmlimport`, `hst_mailmerge_word`.
  - `hst_merge_result_pages` lỗi do test mở tài liệu thứ hai khi chưa đóng tài liệu đầu. Đã sửa ở 5771ef4e; `q261119-035409-a779`: 2/2 PASS.
  - `layoutwriter` (crash ở TestTdf150606) và `layoutwriter2` (testTdf108021/125334/127304, đều là biểu đồ) **cũng lỗi y hệt trên `feat/lo-26.8.3.1`** (`q261119-025544-924b`, `q261119-044536-589e`), nên là lỗi có sẵn, không do nhánh này.
- **Lỗi đã sửa ở be515ad1:** patch trang ban đầu còn header git trần (`diff --git sw/… sw/…`), nên `patch -p1` đặt 2 tệp test ra ngoài `sw/` và mọi CppunitTest báo lỗi parse ở `q261118-234107-aa35`. Mã sản phẩm không bị ảnh hưởng. Slot nào đã build 9cb43166 có thể còn 2 tệp thừa ở gốc cây.
- **Gói:**
  - MSI `q261118-234108-3b23` (9cb43166).
  - .deb: GitHub run 44350079548 (9cb43166), success. Run 44260275265 (d07596de) cũ hơn; run 44258156281 đã huỷ.

## Xác minh trên máy thật
- **HST5 Windows 11 vi-VN**, MSI 3b23, khóa 00:19–00:30, đã xoá khóa và thư mục: **20/20 PASS cả 4 cách**.
  - 3 trang trên màn hình, PDF 3 trang, in qua "Microsoft Print to PDF" ra PDF 3 trang.
  - Bằng chứng: `hst5-evidence-9cb43166/`.
- **Linux**, .deb ký số của run 44350079548: **21/21 PASS cả 4 cách**, có thêm kiểm chữ PDF bằng pdftotext. Log: `linux-out/p-*.log`.
- **Luồng chọn danh sách tay** (thư không có `w:mailMerge`, chọn danh sách như lệnh Trộn thư rồi `Context.ready()`; `probe/manual.py`):
  - `MERGEFIELD Họ_và_tên` và `Lương \# "#,##0"` đều được điền ("Kính gửi: Nguyễn Văn An", "Lương: 15,000,000 đ").
  - 3 trang.
- **Trường «Họ_và_tên» không điền mà core-bugs thấy:** đó là `probe/base.py` (luồng API 1.0.2, `adopt` không có bảng) chạy trên bản build không có nhánh này. Việc khớp tên kiểu Word là tính năng của nhánh; cả hai nơi gọi `adopt` trong sản phẩm đều truyền bảng.
- **Crash `SwDoc::~SwDoc` khi thoát:** do engine giữ tài liệu rỗng nó tạo trong constructor (`unomailmerge.cxx:381`).
  - Chỉ xảy ra khi client chạy ngoài office qua cầu UNO (bộ kiểm, `base.py`): cầu giữ engine đến khi thoát. Dispose từ Python không đóng được tài liệu đó; bản sửa lõi 5d880fe8 xử lý.
  - Luồng sản phẩm thật chạy trong office (`probe/inproc.py` gọi `mmtest.py` qua ScriptProvider): 4 lần trộn liên tiếp (csv, csv-keep, xlsx, xlsx-keep) trong một phiên, mỗi lần 3 trang, **thoát exit 0, không crash**, có hay không có dispose.
  - Lỗi ở HST4 khi trộn lần thứ 3 cũng là luồng qua cầu nên cùng nguyên nhân.
- **Ghi nhận:** LO không gửi OnLoad cho tài liệu mở ẩn, nên bộ kiểm mở thư như người dùng mở.

## So sánh với Word thật (HST4, Word 16.0.15601, Office Professional Plus 2021)
- **Cách làm:**
  - Word chạy qua COM, cửa sổ ẩn, trong phiên console; script dừng nếu đã có Word chạy, và chỉ đóng PID Word nó mở.
  - Không đổi tùy chọn Word, normal.dotm hay thiết lập tin cậy.
  - HST: MSI 3b23 trên cùng máy. So từng đoạn văn.
- **Chặn bởi bảo mật** (đã báo, không vượt qua):
  - Tắt hộp thoại thì SQL security prompt bị coi là "không", nên Word mở thư **không có danh sách** và bỏ cả `doNotSuppressBlankLines`. Tôi gắn lại CSV bằng `OpenDataSource`; với thư keep thì đặt `SuppressBlankLines=False`, đúng giá trị thư ghi.
  - Với .xlsx, `OpenDataSource` treo sau một hộp thoại ẩn ở cả 3 lần thử. Tôi dừng Word của mình. **So sánh Excel với Word chưa làm được.**
- **Khóa bị phá:** agent benchmark phá khóa HST4 khoảng 00:44–00:47 và chạy Excel. Hai bản trộn CSV đã xong trước đó, nên kết quả không bị ảnh hưởng.

| Mục (thư CSV, 3 người) | Word 2021 | HST | Kết luận |
|---|---|---|---|
| Văn bản IF, `\*`, `\b`/`\f`, `#,##0(.00)`, MERGESEQ | — | giống Word | khớp |
| `\# "#,##0"` cho 0 | `   0` | trước 4 cách | **đã sửa** d1090493 |
| Đoạn "Chức vụ" rỗng: mặc định / `doNotSuppressBlankLines` | bỏ / giữ | bỏ / giữ | khớp |
| Số trang bản trộn | 3 | trước 5, nay 3 | **đã sửa** 9cb43166 |
| `\@` với ngày dạng chữ trong CSV `07/03/1985` | 03/07/1985 (đọc theo locale máy, tháng trước) | 07/03/1985 | theo quyết định 1/2 |
| `\# "#.##0"` | `15000000.  0` (máy en-US: `.` là dấu thập phân) | `15.000.000` | theo quyết định 2 |

## Follow-up
- **Ribbon:** không cần nút mới, vì job OnLoad tự nối danh sách.
- **So sánh xlsx với Word thật:** cần ai đó được phép trả lời SQL prompt hoặc hộp thoại chọn bảng (thiết lập tin cậy là việc của chủ dự án).
- **Tên tháng `MMMM` tiếng Việt:** chưa đối chiếu với Word vi-VN, vì HST4 dùng locale en-US.
- **Định dạng đậm/nghiêng trong nhánh IF:** không giữ, như ConditionalText trước đây.

Status: DONE_WITH_CONCERNS
Summary: Trộn thư tương thích Word đã xong và push (HEAD 5771ef4e).
- Tự nối danh sách Excel/CSV khi mở; switch Word; IF có MERGEFIELD lồng; dòng trống và số trang như Word.
- Đã so với Word 2021 thật; 20/20 trên HST5 và 21/21 trên .deb Linux; CppunitTest HST đạt.
Concerns/Blockers:
- So sánh xlsx với Word thật bị chặn bởi hộp thoại bảo mật/chọn bảng của Word.
- Crash khi thoát chỉ còn ở client ngoài office qua cầu UNO; cần bản sửa lõi 5d880fe8 của core-bugs.
- `layoutwriter`/`layoutwriter2` lỗi sẵn trên nhánh nền.
