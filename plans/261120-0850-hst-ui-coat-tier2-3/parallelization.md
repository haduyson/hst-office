# Bản đồ song song

Năng lực build: VM103 6 slot dùng chung (rc/1.0.3 ưu tiên 35/45, việc này prio 0), Windows chỉ build trên hst4, HST5 đang drain, HST1 chỉ để đo hiệu năng. Tối đa ~4 worker có build cùng lúc; Codex không chiếm slot khi chỉ vẽ/rà.

## Đồ thị phụ thuộc
```
01 ──┬── 02 ribbon ──────────┐
     ├── 03 backstage ───────┤
     ├── 04 thanh bên ───────┤
     ├── 05 thanh trạng thái ┤
     ├── 06 menu (+ đợt menu tầng 1) ┤
     └── 07 tab tài liệu ────┤
08 biểu tượng (bắt đầu ngay; tích hợp sau 03–06) ┤
09 kiểm kê (song song 01) ── 10 nới khoảng cách ── 11 A ─┐
                                                 ├ 12 B ─┤
                                                 ├ 13 C ─┤
                                                 └ 14 D ─┴── 15 tích hợp
```

## Các đợt chạy (ước tính lịch, bắt đầu khi chủ dự án duyệt kế hoạch)
| Đợt | Worker có build (≤4) | Không build / Codex | Ghi chú |
|---|---|---|---|
| W1 (ngày 1–2) | 01 (Claude) | 09 (Claude, chỉ chạy công cụ trên gói đã ghim), 08 phác thảo (Codex Astra) | 01 chặn tầng 2 |
| W2 (ngày 3–5) | 02, 03, 04, 05 | 08 vẽ SVG (Codex Astra), 09 rà chéo (Codex Sol) | Tệp không giao nhau (xem từng phase) |
| W3 (ngày 6–7) | 06, 07 (Codex Sol), 10 (Codex Astra) | 08 tích hợp (Claude) | 06 chờ đợt menu tầng 1 (~25/11) |
| W4 (ngày 8–11) | 11 A, 12 B, 13 C, 14 D | rà chéo chéo nhau | Bốn đợt `.ui` không giao nhau |
| W5 (ngày 12–13) | 15 | — | Đo HST1, bộ ảnh tổng, duyệt |

## Bắt buộc tuần tự
- 01 trước 02–07 (token, helper góc, khung CSS, công tắc).
- 09 → 10 → 11–14: phase 10 tạm sở hữu mọi `.ui` có hàng chật; các đợt chỉ bắt đầu sau khi 10 gộp.
- Đợt menu của tầng 1 → 06 (cùng `coat-menus.cxx`).
- 15 sau cùng; `series` và `.po` chỉ phase 15 sửa.

## Ranh giới tệp giữa các phase song song
- 02 ribbon: `HstRibbonPaint.*`, `toolbox.cxx`, `tabctrl.cxx`, `NotebookbarTabControl.*`, `css/ribbon.cxx`.
- 03 backstage: `sfx2/source/backstage/*`, `sfx2/inc/backstage/*`, `hstbackstage.ui`, `hstprintjobpanel.hxx`, `print3.cxx`, `css/backstage.cxx`.
- 04 thanh bên: `sfx2/source/sidebar/{TabBar,Deck,DeckTitleBar,PanelTitleBar,TitleBar,Panel,Theme,SidebarToolBox}.cxx`, `sfx2/uiconfig/ui/{tabbar,tabbarcontents,deck,panel}.ui`, `css/sidebar.cxx`.
- 05 thanh trạng thái: `vcl/source/window/status.cxx`, `svx/source/stbctrls/*`, `coat-statusbar.cxx`, `css/statusbar.cxx`.
- 06 menu: `menufloatingwindow.cxx`, `menuwindow.cxx`, `coat-menus.cxx`, `css/menus.cxx`, (tuỳ D4) `popupmenu/*.xml`.
- 07 tab tài liệu: `documenttabbar.*`, `documenttabgroup.cxx`, `css/doctabs.cxx`.
- 08 biểu tượng: `icon-themes-src/**` (Codex: `stage-frame/`, `frame-*.json`), `scripts/brand/*`.
- 11–14: danh sách `.ui` riêng mỗi đợt (xem phase); trang dùng chung chỉ thuộc đợt A.
- Tệp CppunitTest/makefile mới: mỗi phase một tệp riêng; `vcl/Module_vcl.mk`, `sfx2/Module_sfx2.mk`, `framework/Module_framework.mk` là tệp dùng chung → mỗi phase thêm dòng của mình trong patch riêng (xung đột chỉ ở mức một dòng; phase 15 hoà giải khi áp series nếu cần).
