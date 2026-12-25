#!/bin/bash
# tools/look.sh <вид> — объём → сетка → лёгкая модель → лист видов work/shots/rig_v.jpg
cd "$(dirname "$0")/.."; k=$1; [ work/ml/hi/$k.npz -nt work/ml/dec/${k}_tex.npz ] || work/ml/rb/bin/python work/ml/remesh.py $k ${2:-512} 2>&1 | tail -4
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P work/scripts/rig.py -- $k --view ${3} 2>&1 | grep -E "^low|bake|LOW|tris|Error|line|VIEW|emit"
python3 tools/sheet.py work/shots/rig_v_$k.jpg 2 900 work/shots/rig/${k}_{front,side,back,top}.jpg
