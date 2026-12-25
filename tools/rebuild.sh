#!/bin/bash
# tools/rebuild.sh "<зоны>" — пересобрать зоны по одной (память!), затем карты света, гармоники, импорт и сетки путей
cd "$(dirname "$0")/.."; G=/Applications/Godot.app/Contents/MacOS/Godot; Z="$1"
tools/zones.sh "$Z" 1 --bake --pano > work/logs/rb_zones.log 2>&1; grep -E "Error|Traceback" work/logs/rb_zones.log
work/ml/env/bin/python tools/lm.py $Z | tail -9; /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P tools/sh.py 2>&1 | grep -i "error"; python3 tools/assets.py | tail -1
$G --headless --audio-driver Dummy --path game --import 2>&1 | grep -iE "error" | grep -v "DONE\|savepack"
for z in $Z; do case $z in Z9|ZS) $G --headless --audio-driver Dummy --path game -- --bakenav=$z 2>&1 | grep -E "^NAV|SCRIPT";; *) S=1;; esac; done
[ -n "$S" ] && $G --headless --audio-driver Dummy --path game -- --bakenav=1 2>&1 | grep -E "^NAV|SCRIPT"; echo "ГОТОВО $Z"
