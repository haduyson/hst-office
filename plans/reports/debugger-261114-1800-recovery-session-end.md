# Khôi phục tài liệu: phân biệt đóng bình thường, tắt máy/đăng xuất, mất điện/kill và sập khi đóng

Ngày 14/11/2026, giờ Việt Nam. Nhánh `fix/recovery-session-end` (từ `origin/rc/1.0.2-batch5`), đã push, chưa gộp.
Commit `99c644c3` (bản vá + extension + kiểm thử), `7c3df8fc` (sửa nhận diện hộp hỏi trong kiểm thử Windows).
Bản vá mới `hst-session-end-note.patch` (nối cuối series). Bản dựng: Linux `q261114-192309-453c` (`--modules sal`),
Windows `q261114-194843-05c4` (gói đủ, ưu tiên 35). Dữ liệu thô: `/data/hst-agents/recovery-session-end/`.

## Tóm tắt

- **Đóng bình thường (a): đúng.** Linux và Windows, 1.0.1 và batch5: không có hộp khôi phục, không hỏi gửi báo lỗi,
  tệp lưu đúng, `.bak` hợp lệ.
- **Hệ điều hành kết thúc phiên (b): sai ở cả hai bản, trên cả hai nền tảng.** Đây là nguồn chính của "hỏi báo lỗi
  sau khi tắt máy bình thường".
  - Windows, đăng xuất/tắt máy khi HST Office đang mở, **kể cả khi mọi tài liệu đã lưu**: office đóng hết cửa sổ
    trong 0,2 giây nhưng không trả lời `WM_QUERYENDSESSION`; nó chỉ thực sự thoát sau khoảng 115 giây (đo trên
    1.0.1). Windows chờ 5 giây rồi hiện màn hình "ứng dụng đang ngăn tắt máy". Nếu người dùng bấm "Vẫn tắt", hoặc
    Windows tự khởi động lại để cập nhật, tiến trình bị giết: lần mở sau hỏi "Lần trước HST Office bị đóng đột ngột".
  - Windows, có tài liệu chưa lưu: câu hỏi "Lưu tài liệu?" giữ việc đăng xuất; Windows giết tiến trình; lần mở sau
    như sau khi kill: hỏi báo lỗi và khôi phục bản tự lưu gần nhất, phần sửa sau bản đó mất.
  - Linux, systemd gửi SIGTERM (KDE và các môi trường không dùng giao thức phiên của GNOME): office thoát ngay
    (`_exit(255)`), lần mở sau như sau kill -9.
  - **Linux, đăng xuất kiểu GNOME/Cinnamon (`EndSession`): mất dữ liệu không báo.** Office bỏ cờ "đã sửa" của mọi
    tài liệu rồi thoát "sạch": bản tự lưu bị xóa, kho "Tài liệu chưa lưu" không giữ, lần mở sau không hỏi gì.
    Có ở cả 1.0.1 và batch5 (hành vi gốc của LibreOffice).
- **Mất điện/kill (c): đúng như thiết kế.** Hộp khôi phục đưa lại bản tự lưu gần nhất, phần sửa sau đó mất (bản tự
  lưu đầu tiên sau khoảng 30 giây, sau đó theo chu kỳ). Có câu hỏi báo lỗi.
- **Kill giữa lúc lưu tệp lớn: tệp gốc luôn nguyên vẹn.** 20 lần (docx/odt, có/không `.bak`, hai bản, hai nền
  tảng): tệp là bản cũ hoặc bản mới đầy đủ, zip hợp lệ. Còn lại tệp tạm cạnh tài liệu: 1.0.1 để `lu*.tmp` mãi mãi;
  batch5 để `.~hst-save-*.tmp`, tự dọn sau 10 phút ở lần lưu kế tiếp.
- **Sập khi đóng (d):** đã sửa ở `fix/close-autosave-crash` (báo cáo `debugger-261114-1115-close-autosave-crash.md`).
- **Đã sửa (rủi ro thấp):** office ghi lại khi hệ điều hành kết thúc nó (SIGTERM trên Linux; `WM_QUERYENDSESSION`
  và `WM_ENDSESSION` trên Windows). Lần mở sau nhận ra và **không hỏi gửi báo lỗi** nữa; hộp khôi phục vẫn như cũ.
  Kiểm trước/sau trên Linux và Windows (mục 4).
- **Chưa sửa, cần anh duyệt (mục 5):** lưu phiên khi hệ điều hành kết thúc phiên (giữ phần sửa, mở lại tài liệu
  không hỏi) và trả lời `WM_QUERYENDSESSION` ngay. Đây là thay đổi lớn hơn ở đường tắt máy.

## 1. Mỗi trường hợp được ghi lại và nhận ra thế nào (đọc mã)

Mã LibreOffice dẫn theo cây đã vá của batch5 (`/data/hst-office-build/src/lo`); mã extension theo nhánh này.

| Trạng thái | Ai đặt | Ai xóa | Lần mở sau đọc ở đâu |
|---|---|---|---|
| `RecoveryList` (registrymodifications.xcu): mỗi tài liệu đang theo dõi, `TempURL` = bản tự lưu | AutoRecovery khi mở/sửa/tự lưu; batch5 ghi xuống đĩa ngay (`hst-recovery-durability`) | AutoRecovery khi tài liệu đóng (`OnUnload`) | `impl_checkRecoveryState` (`desktop/source/app/app.cxx:1016`): có mục và `SessionData=false` thì hiện hộp khôi phục |
| `RecoveryInfo/SessionData` | chỉ "lưu phiên": `implts_doSessionSave` (`autorecovery.cxx:4044`), `doSessionRestart` của HST (`:4188`) | khôi phục phiên xong (`:4264`) | có mục và `SessionData=true`: mở lại lặng lẽ (`app.cxx:2159` `doRestore`), không hộp thoại |
| `RecoveryInfo/Crashed` | lưu khẩn cấp khi sập | khôi phục; câu hỏi báo lỗi | câu hỏi báo lỗi |
| `user/hst-office/session.json` (dấu phiên HST) | `diag_crash.start` ở `OnStartApp` | `diag_crash.stop` ở `OnCloseApp` (`sfx2/source/appl/appinit.cxx:81-100`, phát trong `Desktop::terminate`) | `error_report_crash.capture` (`:92-98`): còn dấu hoặc trạng thái bất thường thì hỏi "Lần trước HST Office bị đóng đột ngột" |
| `last-session.err` (Linux), `last-fault.txt` (Windows) | handler lỗi của office | bị ghi đè ở lần mở sau | chữ ký sập: còn dấu + có chữ ký = "crash", không có = "not closed" |
| `.lock` của hồ sơ, `.~lock.<tệp>#` | khi mở hồ sơ/tài liệu | khi đóng; `QueryExit` xóa `.lock` | khóa của chính người dùng, cùng máy, cùng hồ sơ được tiếp quản lặng lẽ (`sfx2/source/doc/docfile.cxx:1682-1695`); thực nghiệm không thấy hộp "đang được dùng" ở ca nào |

Đường đi của từng trường hợp:
- **(a) Đóng bình thường:** `Desktop::terminate` hỏi lưu, đóng tài liệu (mục `RecoveryList` bị xóa), phát
  `OnCloseApp` (xóa dấu phiên). Lần sau không còn gì để báo.
- **(b) Windows:** `WM_QUERYENDSESSION` (`vcl/win/window/salframe.cxx:5998`) gọi `SalEvent::Shutdown`
  (`vcl/source/window/winproc.cxx:2842`), tức `Desktop::QueryExit` (`app.cxx:644`): **toàn bộ việc thoát, kể cả
  câu hỏi lưu, chạy bên trong handler**. `WM_ENDSESSION` bị bỏ qua (`salframe.cxx:6026`). Windows không có lưu phiên:
  `SalInstance::CreateSalSession` trả về nullptr (`vcl/source/app/salinst.cxx:50`); `SessionListener` chỉ chạy với
  XSMP của plugin `gen` (`vcl/unx/generic/app/sm.cxx:68`).
- **(b) Linux SIGTERM:** bảng tín hiệu của sal cho SIGTERM là `ACT_EXIT` (`sal/osl/unx/signal.cxx:103`), handler gọi
  `_exit(255)` ngay (`:318-321`); desktop chỉ tắt ống IPC (`officeipcthread.cxx:274`). Không lưu gì, không `OnCloseApp`.
- **(b) Linux GNOME/Cinnamon:** gtk3 đăng ký với `org.gnome.SessionManager`. `QueryEndSession` chỉ chặn đăng xuất
  khi có tài liệu sửa; `EndSession` gọi `clear_modify_and_terminate` (`vcl/unx/gtk3/gtkframe.cxx:1487-1499,1552-1557`):
  bỏ cờ "đã sửa" mọi tài liệu rồi `terminate()`. AutoRecovery coi tài liệu là chưa sửa, xóa bản tự lưu; kho "Tài
  liệu chưa lưu" chỉ giữ tài liệu đóng khi còn cờ sửa.
- **(c) Mất điện/kill:** không có gì chạy; còn dấu phiên, `RecoveryList`, `.lock`, `.~lock`.
- **(d) Sập khi đóng:** `Desktop::Exception`, lưu khẩn cấp, `Crashed=true` (đã sửa treo ở `fix/close-autosave-crash`).

## 2. Ma trận thực nghiệm

Cách làm: Linux trên Xvfb riêng (:147), hồ sơ riêng, cổng 22471, gói 1.0.1 phát hành và gói batch5 + bản sửa đóng
(`q261114-164234-ddab`). HST4 (Windows 11): phiên riêng của kiemtra qua SSH (`windows-own-session-task.ps1`), MSI
1.0.1 phát hành và batch5 + bản sửa đóng (`q261114-162026-b451`), giải nén bằng `msiexec /a`. Tự lưu 1 phút; tài
liệu tổng hợp (`small.docx`, `big.docx`/`big.odt` 17 MB có ảnh nhiễu). "A" = phần sửa có trong bản tự lưu, "B" =
phần sửa sau bản tự lưu cuối. Đăng xuất Windows được mô phỏng như Windows làm: `WM_QUERYENDSESSION` tới mọi cửa sổ
cấp cao (chờ 5 giây), rồi `WM_ENDSESSION(TRUE)`, rồi kết thúc tiến trình. SIGTERM gửi cùng lúc tới mọi tiến trình của
office (như systemd). GNOME: một `org.gnome.SessionManager` giả trên D-Bus riêng. Không khởi động lại hay tắt máy
nào. Trên HST4 không thể bấm nút trong phiên ngắt kết nối, nên lần mở sau được quan sát bằng hai lần chạy:
`--norestore` (câu hỏi báo lỗi; trạng thái khôi phục giữ nguyên, đã đối chiếu) rồi một lần mở thường (hộp khôi
phục); nội dung khôi phục đọc từ bản tự lưu trên đĩa. Dữ liệu: `lin/*/results.jsonl`, `win-*.jsonl`.

Kết quả 1.0.1 và batch5 giống nhau ở mọi ca dưới đây, trừ chỗ ghi riêng.

| Ca | Mong đợi ở lần mở sau | Thực tế (1.0.1 = batch5) | Khớp? |
|---|---|---|---|
| a1. Sửa, lưu, thoát | không gì | không gì; tệp có A+B; `.bak` hợp lệ | Có |
| a2. Mở rồi thoát, không sửa | không gì | không gì | Có |
| b1. Windows đăng xuất, tài liệu đã lưu hết | thoát gọn trong 5 giây, lần sau không gì | không trả lời `WM_QUERYENDSESSION` trong 5 giây; cửa sổ đóng sau 0,2 s nhưng `OnCloseApp` ở giây 98-115, tiến trình thoát ngay sau đó. Nếu bị giết sau 5 giây (như "Vẫn tắt"/cập nhật): **hỏi báo lỗi** ("not closed"), không hộp khôi phục | **Không** |
| b2. Windows đăng xuất, có phần sửa chưa lưu | không mất phần sửa, không hỏi báo lỗi | "Lưu tài liệu?" giữ đăng xuất; bị giết: **hỏi báo lỗi** + hộp khôi phục có A, **mất B** | **Không** |
| b3. Linux SIGTERM, trước bản tự lưu đầu | không hỏi báo lỗi; giữ phần sửa | hộp khôi phục chỉ có bản gốc (mất A) + **hỏi báo lỗi** | **Không** |
| b4. Linux SIGTERM, sau bản tự lưu | như trên | hộp khôi phục có A, **mất B** + **hỏi báo lỗi** | **Không** |
| b5. Linux đăng xuất GNOME (`EndSession`) | giữ phần sửa (hoặc hỏi) | thoát mã 0, bản tự lưu bị xóa, lần sau không hộp khôi phục, không hỏi: **mất A và B, không báo** | **Không** |
| c1. Kill trước bản tự lưu đầu (< 30 s) | hộp khôi phục (nếu có), hỏi báo lỗi được | hộp khôi phục mở lại bản gốc (A mất, đúng thiết kế) + hỏi báo lỗi | Có |
| c2. Kill sau bản tự lưu | khôi phục A; B mất | khôi phục A, B mất, hỏi báo lỗi | Có |
| c3. Kill giữa lúc lưu docx/odt 17 MB, `.bak` bật/tắt (20 lần) | tệp gốc không hỏng | luôn là bản cũ (SHA-256 không đổi) hoặc bản mới đủ, zip hợp lệ; `.bak` hợp lệ. Còn tệp tạm: 1.0.1 `lu*.tmp` 3,6-6,6 MB không bao giờ dọn; batch5 `.~hst-save-*.tmp` (tự dọn sau 10 phút) | Có (rác tạm ở 1.0.1) |
| d. Sập khi đóng | lưu khẩn cấp, mở lại được | xem báo cáo `close-autosave-crash` (đã sửa) | Đã sửa |

Ghi chú đo: hộp "Mở tài liệu văn phòng bằng HST Office?" (536x191) hiện ở mọi lần mở thứ hai trên HST4 dù hồ sơ đặt
`DefaultApps/Ask=false`; khác câu hỏi báo lỗi (576x163) và chỉ hiện khi câu hỏi báo lỗi không hiện (mỗi lần mở một
câu hỏi). Hai lần trên HST4 nhật ký ghi "crash" thay vì "not closed" vì chữ ký Windows lấy sự kiện Application Error
của **bất kỳ** `soffice.bin` nào trên máy (HST4 còn office của phiên Admin và của agent khác).

## 3. Nguyên nhân gốc của từng lệch

1. **b1/b2, Windows:** toàn bộ việc thoát chạy bên trong handler `WM_QUERYENDSESSION`, nên Windows không nhận được
   câu trả lời trong 5 giây. Dump lấy ở giây 20 (1.0.1, `dump/scan.txt`): luồng chính ở
   `salframe` → `SalFrame::CallCallback(Shutdown)` → `framework::Desktop::terminate` → `Scheduler::ProcessEventsToIdle`
   → `PeekMessage`; luồng chính chỉ tốn 8,4 s CPU cả phiên, tức là chờ chứ không quay vòng. Nó chỉ đi tiếp sau khi
   bên gửi thôi chờ (đo: `OnCloseApp` 8-25 giây sau khi `SendMessageTimeout` 90 s hết hạn). Sự kiện cụ thể mà
   `ProcessEventsToIdle` chờ trong ngữ cảnh "tin nhắn gửi đồng bộ" chưa xác định. Với b2 thêm: câu hỏi lưu nằm
   trong handler, và không có lưu phiên trên Windows. Upstream đã đưa việc hỏi lưu vào handler này có chủ ý
   ([tdf#109085](https://www.libreoffice.org/bugzilla/show_bug.cgi?id=109085), làm lại ở tdf#122435); phân tích
   trên [libreoffice-dev](https://listarchives.libreoffice.org/global/dev/2017/msg01831.html) đã nêu rủi ro Windows
   giết tiến trình ngay sau khi các handler trả về.
2. **b3/b4, Linux SIGTERM:** `_exit(255)` ngay trong handler tín hiệu của sal; không lưu phiên, không `OnCloseApp`.
3. **b5, GNOME:** `clear_modify_and_terminate` của gtk3 (mã gốc LibreOffice) bỏ cờ sửa trước khi thoát, nên
   AutoRecovery và kho "Tài liệu chưa lưu" đều coi như không có gì cần giữ.
4. **Câu hỏi báo lỗi sau b1-b4:** `error_report_crash.capture` hỏi khi còn dấu phiên mà không phân biệt hệ điều hành
   kết thúc phiên với kill/mất điện (`(abnormal(state) or previous)`).

## 4. Đã sửa: `hst-session-end-note.patch` + `session_end.py` (rủi ro thấp)

- `sal/osl/unx/signal.cxx`: với SIGTERM, ghi "Terminated: Signal 15" ra stderr (`write`, an toàn trong handler tín
  hiệu) trước `_exit(255)`. Extension giữ stderr của lần mở từ desktop trong `last-session.err`.
- `vcl/win/window/salframe.cxx`: `WM_QUERYENDSESSION` lần đầu thêm dòng `session-end=query`, `WM_ENDSESSION` thêm
  `session-end=end` hoặc `session-end=cancel` vào tệp ghi chú `HST_FAULT_NOTE` (cùng tệp của
  `hst-windows-silent-crash-note`). Chỉ là một lần ghi tệp; không đổi luồng thoát.
- Extension: `session_end.py` (mới) đọc ghi chú; `diag_crash.previous_session` trả `ended="session end"` khi không
  có chữ ký sập (chữ ký sập vẫn thắng); `error_report_crash.capture` không hỏi báo lỗi cho phiên đó nếu không có lưu
  khẩn cấp. Hộp khôi phục giữ nguyên (do office quyết theo `RecoveryList`).
- Kiểm tra:
  - `tests/unit/test_session_end_note.py` (6 test); cả bộ `tests/unit`: 2137 OK (11 skipped).
  - `tests/runtime/check-session-end-linux.py`: trước sửa 10/12 (2 FAIL: hỏi báo lỗi, nhật ký "not closed"); sau
    sửa (gói batch5 + `libuno_sal.so.3` của `q261114-192309-453c` + extension) **12/12 PASS**. Ca đối chứng kill -9
    vẫn hỏi.
  - `tests/runtime/check-session-end-windows.py` trên HST4: trước sửa 9/11 (2 FAIL như trên); sau sửa (gói
    `q261114-194843-05c4`) **11/11 PASS**: đăng xuất bị câu hỏi lưu giữ rồi bị giết thì không hỏi báo lỗi, nhật ký
    "session end", lần mở thường vẫn đưa bản tự lưu; ca taskkill vẫn hỏi.
  - Ma trận sau sửa (Linux `lin/after`, Windows `win-after.jsonl`): đóng bình thường, kill, GNOME không đổi; SIGTERM
    và đăng xuất có câu hỏi lưu: hết câu hỏi báo lỗi.
  - `fresh-apply2.sh`: 0. `check-authored-lines.py`: 0 lỗi. Không đụng `.ui`.
- Bản sửa này **không** cứu phần sửa B và không làm Windows thoát nhanh hơn; xem mục 5.

## 5. Đề xuất sửa lớn (chờ anh duyệt)

| # | Đề xuất | Giải quyết | Rủi ro / công |
|---|---|---|---|
| P1 | "Lưu phiên khi hệ điều hành kết thúc phiên": job AutoRecovery mới `doSessionEnd` = `doSessionRestart` sẵn có (lưu mọi tài liệu vào bản khôi phục, không đụng tệp gốc, kiểm đủ, đóng tài liệu mà giữ cờ sửa, `SessionData=true`) nhưng không khởi động lại, rồi `terminate`. Gọi từ: Windows `WM_QUERYENDSESSION` (kèm `ShutdownBlockReasonCreate` "Đang lưu tài liệu…"), gtk3 `EndSession` (thay `clear_modify_and_terminate`), Linux SIGTERM (self-pipe sang luồng chính + hạn chót, rồi `_exit`). Lỗi lưu thì quay về cách cũ. | b2, b3, b4, b5: lần mở sau mở lại tài liệu lặng lẽ, còn đánh dấu "đã sửa", không hộp khôi phục, không câu hỏi | Trung bình; M (2-3 ngày, cần dựng Windows và kiểm cả ba đường). Đổi trải nghiệm: không còn câu hỏi lưu khi tắt máy |
| P2 | Windows: trả lời `WM_QUERYENDSESSION` ngay (TRUE nếu không có tài liệu sửa hoặc P1 đã lưu xong), làm việc thoát ở `WM_ENDSESSION(TRUE)` hoặc sau khi handler trả về, đúng hướng dẫn của Windows | b1: hết màn hình "ứng dụng đang ngăn tắt máy" khi mọi thứ đã lưu | Trung bình; S-M. Cần tìm thêm sự kiện mà `ProcessEventsToIdle` chờ |
| P3 | Chỉ riêng GNOME, nhỏ: trong `clear_modify_and_terminate` chạy `doSessionSave` trước khi bỏ cờ sửa (đúng trình tự XSMP gốc) | b5 (mất dữ liệu) | Thấp; S. Là phần con của P1, làm trước được nếu anh muốn |
| P4 | Chữ ký sập Windows chỉ lấy sự kiện của đúng tiến trình (lưu pid vào dấu phiên) | báo "crash" nhầm do office khác | Thấp; S |

Khuyến nghị: P3 ngay (mất dữ liệu không báo), P1 + P2 cho 1.0.2 nếu kịp, P4 kèm theo.

## Câu hỏi còn mở

1. Anh duyệt P1/P2/P3/P4 (và thứ tự)? P1 bỏ câu hỏi "Lưu tài liệu?" khi tắt máy, thay bằng mở lại tài liệu ở lần
   sau.
2. Sự kiện cụ thể mà `ProcessEventsToIdle` chờ trong `WM_QUERYENDSESSION` chưa xác định (cần dump có ký hiệu hoặc
   ETW); P2 tránh được nó mà không cần biết.
3. Mất điện thật trên NTFS chưa thử được (không cắt điện máy thử). Trên Linux đã thử bằng dm-flakey trong báo cáo
   `fable52-261113-1415-recovery-audit.md`; bản vá bền dữ liệu đã có trong batch5.
4. Cinnamon (CaramOS) có dùng giao thức `org.gnome.SessionManager` như GNOME hay không chưa kiểm trên máy thật; KDE
   (WildOS) đi đường SIGTERM.
5. Hộp hỏi ứng dụng mặc định vẫn hiện trên HST4 dù hồ sơ đặt `Ask=false` (ngoài phạm vi; ghi lại để kiểm).

Status: DONE_WITH_CONCERNS
Summary: Hệ điều hành kết thúc phiên (Windows đăng xuất/tắt máy, Linux SIGTERM) bị coi như kill nên hỏi báo lỗi;
đã sửa (ghi chú khi hệ điều hành kết thúc office, kiểm trước/sau trên Linux và Windows đạt). Còn hai lỗi lớn cần
duyệt: Windows không trả lời `WM_QUERYENDSESSION` kịp ngay cả khi mọi thứ đã lưu, và đăng xuất GNOME làm mất phần
sửa không báo.
