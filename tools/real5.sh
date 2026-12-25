#!/bin/bash
# tools/real5.sh <имя> <x,y,z,поворот> [доп. параметры] — кадр главы 5 в Chrome после настоящего входа (вступление пропущено пробелом) → work/shots/r5_<имя>_a.jpg
cd "$(dirname "$0")/.."; B=${BUILD:-work/build12}
J='[{"until":"window.GS&&GS.ready","timeout":60000,"must":1},{"wait":1200},{"click":[237,631]},{"wait":'${CUTW:-7000}'},{"key":"Space","ms":'${HOLD:-1600}'},{"wait":'${AFTER:-6500}'},{"eval":"JSON.stringify([GS.mode,GS.zone,GS.pos,GS.fps,GS.hp])"},{"shot":"a"}'${MORE}']'
TMAX=${TMAX:-100000} node tools/webtest.mjs "http://127.0.0.1:8060/$B/?cp=ZT&cutin=1&st=${ST:-at}&at=$2&god=1&nolock=1$3" work/shots/r5_$1 "$J" 2>&1 | grep -v "^log\|WebGL" | tail -${TN:-8} | cut -c1-300
