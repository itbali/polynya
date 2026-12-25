#!/bin/bash
# tools/zones.sh "<зоны>" [параллельно] [флаги build.py…]   — каждая зона в своём Blender
cd "$(dirname "$0")/.."; Z="$1"; J="${2:-4}"; shift 2; B=/Applications/Blender.app/Contents/MacOS/Blender
lm(){ case $1 in Z0|Z1|Z3|Z7) echo 1024;; *) echo 2048;; esac; }; export -f lm; export B
echo $Z | tr ' ' '\n' | xargs -P "$J" -I{} bash -c '$B -b --python work/scripts/build.py -- {} --lm $(lm {}) '"$*"' > work/logs/{}.log 2>&1; grep -E "^\[|Error|Traceback|vc mean" work/logs/{}.log | tail -8'
