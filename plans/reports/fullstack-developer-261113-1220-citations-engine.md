# Phase Implementation Report — bộ máy trích dẫn (phase 02 + 03, cộng phần bộ máy của 8A/8C/8D/1.1)

## Executed Phase
- Phase: phase-02-data-model-library-import, phase-03-formatting-engine-styles (+ phần Python thuần của phase 08 theo quyết định owner 13/11/2026 12:20: toàn bộ phạm vi vào 1.0.2)
- Plan: /home/office/plans/261113-1200-hst-citations/
- Branch: `feat/citations-engine` (từ `origin/rc/1.0.2-batch4`), worktree `/home/wt-citations-engine`, commit `77d3825`, đã push. Không dispatch CI, không đụng main, không sửa tệp của phase 01 (`feat/citations`).
- Status: completed (bộ máy). Giao diện/UNO thuộc phase 04–07.

## Kết quả chính
- 48 module `hst_office/citation_*.py` (5 108 dòng, mỗi tệp ≤ 194 dòng, SPDX AGPL, không thư viện ngoài, không UNO). 12 kiểu trích dẫn JSON tự soạn trong `data/citation/styles/` + README. 93 unit test mới (+ 21 tệp golden). Toàn bộ `tests/unit` (1 495 test) xanh; `check-authored-lines` 0 lỗi; build `--verify-reproducible` + `check-extensions.py` (cả `--self-test`) PASS.
- API công khai đã ghi vào [phase-02](../261113-1200-hst-citations/phase-02-data-model-library-import.md) và [phase-03](../261113-1200-hst-citations/phase-03-formatting-engine-styles.md) (mục "Kết quả thực hiện"); bảng phần đã làm/còn lại của 1.0.3/1.1 trong [phase-08](../261113-1200-hst-citations/phase-08-later-1-0-3-and-1-1.md).

## Modules
| Nhóm | Tệp |
|---|---|
| Mô hình | `citation_model` (CSL-JSON, kiểm duy nhất), `citation_dates`, `citation_names` (tên Việt, viết tắt, khóa xếp dùng `vietnamese_text`), `citation_language` (nhóm ngôn ngữ), `citation_dedupe` |
| Thư viện | `citation_library` (`<user>/hst-citations/library.json`, ghi nguyên tử, `.bad`, 20 000 mục/20 MB, trùng → Gộp/Giữ cả hai, tìm không dấu), `citation_store` |
| Nhập/xuất | `citation_import` (+ `_ris`, `_bibtex`, `_csl`, `_endnote`, `_tagged` .nbib/.enw, `_common`), `citation_bibtex_parse`, `citation_bibtex_latex`, `citation_ris_map`, `citation_text_io` (UTF-8/UTF-16 BOM, lỗi kèm số dòng, 10 MB), `citation_vn_fix` ("sửa tên Việt"), `citation_export` (+ `_bibtex`), `citation_paste_parse` (+ `_authors`, `_fields`) |
| Định dạng | `citation_engine` (cửa vào cho phase 04), `citation_style` (kiểu gói, kiểu của tôi, `.csl`), `citation_style_options` (50 tùy chọn), `citation_style_check` (lược đồ, lỗi nêu tệp + khóa), `citation_render` (+ `_context`, `_variables`, `_names`, `_dates`, `_fields`), `citation_cite`, `citation_bib_order`, `citation_notes`, `citation_terms`, `citation_runs` (runs/HTML) |
| CSL người dùng | `citation_csl_parse`, `_terms`, `_names`, `_eval`, `_style` |
| Tra cứu | `citation_lookup_ids`, `citation_lookup` (chỉ khi gọi), `citation_lookup_convert`, `citation_lookup_http` (tiến trình riêng) |

Sửa ngoài module: `scripts/build-extensions.py` (chép kiểu vào `data/citation-styles/`), `scripts/extension_content.py` (`check_citation_styles`; helper tra cứu vào nhóm HTTPS; máy chủ tra cứu chỉ hợp lệ trong `citation_lookup*.py`, `doi.org` trong `citation_*`, `purl.org` trong `citation_csl_parse.py`), `scripts/check-extensions.py` (gọi kiểm kiểu).

## API (tóm tắt — chi tiết ở phase-02/03)
```python
style = citation_style.load_style(id, options=doc_opts, preset=None, user_dir=None)
result = citation_engine.process(style, items_by_id, clusters, uncited_ids=())
# result: citations[i]{citationID, runs, text, html, note}, bibliography{title, numbered, hangingIndent,
#         groups[{language, heading, entries[{id, number, label, runs, text, html}]}]}, numbers, missing, warnings
citation_engine.preview(style, item, locator)          # hộp thoại
citation_import.import_file(path) -> ImportResult(items, warnings, format, suggestions)
citation_vn_fix.apply(items, accepted_suggestions)
citation_library.Library.load(library_path(user_dir)); .add/.merge/.keep_both/.search/.save
citation_export.export(items, "ris"|"bibtex"|"csl-json")
citation_paste_parse.parse_reference(line) -> (item, info)
citation_lookup.lookup(text, LookupConfig(enabled, contact, version, proxy), citation_lookup.http_transport())
citation_lookup.lookup_reference(line, config, transport) -> [(item, score)]
citation_csl_style.install(user_dir, csl_bytes) -> (style_id, warnings)
```
Kiểu chú thích: mỗi trường nằm trong chú thích cuối trang riêng (`Wrapper=Footnote`, phase 01 đã chứng minh); `note=True`, kết quả = cả nội dung chú thích; bộ máy tự tính lần đầu/lần sau/ibid theo thứ tự `clusters`.

## Kiểu và mẫu (trích từ golden; `*…*` = nghiêng, `^…^` = số mũ)
| Kiểu | Trích dẫn | Mục danh mục |
|---|---|---|
| `vn-so` | `[1, 3, 7, 12]`, `[3, tr. 15]`, `[7–11]` | Nguyễn Thị Minh Khai, Hoàng Văn Đào, Vũ Thị Hà (2021), “Ảnh hưởng của biến đổi khí hậu đến năng suất lúa”, *Tạp chí Khoa học Nông nghiệp*, 19 (4), tr. 512–520. — nhóm “Tiếng Việt” trước, Việt xếp theo tên; nước ngoài `LeCun Y., Bengio Y., Hinton G. (2015), …, pp. 436–444.` |
| `vn-tac-gia-nam` (mặc định theo owner: chia nhóm, Việt theo tên) | `(Nguyễn Văn An, 2010)`, `(Romer & cộng sự, 2006)`, `(Trần Văn Bình, 2010b, tr. 15)`, `Nguyễn Văn An (2010)` | Nguyễn Thị Minh Khai, Hoàng Văn Đào & Vũ Thị Hà (2021), ‘Ảnh hưởng …’, *Tạp chí Khoa học Nông nghiệp*, 19 (4), 512–520. |
| `apa-7` | `(LeCun et al., 2015; Smith, 2019, 2020)` | LeCun, Y., Bengio, Y., & Hinton, G. (2015). Deep learning. *Nature*, *521*(7553), 436–444. https://doi.org/10.1038/nature14539 |
| `ieee` | `[1], [3], [4]`, `[11]–[14]` | Y. LeCun, Y. Bengio, and G. Hinton, “Deep learning,” *Nature*, vol. 521, no. 7553, pp. 436–444, May 2015, doi: 10.1038/nature14539. |
| `vancouver` | `[1, 3, 4, 12]` | LeCun Y, Bengio Y, Hinton G. Deep learning. Nature. 2015;521(7553):436-44. doi:10.1038/nature14539 |
| `ama-11` | `^1,3,4,12^`, `^1-3^` | LeCun Y, Bengio Y, Hinton G. Deep learning. *Nature*. 2015;521(7553):436-444. doi:10.1038/nature14539 |
| `harvard` | `(LeCun, Bengio and Hinton, 2015)` | LeCun, Y., Bengio, Y. and Hinton, G. (2015) ‘Deep learning’, *Nature*, 521(7553), pp. 436–444. Available at: https://doi.org/10.1038/nature14539. |
| `chicago-tac-gia-nam` | `(Trần Văn Bình 2010b, 15)` | LeCun, Yann, Yoshua Bengio, and Geoffrey Hinton. 2015. “Deep Learning.” *Nature* 521 (7553): 436–444. https://doi.org/10.1038/nature14539. |
| `chicago-chu-thich` | lần đầu: Yann LeCun et al., “Deep Learning,” *Nature* 521, no. 7553 (2015): 436–444, https://doi.org/… ; lần sau: LeCun et al., “Deep Learning,” 437–438. ; mẫu VN: Trần Văn Bình, Sđd, tr. 15. / Tlđd, tr. 16. | LeCun, Yann, Yoshua Bengio, and Geoffrey Hinton. “Deep Learning.” *Nature* 521, no. 7553 (2015): 436–444. … |
| `mla-9` | `(LeCun et al. 437–438)`, `(Trần Văn Bình, *Kinh tế học vĩ mô* 15)` | LeCun, Yann, et al. “Deep Learning.” *Nature*, vol. 521, no. 7553, 2015, pp. 436–444. https://doi.org/10.1038/nature14539. (tác giả lặp: `---.`) |
| `iso-690-so` / `iso-690-tac-gia-nam` | `[1, tr. 15]` / `(Trần Văn Bình 2010b, tr. 15)` | NGUYỄN Thị Minh Khai, HOÀNG Văn Đào và VŨ Thị Hà. Ảnh hưởng …. *Tạp chí Khoa học Nông nghiệp*. 2021, tập 19, số 4, tr. 512–520. |

Mẫu có tên (presets): `vn-so` — `tung-ngoac` `[19], [25], [41]` (HVTC), `thu-tu-trich` (Hồng Đức: theo thứ tự trích, không nhóm, `[15, 314–315]`, >3 tác giả → 3 + "và cộng sự"), `khong-nhom`; `vn-tac-gia-nam` — `mot-danh-muc-theo-ho` (NEU/UEL), `et-al`; `apa-7` — `dao-ten-viet` (Cần Thơ: `Hoàng, N. T.`, `(Hoàng, 2016)`, "và ctv."); `ieee` — `ten-viet-bo-dau` (ĐH KHTN: `P. Huynh`); `chicago-chu-thich` — `chu-thich-viet-nam` (Sđd, Tlđd, tr.). Mọi tùy chọn còn lại chỉnh được từng cái và lưu thành "Kiểu của tôi".

## Tests Status
- Unit: 93 test citation (model, names, runs, library/dedupe, import 6 định dạng, export khứ hồi 3 định dạng, vn_fix, style/schema/presets/kiểu của tôi, bib_order, cite, engine, render_vn, golden 21 ca, paste_parse, csl, lookup với câu trả lời đã ghi, package) — OK. Toàn bộ `tests/unit`: 1 495 OK (10 skip có sẵn).
- Golden: `tests/fixtures/citations/golden/*.txt` trên 21 tài liệu mẫu công khai/giả định (1, 2, 3, 8 tác giả; tổ chức; không năm; sách dịch; luận án; văn bản pháp luật; web có ngày truy cập; Nga, Trung). Đã đọc lại từng dòng; owner/giảng viên cần duyệt `vn-so`, `vn-tac-gia-nam`.
- Hiệu năng: 1 000 mục + 1 000 trích dẫn ≈ 0,36 s (mục tiêu 0,3 s cho riêng 1 000 mục danh mục — đạt xấp xỉ); test giữ ngưỡng mềm 3 s.
- Tra cứu: câu trả lời thật ghi ngày 13/11/2026 (doi.org, Crossref, NCBI, arXiv, Open Library, Crossref query), đã cắt bớt; bản ghi Crossref tiếng Việt thay tên tác giả/nhan đề bằng dữ liệu giả định giữ nguyên hình dạng sai họ/tên và IN HOA. Đã thử một lần gọi thật qua `http_transport` (DOI) — chạy.
- Paste-parse (dòng do chính kiểu in ra, đọc lại): vn-so 21/21, vn-tac-gia-nam 21/21, APA 21/21, Harvard 21/21, Vancouver 19/21, AMA 20/21, IEEE 15/21, Chicago/MLA/ISO thấp hơn (10–13/21).

## Bản nháp mục `docs/PRIVACY.md` (cho owner duyệt — CHƯA ghi vào docs)

> - **Tra cứu tài liệu tham khảo trực tuyến chỉ khi bạn bấm (từ bản 1.0.2).** Trong hộp thoại thêm nguồn trích dẫn của HST Writer, nút **Tra cứu** tìm thông tin của một bài báo, sách hay bản thảo theo mã bạn gõ; nút **Tìm theo dòng đã dán** tìm một dòng tài liệu tham khảo bạn dán vào. Không bấm thì không có yêu cầu mạng nào; trình quản lý trích dẫn, thư viện tài liệu tham khảo, việc định dạng và cập nhật số trích dẫn đều chạy offline.
>   - **Gửi gì, tới đâu:** chỉ mã bạn gõ, qua HTTPS: mã DOI tới `doi.org` (dịch vụ có thể chuyển tiếp tới Crossref `api.crossref.org`/`data.crossref.org` hoặc DataCite `api.datacite.org`/`data.datacite.org`; không tìm thấy thì hỏi thẳng Crossref), mã PubMed (PMID) tới NCBI `eutils.ncbi.nlm.nih.gov`, mã arXiv tới `export.arxiv.org`, ISBN tới Open Library `openlibrary.org`. Với **Tìm theo dòng đã dán**, chính dòng chữ đó (tối đa 500 ký tự) được gửi tới Crossref `api.crossref.org`. Yêu cầu mang User-Agent `HSTOffice/<phiên bản>` và tên công cụ `HSTOffice` (NCBI); mặc định không kèm địa chỉ thư nào (quyết định chủ dự án 13/11/2026 16:42). Chỉ khi quản trị viên tự đặt, địa chỉ liên hệ của tổ chức mới được gửi trong tham số `mailto` (Crossref) và `email` (NCBI). Đó không bao giờ là địa chỉ thư của bạn. Không gửi tên bạn, tài liệu, cookie hay mã máy. Như mọi trang web, máy chủ thấy địa chỉ IP và thời điểm yêu cầu; dữ liệu được xử lý theo chính sách của từng dịch vụ.
>   - **Nhận gì, lưu ở đâu:** thông tin thư mục (tác giả, nhan đề, năm, tạp chí, trang, DOI…), không lấy tóm tắt. Bạn xem và sửa trước khi lưu; mục đã lưu nằm trong `hst-citations/library.json` của hồ sơ người dùng và trong chính tài liệu, không gửi đi đâu.
>   - **Giới hạn và lỗi:** mỗi yêu cầu tối đa 15 giây (cả lần chờ tối đa 20 giây), cùng cài đặt proxy với kiểm tra cập nhật; HST Office tự giãn cách (arXiv 3 giây, NCBI 1/3 giây, Open Library 1 giây). Mất mạng hay không tìm thấy thì báo và bạn vẫn nhập tay được. Sách xuất bản ở Việt Nam (ISBN 978-604) thường không có trong Open Library.
>   - **Tắt hẳn:** quản trị viên có thể tắt tra cứu trực tuyến cho cả máy bằng khóa cấu hình `<đường dẫn khóa — phase 05 chốt>`; khi đó nút **Tra cứu** bị làm mờ.

Kèm theo khi phát hành: sửa dòng "Không có: mạng" của `docs/EXTENSION_CONTRACT.md` (ngoại lệ: `citation_lookup_http.py`, chỉ khi người dùng bấm).

## Issues Encountered / độ lệch
- Module để phẳng `citation_*` thay vì gói con `citations/`: `banner_fetch._run` chỉ chạy helper cùng thư mục, và quy ước repo (`nd30_*`, `banner_*`) phẳng; phase 04 kế hoạch cũng phẳng.
- `ak plan phase close hst-office/261113-1200-hst-citations 2` báo "planstore: plan not found" (kể cả id không tiền tố) → không đổi trạng thái trong plan store; trạng thái ghi trong thân phase-02/03/08. Không sửa ô trạng thái trong `plan.md`.
- (Đã xử lý ở lượt 2) Bộ sinh JSON kiểu nay đã commit, tách thành các module ≤199 dòng trong `scripts/`.
- Điểm còn thô (đã biết, ghi để duyệt; dấu phẩy trước "và", APA §8.20 và dán–tách Chicago/MLA/ISO đã xử lý ở lượt 2): ngưỡng "et al." của IEEE/AMA/Chicago 18 và cách viết tắt tên của Cite Them Right (`Smith, J.A.`) lấy từ tóm tắt thư viện đại học — cần đối chiếu bản gốc; tập con CSL: không có disambiguation ngoài hậu tố năm, `display`, `second-field-align`, locale ngày theo định dạng HST.
- Chưa chạy trên Windows/macOS (chỉ Python 3.12 Linux; mã không dùng gì đặc thù nền tảng ngoài helper HTTPS dùng chung cơ chế với báo lỗi).

## Next Steps
- Phase 04 dùng `citation_engine.process`/`preview`, `citation_model.for_embedding`, `modified`; phase 05 dùng import/library/vn_fix/export/paste/lookup/style list; ghi `HSTCitationStyle` như phase-03 đề xuất.
- Phase 05/07: khóa cấu hình bật/tắt tra cứu + `contact`, công bố mục PRIVACY ở trên, sửa EXTENSION_CONTRACT, trợ giúp người dùng (danh sách kiểu, mẫu có tên).

## Câu hỏi chưa giải quyết (cho owner)
1. Địa chỉ liên hệ của dự án cho Crossref `mailto` và NCBI `email` (NCBI khuyến nghị đăng ký `tool`/`email`)? Mã để trống (`LookupConfig.contact`), không hardcode; chưa có thì gửi không kèm địa chỉ (Crossref dùng pool công cộng).
2. Duyệt bản nháp mục PRIVACY ở trên (đặc biệt: gửi dòng TLTK đã dán tới Crossref) và tên/đường dẫn khóa quản trị tắt tra cứu.
3. Ai duyệt golden `vn-so`, `vn-tac-gia-nam` (và các mẫu có tên HVTC/Hồng Đức/NEU/Cần Thơ/ĐH KHTN)? Đặc biệt: "không năm" khi thiếu năm, "dịch bởi …", "(Sách gốc xuất bản năm …)", ngày "07 tháng 5 năm 2009" (theo NĐ30: đệm 0 cho ngày < 10 và tháng 1–2).
4. Mặc định ngôn ngữ tài liệu của các kiểu quốc tế là tiếng Việt (`tr.`, "và cộng sự" cho tác giả Việt); tài liệu viết tiếng Anh cần chọn ngôn ngữ "en" — có muốn suy ra từ ngôn ngữ tài liệu Writer không (phase 05)?
5. Kiểu IEEE mặc định ghi tên Việt dạng `V. A. Nguyễn` (giữ dấu); có muốn mặc định viết đủ "Nguyễn Văn An" không?
6. Kiểu riêng của từng tạp chí Việt Nam: hiện làm bằng mẫu có tên/tùy chọn thay vì tệp kiểu riêng — đủ chưa?

Status: DONE_WITH_CONCERNS
Summary: Bộ máy trích dẫn Python thuần (mô hình, thư viện, 6 định dạng nhập, 3 định dạng xuất, sửa tên Việt, dán-tách, 12 kiểu + mẫu theo trường, kiểu của tôi, nhập .csl, tra cứu chỉ khi bấm) đã xong trên `feat/citations-engine` (commit 77d3825, đã push), 93 test mới + toàn bộ 1 495 unit test xanh, gói qua check-extensions; API ghi trong phase-02/03.
Concerns/Blockers: địa chỉ liên hệ Crossref/NCBI và mục PRIVACY chờ owner; golden VN chờ duyệt; vài điểm định dạng cần đối chiếu sổ tay gốc (liệt kê ở trên); `ak plan phase close` không tìm thấy plan nên trạng thái chỉ ghi trong tệp phase.


## Lượt 2 (13/11/2026 chiều) — quyết định (4)–(6), các điểm còn thô, địa chỉ liên hệ

Commit `23a00d0` trên `feat/citations-engine` (sau `77d3825`).

- **Ngôn ngữ tài liệu (4):** `citation_engine.process(..., document_language=)` và `preview(..., document_language=)`. `vi…` → chữ tiếng Việt, mọi ngôn ngữ khác → tiếng Anh. Kiểu quốc tế có `termLanguage: "document"`: cả các chuỗi theo ngôn ngữ trong mẫu ("Truy cập tại", "Original work published") đều theo tài liệu. Kiểu VN vẫn theo ngôn ngữ từng mục.
- **Tên Việt không viết tắt (5):** mặc định ở cả 12 kiểu. IEEE trước đây dùng `as-foreign`, nay đã bỏ. Muốn viết tắt thì dùng `viName: "as-foreign"` hoặc mẫu IEEE "Tên Việt viết tắt, bỏ dấu".
- **Bỏ dấu phẩy trước "và"** cho 3 tác giả trở lên (`render_names.join`). Áp dụng cho mọi kiểu khi từ nối là "và"; tài liệu tiếng Anh vẫn giữ ", and".
- **APA 7 §8.20:** `bib_order.initials_needed` thêm chữ viết tắt tên cho tác giả đầu cùng họ khác tên ("(A. Smith & Doe, 2001; J. Smith, 2001a, 2001b)"). Dùng tùy chọn mới `disambiguateInitials` (APA, Harvard, Chicago tác giả–năm). Hậu tố a/b chỉ còn cho cùng một tác giả.
- **Dán–tách:** IEEE 21, Chicago 20/20, MLA 19, ISO 21/21 trên 21. Các kiểu khác 21/21. Thay đổi:
  - nhận diện ranh giới danh sách tên (`leading_names`/`looks_like_name`), kể cả tổ chức có "và";
  - "SMITH, John" kiểu ISO;
  - tên kèm chữ tắt phía sau ("Murray P.R.", "Толстой Л.Н.");
  - tên Hán viết liền;
  - "Tái bản lần thứ 7" không ngoặc;
  - "[trích dẫn ngày …]";
  - "---." của MLA lấy tác giả dòng trước (`parse_many`).
- **Tốc độ:** 1 000 mục + 1 000 trích dẫn mất 0,22–0,29 s (vn-so, APA, IEEE, Harvard, MLA; lần nhanh nhất). Thay đổi:
  - phần tử mẫu không có tiền tố/hậu tố/định dạng thì in thẳng, không qua `Out` trung gian;
  - `Out.extend` nối thẳng các run đã gọn;
  - cache đoán tên Việt;
  - gộp run một lần cho đầu ra.

  Golden không đổi do tối ưu. Lần chạy đầu trong tiến trình mới mất khoảng 0,3–0,35 s (dựng khóa sắp xếp nhan đề). `chicago-chu-thich` mất khoảng 0,47 s vì 1 000 chú thích lần đầu là 1 000 mục đầy đủ.
- **Bộ sinh kiểu:** `scripts/generate-citation-styles.py` (`--check`) cùng `scripts/citation_styles_*.py`. Test `test_citation_package` bảo đảm JSON khớp nguồn.
- **Địa chỉ liên hệ tra cứu:** `citation_lookup.DEFAULT_CONTACT = "lienhe@hasontech.vn"`. `LookupConfig(contact=None)` dùng mặc định; giá trị quản trị ghi đè; `""` thì không gửi. Bản nháp PRIVACY ở trên đã cập nhật.
- **Golden đổi (cần duyệt lại):** tài liệu tiếng Việt nên kiểu quốc tế in "và cộng sự", "tr.", "Trong", "Truy cập ngày…"; tên Việt đầy đủ trong IEEE/Vancouver/AMA; bỏ dấu phẩy trước "và".

Status: DONE
Summary: Đã làm xong quyết định (4)–(5), sửa các điểm còn thô (dấu phẩy trước "và", APA §8.20, dán–tách ≥19/21, ≤0,3 s), commit bộ sinh kiểu và đặt địa chỉ liên hệ mặc định. Toàn bộ test xanh.
Concerns/Blockers: golden VN/quốc tế và văn bản PRIVACY chờ đợt duyệt Codex+Fable; lần chạy đầu trong tiến trình mới và kiểu chú thích vẫn trên 0,3 s (đã ghi số đo).


## Lượt 3 (13/11/2026, 16:40): quyết định Fable 5.2 về kiểu Việt Nam, commit `14b1f80`

Đã làm mục 1–3 của quyết định Fable 5.2 (chi tiết ghi trong phase-03, mục "Bổ sung 16:30"), có áp dụng quyết định của chủ dự án lúc 16:28:
- mẫu NXB ĐH Cần Thơ không có ngoại lệ thuật ngữ theo từng mục, nên thuật ngữ theo ngôn ngữ tài liệu;
- các sửa khác của mục 2.5 vẫn giữ.

Golden khớp các bảng 2.1–2.6, trừ hai điểm:
- mẫu ĐHCT: phần "per-item English" của 2.5 bị bỏ theo quyết định của chủ dự án;
- có thêm dòng của 3 mẫu thử mới (2.8).

`docs/PRIVACY.md` chưa ghi gì: chủ dự án đang duyệt. Các điều kiện ở mục 4.4 thuộc lớp giao diện và đã gửi cho agent giao diện trích dẫn. Phía bộ máy đã có test cho việc khóa tắt chặn cả `lookup` lẫn `lookup_reference`.

Kiểm tra:
- 1 504 test xanh;
- bộ sinh kiểu `--check` khớp;
- check-authored-lines: 0 lỗi;
- build và check-extensions đạt;
- dán–tách trên 24 mẫu: các kiểu 24/24, riêng Chicago (cả hai) 23 và MLA 22 (tên Nga viết đủ).

Status: DONE
Summary: Đã làm mục 1–3 của quyết định Fable 5.2, gồm mẫu ĐHCT không ngoại lệ thuật ngữ; đã gửi điều kiện 4.4 cho agent giao diện; toàn bộ test xanh, đã push `14b1f80`.
Concerns/Blockers: thuật ngữ ibid tiếng Việt đổi thành "Như trên", cần chủ dự án xác nhận; khóa quản trị tắt tra cứu do phase 05 chốt.


## Lượt 4 (13/11/2026, 16:50): quyết định của chủ dự án lúc 16:42, commit `7fbc5de`

Quyết định của chủ dự án:
- **Bỏ địa chỉ liên hệ khỏi tra cứu.**
  - `DEFAULT_CONTACT = ""`. Mặc định không gửi `mailto` cho Crossref, không gửi `email` cho NCBI; vẫn giữ `tool=HSTOffice`.
  - User-Agent chỉ là `HSTOffice/<phiên bản>`: helper không còn nhận địa chỉ liên hệ.
  - Quản trị viên vẫn đặt được địa chỉ, và địa chỉ đó chỉ đi trong tham số truy vấn.
  - Test kiểm: mặc định không gửi địa chỉ, giá trị quản trị vẫn được gửi, User-Agent không chứa địa chỉ.
- **Tránh dồn yêu cầu vào nhóm dùng chung miễn phí của Crossref.**
  - Mỗi giây tối đa một yêu cầu tới `doi.org` và `api.crossref.org`.
  - Khi dịch vụ trả HTTP 429 hoặc 503: báo một lần ("đang bận (mã …); thử lại sau … giây hoặc nhập tay"); không thử lại và không chuyển sang dịch vụ dự phòng cùng nhóm (doi.org bận thì cũng không hỏi Crossref).
  - Sau đó máy chủ đó được để yên 60 giây (429) hoặc 30 giây (503). Trong thời gian này mọi lần bấm chỉ nhận thông báo, không có yêu cầu mạng nào.
  - Có test cho từng điểm.
- **Mẫu NXB ĐH Cần Thơ:** viết đủ "và cộng tác viên" thay cho "và ctv.", đã sinh lại golden. Dán–tách nhận được cả dạng viết đủ.
- **Thuật ngữ ibid tiếng Việt "Như trên":** chủ dự án đã đồng ý.
- Bản nháp PRIVACY (ở trên và trong quyết định Fable mục 4.2) cần bỏ câu về `mailto:lienhe@hasontech.vn` trong User-Agent và các tham số `mailto`/`email` mặc định. `docs/PRIVACY.md` chưa ghi gì.
- Test helper HTTPS tách sang `tests/unit/test_citation_lookup_http.py` để mỗi tệp không quá 199 dòng.
