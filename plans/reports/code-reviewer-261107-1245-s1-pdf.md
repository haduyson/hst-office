# Code review: branch s1/pdf (PDF colour, Draw import, signature reasons)

Date: 2026-11-07 12:45 (Asia/Saigon). Reviewer: code-reviewer. Scope: `origin/main...origin/s1/pdf` (00b7e7b, 45af523, 7c6b306, e2cf47b), 10 files, +1764/-100. Author report: `plans/reports/fullstack-developer-261107-1130-s1-pdf.md`.
How I checked: I read the diff and the upstream code it relies on (cryptosign.cxx, pdfsignaturehelper.cxx, signaturestate.cxx, digitalsignaturesdialog.cxx, pdfiprocessor.cxx). I ran a patch-order dry run on scratch copies of the touched files. I reproduced the Draw-import change at runtime (scratch profile, nothing left running). I did not build anything. The `/home/office` working tree was not modified.
Scratch: `/tmp/claude-0/-home-office/9b7a3a59-b584-43cf-95a7-4b248497ec7a/scratchpad/review-s1/` (`p/` holds the patches, `t/` the tree with the patches applied, `exp/` the z-order reproduction).

## Verdict check (a): the verdict itself does not change. Confirmed.

- `ReadSignerFromCms` (signature patch, lines 375-394) verifies into a separate `SignatureInformation aCms`. It copies back only X509Datas, stDateTime, ouDateTime, nDigestID and bHasSigningCertificate. `nStatus` and `bPartialDocumentSignature` are never written. All four new call sites (pdfsignaturehelper.cxx after the patch: 505, 511, 521, 531) still `return false`.
- The main path (Verify on the original ranges) is unchanged. Only the `rFindings` fields are added. The ranges are not clamped there, which is correct: clamping the main path could make a too-long signed range match a truncated file and so turn an invalid signature into a valid one. The author avoided that.
- `SignatureIsValid` still comes only from `nStatus` (pdfsignaturehelper.cxx:496). sfx2 `signaturestate.cxx:37` gives BROKEN on any invalid signature. In the standard dialog, the invalid icon wins over certificate validity (`digitalsignaturesdialog.cxx:754`).
- `GetSignatureProblem` only labels. It returns `None` exactly when the status is SUCCEEDED.

No path turns an invalid signature into a valid or partially valid one. The problems are in how the result is presented, below.

---

## Critical / blocking

### 1. [HIGH, trust boundary] The signer name and signing time shown for invalid signatures are not authenticated, are not marked as such, and come with wording that reassures the user

- Where: `hst-pdf-signature-reason.patch` lines 375-394 (`ReadSignerFromCms`) and 677-687 (`pdfviewersigning.cxx` verifySignatures: `aLine = aSigner … — invalid \n why`). Rewritten wording: lines 66-68 and 160.
- Evidence: `cryptosign.cxx:1869-1902` records the CMS signer certificate and the `signingTime` attribute **before** `NSS_CMSSignerInfo_Verify` (:1953). That call is the only check that the signer really signed those attributes. For every invalid signature, the name and time are therefore whatever the CMS claims. They are not checked even against the signer's own signature over the signed attributes.
- Before the patch, most invalid signatures showed `? — <date from /M> — invalid`. After the patch they show `Nguyễn Văn A (Bộ X) — 01/03/2025 10:00 — không hợp lệ`, followed by "Tệp đã bị thay đổi sau khi ký, có thể do hệ thống tải về thêm hình mờ; hãy lấy bản gốc từ người gửi."
- Failure scenario:
  1. An attacker takes the CMS blob from any genuinely signed public document of an authority. Certificates are public, and the blob is copied unchanged.
  2. The attacker writes a forged contract with a signature dictionary holding that blob, and sets `/ByteRange` to anything that does not match: a value past EOF, or non-hex bytes in the gap.
  3. `IsRewrittenAfterSigning` returns true, so the reason is "Rewritten".
  4. HST PDF shows the real authority's name and the real signing time, and says the change was "possibly" just a download-portal watermark.
- The verdict reads invalid, but the UI now hands the attacker the authority's identity and a benign explanation. Before the patch the user saw `?`.
- The brief's requirement that the signer data is "clearly marked unverified" is not met. The only marker is the trailing "không hợp lệ".
- Fix:
  - Label the identity of an invalid signature as unverified, e.g. a new string `STR_HSTPDF_SIGNER_UNVERIFIED` = "Ký bởi (chưa xác minh): %1", used only when `!rInfo.SignatureIsValid`.
  - Prefix the time the same way, or drop it.
  ```cpp
  const OUString aName = rInfo.Signer.is() ? commonName(rInfo.Signer->getSubjectName())
                                           : XsResId(STR_HSTPDF_SIGNER_UNKNOWN);
  OUString aLine = rInfo.SignatureIsValid ? aName
                   : XsResId(STR_HSTPDF_SIGNER_UNVERIFIED).replaceFirst("%1", aName);
  ```
- Wording: the "Rewritten" text is the plan's wording verbatim, so it is a user decision. I am not reversing it here.
  - The concern: the same text is shown for forgeries and for truncated downloads (a 1-byte truncation is classed Rewritten; see the test at patch line 260).
  - Options:
    - (A) keep the wording, but always add the "unverified signer" label;
    - (B) neutral wording: "Tệp đã bị thay đổi hoặc ghi lại sau khi ký nên không thể xác nhận nội dung; hãy lấy bản gốc từ người gửi.";
    - (C) keep the watermark hint only in the tooltip, not in the panel.
  - Owner to decide.

### 2. [HIGH, functional regression] Draw PDF import: a path or image drawn in the middle of a text line now covers the whole line, so highlighted words disappear

- Where: `hst-pdfimport-text-opacity-order.patch` lines 164 and 174 (`pdfiprocessor.cxx:240`, `:325` after the patch).
- What changed: the line takes its z-order at its first glyph, and the glyph line is still **not** flushed when a path or image is drawn. Glyphs after that path stay in the same frame, so they inherit the early z-order and end up underneath it.
- The author says "reserving gives the same stacking result" as flushing. That holds only when the path comes after the last glyph of the line. It is false when the path sits between glyphs of one line.
- Reproduced at runtime:
  - Input: `exp/in/highlight.pdf`, with the content "The quick " Tj, then a yellow `re f` under "brown", then "brown fox" Tj continuing on the same baseline. This is how Writer and Word export a highlighted or shaded word.
  - Converted to fodg with `--infilter=draw_pdf_import`:
    - Patched instdir copy (`scratchpad/s1/inst/instdir`): `frame 'The quick brown fox'` first, then `polygon`. The opaque yellow rectangle is on top and hides "brown".
    - Unpatched shared-tree instdir: `polygon` first, then the frame. The text is visible, which is the old, correct behaviour.
- Failure scenario: a contract exported with a highlighted clause, or with a shaded table cell inside a text run, imports into HST Draw with that text hidden under the fill.
- The corpus diff in the author's report (hop-dong-6, con-dau, trang-quet) had no highlighted runs, so it could not catch this.
- Fix options:
  - (A) Flush the pending glyph line in the image and path entry points (`drawPolygon`/`fillPath`/`strokePath`/`drawMask`/`drawImage`…, i.e. wherever `m_nNextZOrder++` is taken at pdfiprocessor.cxx:357, 457, 479, 503, 525, 601), but only when the new element's bounding box intersects the pending line. This keeps underlines (below the glyph box) from splitting lines.
  - (B) Keep the reservation, but when a non-text element is drawn while `m_GlyphsList` is non-empty, set a flag. The next glyph then breaks the line, so the rest of the line gets a new z-order above the path.
  - Option (B) is local and keeps the watermark fix.
  - Add a CppUnit case with the highlight PDF above that asserts `z(path) < z(frame containing 'brown')`.

---

## Medium

### 3. Public API behaviour change: invalid PDF signatures now carry a `Signer` and possibly `CertificateStatus == VALID`, and each one triggers an OCSP/AIA network lookup on the UI thread

- Where: `pdfsignaturehelper.cxx:498-518` (unchanged code, newly reached for every invalid signature), and the runtime check `check-pdf-signature-reasons.py` `api_verify`, which now asserts this.
- `DocumentDigitalSignatures.verifyDocumentContentSignatures` used to return `Signer = null` and `CertificateStatus = INVALID` for most invalid PDF signatures. It now returns the CMS certificate. That certificate is attacker-supplied for forgeries, and its chain may verify as VALID.
- Consumers that check `CertificateStatus == VALID` without also checking `SignatureIsValid` now see "valid certificate" for a forged file. Examples are third-party macros and extensions, or HST code outside xmlsecurity. sfx2 and the HST viewer are correct.
- `securityenvironment_nssimpl.cxx:546-553` enables OCSP and `cert_pi_useAIACertFetch`. An attacker-chosen certificate can therefore make HST fetch the attacker's AIA/OCSP URLs: a beacon showing who opened the file. With no network, the open blocks on fetch timeouts.
- `verifySignatures` runs on the main thread (pdfviewerwindow.cxx:391). The owner's file now verifies 6 certificates instead of 1.
- The beacon was already possible through the main path; this patch makes it happen for every invalid signature, and the result is thrown away in the viewer's invalid branch.
- Fix: in `GetDocumentSignatureInformations`, run `verifyCertificate` only when `rExternal.SignatureIsValid`. Otherwise keep `CertificateStatus = INVALID`, as before the patch. Keep `Signer` if the viewer needs the name.

### 4. The new failure paths run Verify on malformed ranges, and the allocation is still unbounded (the comment "never allocates past its end" is wrong)

- Where: `hst-pdf-signature-reason.patch` lines 355-368 and 382. `Signing::Verify` resizes the buffer by the sum of all ranges (`cryptosign.cxx:2207-2213`).
- `ClampedByteRanges` limits each range, but not the number of ranges or their total. These paths used to `return false` without hashing anything: "< 2 ranges", "first range start is not 0", and "second range start is not the end of the signature".
- Scenario: a 1 MB PDF whose `/ByteRange` is `[1 1000000 1 1000000 …]` with about 50k pairs makes a single `resize` of about 50 GB. Result: `std::bad_alloc` or the OOM killer, while HST PDF opens the file on the UI thread.
- The main path already has this problem (an unclamped `[0 a b 2147483647]` range, or extra pairs after a valid first pair). That part predates this patch, so the increase is limited. It is still a new crash path, and the comment is misleading.
- Fix: in `ReadSignerFromCms`, return early unless `ranges.size() == 2`, and cap the clamped total at `nFileEnd`. Also consider a single overall cap in `ValidateSignature`. I would not change the main-path ranges (see the verdict note above).

### 5. Tests do not prove some of the claims

- `testSignatureProblems`, "content changed" case (patch line 256): `!aInfo.X509Datas.empty()` already passed before the patch, because this case reaches the main path. It does not test the new signer read.
- The "range past EOF" case may also go through the main path. Only `testSignatureProblemModifiedAfterSigning` covers a new `ReadSignerFromCms` call site.
- Untested call sites: the three malformed-range paths ("first != 0", gap mismatch, "< 2 ranges"). Neither the verdict (`nStatus` stays UNKNOWN) nor the classification is tested there. These are exactly the paths that now run Verify.
- No test that an invalid signature's signer is marked unverified (see finding 1).
- pdfimport: `testWatermarkTextOpacityAndOrder` puts the path after the last glyph only, so it cannot catch finding 2.
- What is good:
  - The opacity and z-order asserts would fail without the fix: without it the watermark is flushed at page end with z > rect.
  - `testBitmapColourChannels` fails on the unfixed library (author log: expected ff0000, got 0000ff).
  - The fixture PDF is well-formed: xref offsets 9/58/115/269/459/556/610 and stream length 140 checked.
- The BGRx change also affects `svx/source/svdraw/svdpdf.cxx:1743, 1759, 2102, 2237` (PDFium image objects in Draw/Impress "break" and pdfium import), wherever PDFium hands out BGRx. The change is a correction, but it is untested there. Run `CppunitTest_svx_unit` / `CppunitTest_sd_import_tests*` before S0 merges.

---

## Low

6. **Classification order.** `GetSignatureProblem` checks Rewritten before `!bByteRangesValid`. A malformed-range or no-Contents signature whose range runs past EOF is reported as "rewritten, possibly a watermark" instead of "broken". A truncated download (one byte short) is also called rewritten.
7. **Extra work on the UI thread.** Each invalid signature now costs one extra full hash of its ranges plus a scan of the gap. This is acceptable for normal files and adds to finding 3 on large multi-signature files.
8. **Author report inaccuracy.** "All 173 series patches applied": the series has 143 entries. This does not affect the patches.
9. **Build note for S0.** The `.mo` target does not depend on the `.po`. S0 must delete `workdir/MoTarget/xscvi.mo` (or rebuild `AllLangMoTarget_xsc` from clean), or the Vietnamese reason strings ship as English.

---

## Checks that passed

- **(b) Detection bounds** (`IsRewrittenAfterSigning`, patch lines 412-460):
  - Negative ByteRange ints (sign-extended to huge `size_t`) and values above INT32_MAX return "not rewritten".
  - `first + second` cannot overflow, since each term is at most INT32_MAX (this also holds for a 32-bit `size_t`).
  - The gap read stays inside the file: `nGapEnd = ranges[1].first ≤ file end`, checked after the past-EOF test.
  - Reads are 4 KiB chunks, a short read counts as "not hex", and the stream position is restored.
  - Robustness: it can be fooled toward "Rewritten" (by design, attacker-controlled), but it cannot change the verdict. Finding 1 covers the UI side.
- **(c) Colour:**
  - Only the BGRx branch changed (`N32BitTcRgbx` → `N32BitTcBgrx`, which matches PDFium's B,G,R,x memory order).
  - The BGRA, BGR and Gray branches are untouched.
  - The CppUnit test covers both nAlpha 0 (BGRx) and 1 (BGRA).
  - Upstream callers use nAlpha=1, so they are unaffected. HST `pdfviewerdocument.cxx:77` uses nAlpha=0 and is fixed.
  - The `RenderRedPixels`/`RenderBluePixels` counters are diagnostics only.
- **(d) Opacity:** `loext:opacity` is emitted only when alpha != 1.0, only in DrawXmlFinalizer. The `xmlns:loext` declaration on the root is harmless for the Writer import.
- **(e) Patch hygiene:**
  - The three patches are new files. No committed patch and no `series` line changed (S0 appends).
  - Order between patches 1 and 3 on `pdfviewerwindow.cxx`: I applied them in both orders on scratch copies. 1→2→3 is clean. 3 then 1 is also clean (hunk offset 10) and gives a byte-identical result. The dependency is soft; keep the stated order anyway.
  - The vi strings have full diacritics ("Chữ ký số không hợp lệ: %1", "tệp đã bị thay đổi sau khi ký", "hình mờ", "không rõ người ký", …).
  - No LibreOffice or Microsoft name appears in user-facing strings.
- **Runtime test refactor:** `check-pdf-viewer.py` → `pdf_viewer_uno.py` keeps the behaviour. `sign_copy` keeps Visible/Width/Height and the same placement; the Draw handover check is moved without changes.

## Recommended actions, in order

1. Mark the signer and time of invalid signatures as unverified in the panel. The owner decides the Rewritten wording (options A/B/C in finding 1).
2. Fix the mid-line z-order regression (option B in finding 2) and add the highlight CppUnit case.
3. Skip `verifyCertificate` for invalid signatures, so `CertificateStatus` stays INVALID as before and no network fetch happens for forged certificates.
4. Bound `ReadSignerFromCms`: exactly 2 ranges, total ≤ file size. Fix the comment.
5. Add tests for the malformed-range paths (verdict UNKNOWN plus reason) and for the unverified-signer marker. Run the svx/sd PDF import suites for the BGRx change.

## Metrics

- Type coverage: n/a (C++/Python). Lint: the author reports ci-quality 97/0. I did not re-run it, to stay read-only.
- CppUnit: not re-run (no build allowed). The author reports 22/14/24 OK.
- Runtime: z-order regression reproduced. The patched and unpatched outputs are in `exp/out/` and `exp/out0/`.

## Unresolved questions

1. Rewritten wording: keep the plan text, or neutral wording (finding 1, options A/B/C)? This is the owner's call.
2. Should `DocumentDigitalSignatures` keep returning a `Signer` for invalid PDF signatures (a public behaviour change), or should the name stay internal to HST PDF?
3. Should PDFium's BGRx fix also be checked against sd/svx import tests that pin pixel colours, before S0 merges?

**Verdict: MERGE_AFTER_FIXES.** Patch 1 (colour) can merge as is. Patches 2 and 3 need findings 1 and 2 fixed; 3 and 4 are strongly recommended in the same pass.

Status: DONE_WITH_CONCERNS
Summary: The verdict is never changed. Two blockers: invalid signatures now show an unverified signer and time with reassuring wording, and the Draw z-order change hides highlighted text (reproduced at runtime).
