#!/usr/bin/env bash
# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
# macOS Start Center title bar probe: start-center-titlebar-probe.sh <HSTOffice_*.dmg> <out-dir>
# Starts the app like a user (LaunchServices, Start Center first) and runs start-center-titlebar-probe.py: the own
# title row, light and dark, dragging and double-clicking the row (cliclick), native full screen in and out, and
# documents opened from the Start Center (a second start: one opened from a full screen Start Center). The runner's dark mode is set back to light at the end. Evidence only:
# summary.md lists the RESULT lines; a failed check never fails the probe.
set -Eeuo pipefail
[ $# -eq 2 ] || { echo "usage: $0 <dmg> <out-dir>" >&2; exit 64; }
dmg="$1"; out="$2"; here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=scripts/macos/probe-lib.sh
. "$here/probe-lib.sh"
mkdir -p "$out"; work="$(mktemp -d)"; mnt="$work/mnt"; mkdir -p "$mnt"
hdiutil attach -readonly -nobrowse -noautoopen -mountpoint "$mnt" "$dmg" >/dev/null
ditto "$mnt/HST Office.app" "$work/HST Office.app"; hdiutil detach "$mnt" >/dev/null
app="$work/HST Office.app"
xattr -dr com.apple.quarantine "$app" 2>/dev/null || true
bash "$here/adhoc-sign.sh" "$app" >"$out/adhoc-sign.log" 2>&1 || true
/usr/libexec/PlistBuddy -c 'Print :CFBundleShortVersionString' "$app/Contents/Info.plist" >"$out/version.txt" || true
brew list cliclick >/dev/null 2>&1 || brew install cliclick >"$out/brew-cliclick.log" 2>&1 || true
py="$(find "$app/Contents" -path '*bin/python3*' -type f -perm -u+x ! -name '*-config' | head -1)"
pyuno="$(find "$app/Contents" -name 'pyuno*.so' -o -name 'pyuno*.dylib' | head -1)"
pyhome="$(dirname "$pyuno")"
{ sw_vers; defaults read -g AppleActionOnDoubleClick 2>/dev/null || echo "AppleActionOnDoubleClick unset"; } \
  >"$out/runner.txt" 2>&1 || true
: >"$out/summary.md"
profile="$work/profile"; mkdir -p "$profile/user"
# no welcome dialog (modal, it would cover the Start Center), no tip of the day
cat >"$profile/user/registrymodifications.xcu" <<'XCU'
<?xml version="1.0" encoding="UTF-8"?>
<oor:items xmlns:oor="http://openoffice.org/2001/registry" xmlns:xs="http://www.w3.org/2001/XMLSchema" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">
<item oor:path="/org.hasontech.hstoffice.Welcome"><prop oor:name="Shown" oor:op="fuse"><value>true</value></prop></item>
<item oor:path="/org.openoffice.Office.Common/Misc"><prop oor:name="ShowTipOfTheDay" oor:op="fuse"><value>false</value></prop></item>
</oor:items>
XCU
init_profile "$app" "$profile"
restore() {
  osascript -e 'tell application "System Events" to tell appearance preferences to set dark mode to false' \
    >/dev/null 2>&1 || true
  pkill -x soffice 2>/dev/null || true; sleep 3; pkill -9 -x soffice 2>/dev/null || true
}
trap restore EXIT
for mode in main full-screen-open; do
  dir="$out"; [ "$mode" = main ] || { dir="$out/$mode"; mkdir -p "$dir"; }
  env -u URE_BOOTSTRAP -u PYTHONPATH -u PYTHONHOME open -n -a "$app" --args --norestore \
    "-env:UserInstallation=file://$profile" "--accept=pipe,name=hsttitlebar;urp;"
  pid=""
  for _ in $(seq 1 60); do pid="$(pgrep -n -x soffice || true)"; [ -n "$pid" ] && break; sleep 1; done
  if [ -z "$pid" ]; then echo "- $mode: no soffice" >>"$out/summary.md"; continue; fi
  sleep 12; pid="$(pgrep -n -x soffice || echo "$pid")"
  close_welcome "$pid" "$dir/welcome-osascript.log"
  URE_BOOTSTRAP="vnd.sun.star.pathname:$app/Contents/Resources/fundamentalrc" PYTHONPATH="$app/Contents/Resources:$pyhome" \
    perl -e 'alarm 600; exec @ARGV' "$py" "$here/start-center-titlebar-probe.py" "$pid" "$dir" hsttitlebar "$profile" \
    "$mode" >"$dir/driver.log" 2>&1 || echo "driver exit $?" >>"$dir/driver.log"
  screencapture -x "$dir/titlebar-99-end.png" || true
  grep -E '^RESULT ' "$dir/driver.log" | sed -E 's/^RESULT /- /' >>"$out/summary.md" || echo "- $mode: no result" >>"$out/summary.md"
  pkill -x soffice 2>/dev/null || true; sleep 3; pkill -9 -x soffice 2>/dev/null || true; sleep 2
done
cat "$out/summary.md"
