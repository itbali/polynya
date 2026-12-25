#!/bin/bash
# tools/bpair.sh <имя> "<глава>" "<номера через запятую>" — те же точки, что нашёл bscan.sh, обычным рендером рядом с красной проверкой → work/shots/bp_<имя>.jpg
cd "$(dirname "$0")/.."; O=work/shots/bs_$1; P=work/shots/bp_$1; rm -rf $P; mkdir -p $P
python3 - "$O" "$3" <<'P'
import json,sys
L=json.load(open(sys.argv[1]+'/list.json')); q=sys.argv[2].split(',') if sys.argv[2] else [s['n'] for s in L]; json.dump([s for s in L if s['n'] in q],open(sys.argv[1]+'/sel.json','w'))
P
ACT=$2 LIM=${LIM:-60} tools/snap2.sh $O/sel.json $P 960x540; python3 tools/sheet.py $P.jpg 4 640 $(for f in $P/*.png; do echo $O/$(basename $f) $f; done)
