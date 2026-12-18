# Phiên bản trước + AutoRecovery 3 phút (1.0.2): báo cáo triển khai

Branch `feat/previous-versions` (worktree `/home/wt-prev-versions`), đã push lên origin, chưa merge. 5 commit:

| Commit | Nội dung |
|---|---|
| `6e2d274` feat(extension): AutoRecovery 3 phút | `RecoveryDefaults.xcu` (TimeIntervall=3, UserAutoSaveEnabled=false) + manifest |
| `44033d6` feat(extension): Phiên bản trước | kho, chép, job, hộp thoại, khôi phục, tùy chọn, cấu hình/khóa, menu, test |
| `b46f69d` feat(help): Khôi phục tài liệu | `help/khoi-phuc-tai-lieu.html`, sidebar + mục lục + prev/next của mọi trang |
| `6f9eb4f` docs | `docs/PREVIOUS_VERSIONS.md` (mới), PRIVACY, UPDATE_ADMIN, EXTENSION_CONTRACT, README |
| `28094e7` build(patches) | bản vá lõi cho nút ở bảng Tệp tin, để ở `plans/261112-1159-previous-versions/` (chưa vào series) |

## Thay đổi

Python mới (`extensions/hst-vietnamese-tools/python/hst_office/`, mỗi tệp ≤198 dòng theo check-extensions):
- `version_files.py`: định danh tệp (NFC + normcase trên Windows, sha1), chép có băm và hủy được, ghi nguyên tử, khóa kho `store.lock` (flock/msvcrt, chờ tối đa 5 s → `StoreBusy`).
- `version_index.py`: `index.json`; tự dựng lại khi hỏng/mất; bản cất không có trong index được thêm lại (không bao giờ xóa dữ liệu).
- `version_store.py`: stage/add/capture, bỏ trùng với bản mới nhất (sha256), 100 MB, 10 bản/30 ngày mỗi tệp, 2 GB cả kho (cũ nhất trước), dọn staging mồ côi, clear, usage.
- `version_capture.py`: thời điểm chép (xem mục dưới). `version_job.py`: Job trên `OnModifyChanged`/`OnSave`/`OnUnload`.
- `version_dialog.py` + `version_restore.py` + `version_texts.py`: hộp thoại, Mở xem (bản sao tạm chỉ đọc), Khôi phục (xác nhận trong hộp thoại; cất bản hiện tại → chép bản chọn vào cùng thư mục, kiểm sha256 → đóng tài liệu qua AsyncCallback sau khi lệnh trả về → `os.replace` thử lại 3 s → mở lại). Lỗi ở bước nào thì tệp giữ nguyên, có thông báo tiếng Việt.
- `version_config.py`: `/org.hasontech.hstoffice.PreviousVersions/Enabled` (schema mới `previousversions.xcs`, mặc định true); khóa: registry Windows (HKLM>HKCU, tự đọc bằng `winreg`) > hồ sơ macOS `PreviousVersions` > finalized (extension chính sách dùng chung / HKCU) > người dùng.
- `version_options.py` + `dialogs/PreviousVersions.xdl`: Tùy chọn ▸ HST Office ▸ Phiên bản trước (ô bật/tắt, dung lượng kho, nút xóa có xác nhận ngay trên trang).
- `managed_preferences.py`: tách bộ đọc managed preferences macOS khỏi `update_config.py` để dùng chung (hành vi update không đổi, test cũ vẫn qua).

Đăng ký: component (2 service), `Jobs.xcu`, `OptionsDialog.xcu`, `Addons.xcu` (`OfficeMenuBarMerging` sau `.uno:VersionDialog` trong menu Tệp tin cổ điển của Writer/Sheets/Slides), `FeatureSearch.xcu`, locales `menu.previousVersions`, lệnh qua `actions.COMMANDS` (dispatch đã kiểm tra có tài liệu). `dialogs.Dialog.listbox` thêm `dropdown=False`.

## Quyết định thời điểm chép (bằng chứng)

- Nguồn lõi: `SfxBaseModel::storeSelf` gọi `NotifyEvent(SaveDoc)` đồng bộ rồi mới `Save_Impl` (`sfx2/source/doc/sfxbasemodel.cxx:1694,1724`); `SfxApplication::NotifyEvent` mặc định `bSynchron=true` (`appcfg.cxx:332`); `SfxGlobalEvents_Impl::implts_notifyJobExecution` → `JobExecutor::notifyEvent` chạy job đồng bộ. Vậy job tại `OnSave` chạy trên luồng UI, trước khi ghi.
- Lưu tệp cục bộ dùng `osl::File::replace` (đổi tên) khi được (`docfile.cxx:2311`), nếu không thì ghi đè tại chỗ sau backup. Chép song song ở luồng nền khi office đang ghi là sai: Windows từ chối replace nếu có handle không `FILE_SHARE_DELETE`; ghi tại chỗ cho bản chép trộn.
- Giải pháp: chép nền khi tài liệu chuyển sang "đã sửa" (`OnModifyChanged`, lúc đó tệp trên đĩa đúng là tệp sẽ bị ghi đè); tại `OnSave` chỉ so size+mtime_ns rồi rename vào kho. Không có bản dùng được (lưu không sửa, tệp bị chương trình khác đổi, bản chép chưa xong) thì chờ/tự chép tối đa 3 s, quá thì bỏ bản đó, ghi log, việc lưu tiếp tục. Không cần chép đồng bộ không giới hạn.
- Đo (`version_store`, SSD, bộ đệm ấm, trung vị 3 lần): chép nền 1/10/100 MB = 0,009/0,10/0,91 s; `OnSave` khi đã có bản chép 0,002–0,003 s; `OnSave` tự chép 0,012/0,10/0,92 s. Dọn giới hạn 2 GB đọc mọi index (0,19 s với 1 000 tệp) nên chuyển sang luồng nền sau mỗi lần cất; lúc lưu chỉ dọn thư mục của tệp đó (0,002 s với 1 000 tệp).
- Smoke đầu-cuối trên LibreOffice 24.2 hệ thống (headless, extension cài vào hồ sơ tạm): TimeIntervall đọc ra 3, UserAutoSaveEnabled false; Save As lần đầu không tạo bản; sửa → `store()` → bản 1 đúng nội dung trước khi ghi đè; sửa + `store()` ngay → bản 2 đúng; index giữ đường dẫn tiếng Việt; log không có lỗi. So thời gian `store()` bật/tắt tính năng: nằm trong nhiễu của máy đang bận (0,4–0,8 s cả hai).

## Kiểm tra

- `python3 -m unittest discover -s tests/unit`: 1267 test OK (10 skip, như trước). Mới: `test_version_store.py` (chép, metadata, trùng, missing/100 MB, Unicode NFC/NFD, cùng tên khác thư mục, 10 bản, 30 ngày, 2 GB, staging mồ côi, index hỏng 4 kiểu, bản mồ côi, 2 tiến trình đồng thời, khóa bận hết hạn), `test_version_capture.py` (chép nền rồi rename không chép lại ở OnSave, tự chép, tệp đổi sau staging, tệp mới/lớn, ổ treo → "timeout" < 2 s, lỗi thành trạng thái, OnUnload, job: sự kiện, tắt tính năng, không raise), `test_version_config.py` (thứ tự khóa, registry giả, hồ sơ macOS, load/save/khóa, trang tùy chọn, đăng ký, AutoRecovery, không tên sản phẩm khác), `test_version_restore.py` (cất bản hiện tại trước rồi thay, không cất được thì dừng, bản hỏng/mất, replace thất bại, tên bản xem, luồng đóng/thay/mở lại với mock).
- `scripts/check-workflows.py` ok; `scripts/check-doc-links.py` ok; `scripts/build-extensions.py --verify-reproducible` reproducible; `scripts/check-extensions.py` PASS.
- `tests/runtime/check-hst-options-pages.py` thêm kiểm trang Phiên bản trước (chưa chạy được ở đây: cần bản build HST + display).

## Bản vá lõi (chưa thêm vào series, theo yêu cầu)

Giao diện theo thẻ (mặc định) không có thanh menu, nên "Tệp tin ▸ Phiên bản trước" của Addons chỉ hiện khi bật thanh menu. Để có trong bảng Tệp tin: nút "Phiên bản trước" ở trang Thông tin, sau "Thiết lập USB Token" (`hstbackstage.ui`, `hstbackstagewindow.hxx/.cxx`; nhãn tiếng Việt cố định như nút USB Token, không có hunk .po). Tạo trên trạng thái 3 tệp sau toàn bộ series (dựng lại từ các patch, khớp byte với `/home/office/upstream/libreoffice`), dry-run áp sạch. Chưa build/compile.
- Chuyển `plans/261112-1159-previous-versions/hst-backstage-previous-versions.patch` → `patches/libreoffice/hst-backstage-previous-versions.patch`.
- Dòng cần thêm vào **cuối** `patches/libreoffice/series` (sau `hst-ribbon-banner-impressions.patch`): `hst-backstage-previous-versions.patch`
- Trước khi có bản vá này, help/README nói "Tệp tin → Thông tin → Phiên bản trước" chưa đúng ở giao diện theo thẻ; vẫn tìm được bằng Shift+Esc và menu cổ điển.

## Cần kiểm GUI (Windows HST4/HST5, macOS, Linux)

1. Nút trên trang Thông tin (sau khi áp bản vá): 4 nút một hàng có vừa bảng ~780 px không; mục menu cổ điển sau "Phiên bản".
2. Hộp thoại: bố cục, danh sách, trạng thái trống/chưa lưu/đã tắt, xác nhận trong hộp thoại, giờ máy.
3. Mở xem: cửa sổ chỉ đọc, tên `<tệp> (bản dd-mm-yyyy HH.MM.SS).<đuôi>`.
4. Khôi phục: `model.close(True)` đóng cả cửa sổ khi đang ở trong lệnh (đã đẩy sang AsyncCallback), tệp bị Windows khóa có nhả kịp trong 3 s không, mở lại đúng định dạng (.docx/.xlsx/.pptx/.odt), tài liệu cuối cùng (Start Center).
5. Windows: luồng nền đọc tệp đang mở trong office được không (chia sẻ đọc), và việc lưu (replace) không bị ảnh hưởng.
6. Ổ mạng/USB chậm: lưu ngay sau khi sửa không treo quá ~3 s; log ghi `timeout`.
7. Tùy chọn: trang mới, dung lượng, xóa có xác nhận, khóa bằng `.reg` HKLM và `.mobileconfig` (ô mờ, dòng "Bộ phận CNTT đã khóa…").
8. AutoRecovery: hộp thoại khôi phục sau khi kill tiến trình, giá trị 3 trong Tùy chọn ▸ Tải/Lưu ▸ Chung.

## Ghi chú, lệch so với gợi ý

- Không hook `OnSaveAs`: sự kiện không mang URL đích, nên "Lưu thành" đè lên một tệp khác không được bảo vệ (ghi rõ trong help và docs).
- Khóa quản trị: `.xcd` trong `share/registry` (và HKLM qua configmgr) không khóa được schema của extension vì lớp đó được đọc trước bundledext; vì vậy extension tự đọc registry Windows. Linux chỉ khóa được bằng extension chính sách cài chung (có mẫu `.xcu` trong docs). Không sửa `build-update-policy-oxt.py`/tệp mẫu tải sẵn.
- Khôi phục cất bản hiện tại bất kể kích thước (người dùng chủ động yêu cầu). Nút "Xóa toàn bộ" vẫn dùng được khi cài đặt bị khóa.
- Smoke: đã đổi quyền các thư mục cha của scratchpad sang 755 để user `hstbuild` chạy unopkg, rồi trả về 700. Office tạm do tôi khởi động đã tắt; không còn tiến trình nào.

## Câu hỏi còn mở

1. Thêm bản vá lõi vào series (dòng ở trên) trong 1.0.2, hay để menu cổ điển + Shift+Esc tạm thời? Nếu không thêm, cần sửa help/README bỏ "Thông tin".
2. Có cần thêm mẫu khóa Phiên bản trước vào bộ tệp mẫu tải sẵn (`help/files`, `build-update-policy-oxt.py`) không?
3. Có muốn bảo vệ cả "Lưu thành đè lên tệp khác" (cần hook ở lõi hoặc chặn hộp thoại Lưu thành)?

Status: DONE_WITH_CONCERNS
Summary: Phiên bản trước (kho, chép nền + OnSave, hộp thoại, khôi phục, tùy chọn, khóa quản trị, help, docs) và AutoRecovery 3 phút đã xong trên feat/previous-versions, mọi gate qua và smoke đầu-cuối trên LibreOffice 24.2 đạt. Còn chờ: quyết định thêm bản vá nút bảng Tệp tin vào series, và kiểm GUI trên Windows/macOS/Linux.
