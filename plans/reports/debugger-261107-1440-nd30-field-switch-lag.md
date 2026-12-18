# ND30 wizard: "moving between fields freezes" and clipped field text

Date: 2026-11-07 (Asia/Saigon). Branch `fix/nd30-field-lag` (on `origin/s4/product-ux` c7baeaa), pushed.
Baseline: tag `v1.0.0-beta.5` (5e49d28). Owner: Mac M2.

## Outcome

- **Field-switch "freeze": no latency found. A focus defect reproduces it, and beta.5 has it.** Typing in "Loại văn bản"
  opens the Quick Search list over the next seven fields. Pressing Tab left the list open, and the focus moved to the "▾"
  button underneath it. What the user typed next went nowhere, clicks on covered fields landed on list rows, and the next
  key closed the list and silently put back the old type. This happens on every platform. Fixed: Tab now takes the
  highlighted type and moves to the next field, and "▾" is no longer a Tab stop.
- **Clipped text: confirmed on macOS and gen; beta.5 has it.** One-line fields are 12 AppFont units high, which is about
  22 px on macOS. aqua draws a fixed 29 px native edit box whose text area starts 6 px below the top. The result is text
  sitting on the top border, the hook of "Ủ" cut off (it reads "Úy"), and the focus ring cut at the bottom. On gen, the
  hook of Ủ loses one pixel row. Fixed: fields grow to their preferred height within the room below them.
- **Latency is not the cause, as far as measured.** In-office per-Tab cost is single-digit milliseconds and per-keystroke
  cost is 10-50 ms on Linux and on a macOS VM, including the full live-preview `refresh()`.
- **Scope note.** There is no separate "re-open an existing ND30 document for editing" dialog in the code. `Nd30Wizard`
  is the only ND30 dialog (`actions.py:42`), and `set_fields` is unused.

## Symptom reproduced (type then Tab), beta.5 tag code, Linux gtk3

Wizard over the bridge: `xdotool type quyet`, Tab, `type UBND`, Tab (probe `e0.py`). Same result with c7baeaa.

| step | list open | focus | type | Cơ quan chủ quản |
|---|---|---|---|---|
| typed "quyet" | yes | type | cong-van | "" |
| Tab | **yes (covers 7 fields)** | **typeOpen ▾** | cong-van | "" |
| typed "UBND" | closed by the key | typeOpen ▾ | **reverted to Công văn** | **"" (typing lost)** |
| Tab | no | parentAgency | cong-van | "" |

With the fix: after Tab the list is closed, focus is in `parentAgency`, the type is `quyet-dinh`, and "UBND" lands in
"Cơ quan chủ quản". The mouse version of the same trap is already asserted by `check-nd30-type-list.py`: while the list
is open, a click on the "Cơ quan ban hành" row chooses a list row and does not focus the field.

## Root cause (file:line, c7baeaa = beta.5 picker)

- `wizard_type_picker.py:33-34,110-114`: any text change in the type field calls `typed()`, which opens the list. The
  field has the initial focus and selects all on focus (`:39-40,84-87`), so the first typed letter opens it.
- `wizard_type_picker.py:141-161`: `key()` has no TAB branch. With the list open, Tab falls through to `return False`:
  nothing is chosen and the list stays visible. `focusLost` is a no-op (`:42-43`). The list closes only on the next key
  press (`:145-148`), and `close()` restores the label of the unchanged `current` (`:137-139`).
- `wizard_nd30.py:47`: the "▾" button is a Tab stop placed right after the type field, so the first Tab lands on a button
  under the open list.
- `wizard_nd30.py:51`: the list spans y 19-169 units over the field column (parentAgency … body), on top for painting and
  hit-testing.

Clipping:
- `dialogs.py:81-83`: edits are 12 units high by default.
- aqua: `vcl/inc/osx/salnativewidgets.h:25,42-44` (FOCUS_RING_WIDTH 4, EDITBOX_HEIGHT 21) and
  `vcl/osx/salnativewidgets.cxx:1473-1486` give a 29 px bound with the content 6 px below the top.
- `vcl/source/control/edit.cxx:427-434` centres text as (output height − text height)/2. A negative value pushes the text
  up and clips it.

## Hypotheses tested

| hypothesis | result | evidence |
|---|---|---|
| refresh() per keystroke rebuilds the preview slowly | eliminated as a freeze | pure Python 1-6 ms; in office 11 ms median, 53 ms max on macOS (144 calls); keys with refresh stubbed 2-11 ms vs 14-28 ms shipped |
| toolkit-wide key handler of the picker delays keys | eliminated | macOS variant without it also lost OS keys (VM artifact, below); handler returns early unless the list is open |
| per-field-switch work in Python | eliminated | only `select_all` on the type field runs on focus; Tab cost 2-22 ms median |
| macOS drops Tab keys in this dialog | eliminated as an ND30 cause | cliclick/osascript Tabs were also lost in a plain Writer document (12 of 20) on the VM; `sample` showed the main thread idle |
| open Quick Search list hides the next fields after Tab | **confirmed** | table above; unit test fails on the old picker |
| 12-unit edits too low for aqua/gen | **confirmed** (separate owner bug) | macOS and gen pixel measurements below |

## Measurements

Method: in-office wizard (HST menu dispatch). Keys are posted inside VCL with `XToolkitRobot` and timed until
`processEventsToIdle()` returns. Types: công văn, quyết định, Party thông tri. Each run: 20 Tabs on the empty form, then
15 Tabs plus digits on the filled form with a 40-paragraph body pasted. ms are median / max.

| run | Tab | keystroke |
|---|---|---|
| Linux gtk3, beta.5 ext | 3.7-4.6 / 33 | 26-28 / 64 |
| Linux gtk3, fix | 3.3-4.2 / 16 | 11-21 / 75 |
| Linux gen, fix | 2.4-2.8 / 6 | 8-10 / 32 |
| macOS 15 M1 VM, beta.5 dmg, compact | 5-22 / 240 | 14-19 / 78 |
| macOS, beta.5, preview column kept | 3-5 / 68 | 9-12 / 34 |
| macOS, fix (heights), preview kept | 3.4-8.5 / 50 | 11-18 / 50 |
| macOS, plain UNO dialog (control) | 3 / 20 | 4 / 10 |

The fix's lower keystroke medians on Linux come from the Tab order (digits land in different fields), not from a speed-up.
With xdotool real keys on Linux, beta.5 Tab took about 20 ms.

Field heights, Vietnamese text "gỵ ý Quý Ủy":

| platform | beta.5 | fix |
|---|---|---|
| macOS (19 px white box) | ink 13 rows, 0 px above, 6 below, "Ủ" hook cut | ink 15 rows, 1 above, 3 below, hook whole |
| gen 1x | 20 px field, ink 13 rows from first inner row | 26 px, ink 14 rows, 4 above |
| gtk3 1x / 2x | 34 / 68 px, centred | 36 / 72 px, centred |
| gen 2x | 36 px, fine | unchanged |

## Fix (commits on fix/nd30-field-lag)

- `fad3860` fix(nd30): one-line fields are as high as the platform draws them.
  - `dialogs.py` gets `Dialog._fit_edits()` after `createPeer`. It reads the preferred height in px (VCL includes the
    native frame), converts it to AppFont and caps it at `_room_below()`. Overlay lists don't count as room.
  - `wizard_type_picker.attach` hangs the list under the type field.
  - `wizard_nd30.py`: recipients 22→20, contact 238→236 (a full 16-unit row above the check boxes).
  - Windows (Segoe UI bound ≈ 18-22 px) and gtk3 fields already high enough keep their layout.
- `e7075d2` test(nd30): runtime check of latency and heights (`tests/runtime/check-nd30-field-switch.py`).
- `6749016` fix(nd30): Tab after a typed document type takes it and moves to the next field (picker TAB branch; "▾"
  `Tabstop=False`; Down still opens the list).
- `2855042` test(nd30): the runtime check types a document type and leaves it with Tab.

## Tests

- Unit: `test_dialogs_fit_edits.py` (6 tests) and `test_nd30_type_picker_keys.py` (4 tests). Both fail on the old code.
  The full `tests/unit` run passes: 85 files, 0 failing.
- Runtime `check-nd30-field-switch.py` (thresholds: median < 100 ms, every key < 500 ms) passes on gtk3 and gen.
- `check-nd30-type-list.py` passes on gtk3. On gen, 3 checks fail identically on the base c7baeaa (arrow click without a
  window manager), so that is not a regression.
- `check-nd30-entry.py`: 13 of 15 pass. "ribbon button opens the wizard" fails identically with the beta.5 extension: the
  ribbon pixel position is wrong in the shared instdir build, not a regression.
- macOS evidence comes from probe branch `probe/nd30-field-lag-mac` (runs 42355687203, 42359467141, 42363892790,
  42365442875; artifacts kept 7 days). It uses the beta.5 dmg from Desktop macOS run 42264935810, because the beta.5
  release is still a draft.

## Risks for the owner's R1 check (Mon 9/11)

- macOS: fields become 16 units (30 pt) with the native 21 pt frame drawn inside, so the vertical gaps look larger. The
  type list now starts about 4 units lower. Only measured on a 1x VM, so check at 2x on the M2.
- Windows: no runtime check here. The NWF bound plus text height should be ≤ 24 px, so fields keep 12 units. If a Windows
  theme or 125-150% scaling reports a taller preferred height, fields grow up to 16 units (no overlap; the unit test
  covers the room logic).
- Behaviour change: Tab from a typed query now chooses the highlighted type. Before, the list stayed open and the type
  reverted silently. The choice mirrors combo-box autocomplete; Esc still reverts.
- gen fallback: fields fill their 16-unit rows, so they touch each other.

## Cleanup

Xvfb :231 and :232 stopped. No soffice left from my scratch folders. Instdir copies deleted. Probe worktree removed;
branch `probe/nd30-field-lag-mac` stays on origin as evidence and can be deleted after review.

## Unresolved questions

- The owner's exact sequence and input method are unconfirmed (Telex IME, mouse vs Tab). Real-key, IME, accessibility-
  client and Retina paint costs were not measured on a real Mac; the VM's OS key delivery was unreliable. If the owner
  still feels lag after this build, the next step is an opt-in timing trace plus a screen recording.
- Should Tab with a query and no match keep the typed text? It currently restores the previous type.
- Should `probe/nd30-field-lag-mac` be deleted, or kept for a 2x check?

Status: DONE_WITH_CONCERNS
Summary: The "freeze" is reproduced as a focus trap (an open Quick Search list over the next fields after Tab, with the
type silently reverted) rather than latency, and beta.5 has it; the macOS/gen clipped-field bug is also confirmed in
beta.5. Both are fixed with unit and runtime tests on fix/nd30-field-lag.
Concerns/Blockers: Not verified on a real Mac at 2x or on Windows. The owner's sequence and input method are
unconfirmed, so the lag report should be re-checked with the owner on this build.
