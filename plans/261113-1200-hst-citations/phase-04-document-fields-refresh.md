# Phase 04 — Trích dẫn trong tài liệu: mã trường, quét, đánh số lại, danh mục

Ước lượng: 8–10 h (agent). Phụ thuộc: 01 (cổng), 02, 03. Chặn: 05, 07.

## Biểu diễn (theo kết quả phase 01, phương án B)

- **Trích dẫn** = fieldmark `vnd.oasis.opendocument.field.UNHANDLED`, mã
  `ADDIN HST_CITATION {"v":1,"citationID":"…","items":[{"id":"hst-…","locator":"314-315","label":"page","prefix":"","suffix":"","suppressAuthor":false,"itemData":{CSL-JSON}}]}`;
  kết quả = chữ đã định dạng (`[15, tr. 314–315]`, `(Nguyễn Văn An, 2010)`). Dạng JSON cố ý giống `CSL_CITATION` của Zotero để phase 08 đọc/ghi qua lại dễ.
- **Danh mục** = fieldmark `ADDIN HST_BIBLIOGRAPHY {"v":1}` bao các đoạn kiểu đoạn **"Bibliography"** (kiểu của tài liệu, HST tạo khi chưa có, cha "Standard"; thụt treo đặt theo kiểu trích dẫn). **Không** dùng "Bibliography 1" có sẵn: xuất .docx ghi nó bằng tên hiển thị theo ngôn ngữ giao diện ("Thư tịch 1") và mở lại thành một kiểu tự tạo khác; "Bibliography" là tên kiểu dựng sẵn của Word, được giữ nguyên khi xuất/nhập (spike phase 01). Tiêu đề "TÀI LIỆU THAM KHẢO" và tiêu đề nhóm ("Tiếng Việt", "Tiếng Anh") nằm trong trường, tùy chọn (cũng phải đặt lại kiểu đoạn sau khi dán, xem dưới).
- **Thiết lập của tài liệu** = thuộc tính tài liệu do người dùng định nghĩa `HSTCitationStyle` = `{"style":"vn-so","opts":{…}}` (<255 ký tự để Word không cắt khi lưu lại).
- **Bản sao thư viện nhúng** = `itemData` trong từng trích dẫn (cách Zotero làm; không dùng thuộc tính tài liệu vì giới hạn 255 ký tự). Giới hạn mã 32 KB/trích dẫn; bỏ `abstract`, `note` dài khi nhúng.
- **Dự phòng**: mọi ứng dụng khác thấy chữ kết quả đúng; nếu ai đó xóa mã (dán không định dạng, ứng dụng không giữ trường), tài liệu thành chữ thường — không hỏng, chỉ mất khả năng cập nhật.

## Giao diện UNO đã chứng minh ở phase 01 (bắt buộc theo đúng)

Bằng chứng: `tests/runtime/check-citations-fieldmarks.py` (+ `citations_fieldmark_uno.py`, dùng làm mẫu tham khảo, không đóng gói) và [báo cáo spike](../reports/fullstack-developer-261113-1220-citations-phase01-spike.md). Cần patch `hst-citation-fieldmarks.patch` (Undo/Redo giữ mã, Backspace chọn cả trường, .odt giữ trường trong chú thích/khung).

1. **Chèn**: `.uno:TextFormField` với `FieldType`=`vnd.oasis.opendocument.field.UNHANDLED`, `FieldCommand`=mã, `FieldResult`=HTML **chỉ thẻ nội dòng** (`<i>`, `<b>`, `<sup>`, `<sub>`); kiểu chú thích dùng thêm `Wrapper`=`Footnote`/`Endnote`. Đặt con trỏ xem (`ViewCursor.gotoRange`) trước khi gọi. Một bước Undo "Chèn trường biểu mẫu"; gộp với thao tác khác thì bọc `UndoManager.enterUndoContext("Chèn trích dẫn")`.
2. **Danh mục**: một fieldmark, `FieldResult` = `<p>…</p>` mỗi mục. Dán HTML đặt mọi `<p>` thành kiểu "Text body" → sau khi chèn/cập nhật, đặt `ParaStyleName` cho các đoạn trong `getAnchor()` (kiểu "Bibliography", tiêu đề nhóm dùng kiểu riêng), trong cùng ngữ cảnh Undo.
3. **Quét**: `doc.getTextFields()` → lọc `getImplementationName()=="SwXFieldmark"`, `getFieldType()==UNHANDLED`, `getParameters().getByName("vnd.oasis.opendocument.field.code")` bắt đầu bằng `ADDIN HST_`; kết quả = `getAnchor().getString()`. Thứ tự liệt kê là **thứ tự thô** (chú thích, chú thích cuối, khung, đầu/chân trang đứng **trước** thân bài).
4. **Thứ tự đọc** (để đánh số): vị trí trong thân bài của mỗi trường = chính nó nếu `getAnchor().getText()` là thân bài (hoặc trả `None`); nếu text đó hỗ trợ dịch vụ `com.sun.star.text.Footnote`/`Endnote`/`TextFrame` thì lấy `text.getAnchor()` (lặp khi lồng nhau); trong bảng thì `TextTable.getAnchor()`; đầu/chân trang → không có vị trí (đặt đầu, hoặc bỏ qua khi đánh số). So sánh bằng `doc.getText().compareRegionStarts(a, b)` (1 = a trước); cùng vị trí thì giữ thứ tự thô.
5. **Cập nhật hàng loạt**: `.uno:TextFormFields` với `FieldType`, `FieldCommandPrefix` (`"ADDIN HST_CITATION "` hoặc `"ADDIN HST_BIBLIOGRAPHY"`), `Fields` = `uno.Any("[][]com.sun.star.beans.PropertyValue", (({FieldCommand}, {FieldResult}), …))`. Danh sách phải theo **thứ tự thô** của bước 3 và có **đủ cả `FieldCommand` lẫn `FieldResult`** cho **mọi** trường khớp tiền tố: thiếu `FieldCommand` thì mã bị xóa; thiếu phần tử thì các trường sau không được cập nhật. Mỗi lệnh là một bước Undo; hai lệnh (trích dẫn + danh mục) bọc trong `enterUndoContext("Cập nhật trích dẫn")`. Sửa một trích dẫn tại con trỏ: `.uno:UpdateTextFormField` (cùng tham số, `Field` thay cho `Fields`).
6. **Theo dõi thay đổi**: đặt `doc.RecordChanges=False` quanh lệnh cập nhật rồi trả lại giá trị cũ (đã kiểm: 0 thay đổi được ghi; nếu để bật, mỗi lần cập nhật 5 trích dẫn sinh 10 thay đổi).
7. **Sao chép–dán** nhân đôi mã (cùng `citationID`) → bước làm sạch cấp ID mới. Cắt–dán giữ mã (kéo–thả chưa kiểm). Gõ/xóa bên trong kết quả bị chặn; chọn vắt qua biên trường rồi xóa bị chặn; Backspace sau/Delete trước trường chọn cả trường (patch), lần nhấn sau xóa, Undo trả lại cả mã.
8. **Định dạng**: kết quả thừa hưởng phông/cỡ của chữ trước nó (kiểu đoạn hoặc định dạng trực tiếp), kể cả sau cập nhật; không thêm đoạn mới khi HTML chỉ có thẻ nội dòng.
9. **Cỡ mã**: mã 9,3 KB (12,9 KB sau khi thoát XML) khứ hồi nguyên vẹn qua .docx và .odt; .docx ghi một `w:instrText` duy nhất.
10. **Hiệu năng** (trong tiến trình, 204 trang, 300 trích dẫn, danh mục 150 mục): quét 0,16 s, thứ tự đọc 0,10 s, cập nhật 300 trích dẫn 0,62 s, cập nhật danh mục 0,11 s. Qua ống UNO từ tiến trình khác chậm hơn ~10 lần (quét 2,1 s) → mọi thao tác hàng loạt phải chạy trong extension (trong tiến trình), không qua cầu nối ngoài.

## Đánh số lại và cập nhật

1. **Quét**: `getTextFields()` (gồm fieldmark, theo vị trí — `unofield.cxx:3068-3073`, `docbm.cxx:699`); lọc `FieldType` UNHANDLED + mã bắt đầu `ADDIN HST_`. Trích dẫn trong chú thích/khung/bảng: thứ tự theo vị trí neo trong thân văn bản (vùng chú thích nằm trước thân trong mảng nút, nên không dùng thứ tự thô cho chúng).
2. **Làm sạch**: `citationID` trùng (sao chép–dán) → cấp ID mới; cùng `id` nhưng `itemData` khác → bản sửa mới nhất (`custom.hst.modified`) thắng, mọi bản được đồng bộ.
3. **Đánh số**: `bibliography-order` (vn-so: số = vị trí trong danh mục đã xếp) hoặc `first-cite` (IEEE, Vancouver). Tính thuần Python (`citation_numbering.py`).
4. **Áp**: chỉ khi kết quả hoặc mã đổi. Một lệnh `.uno:TextFormFields` cho trích dẫn và một cho danh mục, trong một ngữ cảnh Undo "Cập nhật trích dẫn" (`textfld.cxx:1020-1091`); dùng phương án sửa trực tiếp của spike nếu HTML paste làm sai định dạng. Theo dõi thay đổi: tạm tắt ghi khi cập nhật chữ kết quả (nội dung sinh tự động), bật lại ngay sau; việc chèn trích dẫn của người dùng vẫn được ghi.
5. **Khi nào chạy**: sau mỗi lệnh trích dẫn của HST; nút "Cập nhật trích dẫn"; trước khi lưu (job `OnSave`/`OnSaveAs`, cạnh `PreviousVersionsJob` ở `extensions/hst-vietnamese-tools/Jobs.xcu:51-54`) — job thoát ngay nếu tài liệu không có `HSTCitationStyle` (chi phí O(1) cho mọi tài liệu khác). Không sửa tài liệu lúc mở. Không có bộ nghe gõ phím/sửa đổi chạy nền.
6. **Hiệu năng (200 trang, 300 trích dẫn, 150 mục)**: quét ≤ 0,5 s, cập nhật toàn bộ ≤ 2 s, không đổi gì ≤ 0,6 s; đo trong `tests/runtime/check-citations-roundtrip.py`.

## Tệp (tạo mới, thuộc phase này)

`extensions/hst-vietnamese-tools/python/hst_office/`
- `citation_codes.py` — mã hóa/giải mã mã trường (thuần), kiểm `v`, giới hạn cỡ, đọc thêm `ZOTERO_ITEM CSL_CITATION` / `CSL_CITATION` (dùng lại ở phase 08).
- `citation_numbering.py` — thuần: thứ tự → số, gộp dải, phân tích chữ gõ `[3`, `[3, tr. 15]`, `[3–5]`.
- `citation_document.py` — UNO: quét, vị trí neo, chèn fieldmark.
- `citation_refresh.py` — điều phối: quét → kế hoạch cập nhật → áp, Undo, theo dõi thay đổi, chỉ đọc.
- `citation_bibliography.py` — chèn/cập nhật danh mục, kiểu đoạn.
- `citation_settings.py` — đọc/ghi `HSTCitationStyle`.
- `citation_save_job.py` — job trước khi lưu.
- Sửa: `python/hst_office_component.py` (thêm dòng `("citation_save_job", "CitationSaveJob", "org.hst.office.vi.CitationSaveJob", JOB)` vào `SERVICES`, `:22-36`), `Jobs.xcu` (nút job + sự kiện `OnSave`, `OnSaveAs`).
- Test: `tests/unit/test_citation_codes.py`, `test_citation_numbering.py`, `test_citation_refresh_plan.py` (kế hoạch cập nhật với tài liệu giả lập thuần Python).

## Kiểm tra

- Unit như trên; runtime (phase 07) chèn → di chuyển đoạn → xóa → cập nhật → lưu .docx/.odt → mở lại → số và danh mục đúng.

## Rủi ro

| Rủi ro | K×T | Giảm thiểu |
|---|---|---|
| Người dùng cắt–dán làm số lệch tới lần cập nhật kế | Cao×Th | cập nhật trước khi lưu + nút; thanh trạng thái/hộp thoại báo "Số trích dẫn chưa cập nhật" khi phát hiện |
| Sửa tài liệu trong `OnSave` gây vòng lặp/đánh dấu sửa | TB×TB | job không chạy khi không đổi gì; không gọi `store()`; test lưu hai lần không sinh thay đổi (cũng giữ đúng hành vi "Phiên bản trước" không sinh bản trùng) |
| Tài liệu rất lớn làm treo giao diện | Th×Cao | đo ở spike; >1 000 trích dẫn thì chỉ cập nhật khi bấm nút, báo tiến độ |

## Rollback

Module mới + một dòng component + một job; revert commit. Tài liệu đã tạo vẫn đọc được (chữ kết quả), bản sau có lại tính năng thì cập nhật tiếp được.

## Kết quả thực hiện (13/11/2026) — XONG, nhánh `feat/citations`

Người làm: fullstack-developer (worktree `/home/wt-citations`, đã gộp `feat/citations-engine` @ 23a00d0). Báo cáo: [fullstack-developer-261113-1220-citations-phase01-spike.md](../reports/fullstack-developer-261113-1220-citations-phase01-spike.md) (phần "Phase 04–06").

Module (`extensions/hst-vietnamese-tools/python/hst_office/`): `citation_codes.py` (mã trường, đọc thêm mã Zotero/Mendeley, ≤32 KB), `citation_numbering.py` (`[3`, `[3, tr. 15]`, `[3–5]`, `[3, 7]`), `citation_refresh_plan.py` (thuần: cấp `citationID` mới cho bản sao, bản `itemData` mới nhất thắng, gọi `citation_engine.process(..., document_language=)`, cập nhật theo thứ tự thô), `citation_document.py` (quét, thứ tự đọc theo neo, chèn, ghi kế hoạch trong một Undo, tắt theo dõi thay đổi), `citation_doc_styles.py` (kiểu "Bibliography", "Bibliography Title", "Bibliography Group"), `citation_settings.py` (`HSTCitationStyle` ≤255 ký tự), `citation_refresh.py`, `citation_note_switch.py` (đổi kiểu chú thích ⇄ kiểu trong câu: chuyển trích dẫn vào/ra chú thích), `citation_save_job.py` (+ `hst_office_component.SERVICES`, `Jobs.xcu` OnSave/OnSaveAs).

Khác kế hoạch / quyết định đã áp: kiểu Việt Nam (vn-*, kể cả "kiểu của tôi" dựa trên chúng) luôn dùng thuật ngữ Việt; kiểu quốc tế theo ngôn ngữ của kiểu đoạn mặc định của tài liệu. Đoạn cuối của danh mục không đóng `</p>` (dán HTML có `</p>` cuối để lại một đoạn trống trong trường). Con trỏ ngay sau/trước một trích dẫn không tính là "trong" trích dẫn; chữ gõ `[3` chỉ đọc sau trích dẫn cuối cùng của đoạn. Không cập nhật lúc mở tài liệu (chỉ khi lệnh/nút/lưu). Thiếu kiểu riêng của người khác trên máy → giữ nguyên chữ, báo lỗi (lệnh) hoặc bỏ qua (lưu).

Kiểm tra: unit `test_citation_codes.py`, `test_citation_numbering.py`, `test_citation_refresh_plan.py`, `test_citation_form_settings.py` (toàn bộ `tests/unit` 1 543 test xanh); runtime `tests/runtime/check-citations-commands.py` 13/13 trên bản build `aaee69f` + gói extension mới (chèn, đánh số IEEE, danh mục và kiểu đoạn, `[2, tr. 7` + Chèn lại trong một Undo, sửa, cập nhật sau khi xóa, chicago-chu-thich ⇄ apa-7, job lưu chỉ ghi khi cũ, .docx giữ thiết lập và trích dẫn, nhập RIS).
