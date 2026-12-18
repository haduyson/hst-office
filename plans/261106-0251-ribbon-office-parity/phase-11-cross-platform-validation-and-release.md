# Phase 11: Cross-platform validation, accessibility, performance, docs and the 1.0.0 gate

**Effort:** 10–12 days. Calendar time depends on Windows and macOS machines (`docs/BLOCKERS.md` QA-01, OPS-01). · **Stream:** both · **Depends on:** 02–10

## Matrix
| Axis | Values |
|---|---|
| OS / VCL | Linux gtk3 (Xvfb and a real X11/Wayland session), Windows 10/11 (win), macOS 14+ (osx) |
| Scale | 100 %, 125 % and 150 % (Windows), 200 % (Retina; GDK_SCALE=2) |
| Theme | light, dark, high contrast |
| Widths | 1920, 1600, 1485, 1366, 1280, 1279, 1024 |
| UI language | vi, en-US |
| Apps and tabs | 3 apps × every tab, plus the contextual tabs |

## Steps
1. Run every `tests/runtime/check-ribbon-*.py` and `check-style-gallery.py` on Linux (automated).
   On Windows and macOS, follow a scripted manual checklist with screenshots. The AT-SPI harness
   is Linux-only.
2. Accessibility:
   - collapsed group buttons and launchers have names and roles;
   - Orca on Linux reads the popup group;
   - Narrator and VoiceOver spot checks.
3. Performance: resize from 1920 to 800 px in 20 steps, measure layout time (target under 2 ms with
   a warm cache), and check the startup time delta against the beta.5 baseline (at most 3 %).
   `tests/perf/` has the harness.
4. Run the final scorecard. It must reach 80 % or more overall, and the floors per dimension in
   plan.md must hold.
5. Docs:
   - `docs/design/ribbon-look/INTEGRATION.md` gets a new section for painting;
   - `docs/BANNERS.md` gets the interaction with the ladder;
   - `docs/L10N_GLOSSARY.md` gets the new tab and group names;
   - write `docs/releases/v1.0.0.md`;
   - update the `docs/BACKLOG.md` ribbon lines.
6. Turn the parity check in `scripts/ci-quality.sh` to strict.

## Validation
- All automated checks are green on Linux. The Windows and macOS checklist is signed. The scorecard
  JSON is attached to the release evidence.

## Risks
- **High:** no Windows or macOS hardware. 1.0.0 would then ship Windows and macOS ribbon painting
  verified only through the `gen` backend. This is stated in the release notes as for beta.5
  (open question Q7).

## Rollback
- Each feature patch can be removed independently (see its phase). Removal order is the reverse of
  the series: parity patches, then 06, 04, 03, and 02 last.
