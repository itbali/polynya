#!/bin/bash
# «человеческий» бот: hum.sh <зона старта> <сек> имя:сложность:разброс …
cd "$(dirname "$0")/.."; cp=$1; T=$2; shift 2
for k in "$@"; do IFS=: read n d s <<< "$k"; (/Applications/Godot.app/Contents/MacOS/Godot --headless --audio-driver Dummy --path game -- mute=1 auto=1 nointro=1 human=1 quit=1 diff=$d skill=$s ts=${TS:-2} cp=$cp spw=1 > work/logs/hum_$n.log 2>&1 & p=$!; for i in $(seq 1 $T); do sleep 1; kill -0 $p 2>/dev/null || break; done; kill $p 2>/dev/null) & done; wait
for k in "$@"; do n=${k%%:*}; echo "=== $k"; grep -E -A1 "SCRIPT ERROR|^ERROR" work/logs/hum_$n.log | grep -v "^--" | awk '!s[$0]++' | cut -c1-230 | head -6; grep "СМЕРТЬ" work/logs/hum_$n.log | sed -E 's/\(.*\)//' | sort | uniq -c | sort -rn | head -12; grep -E "ИТОГ|STUCK" work/logs/hum_$n.log | cut -c1-420; grep -q ИТОГ work/logs/hum_$n.log || tail -1 work/logs/hum_$n.log | cut -c1-260; done
