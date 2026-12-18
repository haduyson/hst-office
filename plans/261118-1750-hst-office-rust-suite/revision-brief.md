# Revision brief, round 2 (18/11/2026 18:40)

Revise the plan in this directory. Read first:
- `red-team-review.md`: an independent review. Fix every blocker and major issue; fix minor issues where cheap.
- `brief.md`: the original brief.
- /home/office/plans/261118-1615-office-core-replacement-research/synthesis.md: all owner decisions, including the newest sections dated 18:37.

## New owner decisions (binding, override earlier text)
1. **Licence allowlist:** MIT, Apache-2.0, BSD-2/3, ISC, Zlib, **Unicode-3.0**, **OFL-1.1** (fonts, e.g. Carlito/Caladea/Liberation for metric-compatible substitution), and **MPL-2.0 only for unmodified third-party crates**.
   - GPL/LGPL/AGPL stay forbidden.
   - HST code stays closed (`LicenseRef-HST-Proprietary`).
   - Update the cargo-deny config text, the risks and the notices/attribution process (generate third-party notices, e.g. with cargo-about; CHITUP failed here).
2. **PDF renderer:** PDFium vs hayro is decided by the phase-0 spike with measurable criteria. Do not drop PDFium a priori. Restore it as a candidate and keep the original HST PDF plan's spike.
3. **MOBILE FIRST, for ALL FOUR apps.** iOS and Android versions of HST PDF, Slides, Sheets and Writer are built first; desktop versions follow. The app order stays PDF → Slides → Sheets → Writer. Re-plan accordingly:
   - **Platform:**
     - mobile UI architecture: choose and justify, e.g. native Swift/SwiftUI + Kotlin/Jetpack Compose UIs over a Rust core through UniFFI, vs a Rust-rendered UI;
     - touch UX standards (adapt the HST ribbon v3 concepts and command IDs into a mobile command bar/toolbar spec, so the same command registry serves desktop later);
     - mobile IME (system keyboards such as Laban Key and Gboard/iOS Vietnamese; the input-connection/text-input protocol is a blocker gate);
     - file access (iOS Files/document provider, Android SAF, share sheets, Zalo/email intents);
     - sandboxing;
     - offline;
     - performance and memory budgets on mid-range Android;
     - app size;
     - accessibility (VoiceOver/TalkBack);
     - vi/en i18n;
     - App Store and Google Play publishing (accounts, signing, review, privacy labels; no telemetry);
     - updates through the stores;
     - crash reporting that respects "no telemetry";
     - MDM/enterprise distribution for agencies (owner question).
   - **Signing on mobile:** no USB token. Plan remote signing (ký số từ xa) through Vietnamese CA remote-signing services, as an integration interface with an adapter per provider; licensing and contracts are owner questions. Also plan a .p12 import, and NFC smart cards as a later option.
   - **Scope per mobile app v1** (be realistic: view, light edit, sign for PDF; view and present for Slides; view and edit cells and formulas for Sheets; view and light edit for Writer). Name the features from the inventory that mobile v1 covers vs defers to desktop.
   - **Desktop tracks follow after the mobile app passes its gates.** The desktop shell reuses the same core crates. Keep the ribbon v3 desktop requirements intact for that phase.
   - **Legacy coexistence:** the LibreOffice-based desktop HST Office remains the desktop product until the Rust desktop apps pass their gates. Mobile is new and has no legacy.
   - **Rework the timeline, team assumptions and risks** for mobile-first:
     - two more platforms;
     - the competition (WPS, Microsoft Office mobile, Google);
     - the business case risk: state it neutrally as a risk with a measurable checkpoint, not as an objection.
4. **HST-authored modules that currently live only inside .patch files** (e.g. X-053, W-026, M-009, M-010 and any similar rows) may be extracted by their original authors into standalone files under `LicenseRef-HST-Proprietary`, with a similarity scan proving no LibreOffice code is mixed in. Add a work package for this extraction, scheduled before T0 or at T0. Update the mapping rows accordingly.

## Also fix (from the review)
- **The VBA crate cycle:** split `hst-ovba` (project reader/writer) and keep the host object models in the app layer, or use a trait-based host interface. The same for Writer.
- **A mapping table** to the old HST PDF plan's crate names and phases, so that agents reading the old plan do not create wrong crates. Prefer renaming the old plan's crates in a short "migration note" file here.
- **Legacy-side work packages** (Windows preview handler conflict for .pdf, file associations, the updater not reclaiming associations). Assign an owner phase, even though it touches the legacy repo. The old rule "do not edit the legacy repo" is replaced by: "small, explicitly listed legacy changes ship in HST Office 1.0.x releases".
- **The GPU sentinel** written before GPU initialisation, the PKCS#11 library loading under macOS hardened runtime, and keeping the toolkit choice (incl. WebView) open until the spike.
- **Work packages:** make every DoD point to a test target that the package itself creates; split packages longer than 5 agent-days; fix the 6 ownership overlaps the review lists.
- **Mapping errors:** fix all inventory mapping errors the review lists, e.g. X-028 and X-033.
- **Add the missing risks:** bus factor; clean-room staffing; the copyright of AI-written code; Authenticode keys in an HSM; the accessibility standard target; the Linux distro list.
- **Banner/feed network I/O** moves out of the pure ribbon crate.
- **The WASM check** covers all core crates; add iOS/Android target checks for all core crates as mandatory CI.
- **The timeline:** add staffing/scope review gates (e.g. after each app). Make the legacy maintenance staffing realistic.

## Output
Update the files in place: plan.md, phase files (add or rename phases as needed, e.g. a mobile platform phase and per-app mobile and desktop phases), work-packages.md and inventory-mapping.csv (still 205/205 rows, one per ID).
- Keep the Vietnamese language, the "[Đoán]" labels and the clean-room rule. Do not read LibreOffice source, patch diff bodies or /data/hst-upstream.
- Add `changelog.md`, listing every blocker and major item from red-team-review.md with how it was resolved, file by file.
- Keep plan.md under about 160 lines, and each phase file under about 220 lines.

Finish with the list of changed files and the updated owner questions, deduplicated.
