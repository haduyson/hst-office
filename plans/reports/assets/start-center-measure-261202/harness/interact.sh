#!/bin/bash
# Linux gtk3 (Xvfb :471): Start Center repaint counts (XDamage), CPU and memory of soffice.bin, perf profile of a sweep.
set -u
L=/data/hst-agents/scm-linux; P=$L/root/opt/hst-office1.0/program; S=$(dirname "$0"); O=$L/interact-$1; mkdir -p $O
export DISPLAY=:471 SAL_USE_VCLPLUGIN=gtk3 LANG=C.UTF-8 LC_ALL=C.UTF-8
$P/soffice --norestore -env:UserInstallation=file://$L/profile "--accept=socket,host=127.0.0.1,port=2151;urp;" > $O/soffice.log 2>&1 &
for i in $(seq 1 120); do W=$(xdotool search --onlyvisible --name "HST Office" 2>/dev/null | head -1); [ -n "$W" ] && break; sleep 0.25; done
PID=$(pgrep -f "soffice.bin -env:UserInstallation=file://$L/profile" | head -1)
echo "win=$W pid=$PID"
xdotool windowmove $W 0 0 windowsize $W 1920 1080; sleep 6
cpu() { awk '{print ($14+$15)*10}' /proc/$PID/stat; }   # ms (CLK_TCK 100)
mem() { grep -E "VmRSS|RssAnon|RssFile" /proc/$PID/status | tr -s ' ' | tr '\n' ' '; }
echo "mem_idle: $(mem)"
xdotool mousemove 1900 1070; sleep 1
import -window root $O/start-center-1920.png
echo -n "idle_3s: "; $S/damage-count 3
# sweep: zig-zag across the canvas, 3 px every 4 ms, 4 s
sweep() { for row in 0 1 2 3 4 5; do y=$((90 + row*160)); for x in $(seq 20 6 1900); do xdotool mousemove $x $y; sleep 0.004; done; done; }
c0=$(cpu); ( $S/damage-count 6 > $O/sweep-damage.json ) & D=$!
perf record -F 1999 -p $PID -o $O/perf-sweep.data -- sleep 5.5 > /dev/null 2>&1 & PR=$!
t0=$(date +%s.%N); sweep; t1=$(date +%s.%N); wait $D; wait $PR; c1=$(cpu)
echo "sweep: secs=$(echo "$t1-$t0"|bc) cpu_ms=$((c1-c0)) damage=$(cat $O/sweep-damage.json)"
# single hover transitions: menu item and a solution card, 10 times each, damage per transition
for spot in "150 200" "130 560"; do set -- $spot; xdotool mousemove 1900 1070; sleep 0.5
  ( $S/damage-count 5 > $O/hover-$1-$2.json ) & D=$!; c0=$(cpu)
  for k in $(seq 1 10); do xdotool mousemove $1 $2; sleep 0.2; xdotool mousemove 1900 1070; sleep 0.2; done
  wait $D; c1=$(cpu); echo "hover $1,$2 x10 in+out: cpu_ms=$((c1-c0)) damage=$(cat $O/hover-$1-$2.json)"; done
# wheel over the recent table, 12 notches
xdotool mousemove 900 800; sleep 0.5; ( $S/damage-count 4 > $O/wheel.json ) & D=$!; c0=$(cpu)
for k in $(seq 1 6); do xdotool click 5; sleep 0.15; done; for k in $(seq 1 6); do xdotool click 4; sleep 0.15; done
wait $D; c1=$(cpu); echo "wheel 12 notches: cpu_ms=$((c1-c0)) damage=$(cat $O/wheel.json)"
# resize: 20 steps of 20 px, 30 ms apart, wide then narrow
for range in "1900 -20" "1250 -20"; do set -- $range; xdotool windowsize $W $1 1000; sleep 1.5
  ( $S/damage-count 3 > $O/resize-$1.json ) & D=$!; c0=$(cpu)
  perf record -F 1999 -p $PID -o $O/perf-resize-$1.data -- sleep 2 > /dev/null 2>&1 & PR=$!
  w=$1; for k in $(seq 1 20); do w=$((w+$2)); xdotool windowsize $W $w $((1000 - k*10)); sleep 0.03; done
  wait $D; wait $PR; c1=$(cpu); echo "resize from $1 20 steps: cpu_ms=$((c1-c0)) damage=$(cat $O/resize-$1.json)"; done
echo "mem_after: $(mem)"
xdotool windowsize $W 1366 741; sleep 2; import -window root $O/start-center-1366.png
timeout 60 $P/python /home/wt/sc-measure/scripts/perf/startup-quit-office.py 2151 >/dev/null 2>&1
sleep 3; pkill -TERM -f "soffice.bin -env:UserInstallation=file://$L/profile"; true
