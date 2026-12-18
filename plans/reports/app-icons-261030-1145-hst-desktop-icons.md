# HST Office desktop app icons: report

Date 2026-10-30. Commit `15f2d52` on `main` (pushed).

## Outcome
- The owner chose Concept 1 "Tile", unchanged: a rounded square in the module colour, a big white glyph, and a white simplified HST mark at top-right. The main icon is a brand-blue tile with the full HST mark. Math keeps the radical.
- Designed with Codex CLI 0.165.0, `gpt-6-astra`, `codex exec`, in 3 rounds. Concept 1 was final after round 2. Concept sheets are in `work/icon-concepts/concept-{1,2,3}.png` (gitignored).

## Masters: `branding/icons/app/`
- `hst-{office,writer,sheets,slides,draw,math,base}.svg` are the design sources and `.png` are the 1024 RGBA renders.
- `README.md` records provenance, palette and how to regenerate. `provenance/brief-round{1,2}.md` and `preview-sheet.png` are kept alongside.
- `scripts/brand/render-app-icon-masters.py [--check]` renders SVG to PNG with rsvg-convert. The generator reads only the PNGs, so CI `--check` stays Pillow-only and deterministic.

## Generated outputs (`scripts/generate-brand-assets.py`, spec `appIcons` in `assets/brand/brand-spec.json`)
| Path | Consumer |
|---|---|
| `assets/brand/icons/hst-<name>-{16,24,32,48,64,128,256,512,1024}.png`, `hst-<name>.svg` | Linux hicolor via `hst-packaging-sysui.patch` (`HST_ICON_DIR`); macOS `scripts/macos/stage-macos-icons.py` (app + document iconsets, now with a real 1024) |
| `branding/windows/app-icons/{soffice,writer_app,calc_app,impress_app,draw_app,math_app,base_app}.ico` (16,20,24,32,40,48,64,128,256) | `scripts/brand/apply-icon-overrides.py` → `sysui/desktop/icons/*.ico` |
| `branding/icon-themes/mainapp-{16,24,32,48}.{png,svg}` (new main tile) | `apply-icon-overrides.py` → `icon-themes/*/res/mainapp_*` |
| `branding/windows/hst-office.ico` | as before |
| `branding/macos/hst-office.icns` (16–1024) | dmg volume icon (`scripts/macos/dmg-settings.py`) |
| `branding/macos/hst-{writer,sheets,slides,draw,math,base}.icns` | per-module, not wired yet (single app bundle) |

Sizes up to 64 px are cut to `smallCropBox` [84,84,940,940], so the tile fills about 95% of the icon instead of the 80% on the macOS grid.

## Linux .deb
In the `create_tree.sh` hunk of `hst-packaging-sysui.patch`:
- draw/base/math now map to `hst-draw/base/math`; before, they all used the main icon.
- Each launcher also gets `hicolor/scalable/apps/<prefix>-<app>.svg`.

Verified on a pristine copy of the 7 files (old patch reverse-applied, new patch applies with no fuzz, `sh -n` OK). A simulated install produced 81 files: 9 launchers × (8 PNG + SVG). `tests/runtime/check-deb-install.sh` expectations still hold.

## Verification
- `generate-brand-assets.py --check` passes (113 files), and both brand test files pass (17 + 10 tests, including 2 new tests).
- `check-branding.py` reports assets ok, and `check-doc-links` passes.
- `apply-icon-overrides.py` on a scratch copy of the upstream icons: 77 targets updated, 0 upstream left.
- `stage-macos-icons.py` on a scratch copy: 270 images replaced, preview checked.
- `ci-quality.sh`: 19 of 20 commands pass. The 1 failure is `apply-patches --check`, because `hst-about.patch` (not mine) does not apply to the local `upstream/libreoffice` tree. That is the build agent's local tree state.

## Coordination notes
- **Build agent / local tree:** `upstream/libreoffice` still has the old sysui patch applied, so `apply-patches.sh` will report "does not apply: hst-packaging-sysui.patch". Fix: `git show de97843:patches/libreoffice/hst-packaging-sysui.patch | patch -d upstream/libreoffice -p1 -R`, then rerun `scripts/apply-patches.sh`. CI starts from a fresh tree and is unaffected.
- **macOS agent:** no change is needed for the app icon. Optionally, in `stage-macos-icons.py` `DOCUMENT_FAMILY`, map drawing→`hst-draw`, formula→`hst-math`, database→`hst-base` (they now exist).
- **Installer agent:** no change is needed. Its outputs are regenerated in place.

## Unresolved questions
- The new icons have not been checked on real Windows, macOS or a Linux desktop. The `.ico`/`.icns` files are written by Pillow, as before.
- Should the per-module `.icns` be wired into anything on macOS, or dropped?
- The `hst-about.patch` mismatch in the local upstream tree is pre-existing and needs its owner.
