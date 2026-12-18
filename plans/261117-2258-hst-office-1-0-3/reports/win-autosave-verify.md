# Kiểm lại Tự động lưu .docx và Alt+\ trên Windows (HST Office 1.0.3)

Ngày 21/11/2026, giờ Asia/Saigon. Gói thử: `HSTOffice_1.0.3_Win_x86-64_en-US_vi.msi` (q261121-174033-3b16, SHA 864eb920, sha256 c2fec310…af72). Máy thử: HST3, tài khoản kiemtra, cài đè lên 1.0.2.10000. Xong việc đã trả về 1.0.2 (xem mục 6).

## 1. Kết luận

- **Tự động lưu .docx trên Windows CHẠY ĐÚNG.** Tệp .docx mới trên ổ C: được ghi đè khoảng 30 giây sau lần sửa đầu tiên (đã đo 3 lần). Lần sửa sau một lượt đã lưu thì chờ đủ 3 phút, đúng thiết kế.
- **Nguyên nhân hai lần đo trên HST5 không đạt nằm ở bộ thử, không phải ở sản phẩm.** Hai script `r2_hst5_session.py` và `r2_hst5_keys.py` khởi động soffice với `--norestore`. Cờ này tắt hẳn AutoRecovery của cả phiên, nên không có lượt tự lưu nào. Trong khi đó `getArgs2` vẫn trả `HstUserAutoSave=True` và nút vẫn hiện "Bật". Đối chứng cùng máy, cùng lúc: có `--norestore` thì không lưu; bỏ `--norestore` thì lưu sau 31 giây.
- **"Mẹo của ngày" đang mở KHÔNG chặn tự lưu.** Hộp này không phải hộp modal theo nghĩa của VCL: `IsInModalMode()` trả false. Với hộp đang mở, tệp vẫn được ghi sau 30 giây. Người dùng thật không bị ảnh hưởng gì.
- **Alt+\ CHẠY.** Trên `tex-latex-sample.docx`, với cửa sổ HST Writer đã xác nhận đang nổi: 0 → 7 công thức, số ký tự `$` từ 16 về 0. Ctrl+Z trả lại văn bản gốc. Dispatch `org.hst.office.vi:TexToggle` qua UNO cũng ra 7 công thức. Lần đo trên HST5 thất bại vì phím không vào đúng cửa sổ.
- **Đề xuất: PHÁT HÀNH ĐƯỢC, không cần sửa mã.** Chỉ cần sửa bộ thử: bỏ `--norestore` khi đo Tự động lưu (bộ thử Linux `hst_gui.py` đã có tuỳ chọn `restore=True` cho việc này).

## 2. Nguyên nhân gốc lần 1 (sau 215 giây sha không đổi)

Chuỗi bằng chứng:

1. Lệnh khởi động trong `round2/win/r2_hst5_session.py` (khối "khởi động") và trong `r2_hst5_keys.py:75` là `[EXE, "--writer", "--norestore", "--accept=..."]`.
2. Với `--norestore`, `desktop/source/app/app.cxx:2061` đặt `bAllowRecoveryAndSessionManagement=false`. Sau đó dòng 2075-2086 gửi `vnd.sun.star.autorecovery:/disableRecovery`.
3. `framework/source/services/autorecovery.cxx:1386-1393` đặt `Job::DisableAutorecovery`, rồi gọi `implts_stopTimer()` và `implts_stopListening()`. Từ đó `implts_timerExpired` (dòng 2382) bỏ qua mọi lượt.
4. Bản vá `hst-user-autosave-filter.patch` có hàm `eligibility()` (trong `sfx2/source/doc/hstuserautosave.cxx`, khoảng dòng 110-135) và `AddArgs` (dòng 251-256). Hai hàm này chỉ đọc cấu hình `Recovery/AutoSave/Enabled`, không biết phiên đã tắt khôi phục. Vì vậy `getArgs2` vẫn báo True và nút vẫn "Bật".

Số dòng ở bước 2 và 3 lấy theo cây `/home/office/upstream/libreoffice`. Dòng của bản vá tính trong tệp mới do patch tạo ra.

Kết quả đo trên HST3, chạy song song trong 4 tiến trình office riêng (hồ sơ riêng, cổng riêng), sửa qua UNO, không gửi phím:

| Kịch bản | Sửa lúc | getArgs2 HstUserAutoSave | Tệp được ghi |
|---|---|---|---|
| Không hộp nào mở, không `--norestore` | 20:07:16 | True | 20:07:47 (31 giây), sha 3e81bf04 → feace1c6, isModified=False |
| Như trên, ShowTipOfTheDay=true nhưng Mẹo không tự hiện | 20:09:16 | True | khoảng 20:09:47 (31 giây), sha d61350f1 → e81b24bc |
| **Đối chứng có `--norestore`** | 20:07:16 | **True** | **Không ghi** sau 150 giây trở lên. isModified=True, sha c989aa6f giữ nguyên. Nút vẫn "Bật" (ảnh `run1-out/stalelock/end-1.png`) |
| "Mẹo của ngày: 1/20" mở suốt 2 phút | 20:18:14 | True | 20:18:44 (30 giây), sha 554db3c0 → 1e6d4032 |
| (tiếp) đóng Mẹo, không sửa thêm | | True | Không ghi lại; tài liệu đã sạch, đúng |
| (tiếp) sửa lần hai lúc 20:21:34 | | True | 20:24:44 (khoảng 3 phút 10 giây), sha → 4b6fd13b. Đúng thiết kế: sau một lần lưu tại chỗ, lần sau chờ đủ chu kỳ 3 phút |

## 3. Giả thuyết đã kiểm

- **(a) "Mẹo của ngày" là hộp modal, nên lượt tự lưu bị bỏ qua: LOẠI.**
  - Kiểm thực tế: hộp "Mẹo của ngày: 1/20" mở (ảnh `out/tip/open-0.png`, `open-1.png`), tệp vẫn ghi sau 30 giây, `getArgs2` vẫn True.
  - Kiểm qua mã: `cui/uiconfig/ui/tipofthedaydialog.ui` không có thuộc tính `modal`, nên `vcl/source/window/builder.cxx:1203-1204` đặt kiểu `MODELESSDIALOG`. Hộp được mở bằng `StartExecuteAsync` (`sfx2/source/appl/appserv.cxx:871-876`), không tăng `mnModalMode`. Vì vậy `Application::IsInModalMode()` (điều kiện ở `hstuserautosave.cxx:255-256`) trả false.
  - Quy tắc "bỏ qua khi có hộp modal" vẫn đúng với các hộp modal thật như Định dạng đoạn hoặc Tuỳ chọn. Khi đó một lượt bị bỏ qua và bản khôi phục được ghi thay thế. Hệ quả: lần ghi tại chỗ tiếp theo đến khoảng 3 phút sau lần sửa kế tiếp. Không mất dữ liệu, chỉ trễ.
- **(b) Tệp khoá cũ làm tài liệu mở ở chế độ chỉ đọc: ĐÚNG CƠ CHẾ, NHƯNG LÀ THIẾT KẾ ĐÚNG.**
  - Khi có `.~lock.<tên>#` cũ, mở tệp sẽ hiện hộp modal "Tài liệu đang được dùng" (ảnh `run1-out/stalelock/lock-dialog-3.png`).
  - Chọn "Mở chỉ đọc" thì cửa sổ thành "auto-stalelock.docx (chỉ đọc)", `getArgs2`=False, và sau 90 giây không ghi. Đây là trạng thái ReadOnly (`hstuserautosave.cxx:120`), nút mờ kèm lý do "Tệp chỉ đọc", giống kết quả mục A trên Linux.
  - Chọn "Mở" thì tài liệu sửa được và tự lưu bình thường.
  - Với lần 2 trên HST5: "Tắt" là cách đọc `getArgs2=False`, không phải ảnh nút. Nút đọc trạng thái slot `.uno:HstAutoSave` và không xét hộp modal. `getArgs2` trả False khi có hộp modal hoặc tài liệu chỉ đọc. Ảnh lần 2 (`round2/hst5/shots-keys/sheets-edit-start-3.png`) có một cửa sổ nhỏ tên "HST Office", khoảng 560x156, bị che. Nhiều khả năng đó là một hộp modal. Dù sao, phiên đó cũng chạy `--norestore` nên không thể tự lưu.
- **(c) Lỗi thật chỉ có trên Windows: LOẠI.** Trên Windows, tự lưu chạy khi phiên có AutoRecovery.

## 4. Alt+\ (HST3)

Kết quả: CHẠY.

- Trước khi gửi phím, cửa sổ nổi là `explorer.exe`/"Program Manager". Không có cửa sổ của người khác.
- Sau khi kích hoạt, cửa sổ nổi là `soffice.bin`, "tex-latex-sample.docx — HST Writer", đúng hwnd của bộ thử. Bàn phím đang dùng: vi-VN (0x042A).
- Phím gửi: Alt + VK_OEM_5. Số đối tượng 0 → 7, số `$` 16 → 0.
- Ctrl+Z: về 0 đối tượng, 16 `$`.
- Dispatch `org.hst.office.vi:TexToggle` qua UNO: 0 → 7.
- Log: `out/texkey/log.json`.

## 5. Bằng chứng và script

Thư mục `/data/hst-agents/smoke-103/win-verify/`:

- `ps/wv_autosave.py`: kịch bản clean / tip / stalelock / norestore. Mỗi kịch bản có hồ sơ và cổng riêng, sửa qua UNO, đo sha256 và mtime mỗi 30 giây.
- `ps/wv_texkey.py`: kiểm Alt+\ và dispatch qua UNO.
- `ps/run_all.py`, `ps/run_tip.cmd`: chạy các kịch bản.
- `ps/lock-backup.ps1`, `ps/install-103.ps1`, `ps/restore-102.ps1`, `ps/cleanup.ps1`, `ps/kill-ours.ps1`, `ps/relock.ps1`: khoá console, sao lưu, cài đặt, khôi phục và dọn dẹp.
- Log:
  - `out/tip/log.json` (Mẹo mở) và `out/texkey/log.json`;
  - `tip-run1.txt` (lần chạy song song, không có hộp mở).
  - Log lượt đầu của clean, norestore và stalelock bị ghi rỗng ở bước cuối: lỗi serialize của bộ thử khi office đã tắt. Các mục đo của chúng chỉ còn trong bản trích ở mục 2.
- Ảnh:
  - `out/tip/open-0.png` (Mẹo mở, nút "Bật"), `out/tip/open-1.png` (hộp Mẹo), `out/tip/end-0.png`;
  - `run1-out/stalelock/lock-dialog-3.png` (hộp "Tài liệu đang được dùng");
  - `run1-out/*/end-*.png` (bộ chụp cũ chồng các cửa sổ phóng to lên nhau, nên ảnh nào cũng là cửa sổ norestore với nút "Bật").

## 6. Trạng thái máy

- HST3: khoá console lấy lúc 19:57:54. Hết lượt 20 phút thì trả khoá và lấy lại lúc 20:17:17.
- Hồ sơ `AppData\Roaming\HSTOffice` đã sao lưu (992 tệp). Không có `Local\HSTOffice`.
- Đã gỡ 1.0.3 và cài lại 1.0.2 từ MSI cache (`C:\Windows\Installer\595772d.msi`), khôi phục hồ sơ, so hash thư mục cài đặt với bản trước khi cài (kết quả ở mục 7).
- Chỉ dừng các tiến trình có dòng lệnh chứa `win-verify`.
- Không dùng HST1, HST4. Không dùng HST5 (main cho phép dùng lúc 20:10, nhưng tôi ưu tiên hai kết luận chính).

## 7. Khôi phục

Xong lúc 20:29:
- Gỡ 1.0.3 ({46269515…}): EXIT=0.
- Cài lại 1.0.2: EXIT=0. Registry ghi "HST Office 1.0.2 | 1.0.2.10000 | {FDC1375E…}".
- Hồ sơ đã khôi phục: 992 tệp.
- So hash thư mục cài đặt: trước 5667 tệp, sau 5667 tệp, khác 0.
- soffice.exe: 1.0.2.

Dọn dẹp:
- Đã xoá `D:\hst-test\win-verify` và `C:\hst-test\win-verify`, cùng các script của lần kiểm này trong `C:\hst-test\ps`.
- Không còn tác vụ hst-test-ui nào. Khoá console đã trả, hiện FREE.
- Log MSI: `/data/hst-agents/smoke-103/win-verify/logs/`.

## Câu hỏi còn mở

- Cửa sổ "HST Office" khoảng 560x156 trong ảnh lần 2 trên HST5 là hộp nào? Không ảnh hưởng kết luận vì phiên đó chạy `--norestore`.
- Chưa chụp trên HST5 các trường hợp giao diện tối, 125 %, tương phản cao, "Bật macro" trên .xlsm, Sheets đang sửa ô.
