# Feature search ("Tìm tính năng") placement: design proposal for 1.0.0

Date: 2026-11-07 (Asia/Saigon). Design only: no product code changed, nothing pushed.

## Outcome

**Recommendation: option D.** Put a permanent search box in the ribbon tab row, right-aligned just before ≡, with its left edge on the banner's left edge. It is 314 px wide at both 1366 and 1920. Keep Shift+Esc and add Alt+Q, with Q reserved as its KeyTip. It costs no vertical space, works on every tab, and matches the core Office behaviour (always visible at the top, Alt+Q). The native title bar is not available to HST, so the tab row is the nearest equivalent.

Current problem, found in the real beta.5 screenshots: at 1366 px the Home tab's "Công cụ" group is pushed into », so the "Tìm tính năng" button is **not visible at all** in either Writer or Sheets. On other tabs it never shows.

## Evidence base

- **Screenshots:** taken from the released `HSTOffice_1.0.0-beta.5_Linux_x86-64.deb`, extracted into the scratchpad. No shared instdir was run.
  - Test helpers came from `git archive v1.0.0-beta.5`.
  - Run under Xvfb :147 with GDK_SCALE=2, so the images are real 2x pixels of the 1366x768 and 1920x1050 layouts.
  - Writer: light and dark (Adwaita:dark). Sheets: light.
  - All processes and the display I started were stopped. An unrelated `emoji-shots` soffice belonging to another session was left alone.
- **Real popup:** I also shot the real beta.5 popup at 1x (`fsearch-work/shots/writer-*-popup.png`).
  - It opens with its left edge at the window's horizontal centre, overlapping the tab row and banner.
  - Its width is about a third of the window.
  - Typing "chen bang" returns "Chèn ▸ Ngắt khác ▸ Chèn bằng tay chỗ ngắt hàng" and "Bảng ▸ Bảng", among others.
- **Mockups:** produced by `scratchpad/fsearch-work/mock.py` (PIL). It uses real HST icons (`images_hst*.zip`: inserttable, tabledialog, insertgraphic, recsearch), the Noto Sans UI font and colours sampled from the shots. Tab labels are moved as real pixel crops, not redrawn.

## Options

| Opt | Visibility | Vertical cost | At 1366 | Effort / risk (VCL notebookbar) |
|---|---|---|---|---|
| A: tab row, right after last tab (Office 2016–2019 "Tell me") | High, on every tab | 0 | Tabs switch from ~100 px fixed slots to natural width (label + 22 px); box 240 px | Medium: the tab-row layout needs a reserved right area plus natural-width tabs. The box drifts with tab count and language. |
| B: slim row above tabs, centred (Microsoft 365 style) | Highest | +34 px (≈4.4% of 768) | Box 300 px centred; QAT moves up, which gives the tabs room | Medium-high: a new container in sw/sc/sd notebookbar.ui and a QAT move. It sits under the OS title bar, so it looks like two title bars. |
| C: document-tab bar, right | Medium (eye rarely goes there) | 0 | Box 280 px | Low-medium: the doc-tab bar is HST code. Risks: it reads as "search in document" (Ctrl+F), and it competes with many open docs. |
| **D: tab row, right-aligned, left edge = banner left edge** | High, on every tab; the box and banner form one right-hand column | 0 | Tabs natural width (label + 18 px, smallest "Xem" = 45 px); box 997–1311 = 314 px | Same as A, plus a simple rule: box x0 = banner x0. It shrinks to a 200 px minimum, then to a magnifier icon, when contextual tabs (Bảng, Hình ảnh…) or narrow windows need the space. |

**Implementation note for A and D.** The lowest-risk route is for the box to be a lookalike button that paints the placeholder. Clicking it, Alt+Q or Shift+Esc opens the existing `CommandPopup`, re-anchored to the box rectangle so the popup's own entry sits exactly over the box. Its width is max(box, 400 px), right-aligned. This avoids putting a live text entry in the tab row (focus and KeyTips complexity), and the search code from `hst-feature-search.patch` stays unchanged.

The tab-layout change touches the same code as the » chevron and KeyTips, because the tips are positioned from the tab rectangles. Re-run check-ribbon-keytips / check-ribbon-chevron / check-ribbon-tabs.

**Open-state design (all options).**
- A "Tính năng" heading, then rows with a 16 px command icon, the label with the matched words in bold, and the path below in muted text ("Chèn › Bảng"). The first row is selected and shows an "Enter" hint.
- After a separator, a fallback row: "Tìm “chen bang” trong tài liệu", which opens Find & Replace (Ctrl+H) prefilled.
- The mockups use "›". The shipping popup uses " ▸ ", so pick one and use it everywhere.

## Keyboard

- **Shift+Esc:** keep it. It is the existing behaviour on all platforms.
- **Alt+Q (add on Windows and Linux):**
  - No accelerator uses it today. In `officecfg/.../Accelerators.xcu`, the only Q+MOD2 entry is Alt+Shift+Q for the Extension Manager, and it is French-only.
  - Q is not a tab KeyTip (`TAB_KEYS` in hst-ribbon-keytips.patch: F H N G P S M R W X L J*). It is used only by Zoom, inside the View tab, which is a different level.
  - Risk: the free-letter assignment can give an unlisted tab any unused letter, Q included. Fix: reserve Q for search in the KeyTips table so `assign()` never hands it out, and show a "Q" tip on the box when Alt is pressed. This matches Office.
  - Wire it inside the KeyTips Alt+letter handler, so both "Alt+Q" and "Alt, Q" work.
- **Ctrl+Q:** do NOT use it. Writer on Windows/Linux binds it to `.uno:HstResetParagraph` (Word's Ctrl+Q), and it is `.uno:Quit` in the other modules.
- **macOS:** keep Option+Cmd+K. Option+Q types "œ". Microsoft 365 for Mac uses Cmd+Ctrl+U; whether it is free in HST has not been checked.

## Learned from MS Office (research summary)

**Adopted:**
- The box is permanent at the top of the window, whichever tab is open.
- Alt+Q, with Q reserved in KeyTips.
- Action results run immediately.
- A "find in this document" fallback row.
- Collapse to a magnifier icon. Office offers this as a user option; HST would apply it automatically when space is short.

**Adopted later:** recent and suggested commands in the empty state.

**Not adopted:** online help, people, cloud files, web definitions and Copilot. HST is offline-first and needs no account.

## Sources

Microsoft 365 search box, Alt+Q, dropdown contents, collapse option:
- https://support.microsoft.com/en-us/office/find-what-you-need-with-search-in-microsoft-365-apps-2457d4d8-48a8-4ad4-ab89-5a0657aa8446
- https://support.microsoft.com/en-us/office/keyboard-shortcuts-in-word-95ef89dd-7142-4b50-afb2-f762f663ceb2
- https://support.microsoft.com/en-us/office/keyboard-shortcuts-in-excel-1798d9d5-842a-42b8-9c99-9b7213f0040f
- https://support.microsoft.com/en-us/office/keyboard-shortcuts-in-powerpoint-ebb3d20e-dcd4-444f-a38e-bb5c5ed180f4

Tell me (2016–2019):
- https://support.microsoft.com/en-us/office/do-things-quickly-with-tell-me-f20d2198-17b8-4b09-a3e5-007a337f1e4e

Ribbon display modes:
- https://support.microsoft.com/en-us/office/show-or-hide-the-ribbon-in-office-d946b26e-0c8c-402d-a0f7-c6efa296b527

Mac (top-right placement, Cmd+Ctrl+U):
- https://web.archive.org/web/2023/https://insider.microsoft365.com/en-us/blog/new-enhanced-search-experience-in-word-excel-and-powerpoint-for-mac
- https://office-watch.com/2023/search-improvements-word-excel-powerpoint/

Title-bar centre (secondary source) and the 2025 "Copilot Search" rename:
- https://www.askwoody.com/?p=2337697
- https://office-watch.com/2025/copilot-search-word-title-bar/

## Deliverables

- Images: `/tmp/claude-0/-home-office/9b7a3a59-b584-43cf-95a7-4b248497ec7a/scratchpad/ribbon-shots/img/fsearch-*.png` (13 files).
- HTML fragment: `/tmp/claude-0/-home-office/9b7a3a59-b584-43cf-95a7-4b248497ec7a/scratchpad/ribbon-shots/fsearch-section.html`. It uses the page's existing `section`, `p.n`, `grid two`, `figure` and `figcaption` patterns, plus plain `h3`. index.html was not edited.
- Mockup source: `/tmp/claude-0/-home-office/9b7a3a59-b584-43cf-95a7-4b248497ec7a/scratchpad/fsearch-work/mock.py`.

## Unresolved questions

1. No official source documents how the Microsoft 365 box behaves as the window narrows, its pixel width, or what happens in Full-screen and Simplified modes. The proposal's own collapse rule is HST design, not a copy.
2. Should the Home-tab "Tìm tính năng" button be removed once D ships? Removing it frees room for the Kiểu group and interacts with the pending "góc phải thẻ Trang đầu" proposal.
3. Path separator: "›" (mockup) or " ▸ " (shipping)?
4. Is Cmd+Ctrl+U free in HST on macOS, if Mac parity with Microsoft 365 is wanted?
5. Classic menu-bar mode: check that no Vietnamese top-level menu uses Q as its mnemonic before Alt+Q goes global.
