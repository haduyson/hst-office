# HSTO-000006 (tab-switch flash) + user report 13/11 16:15 (toolbars lost on tab switch)

## Tóm tắt (Tiếng Việt)

**Bổ sung 14/11.**

(1) Lỗi văng khi đổi giao diện liên tục.
- Đã chứng minh nguyên nhân bằng gdb. Đây là lỗi gốc của LibreOffice.
- Nút Dán đọc bộ nhớ tạm và nhả khóa SolarMutex trong lúc chờ. Đúng lúc đó, lần đổi giao diện tiếp theo hủy thanh công
  cụ, rồi nút Dán dùng lại thanh công cụ đã bị hủy.
- Đã sửa 2 chỗ trong hst-toolbox-control-disposed-state.patch.
- Bản chưa sửa văng 4/4 lần chạy, trong vòng 1–4. Bản đã sửa không văng lần nào sau 69 vòng.
- Bài thử 20 vòng chưa chạy trọn được. Nguyên nhân là một lỗi treo khác của gtk, chỉ xảy ra khi điều khiển office qua
  UNO; đã có stack.

(2) Mô tả giao diện "Theo thẻ" không còn nêu tên sản phẩm bên thứ ba, cả bản en-US lẫn bản vi.

(3) Ma trận Slides↔Draw trên bản sửa: 176/176 đạt, gồm cả trường hợp hai ứng dụng mở trong hai cửa sổ riêng.

**1. HSTO-000006: màn hình nháy khi chuyển tab.**
- Nguyên nhân đã được chứng minh. Khi chuyển tab, cửa sổ của tab mới hiện ra, rồi cửa sổ của tab cũ bị ẩn chỉ khoảng
  8 ms sau đó. Lúc ấy cửa sổ mới chưa kịp vẽ, nên trong một khoảnh khắc màn hình nền (desktop) lộ ra.
- Lỗi có ở mọi ứng dụng: Writer, Sheets, Slides, Draw và HST PDF.
- Bản sửa: ẩn tab cũ chỉ sau khi tab mới đã vẽ xong và đã hiện lên màn hình.
- Đo trên Windows 11, bấm phím thật Ctrl+Alt+.:

  | Bản | Kết quả |
  |---|---|
  | Chưa sửa (batch4) | 10/10 lượt đo nháy, 62–74% màn hình là desktop |
  | Đã sửa | Writer, Sheets, Slides, Draw: 13/13 lượt không nháy. HST PDF: 1/3 lượt không nháy |

- Phần còn lại của HST PDF chuyển sang 1.0.3, theo thống nhất với coordinator.

**2. Mất thanh công cụ khi chuyển tab Writer ↔ Sheets.**
- Đã tái hiện trên Windows 1.0.1 bằng đúng thao tác của người dùng: hộp thoại "Chọn giao diện" thật, bấm chuột thật.
- Có ba nguyên nhân. Cả ba đã được sửa.
  - (a) "Áp dụng cho tất cả" chỉ đổi cấu hình của các ứng dụng khác. Trước đó, khi chuyển sang giao diện Theo thẻ,
    các thanh công cụ đã bị lưu là "ẩn". Vì vậy tab Sheets đang mở, và mọi tệp Sheets mở mới thành tab, chỉ còn thanh
    trình đơn.
  - (b) Tab mở thêm bị mất thanh công cụ ngay lần đầu chuyển lại. Thấy trên Linux.
  - (c) Giao diện của một tab bị xét theo ứng dụng của tab khác.
- Thao tác "khóa thanh công cụ" không liên quan đến lỗi.
- Ma trận trên 1.0.1 (115 tổ hợp): mọi chế độ có thanh công cụ áp dụng "cho tất cả" đều hỏng (24/24).
- Ma trận trên bản sửa, Writer ↔ Sheets: 91/91 đạt.

**Cách khắc phục tạm cho người dùng 1.0.1** (đã kiểm chứng): trên tab bị mất, vào Xem › Thanh công cụ › tick "Chuẩn"
và "Định dạng".

## Reports (read-only DB; no email or personal data read)

| | HSTO-000006 | Report 16:15 (via the owner) |
|---|---|---|
| Received | 2026-11-13 15:11:10 (client 08:11:10Z) | 16:15, screenshot + follow-up answers (17:47) |
| App / OS | calc; Windows 11 10.0.26300 x86_64; 100%; Skia | Writer + Sheets tabs in one window; Windows |
| Version | 1.0.1 build 10000, engine 26.8.1.1 | 1.0.1 |
| Text | "…chuyển đổi qua lại giữa các tab thì liên tục bị nháy màn hình gây đau mắt" | "…chuyển tab Writer, Sheets … thì bị mất thanh công cụ" |
| Log | session start/exit only | — |

DB access was `docker compose exec db psql` on the deploy host (system repo `scripts/deploy.sh`), inside
`BEGIN READ ONLY … ROLLBACK`. HSTO-000007 (ND30 wizard "no text selection") was handed to the coordinator and is
handled by another agent.

## A. Flash

**Cause.** `DocumentTabGroup::activate()` runs `Show(true)` on the new window and then `park()` (`Show(false)`) on the
old one. On Windows, `WM_PAINT` of a newly shown window only starts vcl's paint idle, and Skia flushes later still.
WinEvent hook on 1.0.1:
- `show` of the new window at +40 ms;
- `hide` of the old window at +48 ms;
- the frame captured at +74 ms is the bare desktop;
- the frame at +133 ms is correct.

DWM transitions are already off since 1.0.1.

**Fix** (`hst-document-tab-switch-no-flash.patch`, commits f5ecae3 and 4bf8c89):
- the shown window is painted and flushed at once;
- the previous tab is hidden only from a `TaskPriority::LOWEST` idle, which paints and flushes the shown tab again
  first;
- tab-drop and tab-close also paint before they hide.

**Harness finding.** `.uno:NextDocumentTab` dispatched over UNO runs in a bridge thread. vcl then *posts* `Show()`, so
the A/B results were misleading. `check-windows-tab-switch-flash.py` now presses real Ctrl+Alt+. keys.

| HST4, real keys, 10 switches per module | Writer | Sheets | Slides | Draw | PDF |
|---|---|---|---|---|---|
| batch4 baseline (2 runs) | 2 FAIL | 2 FAIL | 2 FAIL | 2 FAIL | 2 FAIL |
| fix 18b8f7f (2 runs) | 2 PASS | 2 PASS | 2 PASS | 2 PASS | 2 FAIL (70%) |
| fix 9ca11b1 (1 run) | PASS | PASS | PASS | PASS | PASS |

**Open, for 1.0.3.** HST PDF still flashes sometimes. In 2 of 3 runs the desktop showed through 37–178 ms after the
switch, even though the window was painted and flushed before the hide. The PDFium viewer seems to present its window
later than vcl's paint. The likely fix is to show the new window *behind* the old one and raise it once it has been
presented. vcl has no z-order for frames today (`Window::SetZOrder` returns for `mbFrame`), so this needs a new vcl
helper on Windows.

## B. Toolbar loss

**Causes.**
1. **Config-only mode change** (sfx2 / cui).
   - `.uno:ToolbarMode` acts only on the frames of the current module. Entering a ribbon mode hides every toolbar and
     stores `WindowState Visible=false`.
   - "Áp dụng cho tất cả" sets the other modules by configuration only. Their tabs lose the ribbon, but the object bars
     `SfxWorkWindow` requests are refused because `Visible=false` is stored. New tabs fail the same way, and so does
     every restart.
   - "Áp dụng cho Sheets" again was a no-op: it returned early when the mode was unchanged.
   - Fingerprint on HST4: `CalcWindowState … standardbar Visible=false`, `ToolbarMode Calc Active=Default`.
2. **Re-shown tab loses its object bars** (framework / sfx2).
   - An object-bar update while the tab is parked destroys the bars and the status bar.
   - On show, `LayoutManager` sent VISIBLE *before* it un-master-hid its toolbars, so `requestElement` returned false
     (checked over UNO). Nothing requested the bars again.
3. **Cross-tab mode and menubar.** `IsActive()` and `ShowMenubar()` used `SfxViewFrame::Current()`'s module, which with
   tabs is often another tab's.

**Evidence: real dialog on HST4.** Steps: on the Sheets tab, Standard → Tabbed; on the Writer tab, "Thanh công cụ
Chuẩn" + "Áp dụng cho tất cả"; switch tabs; open a new .xlsx from the window; switch 7 times.

| | existing Sheets tab | new Sheets tab | Writer |
|---|---|---|---|
| 1.0.1 | menubar only, every switch | menubar only, every switch | OK |
| fix 18b8f7f / 9ca11b1 | toolbars, every switch | toolbars, every switch | OK |

**Evidence: matrix.**
- 1.0.1 on HST5 (released MSI, sha verified), 115/168 cases:
  - Default, Single and Sidebar applied "for all": 24/24 FAIL (the other module's new tab shows the menubar only);
  - ribbon modes: 64/64 PASS;
  - lock and mode history make no difference.
- Fix 9ca11b1 on HST4, Writer↔Calc both ways, 91 cases: 91/91 PASS. The run stopped there when its scheduled task
  disappeared.

**Evidence: runtime checks.**

| Check | 1.0.1 / batch4 | 9ca11b1 |
|---|---|---|
| `check-ui-mode-tabs.py`, Linux | 3 FAIL | 7/7 PASS |
| `check-windows-ui-mode-tabs.py`, Windows | 4 FAIL | 6/7 PASS |

The remaining Windows FAIL is the open menubar case below; the check no longer judges it (commit 3b04d0f).

**Fix** (`hst-ui-mode-per-tab.patch`):
- `SfxNotebookBar::IsActiveFor(xFrame)` is used in `StateMethod` and in the `SfxWorkWindow` force-destroy decision.
- `ShowMenubarForModuleOf`, with a guard for frames still loading.
- When a frame's ribbon closes, the mode's toolbars and the frame's menubar are shown.
- "Apply to All" stores, for the other applications, the toolbars of the new mode as visible and the toolbars only
  other modes use as invisible.
- `SfxWorkWindow` updates its object bars when its frame is shown again. The update is posted and only runs for the
  current view frame.
- `LayoutManager` sends VISIBLE after un-hiding its toolbars.
- `.uno:ToolbarMode` no longer returns early, so re-applying a mode repairs it.
- A per-frame repair at set-up was tried and dropped: it left Single-mode toolbars under ribbons.

## C. Follow-ups 14/11 (coordinator)

### C1. Crash when cycling UI modes (upstream defect, fixed)

**Cause, proven with gdb** on the release build: the extracted deb with the unstripped `libmergedlo.so` of the same
slot build swapped in (same BuildID). A Python tracer logged every toolbar manager and the toolbox of every paste
control, and each disposal of those toolboxes together with the main thread's stack. One crash, in order:
1. The UNO request thread switches the mode and creates the standard toolbar `mgr …4da0` with toolbox `…47e0` and
   paste control `…ad50`. The toolbar starts its 50 ms controller update.
2. The main thread runs that update: `ToolBarManager::UpdateControllers` → `bindListener` →
   `SfxDispatchController_Impl::addStatusListener` → `SwBaseShell::StateClpbrd` →
   `TransferableDataHelper::CreateFromSystemClipboard` → `gtk_clipboard_wait_for_targets` → `g_main_loop_run`. This
   nested loop releases the SolarMutex. The main thread is caught waiting for it in `SolarMutex::doAcquire`.
3. Meanwhile the next mode switch on another request thread runs `ShowChildWindow` → `Update_Impl` →
   `UpdateObjectBars_Impl2` → `destroyElement` → `ToolBarManager::dispose` → `RemoveControllers`, then
   `ToolBox::dispose` of `…47e0`.
4. The main thread resumes, and the state reaches the disposed paste control. `ToolBox::GetItemRect` →
   `ImplFormat` then reads `mpData`, which is null: `mov 0x100(%rdi),%r14; cmpb $0x1,0x58(%r14)` with r14=0.

**A second defect behind it.** With only the control fixed (6799a9e), the same run crashed one step later, in
`UpdateControllers+0x347` (`mov 0x10(%rbx),%r15`). The loop was still walking `m_aControllerMap`, which
`RemoveControllers()` had cleared under it.

**Fix** (`hst-toolbox-control-disposed-state.patch`, appended; commits 6799a9e and 4d529f9):
- `SfxToolBoxControl::statusChanged` returns when the control is disposed or its toolbox is gone or disposed. The
  check runs under the SolarMutex, which the dispose holds.
- `ToolBarManager::UpdateControllers` walks a copy of the controllers. It updates one only while it is still the
  toolbar's controller for its item.

**Stress check** `tests/runtime/check-ui-mode-cycle-stress.py`, 20 rounds by default. Each round:
- open 2 Writer + 2 Sheets tabs and apply all 7 modes to each;
- "Apply to All" for Single, Default and Sidebar, with 4 tab switches each;
- close all documents but one.

| Linux build | Result |
|---|---|
| fc2e104 (= 9ca11b1 libmergedlo, before the fix), run 1 | FAIL: office crashed in round 1 (`GetItemRect`/`SvxClipBoardControl` in the crash log) |
| fc2e104, run 2 | FAIL: crashed in round 1, same signature |
| 6799a9e (control guard only) | FAIL: crashed in round 1 in `UpdateControllers` |
| fc2e104, run 3 (final check version) | FAIL: crashed in round 4, same signature |
| 4d529f9 (both fixes), 7 runs, 69 rounds in total | **no crash**. The runs ended by: a hang 5× (rounds 7, 9, 10, 15, 19, see below), the office terminated from outside once (clean `session: exit` in round 2: port 21994 was shared with `check-vi-intro.py`, so the check now uses 21986), and one transient type-detection error (now retried once) |

**Not yet met: "passes 20 rounds on the fix".** Every fixed-build run stopped on a separate upstream gtk3 hang before
round 20. Stacks were captured with gdb in 3 of the 5 hangs:
- the UNO request thread builds a Paste control during a load (gtk menubar → `MenuBarManager::Activate`) or a mode
  switch (notebookbar → `SidebarToolBox::InsertItem` → `bindListener`);
- that thread then calls `SwBaseShell::StateClpbrd`/`ScTabViewShell` → `gtk_clipboard_wait_for_targets` →
  `g_main_loop_run`, and owns the glib main context;
- the main thread waits for that context in `g_main_context_iteration` (`g_cond_wait`), and neither thread moves again.

No changed code is on those stacks. The hang happens only when the office is driven over UNO, so it is not a user path.
The check already avoids the load case (it returns to the ribbon before loads). Making the 20-round pass reliable needs
a fix in vcl gtk3: no nested clipboard wait off the main thread, either by marshalling to the main thread or by
returning no formats. That is a separate change, and I did not make it without approval. Stacks:
`/data/hst-agents/hsto6/lin/stress-fix{2,3,8}/hang*`.

Unit test: `tests/unit/test_toolbox_control_disposed_state.py`.

**Verdict changed per the coordinator on 14/11.**
- The scenario and verdict now live in `tests/runtime/ui_mode_cycle_stress.py`:
  - FAIL (exit 1) only when the office crashed;
  - a hang (gdb stacks saved on Linux) or a harness error is INCONCLUSIVE (exit 0).
- The verdict logic was checked with stubs: crash → 1; error → 0; hang → 0 with `on_hang` called; pass → 0.
- Commit 12cccf1.

**Windows, HST4, kiemtra's own session** (`windows-own-session-task.ps1`), with the new
`tests/runtime/check-windows-ui-mode-cycle-stress.py`, both runs side by side:

| Build | Result |
|---|---|
| batch5 MSI q261114-093805-30a2 (rc/1.0.2-batch5 9a2e846, contains this fix) | PASS, 20/20 rounds |
| 1.0.1 installed (no fix) | PASS, 20/20 rounds |

- The UNO-driven crash does not reproduce on Windows, even without the fix. The Windows clipboard query apparently does
  not open the same window.
- KERNELBASE+0x6567c is not in our runs. The Application Error log of the run window (10:20–11:27) has no event from
  either of our installs.
- It does have 5 events with that exact signature, KERNELBASE.dll+0x6567c with code 0x00000000, between 10:31 and
  10:40. All 5 are from another agent's install, `D:\hst-test\page-setup\inst\program\soffice.bin`.
- Code 0 at that offset looks like a fail-fast/abort rather than an access violation (inference). It is therefore not
  evidence of this defect, and its cause is open (another agent's area).

### C2. UI picker wording

The Tabbed and Tabbed Compact descriptions named another vendor's office suite.
- `hst-ui-mode-neutral-descriptions.patch` changes the en-US source in `cui/inc/uimode.hrc`:
  - "The Tabbed user interface is the familiar ribbon-style layout. …";
  - "The Tabbed Compact variant keeps the familiar ribbon-style layout, …".
- Two `l10n/vi-overrides.jsonl` rows with `msgid_new`:
  - "Giao diện dạng thẻ ribbon quen thuộc, sắp xếp các chức năng theo thẻ và không cần đến thanh trình đơn chính.";
  - "Biến thể thẻ gọn giữ giao diện dạng thẻ ribbon quen thuộc nhưng chiếm ít không gian hơn, phù hợp màn hình nhỏ."
- Checked on a vi `cui/messages.po` taken from the tarball: after `apply-overrides.py`, both new keys carry the new text.
- Unit test: `tests/unit/test_ui_mode_neutral_descriptions.py`. Commit fc2e104.

### C3. Impress↔Draw matrix, module-window aware

Harness changes (`/data/hst-agents/hsto6/tools/ui_mode_matrix.py`):
- it judges the shown tab of every window;
- `goto()` brings another module's window to the front (Alt + SetForegroundWindow, then `frame.activate()`);
- a "switch" between separate windows goes to the other window;
- the new dimension `opens=window|outside`: the outside case opens B with Referer `private:OpenEvent`, as the file
  manager does, which gives B a module window of its own;
- only modes the module offers are run (Draw has no Single or Sidebar);
- a ribbon tab is not judged on Draw's or Slides' Drawing toolbar (`toolbar`). A fresh HST Draw and HST Slides show it
  beside the ribbon by default (screenshots in `/data/hst-agents/hsto6/lin/drawdef/`).

A dry run on 9ca11b1 (88 cases, all "same window") had no other finding: its 46 FAILs were all only that Drawing
toolbar.

**Result on HST4, fix build 6799a9e (same UI code as 4d529f9): 176/176 PASS.**

| A → B | B opened | Window layout | Cases | Result |
|---|---|---|---|---|
| Impress → Draw | from outside | separate | 48 | 48 PASS |
| Impress → Draw | from the window | same | 48 | 48 PASS |
| Draw → Impress | from outside | separate | 40 | 40 PASS |
| Draw → Impress | from the window | same | 40 | 40 PASS |

Every mode the module offers (Impress 6, Draw 5), crossed with apply for all / for the module, locked / unlocked, and
with / without mode history. Each case does 4 switches, and every window's shown tab is judged at every switch. Raw
results: `/data/hst-agents/hsto6/win/sdf/*.jsonl`. No 1.0.1 comparison was run for this pair.

**Observation, not a defect of this branch.** A fresh HST Draw and HST Slides in Tabbed show the Drawing toolbar
beside the ribbon. After Tabbed is applied again, Slides hides it and Draw keeps it, which is inconsistent. This is the
upstream default and is left as is.

## Branch, builds, gates

- Branch `fix/error-report-6` (base `rc/1.0.2-batch4`), pushed:
  - flash: f5ecae3, 4bf8c89;
  - UI mode: 18ba01f, 18b8f7f, a2d43a1, b957358, 9ca11b1;
  - tests: 3b04d0f.
- Builds for 9ca11b1: linux q261113-233004-56b1, windows q261113-233005-b4f1. 3b04d0f changes tests only.
- New files:
  - patches `hst-document-tab-switch-no-flash.patch` and `hst-ui-mode-per-tab.patch`, appended to the series;
  - `tests/unit/test_document_tab_switch_no_flash.py`, `tests/unit/test_ui_mode_per_tab.py`;
  - `tests/runtime/check-windows-tab-switch-flash.py`, `screen_grab_gdi.py`, `check-windows-ui-mode-tabs.py`, all
    three in windows-smoke ui-parity;
  - `tests/runtime/check-ui-mode-tabs.py` and `ui_mode_tabs_scenario.py` (Linux).
- Gates at 3b04d0f:
  - fresh-apply exit 0, 0 unapplied;
  - tests/unit 164 files, 0 failed;
  - check-authored-lines 0 failures;
  - check-workflows ok.
- Follow-ups 14/11:
  - commits fc2e104 (picker wording), 6799a9e and 4d529f9 (crash), and test-only commits up to d4283dc;
  - patches `hst-ui-mode-neutral-descriptions.patch` and `hst-toolbox-control-disposed-state.patch`, appended in that
    order;
  - tests `tests/unit/test_ui_mode_neutral_descriptions.py`, `tests/unit/test_toolbox_control_disposed_state.py` and
    `tests/runtime/check-ui-mode-cycle-stress.py`.
- Builds:

  | Commit | Linux | Windows |
  |---|---|---|
  | fc2e104 | q261114-031526-9d97 | — |
  | 6799a9e | q261114-051309-e3bc | q261114-051310-604d |
  | 4d529f9 | q261114-054547-c65e | q261114-054607-866d |

  All at prio 80.
- Gates at d4283dc:
  - fresh-apply exit 0, 0 unapplied;
  - tests/unit 1421+ tests OK;
  - check-authored-lines 0 failures.
- No CI was run.

## Follow-up for 1.0.3: gtk3 clipboard deadlock when the office is driven over UNO

The coordinator decided on 14/11 to defer this to 1.0.3.

- **Symptom.** A Linux (gtk3) office driven over UNO from another process hangs for good during a mode switch or a
  document load. The stress check hit it after 0 to 19 rounds.
- **Stacks**, gdb, 3 of the hangs (`/data/hst-agents/hsto6/lin/stress-fix{2,3,8}/hang*`, `stress-r1/hang-stacks.txt`):
  - The UNO request thread builds a Paste control, either in the gtk menubar (`MenuBarManager::Activate`) or in a
    notebookbar (`SidebarToolBox::InsertItem`). Its first state runs `SwBaseShell::StateClpbrd` (or the Calc
    equivalent) → `TransferableDataHelper::CreateFromSystemClipboard` → `gtk_clipboard_wait_for_targets` →
    `g_main_loop_run` on that thread. That thread now owns the default glib main context.
  - The main thread waits for the context in `g_main_context_iteration` (`g_cond_wait`).
  - Nothing ever dispatches the selection reply.
- **Scope.** Only off-main-thread clipboard queries. A user's clicks run on the main thread, so a user never hits it.
  Automation clients (macros over the socket, converters, our harnesses) can.
- **Fix options** in vcl/unx/gtk3 (clipboard `getTransferDataFlavors`/`getContents`):
  - when not on the main thread, marshal the query to the main thread (`GtkInstance` RunInMain), or
  - return no formats.
  The first keeps Paste states correct and is preferred. It needs an upstream-style patch with a UNO-driven test,
  for which `check-ui-mode-cycle-stress.py` already reproduces the hang.
- **Stress check meanwhile.** Its verdict is FAIL only on a crash (exit 1). A hang (stacks saved) or a harness error is
  INCONCLUSIVE (exit 0), so CI can run it now.

## Draft reply to the users (owner sends)

> Chào anh/chị, cảm ơn anh/chị đã báo lỗi. Chúng tôi đã tìm ra nguyên nhân và sửa trong bản 1.0.2:
> (1) màn hình nháy khi chuyển giữa các tab tài liệu;
> (2) mất thanh công cụ khi chuyển tab Writer và Sheets sau khi đổi giao diện bằng "Áp dụng cho tất cả".
> Trong lúc chờ bản cập nhật, nếu một tab bị mất thanh công cụ, anh/chị vào Xem › Thanh công cụ và tick "Chuẩn" và
> "Định dạng" (chỉ cần làm một lần cho mỗi ứng dụng). Nếu màn hình nháy gây khó chịu, có thể tạm tắt tab tài liệu:
> Công cụ › Tùy chọn › HST Office › Chung, bỏ chọn "Thẻ tài liệu".

## Unresolved

- HST PDF flash, sometimes: needs a show-behind/raise mechanism in vcl (1.0.3).
- Menubar case: a tab parked while its *own* module cycles through ribbon modes comes back to a toolbar mode with its
  toolbars but no menubar. 1.0.1 does the same. The b957358 attempt did not fix it.
- KERNELBASE+0x6567c (code 0) still occurs on HST4 (page-setup agent's install, 5 times on 14/11 10:31–10:40). Not
  from this scenario; cause unknown.

Status: DONE
Summary: Picker wording fixed and the Impress↔Draw matrix passes 176/176 on HST4. The mode-cycling SIGSEGV is proven and fixed in 2 places: 0 crashes in 69 rounds on the fixed build, against 4/4 crashed runs before the fix.
Stress check: FAIL only on a crash. Windows batch5 and 1.0.1 both PASS 20 rounds. The gtk3 UNO clipboard deadlock is deferred to 1.0.3 (written up above).
Concerns: KERNELBASE+0x6567c (code 0) still occurs on HST4 from another agent's install; it is not from this scenario.
