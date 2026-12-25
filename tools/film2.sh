#!/bin/bash
# film2.sh <имя> <интервал> <кадров> args… — раскадровка новой главы в work/shots/<имя>.jpg
cd "$(dirname "$0")/.."; o=$PWD/work/shots/$1; mkdir -p $o; find $o -name 'f*.jpg' -delete; perl -e 'alarm shift; exec @ARGV' ${LIM:-55} godot --audio-driver Dummy --path game --resolution ${RES:-960x540} -- mute=1 nolock=1 nowarm=1 film=$o fi=$2 fn=$3 ${@:4} > work/logs/film_$1.log 2>&1; grep -E -A2 "SCRIPT ERROR|SHADER ERROR" work/logs/film_$1.log | awk '!s[$0]++' | head; python3 tools/sheet.py work/shots/$1.jpg ${COLS:-5} 384 $o/f*.jpg
