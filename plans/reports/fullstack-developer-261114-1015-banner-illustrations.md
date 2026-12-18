# Banner illustrations: implementation report

Branch `feat/banner-illustrations` (worktree /home/wt-banner-art, from origin/rc/1.0.2-batch5), commit 8e497ba1, pushed, not merged.

## Outcome
- Six new glossy 3D illustrations in the eChatbot mascot style, in `extensions/hst-vietnamese-tools/banners/logos/<id>-illustration.png` (312x312 RGBA, <110 KB):
  - HST SEO: magnifier over a rising chart.
  - AIOS: assistant orb with a to-do card and a calendar.
  - Zalo Mini App: phone with generic mini-app pictograms, a civic building and a shop.
  - HST Post: green megaphone with heart and share cards.
  - AI Dễ Lắm: toolbox with a lightbulb and a star.
  - HASON TECH: isometric platform with connected cubes and a rising arrow.
- eChatbot is unchanged, byte for byte (PNGs and asset). Compact 160x104 cards are unchanged; the existing template already ignores illustrations there.
- Wiring: an `illustration` key per brand in brands.json. template.html gains `.illustrated p { text-wrap: balance; }`, which removes the single-word orphans "thụ"/"thạo"; eChatbot renders identically with it. It also gains `.company.illustrated .cta { letter-spacing: -.15px; }`, which keeps the company footer gap.
- All 42 PNGs, data/hst/banners.json, the online example and both docs/design previews were regenerated with scripts/brand/render-banners.py; `--check` passes.

## Designer: Codex
- `codex exec -m gpt-6-astra`, built-in image_gen (transparent background).
  - Round 1 produced all six.
  - In round 2, after my review, AIOS (it looked like "mouse ears"), Zalo Mini App (plain tiles) and HASON TECH (too busy) were redone as 2 candidates each, and the best ones were picked.
- Chromium cannot launch inside the Codex sandbox, so I did the rendering and the visual review myself.
- Review against the criteria:
  - Legible at 1x and at 260x75.
  - Consistent style.
  - No text or pseudo-text, no third-party logos, no Microsoft names.
  - Clean alpha on light and dark.
- Provenance (tool, both prompt preambles, each verbatim Subject line, post-processing, source and asset hashes) is in both SOURCES.md copies, which are kept identical as the test requires.

## Files
- New: the six logos/*-illustration.png files.
- Modified:
  - brands.json, template.html.
  - Both SOURCES.md copies.
  - docs/BANNERS.md: the artwork paragraph, edited by Codex and reviewed; it is a different section from the one feat/banner-always-visible edits.
  - The rendered PNGs, data/hst/banners.json, assets/banners/banners-online.example.json, docs/design/*.png.
  - tests/unit/test_banner_render.py.
- No C++, .ui, patch or renderer Python was touched.

## Tests
- All 152 tests in tests/unit/test_banner*.py pass.
- render-banners.py --check passes.
- build-extensions.py + check-extensions.py PASS.

## Preview
/tmp/claude-0/-home-office/9b7a3a59-b584-43cf-95a7-4b248497ec7a/scratchpad/banner-art/banner-moi.html, about 2.3 MB and self-contained. It shows old and new, at 1x, at 260x75 and at 2x, on light and dark backgrounds, with Vietnamese labels.

## Concerns
- test_banner_render.py was changed: it asserted "only eChatbot has an illustration". It now checks every wide card, every asset and every tagline fit. It is a test, not renderer code, and the other branch does not touch it.
- GENERATED_AT in render-banners.py (2026-11-07T12:45:00Z) was not bumped, to respect the no-Python constraint, so the bundled manifest keeps its timestamp with new bytes. The live feed is at 2026-11-10T07:57:44Z, so there is no equal-timestamp clash with it. Before any online publication of this set, a new generation timestamp is needed. The coordinator should decide whether to bump the bundled one too.
- The banner PNGs are larger (the largest @3x is 222 KB, under the 300 KB renderer limit), and the .oxt grows by about 0.5 MB of illustration sources.
- The exact image model behind Codex image_gen is not reported by the tool; this is recorded as such.

## Unresolved questions
- Owner approval of the art, using banner-moi.html.
- Whether to bump the bundled generatedAt in render-banners.py: this is Python, outside my ownership.

Status: DONE_WITH_CONCERNS
Summary: All six default banners now have Codex-generated 3D illustrations in the eChatbot style. They are rendered at all scales with provenance recorded, pushed on feat/banner-illustrations, and an owner preview page is ready. The render test was updated, and the bundled generatedAt bump is left to the coordinator.

---

# Round 3 (owner feedback) — commit c61df732, pushed

## What changed on the branch
- **HASON TECH:** the cubes and arrow are gone. It now shows a multi-colour orbit-style ecosystem: a hub sphere with five generic product nodes (chat bubble, magnifier, paper plane, sparkle, document).
- **HST SEO:** same concept (magnifier and chart), now with teal, green and amber bars, a teal handle and a gold star.
- **Zalo Mini App:** the four app tiles are blue, green, orange and violet; the civic building has an amber roof and the shop a coral awning.
- **AI Dễ Lắm logo:** an official logo does exist. It is the "Ai + sparkle" monogram in the product's og:image (https://aidelam.com/og-aidelam.png; the site has no separate logo file, and its header shows the HASON TECH logo).
  - I extracted only the mark, without redrawing it, as logos/ai-de-lam-mark.png (90x90 RGBA), and brands.json now points to it.
  - The old ai-de-lam.svg stays in logos/ unused, for reference.
  - The toolbox illustration is kept; its blue star fits with the logo's sparkle.
- **Unchanged, byte for byte:** eChatbot, AIOS and HST Post.
- **SOURCES.md** (both copies): round-3 prompts, the image-edit prompt, source hashes, the extraction method for the AI mark and updated hashes. docs/BANNERS.md gains one sentence about the AI mark.

## Options for the owner (both in the preview)
- The branch ships option A for each of the four items.
- HASON TECH, SEO and Zalo: B is a second Codex composition.
- AI logo: B is an original letter-free mark designed by Codex as SVG (a tile with a circuit sparkle). It is weaker than the official mark and would need owner sign-off; it is not committed.
- Preview, same path, title "Banner minh hoạ HST Office", 3.4 MB: /tmp/claude-0/-home-office/9b7a3a59-b584-43cf-95a7-4b248497ec7a/scratchpad/banner-art/banner-moi.html
- B assets: candidates/r3/ in the scratchpad.

## Review fix
- Both of Codex's first HASON TECH candidates had a white phone handset on a violet circle, which is too close to a well-known messaging app's mark.
- Codex changed that node to a blank document by editing the same image; the edit prompt is recorded.
- Residual: HASON TECH B (not committed) has a white chat bubble on a green circle, which is mildly reminiscent of messaging-app icons.

## Checks
- render-banners --check passes.
- 152 banner unit tests pass.
- build-extensions + check-extensions PASS.
- GENERATED_AT not bumped, as instructed.

## Switching to a B option
- Illustrations: copy candidates/r3/<id>-B.png over logos/<id>-illustration.png, re-render, and update the hash row in both SOURCES.md copies.
- AI logo B: add the SVG to logos/, point brands.json at it, re-render, and update SOURCES.md.

Status: DONE_WITH_CONCERNS
Summary: Round 3 is committed and pushed: a colourful ecosystem for HASON TECH, more colour for SEO and Zalo, and the official AI Dễ Lắm mark. The A/B preview is ready for owner choice. The concerns are the owner's pending A/B choice and the GENERATED_AT bump before publication.

---

# Final (owner choice): head 871e8cfca52b14d77529f1676b9071de43472625, pushed, not merged

## Changes
- Owner's choice: option A for everything except Zalo Mini App, which uses option B.
  - HASON TECH, HST SEO and the official AI Dễ Lắm mark were already A on the branch.
  - logos/zalo-mini-app-illustration.png is now candidate B (SHA-256 f48ced6f…aef).
- GENERATED_AT in scripts/brand/render-banners.py is bumped to 2026-11-14T04:37:58Z, as authorized. This changes the bundled manifest and the online example file only. The live feed on system.hasontech.vn was not touched.
- logos/ai-de-lam.svg is removed. Only SOURCES.md referred to it; no code, test or packaging script did.
- SOURCES.md (both copies, still identical):
  - The Zalo entry now records the B prompt and its source hash, and notes the owner's choice.
  - The hash rows are updated, and the ai-de-lam.svg row is removed.

## Checks
- render-banners --check: byte for byte.
- 152 banner unit tests: OK, including the generation-upgrade test.
- build-extensions + check-extensions: PASS (406 files).
- Only the Zalo banner PNGs changed. eChatbot, AIOS, HST Post, HST SEO, HASON TECH and AI Dễ Lắm are byte-identical to the previous commit.

## Preview
/tmp/claude-0/-home-office/9b7a3a59-b584-43cf-95a7-4b248497ec7a/scratchpad/banner-art/banner-moi.html (title "Banner minh hoạ HST Office", 2.6 MB). It shows old vs final for all seven cards on light and dark backgrounds, at 1×, 260×75, compact 160×104 and 2×.

Status: DONE
Summary: The approved banner set is final on feat/banner-illustrations at 871e8cfc: the A options plus Zalo Mini App B, a new bundled generatedAt, and the unused AI Dễ Lắm SVG removed. All checks pass and the final preview page is refreshed.

---

# Online publication (owner decision): prepared, handed to system-hasontech-vn-96, NOT yet live

## How the live feed is produced and signed
- It is not hand-signed. The system.hasontech.vn portal holds the banners in Postgres. Its `publisher` container signs with `/etc/hst-system/banner-signing-ed25519.key`, a server-held seed owned by hst-publisher with mode 600 (see /home/system.hasontech.vn/docs/deployment-guide.md and the README). It then publishes generations/gen-*/ atomically, with content-hashed image names.
- The owner does NOT need to run sign-banner-manifest.py, and no key was read.
- The live feed (2026-11-10T07:57:44Z) verifies with the client's embedded public key.

## Prepared in /data/hst-agents/banner-publish/
- README.md: the portal flow.
- images.tsv: all 42 images, with live vs new SHA-256.
- upload/: the 21 changed images (wide 1x/2x/3x for six banners, plus the AI Dễ Lắm compact images).
- banners/: all 42 PNGs.
- banners.json: an unsigned reference copy, generatedAt 2026-11-14T04:52:52Z.
- Offline validation passed: client parse_manifest, and verify_image on every PNG.
- Copy, URLs, order and rotateSeconds are identical to live.

## Handoff
- I sent a SendMessage to system-hasontech-vn-96 with the steps: back up the feed and DB rows; upload the exact bytes via POST banners/{id}/images (variant, deriveSmaller=false); run publish/preview, then publish; then run verify-feed-with-client.
- Its reply goes to the coordinator session, not to me.
- I polled the live feed for about 30 minutes; it was still 2026-11-10T07:57:44Z.

## Verification ready to run after publication
- `python3 /data/hst-agents/banner-publish/verify-live.py`
  - Checks the signature against the embedded key, a newer generatedAt, unchanged copy, every image with no Content-Encoding, and hashes equal to the approved set.
  - It reads no click URLs, so no clicks are counted.
  - Run against today's live feed, it correctly fails.
- 1.0.1 client check: the real banner code from the released v1.0.1 .deb (SHA256SUMS OK) is extracted under the scratchpad (banner-art/client101).
  - Baseline: a 1.0.1 profile cached the 2026-11-10 generation.
  - After publication, run `cp -a client101/profile client101/profile-after && rm client101/profile-after/hst-banners/last-attempt && pyrt/bin/python client101-refresh.py client101/profile-after` from the scratchpad. It must print the new generatedAt and the new image hashes.
- A GUI check on HST4 has not been done yet.

Status: BLOCKED (waiting on the peer to publish)

---

# Live publication verified (feed generatedAt 2026-11-14T09:13:27Z)

- **Publication:** the peer published the set. The coordinator ran verify-live.py and got LIVE OK: the signature is valid with the embedded key and all 42 images match the approved set.
- **1.0.1 client code check:**
  - Baseline: a profile that had cached the 2026-11-10 feed.
  - Refreshing that profile with the released 1.0.1 banner code accepts the new generation 2026-11-14T09:13:27Z.
  - Every item's 1x image hash equals the approved set. eChatbot's hash is unchanged, as intended.
- **1.0.1 GUI check (real HST Writer 1.0.1 from the released .deb):**
  - Setup: fresh profile, Xvfb :88 at 1600x1000, gen VCL plugin.
  - The client fetched the live feed itself; its cache has generatedAt 2026-11-14T09:13:27Z and 42 images.
  - Over 80 s of ribbon rotation it drew the new illustrated cards for all 7 banners.
  - Afterwards I stopped soffice and Xvfb, the only processes I had started.
- **Screenshots in /data/hst-agents/banner-publish/client-check/:**
  - writer-101-new-feed.png: Writer window, with the AIOS card in the ribbon.
  - writer-101-rotation.png: the ribbon slot captured every 10 s, showing all 7 cards.
  - before-after-1x.png: what the 1.0.1 client showed from the 2026-11-10 feed, next to what it shows now.
- **Not done:** a check on the Windows test PC HST4 or on macOS.

Status: DONE
