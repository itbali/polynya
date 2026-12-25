#!/bin/bash
# tools/snap2.sh <json> <outdir> [WxH] — съёмка видов; при ошибке разбора скрипта останавливается сразу
cd "$(dirname "$0")/.."; mkdir -p "$2"; L=work/logs/snap${ACT}$(basename "$2").log; : > $L
perl -e 'alarm shift; exec @ARGV' ${LIM:-75} godot --audio-driver Dummy --path game --resolution ${3:-1280x720} -- mute=1 nolock=1 nowarm=1 ${ACT:+act=$ACT} $MORE snap=$PWD/$1 out=$PWD/$2 > $L 2>&1 & P=$!
while kill -0 $P 2>/dev/null; do sleep 0.5; if grep -qE "Failed to load script|Parse Error|SCRIPT ERROR" $L; then kill $P; fi; done; wait $P 2>/dev/null
grep -E -A2 "SCRIPT ERROR|Parse Error|^ERROR|SHADER ERROR" $L | grep -v "^--" | awk '!s[$0]++' | head -${N:-40}
