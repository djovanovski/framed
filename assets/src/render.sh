#!/bin/sh
# render.sh <html> <width> <height> <out.png> : renders in a taller window, then crops, so nothing is cut off
C="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"; T=$(mktemp -d)
"$C" --headless=new --disable-gpu --hide-scrollbars --force-device-scale-factor=1 --allow-file-access-from-files --default-background-color=00000000 --user-data-dir="$T" --virtual-time-budget=4000 --window-size=$2,$(($3+200)) --screenshot="$T/big.png" "file://$1" >/dev/null 2>&1
ffmpeg -y -loglevel error -i "$T/big.png" -vf "crop=$2:$3:0:0" -frames:v 1 -pix_fmt rgba "$4"
