# Treo khi đóng Writer: hộp thoại khôi phục rỗng, không đóng được (Windows 1.0.1)

Ngày 14/11/2026, giờ Việt Nam. Nhánh `fix/close-autosave-crash`, lấy từ `origin/rc/1.0.2-batch5`, đã push và đã vào
hàng train (linux + windows). Commit sản phẩm `dc26b1a0`, bản vá mới `hst-crash-handler-bounded-flush.patch`.
Bản dựng kiểm: Windows `q261114-162026-b451`, Linux `q261114-164234-ddab`.

## Tóm tắt (tiếng Việt)

- **Phiên bản của chủ dự án là 1.0.1.** Câu chữ trong ảnh là câu của 1.0.1 ("Do một lỗi, HST Office đã gặp sự cố…
  Các tệp tin sau sẽ được phục hồi"). Batch5 đã đổi câu này.
- **Nguyên nhân treo (đã chứng minh).**
  - Khi office gặp lỗi, trình xử lý lỗi (`Desktop::Exception`) ghi cấu hình xuống đĩa. Bước này phải chờ luồng ghi
    cấu hình (`configmgrWriter`) chạy xong.
  - Luồng ghi cần khóa cấu hình. Nếu lỗi xảy ra đúng lúc luồng chính đang giữ khóa này (đang ghi cấu hình, việc rất
    hay xảy ra khi đóng tài liệu), thì hai luồng chờ nhau mãi mãi.
  - Kết quả: hộp thoại vẫn hiện nhưng không phản hồi, bấm OK hay X đều không được, chỉ Task Manager tắt được.
  - Ở batch5 còn thêm một chỗ chờ như vậy ngay trong lúc lưu khẩn cấp: hộp thoại đứng ở "Tiến độ lưu".
- **Danh sách rỗng** vì lỗi xảy ra khi tài liệu đã đóng xong: đã kiểm bằng cách gây lỗi trước và sau thời điểm đó.
  Với "Thay vào đó tự động lưu tài liệu", nội dung đã được lưu vào chính tệp, nên **không mất dữ liệu**.
- **Chưa biết hàm nào gây lỗi trên máy chủ dự án.** Cần tệp kết xuất (dump) từ máy đó. Mọi đường đóng thông thường
  (khoảng 40 trường hợp, trên cả 1.0.1 và batch5) đều không lỗi trên HST4 và trên Linux.
- **Sửa:**
  - việc ghi cấu hình trong trình xử lý lỗi và trong lúc lưu khẩn cấp chỉ chờ tối đa 5 giây;
  - không mở hộp thoại khôi phục khi office đã đang thoát;
  - trên Windows, kết thúc tiến trình bằng `TerminateProcess` thay cho `exit(255)`;
  - tiêu đề hộp thoại đổi thành "Khôi phục tài liệu HST Office" (bỏ "1.0"), giống các hộp thoại khác.
- **Kiểm:**
  - Linux, cố ý gây lỗi đúng lúc đang giữ khóa cấu hình: bản cũ treo 2/2 lần (`lin-before.log`), bản sửa 3/3 lần
    thoát và mở lại được (`lin-after.log`), lần mở lại có đề nghị khôi phục tài liệu.
  - Windows HST4: bản 1.0.1 treo 1/6 lần. Bản sửa 10/10 lần thoát hoặc mở lại được, trường hợp tài liệu đang mở vẫn
    khôi phục được.

**Cách tạm cho chủ dự án đến bản 1.0.2:**
- Tài liệu đã được tự lưu vào chính tệp, nên không mất gì.
- Khi hộp thoại treo:
  1. Mở Task Manager, chuột phải vào HST Office, chọn "Tạo tệp kết xuất" (Create dump file).
  2. Gửi tệp .DMP cho chúng tôi.
  3. Sau đó bấm End task.
- Lần mở sau, nếu hiện hộp "Khôi phục tài liệu" trống thì bấm "Loại bỏ tất cả".
- Tắt tùy chọn "Thay vào đó tự động lưu tài liệu" không chắc tránh được lỗi.

## Repro matrix (HST4 Win11 23H2, kiemtra's own session; Linux Xvfb, batch5 deb)

The owner's settings were seeded into a fresh profile, or applied at runtime the way Options OK does (`runtimecfg`).
Synthetic .docx/.odt files. Close methods: WM_CLOSE to the Writer HWND (title-bar X of the last window, which
terminates), `.uno:CloseDoc` (File ▸ Close), and `.uno:CloseWin` (the tab ×). Raw logs:
`/data/hst-agents/close-crash/*.txt`, `/data/hst-agents/close-crash/*.log`.

| Case | 1.0.1 | batch5 | Linux batch5 |
|---|---|---|---|
| docx, 75 s (autosave stored in place, .bak created), close X / CloseDoc / CloseWin | exit 0 / Start Center / Start Center | same | same |
| same, settings applied at runtime | – | exit 0 | – |
| close fired at the moment the autosave writes `.bak` (race) | Start Center | – | – |
| changed after the autosave, X → "Lưu tài liệu?" → Lưu / Không lưu | – | exit 0 / exit 0 | Không lưu: exit 0 |
| new document, X → Không lưu | – | exit 0 | exit 0 |
| new document, X → Lưu → system Save As + EditProperty | not driven (IFileDialog ignored a posted WM_SETTEXT) | not driven | – |
| no backup / no user autosave / .odt default / special-character folder | exit 0 or normal prompt | – | normal |

The real trigger did not reproduce: none of these cases faults. Faults injected at chosen moments then
reproduced the hang:

| Injected AV on the main thread | 1.0.1 | batch5 | Fix build |
|---|---|---|---|
| document open (control) | dialog lists t.docx; OK → restart → recovery offered | same | same |
| 0.05–0.1 s after WM_CLOSE (before the document deregisters) | dialog lists t.docx, works | dialog works | – |
| the moment the Writer window is destroyed (runtime check, statistical) | **1/6 hung** (no window, never exits); 1 hang dumped | 0/10 | 0/10 hung (10/10 restarted) |
| Linux: inside a config commit, holding the configmgr lock (gdb, deterministic) | – | **2/2 hung**, OK → frozen "Tiến độ lưu" | 3/3 restart within 30 s, recovery offered |

## Root cause (evidence)

- **Windows 1.0.1 hang dump** (`/data/hst-agents/close-crash/dumps/hang.dmp`, raw stack scan with export symbols
  plus capstone disassembly: `tools/stackscan.py`, `tools/disas.py`, `dumps/hang-scan160.txt`):
  - The main thread runs `UnhandledExceptionFilter` → sal signal handler → `VCLExceptionSignal_impl` →
    `Desktop::Exception`. This was identified by its body: checks of `IsNoRestore`/`IsHeadless`, `nCategory != 2`,
    `IsInExecute`, then `impl_callRecoveryUI(true,false)`.
  - From there: `FlushConfiguration` (`XFlushable` query, then `flush()`) → configmgr `flushModifications` →
    `osl_setCondition` → `join` → `WaitForSingleObject`.
  - Thread `configmgrWriter` (salhelper::Thread) waits in `osl_acquireMutex`, called from configmgr code, i.e. for
    the configmgr lock.
  - Below the exception frame, the main thread was in `Desktop::shutdown` → `utl::ConfigManager::storeConfigItems` →
    `ConfigItem::Commit` → configmgr: it held the lock when it faulted.
- **Linux, batch5, deterministic** (`tests/runtime/fault-in-config-commit.gdb`): a fault after the first mutex
  inside `comphelper::ConfigurationChanges::commit` during the close. The emergency dialog is live. After OK the main
  thread waits under the signal frame (the HST `flushConfiguration` inside the emergency save), and
  `configmgrWriter` waits in `osl_acquireMutex`. Screenshot `lin-before/run-0/after-ok.png` matches the owner's
  frozen dialog.
- **Empty list:** the emergency list only holds registered documents. `OnUnload` deregisters them, so a fault after
  the close has already deregistered the document shows an empty list. Shown on Linux with SIGSEGV 0.3 s after X:
  empty. Before that point the list holds t.docx.
- **Ruled out:**
  - The owner's settings alone: no fault in any close path.
  - The UNO bridge: it keeps the office alive windowless after the last X. That was a harness artifact; dropping the
    bridge fixed it.
  - An AutoRecovery dispatch dropped during the emergency save: STOP still arrives in all non-deadlocked runs.

## Fix (`hst-crash-handler-bounded-flush.patch`, appended to the series)

- `desktop/source/app/app.cxx`:
  - `Desktop::Exception` flushes the configuration on a detached helper thread and goes on after 5 s.
  - Recovery UI only `if (!Application::IsQuit())`: after Quit, `Dialog::Execute` skips its loop and every document
    is closed.
- `framework/source/services/hstrecoverylist.cxx`: `flushConfiguration` is bounded the same way. Once one flush is
  stuck, later ones are skipped. The copies are written before any flush, so the emergency save still saves them.
- `sal/osl/w32/signal.cxx`: ActKillApp calls `TerminateProcess(…, 255)` instead of `exit(255)`. That `exit` ran the
  static destructors (including configmgr's `~Components` → flush → join) from inside the exception filter.
- `l10n/vi-overrides.jsonl`: the save and recover dialog titles become "Khôi phục tài liệu %PRODUCTNAME", matching
  the broken-file dialog. Checked in the built `svx.mo`.

## Verification

- `fresh-apply2.sh`: 0. `tests/unit`: 2099 OK (11 skipped). `check-authored-lines.py`: 0 failures. `clang
  -fsyntax-only` passes on app.cxx and hstrecoverylist.cxx. signal.cxx is Windows-only; it compiled in the Windows
  build.
- New checks:
  - `tests/unit/test_crash_handler_bounded_flush.py` (6 tests);
  - `tests/runtime/check-close-crash-handler-linux.py` (deterministic; before 2 FAIL, after 12/12 PASS);
  - `tests/runtime/check-close-crash-handler-windows.py` with `close_crash_windows.py` and
    `inject-main-thread-fault.ps1`. It is statistical: 1.0.1 1/6 hung; fix 12/12 PASS.
- Independent check by the HSTO-000012 debugger, with their own probe on HST4 and default save settings:
  - released 1.0.1: 8 of 22 runs hung with no window (owner settings: 1 of 7), and every forced end leaves the
    exact #12 record;
  - fix build: 0 of 6 hung; each run showed the emergency dialog and restarted after Enter.
  So HSTO-000012 is the same bug and gets this one fix.
- Build budget: one Windows and one Linux full build (the Windows build is needed for the Windows-only code). The
  first Linux job was cancelled and resubmitted at priority 35, as the coordinator asked.

## Notes

- The Windows check cannot place the fault inside the configmgr lock on purpose. I tried a debugger-based injector:
  with it attached, Windows skipped the office's exception filter and the process ended with 0xC0000005, so I dropped
  it. The Linux check is the deterministic one.
- On HST4, the welcome dialog appears on some fresh profiles even with `Welcome/Shown=true` seeded, and posted
  keys and WM_CLOSE do not close it. The harness ends it over UNO (`endExecute`).
- The owner's error-report DB could not be read: the deploy-host SSH command was denied in this session.

## Unresolved

1. Which function faults on the owner's PC. This needs their .DMP; batch5 and later also write `last-fault.txt`.
2. The Save + system Save As + EditProperty path on close was not automated (IFileDialog).
3. The recovery matrix for power loss and session end (the coordinator's second request) is not started yet. The
   code trace so far: vcl `WM_QUERYENDSESSION` → `SalEvent::Shutdown` → `Desktop::QueryExit` → `terminate()` with
   save prompts; `WM_ENDSESSION(TRUE)` is ignored (vcl salframe.cxx ~6026), so Windows ends the process right after.

Status: DONE_WITH_CONCERNS
Summary: The close hang is a crash-handler deadlock (configuration flush joins configmgr's writer, which waits for
the lock held by the faulted thread). Proven by a 1.0.1 dump and a deterministic Linux repro, fixed by bounded
flushes, no UI after Quit and TerminateProcess, and verified on Windows and Linux builds; the branch is in the train.
Concerns: the owner's own fault site is unknown without their dump; the power-loss/shutdown matrix is still to do.
