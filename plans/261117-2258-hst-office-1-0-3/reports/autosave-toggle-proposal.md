# Phương án: nút gạt "Tự động lưu" và bật mặc định tự lưu vào tệp gốc (HST Office 1.0.3)

Ngày 21/11/2026 (Asia/Saigon), theo quyết định của chủ dự án lúc 12:19. Mã được dò trên `origin/rc/1.0.3` (01189e31) và trên lõi gốc
`/data/hst-upstream/libreoffice-26.8.3.1-pristine` (viết tắt `LO:`). Không build, không checkout, không chạm máy Windows.

## Kết luận

- **Chỗ đặt cho 1.0.3 là phương án A**: nút nằm ở đầu hàng thẻ ribbon, ngay trước thanh truy cập nhanh. Chỗ này dùng chung cho cả 3 nền tảng và cả
  4 ứng dụng, và là chỗ giống Word nhất mà 1.0.3 làm được. Khi thanh tiêu đề tự vẽ ra đời, hàng thẻ gộp lên thanh tiêu đề nên nút tự về đúng
  góc trái như Word, không phải làm lại. Thanh trạng thái (phương án B) chỉ là dự phòng.
- **Nút gạt áp dụng cho từng tài liệu.** Cấu hình `UserAutoSaveEnabled` (đặt thành `true`) là giá trị mặc định cho mỗi tài liệu được mở.
- **Tần suất giữ bộ hẹn giờ khôi phục có sẵn** (3 phút, tài liệu lớn 10 phút). Lõi gốc đã chờ người dùng ngừng gõ 10 giây rồi mới lưu, nên
  đây là cách ít rủi ro nhất.
- **Hai lỗ hổng phải bịt trước khi bật mặc định.** Thứ nhất, `UserAutoSave` gốc gọi `XStorable::store()`. Lời gọi này đi vòng qua mọi câu
  hỏi giao diện ("Giữ định dạng", cảnh báo mất macro), nên tệp `.doc`, `.txt`, `.csv`, `.rtf` sẽ bị ghi đè lặng lẽ và có thể mất dữ liệu.
  Thứ hai, hộp thoại "tệp đã bị thay đổi" vẫn có thể bật ra giữa chừng. Chi tiết ở mục 3.
- Ước lượng khoảng **29 giờ** công cho 2 bản vá lõi, phần Python và kiểm thử. Ảnh mockup ở mục 5.

## 1. Chỗ đặt nút gạt

| Ứng viên | Hiện trạng trên rc/1.0.3 | Khả thi trong 1.0.3 | Giống Word |
|---|---|---|---|
| Góc trái thanh tiêu đề tự vẽ | Không có trong rc/1.0.3: `git ls-tree` không thấy `hst-custom-titlebar.patch`. Kế hoạch đang tạm dừng (`plans/261114-1150-custom-titlebar/plan.md:3`), chỉ nhắm Windows 11, còn Linux CSD và macOS nằm ngoài phạm vi (`plan.md:24`). | Không | Giống nhất, nhưng chỉ có trên Windows 11 |
| **A. Đầu hàng thẻ, trước thanh truy cập nhanh** | Thanh truy cập nhanh là hộp công cụ shortcuts của notebookbar, có cho Writer, Sheets, Slides và Draw (`hst-ribbon-adaptive-qat.patch:1-16`, các tệp `*/toolbar/notebookbarshortcuts.xml` ở dòng 84, 105, 125, 637 của bản vá). Vị trí trong hàng thẻ do `NotebookbarTabControlBase::ImplPlaceTabs` đặt (`hst-ribbon-adaptive-qat.patch:15`, 590, 623). Giao diện theo thẻ là mặc định của mọi ứng dụng (`hst-defaults.patch:4`, `docs/ARCHITECTURE.md:26`). | **Có**, trên cả 3 nền tảng | Gần giống: cùng hàng, cùng phía trái. Khi có thanh tiêu đề tự vẽ thì trùng hẳn. |
| B. Thanh trạng thái, sau biểu tượng "đã sửa" | Mỗi ứng dụng có `statusbar.xml` riêng, mục đầu là `.uno:ModifiedStatus` (`LO: sw/uiconfig/swriter/statusbar/statusbar.xml:21`, `sc/.../statusbar.xml:21`, cùng `sd/uiconfig/{simpress,sdraw}/statusbar/statusbar.xml`). | Có, và chạy được cả khi không dùng giao diện theo thẻ | Kém: Word không đặt nút này ở thanh trạng thái |

Quy tắc của phương án A:

- Nút là một ô riêng và cố định ở đầu hàng, không nằm trong danh sách lệnh của thanh truy cập nhanh. Hiện tại thanh truy cập nhanh chỉ nhận
  phần chỗ trống còn lại và đẩy phần thừa vào menu » (`qat.patch:13-15`). Nút "Tự động lưu" phải được dành chỗ trước, rồi các nút của thanh
  truy cập nhanh mới chia phần còn lại.
- Menu ▾ của thanh truy cập nhanh có thêm một dòng đánh dấu "Hiện Tự động lưu" để người dùng ẩn nút. Khi thanh truy cập nhanh được đặt bên
  dưới ribbon (`HstSetShortcutsRow`, `qat.patch:729`), nút vẫn ở hàng thẻ, giống Word.
- Mẫu hiển thị: chữ "Tự động lưu", rồi công tắc trượt (bật: nền xanh HST (0,114,187) và núm trắng ở bên phải; tắt: viền xám và núm ở bên
  trái), rồi chữ "Bật" hoặc "Tắt". Khi bị mờ, độ đậm còn khoảng 40 %. Màu lấy từ `hst::ribbon::paletteFor` cho chế độ sáng và tối; chế độ
  tương phản cao dùng màu hệ thống. Mọi kích thước tính theo đơn vị logic: cao 28 px, công tắc 34 × 16 px, nhân theo tỉ lệ DPI. Chữ có bao
  nhiêu thì bấy nhiêu: không dùng biểu tượng hay logo của Microsoft.
- Trợ năng: vai trò là nút bật/tắt (toggle button), có trạng thái checked, tên "Tự động lưu", và mô tả nêu lý do khi nút bị mờ. KeyTip lấy số
  tiếp theo của chuỗi Alt+1…9 (`qat.patch:17`).
- Nền tảng: Windows, Linux và macOS dùng cùng một mã VCL, không có nhánh riêng cho nền tảng nào. macOS chưa có máy thử (`plan.md:24` của kế
  hoạch thanh tiêu đề), nên phải kiểm trên bản build macOS của train.

## 2. Hành vi đề xuất

| Điểm | Đề xuất |
|---|---|
| Phạm vi | Theo từng tài liệu và chỉ trong phiên đang mở, giống Word. Lúc mở tài liệu, trạng thái lấy theo `UserAutoSaveEnabled` (mặc định `true`). Gạt nút trong một tài liệu không đổi cấu hình. Ô đánh dấu trong Tùy chọn ▸ Tải/Lưu là giá trị mặc định cho các tài liệu mở sau. |
| Chưa lưu lần nào | Nút mờ, ở trạng thái Tắt, chú thích "Hãy lưu tệp trước". Sau lần lưu đầu (OnSaveAsDone), nút tự bật theo giá trị mặc định. Lõi gốc vốn đã không lưu tài liệu chưa có URL (`LO: autorecovery.cxx:3120-3122`). |
| Định dạng có thể mất dữ liệu | **Không tự lưu và không hiện hộp thoại nào.** Chỉ tự lưu khi Ctrl+S cũng lưu im lặng, tức là bộ lọc thuộc ODF (OWN và không ALIEN), hoặc bộ lọc trùng `ooSetupFactoryDefaultFilter` (`.docx`, `.xlsx`, `.pptx` theo `hst-msoffice-defaults.patch:3`; Draw là ODG). Điều kiện này cùng logic với `ModelData_Impl::CheckFilter` (`LO: sfx2/source/doc/guisaveas.cxx:780-816`). Mọi định dạng khác (`.doc/.xls/.ppt`, `.rtf`, `.txt`, `.csv`, `.html`, PDF nhập vào Draw…) làm nút mờ, kèm chú thích "Định dạng này không tự lưu được. Hãy Lưu thành .docx/.xlsx/.pptx hoặc ODF". Ngoài ra không tự lưu khi tài liệu có macro mà định dạng hiện tại không giữ được, theo đúng điều kiện của `hst-macro-save-guard.patch` (`lclHasMacroCode`, dòng 28 trong bản vá). Bản vá này ghi rõ "API saves … are not affected" (dòng 10-11), mà tự lưu lại đi qua API. Cũng không tự lưu tài liệu có chữ ký số, vì lưu sẽ xóa chữ ký. |
| Chỉ đọc hoặc bị khóa | Tệp mở chỉ đọc, hoặc mở chỉ đọc vì người khác đang giữ khóa, làm nút mờ với chú thích "Tệp chỉ đọc". Lõi gốc vốn từ chối lưu những tệp này (`LO: sfx2/source/doc/objstor.cxx:2978-2981`). Nếu tệp bị chương trình khác sửa sau khi mở, `SfxMedium::CheckFileDate` hỏi người dùng (`LO: objstor.cxx:1542-1545`, `docfile.cxx:586-601`). Tự lưu phải truyền một InteractionHandler im lặng để từ chối câu hỏi đó; `storeSelf` cho phép truyền tham số này (`LO: sfxbasemodel.cxx:1660`) và `DoSave_Impl` dùng nó thay cho handler của tài liệu (`LO: objstor.cxx:2924-2928`). Khi lưu thất bại, nút chuyển sang "Tạm dừng" kèm chú thích; bản khôi phục vẫn được ghi như cũ. |
| Tần suất | Giữ bộ hẹn giờ khôi phục: `TimeIntervall` = 3 phút (`RecoveryDefaults.xcu:9-11`). Mỗi tài liệu đến hạn khi đã ở trạng thái sửa đủ khoảng thời gian (`LO: autorecovery.cxx:2959-2969`), và chỉ được lưu khi người dùng đã ngừng thao tác hơn 10 giây (`MIN_TIME_FOR_USER_IDLE`, `LO: autorecovery.cxx:1134, 2363-2365, 3014-3025`). Không làm kiểu "vài giây sau lần sửa cuối" ở 1.0.3: cách đó cần bộ hẹn giờ mới cho từng tài liệu, ghi đĩa dày hơn rất nhiều, và nhân rủi ro khựng giao diện lên. |
| Phiên bản trước | Mỗi lần tự lưu kích hoạt OnSave, nên nếu không gộp thì cứ 3 phút có một bản, và giới hạn 10 bản mỗi tệp (`version_store.py:29`) sẽ đầy sau 30 phút. Đề xuất: bản cất từ lần tự lưu chỉ được giữ khi bản mới nhất của tệp đó cũ hơn 30 phút, hoặc khi đây là lần tự lưu đầu tiên trong phiên mở (để giữ trạng thái trước phiên). Lần lưu bằng tay vẫn cất như hiện nay. `version_job` nhận ra lần tự lưu qua đối số `HstUserAutoSaving` trong `model.getArgs()` (do sfx2 thêm, xem mục 4). Khi chắc chắn không cất, `OnModifyChanged` cũng không chép tệp ở luồng nền, để khỏi tốn ổ đĩa với tệp lớn. |
| Tài liệu lớn | Không cần làm thêm. Bản vá `hst-adaptive-autorecovery.patch:6-14` sửa đúng điều kiện đến hạn mà tự lưu dùng: tài liệu lớn hơn 5 MB chờ 10 phút. |
| Khựng khi đang gõ | Việc lưu chạy đồng bộ trên luồng giao diện (`storeSelf`→`Save_Impl`, `LO: sfxbasemodel.cxx:1722-1727`), nhưng chỉ bắt đầu sau 10 giây không có thao tác. Rủi ro còn lại là người dùng gõ tiếp đúng lúc đang lưu một tệp lớn: phải chờ tới khi lưu xong. Cần đo với tệp `.docx` 5 MB trên máy kiểm thử Windows. Trong Sheets, cần kiểm cả trường hợp ô đang ở chế độ sửa: nếu tự lưu kết thúc việc sửa ô thì phải bỏ qua lần tự lưu đó. |
| Undo | Lưu không xóa ngăn xếp hoàn tác: `Save_Impl` và `DoSave_Impl` không đụng tới UndoManager. Kiểm thử chạy: sửa, chờ tự lưu, rồi Ctrl+Z phải hoàn tác được. Sau khi Ctrl+Z, tài liệu lại có thay đổi, nên chu kỳ sau sẽ lưu lại. |
| Quản trị viên khóa | Khi `UserAutoSaveEnabled` bị `oor:finalized` thì giá trị chỉ đọc. Lúc đó nút hiện đúng giá trị do quản trị viên đặt, bị mờ, chú thích "Do quản trị viên đặt". Trang Tùy chọn đã có biểu tượng khóa (`LO: cui/source/options/optsave.cxx:99-100`). Khóa `AutoSave/Enabled` = false thì tắt cả việc tự lưu (`LO: autorecovery.cxx:1810-1828`). |
| Đóng phiên hệ điều hành | `SessionSave` cũng lưu thẳng vào tệp gốc khi cờ UserAutoSave đang bật, vì điều kiện chỉ loại EmergencySave (`LO: autorecovery.cxx:3121-3122`). Bộ lọc theo từng tài liệu ở trên áp dụng cả cho trường hợp này. |

## 3. UserAutoSave của LibreOffice làm gì trong mã

- **Cờ dùng chung cho cả tiến trình**, không có cờ riêng cho từng tài liệu. `implts_readAutoSaveConfig` đặt `Job::UserAutoSave` khi cả
  `AutoSave/Enabled` lẫn `UserAutoSaveEnabled` đều true (`LO: framework/source/services/autorecovery.cxx:1810-1828`). Khi cấu hình đổi, cờ cập
  nhật ngay (`:1694-1703`).
- **Thời điểm lưu**: bộ hẹn giờ phát OPERATION_START cho AutoSave (`:2376`), rồi gọi `implts_saveDocs` (`:2384`). Hàm này bỏ qua tài liệu
  có `NoAutoSave` (`:2877-2884`), tài liệu không đổi (`:2945-2951`), và tài liệu chưa sửa đủ lâu (`:2959-2969`). Lượt đầu chỉ đánh dấu
  Postponed rồi chờ người dùng ngừng thao tác 10 giây (`:3014-3025`). Lượt sau mới gọi `implts_saveOneDoc` (`:3031`).
- **Lưu vào tệp gốc**: trong `implts_saveOneDoc`, nếu không phải EmergencySave, cờ UserAutoSave đang bật và `OrgURL` không rỗng, thì gọi
  `XStorable::store()` (`:3117-3131`). Lỗi được nuốt hết, không báo người dùng. Lưu thành công thì tài liệu hết trạng thái sửa, và bản khôi
  phục bị bỏ qua hoặc gỡ khỏi danh sách (`:3134-3145`).
- **Tài liệu chưa đặt tên không được lưu ra tệp.** Vì `OrgURL` rỗng (`:3120-3122`), nó chỉ có bản khôi phục ODF như cũ.
- **Không hiện hộp thoại định dạng.** `store()` gọi `storeSelf({})` (`LO: sfx2/source/doc/sfxbasemodel.cxx:1757-1760`), rồi tới
  `SfxObjectShell::Save_Impl` (`:1722-1727`), bằng bộ lọc hiện tại của medium. Câu hỏi "Giữ định dạng" chỉ nằm trong luồng giao diện
  `SfxStoringHelper::GUIStoreModel` (`LO: sfx2/source/doc/guisaveas.cxx:780-816`, `:2114` `WarnAlienFormat`), mà luồng này không được gọi
  ở đây. Hệ quả: tệp `.doc`, `.txt`, `.csv` bị ghi đè **lặng lẽ** theo định dạng đó, có thể mất định dạng, mất trang tính phụ hay mất macro.
  Đây là lý do phải lọc định dạng ở mục 2.
- **Vẫn có hộp thoại có thể bật ra**: `CheckFileDate` (`LO: objstor.cxx:1545`) và `QuerySaveSizeExceededModules_Impl` (`:1449`) dùng
  InteractionHandler của tài liệu. Cách bịt: truyền handler im lặng, xem mục 4.
- Tệp chỉ đọc: `Save_Impl` trả lỗi `ERRCODE_SFX_DOCUMENTREADONLY` (`LO: objstor.cxx:2978-2981`), rồi `storeSelf` ném ngoại lệ
  (`sfxbasemodel.cxx:1740-1752`), ngoại lệ bị nuốt. Không mất dữ liệu, nhưng lần nào cũng thử lại và hỏng.

## 4. Bản vá, tệp cần đụng, ước lượng

| # | Việc | Tệp | Giờ |
|---|---|---|---|
| P1 | Bản vá lõi mới `hst-user-autosave-toggle.patch` (thêm vào cuối `series`, sau `hst-adaptive-autorecovery.patch` ở `series:284` và `hst-ribbon-adaptive-qat.patch` ở `series:403`). Phần sfx2: trạng thái theo tài liệu trong `SfxObjectShell_Impl` (lựa chọn của người dùng, đang tự lưu, tạm dừng). Hàm `SfxObjectShell::HstAutoSaveState()` trả về Bật, Tắt, Chưa lưu, Chỉ đọc, Định dạng, Macro, Chữ ký, Quản trị hoặc Tạm dừng; phần lọc định dạng dùng lại logic của `CheckFilter` và `lclHasMacroCode` (đưa ra khỏi namespace ẩn danh trong `guisaveas.cxx`). `getArgs2` trả thêm `HstUserAutoSave` và `HstUserAutoSaving` (`sfxbasemodel.cxx:1007`). `storeSelf` nhận thêm tham số `HstUserAutoSave` (danh sách cho phép ở `:1658-1664`). Slot `.uno:HstAutoSave` (Exec/GetState trong `objserv.cxx`, khai báo trong `sfx.sdi`) và nhãn vi trong `GenericCommands.xcu`. | `include/sfx2/objsh.hxx`, `sfx2/source/inc/objshimp.hxx`, `sfx2/source/doc/{objserv,sfxbasemodel,guisaveas}.cxx`, `sfx2/sdi/sfx.sdi`, `include/sfx2/sfxsids.hrc`, `include/sfx2/strings.hrc`, `officecfg/.../GenericCommands.xcu`, `translations/source/vi/sfx2/messages.po` | 7 |
| P2 | Cùng bản vá, phần framework: điều kiện ở `autorecovery.cxx:3122` thêm kiểm `HstUserAutoSave` lấy từ `getArgs2` (giống cách `lc_checkIfSaveForbiddenByArguments` làm ở `:2877-2884`). Thay `store()` bằng `storeSelf({HstUserAutoSave, InteractionHandler = QuietInteraction})` (`framework/inc/interaction/quietinteraction.hxx`). Cần kiểm xem QuietInteraction có từ chối yêu cầu ChangedByOthers hay không; nếu không, dùng một handler nhỏ luôn Abort. | `framework/source/services/autorecovery.cxx` | 3 |
| P3 | Nút gạt trong hàng thẻ: một ToolboxController tự vẽ công tắc trượt, sáng/tối, theo DPI, có trợ năng. Dành chỗ cố định trong `ImplPlaceTabs`, thêm dòng "Hiện Tự động lưu" vào menu ▾ của thanh truy cập nhanh, thêm KeyTip. Cấu hình `HSTRibbon/ShowAutoSaveToggle`. | `sfx2/source/notebookbar/HstAutoSaveToggle.{cxx,hxx}` (mới), `NotebookbarTabControl.cxx`, `HstQuickAccess.cxx`, `sfx2/Library_sfx.mk`, `officecfg/.../HSTRibbon.xcs` | 9 |
| P4 | Bật mặc định: đặt `UserAutoSaveEnabled` = `true` ở `RecoveryDefaults.xcu:12-14` và sửa chú thích ở dòng 2-5. Sửa nhãn trong Tùy chọn thành "Tự động lưu tài liệu" (`cui/uiconfig/ui/optsavepage.ui` mục `userautosave`, vi `.po`). | `extensions/hst-vietnamese-tools/RecoveryDefaults.xcu`, `cui/...optsavepage.ui`, `translations/source/vi/cui/messages.po` | 1 |
| P5 | Gộp bản cho Phiên bản trước khi tự lưu (khoảng cách 30 phút, cộng lần đầu của phiên), và không chép trước ở OnModifyChanged khi chắc chắn sẽ không cất. | `python/hst_office/version_job.py`, `version_capture.py`, `version_store.py`, cộng unit test | 3 |
| P6 | Kiểm thử. Unit test cho bản vá theo mẫu `tests/unit/test_adaptive_autorecovery_patch.py`. Kịch bản chạy trên Linux: `.docx` tự lưu được và Ctrl+Z vẫn chạy; `.doc/.txt/.csv/.rtf` không bị chạm (so SHA-256) và không có hộp thoại; tài liệu chưa lưu thì nút mờ; tệp chỉ đọc; tệp bị sửa bên ngoài thì nút Tạm dừng và không có hộp thoại; tài liệu có macro trong `.docx`; khóa quản trị; Phiên bản trước không vượt 1 bản mỗi 30 phút. Chụp ảnh sáng/tối ở 100/125/200 % trên Linux, sau đó chạy ma trận Windows HST4/HST5 (người khác chạy) và macOS. | `tests/unit/`, `tests/runtime/check-user-autosave-toggle.py` (mới) | 4,5 |
| P7 | Tài liệu: `docs/PREVIOUS_VERSIONS.md` (đoạn "tệp của người dùng không bao giờ bị tự lưu đè" sẽ thành sai), `help/khoi-phuc-tai-lieu.html`. | docs, help | 1,5 |
| | **Tổng** | | **khoảng 29 giờ** |

Thứ tự làm: P1 và P2 trước, rồi P3, P4, P5 song song (P3 thuộc sfx2/notebookbar, P5 là Python, hai bên không đụng chung tệp), sau cùng là P6
và P7. **Không được bật P4 (mặc định true) nếu chưa có P1 và P2**: thiếu hai bản vá này thì bật mặc định sẽ ghi đè lặng lẽ các tệp `.doc`,
`.csv`. Muốn hoàn tác thì đặt lại `UserAutoSaveEnabled=false` trong xcu, còn nút gạt vẫn chạy được theo từng tài liệu; gỡ bản vá khỏi `series`
thì quay về hành vi hiện nay.

**Rủi ro**

| Rủi ro | Khả năng × tác động | Giảm thiểu |
|---|---|---|
| Ghi đè lặng lẽ định dạng mất dữ liệu (mục 3) | Cao × Cao | Lọc định dạng, macro và chữ ký trong P1, và kiểm bằng SHA-256 trong P6 |
| Hộp thoại bật ra giữa lúc tự lưu (CheckFileDate, kích thước macro) | Trung bình × Cao | Dùng InteractionHandler im lặng, chuyển nút sang Tạm dừng |
| Khựng khi lưu tệp lớn hoặc tệp trên mạng/USB | Trung bình × Trung bình | Chờ 10 giây không thao tác, tài liệu lớn 10 phút; đo trên HST4/HST5. Có thể cân nhắc không tự lưu tệp không phải `file:` (để ngỏ, xem câu hỏi 3) |
| Phiên bản trước bị đẩy mất các bản có giá trị | Cao × Trung bình | Gộp bản ở P5 |
| Tệp trên thư mục đồng bộ (OneDrive/Dropbox) bị ghi mỗi 3 phút, sinh tệp xung đột | Trung bình × Thấp | Chấp nhận được; Word cũng làm như vậy |
| Sheets đang sửa ô | Thấp × Trung bình | Kiểm trong P6; nếu tự lưu kết thúc việc sửa ô thì bỏ qua lần đó |
| Hàng thẻ chật trên cửa sổ hẹp (nút chiếm khoảng 120 px ở 100 %) | Trung bình × Thấp | Dưới một bề rộng nhất định chỉ hiện công tắc, không hiện chữ; thanh truy cập nhanh chịu phần co lại, các thẻ và banner không xê dịch |
| macOS chưa có máy thử | Trung bình × Trung bình | Kiểm trên bản build macOS của train trước khi phát hành |

## 5. Mockup

- `/data/hst-agents/autosave-toggle/mockup-light.png`
- `/data/hst-agents/autosave-toggle/mockup-dark.png`
- Script vẽ lại: `/data/hst-agents/autosave-toggle/make-mockup.py`. Nền là ảnh chụp thật
  `/data/hst-agents/batch-02-linux/shots/clear-after-{light,dark}-x1-window.png`, Linux 100 %.

Mỗi ảnh có: phương án A ở trạng thái Bật trên ribbon thật, ở trạng thái Tắt, và ở trạng thái mờ "Hãy lưu tệp trước" kèm chú thích; phương án B
trên thanh trạng thái; và một dải ba trạng thái ở 100/125/200 %. Ảnh nền tối có sẵn một tooltip của ô tìm kiếm từ lúc chụp, không phải do
mockup vẽ.

## Câu hỏi còn mở

1. Khi người dùng tắt Tự động lưu cho một tệp, có cần nhớ lựa chọn đó cho tệp ấy ở lần mở sau không? Đề xuất cho 1.0.3 là chỉ nhớ trong phiên.
2. Giữ khoảng gộp 30 phút cho Phiên bản trước, hay chủ dự án muốn con số khác?
3. Có tự lưu tệp trên ổ mạng hoặc USB không, hay chỉ tự lưu ổ cục bộ? Lõi gốc lưu mọi URL.
4. Có làm thêm phương án B (thanh trạng thái) cho người dùng giao diện không theo thẻ không? Thêm khoảng 3 giờ.
