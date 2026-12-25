#!/bin/bash
# tools/holes.sh [зоны…] — «прозрачные» стены и парящие куски во всех зонах: итог по строке на зону, подробности в work/logs/holes_<зона>.log
cd "$(dirname "$0")/.."; [ $# = 0 ] && set -- Z0 Z1 Z2 Z3 Z4 Z5 Z6 Z7 Z8 Z9 ZS
for z in "$@"; do (/Applications/Blender.app/Contents/MacOS/Blender -b --python work/scripts/holes.py -- $z $([[ $z == Z9 || $z == ZS || $z == ZE || $z == ZT || $z == ZO ]] && echo 2.5 || echo 1.0) 40 > work/logs/holes_$z.log 2>&1) & while [ $(jobs -r | wc -l) -ge 5 ]; do sleep .3; done; done; wait
for z in "$@"; do echo "$z  $(grep -hE '^точек |^парящих' work/logs/holes_$z.log | tr '\n' ' ' | cut -c1-330)"; done
