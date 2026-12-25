#!/bin/bash
# прогон без окна: ошибки скриптов
cd "$(dirname "$0")/.."; godot --headless --audio-driver Dummy --path game --quit-after ${1:-120} -- mute=1 nolock=1 ${@:2} > work/logs/check.log 2>&1
grep -E -A2 "SCRIPT ERROR|Parse Error|^ERROR|SHADER" work/logs/check.log | grep -v "^--" | awk '!s[$0]++' | head -${N:-50}
