# Báo lỗi #5 "Update không hoạt động" (Windows) — chẩn đoán 13/11/2026

## Tóm tắt (tiếng Việt)

- **Nguyên nhân (đã chứng minh trên máy Windows 11 thật):** khi bấm "Cập nhật ngay", HST Office chạy trình cập nhật
  (tập lệnh PowerShell) với cờ tiến trình `DETACHED_PROCESS`. Với cờ này, `powershell.exe` thoát ngay mã 0 và **không
  chạy tập lệnh**. HST Office vẫn tự đóng như bình thường, nên người dùng thấy: tải xong, bấm Cập nhật ngay, ứng dụng
  đóng, rồi không có gì xảy ra. Không cài, không mở lại, không có thông báo, và không có cả `update.log`. Người dùng phải
  gỡ bản cũ rồi tự tải bản mới, đúng như báo cáo mô tả.
- **Phạm vi:** mọi bản Windows có "Cập nhật ngay", từ beta.4 tới **1.0.1**. Máy 1.0.1 cũng **không tự lên được bản
  1.0.2** vì lỗi nằm trong mã của bản đang cài. macOS và Linux không bị lỗi này.
- **Lỗi thứ hai (UAC chạy nền) không tái hiện:** trên HST4 (Windows 11 23H2, UAC mặc định), yêu cầu quyền quản trị kiểu
  cũ (từ tiến trình ẩn) vẫn hiện hộp hỏi ngay trên màn hình bảo mật, không phải nút nháy trên thanh tác vụ. Việc xin quyền
  trước khi đóng vẫn được giữ, vì nhờ đó chọn "Không" thì HST Office vẫn mở và báo rõ.
- **Thử thật trên HST4 (13/11, 12:13–13:05):** đã thử toàn bộ luồng mới.
  - Hủy ở hộp hỏi lưu: không cài gì, trình cập nhật dừng, HST Office vẫn mở.
  - Đồng ý: cài xong bản thử 1.0.2 trong khoảng 80 giây, HST Office tự mở lại với quyền thường.
  - UAC mặc định: hộp hỏi hiện ngay (0,2 giây sau khi bấm), trên màn hình bảo mật.
  - Tìm thêm 2 lỗi trong bản sửa và đã sửa (`4752111`, `8d2cf47`): nhật ký và tệp báo lỗi do trình cập nhật tạo thì
    người dùng không đọc được; mã lỗi Windows đọc chưa chắc chắn.
- **Đã sửa** trên nhánh `fix/update-report-5`, commit mới nhất `8d2cf47` (gồm 1553572, 4752111, 8d2cf47; đã đẩy lên, chưa gộp, không chạy CI): bỏ `DETACHED_PROCESS`. Trên Windows, HST Office
  xin quyền quản trị **trước khi đóng**, khi nó còn là cửa sổ người dùng đang nhìn; nếu bị từ chối thì ứng dụng không
  đóng và báo rõ. Trình cập nhật chạy `msiexec` có ghi nhật ký riêng, rồi mở lại HST Office với quyền thường. Test CI
  giờ khởi chạy trình cập nhật đúng cách ứng dụng làm, nên sẽ bắt được lỗi này nếu tái diễn.
- **Máy chủ, feed và bộ cài không có lỗi**: manifest đúng, tệp MSI tồn tại, kích thước và SHA256 khớp, và nâng cấp MSI
  từ beta.4/beta.5 lên 1.0.1 qua CI đều đạt.
- **Phát hành:** đưa bản sửa vào 1.0.2. Lưu ý: các máy Windows đang chạy bản cũ (beta.4 tới 1.0.1) vẫn mang mã lỗi nên
  không tự cập nhật được; chủ sản phẩm đã quyết định **không** thêm ghi chú "cài thủ công" lên web hay ghi chú phát hành.

## Report #5 (read-only, personal data omitted)

| Field | Value |
|---|---|
| Received | 2026-11-13 08:51 (Asia/Saigon); client 01:51:01Z |
| Kind / app | user / Start Center |
| Version | 1.0.1, build 10000, engine 26.8.1.1, build ID 680 |
| OS | Windows 11 10.0.26300, x86_64, vi-VN, 125% scale, Python 3.13.15 |
| Text | "Tính năng update không động, phải gỡ bỏ app cũ, download bản update mới về" |
| Log | 3 lines: session start, exit, start at 01:49:43–44Z (the freshly installed 1.0.1); nothing about the update |
| Email | not given |

The report was sent from the manually installed 1.0.1, so it does not carry the failed attempt itself. The previous version
was a 1.0.0 beta. Its exact build is unknown, but every Windows build from beta.4 to 1.0.1 has the same code, so the
conclusion is the same. Access was a read-only `psql` on the system DB over the existing deploy SSH route, in a
read-only transaction, without reading the email column.

## Timeline (Asia/Saigon)

| When | Event | Source |
|---|---|---|
| 11-12 06:08 | latest-2.json: stable=1.0.1 with Windows MSI | `Last-Modified` of /update/latest-2.json |
| 11-12 / 11-13 | 7 + 1 in-app MSI downloads by beta.5 clients, 6 by beta.4 clients (windows-msi) | `hst_office_update_download_daily` |
| 11-13 | 6 beta.5 + 6 beta.4 Windows clients still checking | `hst_office_update_check_daily` |
| 11-13 ~08:49 | user's fresh 1.0.1 starts (after manual uninstall and install) | report log |
| 11-13 08:51 | report #5 | DB |

Downloads work, but beta clients keep checking from the old version, which fits "downloaded, never installed". These
counts are supporting evidence, not proof: beta clients send no install ID, so a success cannot be recorded for them.

## Root cause proof (HST4, Windows 11 23H2, HST's own `python.exe` 3.13.15, synthetic files under C:\hst-test)

1. **Spawn flags matrix:** a `.ps1` that only appends to a file, started with `subprocess.Popen` like
   `update_launch.spawn`:

   | creationflags | exit | script ran |
   |---|---|---|
   | `DETACHED_PROCESS|CREATE_NEW_PROCESS_GROUP|CREATE_NO_WINDOW` (shipped, 0x08000208) | 0 | **no** |
   | `DETACHED_PROCESS|CREATE_NEW_PROCESS_GROUP` | 0 | **no** |
   | `CREATE_NO_WINDOW|CREATE_NEW_PROCESS_GROUP` | 7 | yes |
   | none | 7 | yes |

   The results are the same with and without `-WindowStyle Hidden`.
2. **Exact shipped code:** beta.5's own `update_helper_cmd` and `update_launch` (from tag v1.0.0-beta.5) ran the real
   flow, with the parent process standing in for soffice.bin and exiting. Result: **no update.log at all**. With the fixed
   spawn, the helper outlives its parent, logs `Process exited`, then installs (dry run) and relaunches. The same script
   run from a console works, so the script itself is fine; the spawn kills it.
3. **Why CI missed it:** `tests/runtime/check-update-install-smoke.py` ran the helper with `subprocess.run` (no flags).
   The Windows smoke therefore passed while the real launch never worked. The docs also recorded that the Windows path had
   never been run for real. On HST4 the updated smoke reports **3 FAIL** with the old flags ("ran its script", "logged
   the installer command", "logged the relaunch"; exit is still 0) and **0 failed** with the fix.
4. On the user's PC we expect: no `update.log`, or one without any `Waiting for process` line, in
   `%LOCALAPPDATA%\HSTOffice\update\`, and the downloaded 1.0.1 MSI still there.

### Second defect: background elevation (documented by Microsoft; NOT reproduced on HST4, see end-to-end results)

- The helper calls `Start-Process msiexec.exe -Verb RunAs` after the office has exited. .NET Framework passes `hwnd` only
  when `ErrorDialog` is true (`Process.cs`: `if (startInfo.ErrorDialog) shellExecuteInfo.hwnd = ...`), so the request
  has no owner window. The caller is also hidden, with no window. A probe on HST4 confirmed this: `MainWindowHandle=0`,
  and the foreground window belonged to another app.
- Microsoft's guidance says such a request is a background elevation: "the elevation prompt will appear minimized on the
  taskbar and will blink… The user must click on the button". A decline or timeout fell into `catch`, which mapped it to
  `cancel`: no record, and a silent relaunch of the old build.
- HST4 cannot show UAC prompts (`ConsentPromptBehaviorAdmin=0`), and I did not change its policy. So where the prompt
  appears was **not observed**. The fix follows the documented foreground pattern anyway.

## Hypotheses eliminated

| Hypothesis | Verdict | Evidence |
|---|---|---|
| Feed or manifest wrong | ruled out | latest-2.json and latest.json fetched; beta.5's own `update_logic` on the live manifest selects 1.0.1 with a `windows` installer, for both 1.0.0-beta.5 (beta channel) and 1.0.0 |
| MSI missing or corrupt | ruled out | `/tai/1.0.1/HSTOffice_1.0.1_Win_x86-64_en-US_vi.msi` returns 200 with 234606592 B; sha256 `a522669c…e7e6` equals the manifest. Linux deb and both macOS dmgs return 200 with sizes equal to the manifest |
| MSI does not upgrade beta.4/5 | ruled out | Upgrade table correct; legacy reinstall rows present; no beta.5 file version is higher than 1.0.1's; windows-smoke 43028405602 at 9da89af (the 1.0.1 build) passed upgrade-from-beta4 and upgrade-from-beta5; HST4 upgraded 1.0.0→1.0.1 |
| Version comparison | ruled out | SemVer key; 1.0.0-beta.5 < 1.0.1 |
| Quick-starter veto (the macOS 1.0.1 fix) | not the cause | The Windows quick starter is off by default (the MSI does not set `QUICKSTART`); besides, the helper dies before the quit matters |
| Job object kills the helper | ruled out | The loader's job object only sets a memory limit, without KILL_ON_JOB_CLOSE |
| Smart App Control or 1603 | unlikely | It would block the manual install too, and a 1603 would have shown a message at the next start |

The Linux deb reproduction was skipped because the bug is Windows-only: the Linux helper uses `start_new_session`, has
no DETACHED flag, and its CI smoke passes.

## Fix (branch `fix/update-report-5`, from `origin/rc/1.0.2-batch2`)

- `update_launch.spawn`: Windows flags are now `CREATE_NO_WINDOW | CREATE_NEW_PROCESS_GROUP`, without `DETACHED_PROCESS`.
- New `update_elevate_windows.py`: `ShellExecuteExW("runas")` through ctypes. The owner window is the foreground window
  if it belongs to this office process. Answering No (1223) raises `ElevationDeclined`.
- `update_launch.elevate_and_quit`: starts the helper elevated, **then** quits. An office cannot stop an elevated
  process, so if the quit is cancelled at a save prompt the office writes `update-cancel`, and the helper sees it and
  stops.
- `update_install`: on Windows release builds, uses `elevate_and_quit` (the dry-run test mode keeps the unelevated
  spawn). `ElevationDeclined` keeps the office open and shows the new `err_elevation` text (vi/en) with Tải về.
- Helper template moved to `update_helper_scripts_windows.py` (module size limit). Changes: no `-Verb RunAs`, `msiexec …
  /l*v msi-install.log`, cancel marker in the wait loop, and relaunch through `explorer.exe`, so 1.0.2 does not run
  elevated. A start failure is now recorded as `install` instead of a silent `cancel`.
- `scripts/extension_content.py`: the new module may import `ctypes` only (no process or network modules).
- The smoke test starts the helper with `launch.spawn` and checks that it ran its script.
- `docs/UPDATE_INSTALL.md`: Windows row, no-record rule, test notes.

Verification:
- Unit and brand tests: 1429 pass (222 update tests, including the new `test_update_launch_windows.py`).
- `ci-quality.sh`: 182 commands; 1 failure, `check-ui-po-runs` (`hst-module-window-groups.patch` DetachDocumentTab),
  which also fails on the base branch.
- Linux smoke: 0 failed.
- On HST4:
  - `run_elevated` started PowerShell elevated, and the arguments with spaces arrived intact.
  - The `explorer.exe` relaunch from the elevated process ran at **Medium** integrity.
  - The cancel marker stopped the helper with no record and no relaunch.
  - The updated smoke passed with the fixed flags.

Not verified:
- Where the UAC prompt appears (the HST4 policy auto-approves).
- A real end-to-end MSI install through the new path: HST4 runs the owner's open 1.0.1, which I must not touch.

## Recommendations

1. **P0, release (owner/release session):** ship the fix in 1.0.2. Windows clients already installed (beta.4, beta.5,
   1.0.1) still run the broken helper, and no feed change can fix that. Owner decision 2026-11-13 11:42: no "install
   manually" note on the website or in the release notes.
2. **P0, before merge:** a real end-to-end run on Windows with the default UAC setting. The owner approved it on HST4 and
   HST5 (11:42). It is **not done yet**: HST5 is offline ("No route to host"), and on HST4 this session's permission
   system denied installing the batch4 MSI. See "End-to-end test status" below. Check: the prompt appears in front at
   "Cập nhật ngay"; No keeps the office open with the message; Yes installs the test MSI and reopens it not elevated;
   `msi-install.log` is written.
3. **P1, reply to the user:** ask for `%LOCALAPPDATA%\HSTOffice\update\` (file list and `update.log` if present). This
   confirms the prediction above; it is optional.
4. **P2, monitoring:** the update-success metric needs install IDs (1.0.1+). Watch 1.0.1→1.0.2 Windows
   download-vs-success after release; a gap is the alarm for this class of failure.
5. **P2, hardening (later):** have the elevated helper copy the MSI to an admin-only temp folder before the final hash and
   install. The MSI currently sits in a user-writable cache; this is not a regression.

## End-to-end test status (owner approval 11:42)

- HST5: unreachable (192.168.1.163:22, "No route to host").
- HST4, read-only state at 11:4x:
  - Owner office pids 9472/3128 run from `C:\hst-test\install\token-fix` with profile `C:\hst-test\docsign\owner-profile`.
    That is separate from the installed product and from the default profile.
  - Installed: "HST Office 1.0.1" 1.0.1.10000 `{651EAC8D…}`. Its source `D:\hst-test\msi\…` has since been
    overwritten (that file is now `{ECCB876F…}`), so a restore would use the release 1.0.1 MSI.
  - UAC: EnableLUA=1, ConsentPromptBehaviorAdmin=0, PromptOnSecureDesktop=0.
  - Batch4 MSI ready: `D:\hst-build\out\rc-1.0.2-batch4-67106e8\HSTOffice_1.0.1_Win_x86-64_en-US_vi.msi`, sha256
    `1c2fa41c…e549`, ProductCode `{03763352…}`, 1.0.1.10000. It contains the fix (67106e8 merges fix/update-report-5).
- Blocked: the first changing step, installing the batch4 MSI over the installed product, was denied by this session's
  permission system. Nothing on HST4 was changed (no install, no UAC change, no file written).
- Planned procedure, once permitted:
  1. Install batch4 with `/qn MSIRESTARTMANAGERCONTROL=Disable`, after refusing if any office from Program Files runs.
  2. Stamp `update_test_mode: true` into the installed `data/release.json`. This is the same stamp as
     `build-extensions.py --update-test-mode`, so `HST_UPDATE_TEST_URL` is honoured.
  3. Make a "to" MSI as a copy of batch4: ProductVersion 1.0.2.10000, new ProductCode and PackageCode, HST Upgrade rows
     moved to 1.0.2.10000, and REINSTALLMODE=amus to stand in for higher file versions.
  4. Serve the "to" MSI and a manifest from 127.0.0.1 on HST4. Sign the manifest with `sign-update-manifest.py
     --allow-test-urls`, the route `check-update-install.py` documents.
  5. Reset LastCheck in the default profile and start the Program Files office on a synthetic `.odt`, so the infobar shows
     "Cập nhật ngay".
  6. Leg "save-prompt cancel" (UAC unchanged): modify the doc, click through, then Hủy at the save prompt. Expect
     `update.log` "Stopped before installing" and no install.
  7. Leg "prompt" (UAC set to 5/1 inside try/finally, restored to 0/0 and verified):
     - Check that consent appears on the secure desktop (an input-desktop probe) right after the click.
     - The UAC secure desktop cannot be clicked by automation, so "No" would be simulated by ending consent.exe.
     - Also run the old-style hidden `Start-Process -Verb RunAs` probe, to show the background (blinking) placement of
       the defect.
  8. Leg "Yes" (UAC 0, auto-approve): full install, relaunch through explorer, then check the relaunched soffice.bin
     integrity, Uninstall shows 1.0.2.10000, `msi-install.log`.
  9. Uninstall the test product and install the release 1.0.1 MSI. Window-only screenshots restricted to the test
     office's PIDs, never the owner's.

### Preparation done (11:58–12:05, no GUI, no install, UAC untouched)

- "To" MSI `D:\hst-test\update-e2e\feed\HSTOffice_1.0.2_Win_x86-64_en-US_vi.msi`: a copy of batch4 edited with the
  Windows Installer COM API (`make-to-msi.ps1`). On Linux, msibuild failed to save its streams.
  - ProductVersion 1.0.2.10000, ProductName "HST Office 1.0.2", ProductCode `{A931E39C-D656-4578-8A18-916D29E90DAC}`,
    PackageCode `{88D1E0E5-11B5-44F6-B744-AD36633EBEB1}`.
  - HST Upgrade rows deleted and re-inserted at 1.0.2.10000. REINSTALLMODE=amus stands in for higher file versions.
  - sha256 `09c61710bea5ddfff17e3140c06d01c7c981d71afca7d4e0f568a2f60c6b0200`, 234250240 B.
- Test feed `D:\hst-test\update-e2e\feed\latest-2.json` + `.sig`: stable 1.0.2, Windows installer at
  `http://127.0.0.1:18765/…`, signed with `sign-update-manifest.py --allow-test-urls`. Checked: the code in this branch
  offers 1.0.2; a release (non-test) build rejects it ("installer windows: invalid URL").
- Scripts in `D:\hst-test\update-e2e\scripts`:
  - `feed-server.ps1`: TCP listener on 127.0.0.1:18765, so no URL reservation and no admin rights; stops on a
    `feed-server.stop` file or after 90 min.
  - `install-from.ps1`: records UAC, fetches and checks the release 1.0.1 MSI, installs batch4 quietly (refuses if an
    office from Program Files runs), and stamps `update_test_mode`.
- Still blocked: running `install-from.ps1`, which installs the MSI. The permission system denied it again after the
  owner's 11:56 rule. Not retried.
- Profile caution: after the "Yes" leg, the helper reopens HST Office through explorer **with the default profile**. If
  the owner's token-fix2 office is open on the default profile then, the reopened copy would join the owner's instance.
  That leg must run while no default-profile office is open.

### 12:07–12:20 progress

- 12:07 `install-from.ps1` ran:
  - UAC recorded (EnableLUA 1, CPBA 0, POSD 0); release 1.0.1 MSI downloaded to `D:\hst-test\update-e2e\restore`
    (sha256 matches).
  - Batch4 installed (exit 3010 because of an earlier pending reboot; no HST file is pending): product now
    `{03763352…}` 1.0.1.10000.
  - `release.json` stamped `update_test_mode: true`, with a backup in `D:\hst-test\update-e2e\backup`.
- GUI legs not started: the owner's token-fix2 office (pids 21984/20912, default profile) is still open. Not closed.
- Ready in `D:\hst-test\update-e2e\scripts`:
  - `leg.ps1` (`-Leg cancel|yes|prompt`): synthetic doc, real mouse clicks, window-only screenshots of the test office's
    PIDs only; it refuses while any other office is open.
  - `bg-probe.ps1`: the old background request.
  - `reset-from.ps1`: removes the 1.0.2 test product and reinstalls batch4.
  - `shot-pids.ps1`, `feed-server.ps1`.
- One command for the human legs: `/data/hst-agents/update-debug/e2e/prompt-legs.sh`. It sets UAC to 5/1 and arms a
  SYSTEM task that restores the recorded values after 40 min. A trap restores and verifies them on exit.

### End-to-end results (HST4, Windows 11 23H2, 12:13–13:05; HST5 not used: Smart App Control on)

Setup:
- "From" build: batch4 (67106e8, contains the fix) installed in Program Files, with `release.json` stamped
  `update_test_mode`.
- "To" build: the re-versioned 1.0.2.10000 MSI served by a signed local feed on 127.0.0.1:18765.
- "Cập nhật ngay" was triggered through the office's own `org.hst.office.update:Install` dispatch over UNO. UIA exposes
  none of VCL's buttons, so the infobar button cannot be clicked that way.
- The user's answers were real key presses and mouse clicks into the foreground window.
- Screenshots cover the test office's own windows only. The secure desktop cannot be captured.

| Leg | Result | Evidence |
|---|---|---|
| Cancel at save prompt (UAC 0) | **PASS**: Hủy clicked at 12:30:26.3; helper logged "Stopped before installing; the office stays open" at 12:30:27.0; office still open; elevated helper exited; marker consumed; product unchanged | update.log, `out/cancel/03-save-prompt-1.png` ("Lưu tài liệu?" with Lưu / Không lưu / Hủy) |
| Yes (UAC 0, auto-approve) | **PASS**: Enter at 12:33:53; office exited 12:33:54; `Installing with msiexec` 12:33:58; `Installer exited with code 0` 12:35:13; 1.0.2.10000 `{A931E39C…}` registered; relaunched soffice.bin **not elevated** (launcher soffice.exe not elevated); 5558 program files | update.log, msi-install.log ("success or error status: 0"), `out/yes/05-relaunched-1.png` |
| Prompt, Windows default UAC (5/1), unattended "No" | **Prompt in front**: consent.exe started 0.2 s after Enter (parent AppInfo svchost); input desktop **not accessible (secure desktop)** for the whole 4 s sampled; office still open after the answer | leg.log, consent-run1.log, `out/prompt/03-message-1.png` |
| Old-style hidden request (bg-probe), 5/1 | **Also in front**: the secure desktop came up within 1 s. The background (blinking) placement Microsoft describes did **not** occur here | bg-probe/probe.log, consent-run2.log |

How the prompt placement was told apart: from inside the user session, `OpenInputDesktop` fails while the secure desktop
(the prompt in front) is the input desktop and succeeds on the user desktop. A background request would leave the user
desktop as the input desktop while consent.exe runs.

The "No" was simulated by terminating only the consent.exe started after the run began, with the AppInfo service as
parent. That gives ShellExecuteExW error **0xFFFFFFFF, not ERROR_CANCELLED** (the .NET probe also got "Unknown error
(0xffffffff)"). The office therefore showed the generic `err_launch` message ("Không khởi chạy được trình cập nhật…")
instead of `err_elevation`, and stayed open. The `err_elevation` text for a real "No" (1223) is covered by unit tests
only.

UAC was set to 5/1 twice (12:40–12:59 and 13:00–13:04, the first run aborted on a script error of mine). Both times it
was restored to EnableLUA=1, CPBA=0, POSD=0 and verified, and the 40-minute fallback task was removed.

Fixes found by this test (on the branch, unit-tested, verified on HST4):
- `4752111`: the update folder is created with mode 0o700, which on Windows (Python 3.13) gives it an owner-only access
  list. Files made by the elevated helper are owned by Administrators, so the user's office could not read `update.log`
  or `update-result.json`, and the next-start failure message would never show. The helper now grants the folder owner
  explicit inherited access.
  - HST4, old helper: both files "Permission denied". New helper: both readable, and the record is deleted.
- `8d2cf47`: the ShellExecuteExW error code is now read with `use_last_error` and `ctypes.get_last_error()` (it was a
  separate `GetLastError` through `windll`), and handles have explicit types. Rechecked on HST4: elevation works, and
  arguments with spaces arrive intact.

Final checks: 1357 unit tests OK, update tests 222 OK, Linux smoke 0 failed, authored-lines 0 failures.

HST4 at the end:
- Installed: release 1.0.1 `{90698560-1440-446E-B57A-004BCFF3EE62}`; `release.json` without test mode; no office
  running.
- UAC: 1/0/0.
- Removed: the fallback task, `D:\hst-test\update-e2e`, the Admin update cache, and my scripts in `C:\hst-test\ps`.
- The owner's token-fix folders and processes were not touched.
- Profile note: the first (aborted) UIA run removed the HSTUpdate `LastCheck` / `SkippedVersion` items from the Admin
  default profile's `registrymodifications.xcu`, and its backup was overwritten by the rerun. The office rewrites
  LastCheck at its next check. The earlier SkippedVersion value, if there was one, is lost.
- The installed product was {651EAC8D…} before (a trial 1.0.1 build whose MSI no longer exists); it is now the release
  1.0.1.

Evidence (logs and screenshots): `/data/hst-agents/update-debug/e2e/evidence/`.

## Artifacts

- Branch `fix/update-report-5`, head `8d2cf47` (1553572 + 4752111 + 8d2cf47; pushed; no CI dispatch, not merged), worktree `/home/wt-update-fix`.
- Scratch `/data/hst-agents/update-debug/` (manifests, probe scripts, quality logs; the downloaded MSIs were deleted).
- HST4: every probe file and temp folder was removed; the owner's office (pids 9472/3128) was not touched.

## Unresolved questions

- The exact old build on the user's PC (beta.4 or beta.5). It does not change the conclusion.
- Whether consent auto-cancels a minimized background prompt. Irrelevant after the fix.
- Whether `explorer.exe <exe>` relaunch behaves the same with Explorer not running (unusual). The fallback is a manual
  open.
