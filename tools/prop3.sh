#!/bin/bash
# tools/prop3.sh <имя…> — объём TRELLIS → проп зоны + лист видов work/shots/p3_<имя>.jpg
cd "$(dirname "$0")/.."; for k in "$@"; do [ work/ml/hi/$k.npz -nt work/ml/dec/${k}_tex.npz ] || work/ml/rb/bin/python work/ml/remesh.py $k 512 2>&1 | tail -1
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P work/scripts/prop3.py -- $k 2>&1 | grep -E "^PROP|Error|line [0-9]"
python3 tools/sheet.py work/shots/p3_$k.jpg 4 560 work/shots/rig/p3_${k}_{0,1,2,3}.jpg; done
