Reviewed `origin/s6/ribbon-engine` against `origin/main` using the supplied `c14-diff.patch` and surrounding source. Found **eight defects: two high, five medium, one low**. Patch target line numbers below refer to the named patch's hunks. The nested C++ findings describe behavior when those patches are applied; finding 2 explains why the current build path does not apply them.

1. **High — Hover preview silently deletes direct paragraph formatting. Confidence: high.**

   Location: [hst-style-hover-preview.patch:156](/home/wt-rev-s6/patches/libreoffice/hst-style-hover-preview.patch:156), target `svx/source/tbxctrls/StylesPreviewWindow.cxx:573`; restoration at patch line 192, target line 609. The subsequent style-name lookup patch leaves this behavior intact.

   Direct-format a paragraph's alignment, indentation, spacing or background, hover a gallery style for 300 ms, then leave. Assigning `ParaStyleName` calls `SwUnoCursorHelper::SetTextFormatColl`, which invokes `SwDoc::SetTextFormatColl` with its default `bReset=true`. This clears hard paragraph attributes, as documented in `sw/inc/doc.hxx:825–835` and implemented in `sw/source/core/doc/docfmt.cxx`. The preview remembers and restores only the style name, so the direct formatting is lost. Undo recording and modified-state updates are disabled during both operations, making the loss silent and without its own undo entry. The runtime test checks style names and history, but never creates or checks direct formatting. The preview must preserve the complete affected formatting state or use a non-destructive rendering mechanism.

2. **High — None of the fourteen new LibreOffice patches is registered for application. Confidence: high.**

   Location: [patches/libreoffice/series:173](/home/wt-rev-s6/patches/libreoffice/series:173). Examples of omitted changes are [hst-ribbon-switches.patch:16](/home/wt-rev-s6/patches/libreoffice/hst-ribbon-switches.patch:16), target `officecfg/files.mk:33`, and [hst-ribbon-collapse-ladder.patch:113](/home/wt-rev-s6/patches/libreoffice/hst-ribbon-collapse-ladder.patch:113), target `vcl/source/control/PriorityMergedHBox.cxx:79`.

   On a clean build, `scripts/apply-patches.sh:14–18` reads patch names exclusively from `series`; Linux, Windows and macOS build scripts call that applicator. All fourteen patch files added by this diff are absent from the list. Consequently the build silently omits the collapse engine, painting, compact-banner consumer, tab search, hover preview and their switches. Tests extracting code directly from patch files can pass while the product contains none of it. Register the patches in dependency order.

3. **Medium — Opening and closing overflow changes the ribbon's group order. Confidence: high.**

   Location: [hst-ribbon-ladder-order.patch:55](/home/wt-rev-s6/patches/libreoffice/hst-ribbon-ladder-order.patch:55), target `vcl/source/control/PriorityMergedHBox.cxx:108`; ordered ladder matching at patch line 111, target line 196.

   Narrow Writer Home until Clipboard folds, open the chevron, then close it. The new fold order removes Clipboard from the beginning of the row. `NotebookbarPopup::PopupModeEnd()` returns it using `SetParent()`, and `Window::ImplInsertWindow()` appends ordinary children rather than restoring their positions. The order becomes Font, Paragraph, Styles, Clipboard. Widening the window displays that changed order, and the next ladder lookup no longer matches the authored sequence, reverting to the default ladder. Previously folding a suffix avoided this problem. Preserve the original positions across the popup round-trip.

4. **Medium — Collapsed toolboxes keep their large images. Confidence: high.**

   Location: [hst-ribbon-collapse-ladder.patch:302](/home/wt-rev-s6/patches/libreoffice/hst-ribbon-collapse-ladder.patch:302), target `vcl/source/control/HstRibbonLadder.cxx:53–54`.

   When a non-Paste toolbox authored with large icons enters Medium or Small, the code changes `ToolBoxButtonSize` but never replaces its item images. `ToolBox::SetToolboxButtonSize()` only changes the enum and layout flags; measurement uses `item.maImage.GetSizePixel()` and painting draws that same bitmap. `SidebarToolBox::ChangedIconHandler()` reloads the appropriate image sizes, but a ladder transition does not invoke it. Thus the icons remain large, measured compact widths are too wide, and groups can fold despite space for the intended small-icon layout. The follow-up `queue_resize()` patch does not reload images either.

5. **Medium — Revised banner manifests reuse an authenticated generation timestamp. Confidence: high.**

   Location: [banners-online.example.json:3](/home/wt-rev-s6/assets/banners/banners-online.example.json:3), [banners.json:3](/home/wt-rev-s6/data/hst/banners.json:3), and [render-banners.py:26](/home/wt-rev-s6/scripts/brand/render-banners.py:26).

   Publish the revised online example to a client that cached the previous signed example. Both have `generatedAt: 2026-11-05T00:01:00Z`, but this diff changes image hashes and adds compact artwork. The schema remains version 1, so the old cache metadata remains valid. `banner_store.check_generation()` rejects equal timestamps with different bytes before publication; subsequent refreshes repeat the rejection. Existing clients retain old cached content or bundled fallback and never receive this live-feed generation. Advance the renderer's timestamp and regenerate both manifests; include an upgrade test using the previous manifest bytes.

6. **Medium — The search control is omitted from the accessibility tree. Confidence: high.**

   Location: [hst-ribbon-tab-search.patch:77](/home/wt-rev-s6/patches/libreoffice/hst-ribbon-tab-search.patch:77), target `sfx2/source/notebookbar/NotebookbarTabControl.cxx:81`; child creation at patch line 234, target line 372.

   A screen reader traversing the tab row cannot discover the new search control. It is a direct child of the tab control with role `PUSH_BUTTON`, but `VCLXAccessibleTabControl::getAccessibleChildCount()` and `getAccessibleChild()` expose only tab pages and the special banner child with role `HYPER_LINK` (`vcl/source/accessibility/vclxaccessibletabcontrol.cxx:309–344`). Setting a role and name does not add it to that enumeration. Expose the search child through the parent's accessibility implementation and provide an accessible activation action.

7. **Medium — The width-cache hash overflows a signed integer during ordinary layout. Confidence: high.**

   Location: [hst-ribbon-collapse-ladder.patch:347](/home/wt-rev-s6/patches/libreoffice/hst-ribbon-collapse-ladder.patch:347), target `vcl/source/control/HstRibbonLadder.cxx:98–100`.

   `GroupContentKey()` accumulates visibility bits with `sal_Int32 nKey = nKey * 31 + bit`. A visible toolbox with seven visible items already contributes eight ones: the value reaches `917087137` after seven contributions, then attempts `28429701248`, exceeding signed 32-bit range. Ordinary populated ribbon groups therefore execute signed-overflow undefined behavior when their widths are measured. No crash is claimed from this read-only review; the arithmetic itself is demonstrably out of range and can fail under overflow sanitization. Use unsigned arithmetic for the intentional wrapping hash.

8. **Low — The scaling runtime test passes when it measures no ribbon at all. Confidence: high.**

   Location: [check-ribbon-scaling.py:124](/home/wt-rev-s6/tests/runtime/check-ribbon-scaling.py:124), particularly the assertions at lines 129–134.

   If accessibility traversal/filtering yields no toolbars, groups, chevron, banner or document-tab height, all comparison lists remain empty. The first-fold check is skipped and the remaining four checks report PASS, including constant ribbon height with zero height observations. An in-memory invocation of the unchanged `sweep()` function with eight empty scan results reproduced four passes and zero failures. Require successful discovery and valid measurements before evaluating the layout invariants.

Validation was source-based, supplemented by the in-memory scaling probe and `python3 -m unittest discover -s tests/unit -p 'test_banner*.py'`. That suite reported 103 tests with one setup error because the sandbox denied the local socket bind required by `test_banner_deadline`; it was not a clean pass. No builds or GUI runtime checks were run. Git status was unavailable because this sandbox denied Git access to `/dev/null`, so the supplied diff was the comparison authority. The test invocation inadvertently created 43 bytecode files; their creation times were verified and those files plus their four new cache directories were removed. No source changes were made.
