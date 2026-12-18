# Phase 02 — Mô hình dữ liệu, thư viện của người dùng, nhập RIS / BibTeX / CSL-JSON

Ước lượng: 6–8 h (agent). Phụ thuộc: không (Python thuần, chạy song song phase 01 và 03). Chặn: 04, 05.

## Quyết định

- **Mô hình = CSL-JSON** (biến chuẩn `type, title, author[], issued, container-title, volume, issue, page, publisher, publisher-place, DOI, ISBN, URL, accessed, language, note…`). Lý do: Zotero, Mendeley, doi.org, Crossref dùng cùng dạng, nên nhập/tra cứu/đọc trường của tài liệu khác không phải chuyển đổi; HST chỉ thêm `custom.hst` (ví dụ `nameStyle` cho từng tác giả, nhóm ngôn ngữ ghi đè).
- **Tên người**: `{"family","given"}` cho tác giả nước ngoài; tác giả Việt lưu `{"family":"Nguyễn","given":"Văn An","hst-vi":true}` và **luôn hiện đủ họ tên đúng thứ tự** "Nguyễn Văn An"; khóa sắp xếp dùng lại `vietnamese_text.name_sort_key` (`extensions/hst-vietnamese-tools/python/hst_office/vietnamese_text.py:66-80`: theo tên, rồi họ đệm, đúng bảng chữ cái a ă â … đ … ư, thanh điệu sau chữ). Tổ chức là `{"literal":"Bộ Giáo dục và Đào tạo"}` (xếp vần B). Ô nhập "Họ và tên" một dòng cho người Việt được tách bằng `vietnamese_text.split_name` (`:30-36`).
- **Sửa tên Việt khi nhập**: dữ liệu ngoài thường đảo họ/tên của người Việt (Crossref trả `family "Hòa", given "Quản Minh"`; VJOL ghi `"Ngọc Thương Lê Thị"`; nhan đề viết hoa toàn bộ — báo cáo nghiên cứu mục 5). Bước nhập đánh dấu tên có dấu tiếng Việt mà họ không nằm trong danh sách họ Việt phổ biến, đề xuất đảo lại, và đề xuất đổi nhan đề IN HOA thành chữ thường; người dùng xác nhận trong bảng xem trước.
- **Ngôn ngữ tài liệu** (`language`: vi, en, fr, ru, zh, …) quyết định nhóm trong danh mục kiểu Việt Nam; đoán sẵn từ chữ có dấu tiếng Việt trong nhan đề, người dùng sửa được.
- **Thư viện chung của người dùng**: `<hồ sơ người dùng>/hst-citations/library.json` (`{"schemaVersion":1,"items":[…]}`), ghi nguyên tử (tệp tạm + `os.replace`, như kho Phiên bản trước), giới hạn 20 000 mục / 20 MB, mở hỏng thì giữ bản `.bad` và báo, không ghi đè. Không gửi đi đâu.
- **Bản sao trong tài liệu**: mỗi trích dẫn mang `itemData` đầy đủ (phase 04), nên tài liệu gửi đi vẫn sửa được; thư viện chỉ là nơi chọn nhanh. Khi mở tài liệu có mục chưa có trong thư viện, hộp thoại Chèn liệt kê cả "Trong tài liệu này" và nút "Thêm vào thư viện của tôi".
- **Trùng lặp**: khóa = DOI chuẩn hóa → ISBN-13 → (nhan đề bỏ dấu + năm + họ tác giả đầu). Nhập trùng thì hỏi Gộp / Giữ cả hai.
- Nhập: RIS (`TY..ER`, cả xuất từ Google Scholar, Scopus, Web of Science, VJOL), BibTeX/BibLaTeX (`@article{…}`, giải mã `{\'e}`/LaTeX cơ bản, `and`), CSL-JSON (mảng hoặc đối tượng). Mã hóa: UTF-8 (có/không BOM), UTF-16 có BOM; byte lỗi → báo dòng lỗi, không thay thế âm thầm (như Nhập CSV). Giới hạn 10 MB/tệp.
- Không vendor thư viện ngoài (rispy, bibtexparser, citeproc-py): mọi tệp `.py` trong gói phải có `SPDX-License-Identifier: AGPL-3.0-only` và ≤199 dòng (`scripts/extension_content.py:39`, `:136-139`), và citeproc-py cần `lxml` (C) mà Python đi kèm không có.

## Tệp (tạo mới, thuộc riêng phase này)

`extensions/hst-vietnamese-tools/python/hst_office/`
- `citation_model.py` — kiểu tài liệu HST hỗ trợ (sách, chương sách, bài tạp chí, bài hội thảo, luận văn/luận án, báo cáo, văn bản pháp luật, trang web, bài báo), chuẩn hóa/kiểm tra mục CSL-JSON, ngày `issued`, `id` ổn định (`hst-<uuid4>`).
- `citation_names.py` — tách/ghép tên Việt và nước ngoài, chữ viết tắt (J. A.), khóa sắp xếp (dùng `vietnamese_text`).
- `citation_language.py` — đoán ngôn ngữ, thứ tự nhóm (Việt trước, rồi theo tên ngôn ngữ).
- `citation_library.py` — đọc/ghi/gộp/tìm (không dấu, không phân biệt hoa thường), khóa trùng.
- `citation_import_ris.py`, `citation_import_bibtex.py`, `citation_import_csl.py` — trả `(items, warnings)`; không UNO.
- `tests/unit/test_citation_model.py`, `test_citation_names.py`, `test_citation_library.py`, `test_citation_import.py`; fixtures `tests/fixtures/citations/{scholar.ris,scopus.ris,wos.ris,vjol.ris,sample.bib,zotero.json}` (tự soạn, không chép dữ liệu có bản quyền ngoài metadata thư mục).

## Các bước

1. Viết bảng ánh xạ RIS tag → CSL (TY JOUR→article-journal, BOOK→book, CHAP, CONF→paper-conference, THES→thesis, RPRT→report, ELEC/WEB→webpage, STAT/BILL→legislation; AU/A1, PY/Y1/DA, TI/T1, JO/T2/JF, VL, IS, SP/EP, PB, CY, DO, SN, UR, LA, AB bỏ khi nhúng).
2. BibTeX: bộ phân tích tay (ngoặc lồng, chuỗi `@string`, nối `#`), `author = "Nguyễn Văn An and Smith, John"` → nhận dạng tên Việt khi có dấu tiếng Việt hoặc họ trong danh sách họ phổ biến.
3. Thư viện: API `load(path) / save / add(items) → (added, duplicates) / search(text) / get(id)`.
4. Unit test: tên Việt sắp đúng (An < Ân < Bình < Đào), tổ chức, tên một chữ, "Nguyễn Thị Minh Khai" → tên "Khai"; RIS nhiều bản ghi, trường lặp; BibTeX LaTeX escapes; tệp hỏng → cảnh báo có số dòng.

## Kiểm tra

- `python3 -m unittest discover -s tests/unit -p 'test_citation_*.py'`
- `python3 scripts/build-extensions.py --output dist/extensions --verify-reproducible && python3 scripts/check-extensions.py --directory dist/extensions` (≤199 dòng, SPDX, không import mạng).

## Rủi ro

- Nhận nhầm tên Việt/nước ngoài (TB×TB) → luôn cho người dùng đổi kiểu tên từng tác giả trong ô nhập; ưu tiên cờ đã lưu hơn đoán.
- Tệp RIS biến thể (EndNote, Mendeley) (Cao×Th) → fixture từ nhiều nguồn, mục không hiểu thì giữ vào `note` và cảnh báo.

## Rollback

Chỉ thêm module mới; gỡ bằng revert commit, không ảnh hưởng lệnh khác.

## Kết quả thực hiện (13/11/2026) — XONG, nhánh `feat/citations-engine`

Người làm: fullstack-developer (worktree `/home/wt-citations-engine`). Báo cáo: [fullstack-developer-261113-1220-citations-engine.md](../reports/fullstack-developer-261113-1220-citations-engine.md). Theo quyết định owner 13/11/2026 12:20 (toàn bộ phạm vi vào 1.0.2), phase này làm luôn phần nhập/xuất của 8C (EndNote XML, PubMed .nbib, EndNote .enw, xuất RIS/BibTeX/CSL-JSON) và "dán dòng TLTK → tách trường" của 1.1.

Khác với kế hoạch: module phẳng `hst_office/citation_*.py` (giống `nd30_*`, `banner_*`; `banner_fetch._run` chỉ chạy helper cùng thư mục); BibTeX tách `citation_bibtex_parse.py` + `citation_bibtex_latex.py`; thêm `citation_dates.py`, `citation_dedupe.py`, `citation_store.py`, `citation_text_io.py`, `citation_vn_fix.py`.

### API công khai (cho phase 04/05) — Python thuần, không UNO

| Module | Hàm/lớp | Ghi chú |
|---|---|---|
| `citation_model` | `normalize_item(raw) -> (item, warnings)`; `normalize_name`; `new_id()`; `touch(item)`; `modified(item)`; `for_embedding(item)`; `year(item)`; `TYPE_LABELS`, `CSL_TYPES`, `NAME_VARS`, `DATE_VARS`, `TEXT_VARS` | Cửa kiểm duy nhất; `ValueError` khi không phải object. `for_embedding` bỏ abstract/keyword/note dài (dùng khi ghi `itemData`). `custom.hst.modified` cho luật "bản sửa mới nhất thắng". |
| `citation_names` | `parse_name(text, organization=None)`; `full_name(name)`; `is_vietnamese(name)`; `is_organization(text)`; `initials(...)`; `name_sort_key(name, vi_order)`; `collation_key(text)` | Tên Việt `{"family","given","hst-vi":true}`, luôn hiện "Nguyễn Văn An". Ô "Họ và tên" một dòng: `parse_name`. |
| `citation_language` | `group_of(item)`, `guess(item)`, `normalize(code)`, `heading(code, lang)`, `group_rank` | Nhóm: vi, en, fr, de, ru, zh, ja, rồi theo tên. |
| `citation_library` | `library_path(user_dir)`; `Library.load(path)` → `LibraryDamaged(bad_path)` / đọc-chỉ khi schema mới hơn; `.add(items) -> (added_ids, [(item, existing_id)])`; `.merge(existing_id, item)` ("Gộp"); `.keep_both(item)` ("Giữ cả hai"); `.update`, `.remove`, `.get`, `.search(text, limit)`, `.save()`, `.items`, `.warnings` | `user_dir` = thư mục `$(user)` đã expand. Ghi nguyên tử, ≤20 000 mục/20 MB, bản hỏng chép ra `.bad`, `.bad-2`… (không ghi đè). |
| `citation_dedupe` | `clean_doi`, `normalize_doi`, `isbn13`, `isbns`, `keys(item)`, `Index` | Khóa: DOI → ISBN-13 → nhan đề bỏ dấu + năm + họ. |
| `citation_import` | `import_file(path)`, `import_bytes(data, filename)`, `import_text(text, filename, fmt)`, `detect`, `FILTER` (bộ lọc hộp thoại mở tệp) | Trả `ImportResult(items, warnings, format, suggestions)`; lỗi cả tệp → `citation_text_io.ImportFailure(message, line)`. Định dạng: `ris`, `bibtex`, `csl-json`, `endnote-xml`, `nbib`, `enw`. |
| `citation_vn_fix` | `suggest(items) -> [{"item","field","index","kind","old","new","message"}]`; `apply(items, accepted)` | Bước "sửa tên Việt": `name-order`, `mark-vi`, `sentence-case`, `language`; người dùng chọn trong bảng xem trước. |
| `citation_export` | `export(items, fmt, portable=False)`, `to_ris`, `to_bibtex`, `to_csl_json`, `FORMATS` | `portable=True` bỏ `hst-vi`/`custom.hst`. |
| `citation_paste_parse` | `parse_reference(text) -> (item, {"confidence","found","warnings"})`; `parse_many(text)` | Offline, theo mẫu VN/APA/Harvard/IEEE/Vancouver; người dùng kiểm lại trong ô nhập. |

### Kiểm tra

`PYTHONPATH=tests/unit python3 -m unittest discover -s tests/unit -p 'test_citation_*.py'` (model, names, library, import, export, vn_fix, paste_parse); fixtures `tests/fixtures/citations/{scholar,scopus,wos,vjol}.ris, sample.bib, zotero.json, endnote.xml, pubmed.nbib, scholar.enw, samples.json` (dữ liệu thư mục công khai + tên giả định).
