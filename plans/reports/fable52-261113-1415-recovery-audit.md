# Kiểm tra khả năng khôi phục tài liệu sau khi sập và mất điện đột ngột

Ngày 13/11/2026 (giờ Việt Nam). Bản kiểm tra: `rc/1.0.2-batch4` (`d071caad9a`), gói
`HSTOffice_1.0.1_Linux_x86-64.deb`, chạy trên Linux (Xvfb, giao diện gtk3, tiếng Việt). Windows (HST4) và macOS chưa
chạy thử; phần đó dựa trên đọc mã nguồn và được ghi rõ là chưa kiểm chứng.

## 1. Tóm tắt cho chủ dự án

**Điều đã tốt.** Lệnh Lưu và Lưu thành không làm hỏng tệp của người dùng khi bị kill -9 hay cắt điện giữa chừng: trên
ext4, XFS và FAT tệp luôn là bản cũ hoặc bản mới trọn vẹn. Tự lưu khôi phục giữ bản cũ cho đến khi bản mới ghi xong.
Tài liệu chưa từng lưu được khôi phục sau lần tự lưu đầu tiên. Bố cục cửa sổ và thẻ được dựng lại đúng thứ tự (5 tài
liệu, 3 loại). Hồ sơ người dùng hỏng không làm ứng dụng từ chối khởi động. Kho "Phiên bản trước" ghi đúng cách (tệp
tạm, fsync, đổi tên) và tự dựng lại chỉ mục hỏng.

**Rủi ro lớn nhất** (đều tái hiện được, bằng chứng ở mục 3 và phụ lục):

| # | Rủi ro | Mức |
|---|---|---|
| 1 | **Bản khôi phục còn nguyên trên đĩa nhưng người dùng không lấy lại được.** Danh sách khôi phục (trong `registrymodifications.xcu`) được ghi trễ khoảng 1 giây và không fsync, trong khi bản khôi phục cũ bị xóa ngay. Kill -9 trong khoảng đó: hộp thoại báo "Không thể phục hồi". Cắt điện trong vài giây sau lần tự lưu: lần mở sau không hỏi khôi phục gì cả. | P0 |
| 2 | **Mất điện làm `registrymodifications.xcu` còn 0 byte** (tái hiện trên XFS; cùng cơ chế trên mọi hệ tệp không tự xả dữ liệu khi đổi tên, cần kiểm trên NTFS). Ứng dụng vẫn mở được nhưng mọi cài đặt về mặc định, không có thông báo, và danh sách khôi phục mất theo. | P0 |
| 3 | **Lưu khẩn cấp khi sập không hoạt động.** Khi tiến trình nhận SIGSEGV, hộp thoại "Tất cả tệp tin… sẽ được lưu ngay bây giờ" có thể hiện ra, nhưng tiến trình sập lần hai trước khi lưu bất cứ thứ gì. LibreOffice 24.2 gốc trên cùng máy lưu được. | P1 |
| 4 | **Không có gì để khôi phục trước lần tự lưu đầu tiên** (tối đa 3 phút, tài liệu lớn 10 phút), và không có nơi giữ "tài liệu chưa lưu" khi người dùng lỡ đóng mà không lưu. Đây là khác biệt lớn nhất so với bộ ứng dụng văn phòng mà người dùng đã quen. | P1 |
| 5 | **Trên macOS (mọi lần lưu) và với tệp là liên kết trên Linux, tệp bị cắt về 0 byte rồi mới ghi lại tại chỗ.** Sập hoặc mất điện trong lúc đó để lại tệp rỗng hoặc cụt. | P1 |

**Việc làm nhanh, hiệu quả cao (mỗi việc cỡ S):**

1. Xả cấu hình ra đĩa ngay sau mỗi lần tự lưu, trước khi xóa bản khôi phục cũ (gọi `XFlushable::flush()` của trình cung cấp cấu hình, đã có sẵn trong lõi).
2. Thêm fsync trước khi đổi tên trong `configmgr` (`TempFile::closeAndRename`).
3. Khi khởi động, nếu `registrymodifications.xcu` rỗng hoặc không đọc được thì lấy lại từ bản sao trong `user/pack` (đã có sẵn trên đĩa) và báo cho người dùng.
4. Khi khởi động, quét thư mục `backup` tìm bản khôi phục "mồ côi" và đưa vào hộp thoại khôi phục.
5. Sửa câu chữ hộp thoại khôi phục (mục 4.6).

## 2. Vòng đời dữ liệu khôi phục

Thư mục hồ sơ: Linux `~/.config/hstoffice/4/user/`; Windows `%APPDATA%\hstoffice\4\user\`; macOS
`~/Library/Application Support/hstoffice/4/user/` (`bootstraprc`: `UserInstallation=$SYSUSERCONFIG/hstoffice/4`; chỉ
đường dẫn Linux được xác nhận khi chạy).

| Dữ liệu | Ghi khi nào, ở đâu | Cách ghi | Dọn khi nào |
|---|---|---|---|
| Bản khôi phục `backup/<tên>_NNN.odt/.ods/.odp` | Mỗi tài liệu có thay đổi, sau 3 phút kể từ lúc sửa (10 phút nếu > 5 MB), khi người dùng rảnh tay. Luôn ở định dạng ODF, kể cả tài liệu .docx. | Tệp 0 byte đặt chỗ, ghi vào `lu*.tmp` cùng thư mục, đổi tên, rồi fsync. Bản cũ bị xóa ngay sau đó. | Khi người dùng lưu tài liệu, đóng tài liệu, hoặc chọn "Loại bỏ tất cả". Rác do sập (tệp 0 byte, `lu*.tmp`, `.~lock`) **không bao giờ được dọn**. |
| Danh sách khôi phục: `RecoveryList` trong `registrymodifications.xcu` | Mỗi lần trạng thái tài liệu đổi (mở, tự lưu, lưu, đóng). | Luồng nền ghi trễ 1 giây: tệp tạm cùng thư mục, đổi tên, **không fsync**. | Mục bị gỡ khi tài liệu đóng bình thường. |
| Bố cục thẻ `backup/hst-document-tabs.txt` | Sau mỗi thay đổi cửa sổ/thẻ. | Mở với `O_TRUNC` và ghi đè tại chỗ, không fsync. | Xóa khi thoát bình thường (và cả trong lúc lưu khẩn cấp, xem 3.8). |
| Bản sao `.bak`: `backup/<tên>.<đuôi>.bak` | Mỗi lần lưu đè (tùy chọn "Luôn tạo bản sao lưu" đang **bật** mặc định). | Chép thẳng, không fsync. Một bản cho mỗi tên tệp; hai tệp trùng tên khác thư mục đè lên nhau. | Không dọn. |
| Kho "Phiên bản trước" `hst-versions/` | Mỗi lần lưu đè. | Tệp tạm, fsync, đổi tên, khóa `store.lock`. | Theo giới hạn 10 bản / 30 ngày / 2 GB. |
| Tệp tạm khi lưu `lu<pid>….tmp` | Mỗi lần lưu, **cạnh tệp của người dùng**. | Ghi xong thì đổi tên thành tệp đích, rồi fsync tệp đích. | Nếu sập giữa chừng, tệp tạm nằm lại trong thư mục của người dùng mãi mãi (đo được 21,5 MB). |
| Tệp khóa `.~lock.<tên>#` | Khi mở tài liệu để sửa. | Tạo mới. | Sập thì nằm lại; lần sau cùng người dùng, cùng máy mở tệp thì khóa cũ bị tiếp quản lặng lẽ. |
| Bản sao hồ sơ `pack/registrymodifications.pack` | Khi thoát bình thường. | Nén. | Chỉ được dùng trong Chế độ an toàn, không tự dùng khi tệp chính hỏng. |

**Lần khởi động sau:** nếu `RecoveryList` có mục cần khôi phục, hộp thoại "Khôi phục tài liệu HST Office 1.0" hiện
trước mọi cửa sổ, liệt kê tên tài liệu với trạng thái "Chưa được phục hồi", hai nút "Khôi phục mục đã chọn" và "Loại bỏ
tất cả". Khôi phục xong, các thẻ được dựng lại và hiện lời hỏi gửi báo cáo lỗi ("Lần trước HST Office bị đóng đột
ngột…"). "Loại bỏ tất cả" hỏi xác nhận, rồi mở tiếp một hộp thoại cho lưu các bản khôi phục ra thư mục. Hộp thoại
khôi phục vẫn còn nếu ứng dụng bị kill ngay lúc nó đang hiện, và sau hai lần sập liên tiếp.

## 3. Bảng phát hiện

| # | Kịch bản | Hành vi hiện tại (bằng chứng) | Rủi ro | Đề xuất sửa | Ưu tiên | Công |
|---|---|---|---|---|---|---|
| 3.1 | Kill -9 ngay sau khi một lần tự lưu vừa xong | Trên đĩa có `untitled_002.odt` đủ nội dung, nhưng `RecoveryList` còn trỏ `untitled_001.odt` đã bị xóa. Mở lại: "Không thể phục hồi", sau đó mục bị gỡ, bản tốt nằm mồ côi. Tái hiện ngay lần thử đầu. | Mất tài liệu chưa từng lưu dù dữ liệu còn trên đĩa. Cửa sổ khoảng 1 giây sau **mỗi** lần tự lưu. | Thiết kế 4.1 | P0 | S |
| 3.2 | Cắt điện 3 giây sau lần tự lưu đầu (dm-flakey, ext4 mặc định) | Bản khôi phục còn nguyên và đọc được; `registrymodifications.xcu` trên đĩa là bản cũ, 0 mục `RecoveryList`. Mở lại: không có hộp thoại khôi phục. | Như 3.1, cửa sổ vài giây (đến lần ghi nhật ký của hệ tệp). | Thiết kế 4.1 | P0 | S |
| 3.3 | Cắt điện sau tự lưu hoặc sau lệnh Lưu (XFS) | `registrymodifications.xcu` còn **0 byte** trong cả 3 lần thử. Ứng dụng vẫn mở, cài đặt về mặc định (khoảng tự lưu, lời chào lần đầu hiện lại), không thông báo. Bản `.pack` không được dùng. | Mất mọi cài đặt và danh sách khôi phục. Rất có thể xảy ra trên NTFS (chưa kiểm). | Thiết kế 4.2 | P0 | S |
| 3.4 | Tiến trình sập thật (SIGSEGV) | Không có bản khôi phục mới nào được ghi. Sập lần hai trong `LayoutManager::isElementVisible` khi hộp thoại lưu khẩn cấp đang chạy; 5/5 lần thử. Một lần còn xóa `hst-document-tabs.txt`. LibreOffice 24.2 gốc: lưu được `untitled_0.odt` và tự khởi động lại. | Mất phần việc sau lần tự lưu gần nhất (đến 3 hoặc 10 phút), trong khi hộp thoại nói đã lưu. | Thiết kế 4.3 | P1 | M |
| 3.5 | Kill -9 trước lần tự lưu đầu tiên | Không có thư mục `backup`, không có mục khôi phục. Mở lại: không thông báo gì; tài liệu chưa lưu biến mất, tài liệu đã lưu mở ở bản lưu cuối. Lần tự lưu đầu đến sau 60 đến 72 giây với khoảng 1 phút, tức khoảng 3 phút với mặc định. | Mất toàn bộ tài liệu mới trong 3 phút đầu. | Thiết kế 4.4 | P1 | M |
| 3.6 | Đóng tài liệu, chọn không lưu | Bản khôi phục bị xóa ngay. Không có nơi nào giữ lại. | Lỡ tay là mất hẳn; người dùng quen được giữ lại vài ngày. | Thiết kế 4.4 | P1 | M |
| 3.7 | Lưu tệp là liên kết (Linux); mọi lần lưu trên macOS (theo mã, chưa chạy) | strace: `ftruncate(tệp đích, 0)` rồi chép từ tệp tạm, rồi fsync. | Sập hoặc mất điện trong lúc chép: tệp 0 byte hoặc cụt. Với 20 MB trên USB hay ổ mạng là vài giây. | Thiết kế 4.5 | P1 | M |
| 3.8 | Lưu khẩn cấp xóa tệp bố cục thẻ | strace: `unlink(hst-document-tabs.txt)` ngay trước lần sập thứ hai. | Sau khi sập, thẻ không được dựng lại đúng. | Trong 4.3 | P1 | S |
| 3.9 | Hộp thoại khôi phục: câu chữ và thông tin | Lẫn "phục hồi" với "khôi phục", "tệp tin" với "tệp"; lời dẫn nhắc nút 'Loại bỏ' trong khi nút tên "Loại bỏ tất cả"; khi thất bại vẫn ghi "Đã phục hồi xong các tài liệu của bạn"; hộp thoại thứ hai nói "Quá trình phục hồi tự động đã bị gián đoạn… đóng trợ lý". Không có giờ của bản khôi phục, không có đường dẫn gốc. | Người dùng không biết bản khôi phục cũ hay mới, dễ bấm nhầm "Loại bỏ tất cả". | Thiết kế 4.6 | P1 | S |
| 3.10 | Kill -9 giữa lúc lưu tệp 21 MB | Tệp gốc nguyên vẹn (SHA-256 không đổi, zip hợp lệ). Còn lại `lu….tmp` 21,5 MB và `.~lock` trong thư mục người dùng. Phần sửa chưa lưu mất nếu chưa có lần tự lưu nào. | Rác trong thư mục người dùng; trên thư mục đồng bộ đám mây tệp rác bị tải lên. | Dọn tệp tạm của tiến trình đã chết khi mở/lưu lại tài liệu đó; đặt tên dễ nhận biết | P2 | S |
| 3.11 | Kill -9 giữa lần tự lưu thứ hai của bảng tính 21 MB | Bản khôi phục cũ còn nguyên, vẫn được trỏ tới, khôi phục đúng nội dung lần 1. Còn lại tệp 0 byte, `lu….tmp` 17 MB và `.~lock` trong `backup`, kể cả sau khi lưu và thoát bình thường. | Hồ sơ phình dần. | Quét dọn `backup` lúc khởi động (tệp không còn mục nào trỏ tới, cũ hơn 7 ngày) | P2 | S |
| 3.12 | Bản sao `.bak` | Sau cắt điện ngay sau lệnh Lưu: `b.docx.bak` 0 byte. Mỗi lần lưu tệp 20 MB chép thêm 20 MB vào hồ sơ, cộng một bản vào kho Phiên bản trước. | Tính năng trùng với Phiên bản trước, không đáng tin sau mất điện, gấp đôi lượng ghi. | Tắt mặc định "Luôn tạo bản sao lưu" (cần chủ dự án quyết) | P2 | S |
| 3.13 | Tệp bố cục thẻ | Ghi đè tại chỗ; sau khôi phục tên tài liệu mới bị đánh số lại ("Không tên 3" thành "Không tên 2") nhưng tệp còn tên cũ. | Sập lần hai trước lần tự lưu kế: thẻ của tài liệu chưa lưu có thể không về đúng chỗ. Không mất dữ liệu. | Ghi qua tệp tạm + đổi tên; ghi lại ngay sau khi khôi phục | P2 | S |
| 3.14 | Thứ tự fsync khi lưu tài liệu | `rename(tạm, đích)` rồi mới `fsync(đích)`; không fsync thư mục. Thử cắt điện ngay sau đổi tên trên XFS và FAT: còn bản cũ nguyên vẹn. | Lý thuyết còn cửa sổ nhỏ trên hệ tệp khác. | fsync tệp tạm trước khi đổi tên, fsync thư mục sau đó | P2 | S |
| 3.15 | Hồ sơ hỏng (cắt `registrymodifications.xcu` còn 0 byte hoặc một nửa) | Ứng dụng khởi động được cả hai trường hợp; cài đặt về mặc định lặng lẽ; tệp được ghi lại khi thoát. | Không còn lỗi "không mở được ứng dụng", nhưng mất cài đặt không báo. | Trong 4.2 | P0 | S |
| 3.16 | Sập khi đang hiện lời hỏi lúc khởi động (đặt làm ứng dụng mặc định, gửi báo cáo lỗi) | Lời hỏi chạy vòng lặp riêng trong mã Python; SIGSEGV lúc đó làm tiến trình chết ngay. | Hẹp; gộp vào 4.3. | Kiểm lại sau khi sửa 4.3 | P2 | S |

Không tìm thấy lỗi ở: kho Phiên bản trước; khôi phục nhiều tài liệu và thẻ; hai lần sập liên tiếp; kill lúc hộp thoại
khôi phục đang hiện.

## 4. Thiết kế sửa cho P0 và P1

### 4.1 Danh sách khôi phục phải bền trước khi xóa bản cũ (P0)

Nguyên nhân: `AutoRecovery::implts_saveOneDoc` (`framework/source/services/autorecovery.cxx`) gọi
`implts_flushConfigItem(...)`, bên trong chỉ `batch->commit()`. `configmgr` ghi tệp ở luồng nền sau 1 giây
(`Components::WriteThread::execute`, `configmgr/source/components.cxx`), còn `st_impl_removeFile(sRemoveFile)` xóa bản
cũ ngay ở dòng kế tiếp.

1. Trong `implts_saveOneDoc`, sau `implts_flushConfigItem` và **trước** `st_impl_removeFile`, ghi cấu hình đồng bộ:
   `css::uno::Reference<css::util::XFlushable>(css::configuration::theDefaultProvider::get(m_xContext),
   css::uno::UNO_QUERY_THROW)->flush()`. Lệnh này đi tới `Components::flushModifications()`
   (`configmgr/source/components.cxx:323`), chờ luồng ghi xong. Lưu ý `impl_flushALLConfigChanges()` có sẵn trong
   `autorecovery.cxx` **không** làm việc này (nó chỉ gọi `utl::ConfigManager::storeConfigItems()`). Làm tương tự trong
   `implts_markDocumentAsSaved` trước hai lệnh `st_impl_removeFile`. Chi phí: một lần ghi tệp cỡ 100 KB mỗi lần tự lưu.
2. Thêm fsync như mục 4.2 để lần ghi đó thực sự xuống đĩa.
3. Nhận lại bản mồ côi trong `AutoRecovery::implts_readConfig`: sau khi đọc `RecoveryList`, quét thư mục `backup`.
   Tệp `<tiền tố>_NNN.<odt|ods|odp|…>` lớn hơn 0 byte mà không mục nào trỏ tới thì: nếu có mục cùng tiền tố có
   `TempURL` không tồn tại, thay `TempURL` bằng tệp mới nhất; nếu không, thêm mục mới với tiêu đề "Tài liệu chưa đặt
   tên (bản khôi phục lúc HH:MM ngày dd/MM)". Việc này cứu cả trường hợp 3.2 và 3.3.
4. Tùy chọn, bền hơn: ghi một tệp chỉ mục nhỏ `backup/hst-recovery-index.txt` (đường dẫn gốc, tiêu đề, bộ lọc, tệp
   khôi phục), gộp luôn nội dung `hst-document-tabs.txt`, ghi bằng tệp tạm + fsync + đổi tên. Khi đó khôi phục không
   còn phụ thuộc `registrymodifications.xcu`.

### 4.2 Hồ sơ người dùng chịu được mất điện và tự sửa (P0)

1. `configmgr/source/writemodfile.cxx`, `TempFile::closeAndRename`: gọi `osl_syncFile(handle)` trước
   `osl_closeFile(handle)`; trên Unix mở thư mục cha và fsync sau `osl::File::replace`. Trên Windows `osl_syncFile` là
   `FlushFileBuffers`.
2. `configmgr/source/components.cxx`, `Components::parseModificationLayer`: nếu tệp tồn tại mà rỗng hoặc phân tích lỗi
   (hiện `parseFileLeniently` nuốt lỗi và nạp nửa chừng), đổi tên tệp hỏng thành
   `registrymodifications.xcu.hong-<ngày>`, lấy lại từ `user/pack/registrymodifications.pack` bằng
   `comphelper::BackupFileHelper` (cơ chế của Chế độ an toàn), đọc lại, và đặt cờ để hiện một thanh thông báo:
   "Cài đặt của HST Office bị hỏng do máy tắt đột ngột. Đã lấy lại cài đặt từ bản sao lưu gần nhất."
3. Kiểm tra: `tests/runtime/check-profile-corruption.py` (0 byte, cắt nửa, toàn byte 0) phải giữ được một cài đặt đã
   đổi trước đó.

### 4.3 Lưu khẩn cấp khi sập (P1)

Ngăn xếp lúc sập lần hai (bản phát hành không có ký hiệu): `Desktop::Exception` → hộp thoại lưu khẩn cấp
(`weld::DialogController::run`) → `Scheduler::CallbackTaskScheduling` → `SfxDispatcher::FillState_` → một hàm trạng
thái → `framework::LayoutManager::isElementVisible` → `VCLUnoHelper::GetWindow` → SIGSEGV.

1. Dựng bản có ký hiệu, tái hiện bằng `kill -SEGV <pid>` sau khi tạo một văn bản mới, xác định hàm trạng thái ở khung
   thứ ba (nghi ngờ: trạng thái hiện/ẩn thanh trình đơn hoặc thanh trạng thái sau khi `implts_prepareEmergencySave`
   ẩn cửa sổ). Chưa xác định được đây là lỗi của bản vá HST hay của lõi 26.8; bản 24.2 gốc không bị.
2. Sửa tại chỗ gọi (không truy vấn `LayoutManager` của khung đã ẩn hoặc đã hủy) và thêm kiểm tra con trỏ trong
   `LayoutManager::implts_isElementVisible`.
3. `DocumentTabGroup::saveLayout` (`hst-module-window-groups.patch`): không xóa `hst-document-tabs.txt` khi
   AutoRecovery đang lưu khẩn cấp hoặc lưu phiên.
4. Thêm `tests/runtime/check-emergency-save.py`: sửa sau lần tự lưu, gửi SIGSEGV, khẳng định bản khôi phục mới chứa
   phần vừa sửa và lần mở sau có hộp thoại khôi phục.

### 4.4 Tài liệu chưa lưu (P1)

1. Bản khôi phục đầu tiên sớm hơn: trong `hst_docAutoSaveInterval` (`hst-adaptive-autorecovery.patch`), tài liệu chưa
   có bản khôi phục nào (`OldTempURL` rỗng) dùng khoảng ngắn, đề xuất 30 giây; từ lần sau dùng khoảng thường.
2. Giữ lại khi đóng không lưu: trong `AutoRecovery::implts_deregisterDocument`, nếu tài liệu còn thay đổi và có bản
   khôi phục thì chuyển tệp sang `user/hst-unsaved/` kèm chỉ mục (tên, đường dẫn gốc, giờ), thay vì xóa. Giữ 7 ngày,
   tối đa 500 MB (đề xuất, cần quyết định).
3. Lệnh mới "Khôi phục tài liệu chưa lưu" trong trang Thông tin của bảng Tệp tin và trong Trang bắt đầu, dùng lại
   mẫu hộp thoại của `version_dialog.py`.

### 4.5 Ghi đè tại chỗ (P1)

`IsFileMovable` (`sfx2/source/doc/docfile.cxx`) trả về sai cho macOS, cho liên kết mềm/cứng và đường dẫn WebDAV; khi đó
`TransactedTransferForFS_Impl` đặt `Size = 0` rồi ghi luồng.

1. Liên kết mềm: phân giải đường dẫn thật rồi đổi tên đè lên tệp thật, miễn tệp tạm nằm cùng thư mục với tệp thật.
2. macOS: ghi tệp tạm cùng thư mục, chép thuộc tính mở rộng (cờ ẩn phần đuôi) sang tệp tạm, rồi `rename`. Cần máy Mac
   để kiểm.
3. Nhánh còn lại (liên kết cứng, WebDAV): fsync bản sao nội bộ của `DoInternalBackup_Impl` trước khi cắt tệp đích; nếu
   lần mở sau thấy bản sao đó còn lại thì hỏi người dùng có lấy lại không.

### 4.6 Câu chữ hộp thoại khôi phục (P1)

Sửa trong `translations/source/vi/svx/messages.po` qua `l10n/vi-overrides.jsonl`; thêm cột giờ và đường dẫn trong
`svx/source/dialog/docrecovery.cxx` + `docrecoveryrecoverdialog.ui`.

| Vị trí | Hiện tại | Đề xuất |
|---|---|---|
| Lời dẫn | "HST Office sẽ thử khôi phục trạng thái các tệp tin bạn đang làm việc trước khi gặp sự cố. Nhấp 'Khôi phục mục đã chọn' để bắt đầu hoặc nhấp 'Loại bỏ' để hủy khôi phục." | "Lần trước HST Office đóng đột ngột. Các tài liệu dưới đây có bản tự lưu. Bấm Khôi phục mục đã chọn để mở lại. Loại bỏ tất cả sẽ xóa các bản tự lưu này." |
| Nhãn danh sách | "Trạng thái của các tài liệu đã phục hồi:" | "Tài liệu có bản tự lưu:" |
| Trạng thái | "Chưa được phục hồi" / "Không thể phục hồi" | "Chưa khôi phục" / "Không khôi phục được" |
| Cột mới | (không có) | "Tự lưu lúc" (giờ của tệp khôi phục), chú giải là đường dẫn gốc hoặc "Chưa lưu lần nào" |
| Sau khi chạy xong có lỗi | "Đã phục hồi xong các tài liệu của bạn. Nhấn 'Kết thúc' để xem tài liệu." | "Có tài liệu không khôi phục được. Bấm Kết thúc để xem các tài liệu còn lại." |
| Hộp thoại sau "Loại bỏ tất cả" | "Quá trình phục hồi tự động đã bị gián đoạn. Nếu bạn nhấn 'Lưu'… Nhấn 'Hủy' để đóng trợ lý mà không lưu tài liệu." | "Bạn có muốn giữ các bản tự lưu thành tệp không? Bấm Lưu để chép chúng vào thư mục bên dưới. Bấm Hủy để xóa." |
| Lưu khẩn cấp | "Do một lỗi, HST Office đã gặp sự cố. Tất cả tệp tin bạn đang làm việc sẽ được lưu ngay bây giờ…" | "HST Office gặp lỗi và phải đóng. Các tài liệu đang mở sẽ được lưu lại để khôi phục ở lần mở sau." |

## 5. So với điều người dùng Việt Nam quen thuộc

| Điều người dùng mong đợi | HST Office hiện tại | Khoảng cách |
|---|---|---|
| Sau khi sập, mở lại thấy danh sách tài liệu được khôi phục, có giờ lưu, mở xem rồi mới quyết định | Hộp thoại chặn trước khi vào ứng dụng, chỉ có tên và trạng thái | Thiếu giờ, thiếu đường dẫn, không xem trước (4.6) |
| Tài liệu chưa từng lưu vẫn lấy lại được, kể cả khi lỡ bấm không lưu, trong vài ngày | Chỉ lấy lại được nếu sập sau lần tự lưu đầu; đóng không lưu là mất | Mục 4.4 |
| Lịch sử phiên bản của tệp | "Phiên bản trước": 10 bản, 30 ngày, có Mở xem và Khôi phục | Đạt; chỉ có khi lưu đè, không theo thời gian |
| Thông báo rõ ràng, một cách gọi | Lẫn hai cách gọi, có câu mâu thuẫn | Mục 4.6 |
| Tự lưu thẳng vào tệp khi làm việc trên thư mục đồng bộ | Tắt theo quyết định trước đó (`UserAutoSaveEnabled=false`) | Giữ nguyên |

## 6. Kế hoạch kiểm thử

### Linux (tự động hóa được, kịch bản mẫu ở `/data/hst-agents/recovery-audit/scripts/`)

1. `check-recovery-kill.py`: kill -9 trước và sau lần tự lưu đầu, giữa lần tự lưu thứ hai của tệp 20 MB, và ngay khi
   bản khôi phục cũ vừa bị xóa (3.1). Khẳng định hộp thoại khôi phục có đủ tài liệu và nội dung đúng.
2. `check-emergency-save.py` (4.3) và `check-profile-corruption.py` (4.2).
3. Mất điện bằng loop device + dm-flakey `drop_writes` (`pl-run.sh`, cần quyền root, chỉ chạy trên máy build): ma trận
   {ext4, XFS, FAT} × {cắt 0 giây sau Lưu, cắt ngay sau đổi tên tệp 20 MB, cắt 1/3/10 giây sau tự lưu}. Tiêu chí: tài
   liệu là bản cũ hoặc bản mới; `registrymodifications.xcu` đọc được; lần mở sau đề nghị khôi phục.
4. Kill giữa lúc lưu tệp là liên kết mềm, làm chậm bằng `strace --inject=write:delay_enter`.
5. Chưa thử, cần thêm: ổ mạng (SMB/NFS gắn qua kernel và qua gvfs), ổ đầy, rút USB khi đang lưu, phiên đăng xuất
   (lưu phiên), Wayland.

### Windows trên HST4 (chưa chạy)

1. Xác nhận đường dẫn `%APPDATA%\hstoffice\4\user\backup`, `registrymodifications.xcu`, `hst-versions`.
2. `taskkill /F` trước và sau lần tự lưu đầu; giữa lúc lưu .docx/.xlsx 20 MB; giữa lần tự lưu; ngay sau lần tự lưu
   (3.1); với 5 tài liệu trong nhiều thẻ và cửa sổ.
3. Process Monitor khi Lưu, khi tự lưu và khi ghi cấu hình: tìm thứ tự `WriteFile` → `FlushFileBuffers` →
   `ReplaceFile`. Theo mã, tài liệu flush **sau** khi thay tệp và `registrymodifications.xcu` không flush.
4. Mất điện thật: tắt cứng một máy ảo Windows 1, 3, 10 giây sau lần tự lưu và ngay sau lệnh Lưu. Xem
   `registrymodifications.xcu` có 0 byte hoặc toàn byte 0 không, tài liệu có nguyên vẹn không, có hỏi khôi phục không.
5. Lưu khẩn cấp: gây lỗi truy cập bộ nhớ có chủ đích, xem có bản khôi phục mới và có khởi động lại không.
6. Vị trí lưu: USB FAT32/exFAT (rút khi đang lưu), ổ mạng SMB (ngắt mạng khi đang lưu), thư mục đồng bộ đám mây (tệp
   đang bị trình đồng bộ giữ: `ReplaceFileW` thất bại thì rơi vào nhánh nào; tệp `lu*.tmp` và `.~lock` có bị tải lên).
7. Tắt máy, đăng xuất, ngủ đông, Windows Update khởi động lại khi còn tài liệu chưa lưu.
8. Phần mềm diệt virus giữ tệp trong `backup`; tên tệp và thư mục tiếng Việt có dấu; đường dẫn dài hơn 260 ký tự.
9. Xóa nội dung `registrymodifications.xcu` rồi mở ứng dụng (đối chiếu 3.15).

## 7. Câu hỏi cần chủ dự án quyết định

1. **Mức ưu tiên của lưu khẩn cấp (3.4):** tôi xếp P1 vì tự lưu 3 phút vẫn là lưới đỡ. Nếu muốn 1.0.2 không có câu
   "sẽ được lưu ngay" mà không lưu, cần nâng lên P0 và chặn phát hành.
2. **Bản khôi phục đầu tiên sau 30 giây** cho tài liệu chưa có bản nào (4.4): đồng ý con số này không?
3. **"Tài liệu chưa lưu" khi đóng không lưu:** có làm không, giữ bao lâu (đề xuất 7 ngày, 500 MB)? Việc này giữ lại nội
   dung người dùng đã chọn bỏ, cần ghi vào chính sách riêng tư.
4. **Tắt mặc định "Luôn tạo bản sao lưu" (.bak)** vì đã có Phiên bản trước (3.12)?
5. **Tài liệu lớn 10 phút:** giữ nguyên quyết định ngày 13/11, hay rút xuống 5 phút cho đến khi lưu khẩn cấp chạy được?
6. **Tệp chỉ mục khôi phục riêng (4.1 bước 4):** làm ngay trong 1.0.2, hay chỉ làm bước 1 đến 3 trước?
7. **macOS (4.5):** chưa có máy để kiểm; có hoãn sang bản sau không?

## Technical appendix (English)

**Test setup.** Build extracted to a scratch dir, private profiles, Xvfb :193, gtk3, `LANG=vi_VN.UTF-8` from a
privately compiled locale (with the host's `C.UTF-8` the native dialogs show English `.ui` strings — a test artifact,
not a product bug). Deviations: `TimeIntervall` and `HstLargeDocumentTimeIntervall` set to 1 minute; edits made through
UNO (`insertString`, cell `String`), not the keyboard; no window manager; crashes injected with external signals.
Fixtures: 18.8 MB .docx (embedded noise PNG), 21.5 MB .xlsx (400k random strings).

**Syscall evidence (strace, Linux).**
- Save: `openat(docs/lu<pid>….tmp, O_CREAT|O_EXCL)` … `rename(lu….tmp, lon.docx)` → `openat(lon.docx)` → `fsync`. No
  fsync before the rename, none on the directory. Code: `SfxMedium::TransactedTransferForFS_Impl` and `Transfer_Impl`
  (`sfx2/source/doc/docfile.cxx:2243-2573`); temp next to the file via `GetLogicBase`
  (`TempFileNextToLocalFile=true`).
- Config: `rename(user/<random>, user/registrymodifications.xcu)`, no fsync
  (`configmgr/source/writemodfile.cxx:105-122`, 1 s delay at `components.cxx:203`).
- `.bak`: `openat(backup/lon.docx.bak, O_WRONLY|O_CREAT)`, plain copy (`DoBackup_Impl`, `docfile.cxx:2824`).
- Tabs layout: `openat(backup/hst-document-tabs.txt, O_RDWR|O_CREAT|O_TRUNC)`.
- Version store: `fsync` then `rename` for the staged copy and `index.json`.
- Symlink target: `ftruncate(link.docx, 0)` twice, copy, `unlink(tmp)`, `fsync`.
- Windows by code only: `osl_replaceFile` → `ReplaceFileW(…, REPLACEFILE_WRITE_THROUGH|…)` with fallback to
  `osl_moveFile` (`sal/osl/w32/file.cxx:1066`); `osl_syncFile` → `FlushFileBuffers` (`:665`).

**Power-loss runs** (600 MB loop image, dm-flakey switched to `drop_writes` with `suspend --noflush`, kill -9, unmount,
remount):

| FS | Cut point | Document | Recovery backup | registrymodifications.xcu |
|---|---|---|---|---|
| ext4 | 3 s after first autosave | n/a | intact, marker present | old version, 0 RecoveryList entries; restart showed no recovery dialog |
| XFS | 3 s after first autosave | n/a | intact, marker present | 0 bytes |
| XFS | 0 s after Save returned | new content, zip ok | `b.docx.bak` 0 bytes | 0 bytes |
| XFS | right after rename of 18.8 MB save | old content, zip ok | n/a | 0 bytes |
| FAT | right after rename of 18.8 MB save | old content, zip ok | n/a | readable |

One run per cell; ext4 Save-then-cut and NTFS were not run.

**Emergency save.** `kill -SEGV`: Python `faulthandler` (HST diagnostics) handles the signal first, re-raises, the sal
handler enters `Desktop::Exception`; then a kernel SIGSEGV kills the process. gdb backtrace saved as
`evidence/s8d-gdb.txt`. Five runs: three with an HST start-up prompt open (in two of them the emergency dialog stayed
up until OK was clicked, then the process died), two without a prompt (died before any dialog was visible; one of
these is the gdb run). No backup was written in any run.
System LibreOffice 24.2.7.2 under the same Xvfb wrote `untitled_0.odt` and restarted.

**Not verified.** Windows and macOS behaviour; NTFS power loss; network and synced folders; whether 3.4 comes from an
HST patch or from 26.8 core; `SessionSave` on logout.

**Side effects of this audit outside the scratch area.** Four entries for test documents were added to
`/root/.local/share/recently-used.xbel` by GTK before I redirected `XDG_DATA_HOME`; I left the file untouched. The
kernel module `dm-flakey` was loaded for the power-loss runs and unloaded afterwards. No repository branch was modified, no CI dispatched.

**Cleanup.** All office, Xvfb, strace and gdb processes I started are stopped; loop device and mapper device removed;
the extraction and work directories deleted. Kept: `/data/hst-agents/recovery-audit/scripts/` (harness) and
`/data/hst-agents/recovery-audit/evidence/` (26 screenshots, strace and gdb logs, 1.3 MB).
