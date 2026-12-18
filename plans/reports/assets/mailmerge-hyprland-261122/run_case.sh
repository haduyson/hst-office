#!/bin/bash
# run_case.sh <name> <xvfb WxH> [ENV=VAL ...]  -> shots/<name>.png ; one Xvfb + soffice per case, both stopped at end
W=/data/hst-agents/mailmerge-hyprland; R=$W/deb/opt/hst-office1.0; NAME=$1; GEOM=$2; shift 2
DISP=:161; PORT=22161
Xvfb $DISP -screen 0 ${GEOM}x24 -nolisten tcp >/dev/null 2>&1 & XPID=$!
sleep 1
H=$W/home-$NAME; rm -rf $H; mkdir -p $H; ln -s $W/themes $H/.themes
[ -n "$GTKFONT" ] && mkdir -p $H/.config/gtk-3.0 && printf "[Settings]\ngtk-font-name=%s\n" "$GTKFONT" > $H/.config/gtk-3.0/settings.ini
env -i PATH=/usr/bin:/bin HOME=$H DISPLAY=$DISP LANG=en_US.UTF-8 XDG_RUNTIME_DIR=$H "$@" \
  $R/program/soffice -env:UserInstallation=file://$H/profile --norestore --nologo --nodefault \
  "--accept=socket,host=127.0.0.1,port=$PORT;urp;" >$W/shots/$NAME.soffice.log 2>&1 & SPID=$!
rm -f $W/shots/$NAME.ready
$R/program/python $W/scripts/show_finish.py $R/share/extensions/hst-vietnamese-tools/python $PORT $W/shots/$NAME.ready 8 >$W/shots/$NAME.txt 2>&1 & PY=$!
for i in $(seq 90); do [ -f $W/shots/$NAME.ready ] && break; sleep 1; done
sleep 1
DISPLAY=$DISP import -window root $W/shots/$NAME-full.png
for w in $(DISPLAY=$DISP xdotool search --name "Finish" 2>/dev/null); do DISPLAY=$DISP xprop -id $w WM_CLASS WM_NAME _NET_WM_WINDOW_TYPE WM_TRANSIENT_FOR _MOTIF_WM_HINTS; done > $W/shots/$NAME.xprop
wait $PY
sleep 3
pkill -TERM -f "UserInstallation=file://$H/profile" ; sleep 2; pkill -KILL -f "UserInstallation=file://$H/profile"
kill $XPID; wait $XPID 2>/dev/null
cat $W/shots/$NAME.txt
