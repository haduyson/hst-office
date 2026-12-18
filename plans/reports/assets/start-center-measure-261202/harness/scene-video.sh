#!/bin/bash
# Side-by-side video of two installed trees on one Xvfb display (no WM, sizes through UNO):
#   bash scene-video.sh <left root> <left label> <right root> <right label> <out.mp4> [light|dark]
# Each window is 1366 x 768; the same actions run on the left window, then on the right one: hover over
# the solution cards and tiles, wheel over the Recent table, a drag resize, typing into the search field.
set -u
RA=$1; LA=$2; RB=$3; LB=$4; OUT=$5; THEME=${6:-light}
H=$(dirname "$(readlink -f "$0")"); W=/data/hst-agents/scm-linux; DOCS=$W/docs; T=$W/video-$$
D=:476; GAP=20; WIN_W=1366; WIN_H=768; SCREEN_W=$((2 * WIN_W + GAP))
mkdir -p "$T"
Xvfb $D -screen 0 ${SCREEN_W}x${WIN_H}x24 -nolisten tcp -dpi 96 > "$T/xvfb.log" 2>&1 & XV=$!
export DISPLAY=$D SAL_USE_VCLPLUGIN=gtk3 LANG=C.UTF-8 LC_ALL=C.UTF-8
sleep 1
start() { # root profile port
  "$1/opt/hst-office1.0/program/soffice" --norestore -env:UserInstallation=file://$2 \
    "--accept=socket,host=127.0.0.1,port=$3;urp;" > "$T/office-$3.log" 2>&1 &
}
seed() { # root profile port
  start "$1" "$2" "$3"; timeout 300 "$1/opt/hst-office1.0/program/python" "$H/seed.py" "$3" "$DOCS" "$THEME" > /dev/null 2>&1
  for i in $(seq 1 100); do pgrep -f "UserInstallation=file://$2" > /dev/null || break; sleep 0.2; done
}
seed "$RA" "$T/pa" 2171; seed "$RB" "$T/pb" 2172
start "$RA" "$T/pa" 2171; start "$RB" "$T/pb" 2172; sleep 14
"$RA/opt/hst-office1.0/program/python" "$H/scene-pos.py" 2171 0 0 $WIN_W $WIN_H
"$RB/opt/hst-office1.0/program/python" "$H/scene-pos.py" 2172 $((WIN_W + GAP)) 0 $WIN_W $WIN_H
xdotool mousemove 1366 700; sleep 2
ffmpeg -loglevel error -y -f x11grab -framerate 30 -video_size ${SCREEN_W}x${WIN_H} -i $D \
  -vf "drawtext=fontfile=/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf:text='$LA':x=560:y=724:fontsize=22:fontcolor=white:box=1:boxcolor=0x000000AA,drawtext=fontfile=/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf:text='$LB':x=$((WIN_W + GAP + 560)):y=724:fontsize=22:fontcolor=white:box=1:boxcolor=0x000000AA,scale=1376:-2" \
  -c:v libx264 -preset veryfast -crf 30 -pix_fmt yuv420p "$OUT" & FF=$!
sleep 1
for side in 0 1; do X0=$((side * (WIN_W + GAP)))
  # hover: the six solution cards, the three tiles, three Recent rows
  for xy in "80 460" "212 460" "80 550" "212 550" "80 640" "212 640" "445 263" "680 263" "915 263" "700 431" "700 483" "700 535"; do
    set -- $xy; xdotool mousemove $((X0 + $1)) $2; sleep 0.35; done
done
for side in 0 1; do X0=$((side * (WIN_W + GAP)))
  xdotool mousemove $((X0 + 700)) 560; sleep 0.3
  for k in $(seq 1 8); do xdotool click 5; sleep 0.12; done; for k in $(seq 1 8); do xdotool click 4; sleep 0.12; done
done
for side in 0 1; do X0=$((side * (WIN_W + GAP))); R=$([ $side = 0 ] && echo "$RA" || echo "$RB"); P=$((2171 + side))
  xdotool mousemove $((X0 + 1300)) 740
  "$R/opt/hst-office1.0/program/python" "$H/scene-pos.py" $P $X0 0 $WIN_W $WIN_H 20 -12 -6
  sleep 0.5
  "$R/opt/hst-office1.0/program/python" "$H/scene-pos.py" $P $X0 0 $((WIN_W - 240)) $((WIN_H - 120)) 20 12 6
  sleep 0.5
done
for side in 0 1; do X0=$((side * (WIN_W + GAP)))
  xdotool mousemove $((X0 + 600)) 163 click 1; sleep 1.0
  xdotool type --delay 110 "báo cáo"; sleep 1.2
  xdotool key ctrl+a BackSpace; sleep 0.6
done
sleep 1; kill -INT $FF; wait $FF
for p in 2171 2172; do timeout 60 "$RA/opt/hst-office1.0/program/python" /home/wt/sc-layout/scripts/perf/startup-quit-office.py $p > /dev/null 2>&1; done
sleep 2; pkill -TERM -f "UserInstallation=file://$T/p" ; sleep 1; kill $XV; rm -rf "$T"
