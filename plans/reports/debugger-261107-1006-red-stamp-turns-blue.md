# Red stamp turns blue: HST PDF swaps the red and blue channels (beta.5 regression)

Date: 2026-11-07 (Asia/Saigon). Release: HST Office 1.0.0-beta.5 (tag `v1.0.0-beta.5` = 5e49d28). The source tree under investigation (`upstream/libreoffice`) matches the tag; `hst-pdf-viewer.patch` is unchanged since then.

## Summary

- **The stamp colour in the file is correct.** The red channel stays red in the file, before and after signing, in HST signing and in the owner's iText-signed file alike. Only the display is wrong.
- **The owner's file really has invalid signatures; HST is not giving a false alarm.** All 6 CMS signatures are genuine, but the file was rewritten after signing (one revision, re-encrypted, a viewer watermark added at 15:48:24, 8 minutes after the last signature), so no signature matches the bytes any more. HST, poppler and pyHanko agree. A validly signed AES-encrypted control file is reported valid by HST. See "Follow-up 1".
- **Every realistic stamp workflow shows blue in HST PDF, and only there.** Tested: a scanned JPG stamp and a PNG stamp with alpha in a .docx exported to PDF, a fully scanned page PDF, and red text. The signed files stay red, and Writer shows the signed .docx red. See "Follow-up 2".
- **Symptom 1: red shows as blue.** HST PDF, the viewer that is new in beta.5, converts the PDFium page bitmap with the R and B channels swapped. The upstream conversion for PDFium's `BGRx` format is mislabeled as `RGBx`. Upstream never reaches that branch; the HST viewer is the first caller to request a bitmap without alpha. Everything rendered by HST PDF is affected: the screen, thumbnails and printing from HST PDF. Every red becomes blue and every blue becomes red.
- **Symptom 2: the signer's diagonal name sits on top.** This happens only in HST Draw, which was the beta.4 PDF path and is the workaround below. HST PDF draws it correctly, faint and underneath. In Draw there are two upstream sdext pdfimport bugs: text opacity (`ca 0.1`) is dropped, so the text is opaque black, and the last line of text on a page is given its z-order after the signature images.
- **"Some people see blue, others red."** Only HST Office beta.5 users who open the PDF in HST PDF (the default) see blue. Poppler (Evince, Okular, pdftoppm), MuPDF, HST Draw and beta.4 all show red.
- **The two symptoms come from two different paths** (confirmed by the owner, 2026-11-07):

  | Path | Stamp | Watermark |
  |---|---|---|
  | HST PDF (beta.5 default) | blue: beta.5 regression, caused by HST's viewer | correct, faint |
  | HST Draw (beta.4 path) | red, correct | dark and on top: older upstream sdext bug, also in beta.4 |

- **No workaround inside HST Office beta.5 is fully correct.** For viewing and printing, a system PDF viewer is better than either HST path (details under "Workaround" below).

## Repro and evidence

All scripts are in `/tmp/claude-0/-home-office/9b7a3a59-b584-43cf-95a7-4b248497ec7a/scratchpad/redstamp/scripts/`. They ran against a `cp -a` copy of the built instdir on a private Xvfb display :83 with the SoftHSM test PKI from `signature_pki`.

### A. Synthetic stamp (pure #FF0000: RGBA PNG, RGB PNG, JPG)

1. `make_stamps.py` builds the three stamps and a `.fodt` that embeds them. `soffice --convert-to pdf` turns it into `stamps.pdf`, as if a user inserted the stamp and exported a PDF.
2. `repro-hst-pdf-red-stamp.py` opens the PDF in HST PDF and takes a screenshot. It then signs through the viewer's panel (certificate picker, token PIN, visible signature box) and screenshots again. Finally it exports the same document from Writer as a signed PDF.
3. `pdfimages` and `pdftoppm` extract the images and render the pages; `colours.py` counts the pixels.

| Where | Saturated pixels |
|---|---|
| Source PNG/JPG | (255,0,0), JPG (254,0,0); 0 blue px |
| `stamps.pdf` from Writer: `pdfimages` and `pdftoppm` | (255,0,0); 0 blue px |
| **HST PDF on screen, before signing** | **(0,0,255) ×11875; red px 0 on the page**. All three variants: RGBA, RGB, JPG. |
| **HST PDF on screen, after signing** | **(0,0,255) ×21833** |
| HST PDF signed copy `stamps-signed.pdf`: `pdfimages` | (255,0,0) ×51269 per image; `pdfsig`: Signature is Valid |
| Writer export PDF + digital signature: `pdfimages` and render | (255,0,0); valid |
| Same signed file opened in HST Draw (`draw_pdf_import` → PNG) | (255,0,0) ×20613; 0 blue px |

The swap is exact: (255,0,0) becomes (0,0,255). The image format makes no difference, and neither does alpha or JPG compression.

### B. The owner's file `/home/img/filekyso.pdf` (sha256 0b6c7aa2…700d; copy only, `python -I`)

The file comes from Word 2016 and was signed by iTextSharp 5.5.9 and iText 7.2.3. It is AES-encrypted with an owner password only and has 6 `/Sig` widgets.

- **Page 2 structure** (`inspect-signed-pdf-page.py`):
  - The stamp is image obj 212 (991×979, CalRGB, 8-bit SMask). It sits inside the appearance stream of widget `Signature6`: AP/N → /FRM 205 → /n2 201 → /Im1.
  - The diagonal name is the *last* operator block of the page content stream: `q /gs3 gs (ca 0.1) 0 0 0 sc BT /F9 22 Tf <45°> (thaint - 20/10/2026 15:48:24 - thaint ...) Tj ET Q`.
  - Annotations paint over page content, so the correct result is the stamp on top and a 10%-grey watermark underneath.
- **Renders of page 2.** The table gives the average of the saturated pixels in the stamp crop. Script: `render-page2-hst-paths.py`.

| Renderer | Stamp | Diagonal name |
|---|---|---|
| Image data obj 212 | (236,36,71); 0 blue-dominant px | n/a |
| Poppler (pdftoppm) | (215,97,120); 542 red-dominant / 12 blue-dominant | faint, underneath |
| MuPDF 1.28.6 | (213,73,106); 5145 red / 471 blue (the blue is the pen signature) | faint, underneath |
| **HST PDF beta.5** | **(123,103,217); 0 red / 260 blue** | faint, underneath (correct) |
| HST Draw (beta.4 path; option off or "Sửa trong HST Draw") | (229,101,128); 6394 red | **opaque black, on top of the text** |

pdf.js was not tested: `pdfjs-dist` crashed in the Node canvas binding (`munmap_chunk`). That is a tooling problem, not a finding. Chrome and Edge use their own PDFium build with a correct conversion. Adobe was not tested.

## Root cause

### Symptom 1: R/B swap in HST PDF (the reported bug)

`vcl/source/pdf/PDFiumLibrary.cxx:1655` in `PDFiumBitmapImpl::createBitmapFromBuffer()`:

```cpp
case vcl::pdf::PDFBitmapType::BGRx:
    aBitmap = Bitmap(Size(nWidth, nHeight), vcl::PixelFormat::N24_BPP);
    ReadRawDIB(aBitmap, getBuffer(), ScanlineFormat::N32BitTcRgbx, nHeight, nStride);   // wrong: data is B,G,R,x
```

The two byte orders disagree:

- **PDFium:** `fpdfview.h` documents `FPDFBitmap_BGRx` as "4 bytes per pixel, byte order: blue, green, red, unused". `FPDFBitmap_Create(w, h, alpha=0)` returns exactly that format.
- **VCL:** `N32BitTcRgbx` reads byte 0 as red (`vcl/source/bitmap/BitmapReadAccess.cxx:425`, `GetPixelForN32BitTcRgbx`).

The result is that R and B are swapped.

**Trigger: HST.** In `xmlsecurity/source/hstpdf/pdfviewerdocument.cxx:77`, which is `patches/libreoffice/hst-pdf-viewer.patch:2163`, `PdfViewerDocument::renderPage()` calls `pPdfium->createBitmap(nWidth, nHeight, /*nAlpha=*/0)`. That is the only caller in the tree that asks for no alpha. Upstream's callers (`vcl/source/filter/ipdf/pdfread.cxx:80` and `PDFiumLibrary.cxx:1480`) pass `nAlpha=1` and go through the correct `BGRA` branch at `:1668`. That is why Draw, "Insert image" and beta.4 are red.

`renderPage` feeds three things, so all of them are blue:

- the screen and thumbnails: `pdfpageview.cxx:371`;
- printing from HST PDF: `pdfviewerprint.cxx:96`;
- `RenderInkPermille`: `pdfviewerwindow.cxx:916`.

**Upstream status.** LibreOffice core master still has the same line (checked on GitHub on 2026-11-07). It is a latent upstream bug that HST exposes. No HST patch touches `PDFiumLibrary.cxx`, `vcl/source/bitmap` or `sdext`.

**Why the tests missed it.**

- `check-pdf-viewer.py` only measures luminance ink (`GetLuminance() < 200`) on black text.
- The viewer clears the page with white (`0xFFFFFFFF`), which looks the same with R and B swapped.
- Black text also survives the swap.
- No test renders a coloured PDF.

**Platforms.** The code is shared and has no `#ifdef`:

- PDFium's byte order is fixed.
- VCL's `CopyScanline` converts from the declared source format, whatever the native backend is.
- HST PDF is built wherever `ENABLE_NSS` is set or the platform is Windows (`xmlsecurity/Library_xmlsecurity.mk:78`).

So Linux, Windows and macOS (including the M2) are all affected. Linux was verified at runtime; Windows and macOS are inferred from the code.

### Symptom 2: diagonal name on top (HST Draw / sdext pdfimport only; upstream, also in beta.4)

1. **Opacity dropped.** `sdext/source/pdfimport/tree/drawtreevisiting.cxx:944` writes the text style as `fo:color = getColorString(rGC.FillColor)`. The alpha (`FillColor.Alpha` = 0.1 from `/gs3 ca 0.1`) is never written; only shapes get `draw:opacity` (`:872-873`). The text is therefore imported as opaque black.
2. **Wrong z-order.**
   - `PDFIProcessor` buffers glyphs. A text line becomes a frame, and gets `ZOrder = m_nNextZOrder++` (`tree/pdfiprocessor.cxx:237`), only when the next glyph breaks the line (`:317`) or at `endPage()` (`:664`).
   - Images get their ZOrder immediately (`:350`).
   - The watermark is the last text in the page content. Poppler then draws the 4 signature-widget images, and only `endPage` flushes the watermark. It ends up last, on top: the shapes on page 2 are the images at 48 to 51 and then the watermark at 52.

HST PDF itself draws this file correctly. It renders page content first (`FPDF_RenderPageBitmap`, `PDFiumLibrary.cxx:1593`), then the widgets on top (`FPDF_FFLDraw`, `:1598`). `fpdf_formfill.h:1726-1730` says FFLDraw always renders widgets. The `FPDF_ANNOT`/order hypothesis is therefore ruled out for this file.

A separate risk exists, but is not seen in this file. With `flags=0`, HST PDF does not render *non-widget* annotations such as a stamp added as a `/Stamp` or `/FreeText` annotation. It is worth a test case in 1.0.0.

## Eliminated hypotheses

| Hypothesis | Evidence |
|---|---|
| The image is BGR or channel-swapped in the file | Owner file obj 212 is raw (236,36,71). Synthetic stamps stay (255,0,0) after HST signing and after Writer signed export. |
| ICC/CalRGB colour space | The synthetic DeviceRGB stamp swaps exactly the same way. Poppler and MuPDF render the CalRGB image red. |
| PNG alpha / SMask / JPG | All three variants come out exactly (0,0,255). |
| HST PDF signing rewrites images | `signPdf` appends the signature incrementally; the images are byte-identical (`pdfimages -list` matches). |
| Draw "Sign Existing PDF" / pdfium import | `pdfread.cxx:80` uses `nAlpha=1` (the BGRA branch, correct); the Draw render is red. |
| HST PDF draws the watermark on top (FPDF_ANNOT/order) | The screenshot shows it faint and underneath. The z-order bug is only in sdext (Draw). |

## Proposed fix for 1.0.0 (not applied)

**Primary, one line.** Add a hunk to `hst-pdf-viewer.patch`, and send the same line upstream to LibreOffice gerrit:

```diff
--- a/vcl/source/pdf/PDFiumLibrary.cxx
+++ b/vcl/source/pdf/PDFiumLibrary.cxx
@@ PDFiumBitmapImpl::createBitmapFromBuffer
         case vcl::pdf::PDFBitmapType::BGRx:
         {
             aBitmap = Bitmap(Size(nWidth, nHeight), vcl::PixelFormat::N24_BPP);
-            ReadRawDIB(aBitmap, getBuffer(), ScanlineFormat::N32BitTcRgbx, nHeight, nStride);
+            ReadRawDIB(aBitmap, getBuffer(), ScanlineFormat::N32BitTcBgrx, nHeight, nStride);
         }
```

**Alternative, HST-only.** Change `hst-pdf-viewer.patch:2163` to `createBitmap(nWidth, nHeight, /*nAlpha=*/1)` so the viewer takes the correct BGRA branch, the same as Draw. The cost is a 32-bit bitmap with alpha per page, which needs a cache-memory check. Fixing the conversion is preferred because it repairs the root and any future caller.

The fix has **not** been built or run. No build was made, per the brief. The R/B swap is exact and proven at runtime, so the one-line change is low-risk, but 1.0.0 must run the tests below.

**Regression tests**

1. Unit test in `vcl/qa/cppunit/PDFiumLibraryTest.cxx`:
   - `createBitmap(w, h, 0)`;
   - `fillRect(..., 0xFFFF0000)` (ARGB red);
   - `createBitmapFromBuffer()`;
   - assert `GetPixelColor(0,0) == Color(0xFF,0x00,0x00)`.
   - Repeat for `nAlpha=1`.
2. Runtime check in `check-pdf-viewer.py`:
   - generate a sample PDF with a #FF0000 circle (use `make_stamps.py` here);
   - open it in HST PDF;
   - add a `RenderPixel` value to `.uno:HSTPdfInfo` (or take a screenshot);
   - assert that red > blue in the stamp area, before signing and after signing a copy.

**Symptom 2 (upstream sdext, lower priority, file upstream bugs):**

- emit text alpha as `loext:opacity` in the text properties at `drawtreevisiting.cxx:944`;
- call `processGlyphLine()` before giving a ZOrder to images and polygons (`pdfiprocessor.cxx` `setupImage`/`drawPolyPolygon`/`drawMask`), or at `endText()`, so text keeps its stream order.

## Workaround for beta.5

**No workaround inside HST Office beta.5 is fully correct.** HST PDF shows the wrong stamp colour. HST Draw shows the right colour but a dark watermark on top of the text. The signed file sent to other people is **unaffected**; recipients see red.

**Best option for viewing and printing: a system PDF viewer.** Use Evince/Okular on Ubuntu, Preview on macOS, or Edge/Chrome/Adobe Reader on Windows.

- Verified on the owner's file: poppler, which Evince and Okular use, and MuPDF both render the stamp red and the watermark faint underneath.
- Not tested at runtime: Preview, Edge, Chrome and Adobe Reader. Edge and Chrome use their own PDFium build, with a correct conversion.
- Keep signing in HST PDF (or **Tập tin → Chữ ký số → Ký tệp PDF có sẵn...**); the output is correct.

**Inside HST Office, if a correct stamp colour matters more than the watermark,** open the PDF in HST Draw (beta.4 behaviour). This was verified on Linux:

- **One file:** in HST PDF, click **Sửa trong HST Draw**.
- **Always:** **Công cụ → Tùy chọn… → HST Office → Chung**, untick **Mở tệp PDF bằng HST PDF (xem nhanh và ký số)**. The same step is already in help `lam-viec-voi-pdf.html` line 54.

Verified: with the option off, a normal open loads `DrawingDocument`, and the stamp on page 2 of the owner's file is red. Screenshot: `.../redstamp/kyso-draw/draw-visible-page2.png`.

Limitations:

- The diagonal name is drawn dark, on top of the text (symptom 2, as in beta.4).
- HST Draw is not for signing. To sign, use HST PDF as usual or **Tập tin → Chữ ký số → Ký tệp PDF có sẵn...**. The signed file stays red; only the HST PDF display is blue.
- Printing from HST PDF also prints blue. Print from HST Draw or another viewer.
- HST PDF has no setting or mode that renders correctly.

Suggested Vietnamese wording for users:

> "Con dấu chỉ hiển thị sai màu trong HST PDF; tệp đã ký vẫn giữ dấu đỏ, người nhận vẫn thấy dấu đỏ. Để xem và in đúng, tạm thời mở tệp bằng trình xem PDF của máy (Preview trên macOS, Edge hoặc Adobe Reader trên Windows, Trình xem tài liệu trên Ubuntu). Nếu mở trong HST Draw (bấm **Sửa trong HST Draw**), dấu đỏ hiển thị đúng nhưng dòng chữ chéo tên người ký sẽ đậm hơn bình thường. Bản 1.0.0 sẽ sửa cả hai lỗi."

## Follow-up 1: are the owner's signatures valid? No, and HST reports them correctly

The owner suspected a false "Tài liệu này có một chữ ký không hợp lệ". The evidence says it is a **correct** report: the file was changed after it was signed.

**Independent check on the raw bytes.** Script: `verify-pdf-signatures-raw.py` plus an inline pyHanko run. The file has 6 `/Sig` fields; pdfsig also lists 6.

| Field | Signer (CN) | CMS signature over signed attributes | `messageDigest` = SHA-256(bytes now at `/ByteRange`)? | ByteRange end |
|---|---|---|---|---|
| Signature1 (DocMDP P=2, certifying) | Bùi Lê Thủy Tiên | valid | **no** | 437 326 |
| Signature2 | Nguyễn Tiến Thái | valid | **no** | 503 169 |
| Signature3 | Hồ Tường Huy | valid | **no** | 553 032 |
| Signature4 | BAN QLDA … ĐÀ NẴNG | valid | **no** | 597 981 |
| Signature5 | BAN QLDA … ĐÀ NẴNG | valid | **no** | 643 167 |
| Signature6 | BAN QLDA … ĐÀ NẴNG | valid | **n/a: range ends past EOF** | **1 166 855 > file size 1 008 501** |

- **pyHanko 0.38.1** gives the same verdict for all 6. endesive 3.0.4 was installed but not needed, because the raw check and pyHanko already agree.: `intact: False`, `valid: True` (the cryptographic signature itself is fine), and `total_revisions: 1`. The certificate-path errors only mean there is no VN root CA in the test trust store.
- **What the CMS check proves.** Each signer really signed something; nobody forged a signature blob.
- **Why the document no longer matches:**
  - **No incremental revisions.** A file signed 6 times by appending must keep 6 or more revisions. This one has 1 xref stream, 1 `startxref`, 1 `%%EOF` and an `/ObjStm`, so it was rewritten as a whole and re-encrypted (AESV2, owner password only).
  - **The `/Contents` hex string is gone from the signed gaps.** Each `/ByteRange` gap in the raw file should hold a `<…>` hex string. It now holds binary data.
  - **Signature6's range points 158 KB past the end of the file.**
  - **The rewrite came after signing.** The page-2 watermark text is `thaint - 20/10/2026 15:48:24`. That is user "thaint" (the account of signer 2's e-mail `thaint@…`) plus a time 8 minutes after the last signature (15:40:17). It is a per-download viewer watermark, typical of an e-office / document-management system, and adding it rewrote the file.
  - **DocMDP does not apply.** Signature1 certifies with DocMDP P=2, which allows form filling and further signing. That would have permitted later *incremental* signatures, but no permission makes a full rewrite or new page content valid.
- **Verdict.** All 6 signatures are invalid *for this file*. The originals were very probably valid before the system added the watermark.

**What HST does, all correct:**
- **HST PDF:** "Chữ ký số không hợp lệ", 6/6 invalid.
- **UNO `verifyDocumentContentSignatures`:** `valid: false` for all 6.
- **Code path:**
  - `PDFSignatureHelper::ReadAndVerifySignatureSvStream` (`xmlsecurity/source/helper/pdfsignaturehelper.cxx:413-470`) reads the signatures through PDFium.
  - `svl::crypto::Signing::Verify` hashes the ByteRange of the raw stream and calls `NSS_CMSSignerInfo_Verify` (`svl/source/crypto/cryptosign.cxx:1958`), which fails because the digest differs.
- **Poppler's "Digest Mismatch"** is the same correct result.

**Encryption is not the cause.** I made an AES-128, owner-password-only PDF and signed it twice incrementally with pyHanko and a throwaway key (`encsign/enc-signed2.pdf`):
- pdfsig: both signatures "Signature is Valid".
- HST API: `valid: true` ×2.
- HST PDF: "Đã ký, chưa xác thực được chứng thư số" ×2. "Untrusted" is expected for a self-signed test certificate.

So HST does not raise a false alarm on encrypted signed PDFs.

**Suggested 1.0.0 improvement (UX, not a verification bug).** Government users get files that intermediary systems watermark. "Không hợp lệ" alone reads like forgery. HST PDF could:
- show the signer name and time from the CMS even when the document digest fails (today the UNO result has `Signer = null` for 5 of the 6);
- explain the reason in Vietnamese, for example "Tệp đã bị thay đổi sau khi ký (có thể do hệ thống tải về thêm hình mờ). Hãy lấy bản gốc từ người gửi.";
- treat a ByteRange that ends past EOF, or a missing hex `/Contents` in the gap, as "the file was rewritten".

## Follow-up 2: real stamp workflows (Linux, beta.5 build copy)

Inputs come from `make-scanned-stamp-inputs.py`:
- a photo-like scanned stamp JPG: ink about (214,32,48) with patchy density and noise on off-white paper (246,242,230), no alpha;
- the same stamp as a PNG with alpha;
- a full A4 page scan as one JPG with grey text lines and the stamp;
- a Writer document with both stamps and **pure red #FF0000 text**, saved as **.docx** and exported to PDF.

Session script: `stamp-workflows-and-verify.py`. Measurement script: `red-blue-dominance.py`, which counts ink-like pixels where R is more than 60 above G and B ("red") or B is more than 60 above R and G ("blue").

| Workflow | Signed file (pdfimages + pdftoppm) | HST PDF on screen, before and after signing |
|---|---|---|
| Scanned JPG stamp (no alpha) in .docx → PDF → signed in HST PDF | red 53 041 px, avg (217,93,101); blue 0; pdfsig valid | **blue**; the paper turns cool grey-blue |
| PNG stamp with alpha in .docx → PDF → signed in HST PDF | red 67 517 px, avg (209,33,49); blue 0 | **blue** |
| Pure red text in the same PDF | render red | **blue** |
| Whole scanned page (one JPG/DCT image) → signed in HST PDF | red 32 823 px, avg (213,92,99); blue 0; pdfsig valid | **blue**: red 0, blue 5 903 px, avg (88,89,198) |
| The .docx itself signed in Writer (OOXML signature) and viewed in Writer | n/a | **red**: 17 209 red px, avg (233,77,82); the 618 blue px are the HST UI accent |

- **Every red pixel is affected in HST PDF,** not only stamps: images (JPG and PNG, with and without alpha), page-sized scans and red text all turn blue. Light colours shift too, so off-white paper looks bluish. This fits a channel swap of the whole page bitmap, not a per-image problem.
- **Writer, Sheets and Slides are unaffected.** They draw document images through VCL, not through the PDFium bitmap path.
- **"Ít nhất một chữ ký có vấn đề: tài liệu chỉ được ký một phần"** appears right after signing the .docx. It is not new: it is the known upstream OOXML convention (`plans/reports/digital-signature-261031-0700-usb-token.md:40`).

The one remaining orange cluster in the screenshots, (228,98,27), is the welcome dialog's Slides icon and identical in every shot, so it is UI, not page content.

## Timeline

- beta.4: no HST PDF (0 matches in the `v1.0.0-beta.4` series). PDFs open in Draw, so the stamp is red and the watermark is on top.
- 6fb732e, 89818e5, 5e10a6c: HST PDF added. It renders through `createBitmap(..., nAlpha=0)`, which hits the latent `BGRx` → `Rgbx` bug, so the stamp shows blue.
- beta.5 (5e49d28): HST PDF is the default PDF opener, so users see a blue stamp.

## Unresolved questions

- Windows and macOS were verified by code, not at runtime. A 1-minute check on the owner's Mac would confirm: open `filekyso.pdf` in HST PDF and look for a blue stamp.
- The fix build and test have not run. They are needed before 1.0.0.
- Who rewrote the owner's file after signing? The evidence points to the system the file was downloaded from (a per-user watermark "thaint - 20/10/2026 15:48:24" plus re-encryption), but only the sender's side can confirm it. Get an original copy straight from the signer or the e-office system's "tải bản gốc".
- Why HST's UNO verification result has no `Signer` for signatures 1-5 of the owner's file (signature 6 has one). The certificate is recorded before the digest check (`svl/source/crypto/cryptosign.cxx:1887`), so the name is lost later, in the conversion to `DocumentSignatureInformation`. Not traced.
- Should HST PDF render non-widget annotations (`FPDF_ANNOT`)? Some Vietnamese signing tools may add the stamp as a `/Stamp` annotation. It needs a sample file.
