# Signing owner-password-only PDFs with restrictive permission bits

Date: 2026-11-07. Test case: Standard handler V4/R4 AESV2-128, empty user password, P = -1324.

## Outcome

P = -1324 decodes to bits 3, 5, 10 and 12 set (plus reserved bits 7 and 8). Bits 4 (modify), 6 (annotations and forms), 9 (fill existing fields, including signature fields) and 11 (assemble) are clear. Under ISO 32000-1 that means a user-level opener may neither create a signature field nor fill an existing one.

The mainstream end-user signing apps (Adobe Acrobat and Reader, Foxit, macOS Preview) honour these bits. They grey out or block signing and point the user to the permissions (owner) password. Low-level libraries and some open-source viewers (pyHanko, PDFBox, poppler/Okular, qpdf) do not enforce the bits when signing. iText is the exception among libraries: by default it refuses any write unless the file was opened with the owner password.

**Recommendation: A (refuse with a clear message), with an "Enter permissions password" path that unlocks signing when the correct owner password is supplied.** Do not choose B or C.

## 1. Spec (ISO 32000-1:2008, section 7.6.3, Table 22; text verified from Adobe's hosted copy)

- Section 7.6.3.1: opening with the owner password "should allow full (owner) access". Opening with the user password, "or opening a document with the default password", should allow only the operations granted by P.
- Bit 4: modify contents "by operations other than those controlled by bits 6, 9, and 11".
- Bit 6: add or modify annotations and fill form fields; "if bit 4 is also set, create or modify interactive form fields (including signature fields)".
- Bit 9 (R>=3): "Fill in existing interactive form fields (including signature fields), even if bit 6 is clear."
- Signing therefore maps to two rules:
  - Signing an existing empty signature field needs bit 9 (or bit 6).
  - Adding a new signature field or widget needs bits 4 and 6.
- PDF 2.0 (ISO 32000-2:2020) keeps the same table for these bits. pyHanko's `StandardPermissions` cites Table 22 of ISO 32000-2 with identical values. It also adds bit 13 `TOLERATE_MISSING_PDF_MAC`, which comes from ISO/TS 32004.
- Some sources describe bit 10 as deprecated in PDF 2.0, but I only found that second-hand (an iText KB article citing a draft). The normative 2020 text was not read because it is paywalled.
- On updates, pyHanko's docs state that the standard requires an incremental update of an encrypted file to keep the same encryption, so encryption cannot be removed in an update. HST's signed output must therefore be encrypted again with the original /Encrypt dictionary.

## 2. Comparison table

| App / library | Behaviour with bits 4, 6 and 9 clear (owner password unknown) | Source and confidence |
|---|---|---|
| Adobe Acrobat / Reader | Document Properties > Security shows "Signing: Not Allowed" and the Sign/Certify tools are disabled. Adobe moderators say "nothing you can do from your end" except obtaining the permission password and changing security in Acrobat Pro; Reader cannot change it. Experts say "Signing: Allowed" (bit 9) only permits signing **existing** signature fields; drawing a new signature also requires commenting and changes to be allowed. | Adobe Community threads 2017-2024; helpx "Restrict printing, editing and copying" (Changes Allowed includes "filling in form fields and signing existing signature fields"). High confidence, though Adobe has no KB text stating the exact rule. |
| Foxit PDF Editor / Reader | Honours the permissions. Security Properties shows an "Allow Sign" entry, and Syncfusion support reports it is driven by the form-fill permission. Foxit help says removing security requires the permissions password. | Foxit help (Check PDF Security, v13/v14 Mac); Syncfusion forum 150426. Medium confidence: no Foxit text explicitly says "sign blocked". |
| macOS Preview | Has no PKI digital signing (image signature annotations only). Apple's guide says actions left unchecked "require the owner password", and users report being unable to annotate or sign without it. | Apple Preview guide prvw587dd90f; Apple Discussions. Medium confidence. |
| Chrome / Edge built-in viewers | No PKI signing, so not applicable. | Not verified in source. |
| Okular (KDE, master, Nov 2026) | The "Digitally Sign" action is enabled when `canSign()` is true, meaning a crypto backend exists and pages are present. **No permission check.** Filling existing form widgets is gated by `okToFillForm()`, and the ObeyDRM setting can disable all checks. | Source code: `part/pageview.cpp` (around line 1381), `generators/poppler/generator_pdf.cpp` (`canSign`, `isAllowed`). High confidence. |
| poppler `PDFDoc::sign` | No `okTo*` check in the signing path. It accepts the owner and user passwords. | Source code: `poppler/PDFDoc.cc`, `Form.cc`. High confidence. |
| LibreOffice "Sign Existing PDF" | The signing tokenizer (`vcl/source/filter/ipdf/pdfdocument.cxx`) has **no /Encrypt handling at all**, so encrypted input is effectively unsupported rather than permission-checked. Actual UI behaviour was not tested. | Source code, master. Medium confidence on the user-visible result. |
| iText 7/8/9 | `PdfDocument` throws `BadPasswordException("PdfReader not opened with owner password")` for **any** write, including `PdfSigner`, unless the owner password was supplied or `PdfReader.setUnethicalReading(true)` is set. The P bits themselves are not inspected. iText 5 has the same behaviour via the static `PdfReader.unethicalreading`. | Source code: `kernel/.../PdfDocument.java` (around line 2140), `PdfReader.isOpenedWithFullPermission()`. High confidence. |
| Apache PDFBox | The signing examples (`CreateSignature`, `CreateVisibleSignature*`) check only DocMDP, never the encryption P bits. The API exposes `getCurrentAccessPermission().canFillInForm()/canModify()/isOwnerPermission()`, so the application decides. | Source code, trunk examples. High confidence. |
| pyHanko | Does not consult P when signing. `IncrementalPdfFileWriter` refuses only if the file was not authenticated ("Cannot update this document without encryption credentials"); the empty user password suffices. Its docs call the user/owner distinction "a gentleman's agreement". | Source code and docs, master. High confidence. |
| qpdf | Ignores restrictions ("makes no distinction between which password is used"). Its docs note that restrictions on files without an open password are "solely enforced by the software". qpdf does not sign. | qpdf manual `encryption.rst`. High confidence. |
| VGCA vSignPDF / VGCA Sign Service, VNPT SmartCA and plugin, Viettel MySign, FPT-CA, BKAV, e-office signing modules | **Could not verify.** No official vendor, Ban Cơ yếu, or Bộ TT&TT document found on encrypted or permission-restricted PDFs. Vietnamese guides (FPT Shop, MISA eSign) only say that restricted or "locked after signing" PDFs may fail to sign and advise asking the sender for a new file. Many such tools are probably built on iText/iTextSharp, which would give the owner-password refusal, but that is unconfirmed. | Vietnamese web searches; no primary source. Low confidence. |

## 3. Dominant practice

End-user signing applications refuse. Acrobat is the de-facto reference that Vietnamese guides tell users to check (File > Properties > Security), and it blocks signing outright for this P value. Foxit and Preview behave the same way. The tools that ignore the bits are libraries and a minority viewer (Okular), and in practice they leave enforcement to the application.

## 4. Usual workarounds given to users

1. Ask the sender or owner for an unrestricted copy, or for a copy with "signing existing signature fields" allowed and a pre-placed signature field. This is the most common advice from Adobe, Foxit, Smallpdf, WPS and MISA.
2. Enter the permissions password, if known, and change or remove security (Acrobat Pro, Foxit).
3. Print to PDF (Microsoft Print to PDF or Save as PDF), then sign the new file. This is common in forums, but it creates a new document, destroys any existing signatures, and drops form and structure data. Some reports say it no longer works on macOS Tahoe.
4. Third-party "unlock" tools. Guides warn this should be done only with the owner's authorisation.

## 5. Recommendation for HST Office (ranked)

1. **A: refuse, with a clear message and an owner-password unlock (recommended).** This matches Acrobat, Foxit and Preview, the ISO "should" for user-level access, and iText's default. Implement it per the spec rather than all-or-nothing:
   - Allow signing an existing empty signature field if bit 9 or bit 6 is set.
   - Allow creating a new signature field only if bits 4 and 6 are set.
   - Otherwise refuse with: "This PDF's security settings do not allow signing (Signing: Not Allowed). Ask the sender for an unrestricted copy, or enter the permissions password."
   - If a correct owner password is entered, sign. The output must keep the original encryption.
2. **B: warn and confirm.** This is defensible technically, because pyHanko, PDFBox and Okular sign anyway. However, it departs from what users see in Acrobat. It also produces a signed file that violates the author's declared restriction, which a counter-party could raise when disputing acceptance. Choose it only if the owner explicitly wants Okular-like behaviour.
3. **C: ignore the bits.** Not recommended. It contradicts the dominant UX, and there is no benefit over B.

## 6. Legal and acceptance risk in Vietnam

- I found no Vietnamese regulation or Ban Cơ yếu guidance that addresses P bits. Neither Luật Giao dịch điện tử 20/2023/QH15 nor Nghị định 23/2025/NĐ-CP on chữ ký điện tử appears to cover them, but I did not read the full texts for this point.
- The validity of the signature itself does not depend on the P bits.
- The practical risks are these:
  - The recipient, typically checking in Acrobat or the VGCA/CA verifier, may question a document signed against the sender's restrictions.
  - Print-to-PDF workarounds produce a document that is no longer the original e-office file, and any prior signatures are lost. That matters for documents that must stay traceable to the issued version (Nghị định 30/2020 on công tác văn thư).
- Option A avoids HST becoming the tool that circumvented the restriction.

## 7. Limitations

- I ran no hands-on tests. Acrobat, Foxit and Preview behaviour comes from vendor help and community and expert posts, not from running the -1324 sample.
- Vietnamese CA and e-office tool behaviour is entirely unverified.
- The ISO 32000-2 normative text was not read.
- LibreOffice's user-visible result on encrypted input was not tested. Since HST Office is LibreOffice-based, the signing path likely needs its own decrypt and re-encrypt support no matter which option is chosen.
- I did not check whether Acrobat's signature validation flags signatures added in violation of P.

## Sources

- ISO 32000-1:2008 (Adobe copy): https://opensource.adobe.com/dc-acrobat-sdk-docs/pdfstandards/PDF32000_2008.pdf
- Adobe help, restrict editing: https://helpx.adobe.com/acrobat/desktop/protect-documents/protect-with-passwords/restrict-printing-editing-and-copying-pdfs.html
- Adobe Community: https://community.adobe.com/t5/acrobat-discussions/sign-icon-is-greyed-out/td-p/9462271 ; https://community.adobe.com/t5/acrobat-discussions/unable-to-digitally-sign-pdf/m-p/10189528 ; https://community.adobe.com/t5/acrobat-reader-discussions/digitally-sign-secured-pdf/m-p/12491336 ; https://community.adobe.com/t5/acrobat-discussions/prevent-editing-of-pdf-but-still-digitally-sign-possible/m-p/10128010 ; https://community.adobe.com/t5/acrobat-reader-discussions/why-can-t-i-electronically-sign-a-secured-pdf/m-p/8910071
- Foxit: https://help.foxit.com/manuals/pdf-editor/mac/en-us/v14/Protect_PDF_Files.html ; https://resource-cms.foxit.com/foxit-pdf-editor-for-windows/add-a-password-security ; Syncfusion: https://www.syncfusion.com/forums/150426/is-permission-signfile-missed
- Apple Preview: https://support.apple.com/guide/preview/prvw587dd90f/mac ; https://discussions.apple.com/thread/256233168
- Okular: https://invent.kde.org/graphics/okular (part/pageview.cpp, generators/poppler/generator_pdf.cpp, core/document.cpp)
- poppler: https://gitlab.freedesktop.org/poppler/poppler (poppler/PDFDoc.cc, Form.cc)
- LibreOffice: https://github.com/LibreOffice/core/blob/master/vcl/source/filter/ipdf/pdfdocument.cxx
- iText: https://github.com/itext/itext-java (kernel PdfDocument.java, PdfReader.java)
- PDFBox: https://github.com/apache/pdfbox/tree/trunk/examples/src/main/java/org/apache/pdfbox/examples/signature
- pyHanko: https://github.com/MatthiasValvekens/pyHanko (incremental_writer.py, crypt/permissions.py, docs/cli-guide/encryption.rst)
- qpdf: https://github.com/qpdf/qpdf/blob/main/manual/encryption.rst
- Vietnamese guides: https://fptshop.com.vn/tin-tuc/thu-thuat/pdf-bi-loi-khi-ky-so-212388 ; https://helpesign.misa.vn/knowledge-base/khong-ky-duoc-sau-khi-nhan-duoc-file-pdf-da-ky-truoc-do/ ; https://ctk.thanhhoa.gov.vn/portal/Photos/2019-12-19/65706cc19f1c4b7dTóm%20tắt%20cài%20đặt%20sử%20dụng%20phan%20mem%20ky%20so%20vSingPDF_v3.1.7.pdf

## Unresolved questions

1. How do vSignPDF / VGCA Sign Service, VNPT SmartCA and Viettel MySign actually behave? A hands-on test with the -1324 sample is needed.
2. Does the owner want the owner-password unlock path in v1?
3. Does HST's LibreOffice-derived signing path support encrypted PDFs at all?

Status: DONE_WITH_CONCERNS
Summary: Acrobat, Foxit and Preview block signing when bits 4/6/9 are off, while pyHanko, PDFBox, poppler/Okular and qpdf ignore the bits and iText refuses without the owner password. Recommend A (refuse, with a permissions-password unlock and per-spec bit 9 versus bits 4+6 handling). Vietnamese CA tool behaviour remains unverified.
