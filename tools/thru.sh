#!/bin/bash
# tools/thru.sh <json видов из work/thru> <имя> [колонок] — кадры посёлка со всеми частями сразу → work/shots/<имя>.jpg
cd "$(dirname "$0")/.."; rm -rf work/shots/$2; ACT=${ACT:-ZT} LIM=${LIM:-60} tools/snap2.sh $1 work/shots/$2 960x540; python3 tools/sheet.py work/shots/$2.jpg ${3:-4} 640 $(python3 -c "
import json,os;print(' '.join(p for p in ('work/shots/$2/%s.png'%s['n'] for s in json.load(open('$1'))) if os.path.exists(p)))")
