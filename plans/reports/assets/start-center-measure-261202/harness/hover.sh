#!/bin/bash
L=/data/hst-agents/scm-linux; P=$L/root/opt/hst-office1.0/program; S=$(dirname "$0"); O=$L/hover; mkdir -p $O
export DISPLAY=:471 SAL_USE_VCLPLUGIN=gtk3 LANG=C.UTF-8 LC_ALL=C.UTF-8
$P/soffice --norestore -env:UserInstallation=file://$L/profile "--accept=socket,host=127.0.0.1,port=2151;urp;" > $O/soffice.log 2>&1 &
sleep 12; PID=$(pgrep -f "soffice.bin -env:UserInstallation=file://$L/profile" | head -1)
xdotool mousemove 1800 150; sleep 1
echo "--- one hover in (solution card AIOS) and out"
V=1 $S/damage-verbose 1.5 & D=$!; sleep 0.3; xdotool mousemove 130 510; sleep 0.5; xdotool mousemove 1800 150; wait $D
echo "--- one hover in (recent row 3)"
V=1 $S/damage-verbose 1.2 & D=$!; sleep 0.3; xdotool mousemove 800 585; sleep 0.5; xdotool mousemove 1800 150; wait $D
echo "--- one wheel notch on recent"
xdotool mousemove 800 700; sleep 0.6; V=1 $S/damage-verbose 1.2 & D=$!; sleep 0.3; xdotool click 5; wait $D
xdotool click 4; xdotool mousemove 1800 150; sleep 0.5
echo "--- perf: 40 hover transitions over 6 solution cards and 3 tiles"
cpu() { awk '{print ($14+$15)*10}' /proc/$PID/stat; }
perf record -F 2999 -g -p $PID -o $O/perf-hover.data -- sleep 9 >/dev/null 2>&1 & PR=$!
c0=$(cpu); sleep 0.2
for k in 1 2 3 4; do for xy in "130 510" "265 510" "130 600" "265 600" "130 690" "265 690" "570 313" "960 313" "1340 313" "800 585"; do xdotool mousemove $xy; sleep 0.18; done; done
c1=$(cpu); echo "cpu_ms for 40 hover changes (each also unhovers the previous): $((c1-c0))"
wait $PR
grep -E "VmRSS|RssAnon" /proc/$PID/status
timeout 60 $P/python /home/wt/sc-measure/scripts/perf/startup-quit-office.py 2151 >/dev/null 2>&1; sleep 3
pkill -TERM -f "soffice.bin -env:UserInstallation=file://$L/profile"; true
