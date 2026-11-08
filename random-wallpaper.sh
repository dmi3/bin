#!/bin/bash

#  Decription
#  ----------
#  Sets the wallpaper, randomly selecting one from a folder. If the wallpaper is smaller than the screen, it also changes the surrounding area to a color that matches the wallpaper's palette.

#  Author: Dmitry (http://dmi3.net)
#  Source: https://github.com/dmi3/bin

#  Instalation
#  -----------
#      sudo apt-get install nitrogen coreutils

#  Usage
#  -----
#  * Put some nice pictures in ~/wallpapers/
#  * Call this script by cron, on login or unlock
#  * If you want fixed background color - put one in ~/wallpapers/bg_color


export DISPLAY=":0"

DIRECTORY=~/wallpapers/

if [ ! -d "$DIRECTORY" ]; then
  echo "Directory does not exist: $DIRECTORY"
  exit 1
fi

WALL=$DIRECTORY/$(ls ~/wallpapers/ | shuf -n1)

if [ -f "$DIRECTORY/bg_color" ]; then
    COLOR=$(<"$DIRECTORY/bg_color")
else
    COLOR=$(convert "$WALL[0]" -resize 100x100\! \( -clone 0 -crop 100x3+0+0 \) \( -clone 0 -crop 100x3+0+97 \) \( -clone 0 -crop 3x100+0+0 -rotate 90 \) \( -clone 0 -crop 3x100+97+0 -rotate 90 \) -delete 0 +repage -append -colors 8 -format %c histogram:info:- | sort -rn | grep -om1 '#[0-9A-F]\{6\}')
fi

read W H < <(identify -format '%w %h' "$WALL[0]")
read SW SH < <(xdpyinfo | grep -oP 'dimensions:\s+\K\d+x\d+' | tr x ' ')
MODE=--set-centered
[ $W -gt $SW -o $H -gt $SH ] && MODE=--set-zoom

echo "$WALL $W $H $MODE"

nitrogen --save --set-color="$COLOR" $MODE $WALL



