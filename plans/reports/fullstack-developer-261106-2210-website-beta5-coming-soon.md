# Website: beta.5 "sắp phát hành" (2026-11-06)

## Outcome
office.hasontech.vn is live with the 1.0.0-beta.5 coming-soon notice. Beta.4 is still the current download.

- Commit `810a03d` on main: `feat(website): announce HST Office 1.0.0-beta.5 as coming soon`. Quality CI run 42241421076 passed.
- Deploy went through the established route: a handoff to the website session remote-5f. The site was live at 22:18. The live index.html, diem-moi/index.html and assets/css/style.css are byte-identical to main.

## Changes (website/office.hasontech.vn/)
- `index.html`: the hero has a new line under the version line, "[Sắp phát hành] HST Office 1.0.0-beta.5 · Xem những gì sắp có", which links to /diem-moi/#v1.0.0-beta.5. The Windows FAQ text written during beta.5 prep said "Hãy tải và cài bản 1.0.0-beta.5". I changed it to "Bản 1.0.0-beta.5 sắp phát hành sửa lỗi này… Khi bản này phát hành, chỉ cần tải và cài". The CSS reference is now `style.css?v=26`.
- `diem-moi/index.html`: added a "1.0.0 beta 5" card at the top with the "Sắp phát hành" badge and the note "Bản hiện hành vẫn là 1.0.0 beta 4". It has no download links. "beta 5" was added to the version jump bar. The card applies the owner's 22:14 wording: "Thẻ Phần mở rộng và nhóm Tiện ích tiếng Việt hỗ trợ kế toán và văn phòng", "Cập nhật hỗ trợ thực thi được VBA" (factual, based on docs/releases/v1.0.0-beta.5.md), and "Không còn xung đột với các bộ office đang cài" with the Linux re-pin note.
- `assets/css/style.css`: added `.coming-soon-note` and `.release-card.is-upcoming`.
- Not touched: update/latest*.json and .sig, config.js, .htaccess, /tai/*. No tag or release was created.

## Verification
- curl confirms the live home page has the notice and the live /diem-moi/ top card is beta 5 with all the new items.
- HEAD with redirects followed returns 200 for /tai/windows, /tai/linux, /tai/macos-arm and /tai/macos-intel, all pointing to /tai/1.0.0-beta.4/…, and for /tai/sha256. update/latest-2.json is unchanged (last-modified 31/10).
- Screenshot of the live home notice and /diem-moi/ top, taken with headless Chromium: /tmp/claude-0/-home-office/9b7a3a59-b584-43cf-95a7-4b248497ec7a/scratchpad/ribbon-shots/img/web-beta5-coming.png

## Concerns
- "Giải pháp HASON TECH" was left out of the icon list. The owner's release-notes rule of 06/11 forbids mentioning the Giải pháp HASON TECH dialog on /diem-moi/.
- This deploy also published FAQ text that was already on main but not yet live. The FAQ "dùng thay Microsoft Office" was replaced by the approved wording. The new FAQ "Windows báo đã có phiên bản HST Office mới hơn…" still names LibreOffice, because it explains that specific conflict. The site's existing content, which I did not touch, still names Word/Excel/PowerPoint in meta descriptions, FAQ, the beta 1 card and /huong-dan/ (including the "giống Microsoft Word…" shortcuts page). Owner decision needed if those should go.
- remote-5f's reply, with deploy time and backup path, goes to the main session, not to this agent.

## Follow-up 22:33: five more beta.5 items
- Commit `d5b616d` adds the owner's five items, wording exactly as given, after the existing items in the beta 5 card. The lead-in phrases are bold, like the other items. The one-line summary is unchanged because it is still accurate. Only diem-moi/index.html changed.
- Quality CI run 42244199553 passed. Deployed through the remote-5f handoff and live at 22:36. The live /diem-moi/ and home page are byte-identical to main.
- /tai/windows, /tai/linux, /tai/macos-arm and /tai/macos-intel still return 200 on beta.4 files, and /tai/sha256 returns 200. The screenshot was refreshed and now shows the home notice plus the whole beta 5 card.

## Follow-up 22:49 and 22:5x: no third-party product names
- Commit `f336eb1` is on main. Its own Quality run was cancelled by the concurrency group when the next push landed. Quality is green on `6d7bfe3`, which contains it. The coordinator was notified, and nothing more was pushed afterwards.
- **In-app help source** (`extensions/hst-vietnamese-tools/help/*.html`, 24 files): Word, Excel, PowerPoint, Microsoft Office and Visual Basic are replaced by "tài liệu văn bản / bảng tính / trình chiếu (.docx, .xlsx, .pptx…)" or "các bộ văn phòng phổ biến". The "Lưu tệp" page now reads "Lưu tệp văn bản, bảng tính, trình chiếu (.docx, .xlsx, .pptx)". In its format table, the filter names "Word 2007–365 (.docx)" and similar became "Định dạng có đuôi .docx". `test_user_guide.py` passes.
- **/huong-dan/:** regenerated with `sync-help.py --ref f336eb1 --version 1.0.0-beta.5`. This also published help changes made on main since the 05/11 sync: the new page tien-ich-tieng-viet, the file-panel image, and new writer-home and find-replace images. The site's guide was already labelled beta.5.
- **Home page:** product names are gone from the meta description, og and twitter tags, both JSON-LD blocks (WebPage/SoftwareApplication and FAQPage) and the visible text. The Windows installer FAQ now reads "xung đột với các ứng dụng office khác (nếu có)". The "miễn phí" FAQ now says "dựa trên mã nguồn mở", without naming the suite.
- **/diem-moi/:** the beta 1 item was rewritten the same way.
- **Deploy:** handed to remote-5f, 33 files, live at 22:58. All 33 match the commit byte for byte.
- **Live scan:** home, /diem-moi/, 404 and all 24 /huong-dan/ pages contain no Word, Excel, PowerPoint, Microsoft or Visual Basic. LibreOffice appears only in the footer legal lines (copyright for The Document Foundation and the LibreOffice contributors, the credit line, the MPL-2.0 notice) and in the anchor id `windows-libreoffice`. The /tai/ links still point to beta.4 and return 200.
- **Release step:** the beta.5 RC bundled help comes from the frozen main head, which includes f336eb1. Running `sync-help.py --ref v1.0.0-beta.5` is safe only if the tag contains f336eb1; otherwise use `--ref f336eb1` or a later commit. remote-5f was told this.
- **Not changed:** the page title "Phần mềm Office miễn phí" and og:title "Bộ Office miễn phí" use "Office" generically, the way the owner used "các bộ office". The repo docs `docs/user-guide/facts.html` and `docs/user-guide/codex-brief.md`, which are not published, still name the old page title.
