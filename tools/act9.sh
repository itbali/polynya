#!/bin/bash
# tools/act9.sh "<зоны>" — запечь зоны главы по одной (Blender), карты света и гармоники. Импорт и сетки путей — tools/actnav.sh
cd "$(dirname "$0")/.."; for z in $1; do tools/zones.sh "$z" 1 --bake --pano | tail -2; work/ml/env/bin/python tools/lm.py $z | tail -1; done
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P tools/sh.py 2>&1 | grep -i "error"; python3 tools/assets.py | tail -1; echo ЗАПЕЧЕНО $1
