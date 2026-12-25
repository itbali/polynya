#!/bin/bash
# tools/bscan.sh <имя> "<глава или пусто>" "<nav;nav_b>" [шаг] [сколько худших] — где игрок видит изнанку (невидимые стены) → work/shots/bs_<имя>.jpg
cd "$(dirname "$0")/.."; O=work/shots/bs_$1; rm -rf $O; mkdir -p $O; echo '[]' > work/thru/empty.json
MORE="$X bscan=$3 step=${4:-2.5} top=${5:-24}" ACT=$2 LIM=${LIM:-110} tools/snap2.sh work/thru/empty.json $O 640x360; grep BSCAN work/logs/snap$2bs_$1.log; python3 tools/sheet.py $O.jpg 6 420 $O/*.png
