#!/bin/bash
# tools/actnav.sh "<главы>" — импорт и запекание сеток путей глав (ZA — вся группа зон ледокола)
cd "$(dirname "$0")/.."; G=/Applications/Godot.app/Contents/MacOS/Godot
[ -z "$NOIMP" ] && $G --headless --audio-driver Dummy --path game --import 2>&1 | grep -iE "error" | grep -v "DONE\|savepack\|still in use"
for z in $1; do $G --headless --audio-driver Dummy --path game -- --bakenav=$z 2>&1 | grep -iE "^nav|error" | head -6; done
