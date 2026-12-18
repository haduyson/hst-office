# Điều tra: soffice 1.0.5-beta.1 sập khi chạy với --accept (HST3), 02/12/2026

## Kết luận

Bản rc không có lỗi. Lỗi nằm ở script thử `rc105-uno-checks.py`. Script gán `URE_BOOTSTRAP=vnd.sun.star.pathname:...\program\fundamentalrc`, nhưng trên Windows tệp này tên là `fundamental.ini`, còn `fundamentalrc` không tồn tại. Biến này được truyền sang `soffice.exe` qua `subprocess.Popen`. Office khởi động với một tệp bootstrap không có thật, nên trình quản lý dịch vụ được dựng mà không có dịch vụ cấu hình. Sau đó `Desktop::Init` đọc cấu hình bên ngoài khối try. `css::configuration::ReadWriteAccess::create` ném `DeploymentException` và không có chỗ nào bắt, nên chương trình gọi `std::terminate` rồi `abort`. Kết quả là fail-fast `0xc0000409` tại `ucrtbase.dll+0x7f6fe`, tham số 7 (FAST_FAIL_FATAL_APP_EXIT).

Bản 1.0.4 chính thức sập giống hệt, cùng offset. Lỗi cũng xảy ra khi không có `--accept`, tức là `--accept` không liên quan. Không cần nhánh sửa và không có patch rc nào gây lỗi.

## Tái hiện tối thiểu (HST3, profile mới mỗi lần, client `min_uno.py`: kết nối, lấy Desktop, mở Writer, terminate)

| Ảnh cài | Biến môi trường truyền cho soffice | Chế độ | Kết quả |
|---|---|---|---|
| rc đã cài | sạch (xóa URE_BOOTSTRAP/UNO_PATH/PYTHONHOME/PYTHONPATH) | headless, SSH | Đạt, thoát 0 |
| rc đã cài | sạch | có giao diện (`remote.py hst3 ui`) | Đạt, thoát 0 |
| rc đã cài | như script tester (cả 4 biến, URE_BOOTSTRAP=`fundamentalrc`) | headless | Sập `0xC0000409`, không kết nối được |
| rc đã cài | chỉ PYTHONHOME / chỉ PYTHONPATH / chỉ UNO_PATH | headless | Đạt (cả 3 trường hợp) |
| rc đã cài | chỉ URE_BOOTSTRAP=`fundamentalrc` | headless | Sập `0xC0000409` sau khoảng 5 giây |
| 1.0.4 chính thức (`msiexec /a`, SHA256 c04fc8f0…) | chỉ URE_BOOTSTRAP=`fundamentalrc` | headless | Sập `0xC0000409`. Event 20:30:58: soffice.bin 1.0.4.10000, ucrtbase+0x7f6fe |
| rc (`msiexec /a`) | như trên | headless | Sập, cùng chữ ký |
| 1.0.4 và rc (`msiexec /a`) | cả 4 biến, URE_BOOTSTRAP=`fundamental.ini` | headless | Đạt cả hai |
| rc đã cài | URE_BOOTSTRAP=`fundamentalrc`, `--convert-to pdf`, không `--accept` | headless | Sập (event 20:32:23), không ra PDF |

Phép đối chứng `--convert-to` của tester thoát 0 vì nó chạy từ shell, không mang biến môi trường của script.

## Ngăn xếp (full dump qua WER LocalDumps tạm, PID 24432, ảnh rc)

- Exception thread: RaiseException (KERNELBASE+0x6055c) với ThrowInfo `mergedlo+0x5162488`. Giải mã ThrowInfo cho ra kiểu `DeploymentException`, kế thừa từ `RuntimeException` và `Exception`.
- Thông điệp trong heap: `component context fails to supply service com.sun.star.configuration.ReadWriteAccess of type com.sun.star.configuration.XReadWriteAccess`.
- Chuỗi CALL đọc từ dưới lên: `soffice.bin main` → `mergedlo+0x14ed000` (soffice_main, có các chuỗi `LIBO_TEST_DESKTOP` và `LO_RUNNING_UI_TEST`) → `0x2422840`/`0x24223f0` (svmain, có `LO_LEAN_EXCEPTION`) → gọi ảo `[rax+0x30]` (`mpApp->Init` = Desktop::Init) → `0x14d1e00` → `0x14d7ea0` → `0x4f41d0` → `0x4f3be0`. Hàm cuối là constructor sinh tự động của `ReadWriteAccess::create`, tham chiếu chuỗi "component context fails to supply service". Nó được gọi qua `comphelper::detail::ConfigurationWrapper`, tức là một lệnh `officecfg::…::get()`.
- Mã upstream `desktop/source/app/app.cxx:482-520`: chỉ `InitApplicationServiceManager()` nằm trong `try/catch(css::uno::Exception)`. Các lệnh `officecfg::Setup::Office::OfficeRestartInProgress::get()` và SafeMode phía sau nằm ngoài khối đó. Vì vậy ngoại lệ không được bắt, và hộp thoại "The application cannot be started" cũng không bao giờ hiện. Đây là hành vi upstream, có từ trước 1.0.4.

## Dòng thời gian (giờ HST3)

- 17:24–17:40: chuỗi sập 1.0.4 (KERNELBASE+0x6055c, mã 0). Đây là của tác tử khác và không liên quan.
- 20:13:51: lần chạy UI của tester bị sập. Chữ ký trùng khớp với các lần tái hiện của tôi.
- 20:20:24: lần chạy headless của tester ghi `bad_module_info` 0xc0000409 (cùng loại fail-fast).
- 20:24:26, 20:29:00, 20:30:58 (1.0.4), 20:31:10, 20:32:23, 20:35: các lần tái hiện của tôi, cùng offset `ucrtbase+0x7f6fe`.

## Giả thuyết đã loại

- Do rc hoặc một patch gộp vào rc: loại, vì 1.0.4 chính thức sập giống hệt và rc chạy đạt khi môi trường đúng.
- Do `--accept`/URP: loại, vì `--convert-to` không có `--accept` vẫn sập khi gặp cùng biến môi trường.
- Do profile: loại, vì mọi lần chạy đều dùng profile mới và chỉ biến môi trường quyết định kết quả.
- Do PYTHONHOME/PYTHONPATH/UNO_PATH bị rò từ python.exe của bản cài: loại từng biến một, cả ba đều đạt.
- Do trộn hai ảnh cài (lỗi rò môi trường gặp ngày 19/11): không áp dụng, vì client và office cùng một ảnh.

## Sửa và phòng ngừa

- Script tester (`C:\hst-test\rc105\rc105-uno-checks.py`, không thuộc repo): xóa dòng `os.environ["URE_BOOTSTRAP"] = ...fundamentalrc`. `python.exe` của bản cài đã tự gán đúng `fundamental.ini`. Nếu cần giữ dòng này thì dùng `"fundamental.ini" if os.name == "nt" else "fundamentalrc"`. Ngoài ra nên truyền cho `Popen` một `env` đã xóa URE_BOOTSTRAP/UNO_PATH/PYTHONHOME/PYTHONPATH. Sau đó chạy lại các mục f, g, h, d, j–n.
- Trong repo, nhiều script `tests/runtime/*.py` vẫn cứng `fundamentalrc` (ví dụ `hst_gui.py:197`, `headless_office.py:21`, `check-vba.py:162`). Trên Linux thì đúng, nhưng chép sang Windows sẽ gặp lại lỗi này. Các script `check-mail-merge-word.py`, `check-sheets-1-0-3.py` và `citations_runtime_office.py` đã xử lý theo `os.name`. Đề xuất: gom vào một hàm dùng chung.
- Sản phẩm: có thể bọc toàn bộ `Desktop::Init` (hoặc riêng các lệnh `officecfg` đầu tiên) để hiện lỗi bootstrap thay vì abort. Đây là hardening upstream, không cấp thiết cho 1.0.5, nên tôi không làm.

## Dọn dẹp

- Khóa HST3 lấy lúc 20:22 (`agent=debugger-rc105-accept`) và đã nhả.
- Đã xóa: khóa registry WER LocalDumps tạm `HKLM\…\LocalDumps\soffice.bin`, `C:\hst-test\dbg105`, `D:\hst-test\dbg105` (gồm hai ảnh `msiexec /a` và dump).
- Không còn tiến trình soffice nào của tôi.
- Bản cài rc 1.0.5.100 trên HST3 giữ nguyên, không cài đè. `C:\hst-test\rc105` của tester không bị động tới.
- Không tạo worktree và không chạy build. Đã xóa `/data/hst-agents/debugger-rc105` (MSI 1.0.4, venv, dump).

Status: DONE
Summary: Lỗi do script thử gán URE_BOOTSTRAP vào tệp `fundamentalrc` không tồn tại trên Windows. Office sau đó ném DeploymentException (ReadWriteAccess) không được bắt trong Desktop::Init và abort với mã 0xc0000409. 1.0.4 chính thức sập giống hệt. rc chạy --accept bình thường, cả headless lẫn có giao diện, khi môi trường đúng. Không có patch rc nào gây lỗi và không cần nhánh sửa.
Concerns: Chưa giải thích được vì sao trong lượt của tester, client nhận được lỗi "bridge disposed" thay vì NoConnect. Có thể nó đã kết nối nhầm vào một soffice khác đang nghe cổng 2083 (PID 25900 dùng profile `rc105\profile`, chạy từ 20:18). Điều này không ảnh hưởng đến kết luận.
