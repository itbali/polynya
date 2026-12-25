#!/bin/bash
# первая настоящая ошибка каждого указанного скрипта (все без аргументов), параллельно
cd "$(dirname "$0")/.."; [ $# = 0 ] && set -- $(cd game/scripts; ls *.gd | sed 's/.gd//')
for n in "$@"; do (godot --headless --path game --check-only -s res://scripts/$n.gd 2>&1 | grep -A1 -E "Parse Error" | grep -v "^--" | paste - - | grep "$n.gd" | grep -v "Could not parse global" | sed 's/SCRIPT ERROR: Parse Error://' | cut -c1-240 | head -8) & done; wait
