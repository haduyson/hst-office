# C15: Slides animation gallery (Codex brief)

Owner: S6 (ribbon engine). Writer: Codex, sandboxed, with no build and no GUI. S6 builds and verifies
the result in a lock slot. Repository: branch `s6/ribbon-engine` (worktree `/home/wt-s6-engine`).
Deliver new patch files under `patches/libreoffice/` plus the tests below. Never edit committed
patches or `series`. Report the series lines for S0.

## Goal

Office's Animations tab gallery in HST Slides. One row of animation effects (entrance, emphasis,
exit) is shown in the ribbon. Clicking one, or pressing Enter on it, applies the effect to the
selected shapes. This mirrors the transitions gallery, which is already built and verified.

## Mirror exactly (read these first)

- `patches/libreoffice/hst-slides-transition-gallery.patch` is the template for every file and every
  wiring step.
- `patches/libreoffice/hst-slides-transition-gallery-strings.patch` is the template for the Vietnamese
  strings. It places entries next to related strings, not at the end of a file.
- `tests/unit/test_slides_transition_gallery.py` and `tests/runtime/check-slides-transition-gallery.py`
  are the test templates.
- Upstream API: `sd/inc/CustomAnimationPreset.hxx`
  - `CustomAnimationPresets::getCustomAnimationPresets()`
  - `getEffectDescriptor(id)`
  - the category lists
- Upstream API: `sd/source/ui/animations/CustomAnimationPane.cxx`
  - `onAdd()` shows how an effect is appended for each target: `mpMainSequence->append(pDescriptor, rTarget, fDuration)`, the text-group rule, and `WITH_PREVIOUS` for the second and later targets.
  - `addUndo()` shows the undo action: `UndoAnimation(doc, page)`, added before the change.

## Naming (exact)

| Thing | Name |
|---|---|
| Patch | `hst-slides-animation-gallery.patch`, plus `hst-slides-animation-gallery-strings.patch` |
| Slot | `SID_HST_APPLY_ANIMATION (SID_SD_START+459)` in `sd/inc/app.hrc`, after `SID_HST_APPLY_TRANSITION` |
| sdi | `SfxStringItem HstApplyAnimation SID_HST_APPLY_ANIMATION (SfxStringItem Effect SID_HST_APPLY_ANIMATION)` in `sd/sdi/sdraw.sdi`; `ExecMethod = FuTemporary; StateMethod = GetMenuState` in `drviewsh.sdi` only (normal view; the slide sorter has no shape selection) |
| Command | `.uno:HstApplyAnimation?Effect:string=<preset id>`, e.g. `ooo-entrance-appear` |
| Helpers | `sd/source/ui/inc/HstAnimationApply.hxx`, `sd/source/ui/animations/HstAnimationApply.cxx`, `namespace sd::hst`: `CurrentAnimation`, `ApplyAnimation`, `ExecuteApplyAnimation`, `GetApplyAnimationState` |
| Control | `sd/source/ui/controller/HstAnimationGallery.cxx`, implementation `com.sun.star.comp.sd.HstAnimationGalleryControl`, constructor `com_sun_star_comp_sd_HstAnimationGalleryControl_get_implementation` |
| .ui | `sd/uiconfig/simpress/ui/hstanimationgallery.ui`, root `AnimationGalleryBox`, view `animations`, buttons `prev`, `next`, `more`, msgctxt prefix `hstanimationgallery|` |
| Controller.xcu node | `HstAnimationGallery`, command `.uno:HstApplyAnimation`, module `com.sun.star.presentation.PresentationDocument` |
| Label (DrawImpressCommands.xcu) | `Animation Styles`, tooltip `Applies an animation to the selected objects` |
| Vietnamese | Label "Hiệu ứng hoạt hình"; view "Hiệu ứng hoạt hình"; prev "Các hiệu ứng trước"; next "Các hiệu ứng tiếp theo"; more "Tất cả hiệu ứng và tùy chọn" / atk "Tất cả hiệu ứng"; tooltip "Áp dụng hiệu ứng hoạt hình cho các đối tượng đã chọn" |

## Presets (fixed list, in this order, as Office's gallery)

- "None" (id `None`): removes the effects of the selected shapes from the main sequence.
- Entrance:
  - `ooo-entrance-appear`, `ooo-entrance-fade-in`, `ooo-entrance-fly-in`, `ooo-entrance-float`
    (if missing, use `ooo-entrance-ascend`), `ooo-entrance-split`, `ooo-entrance-wipe`
  - `ooo-entrance-wheel` (if missing, `ooo-entrance-spoke-wheel`), `ooo-entrance-random-bars`
  - `ooo-entrance-zoom` (if missing, `ooo-entrance-grow-and-turn`), `ooo-entrance-bounce` (if missing, `ooo-entrance-boomerang`)
- Emphasis: `ooo-emphasis-spin`, `ooo-emphasis-grow-and-shrink`, `ooo-emphasis-transparency`, `ooo-emphasis-blink`.
- Exit: `ooo-exit-disappear`, `ooo-exit-fade-out`, `ooo-exit-fly-out`, `ooo-exit-split`, `ooo-exit-zoom`.
- Rules for the list:
  - Resolve every id with `getEffectDescriptor`, and drop ids that do not exist, as the transitions gallery drops sets without a label.
  - Labels come from `CustomAnimationPreset::getLabel()`, which is already translated.
  - Icons: `sd/res/` has no per-effect icons. Use one per class from the command icons:
    - `cmd/lc_animationeffects.png` for entrance;
    - `cmd/lc_effectfontwork.png`, or the same icon, for emphasis;
    - `cmd/lc_animationeffects.png` for exit.
  - The Unit test checks that each named icon exists in `icon-themes/colibre/links.txt` or as a file under `icon-themes/colibre/`.

## Behaviour

- **Apply.** Applying needs a normal view with shapes selected (`DrawViewShell`, `GetView()->GetMarkedObjectList()`).
  - Disable the command when nothing is selected or the document is read-only.
  - The target is each selected shape, in mark order.
  - The effect is appended to the page's main sequence (`SdPage::getMainSequence()`) with the descriptor's own duration.
  - Apply the `onAdd()` rules: text group, and `WITH_PREVIOUS` for the second and later targets.
- **Replacement.** As in Office's gallery, which replaces rather than adds, first remove the existing main-sequence effects of those shapes. Then append.
- **Undo.** One undo action covers everything: add `UndoAnimation(doc, page)` before the change, as `addUndo()` does. The document is modified afterwards.
- **"None".** Removes the effects and nothing else, again with one undo action.
- **State.** `SfxStringItem` with the preset id of the first main-sequence effect of the first selected shape:
  - `None` when that shape has no effect;
  - empty when the selected shapes differ.
- **Gallery.** Identical to the transitions gallery: paging, selection follows state, Enter or click applies, and `▾` opens the deck through `.uno:SidebarDeck.SdCustomAnimationDeck`.
- **Rollback.** The `SlidesEffectGalleries` switch hides the item, as for transitions.
- **Accessibility.** Every control has an accessible name. Each item's accessible name and tooltip is the effect label followed by its class in brackets, e.g. "Xuất hiện (Vào)". The class names are new translatable strings in `sd/inc/strings.hrc`:
  - `STR_HST_ANIM_ENTRANCE` "Entrance" ("Vào");
  - `STR_HST_ANIM_EMPHASIS` "Emphasis" ("Nhấn mạnh");
  - `STR_HST_ANIM_EXIT` "Exit" ("Thoát").
- **Code quality.** No `TODO`. Every UNO call that can throw is caught at the boundary, as in `HstTransitionApply.cxx`.

## Tests to add

1. `tests/unit/test_slides_animation_gallery.py` covers the same nine checks as `test_slides_transition_gallery.py`, adapted. It also checks:
   - the preset list in the .cxx equals the list above;
   - every icon named in the .cxx and .ui exists in the colibre theme.
2. `tests/runtime/check-slides-animation-gallery.py` uses a slide with two rectangles and one text box.
   - Check, through the dispatcher:
     1. applying `ooo-entrance-fly-in` to one selected rectangle gives one main-sequence effect with that preset id;
     2. it is one undo action, and undo removes it;
     3. applying `ooo-exit-fade-out` to the same shape replaces the effect, so there is still one effect;
     4. with both rectangles selected, two effects are added, the second `WITH_PREVIOUS`;
     5. `None` removes them;
     6. with nothing selected the command is disabled;
     7. state reports the id.
   - Optional on-screen part: the same pattern as the transitions check.

## Done means

- The patches apply at fuzz 0 after `hst-slides-transition-gallery-strings.patch`, on a tree that has every S6 patch applied.
- `python3 -m unittest` passes for both new unit tests and the existing `test_slides_transition_gallery.py`.
- The report lists the files, the series lines in order, and any preset ids that were dropped or replaced.
- S6 then builds in a slot. Done means the runtime check passes and a screenshot shows the gallery on the Animation tab, once S5 places the item there.

## Lessons from the transitions gallery (follow them)

- Paging: the page size follows the gallery window's own width (`Resize()` override), not the icon
  view's allocation. Count 130 px per item (item-width 96 plus GTK padding, margins and label), or
  items wrap into a hidden second row. Do not set `columns`: it inflates the natural width and the
  whole group folds.
- Apply on `connect_selection_changed`, as the Styles gallery does, with a guard flag while the
  page is being refilled. Keep `connect_item_activated` for Enter and double click. GTK does not
  honour `activate-on-single-click` here.
- Include `<vcl/weld/Builder.hxx>`. svtools' toolbox controller only forward-declares it.
- Runtime check: walk AT-SPI only below the ribbon's "page tab list". The whole Slides tree is too
  large to walk.
- Incremental test builds do not update `services.rdb` for a new `sd.component` entry. S6 handles
  that on the private copy.
