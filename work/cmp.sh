#!/bin/bash
# сравнить сложность двух версий: cmp.sh <глава> <имя>=<pck> …
cd "$(dirname "$0")/.."; cp=$1; shift; O=$PWD/work/logs; A=$PWD
for x in "$@"; do n=${x%%=*}; f=${x#*=}; for i in 1 2; do (cd "$(dirname $f)"; /Applications/Godot.app/Contents/MacOS/Godot --headless --audio-driver Dummy --main-pack "$(basename $f)" -- mute=1 auto=1 nointro=1 human=1 quit=1 diff=1 skill=${SK:-2} ts=3 cp=$cp > $O/cmp_$n$i.log 2>&1 & p=$!; for k in $(seq 1 330); do sleep 1; kill -0 $p 2>/dev/null || break; done; kill $p 2>/dev/null) & done; done; wait
for x in "$@"; do n=${x%%=*}; for i in 1 2; do echo "$n$i: $(grep -oE 'ИТОГ время [0-9]+ смертей [0-9]+' $O/cmp_$n$i.log) | $(grep СМЕРТЬ $O/cmp_$n$i.log | awk '{print $3}' | sort | uniq -c | tr '\n' ' ') $(grep -c 'SCRIPT ERROR' $O/cmp_$n$i.log)"; done; done
