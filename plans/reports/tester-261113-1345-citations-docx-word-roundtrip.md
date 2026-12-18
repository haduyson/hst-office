# Thử round-trip trường trích dẫn HST qua Microsoft Word (HST4)

Ngày 13/11/2026, Asia/Saigon. Bản build: `/data/hst-office-build/out/feat_citations-aaee69f4d8/HSTOffice_1.0.1_Linux_x86-64.deb`.
Word: Microsoft Word 16.0, build 16.0.15601 (Office ProPlus 2021 VL, KMS, trạng thái LICENSED), trên HST4.

## Tóm tắt (tiếng Việt)

- **Kết quả chính: đạt.** Trong mọi biến thể Word tạo ra (lưu .docx không sửa, sửa rồi lưu, `Fields.Update()`, lưu .doc 97-2003, lưu .rtf), ở mọi loại story (thân văn bản, bảng, chú thích chân trang, chú thích cuối, khung văn bản, đầu trang), **mã trường còn y nguyên từng byte** (so bằng SHA-256), **kết quả hiển thị còn nguyên**, và khi mở lại bằng bản build HST thì **mỗi trường vẫn là fieldmark trích dẫn HST** (UNHANDLED, mã `ADDIN HST_…`), nằm đúng loại story. Gồm cả mẫu 300 trích dẫn: 301/301 trường còn nguyên ở mọi biến thể.
- `Fields.Update()` của Word không đụng tới trường ADDIN: trả về 0, mã và kết quả không đổi, Word không đặt `w:dirty`.
- Word **tách mã trường thành nhiều đoạn `w:instrText`**. Nó cắt ở mỗi ký tự tiếng Việt dựng sẵn trong khối U+1Exx (ễ, ứ, ặ…), nên mã 12.970 ký tự của c1 thành 2.445 đoạn. Thỉnh thoảng nó cũng cắt ở vị trí ASCII bất kỳ: 80/291 trường của mẫu perf bị cắt làm 2 đoạn. Phần import của HST ghép lại đúng. Văn bản thường cũng bị cắt kiểu này, nên `document.xml` của mẫu perf phình từ 1,47 MB lên 6,3 MB (4.146 lên 204.224 run), và HST mở chậm hơn 8 lần (0,52 s lên 4,33 s).
- Không thấy `w:fldSimple`, `w:fldLock` hay `w:dirty`. Word thêm nhiều thuộc tính rsid (0 lên 3.603 ở mẫu perf).
- Phát hiện phụ:
  1. Word **không mở lại được chính file .doc nó vừa lưu** khi file .docx gốc do HST xuất có chú thích cuối ("Office has detected a problem with this file"). Lỗi xảy ra cả khi chú thích cuối không chứa trích dẫn. HST vẫn đọc file .doc đó và lấy đủ 9/9 trường.
  2. Trong bước sửa, khi chuyển đoạn văn chứa điểm neo của khung văn bản, Word **nhân đôi khung**. Kết quả là hai trường có cùng `citationID` (c7). HST mở ra thấy 2 fieldmark giống hệt nhau, nên phần mở rộng phải xử lý được `citationID` trùng.
  3. Trên bản build HST, `XTextDocument.findAll()` gây abort (signal 6) với mọi tài liệu đã nạp ở chế độ ẩn, kể cả file .odt. Chưa tìm ra nguyên nhân.
- **Sự cố cần báo chủ máy:** khi chạy theo cách `ui` (phiên console của admin), `Word.Application` lại trỏ tới **WPS Office 12.1** chứ không phải Word. Lý do là HKCU của admin chuyển hướng CLSID của Word sang `wps.exe`. Trước khi phát hiện, đã có một tài liệu thử nghiệm được WPS mở và lưu. Không process nào của chủ máy bị dừng: 5 process wps cũ vẫn chạy, giờ khởi động không đổi. Sau đó Word thật được chạy trong phiên riêng (đang ngắt kết nối) của tài khoản `kiemtra`, không đụng tới phiên của admin.
- Mẫu gốc `run-aaee/citations.docx` **chỉ có** trường ở thân văn bản, bảng và chú thích chân trang. Để đủ các loại story theo yêu cầu, tôi tạo thêm `citations-ext.docx` bằng bản build HST (dùng lệnh thật `.uno:TextFormField`), có thêm chú thích cuối, khung văn bản và đầu trang.

## Details (English)

### Inputs

| Sample | Source | Fields (HST view) |
|---|---|---|
| `citations.docx` | `/data/hst-agents/citations/run-aaee/citations.docx` (sha256 6ce4ef4e…) | 6: body 4 (c1, c2, c3, bibliography), table 1 (c4), footnote 1 (c5) |
| `citations-ext.docx` | built from the above with the HST build: endnote c6, text frame c7, page header c8 added via `.uno:TextFormField` | 9: body 4, table 1, footnote 1, endnote 1, frame 1, header 1 |
| `perf-300.docx` | `/data/hst-agents/citations/run-aaee/perf-300.docx` (sha256 19f7dcf8…) | 301: body 291 (300 citations + bibliography), footnote 10 |

The perf1/perf2 runs hold the same generated samples with different hashes (only timestamps differ), so I tested the run-aaee copy. The task brief said the spike sample covers endnote/frame/header; it does not, which is why I built `citations-ext.docx`.

### Method

- **Word side** (`scripts/word-roundtrip-worker.ps1`): Word was driven through COM with `Visible=false` and `DisplayAlerts=0`. For each sample the script opened it and recorded every field of every `StoryRanges` chain: type, SHA-256 of `Code.Text.Trim()`, length, and `Result.Text`. Then it produced these variants:
  - (a) `SaveAs2` .docx with no changes.
  - (b) An edit, then save: `Selection.TypeText` at the end of the first citation's paragraph; a new paragraph inserted before the first citation; one citation paragraph (c3 / p1) moved before the bibliography paragraph via `FormattedText` plus deleting the source.
  - (c) `doc.Fields.Update()` plus `Fields.Update()` on every story, then save.
  - (d) `SaveAs2` as .doc (format 0) and as .rtf (format 6).
  
  Word then reopened every output and took the inventory again. Field type was 81 (`wdFieldAddin`) everywhere.
- **HST side** (`scripts/hst_tool.py`): the build was extracted to `inst/` and run as `soffice.bin --headless` under a private `Xvfb :173` with nice. It reuses `/home/wt-citations/tests/runtime/citations_fieldmark_uno.py` (`scan`, `Session.insert_field`), read-only. For each output it listed the HST fieldmarks (UNHANDLED, code prefix `ADDIN HST_`) with their story type, code SHA-256 and result. It also checked that no other field types appeared and that no `HST_CITATION` text leaked into the visible body.
- **XML side** (`scripts/docx-xml-compare.py`): `citations_docx_fields.docx_fields` collects codes and results per part. A DFS walk counts `w:instrText` runs per field, `mc:Fallback` copies, `w:fldSimple`, `w:dirty`/`w:fldLock`, rsid attributes, runs and part size.
- The comparison key is the SHA-256 of each original code, taken from the HST reload of the original. A result counts as intact if it matches after normalising `\r` to `\n` and trimming trailing whitespace.

### Matrix: variant × story → code intact / result intact / reopened in HST as an HST citation field in the same story

Cells give counts as intact/total. "✓✓✓" means all three checks pass for every field of that story type.

| Variant | body | table | footnote | endnote | text frame | header | perf-300 (body 291 + fn 10) |
|---|---|---|---|---|---|---|---|
| Word, as opened (in memory) | ✓✓ 4/4 | ✓✓ 1/1 | ✓✓ 1/1 | ✓✓ 1/1 | ✓✓ 1/1 | ✓✓ 1/1 | ✓✓ 301/301 |
| (a) .docx unchanged | ✓✓✓ | ✓✓✓ | ✓✓✓ | ✓✓✓ | ✓✓✓ | ✓✓✓ | ✓✓✓ 301/301 |
| (b) .docx edited | ✓✓✓ | ✓✓✓ | ✓✓✓ | ✓✓✓ | ✓✓✓ (c7 duplicated, see F3) | ✓✓✓ (moved to header2.xml) | ✓✓✓ 301/301 |
| (c) Fields.Update + .docx | ✓✓✓ | ✓✓✓ | ✓✓✓ | ✓✓✓ | ✓✓✓ | ✓✓✓ | ✓✓✓ 301/301 |
| (d) .doc 97-2003 | ✓✓✓ | ✓✓✓ | ✓✓✓ | ✓✓✓ | ✓✓✓ | ✓✓✓ | ✓✓✓ 301/301 |
| (d) .rtf | ✓✓✓ | ✓✓✓ | ✓✓✓ | ✓✓✓ | ✓✓✓ | ✓✓✓ | ✓✓✓ 301/301 |

Other checks:

- **Word reopen of its own outputs:** all intact, except `citations-ext-d-word97.doc`, which Word refuses to open (F2).
- **Direct .docx XML read** (stdlib reader, variants a, b and c): every code SHA and every result matches.
- **HST extras:** no non-HST field types in any output, no visible `HST_CITATION` text, and the bibliography stays one multi-paragraph field with all 3 entries.
- **The (b) edits landed:** the typed sentence and the new paragraph are present, and c3 now comes after the table in reading order.

`Fields.Update()` returned 0 for the main story and for every story (`1=0, 2=0, 3=0, 5=0, 7=0, 12=0 …`). Results did not change, which is what is expected for unknown ADDIN fields. Word wrote neither `w:dirty` nor `w:fldLock`.

### XML structure vs the HST originals

| Item | HST original | Word output |
|---|---|---|
| Field form | `w:fldChar` begin / `w:instrText` / separate / end, 1 instrText per field | same complex-field form; **never converted to `w:fldSimple`** |
| instrText runs per field | 1 | c1 (12,970-char code): **2,445 runs**. Short Vietnamese-free codes: 1–2 runs (80/291 perf body fields and 2/10 footnote fields split once at an arbitrary ASCII position, e.g. `…{"v":1,"cita` + `tionID":"p0"…`). |
| Split cause | n/a | Word starts a new run at every U+1E00–U+1EFF precomposed Vietnamese letter (ễ, ứ, ặ, ệ…), with no `w:rPr` difference. The same happens to body text: `Theo Nguy` + `ễ` + `n Văn An`. |
| Text box | DrawingML `wps:txbx` + VML `mc:Fallback` copy (field in both) | Word keeps both copies; HST reads the DrawingML one |
| Header | `header1.xml` | (a, c) `header1.xml`; (b) Word added header1–3 and footer1–3, with the citation now in `header2.xml` |
| rsid attributes | 0 | 18 (citations), 20 (ext), 3,603 (perf) |
| `document.xml` size / runs | 20.7 KB / 57 runs (citations); 1.47 MB / 4,146 runs (perf) | 116 KB / 2,535 runs; **6.30 MB / 204,224 runs** |
| HST load time, perf-300 | 0.52 s | .docx **4.33 s**; .doc 0.41 s; .rtf **23.9 s** (the .rtf file is 19 MB) |

### Findings

- **F1. Word splits instrText runs heavily. No data is lost.** The HST import already joins every `w:instrText` between begin and separate, and all 301+9+6 codes come back byte-identical. The cost is size and load time: about 8x slower load on the 300-citation thesis-sized sample once Word has saved it.
- **F2. Word cannot reopen its own .doc saved from an HST .docx that contains an endnote.** Isolation: only-endnote fails, only-endnote-plain (no field inside the endnote) also fails, only-frame and only-header reopen fine. So the citation field inside the endnote is not the trigger. The likely trigger is something in HST's `endnotes.xml`/settings export, or a Word bug with endnotes. Not isolated further. HST still reads that .doc with 9/9 fields intact.
- **F3. Duplicate `citationID` after a Word edit.** Moving the paragraph that anchors the text frame, using `FormattedText` copy and then deleting the source, left two frames in Word, both holding c7. HST reopens both as identical fieldmarks. The same thing will happen whenever users copy and paste citations in Word.
- **F4. `findAll()` aborts the HST build.** `SwXTextDocument::findAll` → `Application::Abort` (signal 6) happens on every hidden-loaded document tried: citations.docx searching `HST_CITATION` and `zzzz`, and the spike's citations.odt. It is unrelated to Word, but the extension may use search. Root cause not investigated; the checks work around it.
- **F5. Environment.** On HST4, real Word works through COM only in an interactive session. In SSH session 0, `Documents.Open` returns null and `SaveAs2` fails with "Command failed". In the console session (admin), `Word.Application` / CLSID `{000209FF-…}` is redirected in admin's HKCU to WPS Office 12.1.0.29681 (`…\Kingsoft\WPS Office\…\wps.exe /Automation`). The working route was a temporary Interactive scheduled task for `kiemtra` in its own disconnected session 2 (`scripts/kiemtra-session-task.ps1`), which gave `WINWORD.EXE` 16.0.15601.

### Recommended fixes for the import / extension code

1. Keep joining every `w:instrText` run between begin and separate. Add a unit test in `tests/unit/test_citations_docx_fields.py`, and in the C++ import if it has its own test, for a code split into hundreds of runs and for splits at arbitrary ASCII offsets. Fixtures are in `out/citations-a-unchanged.docx` and `out/perf-300-a-unchanged.docx`. Make sure the importer appends in linear time (no O(n²) string concatenation).
2. Investigate the import cost of many tiny runs, since the 4.3 s vs 0.5 s gap applies to any Word-saved Vietnamese document. On export, consider not writing anything that makes Word re-split. On import, measure whether merging adjacent runs with identical properties helps. This is not specific to citations.
3. Make refresh and bibliography generation tolerate **duplicate `citationID`s**. Treat each duplicate as a separate citation instance and re-key it on the next update, rather than assuming IDs are unique or failing.
4. Do not rely on a citation's result or code being refreshed by Word. Word keeps the stale result after `Fields.Update()`, which is correct, so HST must re-format on open or on demand.
5. Look into F2: compare HST's `endnotes.xml`, the separator endnotes and the `w:endnotePr` settings against a Word-native .docx that has an endnote. A .docx that Word cannot round-trip through .doc is a user-visible risk.
6. File a separate bug for F4 (`findAll` abort).

### Outputs (all under `/data/hst-agents/citations-word/`)

- `orig/`: the inputs, including the generated `citations-ext.docx`.
- `out/`: the 15 Word outputs.
- `iso/in/`: endnote/frame/header isolation samples.
- `wps-incidental/citations-ext-a-unchanged.docx`: saved by WPS by mistake. For information only: its 9/9 codes are intact.
- `word-report.json` and `worker.log`: Word inventories.
- `hst-orig.json`, `hst-out.json` and `hst-timing.json`: HST reloads.
- `xml-compare.json` and `matrix.json`: XML structure and the matrix.
- `scripts/`: every script used.

### Cleanup

- HST4: `C:\hst-test\citations-word` deleted. My scripts removed from `C:\hst-test\ps`; files there from other sessions were left alone. No `hst-test-kt-*`/`hst-test-ui-*` scheduled tasks remain. No `WINWORD.EXE` is running. The owner's 5 `wps` processes are untouched, with the same start times as before.
- Local: Xvfb :173 and soffice stopped, `inst/` and `profile/` deleted. No repo or branch was changed.

### Unresolved questions

- Did the admin-session WPS instance I created by mistake attach to the owner's running WPS? No new wps PID appeared and the owner's processes are unchanged, but a shared multi-use COM server cannot be ruled out. The owner may want to check WPS for a stray document window or a recent-files entry for `work-citations-ext.docx`.
- F2's root cause: is it HST endnote export or a Word bug? It needs a Word-native endnote control document.
- Is a second Word build (e.g. Microsoft 365 current channel) wanted? Only 16.0.15601 (2021 VL) was tested.

Status: DONE_WITH_CONCERNS
Summary: In real Word 16.0.15601, every HST citation and bibliography field survives unchanged save, edit, Fields.Update, .doc and .rtf across body, table, footnote, endnote, text frame and header (codes byte-identical, results intact, reopened by HST as citation fieldmarks; 301/301 for the perf sample). Word heavily splits instrText and body runs, making HST load about 8x slower.
Concerns/Blockers: The `ui` route hit WPS instead of Word in the owner's session and one test doc was opened and saved there, so the owner should be told. Word cannot reopen its own .doc when the HST .docx has an endnote. Duplicate citationIDs appear after Word edits. findAll() aborts the HST build.
