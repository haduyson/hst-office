#!/bin/bash
# Same measurement for any installed tree: bash scene-compare.sh <root dir> <out dir> <light|dark>
# Linux gtk3 on Xvfb :471 (no WM; sizes through UNO). Hover and wheel: CPU of soffice.bin (10 ms ticks,
# summed over many events) and XDamage area per single event; resize: CPU per 20 steps; RSS; screenshots.
set -u
R=$1; O=$2; THEME=$3; P=$R/opt/hst-office1.0/program; H=$(dirname "$(readlink -f "$0")")
B=/data/hst-agents/scm-linux/bin; PROF=$O/profile; DOCS=/data/hst-agents/scm-linux/docs
mkdir -p $O; rm -rf $PROF
export DISPLAY=:471 SAL_USE_VCLPLUGIN=gtk3 LANG=C.UTF-8 LC_ALL=C.UTF-8
QUIT=/home/wt/sc-layout/scripts/perf/startup-quit-office.py
start() {
  $P/soffice --norestore -env:UserInstallation=file://$PROF "--accept=socket,host=127.0.0.1,port=2151;urp;" >> $O/soffice.log 2>&1 &
}
stop() {
  timeout 60 $P/python $QUIT 2151 >/dev/null 2>&1; sleep 2
  pkill -TERM -f "soffice.bin -env:UserInstallation=file://$PROF" ; sleep 1; true
}
# seed the profile: theme, 40 recent files (2 pinned)
start; timeout 300 $P/python $H/seed.py 2151 $DOCS $THEME > $O/seed.log 2>&1; sleep 3
pkill -TERM -f "soffice.bin -env:UserInstallation=file://$PROF"
for i in $(seq 1 100); do pgrep -f "soffice.bin -env:UserInstallation=file://$PROF" >/dev/null || break; sleep 0.2; done; sleep 1
# start-up: time to the first window wider than 1000 px (the splash is narrower)
t0=$(date +%s.%N); start
for i in $(seq 1 400); do
  for w in $(xdotool search --onlyvisible --name "HST Office" 2>/dev/null); do
    eval $(xdotool getwindowgeometry --shell $w 2>/dev/null); [ "${WIDTH:-0}" -gt 1000 ] && break 2; done; sleep 0.025; done
t1=$(date +%s.%N); echo "startup_window_s: $(echo "$t1-$t0" | bc)"
sleep 6; PID=$(pgrep -f "soffice.bin -env:UserInstallation=file://$PROF" | head -1)
cpu() { awk '{print ($14+$15)*10}' /proc/$PID/stat; }
mem() { grep -E "VmRSS|RssAnon" /proc/$PID/status | tr -s ' ' | tr '\n' ' '; }
$P/python $H/resize.py 2151 $PID size 1366 741 > /dev/null; xdotool mousemove 1360 735; sleep 1.5
import -window root -crop 1366x741+0+0 $O/start-center-$THEME-1366x741.png
echo "mem_idle: $(mem)"
echo -n "idle_3s_damage: "; $B/damage-count 3
# single hovers: a solution card, a tile, a recent row (in, then out); damage of each
for xy in "80 460" "445 263" "800 535"; do set -- $xy; xdotool mousemove 1360 735; sleep 0.6
  ( $B/damage-count 0.6 > $O/d-in.json ) & D=$!; sleep 0.1; xdotool mousemove $1 $2; wait $D
  ( $B/damage-count 0.6 > $O/d-out.json ) & D=$!; sleep 0.1; xdotool mousemove 1360 735; wait $D
  echo "hover $1,$2 in: $(cat $O/d-in.json) out: $(cat $O/d-out.json)"; done
# 40 hover changes over cards, tiles and rows: CPU
xdotool mousemove 1360 735; sleep 0.5; c0=$(cpu)
for k in 1 2 3 4; do for xy in "80 460" "212 460" "80 550" "212 550" "80 640" "212 640" "445 263" "680 263" "915 263" "800 535"; do xdotool mousemove $xy; sleep 0.18; done; done
xdotool mousemove 1360 735; sleep 0.5; c1=$(cpu); echo "hover_40_changes_cpu_ms: $((c1-c0))"
# wheel over the recent table: one notch damage, then 12 notches CPU
xdotool mousemove 800 600; sleep 0.6
( $B/damage-count 0.6 > $O/d-wheel.json ) & D=$!; sleep 0.1; xdotool click 5; wait $D; echo "wheel_1_damage: $(cat $O/d-wheel.json)"
xdotool click 4; sleep 0.5; c0=$(cpu)
for k in $(seq 1 6); do xdotool click 5; sleep 0.15; done; for k in $(seq 1 6); do xdotool click 4; sleep 0.15; done
sleep 0.3; c1=$(cpu); echo "wheel_12_notches_cpu_ms: $((c1-c0))"
# resize: 20 steps from 1900 and from 1250
echo "resize: $($P/python $H/resize.py 2151 $PID steps)"
echo "mem_after: $(mem)"
$P/python $H/resize.py 2151 $PID size 1920 1050 > /dev/null; xdotool mousemove 1910 1040; sleep 1.5
import -window root -crop 1920x1050+0+0 $O/start-center-$THEME-1920x1050.png
# a hovered solution card, close up
$P/python $H/resize.py 2151 $PID size 1366 741 > /dev/null; xdotool mousemove 80 460; sleep 1
import -window root -crop 420x330+0+390 $O/start-center-$THEME-card-hover.png
xdotool mousemove 1360 735
stop
