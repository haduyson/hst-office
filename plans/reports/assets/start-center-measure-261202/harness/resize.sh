#!/bin/bash
L=/data/hst-agents/scm-linux; P=$L/root/opt/hst-office1.0/program; S=$(dirname "$0"); O=$L/resize; mkdir -p $O
export DISPLAY=:471 SAL_USE_VCLPLUGIN=gtk3 LANG=C.UTF-8 LC_ALL=C.UTF-8
$P/soffice --norestore -env:UserInstallation=file://$L/profile "--accept=socket,host=127.0.0.1,port=2151;urp;" > $O/soffice.log 2>&1 &
sleep 12; PID=$(pgrep -f "soffice.bin -env:UserInstallation=file://$L/profile" | head -1)
$S/damage-count 12 > $O/damage.json & D=$!
perf record -F 2999 -g -p $PID -o $O/perf-resize.data -- sleep 11 >/dev/null 2>&1 & PR=$!
$P/python $S/resize.py 2151 $PID steps; wait $D; wait $PR; echo "damage $(cat $O/damage.json)"
$P/python $S/resize.py 2151 $PID size 1366 741; xdotool mousemove 1360 735; sleep 1; import -window root -crop 1366x741+0+0 $O/start-center-light-1366x741.png
$P/python $S/resize.py 2151 $PID size 1920 1050; sleep 1; import -window root -crop 1920x1050+0+0 $O/start-center-light-1920x1050.png
timeout 60 $P/python /home/wt/sc-measure/scripts/perf/startup-quit-office.py 2151 >/dev/null 2>&1; sleep 3
pkill -TERM -f "soffice.bin -env:UserInstallation=file://$L/profile"; true
