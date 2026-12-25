#!/bin/bash
# проверка настоящими клавишами в Chrome: tools/entry.sh b c … (work/entry5<буква>.json параллельно) → work/web/_e5.jpg
cd "$(dirname "$0")/.."; rm -f work/web/e5*
for v in "$@"; do (FAKELOCK=1 TMAX=105000 node tools/webtest.mjs "http://127.0.0.1:8060/${B:-latest}/index.html" work/web/e5$v work/entry5$v.json > work/logs/entry5$v.log 2>&1) & done; wait
for v in "$@"; do echo "== $v"; cut -c1-300 work/logs/entry5$v.log | tail -25; done
cd work/web; python3 -c "
from PIL import Image; import glob
f=sorted(glob.glob('e5*.jpg')); o=Image.new('RGB',(640*4,360*((len(f)+3)//4)))
for i,n in enumerate(f): o.paste(Image.open(n).resize((640,360)),(i%4*640,i//4*360))
o.save('_e5.jpg',quality=88); print(f)"
