#!/bin/bash
# концепты: art.sh <имя> <aspect> "<описание>"  → work/art/<имя>.png  (agy, при отказе — codex)
cd "$(dirname "$0")/.."; ls work/art/$1.* >/dev/null 2>&1 && exit 0
~/.claude/skills/agy-image/agy-image --out work/art --name $1 --aspect $2 "$3" >> work/logs/art.log 2>&1 && { echo "$1 agy"; exit 0; }
~/.claude/skills/codex-image/codex-image --out work/art --name $1 "$3" >> work/logs/art.log 2>&1 && { echo "$1 codex"; exit 0; }
echo "$1 FAIL"
