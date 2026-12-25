#!/bin/bash
# tools/head.sh <вид> <z> — пересобрать персонажа с отдельной головой и снять её крупно
cd "$(dirname "$0")/.."; tools/anim.sh $1 2>&1 | grep -E "Error|line|head|GLB"; /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P work/scripts/headshot.py -- $1 $2 2>&1 | grep -E "Error|line"; python3 tools/sheet.py work/shots/hd.jpg 3 640 work/shots/rig/head_$1_{0,1,2}.jpg
