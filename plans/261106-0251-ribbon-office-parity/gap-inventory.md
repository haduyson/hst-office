# Gap inventory: Microsoft 365 ribbon vs HST Writer, Sheets and Slides

Snapshot: 2026-11-06. HST side is `origin/main` 6199dee (the three `notebookbar.ui` files after every
patch in `patches/libreoffice/series`). The Office side is Microsoft 365 Current Channel on Windows.

## Method

- **HST side.** The script parses the three patched `notebookbar.ui` files. They are the copies in
  the beta.5 build tree, which reverse-apply cleanly at `--fuzz=0` against the `origin/main` versions
  of `hst-remove-donation`, `hst-ribbon-nd30`, `hst-feature-search`, `hst-vba-authoring`,
  `hst-ribbon-tabs`, `hst-ribbon-contextual`, `hst-ribbon-fold` and `hst-ribbon-look-ui`, so they
  equal the series-applied sources. For each page of `sfxlo-NotebookbarTabControl` it collects every
  `action-name` of `GtkToolButton`/`GtkMenuToolButton`, including dropdown menus. The tab menu (≡)
  of each tab is resolved separately: in `svtlo-ManagedMenuButton id="…:Menu X"`, the text after
  `:` names a top-level `GtkMenu`.
- **Office side.** Group order, group membership and the dialog-launcher marks come from Microsoft's
  control-ID spreadsheets, `OfficeDev/office-fluent-ui-command-identifiers`, "Microsoft 365/Current
  Channel" (VERIFIED structure). The English command names are mapped from control IDs (wording
  UNVERIFIED). Conditional groups that depend on licence, flight or region are left out: Copilot,
  Sensitivity, Loop, East-Asian-only commands, Python in Excel. Rows such as "Line / Column /
  Win-Loss" aggregate several Office buttons that share one LibreOffice command.
- **Vietnamese labels.** Tab and group names are given as `"label" (mark)`:
  - **V**: seen in a UI context on a support.microsoft.com/vi-vn page.
  - **C**: Microsoft's own vi-vn pages conflict. The most frequent form is shown. Examples: Home is
    "Trang chủ"/"Trang đầu", References is "Tham chiếu"/"Tham khảo", View is "Xem"/"Dạng xem",
    Font is "Phông chữ"/"Phông".
  - **U**: UNVERIFIED best knowledge.

  Command labels are quoted only where a vi-vn page shows them (V). Others stay in English until
  screenshots of a Vietnamese Microsoft 365 are taken (open question Q1). The source keys S1–S30
  are listed under Sources.
- **Status of each Office command:**
  - `present`: on the HST tab that corresponds to the Office tab.
  - `elsewhere`: in HST, but on another tab, or only in a tab menu (≡ X).
  - `missing`: LibreOffice has a UNO command for it (a `.sdi` slot or a `*Commands.xcu` entry in the
    pinned 26.8.1.1 source), but the HST ribbon does not carry it.
  - `infeasible`: no UNO command, so it cannot be added without new engine work. These are listed,
    not planned.
- **Caveats.** A slot that exists is not proof that the module implements it, for example
  `CompareDocuments` in Slides. Phases 07–09 confirm each addition with the dispatch check in
  `check-ribbon-tabs.py`. A command reached only through a different but equivalent dialog is
  counted by the closest command, and the row says so.

Reproduce: the parser and spec move into `scripts/ribbon/check-office-parity.py` and
`data/ribbon/office-parity.json` in phase 01.

## Summary

| App | Office commands listed | present | elsewhere | missing (feasible) | infeasible | present / feasible | (present + elsewhere) / feasible |
|---|---:|---:|---:|---:|---:|---:|---:|
| Writer vs Word | 322 | 173 | 55 | 29 | 65 | 67 % | 89 % |
| Sheets vs Excel | 235 | 134 | 30 | 15 | 56 | 75 % | 92 % |
| Slides vs PowerPoint | 192 | 113 | 21 | 11 | 47 | 78 % | 92 % |

The dialog launchers Office has are 14 (Word), 7 (Excel) and 6 (PowerPoint), as listed in the
tables, and HST has 0. Every one except Clipboard has a LibreOffice dialog to open.

Tabs missing entirely:
- Help ("Trợ giúp") in all three apps.
- Word: the Header & Footer contextual tab. It needs a new `EnumContext` value; see phase 07.
- Excel: PivotTable Analyze and Design.
- PowerPoint: Playback. HST's "Đa phương tiện" (Media) tab partly covers it.

Draw ("Vẽ") and PowerPoint Record ("Ghi") are not counted. LibreOffice has no ink engine, and
freeform lines are already on Insert → Shapes. Open question Q2 asks whether to add them.

The most infeasible items fall into four kinds:
- cloud and AI features: Dictate, Editor/Copilot, Translate, Researcher, Designer, Smart Lookup,
  Data Types, Get Add-ins;
- SmartArt, Icons and 3D Models;
- ink;
- Word's view modes Read Mode, Draft, Outline and Side to Side.

## HST commands outside Office (placement decided for beta.5)

The owner moved these HST commands into beta.5, and another agent is doing it now. **Status: done
in beta.5, in progress.** It is not planned again here; phase 00 records the result and the
scorecard checks it.

| HST command (Addons.xcu URL) | Office-style place | Today on `origin/main` 6199dee |
|---|---|---|
| Macro VBA (`org.hst.office.vi:EditVba`) | Nhà phát triển → Code ("Visual Basic") | already on Developer in Writer and Sheets; not in Slides' Developer tab |
| Ngôn ngữ giao diện (`org.hst.office.vi:UILanguageVi/En/System`) | Xem lại → Ngôn ngữ, and also kept in the Help menu | HST menu only |
| Thiết lập USB Token… (`org.hst.office.vi:SetupUsbToken`) | Next to the digital signature: Tập tin → Thông tin (backstage has "Digital Signatures…"), and the Chèn → Văn bản → Dòng Chữ ký dropdown, like Office's "Add Signature Services". Placement is decided by the beta.5 agent | HST menu only |
| Kiểm tra cập nhật… (`org.hst.office.update:Check`) | the Trợ giúp tab / Tập tin → Tài khoản | "Phần mở rộng" tab (notebookbar addon `m8`) and the Help menu |
| Tìm tính năng… (`.uno:CommandPopup`) | the search box (unchanged) | Home right block, HST menu |
| Văn bản hành chính, TCVN3/VNI → Unicode, VND/date/percent formats, Nhập CSV (UTF-8), Giải pháp HASON TECH | "Phần mở rộng" keeps these HST-only tools | "Phần mở rộng" (addon `m1`–`m7`) |
| Văn bản hành chính on Writer Home | **Recommendation: keep it.** Treat it like Office's Add-ins group at the right end of Home, in the right block that folds first, so it never takes space from Office groups | Writer Home right block (`org.hst.office.vi:Nd30Wizard`) |

The classic menu bar menu "HST" (`Addons.xcu` OfficeMenuBar) keeps all items.

## Dialog launchers in Office

From [IDS]; the targets are in phase 05.

| App | Groups with ↘ |
|---|---|
| Word | Home: Clipboard, Font, Paragraph, Styles · Layout: Page Setup, Paragraph · References: Footnotes · Review: Tracking · Table Design: Borders · Table Layout: Rows & Columns, Cell Size · Picture/Shape/Chart Format: Picture Styles, Shape Styles, WordArt Styles, Size |
| Excel | Home: Clipboard, Font, Alignment, Number · Insert: Charts · Page Layout: Page Setup, Scale to Fit, Sheet Options · Data: Outline · Format tabs: Shape Styles, WordArt Styles, Picture Styles, Size |
| PowerPoint | Home: Clipboard, Font, Paragraph, Drawing · Animations: Animation · View: Show · Table Design: WordArt Styles · Format tabs: Shape Styles, WordArt Styles, Picture Styles, Size |

The per-tab tables below show the launchers for the main groups. Review → Tracking
(`AcceptTrackedChanges`), Insert → Charts (`InsertObjectChart`), Data → Outline (`DataSubTotals`),
Animations (`CustomAnimation`) and View → Show (`GridUse`/the grid dialog, UNVERIFIED) are added in
`data/ribbon/launchers.json` in phase 05.

## HST tabs that Office does not have (kept)

These are kept: Writer/Sheets "In" (print preview), "Biểu mẫu" (Form), "Đối tượng" (Object),
"Đa phương tiện" (Media), Slides "Trang cái" (Master), "Dàn ý" (Outline), "3D", and "Phần mở rộng".
They are LibreOffice capabilities. Office users meet them only as contextual or extra tabs, so they
do not reduce likeness.

## Word → HST Writer

### Home — "Trang chủ" (C) → HST: Trang đầu

| Group (Office) | Command (Office) | UNO in HST/LO | Status | Where in HST today |
|---|---|---|---|---|
| Clipboard — "Bảng tạm" (V) | ↘ dialog launcher | `—` | infeasible (no Office Clipboard pane in LO) | no launchers exist in HST |
| Clipboard — "Bảng tạm" (V) | Paste "Dán" (V) | `Paste` | present | Trang đầu |
| 〃 | Paste Special | `PasteSpecial` | missing | — |
| 〃 | Cut | `Cut` | present | Trang đầu |
| 〃 | Copy | `Copy` | present | Trang đầu |
| 〃 | Format Painter "Bút Định dạng" (V) | `FormatPaintbrush` | present | Trang đầu |
| Font — "Phông chữ" (C) | ↘ dialog launcher | `FontDialog` | missing (launcher) | no launchers exist in HST |
| Font — "Phông chữ" (C) | Font | `CharFontName` | present | Trang đầu |
| 〃 | Font Size | `FontHeight` | present | Trang đầu |
| 〃 | Increase Font Size | `Grow` | present | Trang đầu |
| 〃 | Decrease Font Size | `Shrink` | present | Trang đầu |
| 〃 | Change Case | `ChangeCaseRotateCase`, `ChangeCaseToUpper` | elsewhere | ≡ Trang đầu |
| 〃 | Clear All Formatting | `ResetAttributes` | present | Trang đầu |
| 〃 | Bold | `Bold` | present | Trang đầu |
| 〃 | Italic | `Italic` | present | Trang đầu |
| 〃 | Underline | `Underline` | present | Trang đầu |
| 〃 | Strikethrough | `Strikeout` | present | Trang đầu |
| 〃 | Subscript | `SubScript` | present | Trang đầu |
| 〃 | Superscript | `SuperScript` | present | Trang đầu |
| 〃 | Text Effects and Typography | `Shadowed`, `OutlineFont` | present | Trang đầu |
| 〃 | Text Highlight Color | `CharBackColor` | present | Trang đầu |
| 〃 | Font Color | `Color` | present | Trang đầu |
| Paragraph — "Đoạn văn" (V) | ↘ dialog launcher | `ParagraphDialog` | missing (launcher) | no launchers exist in HST |
| Paragraph — "Đoạn văn" (V) | Bullets | `DefaultBullet` | present | Trang đầu |
| 〃 | Numbering | `DefaultNumbering` | present | Trang đầu |
| 〃 | Multilevel List | `SetOutline` | present | Trang đầu |
| 〃 | Decrease Indent | `DecrementIndent` | present | Trang đầu |
| 〃 | Increase Indent | `IncrementIndent` | present | Trang đầu |
| 〃 | Sort | `SortDialog` | missing | — |
| 〃 | Show/Hide ¶ | `ControlCodes` | present | Trang đầu |
| 〃 | Align Left | `StartPara`, `LeftPara` | present | Trang đầu |
| 〃 | Center | `CenterPara` | present | Trang đầu |
| 〃 | Align Right | `EndPara`, `RightPara` | present | Trang đầu |
| 〃 | Justify | `JustifyPara` | present | Trang đầu |
| 〃 | Line and Paragraph Spacing | `LineSpacing` | present | Trang đầu |
| 〃 | Shading | `BackgroundColor` | present | Trang đầu |
| 〃 | Borders | `SetBorderStyle`, `BorderDialog` | elsewhere | Thiết kế Bảng; Định dạng Ảnh; Đối tượng; ≡ Bố cục |
| Styles — "Kiểu" (V) | ↘ dialog launcher | `DesignerDialog` | missing (launcher) | no launchers exist in HST |
| Styles — "Kiểu" (V) | Styles gallery | `StylesPreview` | present | Trang đầu |
| Editing — "Chỉnh sửa" (V) | Find | `SearchDialog`, `vnd.sun.star.findbar:FocusToFindbar` | present | Trang đầu |
| 〃 | Replace | `SearchDialog` | present | Trang đầu |
| 〃 | Select | `SelectAll`, `SelectionMode` | elsewhere | ≡ Trang đầu |
| Voice — "Giọng nói" (U) | Dictate "Đọc chính tả" (V) | — | infeasible: no speech engine | — |
| Editor — "Trình soạn thảo" (U) | Editor | `SpellingAndGrammarDialog` | elsewhere | Xem lại; ≡ Xem lại |
| Add-ins — "Phần bổ trợ" (U) | Add-ins | `ExtensionManager` | elsewhere | ≡ Phần mở rộng |

### Insert — "Chèn" (V) → HST: Chèn

| Group (Office) | Command (Office) | UNO in HST/LO | Status | Where in HST today |
|---|---|---|---|---|
| Pages — "Trang" (U) | Cover Page | `TitlePageDialog` | present | Chèn |
| 〃 | Blank Page | — | infeasible as one command; two page breaks give the same result | — |
| 〃 | Page Break | `InsertPagebreak` | present | Chèn |
| Tables — "Bảng" (U) | Table | `InsertTable` | present | Chèn |
| Illustrations — "Hình minh họa" (V) | Pictures | `InsertGraphic` | present | Chèn |
| 〃 | Shapes | `BasicShapes` | present | Chèn |
| 〃 | Icons | — | infeasible; the Gallery (`Gallery`) is the closest | — |
| 〃 | 3D Models | — | infeasible: no glTF insert | — |
| 〃 | SmartArt | — | infeasible: no SmartArt engine (imported SmartArt becomes shapes) | — |
| 〃 | Chart | `InsertObjectChart` | present | Chèn |
| 〃 | Screenshot | — | infeasible: no capture command | — |
| Add-ins — "Phần bổ trợ" (U) | Get Add-ins | — | infeasible: no online store, by HST policy | — |
| 〃 | My Add-ins | `ExtensionManager` | elsewhere | ≡ Phần mở rộng |
| Media — "Phương tiện" (U) | Online Videos | `InsertAVMedia` | present | Chèn |
| Links — "Liên kết" (V) | Link | `HyperlinkDialog` | present | Chèn |
| 〃 | Bookmark | `InsertBookmark` | present | Chèn |
| 〃 | Cross-reference | `InsertReferenceField` | present | Chèn |
| Comments — "Nhận xét" (U) | Comment | `InsertAnnotation` | present | Chèn |
| Header & Footer — "Đầu trang & Chân trang" (V) | Header | `InsertPageHeader` | present | Chèn |
| 〃 | Footer | `InsertPageFooter` | present | Chèn |
| 〃 | Page Number | `PageNumberWizard` | present | Chèn |
| Text — "Văn bản" (V) | Text Box | `DrawText`, `InsertFrameInteract` | present | Chèn |
| 〃 | Quick Parts | `EditGlossary` | present | Chèn |
| 〃 | WordArt | `FontworkGalleryFloater` | present | Chèn |
| 〃 | Drop Cap | `FormatDropcap` | missing | — |
| 〃 | Signature Line | `InsertSignatureLine` | elsewhere | ≡ Chèn |
| 〃 | Date & Time | `InsertDateField` | elsewhere | Tham khảo |
| 〃 | Object | `InsertObject` | present | Chèn |
| Symbols — "Ký hiệu" (U) | Equation | `InsertObjectStarMath` | present | Chèn |
| 〃 | Symbol | `CharmapControl` | present | Chèn |

### Design — "Thiết kế" (V) → HST: Thiết kế

| Group (Office) | Command (Office) | UNO in HST/LO | Status | Where in HST today |
|---|---|---|---|---|
| Document Formatting — "Định dạng Tài liệu" (U) | Themes | `ThemeDialog` | present | Thiết kế |
| 〃 | Style Set | — | infeasible: no style-set gallery | — |
| 〃 | Colors | `ThemeDialog` | present | Thiết kế |
| 〃 | Fonts | — | infeasible | — |
| 〃 | Paragraph Spacing | — | infeasible | — |
| 〃 | Effects | — | infeasible: no theme effects | — |
| 〃 | Set as Default | — | infeasible | — |
| Page Background — "Nền Trang" (U) | Watermark | `Watermark` | present | Thiết kế |
| 〃 | Page Color | `FillPageColor` | missing | — |
| 〃 | Page Borders | `PageDialog` | present | Thiết kế |

### Layout — "Bố cục" (V) → HST: Bố cục

| Group (Office) | Command (Office) | UNO in HST/LO | Status | Where in HST today |
|---|---|---|---|---|
| Page Setup — "Thiết lập Trang" (V) | ↘ dialog launcher | `PageDialog` | missing (launcher) | no launchers exist in HST |
| Page Setup — "Thiết lập Trang" (V) | Margins "Lề" (V) | `PageMargin` | present | Bố cục |
| 〃 | Orientation "Hướng" (V) | `Orientation` | present | Bố cục |
| 〃 | Size | `AttributePageSize` | present | Bố cục |
| 〃 | Columns | `PageColumnType` | present | Bố cục |
| 〃 | Breaks | `InsertBreak` | present | Bố cục |
| 〃 | Line Numbers | `LineNumberingDialog` | present | Bố cục |
| 〃 | Hyphenation | `Hyphenate` | present | Bố cục |
| Paragraph — "Đoạn văn" (V) | ↘ dialog launcher | `ParagraphDialog` | missing (launcher) | no launchers exist in HST |
| Paragraph — "Đoạn văn" (V) | Indent Left | `LeftParaMargin` | present | Bố cục |
| 〃 | Indent Right | `RightParaMargin` | present | Bố cục |
| 〃 | Spacing Before | `AboveSpacing` | present | Bố cục |
| 〃 | Spacing After | `BelowSpacing` | present | Bố cục |
| Arrange — "Sắp xếp" (V) | Position | `ObjectPosition`, `TransformDialog` | elsewhere | Định dạng Hình dạng; Đa phương tiện |
| 〃 | Wrap Text "Ngắt dòng" (V) | `WrapMenu`, `WrapOn` | present | Bố cục |
| 〃 | Bring Forward | `ObjectForwardOne`, `BringToFront` | present | Bố cục |
| 〃 | Send Backward | `ObjectBackOne`, `SendToBack` | present | Bố cục |
| 〃 | Selection Pane | `Navigator` | elsewhere | Xem |
| 〃 | Align | `ObjectAlignLeft`, `ObjectAlign` | elsewhere | Định dạng Ảnh; Định dạng Hình dạng; Đối tượng; Đa phương tiện |
| 〃 | Group | `FormatGroup` | present | Bố cục |
| 〃 | Rotate | `RotateRight`, `FlipHorizontal` | elsewhere | Định dạng Ảnh; Định dạng Hình dạng; Đa phương tiện |

### References — "Tham chiếu" (C) → HST: Tham khảo

| Group (Office) | Command (Office) | UNO in HST/LO | Status | Where in HST today |
|---|---|---|---|---|
| Table of Contents — "Mục lục" (V) | Table of Contents | `InsertMultiIndex` | present | Tham khảo |
| 〃 | Add Text | `IncrementLevel` | elsewhere | ≡ Trang đầu |
| 〃 | Update Table | `UpdateCurIndex` | present | Tham khảo |
| Footnotes — "Cước chú" (V) | ↘ dialog launcher | `FootnoteDialog` | missing (launcher) | no launchers exist in HST |
| Footnotes — "Cước chú" (V) | Insert Footnote "Chèn Cước chú" (V) | `InsertFootnote` | present | Tham khảo |
| 〃 | Insert Endnote | `InsertEndnote` | present | Tham khảo |
| 〃 | Next Footnote | — | infeasible | — |
| 〃 | Show Notes | — | infeasible | — |
| Research — "Nghiên cứu" (U) | Search | — | infeasible (online service) | — |
| 〃 | Researcher | — | infeasible (online service) | — |
| Citations & Bibliography — "Trích dẫn & Danh mục tham khảo" (V) | Insert Citation | `InsertAuthoritiesEntry` | present | Tham khảo |
| 〃 | Manage Sources | `BibliographyComponent` | present | Tham khảo |
| 〃 | Style | — | infeasible | — |
| 〃 | Bibliography | `InsertMultiIndex` | present | Tham khảo |
| Captions — "Chú thích" (V) | Insert Caption | `InsertCaptionDialog` | present | Tham khảo |
| 〃 | Insert Table of Figures | `InsertMultiIndex` | present | Tham khảo |
| 〃 | Update Table | `UpdateCurIndex` | present | Tham khảo |
| 〃 | Cross-reference | `InsertReferenceField` | present | Tham khảo |
| Index — "Chỉ mục" (U) | Mark Entry | `InsertIndexesEntry` | present | Tham khảo |
| 〃 | Insert Index | `InsertMultiIndex` | present | Tham khảo |
| 〃 | Update Index | `UpdateCurIndex` | present | Tham khảo |
| Table of Authorities — "Bảng Trích dẫn" (U) | Mark Citation | — | infeasible | — |
| 〃 | Insert Table of Authorities | — | infeasible | — |

### Mailings — "Gửi thư" (V) → HST: Gửi thư

| Group (Office) | Command (Office) | UNO in HST/LO | Status | Where in HST today |
|---|---|---|---|---|
| Create — "Tạo" (V) | Envelopes | `InsertEnvelope` | elsewhere | Nhà phát triển; ≡ Chèn; ≡ Nhà phát triển |
| 〃 | Labels | `InsertLabels` | missing | — |
| Start Mail Merge — "Bắt đầu Phối Thư" (U) | Start Mail Merge | `MailMergeWizard` | present | Gửi thư |
| 〃 | Select Recipients | `AddressBookSource`, `ChangeDatabaseField` | present | Gửi thư |
| 〃 | Edit Recipient List | `ViewDataSourceBrowser` | present | Gửi thư |
| Write & Insert Fields — "Viết & Chèn Trường" (U) | Highlight Merge Fields | `Marks` | elsewhere | ≡ Xem |
| 〃 | Address Block | `MailMergeWizard` | present | Gửi thư |
| 〃 | Greeting Line | `MailMergeWizard` | present | Gửi thư |
| 〃 | Insert Merge Field | `InsertFieldCtrl` | elsewhere | Chèn; Tham khảo; ≡ Tham khảo |
| 〃 | Rules | — | infeasible | — |
| 〃 | Match Fields | — | infeasible | — |
| 〃 | Update Labels | — | infeasible | — |
| Preview Results — "Xem trước Kết quả" (U) | Preview Results | `MailMergeCurrentEntry` | missing | — |
| 〃 | First/Previous/Next/Last Record | `MailMergeFirstEntry`, `MailMergeNextEntry` | missing | — |
| 〃 | Find Recipient | — | infeasible | — |
| 〃 | Check for Errors | — | infeasible | — |
| Finish — "Hoàn tất" (U) | Finish & Merge | `MailMergeCreateDocuments`, `MergeDialog` | present | Gửi thư |

### Review — "Xem lại" (V) → HST: Xem lại

| Group (Office) | Command (Office) | UNO in HST/LO | Status | Where in HST today |
|---|---|---|---|---|
| Proofing — "Soát lỗi" (U) | Spelling & Grammar | `SpellingAndGrammarDialog` | present | Xem lại |
| 〃 | Thesaurus | `ThesaurusDialog` | present | Xem lại |
| 〃 | Word Count | `WordCountDialog` | present | Xem lại |
| Speech — "Giọng nói" (U) | Read Aloud | — | infeasible: no TTS engine | — |
| Accessibility — "Trợ năng" (U) | Check Accessibility | `AccessibilityCheck` | missing | — |
| Language — "Ngôn ngữ" (U) | Translate | — | infeasible offline: no translation engine in this build | — |
| 〃 | Language | `SetLanguageAllTextMenu`, `LanguageStatus` | elsewhere | ≡ Xem lại |
| Comments — "Nhận xét" (U) | New Comment | `InsertAnnotation` | present | Xem lại |
| 〃 | Delete | `DeleteComment` | present | Xem lại |
| 〃 | Previous | `PreviousAnnotation` | missing | — |
| 〃 | Next | `NextAnnotation` | missing | — |
| 〃 | Show Comments | `ShowAnnotations` | missing | — |
| Tracking — "Theo dõi" (V) | Track Changes "Theo dõi Thay đổi" (V) | `TrackChanges` | present | Xem lại |
| 〃 | Display for Review | `ShowTrackedChanges` | present | Xem lại |
| 〃 | Show Markup | `ShowTrackedChanges` | present | Xem lại |
| 〃 | Reviewing Pane | `AcceptTrackedChanges` | present | Xem lại |
| Changes — "Thay đổi" (U) | Accept | `AcceptTrackedChange` | present | Xem lại |
| 〃 | Reject | `RejectTrackedChange` | present | Xem lại |
| 〃 | Previous | `PreviousTrackedChange` | present | Xem lại |
| 〃 | Next | `NextTrackedChange` | present | Xem lại |
| Compare — "So sánh" (U) | Compare | `CompareDocuments` | present | Xem lại |
| 〃 | Combine | `MergeDocuments` | present | Xem lại |
| Protect — "Bảo vệ" (U) | Block Authors | — | infeasible | — |
| 〃 | Restrict Editing | `ProtectTraceChangeMode` | present | Xem lại |
| Ink — "Viết tay" (U) | Hide Ink | — | infeasible: no ink layer | — |

### View — "Xem" (C) → HST: Xem

| Group (Office) | Command (Office) | UNO in HST/LO | Status | Where in HST today |
|---|---|---|---|---|
| Views — "Dạng xem" (U) | Read Mode | — | infeasible; `FullScreen` is the closest | — |
| 〃 | Print Layout | `PrintLayout` | present | Xem |
| 〃 | Web Layout | `BrowseView` | present | Xem |
| 〃 | Outline | — | infeasible; the Navigator headings are the closest | — |
| 〃 | Draft | — | infeasible | — |
| Immersive — "Chân thực" (U) | Focus | `FullScreen` | present | Xem |
| 〃 | Immersive Reader | — | infeasible | — |
| Page Movement — "Di chuyển Trang" (U) | Vertical | — | infeasible | — |
| 〃 | Side to Side | — | infeasible | — |
| Show — "Hiện" (U) | Ruler | `Ruler` | present | Xem |
| 〃 | Gridlines | `GridVisible` | present | Xem |
| 〃 | Navigation Pane | `Navigator` | present | Xem |
| Zoom — "Thu phóng" (V) | Zoom | `Zoom` | present | Xem |
| 〃 | 100% | `Zoom100Percent` | present | Xem |
| 〃 | One Page | `ZoomPage` | present | Xem |
| 〃 | Multiple Pages | — | infeasible: Writer has a multi-page view only through the zoom slider/status bar (UNVERIFIED) | — |
| 〃 | Page Width | `ZoomPageWidth` | present | Xem |
| Window — "Cửa sổ" (U) | New Window | `NewWindow` | present | Xem |
| 〃 | Arrange All | — | infeasible | — |
| 〃 | Split | — | infeasible in Writer | — |
| 〃 | View Side by Side | — | infeasible | — |
| 〃 | Switch Windows | `WindowList` | missing | — |
| Macros — "Macro" (U) | Macros | `MacroDialog`, `RunMacro` | elsewhere | Nhà phát triển; ≡ Nhà phát triển |

### Help — "Trợ giúp" (V) → HST: — (tab missing)

| Group (Office) | Command (Office) | UNO in HST/LO | Status | Where in HST today |
|---|---|---|---|---|
| Help — "Trợ giúp" (U) | Help | `HelpIndex` | elsewhere | ≡ Tập tin |
| 〃 | Contact Support | — | HST equivalent: the beta.5 report-a-bug command (in progress) | — |
| 〃 | Feedback | `SendFeedback` | missing | — |
| 〃 | Show Training | — | infeasible | — |
| 〃 | What's New | — | infeasible | — |

### Developer — "Nhà phát triển" (U) → HST: Nhà phát triển

| Group (Office) | Command (Office) | UNO in HST/LO | Status | Where in HST today |
|---|---|---|---|---|
| Code — "Mã" (U) | Visual Basic | `BasicIDEAppear`, `org.hst.office.vi:EditVba` | present | Nhà phát triển |
| 〃 | Macros | `MacroDialog` | present | Nhà phát triển |
| 〃 | Record Macro | `MacroRecorder` | elsewhere | ≡ Nhà phát triển |
| 〃 | Pause Recording | — | infeasible | — |
| 〃 | Macro Security | `OptionsSecurityDialog` | missing | — |
| Add-ins — "Phần bổ trợ" (U) | Word Add-ins | `ExtensionManager` | elsewhere | ≡ Phần mở rộng |
| 〃 | COM Add-ins | — | infeasible | — |
| Controls — "Điều khiển" (U) | Rich Text Content Control | `InsertContentControl` | missing | — |
| 〃 | Plain Text Content Control | `InsertPlainTextContentControl` | missing | — |
| 〃 | Picture Content Control | `InsertPictureContentControl` | missing | — |
| 〃 | Check Box Content Control | `InsertCheckboxContentControl` | missing | — |
| 〃 | Combo Box Content Control | `InsertComboBoxContentControl` | missing | — |
| 〃 | Drop-Down List Content Control | `InsertDropdownContentControl` | missing | — |
| 〃 | Date Picker Content Control | `InsertDateContentControl` | missing | — |
| 〃 | Design Mode | `SwitchControlDesignMode` | elsewhere | Biểu mẫu |
| 〃 | Properties | `ContentControlProperties` | missing | — |
| 〃 | Legacy Tools | `CheckBox`, `Edit` | elsewhere | Biểu mẫu; ≡ Biểu mẫu |
| Mapping — "Ánh xạ" (U) | XML Mapping Pane | — | infeasible | — |
| Protect — "Bảo vệ" (U) | Restrict Editing | `ProtectTraceChangeMode` | elsewhere | Xem lại; ≡ Xem lại |
| Templates — "Mẫu" (U) | Document Template | `TemplateManager` | missing | — |

### Table Design (ctx) — "Thiết kế Bảng" (V) → HST: Thiết kế Bảng

| Group (Office) | Command (Office) | UNO in HST/LO | Status | Where in HST today |
|---|---|---|---|---|
| Table Style Options — "Tùy chọn Kiểu Bảng" (U) | Header Row / Total Row / Banded Rows / First Column / Last Column / Banded Columns | — | infeasible | — |
| Table Styles — "Kiểu Bảng" (U) | Table Styles gallery | `AutoFormat` | present | Thiết kế Bảng |
| 〃 | Shading | `TableCellBackgroundColor` | present | Thiết kế Bảng |
| Borders — "Viền" (U) | ↘ dialog launcher | `BorderDialog` | missing (launcher) | no launchers exist in HST |
| Borders — "Viền" (U) | Border Styles | — | infeasible | — |
| 〃 | Line Style | `LineStyle` | present | Thiết kế Bảng |
| 〃 | Line Weight | `LineStyle` | present | Thiết kế Bảng |
| 〃 | Pen Color | `FrameLineColor` | present | Thiết kế Bảng |
| 〃 | Borders | `SetBorderStyle` | present | Thiết kế Bảng |
| 〃 | Border Painter | — | infeasible | — |

### Table Layout (ctx) — "Bố trí Bảng" (V) → HST: Bố trí Bảng

| Group (Office) | Command (Office) | UNO in HST/LO | Status | Where in HST today |
|---|---|---|---|---|
| Table — "Bảng" (U) | Select | `SelectTable`, `EntireRow` | present | Bố trí Bảng |
| 〃 | View Gridlines | `TableBoundaries` | elsewhere | ≡ Bố trí Bảng |
| 〃 | Properties | `TableDialog` | present | Bố trí Bảng |
| Draw — "Vẽ" (U) | Draw Table | — | infeasible | — |
| 〃 | Eraser | — | infeasible | — |
| Rows & Columns — "Hàng và Cột" (V) | ↘ dialog launcher | `InsertRowDialog` | missing (launcher) | no launchers exist in HST |
| Rows & Columns — "Hàng và Cột" (V) | Delete | `DeleteRows`, `DeleteColumns`, `DeleteTable` | present | Bố trí Bảng |
| 〃 | Insert Above | `InsertRowsBefore` | present | Bố trí Bảng |
| 〃 | Insert Below | `InsertRowsAfter` | present | Bố trí Bảng |
| 〃 | Insert Left | `InsertColumnsBefore` | present | Bố trí Bảng |
| 〃 | Insert Right | `InsertColumnsAfter` | present | Bố trí Bảng |
| Merge — "Phối" (U) | Merge Cells | `MergeCells` | present | Bố trí Bảng |
| 〃 | Split Cells | `SplitCell` | present | Bố trí Bảng |
| 〃 | Split Table | `SplitTable` | present | Bố trí Bảng |
| Cell Size — "Kích cỡ Ô" (U) | ↘ dialog launcher | `TableDialog` | missing (launcher) | no launchers exist in HST |
| Cell Size — "Kích cỡ Ô" (U) | AutoFit | `OptimizeTable`, `SetOptimalColumnWidth` | present | Bố trí Bảng |
| 〃 | Height | `SetRowHeight` | elsewhere | ≡ Bố trí Bảng |
| 〃 | Width | `SetColumnWidth` | elsewhere | ≡ Bố trí Bảng |
| 〃 | Distribute Rows | `DistributeRows` | elsewhere | ≡ Bố trí Bảng |
| 〃 | Distribute Columns | `DistributeColumns` | elsewhere | ≡ Bố trí Bảng |
| Alignment — "Căn chỉnh" (V) | Cell alignment (9) | `CellVertTop`, `CellVertCenter`, `CellVertBottom` | present | Bố trí Bảng |
| 〃 | Text Direction | `TextdirectionTopToBottom` | missing | — |
| 〃 | Cell Margins | `TableDialog` | present | Bố trí Bảng |
| Data — "Dữ liệu" (V) | Sort | `TableSort` | present | Bố trí Bảng |
| 〃 | Repeat Header Rows | `HeadingRowsRepeat` | elsewhere | ≡ Bố trí Bảng |
| 〃 | Convert to Text | `ConvertTableToText` | elsewhere | ≡ Bố trí Bảng |
| 〃 | Formula | `InsertFormula` | present | Bố trí Bảng |

### Picture Format (ctx) — "Định dạng Ảnh" (V) → HST: Định dạng Ảnh

| Group (Office) | Command (Office) | UNO in HST/LO | Status | Where in HST today |
|---|---|---|---|---|
| Adjust — "Điều chỉnh" (U) | Remove Background | — | infeasible | — |
| 〃 | Corrections | `GrafLuminance`, `GrafContrast` | present | Định dạng Ảnh |
| 〃 | Color | `GrafMode`, `ColorSettings` | present | Định dạng Ảnh |
| 〃 | Artistic Effects | `GraphicFilterToolbox` | present | Định dạng Ảnh |
| 〃 | Transparency | `GrafTransparence` | present | Định dạng Ảnh |
| 〃 | Compress Pictures | `CompressGraphic` | present | Định dạng Ảnh |
| 〃 | Change Picture | `ChangePicture` | elsewhere | ≡ Định dạng Ảnh |
| 〃 | Reset Picture | — | infeasible | — |
| Picture Styles — "Kiểu Ảnh" (U) | ↘ dialog launcher | `GraphicDialog` | missing (launcher) | no launchers exist in HST |
| Picture Styles — "Kiểu Ảnh" (U) | Picture Styles gallery | — | infeasible | — |
| 〃 | Picture Border | `FrameLineColor`, `XLineColor` | present | Định dạng Ảnh |
| 〃 | Picture Effects | `FillShadow` | missing | — |
| 〃 | Picture Layout | — | infeasible | — |
| Accessibility — "Trợ năng" (U) | Alt Text | `ObjectTitleDescription` | elsewhere | ≡ Định dạng Ảnh; ≡ Định dạng Hình dạng; ≡ Đối tượng; ≡ Đa phương tiện |
| Arrange — "Sắp xếp" (V) | Position | `ObjectPosition`, `TransformDialog` | elsewhere | Định dạng Hình dạng; Đa phương tiện |
| 〃 | Wrap Text "Ngắt dòng" (V) | `WrapMenu`, `WrapOn` | present | Định dạng Ảnh |
| 〃 | Bring Forward | `ObjectForwardOne` | present | Định dạng Ảnh |
| 〃 | Send Backward | `ObjectBackOne` | present | Định dạng Ảnh |
| 〃 | Selection Pane | `Navigator` | elsewhere | Xem |
| 〃 | Align | `ObjectAlignLeft` | present | Định dạng Ảnh |
| 〃 | Group | `FormatGroup` | elsewhere | Bố cục; Định dạng Hình dạng |
| 〃 | Rotate | `RotateRight`, `FlipHorizontal` | present | Định dạng Ảnh |
| Size — "Kích cỡ" (V) | ↘ dialog launcher | `GraphicDialog` | missing (launcher) | no launchers exist in HST |
| Size — "Kích cỡ" (V) | Crop | `Crop` | present | Định dạng Ảnh |
| 〃 | Height / Width | `GraphicDialog`, `TransformDialog` | present | Định dạng Ảnh |

### Shape Format (ctx) — "Định dạng Hình dạng" (V) → HST: Định dạng Hình dạng

| Group (Office) | Command (Office) | UNO in HST/LO | Status | Where in HST today |
|---|---|---|---|---|
| Insert Shapes — "Chèn Hình dạng" (V) | Shapes | `BasicShapes` | elsewhere | Chèn |
| 〃 | Edit Shape | `ToggleObjectBezierMode` | present | Định dạng Hình dạng |
| 〃 | Text Box | `DrawText` | elsewhere | Chèn; ≡ Chèn |
| Shape Styles — "Kiểu Hình dạng" (V) | ↘ dialog launcher | `FormatArea` | missing (launcher) | no launchers exist in HST |
| Shape Styles — "Kiểu Hình dạng" (V) | Shape Styles gallery | — | infeasible | — |
| 〃 | Shape Fill | `FillColor`, `FillStyle` | present | Định dạng Hình dạng |
| 〃 | Shape Outline | `XLineColor` | present | Định dạng Hình dạng |
| 〃 | Shape Effects | `FillShadow` | missing | — |
| WordArt Styles — "Kiểu WordArt" (U) | WordArt Styles | `FontworkGalleryFloater` | elsewhere | Chèn; ≡ Chèn |
| Text — "Văn bản" (V) | Text Direction | — | infeasible | — |
| 〃 | Align Text | — | infeasible | — |
| 〃 | Create Link | `ChainFrames` | elsewhere | Đối tượng; ≡ Đối tượng |
| Accessibility — "Trợ năng" (U) | Alt Text | `ObjectTitleDescription` | elsewhere | ≡ Định dạng Ảnh; ≡ Định dạng Hình dạng; ≡ Đối tượng; ≡ Đa phương tiện |
| Arrange — "Sắp xếp" (V) | Position | `ObjectPosition`, `TransformDialog` | present | Định dạng Hình dạng |
| 〃 | Wrap Text "Ngắt dòng" (V) | `WrapMenu`, `WrapOn` | present | Định dạng Hình dạng |
| 〃 | Bring Forward | `ObjectForwardOne` | present | Định dạng Hình dạng |
| 〃 | Send Backward | `ObjectBackOne` | present | Định dạng Hình dạng |
| 〃 | Selection Pane | `Navigator` | elsewhere | Xem |
| 〃 | Align | `ObjectAlignLeft` | present | Định dạng Hình dạng |
| 〃 | Group | `FormatGroup` | present | Định dạng Hình dạng |
| 〃 | Rotate | `RotateRight`, `FlipHorizontal` | present | Định dạng Hình dạng |
| Size — "Kích cỡ" (V) | ↘ dialog launcher | `TransformDialog` | missing (launcher) | no launchers exist in HST |
| Size — "Kích cỡ" (V) | Height / Width | `TransformDialog` | present | Định dạng Hình dạng |

### Header & Footer (ctx) — "Đầu trang & Chân trang" (V) → HST: — (tab missing)

| Group (Office) | Command (Office) | UNO in HST/LO | Status | Where in HST today |
|---|---|---|---|---|
| Header & Footer — "Đầu trang & Chân trang" (V) | Header | `InsertPageHeader` | elsewhere | Chèn; ≡ Bố cục |
| 〃 | Footer | `InsertPageFooter` | elsewhere | Chèn; ≡ Bố cục |
| 〃 | Page Number | `PageNumberWizard` | elsewhere | Chèn; ≡ Chèn; ≡ Bố cục |
| Insert — "Chèn" (V) | Date & Time | `InsertDateField` | elsewhere | Tham khảo |
| 〃 | Document Info | `InsertFieldCtrl` | elsewhere | Chèn; Tham khảo; ≡ Tham khảo |
| 〃 | Quick Parts | `EditGlossary` | elsewhere | Chèn; ≡ Chèn |
| 〃 | Pictures | `InsertGraphic` | elsewhere | Chèn |
| Navigation — "Dẫn hướng" (U) | Go to Header / Go to Footer | — | infeasible | — |
| 〃 | Previous / Next | — | infeasible | — |
| 〃 | Link to Previous | — | infeasible | — |
| Options — "Tùy chọn" (U) | Different First Page | `PageDialog` | elsewhere | Thiết kế; Bố cục; ≡ Bố cục |
| 〃 | Different Odd & Even Pages | `PageDialog` | elsewhere | Thiết kế; Bố cục; ≡ Bố cục |
| 〃 | Show Document Text | — | infeasible | — |
| Position — "Vị trí" (U) | Header from Top / Footer from Bottom | `PageDialog` | elsewhere | Thiết kế; Bố cục; ≡ Bố cục |
| Close — "Đóng" (U) | Close Header and Footer | — | infeasible | — |

### Chart Design (ctx) — "Thiết kế Biểu đồ" (V) → HST: Thiết kế Biểu đồ

| Group (Office) | Command (Office) | UNO in HST/LO | Status | Where in HST today |
|---|---|---|---|---|
| Chart Layouts — "Bố trí Biểu đồ" (U) | Add Chart Element | `InsertMenuTitles`, `InsertMenuLegend` | present | Thiết kế Biểu đồ |
| 〃 | Quick Layout | — | infeasible | — |
| Chart Styles — "Kiểu Biểu đồ" (U) | Change Colors | — | infeasible | — |
| 〃 | Chart Styles gallery | — | infeasible | — |
| Data — "Dữ liệu" (V) | Switch Row/Column | `DataInRows`, `DataInColumns` | missing | — |
| 〃 | Select Data | `DataRanges` | present | Thiết kế Biểu đồ |
| 〃 | Edit Data | `DiagramData` | present | Thiết kế Biểu đồ |
| 〃 | Refresh Data | — | infeasible | — |
| Type — "Loại" (U) | Change Chart Type | `DiagramType` | present | Thiết kế Biểu đồ |

### Chart Format (ctx) — "Định dạng" (V) → HST: Định dạng Biểu đồ

| Group (Office) | Command (Office) | UNO in HST/LO | Status | Where in HST today |
|---|---|---|---|---|
| Current Selection — "Vùng chọn Hiện tại" (V) | Chart Elements | `ChartElementSelector` | missing | — |
| 〃 | Format Selection | `FormatSelection` | present | Định dạng Biểu đồ |
| 〃 | Reset to Match Style | `ResetDataPoint`, `ResetAllDataPoints` | missing | — |
| Insert Shapes — "Chèn Hình dạng" (V) | Shapes | `BasicShapes` | elsewhere | Chèn |
| Shape Styles — "Kiểu Hình dạng" (V) | Shape Fill / Outline / Effects | `FillColor`, `XLineColor` | elsewhere | Định dạng Hình dạng |
| Arrange — "Sắp xếp" (V) | Bring Forward | `ObjectForwardOne` | present | Định dạng Biểu đồ |
| 〃 | Send Backward | `ObjectBackOne` | present | Định dạng Biểu đồ |
| Size — "Kích cỡ" (V) | Height / Width | `TransformDialog` | elsewhere | Định dạng Hình dạng; Đa phương tiện |

## Excel → HST Sheets

### Home — "Trang chủ" (C) → HST: Trang đầu

| Group (Office) | Command (Office) | UNO in HST/LO | Status | Where in HST today |
|---|---|---|---|---|
| Clipboard — "Bảng tạm" (V) | ↘ dialog launcher | `—` | infeasible (no Office Clipboard pane in LO) | no launchers exist in HST |
| Clipboard — "Bảng tạm" (V) | Paste "Dán" (V) | `Paste` | present | Trang đầu |
| 〃 | Paste Special | `PasteSpecial` | missing | — |
| 〃 | Cut | `Cut` | present | Trang đầu |
| 〃 | Copy | `Copy` | present | Trang đầu |
| 〃 | Format Painter "Bút Định dạng" (V) | `FormatPaintbrush` | present | Trang đầu |
| Font — "Phông chữ" (C) | ↘ dialog launcher | `FormatCellDialog` | missing (launcher) | no launchers exist in HST |
| Font — "Phông chữ" (C) | Font | `CharFontName` | present | Trang đầu |
| 〃 | Font Size | `FontHeight` | present | Trang đầu |
| 〃 | Increase Font Size | `Grow` | present | Trang đầu |
| 〃 | Decrease Font Size | `Shrink` | present | Trang đầu |
| 〃 | Bold | `Bold` | present | Trang đầu |
| 〃 | Italic | `Italic` | present | Trang đầu |
| 〃 | Underline | `Underline` | present | Trang đầu |
| 〃 | Borders | `SetBorderStyle` | present | Trang đầu |
| 〃 | Fill Color | `BackgroundColor` | present | Trang đầu |
| 〃 | Font Color | `Color` | present | Trang đầu |
| Alignment — "Căn chỉnh" (V) | ↘ dialog launcher | `FormatCellDialog` | missing (launcher) | no launchers exist in HST |
| Alignment — "Căn chỉnh" (V) | Top/Middle/Bottom Align | `AlignTop`, `AlignVCenter`, `AlignBottom` | present | Trang đầu |
| 〃 | Orientation "Hướng" (V) | — | infeasible | — |
| 〃 | Wrap Text "Ngắt dòng" (V) | `WrapText` | present | Trang đầu |
| 〃 | Align Left/Center/Right | `AlignLeft`, `AlignHorizontalCenter`, `AlignRight` | present | Trang đầu |
| 〃 | Decrease/Increase Indent | `DecrementIndent`, `IncrementIndent` | present | Trang đầu |
| 〃 | Merge & Center | `ToggleMergeCells`, `MergeCells` | present | Trang đầu |
| Number — "Số" (U) | ↘ dialog launcher | `FormatCellDialog` | missing (launcher) | no launchers exist in HST |
| Number — "Số" (U) | Number Format | `NumberFormatType` | present | Trang đầu |
| 〃 | Accounting Number Format | `NumberFormatCurrency` | present | Trang đầu |
| 〃 | Percent Style | `NumberFormatPercent` | present | Trang đầu |
| 〃 | Comma Style | `NumberFormatThousands` | missing | — |
| 〃 | Increase Decimal | `NumberFormatIncDecimals` | present | Trang đầu |
| 〃 | Decrease Decimal | `NumberFormatDecDecimals` | present | Trang đầu |
| Styles — "Kiểu" (V) | Conditional Formatting "Định dạng có Điều kiện" (V) | `ConditionalFormatMenu` | present | Trang đầu |
| 〃 | Format as Table | `AutoFormat` | present | Trang đầu |
| 〃 | Cell Styles | `StyleApply` | missing | — |
| Cells — "Ô" (V) | Insert | `Insert`, `InsertRowsBefore`, `InsertColumnsBefore` | present | Trang đầu |
| 〃 | Delete | `DeleteRows`, `DeleteColumns` | present | Trang đầu |
| 〃 | Format | `RowOperations`, `ColumnOperations`, `RenameTable` | present | Trang đầu |
| Editing — "Chỉnh sửa" (V) | AutoSum "Tự động Tính tổng" (V) | `AutoSum` | present | Trang đầu |
| 〃 | Fill | `FillDown` | present | Trang đầu |
| 〃 | Clear | `ClearContents`, `Delete` | present | Trang đầu |
| 〃 | Sort & Filter "Sắp xếp & Lọc" (V) | `SortAscending`, `DataFilterAutoFilter` | present | Trang đầu |
| 〃 | Find & Select "Tìm & Chọn" (V) | `SearchDialog` | present | Trang đầu |
| Analysis — "Phân tích" (U) | Analyze Data | — | infeasible | — |

### Insert — "Chèn" (V) → HST: Chèn

| Group (Office) | Command (Office) | UNO in HST/LO | Status | Where in HST today |
|---|---|---|---|---|
| Tables — "Bảng" (U) | PivotTable | `DataDataPilotRun` | present | Chèn |
| 〃 | Recommended PivotTables | — | infeasible | — |
| 〃 | Table | `DefineDBName`, `InsertCalcTable` | elsewhere | ≡ Dữ liệu |
| Illustrations — "Hình minh họa" (V) | Pictures | `InsertGraphic` | present | Chèn |
| 〃 | Shapes | `BasicShapes` | present | Chèn |
| 〃 | Icons | — | infeasible; the Gallery (`Gallery`) is the closest | — |
| 〃 | 3D Models | — | infeasible: no glTF insert | — |
| 〃 | SmartArt | — | infeasible: no SmartArt engine (imported SmartArt becomes shapes) | — |
| 〃 | Screenshot | — | infeasible: no capture command | — |
| Add-ins — "Phần bổ trợ" (U) | Get Add-ins | — | infeasible: no online store, by HST policy | — |
| 〃 | My Add-ins | `ExtensionManager` | elsewhere | ≡ Phần mở rộng |
| Charts — "Biểu đồ" (U) | Recommended Charts | — | infeasible | — |
| 〃 | Chart types (Column/Line/Pie/Bar/Area/Scatter...) | `InsertObjectChart` | present | Chèn |
| 〃 | Maps | — | infeasible | — |
| 〃 | PivotChart | `InsertObjectChart` | present | Chèn |
| Tours — "Chuyến tham quan" (U) | 3D Map | — | infeasible | — |
| Sparklines — "Biểu đồ thu nhỏ" (V) | Line / Column / Win-Loss | `InsertSparkline` | present | Chèn |
| Filters — "Bộ lọc" (U) | Slicer | — | infeasible | — |
| 〃 | Timeline | — | infeasible | — |
| Links — "Liên kết" (V) | Link | `HyperlinkDialog` | present | Chèn |
| Comments — "Nhận xét" (U) | Comment | `InsertAnnotation` | present | Chèn |
| Text — "Văn bản" (V) | Text Box | `DrawText` | present | Chèn |
| 〃 | Header & Footer | `EditHeaderAndFooter` | present | Chèn |
| 〃 | WordArt | `FontworkGalleryFloater` | elsewhere | ≡ Chèn |
| 〃 | Signature Line | `InsertSignatureLine` | missing | — |
| 〃 | Object | `InsertObject` | present | Chèn |
| Symbols — "Ký hiệu" (U) | Equation | `InsertObjectStarMath` | present | Chèn |
| 〃 | Symbol | `CharmapControl` | present | Chèn |

### Page Layout — "Bố trí Trang" (V) → HST: Bố trí Trang

| Group (Office) | Command (Office) | UNO in HST/LO | Status | Where in HST today |
|---|---|---|---|---|
| Themes — "Chủ đề" (U) | Themes | `ChooseDesign` | present | Bố trí Trang |
| 〃 | Colors | — | infeasible | — |
| 〃 | Fonts | — | infeasible | — |
| 〃 | Effects | — | infeasible: no theme effects | — |
| Page Setup — "Thiết lập Trang" (V) | ↘ dialog launcher | `PageFormatDialog` | missing (launcher) | no launchers exist in HST |
| Page Setup — "Thiết lập Trang" (V) | Margins "Lề" (V) | `PageFormatDialog` | present | Bố trí Trang |
| 〃 | Orientation "Hướng" (V) | — | infeasible | — |
| 〃 | Size | — | infeasible | — |
| 〃 | Print Area "Vùng In" (V) | `DefinePrintArea`, `EditPrintArea` | present | Bố trí Trang |
| 〃 | Breaks | `InsertRowBreak`, `InsertColumnBreak` | elsewhere | ≡ Bố trí Trang |
| 〃 | Background | `PageFormatDialog` | present | Bố trí Trang |
| 〃 | Print Titles | `EditPrintArea` | present | Bố trí Trang |
| Scale to Fit — "Co giãn cho vừa" (V) | ↘ dialog launcher | `PageFormatDialog` | missing (launcher) | no launchers exist in HST |
| Scale to Fit — "Co giãn cho vừa" (V) | Width / Height / Scale | `PageFormatDialog` | present | Bố trí Trang |
| Sheet Options — "Tùy chọn Trang tính" (U) | ↘ dialog launcher | `PageFormatDialog` | missing (launcher) | no launchers exist in HST |
| Sheet Options — "Tùy chọn Trang tính" (U) | Gridlines View/Print | `ToggleSheetGrid` | present | Bố trí Trang |
| 〃 | Headings View/Print | `ViewRowColumnHeaders` | present | Bố trí Trang |
| Arrange — "Sắp xếp" (V) | Bring Forward | `ObjectForwardOne` | present | Bố trí Trang |
| 〃 | Send Backward | `ObjectBackOne` | present | Bố trí Trang |
| 〃 | Selection Pane | `Navigator` | missing | — |
| 〃 | Align | `ObjectAlign` | present | Bố trí Trang |
| 〃 | Group | `FormatGroup` | present | Bố trí Trang |
| 〃 | Rotate | `ToggleObjectRotateMode` | present | Bố trí Trang |

### Formulas — "Công thức" (V) → HST: Công thức

| Group (Office) | Command (Office) | UNO in HST/LO | Status | Where in HST today |
|---|---|---|---|---|
| Function Library — "Thư viện Hàm" (U) | Insert Function | `FunctionDialog` | present | Công thức |
| 〃 | AutoSum "Tự động Tính tổng" (V) | `AutoSum` | present | Công thức |
| 〃 | Recently Used / Financial / Logical / Text / Date & Time / Lookup & Reference / Math & Trig / More Functions | `FunctionDialog` | present | Công thức |
| Defined Names — "Tên đã Xác định" (U) | Name Manager | `DefineName` | present | Công thức |
| 〃 | Define Name | `AddName` | present | Công thức |
| 〃 | Use in Formula | `InsertName` | elsewhere | ≡ Chèn |
| 〃 | Create from Selection | `CreateNames` | missing | — |
| Formula Auditing — "Kiểm nghiệm Công thức" (V) | Trace Precedents | `ShowPrecedents` | present | Công thức |
| 〃 | Trace Dependents | `ShowDependents` | present | Công thức |
| 〃 | Remove Arrows | `ClearArrows` | elsewhere | ≡ Nhà phát triển |
| 〃 | Show Formulas | `ToggleFormula` | present | Công thức |
| 〃 | Error Checking | `ShowErrors` | present | Công thức |
| 〃 | Evaluate Formula | — | infeasible | — |
| 〃 | Watch Window | — | infeasible | — |
| Calculation — "Tính toán" (U) | Calculation Options | `AutomaticCalculation` | present | Công thức |
| 〃 | Calculate Now | `CalculateHard`, `Calculate` | present | Công thức |
| 〃 | Calculate Sheet | `Calculate` | present | Công thức |

### Data — "Dữ liệu" (V) → HST: Dữ liệu

| Group (Office) | Command (Office) | UNO in HST/LO | Status | Where in HST today |
|---|---|---|---|---|
| Get & Transform Data — "Lấy & Chuyển đổi Dữ liệu" (U) | Get Data | `InsertExternalDataSource`, `DataProvider` | present | Dữ liệu |
| 〃 | From Text/CSV | `org.hst.office.vi:ImportCsv` | missing | — |
| 〃 | From Web | `InsertExternalDataSource` | present | Dữ liệu |
| 〃 | From Table/Range | — | infeasible | — |
| 〃 | Recent Sources | — | infeasible | — |
| 〃 | Existing Connections | `ViewDataSourceBrowser` | elsewhere | ≡ Nhà phát triển |
| Queries & Connections — "Truy vấn & Kết nối" (U) | Refresh All | `DataAreaRefresh`, `DataProviderRefresh` | present | Dữ liệu |
| 〃 | Queries & Connections | — | infeasible | — |
| 〃 | Properties | — | infeasible | — |
| 〃 | Edit Links | `EditLinks` | missing | — |
| Data Types — "Kiểu Dữ liệu" (U) | Stocks / Geography | — | infeasible | — |
| Sort & Filter — "Sắp xếp & Lọc" (V) | Sort A to Z | `SortAscending` | present | Dữ liệu |
| 〃 | Sort Z to A | `SortDescending` | present | Dữ liệu |
| 〃 | Sort | `DataSort` | present | Dữ liệu |
| 〃 | Filter | `DataFilterAutoFilter` | present | Dữ liệu |
| 〃 | Clear | `DataFilterRemoveFilter` | elsewhere | ≡ Dữ liệu |
| 〃 | Reapply | — | infeasible | — |
| 〃 | Advanced | `DataFilterSpecialFilter` | present | Dữ liệu |
| Data Tools — "Công cụ Dữ liệu" (U) | Text to Columns | `TextToColumns` | present | Dữ liệu |
| 〃 | Flash Fill | — | infeasible | — |
| 〃 | Remove Duplicates | `HandleDuplicateRecords` | present | Dữ liệu |
| 〃 | Data Validation | `Validation` | present | Dữ liệu |
| 〃 | Consolidate | `DataConsolidate` | present | Dữ liệu |
| 〃 | Relationships | — | infeasible | — |
| 〃 | Manage Data Model | — | infeasible | — |
| Forecast — "Dự báo" (U) | What-If Analysis "Phân tích Giả định" (V) | `GoalSeekDialog`, `TableOperationDialog`, `ScenarioManager` | present | Dữ liệu |
| 〃 | Forecast Sheet | — | infeasible | — |
| Outline — "Dàn bài" (V) | Group | `Group` | present | Dữ liệu |
| 〃 | Ungroup | `Ungroup` | present | Dữ liệu |
| 〃 | Subtotal | `DataSubTotals` | present | Dữ liệu |
| 〃 | Show/Hide Detail | `ShowDetail`, `HideDetail` | present | Dữ liệu |
| Analysis — "Phân tích" (U) | Data Analysis | `DescriptiveStatisticsDialog` | present | Dữ liệu |
| 〃 | Solver | `SolverDialog` | present | Dữ liệu |

### Review — "Xem lại" (V) → HST: Xem lại

| Group (Office) | Command (Office) | UNO in HST/LO | Status | Where in HST today |
|---|---|---|---|---|
| Proofing — "Soát lỗi" (U) | Spelling | `SpellDialog` | present | Xem lại |
| 〃 | Thesaurus | `ThesaurusDialog` | present | Xem lại |
| 〃 | Workbook Statistics | — | infeasible | — |
| Accessibility — "Trợ năng" (U) | Check Accessibility | — | infeasible | — |
| Insights — "Thông tin chuyên sâu" (U) | Smart Lookup | — | infeasible | — |
| Language — "Ngôn ngữ" (U) | Translate | — | infeasible offline: no translation engine in this build | — |
| 〃 | Language | `SetLanguageAllTextMenu` | elsewhere | ≡ Xem lại |
| Changes — "Thay đổi" (U) | Track Changes (Legacy) | `TraceChangeMode`, `AcceptChanges` | present | Xem lại |
| 〃 | Compare / Merge | `CompareDocuments`, `MergeDocuments` | present | Xem lại |
| Comments — "Nhận xét" (U) | New Comment | `InsertAnnotation` | present | Xem lại |
| 〃 | Delete | `DeleteNote` | present | Xem lại |
| 〃 | Previous / Next | — | infeasible | — |
| 〃 | Show Comments | `ShowAllNotes` | present | Xem lại |
| Notes — "Ghi chú" (U) | Notes (show all / edit) | `ShowAllNotes`, `EditAnnotation` | present | Xem lại |
| Protect — "Bảo vệ" (U) | Protect Sheet | `Protect` | present | Xem lại |
| 〃 | Protect Workbook | `ToolProtectionDocument` | present | Xem lại |
| 〃 | Allow Edit Ranges | — | infeasible | — |
| 〃 | Unshare Workbook | `ShareDocument` | present | Xem lại |
| Ink — "Viết tay" (U) | Hide Ink | — | infeasible: no ink layer | — |

### View — "Xem" (C) → HST: Xem

| Group (Office) | Command (Office) | UNO in HST/LO | Status | Where in HST today |
|---|---|---|---|---|
| Sheet View — "Dạng xem Trang tính" (U) | Sheet View | — | infeasible | — |
| Workbook Views — "Dạng xem Sổ làm việc" (U) | Normal | `NormalViewMode` | present | Xem |
| 〃 | Page Break Preview | `PagebreakMode` | present | Xem |
| 〃 | Page Layout | `PrintPreview` | elsewhere | Tập tin; ≡ Tập tin |
| 〃 | Custom Views | — | infeasible | — |
| Show — "Hiện" (U) | Ruler | — | infeasible | — |
| 〃 | Gridlines | `ToggleSheetGrid` | present | Xem |
| 〃 | Formula Bar | `InputLineVisible` | present | Xem |
| 〃 | Headings | `ViewRowColumnHeaders` | present | Xem |
| Zoom — "Thu phóng" (V) | Zoom | `Zoom` | present | Xem |
| 〃 | 100% | `Zoom100Percent` | present | Xem |
| 〃 | Zoom to Selection | `ZoomOptimal` | present | Xem |
| Window — "Cửa sổ" (U) | New Window | `NewWindow` | present | Xem |
| 〃 | Arrange All | — | infeasible | — |
| 〃 | Freeze Panes "Cố định Ngăn" (V) | `FreezePanes` | present | Xem |
| 〃 | Split | `SplitWindow` | present | Xem |
| 〃 | Hide / Unhide | `Hide`, `Show` | missing | — |
| 〃 | View Side by Side | — | infeasible | — |
| 〃 | Switch Windows | `WindowList` | missing | — |
| Macros — "Macro" (U) | Macros | `MacroDialog`, `RunMacro` | elsewhere | Nhà phát triển; ≡ Nhà phát triển |

### Help — "Trợ giúp" (V) → HST: — (tab missing)

| Group (Office) | Command (Office) | UNO in HST/LO | Status | Where in HST today |
|---|---|---|---|---|
| Help — "Trợ giúp" (U) | Help | `HelpIndex` | elsewhere | Tập tin; ≡ Tập tin |
| 〃 | Contact Support | — | HST equivalent: the beta.5 report-a-bug command (in progress) | — |
| 〃 | Feedback | `SendFeedback` | missing | — |
| 〃 | Show Training | — | infeasible | — |
| 〃 | What's New | — | infeasible | — |

### Developer — "Nhà phát triển" (U) → HST: Nhà phát triển

| Group (Office) | Command (Office) | UNO in HST/LO | Status | Where in HST today |
|---|---|---|---|---|
| Code — "Mã" (U) | Visual Basic | `BasicIDEAppear`, `org.hst.office.vi:EditVba` | present | Nhà phát triển |
| 〃 | Macros | `MacroDialog` | present | Nhà phát triển |
| 〃 | Record Macro | `MacroRecorder` | elsewhere | ≡ Nhà phát triển |
| 〃 | Use Relative References | — | infeasible | — |
| 〃 | Macro Security | `OptionsSecurityDialog` | missing | — |
| Add-ins — "Phần bổ trợ" (U) | Excel Add-ins | `ExtensionManager` | elsewhere | ≡ Phần mở rộng |
| 〃 | COM Add-ins | — | infeasible | — |
| Controls — "Điều khiển" (U) | Insert (form controls) | `CheckBox`, `Pushbutton` | elsewhere | Biểu mẫu; ≡ Biểu mẫu |
| 〃 | Design Mode | `SwitchControlDesignMode` | elsewhere | Biểu mẫu |
| 〃 | Properties | `ControlProperties` | elsewhere | Biểu mẫu |
| 〃 | View Code | `BasicIDEAppear` | present | Nhà phát triển |
| 〃 | Run Dialog | — | infeasible | — |
| XML — "XML" (U) | Source | `ManageXMLSource` | elsewhere | Dữ liệu |

### Table Design (ctx) — "Thiết kế Bảng" (V) → HST: Thiết kế Bảng

| Group (Office) | Command (Office) | UNO in HST/LO | Status | Where in HST today |
|---|---|---|---|---|
| Properties — "Thuộc tính" (U) | Table Name / Resize Table | `DefineDBName` | elsewhere | ≡ Dữ liệu |
| Tools — "Công cụ" (U) | Summarize with PivotTable | `DataDataPilotRun` | elsewhere | Chèn |
| 〃 | Remove Duplicates | `HandleDuplicateRecords` | elsewhere | Dữ liệu |
| 〃 | Convert to Range | `RemoveCalcTable` | present | Thiết kế Bảng |
| 〃 | Insert Slicer | — | infeasible | — |
| Table Style Options — "Tùy chọn Kiểu Bảng" (U) | Header Row / Total Row / Banded Rows / Filter Button ... | `DataFilterAutoFilter` | present | Thiết kế Bảng |
| Table Styles — "Kiểu Bảng" (U) | Table Styles gallery | `AutoFormat` | elsewhere | Trang đầu |

### PivotTable Analyze (ctx) — "Phân tích PivotTable" (V) → HST: — (tab missing)

| Group (Office) | Command (Office) | UNO in HST/LO | Status | Where in HST today |
|---|---|---|---|---|
| PivotTable — "PivotTable" (V) | Options | `DataDataPilotRun` | elsewhere | Chèn |
| Data — "Dữ liệu" (V) | Refresh | `RecalcPivotTable` | elsewhere | Chèn; ≡ Dữ liệu |
| 〃 | Change Data Source | `DataDataPilotRun` | elsewhere | Chèn |
| Actions — "Hành động" (U) | Clear / Select / Move PivotTable | `DeletePivotTable` | elsewhere | Chèn; ≡ Dữ liệu |
| Filter — "?" (U) | Insert Slicer / Timeline | — | infeasible | — |
| Calculations — "Tính toán" (U) | Fields, Items & Sets | — | infeasible | — |
| Tools — "Công cụ" (U) | PivotChart | `InsertObjectChart` | elsewhere | Chèn |

### Chart Design (ctx) — "Thiết kế Biểu đồ" (V) → HST: Thiết kế Biểu đồ

| Group (Office) | Command (Office) | UNO in HST/LO | Status | Where in HST today |
|---|---|---|---|---|
| Chart Layouts — "Bố trí Biểu đồ" (U) | Add Chart Element | `InsertMenuTitles` | present | Thiết kế Biểu đồ |
| 〃 | Quick Layout | — | infeasible | — |
| Chart Styles — "Kiểu Biểu đồ" (U) | Change Colors | — | infeasible | — |
| 〃 | Chart Styles gallery | — | infeasible | — |
| Data — "Dữ liệu" (V) | Switch Row/Column | `DataInRows`, `DataInColumns` | missing | — |
| 〃 | Select Data | `DataRanges` | present | Thiết kế Biểu đồ |
| Type — "Loại" (U) | Change Chart Type | `DiagramType` | present | Thiết kế Biểu đồ |
| Location — "Vị trí" (U) | Move Chart | — | infeasible | — |

### Chart Format (ctx) — "Định dạng" (V) → HST: Định dạng Biểu đồ

| Group (Office) | Command (Office) | UNO in HST/LO | Status | Where in HST today |
|---|---|---|---|---|
| Current Selection — "Vùng chọn Hiện tại" (V) | Chart Elements | `ChartElementSelector` | missing | — |
| 〃 | Format Selection | `FormatSelection` | present | Định dạng Biểu đồ |
| 〃 | Reset to Match Style | `ResetAllDataPoints` | missing | — |
| Arrange — "Sắp xếp" (V) | Bring Forward / Send Backward | `ObjectForwardOne` | present | Định dạng Biểu đồ |

### Picture Format (ctx) — "Định dạng Ảnh" (V) → HST: Định dạng Ảnh

| Group (Office) | Command (Office) | UNO in HST/LO | Status | Where in HST today |
|---|---|---|---|---|
| Adjust — "Điều chỉnh" (U) | Corrections / Color / Transparency | `GrafLuminance`, `GrafMode`, `GrafTransparence` | present | Định dạng Ảnh |
| 〃 | Compress Pictures | `CompressGraphic` | present | Định dạng Ảnh |
| 〃 | Change Picture | `ChangePicture` | elsewhere | ≡ Định dạng Ảnh |
| 〃 | Remove Background | — | infeasible | — |
| Picture Styles — "Kiểu Ảnh" (U) | Picture Border | `XLineColor` | present | Định dạng Ảnh |
| 〃 | Picture Effects | `FillShadow` | present | Định dạng Ảnh |
| Accessibility — "Trợ năng" (U) | Alt Text | `ObjectTitleDescription` | elsewhere | ≡ Định dạng Ảnh; ≡ Định dạng Hình dạng; ≡ Đối tượng; ≡ Đa phương tiện |
| Arrange — "Sắp xếp" (V) | Bring Forward / Send Backward / Align / Rotate | `ObjectForwardOne`, `ObjectAlignLeft`, `ToggleObjectRotateMode` | present | Định dạng Ảnh |
| Size — "Kích cỡ" (V) | Crop | `Crop` | present | Định dạng Ảnh |
| 〃 | Height / Width | `TransformDialog` | present | Định dạng Ảnh |

### Shape Format (ctx) — "Định dạng Hình dạng" (V) → HST: Định dạng Hình dạng

| Group (Office) | Command (Office) | UNO in HST/LO | Status | Where in HST today |
|---|---|---|---|---|
| Insert Shapes — "Chèn Hình dạng" (V) | Shapes / Edit Shape / Text Box | `BasicShapes`, `ToggleObjectBezierMode`, `DrawText` | present | Định dạng Hình dạng |
| Shape Styles — "Kiểu Hình dạng" (V) | Shape Fill / Outline / Effects | `FillStyle`, `XLineColor`, `FillShadow` | present | Định dạng Hình dạng |
| Accessibility — "Trợ năng" (U) | Alt Text | `ObjectTitleDescription` | elsewhere | ≡ Định dạng Ảnh; ≡ Định dạng Hình dạng; ≡ Đối tượng; ≡ Đa phương tiện |
| Arrange — "Sắp xếp" (V) | Bring Forward / Send Backward / Align / Group / Rotate | `ObjectForwardOne`, `ObjectAlignLeft`, `FormatGroup`, `ToggleObjectRotateMode` | present | Định dạng Hình dạng |
| Size — "Kích cỡ" (V) | Height / Width | `TransformDialog` | present | Định dạng Hình dạng |

## PowerPoint → HST Slides

### Home — "Trang chủ" (C) → HST: Trang đầu

| Group (Office) | Command (Office) | UNO in HST/LO | Status | Where in HST today |
|---|---|---|---|---|
| Clipboard — "Bảng tạm" (V) | ↘ dialog launcher | `—` | infeasible (no Office Clipboard pane in LO) | no launchers exist in HST |
| Clipboard — "Bảng tạm" (V) | Paste "Dán" (V) | `Paste` | present | Trang đầu |
| 〃 | Cut | `Cut` | present | Trang đầu |
| 〃 | Copy | `Copy` | present | Trang đầu |
| 〃 | Format Painter "Bút Định dạng" (V) | `FormatPaintbrush` | present | Trang đầu |
| Slides — "Trang chiếu" (V) | New Slide "Trang chiếu Mới" (V) | `InsertSlide` | present | Trang đầu |
| 〃 | Layout | `AssignLayout`, `PresentationLayout` | present | Trang đầu |
| 〃 | Reset "Đặt lại" (V) | — | infeasible | — |
| 〃 | Section "Mục" (V) | — | infeasible | — |
| Font — "Phông chữ" (C) | ↘ dialog launcher | `FontDialog` | missing (launcher) | no launchers exist in HST |
| Font — "Phông chữ" (C) | Font | `CharFontName` | present | Trang đầu |
| 〃 | Font Size | `FontHeight` | present | Trang đầu |
| 〃 | Increase/Decrease Font Size | `Grow`, `Shrink` | present | Trang đầu |
| 〃 | Clear All Formatting | `SetDefault` | present | Trang đầu |
| 〃 | Bold / Italic / Underline | `Bold`, `Italic`, `Underline` | present | Trang đầu |
| 〃 | Text Shadow | `Shadowed` | present | Trang đầu |
| 〃 | Strikethrough | `Strikeout` | present | Trang đầu |
| 〃 | Character Spacing | `Spacing` | present | Trang đầu |
| 〃 | Change Case | `ChangeCaseRotateCase` | elsewhere | ≡ Trang đầu |
| 〃 | Highlight | `CharBackColor` | present | Trang đầu |
| 〃 | Font Color | `Color` | present | Trang đầu |
| Paragraph — "Đoạn văn" (V) | ↘ dialog launcher | `ParagraphDialog` | missing (launcher) | no launchers exist in HST |
| Paragraph — "Đoạn văn" (V) | Bullets | `DefaultBullet` | present | Trang đầu |
| 〃 | Numbering | `DefaultNumbering` | present | Trang đầu |
| 〃 | Decrease/Increase List Level | `DecrementIndent`, `IncrementIndent`, `OutlineLeft` | present | Trang đầu |
| 〃 | Line Spacing | `LineSpacing` | present | Trang đầu |
| 〃 | Align Left/Center/Right/Justify | `LeftPara`, `CenterPara`, `RightPara`, `JustifyPara`, `StartPara` | present | Trang đầu |
| 〃 | Columns | — | infeasible | — |
| 〃 | Text Direction | `TextdirectionTopToBottom` | missing | — |
| 〃 | Align Text | `CellVertTop` | missing | — |
| 〃 | Convert to SmartArt | — | infeasible | — |
| Drawing — "Bản vẽ" (U) | ↘ dialog launcher | `FormatArea` | missing (launcher) | no launchers exist in HST |
| Drawing — "Bản vẽ" (U) | Shapes | `BasicShapes` | present | Trang đầu |
| 〃 | Arrange | `ObjectPosition`, `ObjectAlign` | present | Trang đầu |
| 〃 | Quick Styles | — | infeasible | — |
| 〃 | Shape Fill | `FillColor`, `FillStyle` | elsewhere | Thiết kế Bảng; Định dạng Ảnh; Định dạng Hình dạng; Đối tượng; 3D |
| 〃 | Shape Outline | `XLineColor` | elsewhere | Định dạng Ảnh; Định dạng Hình dạng; Đối tượng; 3D |
| 〃 | Shape Effects | `FillShadow` | elsewhere | Định dạng Ảnh; Định dạng Hình dạng; Đối tượng; 3D |
| Editing — "Chỉnh sửa" (V) | Find | `SearchDialog` | present | Trang đầu |
| 〃 | Replace | `SearchDialog` | present | Trang đầu |
| 〃 | Select | `SelectAll` | elsewhere | ≡ Trang đầu |
| Voice — "Giọng nói" (U) | Dictate "Đọc chính tả" (V) | — | infeasible: no speech engine | — |
| Designer — "Trình thiết kế" (U) | Designer | — | infeasible | — |

### Insert — "Chèn" (V) → HST: Chèn

| Group (Office) | Command (Office) | UNO in HST/LO | Status | Where in HST today |
|---|---|---|---|---|
| Slides — "Trang chiếu" (V) | New Slide "Trang chiếu Mới" (V) | `InsertSlide` | present | Chèn |
| 〃 | Reuse Slides | `ImportSlideFromFile` | present | Chèn |
| Tables — "Bảng" (U) | Table | `InsertTable` | present | Chèn |
| Images — "Hình ảnh" (V) | Pictures | `InsertGraphic` | present | Chèn |
| 〃 | Screenshot | — | infeasible: no capture command | — |
| 〃 | Photo Album | `PhotoAlbumDialog` | elsewhere | ≡ Chèn |
| Illustrations — "Hình minh họa" (V) | Shapes | `BasicShapes` | present | Chèn |
| 〃 | Icons | — | infeasible; the Gallery (`Gallery`) is the closest | — |
| 〃 | 3D Models | — | infeasible: no glTF insert | — |
| 〃 | SmartArt | — | infeasible: no SmartArt engine (imported SmartArt becomes shapes) | — |
| 〃 | Chart | `InsertObjectChart` | present | Chèn |
| Add-ins — "Phần bổ trợ" (U) | Get Add-ins | — | infeasible: no online store, by HST policy | — |
| Links — "Liên kết" (V) | Zoom | — | infeasible | — |
| 〃 | Link | `HyperlinkDialog` | present | Chèn |
| 〃 | Action | `AnimationEffects` | elsewhere | Hoạt hình; ≡ Định dạng Ảnh; ≡ Đa phương tiện |
| Comments — "Nhận xét" (U) | Comment | `InsertAnnotation` | present | Chèn |
| Text — "Văn bản" (V) | Text Box | `Text` | present | Chèn |
| 〃 | Header & Footer | `HeaderAndFooter` | present | Chèn |
| 〃 | WordArt | `FontworkGalleryFloater` | present | Chèn |
| 〃 | Date & Time | `InsertDateFieldVar` | missing | — |
| 〃 | Slide Number | `InsertSlideField` | elsewhere | ≡ Chèn |
| 〃 | Object | `InsertObject` | elsewhere | ≡ Chèn |
| Symbols — "Ký hiệu" (U) | Equation | `InsertMath` | present | Chèn |
| 〃 | Symbol | `CharmapControl` | present | Chèn |
| Media — "Phương tiện" (U) | Video | `InsertAVMedia` | present | Chèn |
| 〃 | Audio | `InsertAVMedia` | present | Chèn |
| 〃 | Screen Recording | — | infeasible | — |

### Design — "Thiết kế" (V) → HST: Thiết kế

| Group (Office) | Command (Office) | UNO in HST/LO | Status | Where in HST today |
|---|---|---|---|---|
| Themes — "Chủ đề" (U) | Themes gallery | `ThemeSelectorPanel` | present | Thiết kế |
| 〃 | Variants | — | infeasible | — |
| Customize — "Tùy chỉnh" (U) | Slide Size | `SlideSetup` | present | Thiết kế |
| 〃 | Format Background "Định dạng Nền" (V) | `SelectBackground`, `SlideSetup` | present | Thiết kế |
| Designer — "Trình thiết kế" (U) | Design Ideas | — | infeasible | — |

### Transitions — "Chuyển tiếp" (V) → HST: Chuyển tiếp

| Group (Office) | Command (Office) | UNO in HST/LO | Status | Where in HST today |
|---|---|---|---|---|
| Preview — "Xem trước" (V) | Preview | — | infeasible | — |
| Transition to This Slide — "Chuyển tiếp sang Trang chiếu Này" (V) | Transitions gallery | `SlideChangeWindow` | present | Chuyển tiếp |
| 〃 | Effect Options "Tùy chọn Hiệu ứng" (V) | `SlideChangeWindow` | present | Chuyển tiếp |
| Timing — "Đặt thời gian" (V) | Sound / Duration / Apply To All / On Mouse Click / After | `SlideChangeWindow` | present | Chuyển tiếp |

### Animations — "Hoạt hình" (V) → HST: Hoạt hình

| Group (Office) | Command (Office) | UNO in HST/LO | Status | Where in HST today |
|---|---|---|---|---|
| Preview — "Xem trước" (V) | Preview | — | infeasible | — |
| Animation — "Hoạt hình" (V) | Animations gallery | `CustomAnimation` | present | Hoạt hình |
| 〃 | Effect Options "Tùy chọn Hiệu ứng" (V) | `CustomAnimation` | present | Hoạt hình |
| Advanced Animation — "Hoạt hình Nâng cao" (V) | Add Animation "Thêm Hoạt hình" (V) | `CustomAnimation` | present | Hoạt hình |
| 〃 | Animation Pane "Ngăn Hoạt hình" (V) | `CustomAnimation` | present | Hoạt hình |
| 〃 | Trigger | — | infeasible | — |
| 〃 | Animation Painter "Bút Hoạt hình" (V) | — | infeasible | — |
| Timing — "Đặt thời gian" (V) | Start / Duration / Delay / Reorder | `CustomAnimation` | present | Hoạt hình |

### Slide Show — "Trình chiếu" (V) → HST: Trình chiếu

| Group (Office) | Command (Office) | UNO in HST/LO | Status | Where in HST today |
|---|---|---|---|---|
| Start Slide Show — "Bắt đầu Trình chiếu" (U) | From Beginning | `Presentation` | present | Trình chiếu |
| 〃 | From Current Slide | `PresentationCurrentSlide` | present | Trình chiếu |
| 〃 | Present Online | — | infeasible | — |
| 〃 | Custom Slide Show | `CustomShowDialog` | present | Trình chiếu |
| Set Up — "Thiết lập" (U) | Set Up Slide Show | `PresentationDialog` | present | Trình chiếu |
| 〃 | Hide Slide | `HideSlide` | present | Trình chiếu |
| 〃 | Rehearse Timings | `RehearseTimings` | present | Trình chiếu |
| 〃 | Record | — | infeasible | — |
| 〃 | Play Narrations / Use Timings / Show Media Controls | — | infeasible | — |
| Monitors — "Màn hình" (U) | Monitor / Use Presenter View | `PresentationDialog` | present | Trình chiếu |
| Captions & Subtitles — "Phụ đề" (V) | Always Use Subtitles | — | infeasible | — |

### Review — "Xem lại" (V) → HST: Xem lại

| Group (Office) | Command (Office) | UNO in HST/LO | Status | Where in HST today |
|---|---|---|---|---|
| Proofing — "Soát lỗi" (U) | Spelling | `SpellDialog` | present | Xem lại |
| 〃 | Thesaurus | `ThesaurusDialog` | present | Xem lại |
| Accessibility — "Trợ năng" (U) | Check Accessibility | `AccessibilityCheck` | missing | — |
| Insights — "Thông tin chuyên sâu" (U) | Smart Lookup | — | infeasible | — |
| Language — "Ngôn ngữ" (U) | Translate | — | infeasible offline: no translation engine in this build | — |
| 〃 | Language | `SetLanguageAllTextMenu` | elsewhere | ≡ Xem lại |
| Comments — "Nhận xét" (U) | New Comment | `InsertAnnotation` | present | Xem lại |
| 〃 | Delete | `DeleteAnnotation` | present | Xem lại |
| 〃 | Previous | `PreviousAnnotation` | present | Xem lại |
| 〃 | Next | `NextAnnotation` | present | Xem lại |
| 〃 | Show Comments | `ShowAnnotations` | present | Xem lại |
| Compare — "So sánh" (U) | Compare | `CompareDocuments` | missing | — |
| Ink — "Viết tay" (U) | Hide Ink | — | infeasible: no ink layer | — |

### View — "Xem" (C) → HST: Xem

| Group (Office) | Command (Office) | UNO in HST/LO | Status | Where in HST today |
|---|---|---|---|---|
| Presentation Views — "Dạng xem Bản trình bày" (U) | Normal | `NormalMultiPaneGUI` | present | Xem |
| 〃 | Outline View | `OutlineMode` | present | Xem |
| 〃 | Slide Sorter | `DiaMode` | present | Xem |
| 〃 | Notes Page | `NotesMode` | present | Xem |
| 〃 | Reading View | — | infeasible | — |
| Master Views — "Dạng xem Cái" (U) | Slide Master | `SlideMasterPage` | present | Xem |
| 〃 | Handout Master | `HandoutMode` | present | Xem |
| 〃 | Notes Master | `NotesMasterPage` | present | Xem |
| Show — "Hiện" (U) | Ruler | `ShowRuler` | present | Xem |
| 〃 | Gridlines | `GridVisible` | present | Xem |
| 〃 | Guides | `HelplinesVisible` | present | Xem |
| 〃 | Notes | `NotesMode` | present | Xem |
| Zoom — "Thu phóng" (V) | Zoom | `Zoom` | present | Xem |
| 〃 | Fit to Window | `ZoomPage` | present | Xem |
| Color/Grayscale — "Màu/Thang màu xám" (U) | Color / Grayscale / Black and White | `OutputQualityColor`, `OutputQualityGrayscale` | present | Xem |
| Window — "Cửa sổ" (U) | New Window | `NewWindow` | present | Xem |
| 〃 | Arrange All / Cascade / Move Split | — | infeasible | — |
| 〃 | Switch Windows | `WindowList` | missing | — |
| Macros — "Macro" (U) | Macros | `MacroDialog`, `RunMacro` | elsewhere | Nhà phát triển; ≡ Nhà phát triển |

### Help — "Trợ giúp" (V) → HST: — (tab missing)

| Group (Office) | Command (Office) | UNO in HST/LO | Status | Where in HST today |
|---|---|---|---|---|
| Help — "Trợ giúp" (U) | Help | `HelpIndex` | elsewhere | ≡ Tập tin |
| 〃 | Contact Support | — | HST equivalent: the beta.5 report-a-bug command (in progress) | — |
| 〃 | Feedback | `SendFeedback` | missing | — |
| 〃 | Show Training | — | infeasible | — |
| 〃 | What's New | — | infeasible | — |

### Developer — "Nhà phát triển" (U) → HST: Nhà phát triển

| Group (Office) | Command (Office) | UNO in HST/LO | Status | Where in HST today |
|---|---|---|---|---|
| Code — "Mã" (U) | Visual Basic | `BasicIDEAppear`, `org.hst.office.vi:EditVba` | present | Nhà phát triển |
| 〃 | Macros | `MacroDialog` | present | Nhà phát triển |
| 〃 | Macro Security | `OptionsSecurityDialog` | missing | — |
| Add-ins — "Phần bổ trợ" (U) | PowerPoint Add-ins | `ExtensionManager` | elsewhere | ≡ Phần mở rộng |
| 〃 | COM Add-ins | — | infeasible | — |
| Controls — "Điều khiển" (U) | Form controls | `CheckBox`, `Pushbutton` | elsewhere | Biểu mẫu; ≡ Biểu mẫu |
| 〃 | Properties | `ControlProperties` | elsewhere | Biểu mẫu |
| 〃 | View Code | `BasicIDEAppear` | present | Nhà phát triển |

### Table Design (ctx) — "Thiết kế Bảng" (V) → HST: Thiết kế Bảng

| Group (Office) | Command (Office) | UNO in HST/LO | Status | Where in HST today |
|---|---|---|---|---|
| Table Style Options — "Tùy chọn Kiểu Bảng" (U) | Header Row / Total Row / Banded Rows / First Column / Last Column / Banded Columns | `TableDesign` | present | Thiết kế Bảng |
| Table Styles — "Kiểu Bảng" (U) | Table Styles gallery | `TableDesign` | present | Thiết kế Bảng |
| 〃 | Shading | `FillStyle` | present | Thiết kế Bảng |
| 〃 | Borders | `SetBorderStyle` | present | Thiết kế Bảng |
| 〃 | Effects | — | infeasible: no theme effects | — |
| WordArt Styles — "Kiểu WordArt" (U) | WordArt Styles | — | infeasible | — |
| Draw Borders — "Vẽ Viền" (U) | Pen Style / Weight / Color | `LineStyle`, `FrameLineColor` | present | Thiết kế Bảng |
| 〃 | Draw Table / Eraser | — | infeasible | — |

### Table Layout (ctx) — "Bố trí Bảng" (V) → HST: Bố trí Bảng

| Group (Office) | Command (Office) | UNO in HST/LO | Status | Where in HST today |
|---|---|---|---|---|
| Table — "Bảng" (U) | Select | `SelectTable`, `EntireRow`, `EntireColumn` | present | Bố trí Bảng |
| 〃 | View Gridlines | — | infeasible | — |
| Rows & Columns — "Hàng và Cột" (V) | Delete | `DeleteRows`, `DeleteColumns` | present | Bố trí Bảng |
| 〃 | Insert Above/Below/Left/Right | `InsertRowsBefore`, `InsertRowsAfter`, `InsertColumnsBefore`, `InsertColumnsAfter` | present | Bố trí Bảng |
| Merge — "Phối" (U) | Merge Cells | `MergeCells` | present | Bố trí Bảng |
| 〃 | Split Cells | `SplitCell` | present | Bố trí Bảng |
| Cell Size — "Kích cỡ Ô" (U) | Height / Width / Distribute | `DistributeRows`, `DistributeColumns`, `OptimizeTable` | present | Bố trí Bảng |
| Alignment — "Căn chỉnh" (V) | Alignment / Text Direction / Cell Margins | `CellVertTop`, `CenterPara` | elsewhere | Trang đầu |
| Table Size — "Kích cỡ Bảng" (U) | Height / Width / Lock Aspect Ratio | `TransformDialog` | present | Bố trí Bảng |
| Arrange — "Sắp xếp" (V) | Bring Forward / Send Backward / Align | `ObjectForwardOne`, `ObjectAlignLeft` | elsewhere | Định dạng Ảnh; Định dạng Biểu đồ; Định dạng Hình dạng; Đối tượng; Đa phương tiện; 3D |

### Picture Format (ctx) — "Định dạng Ảnh" (V) → HST: Định dạng Ảnh

| Group (Office) | Command (Office) | UNO in HST/LO | Status | Where in HST today |
|---|---|---|---|---|
| Adjust — "Điều chỉnh" (U) | Remove Background | — | infeasible | — |
| 〃 | Corrections / Color / Artistic Effects / Transparency | `GrafLuminance`, `GrafMode`, `GraphicFilterToolbox`, `GrafTransparence` | present | Định dạng Ảnh |
| 〃 | Compress Pictures | `CompressGraphic` | present | Định dạng Ảnh |
| 〃 | Change Picture | `ChangePicture` | elsewhere | ≡ Định dạng Ảnh |
| 〃 | Reset Picture | — | infeasible | — |
| Picture Styles — "Kiểu Ảnh" (U) | Picture Styles gallery | — | infeasible | — |
| 〃 | Picture Border | `XLineColor` | present | Định dạng Ảnh |
| 〃 | Picture Effects | `FillShadow` | present | Định dạng Ảnh |
| 〃 | Picture Layout | — | infeasible | — |
| Accessibility — "Trợ năng" (U) | Alt Text | `ObjectTitleDescription` | elsewhere | ≡ Định dạng Ảnh; ≡ Định dạng Hình dạng; ≡ Đối tượng; ≡ Đa phương tiện |
| Arrange — "Sắp xếp" (V) | Bring Forward / Send Backward / Selection Pane / Align / Group / Rotate | `ObjectForwardOne`, `ObjectAlignLeft`, `FormatGroup`, `ToggleObjectRotateMode` | present | Định dạng Ảnh |
| Size — "Kích cỡ" (V) | Crop | `Crop` | present | Định dạng Ảnh |
| 〃 | Height / Width | `TransformDialog` | present | Định dạng Ảnh |

### Shape Format (ctx) — "Định dạng Hình dạng" (V) → HST: Định dạng Hình dạng

| Group (Office) | Command (Office) | UNO in HST/LO | Status | Where in HST today |
|---|---|---|---|---|
| Insert Shapes — "Chèn Hình dạng" (V) | Shapes / Edit Shape / Text Box / Merge Shapes | `BasicShapes`, `ToggleObjectBezierMode`, `Text`, `Merge`, `Substract`, `Intersect` | present | Định dạng Hình dạng |
| Shape Styles — "Kiểu Hình dạng" (V) | ↘ dialog launcher | `FormatArea` | missing (launcher) | no launchers exist in HST |
| Shape Styles — "Kiểu Hình dạng" (V) | Shape Styles gallery | — | infeasible | — |
| 〃 | Shape Fill / Outline / Effects | `FillStyle`, `XLineColor`, `FillShadow` | present | Định dạng Hình dạng |
| WordArt Styles — "Kiểu WordArt" (U) | WordArt Styles / Text Fill / Text Outline / Text Effects | `FontworkGalleryFloater` | elsewhere | Chèn; ≡ Chèn |
| Accessibility — "Trợ năng" (U) | Alt Text | `ObjectTitleDescription` | elsewhere | ≡ Định dạng Ảnh; ≡ Định dạng Hình dạng; ≡ Đối tượng; ≡ Đa phương tiện |
| Arrange — "Sắp xếp" (V) | Bring Forward / Send Backward / Align / Group / Rotate | `ObjectForwardOne`, `ObjectAlignLeft`, `FormatGroup`, `ToggleObjectRotateMode` | present | Định dạng Hình dạng |
| Size — "Kích cỡ" (V) | ↘ dialog launcher | `TransformDialog` | missing (launcher) | no launchers exist in HST |
| Size — "Kích cỡ" (V) | Height / Width | `TransformDialog` | present | Định dạng Hình dạng |

### Chart Design (ctx) — "Thiết kế Biểu đồ" (V) → HST: Thiết kế Biểu đồ

| Group (Office) | Command (Office) | UNO in HST/LO | Status | Where in HST today |
|---|---|---|---|---|
| Chart Layouts — "Bố trí Biểu đồ" (U) | Add Chart Element | `InsertMenuTitles` | present | Thiết kế Biểu đồ |
| 〃 | Quick Layout | — | infeasible | — |
| Chart Styles — "Kiểu Biểu đồ" (U) | Change Colors / Chart Styles | — | infeasible | — |
| Data — "Dữ liệu" (V) | Switch Row/Column | `DataInRows` | missing | — |
| 〃 | Select Data | `DataRanges` | present | Thiết kế Biểu đồ |
| 〃 | Edit Data | `DiagramData` | present | Thiết kế Biểu đồ |
| Type — "Loại" (U) | Change Chart Type | `DiagramType` | present | Thiết kế Biểu đồ |

### Chart Format (ctx) — "Định dạng" (V) → HST: Định dạng Biểu đồ

| Group (Office) | Command (Office) | UNO in HST/LO | Status | Where in HST today |
|---|---|---|---|---|
| Current Selection — "Vùng chọn Hiện tại" (V) | Chart Elements | `ChartElementSelector` | missing | — |
| 〃 | Format Selection | `FormatSelection` | present | Định dạng Biểu đồ |
| 〃 | Reset to Match Style | `ResetAllDataPoints` | missing | — |
| Arrange — "Sắp xếp" (V) | Bring Forward / Send Backward | `ObjectForwardOne` | present | Định dạng Biểu đồ |

### Playback (ctx, video/audio) — "Phát lại" (V) → HST: Đa phương tiện

| Group (Office) | Command (Office) | UNO in HST/LO | Status | Where in HST today |
|---|---|---|---|---|
| Preview — "Xem trước" (V) | Play | none (AVMediaToolBox not found) | infeasible | — |
| Bookmarks — "Dấu trang" (U) | Add / Remove Bookmark | — | infeasible | — |
| Editing — "Chỉnh sửa" (V) | Trim / Fade In / Fade Out | — | infeasible | — |
| Video/Audio Options — "Tùy chọn Video/Âm thanh" (U) | Volume / Start / Loop / Rewind | `AVMediaPlayer` | present | Đa phương tiện |

## Sources

- [IDS] Office Fluent UI Command Identifiers, Microsoft 365 Current Channel: https://github.com/OfficeDev/office-fluent-ui-command-identifiers
- Vietnamese UI strings (all on https://support.microsoft.com/vi-vn/):
  - S1: Word keyboard shortcuts (95ef89dd…)
  - S2: Excel keyboard shortcuts (1798d9d5…)
  - S3: PowerPoint keyboard shortcuts (ebb3d20e…)
  - S4: PowerPoint "Các menu và thanh công cụ nằm ở đâu?" (e25451c0…)
  - S5: Excel conditional formatting
  - S6: Zoom
  - S7: Excel sort
  - S8: Excel text box
  - S9: PowerPoint transition timing
  - S10: Word drawing
  - S11: Shape fill
  - S12: Word citations
  - S13: Word captions
  - S14: Excel Watch Window
  - S15: Excel wrap text
  - S16: Excel scale a worksheet
  - S17: Word table rows and columns
  - S18: PowerPoint bookmarks in media
  - S19: PowerPoint reuse slides
  - S20: Animate SmartArt
  - S21: Excel PivotTable layout
  - S22: Chart text box
  - S23: Chart title link
  - S24: Excel watermark
  - S25: Track changes
  - S26: Speaker Coach
  - S27: A2 envelope
  - S28: PowerPoint footnote
  - S29: PowerPoint watermark
  - S30: Sound effects
- Ribbon scaling: https://learn.microsoft.com/en-us/windows/win32/windowsribbon/windowsribbon-templates ;
  https://learn.microsoft.com/en-us/windows/win32/windowsribbon/windowsribbon-element-scalingpolicy ;
  https://learn.microsoft.com/en-us/windows/win32/windowsribbon/windowsribbon-element-inribbongallery ;
  https://learn.microsoft.com/en-us/windows/win32/uxguide/cmd-ribbons ;
  https://learn.microsoft.com/en-us/archive/blogs/jensenh/scaling-up-scaling-down
