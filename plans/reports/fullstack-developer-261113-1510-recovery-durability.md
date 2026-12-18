# Sửa khả năng khôi phục tài liệu: danh sách khôi phục bền, lưu khẩn cấp, tài liệu chưa lưu

Ngày 13–14/11/2026 (giờ Việt Nam). Nhánh `fix/recovery-durability` (từ `origin/rc/1.0.2-batch4`), worktree
`/home/wt-recovery`. Bản kiểm cuối: Linux `q261114-042152-f91d`, Windows `q261114-042153-640e` (cùng mã sản phẩm
`0b7d134`; các commit sau đó chỉ sửa bộ kiểm thử). Đối chiếu với báo cáo
`plans/reports/fable52-261113-1415-recovery-audit.md`.

## Tóm tắt (tiếng Việt)

**Kết quả.** Tất cả 7 quyết định của chủ dự án đã làm trong 1.0.2, bằng 7 bản vá mới nối vào cuối
`patches/libreoffice/series` (không sửa bản vá cũ) cùng phần mở rộng và bản dịch.

- **Lưu khẩn cấp chạy được.** Nguyên nhân sập lần hai: phần mở rộng HST bật `faulthandler` của Python. Nó cài một
  ngăn xếp tín hiệu nhỏ, và trình xử lý sập của lõi chạy hộp thoại lưu khẩn cấp trên chính ngăn xếp đó, nên tràn sang
  vùng nhớ heap. Đã bỏ `faulthandler`. Nhật ký sập vẫn có dấu vết ngăn xếp, do lõi tự in. Kết quả: 5/5 lần SIGSEGV đều
  hiện hộp thoại, lưu được, khởi động lại, khôi phục được cả nội dung gõ **sau** lần tự lưu cuối, và giữ nguyên
  `hst-document-tabs.txt`. Trước khi sửa: 0/5.
- **Bản khôi phục đầu tiên đến sau khoảng 30 giây** kể từ lần sửa đầu (đo được 30,7 / 31,3 / 30,9 giây). Trước đây
  mất khoảng 3 phút.
- **"Tài liệu chưa lưu":** khi đóng mà chọn không lưu, bản khôi phục cuối được giữ lại 7 ngày, tối đa 500 MB (xóa bản
  cũ nhất trước). Mở lại từ Trang đầu, từ backstage, hoặc từ menu Tệp, kèm nút xóa. Đã thêm câu tương ứng vào
  `docs/PRIVACY.md`.
- **"Luôn tạo bản sao lưu" (.bak)** nay tắt theo mặc định. **Tài liệu lớn hơn 5 MB** vẫn tự lưu mỗi 10 phút.
- **Cắt điện:** chạy ma trận ext4/XFS/FAT × {Lưu, Lưu tệp 20 MB, tự lưu rồi cắt sau 1/3/10 giây}. Kết quả **15/15 ô**
  đều hỏi khôi phục, `registrymodifications.xcu` đọc được, tài liệu là bản cũ hoặc bản mới trọn vẹn. Trước khi sửa:
  6/15.
- **Hồ sơ hỏng** (tệp cấu hình 0 byte, cụt một nửa hoặc toàn byte 0): cài đặt được lấy lại từ bản sao trong
  `user/pack`, tệp hỏng được giữ lại để chẩn đoán, và người dùng nhận một thông báo. Kết quả 16/16 kiểm tra.
- **Ghi đè tại chỗ** (Linux khi tệp là liên kết mềm, macOS mọi lần lưu): nay ghi qua tệp tạm, fsync rồi đổi tên; giữ
  nguyên liên kết, quyền và thuộc tính mở rộng. Linux đạt 9/9 kiểm tra. strace cho thấy có
  `rename(".~hst-save-….tmp", "that.docx")`; bản cũ không có. Trên macOS chưa chạy: đã có workflow chạy tay
  `macos-save-replace-probe.yml` để kiểm trên runner macOS của GitHub (theo yêu cầu không chạy CI).
- **Hộp thoại khôi phục:** dùng thống nhất "khôi phục"; có cột "Tự lưu lúc"; di chuột lên tên tài liệu thì hiện đường
  dẫn gốc hoặc "Chưa lưu lần nào"; câu báo thành công và thất bại đã đúng với kết quả thật.

**Hai lỗi tự phát hiện khi kiểm trên bản dựng, đã sửa:**

1. Ghi cấu hình sớm có thể lưu cờ "đã xử lý" của lần tự lưu đang chạy. Khi đó lần khôi phục đầu bỏ qua tài liệu, và
   hộp thoại báo "Chưa khôi phục". Bản sửa bỏ các cờ chỉ có nghĩa trong một phiên khi đọc danh sách.
2. Hẹn giờ cho bản đầu bị bỏ qua vì tài liệu báo "đã sửa" trước khi bắt đầu đếm giờ, nên lúc 30 giây lúc 3 phút. Đã sửa.

**Windows (HST4, taskkill):** 13/13 kiểm tra đạt: bản đầu, kill ngay sau lần tự lưu, kill giữa lúc lưu tệp 20 MB, 5
tài liệu trong nhiều thẻ. NTFS không cắt điện được nên vẫn là phần chưa kiểm.

**Cần chủ dự án biết:** màn hình HST4 dùng chung. Có cửa sổ HST Office của phiên kiểm thử khác che hộp thoại của
mình. Bộ kiểm thử không bấm vào cửa sổ không phải của mình: nó chỉ đưa hộp thoại của chính nó lên trên cùng, và vẫn
không bấm nếu nút bị che. macOS chưa chạy được vì chưa có bản dựng macOS của nhánh này (theo yêu cầu không chạy CI).

## 1. Changes (English details)

New patches, appended in this order after `hst-windows-no-cli-uno.patch`:

| Patch | What |
|---|---|
| `hst-durable-file-helpers` | `comphelper/hstdurablefile`: `syncFile`, `syncParentDirectory` (Linux: `syncfs` on FAT/exFAT, where fsync of file + directory still left invalid cluster chains after a cut; directory fsync elsewhere), `writeFileAtomically` (same-dir temp, fsync, replace, dir sync). |
| `hst-profile-durability` | configmgr `closeAndRename` fsyncs before rename and the directory after; an empty/unparsable user `registrymodifications.xcu` is kept as `.hong-<time>`, restored from `user/pack` (`BackupFileHelper::tryPopRegistryModifications`) or reset, marker `.hst-repaired`; a profile lock with no IPC/host/user (empty after a power cut) is stale. |
| `hst-emergency-save-crash-log` | vcl prints "Fatal exception: Signal n" + backtrace (replaces what faulthandler gave the crash report). |
| `hst-recovery-durability` | AutoRecovery: synchronous config flush before deleting a superseded copy; `backup/hst-recovery-index.txt` (temp+fsync+rename) mirrors the list; at start index entries and orphan copies merge back into RecoveryList; backup sweep (>7 days, unreferenced); first copy due 20 s after the first change (+10 s idle = ~30 s); per-session flags (handled/postponed) dropped when reading the list; dirty-clock race at the first modify notification handled; "Tài liệu chưa lưu" store (7 days / 500 MB); tabs file frozen during emergency/session save, written atomically, rewritten after restore; AutoRecovery created before the desktop's recovery check. |
| `hst-unsaved-documents-entry` | Start Center button and backstage entry "Tài liệu chưa lưu". |
| `hst-save-atomic-replace` | sfx2: save temp `.~hst-save-<pid>-*.tmp` (recognisable, swept when the pid is dead and >10 min or >7 days); fsync source before replace, dir after; `replaceThroughTarget` for symlinks (Linux) and all files (macOS) keeping link, mode, owner, xattrs/ACL. |
| `hst-recovery-dialog-details` | Recovery dialog: "Tự lưu lúc" column, original-path tooltip, Vietnamese strings. |

Extension: `diag_crash.py` (faulthandler removed), `crash_signature.py` (first fatal block), `unsaved_store.py`,
`unsaved_dialog.py`, `profile_notice.py`, start-up chain step, `Addons.xcu` File menu entry, `StartupDefaults.xcu`
(`CreateBackup=false`), help page. `l10n/vi-overrides.jsonl`: 14 recovery dialog rows. `docs/PRIVACY.md`, `README.md`.
Workflow: `.github/workflows/macos-save-replace-probe.yml` (manual, run id input).

Root cause of the emergency-save double crash (3.4), proven with gdb (`rsp` inside `[heap]` at the second SIGSEGV)
and by disabling faulthandler (emergency save then wrote `untitled_001.odt` and restarted): faulthandler's
`sigaltstack` (small malloc'd buffer, SA_ONSTACK) is inherited by sal's chained handler, which runs
`Desktop::Exception`, the emergency dialog and a nested main loop on it.

## 2. Verification

- Fresh apply of the whole series against the pristine tarball: 0 (`fresh-apply2.sh`); `tests/unit`: OK (10 skipped);
  `scripts/check-authored-lines.py`: 0 failures; `clang -fsyntax-only` of every touched C++ file against
  `/data/hst-office-build/src/lo`.
- Linux runtime (Xvfb :197, as `hstbuild`, Vietnamese UI), final deb unless noted. Logs in
  `/data/hst-agents/recovery-fix/results/`:

| Check | Result | Log |
|---|---|---|
| kill -9 right after first copy (x3) | 3/3 PASS, copy at 30.7–31.3 s, text recovered | `b0b-kill-first.log` |
| kill -9 right after a later copy replaced the first (3.1) | PASS 5/5 checks (`6d54ebe`) | `b6d-kill-after.log` |
| SIGSEGV with Writer + Sheets in tabs, x5 (3.4, 3.8) | 20/20 PASS (`6d54ebe`) | `b6d-kill-emergency.log` |
| SIGSEGV while an extension Python modal is open (3.16) | PASS: emergency dialog, restart, text typed after copy recovered | `b0b-crash-in-python-modal.log` |
| Profile damaged empty/half/zeros (3.3, 3.15) | 16/16 PASS (`6d54ebe`) | `b6d-profile.log` |
| Unsaved documents keep/open/dialog/8-day prune (3.6) | 7/7 PASS | `b0b-unsaved.log` |
| Backup folder sweep at start (3.11) | old leftovers removed, young temp and `.bak` kept | `b0b-backup-sweep.txt` |
| Save over plain file and symlink (3.7, 3.14) | 9/9 PASS; old build 3 FAIL | `save-replace-*.log`, `strace-save-*.txt` |
| Power-cut matrix dm-flakey (3.2, 3.3) | 15/15 cells recovery offered, xcu readable | `pl-final.txt` vs `pl-before.txt` |

Power cuts ran only on a private 600 MB loop device + dm-flakey (`drop_writes`), never on the host file systems.

## 3. Before/after per audit row

Evidence paths are relative to `/data/hst-agents/recovery-fix/` (logs in `results/`).

| Row | Before (audit, old deb) | After (this branch) | Evidence |
|---|---|---|---|
| 3.1 kill -9 right after an autosave | entry named deleted copy, "Không thể phục hồi" | config on disk and index name the existing copy; latest text recovered | `b6d-kill-after.log` |
| 3.2 power cut 1/3 s after autosave (ext4) | no dialog (0 entries) | ext4/XFS/FAT 1, 3, 10 s: dialog, 1 entry, index 1 | `pl-final.txt` |
| 3.3 power cut after autosave/save (XFS) | xcu 0 bytes, settings silently reset | xcu intact in all 15 cells; if damaged anyway: restored from pack + notice | `pl-final.txt`, `b6d-profile.log` |
| 3.4 real crash (SIGSEGV) | second crash, nothing saved, 0/5 | 5/5 saved, restarted, both documents with post-copy text | `b6d-kill-emergency.log` |
| 3.5 kill before first autosave | first copy after ~3 min | first copy ~30 s after first change | `b0b-kill-first.log` |
| 3.6 close without saving | copy deleted | kept 7 days/500 MB, "Tài liệu chưa lưu" open/delete, privacy sentence | `b0b-unsaved.log` |
| 3.7 in-place overwrite (Linux symlink, macOS) | `ftruncate` + copy in place | temp + fsync + rename through the link; mode/xattr kept (Linux PASS; macOS: probe workflow, not run) | `save-replace-b6d.log`, `strace-save-b6d.txt` |
| 3.8 emergency save deletes tabs file | `unlink(hst-document-tabs.txt)` | file survives 5/5 | `b6d-kill-emergency.log` |
| 3.9 dialog wording | mixed terms, wrong success text, no time/path | consistent "khôi phục", correct texts, "Tự lưu lúc" column, path tooltip | `results/win-final/recovery-after.png` (in progress), `rt/kill/after/after-recover.png` (failure wording) |
| 3.10 kill during 21 MB save | `lu*.tmp` 21.5 MB left in the folder | temp named `.~hst-save-<pid>-*.tmp`, removed by the next save in the folder (dead pid, >10 min); original intact | `save-replace-b6d.log`, Windows bigsave |
| 3.11 kill during big autosave | 0-byte file, `lu*.tmp`, `.~lock` kept in backup | start-up sweep: 8-day-old `lu*.tmp`, `.~lock`, empty and unreferenced copies removed; young temp and `*.bak` kept | `b0b-backup-sweep.txt` |
| 3.12 `.bak` | on, 0-byte after power cut | off by default | `StartupDefaults.xcu` |
| 3.13 tabs file | in-place, stale names after recovery | temp + rename; rewritten right after recovery | patch-content unit test; file present after 5/5 emergency runs |
| 3.14 fsync order on save | rename before fsync, no dir fsync | fsync temp, replace, fsync dir (syncfs on FAT) | `pl-final.txt` bigsave cells |
| 3.15 damaged profile | silent reset | restore from pack + notice, damaged file kept | `b6d-profile.log` |
| 3.16 crash during Python start-up prompt | process died at once | emergency save works with a Python modal open | `b0b-crash-in-python-modal.log` |

## 4. Windows (HST4)

MSI `q261114-042153-640e` (admin install in `D:\hst-test\recovery\inst`), own profiles under
`D:\hst-test\recovery\run`, synthetic documents, run in the console session through `remote.py ui`
(`tests/runtime/check-recovery-kill-windows.py`). NTFS power cuts cannot be simulated; taskkill /F only.

The audit did not run Windows, so there is no old-MSI baseline. The "earlier" column is this branch at `7cad36b`.

| Scenario | Earlier build `7cad36b` | Final MSI |
|---|---|---|
| first: taskkill right after the first copy | PASS | PASS: copy within 45 s, dialog, text recovered |
| after: taskkill right after a later copy (3.1) | dialog shown, text not recovered (the "handled" flag bug, fixed in `6d54ebe`) | PASS 5/5: config + index name the existing copy, latest text recovered |
| bigsave: taskkill while saving a ~20 MB .docx (3.10) | PASS | PASS: valid zip, no temp left |
| tabs: five documents (Writer, Sheets, Slides) | PASS | PASS: five copies, all five recovered |

Total 13/13 (`results/win-final/run.log`, screenshot `results/win-final/recovery-after.png` showing "Tự lưu lúc" and
"Đã khôi phục"). The console of HST4 is shared: other test sessions kept HST Office windows open (for example a
maximised "Draw-a91.odg" window) and covered our dialog in the first run. The check never clicks a window that is
not its own. It now puts its own dialog on top (`SetWindowPos` TOPMOST on its own window only) and still refuses
to click when something covers the button. The first "first" run timed out connecting (180 s) while HST4 was busy
building; the rerun passed.

## 5. Residual issues

- NTFS power loss is untested (no way to cut power on HST4); the same flush/fsync code paths run there.
- macOS: atomic replace is code-reviewed and wired into a manual workflow, but not yet run on a Mac.
- Document-folder `.~lock.*#` files of a killed process stay until the document is reopened (upstream offers to take
  over the lock); only `backup/` is swept.
- The audit's other open items (network drives, full disk, USB removal, logout, Wayland) were out of this scope.

Status: DONE_WITH_CONCERNS
Summary: All seven owner decisions plus P1 wording and P2 3.10/3.11/3.13/3.14 are in 7 appended patches on fix/recovery-durability (product 0b7d134, tests 64574e4); Linux kill/emergency/profile/unsaved/save-replace checks and the 15-cell power-cut matrix pass, and HST4 taskkill checks pass 13/13.
Concerns/Blockers: macOS atomic replace is not run yet (needs a desktop-macos run of this branch, then the manual macos-save-replace-probe workflow); NTFS power loss is untestable on HST4; the shared HST4 console has other sessions' office windows.
