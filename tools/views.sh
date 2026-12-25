#!/bin/bash
# tools/views.sh <вид…> — плоские виды для дорисовки, по 2 одновременно
cd "$(dirname "$0")/.."; printf '%s\n' "$@" | xargs -P 2 -I{} bash -c '/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P work/scripts/views.py -- {} 2>&1 | grep -E "Error|line|VIEW" | tail -8; [ -f work/ml/in/{}.png ] && cp work/ml/in/{}.png work/detail/{}/_ref.png'
