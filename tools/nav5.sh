#!/bin/bash
# tools/nav5.sh — импорт и сетки путей обеих сторон Посёлка
cd "$(dirname "$0")/.."; G=/Applications/Godot.app/Contents/MacOS/Godot; [ "$NOIMP" ] || $G --headless --audio-driver Dummy --path game --import > work/logs/imp5.log 2>&1; grep -E "SCRIPT ERROR|Parse|ERROR: Failed" work/logs/imp5.log | head -5
$G --headless --audio-driver Dummy --path game -- --bakenav=ZT 2>&1 | grep -E "^NAV ZT"; $G --headless --audio-driver Dummy --path game -- --bakenav=ZT --back=1 --fn=24 2>&1 | grep -E "^NAV ZT"
