# Start Center: separately clickable solution buttons (beta.3)

Commit a5aafc3 pushed to main.

## Changes
- `patches/libreoffice/hst-start-center-banner.patch` (regenerated against pristine, applies; `apply-patches.sh --check` all applied):
  - startcenter.ui: gdDonation = artwork image + 3x2 grid of GtkButton `btnSolution0..5` (can-focus, label = name -> accessible name). Removed donation title/text/right image/link widgets; sfx.suppr entry for the removed image dropped (a11y sanitizer fails on stale entries).
  - backingwindow.{cxx,hxx}: static table (name, tagline, url) mirroring solutions.json; one handler opens `url?utm_source=hst-office&utm_medium=start-center&utm_campaign=hst-office-1-0` (same format as welcome dialog `build_utm_url`); tooltip = tagline; `Resize()` hides the artwork below 1100 px window width, buttons stay.
  - The old single "Xem các giải pháp tại hasontech.vn" link is gone (replaced by the buttons).
- Banner pipeline (`scripts/brand/start_center_banner.py`, brand-spec.json, hst-banner.png + previews): chips removed from the image, only mark + headline; card shrinks to content; previews at half pixel size keeping aspect. Direct edit of the deterministic Pillow pipeline, no Codex needed.
- `tests/runtime/check-start-center-banner.py` (new): static (patch table == solutions.json, ui ids, strings in libs, installed donate1 == banner) + GUI en/vi (click each button, Tab+Space order, tooltip screenshot, narrow 800x620, widen back). `check-vi-intro.py` static line updated. `tests/brand` updated. `docs/BRAND.md` updated.

## Verification
- Incremental: `make sfx2` + `make -f Makefile.gbuild Library_merged` as hstbuild (needs CCACHE_DIR/HOME/HST_VERSION_* like build-linux.sh; plain `make sfx2` without CCACHE_DIR fails with ccache permission denied). Copied banner to instdir/program/shell/donate1.png (hardlinked).
- check-start-center-banner: all PASS en-US and vi (6 clicks each log the exact URL+UTM via fake xdg-open; Tab+Space reaches next 5 buttons; narrow: artwork hidden, 6 buttons clickable; widen: artwork back). Screenshots: tests/output/screenshots-banner/ (tooltip shows tagline).
- check-vi-intro PASS, check-no-libreoffice-ui PASS, `bash scripts/ci-quality.sh`: 25 commands, 0 failures; tests/unit and tests/brand OK.
- Xvfb :95 started and stopped by me; no leftover processes.

## Notes
- Default window (1485 px on 1600 screen) is above the 1100 px threshold; on small screens the artwork hides automatically.
- C++ table duplicates solutions.json (no runtime JSON read in sfx2); drift is caught by the runtime check.
- Not run: Windows/macOS (GTK3 Linux only). Another agent's modified files (BUILD_MATRIX, CI, build-linux, deb files) left unstaged.
- The Library_merged relink also picked up whatever the tabs agent had already compiled.

Unresolved: none.
