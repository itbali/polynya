#!/bin/bash
# tools/vw.sh <зона> [ev] [колонок] — быстрые кадры зоны прямо из Blender по work/views/<зона>.json → work/shots/v_<зона>.jpg
cd "$(dirname "$0")/.."; z=$1; rm -rf work/shots/v_$z; /Applications/Blender.app/Contents/MacOS/Blender -b --python work/scripts/build.py -- $z --lm 2048 --views --ev ${2:-3.0} > work/logs/$z.log 2>&1
grep -E "^\[|Error|Traceback|line" work/logs/$z.log | tail -8; python3 tools/sheet.py work/shots/v_$z.jpg ${3:-3} 640 work/shots/v_$z/*.jpg
