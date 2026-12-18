# Review bảo mật: hst-pdf-signature-incomplete-signer.patch (commit 29c8355e)

Phạm vi: `patches/libreoffice/hst-pdf-signature-incomplete-signer.patch` (+ dòng `series`). Đã áp toàn bộ series lên cây 26.8.3.1 sạch (chỉ svl, xmlsecurity, include, vcl/source/filter/ipdf) tại scratchpad `sigreview/`. Patch áp được lên file gốc (offset -227 dòng, `git apply --check` OK). Theo yêu cầu, chưa build và chưa chạy test.
Số dòng dẫn chiếu theo cây đã áp đủ series.

## Kết luận: AN TOÀN ĐỂ PHÁT HÀNH (không có lỗi chặn). Vẫn nên thêm test (mục M1) trước hoặc ngay sau khi phát hành.

## 1. Có đường nào báo "hợp lệ" cho file bị cắt/sửa không? Không có.
- `svl/source/crypto/cryptosign.cxx:2457-2462`: khi `bOutside` thì luôn đặt `nStatus = UNKNOWN` và `return false`, kể cả khi `Verify(buffer…)` bên trong đã đặt OPERATION_SUCCEEDED (trường hợp CMS khớp đúng phần byte bị cắt).
- Mọi chỉ báo "hợp lệ" đều chỉ dựa vào `nStatus == OPERATION_SUCCEEDED`:
  - `pdfsignaturehelper.cxx` GetDocumentSignatureInformations: SignatureIsValid; chứng chỉ không được kiểm, CertificateStatus = INVALID.
  - `GetSignatureProblem`: chỉ trả None khi SUCCEEDED.
  - `digitalsignaturesdialog.cxx:683,734`: bSigValid, BMP_SIG_INVALID, bỏ qua verifyCertificate.
  - `hstpdf/pdfviewersigning.cxx:469-505`: nhánh invalid, kèm nhãn "Signed by (not verified)".
- `ValidateSignature` (`pdfsignaturehelper.cxx:612-615`): bRet=false nên bCmsRead=false. Nhánh Incomplete được quyết định trước bCmsRead, nên chẩn đoán vẫn đúng.

## 2. An toàn bộ nhớ: đạt.
- Kiểm biên `first > size || second > size - first` (`cryptosign.cxx:2444`): đánh giá ngắn mạch nên không tràn số khi trừ. nLength ≤ size - first ≤ second, nên Seek/ReadBytes luôn nằm trong [0, size]. Khi `first > size` thì `continue`, không Seek ra ngoài file.
- Tổng vùng đệm cấp phát bị chặn từ phía gọi:
  - `AreByteRangesBounded` (`pdfsignaturehelper.cxx:354`, gọi ở :407 và :593): tối đa 16 range, tổng .second ≤ kích thước file. Độ dài sau khi cắt ≤ .second, nên tổng không vượt kích thước file.
  - Giá trị âm hoặc rất lớn bị chặn bởi kiểm tra SAL_MAX_INT32 trước lời gọi chính.
  - Nhánh ReadSignerFromCms với `first` rất lớn: patch `continue` rồi trả false. Upstream ở đây cũng trả false.
- Range chồng lấn hoặc sai thứ tự: chỉ range 0/1 được ràng buộc. Range 2..15 được hash nguyên trạng, giống upstream. Patch không thêm rủi ro, vì khi có range ra ngoài file thì kết quả luôn là "chưa xác minh".
- 32-bit: phép gán `sal_uInt64 → size_t` ở :2449 an toàn vì giá trị ≤ .second.

## 3. Người ký của file thiếu có bị nhầm với người ký đã xác minh không? Không, với một lưu ý.
- HST PDF viewer (`pdfviewersigning.cxx:428-441`): tên và thời điểm ký được gắn nhãn "(not verified)", trạng thái INVALID, kèm lý do STR_HSTPDF_SIG_WHY_INCOMPLETE. Đạt.
- L1 (có sẵn từ trước, không do patch này tạo ra): hộp thoại `DigitalSignaturesDialog` (`digitalsignaturesdialog.cxx:752-790`) hiện Subject/Date không kèm nhãn "chưa xác minh", chỉ có biểu tượng invalid. Nút "Xem chứng chỉ" mở CertificateViewer, và viewer gọi lại verifyCertificate (`certificateviewer.cxx:103`). Với chứng chỉ tin cậy, viewer có thể báo "chứng chỉ hợp lệ" cho một chữ ký KHÔNG hợp lệ, đồng thời gây truy cập mạng mà patch reason đã cố tránh. Đề xuất (tùy chọn, làm trong patch khác): truyền cờ "signature invalid" vào CertificateViewer, hoặc thêm hậu tố STR_HSTPDF_SIGNER_UNVERIFIED vào cột Subject khi nStatus != SUCCEEDED.

## 4. File ký đầy đủ: hành vi không đổi.
- Khi không có range nào ra ngoài file: nLength == .second, đúng các lệnh Seek/resize/ReadBytes như cũ, và `return bVerified` y như upstream (`cryptosign.cxx:2459-2460`).
- Lời gọi với `aNoContent` (range rỗng) có bOutside=false, nên không đổi.
- Lời gọi duy nhất khác trong cây là `sw/source/core/edit/edfcol.cxx:418`, nhưng nó dùng overload vector chứ không dùng overload SvStream, nên không bị ảnh hưởng.

## 5. Phát hiện
- M1 (Trung bình, thiếu test): hai dòng tạo nên bảo đảm "luôn không xác minh" (`cryptosign.cxx:2461-2462`, ép UNKNOWN và return false) chưa có test nào chứng minh.
  - Trong `testSignatureProblems`, ca cắt 1 byte có hash lệch, nên nStatus vốn đã khác SUCCEEDED.
  - Nhánh Incomplete được trả trước khi xét bCmsRead.
  - Hệ quả: xóa hai dòng này thì test vẫn xanh. Xem test T1.
- L2 (Thấp): `ReadSignerFromCms` (`pdfsignaturehelper.cxx:410`) bỏ người ký khi Verify trả false. Với range nằm trong giới hạn nhưng vượt cuối file, các nhánh tiền kiểm (<2 range, first≠0, gap lệch) mất người ký. Các nhánh đó đều cho kết quả Broken. Nhánh IsValidSignature thất bại không xảy ra với file bị cắt, vì hai stream so sánh giống hệt nhau. Không cần sửa, chỉ ghi nhận.
- L3 (Thấp): comment upstream "both ends of every range are inside it" (:2441) nay mâu thuẫn với nhánh cắt. Nên đổi thành: "a range past the end marks an incomplete copy: read what exists, never verify".
- L4 (Thông tin): hunk header `@@ -2431` lấy theo cây đã áp đủ series (sau hst-windows-csp-token-keys). Patch vẫn áp được ở vị trí 180 nhờ offset. Nên tạo lại patch đúng vị trí để tránh fuzz về sau.

## 6. Test đề xuất (CppunitTest_xmlsecurity_pdfsigning)
- T1 (bắt buộc): gọi trực tiếp `svl::crypto::Signing::Verify(SvMemoryStream(good-pades), ranges gốc nhưng range cuối có .second+1, …)`.
  - Kỳ vọng: trả false, nStatus == UNKNOWN, X509Datas không rỗng.
  - Nội dung hash khớp CMS, nên test này chứng minh việc ép UNKNOWN.
- T2: gọi trực tiếp Verify với range `{size+1, 10}` và `{SIZE_MAX-5, 10}`. Kỳ vọng: false, UNKNOWN, không crash (chạy dưới ASan).
- T3: cắt file giữa range 2 (giữ gap + 10 byte). Kỳ vọng: Incomplete, có người ký, không SUCCEEDED.
- T4: cắt ngay trong gap / trước gap. Kỳ vọng: Rewritten (PastEnd), X509Datas rỗng hoặc không SUCCEEDED.
- T5: range biên `{size, 0}` thêm vào file đầy đủ (gọi Verify trực tiếp). Kỳ vọng: kết quả giống hệt khi không có range đó (bOutside=false).
- T6: PDF có 2 chữ ký (incremental), cắt sau EOF của chữ ký 1. Kỳ vọng: chữ ký 1 vẫn SUCCEEDED, chữ ký 2 Incomplete hoặc Rewritten, không bao giờ None.
- Hồi quy: chạy testSignatureProblems, testSignatureRangesLongerThanFile, testSignatureTooManyByteRanges và CppunitTest_xmlsecurity_signing / signing2 (không có test nào trong số này chạm nhánh mới). Chưa chạy vì không được build.

## Câu hỏi chưa giải quyết
- Có muốn sửa L1 (hộp thoại LO + CertificateViewer) trong 1.0.3 không, hay để nguyên hành vi upstream?

Status: DONE
Summary: Patch an toàn: file bị cắt luôn trả false/UNKNOWN, không có đường nào báo hợp lệ; biên byte-range an toàn bộ nhớ; file đầy đủ không đổi hành vi. Thiếu test chứng minh việc ép UNKNOWN (T1).
Concerns/Blockers: Không build/chạy test (theo yêu cầu). L1 là rủi ro hiển thị có sẵn từ trước trong hộp thoại LO/CertificateViewer.
