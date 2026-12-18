# Vietnamese access keys (KEY-01/KEY-02): Codex fix, verified

Commit `f07fbc6` (pushed to main). Fixes UX audit findings KEY-01 (duplicate ribbon-tab letters) and KEY-02 (duplicate classic-menu letters). Codex (gpt-6-astra, xhigh, `-s workspace-write`) did the work in 3 scoped runs; I verified the results independently.

## What shipped

- `scripts/l10n/check-access-keys.py` builds the vi menus and ribbon tab bars, applies `l10n/vi-overrides.jsonl` and reports duplicate and non-ASCII mnemonics.
  - **Menus:** menubar xml for Writer, Calc, Impress, Draw and the Start Center. Labels: `menu:label`, else the module `*Commands.xcu` Label, else GenericCommands (Commands are checked before Popups). Also covers the HST `Addons.xcu` menu and its Help item.
  - **Tab bars:** `notebookbar.ui` for sw, sc and sd/simpress. Draw keeps the classic UI, per `hst-defaults.patch`.
  - **Data source:** reads the upstream tree when present. Otherwise (CI) it reads `l10n/access-keys-snapshot.json` (969 KB, one line per label; regenerate with `--write-snapshot`). With the tree present it also fails if the snapshot structure is stale.
  - **Strict scope:** menus, plus each tab bar's always-visible tabs and every contextual tab checked against them. Two contextual tabs may share a letter, because only one context shows at a time. Ribbon controls only produce warnings.
  - **Exceptions:** `l10n/access-keys-exceptions.json` lists accepted problems. A stale exception (one that no longer matches a real problem) fails the check.
- `scripts/ci-quality.sh` runs `scripts/l10n/check-access-keys.py --strict`.
- `tests/unit/test_check_access_keys.py`: 24 tests pass.
- `l10n/vi-overrides.jsonl`: 292 new rows and 6 existing rows edited in place (Impress slide items and Writer Comment; their earlier reason text is kept). Only the `~` moves: label text is unchanged and every key is a plain ASCII letter or digit in the label.
  - By file: UI.po 260, sd 16+, sw 11+, sc 7+ (the `+` marks rows from Codex's 3rd run, which moved 6 tab markers).
- `docs/L10N_GLOSSARY.md` has a new section: the rules, the letter table and the check command.

## Collisions before → after

A collision is one group of items sharing a key. In the "before" run, digits were wrongly counted as non-ASCII (for example "Tiêu đề ~1"). The rule was then fixed, because digits are typable.

| Container | Collisions | Non-ASCII | Strict after |
|---|---:|---:|---|
| Writer menus | 50 → 7 | 20 → 1 | 0 (8 excepted) |
| Calc menus | 44 → 7 | 9 → 0 | 0 (7 excepted) |
| Impress menus | 32 → 4 | 10 → 0 | 0 (4 excepted) |
| Draw menus | 34 → 3 | 11 → 0 | 0 (3 excepted) |
| Start Center menus | 1 → 0 | 1 → 0 | 0 |
| Tab bars (sw/sc/sd) | 17 → 5 | 5 → 0 | 0 (the 5 left are contextual-vs-contextual warnings, allowed) |
| Ribbon controls (warnings only) | 73 → 63 | 23 → 0 | n/a |

**HST menu:** none of its items has an explicit `~`. VCL reserves the explicit keys first and then assigns free ones automatically (`vcl/source/window/menu.cxx:218`, `mnemonic.cxx:124`), so its items never collide. At runtime the menu shows as "HST" with the H underlined (gen backend). Addons.xcu was not changed.

**Letters now in use:**

- **Top-level menus, same in all 4 apps:** Tập tin=T, Chỉnh sửa=S, Xem=X, Chèn=C, Định dạng=D, Công cụ=G, Cửa sổ=A, Trợ giúp=I.
  - Writer: Kiểu dáng=K, Bảng=B, Biểu mẫu=M.
  - Calc: Kiểu dáng=K, Trang tính=N, Dữ liệu=L.
  - Impress: Trang chiếu=R, Trình chiếu=H.
  - Draw: Trang=R, Hình=H.
- **Ribbon tabs (Writer/Calc/Impress):** Tập tin=T, Trang đầu=R, Chèn=C, Bố trí/Bố cục=B, Xem lại=L, Xem=X, Công cụ=N, Phần mở rộng=P.
  - Contextual tabs: Bảng=G, Ảnh=H, Vẽ=V, Đối tượng=G, Đa phương tiện=A, In=I, Biểu mẫu=I.
  - Writer: Tham chiếu=U.
  - Calc: Dữ liệu=D, Hàm=M.
  - Impress: Thiết kế=K, Trình chiếu=U, Trang cái=I, Dàn ý=D, 3D=3.

## Verification

- `check-access-keys.py --strict`: exit 0, with the tree and also with no tree (snapshot path).
- `check-translations.py --strict` on the 298 changed rows: 0 errors, 0 warnings.
  - The full file still has 15 errors and 7 warnings that existed before this work (e.g. `%PRODUCTNAME` missing in rows 572–573). They are not access-key rows and were left alone.
- My own script compared every changed row with the tree `.po`: the text with the marker removed is identical, and every key is ASCII (298 rows, 0 flagged).
- `ci-quality.sh` on a clean worktree of HEAD plus these files: 29 commands, 0 failures.
  - In the shared working tree the only failure is `check-extensions.py`: `update_helper_scripts.py` exceeds 199 lines. That file is uncommitted update-now work by another agent, not part of this change.

## Runtime spot-check

- **Setup:** a hard-linked snapshot of instdir. In the snapshot I wrote new files (rather than editing the shared hard-linked ones) for `registry_vi.xcd` (259 Label values patched from the override rows) and for `sw/sc/sd/svx/sfx` `.mo` (rebuilt with `msgfmt`).
- **Run:** soffice as hstbuild on Xvfb :85, which ran as a tracked background task and has been stopped. The snapshot instdir and profiles were deleted. Screenshots are kept in `/home/office/work/access-keys-rt/shots/`.
- **Labels over UNO:** the new labels are live, e.g. `Chỉnh ~sửa`, `Côn~g cụ`, `H~oàn tác`, `Tra~ng tính`, `Dữ ~liệu`.

| Backend | Classic menus, Alt+letter | Ribbon tabs, Alt+letter |
|---|---|---|
| gtk3 | Works. Alt+S opens Chỉnh sửa; Alt+N (Calc) opens Trang tính; Alt+X and Alt+G open their menus. Item underlines in the Edit menu are unique (Dán=D, Tìm=T, Trao đổi=r …). | No effect: Alt+X, L, C and N do not switch tabs. Same as the earlier audit. |
| gen (x11) | Works. Alt+S opens Chỉnh sửa. The menubar shows underlines T, s, X, C, d, K, B, m, g, H(ST), i. | Tab labels show the new underlines (Tập tin T, Chèn C, Bố trí B, Tham chiếu u, Xem lại l, Xem X …), but Alt+letter still does not switch tabs. |

The tab-bar data is correct for the VCL backends that honour it. I could not verify Windows here.

## Flagged for a native reviewer

These are the 22 entries in `l10n/access-keys-exceptions.json`. None can be solved without changing label text.

- **Tập tin "Mở từ xa…" / "Xuất…" share X:** Writer, Calc, Impress, Draw.
- **Tập tin, other pairs:** Writer "Gửi" / "Trộn tài liệu…" share I; Calc "Gửi" / "Đóng" share G.
- **Calc → Trang tính, 5 pairs:** A, C, H, T, X. 22 labels can give at most 17 distinct ASCII keys.
- **Writer → Công cụ:** B (Bản đồ ảnh / Bảo vệ tài liệu), K (two "Kiểm tra…"), N (Nguồn sổ địa chỉ / Phần mở rộng), S (Sắp xếp / Đánh số tiêu đề).
- **Writer → Chèn:** N (Ngắt trang / Ảnh).
- **Impress → Xem:** M (Ghi chú mẫu / Thanh màu), S (Bộ sưu tập / Bộ sắp xếp trang chiếu).
- **Draw/Impress → Định dạng:** K (Kiểu dáng / Ký tự).
- **Draw → Hình:** C (Chèn / Căn chỉnh Đối tượng).
- **Writer → Bảng → Chọn "~Ô":** a one-letter label with no ASCII letter.

Assignments that are unusual but valid: Hoàn tác=O, Sao chép=P, In=N, Thoát=O, Tìm=M (Calc/Impress/Draw), Chỉnh sửa=S, Công cụ=G, Trang đầu=R.

Ribbon control warnings (63, not strict) remain mostly in the ribbon dropdown menus.

## Unresolved questions

1. Do the remaining exceptions get resolved by changing wording (e.g. "Mở từ xa" → "Mở tệp từ xa")? That is a glossary decision for the owner or a native reviewer.
2. Should Alt+letter tab switching in the notebookbar be made to work on Linux? That would be a core change for the tabs/ribbon owners, not l10n.

Status: DONE_WITH_CONCERNS
Summary: 298 override rows move the vi mnemonics: strict menu/tab collisions 178 → 0 and 22 needing other wording go to a reviewed exceptions file. A new strict `check-access-keys.py` runs in ci-quality (0 failures on a clean HEAD worktree). Runtime confirms the new keys under gtk3/gen classic menus.
Concerns: 22 exceptions need a native reviewer. Alt+letter does not switch ribbon tabs on gtk3 or gen (data correct, Windows unverified). The shared working tree's ci-quality fails only on another agent's uncommitted `update_helper_scripts.py`. The 15 errors already present in vi-overrides.jsonl (check-translations, full file) are untouched.

## Follow-up 15:10: stale snapshot (commit `5c1bf05`)

- Regenerated `l10n/access-keys-snapshot.json` from the current patched tree (ribbon and format-name changes since `f07fbc6`). There are **no new collisions**: strict problems 0, 22 excepted, 0 stale exceptions, counts unchanged.
- The HST menu (`Addons.xcu`) is no longer stored in the snapshot. It is read live on every run (new `--addons` option), so the uncommitted "Ngôn ngữ giao diện" submenu and any later HST menu edits cannot make the snapshot stale. The strict check passes with both the working-tree and HEAD `Addons.xcu`, with and without the tree.
- The stale error now names the changed containers and gives the exact command: `python3 scripts/l10n/check-access-keys.py --write-snapshot`, then `--strict`, then commit the snapshot together with the change. The procedure is documented in `docs/L10N_GLOSSARY.md`.
- Tests: 25 pass, including a new test that the add-on menu is read live and never makes the snapshot stale. Shared-tree `ci-quality.sh`: 34 commands, 0 failures.
