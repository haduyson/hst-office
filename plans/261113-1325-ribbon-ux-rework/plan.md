---
title: "Ribbon UX rework (audit 13/11, P0+P1+P2) for 1.0.2"
status: in-progress
owner_decision: "13/11/2026 13:20"
branch: feat/ribbon-ux-rework (from origin/rc/1.0.2-batch4 d071caad9a), worktree /home/wt-ribbon-ux
sources:
  - ../reports/fable52-261113-1224-ribbon-ux-audit.md
  - ../261112-2312-ribbon-remediation/plan.md
---

# Ribbon UX rework

## Outcome and constraints
- Every audit row (sections 2–12, P0+P1+P2) is implemented or listed as "after merge" with its owner.
- Owner overrides: last tab stays "Phần mở rộng" (VN utility groups first, other HST groups, then one
  "Nhà phát triển" group for macro/controls/XML, no duplicates); "Macro" (never "Vĩ lệnh"/"Basic");
  "Trộn thư" (never "Phối thư"). Earlier decisions stay (banner 260–360 px proportional, 2-row bodies,
  sentence case, "Thanh trình đơn", "Đa phương tiện", no trailing "Tab ▾" blocks, contextual tabs last).
- Series is append-only; generated .ui patches come from generators run on a fresh tree.
- Not ours (apply after merge): Writer "Gửi thư" content (feat/mail-merge-ux), Sheets
  btnHstConvertTextToNumber (feat/sheets-convert-to-number; we keep its ids if we rewrite
  gdDataExamination), View "Tách ra cửa sổ mới" (module-windows), PDF signature placement box.
- Writer "Tham khảo" ▸ "Trích dẫn" group is ours (S0 13/11): replaces gdReferencesCitations with
  org.hst.office.vi:Citation{Insert,Reinsert,Bibliography,Style,Update,Library}, placeholder icons.

## Shared mechanism (new C++, phase 0)
| Audit row | Change | Patch / file |
|---|---|---|
| §2 groups collapsed with free room (P0) | regrow pass for every ladder: after select(), groups grow back in priority order (most used first) into the largest state that fits; collapsed groups reopen first | `hst-ribbon-ux-engine.patch` (vcl HstRibbonScaling.hxx `regrow()`, PriorityMergedHBox.cxx) + unit test driver |
| §2 collapse order by usage (P0) | `priority` list per tab in `data/ribbon/scaling-ladders.json` (most → least used); generator derives steps M→S→C least-used first and the fold order | `scripts/patches/generate-ribbon-scale.py` (new stage `ux`) → `hst-ribbon-scale-ladders-ux.patch` |
| §2 ribbon labels/terms differ from menu labels | builder: `hst-ribbon-label` (translatable) replaces the command label on the ribbon only | engine patch (vcl builder.cxx) |
| §2 two-line tooltips (P2) | builder: `hst-ribbon-description` (translatable) appended as 2nd line of the command tooltip | engine patch |
| §2 lone "▾" at the right end (P1) | trailing block hidden while it holds no item | engine patch (DropdownBox) |
| §2 banner jumps per tab (P2) | slot width = widest page of the app at this window width, still 260–360 px | engine patch (sfx2 NotebookbarTabControl) |
| §2 caption row height differs (P2) | group bodies get one common height per notebookbar | engine patch (sfx2/vcl) |
| §2 contextual tabs (P1) | accent colour on contextual tab labels; open the contextual tab when the object was just inserted (insert command in the last 2 s) or on double-click | engine patch (vcl tabctrl.cxx, sfx2 dispatcher hook) |
| §8.3 key tips (P1/P2) | Sheets Home table (M/W/P/AN/AL/AC/AR/L/J/I/D/O/S), Help = Y, keytips for new ids, input keytips at the bottom edge | `hst-ribbon-ux-keytips.patch` (HstKeyTipTable.hxx) after the app phases |

## Phases (one generator + one patch per app; .ui/.po/.suppr only)
Generators: `scripts/patches/generate-ribbon-ux-<app>.py` on the fresh tree (series before the patch);
helpers `scripts/patches/ribbon_ux_lib.py`; Vietnamese in the module `messages.po` hunks.

1. **Writer** `hst-ribbon-ux-writer.patch` — §3 rows: Trang đầu (Chỉnh sửa group, Tiện ích Việt group
   replaces Công cụ ▾, Dán ▾ menu, short style names, collapse order), Chèn (mockup 02: no Phần mở
   rộng, Âm thanh và video in Minh họa, Hình dạng ▾, Văn bản group open), Thiết kế (Viền trang,
   Thiết lập trang), Bố cục (order, Thụt lề/Giãn cách labels, Lề ▾ NĐ 30 entry, Cột moved from Chèn),
   Tham khảo (Mục lục, Cước chú, Trích dẫn HST, Chú thích hình/bảng, no trailing block), Xem lại
   (priorities, Ký số in Bảo vệ, labels), Xem (no Đối tượng group, Bám lưới in Hiện, no block),
   Trợ giúp (icons, Lệnh quen thuộc ở đâu?, Phím tắt), Phần mở rộng (owner layout, Mẫu fixed, Quản lý
   macro, no Bảo vệ duplicate), contextual tabs (Thiết kế bảng gallery/Tô nền/Viền, Bố trí bảng labels,
   Định dạng ảnh/hình Ngắt dòng văn bản ▾, Đầu trang và chân trang Đóng + Trang đầu khác).
2. **Sheets** `hst-ribbon-ux-calc.patch` — §4: Trang đầu (mockup 03: Chỉnh sửa, Ngắt dòng/Gộp và căn
   giữa labelled, Ô as Chèn ▾/Xóa ▾/Định dạng ▾, Định dạng có điều kiện, ₫ and dd/mm/yyyy in Số),
   Chèn (pivot update/delete to contextual tab, Hình dạng ▾, chart-type buttons), Bố trí trang (Lề ▾,
   Hướng giấy ▾, Khổ giấy ▾, Co vừa một trang, Vùng in ▾, Ngắt trang ▾), Công thức (6 function-category
   buttons, Đọc số, labels, no Chế độ điền), Dữ liệu (Từ văn bản/CSV + Nguồn khác ▾, labels, keep
   btnHstConvertTextToNumber), Xem lại, Xem (Cố định ngăn ▾ always shown), Phần mở rộng, contextual.
3. **Slides + Draw** `hst-ribbon-ux-impress-draw.patch` — §5/§6: Trang đầu (Trang chiếu mới ▾, Bố trí ▾,
   Hình dạng ▾, Sắp xếp ▾, Chỉnh sửa, no Công cụ ▾), Chèn, Thiết kế (theme gallery height + names),
   Chuyển tiếp/Hoạt hình (gallery fills the room, Áp dụng cho tất cả, Xem trước), Trình chiếu, Xem lại,
   Xem; draw bar hidden by default, sidebar collapsed on first start; Draw: Sửa PDF group, Chèn labels,
   Sắp xếp (Căn chỉnh ▾, Biến đổi ▾), tab "PDF", Xem, Bám dính ▾, ≡ complete.
4. **Search, terms, onboarding** — `extensions/hst-vietnamese-tools/FeatureSearch.xcu` keywords (~80
   commands/app, EN + unaccented VN + function names), ranking (word-start first, HST/common boost) and
   ribbon location in results (C++ `hst-feature-search-ux.patch`), glossary terms via
   `l10n/vi-overrides.jsonl` (Macro, Trộn thư, Chú thích…), welcome line + guide button, search-box bubble
   on first start, "Lệnh quen thuộc ở đâu?" help page + commands, 20 HST tips, ≡ "Tìm tính năng (Alt+Q)",
   backstage (Phiên bản trước, In hai mặt, Xuất), ConvertEncoding for a Sheets range.
5. **HST PDF** `hst-pdf-viewer-toolbar-ux.patch` — §7: search box shrinks first (Ký số never clipped),
   Vừa bề rộng, Trang trước/sau, Xoay, Lưu bản sao, ≡ (Trợ giúp, Báo lỗi, Về HST Office). Signature
   placement right after "Ký số" = after merge (signature-box agent).
6. **Ladders + key tips** — priorities for every tab of the final .ui, key-tip table, access-key snapshot
   (`scripts/l10n/check-access-keys.py --tree <fresh> --write-snapshot`), docs (release notes table
   "lệnh chuyển đi đâu", L10N_GLOSSARY).

## Validation per phase
- `bash /data/hst-agents/scratch-keep/fresh-apply2.sh /home/wt-ribbon-ux <out>` → last line 0.
- Generator `--check` byte-stable; `python3 -m unittest` of touched tests; check-authored-lines,
  check-workflows, check-doc-links, check-access-keys --strict.
- Runtime (S0 builds pushed SHA): screenshots 1920/1485/1366/1100 with the audit scripts under Xvfb+nice;
  gates: no group button at 1920 on any non-contextual tab; monotonic collapse; Alt+Q list
  (le trang, margin, word count, gop o, xoa trung, pivot, freeze, vlookup, trang chieu moi) all hit.
- Before/after montage per tab in `plans/reports/ribbon-ux-rework-shots/`.

## Risks / rollback
- Every moved command stays reachable by Alt+Q and the menu bar; release notes list moves.
- Each phase is its own patch at the end of series: drop the line in series to roll back that phase.
- C++ cannot be compiled here: needs S0 builds (Windows HST4, Linux) before runtime claims.
