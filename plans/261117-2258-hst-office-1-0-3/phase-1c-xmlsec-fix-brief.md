# Phase 1c brief: fix the xmlsec patch failure on the 26.8.3.1 core

You continue phase 1 of HST Office 1.0.3. Read `/home/office/plans/261117-2258-hst-office-1-0-3/reports/phase-1-core-upgrade.md` and `phase-1-core-upgrade-brief.md` in the same plan folder; all their rules apply. Worktree `/home/wt-103-core`, branch `feat/lo-26.8.3.1`; you can commit and push it, never main, never force. Write reports in Vietnamese with full diacritics.

## Failure
macOS CI run https://github.com/haduyson/hst-office/actions/runs/44128969561 failed on both architectures while unpacking xmlsec:

```
[build PAT] xmlsec
1 out of 6 hunks FAILED -- saving rejects to file src/mscng/certkeys.c.rej
Patch FAILED: /Users/runner/hst/lo/external/xmlsec/hst-mscng-capi-token-keys.patch.1
make[1]: *** [.../UnpackedTarball.mk:177: .../UnpackedTarball/xmlsec.done] Error 1
```

The logs are in `/tmp/claude-0/-home-office/9b7a3a59-b584-43cf-95a7-4b248497ec7a/scratchpad/macart/`. This affects every platform, because the patch is applied when the tarball is unpacked. Your earlier fuzz-0 check covered the LibreOffice tree but not the patches HST adds to external tarballs.

## Do
1. Find the xmlsec tarball version 26.8.3.1 uses (`download.lst`; the tarball is fetchable from dev-www.libreoffice.org/src/). Apply upstream's own xmlsec patches in the order `external/xmlsec/UnpackedTarball_xmlsec.mk` lists them, then regenerate `hst-mscng-capi-token-keys.patch.1` (carried inside `hst-windows-csp-token-keys.patch`). Keep the same intent: Windows CSP/CNG token keys.
2. Audit ALL external-tarball patches the series adds, i.e. any `external/*/...patch*` created or changed by our patches. Dry-run each against its 26.8.3.1 tarball, in the makefile's order. Fix any that fail. List them all in the report.
3. Commit and push, then rerun macOS: `gh workflow run desktop-macos.yml --repo haduyson/hst-office --ref feat/lo-26.8.3.1 -f mode=full`. Watch it (poll every ~5 min with `gh run view`), and fix further failures until both architectures build green. If the failure is unrelated to the upgrade, compare it with the last green main run.
4. VM103/HST4/HST5 are offline, so the queued Linux and Windows jobs will run when they return. Don't wait for them. Note in the report which checks are still pending on them.
5. Update the report: the xmlsec fix, the external-patch audit, the macOS run URLs and results, and the pending items. End with Status/Summary/Concerns.

Do not start phase 2.
