#!/bin/bash
# tools/gdchk.sh [файлы] — разбор всех скриптов без запуска игры; печатает только ошибки
cd "$(dirname "$0")/.."; L=${@:-$(cd game/scripts; ls *.gd)}
for f in $L; do /Applications/Godot.app/Contents/MacOS/Godot --headless --path game --check-only -s res://scripts/${f##*/} 2>&1 | grep -A1 -E "Parse Error|Compile Error" | grep -v "^--" | paste - - | sed -E 's/ +at: GDScript::reload//' ; done | sort -u | cut -c1-300
