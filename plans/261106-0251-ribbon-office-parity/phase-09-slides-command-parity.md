# Phase 09: Slides command parity with PowerPoint

**Effort:** 8–10 days, plus 5–8 days if the Transitions and Animations galleries are built in the ribbon · **Stream:** B · **Depends on:** 01

## Context
- The list is in `gap-inventory.md` § Slides.
- Transitions and Animations are single buttons today that open the sidebar
  (`SlideChangeWindow`, `CustomAnimation`; `docs/BACKLOG.md:110` says so).
- PowerPoint has in-ribbon effect galleries. LibreOffice has no gallery control for them. Two options:
  - **(a)** Ribbon buttons for the common effects. Commands with arguments such as
    `.uno:SlideTransition?…` are UNVERIFIED; the slide transition sidebar uses internal panels,
    not dispatches.
  - **(b)** A new gallery control in `sd`, reusing the HST gallery pattern from phase 06.
  - Option (b) is multi-week. This plan includes (a) where commands exist and marks the rest as
    "elsewhere: sidebar". Open question Q9 asks whether to build (b).

## Files (new patch `hst-ribbon-parity-impress.patch`)
- Edit `sd/uiconfig/simpress/ui/notebookbar.ui`, `translations/source/vi/sd/messages.po`, and
  `DrawImpressCommands.xcu` labels.
- New contextual tab **Phát lại** (Playback, UNVERIFIED) on `Context::Media`. It reuses
  `AVMediaToolBox`/`AVMediaPlayer`; trimming and fades are infeasible.
- New **Trợ giúp** tab. Slide Show: Record Slide Show maps to `RehearseTimings`; presenter view
  maps to the presentation settings dialog.
- Shared stream B files as in phase 08.

## Validation
- Same as phase 07, with Slides. `check-ribbon-home-fit.py`: Paragraph visible at 1366 px.
- The Slides close-time abort (`SlideSorterController::GetPageSelector`, INTEGRATION.md) is not
  touched here. If it blocks tests, use the hardened runner workaround that exists today.

## Rollback
- Remove `hst-ribbon-parity-impress.patch` and regenerate.
