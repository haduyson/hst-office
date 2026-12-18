# macOS "Cập nhật ngay" không cài bản mới — chẩn đoán (12/11/2026)

## Kết luận

Root cause (proven): the owner's Mac ran the **old build's own update code** (1.0.0-beta.5, shown as "1.0.0"; the
1.0.0-test.1 drafts behave the same). That code calls a plain `Desktop.terminate()`. On macOS the Dock quick starter
vetoes it, so `terminate()` closes the windows and returns False. The code then treats this as "Cancel at a save
prompt" and kills the helper 45 ms after spawning it (`launch.cancel`). The office process **stays alive with no
window**. Nothing is installed, nothing is relaunched, no failure record is written, so the next start shows no message.
Reopening the app from the Dock or Finder just re-shows the same old process.

- The fix already exists: 67ca1cb (2026-11-10, `update_launch.quit_office` sets `SuspendQuickstartVeto`). It shipped in
  1.0.1 (15b5bea). Every build published before it lacks it: beta.5 5e49d28, test.1.mac f7bc59c and test.1 9b6c879
  (checked with `git merge-base --is-ancestor`).
- 1.0.1's own code installs correctly (probe phase B). The 1.0.1 dmg installs correctly through the helper (phase C).
- **Remaining impact:** Macs still on those older builds cannot update themselves. The broken code is on the client,
  so they need **one manual install of 1.0.1**. From 1.0.1 on, in-app updates work.

## Evidence: macOS runner probe

Setup: run 43190405227 (macos-15, arm64, macOS 15.8.2), branch `diag/mac-update-apply`. Probe files are
`scripts/macos/update-apply-probe.{sh,py}` and `.github/workflows/macos-update-apply-probe.yml`. It uses the published
dmgs, checked by sha256: beta.5 `0959c057…`, 1.0.1 `3b1850d6…`. The app is copied to `/Applications` the way a user
drags it, then opened via LaunchServices (GUI). The app's **own bundled** `update_install.launch_and_quit` runs
in-process on the main thread, as after the "Cập nhật ngay" answer.

| Phase | Installed → target | Result |
|---|---|---|
| A | 1.0.0 (beta.5 code) → 1.0.1 dmg | helper spawned at 09:21:00.314, `helper-cancelled` at .359. update.log: `Waiting for process 2224` → `Terminated: 15` → `Stopped before installing; the office stays open`. soffice 2224 still alive after 240 s, top windows 3→1. Bundle stays 1.0.0, no update-result.json, no relaunch. **This is the owner's symptom.** |
| C | helper only (main = 1.0.1 helper), 1.0.0 → 1.0.1 dmg | Process exited → attach → verify (codesign, team 74AT34P945, spctl) → stage → swap → `Installer exited with code 0` → relaunch. Bundle is 1.0.1 and the relaunched soffice runs from /Applications. |
| B | 1.0.1 code → beta.5 dmg (stands in for the next release) | The office exited within 1 s and the swap completed. Relaunched pid 12380, bundle version changed. **1.0.1's update path works.** |

Both dmgs: Notarized Developer ID, `spctl` accepted. No ticket is stapled to the inner .app, but the online notarization
check passes. On an offline Mac, `spctl` on the staged copy could fail. That would be logged and recorded, and the app
reopened, so it would not fail silently. Separate low-priority item.

Unit tests: `tests/unit/test_update*.py` (212) and `test_mac_app_location*.py` (15) pass on main. The `QuitOffice` test
covers the veto with a fake Desktop. The gap: before release, nothing ran the real "Cập nhật ngay" quit on a real Mac
GUI office. Earlier unit tests mocked `terminate()` → True.

## Hypotheses ruled out

- **Helper killed when the app quits** (launchd job / process group): ruled out. In phases B and C the helper
  (`start_new_session`) survives the quit and finishes.
- **No permission on /Applications (admin password prompt)**: ruled out for this symptom. A user-dragged bundle belongs
  to the user (runner:staff), so no prompt appears. A permission failure would also write update-result.json and
  reopen the app; the owner saw no reopen and no message at the next start.
- **Gatekeeper / notarization / codesign of 1.0.1**: ruled out. It passes on the runner (phases B and C).
- **App Translocation / second copy**: not the cause. The helper never reaches the swap. A second copy can still be
  checked on the real machine with `mdfind` (step 4 below).
- **Wait-for-exit on the wrong PID**: in-process `os.getpid()` is soffice's pid (2224 and 10687 match). The wait loop
  works (phase B).

## Timeline (owner, inferred, Asia/Saigon)

1. 12/11 ~06:10: latest-2.json stable=1.0.1 published with the macOS installers.
2. The owner clicks "Cập nhật ngay" on 1.0.0 (beta.5). Download and sha256 check pass ("Đã tải xong HST Office 1.0.1.
   Đóng HST Office để cập nhật?").
3. The owner confirms. The helper is spawned, `terminate()` is vetoed and the helper is killed within milliseconds. The
   windows close and the process stays.
4. The owner reopens the app. The same old process shows 1.0.0 again.

## Fix proposal

1. **Code:** already fixed on main and in 1.0.1 (67ca1cb). The diag branch needs no product change; it holds only the
   probe.
2. **Stranded Macs (priority 1, no code):** ask Mac users on beta or test builds to install 1.0.1 manually once. Put a
   line in the 1.0.1 notes and website: "Máy Mac đang dùng bản thử nghiệm: tải 1.0.1 và kéo vào Ứng dụng một lần;
   từ 1.0.1 trở đi cập nhật tự động hoạt động". Risk: none.
3. **Feed-level workaround (not recommended):** old and new clients read the same latest-2.json with the same
   `macos-arm`/`macos-intel` keys. Removing the macOS installers would also stop 1.0.1 from auto-updating. Splitting by
   request on the server is fragile. Reject unless many Macs are stranded.
4. **Prevention (priority 2):** make the probe (phase B, newest build's own code → a signed dmg) a macOS release gate
   in r1-auto before each release. It catches any regression in quit, helper, swap or relaunch on a real GUI office.
   Effort: small; the scripts exist.

## Owner verification (read-only, Terminal)

Mở **Terminal** (Ứng dụng ▸ Tiện ích ▸ Terminal), dán từng lệnh rồi nhấn Enter, chụp màn hình kết quả gửi lại:

1. Phiên bản đang nằm trong thư mục Ứng dụng:
   `defaults read "/Applications/HST Office.app/Contents/Info.plist" CFBundleShortVersionString`
   → nếu ra `1.0.0` thì bản cập nhật chưa được cài.
2. Nhật ký của trình cập nhật:
   `tail -n 20 ~/Library/Caches/HSTOffice/update/update.log`
   → nếu đúng nguyên nhân, sẽ thấy dòng `Waiting for process …` rồi ngay sau đó `Stopped before installing; the office stays open`, và **không** có dòng `Attaching installer image`.
3. Tệp đã tải về vẫn còn và không có tệp báo lỗi:
   `ls -la ~/Library/Caches/HSTOffice/update/`
   → thấy `HSTOffice_1.0.1_macOS_arm64.dmg` (khoảng 295 MB), không có `update-result.json`.
4. Máy có mấy bản HST Office:
   `mdfind "kMDItemCFBundleIdentifier == 'vn.hasontech.hstoffice'"`
   → bình thường chỉ có `/Applications/HST Office.app` (có thể thêm dòng trong thư mục Tải về hoặc /Volumes nếu còn tệp .dmg đang mở).
5. HST Office cũ có còn chạy ngầm không (chạy khi chưa khởi động lại máy):
   `pgrep -lf "MacOS/soffice"`
   → có dòng `/Applications/HST Office.app/Contents/MacOS/soffice` nghĩa là bản cũ vẫn chạy dù đã đóng hết cửa sổ.

Cách khắc phục cho chủ máy: nhấp phải biểu tượng HST Office trên Dock ▸ **Thoát** (hoặc ⌘Q). Tải bản 1.0.1 tại
office.hasontech.vn/tai/macos-arm, mở tệp .dmg, kéo HST Office vào **Ứng dụng** và chọn **Thay thế**. Mở lại, rồi vào
Giới thiệu để kiểm tra phiên bản 1.0.1. Từ 1.0.1 trở đi, nút "Cập nhật ngay" hoạt động bình thường.

## Artifacts

- Branch `diag/mac-update-apply` (pushed; not merged; main untouched). Probe runs 43188536075 (first try, failed to
  start) and 43190405227 (result). The first run's phases A and B did not start: `open` passed the driver's
  URE_BOOTSTRAP/PYTHONPATH on to the office (a known pitfall); fixed in the second commit.
- Local worktree /home/wt-mac-update removed after the report; the branch remains on origin.

## Unresolved questions

- Which exact build the owner had: 1.0.0-beta.5 or a 1.0.0-test.1 draft. Both lack the fix, so the conclusion is the
  same. Steps 1–2 above confirm it.
- How many Mac users are on beta or test builds, which decides whether option 2 is enough.
- Whether the inner .app should be stapled (offline Macs). Not related to this incident.
