#!/bin/bash
# run_dialogs.sh <name> <ext python dir> <WxH> [ENV=VAL ...]; CASES and GTKFONT, SHOT_SCALE from the environment.
# One Xvfb (:163) and one soffice (port 22163) per run, both stopped at the end.
W=/data/hst-agents/mailmerge-hyprland; R=$W/deb/opt/hst-office1.0; S=$(dirname "$0"); NAME=$1; EXT=$2; GEOM=$3; shift 3
OUT=$S/shots; mkdir -p $OUT; DISP=:163; PORT=22163
Xvfb $DISP -screen 0 ${GEOM}x24 -nolisten tcp >/dev/null 2>&1 & XPID=$!
sleep 1
H=$S/home-$NAME; rm -rf $H; mkdir -p $H; ln -s $W/themes $H/.themes
[ -n "$GTKFONT" ] && mkdir -p $H/.config/gtk-3.0 && printf "[Settings]\ngtk-font-name=%s\n" "$GTKFONT" > $H/.config/gtk-3.0/settings.ini
env -i PATH=/usr/bin:/bin HOME=$H DISPLAY=$DISP LANG=en_US.UTF-8 XDG_RUNTIME_DIR=$H "$@" \
  $R/program/soffice -env:UserInstallation=file://$H/profile --norestore --nologo --nodefault \
  "--accept=socket,host=127.0.0.1,port=$PORT;urp;" >$OUT/$NAME.soffice.log 2>&1 &
SHOT_SCALE=${SHOT_SCALE:-1} timeout 300 $R/program/python $S/show_dialogs.py $EXT $PORT $OUT/$NAME $DISP $CASES >$OUT/$NAME.txt 2>&1
sleep 2
pkill -TERM -f "UserInstallation=file://$H/profile"; sleep 2; pkill -KILL -f "UserInstallation=file://$H/profile"
kill $XPID; wait $XPID 2>/dev/null
rm -rf $H
cat $OUT/$NAME.txt
