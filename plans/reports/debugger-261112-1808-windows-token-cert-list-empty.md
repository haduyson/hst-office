# Windows "Chữ ký số" lists no certificate with the VNPT-CA token (HST4, 2026-11-12)

Status: root cause proven (read-only). Prototype fix on branch `fix/windows-token-certs` (commit 33554d7, worktree `/home/wt-win-token-certs`), not built, not merged.

## Root cause

HST Office does see the token's certificates in Windows, but it filters both of them out.

1. The two token certificates **are** in Admin's `CurrentUser\My`. Each one carries `CERT_KEY_PROV_INFO` that points to the CryptoAPI CSP "VNPT-CA Ace PKI Token CSP v1.0" (provType 1 PROV_RSA_FULL, keySpec 1 AT_KEYEXCHANGE, container present). The VNPT tool `vnpt-ca_ace_certd.exe` (HKLM Run key `SecureToken_VNPT_CA_ST3`) registers them in every session where someone is logged on. The registration step the owner asked about has therefore already happened, and doing it again would not change anything.
2. On Windows, LibreOffice 26.8 signing uses CNG only, and HST did not patch this:
   - The certificate list, `xmlsecurity/source/xmlsec/mscrypt/securityenvironment_mscryptimpl.cxx:333`, uses `CryptAcquireCertificatePrivateKey(COMPARE | CRYPT_ACQUIRE_ONLY_NCRYPT_KEY_FLAG)`. A certificate whose key CNG cannot open is skipped ("Not Privatekey found. SKIP"). Line 1011 (`HAS_PRIVATE_KEY`) has the same check.
   - PDF signing, `svl/source/crypto/cryptosign.cxx:1329`, uses `ONLY_NCRYPT`.
   - ODF/OOXML signing uses the external xmlsec 1.3.12 mscng backend, `src/mscng/certkeys.c` `xmlSecMSCngKeyDataCertGetPrivkey`, with `ONLY_NCRYPT`. Its RSA signing goes through `NCryptSignHash`.
   - The HST PDF viewer (`hst-pdf-viewer.patch`) and Writer, Sheets and Slides all reach the same `DocumentDigitalSignatures` → MSCrypt `getPersonalCertificates`. Microsoft documents `ONLY_NCRYPT` as "will only attempt to obtain the key by using CNG and will not use CryptoAPI".
3. The VNPT middleware provides only a CAPI CSP. It has no CNG KSP (the KSP list contains only Microsoft providers). It has no minidriver: `Calais\SmartCards\VNPT-CA Ace` has only `Crypto Provider` and ATR, with no `80000001` and no `Smart Card Key Storage Provider` value. CNG therefore cannot open these keys.

**Reproduction of the LibreOffice filter (read-only, no PIN, SSH session).** The test ran on kiemtra's store, which received the same two certificates at 18:06:50. It called `CryptAcquireCertificatePrivateKey(ONLY_NCRYPT | SILENT)` and got `ok=False err=0xC0000225` (not found) for both certificates. Separately, `NCryptOpenStorageProvider("VNPT-CA Ace PKI Token CSP v1.0")` returned `0xC0000225`, and the Microsoft Smart Card KSP opened normally. So every certificate from this token is dropped and the dialog is empty. This is consistent with the owner's view: the token tool sees 2 certificates, and HST "does not detect the token".

### Timeline (Asia/Saigon)
| Time | Event |
|---|---|
| 17:38 / 17:51 | Earlier probe: kiemtra store empty. kiemtra had no interactive session, so certd was not running for it. |
| 18:04:03 | HST4 reboot. Admin console session 1 and kiemtra session 2 log on at 18:04. |
| ~18:05 | Owner opens Chữ ký số: list empty. |
| 18:06:27 | certd writes both certificates to Admin `My` (file creation time). |
| 18:06:50 | certd writes the same two to kiemtra `My`. |
| 18:10–18:12 | My read-only probes: the certificates are present, with KEY_PROV_INFO pointing to the VNPT CSP, and the CNG lookup fails. |

At 18:05 the store may not have been filled yet, because certd needs about 2 minutes after logon. That is only a side issue: after 18:06 the list stays empty anyway because of the CNG filter.

### Certificate facts (masked)
| Thumb (8) | CN | Issuer | Valid | EKU |
|---|---|---|---|---|
| 0B0AF456 | CONG TY TNHH MTV CONG NGHE HA SON | VNPT-CA SHA2 | 2025-10-17..2028-10-18 | Document Signing |
| 040B82FB | CONG TY TNHH CONG NGHE HA SON | VNPT-CA SHA2 | 2026-05-26..2028-10-18 | Document Signing |

LocalMachine\My is empty, which is normal.

## Hypotheses: what was ruled out
| # | Hypothesis | Verdict | Evidence |
|---|---|---|---|
| 1 | The certificate never reaches Admin's My store | Eliminated | 2 files in `C:\Users\Admin\AppData\Roaming\Microsoft\SystemCertificates\My\Certificates`, with props 2, 3, 20, 32 and KEY_PROV_INFO pointing to the VNPT CSP. The registry `My` key does not exist, which is normal because the user My store is file-based. |
| 2 | HST/LibreOffice uses a Windows backend that filters these certificates out | **Confirmed** | ONLY_NCRYPT at the 3 sites above, plus the 0xC0000225 reproduction. NSS is not used for signing on Windows: `configure.ac:12066` sets USE_CRYPTO_MSCAPI for WNT, and `Library_xsec_xmlsec.mk` compiles only mscrypt plus NSS init/cipher on Windows. So *Options ▸ Security ▸ Certificate path* has no effect on Windows signing. |
| 3 | The problem is specific to CSP-only tokens | Confirmed in mechanism; vendors partly unverified | Any token whose middleware provides a KSP or minidriver (for example Feitian ePass2003 with a minidriver, or SafeNet) works through the Microsoft Smart Card KSP. Any CSP-only middleware fails the same way. Public LibreOffice bugs describe the same symptom from 6.2 onward, when LibreOffice moved from xmlsec mscrypto (CAPI) to mscng (tdf#127125 and tdf#94903 report "worked in 6.1.6"). Desktop PDF signers such as Adobe and Foxit, and the VNPT Plugin, use CAPI or PKCS#11, which is why they work. |

HST extension: `usb_token.py:70-72` shows a fixed Windows message and detects nothing. This is a UX gap only and not the cause.

## Fix options

**Option A (recommended, prototyped): add a CAPI fallback in the engine.** Patch `patches/libreoffice/hst-windows-csp-token-keys.patch`, listed in `series` after `hst-digital-signature.patch`:
- The certificate list and `HAS_PRIVATE_KEY` try CNG as before. If CNG fails, they accept the certificate when its KEY_PROV_INFO names an installed CAPI CSP (`CryptEnumProvidersW`). This check reads only the property and never opens the key, so listing does not touch the token or ask for the PIN.
- PDF signing (svl) changes `ONLY_NCRYPT` to `PREFER_NCRYPT`. `CMSG_SIGNER_ENCODE_INFO` accepts either handle type, and dwKeySpec tells crypt32 which one it got.
- ODF/OOXML signing adds a nested patch, `external/xmlsec/hst-mscng-capi-token-keys.patch.1` (registered in `UnpackedTarball_xmlsec.mk`). When CNG cannot open the key, it acquires the key through CAPI and signs RSA PKCS#1 v1.5 with `CryptCreateHash` / `HP_HASHVAL` / `CryptSignHashW`, reversing the byte order. On copy it uses CryptContextAddRef, so there is no second PIN prompt.
- User effort is zero: plug in the token, wait for the VNPT tool to register the certificates (it does this automatically), then use Chữ ký số. The vendor's own PIN dialog appears.
- Pros: small and aimed at the cause. It works for every CSP-only Vietnamese token (VNPT, and any Viettel, BKAV, FPT or Misa model that ships only a CSP), keeps the Windows store UX, and leaves the CNG path unchanged.
- Risks:
  - The vendor CSP is registered as PROV_RSA_FULL. If it rejects `CALG_SHA_256`, signing fails with an error. The cause would be visible in the logs, and VNPT's own SHA-256 e-invoice signing suggests the CSP supports it, but this is unverified.
  - Stale certificates may be listed if the vendor tool leaves them in My after the token is removed. Signing then fails with a CSP error.
  - The patch has not been compiled. This Linux host has no Windows SDK.
- Verification needed: a Windows CI build, then one supervised console signing run by the owner (the PIN is typed by the owner only). This also checks the SHA-256 risk.

**Option B: NSS plus the vendor PKCS#11 module (`vnptca_p11_v8.dll`) on Windows, as on Linux/macOS.** Not recommended now. Windows has no NSS signing path at all: configure forces MSCAPI, there is no xmlsec-nss and no NSS SecurityEnvironment. This option means a large build fork, two certificate sources, and HST-side PKCS#11 module registration per vendor (`pkcs11-modules.json` needs Windows rows). The benefits are one cross-platform path and independence from CSP/KSP quality. Keep it as a fallback if Option A's CAPI path fails on some vendor.

**Option C: the brief's (a), "register certificates into CurrentUser\My via the CSP".** Rejected. Those certificates are already registered exactly that way, and it is the CNG-only consumer that rejects them. A different idea, shipping or requiring a KSP/minidriver, depends on the vendor and is not under our control. HST could ask VNPT whether a minidriver build of Ace middleware exists.

**Option D: extension UX, a small follow-up to A.** On Windows, the USB Token setup button should detect a CSP-only token (a `Calais\SmartCards` card with a CSP and no `80000001`, or certificates in My whose CSP has no KSP) and say so. Suggested message: "Đã thấy chứng thư số của USB Token trong Windows. Mở Tệp tin ▸ Chữ ký số để ký; khi được hỏi, nhập mã PIN trên hộp thoại của nhà cung cấp token." On builds without fix A, the message should instead be: "Phiên bản này chưa dùng được USB Token chỉ có CSP (VNPT-CA…). Vui lòng cập nhật HST Office."

## Owner steps now (Vietnamese)
- Kiểm tra: mở `certmgr.msc` ▸ Cá nhân ▸ Chứng chỉ. Bạn sẽ thấy 2 chứng thư VNPT-CA, mỗi cái có dòng "Bạn có khóa riêng tương ứng". Như vậy token đã được đăng ký vào Windows, **không cần bấm thêm nút nào** trong VNPT-CA Token Manager.
- Danh sách trong HST Office vẫn trống. Đây là lỗi của HST: bản hiện tại chỉ nhận token có trình điều khiển kiểu mới (CNG), còn token VNPT-CA Ace dùng kiểu cũ (CSP). Bản sửa đang được làm.
- Tạm thời, để ký PDF, hãy dùng phần mềm ký của VNPT hoặc Adobe/Foxit Reader. Chưa có cách tạm để ký tài liệu ODF/DOCX bằng HST trên Windows.
- Không cần cài lại driver và không cần đăng ký lại chứng thư.

## Next steps
1. Build `fix/windows-token-certs` on Windows CI. Check `-Werror` and confirm the nested xmlsec patch applies in UnpackedTarball.
2. Run a supervised console test on HST4 (kiemtra session, since kiemtra's store also has the certificates now). First confirm the list shows 2 certificates with no PIN prompt. Then the owner signs a synthetic `writer.odt` and `writer.pdf` and types the PIN.
3. Add Option D's message. Add a regression check that the certificate list does not open any key, for example a log assertion.
4. Monitoring gap: the SoftHSM2 signing test covers only NSS (Linux). Windows signing has no automated coverage. Consider a CI test with a software CAPI key (Microsoft Enhanced CSP container) on the Windows runner, to exercise the CAPI fallback.

## Evidence files
- `/tmp/claude-0/-home-office/9b7a3a59-b584-43cf-95a7-4b248497ec7a/scratchpad/certempty/out1.txt` (store probe; user file paths scrubbed)
- `/tmp/claude-0/-home-office/9b7a3a59-b584-43cf-95a7-4b248497ec7a/scratchpad/certempty/out2.txt` (Calais / CNG / LibreOffice filter reproduction)
- `/tmp/claude-0/-home-office/9b7a3a59-b584-43cf-95a7-4b248497ec7a/scratchpad/certempty/out3.txt` (timestamps)
- Probe scripts are in the same folder. Copies are in `C:\hst-test\ps` on HST4.

Sources: [MS Learn CryptAcquireCertificatePrivateKey](https://learn.microsoft.com/en-us/windows/win32/api/wincrypt/nf-wincrypt-cryptacquirecertificateprivatekey), [tdf#127125 report](https://lists.freedesktop.org/archives/libreoffice-bugs/2019-August/211261.html), [tdf#94903](https://www.libreoffice.org/bugzilla/show_bug.cgi?id=94903), [Feitian ePass2003 (OpenSC wiki)](https://www.github.com/OpenSC/OpenSC/wiki/Feitian-ePass2003), [Viettel-CA install guide (NEAC)](https://neac.gov.vn/en/news/detail/tools/instructions-for-installing-viettel-ca-digital-signature-227.htm)

## Unresolved questions
1. Does the VNPT CSP accept `CALG_SHA_256` on a PROV_RSA_FULL handle? This can only be confirmed by a signing run with the owner's PIN.
2. Does certd remove the certificates from My when the token is unplugged? If not, stale entries will be listed.
3. Which middleware model (CSP-only, or with minidriver/KSP) do the Viettel, BKAV, FPT and Misa tokens ship today? Public documentation does not say. Check with `certutil -csplist` on a machine that has each token.
