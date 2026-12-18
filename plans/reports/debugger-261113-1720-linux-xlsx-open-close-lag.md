# Linux: .xlsx opens slowly and closing lags (CaramOS / WildOS) — root cause and fix for 1.0.2

Date: 2026-11-13/14 (Asia/Saigon). Branch `fix/linux-xlsx-open-close-lag` (worktree `/home/wt-linux-slow-xlsx`, base
`origin/rc/1.0.2-batch4` d071caa), pushed. Patch `patches/libreoffice/hst-gtk-menubar-lazy-build.patch` (last in the
series). Verified build: queue job `q261113-215807-9e3f` (commit f47ef28; the head 2a97c2e only rewords the patch
header) → `/data/hst-build-queue/out/q261113-215807-9e3f/HSTOffice_1.0.1_Linux_x86-64.deb`.
Tools, fixtures, raw results: `/data/hst-agents/linux-slow-xlsx/` (tools/, fixtures/, runs/, shots/).

## Tóm tắt (tiếng Việt)

- **Nguyên nhân chính (đã chứng minh bằng profile, đếm lời gọi và A/B):** trên Linux HST Office dùng giao diện GTK
  (gtk3). Mỗi lần mở tài liệu, lớp GTK dựng **toàn bộ thanh trình đơn kiểu cũ** (kích hoạt mọi trình đơn con, hỏi
  trạng thái mọi lệnh, tạo widget cho từng mục) dù giao diện ribbon của HST ẩn thanh này ngay sau đó; khi đóng tài
  liệu lại dựng thêm lần nữa chỉ để xoá ngay khi cửa sổ chuyển về Trung tâm khởi động. Trình đơn trên Windows/macOS
  và trình cắm X11 chỉ được dựng khi người dùng mở, nên không mất chi phí này. Lỗi gốc nằm ở mã thượng nguồn
  (giống hệt LibreOffice 26.8), HST làm lộ ra vì mặc định dùng ribbon.
- **Không phụ thuộc bản phân phối hay tệp:** lặp lại trên Ubuntu 22.04/24.04, Debian 12/13, Fedora 41; X11 và
  Wayland; môi trường kiểu CaramOS và kiểu WildOS; tệp 5 dòng cũng vậy. Với cùng máy, gtk3 mở chậm hơn trình cắm X11
  1,5–2,7 giây và đóng mất 1,0–1,7 giây (X11: 0,2–0,4 giây; Windows HST4: 0,40 giây).
- **Hai bản phân phối:** CaramOS 1.3.9 = Linux Mint 22.3 Cinnamon / Ubuntu 24.04, X11, GTK, Fcitx5 + Lotus, phông Be
  Vietnam Pro. WildOS = Debian 13 + KDE Plasma 6 chỉ chạy **Wayland**, Qt 6, lớp bảo mật Kicksecure; WildOS đặt
  `SAL_USE_VCLPLUGIN=kf6` cho cả phiên, HST không có trình cắm kf6 nên lùi về gtk3 (đã kiểm chứng).
- **Đã loại trừ:** at-spi/trợ năng, fcitx5, nhiều phông/phông tiếng Việt (phông TCVN3 `.VnTime` chỉ +0,6 giây khi
  mở), Wayland/X11, Skia, công thức chia sẻ (không phải lỗi tệp lớn), ghi tệp khi đóng (AutoRecovery, Phiên bản
  trước, recently-used.xbel, ảnh thu nhỏ, cổng D-Bus — không lời gọi hệ thống nào chặn > 50 ms).
- **Sửa (`hst-gtk-menubar-lazy-build.patch`):** trình đơn GTK chỉ được dựng khi thực sự hiển thị và khi cửa sổ đã
  hiện. Đo xen kẽ trước/sau trên cùng máy: **mở nhanh hơn 0,2–1,8 giây, đóng nhanh hơn 0,3–0,6 giây** (bảng 3); đã
  hết việc dựng trình đơn khi mở và khi đóng (đếm trực tiếp). Phần chênh còn lại so với trình cắm X11 (~1 giây mở,
  ~0,6 giây đóng trên máy chủ cũ) là chi phí rải rác của widget GTK, không còn điểm lãng phí lớn nào.
- **Kiểm thử:** unit test tĩnh + kiểm tra runtime AT-SPI (7/7 PASS trước và sau), tests/unit 1408 OK, fresh-apply 0,
  check-authored-lines 0 lỗi. Không ảnh hưởng Windows/macOS (chỉ sửa mã gtk3).
- **Tạm thời đến 1.0.2:** chạy HST bằng trình cắm X11 (`SAL_USE_VCLPLUGIN=gen`) — xem mục 6 và thư trả lời mẫu.

## 1. The two distributions (from their public build repositories)

| | CaramOS 1.3.9 (released 2026-11-12) | WildOS (Nov 2026) |
|---|---|---|
| Base | Linux Mint 22.3 Cinnamon, Ubuntu 24.04 "noble" | Debian 13 "trixie" |
| Desktop / session | Cinnamon, **X11**; SDDM | KDE Plasma 6, **Wayland only** (kwin-wayland); SDDM |
| Toolkit | GTK 3 (Cinnamon-Delight theme) | Qt 6 / KF6, Breeze GTK for GTK apps |
| Vietnamese | vi_VN, Asia/Ho_Chi_Minh, Fcitx5 + Lotus (gtk3/gtk4/qt5 frontends) | nothing special |
| Fonts | Be Vietnam Pro (UI font), Mint defaults | liberation, noto-core, noto-cjk, Carlito/Caladea |
| Office | LibreOffice removed; App Center offers ONLYOFFICE/WPS/LibreOffice Flatpak (HST not in the catalog: the user installed our .deb) | own "Write/Tables" = distro LibreOffice with kf6 plugin |
| Notable | — | `environment.d`: `SAL_USE_VCLPLUGIN=kf6` for every app; Kicksecure security-misc (AppArmor, no hardened_malloc preload) |

Sources: github.com/VN-Linux-Family/CaramOS (config/hooks/live/0100-caramos-setup.hook.chroot, package-lists),
github.com/VN-Linux-Family/CaramOS-app-center (catalog.json), github.com/wildorigins/wildos (build/packages.list,
packages/wildos-office/environment.d/70-wildos-office.conf, packages/wildos-desktop/debian/control); Kicksecure
dependencies via apt-cache in a trixie container. HST's .deb ships only the `gtk3` and `gen` (X11) VCL plugins, so
both distros run HST on gtk3 (`/proc/<pid>/maps` in the WildOS-like container: gtk3 although kf6 was requested).
Neither distro configures a global menu.

## 2. Root cause (evidence chain)

1. Same machine, same 509 KB fixture, interleaved runs: gtk3 vs X11 (`gen`) plugin — open +1.7 s wall / +2.4 s CPU,
   close 1.19 vs 0.18 s (table 1). A 5-row workbook has the same close cost (1.33 vs 0.37 s); large fixtures
   (13 MB values, 60 sheets, 20k shared formulas) show a constant offset (+1.2–2.9 s open, +0.7–0.9 s close): the
   cost is in the UI, not the workbook.
2. perf, DWARF call graphs, symbolised build, sliced to the open/close windows (CLOCK_MONOTONIC):
   - open: `LayoutManager::implts_createMenuBar → MenuBarWindow::SetMenu → GtkSalMenu::SetFrame → UpdateFull →
     ActivateAllSubmenus` = 1.06 s (every submenu activated, `GetSlotState` for every command, clipboard query for
     Paste), then the Tabbed UI's `SfxNotebookBar::ShowMenubar → hideElement → ShowMenuBar(false)` destroyed the
     widget. The import itself (`ExcelFilter::importDocument`) was 0.79 s; under `gen` the menubar costs 0.12 s.
   - close (1.49 s): `ScDocShell::PrepareClose → SfxNotebookBar::CloseMethod → ShowMenubar(true) → SetDisplayable →
     CreateMenuBarWidget` 0.27 s for the closing document, ribbon teardown 0.17 s (gen 0.03), grid repaint 0.16 s,
     Start Center menubar 0.15 s; `PrepareClose` total 0.45 s (gen 0.03 s).
3. Call counts on the release build (LD_PRELOAD shim on `gtk_menu_bar_new_from_model`, batch4): open from the command
   line = full Calc menubar built; open from the Start Center = 2 builds; close = 3 builds (0.12 s for the dying
   document's menubar).
4. Windows HST4 (1.0.1 installed, same driver/fixture, n=4): to model 3.49 s, to interactive 3.83 s, close 0.40 s.

Upstream: identical code in LibreOffice 26.8 (`vcl/unx/gtk3/gtksalmenu.cxx`, sfx2 `SfxNotebookBar::CloseMethod`);
with standard toolbars the menubar is needed anyway, HST exposes the waste through its Tabbed default. Worth
upstreaming.

## 3. Timing tables (seconds)

Open = file on the command line (as a double-click) unless noted; TTI = main thread answers 3 probes < 100 ms;
close = File ▸ Close until the Start Center answers; dev server = 2.8 GHz Xeon E5 v2 (slow cores, shared, load 6–40),
so absolute values are higher than on a recent laptop; compare within a table.

Table 1 — before (HST 1.0.1 release / batch4), host Ubuntu 24.04, Xvfb X11, warm profile, interleaved medians

| variant | n | to model | TTI | CPU open | close | CPU close |
|---|---|---|---|---|---|---|
| gtk3 (default) | 3 | 5.25 | 6.22 | 6.51 | 1.19 | 1.14 |
| gtk3, ATK bridge off | 3 | 5.20 | 5.95 | 6.31 | 1.17 | 1.15 |
| gtk3, standard toolbars | 1 | 4.25 | 5.03 | 5.54 | 0.88 | 0.88 |
| X11 `gen` | 3 | 3.57 | 3.78 | 4.12 | 0.18 | 0.23 |
| `gen` + Skia | 3 | 2.46 | 2.67 | 3.10 | 0.28 | 0.31 |
| batch4 gtk3 / gen, quiet host (load 7) | 5 | 5.78 / 3.35 | 6.41 / 3.56 | 6.93 / 4.01 | 1.37 / 0.41 | 1.26 / 0.43 |
| **Windows HST4, 1.0.1** | 4 | 3.49 | 3.83 | – | 0.40 | – |

Table 2 — environment matrix, HST 1.0.1, containers (4 CPUs; first start = fresh profile, open only; others warm
medians n=3)

| environment | VCL | first start TTI | to model | TTI | close |
|---|---|---|---|---|---|
| Ubuntu 24.04 X11 | gtk3 / gen | 8.17 / 8.42 | 5.74 / 3.27 | 6.74 / 3.48 | 1.70 / 0.28 |
| CaramOS-like (24.04, Cinnamon env, fcitx5, Be Vietnam Pro, Noto+CJK) | gtk3 | 8.42 | 3.92 | 4.71 | 0.95 |
| same session, normal vs `.VnTime` workbook, interleaved | gtk3 | – | – | 5.36 / 5.98 | 1.05 / 1.13 |
| Ubuntu 24.04 + Orca-like AT-SPI client | gtk3 | 8.29 | 4.58 | 5.00 | 1.16 |
| Ubuntu 24.04 + global-menu registrar (Unity mode) | gtk3 | 7.50 | 3.36 | 4.01 | 0.65 |
| Ubuntu 24.04 Wayland (weston headless) | gtk3 | 8.93 | 7.42 | 8.16 | 1.75 |
| Debian 13 X11 | gtk3 / gen | 9.94 / 10.35 | 4.58 / 2.58 | 5.36 / 2.78 | 1.18 / 0.22 |
| WildOS-like (Debian 13, Plasma env, `SAL_USE_VCLPLUGIN=kf6`, Breeze, Wayland) | gtk3 (fallback) | 8.24 | 4.38 | 4.77 | 1.05 |
| WildOS-like + registrar / + AT-SPI client | gtk3 | 8.42 / 8.79 | 3.88 / 4.81 | 4.54 / 5.02 | 0.69 / 1.38 |
| Ubuntu 22.04 X11 | gtk3 / gen | 10.62 / 5.39 | 4.74 / 2.60 | 5.37 / 2.81 | 1.03 / 0.23 |
| Debian 12 X11 | gtk3 / gen | 8.74 / 5.55 | 4.78 / 3.32 | 5.13 / 3.52 | 1.19 / 0.24 |
| Fedora 41 X11 (control) | gtk3 / gen | – | 4.99 / 3.26 | 5.85 / 3.47 | 1.04 / 0.16 |
| Large fixtures, host: values 13 MB / 60 sheets / 20k shared formulas (n=2) | gtk3 vs gen | – | 12.1/9.4/7.4 vs 9.2/7.7/6.2 | – | 1.02/1.49/1.63 vs 0.29/0.69/0.69 |

Table 3 — before (batch4 d071caa) / after (fix f47ef28), **interleaved** in the same session, warm medians

| environment, open path | n | to model | TTI | CPU open | close | CPU close |
|---|---|---|---|---|---|---|
| host Ubuntu 24.04 X11, command line | 5 | 4.52 → 4.22 | 5.17 → 4.64 | 5.51 → 4.82 | 1.34 → **1.08** | 1.24 → 1.09 |
| host Ubuntu 24.04 X11, from the Start Center | 5 | 4.18 → **3.11** | 4.49 → **3.78** | 8.33 → 6.15 (incl. start-up) | 1.64 → **1.09** | 1.60 → 1.06 |
| container Ubuntu 24.04 X11 | 5 | 4.93 → 4.45 | 5.86 → **4.81** | 6.37 → 5.47 | 1.48 → **1.09** | 1.44 → 1.08 |
| container WildOS-like (Plasma env, Wayland) | 5 | 5.33 → 5.16 | 5.99 → 5.76 | 6.60 → 6.08 | 1.59 → **0.98** | 1.62 → 1.08 |
| container Ubuntu 22.04 X11 | 5 | 6.37 → 4.70 | 7.10 → **5.30** | 7.32 → 6.12 | 1.87 → 1.95 | 1.65 → 1.87 |
| reference: X11 `gen` (batch4, quiet host) | 5 | 3.35 | 3.56 | 4.01 | 0.41 | 0.43 |
| reference: Windows HST4 1.0.1 | 4 | 3.49 | 3.83 | – | 0.40 | – |

Mechanism after the fix (call counts, release build): open from the command line and from the Start Center: **0**
menubar builds (batch4: 1 and 2); close: only the Start Center's own menubar, built from the idle after the switch
(batch4 also built the closing document's). Not interleaved (separate containers minutes apart, n=3, load drift):
Debian 13 X11 TTI 7.65 → 4.33, Debian 12 9.11 → 4.27, Fedora 5.72 → 5.08, CaramOS-like 5.54 → 4.79; close varied
±0.4 s either way there, which the interleaved runs above resolve (`runs/matrix-after.jsonl`, `runs/ctr-ab.jsonl`).

## 4. Hypotheses eliminated

| hypothesis | test | result |
|---|---|---|
| Accessibility (at-spi bridge, AT client) | `NO_AT_BRIDGE=1`; Orca-like pyatspi listener | no gain / within noise |
| Fontconfig fallback, many fonts, Vietnamese fonts | CaramOS font set + Noto CJK; `.VnTime` workbook interleaved | no penalty; `.VnTime` +0.6 s open only (upstream fallback) |
| Input method | fcitx5 running, `GTK_IM_MODULE=fcitx` | no penalty |
| Wayland vs X11, KDE env, kf6 request | weston headless; Plasma env | gtk3 penalty on both; kf6 falls back to gtk3 |
| Global menu (Unity) | own `com.canonical.AppMenu.Registrar` | faster (no GtkMenuBar widgets) — corroborates the widget cost |
| Skia | `SAL_ENABLESKIA=1` with gen | no difference; off by default on Linux |
| Shared-formula recalc (fix/large-file-open) | same workbook, per-cell formulas | 2.83 vs 2.66 s: **not the same cause** — nothing to hand over |
| Close-time I/O (AutoRecovery, previous versions, recently-used.xbel, thumbnails, portals, D-Bus) | `strace -f -T` of the close | only lock file, one xbel rewrite, registry pack, temp files; no syscall > 50 ms except waits |
| Clipboard owner delays | shim on gtk_clipboard_wait_* | 2 waits (49 ms) at open, 0 at close |
| hardened_malloc (WildOS/Kicksecure) | Kicksecure dependency tree | not preloaded |
| GnuPG probing | `strace -e execve` | gpgconf/gpg/gpgsm once per load (~0.5 s wall), upstream, Linux only; not fixed |
| First start | fresh profile | 7.5–10.6 s everywhere (profile + extension registration, Welcome), once per user |

## 5. Fix and regression checks

`hst-gtk-menubar-lazy-build.patch` (vcl gtk3: gtksalmenu.hxx/.cxx, gtkframe.cxx). Outside Unity (global-menu) mode,
`GtkSalMenu::SetFrame()` no longer runs `UpdateFull()` + `CreateMenuBarWidget()`; it marks the build pending. The
build (`BuildPendingMenuBar`, from `maBuildMenuBarIdle` or `FrameShown()`) runs only for a menubar that is displayable
**and** whose window is shown; `GtkSalFrame::Show()` calls `FrameShown()`. `ShowMenuBar(true)` of a never-built
menubar re-arms the idle; `ShowMenuBar(false)` (also via `MenuBar::ImplDestroy`), `DetachFromFrame()` and
`EnableUnity(true)` cancel it; F10 builds synchronously; the hierarchy idle rebuilds at once only a menubar that was
already built. Unity mode unchanged.

Two earlier versions were proven incomplete by the call-count shim and corrected before the verified build: (1) the
hierarchy idle, invoked from `Update()` when the D-Bus global-menu watch reports no registrar inside the load's
nested clipboard main loop, rebuilt the menubar; (2) the build idle itself can run in that nested loop before the
Tabbed UI hides the menubar → gated on the window being shown. A third idea (build at once when the window is already
visible, for the Start Center) was measured and rejected: it would rebuild the menubar when a file is opened from
the Start Center (that frame is visible), and the interleaved Start Center runs showed the close already improves.

Checks: `tests/unit/test_gtk_menubar_lazy_build.py` (static on the hunks) + full `tests/unit` 1408 OK (skipped=10) on 2a97c2e;
`tests/runtime/check-gtk-menubar-lazy-build.py` (AT-SPI, real gtk3 GUI: Tabbed UI — no menubar after open,
`.uno:Menubar` shows a complete one with 12 menus / 37–38 File items and hides it again, Start Center has its
menubar; standard toolbars — complete menubar after open): batch4 7/7, fix 7/7; `fresh-apply2.sh` → 0;
`check-authored-lines.py` → 0 failures. Commits: a3fc777, 4a46439, 2d68dc1, 7c8e9d8, f47ef28, 2a97c2e.

## 6. Workaround until 1.0.2, and draft reply

Optional, for users comfortable with a terminal: `SAL_USE_VCLPLUGIN=gen hst-office tep.xlsx` (X11 plugin; measured
close 0.2–0.4 s, open 1.5–2.5 s faster). Caveats: an info bar "Đang dùng điều khiển giao diện dự phòng" appears, the
look is not native, on Wayland it runs through XWayland (blurry on HiDPI), and Vietnamese input goes through XIM
(fcitx5 supports it; not tested here with Lotus).

Draft reply (Vietnamese, no third-party product names):

> Chào anh/chị, cảm ơn anh/chị đã báo lỗi rất cụ thể. Chúng tôi đã tái hiện được trên các bản Linux giống CaramOS
> (Linux Mint/Ubuntu) và WildOS (Debian, KDE Plasma): khi mở và đóng bảng tính, HST Office trên Linux mất thêm thời
> gian để dựng thanh trình đơn kiểu cũ (vốn đang ẩn dưới giao diện ribbon), dù tệp lớn hay nhỏ. Lỗi này không liên
> quan đến nội dung tệp và không làm mất dữ liệu. **HST Office 1.0.2** sẽ bỏ phần việc thừa này, nên mở và đóng
> bảng tính trên Linux nhanh hơn rõ rệt. Trong lúc chờ, nếu anh/chị quen dùng Terminal, có thể mở HST Office bằng
> lệnh `SAL_USE_VCLPLUGIN=gen hst-office` (có thể thêm tên tệp phía sau) để mở/đóng nhanh hơn; cách này dùng giao
> diện dự phòng (sẽ có một dòng thông báo phía trên bảng tính) — nếu gõ tiếng Việt không ổn, chỉ cần mở HST Office
> như bình thường. Nếu sau khi cập nhật 1.0.2 vẫn thấy chậm, anh/chị gửi giúp chúng tôi tệp mẫu (đã xoá dữ liệu
> nhạy cảm) qua Trợ giúp ▸ Báo lỗi cho HASON TECH.

## 7. Related work and remaining costs

- fix/large-file-open (shared-formula recalc): different cause; nothing to hand over. fix/docx-import-perf: unrelated.
- Remaining gtk3-vs-X11 gap after the fix (~1 s open, ~0.6 s close on the dev server): diffuse native-widget work
  (GTK CSS/style ~0.5 s at open, ribbon/sidebar/Start Center widget creation and teardown); no further single waste
  found (font-name box 0.06 s). Upstream-level work if pursued.
- Minor, not fixed: GnuPG probing on each load (~0.5 s wall, upstream); `.VnTime` font fallback (+0.6 s).

## 8. Harness notes

Tools (`/data/hst-agents/linux-slow-xlsx/tools`): `vn_office_xlsx.py` (fixture: payroll with shared formulas and
cached results, timesheet COUNTIF, lookup, SUMIF/VLOOKUP summary, merged cells, styles, PNG logo, chart; `--font
.VnTime`, `--no-shared`), `measure_open_close.py` (driver, HST's python, Windows-capable, `--via-startcenter`,
`--open-only`), `ab.sh`, `ctr.sh`/`ctr-session.sh`/`matrix.sh`/`matrix-after.sh`, `ctr-ab.sh` (both builds in one
container), `at-listener.py`, `appmenu-registrar.py`, `shim/clipwait.c`, `shim/mbtrace.c`. Pitfalls: other agents kill
`soffice.bin` by name on the dev server (random exit 137) → renamed symlink; HST's `program/python` wrapper leaks
`URE_BOOTSTRAP` into child offices; fresh profiles show the Welcome dialog (seeds dropped) → first starts timed for
the open only; separate containers minutes apart drift by ±0.4 s → interleave. Cleaned up: my Xvfb, containers,
test images and pulled base images (kept `ubuntu:24.04`, used by another container); HST4 left without my offices.

## Unresolved questions

- The user's actual workbook and machine are unknown; absolute gains on a modern laptop will be smaller in seconds
  but similar in proportion. If 1.0.2 still feels slow there, a sample file would help.
- WildOS/CaramOS were emulated (base packages, session variables, fonts, IME, Wayland), not run from their ISOs.
- Ubuntu 22.04 container close did not improve in the interleaved run (1.87 → 1.95, n=5) while the three other
  interleaved sets did; not explained (GTK 3.24.33 vs .41 differences are possible).
- Typing Vietnamese with Lotus under the `gen` workaround (XIM) was not tested.

Status: DONE_WITH_CONCERNS
Summary: Root cause proven: on Linux the GTK VCL plugin eagerly builds the hidden native menu bar on every document
open and again on close (upstream behaviour exposed by HST's Tabbed default); `hst-gtk-menubar-lazy-build.patch`
removes those builds and, interleaved on the same machine, opens 0.2–1.8 s and closes 0.3–0.6 s faster in most
environments.
Concerns/Blockers: Linux stays ~1 s (open) / ~0.6 s (close) behind the X11 plugin and Windows on the dev server
because of diffuse GTK widget costs; 22.04 close unchanged; no Windows impact (gtk3-only code).
