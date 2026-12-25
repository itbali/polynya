#!/bin/bash
# tools/lookat.sh <json> <папка> [WxH] — съёмка существ (look.gd), без звука
cd "$(dirname "$0")/.."; mkdir -p "$2"; l=work/logs/look_$(basename $1 .json).log
perl -e 'alarm shift; exec @ARGV' ${LIM:-70} godot --audio-driver Dummy --path game --resolution ${3:-1280x800} -- mute=1 nolock=1 nowarm=1 look=$PWD/$1 out=$PWD/$2 > $l 2>&1
grep -E -A2 "SCRIPT ERROR|Parse Error|SHADER ERROR" $l | grep -v "^--" | awk '!s[$0]++' | head -${N:-20}; grep LOOK $l | tail -20
