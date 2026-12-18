# Phase 01: Machine-readable parity spec

**Effort:** 4–5 days · **Stream:** B (content) · **Depends on:** 00

## Context
`gap-inventory.md` is the human-readable inventory. Both the scorecard and the content phases
(07–09) need one source of truth they can check against.

## Files
- Create `data/ribbon/office-parity.json`. Per app and tab, it lists the groups in Office order.
  For each command it records: Office label (vi and en), group, status, UNO command, target HST
  tab and group, launcher yes/no, keytip, `feasible` (false = no UNO command), and `verified`
  (source URL or `UNVERIFIED`).
- Create `scripts/ribbon/check-office-parity.py`. It reads the spec and the patched `notebookbar.ui`
  and reports present, missing and elsewhere statuses offline, for CI.
- Create `tests/unit/test_check_office_parity.py`.
- Edit `scripts/ci-quality.sh`: add the offline check in non-strict mode (report only) until
  phase 11, then make it strict.

## Steps
1. Convert `gap-inventory.md` into JSON. Feasibility comes from the slot list: the `.sdi` slot names
   plus `*Commands.xcu`. The recipe is in gap-inventory § Method.
2. Each Office command gets exactly one target slot in HST. The status `infeasible` needs the reason.
3. The offline check parses the `.ui` exactly as gap-inventory § Method does, so the offline
   statuses match the runtime ones from phase 00.

## Validation
- The offline report reproduces the status counts in `gap-inventory.md` for the baseline tree.
- The unit tests cover parsing, menus counted as "elsewhere", and hidden items.

## Rollback
- New files only. Revert the commit and remove the line from `ci-quality.sh`.
