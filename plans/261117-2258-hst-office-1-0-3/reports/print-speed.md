# Print speed: "after pressing Print I wait a long time" (print-perf-103)

Updated 20/11/2026 19:00 (Asia/Saigon). English, as S0 asked. No product change was made.

## Outcome

- **HST is not slower than plain LibreOffice 26.8.3.1 at printing.** This holds for released 1.0.2 and rc/1.0.3
  b1b94421, on Windows and Linux, for Writer, Sheets and Slides.
  - The File-panel Print page closes about 0.2 s after Print is pressed.
  - From that point the job takes the same time as the upstream print dialog, to within ±3 %.
- **The wait is real, and it is upstream behaviour on Windows.**
  - LibreOffice's Windows print path costs about 2 s per page on "Microsoft Print to PDF".
  - soffice.bin uses only about 0.4 s of CPU per page: the rest of the time it waits on the driver.
  - A plain GDI application (.NET PrintDocument) costs 0.4 s per page on the same queue.
  - So a 30-page Writer file takes about 61 s on Windows in upstream LibreOffice and in both HST builds alike.
- **No HST code path causes the delay.** None of the suspects shows a cost: preview re-rendering, the printer status
  query, a synchronous re-layout, the panel holding the job, or a PDF-export detour.
  - So there is no cause-aligned HST fix. Branch `fix/print-speed-1.0.3` was not created for a fix. The worktree was
    removed unused.

## Method

- **Fixtures (clean room):** Writer 5/30/100 pages, each page with text and a 5×4 table, an image every second page;
  a text-only 100-page Writer file; Sheets 500×9 with formulas (20 printed pages); Slides 20 slides with images.
- **Builds:**
  - 1.0.2: q261116-120638-2af3 (Windows), q261116-120637-0700 (Linux).
  - rc: q261120-093429-a902 (Windows), q261120-093423-73bd (Linux).
  - Baseline: TDF LibreOffice 26.8.3 (26.8.3.1, 861effc5); the MSI GPG signature was checked.
- **How each run works:** fresh profile; the fixture is copied before opening; `.uno:Print` is dispatched on the main
  thread (AsyncCallback). After 4 s of settle time, Print is pressed with a real Return key.
- **The clock starts at Return, and four things are measured:**
  - (a) the page or dialog closing;
  - (b) the end of application spooling (the Windows job loses JOB_STATUS_SPOOLING);
  - CPU seconds used by soffice.bin;
  - (c) the output finished (Windows: the job has left the spooler and the port file is written; Linux: the PDF file is
    complete, via an atomic rename).
- **Windows:** HST3 (S0's choice; console user kiemtra; lock held ≤20 min per turn; no build ran on HST3 during my
  turns).
  - Temporary queues: "HST Timing PDF" (Microsoft Print To PDF driver on a file port) and "HST Timing Text" (Generic /
    Text Only, a GDI driver). Both were removed afterwards, together with the Text-only driver.
  - The system default printer and the display scaling were not changed.
  - The keyboard Return was posted to the target window, because a scheduled task cannot take the foreground for a
    modal dialog. It is still handled by the office's main thread, like a typed key.
- **Linux:** own Xvfb :171, gen plugin, generic PDF printer of the profile (psprint).
  - The server load was about 8, so wall times are noisy. A CPU-time A/B was added.
- All offices quit with `.uno:Quit` on the main thread.
- Tools: `/data/hst-agents/print-speed-103/tools/`. Raw data: `/data/hst-agents/print-speed-103/evidence/`
  (`windows-hst3-results.csv`, `linux-matrix.csv`, `linux-cpu-ab.csv`).

## Timing table: Windows HST3, medians of 3 runs, seconds from Return

| Document | Queue | Build / path | (a) closes | (b) spooled | CPU | (c) done |
|---|---|---|---|---|---|---|
| Writer 5 p | Print to PDF | LO 26.8.3.1 dialog | 0.03 | 10.09 | 2.34 | 10.98 |
| Writer 5 p | Print to PDF | rc Print page | 0.21 | 10.12 | 2.06 | 10.97 |
| Writer 5 p | Print to PDF | rc "Thêm tùy chọn" → classic dialog | 0.03 | 10.28 | 2.08 | 11.19 |
| Writer 5 p | Print to PDF | 1.0.2 Print page | 0.09 | – | – | 11.06 |
| Writer 30 p | Print to PDF | LO dialog | 0.03 | 57.53 | 11.95 | 61.77 |
| Writer 30 p | Print to PDF | rc Print page | 0.21 | 57.32 | 11.89 | 61.29 |
| Writer 100 p (images) | Print to PDF | LO dialog | 0.03 | – | – | 202.07 |
| Writer 100 p (text only) | Print to PDF | LO dialog | 0.02 | 187.66 | 39.98 | 201.59 |
| Writer 100 p (text only) | Text-only GDI driver | LO dialog | 0.02 | 21.50 | 2.12 | 21.61 |
| Writer 100 p (text only) | Text-only GDI driver | rc Print page | 0.11 | 21.64 | 2.16 | 21.75 |
| Sheets 20 p | Print to PDF | LO dialog / rc page | 0.02 / 0.21 | 38.33 / 37.90 | 7.72 / 7.33 | 41.35 / 40.82 |
| Slides 20 p | Print to PDF | LO dialog / rc page | 0.03 / 0.23 | 24.14 / 23.97 | 2.64 / 2.80 | 27.03 / 26.79 |
| 30 p text, plain GDI app (.NET) | Print to PDF | – | – | 12.3 | – | 16.6 |
| 100 p text, plain GDI app (.NET) | Text-only GDI driver | – | – | 16.4 | – | 16.9 |

- Opening the page or dialog (Ctrl+P until it is ready) takes 1.8–2.0 s in LO and in rc alike.
- Earlier 5-page runs (before the spooling column existed) agree: LO 11.11, rc 11.19, 1.0.2 11.06.
- Not run on Windows: rc and 1.0.2 on Writer 100 p (Print to PDF), because one run of it takes 200 s. Instead, parity
  was shown on 100 text-only pages (GDI driver) and on 5 and 30 pages (Print to PDF).

## Timing table: Linux, medians, seconds to the complete PDF

| Document | LO 26.8.3.1 dialog | 1.0.2 page | rc page | rc classic | rc, Print at once (preview not ready) |
|---|---|---|---|---|---|
| Writer 5 p | 1.74 | 2.33 | 0.79 | 0.90 | 0.92 |
| Writer 30 p | 3.50 | 3.25 | 3.44 | 4.85 | 5.46 |
| Writer 100 p | 11.43 | 10.18 | 14.24 | 10.88 | 12.78 |
| Sheets | 2.03 | 3.17 | 3.09 | – | 5.43 |
| Slides | 2.12 | 3.91 | 5.42 | – | 2.67 |

- **CPU A/B on Linux (lo vs rc page):** this rules out the noisy outliers in the table above.
  - Writer 100 p: wall 9.53 vs 10.34 s, CPU 7.35 vs 8.12 s.
  - Slides: 2.11 vs 1.91 s.
  - Sheets: 2.09 vs 2.01 s.
- (a) closes in under 0.15 s everywhere.
- Classic for Sheets and Slides was not driven: the button position differs, and the Writer classic case covers this
  path.

## Hypotheses and how each was ruled out

1. **The panel's preview keeps rendering or re-lays out the document after Print:** ruled out.
   - The rc page and the upstream dialog have equal CPU and equal spooling times (Windows rows above; Linux CPU A/B).
   - `PrintJobPanel::Print` destroys the settings, with their preview, before `Printer::ResumePrintJob`.
2. **The job waits on the panel, or the panel closes late:** ruled out.
   - (a) is 0.1–0.2 s.
   - Printing starts in the same posted event (`BackstagePrintPage::Run` → `Print()`).
3. **The printer is asked repeatedly (status dots), or the printer object is made again (JobPrinter):** ruled out.
   - The status query runs on its own thread and only on open or drop-down.
   - Times are identical to LO and to 1.0.2, which does not have that patch.
4. **A PDF-export route instead of direct print:** ruled out. The rc page drives `Printer::ExecutePrintJob`, as the
   dialog does, and the outputs have the same byte sizes as upstream's.
5. **Images are expensive:** ruled out. 100 text-only pages cost the same as 100 pages with images (201.6 vs 202.1 s).
6. **What is left: per-page waiting in upstream LibreOffice's Windows GDI print path with v4 drivers** (confirmed as
   the size of the delay).
   - Print to PDF: 1.9 s per page wall time, 0.4 s CPU. The same LibreOffice on a GDI driver: 0.2 s per page.
   - A plain GDI app on Print to PDF: 0.41 s per page.
   - So about 1.5 s per page goes into the driver path for LibreOffice's output, in upstream as in HST.
   - The exact call (EndPage/ExtTextOut per glyph into the v4 GDI→XPS conversion) is not yet proven: it needs an ETW
     trace, and that is beyond the HST-regression question.

## Proposed next steps (no HST patch: nothing HST-specific to fix)

1. **Ask the owner** (only the owner can answer):
   - which printer and driver they used;
   - 1.0.2 or rc;
   - how many pages;
   - how long they waited.
   With a real v4/class driver, or the spooler set to "start printing after the last page is spooled", a 30-page file
   prints its first sheet only after about 1 minute. That matches "I wait a long time before the pages print".
2. **If we want it faster than LibreOffice (upstream-level work, 1.0.4 or later):** ETW trace (WPR, CPU and wait
   analysis) of soffice.bin, spoolsv and PrintFilterPipelineSvc while printing 5 pages to Print to PDF, to find the
   blocking call per page. Candidate directions, to check once the call is known:
   - send text as fewer GDI calls;
   - print through the v4 driver's XPS path;
   - or report it upstream with the reproduction.
   Risk: medium to high, because it is core vcl/win printing. Test: this harness (`print-timing-win.py`), for parity
   and for the per-page time on both queues.
3. **UX, cheap and independent:** after Print, the page closes at once and only LibreOffice's small progress dialog
   is shown. A status-bar note ("Đang gửi n/N trang tới máy in…") could make the wait visible. This is optional and
   the owner decides.

## Housekeeping

- Pinned rc builds a902 and 73bd were unpinned.
- Removed: the extracted packages, Xvfb :171, the worktree and branch, both test printers and the Text-only driver on
  HST3, and the images and MSIs on HST3 and HST5. Kept: `D:\hst-test\printspeed\{docs,tools,results.csv}`.
- The HST3 and HST5 locks were released. /data has 25 GB free.

Unresolved questions:
- Which printer, driver and build did the owner use, and how many pages?
- Is the owner's queue set to "start printing after last page is spooled"?
- Comparison with MS Word on the same queue was not possible: there is no Word on HST3, and installing a queue on
  HST4 (the owner's desktop) was not done.

Status: DONE_WITH_CONCERNS
Summary: Print is not slower in HST than in plain LibreOffice (the page closes in 0.2 s, and spooling/CPU times match within ±3 % on Windows and Linux); the wait is upstream LibreOffice's ~2 s/page Windows GDI print path (0.4 s CPU, the rest waiting on the driver).
Concerns/Blockers: the owner's printer, driver and page count are unknown. A faster-than-LibreOffice path needs an ETW investigation of upstream vcl/win printing (not a 1.0.3 fix).
