# Design notes: Office-style group collapse for the HST ribbon

Baseline read from `origin/main` 6199dee plus the patched tree in `upstream/libreoffice` (its three
`notebookbar.ui` files reverse-apply cleanly against the `origin/main` series at `--fuzz=0`, so they
equal series-applied sources). Line numbers below are in the patched tree.

## 1. What HST does today

| Piece | Behaviour | Source |
|---|---|---|
| Tab page | `sfxlo-PriorityHBox` holding one `sfxlo-PriorityMergedHBox` (the groups) and one `sfxlo-DropdownBox` (tab menu, Search, HST button) tagged `priority-1` | e.g. Writer `Home Tab` in `sw/uiconfig/swriter/ui/notebookbar.ui`; `priority-1` added by `patches/libreoffice/hst-ribbon-fold.patch` |
| Group | A plain `GtkGrid` (`gdHomeFont`, ...) with toolboxes in rows 0–1, caption `GtkLabel` in row 2, and a `GtkSeparator` in the last column | `gdHomeClipboard`, `gdHomeFont`, `gdHomeParagraph`, `gdHomeStyle` |
| Fold | `PriorityMergedHBox::Resize()` measures every group at full size and hides whole groups from the right end; a chevron `PushButton` (width request 25) moves the hidden groups into a `NotebookbarPopup` | `vcl/source/control/PriorityMergedHBox.cxx:46-107`, `:172-200` |
| Right block | `PriorityHBox::Resize()` hides `IPrioritable` children by priority. HST makes the block fold first and counts groups already folded by the merged box | `vcl/source/control/PriorityHBox.cxx:103-173` (HST lines 116-123) |
| Collapsed block | `DropdownBox::HideContent()` hides its children and shows one button; the click reparents the children into a `NotebookbarPopup` | `vcl/source/control/DropdownBox.cxx:53-115` |
| Element sizes | `NotebookbarToolBox` reads `toolbar-style` (`icons`, `both`, `both-horiz`) and `icon-size` (1/2/4 small, 3 large, 5 = 32 px) once, at build time | `sfx2/source/sidebar/SidebarToolBox.cxx:302-330` |
| Builder | Creates `sfxlo-PriorityHBox`, `-PriorityMergedHBox`, `-DropdownBox` itself; style classes `priority-N` and `context-X` are parsed, other classes only warn | `vcl/source/window/builder.cxx:1378-1392`, `:2989-2996` |
| Banner | `NotebookbarTabControl::HstLayoutBanner()` narrows the current page to `pageWidthBeside()` after allocation, in a posted user event | `sfx2/source/notebookbar/NotebookbarTabControl.cxx:211-260`, `HstBannerGeometry.hxx:41-64` |
| KeyTips | Walks visible `ToolBox` items and `PUSHBUTTON`/`MENUBUTTON` children of the page; a button click that opens a popup gets the popup's tips | `sfx2/source/notebookbar/HstRibbonKeyTips.cxx:219-291` |

Uncommitted beta.5 work: the `PriorityMergedHBox::Resize()` rewrite at lines 59-107 (an "HST Office"
comment, measured from the full width of each group) is in the build tree but in no patch on
`origin/main` 6199dee. It is the "ribbon overflow fix" that `docs/releases/v1.0.0-beta.5.md:32-34` holds a
section for. Phase 00 rebases on the beta.5 tag, so this plan starts from whatever beta.5 actually ships.

Two facts drive the design. First, a group can only be shown or hidden today; there is no
intermediate size. Second, the one primitive that turns a container into a button with a popup, the
`DropdownBox`, already exists. Office collapse is that primitive applied per group, plus intermediate
sizes.

## 2. Office scaling model

The model follows the Windows Ribbon Framework, the public description of Office's behaviour. See
`gap-inventory.md` § Sources for the research notes.

- Every group has an ordered set of size states. Large means big buttons with labels underneath.
  Medium means small icons with labels to the right. Small means icons only. Popup means the whole
  group becomes one button showing the group icon, the caption and a ▾, and the button opens the
  group at full size.
- Each tab declares an ordered scaling policy. It starts with the ideal size of every group, then
  lists steps of the form "group G goes to size S", applied in order as the window narrows.
- Office generally reduces from the right. Low-value groups reduce early. Core groups (Clipboard,
  Font, Paragraph) reduce late. A group goes straight to Popup only once its smaller states are used up.
- In-ribbon galleries, such as Styles, Shape Styles and Transitions, first lose columns. They then
  become a single "Kiểu"-style button that opens the gallery.
- Very narrow windows hide the ribbon entirely. HST does not need that, because its menu and tabs
  are still reachable.

## 3. HST size states

| State | Toolbox rendering (`NotebookbarToolBox`) | Notes |
|---|---|---|
| `L` (large) | As authored in the `.ui`: 32 px plus a label below (`icon-size 5`, `both`) for primary buttons, and 16 px plus a label (`both-horiz`) for secondary ones | The current authored layout becomes `L` |
| `M` (medium) | Large buttons become 16 px plus a label to the right. Buttons marked `hst-keep-large`, such as Paste, stay large | The two-row grid is kept, so the 164 px height budget does not move |
| `S` (small) | All labels are dropped (`icons`). Combo boxes (font name and size) may narrow to their declared minimum widths | Tooltips and accessible names stay; the beta.5 rule for Format Painter and Clear Formatting is the same thing |
| `G<n>` (gallery) | Only for groups holding a gallery: the gallery shows `n` columns | Example: Writer Styles `G5 → G3 → C` |
| `C` (collapsed) | Content is hidden and one `PushButton` the height of the page is shown: group glyph (32 px), caption, ▾ | The click opens `NotebookbarPopup` holding the content in state `L` |

Rows are not reflowed: HST keeps two rows of commands plus the caption. Moving to Office's three
small rows would change the ribbon height that `check-ribbon-tabs.py` and `check-ribbon-banner.py`
pin, so it is out of scope (see plan.md, Out of scope).

## 4. Mapping onto VCL: two new containers

```text
TabPage
└─ sfxlo-HstRibbonTab   (new, vcl; replaces PriorityHBox + PriorityMergedHBox on the 3 Tabbed notebookbars)
   ├─ sfxlo-HstRibbonGroup id=grpHomeClipboard   (new, vcl; replaces the bare GtkGrid as group root)
   │   ├─ GtkGrid gdHomeClipboard   (unchanged content, minus its GtkSeparator)
   │   └─ caption row: GtkLabel lbHomeClipboard + optional launcher GtkToolButton (phase 05)
   ├─ sfxlo-HstRibbonGroup id=grpHomeFont ...
   └─ sfxlo-DropdownBox  (right block, unchanged, still priority-1 = folds first)
```

- **`HstRibbonGroup`** derives from `VclVBox` and implements a new small interface,
  `vcl::IRibbonScalable`, with `States()`, `SetState()` and `GetState()`.
  - `SetState()` walks the group's descendants and calls
    `ToolBox::SetButtonType()`/`SetToolboxButtonSize()`. Each toolbox carries per-state hints from
    `.ui` style classes, which the builder already parses (`builder.cxx:2989`): `hst-m-both-horiz`,
    `hst-s-icons`, `hst-keep-large`, `hst-min-width-NN`. The builder change is three lines next to
    `priority-`: keep `hst-*` classes on the window instead of warning.
  - Galleries implement `IRibbonScalable` themselves (`StylesPreviewWindow`, phase 06).
  - `C` reuses the `DropdownBox` mechanics (`HideContent()`, a `PBClickHdl` reparenting into
    `NotebookbarPopup`, `PopupModeEnd` handing back). The group button is a `PushButton`, so KeyTips
    (`HstRibbonKeyTips.cxx:262-288`) and its popup tips work unchanged. Its accessible name is the
    caption and its role is "push button, has popup".
  - The group paints its own right-edge separator (phase 04), and the `GtkSeparator` objects are
    removed from the grids.
- **`HstRibbonTab`** derives from `VclHBox`. It owns the scaling ladder and lays out the groups and
  the right block.
  - **Ladder declaration.** Each group carries style classes `hst-step-<n>-<state>`, for example
    `hst-step-3-M`, `hst-step-7-C`. The tab sorts all steps by `n`, which gives the per-tab policy.
    Order is explicit, so it survives Glade/XML reordering. A group with no step classes gets a
    default ladder: right-to-left, each group `L → M → S → C`, interleaved one state at a time,
    which is the Ribbon Framework default.
  - **Step 0** is always "fold the right block" (`DropdownBox::HideContent()`), which keeps the
    owner decision in `hst-ribbon-fold.patch`.
  - **Final fallback.** When every step is applied and the tab still does not fit, collapsed groups
    move from the right end into one tab-level "»" popup, which is today's behaviour. Nothing ever
    becomes unreachable, even at 800 px.
- **Why the builder, not `sfx2` custom widgets.** `NotebookbarPopup`, `DropdownBox` and
  `IPrioritable` live in private `vcl/inc`, so the containers must be in `vcl/source/control/` and be
  created in `builder.cxx`, next to `sfxlo-PriorityHBox`. `GetCustomMakeWidget()`
  (`builder.cxx:1044`) cannot reach private vcl headers.

## 5. Extend `PriorityHBox` or write a new container? Write new ones

| Criterion | Extend `PriorityHBox`/`PriorityMergedHBox` | New `HstRibbonTab`/`HstRibbonGroup` (chosen) |
|---|---|---|
| Model fit | Binary show/hide of `IPrioritable` children; a group is a bare `GtkGrid`, not prioritable. Multi-state would need a second ladder bolted on | Native multi-state ladder; the group is a real object with state, separator, launcher and collapse button |
| Blast radius | Same classes serve `notebookbar_compact.ui`, `notebookbar_groupedbar_*`, `notebookbar_single.ui`, Draw and sidebar-like uses | Used only by the three Tabbed `notebookbar.ui` files that HST rewrites |
| Existing HST patches | Already two layers of HST edits (`hst-ribbon-fold.patch` plus the beta.5 rewrite) on an algorithm whose comments document fragility (chevron mistaken for a group) | Fold patches stay as they are and simply stop being exercised by the three Tabbed files |
| Upstream rebase | Conflicts in hot upstream files on every LibreOffice bump | New files plus small, additive hunks in `builder.cxx`, `toolbox.hxx`, `SidebarToolBox.cxx` |
| Testability | Logic tied to windows | Ladder selection is pure arithmetic, so it goes in a header-only `HstRibbonScaling.hxx` with no LibreOffice types, unit-tested the same way as `HstBannerGeometry.hxx` (`tests/unit/test_ribbon_banner_geometry.py`) |

## 6. Algorithm

```text
on Resize / DataChanged / context change / icon-theme change:
  avail = own width (already the page width beside the banner, see §7)
  for each group g, state s in g.states: w[g][s] = cached requisition (measure on miss)
  steps = [fold right block] + sorted(hst-step classes or default ladder)
  k = smallest k such that width(apply steps[0..k)) <= avail      # width() is pure arithmetic over w[][]
  if no k: apply all, then move collapsed groups from the right into "»" until it fits
  apply the resulting state of every group (only the groups whose state changed)
```

- **Measurement.** On a cache miss, a group is put into the state with paint locked
  (`SetUpdateMode(false)`) and asked for `get_preferred_size()`, then restored. The cache key is
  group × state × (DPI, UI font, icon theme, visible-item mask). The visible-item mask covers
  contextual hiding such as the CTL/CJK buttons. `DataChangedEventType::SETTINGS`/`FONTS`/`DISPLAY`
  and a ToolBox item show/hide invalidate the cache.
- **Determinism.** `width(k)` must be non-increasing in `k`. The pure helper skips steps that do not
  shrink and asserts monotonicity in debug builds. The same width always gives the same states, so
  there is no oscillation between the two layout passes that the banner's deferred event causes.
- **Cost target.** With a warm cache a resize costs O(steps) arithmetic plus re-layout of changed
  groups only: under 2 ms per resize on the Linux reference machine (phase 12 measures it). A cold
  cache costs at most about 4 states × 10 groups measurements per tab, done lazily for the visible tab only.
- **Popups.** Opening `C` reparents the content and sets state `L`. Closing hands it back and
  re-applies the ladder state. Only one popup is open at a time, as in Office.
- **LibreOfficeKit.** When `comphelper::LibreOfficeKit::isActive()` is true, both containers behave
  like a plain `VclHBox`, as `PriorityHBox` does today (`PriorityHBox.cxx:108`).

## 7. How the banner takes part in width allocation

- The banner keeps its slot exactly. At window width ≥ 1280 logical px and page height ≥ 60,
  `HstLayoutBanner()` places the 360×107 slot and narrows the page to
  `pageWidthBeside = slot.x − 8 − page.x` (`HstBannerGeometry.hxx:61-64`). `HstRibbonTab` simply
  receives that width. The ladder never resizes the banner, and the banner never resizes the
  ribbon height.
- **Effective group width** (Writer and Sheets, 100 %, measured slot positions from
  `docs/design/ribbon-look/INTEGRATION.md`):

  | Window | Banner | Width for groups (incl. right block) | Word window with the same group width |
  |---|---|---|---|
  | 1920 | shown | about 1530 px | about 1550 |
  | 1485 | shown | 1095 px (measured) | about 1115 |
  | 1366 | shown | 976 px (measured: slot x = 993) | about 1000 |
  | 1280 | shown | about 890 px | about 910 |
  | 1279 | hidden | about 1260 px | about 1280 |
  | 1024 | hidden | about 1005 px | about 1024 |

  So at 1366 px, HST Home must look like Word Home at about 1000 px, and the ladder is designed
  against that, not against Word at 1366. The jump at 1279/1280 is real: the ribbon gets wider when
  the banner hides. The ladder is deterministic per width, so it just picks fewer steps.
- **Option not taken by default** (open question Q3): let the banner yield as one more ladder step
  before a core group (Clipboard, Font, Paragraph, Sheets' Number) would collapse to `C`. That
  breaks "MUST keep the banner slot" at some widths between 1280 and 1366, so it needs the owner.
- The ladder runs only on the page that is shown, and the banner's deferred re-layout
  (`HstDeferredLayoutHdl`) triggers one more `Resize`. Because of determinism this is idempotent.

## 8. Starting ladders for the Home tabs (to tune in phase 03 against Word at the widths above)

| App | Ideal (all `L`) | Then, in order |
|---|---|---|
| Writer Home | Clipboard, Font, Paragraph, Styles G6, Editing, HST group | right block fold → HST group `C` → Styles `G4` → Editing `S` → Styles `C` (button "Kiểu") → Paragraph `M` → Font `M` → Editing `C` → Paragraph `S` → Font `S` → Clipboard `M` → Paragraph `C` → Font `C` → Clipboard `C` |
| Sheets Home | Clipboard, Font, Alignment, Number, Styles, Cells, Editing | fold → Editing `S` → Cells `S` → Styles `S` → Editing `C` → Cells `C` → Styles `C` → Alignment `M` → Number `M` → Font `M` → Alignment `S` → Number `S` → Font `S` → Clipboard `C` → Alignment `C` → Number `C` → Font `C` |
| Slides Home | Clipboard, Slides, Font, Paragraph, Drawing, Editing | fold → Editing `S` → Drawing `S` (Quick Styles gallery G3) → Editing `C` → Slides `M` → Drawing `C` → Paragraph `M` → Font `M` → Slides `C` → Paragraph `S` → Font `S` → Clipboard `C` → Paragraph `C` → Font `C` |

`check-ribbon-home-fit.py` already requires Sheets' Number and Slides' Paragraph to be visible at
1366 px. These ladders keep that: both are at `M` or better at 976 px. The exact step widths are
measured in phase 03, and the harness writes a per-width "ladder report".

## 9. Failure modes and their mitigations

| Failure | Mitigation |
|---|---|
| Measurement flicker or a re-entrant `Resize` | Paint lock during measurement; a re-entrancy guard like `m_bHstLayout` in the banner code; cache |
| Ladder oscillates between two widths | Pure monotone selection, unit-tested with synthetic widths; the debug assert |
| Focus or KeyTips lost when a group collapses while focused | Before collapsing, move focus to the group button. KeyTips are rebuilt on each Alt press, so they see the current state |
| Popup content stays reparented after the tab switches or the document closes | Close the popup on `TabpageDeactivate` and in `dispose()`, as `DropdownBox::dispose()` does |
| Contextual tabs (`hst-ribbon-contextual.patch`) switch pages during a resize | Each page owns its own `HstRibbonTab` and cache; a context change invalidates only the visible page |
| Locale change or a long Vietnamese label makes `L` wider than authored | Widths are measured at runtime, never hard-coded; the harness checks 1024–1920 in `vi` and `en-US` |
| HiDPI rounding (Windows 125/150 %) | Widths in device pixels, from VCL; the pure helper takes integers only; tests at scale 1, 1.25 (Windows), 2 |
