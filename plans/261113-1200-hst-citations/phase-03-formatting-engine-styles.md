# Phase 03 — Bộ định dạng trích dẫn và các kiểu (styles)

Ước lượng: 10–12 h (agent) + owner duyệt mẫu in ra của từng kiểu. Phụ thuộc: phase 02 (model, names). Chặn: 04.

## Quyết định: bộ định dạng HST viết riêng, kiểu là dữ liệu JSON (không dùng CSL processor)

- citeproc-py: giấy phép BSD-2 nhưng cần `lxml` (thư viện C, không có trong Python đi kèm Windows/macOS) và hàng nghìn dòng → vi phạm luật gói (SPDX AGPL-3.0-only, ≤199 dòng/tệp, `scripts/extension_content.py:39,136-139`). citeproc-js là JavaScript. Chi tiết giấy phép: báo cáo `plans/reports/researcher-261113-1200-citation-styles-and-formats.md`.
- CSL 1.0 không diễn đạt được quy ước luận văn Việt Nam: xếp tác giả Việt **theo tên** nhưng hiện **đủ họ tên không đảo**, chia danh mục **theo nhóm ngôn ngữ** (Việt trước), đánh số theo danh mục đã xếp ABC. Viết một bộ xử lý CSL đầy đủ rồi vẫn phải vá các luật này.
- Vì vậy: một bộ máy nhỏ, khai báo kiểu bằng JSON do HST tự soạn **từ chính văn bản hướng dẫn** (APA, IEEE, ICMJE/NLM, hướng dẫn của các trường) — không sao chép tệp `.csl` (CC BY-SA 3.0), nên không kéo theo nghĩa vụ share-alike. Ghi nguồn hướng dẫn trong từng tệp kiểu (`source`).
- Nhập kiểu CSL bên ngoài (một tập con) để dành cho 1.1 (phase 08).

## Dạng tệp kiểu (`data/citation/styles/<id>.json`, sao vào gói lúc build)

```
{ "id": "vn-so", "name": "Luận văn Việt Nam – đánh số [1]", "source": "...", "class": "numeric|author-date|note",
  "numbering": "bibliography-order|first-cite", "groupByLanguage": true, "sort": ["name-vn-given", "year", "title"],
  "citation": {"open": "[", "close": "]", "delimiter": ", ", "compress": true, "locator": ", tr. %s", ...},
  "names": {"vi": "full-natural", "foreign": "family-initials", "etAl": {"min": 3, "use": 1, "vi": "và cộng sự", "foreign": "et al."}, "and": {"vi": "và", "foreign": "&"}},
  "types": {"book": [ {"v":"author"}, {"v":"issued","wrap":"()","suffix":", "}, {"v":"title","italic":true,"suffix":", "},
                       {"v":"publisher","prefix_vi":"Nxb ","suffix":", "}, {"v":"publisher-place","suffix":"."} ], "...": [] },
  "terms": {"vi": {"page": "tr.", "volume": "tập", "number": "số", "accessed": "truy cập ngày"}, "en": {...}} }
```

Bộ máy chỉ hiểu một số phép: biến, tiền tố/hậu tố theo ngôn ngữ mục, in nghiêng/đậm/ngoặc kép, bỏ phần tử khi trống (kèm dấu câu của nó), tên (`names`), ngày (`date`: năm / ngày tháng năm Việt), trang (`1-5` → `1–5`), nhóm điều kiện `ifAny`. Đầu ra = danh sách đoạn chữ có kiểu (rich runs) → HTML an toàn (escape) cho phase 04 và chữ thuần cho xuất/RIS.

## Tùy chọn của kiểu (theo bảng 1.4 của báo cáo nghiên cứu)

Thứ tự danh mục (ABC / thứ tự trích); nhóm theo ngôn ngữ (có/không, thứ tự nhóm); khóa xếp tên Việt (tên → họ đệm / họ trước); hiển thị tên Việt (đủ không đảo / đảo kiểu APA `Hoàng, N. T.` / bỏ dấu viết tắt kiểu IEEE); tên ngoại (`Krugman, P.` / `Goedkoop J.B.` / `J. K. Author` / `Fauci AS`); cụm nhiều tác giả (`& cộng sự` / `và ctv.` / `và cs.` / `et al.`, ngưỡng); nối hai tác giả (`&` / `và`); nhiều nguồn (`[5, 21, 49]` + `[7–11]` / `[19], [25], [41]`); locator (`tr.` / bỏ / `pp.` cho nguồn ngoại); ngoặc tên bài (`"…"` / `‘…’` / không); năm trùng `1986a`/`1986b`.

## Kiểu cho 1.0.2 (lý do ở báo cáo nghiên cứu)

1. `vn-so` — Luận văn/luận án Việt Nam, số `[15]`, `[15, tr. 314–315]`, `[19], [25]` hoặc gộp `[3–5]` (tùy chọn); danh mục nhóm theo ngôn ngữ, xếp ABC (người Việt theo tên), **số = thứ tự trong danh mục**.
2. `vn-tac-gia-nam` — Việt Nam tác giả–năm `(Nguyễn Văn An, 2010)`, `Nguyễn Văn An (2010)`, ≥3 tác giả "và cộng sự" / "et al.".
3. `apa-7` — APA 7th (tác giả–năm, 3+ tác giả "et al." ngay lần đầu, DOI dạng `https://doi.org/…`).
4. `ieee` — IEEE (số theo thứ tự xuất hiện, `[1]`, `[1]–[3]`, tên viết tắt trước họ).
5. `vancouver` — Vancouver/ICMJE (số theo thứ tự xuất hiện, tối đa 6 tác giả rồi "et al."), dùng cho y dược (Tạp chí Y Dược Huế, ĐH Hồng Đức).
6. (nếu kịp) `ama-11` — tham số khác của Vancouver (>6 tác giả: 3 + et al., số mũ); Tạp chí Nghiên cứu Y học của ĐH Y Hà Nội dùng AMA.

Không làm kiểu TCVN riêng: TCVN 10256:2013 tương đương ISO 690:2010 và không hướng dẫn/tạp chí nào đã đọc yêu cầu nó (báo cáo mục 2). Ngưỡng et al. của IEEE/AMA/Chicago lấy từ hướng dẫn thư viện đại học: đối chiếu với tài liệu gốc trước khi chốt golden test.

Mỗi kiểu có tùy chọn hiển thị nhỏ trong hộp thoại "Kiểu trích dẫn" (lưu trong tài liệu): gộp dải số, dấu ngoặc [ ] hay ( ), tiêu đề nhóm ngôn ngữ có/không, thứ tự nhóm.

## Tệp (tạo mới)

- `data/citation/styles/{vn-so,vn-tac-gia-nam,apa-7,ieee,vancouver}.json`, `data/citation/README.md` (nguồn, cách thêm kiểu).
- `extensions/hst-vietnamese-tools/python/hst_office/citation_style.py` (nạp + kiểm tra lược đồ kiểu), `citation_render.py` (mục → rich runs), `citation_render_names.py`, `citation_render_dates.py`, `citation_cite.py` (cụm trích dẫn: gộp, sắp, locator, chỉ năm/không tác giả), `citation_bib_order.py` (sắp, nhóm ngôn ngữ, đánh số), `citation_html.py` (rich runs → HTML/chữ thuần).
- Sửa `scripts/build-extensions.py` (chép `data/citation/styles/*.json` → `data/citation-styles/`) và `scripts/extension_content.py` (kiểm bản cũ như `SHARED_DATA`, `:144-150`); phase này sở hữu hai tệp đó cho tới khi xong.
- Test: `tests/unit/test_citation_render_{vn,apa,ieee,vancouver}.py`, `test_citation_cite.py`, `test_citation_bib_order.py`; mẫu chuẩn `tests/fixtures/citations/golden/<style>.txt` (≥12 mục/kiểu: 1, 2, 3, 7 tác giả; tổ chức; không năm; sách dịch; luận án; văn bản pháp luật; web có ngày truy cập; tiếng Nga/Trung giữ nguyên chữ).

## Các bước

1. Lược đồ kiểu + bộ kiểm (thiếu khóa → lỗi rõ tên tệp/khóa).
2. Bộ render, rồi từng kiểu với golden test; owner (hoặc người được owner chỉ định) đối chiếu mẫu `vn-so`, `vn-tac-gia-nam` với hướng dẫn trường mình.
3. Hiệu năng: 1 000 mục render ≤ 0,3 s (Python thuần, đo trong test, không phải ngưỡng cứng của CI).

## Kiểm tra

`python3 -m unittest discover -s tests/unit -p 'test_citation_*.py'`; build + `check-extensions.py`.

## Rủi ro

- Mỗi trường một luật khác (Cao×TB) → luật khác biệt làm thành tùy chọn của kiểu (dấu sau năm, "Nxb" hay "NXB", "và cs." hay "và cộng sự", thứ tự nhóm) thay vì thêm kiểu mới; danh sách tùy chọn lấy từ báo cáo nghiên cứu mục 1.
- APA/IEEE có rất nhiều trường hợp biên (Cao×Th) → phạm vi 1.0.2 = các kiểu tài liệu ở phase 02; trường hợp hiếm in theo luật chung, ghi rõ trong trợ giúp.

## Rollback

Dữ liệu + module mới; revert commit. Tài liệu đã chèn vẫn giữ chữ kết quả và `itemData`, nên đổi/bỏ một kiểu không làm hỏng tài liệu.

## Kết quả thực hiện (13/11/2026) — XONG, nhánh `feat/citations-engine`

Báo cáo: [fullstack-developer-261113-1220-citations-engine.md](../reports/fullstack-developer-261113-1220-citations-engine.md). Theo quyết định owner (toàn bộ phạm vi vào 1.0.2) phase này làm cả 8D và phần bộ máy của 1.1: **12 kiểu** — `vn-so`, `vn-tac-gia-nam` (mặc định: chia nhóm ngôn ngữ, Việt trước xếp theo tên, nước ngoài theo họ), `apa-7`, `ieee`, `vancouver`, `ama-11`, `harvard`, `chicago-tac-gia-nam`, `chicago-chu-thich` (kiểu chú thích), `mla-9`, `iso-690-so`, `iso-690-tac-gia-nam`; khác biệt giữa các trường là **tùy chọn** (`citation_style_options.SCHEMA`, 50 tùy chọn) và **mẫu có tên** (`presets`: HVTC, Hồng Đức, NEU/UEL, Cần Thơ, ĐH KHTN, chú thích kiểu Việt Nam Sđd/Tlđd); "Kiểu của tôi" (kiểu gốc + tùy chọn) và nhập `.csl` do người dùng chọn (tập con CSL 1.0, không đóng gói tệp CSL nào). Tra cứu trực tuyến (8A, phần bộ máy) cũng ở nhánh này: `citation_lookup*.py`.

Khác kế hoạch: `citation_html.py` gộp vào `citation_runs.py`; trình thông dịch mẫu tách `citation_render.py` + `_context` + `_variables` + `_names` + `_dates` + `_fields`; thêm `citation_style_check.py`, `citation_style_options.py`, `citation_terms.py`, `citation_notes.py`, `citation_engine.py`, `citation_csl_{parse,terms,names,eval,style}.py`. Gói: `data/citation/styles/*.json` → `data/citation-styles/` (build), `check-extensions.py` báo bản cũ/thiếu/thừa. `scripts/extension_content.py`: helper `citation_lookup_http.py` thuộc nhóm được dùng HTTPS; máy chủ tra cứu chỉ được phép trong `citation_lookup*.py`, `doi.org` trong `citation_*` (đường dẫn DOI in ra), `purl.org` (namespace CSL) trong `citation_csl_parse.py`.

### API công khai cho phase 04 (trường trong tài liệu)

```python
from hst_office import citation_style, citation_engine, citation_runs
style = citation_style.load_style(settings["style"], options=settings.get("opts"), preset=settings.get("preset"),
                                  user_dir=user_dir)          # StyleError nếu không có kiểu; tùy chọn sai -> style.warnings
result = citation_engine.process(style, items_by_id, clusters, uncited_ids=(), document_language=doc_lang)
```

- `document_language`: ngôn ngữ của tài liệu Writer (vd. `"vi-VN"`, `"en-US"`; phase 04 đọc từ `CharLocale` của tài liệu). `vi…` → chữ của kiểu bằng tiếng Việt ("tr.", "và cộng sự", "Truy cập ngày"), mọi ngôn ngữ khác → tiếng Anh. Kiểu quốc tế (`termLanguage: "document"`) lấy chữ theo tài liệu; kiểu Việt Nam vẫn theo ngôn ngữ từng mục ("Nxb" chỉ cho sách Việt). `None` giữ tùy chọn `language` của kiểu. `preview(..., document_language=)` cũng nhận tham số này.

- `clusters`: các trường `HST_CITATION` **theo thứ tự đọc** (chú thích/khung/bảng theo neo — phase 01 mục 4): `{"citationID", "items": [{"id", "locator", "label", "prefix", "suffix", "suppressAuthor", "authorOnly"}], "mode": "normal"|"narrative"}` — đúng dạng JSON trong mã trường ở phase 04 (thêm `mode`). `label` ∈ `citation_terms.LOCATOR_LABELS` (page, chapter, section, figure, table, paragraph, line, volume, issue). Cụm hỏng không làm hỏng cả lần chạy: in `?` và thêm cảnh báo.
- Kết quả (JSON-safe): `citations[i] = {"citationID", "runs", "text", "html", "note"}` theo cùng thứ tự; `bibliography = {"title", "numbered", "hangingIndent", "groups": [{"language", "heading", "entries": [{"id", "number", "label", "runs", "text", "html"}]}]}`; `numbers {id: n}` (chỉ kiểu số); `missing [ids]`; `warnings`.
- `runs` = `[{"text", "italic"?, "bold"?, "superscript"?}]`; `html` chỉ dùng `<i>`, `<b>`, `<sup>` (đúng giới hạn "chỉ thẻ nội dòng" của phase 01). `label` ("[1]", "1.") để phase 04 đặt cột số/thụt treo; `heading` ("Tiếng Việt", "Tiếng Anh"…) chỉ có khi kiểu bật `groupHeadings`.
- Xem trước trong hộp thoại: `citation_engine.preview(style, item, locator, label, document_language) -> {"citation", "entry"}`; một mục: `citation_engine.entry_runs(style, item)`.
- Danh sách kiểu cho hộp thoại: `citation_style.list_styles(user_dir) -> [{"id","name","class","presets":[{"id","name"}],"user","kind"}]`; "Kiểu của tôi": `save_user_style(user_dir, name, based_on, options, preset)`, `delete_user_style`; nhập `.csl`: `citation_csl_style.install(user_dir, data) -> (style_id, warnings)` (`CslError` khi tệp hỏng/không an toàn).
- Thiết lập tài liệu `HSTCitationStyle` = `{"style": id, "preset"?: id, "opts": {…}}`; kiểu `user-…` không có trên máy người nhận thì phase 04 giữ nguyên chữ kết quả và báo (không cập nhật được), hoặc ghi kèm `basedOn`+`opts` để dựng lại — đề xuất ghi `{"style": "vn-so", "opts": {…}}` (đã gộp tùy chọn của kiểu người dùng) cho tài liệu gửi đi.

### Hợp đồng kiểu chú thích (`chicago-chu-thich`) với phase 01/04

`result["citations"][i]["note"] == True`: mỗi trường `HST_CITATION` của kiểu chú thích nằm **trong chú thích cuối trang của chính nó** (`.uno:TextFormField` + `Wrapper=Footnote`, đã chứng minh ở phase 01, mục 1 và 4a/4b với patch). Kết quả của trường là **toàn bộ nội dung chú thích** (đã có dấu chấm cuối); số chú thích do Writer đánh. Thứ tự `clusters` = thứ tự neo của chú thích trong thân bài; bộ máy tự tính vị trí lần đầu (đầy đủ) / lần sau (rút gọn) / ngay trước (Ibid., "Tlđd" khi bật `ibid`). Đổi từ kiểu chú thích sang kiểu khác (và ngược lại) là việc của phase 04/05: chuyển trường ra/vào chú thích.

### Kiểm tra

Mẫu chuẩn 21 ca (12 kiểu + 8 mẫu có tên + APA tài liệu tiếng Anh): `tests/fixtures/citations/golden/*.txt`, test `test_citation_golden_styles.py` (`HST_UPDATE_CITATION_GOLDEN=1` để sinh lại — phải đọc lại từng dòng); thêm `test_citation_{style,render_vn,cite,bib_order,engine,runs,csl,lookup,package}.py`. Hiệu năng: 1 000 mục + 1 000 trích dẫn 0,22–0,29 s trên máy build (vn-so/APA/IEEE/Harvard/MLA; lần chạy đầu trong tiến trình mới ~0,3–0,35 s vì dựng khóa sắp xếp; kiểu chú thích ~0,47 s vì mỗi chú thích lần đầu là một mục đầy đủ); test lấy lần nhanh nhất trong 3 và giữ ngưỡng 1 s cho CI.

### Bổ sung 13/11/2026 (chiều) — quyết định (4)–(6) và các điểm còn thô

- (4) Kiểu quốc tế lấy chữ theo ngôn ngữ tài liệu (`document_language`, xem trên). Golden chạy với tài liệu tiếng Việt; ca `apa-7+en` là tài liệu tiếng Anh.
- (5) Tên Việt **không viết tắt** ở mọi kiểu theo mặc định (IEEE/Vancouver/AMA/APA… in "Nguyễn Văn An"); nhận diện bằng cờ `hst-vi`/đoán khi thiếu cờ. Viết tắt vẫn có: tùy chọn `viName: "as-foreign"` (+ `viAscii` bỏ dấu) và mẫu IEEE `ten-viet-bo-dau` ("Tên Việt viết tắt, bỏ dấu").
- Không có dấu phẩy trước "và" (3+ tác giả, mọi kiểu dùng "và": Chicago, ISO 690, IEEE, Harvard, MLA).
- APA 7 §8.20: tác giả đầu khác nhau cùng họ → thêm chữ viết tắt tên ("A. Smith & Doe, 2001; J. Smith, 2001a, 2001b"); tùy chọn mới `disambiguateInitials` (bật ở APA, Harvard, Chicago tác giả–năm; tổng 51 tùy chọn).
- Dán–tách (21 mẫu, tiêu chí: nhan đề không phân biệt hoa/thường, năm, tác giả cùng số lượng và cùng họ người đầu, hoặc đúng các tên trước "et al."): vn-so/vn-tac-gia-nam/APA/IEEE/Vancouver/AMA/Harvard/ISO 21/21, Chicago 20/21 (cả hai), MLA 19/21 (ngưỡng trong `test_citation_paste_parse.py`).
- Bộ sinh kiểu đã commit: `scripts/generate-citation-styles.py` (+ `scripts/citation_styles_{common,vn,apa_ieee,nlm_harvard,chicago,mla_iso}.py`, mỗi tệp ≤ 199 dòng); `--check` so với JSON đã commit, test `test_citation_package` chạy kiểm tra này. Sửa kiểu: sửa nguồn → chạy script → duyệt golden.
- Tra cứu (cập nhật 16:42): không gửi địa chỉ liên hệ mặc định (`DEFAULT_CONTACT = ""`). User-Agent chỉ là `HSTOffice/<phiên bản>`; NCBI giữ `tool=HSTOffice`; quản trị viên có thể đặt địa chỉ, gửi dưới dạng tham số `mailto`/`email`. Gặp 429/503 thì báo và tạm dừng máy chủ đó 60 s/30 s, không thử lại, không chuyển dịch vụ dự phòng. Mỗi giây tối đa một yêu cầu tới doi.org và Crossref. Mẫu NXB ĐH Cần Thơ viết "và cộng tác viên". **Owner/giảng viên cần duyệt mẫu `vn-so`, `vn-tac-gia-nam`** trong các tệp golden.

### Bổ sung 13/11/2026 (16:30): quyết định Fable 5.2 về kiểu Việt Nam (mục 1–3)

Nguồn: [fable52-261113-1345-vn-citation-and-privacy-decision.md](../reports/fable52-261113-1345-vn-citation-and-privacy-decision.md). Chủ dự án quyết định thêm lúc 16:28: không có ngoại lệ thuật ngữ theo từng mục cho mẫu NXB ĐH Cần Thơ.

- **`vn-so` ("Việt Nam – đánh số [1]"):** mặc định mỗi số một ngoặc `[1], [3], [7]`, danh mục đánh `1.`, chương sách in "trong *Sách*, Chủ biên (chủ biên)". Đổi mẫu có tên:
  - `tung-ngoac`: bỏ, vì đã thành mặc định;
  - `gop-ngoac`: mới, cho dạng gộp `[1–4, 7, 9]`;
  - `thu-tu-trich`: đổi tên.
- **`vn-tac-gia-nam`:** đổi thứ tự trong chương sách. Chuỗi năm trong trích dẫn trùng chuỗi năm trong danh mục ("n.d." cho nguồn tiếng Anh). Cùng tác giả thì gộp năm theo thứ tự tăng dần (`2010a, 2010b`).
- **Mẫu `mot-danh-muc-theo-ho` (ĐH KTQD):** trang không nhãn, URL trong `[ ]`, đánh số `1.`, nguồn thiếu năm ghi "không năm xuất bản".
- **Sửa chung:**
  - `edition` 2 in là "xuất bản lần thứ 2";
  - APA in `(Smith, 1776/1997)` cho sách dịch;
  - dán–tách hiểu "xuất bản lần thứ n" là n, "tái bản lần thứ n" là n + 1.
- **NXB ĐH Cần Thơ (`apa-7@dao-ten-viet`):**
  - nhiều nguồn trong một ngoặc xếp theo năm;
  - luận văn ghi `(Loại). Trường.`;
  - trang web chỉ ghi năm;
  - "trang"; "(Chủ biên)"; tên chủ biên và người dịch dạng "L. T. Hoa".
  - Thuật ngữ theo ngôn ngữ tài liệu như quy tắc chung: "và ctv.", "Trong".
- **Chú thích kiểu Việt Nam:** lần dẫn sau ghi "sđd" cho sách, "tlđd" cho loại khác. Thêm tên tác phẩm khi tác giả có từ hai tác phẩm được dẫn. Không có dạng "ngay chú thích trước". Ẩn tác giả thì in tên tác phẩm. Viết hoa chữ đầu chú thích. Thuật ngữ `ibid` tiếng Việt đổi thành "Như trên" (không kiểu có sẵn nào dùng).
- **Bộ máy:**
  - mẫu có tên được mang `terms`, `layouts`, `notes`, `source` (`citation_style.with_preset`, có kiểm tra);
  - 3 tùy chọn mới, tổng 54: `citeSortBy`, `citeOriginalYear`, `urlBrackets`;
  - điều kiện mẫu mới `shared-author`, `suppress-author`;
  - nhãn danh mục `bibLabel` dùng được cho cả kiểu tác giả–năm.
- **Mẫu thử:** thêm 3 mẫu (`vi-nodate`, `vi-decree`, `vi-article-2`) và 2 cụm (`narrative-2`, `article-adjacent`), nên golden có 24 mục.
- **Lớp giao diện (mục 4.4, đã chuyển cho agent giao diện trích dẫn):**
  - chỉ hai nút được gọi tra cứu;
  - kết quả chỉ vào ô nhập, chưa ghi thư viện;
  - cần khóa quản trị thật;
  - nguồn lưu trong tài liệu;
  - có dòng nhắc cạnh nút.

  Bộ máy đã chặn cả hai đường gọi khi tắt (có test). `docs/PRIVACY.md` chưa ghi: chủ dự án đang duyệt.
