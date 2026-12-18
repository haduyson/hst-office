# Phase 01 (T1): HST PDF colours, the Draw watermark and a clear reason for invalid signatures

**Stream:** S1 (PDF). **Depends on:** nothing; it starts on D1. **Agent wall-clock:** 6–8 h in total.
**Builds:** 3–4 local incremental builds (vcl, sdext, xmlsecurity), then CI cycle C1.

## Context
- Diagnosis: `plans/reports/debugger-261107-1006-red-stamp-turns-blue.md` (root cause proven at runtime).
- Viewer call: `patches/libreoffice/hst-pdf-viewer.patch:2163` `createBitmap(nWidth, nHeight, /*nAlpha=*/0)`.
- Mislabelled conversion: upstream `vcl/source/pdf/PDFiumLibrary.cxx:1655`, where the `BGRx` case reads `N32BitTcRgbx`.
- Draw watermark: `sdext/source/pdfimport/tree/drawtreevisiting.cxx:944` (text alpha dropped) and
  `sdext/source/pdfimport/pdfiprocessor.cxx:664` (the last glyph line gets its z-order at `endPage`).
- Signature check: `xmlsecurity/source/helper/pdfsignaturehelper.cxx:413-470`, `svl/source/crypto/cryptosign.cxx:1887`
  (the certificate is recorded before the digest check), `:1958` (`NSS_CMSSignerInfo_Verify`).
- The viewer UI lives in `xmlsecurity/source/hstpdf/*`, its strings in `xmlsecurity/inc/strings.hrc` and
  `translations/source/vi/xmlsecurity/messages.po` (all added by `hst-pdf-viewer.patch`). The File panel shows
  the same "Chữ ký số không hợp lệ" text (`hst-file-backstage.patch:613`, `translations/source/vi/sfx2/messages.po`).

## Files owned by S1 (no other stream edits them during the week)
- New patches, sent to S0 for appending to `series`:
  - `hst-pdfium-bgrx-colour.patch`: the one-line fix in `PDFiumLibrary.cxx` and a test in `vcl/qa/cppunit/PDFiumLibraryTest.cxx`.
  - `hst-pdfimport-text-opacity-order.patch`: `drawtreevisiting.cxx`, `pdfiprocessor.cxx` and an sdext unit test.
  - `hst-pdf-signature-reason.patch`: `pdfsignaturehelper.cxx`, `cryptosign.cxx`, `xmlsecurity/source/hstpdf/*`,
    `xmlsecurity/inc/strings.hrc`, `translations/source/vi/xmlsecurity/messages.po`, and, if the File panel reads the same
    status, `translations/source/vi/sfx2/messages.po`.
- `tests/runtime/check-pdf-viewer.py`, `tests/runtime/pdf_samples.py`, `tests/runtime/check-digital-signature.py`,
  `tests/runtime/signature_verify.py`, `tests/runtime/signature_pki.py`.

## Steps
1. **Blue stamp.** Change `N32BitTcRgbx` to `N32BitTcBgrx` in the `BGRx` branch. Add the CppUnit test: a red fill in
   a BGRx bitmap stays red, for both `nAlpha=0` and `nAlpha=1`. Keep `hst-pdf-viewer.patch` byte-identical; the fix is a
   new appended patch. Also file the one-liner upstream (gerrit), which is not a release blocker.
2. **Red-stamp runtime check.** Add a red-pixel probe to `check-pdf-viewer.py` (a screenshot of the page area, red > blue)
   for the 4 real workflows from the report: a scanned JPG stamp, a PNG stamp with alpha, a scanned page and pure red text.
   Check each before and after signing a copy, and include the thumbnails.
3. **Draw watermark.** Write text alpha as `loext:opacity`. Flush the pending glyph line (`processGlyphLine()`) before
   images and polygons get a z-order. Run the whole `CppunitTest_sdext_pdfimport` suite plus a before/after render of
   `pdf_samples.py` to catch z-order regressions.
4. **Signature reason.** Keep the signer and signing time from the CMS even when the digest fails, which fixes
   `Signer` being null for 5 of the 6 signatures. Classify the failure:
   - **rewritten after signing:** the ByteRange ends past EOF, or the ByteRange gap has no hex `/Contents`.
     Message: "Tệp đã bị thay đổi sau khi ký, có thể do hệ thống tải về thêm hình mờ; hãy lấy bản gốc từ người gửi."
   - **content changed** (digest mismatch, structure intact), **signature broken** (CMS invalid), **untrusted certificate**
     (keeps today's wording).
   - The status (valid or invalid) must never change; only the explanation is new.
5. Fixtures come from pyHanko with a throwaway key (the report's `encsign/` recipe): valid, valid and encrypted,
   incremental tamper, full rewrite with a watermark, and ByteRange past EOF. Use a copy of the owner's `filekyso.pdf`
   read-only, and do not commit it.

## Verification
- `make CppunitTest_vcl_pdfium_library_test` (or the module's existing PDFium test target) and
  `CppunitTest_sdext_pdfimport` pass.
- `check-pdf-viewer.py` shows red for all 4 workflows, on screen and in thumbnails. Printing goes through the same bitmap
  path; one print-to-PDF check is enough.
- `check-digital-signature.py`: the 5 fixtures give the expected verdict **and** reason; valid files are still valid.
- Owner, on real machines (phase 07 checklist): opens `filekyso.pdf` and the red-stamp sample on Windows and Mac. The stamp
  is red and the reason text is shown.

## Risks
| Risk | L × I | Mitigation |
|---|---|---|
| The conversion fix changes other callers of `BGRx` | L × M | Upstream never reaches the branch (report). The unit test covers both alpha modes |
| The z-order change in sdext breaks other PDF imports | M × M | Full sdext suite plus a before/after render of the sample corpus. If it regresses, ship only the opacity part and keep the z-order bug as a known issue (owner informed) |
| The reason text implies a forgery or hides one | M × H | The verdict logic is untouched. The classifier only adds text, and tests pin verdict + reason per fixture |

## Rollback
Append a reverse patch for the failing item (series stays append-only, committed patches unchanged). Each of the three
patches is independent.
