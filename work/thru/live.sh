#!/bin/bash
# живой сайт: глава 5 у котельной и глава 6 перед залом
cd "$(dirname "$0")/../.."; H=https://polynya.dyuzhev.dev/snapshots/11_keeper/
S='{"until":"window.GS&&GS.ready","timeout":600000,"must":1},{"wait":1500},{"click":[237,631]},{"until":"GS.mode==\"play\"","timeout":300000,"must":1}'
TMAX=900000 node tools/webtest.mjs "$H?cp=ZT&st=boiler&god=1&nolock=1" work/shots/live5 "[$S,{\"wait\":2500},{\"key\":\"KeyW\",\"ms\":760},{\"wait\":5500},{\"shot\":\"a\"},{\"key\":\"KeyE\",\"ms\":120},{\"wait\":2500},{\"shot\":\"b\"},{\"eval\":\"JSON.stringify([GS.mode,GS.zone,GS.pos,GS.fps])\"}]" 2>&1 | grep -E "until|eval|errors|TIMEOUT" | cut -c1-200
TMAX=900000 node tools/webtest.mjs "$H?cp=ZG&st=last&god=1&nolock=1" work/shots/live6 "[$S,{\"wait\":1500},{\"key\":\"KeyW\",\"ms\":9000},{\"wait\":3500},{\"shot\":\"a\"},{\"key\":\"Space\",\"ms\":1800},{\"wait\":4000},{\"shot\":\"b\"},{\"eval\":\"JSON.stringify([GS.mode,GS.zone,GS.pos,GS.fps])\"}]" 2>&1 | grep -E "until|eval|errors|TIMEOUT" | cut -c1-200
python3 tools/sheet.py work/shots/live.jpg 2 960 work/shots/live5_{a,b}.jpg work/shots/live6_{a,b}.jpg
