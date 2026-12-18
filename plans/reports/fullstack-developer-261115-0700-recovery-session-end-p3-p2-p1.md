# Kết thúc phiên: lưu tài liệu và mở lại lặng lẽ (P3, P2, P1)

Ngày 15/11/2026, giờ Việt Nam. Nhánh `fix/recovery-session-end`, tip **8a8fbf17**, đã push, đã thêm vào train
(`train add --platform both`, trạng thái ready). Chưa gộp. Nền: `origin/rc/1.0.2-batch5` 189e2235 (có cd2b1e3e).
Báo cáo trước: `debugger-261114-1800-recovery-session-end.md`. Dữ liệu thô: `/data/hst-agents/recovery-session-end/`.

## Tóm tắt

- **P3, GNOME/Cinnamon `EndSession`:** office lưu phiên trước khi bỏ cờ "đã sửa" và trước khi trả lời. Hết mất dữ
  liệu không báo. Linux trước 3/8, sau 8/8.
- **P2, Windows:** khi không có gì chưa lưu, office trả lời `WM_QUERYENDSESSION` "yes" ngay rồi mới thoát. HST4 trước:
  không trả lời trong 5 giây. Sau: trả lời trong 0,01 giây, thoát 1,1 giây sau `WM_ENDSESSION`.
- **P1, job `doSessionEnd`:** chạy từ `WM_QUERYENDSESSION`, GNOME `EndSession` và Linux SIGTERM. Tài liệu cùng phần sửa
  mở lại lặng lẽ ở lần sau, vẫn đánh dấu "đã sửa", không hộp khôi phục, không hỏi báo lỗi. Kiểm đạt trên Linux và HST4.
- **Tệp gốc không bị đụng:** sha256 và mtime giữ nguyên trên cả hai nền tảng. Tài liệu chưa đặt tên không được ghi ra
  ngoài kho khôi phục (mục 4).

## 1. Các bản vá (nối cuối series, theo thứ tự)

| Patch | Nội dung |
|---|---|
| `hst-session-end-note.patch` | (đã có) ghi chú khi hệ điều hành kết thúc office |
| `hst-gnome-end-session-save.patch` (P3) | gtk3 `EndSession`/`Stop`: `doSessionSave` + `doSessionQuietQuit` trước khi trả lời và trước `clear_modify_and_terminate`. Chỉ frame đầu tiên xử lý; frame nhận tín hiệu trong lúc đang lưu chỉ trả lời. |
| `hst-session-end-answer-now.patch` (P2) | Windows: không có tài liệu chưa lưu thì `ReplyMessage(TRUE)` rồi mới thoát; có thì giữ câu hỏi lưu như cũ |
| `hst-session-end-store.patch` (P1) | Job AutoRecovery `doSessionEnd` = `doSessionRestart` bỏ phần khởi động lại. Gọi ở ba chỗ (mục 2). |

## 2. P1 ở từng nền tảng

- **Windows (`salframe.cxx`):** có tài liệu chưa lưu thì chạy `doSessionEnd`, kèm `ShutdownBlockReasonCreate` với lý do
  "Có tài liệu chưa được lưu". Lưu xong thì trả lời "yes" ngay và thoát thẳng qua ứng dụng, vì việc lưu đã dispose cửa
  sổ nhận tin nhắn. Tài liệu không lưu được (mật khẩu, không theo dõi) thì giữ câu hỏi lưu như cũ.
- **GNOME (`gtkframe.cxx`):** chạy `doSessionEnd` trước. Phần nào nó không lấy được thì dùng cách của P3.
- **Linux SIGTERM:** tệp mới `desktop/source/app/hstsessionend.cxx`, cài khi vòng lặp chính bắt đầu
  (`EnableAcceptors_Impl` trong `appinit.cxx`). Không cài cho office headless hay invisible.
  - Handler tín hiệu chỉ ghi 1 byte vào pipe. Luồng watcher đẩy việc lưu sang luồng chính, rồi office thoát bình thường.
  - Hạn chót 20 giây. Nếu không lưu được, bị veto hoặc quá hạn: thoát ngay như cũ, kèm ghi chú "Terminated: Signal 15".
  - SIGTERM lặp lại không đổi gì.
- **oosplash (`start.c`):** chuyển tiếp SIGTERM và SIGKILL soffice.bin sau 1 giây, làm cắt ngang việc lưu. Nay chờ 25
  giây; office headless vẫn thoát ngay.
- **Vì sao lệnh cài nằm ở `appinit.cxx`:** `hst-crash-handler-bounded-flush` (batch5) phải là patch cuối sửa `app.cxx`.

## 3. Kiểm trước/sau

Tài liệu đều là tài liệu tổng hợp. Không khởi động lại hay tắt máy thật.
- Windows: gửi `WM_QUERYENDSESSION` rồi `WM_ENDSESSION` như Windows làm, không gửi phím hay chuột.
- Linux: `org.gnome.SessionManager` giả trên D-Bus riêng, và SIGTERM gửi tới soffice.bin + oosplash.

| Ca | Trước | Sau |
|---|---|---|
| P3 GNOME, sửa trước và sau bản tự lưu (`check-session-end-gnome.py`) | 3/8: office thoát, mất cả hai phần sửa, không báo | 8/8 trên tip: SessionData, mở lại có A+B, còn "đã sửa" |
| P2 HST4, `.docx` mở từ đĩa, không sửa (`check-session-end-windows-answer.py`) | không trả lời trong 5 s | trả lời 0,01 s, thoát 1,1 s, không hỏi báo lỗi, không hộp khôi phục |
| P1 HST4, chưa lưu | câu hỏi lưu giữ đăng xuất; lần sau hộp khôi phục, mất phần sửa (5 FAIL) | 16/16: lưu 0,4-0,7 s rồi trả lời "yes", thoát 1,1 s, mở lại lặng lẽ có A+B |
| P1 Linux SIGTERM (`check-session-end-linux.py`) | hộp khôi phục, mất phần sửa sau bản tự lưu, không có SessionData | 15/15: office lưu và tự thoát (1,8-3,3 s), mở lại lặng lẽ |
| Dự phòng `--norestore` (Linux, HST4) | không hỏi báo lỗi | không đổi: thoát như cũ, không hỏi báo lỗi; HST4 9/9 |
| kill / taskkill | hỏi báo lỗi, hộp khôi phục | không đổi |

Lỗi tìm được và đã sửa trong lúc kiểm:
- GNOME: `EndSession` lồng nhau làm office không thoát.
- Windows: thiếu bước thoát sau khi lưu.
- Linux: hằng số sal sai (`osl_Signal_ActIgnore`).
- oosplash SIGKILL sau 1 giây.
- Hai lỗi của khung kiểm: `off.pid` dựa trên cửa sổ, và wrapper `su` giết office khi nhận SIGTERM.

## 4. Tệp gốc và tài liệu chưa đặt tên

Probe tổng hợp: một `.docx` mở từ đĩa và một tài liệu chưa đặt tên, sửa A, chờ bản tự lưu, sửa B, rồi kết thúc phiên.
Sau đó quét mọi tệp ghi sau thời điểm kết thúc có chứa dấu B.
- Thư mục quét trên Linux: thư mục làm việc, HOME của root và của hstbuild, `/tmp`.
- Thư mục quét trên HST4: thư mục làm việc, `Documents`, `Desktop`, `%TEMP%` của kiemtra.

| | Linux (SIGTERM) | HST4 (đăng xuất mô phỏng) |
|---|---|---|
| sha256 tệp gốc trước/sau | `a73ba501…` = `a73ba501…`, 5034 B, mtime không đổi | `d05e1b5e…` = `d05e1b5e…`, 5049 B, mtime không đổi |
| tệp mới cạnh tài liệu | không có (chỉ `orig.docx`) | không có (chỉ `saved.docx`) |
| tệp mới chứa dấu B, trong kho khôi phục | `backup/orig.docx_002.odt`, `backup/untitled_002.odt` | `backup\saved.docx_002.odt`, `backup\untitled_002.odt` |
| ngoài kho khôi phục | không có | không có |

Bằng chứng: `orig-lin.txt`, `orig-win.txt`. Image HST4: MSI `after` + `mergedlo.dll` (b63dd6c5) + `vclplug_winlo.dll`
(c2a51f31, sha256 `fe90a09c…`, khớp bản dựng). Phần Windows không đổi từ đó tới tip.

## 5. Kiểm khác

- `fresh-apply2.sh`: 0 lỗi. Unit test: 2215 OK (11 skip), có `test_session_end_store_patches.py` mới.
  `check-authored-lines.py`: 0 lỗi. Không đụng `.ui`.
- Dựng (ưu tiên 35, `--modules`):
  - Linux: `q261115-055214-a355` (tip, framework+vcl+desktop+Library_merged).
  - Windows: `q261115-014541-6f66` (vcl) và `q261115-002117-750e` (merged).
- Rebase/gộp:
  - Conflict `diag_crash.py` giữ cả lọc theo pid của batch5 lẫn "session end" của nhánh.
  - Force-push bị chặn, nên tôi giữ lịch sử đã push và thêm merge commit b167bd60. Cây giống hệt bản rebase.
- Dọn dẹp: đã xoá image và zip trên HST4 (còn `D:\hst-test\rse\run` nhỏ và `.hst-owner`). Đã bỏ pin các bản dựng, dừng
  Xvfb :147. Không còn soffice nào của nhánh đang chạy.

## Câu hỏi còn mở / chưa kiểm

1. Chưa thử trên phiên KDE (WildOS) và Cinnamon (CaramOS) thật, và chưa tắt máy hay đăng xuất thật (theo quy định).
   Đặc biệt chưa biết X server/compositor bị kết thúc cùng lúc có cắt ngang việc lưu khi SIGTERM hay không.
2. Linux mới kiểm bằng overlay trên gói train 017 (cùng nền), chưa có gói đủ dựng riêng cho tip. Train sẽ dựng gói đủ.
3. Đổi trải nghiệm theo đúng quyết định của anh: khi tắt máy không còn câu hỏi "Lưu tài liệu?"; tài liệu mở lại ở lần
   sau. Câu hỏi chỉ còn khi tài liệu không lưu vào kho khôi phục được (có mật khẩu, không được theo dõi, `--norestore`).
4. Windows: lý do chặn tắt máy dùng chuỗi có sẵn "Có tài liệu chưa được lưu" (không thêm chuỗi mới).

Status: DONE
Summary: P3, P2, P1 đều đã có patch riêng nối cuối series và đã kiểm trước/sau trên Linux và HST4. Tip 8a8fbf17 (nền
batch5 189e2235) đã vào train; tệp gốc giữ nguyên từng byte và tài liệu chưa đặt tên chỉ nằm trong kho khôi phục.
