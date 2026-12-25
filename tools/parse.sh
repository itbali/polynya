#!/bin/bash
cd "$(dirname "$0")/.."; for f in game/scripts/*.gd; do n=$(basename $f); (godot --headless --path game --check-only -s res://scripts/$n 2>&1 | grep -A1 -E "Parse Error|SCRIPT ERROR" | grep -v "^--" | paste - - | grep "$n" | sed "s/SCRIPT ERROR: Parse Error://" | cut -c1-260 | head -14) & done; wait
