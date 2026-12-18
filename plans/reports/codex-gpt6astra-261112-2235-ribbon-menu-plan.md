HST needs a shared group-layout correction, followed by command regrouping across all tabs. The main tab order is already largely familiar in Writer, Sheets, and Slides. The stronger problems are uneven group density, shrinking controls without rearranging their containers, misplaced commands, and different treatment of Draw.

This is a read-only assessment. I inspected the supplied patched sources, patch series, extension configuration, localization rules, and test implementations. I used the four attached screenshots as visual evidence. I did not run a live application, modify files, or independently measure per-tab gaps.

**1. Findings**

For compact file-and-line references below:

| Reference | Exact source |
|---|---|
| **W** | [Writer notebookbar.ui](/tmp/claude-0/-home-office/9b7a3a59-b584-43cf-95a7-4b248497ec7a/scratchpad/ui-tree/sw/uiconfig/swriter/ui/notebookbar.ui) |
| **S** | [Sheets notebookbar.ui](/tmp/claude-0/-home-office/9b7a3a59-b584-43cf-95a7-4b248497ec7a/scratchpad/ui-tree/sc/uiconfig/scalc/ui/notebookbar.ui) |
| **P** | [Slides notebookbar.ui](/tmp/claude-0/-home-office/9b7a3a59-b584-43cf-95a7-4b248497ec7a/scratchpad/ui-tree/sd/uiconfig/simpress/ui/notebookbar.ui) |
| **D** | [Draw notebookbar.ui](/tmp/claude-0/-home-office/9b7a3a59-b584-43cf-95a7-4b248497ec7a/scratchpad/ui-tree/sd/uiconfig/sdraw/ui/notebookbar.ui) |
| **U** | [Supplied patched source root](/tmp/claude-0/-home-office/9b7a3a59-b584-43cf-95a7-4b248497ec7a/scratchpad/ui-tree) |

Thus `W:5046` means line 5046 of the linked Writer file; `U/vcl/...:235` identifies a file beneath the supplied source root.

The relevant Tabbed file is **`notebookbar.ui` in each application**, not `notebookbar_compact.ui`. The 1100-pixel screenshot shows the full Tabbed layout after collapse; its screenshot filename does not establish that the compact UI variant was loaded.

Existing owner decisions should remain effective: retain “Trang đầu” and “Tệp tin”; keep developer commands in “Phần mở rộng”; do not add standalone drawing/recording tabs to the three main applications; do not invent a clipboard-history launcher. These decisions are recorded in [office-parity.json:7](/home/wt-s0-integ/data/ribbon/office-parity.json:7) and [L10N_GLOSSARY.md:30](/home/wt-s0-integ/docs/L10N_GLOSSARY.md:30).

**1.1 Structural causes**

| Finding | Evidence | Consequence and remediation |
|---|---|---|
| **Several groups are intrinsically sparse.** | `W:5046` contains only `.uno:ExtensionManager`; `W:5126` only `.uno:InsertAVMedia`; `W:5326` only `.uno:InsertAnnotation`. | These are real commands, not demonstrably missing icons. Each receives a caption, margins and separator despite having little content. Remove the duplicate extension-manager group from “Chèn”; consolidate media with illustrations; retain a compact, deliberate comment group. |
| **Adjacent groups use different vertical compositions.** | `W:5077` uses a large button with text underneath; `W:5153` uses a small horizontal icon-and-label toolbar spanning two grid rows; `W:5243` combines one large button with two small buttons. | A full-height one-command group can look like an unfinished three-command stack. Use a common body height and explicit large-button/stack templates. |
| **Collapse changes button presentation, not group topology.** | `U/vcl/source/control/HstRibbonLadder.cxx:36` changes button type, icon size and text position. `SetGroupState()` at line 117 traverses toolboxes. | Original columns, row spans, caption widths and container padding survive. Smaller icons alone cannot repair a wide, sparse grid. Introduce authored compact arrangements for groups whose topology must change. |
| **Only three tabs have explicit collapse plans.** | `U/vcl/inc/HstRibbonLadders.hxx:36` contains Writer, Sheets and Slides `pmhbHome`; the same scope is visible in [scaling-ladders.json](/home/wt-s0-integ/data/ribbon/scaling-ladders.json). | Other tabs fall back to generic shrinking and overflow. Explicit group-button collapse is enabled only for groups named in collapse steps: `PriorityMergedHBox.cxx:324–346`. Extend the declarative plans to every normal and contextual page. |
| **Caption and launcher geometry can set the minimum width.** | `W:3377` builds a caption row with an empty 18-pixel box, expanding label and launcher. Similar structures occur throughout the three edited notebookbars. | The symmetric spacer centers captions, but can add minimum width to narrow groups. Measure `max(body width, caption + launcher clearance)`. Replace copied spacer conventions with one shared caption layout. |
| **Empty extension containers remain layout participants.** | `W:20725` contains a visible, initially empty `AddonCommand`; its outer packing expands. `S:18508`, `P:18110` and `D:13461` have analogous hosts. | Dynamic extension containers need an explicit empty state. An empty host should contribute zero width, no separator and no overflow entry. Actual allocated waste remains for the live agent to measure. |
| **The collapse engine does not distinguish semantic hiding from folding.** | `PriorityMergedHBox.cxx:235` collects all children except its own buttons; lines 136–141 subsequently control their visibility. | A future empty-group fix cannot simply call `Hide()`: resize can show that group again. Track content eligibility separately from layout collapse/overflow state. |
| **The style gallery and the rest of the layout use different sizing assumptions.** | `W:4200` expands horizontally; `PriorityMergedHBox.cxx:375–383` synthesizes additional preview widths using `106 × DPI`. | Gallery sizing depends on a hard-coded tile estimate rather than the actual controller’s measured states. Ask the gallery for widths corresponding to its supported column counts. |
| **Multiple horizontal spacing conventions coexist.** | `W:4533` uses margins 6/3 and spacing 3; `W:5049` uses 4/2 and spacing 4; `W:5129` uses 3/6. Captions mix italic and normal styling. | Even when each group fits, boundaries and visual density differ. Normalize spacing and captions across every tab, not just “Trang đầu”. |
| **Collapsed groups lose visual identity.** | `PriorityMergedHBox.cxx:271` creates a full-height text-and-arrow button. `DropdownBox.cxx:105` can reduce the separate right-hand block to an arrow alone. | The screenshots show isolated labels such as “Căn chỉnh”, “Kiểu”, “Ô” and “Công cụ” among icons. Use a consistent group button with representative icon, caption and arrow. |
| **The banner consumes a substantial, separately controlled width budget.** | `U/sfx2/source/notebookbar/HstBannerGeometry.hxx:35` defines 360/160-pixel artwork widths; line 61 selects compact mode below 1280 logical pixels; line 93 reserves an additional gap. | The application width is not the command width. At 1485 pixels, roughly a quarter of the ribbon is unavailable to commands. All fit criteria must use the remaining command area. |
| **Draw misses shared enhancements through a module gate.** | `U/sfx2/source/notebookbar/NotebookbarTabControl.cxx:405–424` permits only Writer, Sheets and Slides, and creates search, banner and key-tip attachment together. | Draw cannot receive search/key tips through that path without also entering banner setup. Separate these capabilities before extending Draw parity. |

Two tempting diagnoses are **not supported**:

- I found no `GtkSizeGroup` and no explicitly homogeneous grid in the four Tabbed files.
- Numerous `homogeneous=True` properties belong to toolbar-item packing. VCL handles item expansion, then skips the remaining packing properties for toolbar items: [builder.cxx:2905](/home/office/upstream/libreoffice/vcl/source/window/builder.cxx:2905). Removing those flags alone will not fix the ribbon.

Likewise, ordinary hidden grid children do not automatically reserve their original cells: VCL identifies visible rows and columns and reduces empty spans. See [layout.cxx:939](/home/office/upstream/libreoffice/vcl/source/window/layout.cxx:939). The stronger suspects are **visible empty wrappers, captions, explicit requests, retained grid structure and HST’s group enumeration**.

The supplied screenshots support the following visual conclusions:

- Writer’s font controls occupy a disproportionately wide group; the 1100-pixel state collapses “Đoạn văn” while retaining a style preview.
- Sheets already presents several groups as isolated caption buttons at 1485 pixels.
- Slides mixes sparse slide commands, dense formatting controls, a collapsed drawing group and an additional drawing toolbar below the ribbon.
- These observations do not prove the dimensions or causes of gaps on unpictured tabs.

**1.2 Per-application inventory and command-placement problems**

The following lists inventory the XML groups in order. Vietnamese names are normalized where translation sources differ; they are not a certification of every label in the running build. The supplied source snapshot and another local compiled catalog did not provide a fully matching localization baseline.

**Writer**

| Tab and source | Existing groups, left to right | Assessment |
|---|---|---|
| “Trang đầu” — `W:3206` | Bảng tạm; Phông chữ; Đoạn văn; Kiểu; Công cụ | Missing a clear “Chỉnh sửa” group. Find/replace and select-all are embedded in “Đoạn văn” (`W:4055`); format painter is in “Phông chữ” (`W:3453`). “Công cụ” mixes administrative-document creation, spelling, extension management and a tab menu. |
| “Chèn” — `W:4521` | Trang; Bảng; Minh họa; Phần mở rộng; Phương tiện; Liên kết; Chú thích; Đầu trang & Chân trang; Văn bản; Ký hiệu | Main complaint is structurally credible. Extension management is duplicated elsewhere; media has one command. Many individual shape buttons crowd “Minh họa”, while neighboring groups are sparse. |
| “Thiết kế” — `W:6006` | Định dạng tài liệu; Nền trang | The first group is essentially `ThemeDialog`, not a substantial formatting gallery. Keep its size proportional to actual behavior. |
| “Bố cục” — `W:6251` | Thiết lập Trang; Đoạn văn; Sắp xếp | Broadly familiar. “Sắp xếp” exposes many wrapping/z-order commands individually; navigator and selection commands add clutter. |
| “Tham khảo” — `W:7300` | Mục lục; Cước chú; Trích dẫn & Mục tham khảo; Phụ đề; Trường | “Phụ đề” is misleading for object captions. Bookmark and cross-reference duplicate “Chèn”; that duplication can be useful, but “Trường” also repeats insertion commands without a clear reference-specific purpose. |
| “Gửi thư” — `W:8129` | Tạo; Bắt đầu phối thư; Viết & Chèn Trường; Xem trước Kết quả; Hoàn tất | Order is familiar. Field insertion uses generic `InsertFieldCtrl`; preview is largely record navigation. Do not claim richer merge functionality merely because a command dispatch exists. |
| “Xem lại” — `W:8733` | Soát lỗi; Trợ năng; Ngôn ngữ; Chú thích; Theo dõi thay đổi; Thay đổi; So sánh; Bảo vệ | Mostly coherent. Several small groups need consistent stacks. Protection here is change-tracking protection, not automatically general document protection. |
| “Xem” — `W:9831` | Dạng xem; Hiện; Thu phóng; Đối tượng; Cửa sổ; Vĩ lệnh | “Đối tượng” mixes selection, guides and snapping. “Cửa sổ” and “Vĩ lệnh” each have very little content. |
| “Trợ giúp” — `W:19726` | Trợ giúp | Legitimately sparse. Keep content left-aligned; do not stretch it to fill the tab. |
| “Phần mở rộng” — `W:19936` | Văn bản tiếng Việt; HASON TECH; Vĩ lệnh; Phần mở rộng; Điều khiển; Bảo vệ; Mẫu; dynamic extension host | Preserves the accepted developer merge, but has many single-purpose groups. Protection duplicates review; templates overlap file operations; the empty dynamic host needs special treatment. |

**Sheets**

| Tab and source | Existing groups, left to right | Assessment |
|---|---|---|
| “Trang đầu” — `S:3064` | Bảng tạm; Phông chữ; Căn chỉnh; Số; Kiểu; Ô; Chỉnh sửa; Công cụ | Group order is familiar, command placement is not. Find/replace is in “Căn chỉnh” (`S:3836`); sort/filter are in “Công cụ” (`S:4653`). “Chỉnh sửa” has only sum, fill-down and clear. |
| “Chèn” — `S:4785` | Bảng; Minh họa; Phần mở rộng; Biểu đồ; Liên kết; Chú thích; Văn bản; Ký hiệu | Extension manager is misplaced. “Bảng” includes refreshing/deleting a pivot table, which belong with pivot operations rather than insertion. |
| “Bố trí Trang” — `S:6027` | Chủ đề; Thiết lập Trang; Tùy chọn trang tính; Sắp xếp | Several buttons invoke the same page-format dialog. Print scaling exists in that dialog, but is not clearly surfaced as a ribbon task. |
| “Công thức” — `S:6932` | Thư viện hàm; Tên đã Xác định; Kiểm nghiệm Công thức; Tính toán | Familiar structure. Audit arrows occupy many individual positions; compact dropdown organization would improve density. |
| “Dữ liệu” — `S:7603` | Lấy dữ liệu; Sắp xếp & Lọc; Công cụ dữ liệu; Dự báo; Đại cương; Phân tích | “Dự báo” contains goal seeking and solver, not a forecast-sheet feature. “Đại cương” is an awkward label for grouping/subtotals. Statistics exposes many tests as individual commands. |
| “Xem lại” — `S:8928` | Soát lỗi; Ngôn ngữ; Chú thích; Theo dõi thay đổi; Bảo vệ | “Bảo vệ” also contains sharing and redaction. These need distinct meanings and menu organization, even if kept in one compact group. |
| “Xem” — `S:9750` | Dạng xem sổ làm việc; Hiện; Thu phóng; Cửa sổ; Vĩ lệnh | Broadly familiar. Print preview must be labeled as preview, not as an editable page-layout mode. Freeze panes belongs here and should remain easy to find. |
| “Trợ giúp” — `S:17275` | Trợ giúp | Same treatment as Writer. |
| “Phần mở rộng” — `S:17484` | Văn bản; Định dạng Việt Nam; Dữ liệu; Tiện ích tiếng Việt; HASON TECH; Vĩ lệnh; Phần mở rộng; Điều khiển; XML; dynamic host | Many narrow groups. “Văn bản” invokes the administrative Writer workflow; confirm its intended cross-application behavior rather than deleting it. CSV and XML are duplicated with “Dữ liệu”. |

**Slides**

| Tab and source | Existing groups, left to right | Assessment |
|---|---|---|
| “Trang đầu” — `P:3054` | Bảng tạm; Trang chiếu; Phông chữ; Đoạn văn; Bản vẽ; Công cụ | Missing a clear editing group. The tools block contains a presentation command (`P:4491`). The extra drawing toolbar in the screenshot duplicates ribbon territory; its runtime owner was not verified. |
| “Chèn” — `P:4613` | Trang chiếu; Bảng; Hình ảnh; Minh họa; Liên kết; Chú thích; Văn bản; Chữ nghệ thuật; Ký hiệu; Phương tiện | “Chữ nghệ thuật” includes formatting commands before a corresponding object is selected. “Trang chiếu” includes moving and renaming slides. Shape primitives dominate “Minh họa”. |
| “Thiết kế” — `P:6113` | Chủ đề; Tùy chỉnh | Reasonable structure. Theme selection and master/layout operations must retain distinct labels and behavior. |
| “Chuyển tiếp” — `P:6456` | Chuyển tiếp đến trang chiếu này | Contains the HST transition gallery and sidebar entry. Familiar preview and timing organization is absent from the ribbon. |
| “Hoạt hình” — `P:6578` | Hoạt hình | Contains the HST animation gallery, animation pane and interaction command. Object interaction is not the same task as animation timing. |
| “Trình chiếu” — `P:6729` | Bắt đầu trình chiếu; Thiết lập | Familiar but compressed. Rehearsal and presentation optimization are buried in setup. |
| “Xem lại” — `P:7137` | Soát lỗi; Trợ năng; Ngôn ngữ; Chú thích; Che mờ | Mostly coherent; redaction deserves a precise action label and must not imply harmless visual blur. |
| “Xem” — `P:7872` | Dạng xem bản trình bày; Dạng xem trang cái; Hiện; Lưới; Thu phóng; Màu/Thang màu xám; Cửa sổ; Vĩ lệnh | Too many small groups. Guides/snapping can share the display group; retain master views as a distinct task. |
| “Trợ giúp” — `P:17343` | Trợ giúp | Same treatment as Writer. |
| “Phần mở rộng” — `P:17553` | Văn bản; HASON TECH; Vĩ lệnh; Phần mở rộng; Điều khiển; dynamic host | Same fragmentation pattern. Preserve accepted developer merging and verify the Writer-document shortcut’s intent. |

**Draw and the PDF viewer**

Draw is a material exception to the stated suite-wide default:

- `ToolbarMode.xcu:802` still sets `Applications/Draw/Active` to `Default`.
- Its Tabbed mode explicitly sets `HasMenubar=true` at line 864.
- `SfxNotebookBar.cxx:264–291` reads `Applications/<app>/Active` to decide whether the notebookbar is active.
- The separate `ActiveDraw=notebookbar.ui` value at the top of the configuration therefore does **not** prove that a fresh Draw profile starts in Tabbed mode.

| Draw tab and source | Existing groups | Assessment |
|---|---|---|
| “Trang đầu” — `D:3011` | Bảng tạm; Trang; Phông chữ; Đoạn văn | Older structure and terminology; lacks the same command hierarchy as Slides. |
| “Chèn” — `D:4024` | Trang; Dữ liệu; Đồ họa; Văn bản; Chữ nghệ thuật; Đối tượng vẽ | Tables/charts/equations are bundled as “Dữ liệu”; hyperlinks sit in text; shape controls are extensive. |
| “Bố trí” — `D:5129` | Định dạng; Trang; Trang cái; Nền | The “Nền” group actually contains rotation, alignment and position (`D:5524`). This is a direct label/content mismatch. |
| “Xem lại” — `D:5750` | Chính tả; Chú thích; Che mờ | Usable foundation; align names and control sizing with other applications. |
| “Xem” — `D:6308` | Chế độ xem; Thu phóng; Tùy chọn; Điểm dính | Connector-editing commands are mixed with view operations. |
| “Phần mở rộng” — `D:13457` | Dynamic extension host | Potentially empty; no equivalent authored HST groups. |
| “Công cụ” — `D:13585` | Vĩ lệnh; Công cụ | Separate developer-style tab, unlike the accepted arrangement in the other applications. |

The dedicated PDF viewer is **not Draw’s notebookbar**. It has its own welded toolbar in `U/xmlsecurity/uiconfig/ui/hstpdfviewer.ui:40`, with open, print, zoom, page navigation, search, signing and “Chỉnh sửa trong HST Draw”. The handoff is implemented in `pdfviewerwindow.cxx:544`.

A ribbon-only change will not repair that viewer’s toolbar. Conversely, attaching Draw’s authoring ribbon to the viewer would expose inappropriate commands.

**Contextual inventory**

| Application/context | Existing tabs and groups | Main concern |
|---|---|---|
| Writer table — `W:10773`, `W:11017` | “Thiết kế Bảng”: styles. “Bố trí Bảng”: rows/columns, selection, alignment, functions, numbers. | Several small function/number groups can be consolidated. |
| Sheets table/pivot — `S:10657`, `S:10943` | “Thiết kế Bảng”: table operations. “Phân tích Bảng tổng hợp”: pivot, grouping, data, actions, calculations, tools. | Avoid presenting database-range operations as unsupported structured-table functionality. |
| Slides table — `P:9098`, `P:9346` | “Thiết kế Bảng”: styles. “Bố trí Bảng”: table, rows/columns, alignment, arrangement. | Use the same table-editing rhythm as Writer. |
| Images — `W:12297`, `S:11496`, `P:10061`, `D:7853` | Image adjustments, fill/border, positioning, modification; accessibility in the three edited applications; anchor/wrap in Writer. | Inconsistent labels and group decomposition. |
| Charts — `W:13763`, `S:12640`, `P:11118` | Design: data, type, elements. Format: current selection, arrangement. | Relatively sparse formatting page; validate the chart dispatch bridge in active and selected-object states. Draw lacks corresponding authored chart tabs. |
| Shapes — `W:14634`, `S:13511`, `P:11989`, `D:8806` | Object, fill/border, position, grouping; accessibility in three apps; anchor/wrap in Writer; combination in Slides/Draw; 3D commands. | Group names describe implementation categories rather than editing tasks. |
| Embedded objects/media | Object, fill/border, position; media playback; Writer anchoring/wrapping. | Fixed media toolbar width of 200 appears in multiple files. Measure and bound it instead of treating it as arbitrary whitespace. |
| Forms — all four | Mode, properties, controls. | Keep contextual; developer entry points remain in “Phần mở rộng”. |
| Writer header/footer — `W:19229` | Header/footer, insertion, navigation, options. | Must coexist correctly with table/image contexts inside headers. |
| Writer/Sheets print preview | Mode/page, zoom, print. | Preserve a clear exit and return to the previous editing tab. |
| Slides master/outline/3D — `P:15380`, `P:15957`, `P:16536` | Master/slide; view/level/show; object/fill/position/3D. | Avoid overlapping shape and 3D tabs exposing the same controls twice. |
| Draw table/master/3D | Older combined table tab; master/slide/color; 3D object/fill/position. | Bring naming and shared groups into alignment without losing Draw-specific capabilities. |

**1.3 Menu bar, ribbon and file operations**

The row shown at the top of the screenshots is the ribbon tab strip plus quick-access commands and search. It is not the classic menu bar.

The classic menu structures remain broadly upstream-shaped:

| Application | Top-level menu structure |
|---|---|
| Writer | Tệp tin; Chỉnh sửa; Xem; Chèn; Định dạng; Kiểu; Bảng; Biểu mẫu; Công cụ; Cửa sổ; Trợ giúp |
| Sheets | Tệp tin; Chỉnh sửa; Xem; Chèn; Định dạng; Kiểu; Trang tính; Dữ liệu; Công cụ; Cửa sổ; Trợ giúp |
| Slides | Tệp tin; Chỉnh sửa; Xem; Chèn; Định dạng; Trang chiếu; Trình chiếu; Công cụ; Cửa sổ; Trợ giúp |
| Draw | Tệp tin; Chỉnh sửa; Xem; Chèn; Định dạng; Trang; Hình dạng; Công cụ; Cửa sổ; Trợ giúp |

Evidence: the corresponding `menubar/menubar.xml` files, starting at line 20; application-specific menus begin at Writer lines 591/625/695, Sheets 482/504/594, Slides 517/586 and Draw 440/475.

The **HST menu is injected separately**, through [Addons.xcu:14](/home/wt-s0-integ/extensions/hst-vietnamese-tools/Addons.xcu:14). Its context includes Writer, Sheets, Slides and the start module, but not Draw. The same file deliberately contains no `OfficeNotebookBar` contribution, preventing duplication of the authored HST ribbon groups.

Important distinctions:

- Duplication between a menu and a ribbon is acceptable when both invoke the same command with the same state.
- Duplication among a tab menu, a generic “Công cụ” block, “Phần mở rộng”, and an unrelated formatting group is harder to learn.
- “Công cụ” in the classic menu contains broad application functions; “Công cụ” on each home ribbon contains a different small assortment. They are not equivalent destinations.
- Current classic menus are not organized like the ribbon’s task tabs. For example, Writer’s review functions are distributed across “Chỉnh sửa” and “Công cụ”; Sheets formulas appear through several menus rather than one “Công thức” menu.

Writer, Sheets and Slides inherit `HasMenubar=false` for Tabbed mode. The schema default is explicit at [ToolbarMode.xcs:88](/home/office/upstream/libreoffice/officecfg/registry/schema/org/openoffice/Office/UI/ToolbarMode.xcs:88). Toggling the menu persists a mode preference: `U/sfx2/source/notebookbar/SfxNotebookBar.cxx:510`.

File navigation has two implementations:

- Classic “Tệp tin” uses its normal menu.
- Ribbon “Tệp tin” is intercepted and opens backstage; its authored file-command page is bypassed on normal selection. See `U/sfx2/source/backstage/hstbackstage.cxx:110–153`.

Backstage contains its own navigation for creation, opening, information, saving, printing, PDF export, signing, closing and options: `U/sfx2/uiconfig/ui/hstbackstage.ui:140–321`. Therefore, a source inventory that counts the ordinary File ribbon page as visible UI is misleading.

**1.4 Collapse and keyboard consistency**

The arithmetic selector has useful guarantees: deterministic selection, shrinking steps and overflow fallback. Keep it. The weaknesses are in the surrounding model:

- Collapse plans match an **exact ordered list of child IDs**. Adding or removing one group can silently select the fallback algorithm.
- Width caches include toolbar/item visibility, but not a complete fingerprint of command labels, controller content and dynamic extension identity.
- The refill logic can restore groups after another group folds. Tests must evaluate this intended behavior rather than require every individual group to shrink monotonically at every window width.
- Search, banner and key-tip setup are coupled to the three-app gate.
- Key tips are assigned from currently collected controls; unmapped commands and duplicate preferred tips can receive different fallback letters after collapse or context changes.

Evidence: `PriorityMergedHBox.cxx:314–422`, `HstRibbonLadder.cxx:142`, `HstKeyTipTable.hxx:91`, and `HstRibbonKeyTips.cxx:262`.

The keyboard documentation also describes two different systems: localized menu mnemonics in [L10N_GLOSSARY.md:68](/home/wt-s0-integ/docs/L10N_GLOSSARY.md:68), and fixed ribbon tips in [SHORTCUTS-MSOFFICE.md:29](/home/wt-s0-integ/docs/SHORTCUTS-MSOFFICE.md:29). Current code intercepts several direct Alt-letter combinations without checking whether the classic menu is visible. Actual conflicts require runtime testing.

The design direction is consistent with established ribbon principles: related commands form groups; size states and collapse priorities are authored; essential commands stay discoverable. The historical [ribbon design guidance](https://learn.microsoft.com/en-us/windows/win32/uxguide/cmd-ribbons) supports these principles, while the [official tab identifiers](https://learn.microsoft.com/en-us/office/dev/add-ins/develop/built-in-ui-ids) corroborate the familiar application-specific tab families. These references do not establish exact pixel parity with any current product.

**2. Target design**

The design brief is a dense desktop productivity interface for Vietnamese office workers: restrained existing HST colors, existing UI typography and icons, strong command hierarchy, little motion, consistent group geometry. Preserve the selected-tab accent and HST branding.

Proposed wording below is Vietnamese. Naming changes that alter existing owner-approved terminology require approval before implementation.

**2.1 Shared layout contract**

| Element | Target rule |
|---|---|
| Group width | Content-driven: `max(visible command body, caption + launcher clearance) + standard padding`. No equal-width groups. |
| Vertical rhythm | One common body height. Support one large command spanning the body, three stacked small commands, or two aligned lanes for font/size fields. These are explicit templates, not arbitrary mixtures. |
| Initial metric budget | Pilot an 84-logical-pixel body, 18-pixel caption band and 12 pixels total vertical padding. Native control minima can adjust the shared token set; do not hard-code clipped controls to meet these numbers. |
| Small command | 16-pixel icon; approximately 28-pixel row target. Show text for unfamiliar actions. Familiar formatting toggles may remain icon-only. |
| Large command | 32-pixel icon with one or two lines of text. Minimum width determined by label, not by a universal wide slot. |
| Gaps | 4 pixels within a command cluster; 6 pixels at each group edge; one 1-pixel group separator. Avoid adjacent duplicated separators. |
| Caption | Upright, consistent size and baseline. Preserve full meaningful names; do not shrink fonts to force a fit. |
| Launcher | One consistent corner position; reserve its real measured width. Show only when it opens additional relevant settings. No clipboard-history launcher. |
| Gallery | Discrete measured column counts; give spare width to a useful gallery, never an empty extension host. |
| Collapsed group | Representative icon, full caption and dropdown arrow; same height and alignment across applications. |
| Empty group | Zero eligible commands means no group, caption, separator, key tip or overflow entry. Disabled commands still count as content. |
| Dynamic extension host | Remains zero-width until populated. On additions/removals, invalidate eligibility, measurements and key-tip mapping together. |
| Unused tab width | May remain at the trailing end. A short tab should not stretch its groups or invent commands to fill the row. |

The initial height goal is to stay within the existing command-band envelope. A three-command stack does **not** require turning every existing two-lane font group into three native-combobox rows.

**2.2 Tab lists and order**

| Application | Target persistent tabs |
|---|---|
| Writer | Tệp tin → Trang đầu → Chèn → Thiết kế → Bố cục → Tham khảo → Gửi thư → Xem lại → Xem → Trợ giúp → Phần mở rộng |
| Sheets | Tệp tin → Trang đầu → Chèn → Bố trí Trang → Công thức → Dữ liệu → Xem lại → Xem → Trợ giúp → Phần mở rộng |
| Slides | Tệp tin → Trang đầu → Chèn → Thiết kế → Chuyển tiếp → Hoạt hình → Trình chiếu → Xem lại → Xem → Trợ giúp → Phần mở rộng |
| Draw | Tệp tin → Trang đầu → Chèn → Bố cục → Xem lại → Xem → Trợ giúp → Phần mở rộng |

The first three preserve current task order. For Draw, this entails a deliberate default/configuration change, merging its separate tools tab and adding the shared help surface.

In the following specifications, **L** means large command, **S** means small command, **G** means gallery and **F** means field. These letters are documentation notation, not UI labels. Group sequences are left to right. Existing secondary commands remain accessible through the relevant group dropdown or contextual page.

**2.3 Writer groups and commands**

| Tab | Target groups and command treatment |
|---|---|
| Trang đầu | **Bảng tạm:** L Dán; S Cắt, Sao chép, Sao chép định dạng; Dán đặc biệt in the paste dropdown. **Phông chữ:** F font/size; S emphasis, case, color, highlighting, clear formatting. **Đoạn văn:** S lists, alignment, indents, spacing, borders, sort, formatting marks. **Kiểu:** G style previews and launcher. **Chỉnh sửa:** S Tìm, Thay thế, Chọn. **Văn bản hành chính:** one compact entry to the existing HST wizard. |
| Chèn | **Trang:** L Ngắt trang; S Trang tiêu đề, Phần. **Bảng:** L Bảng dropdown. **Minh họa:** L Ảnh; S Hình dạng, Biểu đồ, Bộ sưu tập, Âm thanh và video. **Liên kết:** three S commands for hyperlink, bookmark and cross-reference. **Chú thích:** one deliberately narrow L Chú thích. **Đầu trang và chân trang:** S Đầu trang, Chân trang, Số trang. **Văn bản:** L Hộp văn bản; S Chữ nghệ thuật, Văn bản tự động, Trường, Chữ cái đầu đoạn, Dòng chữ ký, Đối tượng. **Ký hiệu:** S Công thức, Ký hiệu. Remove the duplicate extension-manager group. |
| Thiết kế | **Định dạng tài liệu:** L Chủ đề; retain additional theme options only where supported. **Nền trang:** L Hình mờ; S Màu trang, Viền trang. A button opening page settings must identify that behavior accurately. |
| Bố cục | **Thiết lập Trang:** S Lề, Hướng giấy, Khổ giấy, Cột, Ngắt, Số dòng, Ngắt từ. **Đoạn văn:** F left/right indentation and before/after spacing. **Sắp xếp:** S Vị trí, Ngắt dòng quanh đối tượng, Căn chỉnh, Thứ tự, Nhóm, Xoay. |
| Tham khảo | **Mục lục:** L Mục lục; S Thêm mục, Cập nhật. **Cước chú:** L Chèn cước chú; S Chèn chú thích cuối, settings. **Trích dẫn và tài liệu tham khảo:** S Chèn trích dẫn, Quản lý nguồn. **Chú thích đối tượng:** S Chèn chú thích đối tượng, Tham chiếu chéo. **Trường:** compact dropdown for the remaining reference fields. “Phụ đề” should be corrected subject to naming approval. |
| Gửi thư | **Tạo:** S Phong bì, Nhãn. **Bắt đầu phối thư:** L Phối thư; S Nguồn địa chỉ, Danh sách người nhận. **Viết và chèn trường:** S Trường phối thư, Hiển thị trường. **Xem trước kết quả:** compact navigation and record field. **Hoàn tất:** L Hoàn tất phối thư; S Gửi thư. |
| Xem lại | **Soát lỗi:** L Chính tả; S Từ đồng nghĩa, Đếm từ. **Trợ năng:** one narrow L Kiểm tra trợ năng. **Ngôn ngữ:** S Ngôn ngữ soát lỗi, Ngôn ngữ giao diện. **Chú thích:** L Chú thích mới; S Trả lời, Xóa, Hiện chú thích. **Theo dõi thay đổi:** S Theo dõi, Hiển thị. **Thay đổi:** L Chấp nhận, Từ chối; S Trước, Sau. **So sánh:** S So sánh, Hợp nhất. **Bảo vệ:** S Bảo vệ theo dõi thay đổi. |
| Xem | **Dạng xem:** S Bố trí in, Dạng web, Xem trước khi in. **Hiển thị:** S Thước, Lưới, Dấu định dạng, Ngăn điều hướng, Thanh trình đơn, theme choice; move guide/snap options here. **Thu phóng:** F percentage; S 100%, Một trang, Theo chiều rộng trang. **Cửa sổ:** S Cửa sổ mới, document/window switching. **Vĩ lệnh:** compact dropdown. |

**2.4 Sheets groups and commands**

| Tab | Target groups and command treatment |
|---|---|
| Trang đầu | **Bảng tạm:** shared pattern. **Phông chữ:** F font/size; S emphasis, borders, fill and text color. **Căn chỉnh:** S horizontal/vertical alignment, orientation, indent, Ngắt dòng, Gộp ô. **Số:** F format; S Tiền tệ, Phần trăm, Phân cách hàng nghìn, decimal controls. **Kiểu:** L Định dạng có điều kiện; S Định dạng tự động, cell-style access. **Ô:** three compact dropdowns Chèn, Xóa, Định dạng. **Chỉnh sửa:** L Tự tính tổng; S Điền, Xóa nội dung, Sắp xếp và lọc, Tìm và chọn. Eliminate the generic tools block. |
| Chèn | **Bảng:** L Bảng, Bảng tổng hợp. Move pivot refresh/delete to its contextual tab. **Minh họa:** L Ảnh; S Hình dạng, Bộ sưu tập. **Biểu đồ:** L Biểu đồ; S Biểu đồ thu nhỏ. **Liên kết:** compact S Liên kết. **Chú thích:** narrow L Chú thích. **Văn bản:** S Hộp văn bản, Chữ nghệ thuật, Đầu trang và chân trang, Dòng chữ ký, Đối tượng. **Ký hiệu:** S Công thức, Ký hiệu. |
| Bố trí Trang | **Chủ đề:** L Chủ đề. **Thiết lập Trang:** S Lề, Hướng giấy, Khổ giấy, Vùng in, Ngắt trang, Đầu trang và chân trang. **Co giãn khi in:** F width/height/percentage when backed by the existing page-scale model; otherwise a correctly named settings entry. **Tùy chọn trang tính:** S grid/headings display and print options. **Sắp xếp:** shared object-arrangement dropdowns. |
| Công thức | **Thư viện hàm:** L Chèn hàm; S Tự tính tổng, Danh sách hàm. **Tên đã xác định:** S Quản lý tên, Đặt tên, Tạo từ vùng chọn, Dùng trong công thức. **Kiểm tra công thức:** S Ô tham chiếu, Ô phụ thuộc, Xóa mũi tên, Hiện công thức, Kiểm tra lỗi. **Tính toán:** S Tính lại, Tự động tính. |
| Dữ liệu | **Lấy dữ liệu:** L Nhập CSV; S Nguồn ngoài, Kết nối, Làm mới, advanced XML/data-source commands. **Sắp xếp và lọc:** L Sắp xếp, Lọc; S Tăng dần, Giảm dần, Xóa lọc, Nâng cao. **Công cụ dữ liệu:** S Tách cột, Kiểm tra dữ liệu, Xử lý trùng lặp, Hợp nhất. **Phân tích giả định:** S Tìm mục tiêu, Kịch bản; solver remains available here or in analysis, with one primary placement. **Nhóm và tổng phụ:** S Nhóm, Bỏ nhóm, Tổng phụ, Hiện/Ẩn chi tiết. **Phân tích:** compact menu for statistical operations. |
| Xem lại | **Soát lỗi:** L Chính tả; S supporting commands. **Ngôn ngữ:** shared language entries. **Chú thích:** L Chú thích mới; S Sửa, Xóa, Hiện/Ẩn. **Theo dõi thay đổi:** S Theo dõi, Chấp nhận hoặc từ chối, So sánh, Hợp nhất. **Bảo vệ:** S Bảo vệ trang tính, Bảo vệ cấu trúc; clearly separated secondary entries for sharing and redaction. |
| Xem | **Dạng xem sổ làm việc:** S Bình thường, Ngắt trang, Xem trước khi in. **Hiển thị:** S Thanh công thức, Tiêu đề hàng và cột, Lưới, Thanh trình đơn and other display toggles. **Thu phóng:** F percentage; S 100%, Theo vùng chọn. **Cửa sổ:** L Cố định ngăn; S Tách cửa sổ, Ẩn, Hiện, Cửa sổ mới. **Vĩ lệnh:** compact dropdown. |

Do not relabel `AutoFormat` as a richer table-style system, or `PrintPreview` as an editable page-layout view. The existing mapping file sometimes accepts approximate functional equivalents; the target must distinguish them.

**2.5 Slides groups and commands**

| Tab | Target groups and command treatment |
|---|---|
| Trang đầu | **Bảng tạm:** shared pattern. **Trang chiếu:** L Trang chiếu mới; S Bố trí, Nhân đôi, slide-reset access where supported. **Phông chữ:** shared text formatting. **Đoạn văn:** S lists, alignment, text direction and spacing. **Bản vẽ:** G compact shape choices; S Tô màu, Viền, Sắp xếp. **Chỉnh sửa:** S Tìm, Thay thế, Chọn. Presentation start stays in quick access and “Trình chiếu”. |
| Chèn | **Trang chiếu:** L Trang chiếu mới; S Nhập trang chiếu. Move rename/reorder into slide management. **Bảng:** L Bảng. **Hình ảnh:** L Ảnh; S Album ảnh, Bộ sưu tập. **Minh họa:** L Hình dạng; S Biểu đồ. **Liên kết:** S Liên kết, Tương tác. **Chú thích:** narrow L Chú thích. **Văn bản:** L Hộp văn bản; S Chữ nghệ thuật, Đầu trang và chân trang, Đối tượng. **Ký hiệu:** S Công thức, Ký hiệu. **Phương tiện:** L Âm thanh và video. |
| Thiết kế | **Chủ đề:** G actual available themes. **Tùy chỉnh:** L Kích thước trang chiếu; S Bố trí trang cái, Nền, Đối tượng trang cái. |
| Chuyển tiếp | **Xem trước:** L Xem trước. **Chuyển tiếp:** G existing HST gallery; S Tùy chọn hiệu ứng. **Thời gian:** F duration; S advance-on-click, automatic advance and Áp dụng cho tất cả. |
| Hoạt hình | **Xem trước:** L Xem trước. **Hoạt hình:** G existing HST gallery; S Tùy chọn hiệu ứng. **Hoạt hình nâng cao:** S Ngăn hoạt hình, effect management. **Thời gian:** F start/duration/delay; S earlier/later order. Move object interaction to “Chèn → Liên kết”. |
| Trình chiếu | **Bắt đầu trình chiếu:** L Từ đầu, Từ trang hiện tại; S Trình chiếu tùy chỉnh. **Thiết lập:** S Thiết lập trình chiếu, Ẩn trang chiếu, Hiện trang chiếu. **Diễn tập:** L Diễn tập thời gian. **Tối ưu:** S Tối ưu bản trình bày. Do not add recording functionality. |
| Xem lại | **Soát lỗi; Trợ năng; Ngôn ngữ; Chú thích:** shared patterns. **Che thông tin:** clearly named redaction entry and the existing return/edit operation. |
| Xem | **Dạng xem bản trình bày:** S Bình thường, Sắp xếp trang chiếu, Ghi chú, Dàn ý. **Dạng xem trang cái:** S Trang chiếu cái, Ghi chú cái, Bản phát tay. **Hiển thị:** S Thước, Lưới, Đường căn, snapping options, Thanh trình đơn. **Thu phóng:** F percentage; S Vừa cửa sổ. **Màu:** S Màu, Thang xám. **Cửa sổ:** compact window commands. **Vĩ lệnh:** compact dropdown. |

Timing and preview controls require real controllers bound to existing slide/animation models. They are not achieved by adding decorative `.ui` buttons. Relevant owners already exist in `sd/source/ui/controller/HstTransitionGallery.cxx`, `HstAnimationGallery.cxx`, `sd/source/ui/animations/HstTransitionApply.cxx`, `HstAnimationApply.cxx`, and the transition/animation panels.

**2.6 Draw, common tabs and contextual groups**

For Draw:

| Tab | Target groups |
|---|---|
| Trang đầu | **Bảng tạm:** shared commands. **Trang:** L Trang mới; S Nhân đôi, Xóa. **Phông chữ; Đoạn văn:** shared text formatting. **Bản vẽ:** L Hình dạng; S fill, outline, arrangement. **Chỉnh sửa:** S Tìm, Thay thế, Chọn. |
| Chèn | **Trang:** S Trang mới, Nhập trang. **Bảng và biểu đồ:** L Bảng; S Biểu đồ. **Hình ảnh:** L Ảnh; S Bộ sưu tập, Âm thanh và video. **Văn bản:** L Hộp văn bản; S Chữ nghệ thuật, Liên kết, Ký hiệu, Công thức. **Hình dạng:** compact shape dropdowns. |
| Bố cục | **Thiết lập Trang:** S Khổ giấy, Hướng giấy, Nền trang. **Trang:** S Đổi tên, Di chuyển, Ẩn/Hiện. **Trang cái:** L Trang cái. **Sắp xếp:** S Căn chỉnh, Vị trí, Xoay, Thứ tự. |
| Xem lại | **Soát lỗi; Chú thích; Che thông tin:** same semantics as Slides. |
| Xem | **Dạng xem:** S Trang, Trang cái. **Hiển thị:** ruler, grid, guides, page pane and menu toggle. **Thu phóng:** percentage and fit commands. Move connector-point editing into shape context. |

Common tabs:

- **“Trợ giúp”**: “Trợ giúp” containing L “Hướng dẫn sử dụng”; S “Tìm tính năng”, “Báo lỗi”, “Kiểm tra cập nhật”, “Thông tin HST Office”, and existing supported help actions.
- **“Phần mở rộng”**: keep the accepted developer merge. Organize “Tiện ích tiếng Việt”, “Vĩ lệnh”, “Điều khiển”, “Quản lý phần mở rộng”, and “HASON TECH”. Sheets additionally has “Định dạng Việt Nam” and compact XML access. Writer’s templates/protection remain reachable through their owning groups or a compact supporting menu.
- Keep existing HST cross-application shortcuts reachable until the owner decides their prominence.
- Third-party extension groups appear after authored groups only when populated. Do not allocate a visible “future extensions” area.

Contextual targets:

| Context | Target group order and sizing |
|---|---|
| Writer/Slides table design | **Kiểu bảng:** G available styles; **Tùy chọn kiểu:** S supported toggles; **Viền và tô màu:** S border/fill controls. |
| Writer/Slides table layout | **Bảng:** S select/properties; **Hàng và cột:** S insert/delete; **Gộp và tách:** S commands; **Kích thước ô:** F dimensions; **Căn chỉnh:** S alignment/direction; **Dữ liệu:** S sort/formula/number operations where supported. |
| Sheets table | **Bảng:** S range/name operations; **Dữ liệu:** S filters, duplicates, totals and pivot creation. Expose only implemented table semantics. |
| Sheets pivot | **Bảng tổng hợp:** L Làm mới; S source/options/actions; **Nhóm:** S group/ungroup; **Tính toán:** supported calculation operations; **Công cụ:** S chart and related operations. |
| Image, all editors | **Điều chỉnh:** S brightness/color/filter; **Viền:** S line/fill where relevant; **Sắp xếp:** S position/order/group; **Kích thước:** F dimensions, L Cắt ảnh; **Trợ năng:** S alternative text where supported. Writer adds **Ngắt dòng**. |
| Shape, all editors | **Hình dạng:** compact shape/edit commands; **Tô màu và viền:** S controls; **Văn bản:** S text-in-shape controls; **Sắp xếp:** S order/alignment/grouping; **Kích thước:** F dimensions. Draw adds **Điểm nối**. |
| Chart design | **Dữ liệu:** L Chọn dữ liệu; S edit/switch orientation; **Loại:** L Loại biểu đồ; **Thành phần:** S title, axes, legend and grid. |
| Chart format | **Vùng chọn:** supported element selection/format entry; **Tô màu và viền:** S controls; **Sắp xếp; Kích thước:** supported object operations. Do not advertise a selector lacking a document-ribbon controller. |
| Embedded object | **Đối tượng:** L Mở đối tượng; **Tô màu và viền; Sắp xếp; Kích thước**; Writer adds anchoring/wrapping. |
| Media | **Phát lại:** playback controls; **Sắp xếp; Kích thước**; Writer adds anchoring/wrapping. |
| Forms | **Chế độ:** S design/wizards; **Điều khiển:** compact supported controls; **Thuộc tính:** S control/form properties. |
| Writer header/footer | **Đầu trang và chân trang; Chèn; Điều hướng; Tùy chọn**, with S commands and fields. Preserve simultaneous table/image context. |
| Print preview | **In:** L In; **Thiết lập Trang:** S settings; **Thu phóng:** F percentage; **Đóng:** L Đóng xem trước. |
| Slides/Draw master | **Trang cái:** insert/delete/manage; **Bố trí:** supported placeholders/background; **Đóng:** L Đóng dạng xem trang cái. |
| Slides outline | **Dàn ý:** S level/reorder; **Hiển thị:** S expand/collapse; compact view switching. |
| 3D | **Đối tượng 3D; Bề mặt; Chiếu sáng; Sắp xếp; Kích thước**, limited to existing supported operations. Avoid duplicating an entire shape tab unnecessarily. |

Contextual tabs should appear after the persistent editing tabs and before “Trợ giúp”. Keep their order stable, return to the previous persistent tab when the context ends, and avoid automatically switching tabs for every cursor movement.

**2.7 Collapse policy**

Use authored steps for each tab. Compact a group before replacing it with a group button; use the final overflow menu only after the available group-button states have been considered.

| Tab family | First groups to reduce; last groups to preserve |
|---|---|
| Writer Trang đầu | Administrative shortcut and style-gallery columns first; then editing/clipboard compact states. Preserve font fields and paragraph alignment/list controls longest. |
| Sheets Trang đầu | Styles, cell-management dropdowns and secondary editing commands first. Preserve font fields, alignment, number format and sum access longest. |
| Slides Trang đầu | Drawing gallery and secondary slide commands first. Preserve new slide, font and paragraph controls longest. |
| Chèn | Symbols, secondary text/object commands, media and supporting galleries first. Preserve the application’s main table/image/slide insertion commands. |
| Thiết kế | Reduce gallery columns before collapsing settings groups. |
| Bố cục / Bố trí Trang | Arrangement first; preserve page setup and paragraph/print-scale controls. |
| Tham khảo / Gửi thư | Generic fields and secondary tools first; preserve table-of-contents/footnotes or merge workflow steps. |
| Công thức / Dữ liệu | Secondary statistical tools and advanced auditing first; preserve common functions, import, sort/filter and data validation. |
| Xem lại | Secondary language/settings commands first; preserve spelling, comments and change acceptance. |
| Xem | Macros and window commands first; preserve view selection, display toggles and zoom. |
| Contextual tabs | Accessibility/settings and secondary arrangement first; preserve the selected object’s primary editing operation. |
| Trợ giúp / Phần mở rộng | Compact supporting/brand groups first; preserve the primary task group and extension-manager access. |

Keep the current banner policy as the baseline. A change to make it compact earlier should be an explicit owner decision, not an incidental consequence of the layout work.

**2.8 Menu and file policy**

- Tabbed mode hides the classic menu by default; an explicit “Thanh trình đơn” toggle remains in “Xem” and the ribbon menu. Persist the user’s choice.
- Preserve the classic menu structures listed above. Rebuilding them as a duplicate ribbon hierarchy would add migration cost and break established paths.
- Standardize labels, command URLs, enabled/checked state and shortcuts across menu, ribbon, search and backstage.
- Keep contextual commands discoverable through their classic menus, even when contextual tabs are hidden.
- Ribbon “Tệp tin” opens backstage. Classic “Tệp tin” remains a dropdown and offers “Màn hình tệp tin” as an explicit backstage entry.
- Backstage retains “Trang đầu”, “Mới”, “Mở”, “Thông tin”, “Lưu”, “Lưu thành”, “In”, “Xuất PDF”, “Chữ ký số”, “Đóng”, “Thông tin HST Office”, “Tùy chọn”.
- “Đóng” closes the current document; “Đóng cửa sổ” remains a distinct operation because document tabs can contain multiple documents.
- Keep the PDF viewer compact by default, with the same terminology and predictable keyboard access. Do not add authoring commands before entering Draw.

For keyboard operation, preserve established ribbon tab tips and allocate command tips from stable application/tab/group/command identities. Collapsed groups and overflow add navigation levels; they must not silently reassign a command’s own tip. Provide deterministic classic-menu access through F10 and test arbitration when both surfaces are visible.

**3. Implementation plan**

**Phase 1 — Establish the executable design contract: 2–3 person-days**

Create a machine-readable layout specification covering application, tab ID, group ID, command URL, primary location, size template, collapse priority, context and label key.

Extend the existing `data/ribbon/` approach rather than creating a second inventory system:

- `data/ribbon/office-parity.json`
- `data/ribbon/scaling-ladders.json`
- `data/ribbon/launchers.json`
- `scripts/ribbon/office_parity_ui.py`
- `scripts/ribbon/check-office-parity.py`

Use stable IDs for matching. Translation strings should validate labels, not identify groups.

Import the live measurement agent’s evidence by group ID. Establish the current baseline for all tabs, including Draw and empty-extension conditions. Record unsupported or approximate behavior separately from layout defects.

**Phase 2 — Repair shared group sizing and state handling: 5–8 person-days**

Append a proposed `hst-ribbon-group-layout.patch`.

Primary owners:

- `vcl/source/control/PriorityMergedHBox.cxx`
- `vcl/inc/PriorityMergedHBox.hxx`
- `vcl/source/control/PriorityHBox.cxx`
- `vcl/source/control/DropdownBox.cxx`
- `vcl/source/control/HstRibbonLadder.cxx`
- `vcl/inc/HstRibbonScaling.hxx`

Implement:

1. Separate semantic eligibility from expanded/collapsed/overflow state.
2. Exclude empty eligible-content sets from measurement, separators and overflow.
3. Use one shared caption/launcher arrangement.
4. Support measured body templates and genuine compact rearrangements.
5. Make group-button presentation consistent.
6. Invalidate measurements on label, font, DPI, controller-content and extension changes.
7. Match policies by application/page/group identity; fail validation when an authored plan does not match.

Retain the pure arithmetic selector and existing popup ownership/restoration protections. Scope changes to notebookbars; do not globally change all VCL grids, toolbars or dialogs.

**Phase 3 — Recompose Writer, Sheets and Slides: 9–14 person-days**

Append separate application layout patches against the preceding series:

- `hst-ribbon-layout-writer.patch`
- `hst-ribbon-layout-sheets.patch`
- `hst-ribbon-layout-slides.patch`

Change the four `.ui` ownership surfaces identified above, plus the style-gallery controller where measured gallery states are needed:

- `svx/source/tbxctrls/StylesPreviewWindow.cxx`
- `svx/uiconfig/ui/stylespreview.ui`

Update collapse data alongside every group change. Extend `generate-ribbon-scale.py` and `generate-ribbon-blocks.py` rather than editing generated C++ headers manually.

Move existing command widgets where possible. New dropdown controllers must invoke the same UNO commands and preserve enabled/checked state. Commands removed from a prominent location must have a verified destination.

**Phase 4 — Complete contextual and Slides controller work: 5–9 person-days**

Wire preview/timing/settings controls to existing transition and animation models. Extend the existing HST gallery/apply code and panel controllers; do not duplicate animation state in ribbon widgets.

Verify:

- selected-object versus active-editing chart dispatch;
- pivot selection inside/outside the table;
- headers containing tables or images;
- master/outline/3D transitions;
- popup close and context destruction while a popup is open.

**Phase 5 — Menu, backstage, Draw and keyboard consistency: 5–8 person-days**

Append focused patches such as:

- `hst-ribbon-menu-consistency.patch`
- `hst-ribbon-keytips-stable.patch`
- `hst-ribbon-draw-parity.patch`

Owners include:

- Four application `menubar/menubar.xml` files.
- `officecfg/registry/data/org/openoffice/Office/UI/ToolbarMode.xcu`.
- `sfx2/source/notebookbar/SfxNotebookBar.cxx`.
- `sfx2/source/notebookbar/NotebookbarTabControl.cxx`.
- `sfx2/source/notebookbar/HstRibbonKeyTips.cxx`.
- `sfx2/source/notebookbar/HstKeyTipTable.hxx`.
- `sfx2/source/backstage/hstbackstage.cxx`.
- `sfx2/source/backstage/hstbackstagewindow.cxx`.
- `extensions/hst-vietnamese-tools/Addons.xcu` and matching locale/command-search definitions.

Decouple search/key tips from banner creation. Correct Draw’s active-mode and menu-default policy without overwriting explicit user preferences.

Keep PDF viewer changes limited to terminology, toolbar consistency and handoff unless a viewer-ribbon redesign is approved.

**Phase 6 — Cross-platform validation and documentation: 6–10 person-days**

Run focused unit and structural checks first, then live tab/context/width tests on GTK3, Windows and macOS.

Update the smallest owning documents:

- `docs/design/ribbon-look/INTEGRATION.md`
- `docs/L10N_GLOSSARY.md`
- `docs/SHORTCUTS-MSOFFICE.md`
- `docs/BANNERS.md` only if banner behavior changes
- relevant user-guide labels/screenshots

The total is approximately **32–52 person-days**, including controller work, Draw and platform validation. With two engineers and shared design/QA support, allow roughly **5–8 calendar weeks** plus build/release scheduling. A shared-layout and home-tab pilot should produce reviewable results in the first 1–2 weeks.

**Patch maintainability**

- Start from the pinned pristine LibreOffice tarball and apply the existing series in order.
- Generate each new patch against that reconstructed predecessor state. A tail patch should not pretend its parent is unpatched upstream.
- Append new patch files to `patches/libreoffice/series`; do not reorder historical fixes during this remediation.
- Preserve widget IDs, translation contexts and UNO URLs where their meaning remains unchanged.
- Avoid whole-file XML serialization: it produces enormous, fragile hunks in these large files.
- Require a clean full-series application to a fresh extraction, deterministic generators, and a final-source comparison.
- `scripts/apply-patches.sh --check` uses scratch files internally, so it was not run during this strictly read-only assessment.

**Automated checks to add or correct**

| Check | Implementation |
|---|---|
| Structural group lint | Reject empty authored groups, duplicate IDs, unmatched collapse plans, duplicate adjacent separators and unexplained fixed widths. Validate size-template consistency. |
| Correct placement | Extend parity checks to inspect the intended **group**, not only the tab. Current `check-office-parity.py:35` accepts a command anywhere on the target page. |
| Runtime width accounting | Add an opt-in diagnostic dump with group ID, eligibility, allocated rectangle, measured minimum, state, visible item rectangles, caption/launcher bounds and overflow membership. Reuse the measurement agent’s collector where possible. |
| Wasted-width gate | For non-gallery groups, calculate `allocated width − measured required width` for the selected state. Fail when excess exceeds both 12 logical pixels and 15% of required width. Report trailing page slack separately. |
| Internal-gap gate | Detect unexplained gaps exceeding 12 logical pixels between occupied command clusters within a row. Exclude intentional dropdown areas and measured caption requirements. |
| Empty-group gate | Zero-content groups must consume 0 pixels and contribute no caption, separator, button or overflow entry. Test no extensions, one extension, removal and context-limited extensions. |
| Reachability | Open every collapsed group and overflow popup; verify expected command IDs and actual dispatch. A visible chevron is not sufficient evidence that a missing command remains reachable. |
| Resize reversibility | Sweep widths down and up, open/close popups, switch context and repeat. Final state at the same width must be identical. |
| Keyboard mapping | Check uniqueness and prefix conflicts, plus stability across widths, popup relocation, extension changes and repeated visits. Include classic menu shown/hidden. |
| Semantic command checks | Verify representative document effects and undo behavior, not merely `queryDispatch()` success. |
| Visual snapshots | Capture every persistent tab and contextual family at selected widths, light/dark and DPI scales. Use geometry assertions as the primary gate and screenshots for visual review. |

Use **1920, 1600, 1485, 1366, 1280, 1279, 1100, 1000 and 900 logical pixels**, plus a dense sweep around each detected collapse boundary. Test 100%, 125%, 150% and 200% display scaling.

Existing tests are useful but incomplete:

- `check-ribbon-scaling.py` explicitly focuses on the three home tabs.
- The scorecard’s scaling check at `ribbon_scorecard_scoring.py:86` treats a visible chevron alongside visible groups as failure; that does not match normal partial overflow.
- Its reachability check at line 98 accepts the mere presence of a chevron.
- Static translation-dependent parity results cannot be trusted when the source and compiled catalog do not match.

Fix those interpretations before using the scorecard as an acceptance gate.

**Risks and acceptance criteria**

| Risk | Required protection |
|---|---|
| Menu mnemonics conflict with ribbon tips | Explicit focus ownership; menu-visible/menu-hidden tests; no double dispatch or typed letters leaking into documents. |
| Vietnamese label changes invalidate width assumptions | Measure final packaged Vietnamese catalogs, including diacritics; keep font sizes constant. |
| Shared engine changes affect other UI modes | Gate notebookbar-specific behavior and smoke-test compact/grouped/classic modes. |
| Popup reparenting and context changes | Preserve ownership/restoration logic; test resize and document close while popups are open. |
| Banner breakpoint changes available width abruptly | Test both sides of 1280 and any approved replacement breakpoint. |
| Draw/PDF behavior diverges | Separate fixtures for Draw authoring and PDF viewing/signing; test handoff and return paths. |
| Document tabs change the active frame | Verify commands, menu visibility, backstage and key tips act on the selected document. |
| Native metrics differ | Use logical pixels and measured controls; verify on actual Windows/macOS builds. |

Release acceptance should require:

1. **Zero clipped or overlapping commands, captions, menus or banner content** across the matrix.
2. **Zero empty visible groups or empty overflow entries.**
3. Every remaining internal width excess passes the stated threshold or has a documented, measured exception.
4. At 1485 and 1366 pixels, primary home controls remain directly usable: Writer font/paragraph controls; Sheets font/alignment/number controls; Slides new-slide/font/paragraph controls.
5. At 1100 pixels, secondary groups may collapse, but font/size fields remain visible and every collapsed command requires at most one popup-opening step before activation.
6. Every enabled command in the approved inventory remains reachable; representative commands produce the correct effect and undo.
7. Group order and keyboard mapping are identical after resize/context/popup round trips.
8. No width-dependent ribbon-height change; initial GTK3 target remains at or below the current 164-pixel upper-band envelope for the three principal editors, excluding any explicitly retained auxiliary toolbar.
9. All new labels, tooltips, accessible names and popup captions are Vietnamese; no prohibited product names appear in user-visible strings.
10. A task study with representative Vietnamese office workers shows at least 90% unaided completion of the agreed core tasks and a measurable reduction in wrong-tab selections. Treat this as usability evidence alongside geometry tests.

**4. Open decisions for the owner**

1. **Banner priority:** retain the current 360/160-pixel breakpoint policy, or permit the compact banner before core editing groups collapse? I recommend the latter while keeping the banner visible. This changes the existing banner policy.
2. **Terminology corrections:** approve “Chỉnh sửa”, “Chú thích đối tượng”, “Phân tích giả định”, and “Nhóm và tổng phụ” where the current grouping or wording is misleading? Existing owner guidance preserves HST’s naming, so these should be deliberate changes.
3. **PDF presentation:** retain a compact viewer/signing toolbar and use the ribbon after “Chỉnh sửa trong HST Draw”, or commission a separate tabbed PDF-viewer design? I recommend retaining the compact viewer.
4. **HST shortcuts on home tabs:** should administrative-document creation remain prominent only in Writer, or remain visibly promoted in Sheets and Slides too? Keep all existing entry points until that prominence decision is made.