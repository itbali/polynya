#!/bin/bash
# tools/snap.sh <json> <outdir> [WxH]
cd "$(dirname "$0")/.."; mkdir -p "$2"; tools/chk.sh || exit 1; perl -e 'alarm shift; exec @ARGV' ${LIM:-75} godot --audio-driver Dummy --path game --resolution ${3:-1280x720} -- mute=1 nolock=1 snap=$PWD/$1 out=$PWD/$2 > work/logs/snap.log 2>&1
grep -E -A2 "SCRIPT ERROR|Parse Error|^ERROR|SHADER ERROR" work/logs/snap.log | grep -v "^--" | awk '!s[$0]++' | head -${N:-40}
