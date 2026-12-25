#!/bin/bash
# очередь концептов: все work/art/p/*.txt без готовой картинки, по $1 параллельно
cd "$(dirname "$0")/.."; ls work/art/p/*.txt | xargs -n1 basename | sed 's/.txt//' | xargs -P ${1:-3} -n1 bash -c 'a=$(cat work/art/p/$0.asp 2>/dev/null || echo 1:1); tools/art.sh $0 $a "$(cat work/art/p/$0.txt)"'; echo ALLDONE
