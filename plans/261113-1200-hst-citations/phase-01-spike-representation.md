# Phase 01 — Spike: chứng minh cách lưu trích dẫn trong tài liệu (cổng quyết định)

Ước lượng: 4–6 h (agent) + 1 lần owner xem file mẫu trên Word/LibreOffice khác. Phụ thuộc: không. Chặn: phase 04, 05.

## Bối cảnh (đã kiểm trong mã nguồn 26.8.1.1, `/home/office/upstream/libreoffice`)

Hai cách lưu đã xét:

| | A. Trường thư mục gốc (`SwAuthorityField`, Chèn ▸ Mục thư mục) | B. Fieldmark `UNHANDLED` mang mã `ADDIN HST_CITATION {json}` (đề xuất) |
|---|---|---|
| Lưu .docx | `CITATION "<identifier>"` + kết quả (`sw/source/filter/ww8/ww8atr.cxx:3218-3229`); danh mục = trường `BIBLIOGRAPHY` (`ww8atr.cxx:2480-2482`); **không** ghi nguồn `customXml` `b:Sources` (grep `docxexport.cxx`: chỉ chép lại grab-bag `OOXCustomXml`, `docxexport.cxx:1908-1983`) | trường phức hợp `ADDIN …` giữ nguyên mã + kết quả (`wrtw8nds.cxx:2627-2640` đọc `ODF_CODE_PARAM`; test `sw/qa/extras/ooxmlexport/ooxmlfieldexport.cxx:670-675` khứ hồi `ADDIN EN.CITE.DATA`) |
| Mở lại .docx | `CITATION` → trường thư mục chỉ còn `Identifier` = cả câu lệnh và `Title` = chữ hiển thị (`sw/source/writerfilter/dmapper/DomainMapper_Impl.cxx:8779-8798`, `9002-9043`): **mất tác giả, năm, …** | trường lạ → fieldmark `ODF_UNHANDLED` + tham số mã (`DomainMapper_Impl.cxx:8850-8877`): **giữ nguyên JSON** |
| .odt | đầy đủ | `field:fieldmark-start` + `field:param` khi lưu ODF mở rộng (mặc định) (`xmloff/source/text/txtparae.cxx:2437-2462`) |
| Ứng dụng khác | Word thấy CITATION không nguồn | Word/Google Docs thấy đúng chữ đã định dạng; Word giữ trường ADDIN khi lưu lại (Zotero, EndNote dựa vào điều này) |
| Định dạng | công thức mục của chỉ mục thư mục, không xử lý được tên Việt, "và cộng sự", nhóm theo ngôn ngữ | HST tự định dạng, kết quả là HTML (in nghiêng, chỉ số trên) |
| Bảo vệ | sửa như trường | người dùng không gõ được vào giữa fieldmark `UNHANDLED` (`sw/source/core/crsr/pam.cxx:871-874`) |

Công cụ sẵn có cho B (không bị khóa theo LibreOfficeKit; khai báo `sw/sdi/swriter.sdi:8804-8852`, `sw/sdi/_textsh.sdi:1874-1904`):
- `.uno:TextFormField` (FieldType, FieldCommand, FieldResult = HTML, Wrapper = Footnote/Endnote) — `sw/source/uibase/shells/textfld.cxx:845-944`; một bước Undo.
- `.uno:TextFormFields` (FieldType, FieldCommandPrefix, Fields) cập nhật mọi fieldmark cùng tiền tố theo thứ tự tài liệu trong **một** Undo + một `StartAction` — `textfld.cxx:1020-1091`.
- `.uno:UpdateTextFormField` (fieldmark dưới con trỏ) — `textfld.cxx:1529-1595`; `.uno:DeleteTextFormFields`.
- Liệt kê nhanh: `getTextFields()` trả cả fieldmark (`sw/source/core/unocore/unofield.cxx:3068-3073`), theo thứ tự vị trí (`sw/source/core/doc/docbm.cxx:699`); `getBookmarks()` thì **không** (`unocoll.cxx:1546-1562`).
- Nguồn Word gốc khi mở .docx: `InteropGrabBag["OOXCustomXml"]` (`sw/source/writerfilter/filter/WriterFilter.cxx:244`).

## Mục tiêu spike

Chứng minh B bằng script Python-UNO chạy headless + một lần có giao diện (Xvfb `:99`), trên bản build HST hiện tại:

1. Chèn 3 trích dẫn (một trong bảng, một trong chú thích chân trang) và một danh mục nhiều đoạn bằng `.uno:TextFormField`; kết quả HTML `<i>`, `<sup>` hiển thị đúng; **phông/cỡ chữ kế thừa đoạn xung quanh** (rủi ro chính: `SwPam2Html::PasteHTMLToPaM` có thể áp phông mặc định HTML).
2. `.uno:TextFormFields` đổi số [1]→[2] cho tất cả, một bước Undo; đo thời gian với 300 trích dẫn + danh mục 150 mục trong tệp 200 trang.
3. Liệt kê bằng `getTextFields()`: lấy `FieldType`, `getParameters()["vnd.oasis.opendocument.field.code"]`, `getAnchor()`; xác định thứ tự cho trích dẫn trong chú thích/khung (theo vị trí neo).
4. Lưu .docx → mở lại (HST): mã JSON (có dấu tiếng Việt, ngoặc kép, >8 KB) còn nguyên; lưu .odt → mở lại; lưu .docx → mở bằng Word (owner, hoặc máy Windows CI có Word nếu có) → lưu → mở lại bằng HST.
5. Hành vi sửa: Backspace/Delete ngay sau trích dẫn, chọn qua trích dẫn rồi xóa, cắt–dán, sao chép–dán (mã trùng `citationID`), Undo/Redo, theo dõi thay đổi bật.
6. Phương án dự phòng khi (1) hỏng: sửa chữ bên trong fieldmark bằng UNO text cursor (bảo vệ ở `pam.cxx` chỉ áp cho con trỏ giao diện) với `UndoManager.enterUndoContext`.

## Tệp

- Tạo (tạm, không vào gói): `tests/runtime/spike-citation-fieldmarks.py` → khi xong đổi thành `tests/runtime/check-citations-roundtrip.py` (phase 07 sở hữu).
- Fixture: `tests/fixtures/citations/thesis-200-pages.docx` (sinh bằng script, không chép tài liệu thật của người dùng).
- Báo cáo kết quả: `plans/261113-1200-hst-citations/reports/spike-01-fieldmarks.md`.

## Tiêu chí qua cổng

- 1–5 đạt, hoặc 1 hỏng nhưng 6 đạt. Cập nhật 300 trích dẫn ≤ 2 s, quét ≤ 0,5 s (máy build Linux).
- Không đạt → dừng, chuyển phương án C (tham chiếu ẩn + bookmark tên `HST_CIT_<id>`, dữ liệu trong thuộc tính tài liệu chia khúc 255 ký tự như Zotero) và báo owner trước khi làm tiếp.

## Rủi ro

- HTML paste đổi định dạng đoạn (TB×Cao) → phương án 6.
- Fieldmark nhiều đoạn (danh mục) lỗi khi xuất .docx (TB×Cao) → danh mục dùng một fieldmark mỗi mục, hoặc danh mục là đoạn văn thường có bookmark bao quanh.
- Word cắt mã trường dài (Th×TB) → giới hạn mã 32 KB/trích dẫn; tách `itemData` lớn (abstract) ra khỏi bản nhúng.

## Rollback

Spike không sửa mã sản phẩm; xóa script là xong.

## Kết quả spike (13/11/2026) — CỔNG: QUA với phương án B + patch C++

Người làm: fullstack-developer, nhánh `feat/citations` (worktree `/home/wt-citations`). Báo cáo đầy đủ: [fullstack-developer-261113-1220-citations-phase01-spike.md](../reports/fullstack-developer-261113-1220-citations-phase01-spike.md).

Bản build: gốc `rc_1.0.2-batch4-d071caad9a` (chưa patch); `feat_citations-1c82d11d08` (patch 4 lỗi); `feat_citations-aaee69f4d8` (thêm sửa con trỏ ngay trước trường): **72/72 PASS** hai lần liên tiếp; phím thật trên Xvfb đạt.

Kiểm bằng `tests/runtime/check-citations-fieldmarks.py` (headless, bản build thật) + phím thật trên Xvfb (xdotool) + đọc .docx độc lập (thư viện chuẩn và python-docx):

| # | Kiểm | Bản gốc | Có patch | Bằng chứng |
|---|---|---|---|---|
| 1 | Chèn 5 trích dẫn (thân bài kiểu đoạn riêng, định dạng trực tiếp, bảng, chú thích) + danh mục 3 đoạn bằng `.uno:TextFormField`; `<i>`, `<sup>` đúng; phông/cỡ thừa hưởng chữ xung quanh; không thêm đoạn | PASS | PASS | `format-*`, `bibliography-paragraphs` |
| 1b | Dán HTML `<p>` đặt kiểu "Text body" cho đoạn danh mục → extension phải đặt lại kiểu; "Bibliography 1" xuất .docx thành "Thư tịch 1" → dùng kiểu "Bibliography" | lưu ý | lưu ý | phase 04 đã ghi |
| 2 | `.uno:TextFormFields` cập nhật mọi trích dẫn, một bước Undo; giữ phông | PASS | PASS | `update-applied`, `update-one-undo-step`, `update-keeps-font` |
| 2b | Undo của cập nhật trả lại **mã** (không chỉ chữ); `.uno:UpdateTextFormField` cũng vậy | **FAIL** | PASS | `update-undo-codes`, `single-update-undo-*` |
| 2c | Hiệu năng trong tiến trình, 204 trang/300 trích dẫn/150 mục: quét 0,17 s (≤0,5), cập nhật 300 trích dẫn 0,63 s (≤2), danh mục 0,10 s, không đổi gì 0,27 s (≤0,6) | PASS | PASS | `perf-*` (qua ống UNO ngoài tiến trình chậm ~10×) |
| 3 | Liệt kê `getTextFields()`: mã, kết quả, neo; thứ tự thô đặt chú thích/chú thích cuối/khung/đầu trang **trước** thân bài; thứ tự đọc tính từ neo của chú thích/khung/bảng | PASS | PASS | `order-*` (cả sau khi mở lại) |
| 4a | .docx → mở lại HST: mã 9,3 KB có dấu, ngoặc kép, `\`, `<&>` nguyên byte; kết quả, danh mục 3 đoạn, trường trong bảng/chú thích/chú thích cuối/khung/đầu trang | PASS | PASS | `reload-docx-*` |
| 4b | .odt → mở lại: trường trong **chú thích, chú thích cuối, khung bị xóa** | **FAIL** | PASS | `reload-odt-c5`, probe 5 vùng |
| 4c | Đọc .docx độc lập: `w:instrText` = mã, chữ hiển thị đúng, không lộ "ADDIN"; python-docx thấy đúng đoạn/kiểu/bảng/chú thích | PASS | PASS | `docx-xml-*` |
| 4d | Word mở → lưu → HST mở lại | chưa kiểm (cần owner/máy có Word) | | |
| 5a | Gõ/xóa bên trong kết quả, chọn vắt qua biên rồi xóa: bị chặn; cắt–dán giữ mã; sao chép–dán giữ mã (trùng `citationID`); chọn cả đoạn rồi xóa | PASS | PASS | `edit-*` |
| 5b | Xóa rồi Undo / chèn rồi Undo+Redo: trường trở lại **mất mã** | **FAIL** | PASS | `edit-delete-undo-keeps-code`, `edit-insert-redo-keeps-code` |
| 5c | Backspace ngay sau trích dẫn: **gỡ trường, để lại chữ thường** | **FAIL** | PASS (lần 1 chọn cả trường, lần 2 xóa, Ctrl+Z trả lại kèm mã; cả phím thật) | `edit-backspace-*`, Xvfb |
| 5d | Gõ/Enter/Delete ngay **trước** trích dẫn (cả đầu đoạn): bị chặn, hiện hộp "chỉ đọc" | **FAIL** | PASS (`aaee69f`: chữ gõ vào trước trường, Delete chọn trường) | `edit-type-before-outside`, `edit-delete-before-selects` |
| 5e | Theo dõi thay đổi: tắt ghi quanh cập nhật → 0 thay đổi được ghi (để bật: 10 thay đổi cho 5 trích dẫn) | PASS | PASS | `tracked-changes-*` |
| 6 | Phương án dự phòng (sửa chữ trong trường bằng con trỏ UNO) | không cần: (1) đạt | | |

Patch: `patches/libreoffice/hst-citation-fieldmarks.patch` (nối cuối `series`; sw: lịch sử Undo giữ tham số fieldmark, Undo cho đổi mã khi cập nhật, Backspace/Delete chọn trường UNHANDLED, con trỏ ngay trước trường được sửa; xmloff: nhập .odt kiểm vị trí thay vì so đối tượng). Test: `tests/unit/test_citation_fieldmarks_patch.py`, `tests/unit/test_citations_docx_fields.py`, `tests/runtime/check-citations-fieldmarks.py` (+ `citations_*.py`). Giao diện cho phase 04: mục "Giao diện UNO đã chứng minh ở phase 01" trong [phase-04](phase-04-document-fields-refresh.md).

Việc còn lại: owner mở `citations.docx` mẫu bằng Word → lưu → mở lại bằng HST (4d). Fixture 200 trang sinh trong script (không lưu tệp vào repo).
