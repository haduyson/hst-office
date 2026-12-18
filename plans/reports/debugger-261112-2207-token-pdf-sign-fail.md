# HST4 real-token signing: ODF verified valid; PDF fixed through the ODF signer's primitive

Date: 2026-11-12, 22:07 to 22:50 (Asia/Saigon). Branch `fix/windows-token-certs` in `/home/wt-win-token-certs`; new commit `286b68e`, pushed. Fresh-apply check: last line 0.

## Summary

- **ODF is valid.** The owner's signature on `writer.odt` passes LibreOffice's own check: SignatureIsValid=True and CertificateStatus=0 (VALID). An independent check on the server, using lxml and cryptography, also passes. Algorithms are rsa-sha256 and sha256.
- **PDF root cause (most likely, not directly observed).** The PDF path hands the token's CryptoAPI handle to crypt32's CMS signer (`CryptMsgOpenToEncode`). The ODF path signs a precomputed SHA-256 hash with `CryptCreateHash` + `HP_HASHVAL` + `CryptSignHash`, and the token's CSP accepts that. That crypt32 step is the only token-specific part of the PDF path that I could not exercise. Release builds have no SAL_LOG, and the HST log has no entry for the failure, so the exact failing call is not observed.
- **Fix.** For a CSP key, svl now builds the CMS around the primitive that is proven on this token. The viewer now tells "token/key not found", "PIN cancelled", "wrong/blocked PIN" and "other" apart, and shows the step and Windows error code. It also logs them to `hst-office.log`. If the retry still fails, the code tells us exactly where.

## 1. ODF verification (read-only, token not used)

The copy was made at `C:\hst-test\docsign-verify` (the original was untouched). It was then extracted, and only the package parts were pulled. All copies were deleted afterwards on HST4 and on the server.

| Check | Result |
|---|---|
| `META-INF/documentsignatures.xml` | present, 1 signature (XAdES 1.3.2) |
| CanonicalizationMethod | `REC-xml-c14n-20010315` |
| SignatureMethod | `xmldsig-more#rsa-sha256` |
| DigestMethod | `xmlenc#sha256` on all 10 references, 10/10 OK (8 package parts, SignatureProperty, SignedProperties) |
| SignatureValue (RSA 2048) | valid PKCS#1 v1.5 with a SHA-256 DigestInfo. The CSP byte order reversal is correct. |
| XAdES SigningCertificate digest | matches the KeyInfo certificate |
| Signer | CN `CÔNG…` (masked), issuer `VNPT-CA SHA2`, valid 2026-05-26 .. 2028-10-17 |
| Signing time | 2026-11-12T22:04:37.77 (local time, stored without a time zone) |
| LibreOffice (fix build, headless, `verifyDocumentContentSignatures`, ZipFormat storage) | SignatureIsValid=True, CertificateStatus=0 (VALID), `verifyCertificate`=0x0 |

The independent check uses `/tmp/claude-0/-home-office/9b7a3a59-b584-43cf-95a7-4b248497ec7a/scratchpad/tools/verify-odf-xmldsig.py`. LibreOffice's SignedInfo signature verifies against the **exclusive** c14n form of the written file. The inclusive form fails, even for a control signature I made with a software key. This is a quirk of the checker, not a defect: LibreOffice itself reports the signature valid.

The "Save as signed-writer.odt would remove the signature" warning is expected.

## 2. PDF root cause

### Timeline

| Time (+07) | Event |
|---|---|
| 22:01:35 | Session starts (`hst-office.log`): 1.0.1, engine 26.8.1.1, owner-profile |
| 22:04:37 | ODF signature created (SigningTime) |
| 22:04:47 | `writer.odt` written; the file is still open and locked by the owner's session |
| ~22:05 | PDF signing fails with STR_HSTPDF_SIGN_FAILED. Nothing was logged: release builds compile out SAL_WARN, and the HST log holds only the session-start line. |

### Code path

The viewer calls `signPdf` → `vcl::filter::PDFDocument::Sign(bAdES=true)` → `svl::crypto::Signing::Sign` (MSCAPI branch). That branch does the following:

1. `CertCreateCertificateContext(DER)`.
2. `CryptAcquireCertificatePrivateKey(CACHE | PREFER_NCRYPT)`. CNG fails for this token, so it falls back to the CSP handle with AT_KEYEXCHANGE.
3. `CMSG_SIGNER_ENCODE_INFO{hCryptProv, dwKeySpec}`.
4. `CryptMsgOpenToEncode` and `CryptMsgUpdate`, which make crypt32 do the hashing and the signing.

The ODF route (nested xmlsec patch) instead does: BCrypt SHA-256 → `CryptCreateHash(prov, CALG_SHA_256)` → `HP_HASHVAL` → `CryptSignHashW(keySpec)` → reverse the bytes.

### Hypotheses tested

The tests used throwaway software keys in legacy CSPs, in kiemtra's own store; they were removed afterwards. Probe: `/tmp/claude-0/-home-office/9b7a3a59-b584-43cf-95a7-4b248497ec7a/scratchpad/ps/capi-cms-probe.ps1`.

| # | Hypothesis | Evidence | Verdict |
|---|---|---|---|
| H1 | The PDF itself, the incremental update or the appearance fails | The fix build headless signed a copy of `writer.pdf` through the same vcl/svl code with a software CSP certificate, and the PDF verifies (valid=True) | Eliminated |
| H2 | The DER-only certificate context has no key property (`CRYPT_E_NO_KEY_PROPERTY`) | With a DER-only context, `CryptAcquireCertificatePrivateKey` finds the key through the MY store under every flag combination (CACHE, CACHE\|PREFER, CACHE\|ONLY) | Eliminated |
| H3 | The token's CSP cannot do SHA-256 (NTE_BAD_ALGID) | The ODF signature's DigestInfo is SHA-256 (`3031300d0609608648016503040201…0420`), produced by this CSP via `CryptCreateHash(CALG_SHA_256)` + `HP_HASHVAL` | Eliminated for the HP_HASHVAL route |
| H4 | crypt32's CMS signer cannot drive a third-party CSP for SHA-256 | With a key in the Microsoft *Enhanced* CSP (PROV_RSA_FULL), `CryptCreateHash(CALG_SHA_256)` on the handle fails with 0x80090008, yet `CryptMsg` SHA-256 signing with the same handle succeeds. So crypt32 does not simply hash and sign on the handle it is given; it takes an internal route that works for Microsoft CSPs. The VNPT CSP is the only untested piece, and it is exactly where PDF and ODF differ. | Most likely; cannot be shown without using the token |

A second candidate for the remaining failure is key acquisition (PREFER_NCRYPT and CACHE on the token). It cannot be tested without the token either. The new logging covers both: the step is `acquire-key` or `sign-hash`/`add-signer`.

## 3. Fix (commit 286b68e)

**`hst-windows-csp-token-keys.patch` (svl):**

- When `nKeySpec != CERT_NCRYPT_KEY_SPEC`, the new `lcl_signWithCspKey` runs:
  - It computes messageDigest as SHA-256 over the byte ranges.
  - It builds the signed attributes contentType, messageDigest and signingCertificateV2 (the existing attribute), DER-encodes them with `CryptEncodeObject(PKCS_ATTRIBUTES)`, and hashes the result.
  - It signs with `CryptCreateHash(CALG_SHA_256)` + `HP_HASHVAL` + `CryptSignHashW`, then reverses the bytes. This is the same primitive as the ODF path.
  - It builds a DER SignedData skeleton (crypt32 leaves digestAlgorithms empty otherwise), runs `CryptMsgOpenToDecode`, adds the signer with `CMSG_CTRL_ADD_CMS_SIGNER_INFO`, and reads the result with `CMSG_ENCODED_MESSAGE`.
- The TSA path starts from that decoded message.
- CNG keys are unchanged.
- "Shared helper": xmlsec is an external C library built separately, so the primitive is shared by design, not by linking.
- New `svl::crypto::GetLastSigningError()` (thread-local) returns `{eKind, aStep, nCode}`. The kinds are:
  - KeyNotFound: NTE_BAD_KEYSET/NOT_FOUND, SCARD_E_NO_SMARTCARD, removed card, and similar.
  - Cancelled: SCARD_W_CANCELLED_BY_USER, ERROR_CANCELLED.
  - WrongPin: SCARD_W_WRONG_CHV, SCARD_W_CHV_BLOCKED, ERROR_INVALID_PASSWORD.
  - Other.

**New `hst-pdf-sign-failure-detail.patch` (end of the series):**

- On SignResult::Failed the viewer shows a specific message (four new strings, en + vi) and "Thông tin kỹ thuật: <step> 0x<code>" as secondary text.
- It appends to `<profile>/user/hst-office/hst-office.log` in the Python format, for example `2026-11-12T15:05:00Z ERROR pdf-sign: signing failed: other at sign-hash 0x8009000F`.
- No names, paths or PINs are logged.

**Verification done:**

- The exact CSP-path sequence was run with C# P/Invoke on HST4 with a software legacy-CSP key. OpenSSL `cms -verify` on the result reports "Verification successful", and tampered content fails. Probe: `/tmp/claude-0/-home-office/9b7a3a59-b584-43cf-95a7-4b248497ec7a/scratchpad/ps/capi-manual-cms-probe.ps1`.
- The first attempt, with crypt32's own skeleton, failed OpenSSL because digestAlgorithms was empty. That is why the skeleton is now built as DER.
- Linux `g++ -fsyntax-only` passes for svl `cryptosign.cxx` (NSS branch plus the new header), `pdfviewersigning.cxx` and `pdfviewerwindow.cxx`. The new Windows helpers were checked against a wincrypt mock.
- **No Windows compile was done.** The desktop-windows build is the compile gate.

## 4. Owner steps for the retry (after the new build is on HST4)

1. Đóng hết HST Office đang mở (cả cửa sổ writer.odt).
2. Cắm USB Token, chờ khoảng 1–2 phút cho chứng thư số hiện ra.
3. Mở bản thử mới (đường dẫn sẽ được báo cùng bản build) với hồ sơ `C:\hst-test\docsign\owner-profile`, rồi mở tệp `C:\hst-test\docsign\writer.pdf`.
4. Bấm **Ký** → chọn chứng thư VNPT-CA → **Ký và lưu bản sao…** → lưu thành `writer-signed.pdf` trong `C:\hst-test\docsign` (tệp gốc giữ nguyên).
5. Nhập mã PIN khi được hỏi (chỉ nhập một lần).
6. Nếu ký thành công: cửa sổ hiện bản đã ký. **Ký xong chỉ đóng, không lưu lại.**
7. Nếu báo lỗi: chụp màn hình thông báo, gồm dòng "Thông tin kỹ thuật", bấm OK rồi đóng. **Không thử lại nhiều lần** (nhập sai PIN nhiều lần có thể khóa USB Token). Báo lại cho kỹ thuật viên; lỗi đã được ghi vào nhật ký HST.

After the retry I can verify `writer-signed.pdf` and read the `pdf-sign` line in `hst-office.log`, without using the token.

## Recurrence prevention

- **Monitoring gap:** Windows release builds log nothing for signing failures. The new HST-log entry closes this for PDF. ODF/xmlsec failures still log nothing; consider the same entry for the ODF signing dialog.
- **Test gap:** add a Windows CI test that signs a PDF and an ODF with a software key in a legacy CSP and verifies them. The CSP fallback runs only when CNG cannot open the key, and Microsoft CSP keys always open through CNG, so CI cannot hit the CSP branch without a third-party CSP. The C# probe above is the closest automated check.

## Unresolved questions

- Which call failed in the owner's PDF attempt (crypt32 CMS signing or key acquisition) cannot be confirmed without the token. The retry's log line will settle it, or confirm the fix.
- Not yet checked: whether Adobe/Foxit and HST's own Windows verifier accept the CSP-path CMS. OpenSSL accepts it; check on the owner's signed copy.
- The build runs for the first time on CI, so a Windows compile error is possible.
