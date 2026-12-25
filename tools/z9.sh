#!/bin/bash
# tools/z9.sh Z9|ZS — вся цепочка пересборки новой зоны: Blender, запекание, карта света, гармоники, импорт, навигация
cd "$(dirname "$0")/.."; z=$1; G=/Applications/Godot.app/Contents/MacOS/Godot
[ -z "$SKIP" ] && tools/zones.sh "$z" 1 --bake --pano | tail -2; work/ml/env/bin/python tools/lm.py $z | tail -1; /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P tools/sh.py 2>&1 | grep -i "error"; python3 tools/assets.py | tail -1
$G --headless --audio-driver Dummy --path game --import 2>&1 | grep -iE "error" | grep -v "DONE\|savepack"; $G --headless --audio-driver Dummy --path game -- --bakenav=$z 2>&1 | grep -i "nav\|error" | tail -2; echo "$z ГОТОВО"
