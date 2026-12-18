# Phân loại báo lỗi HST Office chưa xong (17/11/2026)

Nguồn: CSDL `system.hasontech.vn`, truy cập qua SSH như trong `scripts/deploy.sh`, `psql` với
`default_transaction_read_only=on` trong `BEGIN TRANSACTION READ ONLY … ROLLBACK`. Em chỉ chọn cột kỹ thuật, mô tả,
log và crash. Em không chọn `contact_email`, không đổi trạng thái, không trả lời người dùng. Tổ tiên của tag
`v1.0.2` (`9aa9a2fd`) được kiểm bằng `git merge-base --is-ancestor` trong `/home/wt-docx-inline-pos`.

Trạng thái trong CSDL: chỉ #1 là `resolved`; #2, #3 là `in_progress`; #4–#27 đều `new`, kể cả #5–#18 đã phân loại ở
các báo cáo trước. Phạm vi lần này: #2, #3, #4 và #19–#27.

Lớp: **a** = nguyên nhân đã sửa bằng commit tổ tiên của v1.0.2; **b** = lỗi thật còn trong 1.0.2; **c** = môi trường,
trùng hoặc không đủ thông tin.

## Bảng phân loại

| Mã | Nhận (giờ VN) | Bản / HĐH | Triệu chứng | Lớp | Bằng chứng | Hướng sửa (b) · công |
|---|---|---|---|---|---|---|
| HSTO-000002 | 08/11 19:35 | beta.5 / Linux Mint 22.3 | "mở hai tab word, chỉnh lề" → crash, không log, không stack | c | Không tái hiện với beta.5 lẫn mã mới (`debugger-261110-1510-linux-tabs-margin-crash.md`); báo cáo rỗng là do chưa có chẩn đoán, đã thêm ở `899b837` | – |
| HSTO-000003 | 10/11 13:01 | beta.5 / Win 11 26300, en-US | Không chuyển được giao diện sang tiếng Việt | a | MSI bỏ gói vi trên Windows tiếng Anh; sửa ở `76a0844` (tiếng Việt mặc định, luôn cài vi + en-US) | – |
| HSTO-000004 | 12/11 17:58 | 1.0.1 / Win 11 22631 | "mở file 20mb": 11/11 nhiều phiên "not closed" sau 1–2 phút, 12/11 thêm phiên 23 phút và 13 phút | a | Mở tệp lớn: `e0810329` (gộp `fix/large-file-open`: công thức xlsx lưu sẵn, bỏ abort 10 phút, chỉ mục định dạng, dàn trang .txt) + chẩn đoán treo `02ac37f9`. Loại tệp chưa rõ; phần "nhanh hơn nữa" đã có trong mục tính năng 1.0.3 | – |
| HSTO-000019 | 16/11 10:17 | 1.0.1 / Win 11 26100 | Phiên mở 15/11 14:42 không đóng, phát hiện 16/11 10:17 (~19,5 giờ), 0 tài liệu, không chữ ký | a | Tắt máy khi office còn mở: `99c644c3` (không hỏi crash khi hệ thống kết thúc phiên), `b63dd6c5`, `4f97fa53`, `c2a51f31`; chẩn đoán `e6686dd9`. Cùng máy với #23 (log trùng đầu) | – |
| HSTO-000020 | 16/11 15:17 | 1.0.1 / Win 10 19045 | Phiên 14:58 không đóng, phát hiện 15:17 (19 phút), 0 tài liệu, không chữ ký | c | Không đủ dữ liệu: 1.0.1 không có heartbeat/khởi động hệ thống. Không phải lần đầu (không OpenCL), không qua đêm | – |
| HSTO-000021 | 16/11 19:24 | 1.0.1 / Win 11 26300, 125 % | Phiên 16:54 không đóng (2 giờ 22), lần mở 19:16 ghi HĐH 26100 (WMI/`ver` hỏng, máy bận), phiên đó cũng không đóng sau 7,5 phút | c | Không đủ dữ liệu; Crashed=false nên không phải crash do office tự bắt. Cùng máy với #26 | – |
| HSTO-000022 | 17/11 08:23 | 1.0.1 arm64 / macOS 27.2.1 | Phiên 08:16 không đóng sau 7 phút, ngay sau khi macOS cập nhật 27.0.1 → 27.2.1; 0 tài liệu | c | Không đủ dữ liệu: không chữ ký, Crashed=false. Ngày 17/11 có 2 lượt tải 1.0.1→1.0.2 macOS arm64, 1 máy cập nhật thành công, chưa nối được với báo cáo | – |
| HSTO-000023 | 17/11 08:57 | 1.0.1 / Win 11 26100 | Phiên 16/11 15:20 không đóng, phát hiện 17/11 08:57 (~17,5 giờ) | a | Như #19 (cùng máy, cùng kiểu qua đêm) | – |
| HSTO-000024 | 17/11 09:16 | 1.0.1 / Win 11 26200 | Phiên 16/11 16:42 không đóng, phát hiện 17/11 09:16 (~16,5 giờ) | a | Như #19: `99c644c3`, `b63dd6c5`, `4f97fa53` | – |
| HSTO-000025 | 17/11 10:09 | **1.0.2** / Win 11 22631 | Slides crash 70–90 s sau khi mở, 2 tài liệu Slides; AV c0000005 trong `MFPlay.DLL`+0x2d7bd, gọi từ vòng thông điệp (USER32 → vclplug_win → sdlo). Mô tả: "Đóng rồi mở lại" | **b** | Chữ ký 1.0.2. `MFPlay` chỉ dùng ở `avmedia/source/win/player.cxx`: `InitializeWindow` gọi `SafeRelease(&g_pPlayer)` không `Shutdown()`; `Player` có cả đếm tham chiếu UNO lẫn COM (`m_cRef`) nên MFPlay có thể gọi callback vào `Player` đã hủy. Giả thuyết, chưa tái hiện | avmedia win `player.cxx`: `Shutdown()` trước mọi `Release`, giữ `Player` sống tới khi MFPlay ngừng gửi sự kiện; tái hiện trên HST4 với pptx có video/âm thanh, đóng/mở nhanh · 1–2 ngày |
| HSTO-000026 | 17/11 15:14 | 1.0.1 / Win 11 26300, 125 % | Slides: hai phiên liên tiếp không đóng (5 phút và 46 s), 1 tài liệu Slides, **Crashed=true** (office tự bắt crash, chạy lưu khẩn cấp), không chữ ký | chưa xếp được (nghiêng b) | Crash thật của office, nhưng 1.0.1 không lấy được chữ ký (sửa ghi chữ ký ở `bb35d1bc`). Có thể cùng nguyên nhân #25 (Slides, Windows), chưa chứng minh. Cùng máy với #21 | Theo dõi qua dòng backlog #13 |
| HSTO-000027 | 17/11 15:36 | **1.0.2** / Linux Mint 22.3, gtk3 | Writer SIGSEGV trong `g_type_check_instance_cast` ← `libvclplug_gtk3lo.so`+0xdfae2 ← nguồn timeout của glib; lúc đó 1 tài liệu đang tải, đã sửa | **b** | Disassemble `libvclplug_gtk3lo.so` của deb 1.0.2 (job `q261116-120637-0700`, BuildID `225a813c…`): +0xdfae2 nằm trong hàm lấy SolarMutex, `GTK_DIALOG(this+0x68)`, `gtk_dialog_response(-6)`, `gtk_widget_set_visible(false)`, trả FALSE = `RunDialog::canceldialog` → `cancel()` (`vcl/unx/gtk3/fpicker/SalGtkPicker.cxx`). Nguồn `g_timeout_add_full(…canceldialog, this)` được đặt bởi `windowOpened`/`queryTermination` khi hộp chọn tệp GTK đang mở; tới lúc chạy thì `mpDialog` đã bị hủy | `SalGtkPicker.cxx` `RunDialog`: gỡ nguồn `canceldialog` ngay sau `gtk_dialog_run` (`g_source_remove_by_user_data`), kiểm `mpDialog` còn sống; kiểm xem cửa sổ HST (banner, thông báo cập nhật, hộp chào) mở ra lúc hộp chọn tệp đang mở có làm hộp đó tự hủy không · 0,5–1 ngày |

## Ghi chú

- #19/#23/#24: kết luận "tắt máy khi office còn mở" dựa trên khoảng trống qua đêm, 0 tài liệu, không chữ ký. Nếu
  thực ra là hết pin trong lúc ngủ thì 1.0.2 vẫn hỏi crash (`e6686dd9` chỉ thêm dòng chẩn đoán), nhưng đó là môi
  trường (c). Cả hai trường hợp đều không còn việc sửa.
- #20/#21/#22: 1.0.2 có heartbeat, thời điểm khởi động hệ thống, chữ ký Windows khi office tự thoát (`bb35d1bc`) nên
  lần sau sẽ phân biệt được treo, bị tắt hay crash.
- Số lượt tải 1.0.1→1.0.2 Windows: 19 (16/11) + 22 (17/11), nhưng chỉ 6 máy báo cập nhật thành công. Điều này khớp
  backlog #5 (DETACHED_PROCESS ở 1.0.1), không thêm dòng mới.
- #27 là Linux Mint 22.3 giống #2 (kernel 7.0.0-42 so với 7.0.0-43), có thể cùng người dùng. Chưa có gì nối hai lỗi.
- Không tạo dòng backlog cho #26: gắn vào dòng #13 (crash MFPlay của #25) để kiểm lại khi có chữ ký 1.0.2.

## Dòng backlog đã thêm (`/home/office/plans/261116-1554-backlog-1-0-3/plan.md`)

- #13: Slides Windows crash trong MFPlay (HSTO-000025; liên quan HSTO-000026).
- #14: Writer Linux gtk3 crash `RunDialog::canceldialog` của hộp chọn tệp (HSTO-000027).

## Câu hỏi còn mở

1. #26 cần chữ ký: nếu máy đó cập nhật lên 1.0.2 và crash lại, báo cáo mới sẽ cho biết có phải MFPlay không.
2. #25 và #27 chưa tái hiện. #27 cần biết người dùng đang làm gì (mở/chèn tệp?) lúc crash; ký hiệu đầy đủ cần
   `libvclplug_gtk3lo.so` chưa strip trên VM103 (lệnh SSH tới VM103 bị hệ thống quyền chặn, em không thử lại).
3. #5–#18 vẫn ở trạng thái `new` trong CSDL dù đã phân loại trước đó; coordinator có muốn đưa chúng vào danh sách nhờ
   chủ hệ thống đánh dấu xong không?
