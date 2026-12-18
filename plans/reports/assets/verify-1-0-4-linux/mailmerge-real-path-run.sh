#!/bin/bash
# run.sh <name> <WxH> [ENV=VAL ...]: real Dialog.execute path (FinishDialog.run) on one private Xvfb and soffice.
D=/data/hst-agents/verify-1-0-4-linux/dev; R=$D/deb/opt/hst-office1.0; EXT=$R/share/extensions/hst-vietnamese-tools/python; S=$D/real
NAME=$1; GEOM=$2; shift 2; DISP=:163; PORT=22163; H=$S/home-$NAME; OUT=$S/shots
rm -rf $H; mkdir -p $H/.config/gtk-3.0
Xvfb $DISP -screen 0 ${GEOM}x24 -nolisten tcp >/dev/null 2>&1 & XPID=$!
sleep 1
[ -n "$GTKFONT" ] && printf "[Settings]\ngtk-font-name=%s\n" "$GTKFONT" > $H/.config/gtk-3.0/settings.ini
env -i PATH=/usr/bin:/bin HOME=$H DISPLAY=$DISP LANG=en_US.UTF-8 XDG_RUNTIME_DIR=$H "$@" \
  $R/program/soffice -env:UserInstallation=file://$H/profile --norestore --nologo --nodefault \
  "--accept=socket,host=127.0.0.1,port=$PORT;urp;" >$OUT/$NAME.soffice.log 2>&1 &
timeout 240 $R/program/python $S/show_dialogs.py $EXT $PORT $OUT/$NAME $DISP finish > $OUT/$NAME.txt 2>&1
sleep 2; DISPLAY=$DISP import -window root $OUT/$NAME-full.png
pkill -TERM -f "UserInstallation=file://$H/profile"; sleep 2; pkill -KILL -f "UserInstallation=file://$H/profile"
kill $XPID; wait $XPID 2>/dev/null; rm -rf $H
cat $OUT/$NAME.txt | grep -v platform | head -40
