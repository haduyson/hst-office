#!/bin/bash
# Insert a picture through the HST ribbon: click the page, Chèn tab > Ảnh, type the path, Enter.
export DISPLAY=:47
c(){ xdotool mousemove $1 $2; sleep 0.4; xdotool click 1; sleep ${3:-0.8}; }
c 700 900 0.6
c 613 17 1.2
c 200 56 2.5
c 670 573 0.4
xdotool type --delay 15 "$1"; xdotool key Return; sleep 2.5
