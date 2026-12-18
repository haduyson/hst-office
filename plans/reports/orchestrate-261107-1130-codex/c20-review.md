Reviewed `origin/s4/product-ux` using `c20-diff.patch` and the integrated checkout. Found seven defects, all **P2 (medium)**, ordered by impact. No repository files were edited and no build was run. Validation used source tracing, small Python probes with bytecode writes disabled, and Microsoft's Windows Settings contract. Native Windows/macOS and GUI execution were not performed. Both LibreOffice patches were reviewed as C++; neither yielded a confirmed introduced defect.

1. **Appending a copy block silently removes the existing mirrored page layout.** Severity: **P2**. Confidence: **high**.

   Location: [actions.py:52–53](/home/wt-rev-int/extensions/hst-vietnamese-tools/python/hst_office/actions.py:52).

   Open an existing document with mirrored margins and insert a `sao-y`, `sao-luc`, or Party copy block with the wizard's defaults. `applyPage` defaults to true and `duplex` to false. `nd30_writer.insert_layout()` deliberately skips page changes for these append/prepend layouts, but the new unconditional follow-up calls `nd30_duplex.apply()`, setting `PageStyleLayout=ALL` and overwriting the document's duplex/profile properties. Existing even-page margins consequently change, and undoing the inserted text does not restore this non-undoable change. A Python probe confirmed a `sao-y` layout has `flow="append"` and the follow-up changes layout `3` (mirrored) to `0` (all). Preserve the copy-block exclusion when applying duplex settings.

2. **One document-wide duplex flag cannot represent the page styles the command changes.** Severity: **P2**. Confidence: **high**.

   Location: [nd30_duplex.py:93–118](/home/wt-rev-int/extensions/hst-vietnamese-tools/python/hst_office/nd30_duplex.py:93).

   Enable duplex from the main style of a Party document containing its generated `HST <style> kèm theo` attachment style. Both styles become mirrored. Move into the attachment and toggle off: `_styles_of()` now finds only the attachment, so the main style remains mirrored while the single document property becomes false. Returning to the main text shows an incorrect unchecked state; the next toggle enables an already-enabled layout instead of disabling it. An in-memory probe using the existing test doubles produced main/attachment layouts `(3, 0)` with stored choice `(False, "dang")`. Store state per affected style or update the same style group consistently from either section.

3. **Per-user Windows installs use the wrong Settings deep-link selector.** Severity: **P2**. Confidence: **high**.

   Location: [default_apps_os.py:115–142](/home/wt-rev-int/extensions/hst-vietnamese-tools/python/hst_office/default_apps_os.py:115).

   `_registered_application_names()` reads both HKLM and HKCU but discards the hive; `windows_settings_uri()` always emits `registeredAppMachine`. For an HST install registered only under HKCU, the startup/menu/options action therefore cannot identify the intended application page. Windows requires `registeredAppUser` for HKCU registrations and `registeredAppMachine` for HKLM registrations. [Microsoft's documented contract](https://learn.microsoft.com/en-us/windows/apps/develop/launch/launch-default-apps-settings). Preserve each name's hive when constructing the URI. Native confirmation would be an HKCU-only installation on Windows 11 followed by this action; the incorrect URI construction is already verified.

4. **Partial macOS association failures are reported as complete success.** Severity: **P2**. Confidence: **high**.

   Location: [default_apps_os.py:81–93](/home/wt-rev-int/extensions/hst-vietnamese-tools/python/hst_office/default_apps_os.py:81).

   If LaunchServices accepts one requested UTI but rejects others, the function returns success because it raises only when every call fails. The menu/options action then displays “HST Office đã được đặt để mở các tài liệu văn phòng” even though failed document types still open elsewhere. A probe supplying one successful status and fourteen failures returned `(True, "")`. Report failed formats or return failure for incomplete registration. This finding concerns the false success message, not the explicitly documented policy that accepting the startup question ends future questions.

5. **Valid permanent macOS install locations cannot use default-app registration.** Severity: **P2**. Confidence: **high**.

   Location: [default_apps_os.py:48–52](/home/wt-rev-int/extensions/hst-vietnamese-tools/python/hst_office/default_apps_os.py:48), called by `mac_make_default()` at lines 74–76 and [default_apps.py:115–116](/home/wt-rev-int/extensions/hst-vietnamese-tools/python/hst_office/default_apps.py:115).

   A bundle at `/Applications/Office/HST Office.app` or `~/Applications/HST Office.app` fails the immediate-parent equality check. Startup silently skips the question, and the explicit menu/options action always tells the user to move to Applications. The integrated location owner, `mac_app_location.locate()`/`update_target()`, accepts these permanent locations, updates them in place, and offers no move. Path probes confirmed both are rejected. Reuse the location classification so supported permanent installs are distinguished from disk-image/translocated copies.

6. **Choosing Classic while dark mode is active pins dark icons after switching to light mode.** Severity: **P2**. Confidence: **high**.

   Location: [appearance_options.py:40–45](/home/wt-rev-int/extensions/hst-vietnamese-tools/python/hst_office/appearance_options.py:40), saved at lines 62–69.

   Select “Cổ điển” in dark mode, then switch the application or system to light mode. The options handler persists an explicit dark pack (`hst_dark` in the stream; `hst_classic_dark` in the integrated checkout). The integrated selector only adds `_dark` to a base style; it never converts an explicit dark pack back to light. Consequently the light interface keeps icons intended for dark backgrounds, reducing their visibility. Supporting patch: [hst-icon-theme-classic-colibre.patch:88–94](/home/wt-rev-int/patches/libreoffice/hst-icon-theme-classic-colibre.patch:88), target `vcl/inc/HstIconTheme.hxx:49–55` (`styleForMode`). Persist the base Classic style and let the selector choose its variant. A GUI dark-to-light transition would confirm the visual impact; the selection path is established by source.

7. **The popup repaint assertion can pass when the tested area is completely obscured.** Severity: **P2**. Confidence: **high**.

   Location: [check-nd30-type-list.py:118–120](/home/wt-rev-int/tests/runtime/check-nd30-type-list.py:118); the integrated follow-up at lines 124–129 repeats the same condition.

   The test treats flat pixel rows as evidence that a field has painted over the list, but compares the result against `max(0.6, baseline + 0.2)` without validating the baseline. If the field already obscures the list before the pointer moves, both ratios can be `1.0`; the test then accepts `1.0 <= 1.2` and reports that the list remains visible. Any baseline at least `0.8` makes this check incapable of rejecting even total occlusion. Assert visibility of the initial and subsequent images independently, rather than allowing an already-broken baseline to relax the threshold.

Unresolved questions: None. The native confirmation steps above were not run; findings are based on the identified code paths and bounded probes.
