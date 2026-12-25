#!/bin/bash
# tools/vm.sh <оружие> <поза.json> <папка> — пересобрать вид от первого лица и снять
cd "$(dirname "$0")/.."; /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P work/scripts/gear.py -- $1 2>&1 | grep -E "Error|line|OK"; /Applications/Godot.app/Contents/MacOS/Godot --headless --path game --import 2>&1 | grep -iE "error" | head; tools/snap.sh $2 $3
