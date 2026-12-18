# Brief: HST translation catalog split (GPT 6.2 Astra)

You are working on HST Office: Vietnamese-first office suite on LibreOffice 26.8.3.1, delivered as a patch series.
Workspace: /home/wt-l10n-sol (git worktree, branch refactor/hst-l10n-catalog, base origin/rc/1.0.3 582a7e91).
Scratch/evidence: /data/hst-agents/l10n-sol/. Timezone Asia/Saigon. Write your final report in Vietnamese with full diacritics.

## Goal (owner decision 19/11/2026)
Move every HST-owned UI string and its Vietnamese/English translation out of LibreOffice's own translation catalogs into HST-owned catalogs, so LibreOffice's catalogs return to upstream content and a core upgrade never has to re-merge HST strings. User-visible text must be byte-identical before and after.

## Read first
- README.md, docs/ARCHITECTURE.md, docs/L10N_GLOSSARY.md, docs/UPSTREAM_BASELINE.md.
- /data/hst-agents/common-rules-103.md (rules for all agents; build-queue usage; never print secrets; never touch USB tokens).
- l10n/ (vi/, vi-overrides.jsonl, vi-tipoftheday) and scripts/l10n/* (merge-vi.py, apply-overrides.py, check-translations.py, check-mo-fresh.py, po_io.py).
- patches/libreoffice/*.patch: HST strings enter through new/changed .hrc (NC_/TranslateId) and .ui files in many modules (sfx2, svx, sw, sc, sd, vcl, cui...).

## Scope
1. Inventory: list every msgid/string that HST adds (in HST-created files AND inside HST hunks of LO files), per module, with its current vi/en text and where it is translated today. Also list HST overrides of upstream strings (vi-overrides.jsonl) separately: those are corrections to LO strings, which stay as overrides but must live in HST-owned files, not edited into LO .po.
2. Design (write it first, as docs/ADR/ADR-hst-l10n-catalog.md, then wait 0 time and continue): an HST resource catalog per module or one "hst" catalog loaded via Translate::Create / the .mo search path, how .ui strings get their translation domain (translation-domain property pointing at the HST catalog for HST-owned .ui), build integration (AllLangMoTarget), packaging (MSI, deb/rpm/AppImage, macOS), and fallback order. Choose the design with the thinnest hooks in LO files.
3. Implement on your branch: new HST catalog sources (.pot/.po for vi and en), patch changes moving HST TranslateIds/.ui domains to the HST catalog, removal of HST entries from LO catalogs, script updates (merge/check/extract), and a CI check that fails if an HST string appears in an LO catalog again.
4. Equivalence gate (mandatory, this is the safety proof): a script that dumps, for vi and en, every visible UI string per dialog/.ui and per .hrc id from (a) the base build and (b) your build, and diffs them. Result must be 0 differences, except items you list and justify. Also prove no string falls back to English in the vi UI.

## Hard rules
- Do not change any user-visible wording. Do not "improve" translations.
- Do not touch files outside the worktree except /data/hst-agents/l10n-sol/ and build-queue submissions.
- Builds only via the queue: `bash /home/wt-build-infra/scripts/build-queue.sh submit --platform linux --ref <your-commit-sha> --priority 30` (Linux) and `--platform windows` once Linux is green. Never build locally on this server. Push your branch to origin before submitting (git push origin refactor/hst-l10n-catalog).
- Never merge into rc/* or main, never force-push other branches. Your branch only.
- No secrets in output. No changes to signing, update feeds, or banners.
- Keep each LO-file hook minimal and mark it with an HST comment.

## Deliverables
- Branch refactor/hst-l10n-catalog pushed, with green Linux build and equivalence report (0 diffs) on Linux; Windows build green.
- Report: /home/office/plans/261119-2312-hst-core-separation/reports/l10n-astra.md (Vietnamese): inventory numbers, design, hooks added (file:line), equivalence results, build ids, remaining risks.
- End with: Status: DONE | DONE_WITH_CONCERNS | BLOCKED, Summary, Concerns.
