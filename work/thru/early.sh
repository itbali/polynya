#!/bin/bash
cd "$(dirname "$0")/../.."; godot --headless --audio-driver Dummy --path game -- mute=1 quit=1 nowarm=1 nolock=1 cp=ZT st=early > work/logs/early.log 2>&1 & p=$!
for i in $(seq 1 35); do sleep 1; kill -0 $p 2>/dev/null || break; done; kill $p 2>/dev/null; grep -E "EARLY|SCRIPT ERROR|Parse" work/logs/early.log
