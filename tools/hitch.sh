#!/bin/bash
# tools/hitch.sh [папка сборки] — прохождение ботом с разбором рывков (шейдеры/звук)
cd "$(dirname "$0")/.."; INJECT=tools/hitch.js DPR=2 W=1512 H=850 TMAX=560000 node tools/webtest.mjs "http://127.0.0.1:8060/${1:-latest}/index.html?mute=1&auto=1&play=1${2}" work/web/hitch work/hitch.json 2>&1 | tee work/logs/hitch.log | sed 's/\],\[/\n/g' | tr -d '\\' | head -${N:-70}
