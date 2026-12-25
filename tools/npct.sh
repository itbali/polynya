#!/bin/bash
# tools/npct.sh — сценка с лаборантом при неудобном поведении игрока
cd "$(dirname "$0")/.."
for k in "$@"; do (/Applications/Godot.app/Contents/MacOS/Godot --headless --audio-driver Dummy --path game -- mute=1 nolock=1 play=1 nointro=1 ts=2 probe=npc npcx=$k > work/logs/npc_$k.log 2>&1 & p=$!; for i in $(seq 1 90); do sleep 1; kill -0 $p 2>/dev/null || break; done; kill $p 2>/dev/null) & done; wait
for k in "$@"; do echo "== $k"; grep -E "^NPC" work/logs/npc_$k.log; grep -E -A2 "SCRIPT ERROR|^ERROR" work/logs/npc_$k.log | grep -v "resources still" | awk '!s[$0]++' | head -6; done
