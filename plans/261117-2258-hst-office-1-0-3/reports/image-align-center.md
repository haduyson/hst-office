# Căn giữa ảnh như Word + bấm lề trái chọn dòng (HST Writer 1.0.3)

Yêu cầu của chủ dự án lúc 05:40 ngày 21/11 (ảnh /home/img/hinh1.png, câu 21b).
- Nhánh: `fix/image-align-center-1.0.3` @ c71b79d1, tách từ rc/1.0.3 b1b94421.
- Nhánh đỏ: `fix/image-align-center-1.0.3-red` @ 33b89408 (rc + chỉ có test).
- Cả hai nhánh đã push. Worktree đã gỡ.

## Kiểm tra trước khi sửa
LibreOffice 26.8.3.1 không có sẵn hành vi nào trong hai hành vi này, kể cả sau một tùy chọn:
- Trong `sw/` không có chức năng chọn dòng khi bấm vào lề.
- `.uno:CenterPara`, `LeftPara`, `RightPara`, `StartPara` và `EndPara` chỉ có ở text shell. Vì vậy chúng bị tắt khi đang chọn ảnh (lúc đó chỉ có frame shell).
- `.uno:AlignCenter`, `ObjectAlignLeft` và `ObjectAlignRight` (dùng ở menu chuột phải và thẻ Ảnh) bị tắt với ảnh neo "như ký tự" (`FrameTypeFlags::FLY_INCNT`).

## Tái hiện và nguyên nhân gốc
Tệp thử tự dựng `cau-hoi-anh.docx` gồm một ảnh nằm một mình trên dòng và một ảnh nổi neo vào đoạn. Bộ sinh tệp nằm trong thư mục làm việc; bản sao ở /var/tmp/image-align-run/.

Kết quả trên rc/1.0.3 (Linux, thao tác chuột và phím thật):
- Bấm lề trái chỉ đặt con trỏ, không chọn dòng.
- Chọn ảnh trên dòng rồi nhấn Ctrl+E: không có tác dụng (ParaAdjust giữ nguyên, nút Căn giữa mờ).
- Chọn ảnh nổi rồi nhấn Ctrl+E: không có tác dụng (HoriOrient = 0).

Nguyên nhân: frame shell không nhận các lệnh căn đoạn, và không có mã nào xử lý việc bấm vào lề.

## Cách sửa
Một bản vá duy nhất: `patches/libreoffice/hst-writer-image-align-and-margin-select.patch`. Nó nằm ở dòng cuối của series và phải đứng sau `hst-sw-large-document-warning.patch`. Bản vá áp với fuzz 0 lên toàn bộ series.

(1) Căn ảnh đang chọn (`sw/source/uibase/hst/imagealign.cxx`):
- Frame shell nhận thêm SID_ATTR_PARA_ADJUST_LEFT/CENTER/RIGHT/START/END. Các lệnh này cùng với SID_OBJECT_ALIGN_LEFT/CENTER/RIGHT được chuyển cho HST khi vùng chọn là ảnh hoặc đối tượng OLE.
- Ảnh neo "như ký tự": đặt căn lề cho đoạn chứa ảnh, bằng một InsertPoolItem (1 bước hoàn tác). Ảnh vẫn được chọn.
- Ảnh nổi (neo đoạn, ký tự hoặc trang): HoriOrient = LEFT/CENTER/RIGHT, tương đối với vùng chữ (PRINT_AREA), bằng một SetFlyFrameAttr (1 bước hoàn tác).
- Trạng thái lệnh: bật và có dấu chọn theo đoạn hoặc theo HoriOrient. Lệnh tắt khi vị trí bị khóa hoặc đoạn nằm trong vùng được bảo vệ.
- Khung văn bản giữ nguyên như cũ.
- Áp dụng cho nút ở thẻ Trang đầu (StartPara/CenterPara/EndPara), Ctrl+L/E/R, thanh bên, menu chuột phải "Căn chỉnh" và thẻ Ảnh (ObjectAlign*). Không phải sửa ribbon.

(2) Bấm lề trái để chọn dòng (`sw/source/uibase/hst/marginlineselect.cxx`):
- Trong lề trái cạnh một dòng chữ thường của thân văn bản, con trỏ chuột thành mũi tên chỉ sang phải (`PointerStyle::TabSelectE`).
- Một cú bấm chọn cả dòng; bấm đúp chọn cả đoạn; kéo chuột chọn theo dòng, cả lên lẫn xuống.
- Vùng chọn bao gồm ảnh trên dòng, nên nhấn Căn giữa sẽ căn giữa ảnh đó.
- Loại trừ: bảng, chú thích cuối trang, đầu trang và chân trang (chỉ tính vùng thân), đối tượng nằm đè lên lề, trang RTL hoặc dọc, chế độ web, tài liệu chỉ đọc, đang vẽ hình, đang dùng chổi định dạng, và nhấn kèm phím bổ trợ.
- Ghi chú và vạch theo dõi thay đổi không có thao tác bấm trong lề nên không bị ảnh hưởng. Nút gập đề mục là cửa sổ con riêng, cũng không bị ảnh hưởng.
- Tốc độ: chỉ thêm một phép kiểm tra trong `changeMousePointer`. Phép này chỉ duyệt các trang đang hiện và so vài hình chữ nhật. Nếu chuột không nằm ở lề trái thì trả về ngay, không dò mô hình tài liệu. Gõ phím không đi qua mã này.
- Giới hạn: kéo chuột ra ngoài cửa sổ thì không tự cuộn (giống cách chọn hàng bảng hiện có).

Theo quy tắc thin-hook:
- Dòng thêm vào tệp LibreOffice: 74 dòng. Gồm edtwin.cxx 26 (4 điểm móc), frmsh.cxx 9, _frmsh.sdi 35 (5 khai báo slot), 2 dòng trong Library_sw.mk và 2 dòng trong makefile test.
- Mã thuộc HST: 444 dòng (2 tệp .cxx và 2 tệp .hxx, giấy phép LicenseRef-HST-Proprietary) và 466 dòng test.
- Không sao chép mã LibreOffice.

Chuỗi cần dịch: không có. Không thêm nhãn mới, không sửa .po hay vi-overrides.

## Test
- Cppunit (CppunitTest_sw_uibase_docvw), sw/qa/uibase/hst/imagealign.cxx:
  - ảnh trên dòng + CenterPara: đoạn được căn giữa, ảnh vẫn được chọn, có dấu chọn, hoàn tác đúng 1 bước;
  - RightPara, AlignCenter, ObjectAlignLeft;
  - ảnh nổi: HoriOrient CENTER, tâm ảnh trùng tâm vùng chữ (sai lệch không quá 2 twip), hoàn tác 1 bước;
  - khứ hồi DOCX giữ căn giữa cho cả ảnh trên dòng lẫn ảnh nổi;
  - khung văn bản: lệnh vẫn tắt.
- Cppunit, sw/qa/uibase/hst/marginlineselect.cxx:
  - con trỏ chuột thành mũi tên ở lề;
  - bấm lề chọn đúng dòng thứ 2 của một đoạn nhiều dòng;
  - bấm đúp chọn cả đoạn; kéo chuột từ dòng cuối lên dòng đầu;
  - bấm lề rồi Căn giữa thì ảnh được căn giữa;
  - lề cạnh bảng không thay đổi hành vi.
- Python: `tests/unit/test_image_align_margin_select_patch.py` (7 test, OK).
- Chạy GUI: `tests/runtime/check-image-align-margin-select.py` (Linux) và `tests/runtime/check-windows-image-align-margin-select.py` (Windows, SendInput, có chụp cả con trỏ chuột).

## Build (trước quy tắc gom đợt lúc 06:45)
- q261121-054829-91fb (đỏ cũ): test không biên dịch được vì thiếu include UNO. Đã sửa trong c71b79d1.
- q261121-054832-4e6e (xanh @27203f62, `--modules sw`):
  - sw biên dịch sạch.
  - docvw hỏng cùng lỗi include đó (đã sửa).
  - Các target hỏng khác có vẻ không liên quan, chưa so với nền:
    - sw_uibase_shells: testOlePreviewUpdate và testOleSavePreviewUpdate (ảnh xem trước OLE);
    - sw_uiwriter2: testTdf142196 (XPath 3≠4);
    - sw_uiwriter11: 4 test về hướng viết RTL (`.uno:ParaLeftToRight` không đổi WritingMode).
  - Không test nào trong số đó chọn khung hay dùng chuột. Đã nhờ S0 chạy 3 target này trên nền trong batch-01.
- q261121-062648-54ba và q261121-062651-7395: đã hủy theo lệnh S0, vì batch-01 sẽ chạy đỏ/xanh.
- q261121-062653-203c (Windows `--modules sw`): đang chạy, để chạy cho xong.

## Kiểm chứng trên máy thật
- Linux: rc/1.0.3 .deb so với cùng gói đã phủ overlay của 4e6e, chạy trên Xvfb riêng :188, qua no-hst-telemetry.sh.
  - Bản trước: cả 3 hành vi đều không có.
  - Bản sau: 4/4 bước PASS ở 100 % và 125 %.
  - Ảnh trước/sau: /var/tmp/image-align-run/sheets/image-align-linux-truoc-sau.png (ảnh từng bước ở linux-{base,after}-{100,125}/).
- Windows (HST5, 100 % và 125 %, bung MSI bằng `msiexec /a`, không cài đặt):
  - Bản trước: MSI rc/1.0.3 q261120-093429-a902. Bản sau: MSI batch-01 q261121-064500-6e28 (có c71b79d1, chưa có phần bổ sung).
  - Bản trước: cả 3 hành vi đều không có, ở cả hai mức tỉ lệ.
  - Bản sau: 4/4 bước PASS ở 100 % và 125 % (bấm lề chọn dòng, Ctrl+E căn dòng đó, ảnh trên dòng + Ctrl+E, ảnh nổi + Ctrl+E ra HoriOrient CENTER).
  - Lần chạy đầu không dùng được: hộp chào mừng của HST mở đè lên tài liệu đầu tiên sau khi nạp xong. Script nay đóng cả hộp này (7913fbce, chỉ sửa tệp test).
  - Ảnh trước/sau gộp Linux và Windows: /var/tmp/image-align-run/sheets/image-align-linux-windows-truoc-sau.png. Ảnh từng bước ở /var/tmp/image-align-run/win/.
  - Đã trả tỉ lệ màn hình về 100 % và nhả khóa console (khoảng 07:28–07:45).
  - Đã xóa D:\hst-test\image-align và D:\hst-test\omml-compat (không tiến trình nào giữ). Ổ D: trống từ 22,7 GB lên 25,3 GB.

## 3 ca docvw FAIL ở batch-01: lỗi của test, không phải lỗi sản phẩm
- Batch-01 (q261121-064504-1d1d) chạy c71b79d1: docvw 17/20.
  - Hai ca FAIL vì "expected 0, got 5": testInlinePictureCenterAlignsItsParagraph và testMarginClickThenCenterCentresInlinePicture.
  - testFloatingPictureCenterOnTextArea FAIL vì "!bChecked".
- Nguyên nhân thứ nhất: từ 26.x, đoạn mới có căn lề mặc định là SvxAdjust::ParaStart (sw/source/core/bastyp/init.cxx:364).
  - Qua API, giá trị này đọc ra là ParagraphAdjust START = 5.
  - Test lại đợi LEFT = 0 cho các đoạn không bị đụng tới và cho đoạn sau khi hoàn tác. Sản phẩm vẫn đúng.
- Nguyên nhân thứ hai: kiểu khung "Hình ảnh" (Graphics) vốn đã căn giữa ảnh (HoriOrient CENTER, DocumentStylePoolManager.cxx:1705).
  - Vì thế ảnh nổi chèn qua API đã ở giữa ngay từ đầu, và dấu chọn "đang căn giữa" bật là đúng.
  - Test nay đặt ảnh nổi ở HoriOrient NONE trước khi kiểm tra, giống ảnh nổi trong DOCX của Word.
- Dấu chọn của lệnh căn khớp đúng giá trị, giống hệt SwTextShell (txtattr.cxx), nên không đổi mã sản phẩm.
- Kiểm tra nhanh lần 1, q261121-073051-bbf6 @af079779: FAIL khi biên dịch.
  - XTextCursor không có gotoNextParagraph; nay gọi qua XParagraphCursor.
- Đã sửa các test trên nhánh xanh (43378535) và nhánh đỏ (3b4d690f).
- Kiểm tra nhanh lần 2, q261121-074808-ecb2 @43378535 (Linux, `--no-package --modules sw`):
  - CppunitTest_sw_uibase_docvw PASS, gồm cả các ca bổ sung (shape, nhóm, bấm ba lần, Ctrl+bấm).

## Câu hỏi còn mở
- Không còn (hai câu hỏi đã được chủ dự án đồng ý và đã làm, xem phần Bổ sung).

## Bổ sung (chủ dự án đồng ý cả 2 câu hỏi; commit af079779, nhánh đỏ e5509a7e, gửi vào batch-03)
- Ctrl+E/L/R, nút căn ở Trang đầu và ObjectAlign* nay căn được cả hình vẽ (shape) Word, kể cả nhóm hình (khối "Hình"):
  - Shape neo như ký tự: căn đoạn chứa nó.
  - Shape nổi: HoriOrient theo vùng chữ của đoạn neo (SwDoc::SetFlyFrameAttr trên định dạng vẽ).
  - Mỗi lần căn là 1 bước hoàn tác.
  - Không áp dụng cho điều khiển biểu mẫu, và cho hình con khi đang ở trong một nhóm đã mở.
- Bấm ba lần, hoặc Ctrl+bấm, vào lề trái: chọn cả tài liệu.
- Móc thêm vào tệp LibreOffice:
  - drwbassh.cxx: 8 dòng;
  - drwbassh.sdi: 5 khai báo slot;
  - edtwin.cxx: chỉ đổi đối số (truyền thêm phím bổ trợ).
- Vẫn là cùng một bản vá, fuzz 0 trên toàn bộ series.
- Thêm 5 ca cppunit: shape trên dòng, nhóm trên dòng, nhóm nổi (kiểm tra cả tâm và hoàn tác), bấm ba lần, Ctrl+bấm.
- Chưa được biên dịch: theo quy tắc gom đợt, phải chờ batch-03.

Status: DONE_WITH_CONCERNS
Summary: Đã làm đủ hai hành vi (căn ảnh hoặc shape đang chọn; bấm lề chọn dòng, đoạn, hoặc cả tài liệu).
- Kiểm tra nhanh Linux @43378535: docvw PASS.
- Trước/sau đều PASS 100/125 % trên cả Linux và Windows HST5.
- Ảnh gộp: /var/tmp/image-align-run/sheets/image-align-linux-windows-truoc-sau.png.
Concerns/Blockers:
- Phần bổ sung (shape, chọn cả tài liệu) mới chỉ qua cppunit Linux, chưa có ảnh GUI. Ảnh Windows dùng MSI batch-01, bản chưa có phần bổ sung.
- Nhánh đỏ đã đổi thành 3b4d690f và cần chạy lại trong batch.
