#!/usr/bin/env bash
# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
# Download the HST Office dmg a macOS probe workflow tests, for the architecture of the runner it runs on.
#   fetch-probe-dmg.sh <arch arm64|x86_64> <out-dir> <run-id|""> <tag> [signed-first]
# With a run id: the artifact hst-office-macos-<arch>-dmg-<run-id> of that desktop-macos run; with "signed-first"
# the signed artifact (sign job) is taken when the run has one. Without a run id: the release <tag>'s
# HSTOffice_*_macOS_<arch>.dmg. Fails when the runner is not natively <arch> (an x86_64 probe under Rosetta on an
# arm64 runner would prove nothing) or when the download does not leave exactly one dmg. Needs GH_TOKEN and
# GITHUB_REPOSITORY; the job needs actions: read for a run artifact.
set -Eeuo pipefail
if [ $# -lt 4 ] || [ $# -gt 5 ]; then echo "usage: $0 <arm64|x86_64> <out-dir> <run-id|\"\"> <tag> [signed-first]" >&2; exit 64; fi
arch="$1"; out="$2"; run="$3"; tag="$4"; mode="${5:-}"
[[ "$arch" =~ ^(arm64|x86_64)$ ]] || { echo "bad arch: $arch" >&2; exit 64; }
[ -z "$run" ] || [[ "$run" =~ ^[0-9]+$ ]] || { echo "bad run id" >&2; exit 64; }
[ -n "$run" ] || [[ "$tag" =~ ^v[0-9A-Za-z.+-]+$ ]] || { echo "bad tag" >&2; exit 64; }
[ -z "$mode" ] || [ "$mode" = signed-first ] || { echo "bad mode: $mode" >&2; exit 64; }

host="$(uname -m)"
translated="$(sysctl -n sysctl.proc_translated 2>/dev/null || echo 0)"
echo "runner: macOS $(sw_vers -productVersion) $host (translated=$translated); dmg arch: $arch"
if [ "$host" != "$arch" ] || [ "$translated" = 1 ]; then echo "runner is $host (translated=$translated), not native $arch" >&2; exit 1; fi

mkdir -p "$out"
if [ -n "$run" ]; then
  artifact="hst-office-macos-$arch-dmg-$run"
  if [ "$mode" = signed-first ]; then
    signed="hst-office-macos-$arch-dmg-signed-$run"
    count="$(gh api "repos/$GITHUB_REPOSITORY/actions/runs/$run/artifacts" --paginate \
      --jq ".artifacts[] | select(.name == \"$signed\" and .expired == false) | .id" | wc -l | tr -d ' ')"
    if [ "$count" = 1 ]; then artifact="$signed"; else echo "::warning::run $run has no signed $arch dmg: probing the unsigned one"; fi
  fi
  echo "artifact: $artifact"
  gh run download "$run" --repo "$GITHUB_REPOSITORY" --name "$artifact" --dir "$out"
else
  gh release download "$tag" --repo "$GITHUB_REPOSITORY" --pattern "HSTOffice_*_macOS_$arch.dmg" --dir "$out"
fi
count="$(find "$out" -name '*.dmg' | wc -l | tr -d ' ')"
[ "$count" = 1 ] || { echo "expected one dmg, found $count" >&2; exit 1; }
find "$out" -name '*.dmg' -exec ls -l {} \;
