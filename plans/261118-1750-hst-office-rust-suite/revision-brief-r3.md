# Revision brief, round 3 (18/11/2026 18:43): run after round 2

New owner decision (binding): on mobile, the apps are **NOT one bundled suite**. There are four separate store apps, **HST PDF, HST Writer, HST Sheets, HST Slides**, each with its own bundle ID, App Store and Google Play listing, version and release cadence. They ship one at a time in the order PDF → Slides → Sheets → Writer. Desktop stays one suite.

Update plan.md, the phase files, work-packages.md and changelog.md for this decision:
- **Repo and workspace layout:** one `hst-core` workspace with shared crates, plus one thin app shell per app per OS. Each app links only the crates it needs, so app size stays small. Name the per-app crates and shells.
- **Shared mobile pieces** (vi/en catalogs, signing adapters, file access, command registry, theme, crash reporting) live as shared libraries/packages. No app depends on another app. Add a check that enforces this.
- **Cross-app hand-off on the phone:** "Mở bằng HST Writer" via the system share/open-in, or a store link when that app is not installed. No shared container is required in v1; say whether an App Group / shared signing identity is wanted.
- **Store operations per app:**
  - bundle IDs;
  - signing keys;
  - privacy labels;
  - screenshots in vi and en;
  - review risk;
  - release trains that do not block each other.
- **Gates and milestones per app:** each app is released when its own gates pass. Show the timeline as four staggered app releases.
- **Licensing and accounts:** whether one HST account or licence key unlocks all apps. Owner question.
- **Sizes:** a size budget per app.

Keep the clean-room rule, Vietnamese prose and the "[Đoán]" labels. Keep the 205-row mapping valid, and add a column `mobile_app` (pdf/writer/sheets/slides/shared/desktop-only).
