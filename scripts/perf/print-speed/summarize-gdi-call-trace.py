#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""Summarises a gdi_call_tracer.py CSV: totals of top-level calls per function, and a per-page timeline."""
import collections, csv, sys
rows = []
for line in open(sys.argv[1], encoding="utf-8", errors="replace"):
    line = line.rstrip("\n")
    if line.startswith("#"):
        print(line); continue
    parts = line.split(",", 7)
    if len(parts) < 7 or parts[0] == "t_s": continue
    rows.append((float(parts[0]), int(parts[1]), int(parts[2]), parts[3], float(parts[4]), parts[5], parts[6], parts[7] if len(parts) > 7 else ""))
rows.sort()
start = next((r[0] for r in rows if r[3] == "StartDocW"), None)
end = next((r[0] + r[4] / 1000 for r in rows if r[3] == "EndDoc"), None)
print(f"StartDocW at {start}, EndDoc returns at {end}")
for label, sel in (("whole run", rows), ("inside job (StartDocW..EndDoc)", [r for r in rows if start and start <= r[0] <= end])):
    tot = collections.defaultdict(lambda: [0, 0.0]); 
    for r in sel:
        if r[2] == 0: tot[(r[3], r[6].split("+")[0])][0] += 1; tot[(r[3], r[6].split("+")[0])][1] += r[4]
    print(f"-- top-level calls, {label}")
    for k, v in sorted(tot.items(), key=lambda kv: -kv[1][1]): print(f"  {k[0]:22s} from {k[1]:28s} n={v[0]:5d} total={v[1]:9.1f} ms avg={v[1]/v[0]:8.2f}")
if "-t" in sys.argv:
    print("-- timeline (top-level, job only; gaps = time outside traced calls)")
    prev = None
    for r in rows:
        if r[2] or not start or r[0] < start - 0.5: continue
        if r[3] in ("StartPage", "EndPage", "ResetDCW", "StartDocW", "EndDoc", "CreateDCW") or r[4] > 50:
            gap = f"gap {1000*(r[0]-prev):8.1f}" if prev else ""
            print(f"  {r[0]:9.3f} {r[3]:20s} {r[4]:9.1f} ms  {gap}  {r[7][:90]}")
            prev = r[0] + r[4] / 1000
