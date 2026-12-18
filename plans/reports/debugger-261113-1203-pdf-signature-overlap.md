# Ô chữ ký PDF bị chữ đè lên nhau: nguyên nhân và cách sửa (2026-11-13)

## Tóm tắt (tiếng Việt)

- **Tệp PDF đã ký của chủ sở hữu không bị lỗi.** Chữ ký hợp lệ và tài liệu còn nguyên vẹn. Hình chữ ký trong tệp có 3 dòng, không dòng nào đè lên dòng nào.
- **Nguyên nhân chữ bị đè:** sau khi ký, HST PDF mở lại bản đã ký trong khi bảng "Ký số" vẫn đang mở. Lúc mở lại, chương trình lại đặt khung chọn vị trí mặc định lên trang. Khung này có viền nét đứt và dòng chữ "Vị trí chữ ký số" ở giữa, và nằm **đúng chỗ** chữ ký vừa ký, nên chữ của khung đè lên chữ của chữ ký.
- Ô "Hiện hình chữ ký trên trang" đã bị bỏ tích, nhưng khung vẫn còn. Lý do: lệnh bỏ tích (`set_active`) không chạy hàm xử lý, còn `loadDocument()` thì đặt lại khung mà không kiểm tra ô này. Lỗi này đã được dựng lại trên Linux và đã được chứng minh đã sửa xong.
- **Phần sửa lỗi** là bản vá `hst-pdf-signature-placement-after-sign.patch`, đã thêm vào cuối series. Khi có người ký thứ hai, khung mặc định của họ được xếp lên phía trên chữ ký trước thay vì đè lên.
- **Phần thiết kế mới** là bản vá `hst-pdf-signature-appearance-layout.patch`, đã có trong series. Theo quyết định của chủ sở hữu lúc 13:45, bản vá dùng **mẫu B** (kiểu văn bản hành chính NĐ 30):
  - chữ đen, phông có chân Liberation Serif được nhúng vào tệp, nền trắng, viền xám đậm mảnh 0,5 pt, không có dấu tích;
  - các dòng "Ký bởi", "Cơ quan" (chỉ hiện khi khác tên người ký), "Thời gian ký: dd/mm/yyyy hh:mm:ss +07:00" và "Lý do";
  - cỡ chữ bắt đầu 10 pt và tự thu nhỏ cho vừa khung.

  Hình chụp thật (cả trường hợp tên dài) nằm trong `plans/reports/pdf-signature-layouts/`.
- **Ảnh chữ ký/con dấu (không bắt buộc)** là bản vá `hst-pdf-signature-image.patch`, dòng cuối series, commit d6df915.
  - Bảng "Ký số" có thêm: ô "Chèn ảnh chữ ký/con dấu", nút "Ảnh chữ ký…" và "Ảnh con dấu…" kèm ảnh xem trước, chọn "Ảnh bên trái, chữ bên phải" hoặc "Ảnh phía trên, chữ phía dưới", và nút "Không dùng ảnh".
  - Nhận PNG/JPG, tối đa 5 MB và 6000 điểm ảnh mỗi cạnh.
  - Lựa chọn và đường dẫn ảnh chỉ lưu trong hồ sơ người dùng.
  - Con dấu in đè lên 1/3 bên trái chữ ký.
  - Khung tự lớn lên 240×90 (ảnh bên trái) hoặc 200×120 (ảnh phía trên).
  - Đã thử 6 trường hợp: chữ ký hợp lệ ở tất cả, mỗi ảnh chỉ nhúng một lần và giữ nền trong suốt.
  - Đã cập nhật trang trợ giúp ký số USB token.
- **Bản build chính thức:** bản a96a417 bị đóng chương trình khi ký có khung chữ ký. Lỗi do hàm định dạng thời gian ký, đã sửa ở 31bc59e.
  - Đã thêm bài kiểm tra tự động `tests/runtime/check-pdf-signature-box.py` (6 trường hợp), chạy được trên mọi bản .deb hoặc .msi.
  - Bản 31bc59e đạt cả 6/6 trường hợp trên Linux và trên Windows (máy HST5).

## Evidence

**Signed file** `C:\hst-test\docsign\writer-da-ky.pdf` (76,038 bytes, written 12:01:54). It was pulled read-only to `/data/hst-agents/sig-overlap/evidence/`. pdfsig output:

| Check | Result |
|---|---|
| Signer CN | CÔNG TY TNHH CÔNG NGHỆ HÀ SƠN, issued by VNPT-CA SHA-256 |
| Signature type and digest | ETSI.CAdES.detached, SHA-256 |
| Signing time | 2026-11-13 12:01:43 +07:00 |
| Byte ranges | `[0-15828] [65830-76038]`, "Total document signed" |
| Signature | **Valid** |
| Certificate chain | "unknown": the VNPT root is not in the local NSS store |

**Appearance stream** (widget obj 27 → XObject obj 21, `/Rect[0 0 595 841]`):

- The box is `339.3 89.989 200.05 70.05 re`.
- Text is LiberationSans (embedded subset) at 11 pt. It is drawn as three `Td` lines at y = 133.5, 121.2 and 108.9. That is a 12.3 pt leading, which matches the font's ascent + descent of 1.116 em.
- No two lines share a y value and the text does not overflow the box. The poppler render of the file is clean: `pdf-signature-layouts/owner-file-pdf-render.png`.
- **So the PDF content is not the overlap.**

**Where the box is built:** `xmlsecurity/source/hstpdf/pdfviewersigning.cxx` `createAppearance()` (from `hst-pdf-viewer.patch`, then `hst-pdf-signature-reason.patch` and `hst-pdf-sign-encrypted.patch`). It draws VCL `DrawText(MultiLine|WordBreak)` into a metafile, then plays it into PDFWriter.

**What the viewer paints on top:** `pdfpageview.cxx` paints the placement overlay whenever `m_oPlacement` is set. The overlay is a translucent green fill, a dashed border and the semibold centred `STR_HSTPDF_SIGNATURE_PLACE` "Vị trí chữ ký số".

**Default placement:** `PdfViewerWindow::defaultPlacement()` puts the box at x = 595.3 − 56 − 200 = 339.3 and y = 841.9 − 90 − 70, which is PDF bottom 89.99. **That is the exact rectangle of the owner's signature.**

**Code path after signing:** `PdfViewerWindow::sign()` (fresh-applied batch4, `pdfviewerwindow.cxx:781-790`) runs:

```
m_xPages->setPlacement(std::nullopt);
loadDocument(aTarget, ...);          // -> if (m_xSignPanel->get_visible()) { defaultPlacement(); ... }
m_xPages->goToPage(nPage);
m_xVisible->set_active(false);       // weld Toggleable::set_active = disable_notify_events(): VisibleToggleHdl not run
m_xPages->setPlacementMode(false);
```

Two details make this fail:
- `loadDocument()` calls `defaultPlacement()` without checking `m_xVisible`.
- `include/vcl/weld/Toggleable.hxx:33` suppresses the toggle handler, so nothing clears the placement afterwards.

**The build the owner used** (probe/win-token-info-printer @ 104f175a) has `hst-pdf-viewer`, `hst-pdf-sign-encrypted` and `hst-pdf-signature-reason` patches that are byte-identical to batch4.

## Reproduction (Linux)

**Setup:**
- Private extraction of the batch4 deb `rc_1.0.2-batch4-67106e8f95`.
- A throwaway self-signed NSS certificate "CÔNG TY TNHH THỬ NGHIỆM CHỮ KÝ HST", with `CertDir` set in a fresh profile.
- `writer.pdf`, rebuilt by cutting the owner's file at its first `%%EOF`, so the page content is identical.
- Xvfb :87, driven by xdotool (`/data/hst-agents/sig-overlap/scripts/sign-flow.sh`).

**Flow:** Ký số → Chọn chứng thư số → Ký và lưu bản sao.

**Before the fix:** the viewer shows the dashed placement box and "Vị trí chữ ký số" over line 2 of the new signature (`before-fix-viewer-overlap.png`, `before-fix-viewer-full.png`). The "Hiện hình chữ ký trên trang" checkbox is shown unticked at the same moment.

**After the fix:**
- The fix was tested with a private `libxmlsecurity.so` built from the fresh-apply output and linked with `-z defs` against the deb.
- The same flow shows only the signature (`after-fix-viewer.png`).
- Re-ticking the option puts the next signer's box above the first signature (`after-fix-second-signer-placement.png`).

## Hypotheses tested

| Hypothesis | Result |
|---|---|
| Line spacing or leading in the appearance stream too small | Eliminated: 12.3 pt leading at 11 pt, distinct y values |
| Font not embedded, or wrong glyph advances | Eliminated: subset embedded, `/Widths` match, ToUnicode present, poppler render clean |
| Text too long for the box (not wrapped) | Eliminated for this file: it wraps to 3 lines inside a 70 pt box. It is a **latent** risk for long names plus a reason, because the font size assumed 2–3 lines. The layout patch handles it. |
| Second signature stacked on the first | Not this file (only 1 signature). It is a real path, because the default box always sat at the same spot. The fix patch now stacks the boxes. |
| **Viewer overlay drawn over the signature after reload** | **Confirmed** by code path, matching coordinates and the GUI reproduction |

## Fix: `hst-pdf-signature-placement-after-sign.patch`

This patch is already appended as the last series line.

- `sign()`: switch the option and the placement mode off **before** `loadDocument()`.
- `loadDocument()`: call `defaultPlacement()` only while `m_xVisible` is active.
- `defaultPlacement()`: move y up by `getSignatureCount() × (70 + 10)` pt. HST widgets cover the whole page, so the earlier boxes cannot be located; stacking is the safe default.

## New design: `hst-pdf-signature-appearance-layout.patch` (layout B, chosen by owner 13:45)

Already in the series (coordinator commit 80ddc84). Reworked to layout B at **21a73c4**.

**What the box shows** (black text on a white background, 0.5 pt dark grey frame, no tick):

```
Ký bởi: <CN>
Cơ quan: <O>            (only when O differs from CN)
Thời gian ký: dd/mm/yyyy hh:mm:ss +07:00
Lý do: <reason>         (only when given)
```

**Font: Liberation Serif.**
- It is bundled with the suite on Linux, Windows and macOS. `MORE_FONTS` is in the build config, and `build-config/*.conf` has no `--without-fonts`.
- It has the metrics of Times New Roman, the font NĐ 30 uses.
- It covers all of Vietnamese (U+1EA0–1EF9 plus ăâđêôơư), checked with fontTools.
- Its fsType is 0, so embedding is allowed.

**No silent substitution.** `serifFamily()` takes the first of these fonts that is installed (`IsFontAvailable`) and has every glyph of the text (`HasGlyphs == -1`): Liberation Serif, Noto Serif, Times New Roman, DejaVu Serif. Noto Serif and DejaVu Serif are bundled too. If none qualifies, it logs a SAL_WARN and still uses Liberation Serif.

**Size and layout.** The font starts at 10 pt (the size NĐ 30 uses) and shrinks in 0.5 pt steps, down to 5 pt, until `GetTextRect` fits the box minus the 6/3 pt padding.

**Fix vs design:**
- The overlap fix is the other patch, `hst-pdf-signature-placement-after-sign.patch`.
- This patch is design only: new fields and labels, time with seconds and UTC offset, serif style, and shrink-to-fit. Shrink-to-fit also removes the latent overflow for long names.

**Real renders** (Linux repro, private lib built from the fresh-apply output) are in `pdf-signature-layouts/`. `layout-b-*.png` now holds real renders instead of mockups.

| Case | Render | pdfsig |
|---|---|---|
| Short company name, O = "HST Test", no reason → 4 lines, 10 pt | `after-layout-b-pdf-render.png` (= `layout-b-nd30-plain.png`) | Valid, total document signed |
| Long CN + long O + long reason → 7 lines, shrunk, inside 200×70 | `after-layout-b-pdf-render-long.png` (= `layout-b-nd30-plain-long.png`), viewer: `after-layout-b-viewer-long.png` | Valid, total document signed |

- pdffonts shows the box font as an embedded subset `BAAAAA+LiberationSerif` (TrueType).
- Mockups A and C stay in `pdf-signature-layouts/` for reference. `superseded-layout-a-pdf-render.png` is the earlier layout-A real render.

**Research summary** (sources below):
- E-invoice templates bake in a static green tick and "Signature Valid", even when nothing was verified, which misleads on tampered files.
- NĐ 30/2020 Phụ lục I covers the images and the copy annotation:
  - the signer's image is a blue PNG;
  - the organisation's stamp is a red PNG that overlaps the signer's image by about 1/3 on the left;
  - copies and attachments carry the time in ISO 8601 with the VN timezone, in Times New Roman 10 pt black.
- CA tools such as Viettel MySign and the VGCA plugin offer image + info, image only, or info only. Their fields include Ký bởi/labels, email, Cơ quan, Chức vụ and Thời gian ký.

## Optional signature and seal images: `hst-pdf-signature-image.patch` (owner request 14:0x)

The patch is the last line of the series, in commit **d6df915**.

**Panel ("Ký số"), placed under "Hiện hình chữ ký trên trang":**
- "Chèn ảnh chữ ký/con dấu", off by default.
- "Ảnh chữ ký…" and "Ảnh con dấu…", each with a thumbnail of up to 64×40 px. Choosing an image switches the option on, so the two buttons stay usable while it is off.
- A layout list: "Ảnh bên trái, chữ bên phải" (default) or "Ảnh phía trên, chữ phía dưới".
- "Không dùng ảnh", which clears both images and the option.

**Settings and privacy:**
- Four new settings are stored in the user profile only: `org.openoffice.Office.HSTPdfViewer/Signing` `UseImages`, `SignatureImageURL`, `SealImageURL` and `ImagesAbove`.
- An image file that is missing or no longer valid at the next start leaves its slot empty.
- Images go into nothing except the PDFs the user signs. Nothing is uploaded.

**Accepted files** (`readSignatureImage`):
- PNG, with transparency kept, or JPEG.
- The file must be 5 MB or smaller. The pixel size is read from the file header (`GraphicDescriptor`) before anything is decoded, and must be 6000 px or less per side. A small file can still decode to a huge bitmap, which is why the header is checked first.
- Rejected files get a warning dialog: `image-ui-reject-oversize.png`.

**Rendering:**
- Text follows the layout B rules.
- Images keep their aspect ratio. In the left layout they take at most 45% of the box width; in the above layout they take the upper half.
- Text shrinks, down to 5 pt, into the remaining space.
- When both images are used, the seal is printed over the left third of the signature, as in NĐ 30 Phụ lục I. The signature is drawn at 60% of the seal's height.
- Each image is drawn once: one image XObject per image, with its alpha channel as an SMask. Each is reduced to 300 dpi at its drawn size.

**Default box size.** The default box grows when images are used, so the text stays legible:

| Images | Layout | Default box |
|---|---|---|
| None | — | 200×70 pt |
| Signature and/or seal | Left | 240×90 pt |
| Signature and/or seal | Above | 200×120 pt |

At 200×70 with a signature on the left, the text drops to about 4–5 pt. A box that is still at a default size follows the image settings; a box the user drew keeps its size. Screenshots: `image-ui-chosen.png`, `image-ui-layout-above.png`, `image-ui-reset.png`.

**Test images.** Both are synthetic, made with PIL: a blue scribble, and a red round seal reading "CÔNG TY TNHH THỬ NGHIỆM • MẪU KHÔNG CÓ GIÁ TRỊ". Files: `test-image-synthetic-*.png`.

**Results** (Linux repro, private lib built from the fresh-apply output, profile seeded with the image settings):

| Case | Render | pdfsig | Image XObjects (incl. SMask) |
|---|---|---|---|
| No image | `image-case-0-no-image.png` | Valid, total | 0 |
| Signature (left) | `image-case-1-signature.png` | Valid, total | 2 (1 + SMask) |
| Seal only (left) | `image-case-2-seal-only.png` | Valid, total | 2 |
| Signature + seal (left) | `image-case-3-signature-seal-left.png` | Valid, total | 4 |
| Signature (JPEG) + seal (above), with reason | `image-case-4-signature-seal-above.png` | Valid, total | 4 |
| Long name, organisation and reason, both images (left) | `image-case-5-long-name-both.png` | Valid, total | 4 |

**UI checks** (Xvfb, xdotool):
- Choosing a 7000 px PNG shows "Ảnh quá lớn: tối đa 6000 × 6000 điểm ảnh…".
- Choosing the signature and seal through the file dialog writes the 4 settings to `registrymodifications.xcu`.
- Switching the layout resizes the default box.
- "Không dùng ảnh" resets the settings to false and empty, and the box back to 200×70.

**Platforms and token.**
- The appearance is built before the signing step, with VCL/PDFWriter only. That path is the same on Windows, Linux and macOS and the same for CSP tokens and software certificates.
- `signPdf`'s signature is unchanged: the images ride in `SignaturePlacement`.
- Only the Linux path with a software NSS certificate was run here.

**Strings.** en-US source strings are in `.ui` and `strings.hrc`; Vietnamese is in `messages.po`.

**Help.** Section 7 of `ky-so-usb-token` gained a new step. Both copies were updated: `website/office.hasontech.vn/huong-dan/ky-so-usb-token/index.html` and `extensions/hst-vietnamese-tools/help/ky-so-usb-token.html`.

**Unit test.** `testSignatureImages` covers accept, too many pixels from the header only, file too large, unreadable, and a signature with both images that verifies and keeps `/SMask`. It passes a syntax check (`g++ -fsyntax-only` against the shared tree's headers) and passed through the build queue on 2026-11-14 (see the official-builds section).

## Official builds: release crash, fix, and the new runtime check (2026-11-13 evening)

### The crash

**Symptom.** The first official Linux build of the image work (a96a417, q261113-161514-6b51) crashed on every visible signature, including the case with no images (SIGSEGV in `createAppearance`).

**How it was located.** I resolved the stack frames against the build slot's unstripped `instdir/program/libxmlsecurity.so` with `addr2line -i`. The crash is inside the `OUString` concatenation in `formatSigningTime`.

**Root cause** (introduced by the layout-B patch):
- In `formatSigningTime`, the `twoDigits` lambda had no declared return type, so it deduced `rtl::StringConcat`.
- That object held references to the lambda's own temporaries, which were destroyed when the lambda returned.
- My private test library was built at `-O1` and happened to work. The release build is optimized.

**Proof.** I swapped privately built `-O2` libraries into the official deb:
- With the old lambda, signing crashes.
- With `-> OUString` declared on the lambda, the signature is valid.

**Fix.** 31bc59e, in `hst-pdf-signature-appearance-layout.patch`. The image patch was only regenerated for context. fresh-apply ends with 0.

### A11y build failure (a96a417 → fixed earlier)

The earlier build d6df915 stopped at the gla11y step, because the two new thumbnails had no accessible name. That was fixed in a96a417. I now run `gla11y-fresh-tree.sh` before submitting any build.

### New runtime check: `tests/runtime/check-pdf-signature-box.py`

Commit ae4c472, split in ba21632 into the check and `tests/runtime/pdf_signature_box_fixtures.py` (images, sample PDF, certificates, office start) for the 199-line limit, with no change in behaviour. The split version passes 6/6 again on the official Linux .deb (q261113-184151-98ab), and `check-authored-lines` reports 0 failures. Batch-5 QA can run it on any build.

**How to run it:**
- Linux (built .deb): `<instdir>/program/python check-pdf-signature-box.py --instdir DIR --out DIR --display :N`. The certificate comes from a fresh NSS database created with `certutil`.
- Windows (installed or administrative-extracted MSI): `<install>\program\python.exe check-pdf-signature-box.py --install DIR --out DIR`, run in the console session. A self-signed certificate with a software key is put in `CurrentUser\My` and removed afterwards.
- macOS: exits with 77 (not supported yet).

**What it does.** It creates a synthetic PDF and synthetic PNG images itself; no real seal or real person's signature is used. It sets the panel's user settings, and the certificate is found through `LastCertificateThumbprint`, so no dialog has to be driven. It then signs with `.uno:HSTPdfSign` in 6 cases: no image, signature, seal, both images on the left, both above, and long text.

**Pass criteria for each case:**
- the office survives the signing;
- the file has exactly 1 signature, and it is valid (the certificate itself is not trusted);
- the update holds one image XObject per image, each with an `/SMask`;
- the viewer render has blue or red pixels only when the matching image is used (compared with the no-image case).

**Proof that it catches the crash.** On the crashing a96a417 deb it reports FAIL with "illegal object given". With the fixed library swapped in, it passes.

### Results on the official builds of 31bc59e

| Platform | Package | check-pdf-signature-box | pdfsig on the outputs | Evidence |
|---|---|---|---|---|
| Linux | q261113-184151-98ab .deb | **6/6 PASS** | — | `linux-official-*.png`, `linux-official-check-result.json` |
| Windows (HST5, kiemtra console, administrative extraction `D:\hst-test\sigbox\inst`) | q261113-184234-3f10 MSI | **6/6 PASS** | 6/6 "Signature is Valid / Total document signed" | `windows-official-*.png`, `windows-official-check-result.json` |

Other checks on the Linux deb:
- The xdotool sign flow (no image; signature + seal) gives valid pdfsig, 0 and 4 image XObjects respectively, and no placement overlay after signing: `linux-official-viewer-after-sign-both.png`.
- The test certificate was removed on HST5 (0 left), and no office from the test copy is still running.

**`testSignatureImages` (unit test): PASS** (2026-11-14), run with build-queue `--test 'CppunitTest_xmlsecurity_pdfsigning'`.

| Job | Ref | CppunitTest_xmlsecurity_pdfsigning |
|---|---|---|
| q261113-221717-e303 | fix/pdf-signature-appearance@ae4c472 | PASS (159 s) |
| q261113-221718-2eed | rc/1.0.2-batch4@d071caa (base) | PASS (198 s) |

`compare` shows pass/pass, so nothing regressed. The test log shows two compiler warnings and nothing else to fix:
- What: `-Wmissing-field-initializers` at `pdfsigning.cxx:1019` and `:1284`, because the existing `SignaturePlacement{page, rect, size}` initialisers leave out the new image fields.
- Why harmless: the build does not treat warnings as errors (`ENABLE_WERROR` is empty), and the omitted fields get their default values.
- Possible tidy-up: give `aSignatureImage` and `aSealImage` a `{}` initializer, together with the next functional change.

## Verification and branch

- **Branch** `fix/pdf-signature-appearance` @ **ba21632** (ba21632 = check split, test-only). Order: 21a73c4 layout B, d6df915 images, a96a417 a11y names, 31bc59e release crash fix, ae4c472 runtime check:
  - dbe1d18: the fix.
  - 315f608: layout A.
  - 80ddc84: coordinator added the layout patch to the series.
  - 21a73c4: layout B.
  - No CI ran, and nothing was pushed to main.
- **fresh-apply2.sh:** the last line is 0. The fresh-applied `strings.hrc`, `pdfviewersigning.{cxx,hxx}`, vi `messages.po` and `pdfviewerwindow.cxx` are byte-identical to the sources compiled for the runtime test.
- **Runtime test:** a private `libxmlsecurity.so` linked with `-z defs` against the batch4 deb, plus an `xsc.mo` compiled from the patched po. This is not yet an official local build: S0 was asked to build 21a73c4 for a re-run.
- **Test-harness pitfall:** the earlier layout-A run reused objects compiled before `CertificateDescription` gained a member. That only garbled the panel's certificate card. The layout-B runs rebuilt every object that sees the header, and the card is correct.
- **Unit test:** none added. PDFium's text page does not extract widget appearances, so a layout assertion would need new extraction code. The GUI repro covers this.
- **Cleanup:** my Xvfb :87 and soffice are stopped, and the private deb's original lib and `.mo` are restored. On HST4, only the read-only listing and copy were done.

## Recurrence prevention

- Any state that `loadDocument()` rebuilds must respect the panel widgets. Weld `set_active()` never runs the toggle handlers, so code that changes widgets programmatically must update the dependent state itself.
- A viewer GUI regression check (sign → reload → no placement overlay) would catch this. The xdotool flow in `scripts/sign-flow.sh` is a starting point.

## Sources

- ND 30/2020 Phụ lục I: https://hcmyu.hpu2.edu.vn/public/fileupload/source/TAI%20LIEU/Phuluc1.pdf
- Viettel MySign Desktop manual: https://itc.utt.edu.vn/wp-content/uploads/2025/03/HDSD_VTT_PMVT_QT06_20009_CA_Windows_1.4.3_241226.pdf
- VGCA signing configuration guide (Đắk Lắk): https://skhcn.daklak.gov.vn/CMS/Content/User/38/2025/Trongnuoc/062025/Huong-dan-cau-hinh%20ky%20so.docx
- E-invoice template (VNPT-style): https://github.com/inuris/invoice/blob/master/src/partials/sign-eng.html
- E-invoice tick/question-mark FAQ: https://meta.vn/hoadon/cau-hoi-thuong-gap-ve-hoa-don-dien-tu
- MISA eSign help: https://helpact.misa.vn/kb/lam-the-nao-de-ky-so-tren-file-doc-pdf-xml-bang-chu-ky-so-usb-token-hoac-chu-ky-so-tu-xa/
- Adobe appearance docs: https://www.adobe.com/devnet-docs/acrobatetk/tools/DigSigDC/appearances.html
- iText 5 PdfSignatureAppearance: https://github.com/itext/itextpdf/blob/develop/itext/src/main/java/com/itextpdf/text/pdf/PdfSignatureAppearance.java

## Unresolved questions

- The owner's screenshot was not available. The diagnosis rests on the matching coordinates plus the reproduction. The overlap is in the viewer only, and the owner's file renders clean in poppler. Ask the owner to reopen `writer-da-ky.pdf` in any reader to confirm.
- No public documentation was found for the box layouts of the VNPT, BKAV and FPT signing tools.
- Layout B is decided. Open: should an optional signature or stamp image (ND 30 style) come later?
- Cosmetic: the `-Wmissing-field-initializers` warning in `pdfsigning.cxx` (see the official-builds section).
- Is 6000 px per side the right limit? A 600 dpi A6 scan is about 2500 px, so the limit leaves room.
- Should the seal be larger than the signature, as with real-size seals? The current ratio is 60%.
