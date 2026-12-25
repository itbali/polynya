#!/bin/bash
# быстрая проверка разбора всех скриптов (пара секунд)
cd "$(dirname "$0")/.."; perl -e 'alarm 40; exec @ARGV' /Applications/Godot.app/Contents/MacOS/Godot --headless --audio-driver Dummy --path game --import > work/logs/chk.log 2>&1
grep -A2 -E "SCRIPT ERROR|Parse Error|SHADER ERROR" work/logs/chk.log | grep -v '^--' | awk '!s[$0]++' | head -20; ! grep -qE "SCRIPT ERROR|Parse Error" work/logs/chk.log
