# File view ("Tập tin") design-around: 3 options

Date: 2026-11-06 (Asia/Saigon). Design and research only. No repo or build-tree edits.

**This is not legal advice. A US patent attorney must confirm every conclusion below before release.**

## Outcome

All three options get outside the independent claims the same way: **the ribbon is never hidden and the document is never removed or replaced.** Every independent claim of US 9,098,473 needs one or both of those steps. Every independent claim of US 8,201,103 also needs an "expanded ribbon", and two of them need an image of the document or of the editing UI. The options keep the same 12 commands, the same order and the same Vietnamese labels, and they reuse the existing pages in `hstbackstage.ui`.

**Recommendation: Option 1, the drop-down File panel.** It is the closest to what Office users already know. Its layout is that of Office 2007's own Office Button menu, which shipped before the patents' 2007-06-29 priority date. Option 2 (dialog) is the cheapest fallback and the easiest to defend.

Mockups, each 1600×1000 with an SVG source next to it:
- `/tmp/claude-0/-home-office/9b7a3a59-b584-43cf-95a7-4b248497ec7a/scratchpad/file-view-options/option-1.png` is the drop-down panel.
- `/tmp/claude-0/-home-office/9b7a3a59-b584-43cf-95a7-4b248497ec7a/scratchpad/file-view-options/option-2.png` is the dialog window.
- `/tmp/claude-0/-home-office/9b7a3a59-b584-43cf-95a7-4b248497ec7a/scratchpad/file-view-options/option-3.png` is the docked File bar with a horizontal page switcher.
- The generator is `/tmp/claude-0/-home-office/9b7a3a59-b584-43cf-95a7-4b248497ec7a/scratchpad/file-view-options/build-mockups.py`. Run it with `python3 -I build-mockups.py <icon-dir> <out-dir>`, then `rsvg-convert`.

## 1. What the independent claims require

The claim text comes from patents.google.com, fetched 2026-11-06. The ✓ / ✗ / ? marks for the current patch are my reading of `hst-file-backstage.patch`.

### US 9,098,473 (active, expires 2028-07-13)

**Claim 1 (method) and claim 8 (system)** need all of the following:

| # | Element, in plain words | Current HST design |
|---|---|---|
| A | An editing UI: a **ribbon with tabs and authoring features**, plus a **document display area** | ✓ notebookbar and document |
| B | An **out-space actuator** shown with that UI | ✓ "Tập tin" tab and Alt+F |
| C | On selecting it, **remove at least part of the in-space UI elements** (the ribbon area) | ✓ `SetRibbonVisible(false)` hides the NotebookBar |
| D | **Remove the document from the document display area** | ✓ `BackstageWindow` covers the client area |
| E | **Show the out-space UI within, or replacing (claim 8), the document display area** | ✓ a child of the frame's container window, sized to the client area |
| F | The out-space elements **do not change document content** and include **non-authoring features tied to the document** (info, print and similar) | ✓ Thông tin, In, Ký số… |

**Claim 11 (system)** needs an in-space actuator and an out-space actuator, plus **C, E and F. It does not need D.** This is the broadest claim. Its key element is **C: removing at least a portion of the in-space elements.**

The dependent claims add more detail: a document image (6, 10, 18), ribbon expansion (9) and the New/Open/Save/Close list (17). None of these is needed to avoid infringement once an independent claim element is missing.

**The current design appears to meet A–F, so it reads on claims 1, 8 and 11.** This matches the legal review.

### US 8,201,103 (active, expires 2029-06-03)

| Claim | Elements beyond A, B and F | Current HST design |
|---|---|---|
| 1 (method) | Remove the document, **expand the display area of the ribbon**, **remove the authoring features from the ribbon** and show the non-authoring features **within the ribbon** | ? Depends on whether a full-window view that replaces a hidden ribbon counts as an "expanded ribbon". The attorney needs to construe this. |
| 11 (medium) | Expand the ribbon **and show a non-live image of the document** | ✗ The view shows no image of the current document |
| 18 (system) | Show an **image of the in-space UI**, and selecting that image returns to editing. The out-space surface is larger than the ribbon. | ✗ Return is through a "←" button, not an image |

### Guardrails every option must keep

These come straight from the elements above. Use them as the code-review checklist.

1. **Never hide, collapse, disable or cover the ribbon** while the File UI is open. This avoids element C, which is in all '473 claims.
2. **Never remove, cover or replace the document**, and keep it live, with no snapshot. Partial overlap by a popup is acceptable. This avoids D (in '473 claims 1 and 8, and '103 claim 1).
3. **Host the File UI in its own popup, dialog or docked pane**, never as a child window that fills the document area. This weakens E.
4. **Never show the File UI as ribbon content** or as a "ribbon that grows". It must not swap tab contents. This avoids '103 claim 1 and '473 claim 9.
5. **Never show a thumbnail of the current document or of the editing UI** in the File UI. Keep print preview inside the existing Print dialog, which is how the patch already works ("In" dispatches the command). This avoids '103 claims 11 and 18.

## 2. The options

All three mockups show Writer with the "Trang đầu" ribbon left fully visible, the File tab drawn as a pressed button, and a Vietnamese document that stays on screen. The Thông tin page shows the same 8 fields and 3 buttons as today. Empty values appear as "—" instead of blank; this is a small readability change the owner can drop.

### Option 1: drop-down File panel (recommended)

A 780×580 panel opens from the pressed "Tập tin" button. Its top edge sits **at the bottom edge of the ribbon** so that it covers no ribbon control. The left column is a light list of icons and labels (Trang chủ, Mới, Mở | Thông tin … Đóng | Giới thiệu HST Office, Tùy chọn). The selected page appears on the right. The panel closes on Esc, on a click outside, or on Alt+F. Most of the page stays visible to the right.

- **Claim elements avoided:** C, because the ribbon is untouched, and D, because the document is still displayed. That breaks '473 claims 1, 8 and 11 and '103 claim 1. The panel has no ribbon expansion and no image, which breaks '103 claims 11 and 18. The prior-art position is strong: the Office 2007 Office Button menu was public in 2006 and released in January 2007, before the 2007-06-29 priority date. It was a two-pane drop-down with commands on the left and content on the right.
- **UX trade-off:** this is the most familiar option. Users think of it as "the File menu", and it is quick to dismiss. The cost is less room. At 1366×768 the panel is about 700×480, so the Mới template grid and the Mở recent list show fewer rows, and they need scrolling or a "Thêm…" link to the full Template Manager or file picker. A light-dismiss panel can also close by accident.
- **Effort:** host the existing `hstbackstage.ui` pages in a VCL popup (`FloatingWindow` in popup mode, the pattern `InterimToolbarPopup`/`WeldToolbarPopup` uses), anchored to the File tab rectangle. Then remove the ribbon-hiding code, write compact layouts for Mới, Mở and Lưu thành, and handle keyboard navigation, focus return and KeyTips. Expect about **5–7 dev days plus 2 QA days**, mainly for popup behaviour across the gtk3, kf5, Windows and macOS VCL plugins.
- **Remaining risk:** someone could argue that covering part of the ruler, the document-tab row or the sidebar is "removing a portion of in-space UI elements" under '473 claim 11, or that a popup over the page is "within the document display area". Keeping the panel below the ribbon and the document mostly visible reduces this risk. The attorney should confirm.

### Option 2: File dialog window

"Tập tin — Không tên 1" is a separate, centred, movable dialog (920×610) with a title bar and ×. Inside, it keeps today's blue left column and page layout, so the pages look exactly as users know them. It has a "Quay lại tài liệu" button and closes on Esc. The ribbon and document stay in place behind it, with no dimming.

- **Claim elements avoided:** C and D, the same as Option 1. It is also **the clearest answer on E**: it is a separate top-level window, not anything shown "within" or "replacing" the document area. There is no ribbon expansion and no image.
- **UX trade-off:** it feels more like a settings dialog than a File menu, so it is less Office-like and more LibreOffice-like. "Thuộc tính…" and "Chữ ký số…" open a second dialog on top of the first. Modal, so editing is blocked while it is open, which is acceptable for these tasks.
- **Effort:** this is the lowest of the three. Move the pages into a `weld::GenericDialogController` with a `GtkDialog` .ui, and dispatch the chosen command after the dialog closes. Use `runAsync` so jsdialog/LOK keep working. Expect about **3–4 dev days plus 1–2 QA days**.
- **Remaining risk:** the lowest of the three options. The only concern is that a very large dialog looks like a full-window view, so keep it clearly smaller than the window.

### Option 3: docked File bar with a horizontal page switcher

A pane about 300 px tall docks **between the ribbon and the document**. A horizontal strip of switcher chips with icons runs across the top: Trang chủ, Mới, Mở | Thông tin … Đóng | Giới thiệu HST Office, Tùy chọn, then ×. The Thông tin page is laid out wide: the fields in two columns and a "Thao tác" column of buttons. The document moves down, **stays editable**, and the split can be resized.

- **Claim elements avoided:** C, because the ribbon is intact, and D, because the document stays live and editable. There is no overlap of anything at all, so it has the best answer to the "covering" argument in Option 1. It does not remove authoring features and shows no image, so all '103 independent claims fail.
- **UX trade-off:** this is the least familiar option. The 12 chips need about 1340 px, so at 1366 px the strip needs an overflow "»" menu or icon-only chips. In a 300 px height, Mới and Mở feel cramped. The upside is that the document stays editable, which is useful while checking Thông tin or signing.
- **Effort:** this is the highest. It needs a new docked child in the `SfxWorkWindow` layout, in the same slot as the infobar container, registered for sw, sc and sd. The current patch deliberately avoids touching `sfx.sdi`. The splitter, the horizontal page layouts and the overflow handling are new work. Expect about **8–10 dev days plus 2–3 QA days**.
- **Remaining risk:** a pane docked directly under the ribbon and opened from the File tab could be called an "expanded ribbon" ('103 language). Those claims also need the authoring features removed or a document image, and this option does neither. Someone could also argue that shrinking the document area means the File UI is shown "within" it.

### Comparison

| | Option 1: drop-down | Option 2: dialog | Option 3: docked bar |
|---|---|---|---|
| Familiar to Office users | High (File menu, Office 2007) | Medium | Low–medium |
| Room for Mới and Mở | Medium | Medium–high | Low |
| Document stays editable while open | No (light-dismiss) | No (modal) | Yes |
| Claim elements avoided | C, D (+ '103 all) | C, D, E (+ '103 all) | C, D (+ '103 all) |
| Remaining legal risk | Low–medium | Lowest | Low–medium |
| Effort (dev + QA days) | 5–7 + 2 | 3–4 + 1–2 | 8–10 + 2–3 |

## 3. Recommendation

Ship **Option 1** and follow guardrails 1–5. When the panel is too small for a page, link to the existing full dialogs (Template Manager, the file picker, the Print dialog) rather than enlarging the panel over the ribbon. If the attorney wants the clearest separation from element E, or time is short, ship **Option 2**: the page code is the same, and only the host changes.

For release:
- **Before 1.0:** ask the attorney for a freedom-to-operate opinion on the chosen mockup together with this guardrail list.
- **Optional:** keep the current full-window view behind a config flag for non-US builds. The patents are US only, but this is a product decision.

## 4. Notes on the mockups

- **Fonts and icons:** Noto Sans for the UI and Liberation Serif for the document. Icons are HST theme SVGs inlined from `images_hst.zip`, extracted only to scratch. The house and "i" glyphs are drawn in the same style because the theme has no matching icon. "Lưu thành" uses the `saveastemplate` glyph, so a dedicated HST "save as" icon is needed.
- **Colours:** blue `#177AC0` (the current column) and `#0072BB` (accents and focus). In Calc and Impress the accent should follow the patch's own app colours.
- **Icons in the nav are new:** the current nav is text only. Option 2 keeps it text only on purpose.
- **Design-guidelines file:** the repo has no `docs/design-guidelines.md`. I did not create one because the task was read-only for the repo.

## Unresolved questions

1. Will a US attorney be engaged, and are US users actually a target market? This decides whether the change is needed before 1.0 or whether to use a US-only flag.
2. How should "expanding the display area of the ribbon" in '103 claim 1 be construed? It affects how much risk the current design carries and how Option 3 should be framed.
3. Does the owner accept light-dismiss for Option 1? Clicking outside closes the panel, as menus do.
4. Should the "—" placeholder for empty fields and the new nav icons be kept, or should the pages match the current view exactly?
5. Do the Mới and Mở pages need to keep their full template grid and recent list inside the File UI? Or is a compact list with links to the existing dialogs acceptable?

Status: DONE_WITH_CONCERNS
Summary: Three mockups (drop-down panel, dialog, docked bar) keep the ribbon and the document visible, which removes elements required by every independent claim of '473 and '103; Option 1 is recommended and Option 2 is the fallback. The concern is that a US patent attorney still has to confirm this, especially the "within the document display area" and "expanded ribbon" readings.
