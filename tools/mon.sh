#!/bin/bash
# tools/mon.sh <вид…> — пересобрать модель целиком (подгонка видов → запекание 2048 → скелет → анимации), по 2 одновременно. RIGF= — только скелет и анимации
cd "$(dirname "$0")/.."; F="${RIGF---rebuild}"
one(){ renice 12 -p $$ >/dev/null 2>&1; k=$1; [ -n "$F" ] && work/ml/rb/bin/python work/scripts/detail.py $k > work/logs/fit_$k.log 2>&1; /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P work/scripts/rig.py -- $k $F > work/logs/mon_$k.log 2>&1; echo "== $k"; [ -n "$F" ] && python3 work/scripts/fill.py $k; [ -n "$F" ] && grep -hE "p95|нет" work/logs/fit_$k.log | tr "\n" " "; grep -E "Error|line [0-9]|^low|bake|покрыто|деталь|emit|LOW|GLB|щупалец" work/logs/mon_$k.log; }
export F; export -f one; printf '%s\n' "$@" | xargs -n1 -P 2 bash -c 'one $0'
