#!/bin/bash
# film.sh <outdir> <интервал> <кадров> args…  — раскадровка живой игры
cd "$(dirname "$0")/.."; o=$PWD/$1; mkdir -p $o; rm -f $o/f*.jpg; perl -e "alarm ${LIM:-75}; exec @ARGV" godot --audio-driver Dummy --path game --resolution ${RES:-960x540} -- mute=1 nolock=1 film=$o fi=$2 fn=$3 ${@:4} > work/logs/film_$(basename $1).log 2>&1
grep -E -A1 "SCRIPT ERROR|^ERROR|SHADER ERROR" work/logs/film_$(basename $1).log | grep -v "^--" | awk '!s[$0]++' | head -12 | cut -c1-200; python3 tools/sheet.py $o/_s.jpg ${COLS:-5} 384 $o/f*.jpg
