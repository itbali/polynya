#!/bin/bash
# ride.sh <файл итогов> — все четыре колодца с четырёх сторон с зажатым «вперёд»
cd "$(dirname "$0")/../.."; O=$1
for s in w1 w2 w3 last; do for a in 0 90 180 270; do echo "$s $a"; done; done | xargs -P 4 -L 1 bash -c 'godot --headless --audio-driver Dummy --path game -- mute=1 quit=40 nowarm=1 nolock=1 cp=ZG st=$0 ride=$1 2>&1 | grep -E "RIDE|SCRIPT ERROR|Parse" || echo "НЕТ ОТВЕТА $0 $1"' > $O; sort $O
