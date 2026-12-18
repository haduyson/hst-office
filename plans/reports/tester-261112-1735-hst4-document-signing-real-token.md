# HST4 document signing with the owner's real USB token (2026-11-12)

Status: DONE_WITH_CONCERNS. The fix build lists the two VNPT-CA certificates and the pre-fix build lists 0, under identical conditions. The fix was verified from an administrative image, so the installed product is unchanged. No signature was created, no PIN was requested or entered, and no private key was used. The one real signing is for the owner at the console.

## Results

| Step | Scenario | Result | Evidence |
|---|---|---|---|
| 1 | Installed build (1.0.1.10000, ProductCode `{651EAC8D-…}`) | Unchanged | Not installed or modified |
| 1 | kiemtra CurrentUser\My | 2 certificates with keys | Both issued by VNPT-CA SHA2, valid to 2028-10-18. Company names masked. Thumbprint prefixes 0B0AF456 and 040B82FB. |
| 1 | Token reader | Detected | "Microsoft Usbccid Smartcard Reader (WUDF)", USB vendor 096E, OK |
| 3 | Pre-fix control, installed build | 0 listed | `SEInitializer` → `getPersonalCertificates()` under my own profile, same script. Log: `C:\hst-test\docsign\logs\list-certs-control-installed-1.0.1-2.txt` |
| 3 | Fix build, administrative image | **2 listed** | Same script and profile setup. Log: `C:\hst-test\docsign\logs\list-certs-image-1.0.1-fix-2.txt`. Masked subjects: "CONG TY TN…" ×2, issuer "VNPT-CA SH…" ×2. |
| 3 | Image is a different build | Confirmed | Every xmlsec and xmlsecurity DLL differs from the installed tree (xmlsecurity.dll, libxmlsec.dll, libxmlsec-mscng.dll, dbaxmllo.dll, xmlreaderlo.dll, libxml2.dll). |
| 3 | Smart card service needed for the listing? | No, not for the listing | The SSH session cannot access the card (`certutil -scinfo` returned 0x80070005), but the fix build listed both certificates from the same session. The listing needs no card access, consistent with the patch deciding from the key-provider property alone. |
| 3 | PIN prompt | None | The run completed without any prompt. |
| 2 | Administrative image | Created | `C:\hst-test\install\token-fix`, 5585 files, 675.7 MB, `msiexec /a … /qn`, exit 0. Log: `C:\hst-test\install\admin-token.log`. `program\soffice.exe` reports 1.0.1. |
| 2 | Installation of the fix | Not done (by instruction) | The installed product and the owner's instances were not touched. |
| 4 | Clean-up | Done | 0 of my soffice processes remain. The owner's Admin instances (PIDs 2480 and 4220, plus launchers) were untouched. |

Earlier steps, unchanged: the synthetic files are in `C:\hst-test\docsign` (`writer.odt`, `writer.docx`, `writer.pdf`, `sheet.xlsx`, `sheet.ods`, `slides.odp`, `slides.pptx`), each with the required marker text. The password-protected PDF is not prepared.

## Open concern: installing the fix over 1.0.1.10000

The fix MSI has ProductCode `{ECCB876F-1ADA-47CC-AE3F-236623432256}` and the same ProductVersion 1.0.1.10000 as the installed build. The Upgrade table removes older products up to 1.0.1.10000 inclusive, but the same-version entry may block the install with a "newer version installed" error. This was not tested, because the install was not allowed. The image test does not cover this question.

## Owner steps (Vietnamese UI, at the HST4 console)

Do this as `kiemtra` in the console session, since the certificates are in kiemtra's store. Coordinate with the other tester first, because they use the same account.

1. Cắm token vào cổng USB (đã cắm) và đăng nhập tài khoản `kiemtra` trên màn hình HST4.
2. Nhấn Win+R, dán lệnh sau rồi Enter. Lệnh này chạy bản vá từ thư mục cài đặt tạm, với hồ sơ riêng:
   `"C:\hst-test\install\token-fix\program\soffice.exe" -env:UserInstallation=file:///C:/hst-test/docsign/owner-profile`
3. Chờ cửa sổ HST Office mở. Nếu hỏi về hồ sơ hoặc lần đầu chạy, chọn tiếp tục.
4. Tệp tin ▸ Mở… và chọn `C:\hst-test\docsign\writer.odt`.
5. Tệp tin ▸ Chữ ký số ▸ Ký tài liệu… Chọn một trong hai chứng thư VNPT-CA. Nhập mã PIN **chỉ trên màn hình của bạn**, không gửi cho ai, rồi bấm Ký.
6. Tệp tin ▸ Lưu thành… và lưu thành `C:\hst-test\docsign\signed-writer.odt`.
7. Chụp ảnh: hộp chọn chứng thư (che tên công ty nếu muốn), thông báo sau khi ký, và biểu tượng chữ ký trên thanh trạng thái. Gửi cho tôi.
8. Đóng cửa sổ HST bằng Tệp tin ▸ Thoát. Không dùng Task Manager để tắt.
9. Nếu menu có tên khác, chụp ảnh menu Tệp tin và báo lại.

If the owner does not want to use the Admin account for any step, these steps work without touching the installed product.

## Bugs and concerns

- The pre-fix build lists 0 certificates even though two VNPT-CA certificates with keys sit in the kiemtra store. The fix build lists both. This confirms the cause report.
- Same-version install with a new ProductCode: not tested (see above).
- The Windows setup button gives no feedback when the driver or token is missing (low severity, unchanged).
- The `kiemtra` account is in the Administrators group, so per-user tests should also run as a standard user.

## Unresolved questions

1. Does the same-version MSI install over 1.0.1.10000, or does the old build need removal first? Test when the owner allows an install.
2. Does the real signing succeed with the fix build? It is for the owner to run at the console, and the result depends on the PIN step.
3. Should the Windows setup button check for the driver and token and show a specific message? This is a product decision.
