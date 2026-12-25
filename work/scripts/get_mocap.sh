#!/bin/bash
# записи движения CMU (свободное использование), порт в BVH — Bruce Hahne
cd "$(dirname "$0")/../mocap"; for n in "$@"; do s=${n%%_*}; [ -s $n.bvh ] || curl -sS -m 60 -f -o $n.bvh "https://raw.githubusercontent.com/una-dinosauria/cmu-mocap/master/data/$(printf %03d $((10#$s)))/$n.bvh" || echo "нет $n"; done
