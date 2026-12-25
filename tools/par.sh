#!/bin/bash
# быстрая проверка сборки: три части прохождения в Chrome одновременно (без звука) + хронология голосов
cd "$(dirname "$0")/.."; U="http://127.0.0.1:8060/${1:-latest}/index.html"; G=/Applications/Godot.app/Contents/MacOS/Godot
for j in "1:play=1" "2:play=1&cp=Z4" "3:play=1&cp=Z7"; do i=${j%%:*}; (INJECT=tools/audio_probe.js W=960 H=540 TMAX=165000 node tools/webtest.mjs "$U?auto=1&${j#*:}" work/web/par work/p$i.json > work/logs/par_$i.log 2>&1) & done
for z in "" Z4 Z7; do ($G --headless --audio-driver Dummy --path game -- mute=1 auto=1 quit=1 vlog=1 ${z:+cp=$z} > work/logs/vl_${z:-Z0}.log 2>&1 & p=$!; for i in $(seq 1 ${VT:-120}); do sleep 1; kill -0 $p 2>/dev/null || break; done; kill $p 2>/dev/null) & done; wait
for i in 1 2 3; do echo "== Chrome $i"; cut -c1-420 work/logs/par_$i.log; done
for z in Z0 Z4 Z7; do echo "== ошибки $z: $(grep -cE 'SCRIPT ERROR|^ERROR' work/logs/vl_$z.log)"; done
