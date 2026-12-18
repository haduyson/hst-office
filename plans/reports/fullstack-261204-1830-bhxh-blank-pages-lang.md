# Mẫu BHXH: trang trắng và ngôn ngữ văn bản (1.0.5)

**Status: DONE_WITH_CONCERNS**

## Kết quả

- Nhánh `fix/bhxh-blank-pages-lang-1.0.5` @ `7a7ffb5b` (tách từ `origin/fix/bhxh-sheets-no-header-1.0.5` @ 7f481b80), đã đẩy. Chưa gộp rc, không đổi VERSION.
- **TK1-TS hết trang 2 trắng: từ 5 trang còn 4**, đúng như Word ghi trong `docProps/app.xml` của tệp gốc (`<Pages>4</Pages>`). Trang 1 và chữ các trang 3–5 cũ (nay là 2–4) giữ nguyên.
- **Cả 33 mẫu dùng tiếng Việt (vi-VN)** cho chữ Latinh, kể cả kiểu mặc định. Khi mở bằng UNO trên bản rc: kiểu mặc định là vi-VN, và mọi đoạn chữ hoặc ô có chữ đều là vi-VN. Trước sửa, TK1-TS có pt-BR, en-US, af-ZA, da-DK, nl-NL, en-GB, và ô của D02-LT là en-US.
- **Mẫu Sheets không bị quá trình nhập làm tệ hơn.** Render tệp xlsx/xls gốc bằng cùng bản rc ra đúng số trang và đúng các trang trắng như mẫu. Riêng B16-TS, mẫu ra 20 trang còn tệp gốc ra 39, vì tệp gốc in thêm các trang tính nháp đã ẩn. B02-TS, B09-TS và B01-TS để nguyên, lý do ở mục C.
- Kiểm tra đã chạy:
  - `python3 -m unittest tests.unit.test_templates tests.unit.test_templates_multipage`: 27 OK.
  - `generate-templates.py` rồi `check-templates.py --rebuild-check`: PASS, rebuild trùng từng byte.
  - Không có SHA mẫu nào commit ở nơi khác; `manifest.json` do bộ sinh tạo.

## Số trang trước/sau (xuất PDF bằng bản rc q261204-133110-e1ac, hồ sơ sạch)

"Trắng" là trang không có điểm ảnh tối (ảnh 30 dpi). "Không chữ" là trang `pdftotext` không lấy ra được chữ nào.

| Mẫu | Gốc (docx/xlsx) | Trước | Sau | Ghi chú |
|---|---|---|---|---|
| TK1-TS | 5, trang 2 trắng (Word: 4) | 5, trang 2 trắng | **4** | đã sửa |
| TK3-TS | 3 | 3 | 3 | bỏ 4 đoạn trống trước ngắt trang (vốn không tràn) |
| Mẫu số 1 | 2 (Word app.xml ghi 1, số cũ) | 2 | 2 | trang 2 là Hướng dẫn lập |
| Mẫu số 2 | 3 | 3 | 3 | |
| Mẫu số 3 | 3 | 3 | 3 | bỏ 1 đoạn trống trước ngắt trang |
| Mẫu số 4 | 2 | 2 | 2 | |
| Mẫu 01-ĐĐ | 2 | 2 | 2 | |
| C02-TS | 2 (Word app.xml ghi 1) | 2 | 2 | bỏ 1 đoạn trống; trang 2 là Hướng dẫn lập |
| C16-TS | 2 | 2 | 2 | |
| B01-TS | 52 | 52 | 52 | hợp lý, xem C |
| B02-TS | 24, không chữ 12/16/20/24 | 24 (như gốc) | 24 (như gốc) | để nguyên, xem C |
| B09-TS | 3, trang 3 trắng | 3, trang 3 trắng | 3, trang 3 trắng | để nguyên, xem C |
| B16-TS | 39 (in cả trang tính nháp ẩn) | 20 | 20 | |
| 20 mẫu Sheets còn lại | bằng mẫu | B03-BHYT 6, B03-TS 3, B04-TS 3, B05-TS 1, B06-TS 10, B10-TS 3, B15-UQ 3, C09-TS 1, C12-TS 2, C18-TS 1, C21-TS 4, C69-HD 20, C83-HD 20, D02-LT 1, D05-TS 1, D06-TS 2, D09-TS 1, D11-TS 10, D15-TS 1, D16-TS 1 | không đổi | không có trang trắng |

So trước/sau (cùng bản rc):
- Chữ trong PDF giống hệt ở cả 33 mẫu, kể cả chỗ xuống dòng.
- Có lệch điểm ảnh nhỏ ở vị trí dấu và khoảng cách chữ, vì bộ định hình chữ dùng ngôn ngữ vi. Không mẫu nào đổi dòng hay đổi trang.
- Ảnh thu nhỏ của 4 mẫu Văn bản được nhập lại giống hệt trước.

## A. Ngôn ngữ

Nguyên nhân:
- Writer: kiểu mặc định là en-US, do hồ sơ en-US của office lúc chuyển đổi. Các đoạn chữ mang ngôn ngữ gõ của người soạn: pt-BR (TK1-TS, Mẫu số 2, 3, 4, TK3-TS), af, da, nl, sv, fr, en-GB. Một số kiểu có `style:rfc-language-tag="x-none"` (không kiểm chính tả) ở C16-TS và TK3-TS.
- Sheets: ô mặc định là en-US. Có ô nl-NL và en-GB (D02-LT, D05-TS, D06-TS, C12-TS).

Cách sửa:
- `official.py` thêm `_vietnamese`. Mọi `style:text-properties` có đặt ngôn ngữ Tây được đặt lại `fo:language="vi" fo:country="VN"`, đồng thời bỏ `fo:script` và `style:rfc-language-tag`. Áp cho `styles.xml` và `content.xml` của cả Văn bản lẫn Bảng tính.
- Không đổi thuộc tính nào khác. Không đổi `number:language` của định dạng số, vì đó là định dạng chứ không phải ngôn ngữ chữ.
- Ngôn ngữ châu Á/CTL giữ nguyên (zh-CN/hi-IN mặc định; ja, ar, x-none trong vài kiểu). Chữ Việt là chữ Latinh nên chỉ dùng ngôn ngữ Tây; đổi châu Á/CTL không có tác dụng.
- `dc:language` trong meta vốn đã là vi-VN.
- Trình kiểm (`_check_vietnamese`) từ chối mẫu có ngôn ngữ Tây khác vi-VN, hoặc có kiểu mặc định (đoạn với Writer, ô với Sheets) không đặt vi.

## B. Trang trắng ở Văn bản

TK1-TS gốc:
- Sau bảng là một đoạn rỗng, rồi một đoạn chỉ chứa `<w:br w:type="page"/>`.
- `w:lastRenderedPageBreak` nằm ở "HƯỚNG DẪN LẬP" và Word ghi 4 trang. Nghĩa là trong Word, hai đoạn này vừa trang 1 và không có trang trắng. Đây **không phải thiết kế chủ ý**.
- HST xếp bảng cao hơn một chút, nên hai đoạn rỗng tràn thành trang 2. Render tệp docx gốc bằng HST cũng ra trang 2 trắng.

Cách sửa:
- `import-bhxh-forms.py` thêm `drop_blank_before_page_breaks`. Hàm này bỏ các đoạn rỗng liền trước một đoạn bắt đầu trang mới (`BreakType PAGE_BEFORE` hoặc đổi kiểu trang).
- "Đoạn rỗng" chỉ gồm phần chữ rỗng hoặc ngắt trang mềm: không có khung, dấu trang hay trường.
- Mỗi lần bỏ đều ghi vào `import-report.json`.
- Không đổi chữ nào. Ngắt trang vẫn giữ ở "HƯỚNG DẪN LẬP".
- Đã chạy lại bước nhập bằng bản rc. Bước nhập bỏ: TK1-TS 2 đoạn, TK3-TS 4, Mẫu số 3 là 1, C02-TS là 1. Chỉ TK1-TS từng tràn; ba mẫu kia giữ số trang và hình như cũ.
- Trình kiểm (`_check_no_blank_before_page_break`) từ chối mẫu Văn bản có đoạn rỗng liền trước ngắt trang.

Tránh thay đổi rác:
- Mỗi lần chạy, LibreOffice ghi `Rsid` ngẫu nhiên và đổi thứ tự master-page/font-face. Vì vậy chỉ 4 mẫu trên lấy từ lần nhập mới.
- 29 mẫu còn lại được `normalize` lại từ chính tệp đã commit. Đã kiểm: khác biệt duy nhất là ngôn ngữ; meta, settings và ảnh thu nhỏ giữ nguyên byte.

## C. Mẫu Sheets

- **B02-TS** (6 trang tính, A3 ngang, tỉ lệ 50 %, 61 cột):
  - Các trang 12/16/20/24 không trắng. Chúng in phần lưới viền của 1–2 cột cuối ở nửa dưới bảng.
  - Tính theo độ rộng cột trong xlsx: trang tính 3–6 rộng khoảng 829 mm, trong khi khổ in ở tỉ lệ 50 % chỉ chứa khoảng 820 mm. Nên Excel cũng tràn sang trang thứ hai theo chiều ngang.
  - Calc cố ý in trang có viền (`ScDocument::IsPrintEmpty`), và "Không in trang trống" (SkipEmptyPages) vốn đã bật mặc định. Đặt thêm cũng không bỏ được các trang này.
  - Đây là thiết lập in của BHXH, nên **để nguyên**.
- **B09-TS**, trang 3 trắng:
  - Trang tính B09b-TS rất sát khổ A4 ngang. Hàng 1–32 vừa trang; hàng 33–34 rỗng, hàng 35–45 có chữ nhưng **bị ẩn** (danh mục nhóm đối tượng do BHXH ẩn).
  - Calc coi trang đó "không trống" vì các hàng ẩn có chữ, nên in một trang trắng. Tệp xlsx gốc cũng vậy. SkipEmptyPages không giúp được.
  - Muốn bỏ thì phải đặt vùng in (A1:H32), hoặc sửa lõi (`IsPrintEmpty` bỏ qua hàng/cột ẩn). Việc này nằm ngoài phạm vi "không sửa dữ liệu", nên **để nguyên** và hỏi ở cuối.
- **B01-TS** 52 trang là **hợp lý, không phải lỗi**:
  - Có 3 trang tính dài 551, 725 và 725 hàng (hai trang sau ẩn 28 hàng), A4 dọc, tỉ lệ 90 %, mỗi trang lặp hàng tiêu đề.
  - B01a-TS rộng khoảng 235 mm ở 100 %, tức khoảng 211 mm ở 90 %, lớn hơn bề rộng in khoảng 199 mm. Vì vậy cột G ("Chuyển kỳ sau") in sang trang riêng. Excel cũng vậy theo cùng phép tính.
  - Tệp gốc render ra 52 trang, đúng như mẫu.

## Tệp thay đổi

- `scripts/templates/import-bhxh-forms.py`: bỏ đoạn rỗng trước ngắt trang.
- `scripts/templates/official.py`: `_vietnamese`, `_check_vietnamese`, `_check_no_blank_before_page_break`.
- `templates/bhxh/*.ot?`: 33 tệp.
- `tests/unit/test_templates.py`: thêm 3 test (ngôn ngữ vi ở mọi mẫu và từ chối khi bị sửa; TK1-TS không có đoạn rỗng trước "HƯỚNG DẪN LẬP" và từ chối khi chèn lại; logic bỏ đoạn của bước nhập bằng đối tượng giả). Bổ sung fixture ngôn ngữ cho test normalize.
- `docs/TEMPLATES.md`: mục Biểu mẫu BHXH.

Worktree `/home/wt/bhxh-blank-lang-105` đã xóa. Không còn soffice nào do tôi khởi chạy.

## Câu hỏi

1. B09-TS, trang 3 trắng (cả tệp gốc cũng vậy): có đặt vùng in A1:H32 cho trang tính B09b-TS không? Nếu đặt thì người dùng bỏ ẩn hàng 35–45 sẽ không in được các hàng đó. Hay sửa lõi `IsPrintEmpty` để bỏ qua nội dung hàng/cột ẩn, áp cho mọi bảng tính, cho 1.0.6?
2. B02-TS (lưới viền tràn sang trang thứ hai ở tỉ lệ 50 %) và B01a-TS (cột G sang trang riêng): giữ đúng thiết lập in của BHXH, hay đặt "Vừa 1 trang chiều ngang" cho mẫu? Cách sau đổi thiết lập in so với tệp ban hành.
