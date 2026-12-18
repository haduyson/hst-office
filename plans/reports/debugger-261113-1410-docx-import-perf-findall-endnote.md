# Mở .docx tiếng Việt chậm sau khi qua trình soạn thảo khác, lỗi findAll(), lỗi .doc có chú thích cuối

Ngày 13/11/2026, Asia/Saigon. Nhánh `fix/docx-import-perf` (gốc `rc/1.0.2-batch4` d071caa): 184bc2f (3 sửa lỗi) và b84343d (tăng tốc nhập). Đã push, không chạy CI, không đụng `main`.

## Tóm tắt (tiếng Việt)

1. **Mở chậm (ưu tiên cao nhất).** Nguyên nhân gốc nằm ở **tệp HST xuất ra**, không nằm ở bước nhập. HST ghi phông châu Á mặc định là phông CJK của nền tảng (Noto Serif CJK SC trên Linux, NSimSun/SimSun trên Windows), khác phông Latinh Times New Roman. Khi gặp tệp như vậy, trình soạn thảo kia lưu **mỗi chữ Việt dựng sẵn U+1E00–U+1EFF thành một run riêng**. Đã chứng minh bằng 5 lượt chạy thật trên HST4. Văn bản 400 đoạn tăng từ 400 lên 50.830 run. Khi đặt phông châu Á là Times New Roman, con số chỉ còn 1.203 run, tức là việc cắt 255 ký tự bình thường của chính trình soạn thảo đó. Ngôn ngữ châu Á và chế độ tương thích không phải nguyên nhân.
   - Sửa nguồn: phông châu Á mặc định của Writer và của các mẫu HST là Times New Roman. Từ đó tài liệu mới không còn bị phình.
   - Sửa phía nhập, cho các tệp đã bị phình: các run liền nhau có cùng thuộc tính được chèn một lần. Luận văn 300 trích dẫn mở trong **4,97 s, nay 1,45 s** (gốc HST 0,47 s). Văn bản thường 400 đoạn mở trong **1,15 s, nay 0,52 s**. Đã chuyển 2.117 tệp .docx/.rtf mẫu kiểm thử upstream sang ODF với cả bản cũ và bản mới: kết quả giống nhau, chỉ khác dấu thời gian và mã sinh ngẫu nhiên.
   - Quy tắc xuất (theo quyết định của chủ dự án, eb1865a): khi văn bản không có chữ Hán/Kana/Hangul, tệp .docx ghi phông châu Á bằng đúng phông Latinh. Một văn bản cũ lập từ mẫu cũ, xuất từ HST rồi để trình soạn thảo kia lưu lại, có 302 run thay vì 9.722. Luận văn có 6.710 run thay vì 204.051, và không còn run nào chỉ chứa một chữ dựng sẵn. Văn bản có chữ Hán giữ nguyên phông châu Á.
   - Hiển thị: văn bản chỉ có tiếng Việt cho PDF giống hệt nhau, tới từng vị trí chữ, kể cả trên máy không có Times New Roman. Văn bản có chữ Hán/Nhật **mới tạo** vẫn hiện đủ chữ nhờ phông thay thế, nhưng dòng sát hơn (3 trang còn 2). Tệp đã có giữ nguyên phông châu Á của tệp.
2. **findAll() làm sập.** Lỗi upstream tdf#173585, không do bản vá HST nào gây ra. Chỉ sập khi **không tìm thấy** kết quả. Đã backport bản sửa của upstream (d0d4b02157).
3. **Tệp .doc có chú thích cuối.** Nguyên nhân là HST ghi `<w:pos w:val="sectEnd"/>` vào thuộc tính chú thích cuối của **từng section** (và ghi nhầm cả cho chú thích chân trang). Trình soạn thảo kia nhận, nhưng tệp .doc nó lưu ra thì chính nó không mở lại được. Đây là lỗi của trình soạn thảo đó: tệp do chính nó tạo, chèn thêm đúng phần tử này, cũng hỏng như vậy. Tuy vậy, HST là bên ghi sai: chỉ cần mở lại rồi lưu một .docx có chú thích cuối là tệp mang dấu này, vì section ẩn mà bố cục tạo ra cho chú thích cuối bị hiểu nhầm là "gom chú thích cuối ở cuối section". Đã sửa phần xuất .docx và .doc.

Đã kiểm trên bản build thật của b84343d (q261113-161426-8d4d): kiểm thử lúc chạy mới đạt 16/16, `check-defaults.py` không lỗi. Sau khi qua trình soạn thảo kia, tài liệu mới và tài liệu lập từ mẫu HST không còn bị cắt theo từng chữ: văn bản thường từ 400 lên 1.203 run, tài liệu từ mẫu mới từ 26 xuống 22 run (mẫu cũ thì từ 26 lên 126). Luận văn mở trong 5,40 s, nay còn 1,36 s. Tài liệu đã lưu trước đây và tài liệu tạo từ mẫu cũ vẫn giữ phông châu Á của chúng. Tài liệu mới, kể cả tài liệu lập từ mẫu mới, nếu có chữ Hán/Nhật thì dùng phông thay thế, dòng sát hơn.

## Details (English)

### Branch and patches

The work is on branch `fix/docx-import-perf` in `/home/wt-docx-perf`.

- 184bc2f adds `hst-sw-findall-no-match-crash.patch`, `hst-docx-endnote-position-export.patch` and `hst-writer-cjk-default-font.patch`. It also changes the template generator, so `scripts/templates/writer_styles.py` now writes `style:font-name-asian`, and adds tests.
- b84343d adds `hst-writerfilter-merge-split-runs.patch`.

All patches are appended at the end of `patches/libreoffice/series`. Checks on the series:
- `fresh-apply2.sh` exits 0, and `--check` reports 0 unapplied patches.
- `tests/unit/test_patch_series_complete` and `test_apply_patches_check` pass.
- `tests/unit/test_templates*` passes 17/17, including one new test.

Other changes:
- New runtime test `tests/runtime/check-docx-word-interop.py`.
- East Asian font checks added to `check-defaults.py` and `defaults_new_documents.py`.
- One row added to `docs/SHORTCUTS-MSOFFICE.md`.

Scratch files are in `/data/hst-agents/docx-perf/`.

### 1. Word-saved Vietnamese .docx files open slowly

Evidence:
- Reproduced on the batch4 deb: `perf-300.docx` loads in 0.57 s, and the Word-saved `perf-300-a-unchanged.docx` loads in 5.2 s.
- `perf record --call-graph dwarf` shows no quadratic path. The cost is linear, about 23 µs per run over 204k runs.
  - Parsing takes 68 % of the samples.
  - `DomainMapper_Impl::appendTextPortion` takes 38 %.
  - `SwXText::appendTextPortion` takes 29 %. For every run it creates a cursor (`getEndImpl` plus destruction, 10 %), an `SwXTextRange` with a UNO bookmark (`makeMark`, 6 %), a `DocInsertStringSplitCR` call (6 %), a `DontExpandFormat` call (2.7 %) and an undo group.
  - The rest is the OOXML tokenizer's per-element work.
- The runs Word writes have no `w:rPr`. They are `<w:r><w:t>K</w:t></w:r><w:r><w:t>ế</w:t></w:r>…`.

Hypotheses were tested on HST4 with Word 16.0.15601, run as a kiemtra session task. The test file was a plain 400-paragraph HST text with 400 runs. Each variant was re-saved by Word and the runs in `document.xml` counted:

| Variant | Runs after Word | Verdict |
|---|---|---|
| HST default (East Asian font Noto Serif CJK SC, lang eastAsia zh-CN, compat 12) | 50,830 | reproduces |
| lang eastAsia vi-VN or en-US | 50,830 | not the language |
| compat 15 or 14, or the "Office Open XML Text" filter | 50,830 | not the compat mode |
| Word-native document with the same text (and with compat forced to 12) | 400 (401) | |
| Word-native fontTable, CTL font TNR, or bidi lang ar-SA | 50,830 | not these |
| East Asian font Times New Roman | 1,203 (Word's normal 255-character pieces) | the cause |
| East Asian font SimSun or Arial | 50,830 | any other East Asian font splits |
| Run font Arial in ascii/hAnsi only, East Asian TNR | 1,205 | users changing the Latin font is fine |
| Run font Arial in all three slots | 50,835 | |
| New HST document with DefaultFontCJK = TNR | 1,203 | the fix works |

The split does not show on screen: Word's PDF embeds only TimesNewRomanPSMT either way. It does slow Word's own PDF export: 23 s with the split runs, 7 s without.

Why HST writes a different East Asian font:
- On a Vietnamese system, `MsLangId::resolveSystemLanguageByScriptType` falls back to zh-CN for Asian script.
- `VCL.xcu` CJK_TEXT then resolves to Noto Serif CJK SC on Linux and NSimSun/SimSun on Windows.
- HST templates set only `style:font-name`, so documents made from them get DejaVu Sans as the East Asian font.
- Unrelated, but worth a separate decision: the HST default .docx filter "MS Word 2007 XML" is labelled "Word 2007" in LO 26.8 and writes compat 12.

Fixes:
- `hst-writer-cjk-default-font.patch`: `Writer.xcs` sets DefaultFontCJK Standard/Heading/List/Caption/Index to Times New Roman. The templates set the East Asian font to the text font.
- `hst-writerfilter-merge-split-runs.patch` changes DomainMapper and DomainMapper_Impl.
  - Text from consecutive runs is buffered when the text is plain (no control characters, open field, comment, redline, deferred page or column break, or SDT), the properties are equal and the `XTextAppend` is the same. One `appendTextPortion()` call then inserts the whole buffer.
  - The buffer is flushed first by every other DomainMapper stream entry point and by every non-plain insertion path.
  - Runs that have their own `w:rPr` flush through the sprm handler, so they are still inserted one by one.

Load times were measured with a private `libsw_writerfilterlo.so` built by `scripts/build-wf.sh`. It is built from fresh-apply sources and linked with `-z defs` against the batch4 deb. Each figure is the fastest of 7 hidden loads, with soffice CPU time in brackets. The load average was 13–18, so medians are noisy.

| File | Runs | Before | After |
|---|---|---|---|
| perf-300.docx (HST original) | 4,146 | 0.47 s (0.57) | 0.47 s (0.56) |
| perf-300-a-unchanged.docx (Word re-save) | 204,224 | 4.97 s (5.08) | 1.45 s (1.56) |
| viet-hst.docx (HST) | 400 | 0.09 s | 0.09 s |
| viet-hst-word.docx (Word re-save) | 50,830 | 1.15 s (1.23) | 0.52 s (0.66) |
| viet-hst-cjktnr-word.docx (font fix, then Word) | 1,203 | 0.11 s | 0.12 s |
| viet-word-native.docx | 400 | 0.08 s | 0.09 s |

With both fixes, a new HST document re-saved by Word opens about as fast as the original. Documents already split open 2.2 to 3.4 times faster. What remains is the tokenizer cost, about 7 µs per run.

Regression check for the import change:
- I took the 2,123 .docx and .rtf files under `sw/qa/extras/{ooxmlexport,ooxmlimport,rtfexport,rtfimport}/data` and `sw/qa/writerfilter/*/data` and converted each to .odt with both libraries.
- 2,117 converted with both; 6 fail with both.
- After normalisation, `content.xml` and `styles.xml` are identical for all 2,117. The normalisation masks annotation and fieldmark counters (the new code creates fewer UNO marks), list xml:ids, `ct<pointer>` IDs, date and time fields, and the random paragraph rsid.
- The runtime split-run checks pass on both: text, the bold run, and the position of a bookmark between runs.

Rendering effect of the CJK default, tested on this Linux host, which has no TNR (Liberation Serif substitutes; script `cjk-render.py`):
- A new Vietnamese-only document gives the same 8 pages and identical `pdftotext -bbox` positions for every word.
- A new document with real Chinese and Japanese text still shows the glyphs, through fallback to Noto Serif CJK. The heading CJK changes from Noto Sans CJK Bold to Noto Serif CJK Bold. Lines get tighter: 3 pages become 2, and page 1 goes from 58 to 66 lines. The East Asian size stays 10.5 pt.
- Existing documents keep their stored East Asian font under the new default. I checked an .odt (Noto Serif CJK SC), a .docx with `w:eastAsia` (Noto Serif CJK SC), a .docx made from an old HST template (DejaVu Sans), and the old template itself (DejaVu Sans).
- The only existing files that change are .docx files whose `docDefaults` name no East Asian font: the font goes from Noto Serif CJK SC to TNR. Word always names one, either explicitly or through the theme.
- Documents made from the new templates behave like new documents. CJK text typed into them uses fallback glyphs and tighter lines.

### 2. findAll() aborts the office

- Reproduced with `scripts/findall.py` on a hidden .odt: `findAll("a")` returns 6 results, while `findAll("zzzz")` and `findAll("HST_CITATION")` abort. The abort only happens when nothing matches.
- Stack: `SwXTextDocument::findAll` → SIGSEGV at libswlo+0x9a814f → `Application::Abort`.
- With no match, the code calls `SwXTextRanges::Create(nullptr)`. `GetCursor()` returns `&(*m_pUnoCursor)`, which dereferences null, so the optimiser drops the null check in `MakeRanges()`.
- No HST patch touches `unoobj2.cxx`, `unotxdoc.cxx`, unosrch or swcrsr; I checked with grep over the series.
- Upstream fixed this as tdf#173585 (core d0d4b02157, 2026-09-22), which is after 26.8.1.1. I backported it.

### 3. Word cannot reopen its .doc of an HST .docx with an endnote

Each .docx was saved as .doc in Word, then reopened:

| Input | Reopen |
|---|---|
| HST only-endnote-plain.docx (sectEnd in footnotePr and endnotePr, in settings and in sectPr) | FAIL |
| pos removed from footnotePr only | FAIL |
| pos removed everywhere | OK |
| pos only in settings.xml | OK (end of section) |
| pos only in sectPr | FAIL |
| New HST document with endnote and footnote, first save | OK |
| Same document reopened in HST and saved again | FAIL |
| Word-native document, also with Endnotes.Location = end of section (Word writes pos only in settings) | OK |
| Word-native document with endnotePr pos sectEnd injected into sectPr | FAIL |

The trigger is an endnote placement inside `w:sectPr`. This is a Word bug: Word's own file fails the same way.

HST still should not write that element, and it does so because of a detection error:
- `WriteFootnoteEndnotePr()` writes sectEnd for footnotes and for endnotes, in settings and in every sectPr, whenever `GetSections()[0]` collects endnotes at its end.
- After a .docx import, `GetSections()[0]` is the node-less "Endnote" section that `SwEndNoteInfo::GetSwSection()` creates for continuous endnotes.
- As a result, every reopened document that has an endnote got the element.
- The .doc export (DOP epc) has the same detection error.

The fix writes the endnote placement only in settings.xml, taken from the first section that has a node. Footnotes never get it, and the .doc export skips node-less sections the same way.

Verified with a private `libmswordlo.so` (`scripts/build-ms.sh`, built with clang 18 because gcc 13 objects mismatch the deb's constructor ABI):
- All 8 endnote and footnote checks of the runtime test pass. They fail on the base build.
- In Word, the re-saved only-endnote-plain, citations-ext and reopened-and-saved notes documents all reopen as .doc.
- A document whose section really collects endnotes keeps "end of section" (enLoc=0).

### Verification on the real build

The Linux deb for b84343d is queue job q261113-161426-8d4d (`/data/hst-build-queue/out/q261113-161426-8d4d/`), extracted to `/data/hst-agents/docx-perf/final`.

- `tests/runtime/check-docx-word-interop.py`: 16/16 pass, including `findAll('zzzz') = 0`, office exit code 0, the endnote checks, the split-run checks and the East Asian font check. On the batch4 deb the same test fails 8 checks and aborts in findAll.
- `tests/runtime/check-defaults.py`: failed 0. DefaultFontCJK Standard and Heading = TNR, the new document's Asian font is TNR, and docx docDefaults have `w:eastAsia="Times New Roman"`.
- New document (`make-viet.py`) and document from the new `ke-hoach.ott`: docDefaults `eastAsia` = Times New Roman in both. After a Word re-save on HST4:

| Document | Runs before Word | Runs after Word |
|---|---|---|
| New plain text | 400 | 1,203 (no per-letter split) |
| New-template document | 26 | 22 |
| Old-template document | 26 | 126 |

- Load times on the real build. Load average was 30–47, so only the minimum and CPU time are meaningful:

| File | batch4 | Fixed build |
|---|---|---|
| Word-saved thesis | 5.40 s (CPU 5.53 s) | 1.36 s (CPU 1.46 s) |
| Word-saved plain text | 1.47 s | 0.48 s |
| New-build document after Word | — | 0.10–0.14 s CPU |

- Converting the thesis with batch4 and with the fixed build gives the same `content.xml` except two `style:font-face` declarations: the unused Noto CJK faces now get generic "roman" instead of "system".
- Endnote checks in Word on HST4: four .docx files re-saved by the fixed export reopen as .doc. Before the fix, three of these four failed.

Pitfall: a crashed or killed office leaves `.~lock.<file>#` next to the sample. Hidden `loadComponentFromURL` then silently returns None. Remove the locks before timing runs.

### Environment and cleanup

On HST4, Word ran only in kiemtra's own session through temporary scheduled tasks; the `ui` verb was never used. All tasks were unregistered, no WINWORD is left running, and no owner process was touched. Locally, I stopped every soffice I started.

### 4. Export rule for documents without CJK text (owner decision 19:16)

The rule is in commit eb1865a, `hst-docx-east-asian-font-without-cjk-text.patch`, appended after the import patch.
- `DocxExport::HasEastAsianText()` scans every text node once. That covers body, headers and footers, footnotes and endnotes, and frames. It looks for Han, Kana and Hangul code points: U+1100–11FF, 2E80–2FDF, 3040–31FF, 3400–4DBF, 4E00–9FFF, A960–A97F, AC00–D7FF, F900–FAFF, FF65–FFDC and 20000–3134F.
- If no such character is found, `DocxAttributeOutput::CharFont` writes `w:eastAsia` equal to the Latin font of the same docDefaults, style or run, and `CharFontCJK` writes nothing.
  - A theme `eastAsiaTheme` attribute is dropped when its resolved font no longer matches, which follows the existing grab-bag rule.
  - An element that only set an East Asian font now inherits from its parent, so it also ends up equal to the Latin font.
- Documents that have CJK text are exported unchanged.
- The document model is not touched. The .doc export uses its own attribute output and is unchanged. compatibilityMode 12 is unchanged.
- fde3f73, requested by the coordinator, closes the scan gap. The scan now also covers comments (`SwPostItField` text and text object) and the text of every drawing shape and text box on the draw page, including shapes inside groups. A document whose only CJK text is in a comment or a shape now keeps its East Asian fonts. Chart titles inside embedded chart objects are still not scanned: reaching them means loading the OLE model, so it is not cheap.

Checks:
- `fresh-apply2.sh` exits 0.
- `scripts/check-authored-lines.py` reports 0 failures. The runtime test was split into `check-docx-word-interop.py` (197 lines) and a new helper `docx_word_interop_samples.py`.
- Both changed sources pass a clang syntax check.
- Built only through the queue: q261113-213614-327a, deb at `/data/hst-build-queue/out/q261113-213614-327a/`.
- `check-docx-word-interop.py` on that build: 19/19 pass. The two new checks:
  - A Vietnamese document whose Standard style has Noto Serif CJK SC and whose run has SimSun exports no CJK East Asian font, and every eastAsia equals its ascii.
  - The same document with Chinese text keeps Noto Serif CJK SC and SimSun.
  - On the previous build (b84343d) the first check fails and the second passes.
- On build q261113-213614-327a, the runtime test also gained a case with Chinese text only in a comment and a case with Chinese text only in a drawing rectangle. Both fail there, which shows the gap.
- fde3f73 was built through the queue at prio 65 (q261113-221104-9f5f). On that build the runtime test passes 21/21, including the body, comment-only and shape-only CJK cases and the Vietnamese-only case.
- Documents without CJK text export the same `w:rFonts` as on eb1865a for all five round-trip samples (md5 of all rFonts in styles.xml and document.xml). Behaviour for non-CJK documents is unchanged, so no new Word round trip was needed.

**Word round trip on HST4** (Word 16.0.15601 in a kiemtra session task, synthetic documents under C:\hst-test, cleaned up afterwards). Each document was exported to .docx by the base build (b84343d) and by the new build (eb1865a), then saved again by Word:

| Document (old = made with the batch4 deb) | East Asian font in HST export, base → new | Runs exported by HST | Runs after Word, base | Runs after Word, new | Single-letter U+1Exx runs after Word, base → new |
|---|---|---|---|---|---|
| old-template.odt (from old `ke-hoach.ott`, 120 Vietnamese paragraphs) | DejaVu Sans → Times New Roman | 146 | 9,722 | **302** | 4,732 → **0** |
| old-blank.odt (old default font) | Noto Serif/Sans CJK SC → Times New Roman | 121 | 9,599 | **280** | 4,680 → **0** |
| old-chinese.odt (same, plus one Chinese sentence) | Noto Serif/Sans CJK SC → unchanged | 122 | 9,609 | 9,609 | 4,680 → 4,680 |
| viet-hst.docx (old plain .docx, 400 paragraphs) | Noto CJK → Times New Roman | 400 | 50,830 | **1,203** | 24,901 → **0** |
| perf-300.docx (300-citation thesis) | Noto CJK → Times New Roman | 4,146 | 204,051 | **6,710** | 99,000 → **0** |

The document with Chinese text keeps its CJK fonts after Word as well: Word's styles.xml still has Noto Serif CJK SC and Noto Sans CJK SC. As decided, such documents are still split by Word.

**sw/qa regression.** The 1,602 `.docx` files from sw/qa were exported to .docx by both builds; 1,470 converted with both. I compared document, styles, headers, footers, footnotes, endnotes and numbering after normalising rsids, dates, generated names and OLE object IDs:
- 362 are identical.
- 1,107 differ only in the East Asian font attributes. That covers `w:eastAsia`, dropped `w:eastAsiaTheme`, and run `<w:rFonts>` that only carried an East Asian font and are now omitted.
- One file, tdf118701, also gains `w:asciiTheme`/`w:hAnsiTheme="majorHAnsi"` on one run. That is the same theme Calibri Light it already resolves to; it now gets written because attributes are added in a different order.
- 7 documents have CJK text in the body. Their `w:rFonts` are byte-identical between the two builds.

The import was already checked on 2,117 files in section 1. This patch does not touch the import.

### Unresolved questions

1. HST's default .docx filter is "MS Word 2007 XML", which LO 26.8 shows as "Word 2007" and which writes compatibilityMode 12. Kept unchanged as decided.
2. Only Word 16.0.15601 was tested. Other builds may split differently.
3. Chart titles and other text inside embedded objects are not part of the CJK scan. A document whose only CJK text is a chart title would have its East Asian font replaced by the Latin one.
4. The endnote placement in `w:sectPr` is a Word .doc bug. It is still worth reporting upstream to LO, together with the misdetection of the node-less endnote section in `WriteFootnoteEndnotePr` and `wrtww8`.

Status: DONE
Summary: All three issues are fixed and verified on real builds. With the owner's export rule, an old-template Vietnamese document exported by HST and saved by Word no longer splits into one run per letter (9,722 → 302 runs; the thesis 204,051 → 6,710). Documents with Chinese text keep their CJK fonts, and the sw/qa export comparison shows only the intended East Asian font changes.
Concerns/Blockers: none blocking. Chart titles inside embedded objects are not scanned for CJK text (unresolved question 3).
