# Ribbon screenshots for system.hasontech.vn: new set (Home tab)

**Status: done.** 24 genuine captures (the 19 requested + 5 extra 2x compact) and NOTES.md are in
`/home/system.hasontech.vn/plans/reports/ribbon-shots-new/`. Nothing was written to that repo's assets and nothing was committed.
Peer `system-hasontech-vn-96` has been notified.

- **Build:** CI run 43164714228 (main 24696ac, the 1.0.1 package, sha256 OK). It was extracted to scratch and deleted afterwards. The ribbon is identical to the published 1.0.1;
  between them only the impressions patch (`HstRibbonBanner.{hxx,cxx}`, no geometry) and the backstage patch differ.
- **Method:**
  - Repo helpers `tests/runtime/ribbon_banner_run.py` and `hst_gui.py`, run under dbus-run-session (AT-SPI) on our own Xvfb :161 (since stopped).
  - Scratch capture script: `/tmp/claude-0/-home-office/9b7a3a59-b584-43cf-95a7-4b248497ec7a/scratchpad/ribbon-shots-102/tools/capture.py`, driven by `run-all.sh` in the same folder.
  - The crop is window width × (frame top to the document tab bar).
- **Environment:**
  - The real Times New Roman was added through `FONTCONFIG_FILE` for the session only. Without it Writer shows the missing-font look.
  - The update check and install ID were off, and the banner feed pointed at an invalid URL, so no production stats were touched.
- **Measurements (1x, all apps):**
  - Wide: slot 360×104 at (1112,52); drawing box 339×98 at (1122,55).
  - Compact: slot 160×104 at (927,52); drawing box 150×98 at (932,55).
  - The slot comes from AT-SPI, the drawing box from the `HstBannerGeometry` fit rule. Both were verified pixel-exact (mean diff 0.7–0.8, vs ≥6.5 at 1 px shifts).
- **Changes vs 1.0.0:**
  - The ribbon is 5 px lower (Writer/Sheets 173, Slides 212).
  - The banner moved up 4 px, and the compact y is now uniform at 52.
  - The threshold is still 1280 px (`MIN_WINDOW_WIDTH`, outer width).
- **Cleanup:**
  - The .deb and the extracted tree were deleted. No Xvfb or soffice processes of ours are left.
  - Disk is at 13 GB free. The 15 GB target was not reached: this task only freed its own files.

## Unresolved questions
- The old 1.0.0 shots had an empty banner slot; the new ones show the bundled banner (the brief allowed either). If an empty slot is wanted, the build would have to be changed, not the images.
