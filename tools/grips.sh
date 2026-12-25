#!/bin/bash
# предпросмотр захвата: tools/grips.sh crowbar pistol …   (по две модели одновременно, черновой рендер)
cd "$(dirname "$0")/.."; B=/Applications/Blender.app/Contents/MacOS/Blender
printf '%s\n' "$@" | xargs -P 3 -I{} sh -c "$B -b --factory-startup -P work/scripts/gear.py -- {} view > work/hands/log_{}.txt 2>&1"
for w in "$@"; do grep -hE 'rror|line |правая|левая|промах' work/hands/log_$w.txt | cut -c1-260; done
cd work/hands; l=""; for w in "$@"; do for k in a b c d; do l="$l g_${w}_$k.png"; done; done; python3 ../../tools/sheet.py _g.jpg 4 460 $l
