#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""Enforce the 199-line limit on authored Python changed since the branch's upstream base (CEILINGS: frozen files)."""
import argparse
import os
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
LIMIT = 199
# Files over the limit that 1.0.6 changed, frozen at their 1.0.6 length (newline count + 1): they may shrink, never
# grow. Split them in 1.0.7 (plans/261205-2010-hst-office-1-0-6/plan.md), then drop the entry.
CEILINGS = {
    'scripts/patches/ribbon_v3_tree_check.py': 203,
    'scripts/templates/official.py': 308,
}


def changed(root, base):
    def git(*args):
        return subprocess.check_output(['git', *args], cwd=root, text=True).splitlines()
    if base is None:
        event_base = os.environ.get('HST_AUTHORING_BASE', '')
        base = event_base if event_base and set(event_base) != {'0'} else git('merge-base', 'HEAD', 'origin/main')[0]
        if base == git('rev-parse', 'HEAD')[0]:
            base = git('rev-parse', 'HEAD^')[0]
    return sorted(set(git('diff', '--name-only', '--diff-filter=ACMR', base, '--', '*.py')
                      + git('ls-files', '--others', '--exclude-standard', '--', '*.py')))


def check(root, base=None):
    names = changed(root, base)
    failures = [name for name in names
                if (root / name).is_file() and (root / name).read_text().count('\n') + 1 > CEILINGS.get(name, LIMIT)]
    for name in failures:
        print(f'FAIL exceeds {CEILINGS.get(name, LIMIT)} lines:', name)
    print(f'Authored Python: {len(names)} files checked, {len(failures)} failures.')
    return bool(failures)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base', help='explicit comparison revision; default: merge-base with origin/main')
    args = parser.parse_args()
    return check(ROOT, args.base)


if __name__ == '__main__':
    raise SystemExit(main())
