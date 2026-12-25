#!/bin/bash
# параллельное автопрохождение: autorun.sh <сек> <ts> "Z0 Z2 …"
cd "$(dirname "$0")/.."; for z in $3; do (godot --headless --audio-driver Dummy --path game -- mute=1 auto=1 nointro=1 ts=$2 cp=$z $4 > work/logs/auto_$z.log 2>&1 & p=$!; for i in $(seq 1 $1); do sleep 1; kill -0 $p 2>/dev/null || break; grep -q "AUTO DONE\|ФИНАЛ" work/logs/auto_$z.log && break; done; kill $p 2>/dev/null) & done; wait
for z in $3; do echo "=== $z"; grep -E -A1 "SCRIPT ERROR|^ERROR" work/logs/auto_$z.log | grep -v "^--" | awk '!s[$0]++' | cut -c1-230 | head -14; grep "STUCK\|kill far" work/logs/auto_$z.log | head -8; grep "AUTO step" work/logs/auto_$z.log | tail -2; done
