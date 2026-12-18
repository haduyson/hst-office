# Signed-PDF thumbnails in Recent documents: dark signature line

Branch `fix/pdf-signed-thumbnail` (45750f1, based on origin/s0/integration 625dc19). Worktree: `/home/wt-pdf-thumb`.

## Root cause

HST PDF never draws a Recent-documents thumbnail. Only HST Draw does, and an old Draw import drew the stamp solid. HST PDF then kept that dark Draw thumbnail on every later open.

1. Only sfx2 makes thumbnails. `SfxPickListImpl::AddDocumentToPickList` (sfx2/source/appl/sfxpicklist.cxx) renders one when an `SfxObjectShell` opens or saves. For a PDF that shell is the HST Draw import.
2. HST PDF is a PDFium viewer and has no `SfxObjectShell`. Its `PdfViewerWindow::loadDocument` (xmlsecurity/source/hstpdf/pdfviewerwindow.cxx) calls `SvtHistoryOptions::AppendItem(..., std::nullopt, ...)`. In unotools/source/config/historyoptions.cxx, `nullopt` keeps the thumbnail an entry already has (line 210) and gives a new entry an empty one (line 287).
3. A Draw import without `hst-pdfimport-text-opacity-order.patch` (series line 179, added 2026-11-07) drops the text's `/ca 0.1` (ExtGState `/gs1` on page 1 of the sample). The diagonal line `thachtn - 30/10/2026 07:21:12 ...` comes in opaque, so Draw's thumbnail shows it dark.
4. The result is that once a file has been opened in Draw (Edit in HST Draw, the PDF option set to Draw, or a build from before HST PDF), its dark thumbnail stays for good. HST PDF itself shows the line faint.

## Hypotheses tested

| Hypothesis | Result | Evidence |
|---|---|---|
| H1: the thumbnail comes from the Draw import, which loses `/ca` | Confirmed as the source of the dark image | On the current shared build (no line 179), opening in Draw stores a dark thumbnail. The page export from the same Draw document is just as dark (`draw` metric 109.9, 61% solid). |
| H2: Draw's thumbnail rendering (DoDraw on a VirtualDevice with alpha) drops opacity even when the import keeps it | Eliminated | I set the watermark's CharTransparence to 90, which is what `loext:opacity` 10% maps to, saved as ODG and reopened it visibly. The thumbnail is faint (metric 230.7 against a reference of 229.0). |
| H3: HST PDF or pdfium draws the thumbnail without opacity | Eliminated, but it causes the persistence | HST PDF never draws one. On a fresh profile, opening in the viewer gives a picklist entry with an empty thumbnail. Opening viewer, then Draw, then viewer leaves the Draw thumbnail (same sha) after the second viewer open. |
| Is line 179 enough? | It fixes new Draw opens only | The s1 report (`plans/reports/fullstack-developer-261107-1130-s1-pdf.md`) measured the `draw` path on 7667 at 109.9 before line 179 and 236.4 after. It does not replace thumbnails that are already stored, because the viewer keeps them. |

## Timeline

- Before 2026-11-07, the Draw import drew `/ca` text opaque, so every Draw open stored a dark thumbnail.
- 2026-11-07: commits 45af523 and fc8678c (line 179) fixed the Draw import.
- 2026-11-08: the owner's Start Center still shows 3 dark thumbnails. HST PDF has kept the stored ones since then.

## Fix

New patch `patches/libreoffice/hst-pdf-viewer-recent-thumbnail.patch`, appended to the end of `series`. It touches only `xmlsecurity/source/hstpdf/pdfviewerwindow.cxx` and has 8 context lines.

- `recentDocumentThumbnail()` renders page 1 with `PdfViewerDocument::renderPage`, the same PDFium path the viewer uses for its pages, at 512 px on the long side like other documents. It stores the result as base64 PNG, and `loadDocument` passes it to `AppendItem`.
- A file that needed a password gets an empty thumbnail (the generic icon), as other encrypted documents do.
- When Common/History/RecentDocsThumbnail is off, or in headless mode, it passes `nullopt` and leaves the entry unchanged, like sfx2 does.

Regression guard: `tests/runtime/check-pdf-watermark.py` has a new `recent-thumbnail` path for page 1, through `pdf_watermark_paths.recent_thumbnail_png`. It opens the file in HST PDF, closes it, and measures the stored thumbnail.

Series line to append (already in the branch):
```
hst-pdf-viewer-recent-thumbnail.patch
```

## Verification

- Fresh apply: `fresh-apply2.sh /home/wt-pdf-thumb <scratchpad>/pdfthumb/fresh-fix` applies the whole series cleanly (`apply exit 0`, `--check` 0 pending). The resulting file is byte-identical to the edited one.
- `python3 -m unittest discover -s tests/unit`: OK (skipped=6).
- Runtime on Xvfb `:2611`, gtk3, with a private instdir copy plus the patched `libxmlsecurity.so`:
  - Opening viewer, then Draw, then viewer: the viewer stores a 116808-char thumbnail, the Draw open replaces it with the dark one, and the next viewer open replaces that with the faint one again.
  - `check-pdf-watermark.py --pdf 7667... --no-signing` passes the new `recent-thumbnail` path: mean 235.4 against reference 229.0, solid share 0.001.
  - Measured the same way, the old (Draw-made) thumbnail scores mean 58.8 with 94% solid.
  - The `viewer`, `draw` and `draw-pdf` failures in that run come from the shared tree being off series state (see Concerns), not from this patch.
- Images:
  - `/home/office/plans/reports/assets/pdf-thumb/thumbnail-before-after-reference.png`: before, after and the pdftoppm reference side by side.
  - `/home/office/plans/reports/assets/pdf-thumb/startcenter-before.png` and `/home/office/plans/reports/assets/pdf-thumb/startcenter-after.png`: the Start Center on Linux. "Before" looks like the owner's screenshot.
  - `/home/office/plans/reports/assets/pdf-thumb/thumbnail-before.png`, `/home/office/plans/reports/assets/pdf-thumb/thumbnail-after.png`, `/home/office/plans/reports/assets/pdf-thumb/reference-pdftoppm.png`
  - `/home/office/plans/reports/assets/pdf-thumb/draw-thumbnail-with-char-transparency.png`: the H2 elimination.

## Thumbnails already in user profiles

No migration is needed. The stored Thumbnail of an entry is replaced the next time the file is opened in HST PDF, which is the default for PDFs; opening it is enough, closing it is not needed. Entries the user never opens again keep the old dark image until they fall off the list.

A one-off migration could clear the Thumbnail of entries with Filter `draw_pdf_import`, which would show the generic icon until the next open. I did not do it, because it would also discard good thumbnails.

## Build slot

- I followed `docs/SHARED_BUILD_SLOTS.md` under flock with hstbuild, in three invocations: API first, then `xmlsecurity.build Library_merged`, then `sw/sc/sd`.
- After the patched build I restored the source. The restored file is byte-identical, and the restored `libxmlsecurity.so` sha (cebc3eb...) is the same as before my slot. Disk stayed at 21 GB free.
- xmlsecurity builds as its own `libxmlsecurity.so`, not inside libmergedlo. My first slot copied the wrong library, so I ran a second, complete slot.
- I stopped my Xvfb (`:2611`) and my soffice profiles. Nothing else was touched.

## Concerns

1. **The shared tree is not at series state.** I did not cause this.
   - At 14:06:58 another stream rewrote 123 source files and relinked at 14:09. Among them are `xmlsecurity/source/hstpdf/pdfviewer{window,signing}.{cxx,hxx}`, `include/vcl/filter/pdfdocument.hxx` and `sdext/.../drawtreevisiting.cxx`. They now differ from the s0 series. The sdext file already lacked line 179 at 13:14.
   - My slot guard refused to build at 14:10, and nothing was changed. So the verification build used the same 3 hunks applied to the tree's current, older `pdfviewerwindow.cxx`. Because that file has no `m_aPassword`, the build variant passes a local "asked for a password" flag instead.
   - The thumbnail logic is identical, and the committed patch is verified by fresh apply. It has not been compiled at exact series state; CI will be the first full compile.
2. I could not test the password-protected case at runtime (empty thumbnail): the sample has an owner password only.

## Unresolved questions

- What build does the owner run on macOS? If it predates line 179, new Draw opens will also make dark thumbnails until they update. That is fixed in the series, not by this patch.
- Should someone repair the shared tree back to s0 series state (sdext, hstpdf, vcl pdfdocument)?

Status: DONE_WITH_CONCERNS
Summary: The dark thumbnail is a Draw-import preview (made before line 179, `/ca` dropped) that HST PDF keeps because it never writes a thumbnail. The new appended patch makes HST PDF store a PDFium first-page thumbnail on every open, so it matches the opened file and replaces stale ones on the next open; verified on Xvfb (mean 235.4 against reference 229.0, was 58.8) and pushed as fix/pdf-signed-thumbnail.
Concerns/Blockers: The shared LO tree is off s0 series state (another stream changed it at 14:06), so the runtime build used the same hunks on the older pdfviewerwindow.cxx; the series patch itself is verified by fresh apply and has not been compiled at exact series state. The password case was not tested at runtime.
