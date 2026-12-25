#!/bin/bash
# late.sh <cp> <этап|-> <сек> [args] — какие шейдеры собираются уже во время игры (Chrome)
cd "$(dirname "$0")/.."; s=$2; [ "$s" = - ] && s=; J='[{"until":"window.GS&&GS.mode===\"play\"","timeout":45000,"must":1},{"eval":"window.T0=performance.now();1"},{"wait":'$3'000},{"eval":"LATE()"}]'
TMAX=$(( ($3+50)*1000 )) INJECT=tools/shaders.js node tools/webtest.mjs "http://localhost:8060/latest/?auto=1&mute=1&nolock=1&cp=$1${s:+&st=$s}${4:+&$4}" /tmp/x "$J" > work/logs/late_$1_$2.log 2>&1
python3 - $1_$2 <<'P'
import json,re,sys
for l in open(f'work/logs/late_{sys.argv[1]}.log'):
    if l.startswith('eval: "{'):
        d=json.loads(json.loads(l[6:])); print('==',sys.argv[1],'рывки',d['long'])
        for q in d['prg']:
            D=set(q[1].split()); same=[o for o in d['old'] if o[2]==q[2]]; near=min(same,key=lambda o:len(D^set(o[1].split())),default=None)
            dl=(' '.join(['+'+x for x in D-set(near[1].split())]+['-'+x for x in set(near[1].split())-D]) or 'тело другое') if near else 'НОВЫЙ '+' '.join(sorted(D))[:150]
            print(q[0],len(same),dl[:200],'|',re.sub('highp |m_','',q[2])[9:90],'|',q[3])
P
