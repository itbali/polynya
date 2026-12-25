#!/bin/bash
# work/wedge.sh <метка> — четыре части сетки над айсбергом, игрок всё время жмёт к его центру
cd "$(dirname "$0")/.."; i=0; for r in "1699,1702,-45,-30" "1702.8,1705.2,-45,-30" "1706,1708.4,-45,-30" "1709.2,1712.4,-45,-30"; do i=$((i+1)); (TAG=_$1$i tools/actrun.sh 150 3 "ZT:ocean" god=1 hangp=1 wedge=$r,17,0.8,1709.5,-40.5 >/dev/null 2>&1 &); done; sleep 120; grep -h "СКАН точ\|ЗАКЛ" work/logs/act_ZT_ocean_$1?.log
