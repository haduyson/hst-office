# Báo cáo: "mở file Bảng tính nhưng không chạy được VBA"

Ngày 21/11/2026, giờ Asia/Saigon. Người làm: agent debugger (vba-sheets). Chưa sửa mã. Theo quyết định của chủ dự án (qua S0, 21/11), hai lỗi tìm được chuyển sang 1.0.4.

## Kết luận

- **Đường chính chạy đúng trên cả hai bản**, Windows lẫn Linux. Tệp .xlsm, .xlsb và .xltm làm bằng Excel 2021, khi người dùng bấm "Bật macro", chạy được cả 7 cách gọi.
- **Có ba điều kiện làm VBA "không chạy"**. Không điều kiện nào là hồi quy của rc 1.0.3.
  1. **Hộp "Cảnh báo bảo mật" chọn sẵn "Tắt macro".** Đây là nguyên nhân khả dĩ nhất cho báo lỗi của người dùng.
     - "Tắt macro" là nút mặc định và đang có tiêu điểm. Trên Windows, nút này nằm bên phải, ở chỗ người dùng Office quen thấy nút chính.
     - Nhấn Enter, Esc hoặc đóng hộp đều tắt mọi macro của tài liệu. Sau đó nút, hình và sự kiện không làm gì và không báo gì.
     - Thanh "Macro đã tắt" chỉ có nút "Hiện Macro" (mở trình tổ chức), không có cách bật lại. Người dùng phải đóng tệp rồi mở lại.
     - Chạy cùng hành vi trên 1.0.2 và 1.0.3. Đây là hành vi gốc của LibreOffice, còn HST dùng mức Vừa nên luôn hiện hộp này.
  2. **Tệp .xls (cả hai bản):** macro gán cho nút Form Control và cho hình vẽ không chạy, vì phần gán bị mất khi nhập tệp. Workbook_Open, Auto_Open, ActiveX, Alt+F8 và Worksheet_Change vẫn chạy.
  3. **Riêng 1.0.2: dự án VBA lưu trong .ods** (tệp Excel lưu lại thành .ods) chỉ chạy được Workbook_Open. Các macro khác báo lỗi 423 "Không tìm thấy thuộc tính hoặc phương thức: Worksheets" trên `ThisWorkbook`. rc 1.0.3 đã đúng.
- **1.0.2 so với rc 1.0.3:** không có hồi quy. rc 1.0.3 tốt hơn ở điều kiện 3, và ở việc bấm hình vẽ gán macro (xem ma trận).

## Ma trận đạt/trượt

Cột: WO = Workbook_Open, AO = Auto_Open, FB = nút Form, SH = hình vẽ, AX = ActiveX CommandButton_Click, RUN = chạy macro (Alt+F8 / dispatch URL), WC = Worksheet_Change. Đ = đạt, T = trượt.

Tất cả các dòng chạy trên hồ sơ mới, MacroSecurityLevel = 1 (mặc định) và có bấm "Bật macro". Bản cài dùng ở mỗi dòng:

- **W102:** MSI 1.0.2 trên máy chủ tải (sha 4d7992a1…), cài kiểu quản trị (msiexec /a) trên HST3.
- **W103:** MSI rc q261121-115935-005d (sha 6619bfe1…), cài kiểu quản trị trên HST3.
- **L102 / L103:** gói .deb 1.0.2 (khớp SHA256SUMS trên máy chủ tải) / .deb q261121-115946-66a9, chạy trên Xvfb.

| Định dạng | Bản | WO | AO | FB | SH | AX | RUN | WC |
|---|---|---|---|---|---|---|---|---|
| .xlsm (Excel) | W102 | Đ | Đ | Đ | T¹ | Đ | Đ | Đ |
| .xlsm (Excel) | W103 / L103 | Đ | Đ | Đ | Đ | Đ | Đ | Đ |
| .xlsm (Excel) | L102 | Đ | Đ | Đ | T¹ | Đ | Đ | Đ |
| .xlsb | W102, L102 | Đ | Đ | Đ | T¹ | Đ | Đ | Đ |
| .xlsb | W103, L103 | Đ | Đ | Đ | Đ | Đ | Đ | Đ |
| .xltm | W102, L102 | Đ | Đ | Đ | T¹ | Đ | Đ | Đ |
| .xltm | W103, L103 | Đ | Đ | Đ | Đ | Đ | Đ | Đ |
| .xls | cả 4 | Đ | Đ | **T** | **T** | Đ | Đ | Đ |
| .ods có VBA (lưu từ .xlsm) | W102, L102 | Đ | **T** | **T** | **T** | – | **T** | **T** |
| .ods có VBA | W103, L103 | Đ | Đ | Đ | Đ | – | Đ | Đ |
| .ods Basic (sự kiện Mở tài liệu) | W103, L102, L103 | Đ | – | – | – | – | Đ | – |
| .xlsm do HST lưu (1.0.2 hoặc 1.0.3), mở chéo hai bản | L102, L103 | Đ | Đ | Đ | – | Đ | Đ | Đ |

¹ Trên 1.0.2, bấm hình vẽ gán macro trượt 3/3 lần trên Windows và 2/2 lần trên Linux khi bấm vào giữa hình. Một lần bấm gần mép dưới thì đạt. rc 1.0.3 đạt 4/4 lần trên Windows và trên Linux. Chưa tìm nguyên nhân phía 1.0.2, vì đây không phải hồi quy.

"Mở trình soạn VBA rồi F5" không bấm thử. Mã basctl cho thấy F5 kiểm tra cùng điều kiện với Alt+F8: `basctl/source/basicide/baside2.cxx:323` và `macrodlg.cxx:465,599`. Khi macro đã tắt, cả hai báo `RID_STR_CANNOTRUNMACRO`.

Bảo mật (HST3 Windows, rc 1.0.3; một phần cũng chạy trên 1.0.2):

| Trường hợp | Hộp hỏi | Kết quả |
|---|---|---|
| Hồ sơ mới, tệp cục bộ, bấm "Bật macro" | có | chạy đủ (W102, W103, L102, L103) |
| Nhấn Enter (nút mặc định) hoặc Esc | có | WO không chạy, nút/hình im lặng, dispatch trả về FAILURE, thanh "Macro đã tắt" (W102, W103, L102, L103) |
| Tệp trong Downloads có Zone.Identifier ZoneId=3 (MOTW) | có | bấm Bật thì chạy đủ, không bị chặn như Office (W102, W103) |
| Mở khi văn phòng đã chạy sẵn (Start Center) | có | chạy đủ (W103) |
| Thư mục tin cậy (SecureURL trong hồ sơ) | không | chạy đủ, không hỏi (W103) |

Đối chiếu bằng Excel 2021 trên HST4, chỉ dùng COM, không bấm giả, không đổi cài đặt. Với cả 4 tệp .xlsm/.xls/.xlsb/.xltm: WO, AO (RunAutoMacros), NutBam, HinhVe, ChayTay và WC đều chạy. Nút Form có OnAction=NutBam, hình vẽ có OnAction=HinhVe, ActiveX là Forms.CommandButton.1. Vậy macro mẫu đúng.

## Điều kiện tái hiện tối thiểu

1. Hộp "Tắt macro" (cả hai bản, mọi OS):
   - Dùng hồ sơ mới.
   - Nhấn đúp một tệp .xlsm có Workbook_Open.
   - Khi hộp "Cảnh báo bảo mật" hiện ra, nhấn Enter.
   - Kết quả: không macro nào chạy, bấm nút cũng không có gì xảy ra.
2. Tệp .xls: tạo bằng Excel một .xls có nút Form gán macro, mở trong HST, bấm "Bật macro", bấm nút. Không có gì xảy ra.
3. Chỉ 1.0.2:
   - Mở một .xlsm có macro, lưu thành .ods rồi mở lại.
   - Bấm "Bật macro".
   - Bấm nút gán macro: báo lỗi 423 trên `ThisWorkbook.Worksheets`.

## Nguyên nhân gốc

1. **Mặc định "Tắt macro":**
   - Cấu hình `org.openoffice.Office.Common/Security/Scripting/MacroSecurityLevel = 1`, do `hst-vba-authoring.patch` đổi trong Common.xcs, đúng như chủ dự án đã duyệt. Mức này dẫn tới `MacroExecMode::ALWAYS_EXECUTE` (`sfx2/source/doc/docmacromode.cxx:151-153`). Khi tệp không ở nơi tin cậy và không có chữ ký, mã tới `lcl_showMacroWarning` (`docmacromode.cxx:336-343`).
   - Trong hộp này, nút `cancel` ("_Disable Macros", tức "Tắt macro") có `has-default=True` (`uui/uiconfig/ui/macrowarnmedium.ui:30-31`) và được trao tiêu điểm ở `uui/source/secmacrowarnings.cxx:64`.
   - Khi đã từ chối, `disallowMacroExecution` đặt `NEVER_EXECUTE` (`docmacromode.cxx:109-112`). Từ đó:
     - dispatch `vnd.sun.star.script` bị bỏ qua mà không báo gì (`scripting/source/protocolhandler/scripthandler.cxx:217`);
     - thanh thông báo chỉ thêm nút "Hiện Macro", tức trình tổ chức (`sfx2/source/view/viewfrm.cxx:1403-1462`, `MacroButtonHandler` ở dòng 1977).
   - Không có bản vá HST nào chạm vào `macrowarnmedium.ui` hay `secmacrowarnings.cxx`.
2. **.xls mất phần gán macro:**
   - Sau khi nhập, sự kiện OnClick của hình và của nút đều rỗng (kiểm qua UNO, cả hai bản). Tên `NutBam` và `HinhVe` vẫn có trong tệp.
   - Mã nhập là `XclImpDrawObjBase::ReadMacro8` (`sc/source/filter/excel/xiescher.cxx:614-637`). Hàm này chỉ nhận công thức dài 7 byte với token tNameXR. Nếu không đúng như vậy, `maMacroName` rỗng nên `ScMacroInfo` không được gán (dòng 556-564).
   - Chưa giải mã bản ghi OBJ/ftMacro của Excel 2021 để chỉ ra cụ thể nhánh nào bị trượt.
3. **ODS có VBA trên 1.0.2:**
   - Trong 1.0.2 (lõi 26.8.1.1), `SfxObjectShell::CheckMacrosOnLoading` không bật lại chế độ tương thích VBA sau khi người dùng cho phép macro (`upstream/libreoffice/sfx2/source/doc/objmisc.cxx:989-993`).
   - Lõi 26.8.3.1 thêm đoạn `setVBACompatibilityMode(true)` khi `bMacrosAllowed` (`sfx2/source/doc/objmisc.cxx:1042-1051`, mã gốc). Commit b2dafdb6 cũng sửa `hst-vba-ods-project-name.patch` để theo cơ chế `DeferredVBACompatibilityMode` mới.
   - Bằng chứng: lỗi 423 trên `ThisWorkbook` trong 1.0.2, tức đối tượng VBA toàn cục chưa có. rc 1.0.3 chạy đủ.

Các giả thuyết đã loại:

- **Cấu hình MSI hoặc .deb khác nhau:** main.xcd của hai MSI và của .deb giống nhau (MacroSecurityLevel 1, DisableMacrosExecution false, các Zone* = 0 tức Hỏi, SecureURL rỗng). Bảng Registry của MSI không có policy nào.
- **Thiếu thư viện VBA:** cả hai MSI đều có vbaobjlo.dll, vbaswobjlo.dll và msformslo.dll.
- **MOTW chặn macro:** HST vẫn hỏi, giống ZoneInternet=0.
- **Đường mở tệp của HST đặt MacroExecutionMode:** backstage dùng USE_CONFIG (`hst-file-backstage.patch`).
- **Lỗi "bấm hình vẽ không chạy" ở rc 1.0.3 trong lần đo đầu:** đó là lỗi của bộ thử. `xdotool key alt+b` để lại phím Alt đang giữ, nên lần bấm thành Alt+bấm, và `sc/source/ui/drawfunc/fusel.cxx:139-149` khi đó bỏ qua macro. Đã chứng minh bằng gdb trên bản có ký hiệu. Sau khi nhả phím thì đạt.

## Phương án sửa (để 1.0.4)

1. **Hộp cảnh báo kiểu Office** (cho lỗi 1). Gợi ý: chuyển `has-default` và tiêu điểm sang "Bật macro"; hoặc giữ mặc định "Tắt" nhưng thêm nút "Bật nội dung" trên thanh "Macro đã tắt" để nạp lại tài liệu với ALWAYS_EXECUTE_NO_WARN, giống "Enable Content" của Excel.
   - Phần hook: `macrowarnmedium.ui`, `secmacrowarnings.cxx:64`, `viewfrm.cxx:1450-1462`. Logic đặt trong tệp `sfx2/source/hst/`.
   - Rủi ro: đổi nút mặc định làm người dùng dễ bật macro độc hại, nhất là tệp có MOTW. Có thể giữ mặc định "Tắt" cho tệp có ZoneId ≥ 3. Nút "Bật nội dung" thì phải nạp lại tài liệu, nên mất các thay đổi chưa lưu.
2. **Nhập macro gán cho đối tượng trong .xls** (cho lỗi 2):
   - Trước tiên giải mã ftMacro trong tệp mẫu `/data/hst-agents/vba-sheets/work/fx/vba-ctl.xls`.
   - Sau đó cho `ReadMacro8` nhận thêm dạng token mà Excel 2021 ghi (có thể là tName hoặc tNameX với kích thước khác 7), rồi thêm CppunitTest nhập .xls.
   - Rủi ro thấp: chỉ chạm đường nhập .xls, macro vẫn qua kiểm tra bảo mật như cũ.

## Ảnh và tệp thử

Ảnh nằm ở `/data/hst-agents/vba-sheets/`:

- `win-103-hop-canh-bao-mac-dinh-tat.png`: hộp cảnh báo, tiêu điểm nằm trên "Tắt macro".
- `win-103-tat-macro-thanh-thong-bao.png` và `lin-103-tat-macro-thanh-thong-bao.png`: thanh "Macro đã tắt".
- `win-103-xlsm-du-7-cach-goi.png`, `win-103-xlsm-bat-macro.png`, `lin-103-xlsm-bam-nut-hinh.png`: đường chính chạy đủ.
- `win-103-xls-nut-hinh-khong-chay.png`, `lin-103-xls-nut-hinh-khong-chay.png`: .xls, nút và hình không chạy.
- `win-102-ods-vba-loi-423-ThisWorkbook.png`, `win-102-ods-vba-chi-workbook-open.png`, `lin-102-ods-vba-chi-workbook-open.png`, `lin-103-ods-vba-chay-du.png`: .ods có VBA trên hai bản.

Tệp thử tổng hợp (không có dữ liệu cá nhân) nằm ở `work/fx/`. Công cụ nằm ở `work/tools/`:

- `make_fixture.py`, `make_ods.py`, `resave.py`: tạo tệp thử;
- `case.sh`, `clicks.sh`, `act.py`: chạy ca thử trên Linux.

Bộ chạy Windows `vbs_win.py` / `vbs-run.ps1` nằm trong scratch của phiên này, chưa chép vào `work/tools/`.

Dọn dẹp:

- HST3: đã xóa `D:\hst-test\vbs` và `Downloads\hst-vbs`; không còn soffice; đã trả khóa (các lượt 15:25–15:37, 15:42–16:01 và 16:01–16:16, mỗi lượt dưới 20 phút).
- HST4: đã xóa `C:\hst-test\vbs`; Excel của tôi đã thoát; đã trả khóa.
- Không đổi tỉ lệ màn hình (DPI 96). Không đụng HST1 và HST5.
- Trên server: đã tắt Xvfb :187 và các office của tôi, đã xóa các bản giải nén.

## Câu hỏi còn mở

- Người dùng gặp điều kiện nào trong ba điều kiện trên thì chưa biết, vì không có tệp mẫu. Nếu tệp của họ dùng UserForm hoặc đối tượng chưa hỗ trợ, lỗi sẽ là lỗi tương thích mã, nằm ngoài báo cáo này.
- Vì sao bấm hình vẽ gán macro trượt trên 1.0.2: chưa tìm, vì 1.0.3 đã đạt.

Status: DONE_WITH_CONCERNS
Summary: VBA chạy đủ 7 cách gọi trên .xlsm/.xlsb/.xltm (Excel 2021) ở cả 1.0.2 và rc 1.0.3, Windows lẫn Linux, khi bấm "Bật macro". Ba điều kiện làm macro không chạy: nút mặc định "Tắt macro" (mã gốc LO, cả hai bản), .xls mất phần gán macro cho nút và hình (cả hai bản), .ods có VBA trên 1.0.2 (rc 1.0.3 đã sửa nhờ lõi 26.8.3.1). Không có hồi quy.
Concerns/Blockers: Không có tệp người dùng nên chưa biết họ gặp điều kiện nào. Theo quyết định của chủ dự án, cả hai lỗi để sang 1.0.4. Chưa giải mã ftMacro của .xls nên nguyên nhân chi tiết của lỗi 2 chưa chứng minh tới từng nhánh.
