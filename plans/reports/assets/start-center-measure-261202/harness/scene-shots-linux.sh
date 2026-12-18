#!/bin/bash
# Start Center screenshots of an installed tree on Xvfb (gtk3, no WM): light and dark, 100 % and 125 %
# (96 and 120 DPI), the window 1366 x 768, at rest and with a solution card hovered.
#   bash scene-shots-linux.sh <root> <label> <out dir>
set -u
R=$1; LABEL=$2; O=$3; H=$(dirname "$(readlink -f "$0")"); W=/data/hst-agents/scm-linux; DOCS=$W/docs
P=$R/opt/hst-office1.0/program; D=:477; mkdir -p "$O"
for DPI in 96 120; do
  PCT=$((DPI * 100 / 96))
  Xvfb $D -screen 0 1366x768x24 -nolisten tcp -dpi $DPI > /dev/null 2>&1 & XV=$!; sleep 1
  echo "Xft.dpi: $DPI" | DISPLAY=$D xrdb -merge
  for THEME in light dark; do
    PROF=$W/shots-$LABEL-$DPI-$THEME; rm -rf "$PROF"
    export DISPLAY=$D SAL_USE_VCLPLUGIN=gtk3 LANG=C.UTF-8 LC_ALL=C.UTF-8 SAL_FORCEDPI=$DPI
    if [ $THEME = dark ]; then export GTK_THEME=Adwaita:dark; else unset GTK_THEME; fi
    "$P/soffice" --norestore -env:UserInstallation=file://$PROF "--accept=socket,host=127.0.0.1,port=2181;urp;" > /dev/null 2>&1 &
    timeout 300 "$P/python" "$H/seed.py" 2181 "$DOCS" "$THEME" > /dev/null 2>&1
    for i in $(seq 1 100); do pgrep -f "UserInstallation=file://$PROF" > /dev/null || break; sleep 0.2; done
    "$P/soffice" --norestore -env:UserInstallation=file://$PROF "--accept=socket,host=127.0.0.1,port=2181;urp;" > /dev/null 2>&1 &
    sleep 14
    "$P/python" "$H/scene-pos.py" 2181 0 0 1366 768; xdotool mousemove 1360 760; sleep 2
    import -window root "$O/linux-$LABEL-$THEME-$PCT.png"
    xdotool mousemove $((80 * DPI / 96)) $((460 * DPI / 96)); sleep 1
    import -window root "$O/linux-$LABEL-$THEME-$PCT-hover.png"
    timeout 60 "$P/python" /home/wt/sc-layout/scripts/perf/startup-quit-office.py 2181 > /dev/null 2>&1; sleep 2
    pkill -TERM -f "UserInstallation=file://$PROF"; sleep 1; rm -rf "$PROF"
  done
  kill $XV; sleep 1
done
