# Báo lỗi mới sau HSTO-000013: HSTO-000014 ("chế độ ngủ") và HSTO-000015 (hồ sơ mới, 2 lần đóng bất thường)

Ngày 15/11/2026, giờ Việt Nam. Nhánh sửa: `fix/error-report-14` (commit `e6686dd9`, gốc `origin/rc/1.0.2-batch5`
`189e2235`), đã push, đã `train add` (linux). Không merge, không push main.

## Kết luận

- **Chỉ có 2 báo lỗi mới** (id 14 và 15). Cả hai đều từ bản 1.0.1 trên Windows 11, màn hình 100 %. Cả hai có cùng dạng
  "phiên trước không đóng, không có chữ ký sự cố".
- **HSTO-000014 cùng máy, cùng hồ sơ với HSTO-000013.** Bốn dòng log đầu trùng tới từng giây (17:55:42 start/exit,
  17:55:43 start, 18:06:15 not closed). Người dùng đã gửi báo cáo #13 lúc 18:06, rồi dùng tiếp.
  - Phiên bắt đầu lúc 18:53:55 không bao giờ đóng. Lần mở sau là 20:36:13 (tối đa 1 giờ 42 phút). Lúc đó có 1 tài liệu
    HST Sheets trong danh sách khôi phục, và hộp khôi phục được đề nghị. Mô tả của người dùng chỉ có "chế độ ngủ".
  - **Đã chứng minh:** bản thân giấc ngủ không kết thúc phiên. Office (cả 1.0.1 lẫn batch5) không xử lý
    `WM_POWERBROADCAST`; trong `vcl/win` chỉ có `WM_QUERYENDSESSION`/`WM_ENDSESSION` (`vcl/win/window/salframe.cxx:5998,
    6026`). Phần mở rộng HST cũng không có mã nào về ngủ/thức. Tiến trình bị treo lại cùng hệ thống rồi chạy tiếp khi
    máy thức. Vậy tiến trình đã chết trong lúc máy ngủ hoặc sau khi máy thức, theo một trong ba cách:
    1. máy mất điện hoặc hết pin trong lúc ngủ;
    2. hệ điều hành khởi động lại (cập nhật) hoặc tắt máy kiểu "Vẫn tắt";
    3. người dùng đóng cưỡng bức.
  - **Chưa phân biệt được ba khả năng trên** bằng dữ liệu của 1.0.1, và cũng không biết khôi phục có thành công không.
    1.0.1 chỉ ghi "Document recovery offered: yes", tính lúc báo cáo được tạo; nó không ghi kết quả.
  - Khả năng (2) trùng với lỗi đã biết, đã sửa trên `fix/recovery-session-end` (8 commit, **chưa gộp** vào batch5).
    Bản sửa đó lưu tài liệu vào bản khôi phục khi hệ điều hành kết thúc phiên, mở lại khi khởi động, và không hỏi báo lỗi.
  - **Sửa mới (khoảng trống chẩn đoán):** 1.0.2 sẽ ghi được máy đã khởi động lại (hoặc mất điện) sau dấu hiệu sống cuối
    của office hay chưa. Xem mục "Sửa".
- **HSTO-000015: trùng lớp lỗi HSTO-000010/11 (bài tự kiểm OpenCL lúc khởi động của 1.0.1). Lỗi này đã sửa trong
  batch5, nên không cần nhánh mới.**
  - Hồ sơ mới trên Windows 11 25H2 (26200). Log có cặp start/exit sạch (23 s, lần tự khởi động lại lúc đầu của hồ sơ
    mới), rồi **hai** phiên liên tiếp kết thúc bất thường sau tối đa 125 s và 76 s. Cả hai không có tài liệu nào, và
    ứng dụng ghi là `unknown` (Trang khởi động).
  - Theo mã nguồn, mỗi lần kết thúc bất thường khớp với một trong hai đường. Cả hai đường đều thuộc bài kiểm OpenCL:
    - Đường (a), sập driver giống #10/#11: `hardDisable()` ghi và flush `UseOpenCL=false`, rồi `TerminateProcess(81)`
      (`vcl/source/app/svmain.cxx:151-157`). Đường này chỉ xảy ra **một lần** cho mỗi hồ sơ.
    - Đường (b), bài kiểm chạy lâu: cửa sổ báo "Không phản hồi", người dùng đóng cưỡng bức. `SelectedOpenCLDeviceIdentifier`
      chỉ được lưu **sau khi** bài kiểm xong (`desktop/source/app/opencl.cxx:241-248`). Vì vậy một lần kill khiến lần mở
      sau chạy lại bài kiểm và treo lại. #11 đã nêu đường này là "có thể", nhưng loại vì #11 chỉ có một lần. #15 có đúng
      hai lần liên tiếp.
  - Máy này chậm: lần tự khởi động lại của hồ sơ mới mất 23 s, trong khi HST4 chỉ mất 1–2 s. Điều đó hợp với đường (b),
    hoặc với (a) rồi (b).
  - **Đã kiểm, cả hai bản sửa đều có trong batch5:** `15b5bea1` tắt OpenCL mặc định (là tổ tiên của batch5);
    `fix/error-report-11` (`e4d6c952`, `hst-no-startup-opencl-test.patch`, dòng 351 của `series`) bỏ hẳn bài kiểm lúc
    khởi động. #11 đã xác minh trên HST5 (cùng bản 26200): bộ cài có bản sửa không nạp `OpenCL.dll`, không chạy
    `opencltest.exe`.
  - **Chưa chứng minh được** trên máy người dùng: không biết GPU/driver nào, và không có thời điểm kill. 1.0.1 không ghi
    các thông tin này.
- **Không trùng** với các lỗi đã biết khác:
  - tệp `.txt` lớn, `.xlsx` nhiều công thức, `.docx` nhiều ghi chú, OLE, z-order hình: không có tài liệu nào (#15),
    hoặc chỉ 1 tài liệu HST Sheets, phiên dài, không treo khi mở (#14);
  - trang Lưu thành trống: đã gộp `34a91b58`;
  - crash handler treo khi đóng (`fix/close-autosave-crash`): đã gộp. Không khớp, vì cả hai báo cáo không có thao tác đóng;
  - Calc khởi động trên Windows (`fix/calc-start-crash`): đã gộp. Đó là lỗi của harness.

## Hai báo lỗi mới (chỉ đọc, không có dữ liệu cá nhân)

| Trường | HSTO-000014 | HSTO-000015 |
|---|---|---|
| Nhận lúc | 14/11 20:36:45 (client 13:36:42Z), `report_id` 0a8650ea-…, `new` | 14/11 20:53:46 (client 13:55:45Z, đồng hồ máy nhanh khoảng 2 phút), `report_id` cbb41f2e-…, `new` |
| Loại / ứng dụng | crash / `calc`; mô tả "chế độ ngủ" | crash / `unknown`; không mô tả |
| Phiên bản | 1.0.1 build 10000, engine 26.8.1.1, Build ID 680 | như #14 |
| Hệ điều hành | Windows 11 10.0.22631 x86_64, vi-VN, 100 % (96 DPI), UseSkia=true | Windows 11 10.0.26200 x86_64, vi-VN, 100 %, UseSkia=true |
| Sự cố | emergency save no; documents 1 (calc); recovery offered **yes**; marker "not closed (1.0.1)"; signature none | emergency save no; documents 0; recovery offered no; marker "not closed"; signature none |
| Install id | không có (1.0.1 không gửi) | không có |

Truy cập: `ssh` theo `HOST` trong `scripts/deploy.sh` của repo `system.hasontech.vn`. Lệnh chạy là
`docker compose exec -T -e PGOPTIONS='-c default_transaction_read_only=on' db psql` trong `BEGIN TRANSACTION READ ONLY …
ROLLBACK`. Em chỉ chọn các cột kỹ thuật, mô tả, log và crash. Em không chọn `contact_email`, không đổi trạng thái báo
cáo, và không in thông tin đăng nhập.

## Dòng thời gian (giờ Việt Nam, theo đồng hồ máy người dùng)

**#14** (cùng hồ sơ với #13):

| Lúc | Sự kiện |
|---|---|
| 17:55:42–18:06:15 | giống hệt #13; #13 được gửi lúc 18:06:38 |
| 18:06:15 → 18:06:46 | phiên sạch (`exit`) |
| 18:36:51 → 18:53:30 | phiên sạch (`exit`) |
| 18:53:55 | `start`: **không bao giờ đóng** |
| 20:36:13 | "previous session ended: not closed"; `start`; hộp khôi phục được đề nghị (1 tài liệu HST Sheets) |
| 20:36:42 | gửi báo cáo, 29 giây sau khi mở |

**#15** (hồ sơ mới):

| Lúc | Sự kiện |
|---|---|
| 20:51:29 → 20:51:52 | phiên đầu tiên của hồ sơ, `exit` sạch sau 23 s (lần tự khởi động lại của hồ sơ mới; HST4 chỉ mất 1–2 s) |
| 20:52:04 | `start`: phiên đầu tiên chạy bài kiểm OpenCL; **không đóng** |
| 20:54:09 | not closed, `start` (phiên trước tối đa 125 s): bài kiểm chạy lại vì định danh chưa được lưu |
| 20:55:25 | not closed, `start` (phiên trước tối đa 76 s) |
| 20:55:45 | gửi báo cáo, 20 giây sau khi mở |

## Giả thuyết và kiểm chứng

| Báo cáo | Giả thuyết | Kết quả | Bằng chứng |
|---|---|---|---|
| #14 | Office tự đóng khi máy ngủ hoặc thức | **Loại** | Không có xử lý `WM_POWERBROADCAST`/PBT_* trong `vcl/win`, `sal/osl/w32`, `desktop` hay phần mở rộng |
| #14 | Sập khi máy thức (GPU/Skia) | Không khớp | Sập sẽ để lại sự kiện 1000, và bộ đọc của 1.0.1 biến nó thành chữ ký (#12). #14 không có chữ ký. Skia chạy raster, không nạp GPU (#11, HST5) |
| #14 | Máy mất điện hoặc hết pin trong lúc ngủ | **Có thể; không phân biệt được** | Khớp với bản ghi: còn dấu phiên, còn RecoveryList, không có sự kiện |
| #14 | Hệ điều hành khởi động lại (cập nhật) hoặc "Vẫn tắt" | **Có thể; lỗi đã biết** | Bản ghi giống ca b2 của `fix/recovery-session-end` (giữ tài liệu sửa → bị giết → hỏi báo lỗi + khôi phục). Đã sửa trên nhánh đó, chưa gộp |
| #14 | Người dùng đóng cưỡng bức sau khi máy thức | Có thể; không phân biệt được | Bản ghi giống hệt |
| #14 | Treo khi đóng (`fix/close-autosave-crash`) | Loại | Không có thao tác đóng; bản sửa đã gộp |
| #15 | OpenCL: driver sập → khởi động lại mã 81 (#10/#11) | Khớp với lần thứ nhất | Đường mã như trên; chỉ một lần cho mỗi hồ sơ |
| #15 | OpenCL: bài kiểm lâu, người dùng kill, bài kiểm lặp lại | **Khớp với cả hai lần; nhiều khả năng nhất** | Định danh chỉ được lưu sau bài kiểm (`opencl.cxx:241-248`); máy chậm (23 s); #11 thấy cửa sổ bị đánh dấu hung trên HST5 |
| #15 | Treo khi đóng, trang Lưu thành trống | Loại | 0 tài liệu, không có thao tác lưu hay đóng giữa các lần |
| #15 | Đã sửa trong 1.0.2? | **Có** | `git merge-base --is-ancestor`: `15b5bea1` và `fix/error-report-11` `e4d6c952` đều nằm trong `rc/1.0.2-batch5` |

Trạng thái các nhánh đã kiểm (so với batch5 `189e2235`):

- **Đã gộp:** `fix/error-report-9/10/11/12`, `fix/close-autosave-crash`, `fix/backstage-blank-pages`, `fix/calc-start-crash`, `feat/adaptive-autorecovery`.
- **Chưa gộp:** `fix/recovery-session-end` (8 commit), `fix/large-office-open`, `fix/docx-ole-export-abort`, `fix/docx-shape-content-hidden`.

## Sửa: `fix/error-report-14` (e6686dd9)

- **Vấn đề:** cả 1.0.1 và batch5 đều không biết phiên "not closed" chết **cùng với máy** (mất điện, hết pin khi ngủ,
  khởi động lại mà office không được báo) hay chết **khi máy vẫn chạy** (bị kill, thoát im lặng). Vì vậy #13 và #14
  phải bỏ lửng.
- **Thay đổi:**
  - `system_boot.py` (mới, 70 dòng): lấy thời điểm khởi động của hệ thống bằng giờ hiện tại trừ uptime. Trên Windows
    dùng `GetTickCount64`, bộ đếm này có tính thời gian ngủ và ngủ đông. Linux dùng `btime` trong `/proc/stat`, macOS
    dùng `kern.boottime`.
  - `since()` cho `restarted`/`running` bằng cách so thời điểm đó với heartbeat cuối (nếu không có thì với lúc bắt đầu
    phiên), sai số cho phép 60 s.
  - `diag_crash.previous_session` thêm hai trường `boot` và `system`; `facts()` thêm một dòng vào phần "crash" của báo
    cáo. Dòng đó là "System started at …, after the session's last sign of life: the computer restarted or lost power
    while the office ran", hoặc "System up since …, before …: no restart seen (a fast-startup shut down keeps this time)".
  - **Không đổi** `ended`, dòng log `previous session ended:`, câu hỏi báo lỗi hay hộp khôi phục. Hunk trong
    `diag_crash.py` không chạm vùng mà `fix/recovery-session-end` sửa (`ended`/`note_text`), nên có thể gộp song song.
- **Kiểm chứng:**
  - `tests/unit/test_session_system_restart.py`: 13 test (khởi động lại, đang chạy, heartbeat thắng lúc bắt đầu, sai
    số, không rõ thời gian, nền tảng lạ, dict cũ, không có tên tệp).
  - Cả bộ `tests/unit`: **2216 OK** (11 skipped). `check-authored-lines`: 0 lỗi. Không đụng `.ui`/`series`.
  - Trên Windows thật, dùng chính `program\python.exe` đóng gói, so với `Win32_OperatingSystem.LastBootUpTime`:
    - HST4: lệch 0 s, chưa ngủ lần nào kể từ khi khởi động;
    - **HST1: lệch −1 s, sau 6 lần ngủ**;
    - **HST3: lệch +3 s, sau 27 lần ngủ** (đếm sự kiện Kernel-Power 42 từ lúc khởi động).

    Vậy giấc ngủ không làm sai phép so sánh. Em đã xóa thư mục `C:\hst-test\er14` của mình trên cả ba máy.
- **Build:** lúc đầu em chỉ `train add … --platform linux`. Theo yêu cầu của coordinator, em đã thêm lại với
  `--platform both`, vì `GetTickCount64` là mã chỉ chạy trên Windows. Lệnh được chấp nhận: "still ready (platforms
  linux,windows)". Kết quả train ghi ở cuối báo cáo.
- **Chưa kiểm được trên gói hoàn chỉnh:** trường hợp `restarted` thật, vì quy tắc cấm khởi động lại hay tắt máy test.
  Phép kiểm này đã được thay bằng unit test cộng với phép đo boot time ở trên.

## Giám sát và phòng ngừa

- Sau khi gộp `fix/error-report-14` và `fix/recovery-session-end`, báo cáo 1.0.2 sẽ tách được các trường hợp:
  - "session end": hệ điều hành báo tắt máy hoặc khởi động lại;
  - "restarted": máy khởi động lại hoặc mất điện mà không báo;
  - "running" kèm heartbeat cũ: office treo hoặc bị kill;
  - "running" kèm heartbeat mới: office bị kill hoặc thoát im lặng.
- Vẫn thiếu hai thông tin (đề xuất, chưa làm):
  - (a) kết quả khôi phục: tài liệu khôi phục được hay không, chỉ số lượng;
  - (b) tên GPU/driver, đã nêu ở #11. Với batch5 đã bỏ OpenCL thì (b) ít quan trọng hơn.

## Câu trả lời soạn sẵn (chưa gửi; không nêu tên sản phẩm bên thứ ba)

Lưu ý cho chủ dự án:

- Theo yêu cầu, câu trả lời #14 hứa "khôi phục sau khi máy bị buộc khởi động lại được cải thiện ở 1.0.2". Câu này chỉ
  đúng khi `fix/recovery-session-end` được gộp vào 1.0.2. Hiện nhánh đó **chưa** nằm trong batch5. Nếu không gộp, hãy
  bỏ câu ấy trước khi gửi.
- Em viết "máy bị buộc khởi động lại" thay cho tên hệ điều hành, theo quy tắc không nêu tên sản phẩm Microsoft.

**HSTO-000014**

> Chào anh/chị,
>
> Cảm ơn anh/chị đã gửi báo lỗi HSTO-000014. Khi máy chuyển sang chế độ ngủ, HST Office không tự đóng: ứng dụng tạm
> dừng cùng máy và chạy tiếp khi máy thức. Ứng dụng chỉ bị đóng đột ngột khi trong lúc ngủ máy bị tắt hẳn, chẳng hạn
> hết pin, mất điện, hoặc máy tự khởi động lại để cài bản cập nhật hệ thống. Lần mở sau, HST Office đã đề nghị khôi
> phục bảng tính đang mở. Nếu anh/chị chọn khôi phục, nội dung sẽ được lấy lại tới lần tự lưu gần nhất.
>
> Để không mất dữ liệu, anh/chị nên **lưu tài liệu (Ctrl+S) trước khi cho máy ngủ**, và cắm sạc nếu dùng máy xách tay.
> Ở bản 1.0.2 sắp phát hành, việc khôi phục sau khi máy bị buộc khởi động lại được cải thiện: tài liệu đang mở được giữ
> lại và mở lại ở lần khởi động sau. Bản này cũng ghi rõ hơn nguyên nhân, để chúng tôi hỗ trợ nhanh hơn. Nếu bảng tính
> không khôi phục được, anh/chị trả lời thư này giúp chúng tôi.
>
> Trân trọng, HASON TECH

**HSTO-000015**

> Chào anh/chị,
>
> Cảm ơn anh/chị đã gửi báo lỗi HSTO-000015. Ở lần mở đầu tiên sau khi cài, HST Office 1.0.1 chạy một bài tự kiểm tra
> card đồ họa. Trên một số máy, bài kiểm này làm cửa sổ "không phản hồi" trong một đến hai phút, hoặc làm ứng dụng tự
> đóng rồi mở lại. Nếu ứng dụng bị đóng trước khi bài kiểm xong, lần mở sau sẽ kiểm lại từ đầu. Dữ liệu của anh/chị
> không bị ảnh hưởng.
>
> Cách khắc phục tạm: mở HST Office rồi **chờ khoảng 2 phút, không đóng ứng dụng**, cho tới khi trang khởi động phản hồi.
> Sau lần đó ứng dụng sẽ mở bình thường. Bản 1.0.2 sắp phát hành đã bỏ hẳn bài kiểm này. Nếu sau khi chờ ứng dụng vẫn tự
> đóng, mong anh/chị gửi lại báo lỗi kèm vài dòng mô tả.
>
> Trân trọng, HASON TECH

## Câu hỏi còn mở

1. #14: người dùng có chọn khôi phục không, và bảng tính có về đủ không? Máy là máy xách tay hay máy để bàn, và lúc đó
   có cắm sạc không? Có cập nhật hệ thống tự cài trong tối 14/11 không? Chỉ người dùng trả lời được.
2. Có gộp `fix/recovery-session-end` vào batch5 cho 1.0.2 không? Nhánh này xử lý trường hợp khởi động lại để cập nhật
   của #14, nhưng thay đổi đường tắt máy (P1/P2), nên cần chủ dự án duyệt.
3. Có nên thêm vào báo cáo 1.0.2 kết quả khôi phục (số tài liệu khôi phục được) và tên GPU/driver không?
4. #15: không có dữ liệu GPU, nên không phân biệt được driver sập hay chỉ chạy chậm. Hai trường hợp có cùng bản sửa
   (đã gộp).

## Kết quả build

`train wait` có exit 0. Nhánh `fix/error-report-14` (e6686dd9) đã qua train `train/1.0.2-018` (b81267a6) trên **cả hai
nền tảng**. Gói đầu ra:

- Linux: `q261115-061331-f48c` (.deb/.rpm/.AppImage). Gói `.deb` có chứa
  `share/extensions/hst-vietnamese-tools/python/hst_office/system_boot.py`.
- Windows: `q261115-061331-2bee` (.msi).

Chưa chạy thử trên máy bằng các gói này. Ca `restarted` cần khởi động lại máy test, việc này bị cấm.
