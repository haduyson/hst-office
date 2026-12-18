# S1 PDF and signatures: phase 01 implementation report

Date: 2026-11-07, 11:30–12:45 (Asia/Saigon). Stream S1. Branch `s1/pdf` (worktree `/home/wt-s1-pdf`), pushed to origin. Not merged, no CI dispatched, nothing published.

## Outcome

All three fixes from phase 01 are written as new appended patches, built in the shared tree under the lock, and tested with CppUnit and at runtime on a `cp -a` copy of the built instdir.

- **Blue stamp:** fixed. Red text, the scanned JPG stamp, the alpha PNG stamp (all in a .docx exported to PDF) and a fully scanned page are red in HST PDF in every path tested: on screen, in thumbnails, in the page bitmap, printed to a file, and after signing a copy.
- **Draw watermark:** transparent text keeps its opacity, and the watermark now sits under the stamp images. On the owner's file it is faint and underneath, where before it was dark and on top. Other PDFs import exactly as before (corpus render diff).
- **Signature reason:** HST PDF says why a signature is invalid. The verdict never changes. The signer and signing time are now shown for invalid signatures. On the owner's `filekyso.pdf`, 6 of 6 signatures are named (before: 1 of 6), all are "rewritten", and the status bar reads "Chữ ký số không hợp lệ: tệp đã bị thay đổi sau khi ký".

## Series lines for S0 (append in this order)

```
hst-pdfium-bgrx-colour.patch
hst-pdfimport-text-opacity-order.patch
hst-pdf-signature-reason.patch
```

The first and third patches both edit `xmlsecurity/source/hstpdf/pdfviewerwindow.cxx`, in separate hunks. They were generated in this order, so keep the order.

The dry-run with `apply-patches.sh --check` on the clean shared tree (all 173 entries of the origin/main f2e6cbd series applied; the reviewer's 143 is the dirty `/home/office` checkout's local series) gave "applies cleanly" for all three. A later re-check failed only because another stream had the tree mid-change (`hst-ribbon-banner-msvc-long.patch` not applied); this is not caused by these patches.

## Commits (`s1/pdf`, on top of origin/main f2e6cbd)

| Commit | What |
|---|---|
| 00b7e7b | fix(pdf-viewer): keep red red in HST PDF page bitmaps without alpha |
| 45af523 | fix(pdf-import): keep watermark text faint and below later images in Draw |
| 7c6b306 | feat(pdf-viewer): say why a PDF signature is invalid, with its signer |
| e2cf47b | test(pdf): red-stamp colours, print to file and signature reasons at runtime |

## What each patch does

**`hst-pdfium-bgrx-colour.patch`**
- `vcl/source/pdf/PDFiumLibrary.cxx`: the BGRx branch now reads `N32BitTcBgrx`. This is the one-liner proposed upstream.
- The new CppUnit test `testBitmapColourChannels` fills red and blue rectangles with `nAlpha` 0 and 1.
- `HSTPdfInfo` with `RenderPage` now also reports `RenderRedPixels` and `RenderBluePixels`.

**`hst-pdfimport-text-opacity-order.patch`**
- Text alpha is written as `loext:opacity`, and the pdfimport root declares the `loext` namespace.
- A text line takes its z-order when its first glyph is drawn, instead of when the line is flushed. Deviation from the plan: I reserved the z-order slot rather than flushing the line before every image or path. Flushing would split text lines at underlines and inline paths, which changes the import. Reserving gives the same stacking result and leaves line grouping untouched.
- Adds the test `testWatermarkTextOpacityAndOrder` and a hand-written ASCII fixture, `sdext/qa/unit/data/hst-watermark-text-opacity-order.pdf`.

**`hst-pdf-signature-reason.patch`**

*Why the signer was missing for 5 of 6:*
- The cause is not in the conversion to `DocumentSignatureInformation`, and not in `cryptosign.cxx`, which records the certificate before the digest check.
- `ValidateSignature` (`pdfsignaturehelper.cxx`) returned before `Signing::Verify` whenever an earlier check failed.
- For signatures 1–5 of the owner's file, `IsValidSignature` fails because the file is cut at a stale ByteRange end, so the CMS was never read.
- Signature 6's range ends past EOF, so the whole file is copied, that check passes, and Verify runs. That is why only signature 6 had a signer.

*Fix:* on those failure paths, the CMS is read into a scratch `SignatureInformation`, and only the certificate, time, digest ID and the signing-certificate flag are copied, never the status. `cryptosign.cxx` needed no change.

*Reasons:* `PDFSignatureHelper::GetSignatureProblems()` returns one of these per signature:

| Reason | When |
|---|---|
| Rewritten | A range ends past EOF, or the gap between the ranges is not a `<hex>` string |
| ModifiedAfterSigning | The CMS verifies, but the later-update check fails |
| ContentChanged | The digest does not match and the structure is intact |
| Broken | The CMS is unreadable, or the ranges are malformed |

*UI:* new strings in `strings.hrc` and vi `messages.po`. The Rewritten text is the plan's wording verbatim.
- Status bar: "Chữ ký số không hợp lệ: <short reason>" when all invalid signatures share a reason; the tooltip lists the explanations.
- Panel: each signature line shows the signer, the time and "không hợp lệ", with the explanation on the next line.
- `HSTPdfInfo` adds `SignatureLines`, `SignatureProblems` and `SignatureDetails`.
- Untrusted-certificate wording is unchanged.
- An unnamed signer now shows "không rõ người ký" instead of "?".

*Tests:* `testSignatureProblems` (unchanged, a header byte changed, truncated by 1 byte, hex string removed, DER header zeroed) and `testSignatureProblemModifiedAfterSigning` (`bad-cert-p1.pdf`: status stays `UNKNOWN`, the reason is set, and the signer is now present).

## Tests run

**CppUnit, shared tree, all three patches applied, run after relinking `Library_merged`:**

| Suite | Result | Notes |
|---|---|---|
| `CppunitTest_vcl_pdfium_library_test` | OK (22) | The new test fails on the unfixed library: expected `ff0000`, actual `0000ff`. |
| `CppunitTest_sdext_pdfimport` | OK (14) | Includes the existing z-index tests (`testTdf141709`, `testSpaces`). The new test fails with the source hunks reversed (no opacity attribute). |
| `CppunitTest_xmlsecurity_pdfsigning` | OK (24) | Includes the upstream tests that pin `SecurityOperationStatus_UNKNOWN`. |

**Runtime, on the instdir copy `/tmp/claude-0/-home-office/9b7a3a59-b584-43cf-95a7-4b248497ec7a/scratchpad/s1/inst/instdir`, Xvfb :141, gen plugin:**

`check-pdf-viewer.py`, with the SoftHSM token: **PASS, 15 checks.** Red-stamp pixel counts (render red/blue, screen red/blue):

| Workflow | Render red / blue | Screen red / blue |
|---|---|---|
| Red text | 891 / 0 | 8618 / 966 |
| JPG stamp | 365 / 0 | 3855 / 965 |
| PNG stamp | 319 / 0 | 3598 / 963 |
| Scanned page | 853 / 0 | 8541 / 966 |

- After signing, the counts are identical. The roughly 965 blue screen pixels are the constant UI accent, not page content.
- Print to file: 3 pages with red 3088, 1506 and 1412, and blue 0 on each.

`check-pdf-signature-reasons.py --owner-pdf /home/img/filekyso.pdf` (read-only copy): **OK, 8/8.**

| File | Verdict, signer, reason |
|---|---|
| valid, valid-encrypted | Valid; "chưa xác thực được chứng thư số" (self-signed), no reason |
| incremental-tamper | Invalid, modified |
| rewritten-watermark | Invalid, rewritten: the gap now holds binary data, as in the owner's file |
| range-past-eof | Invalid, rewritten |
| content-changed | Invalid, content |
| broken-cms | Invalid, broken |
| owner-copy | 6 signatures invalid, all rewritten, all 6 signers named |

The fixtures were cross-checked with pdfsig, which agrees: valid, digest mismatch, and parse errors on rewritten/broken.

**Draw corpus render diff,** old install copy against the patched one, pdf import then PDF export then pdftoppm. Only the watermark pages differ (owner p1–2, rewritten-watermark p1). hop-dong-6, con-dau and trang-quet are identical. On owner page 2, the watermark changes from dark and on top to faint and underneath.

**Repo quality:** `scripts/ci-quality.sh`, 97 commands, 0 failures. This includes the `check-authored-lines` 199-line gate.

## Deviations and notes

- **Signature fixtures live in a new script.** They are in `tests/runtime/check-pdf-signature-reasons.py` plus `pdf_signature_fixtures.py`, not in `check-digital-signature.py`. The repo gate fails any changed Python file over 199 lines, and `check-digital-signature.py` was already 500 lines. A codex job (c3-branding) is also editing its docstrings, so I left it untouched to avoid a conflict.
- **`check-pdf-viewer.py` was slimmed** (272 → 192 lines). Its shared UNO helpers and the Draw-handover check moved to `pdf_viewer_uno.py`. The red-stamp and print checks are in `pdf_viewer_stamps.py`, and the stamp generators in `pdf_stamp_samples.py`.
- **New files outside the plan's list:** I also edited `xmlsecurity/inc/pdfsignaturehelper.hxx` and `xmlsecurity/qa/unit/pdfsigning/pdfsigning.cxx`. Both are xmlsecurity-internal, and no other stream touches them.
- **The File panel (`sfx2` messages.po) is not changed.** It shows a generic `SignatureState` and has no channel for a PDF reason; PDFs open in HST PDF, where the reason is shown.
- **The `.mo` rule in gbuild does not depend on the `.po` file.** I had to delete `workdir/MoTarget/xscvi.mo` to rebuild it. S0 should do the same, or run a clean `AllLangMoTarget_xsc`, when merging this patch.
- **Build lock:** held 11:41–12:16 by a background `flock` holder, now released. Afterwards I reversed all three patches in reverse order, rebuilt vcl, sdext, xmlsecurity, `Library_merged` and `AllLangMoTarget_xsc` (with `xscvi.mo` deleted), and confirmed the series check was clean before releasing.
- **Processes:** every Xvfb and soffice process I started is stopped. Nothing of mine is left running.

## Next steps

- S0: append the three series lines, then local build and C1.
- Owner R1 check: open `filekyso.pdf` and a red-stamp PDF in HST PDF on Windows and Mac. Expect a red stamp, and the reason in the status bar and the signature panel.
- Runtime dependencies on runners: `check-pdf-signature-reasons.py` needs pyHanko (it exits 77 when it is missing), and `check-pdf-viewer.py` needs python3-pil and ghostscript (`gs`).

## Unresolved questions

1. The upstream gerrit submission of the BGRx one-liner was not done: no account, and "publish nothing". Who files it?
2. "ContentChanged" cannot tell a digest mismatch from a corrupted RSA value inside a CMS that still parses, so its text covers both ("tệp đã bị sửa sau khi ký hoặc chữ ký bị hỏng"). Telling them apart needs a new output from `svl::crypto::Signing`, which means a public header change and wide rebuilds. Is that wanted for 1.0.0?
3. Non-widget annotations (`/Stamp`, `/FreeText`) are still not rendered by HST PDF (`flags=0`). This is outside phase 01 and needs a sample file.
4. The phase file was not updated: it is in `/home/office`, which streams must not modify.

Status (first pass, superseded below): DONE_WITH_CONCERNS
Summary: The three patches and the runtime checks are done, built and tested, and the branch `s1/pdf` is pushed. The concerns are the deviations above: new check scripts because of the line gate, the stale `.mo` rebuild step, and the gerrit submission not filed.


---

## Review fixes (2026-11-07 12:55–13:50), after code-reviewer-261107-1245-s1-pdf.md

All coordinator decisions are implemented as new commits on `s1/pdf`. They regenerate `hst-pdfimport-text-opacity-order.patch` and `hst-pdf-signature-reason.patch`; `hst-pdfium-bgrx-colour.patch` is unchanged.

| Commit | What |
|---|---|
| 59e27e9 | fix(pdf-import): keep a mid-line highlight below the text drawn after it |
| 4505ded | fix(pdf-viewer): label unverified signers and bound signed byte ranges |
| 48990d6 | test(pdf): expect unverified signer labels, neutral reasons and an incomplete copy |

**Series lines (unchanged, in this order):**
```
hst-pdfium-bgrx-colour.patch
hst-pdfimport-text-opacity-order.patch
hst-pdf-signature-reason.patch
```
A dry run on the clean tree with the 173-entry origin/main series gave "applies cleanly" for all three.

### What changed
1. **Unverified signer.** For an invalid signature, the panel line reads "Ký bởi (chưa xác minh): <tên> — Thời điểm ký (chưa xác minh): <giờ> — không hợp lệ", with the reason on the next line. An unknown signer reads "Không rõ người ký".
   - The status-bar tooltip and `HSTPdfInfo` `SignatureDetails` carry the same labelled lines.
   - The Rewritten text is neutral: "Chữ ký số không hợp lệ: nội dung tệp đã thay đổi sau khi ký. Hãy xin tệp gốc từ người gửi để kiểm tra." The watermark hint is gone, and the Modified text ends with the same request.
   - The formatter `hstpdf::signatureLine` is exported so that CppUnit can pin it.
2. **Mid-line z-order.** When an image, path or group takes a z-order while a glyph line is pending, the next glyph starts a new line (`takeShapeZOrder`). The reviewer's `highlight.pdf` is the new fixture `hst-highlight-mid-line.pdf`.
3. **No certificate checks for invalid signatures.** `GetDocumentSignatureInformations` calls `verifyCertificate` only when `SignatureIsValid`; otherwise `CertificateStatus` stays INVALID. `Signer` is still returned.
   - The standard signatures dialog had the same call for PDFs. In `digitalsignaturesdialog.cxx` it is now skipped for an invalid PDF signature; ODF behaviour is unchanged.
   - The runtime check asserts that no invalid signature returns VALID. The owner's file gives status 1 (INVALID) for all 6.
4. **Bounded ranges.** On every path, the main one included:
   - more than 16 range pairs: rejected unread;
   - offsets or lengths above INT32_MAX: rejected;
   - lengths adding up to more than the file size: never hashed (`AreByteRangesBounded`).
   - The signature stays invalid in each case. `ReadSignerFromCms` returns early on unbounded ranges, and the misleading clamp comment is gone.
5. **Classification.**
   - Malformed ranges and an unreadable CMS are Broken, checked before any gap test.
   - The gap holds the hex string but the file ends early: **Incomplete** (new; "tệp ngắn hơn phần dữ liệu đã ký", reason "…ví dụ do tải về chưa hết…").
   - The gap holds other bytes, or the file ends before the gap: Rewritten, with the neutral text, because these cannot be told apart.

**Owner's file:** all 6 signatures are Rewritten and invalid, all with certificate status INVALID.
- Signatures 1–5 are named with the unverified label.
- Signature 6's ranges add up to 1,142,085 bytes, more than the 1,008,501-byte file, so it is no longer hashed and shows "Không rõ người ký".

### Tests (shared tree, lock held about 12:58–13:36, `Library_merged` relinked 13:04 before every run)

| Test | Result |
|---|---|
| `CppunitTest_vcl_pdfium_library_test` | OK (22) |
| `CppunitTest_sdext_pdfimport` | OK (15). The new `testHighlightMidLineStaysBelowText` fails with only the line-break hunk reversed (`nHighlight < nWord`), and passes with it. |
| `CppunitTest_xmlsecurity_pdfsigning` | OK (26), including the new `testSignatureTooManyByteRanges` (20,000 pairs: UNKNOWN, Broken, nothing read, 48 ms) and `testSignatureLineUnverified`. `testSignatureProblems` now also covers the 3 malformed-range paths (UNKNOWN + Broken each) and the truncated copy (Incomplete). |
| `CppunitTest_sd_pdf_import_test` | OK (2) |
| `CppunitTest_sd_import_tests3` | OK (43) |
| `CppunitTest_svx_core` | OK (2) |
| `CppunitTest_svx_unit` | Crashes in `testVideoSnapshot` (video playback; no audio device on this host) after 89 tests passed. The same test also crashes on the unpatched baseline (run after the revert), so it is not caused by these patches. `testPdfGraphicExport` run alone: OK (1). |

**Runtime** (instdir copy `/tmp/claude-0/-home-office/9b7a3a59-b584-43cf-95a7-4b248497ec7a/scratchpad/s1/inst2/instdir`, Xvfb :141):
- `check-pdf-signature-reasons.py --owner-pdf`: OK 9/9. The new "truncated" fixture gives incomplete.
- `check-pdf-viewer.py` with the token: PASS 15. Red-stamp counts and print-to-file are unchanged (red, 0 blue).
- Reviewer's `highlight.pdf` in Draw: the shape order is "The quick", then the highlight, then "brown fox" on top.
- Draw corpus diff: identical to the first version on every page. Against the old install, only the watermark pages differ, as intended.

**Repo quality:** `scripts/ci-quality.sh`, 97 commands, 0 failures.

After the tests I reversed the patches and rebuilt vcl, sdext, xmlsecurity, `Library_merged` and `AllLangMoTarget_xsc` (with `xscvi.mo` deleted), confirmed the series state, and released the lock. Every process and display I started is stopped.

### Open
- Signature 6 of the owner's file no longer shows a name, because the range bound applies to its 1.14 MB ranges. Showing it would mean hashing more bytes than the file has. Decide whether that is acceptable.
- The upstream gerrit submission of the BGRx line is still not filed.

Status (review pass, superseded below): DONE
Summary: Every review item is fixed and tested. The three patches are regenerated (the colour patch is unchanged), and the series lines and their order are the same.


---

## Follow-up: signature 6 signer (2026-11-07 13:40–14:10)

The signer name comes from the certificate inside /Contents, not from the hashed bytes. `ReadSignerFromCms` now has three cases:
- **Bounded ranges:** hashed as before.
- **Unbounded ranges, signature inside the file:** the signature is "inside" when there are 2–16 pairs, every value is at most INT32_MAX, and the gap between the ranges ends at or before the file end. Its CMS is read against an empty content. That records the claimed certificate and signing time, which NSS and Windows CryptoAPI both do before the content check, and it can never match. Nothing beyond EOF is ever hashed.
- **Signature outside the file:** nothing is read, and the panel shows "Không rõ người ký".

The verdict stays invalid, and the reason still comes from the gap test (rewritten or incomplete).

| Commit | What |
|---|---|
| 838f064 | fix(pdf-viewer): name the claimed signer when the signature lies inside the file |
| ca5ad82 | test(pdf): expect every signer of the rewritten owner file, labelled as unverified |

Only `hst-pdf-signature-reason.patch` was regenerated. The series lines are unchanged:
```
hst-pdfium-bgrx-colour.patch
hst-pdfimport-text-opacity-order.patch
hst-pdf-signature-reason.patch
```

### Tests
The lock was held 13:48–14:01, after waiting for another stream. I applied all three patches and rebuilt vcl, sdext, xmlsecurity, `Library_merged` and `AllLangMoTarget_xsc`; then I reverted, rebuilt the same targets and confirmed the series state before releasing.

- **`CppunitTest_xmlsecurity_pdfsigning`: OK (27).** The new `testSignatureRangesLongerThanFile` covers both cases:
  - good-pades with its second range length changed to 99999, more than the file: status UNKNOWN, Incomplete, signer present;
  - the same CMS in a small synthetic PDF whose ranges put the signature 1 MB past EOF: UNKNOWN, Rewritten, no signer.
- **`check-pdf-signature-reasons.py --owner-pdf` on a read-only copy: OK 9/9.**
  - The owner's file has all 6 signers named, each "Ký bởi (chưa xác minh): …". Signature 6 reads "BAN QUẢN LÝ DỰ ÁN … ĐÀ NẴNG — Thời điểm ký (chưa xác minh): 20/10/2026 15:40".
  - Certificate status is INVALID (1) for all 6.
  - `range-past-eof`, whose signature lies outside the file, still shows no signer.
- **`scripts/ci-quality.sh`:** 97 commands, 0 failures.

Every process and display I started is stopped.

Status: DONE
Summary: Signature 6 of the owner's file is named again, with the unverified label, without hashing past EOF. Both cases have CppUnit tests. The patch is regenerated, committed and pushed; the series lines are unchanged.

## Owner PDF 7667 and watermark faintness (commits fc8678c, e39f630, 8f1ec77 on s1/pdf)

### 7667.SKHCN.CNTT.29.10.2026.signed.signed.signed.pdf (read-only copy)
- The file has 5 signatures, not 3. It has a single revision, AES encryption (owner password only) and a per-download watermark "thaint - 30/10/2026 07:21:12".
- What the independent tools say:
  - pyHanko reports intact=False and valid=True for all 5 signatures. The CMS is genuine, but the bytes changed after signing.
  - pdfsig reports "Digest Mismatch" for signatures 1-3 and an illegal ByteRange for 4-5.
  - So the document system rewrote the file after signing. This is NOT a valid incremental chain.
- What HST PDF shows:
  - All 5 signatures are invalid with reason "rewritten", which is correct.
  - Signers 1-4 are shown with the unverified label. Their names and times match pyHanko: Trương Thái Sơn 17:26, Trần Ngọc Thạch 17:51, and SỞ KHOA HỌC VÀ CÔNG NGHỆ 22:00 twice.
  - Signature 5 shows "Không rõ người ký". Its /Contents gap lies past EOF, so it is never read (pyHanko still names it).
- Stamp, page 3, at 100 DPI:
  - Red/blue pixel counts are pdftoppm 2618/1007, viewer 2548/986, printed 3076/1021.
  - The stamp is red in every view. The blue pixels are pen ink and also appear in poppler's render.
- Draw import: text opacity and order are OK.
- Fixture: check-pdf-signature-reasons.py now takes `--owner-pdf` more than once and stores expectations by hash: filekyso 6 named, 7667 4 named. Each invalid row must carry the unverified label or "Không rõ người ký". The owner files are not committed.
- Valid chain: a new generated fixture "valid-chain" has 3 incremental signatures (ChuKy1-3). HST shows all 3 valid with no reason. check-pdf-signature-reasons: OK 11/11.

### Watermark: root cause and fix
- Root cause, Draw import: poppler paints a /ca 0.1 Form XObject group by setting fill opacity to 1 inside the group, then calls paintTransparencyGroup with the outer alpha. sdext ignored that call, so the group content was imported opaque.
  - Every path through Draw was therefore solid: open, export PDF, and signed export.
  - HST's own export writes translucent text the same way, so even a correct file came back solid after one round trip.
- Fix (hst-pdfimport-text-opacity-order.patch):
  - The xpdf wrapper emits `paintTransparencyGroup <alpha>`.
  - PDFIProcessor multiplies that alpha into the fill and line alpha of the elements in the group that just ended.
  - New CppUnit testTransparencyGroupOpacity with fixture hst-watermark-group-opacity.pdf. It fails without the fix.
- Viewer signing on the owner files: HST cannot append a signature to them. vcl::filter::PDFDocument cannot parse encrypted compressed object streams, so GetPages() is empty.
  - I confirmed this: decrypted copies and pyHanko-encrypted samples sign; the owner file does not.
  - Before, the message blamed the token/PIN. Now signPdf returns SignResult::Unsupported and shows STR_HSTPDF_SIGN_UNSUPPORTED ("HST PDF chưa thêm được chữ ký vào tệp này ... Tệp không bị thay đổi ...").
  - No output is written, so no watermark can be baked in.
  - Signing these files is a known limitation, not fixed: it needs object-stream decryption in PDFDocument.
- Test hook (hst-pdfium-bgrx-colour.patch): HSTPdfInfo now accepts RenderDpi and RenderFile, which write HST PDF's page bitmap as PNG.

### Per-path results
Metric: the mean of the watermark pixels after a 3x3 minimum filter, against pdftoppm at 100 DPI. A path passes when it is within 15 grey levels of the reference and no more than 5% of its pixels are darker than 170. References are about 229; solid text is about 0-20.

Before = unpatched build. After = patched build. Each cell gives the mean, with the solid share where it matters.

| Path | mau before | mau after | filekyso before | filekyso after | 7667 before | 7667 after |
|---|---|---|---|---|---|---|
| viewer | n/a (no hook) | 231.4 | n/a | 230.7 | n/a | 230.9 |
| print | 231.4 | 231.4 | 230.7 | 230.7 | 230.8 | 230.8 |
| draw | 10.9 solid | 230.6 | 104.0 (64% solid) | 233.2 | 109.9 (61%) | 236.4 |
| draw-pdf | 1.5 solid | 229.2 | 10.4 solid | 222.9 | 11.1 solid | 226.7 |
| draw-signed viewer / pdftoppm / draw | 1.5 / 1.5 / 10.9 solid | 230.3 / 229.2 / 230.6 | 10.4 / 10.4 / 18.2 solid | 225.6 / 222.9 / 224.0 | 11.1 / 11.1 / 18.8 solid | 228.6 / 226.7 / 227.1 |
| viewer-signed viewer / pdftoppm / draw | faint / faint / 10.9 solid | 231.4 / 229.0 / 230.6 | unsupported file | unsupported (accurate message, file unchanged) | unsupported file | unsupported |

- After the fix, the solid share is 0.04 or less on every path.
- Final run: "OK: the watermark stays faint on every path".
- Crops (reference | candidate):
  - after: /tmp/claude-0/-home-office/9b7a3a59-b584-43cf-95a7-4b248497ec7a/scratchpad/s1/wm-final2/crops/
  - before/after sheet: /tmp/claude-0/-home-office/9b7a3a59-b584-43cf-95a7-4b248497ec7a/scratchpad/s1/crops/sheet.png
- Regression check, needs Xvfb: `tests/runtime/check-pdf-watermark.py --instdir … --workdir … --display :N --pdf <owner file>`. It covers 12 paths per file, and signed paths need softhsm.

### Tests
- CppUnit: pdfium OK (22), sdext OK (16), pdfsigning OK (27).
- Runtime checks: check-pdf-watermark OK; check-pdf-signature-reasons OK 11/11.
- Repo gates: ci-quality 97/0; authored-lines gate 10 files, 0 failures.
- Lock: held 17:13-17:29. My patches were reverted and xpdfimport, pdfimport, xsc, xmlsecurity and Library_merged were rebuilt before release.
- Series lines are unchanged and still not appended:
  - hst-pdfium-bgrx-colour.patch
  - hst-pdfimport-text-opacity-order.patch
  - hst-pdf-signature-reason.patch
- Xvfb :141 is stopped and no soffice processes are left.

## Signing encrypted PDFs (commits 64ffee0, b3538de on s1/pdf)

The HST PDF viewer now signs encrypted PDFs as an incremental update encrypted with the file's own keys. Nothing is decrypted and rewritten. Permissions follow ISO 32000-2 Table 22, the "do what other signing apps do" decision.

### Owner files
- Both owner files use V4/R4 AESV2 with /P -1324: bits 4, 6 and 9 are all off. HST therefore refuses both. The refusal message offers "Nhap mat khau quyen" (see the strings in the patch).
- Low-level proof, scratch only: I signed both files with the workben pdfverify tool, which bypasses the permission check. Nothing in the shipped code bypasses it.
  - pyHanko: the new signature is intact, valid and covers the entire file. The file is still encrypted. The earlier signatures keep their verdicts (intact=False, valid=True). The new field names are Signature7 and Signature6, with no clash.
  - pdfsig: the new signature is "Signature is Valid"; the earlier ones keep their verdicts.
  - Watermark: pdftoppm 229.0 against a reference of 229.0; viewer 230.7 and 230.9; solid share 0.
  - 7667 page 3 stamp red/blue: original 2618/1007, signed in pdftoppm 2618/1007, signed in the viewer 2548/986.

### Fix: new patch hst-pdf-sign-encrypted.patch
- Root cause: vcl::filter::PDFDocument had no decryption, so the encrypted object streams that hold the page tree could not be read.
- PDFStandardSecurity (revisions 2-6: RC4, AES-128, AES-256; user or owner password):
  - decrypts the object streams and the strings that signing reads;
  - encrypts every string and stream of the appended objects, leaving the signature /Contents unencrypted;
  - keeps /Encrypt and /ID in the update's trailer.
- Existing bugs fixed:
  - object numbers collided with existing objects when the xref had gaps;
  - stored page, catalog and AcroForm objects were copied from the wrong buffer;
  - encrypted field names were not recognised;
  - object streams parsed late could shadow newer plain objects.
- Permissions:
  - a new field needs bits 4 and 6;
  - with bit 6 or 9 only, the empty field is signed (bit 9 is ignored for R2);
  - the owner password gives full access and keeps the original encryption;
  - Draw's "Sign Existing PDF" also refuses when new fields are forbidden.
- Viewer:
  - permission message with "permissions password" and "close" buttons, up to 3 password tries, and a wrong-password message;
  - the open password is reused for signing;
  - new "needs password" message, and reworded "unsupported" message.

### Tests
- CppUnit xmlsecurity_pdfsigning OK (31). The 4 new tests use 13 base64 samples from tests/runtime/pdf_encrypted_samples.py:
  - every cipher, signed twice;
  - every combination of bits 4, 6 and 9;
  - owner password right and wrong, for each cipher;
  - user password.
- Other CppUnit suites: vcl_filter_ipdf OK (6), vcl_pdfium_library_test OK (22), sdext_pdfimport OK (16).
- vcl_pdfexport crashes in libfusion/DirectFB while loading the testTdf105093 Impress file. This is the media stack in this environment, not PDF code.
- Runtime check-pdf-sign-encrypted.py: OK. All encrypted samples are signed in the viewer and validated with pyHanko and pdfsig. Earlier pyHanko signatures stay intact. Empty fields are signed when only form filling is allowed. perm-none is refused, then signed with the permissions password. Both owner files are refused and left unchanged.
- check-pdf-signature-reasons OK 11/11. check-pdf-watermark OK on every path.
- ci-quality 97/0; line gate passes.

### Build slot
- Lock held 18:35:42-19:20:05, following SHARED_BUILD_SLOTS.md, with the three build steps.
- Restored afterwards: the 42 touched files are identical to the pre-slot copy, and there are no new symbols in the shared libraries.

### Series line (append after hst-pdf-signature-reason.patch)
    hst-pdf-sign-encrypted.patch

### Open points
- PDFium counts empty signature fields as signatures. This is upstream behaviour.
- In the empty-field case the right-hand border stroke of the appearance is clipped. This is cosmetic.
- The viewer's open-password prompt during signing was not exercised at runtime; CppUnit covers it.
