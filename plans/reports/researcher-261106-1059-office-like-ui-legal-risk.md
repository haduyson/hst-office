# Legal risk of HST Office's Microsoft-Office-like UI (VN / US / EU)

Date: 2026-11-06 (Asia/Saigon). Repo checked: `/home/wt-rc5` @ `3e22a02` (1.0.0-beta.5). This is legal-risk research, not legal advice. A Vietnamese IP lawyer, plus a US patent attorney for the one live patent issue below, should confirm before 1.0.0.

## Verdict

Copying Microsoft's ribbon structure (tab names, group layout and order, command placement, shortcuts, KeyTip letters) carries **low risk in Vietnam, the EU and the US**. Copyright treats these as a method of operation or as functionality, and HST draws its own icons, uses its own fonts and its own name. Confidence is medium-high.

The ribbon **patents** that once mattered (contextual tabs, group scaling, galleries, KeyTips, plus the design patents Microsoft won on against Corel in 2018) have **all expired** by today. Confidence is high for the patents checked.

There is **one live US patent issue**. Microsoft's "Backstage" (full-window File view) patents, US 8,201,103 (to 2029-06-03) and US 9,098,473 (to 2028-07-13), are still active, and HST's `hst-file-backstage.patch` appears to fall within the broad independent claims of '473. These are US patents only (no EP or VN family found), so the risk is limited to US users, but a US attorney should review it. Confidence is medium.

What does need fixing before release is small and cheap:
1. **Exact Microsoft brand colours** are used in `hst-document-tabs.patch`.
2. The website has **no trademark notice**.
3. The **unproven "replaces Microsoft Office" claim** on the website conflicts with Vietnam's amended Advertising Law Art. 8(10).

## Q1. Copyright in GUI look-and-feel and command hierarchies

| Jurisdiction | Law / case | Holding relevant to HST | Confidence |
|---|---|---|---|
| US | *Lotus v. Borland*, 49 F.3d 807 (1st Cir. 1995), affirmed by an equally divided Supreme Court, 516 U.S. 233 (1996) | A menu command hierarchy (words plus their arrangement) is an uncopyrightable "method of operation" under 17 U.S.C. §102(b). Borland copied 1-2-3's entire menu tree and won. This is the closest precedent to copying Office's tab, group and command structure and its shortcuts/KeyTips. | High |
| US | *Apple v. Microsoft*, 35 F.3d 1435 (9th Cir. 1994) | Analytic dissection: ideas, functional and standard elements are filtered out. What remains gets "thin" protection, infringed only by "virtually identical" copying. Overall look-and-feel is not protected as such. | High |
| US | *Google v. Oracle*, 593 U.S. 1 (2021) | Fair use for reimplementing an API's declaring structure so that users' existing skills carry over; the Court assumed copyrightability without deciding it. The Federal Circuit's 2014 "SSO is copyrightable" ruling is not binding outside that posture. The "users' accumulated knowledge" rationale fits HST's goal of being familiar to Office users. | High (holding); medium (application to GUI) |
| EU | *BSA v. Ministerstvo kultury*, C-393/09 (22 Dec 2010) | A GUI is **not** a computer program under the Software Directive. It can be a "work" under InfoSoc only if it is the author's own intellectual creation. Elements dictated by technical function do not meet that test. | High |
| EU | *SAS Institute v. World Programming*, C-406/10 (2 May 2012) | Functionality, programming language and file formats are not protected; replicating behaviour without copying code or text is lawful. | High |
| VN | Luật SHTT 2005 (amended 2009/2019/2022/2025): Art. 14 (computer programs as works), Art. 22 (programs protected as code), **Art. 15(3)** excludes "quy trình, hệ thống, phương pháp hoạt động, khái niệm, nguyên lý, số liệu" | A ribbon layout or command hierarchy is not code (Art. 22). As a "system or method of operation" it is excluded (Art. 15(3)). Only original graphic expression (icons, artwork, distinctive screen art) could be a work. The 2025 amendment (Luật 131/2025/QH15, in force 2026-04-01) adds AI-training and takedown rules, and no GUI-specific change was found. | Medium-high |
| VN | Case law | **No Vietnamese court decision on GUI or menu copyright was found.** Courts would likely follow Berne's idea/expression split as written into Art. 15. | Low (absence of evidence) |

What would still be risky under copyright: copying Microsoft's **icons, artwork, illustrations, help text, tooltips or screenshots** verbatim. Short labels ("Trang chủ", "Bố cục", "Chèn") are not protectable, since they are words or short phrases used for function.

## Q2. Office UI License (2006), patents, enforcement history

**The licence.** Microsoft announced it on 2006-11-21. It was royalty-free and perpetual, and it covered the Ribbon, galleries, the Mini Toolbar and so on. Licensees had to follow a confidential guidelines document of more than 120 pages. **It excluded products that "directly compete with Word, Excel, PowerPoint, Outlook, or Access."** Microsoft said the licence covered pending utility and design patents, copyright in screen displays, and trade dress. The programme has since been **retired**: existing licensees keep their rights and no new licences are issued. HST was never eligible and is not affected by the retirement.

**Patents.** Status below is from Google Patents, which labels status as an assumption.

| Patent | Subject | Priority / filing | Status |
|---|---|---|---|
| US 8,255,828 | Tabs of grouped controls; groups shrink (icons lose labels), i.e. the ribbon plus scaling | 2004-08-16 / 2004-09-30 | **Expired** (fee-related; adjusted expiry 2026-08-06). EP1628197 family; no VN member. |
| US 7,703,036 | Contextual tabs relevant to the selected object | 2004-08-16 | **Expired** 2026-07-07. EP05107186 family; no VN member. |
| US 8,146,016 / 9,645,698 / 10,521,081 | Gallery of formatting options with live preview on focus | 2004-08-16 | **Expired** (10,521,081 on 2025-04-09) |
| US 7,231,602 | Live preview of text reformatting | 2000 | Expired |
| US 7,661,074 | KeyTips ("Keyboard accelerator") | 2005-07-01 | **Expired** 2025-08-15 |
| US D550,237, D554,140, D564,532, D570,865 | Office UI design patents asserted against Corel | granted 2007–2008 | **Expired**: the 14-year term from grant applies to pre-2015 filings |
| **US 8,201,103** | "Out-space" UI, i.e. Backstage: the File view replaces the document area | 2007-06-29 | **Active, to 2029-06-03**. US only. |
| **US 9,098,473** | Continuation of '103. Independent claims 1, 8 and 11: remove in-space UI elements and the document, then show the out-space UI within or replacing the document display area. Ribbon expansion is only in dependent claim 9. | 2012 continuation | **Active, to 2028-07-13**. US only. |

HST's `hst-file-backstage.patch` hides the ribbon and covers the client area with a File view. On a plain reading this is close to '473's independent claims. Possible defences such as prior art are for a US attorney to assess. Many suites (WPS, ONLYOFFICE, SoftMaker) ship similar File views, and no suit against them was found.

**Enforcement precedent.** *Microsoft v. Corel*, N.D. Cal. 5:15-cv-05836, filed December 2015, asserted 5 utility and 4 design patents covering ribbon and UI layout. In February 2018 a jury found willful infringement of 6 patents ('828, '036 and four design patents). The award was only about $278k, later cut to about $124k, and fees were denied. Corel had sued Microsoft first. This is the only known Microsoft ribbon enforcement action, and it relied on **patents, not copyright or trade dress**.

**Tolerance.** No reported Microsoft action was found against LibreOffice Notebookbar (since 5.3 in 2017), ONLYOFFICE, WPS Office, SoftMaker or FreeOffice, Apache OpenOffice or Google Docs. Read this as evidence of practice only: it is neither a licence nor estoppel. Confidence is medium (based on news searches).

**Not verified:** whether Microsoft holds EU registered Community designs for the Office 2007/2010 UI. If filed in 2006–2010 and renewed, they could survive until 2031–2035. Searching EUIPO DesignView by holder is advisable. Even if they exist, HST's flat UI and own icons differ in visual detail, and design rights protect appearance, not structure.

## Q3. Trademarks, trade dress, unfair competition, advertising

- **Trade dress (US, Lanham Act §43(a))**: product-design trade dress needs secondary meaning (*Wal-Mart v. Samara*, 2000), and functional features are excluded (*TrafFix*, 2001). A ribbon layout is largely functional. HST's distinct name, logo, icons and splash screen make source confusion unlikely. Risk: low.
- **EU**: there is no general trade-dress right. Passing-off or unfair-competition laws, which vary by member state, need confusion. Referential use of marks is allowed under EUTMR 2017/1001 Art. 14(1)(c) (use to identify or refer to the proprietor's goods, consistent with honest practices).
- **Vietnam**: there is no registered trade-dress concept. The relevant routes are unfair competition under Luật SHTT Art. 130 (misleading indications of origin or affiliation) and Luật Cạnh tranh 2018 Art. 45. Mark infringement under Art. 129 requires use of a sign *as a mark* that is likely to confuse. Statements such as "mở/lưu tệp Word, Excel, PowerPoint" describe file formats. Vietnamese law has no codified nominative fair-use rule, so this point rests on general principle (confidence medium; a lawyer should confirm). Microsoft has held MICROSOFT registrations in VN in classes 9 and 16 since at least 2007 (WIPO D2007-0580). VN status of WORD, EXCEL, POWERPOINT and MICROSOFT 365 was not verified; assume they are registered.
- **Microsoft's own trademark policy** permits truthful compatibility statements in words. It requires a trademark footnote and less prominence than your own brand. It forbids Microsoft logos, icons, designs and "trade dress", forbids Microsoft marks in product names, and forbids implying affiliation.
- **Vietnam Advertising Law** (2012, as amended by Luật 75/2025/QH15, in force 2026-01-01; consolidated text 88/VBHN-VPQH):
  - Art. 8(10) now bans comparison with another firm's like products **only "khi không có tài liệu hợp pháp chứng minh"** (when there are no lawful documents proving it).
  - Art. 8(9) bans misleading content about trademark or origin.
  - Art. 8(12) bans advertising that amounts to unfair competition.
  - This makes the website FAQ "HST Office có dùng thay Microsoft Office được không? — Được…" a comparative claim that needs documented evidence. `docs/COMPATIBILITY_MATRIX.md` currently marks the MS Office round-trip as **BLOCKED (QA-01)**.
- **Colour coding** (Word blue, Excel green, PowerPoint orange): blue, green and orange per app is industry-wide (LibreOffice and Google use it too), and colour alone is weak trade dress. **Using Microsoft's exact brand hex values** is a different matter. It contradicts the plan's own rule ("Microsoft artwork, fonts or palettes. These are never used.") and could serve as evidence of intent to imitate in an unfair-competition argument. The legal risk is low, but the fix is trivial.

## Q4. Repo asset audit (`/home/wt-rc5`, beta.5)

| # | Finding | Path | Risk | Action |
|---|---|---|---|---|
| A1 | Document-tab module colours are **Microsoft's Office.com brand colours**: Word `#2B579A`, Excel `#217346`, plus PowerPoint `#C43E1C` (close to MS PowerPoint orange-red) | `patches/libreoffice/hst-document-tabs.patch:578-582` | Low legal, clear policy breach | Replace with HST palette. The backstage patch already defines its own: `WRITER_COLOR 0x1a85d1`, `CALC_COLOR 0x3cbc45`, `IMPRESS_COLOR 0xe75729` (`hst-file-backstage.patch:1590-1592`). Share one definition. |
| A2 | Near-Word-blue `0x2B5797` for the selected thumbnail | `patches/libreoffice/hst-pdf-viewer.patch:905` | Negligible | Optional: move to HST palette |
| A3 | Full-window File view (Backstage) | `patches/libreoffice/hst-file-backstage.patch` | **Medium, US only** (US 9,098,473 / 8,201,103, live to 2028/2029) | US patent attorney FTO review; see do/don't list |
| A4 | Website has no trademark notice anywhere (grep for "nhãn hiệu", "thương hiệu của" and "trademark" in `website/` found nothing) | `website/office.hasontech.vn/**` | Low-medium | Add a footer notice |
| A5 | FAQ "dùng thay Microsoft Office được không? — Được… thay cho Word/Excel/PowerPoint" is a comparative claim without evidence | `website/office.hasontech.vn/index.html:176,394` | Medium (VN Advertising Law Art. 8(10)) | Reword to a factual capability statement, or keep a test report on file |
| A6 | "Tương thích tệp Word, Excel, PowerPoint"; "phím tắt giống Microsoft Word, Excel và PowerPoint"; "Mở và lưu tệp Word, Excel, PowerPoint" | `assets/marketing/banner-quangba.svg:4,69`; `website/.../huong-dan/phim-tat/index.html:26,34,55,142`; `website/.../diem-moi/index.html:211` | Low (referential use) | Keep, and add the notice. Prefer "tệp .docx/.xlsx/.pptx (Microsoft Word/Excel/PowerPoint)". |
| A7 | Linux launcher keywords `excel`, `powerpoint` | `branding/linux/hst-sheets.desktop:17-18`, `hst-slides.desktop:17-18` | Low (search metadata, not a mark on goods) | Keep |
| A8 | "Segoe UI" only in CSS font stacks; no Microsoft font files bundled. Bundled fonts are Be Vietnam Pro and Carlito (both OFL). "Calibri" appears as a font-name preference in `hst-msoffice-defaults.patch:58,62`. | `branding/credits.html:8`, `docs/user-guide/facts.html:18`, `extensions/hst-vietnamese-tools/help/style.css:17`, `docs/website/download-buttons.html:7`, `docs/design/hst-office-intro-placement.html:12,122` | None | Keep. Referencing an installed system font is not distribution. |
| A9 | Icons are HST's own: 440 SVG masters, provenance stated "Không dùng artwork Microsoft, Colibre, Sifr…". The app-icon brief bans MS look-alikes and cites "Fluent quality" only as a style level. | `icon-themes-src/hst/README.md`, `branding/icons/app/provenance/brief-round1.md:51,57` | None found | Keep provenance records |
| A10 | Website and docs images inspected (`office-tabs-*.jpg`, `docs/design/ribbon-look/*.png`) show HST's own UI. No Microsoft UI screenshots were found among the image assets listed. | `website/office.hasontech.vn/assets/img/`, `docs/design/` | None found | Never add MS screenshots, even for comparison |
| A11 | Vietnamese UI terms aligned to support.microsoft.com/vi-vn (short labels); the long strings are translations of LibreOffice msgids | `l10n/vi-overrides.jsonl` (534 lines cite Microsoft in `reason`), `docs/L10N_GLOSSARY.md:33,123-125` | Low | Keep short labels. Do not copy Microsoft help or tooltip paragraphs verbatim. |
| A12 | Microsoft VC++ runtime licence text in the upstream licence file | `LICENSES/upstream/libreoffice/license.xml:1554+` | None (required notice) | Keep |

## Do / Don't list

**Keep**
- The ribbon structure, tab and group names and order, command placement, Office shortcuts, KeyTip letters, ribbon scaling and contextual tabs. These are functional or method of operation, and the relevant patents have expired.
- Own icons, own logo and the HST names, own fonts (Be Vietnam Pro / Carlito), and the icon provenance records.
- Factual format statements ("mở, lưu DOCX/XLSX/PPTX"), written less prominently than the HST brand.

**Change before 1.0.0**
1. Replace the Microsoft hex colours in `hst-document-tabs.patch` (A1) with the HST palette.
2. Add a website footer and About/credits notice, for example: "Microsoft, Microsoft 365, Word, Excel và PowerPoint là nhãn hiệu của Microsoft Corporation. HST Office không liên kết với, không được Microsoft tài trợ hay chứng nhận." Do the same in marketing banners where space allows.
3. Reword the FAQ (A5). For example: "HST Office mở, sửa và lưu tệp DOCX, XLSX, PPTX, đáp ứng phần lớn công việc văn phòng hằng ngày; tài liệu có macro hoặc bố cục phức tạp có thể cần chỉnh." Alternatively, keep the comparison and archive a dated test report once QA-01 is unblocked.
4. Have a US patent attorney check the Backstage File view (A3) against US 9,098,473 and 8,201,103. If the review is adverse, the options are:
   - keep the document visible and show File pages in a side pane or dialog;
   - disable the full-window view in builds offered to US users;
   - accept the risk until 2029.

**Don't**
- Use Microsoft logos, app icons, Fluent icons, Segoe/Aptos font files, illustrations, help text or screenshots of Microsoft UI.
- Put Word, Excel, Office, 365 or similar in product, feature, domain or app names. "HST Writer/Sheets/Slides" is fine.
- Say "100% tương thích", "chính thức", "được Microsoft chứng nhận", or imply affiliation.
- Ship new Microsoft-originated UI features introduced after about 2008 (Simplified ribbon, Copilot pane, "Search/Tell me" box styling, Designer and the like) without a quick patent check. These may still be patented. The plan already excludes the Simplified ribbon.
- Ship the planned hover live preview (plan Q8) without a quick check for live-preview patents filed after 2006. The 2000–2004 ones have expired.

## Limitations

- No access to full patent dossiers. Expiry dates come from Google Patents, which labels them as assumptions, and terminal disclaimers or fee status were not verified at the USPTO.
- No VN IP Office (WIPO Publish / IP Lib) or EUIPO design searches were run, so Microsoft's VN marks and EU registered designs are unverified.
- No search for Microsoft patents filed after 2008 that cover individual commands HST copies.
- The Vietnamese statute texts were read through secondary or consolidated sources. Art. 125 of the IP Law as amended in 2022 was not confirmed verbatim.

## Sources

- Lotus v. Borland, 49 F.3d 807: https://law.justia.com/cases/federal/appellate-courts/F3/49/807/600565/
- Apple v. Microsoft, 35 F.3d 1435: https://law.justia.com/cases/federal/appellate-courts/F3/35/1435/567277/
- Google v. Oracle, 593 U.S. 1 (2021): https://www.supremecourt.gov/opinions/20pdf/18-956_d18f.pdf
- CJEU C-393/09 BSA: https://curia.europa.eu/juris/liste.jsf?num=C-393/09 ; commentary https://www.fieldfisher.com/en/insights/graphical-user-interfaces-can-be-protected-by-copyright-rules-european-court , https://husovec.eu/2010/12/graphic-user-interface-is-not-protected-as-a-computer-program/
- CJEU C-406/10 SAS v WPL: https://curia.europa.eu/juris/liste.jsf?num=C-406/10
- VN IP Law Art. 15 exclusions: https://thuvienphapluat.vn/hoi-dap-phap-luat/cac-doi-tuong-khong-thuoc-pham-vi-bao-ho-quyen-tac-gia-235097.html ; 2025 amendment (Luật 131/2025/QH15): https://thuvienphapluat.vn/van-ban/So-huu-tri-tue/Luat-So-huu-tri-tue-sua-doi-2025-so-131-2025-QH15-675267.aspx , https://tapchitoaan.vn/nhung-diem-moi-cua-luat-so-huu-tri-tue-nam-2025-va-yeu-cau-nang-cao-chat-luong-giai-quyet-tranh-chap14856.html
- VN Advertising Law consolidated (88/VBHN-VPQH), Art. 8(9),(10),(12): https://hethongphapluat.com/integrated-document-no-88-vbhn-vpqh-dated-august-22-2025-law-on-advertising.html ; Luật 75/2025/QH15: https://thuvienphapluat.vn/van-ban/Thuong-mai/Luat-Quang-cao-sua-doi-2025-so-75-2025-QH15-555035.aspx
- Office UI licence announcement (Jensen Harris blog, with Microsoft's IP statement in comments): https://learn.microsoft.com/en-us/archive/blogs/jensenh/licensing-the-2007-microsoft-office-user-interface ; press release https://news.microsoft.com/2006/11/21/microsoft-to-share-significant-ui-investment-in-2007-microsoft-office-applications-with-partner-community/ ; retirement: https://www.infoq.com/news/2018/02/Ribbon-UI , https://blog.marcocantu.com/blog/updated_office_ui_licensing.html
- Patents: https://patents.google.com/patent/US8255828B2/en , https://patents.google.com/patent/US7703036B2/en , https://patents.google.com/patent/US8201103B2/en , https://patents.google.com/patent/US9098473B2/en , https://patents.google.com/patent/US7661074B2/en , https://patents.google.com/patent/US10521081B2/en , https://patents.google.com/patent/US7231602
- Microsoft v. Corel: https://ipwatchdog.com/2018/02/13/93710/ , https://www.theregister.com/2018/02/14/microsoft_corel_patent_fight/ , https://www.theregister.com/2015/12/30/microsoft_slider_bar_invention_claim/ , https://law360.com/articles/740584
- Microsoft trademark guidelines: https://www.microsoft.com/en-us/legal/intellectualproperty/trademarks
- MICROSOFT marks in VN (WIPO UDRP D2007-0580): https://www.wipo.int/amc/en/domains/decisions/html/2007/d2007-0580.html
- MS brand colours (secondary): https://techinch.com/blog/The-Colors-of-Microsoft-Office
- LibreOffice Notebookbar context: https://office-watch.com/2017/libreoffice-gets-the-ribbon , https://ask.libreoffice.org/t/ribbon-gui-and-microsoft/30380

## Unresolved questions

1. Does HST's Backstage view literally meet US 9,098,473 claims 1, 8 and 11, and are there invalidating prior art or terminal-disclaimer facts? This needs a US patent attorney.
2. Does Microsoft hold EU registered designs or VN industrial designs for the Office 2007–2013 UI that are still in force?
3. What is the VN registration status of WORD, EXCEL, POWERPOINT and MICROSOFT 365 at the IP Vietnam database?
4. Should HST geo-limit or adjust the US download, or simply accept the US Backstage risk until 2029? This is an owner decision.

Status: DONE_WITH_CONCERNS
Summary: Copying the ribbon structure is low risk in VN, US and EU, and the 2004–2005 ribbon, KeyTips and gallery patents plus the Corel design patents have expired. Before 1.0.0, fix the Microsoft brand colours in the document tabs, add a trademark notice, reword the "replaces Microsoft Office" FAQ, and get a US attorney review of the Backstage File view against live US 9,098,473 / 8,201,103.
